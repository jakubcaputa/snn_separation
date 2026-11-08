"""
E3.14 — sterowanie rzadkością w sieci głębokiej uczonej backpropem (prereg.md sek. 6o; zapisane przed uruchomieniem).

MLP: wejście → D warstw ukrytych po H jednostek (ReLU + k-WTA: zostaje k największych aktywacji) → 10 wyjść;
SGD, batch 32, jedna epoka na zadanie, Split-MNIST class-incremental. Dwie funkcje straty — odpowiednik podziału
z E3.5: `ce` (pełna entropia krzyżowa, obniża wyjścia klas nieobecnych = „z osłabianiem”) i `masked`
(entropia tylko po klasach obecnych w batchu, wyjścia innych klas nietknięte = „bez osłabiania”).
Warunki: mod/inv + stałe f o ich średnich + matched_inv_evalrest (A2); fixed, rec, rec_always, rec_rand (A3);
odniesienia: relu (bez k-WTA), ewc (fixed + EWC, λ strojone na sieci 99).
Fazy: --phase prep (lr: MNIST statycznie, walidacja; a, b regulatora; λ — wszystko sieć 99) → --phase run.
Wyjście: results/e314/{hparams.json, {loss}_D{D}_H{H}_s{seed}_o{order}.json}
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time

import numpy as np
import torch
import torch.nn.functional as F

from learning import Controller
from run_hidden import update_json
from run_knobs import BETA, F_C, F_DENSE, F_GRID, F_SPARSE, TAU_U, nearest_f
from run_split import RES
from tasks import TASKS, load_dataset, task_stream

OUT = os.path.join(RES, 'e314')
LRS = [0.01, 0.03, 0.1, 0.3]
LAMBDAS = [10.0, 100.0, 1000.0, 10000.0]
BATCH, TAU_B, N_FISHER = 32, 50.0 / 32, 1000
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'


class Net(torch.nn.Module):
    def __init__(self, n_in, H, D, seed, dense=False):
        super().__init__()
        torch.manual_seed(seed)
        sizes = [n_in] + [H] * D
        self.hidden = torch.nn.ModuleList(torch.nn.Linear(a, b) for a, b in zip(sizes[:-1], sizes[1:]))
        self.out = torch.nn.Linear(H, 10)
        self.H, self.dense = H, dense

    def forward(self, x, f=F_C, n=0.0, usage=None, perm=None, track=None):
        k = max(1, int(round(f * self.H)))
        for j, lay in enumerate(self.hidden):
            h = F.relu(lay(x))
            if not self.dense:
                score = h.detach()
                if usage is not None and n > 0:
                    fresh = 1.0 - usage[j] / usage[j].max().clamp_min(1e-9)
                    if perm is not None:
                        fresh = fresh[perm[j]]
                    score = score + n * BETA * score.std(1, keepdim=True) * fresh
                mask = torch.zeros_like(h).scatter_(1, score.topk(k, 1).indices, 1.0)
                if track is not None:
                    track[j] += (mask.mean(0) - track[j]) * (h.shape[0] / TAU_U)
                h = h * mask
            x = h
        return self.out(x)


def loss_fn(logits, y, loss):
    if loss == 'ce':
        return F.cross_entropy(logits, y)
    present = torch.unique(y)
    remap = torch.full((10,), -1, device=y.device)
    remap[present] = torch.arange(len(present), device=y.device)
    return F.cross_entropy(logits[:, present], remap[y])


def novelty(logits):
    p = F.softmax(logits.detach(), 1).topk(2, 1).values
    return float((1.0 - (p[:, 0] - p[:, 1])).mean())


class D:
    def __init__(self, name='mnist'):
        Xtr, self.ytr, Xte, self.yte = load_dataset(name)
        self.Xtr = torch.from_numpy(Xtr).to(DEV)
        self.Xte = torch.from_numpy(Xte).to(DEV)
        self.ytr_t = torch.from_numpy(self.ytr).to(DEV)
        self.yte_t = torch.from_numpy(self.yte).to(DEV)
        self.test_task = [torch.from_numpy(np.where(np.isin(self.yte, t))[0]).to(DEV) for t in TASKS]


def scores(net, X, f):
    net.eval()
    with torch.no_grad():
        out = torch.cat([net(X[i:i + 1000], f) for i in range(0, len(X), 1000)])
    net.train()
    return out


def fisher(net, d, seq, f):
    F_diag = [torch.zeros_like(p) for p in net.parameters()]
    ids = seq[:N_FISHER]
    for i in range(0, len(ids), 50):
        b = torch.from_numpy(ids[i:i + 50]).to(DEV)
        net.zero_grad()
        F.cross_entropy(net(d.Xtr[b], f), d.ytr_t[b]).backward()
        for fd, p in zip(F_diag, net.parameters()):
            fd += p.grad.detach() ** 2
    return [fd / max(1, len(ids) // 50) for fd in F_diag]


def train(d, a, lr, seed, stream, mode='fixed', ctrl=None, f_fixed=F_C, eval_f=None, lam=0.0, dense=False, trace=None, wa=False):
    net = Net(d.Xtr.shape[1], a.H, a.D, seed, dense).to(DEV)
    opt = torch.optim.SGD(net.parameters(), lr=lr)
    rec = mode in ('rec', 'rec_always', 'rec_rand')
    usage = [torch.zeros(a.H, device=DEV) for _ in range(a.D)]
    g = torch.Generator(device='cpu').manual_seed(5000 + seed)
    perm = [torch.randperm(a.H, generator=g).to(DEV) for _ in range(a.D)] if mode == 'rec_rand' else None
    acc = np.full((len(TASKS), len(TASKS)), np.nan)
    ewc, fs = [], []
    ev = eval_f if eval_f is not None else f_fixed
    for t, seq in stream:
        for i in range(0, len(seq), BATCH):
            b = torch.from_numpy(seq[i:i + BATCH]).to(DEV)
            f = float(F_GRID[ctrl.level()]) if (mode == 'kwta' and ctrl is not None) else f_fixed
            n = 1.0 if mode == 'rec_always' else (ctrl.n() if rec and ctrl is not None else 0.0)
            logits = net(d.Xtr[b], f, n, usage if rec else None, perm, usage)
            loss = loss_fn(logits, d.ytr_t[b], a.loss)
            for fd, p0 in ewc:
                loss = loss + 0.5 * lam * sum((x * (p - q) ** 2).sum() for x, p, q in zip(fd, net.parameters(), p0))
            opt.zero_grad()
            loss.backward()
            opt.step()
            if ctrl is not None:
                ctrl.Nbar += (novelty(logits) - ctrl.Nbar) / TAU_B
                if trace is not None:
                    trace.append(ctrl.Nbar)
            fs.append(f)
        if wa and t > 0:                # E3.16 (prereg.md sek. 6r): weight aligning, Zhao i in. 2020
            with torch.no_grad():
                n = net.out.weight.norm(dim=1)
                old = [c for j in range(t) for c in TASKS[j]]
                new = list(TASKS[t])
                net.out.weight[new] *= n[old].mean() / n[new].mean().clamp_min(1e-9)
        if lam > 0:
            ewc.append((fisher(net, d, seq, f_fixed), [p.detach().clone() for p in net.parameters()]))
        pred = scores(net, d.Xte, ev).argmax(1)
        acc[t, :t + 1] = [float((pred[ix] == d.yte_t[ix]).float().mean()) for ix in d.test_task][:t + 1]
    S = scores(net, d.Xte, ev)
    pairs = torch.tensor(TASKS, device=DEV)
    within = [float((pairs[j][S[ix][:, pairs[j]].argmax(1)] == d.yte_t[ix]).float().mean()) for j, ix in enumerate(d.test_task[:-1])]
    T = len(TASKS) - 1
    return {'ACC': float(np.nanmean(acc[T])), 'BWT': float(np.mean([acc[T, j] - acc[j, j] for j in range(T)])),
            'acc_within_old': float(np.mean(within)), 'mean_f': float(np.mean(fs)), 'acc': acc.tolist()}


def phase_prep(a, d):
    key = f'{a.loss}_D{a.D}_H{a.H}'
    hp_path = os.path.join(RES, a.hp_sub, 'hparams.json')
    if os.path.exists(hp_path) and key in json.load(open(hp_path)):
        print(key, 'już policzone', flush=True)
        return
    n_fit = len(d.Xtr) - 10_000
    order = np.random.default_rng(99).permutation(n_fit)
    val = {}
    for lr in LRS:
        net = Net(d.Xtr.shape[1], a.H, a.D, 99).to(DEV)
        opt = torch.optim.SGD(net.parameters(), lr=lr)
        for i in range(0, n_fit, BATCH):
            b = torch.from_numpy(order[i:i + BATCH]).to(DEV)
            l = F.cross_entropy(net(d.Xtr[b]), d.ytr_t[b])
            opt.zero_grad()
            l.backward()
            opt.step()
        val[lr] = float((scores(net, d.Xtr[n_fit:], F_C).argmax(1) == d.ytr_t[n_fit:]).float().mean())
    lr = max(val, key=val.get)
    stream = task_stream(d.ytr, 99)
    ctrl, tr = Controller(F_GRID, F_C, F_C, signal='unc', tau=50.0, a=0.0, b=1.0), []
    train(d, a, lr, 99, stream, 'fixed', ctrl, trace=tr)
    nb = np.array(tr[20:])
    ab = {'a': float(np.percentile(nb, 5)), 'b': float(np.percentile(nb, 95))}
    lam_acc = {l: train(d, a, lr, 99, stream, 'fixed', lam=l)['ACC'] for l in LAMBDAS}
    lam = max(lam_acc, key=lam_acc.get)
    update_json(hp_path, key, {'lr': lr, 'val_acc': val, 'pilot': ab, 'lam': lam, 'lam_acc': lam_acc})
    print(key, 'lr', lr, val, ab, 'lam', lam, lam_acc, flush=True)


def phase_run(a, d):
    t0 = time.time()
    key = f'{a.loss}_D{a.D}_H{a.H}'
    h = json.load(open(os.path.join(RES, a.hp_sub, 'hparams.json')))[key]
    seed = 1000 * a.seed + a.order_seed
    stream = task_stream(d.ytr, seed)
    mk = lambda fr, fn: Controller(F_GRID, fr, fn, signal='unc', tau=50.0, a=h['pilot']['a'], b=h['pilot']['b'])
    T = lambda **k: train(d, a, h['lr'], seed, stream, **k)
    r = {'fixed': T(), 'relu': T(dense=True), 'ewc': T(lam=h['lam'])}
    for name, (fr, fn) in (('mod', (F_DENSE, F_SPARSE)), ('inv', (F_SPARSE, F_DENSE))):
        r[name] = T(mode='kwta', ctrl=mk(fr, fn), eval_f=fr)
        fm = nearest_f(r[name]['mean_f'])
        r[f'matched_{name}'] = T(f_fixed=fm, eval_f=fm)
        if name == 'inv':
            r['matched_inv_evalrest'] = T(f_fixed=fm, eval_f=fr)
    for mode in ('rec', 'rec_always', 'rec_rand'):
        r[mode] = T(mode=mode, ctrl=mk(F_C, F_C))
    print(f"  {key} s{a.seed}o{a.order_seed} fixed {r['fixed']['ACC']:.3f}/{r['fixed']['BWT']:+.3f} ewc {r['ewc']['ACC']:.3f} "
          f"Δ(+1) {r['mod']['BWT'] - r['matched_mod']['BWT']:+.3f} Δ(−1) {r['inv']['BWT'] - r['matched_inv']['BWT']:+.3f} "
          f"rec−fixed {r['rec']['BWT'] - r['fixed']['BWT']:+.3f}", flush=True)
    os.makedirs(os.path.join(RES, a.out_sub), exist_ok=True)
    fn = os.path.join(RES, a.out_sub, f'{key}_s{a.seed}_o{a.order_seed}.json')
    json.dump({'dataset': a.dataset, 'loss': a.loss, 'D': a.D, 'H': a.H, 'seed': a.seed, 'order_seed': a.order_seed,
               'hp': h, 'results': r, 'elapsed_s': time.time() - t0}, open(fn, 'w'))
    print('saved', fn, f'{time.time() - t0:.0f}s', flush=True)


def phase_wa(a, d):
    t0 = time.time()
    key = f'{a.loss}_D{a.D}_H{a.H}'
    h = json.load(open(os.path.join(RES, a.hp_sub, 'hparams.json')))[key]
    seed = 1000 * a.seed + a.order_seed
    stream = task_stream(d.ytr, seed)
    mk = lambda: Controller(F_GRID, F_DENSE, F_SPARSE, signal='unc', tau=50.0, a=h['pilot']['a'], b=h['pilot']['b'])
    T = lambda **k: train(d, a, h['lr'], seed, stream, **k)
    r = {}
    for wa in (False, True):
        s = '_wa' if wa else ''
        r[f'mod{s}'] = T(mode='kwta', ctrl=mk(), eval_f=F_DENSE, wa=wa)
        fm = nearest_f(r[f'mod{s}']['mean_f'])
        r[f'matched_mod{s}'] = T(f_fixed=fm, eval_f=fm, wa=wa)
        r[f'fixed{s}'] = T(wa=wa)
        r[f'relu{s}'] = T(dense=True, wa=wa)
    print(f"  {key} s{a.seed}o{a.order_seed} ACC stałe {r['matched_mod']['ACC']:.3f} rzadziej {r['mod']['ACC']:.3f} stałe+WA {r['matched_mod_wa']['ACC']:.3f} "
          f"rzadziej+WA {r['mod_wa']['ACC']:.3f} relu+WA {r['relu_wa']['ACC']:.3f}", flush=True)
    os.makedirs(os.path.join(RES, a.out_sub), exist_ok=True)
    fn = os.path.join(RES, a.out_sub, f'{key}_s{a.seed}_o{a.order_seed}.json')
    json.dump({'dataset': a.dataset, 'loss': a.loss, 'D': a.D, 'H': a.H, 'seed': a.seed, 'order_seed': a.order_seed,
               'hp': h, 'results': r, 'elapsed_s': time.time() - t0}, open(fn, 'w'))
    print('saved', fn, f'{time.time() - t0:.0f}s', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['prep', 'run', 'wa'], required=True)
    ap.add_argument('--loss', choices=['ce', 'masked'], required=True)
    ap.add_argument('--D', type=int, default=2)
    ap.add_argument('--H', type=int, default=2000)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--order-seed', type=int, default=0)
    ap.add_argument('--dataset', choices=['mnist', 'fashion', 'cifar10f'], default='mnist')
    ap.add_argument('--out-sub', default='e314')
    ap.add_argument('--hp-sub', default='e314', help='katalog hparams (prereg.md sek. 6q: e314_cifar10f)')
    a = ap.parse_args()
    torch.set_num_threads(1)
    os.makedirs(os.path.join(RES, a.hp_sub), exist_ok=True)
    d = D(a.dataset)
    {'prep': phase_prep, 'run': phase_run, 'wa': phase_wa}[a.phase](a, d)


if __name__ == '__main__':
    main()
