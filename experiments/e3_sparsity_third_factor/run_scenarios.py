"""
E3.17 — sterowanie rzadkością w innych scenariuszach uczenia ciągłego i przełączanie podsieci nowością
(prereg.md sek. 6s; zapisane przed uruchomieniem, 2026-11-05).

Scenariusze: split_ce (task-IL: miara w obrębie pary), split_masked (class-IL), parity (domain-IL, 2 wyjścia), permuted
(domain-IL, 5 permutacji). MLP z k-WTA, SGD, batch 32. Warunki: fixed, relu, ewc, mod/inv + matched + matched_evalrest,
rec + kontrole, ctx_n (nowość otwiera nową podsieć), ctx_rand, ctx_o, xdg.
Fazy: --phase prep (sieć 99) → --phase run.  Wyjście: results/e317[_...]/{hparams.json, {scen}_D{D}_H{H}_s{seed}_o{order}.json}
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

from analyze import split_acc
from learning import Controller
from run_deep import BATCH, DEV, LAMBDAS, N_FISHER, TAU_B, loss_fn, novelty
from run_hidden import update_json
from run_knobs import BETA, F_C, F_DENSE, F_GRID, F_SPARSE, TAU_U, nearest_f
from run_split import RES
from tasks import TASKS, load_dataset, task_stream

LRS = [0.03, 0.1, 0.3, 1.0]
GATE_FRAC, MAX_CTX, MIN_GAP, PERM_N = 0.25, 10, 2000, 20000
ALL = ('fixed', 'relu', 'ewc', 'mod', 'matched_mod', 'matched_mod_evalrest', 'inv', 'matched_inv', 'matched_inv_evalrest',
       'rec', 'rec_always', 'rec_rand', 'ctx_n', 'ctx_rand', 'ctx_o', 'xdg')


class Tasks:
    """Zadania scenariusza: (id, indeksy uczące); test per zadanie; permutacje; etykiety."""

    def __init__(self, scen, ds):
        Xtr, ytr, Xte, yte = load_dataset(ds)
        self.scen, self.n_in = scen, Xtr.shape[1]
        self.Xtr, self.Xte = torch.from_numpy(Xtr).to(DEV), torch.from_numpy(Xte).to(DEV)
        self.ytr_np, self.yte_np = ytr, yte
        lab = (lambda y: y % 2) if scen == 'parity' else (lambda y: y)
        self.n_out = 2 if scen == 'parity' else 10
        self.ytr, self.yte = torch.from_numpy(lab(ytr)).to(DEV), torch.from_numpy(lab(yte)).to(DEV)
        self.n_tasks = len(TASKS)
        if scen == 'permuted':
            g = np.random.default_rng(777)
            self.perms = [None] + [torch.from_numpy(g.permutation(self.n_in)).to(DEV) for _ in range(self.n_tasks - 1)]
            self.test_ids = [torch.arange(len(yte), device=DEV)] * self.n_tasks
        else:
            self.perms = [None] * self.n_tasks
            self.test_ids = [torch.from_numpy(np.where(np.isin(yte, t))[0]).to(DEV) for t in TASKS]

    def stream(self, seed):
        if self.scen == 'permuted':
            g = np.random.default_rng(seed)
            return [(t, g.permutation(len(self.ytr_np))[:PERM_N]) for t in range(self.n_tasks)]
        return task_stream(self.ytr_np, seed)

    def x(self, X, t):
        return X if self.perms[t] is None else X[:, self.perms[t]]


class Net(torch.nn.Module):
    def __init__(self, n_in, n_out, H, D, seed, dense=False):
        super().__init__()
        torch.manual_seed(seed)
        sizes = [n_in] + [H] * D
        self.hidden = torch.nn.ModuleList(torch.nn.Linear(a, b) for a, b in zip(sizes[:-1], sizes[1:]))
        self.out = torch.nn.Linear(H, n_out)
        self.H, self.dense = H, dense

    def forward(self, x, f=F_C, n=0.0, usage=None, perm=None, track=None, gate=None):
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
                if gate is not None:
                    score = score * gate[j] - (1.0 - gate[j])     # poza podsiecią nigdy nie wygrywa
                mask = torch.zeros_like(h).scatter_(1, score.topk(k, 1).indices, 1.0)
                if track is not None:
                    track[j] += (mask.mean(0) - track[j]) * (h.shape[0] / TAU_U)
                h = h * mask
            x = h
        return self.out(x)


def new_gate(H, D, g, frac=GATE_FRAC):
    return [(torch.rand(H, generator=g) < frac).float().to(DEV) for _ in range(D)]


def logits_all(net, T, t, X, f, ctxs, task_id=None, test_rule='conf'):
    """Wyniki na zbiorze testowym; przy kontekstach: dla każdego obrazu kontekst o największej pewności."""
    net.eval()
    X = T.x(X, t)
    out = []
    with torch.no_grad():
        for i in range(0, len(X), 1000):
            b = X[i:i + 1000]
            if not ctxs:
                out.append(net(b, f))
            elif task_id is not None:
                out.append(net(b, f, gate=ctxs[min(task_id, len(ctxs) - 1)]))
            else:
                L = torch.stack([net(b, f, gate=c) for c in ctxs])
                if test_rule == 'ens':
                    out.append(F.softmax(L, 2).mean(0))
                else:
                    conf = F.softmax(L, 2).max(2).values
                    out.append(L[conf.argmax(0), torch.arange(len(b), device=DEV)])
    net.train()
    return torch.cat(out)


def evaluate(net, T, f, ctxs, oracle, upto, test_rule='conf'):
    row = np.full(T.n_tasks, np.nan)
    within = np.full(T.n_tasks, np.nan)
    pairs = torch.tensor(TASKS, device=DEV)
    for j in range(upto + 1):
        ix = T.test_ids[j]
        L = logits_all(net, T, j, T.Xte[ix], f, ctxs, j if oracle else None, test_rule)
        row[j] = float((L.argmax(1) == T.yte[ix]).float().mean())
        if T.scen.startswith('split'):
            within[j] = float((pairs[j][L[:, pairs[j]].argmax(1)] == T.yte[ix]).float().mean())
    return row, within


def train(T, a, lr, seed, stream, mode='fixed', ctrl=None, f_fixed=F_C, eval_f=None, lam=0.0, dense=False, trace=None, switch_at=None,
          frac=GATE_FRAC, max_ctx=MAX_CTX, min_gap=MIN_GAP, test_rule='conf', detector='n', theta=None, conf_trace=None, er=0):
    net = Net(T.n_in, T.n_out, a.H, a.D, seed, dense).to(DEV)
    opt = torch.optim.SGD(net.parameters(), lr=lr)
    rec = mode in ('rec', 'rec_always', 'rec_rand')
    usage = [torch.zeros(a.H, device=DEV) for _ in range(a.D)]
    g = torch.Generator().manual_seed(5000 + seed)
    perm = [torch.randperm(a.H, generator=g).to(DEV) for _ in range(a.D)] if mode == 'rec_rand' else None
    use_ctx = mode in ('ctx_n', 'ctx_rand', 'ctx_o', 'xdg')
    ctxs = [new_gate(a.H, a.D, g, frac)] if use_ctx else []
    active, l_m, l_v = 0, None, 1.0
    buf = {'x': torch.zeros(er, T.n_in, device=DEV), 'y': torch.zeros(er, dtype=torch.long, device=DEV),
           'c': torch.zeros(er, dtype=torch.long, device=DEV)} if er else None
    n_er, rg = 0, np.random.default_rng(3000 + seed)
    loss_kind = 'masked' if T.scen == 'split_masked' else 'ce'
    n_t = T.n_tasks
    acc, acc_w = np.full((n_t, n_t), np.nan), np.full((n_t, n_t), np.nan)
    ewc, fs, seen, last_sw, prev_n, sw = [], [], 0, 0, 1.0, []
    ev = eval_f if eval_f is not None else f_fixed
    for t, seq in stream:
        if mode in ('ctx_o', 'xdg') and t > 0:
            ctxs.append(new_gate(a.H, a.D, g, frac))
            active = len(ctxs) - 1
        for i in range(0, len(seq), BATCH):
            b = torch.from_numpy(seq[i:i + BATCH]).to(DEV)
            f = float(F_GRID[ctrl.level()]) if (mode == 'kwta' and ctrl is not None) else f_fixed
            n = 1.0 if mode == 'rec_always' else (ctrl.n() if rec and ctrl is not None else 0.0)
            hold = detector == 'inf_hold' and sw and seen - last_sw < min_gap     # świeża podsieć: najpierw się uczy (prereg.md sek. 6v)
            if mode == 'ctx_n' and detector in ('inf', 'inf_hold') and not hold:       # „oddzielaj, gdy nowe; uzupełniaj, gdy znane”
                with torch.no_grad():
                    conf = torch.stack([F.softmax(net(T.x(T.Xtr[b], t), f, gate=c), 1).max(1).values.mean() for c in ctxs])
                active = int(conf.argmax())
                if float(conf[active]) < theta and seen - last_sw >= min_gap and len(ctxs) < max_ctx and seen > 0:
                    ctxs.append(new_gate(a.H, a.D, g, frac))
                    active = len(ctxs) - 1
                    last_sw = seen
                    sw.append(seen)
            logits = net(T.x(T.Xtr[b], t), f, n, usage if rec else None, perm, usage, ctxs[active] if use_ctx else None)
            loss = loss_fn(logits, T.ytr[b], loss_kind)
            if er and n_er > 0:                             # ER: przykład wraca przez podsieć, w której go zapisano
                ids = torch.from_numpy(rg.integers(0, min(n_er, er), BATCH)).to(DEV)
                for c in (buf['c'][ids].unique() if use_ctx else [None]):
                    sel = ids if c is None else ids[buf['c'][ids] == c]
                    gate = ctxs[int(c)] if c is not None else None
                    loss = loss + F.cross_entropy(net(buf['x'][sel], f, gate=gate), buf['y'][sel]) * (len(sel) / BATCH)
            for fd, p0 in ewc:
                loss = loss + 0.5 * lam * sum((x * (p - q) ** 2).sum() for x, p, q in zip(fd, net.parameters(), p0))
            opt.zero_grad()
            loss.backward()
            opt.step()
            seen += len(b)
            if er:                                          # zbiornik: bez wiedzy o granicach zadań
                xs = T.x(T.Xtr[b], t).detach()
                for q in range(len(b)):
                    j = n_er if n_er < er else int(rg.integers(0, n_er + 1))
                    if j < er:
                        buf['x'][j], buf['y'][j], buf['c'][j] = xs[q], T.ytr[b][q], active
                    n_er += 1
            if ctrl is not None:
                ctrl.Nbar += (novelty(logits) - ctrl.Nbar) / TAU_B
                if trace is not None:
                    trace.append(ctrl.Nbar)
            if conf_trace is not None and seen > 1000:
                conf_trace.append(float(F.softmax(logits.detach(), 1).max(1).values.mean()))
            if mode == 'ctx_n' and detector == 'n':
                cur = ctrl.n()
                if prev_n <= 0.5 < cur and seen - last_sw >= min_gap and len(ctxs) < max_ctx:
                    ctxs.append(new_gate(a.H, a.D, g, frac))
                    active = len(ctxs) - 1
                    last_sw = seen
                    sw.append(seen)
                prev_n = cur
            if mode == 'ctx_n' and detector == 'loss':
                lv = float(loss.detach())
                if l_m is None:
                    l_m = lv
                z = (lv - l_m) / max(math.sqrt(l_v), 1e-6)
                if seen > 1000 and z > 3.0 and seen - last_sw >= min_gap and len(ctxs) < max_ctx:
                    ctxs.append(new_gate(a.H, a.D, g, frac))
                    active = len(ctxs) - 1
                    last_sw = seen
                    sw.append(seen)
                l_m += (lv - l_m) / 50.0
                l_v += ((lv - l_m) ** 2 - l_v) / 50.0
            if mode == 'ctx_rand' and switch_at and seen >= switch_at[0]:
                switch_at.pop(0)
                ctxs.append(new_gate(a.H, a.D, g, frac))
                active = len(ctxs) - 1
            fs.append(f)
        if lam > 0:
            F_d = [torch.zeros_like(p) for p in net.parameters()]
            ids = seq[:N_FISHER]
            for i in range(0, len(ids), 50):
                bb = torch.from_numpy(ids[i:i + 50]).to(DEV)
                net.zero_grad()
                F.cross_entropy(net(T.x(T.Xtr[bb], t), f_fixed), T.ytr[bb]).backward()
                for fd, p in zip(F_d, net.parameters()):
                    fd += p.grad.detach() ** 2
            ewc.append(([fd / max(1, len(ids) // 50) for fd in F_d], [p.detach().clone() for p in net.parameters()]))
        acc[t], acc_w[t] = evaluate(net, T, ev, ctxs, mode == 'xdg', t, test_rule)
    res = {'acc': acc.tolist(), 'acc_within': acc_w.tolist(), 'mean_f': float(np.mean(fs)), 'n_ctx': len(ctxs), 'switches': sw, 'n_seen': seen}
    primary = acc_w if T.scen == 'split_ce' else acc
    res.update(split_acc(primary))
    return res


def phase_prep(a, T):
    key = f'{a.scen}_D{a.D}_H{a.H}'
    path = os.path.join(RES, a.hp_sub, 'hparams.json')
    if os.path.exists(path) and key in json.load(open(path)):
        print(key, 'już policzone', flush=True)
        return
    stream = T.stream(99)
    acc_lr = {lr: train(T, a, lr, 99, stream)['ACC'] for lr in LRS}      # sieć 99: ten sam scenariusz, tylko strojenie
    lr = max(acc_lr, key=acc_lr.get)
    ctrl, tr = Controller(F_GRID, F_C, F_C, signal='unc', tau=50.0, a=0.0, b=1.0), []
    train(T, a, lr, 99, stream, 'fixed', ctrl, trace=tr)
    nb = np.array(tr[20:])
    ab = {'a': float(np.percentile(nb, 5)), 'b': float(np.percentile(nb, 95))}
    lam_acc = {l: train(T, a, lr, 99, stream, lam=l)['ACC'] for l in LAMBDAS}
    lam = max(lam_acc, key=lam_acc.get)
    update_json(path, key, {'lr': lr, 'acc_lr': acc_lr, 'pilot': ab, 'lam': lam, 'lam_acc': lam_acc})
    print(key, 'lr', lr, acc_lr, ab, 'lam', lam, flush=True)


def phase_run(a, T):
    t0 = time.time()
    key = f'{a.scen}_D{a.D}_H{a.H}'
    h = json.load(open(os.path.join(RES, a.hp_sub, 'hparams.json')))[a.hp_key or key]
    seed = 1000 * a.seed + a.order_seed
    stream = T.stream(seed)
    conds = a.conds.split(',') if a.conds else list(ALL)
    mk = lambda fr, fn: Controller(F_GRID, fr, fn, signal='unc', tau=50.0, a=h['pilot']['a'], b=h['pilot']['b'])
    Tr = lambda **k: train(T, a, h['lr'], seed, stream, frac=a.frac, **k)
    r = {}
    if 'fixed' in conds: r['fixed'] = Tr()
    if 'relu' in conds: r['relu'] = Tr(dense=True)
    if 'ewc' in conds: r['ewc'] = Tr(lam=h['lam'])
    for name, fr, fn in (('mod', F_DENSE, F_SPARSE), ('inv', F_SPARSE, F_DENSE)):
        if name in conds:
            r[name] = Tr(mode='kwta', ctrl=mk(fr, fn), eval_f=fr)
            fm = nearest_f(r[name]['mean_f'])
            if f'matched_{name}' in conds: r[f'matched_{name}'] = Tr(f_fixed=fm, eval_f=fm)
            if f'matched_{name}_evalrest' in conds: r[f'matched_{name}_evalrest'] = Tr(f_fixed=fm, eval_f=fr)
    for mode in ('rec', 'rec_always', 'rec_rand'):
        if mode in conds: r[mode] = Tr(mode=mode, ctrl=mk(F_C, F_C))
    if 'ctx_n' in conds:
        r['ctx_n'] = Tr(mode='ctx_n', ctrl=mk(F_C, F_C))
        if 'ctx_rand' in conds:
            g = np.random.default_rng(9000 + seed)
            at = sorted(g.integers(0, r['ctx_n']['n_seen'], len(r['ctx_n']['switches'])).tolist())
            r['ctx_rand'] = Tr(mode='ctx_rand', switch_at=at)
    if 'ctx_o' in conds: r['ctx_o'] = Tr(mode='ctx_o')
    if 'er200' in conds: r['er200'] = Tr(dense=True, er=200)
    if 'er1000' in conds: r['er1000'] = Tr(dense=True, er=1000)
    if 'er1000_kwta' in conds: r['er1000_kwta'] = Tr(er=1000)
    if 'ctx_er' in conds: r['ctx_er'] = Tr(mode='ctx_n', ctrl=mk(F_C, F_C), er=1000)
    if 'xdg' in conds: r['xdg'] = Tr(mode='xdg')
    get = lambda c, k: r[c][k] if c in r else float('nan')
    print(f"  {key} s{a.seed}o{a.order_seed} fixed {get('fixed', 'old_final'):.3f}/{get('fixed', 'ACC'):.3f} mod {get('mod', 'old_final'):.3f}/{get('mod', 'ACC'):.3f} "
          f"inv {get('inv', 'old_final'):.3f}/{get('inv', 'ACC'):.3f} ctx_n {get('ctx_n', 'old_final'):.3f}/{get('ctx_n', 'ACC'):.3f} (n={get('ctx_n', 'n_ctx')}) "
          f"xdg {get('xdg', 'old_final'):.3f}/{get('xdg', 'ACC'):.3f}", flush=True)
    os.makedirs(os.path.join(RES, a.out_sub), exist_ok=True)
    fn = os.path.join(RES, a.out_sub, f'{key}_s{a.seed}_o{a.order_seed}.json')
    json.dump({'dataset': a.dataset, 'scen': a.scen, 'D': a.D, 'H': a.H, 'seed': a.seed, 'order_seed': a.order_seed, 'hp': h,
               'results': r, 'elapsed_s': time.time() - t0}, open(fn, 'w'))
    print('saved', fn, f'{time.time() - t0:.0f}s', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['prep', 'run'], required=True)
    ap.add_argument('--scen', choices=['split_ce', 'split_masked', 'parity', 'permuted'], required=True)
    ap.add_argument('--D', type=int, default=2)
    ap.add_argument('--H', type=int, default=2000)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--order-seed', type=int, default=0)
    ap.add_argument('--dataset', choices=['mnist', 'fashion', 'cifar10f'], default='mnist')
    ap.add_argument('--out-sub', default='e317')
    ap.add_argument('--hp-sub', default='e317')
    ap.add_argument('--hp-key', default=None, help='inny klucz hiperparametrów (kontrola oceny: masked_D1_H2000 z e314)')
    ap.add_argument('--conds', default=None, help='podzbiór warunków, po przecinku')
    ap.add_argument('--frac', type=float, default=GATE_FRAC, help='E3.19c: udział jednostek w podsieci')
    a = ap.parse_args()
    torch.set_num_threads(1)
    os.makedirs(os.path.join(RES, a.hp_sub), exist_ok=True)
    T = Tasks(a.scen, a.dataset)
    {'prep': phase_prep, 'run': phase_run}[a.phase](a, T)


if __name__ == '__main__':
    main()
