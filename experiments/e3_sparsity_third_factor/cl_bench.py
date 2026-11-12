"""
E4.0 — wspólne środowisko uczenia ciągłego na większej skali (plan_ecai.md; prereg.md sek. 7.0).

Dane: cechy ResNet-18 (ImageNet) — cifar10f (5 zadań × 2 klasy), cifar100f (10 × 10 albo 20 × 5); standaryzacja cech na zbiorze uczącym.
Kolejność klas: stała permutacja (ziarno 1993, jak w iCaRL), wspólna dla wszystkich metod i ziaren sieci.
Model: MLP wejście → D warstw po H (ReLU albo k-WTA z odsetkiem f) → wspólna głowa na wszystkie klasy (class-IL).
Metody (te same w każdym przebiegu): finetune (CE po klasach już widzianych), masked (CE po klasach bieżącego zadania),
ewc, si, lwf, er (zbiornik), derpp (zbiornik z logitami), wa (finetune + wyrównanie norm wag), er_wa, bic (ER + korekta
przesunięcia nowych klas uczona na części bufora), joint (wszystkie dane naraz — górna granica).
Miary: macierz dokładności (class-IL i task-IL), ACC, old_final, learn, forgetting.
Użycie: python cl_bench.py --dataset cifar100f --tasks 10 --method er --seed 0
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import time

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
DS = os.path.join(HERE, '..', '..', 'dataset')
RES = os.path.join(HERE, 'results')
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
METHODS = ('finetune', 'masked', 'ewc', 'si', 'lwf', 'er', 'derpp', 'wa', 'er_wa', 'bic', 'joint')
DEFAULTS = dict(lr=0.03, epochs=5, batch=32, H=1000, D=1, f=None, buf=2000, lam_ewc=1000.0, c_si=1.0, T_lwf=2.0, a_lwf=1.0,
                a_der=0.5, b_der=0.5, bic_frac=0.1)


def load(name):
    d = np.load(os.path.join(DS, {'cifar10f': 'cifar10_features', 'cifar100f': 'cifar100_features'}[name], 'features.npz'))
    Xtr, Xte = d['Xtr'].astype(np.float32), d['Xte'].astype(np.float32)
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-6
    return (Xtr - mu) / sd, d['ytr'].astype(np.int64), (Xte - mu) / sd, d['yte'].astype(np.int64)


def task_split(y, n_tasks):
    n_cls = int(y.max()) + 1
    order = np.random.default_rng(1993).permutation(n_cls)
    per = n_cls // n_tasks
    return [order[k * per:(k + 1) * per] for k in range(n_tasks)]


class Net(torch.nn.Module):
    def __init__(self, n_in, n_out, H, D, f, seed):
        super().__init__()
        torch.manual_seed(seed)
        sizes = [n_in] + [H] * D
        self.hidden = torch.nn.ModuleList(torch.nn.Linear(a, b) for a, b in zip(sizes[:-1], sizes[1:]))
        self.out = torch.nn.Linear(H if D else n_in, n_out)
        self.f, self.H = f, H

    def forward(self, x):
        for lay in self.hidden:
            x = F.relu(lay(x))
            if self.f:                                    # k-WTA: zostaje k największych aktywacji
                k = max(1, int(round(self.f * self.H)))
                x = x * torch.zeros_like(x).scatter_(1, x.topk(k, 1).indices, 1.0)
        return self.out(x)


class Reservoir:
    def __init__(self, size, n_in, n_out, seed):
        self.size, self.n = size, 0
        self.x = torch.zeros(size, n_in, device=DEV)
        self.y = torch.zeros(size, dtype=torch.long, device=DEV)
        self.z = torch.zeros(size, n_out, device=DEV)        # logity w chwili zapisu (DER++)
        self.rng = np.random.default_rng(4000 + seed)

    def add(self, x, y, z):
        for i in range(len(x)):
            j = self.n if self.n < self.size else int(self.rng.integers(0, self.n + 1))
            if j < self.size:
                self.x[j], self.y[j], self.z[j] = x[i], y[i], z[i]
            self.n += 1

    def sample(self, m):
        idx = torch.from_numpy(self.rng.integers(0, min(self.n, self.size), m)).to(DEV)
        return self.x[idx], self.y[idx], self.z[idx]


def masked_ce(logits, y, allowed):
    """CE ograniczona do klas `allowed` (lista indeksów)."""
    allowed = torch.as_tensor(allowed, device=DEV)
    remap = torch.full((logits.shape[1],), -1, device=DEV, dtype=torch.long)
    remap[allowed] = torch.arange(len(allowed), device=DEV)
    return F.cross_entropy(logits[:, allowed], remap[y])


def evaluate(net, Xte, yte, tasks, upto, bias=None):
    net.eval()
    seen = np.concatenate(tasks[:upto + 1])
    cl, ti = np.full(len(tasks), np.nan), np.full(len(tasks), np.nan)
    with torch.no_grad():
        for j in range(upto + 1):
            m = torch.from_numpy(np.isin(yte.cpu().numpy(), tasks[j])).to(DEV)
            L = net(Xte[m])
            if bias is not None:
                L = bias(L)
            y = yte[m]
            cl[j] = float((torch.as_tensor(seen, device=DEV)[L[:, seen].argmax(1)] == y).float().mean())
            tj = torch.as_tensor(tasks[j], device=DEV)
            ti[j] = float((tj[L[:, tasks[j]].argmax(1)] == y).float().mean())
    net.train()
    return cl, ti


def summarize(A):
    A = np.array(A, float)
    T = len(A) - 1
    learn = float(np.mean([A[j, j] for j in range(T + 1)]))
    forg = float(np.mean([np.nanmax(A[j:T, j]) - A[T, j] for j in range(T)])) if T else 0.0
    return {'ACC': float(np.nanmean(A[T])), 'old_final': float(np.nanmean(A[T, :T])) if T else float('nan'), 'learn': learn, 'forgetting': forg}


def run(method, Xtr, ytr, Xte, yte, tasks, seed, hp):
    hp = {**DEFAULTS, **hp}
    g = np.random.default_rng(seed)
    n_out = int(ytr.max()) + 1
    net = Net(Xtr.shape[1], n_out, hp['H'], hp['D'], hp['f'], seed).to(DEV)
    opt = torch.optim.SGD(net.parameters(), lr=hp['lr'])
    Xtr_t, ytr_t = torch.from_numpy(Xtr).to(DEV), torch.from_numpy(ytr).to(DEV)
    Xte_t, yte_t = torch.from_numpy(Xte).to(DEV), torch.from_numpy(yte).to(DEV)
    buf = Reservoir(hp['buf'], Xtr.shape[1], n_out, seed) if method in ('er', 'derpp', 'er_wa', 'bic') else None
    ewc, si_w, si_om, prev_net, bic_ab = [], None, None, None, None
    if method == 'si':
        si_w = {n: torch.zeros_like(p) for n, p in net.named_parameters()}
        si_om = {n: torch.zeros_like(p) for n, p in net.named_parameters()}
        p_old = {n: p.detach().clone() for n, p in net.named_parameters()}
    acc = np.full((len(tasks), len(tasks)), np.nan)
    acc_ti = np.full((len(tasks), len(tasks)), np.nan)
    stream = [(t, np.where(np.isin(ytr, tasks[t]))[0]) for t in range(len(tasks))]
    if method == 'joint':
        stream = [(len(tasks) - 1, np.where(np.isin(ytr, np.concatenate(tasks)))[0])]
    for t, idx in stream:
        seen = np.concatenate(tasks[:t + 1])
        if method == 'si':
            start = {n: p.detach().clone() for n, p in net.named_parameters()}
        for ep in range(hp['epochs']):
            order = idx[g.permutation(len(idx))]                 # nowa kolejność raz na epokę
            for b0 in range(0, len(order), hp['batch']):
                b = torch.from_numpy(order[b0:b0 + hp['batch']]).to(DEV)
                x, y = Xtr_t[b], ytr_t[b]
                logits = net(x)
                loss = masked_ce(logits, y, tasks[t] if method == 'masked' else seen)
                if method == 'ewc':
                    for fd, p0 in ewc:
                        loss = loss + 0.5 * hp['lam_ewc'] * sum((fi * (p - q) ** 2).sum() for fi, p, q in zip(fd, net.parameters(), p0))
                if method == 'si' and si_om is not None and t > 0:
                    loss = loss + hp['c_si'] * sum((si_om[n] * (p - p_old[n]) ** 2).sum() for n, p in net.named_parameters())
                if method == 'lwf' and prev_net is not None:
                    old = np.concatenate(tasks[:t])
                    with torch.no_grad():
                        zt = prev_net(x)[:, old]
                    T_ = hp['T_lwf']
                    loss = loss + hp['a_lwf'] * F.kl_div(F.log_softmax(logits[:, old] / T_, 1), F.softmax(zt / T_, 1), reduction='batchmean') * T_ ** 2
                if buf is not None and buf.n > 0:
                    bx, by, bz = buf.sample(hp['batch'])
                    bl = net(bx)
                    if method == 'derpp':
                        loss = loss + hp['a_der'] * F.mse_loss(bl, bz) + hp['b_der'] * masked_ce(bl, by, seen)
                    else:
                        loss = loss + masked_ce(bl, by, seen)
                opt.zero_grad()
                loss.backward()
                if method == 'si':                                # SI: wkład kroku = −grad · Δp (Zenke i in. 2017)
                    before = {n: p.detach().clone() for n, p in net.named_parameters()}
                opt.step()
                if method == 'si':
                    with torch.no_grad():
                        for n, p in net.named_parameters():
                            if p.grad is not None:
                                si_w[n] += -p.grad * (p.detach() - before[n])
                if buf is not None and ep == 0:
                    buf.add(x.detach(), y, logits.detach())
        if method == 'ewc':
            fd = [torch.zeros_like(p) for p in net.parameters()]
            sub = idx[g.permutation(len(idx))[:1000]]
            for b0 in range(0, len(sub), 50):
                b = torch.from_numpy(sub[b0:b0 + 50]).to(DEV)
                net.zero_grad()
                masked_ce(net(Xtr_t[b]), ytr_t[b], seen).backward()
                for f_, p in zip(fd, net.parameters()):
                    f_ += p.grad.detach() ** 2
            ewc.append(([f_ / max(1, len(sub) // 50) for f_ in fd], [p.detach().clone() for p in net.parameters()]))
        if method == 'si':
            with torch.no_grad():
                for n, p in net.named_parameters():
                    si_om[n] += si_w[n] / ((p.detach() - start[n]) ** 2 + 1e-3)
                    si_w[n].zero_()
                    p_old[n] = p.detach().clone()
        if method in ('wa', 'er_wa') and t > 0:                    # weight aligning (Zhao i in. 2020)
            with torch.no_grad():
                old, new = np.concatenate(tasks[:t]), tasks[t]
                nrm = net.out.weight.norm(dim=1)
                net.out.weight[new] *= nrm[old].mean() / nrm[new].mean().clamp_min(1e-9)
        if method == 'bic' and t > 0 and buf.n > 0:                 # korekta przesunięcia nowych klas (Wu i in. 2019), uczona na buforze
            new = torch.as_tensor(tasks[t], device=DEV)
            ab = torch.nn.Parameter(torch.tensor([1.0, 0.0], device=DEV))
            o2 = torch.optim.Adam([ab], lr=0.01)
            m = min(buf.n, buf.size)
            bx, by = buf.x[:m], buf.y[:m]
            with torch.no_grad():
                L0 = net(bx)
            for _ in range(200):
                L = L0.clone()
                L[:, new] = ab[0] * L0[:, new] + ab[1]
                o2.zero_grad()
                masked_ce(L, by, seen).backward()
                o2.step()
            a_, b_ = float(ab[0].detach()), float(ab[1].detach())
            prev = bic_ab

            def bic_ab(L, new=new, a_=a_, b_=b_, prev=prev):
                L = prev(L) if prev else L.clone()
                L[:, new] = a_ * L[:, new] + b_
                return L
        if method == 'lwf':
            prev_net = copy.deepcopy(net).eval()
        acc[t], acc_ti[t] = evaluate(net, Xte_t, yte_t, tasks, t, bic_ab)
    res = {'acc': acc.tolist(), 'acc_ti': acc_ti.tolist(), 'hp': hp}
    if method == 'joint':
        res.update({'ACC': float(np.nanmean(acc[-1])), 'old_final': float(np.nanmean(acc[-1][:-1])), 'learn': float('nan'), 'forgetting': 0.0})
    else:
        res.update(summarize(acc))
        res['ti'] = summarize(acc_ti)
    return res


GRIDS = {'ewc': [{'lam_ewc': v} for v in (1e2, 1e3, 1e4)], 'si': [{'c_si': v} for v in (0.1, 1.0, 10.0)],
         'lwf': [{'a_lwf': v} for v in (0.5, 1.0, 2.0)], 'derpp': [{'a_der': a, 'b_der': b} for a, b in ((0.1, 0.5), (0.5, 0.5), (0.5, 1.0))]}
LRS = (0.01, 0.03, 0.1)


def tune(a, Xtr, ytr, tasks):
    """Sieć 99, 10% zbioru uczącego jako walidacja (prereg.md sek. 7.0)."""
    p = np.random.default_rng(99).permutation(len(ytr))
    nv = len(ytr) // 10
    va, tr = p[:nv], p[nv:]
    best, scores = None, []
    for lr in LRS:
        for extra in GRIDS.get(a.method, [{}]):
            hp = {'lr': lr, **extra}
            r = run(a.method, Xtr[tr], ytr[tr], Xtr[va], ytr[va], tasks, 99, hp)
            scores.append({'hp': hp, 'ACC': r['ACC']})
            if best is None or r['ACC'] > best['ACC']:
                best = scores[-1]
            print(a.method, hp, round(r['ACC'], 3), flush=True)
    return best, scores


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dataset', default='cifar100f', choices=['cifar10f', 'cifar100f'])
    ap.add_argument('--tasks', type=int, default=10)
    ap.add_argument('--method', choices=METHODS, required=True)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--hp', default='{}', help='JSON z nadpisaniami DEFAULTS')
    ap.add_argument('--out-sub', default='e40')
    ap.add_argument('--tune', action='store_true')
    a = ap.parse_args()
    torch.set_num_threads(1)
    t0 = time.time()
    Xtr, ytr, Xte, yte = load(a.dataset)
    tasks = task_split(ytr, a.tasks)
    os.makedirs(os.path.join(RES, a.out_sub), exist_ok=True)
    hp_path = os.path.join(RES, a.out_sub, 'hparams.json')
    key = f'{a.dataset}_T{a.tasks}_{a.method}'
    if a.tune:
        from run_hidden import update_json
        best, scores = tune(a, Xtr, ytr, tasks)
        update_json(hp_path, key, {'best': best, 'scores': scores})
        return
    hp = json.load(open(hp_path))[key]['best']['hp'] if os.path.exists(hp_path) and key in json.load(open(hp_path)) else {}
    r = run(a.method, Xtr, ytr, Xte, yte, tasks, a.seed, {**hp, **json.loads(a.hp)})
    r.update({'dataset': a.dataset, 'n_tasks': a.tasks, 'method': a.method, 'seed': a.seed, 'elapsed_s': time.time() - t0})
    os.makedirs(os.path.join(RES, a.out_sub), exist_ok=True)
    fn = os.path.join(RES, a.out_sub, f'{a.dataset}_T{a.tasks}_{a.method}_s{a.seed}.json')
    json.dump(r, open(fn, 'w'))
    print(f"{a.dataset} T{a.tasks} {a.method} s{a.seed}: ACC {r['ACC']:.3f} old {r['old_final']:.3f} learn {r['learn']:.3f} "
          f"forg {r['forgetting']:.3f} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == '__main__':
    main()
