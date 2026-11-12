"""
E4.1 — zasada kierunku na większej skali: Split-CIFAR-100 (prereg.md sek. 7.1; zapisane przed uruchomieniem).

Pytanie: czy kierunek korzystnego sterowania rzadkością sygnałem nowości zależy od reguły czytnika także na 100 klasach
(E3.5/E3.18 na Split-MNIST: bez osłabiania → „rzadziej przy nowości”, z osłabianiem → „gęściej”).

Dwie rodziny (dane, kolejność klas, miary jak w E4.0 / cl_bench.py; ocena class-IL po klasach już widzianych):
  --family local : stały kod k-WTA (N jednostek, każda sumuje 30 losowych cech), czytnik lokalny jednym przejściem
                   rgate (bez osłabiania) albo delta (z osłabianiem); `learning.Readout` z n_out = 100.
  --family deep  : MLP 512 → H (ReLU + k-WTA) → 100, SGD, 5 epok na zadanie; strata `masked` (CE po klasach bieżącego
                   zadania — bez osłabiania starych wyjść) albo `seen` (CE po wszystkich widzianych — z osłabianiem).
Sterowanie: regulator niepewności (`learning.Controller`); dawka g: f_spocz = F_C·r^(g/2), f_nowość = F_C·r^(−g/2), r = 4
(g = +1: nowość → rzadziej). Warunki: fixed (f = F_C), dla g ∈ {−1, −0.5, +0.5, +1}: ctrl_g (ocena przy f_spocz),
matched_g (stałe f = średnia z ctrl_g, ocena przy niej), evalrest_g (to samo stałe f, ocena przy f_spocz); deep: także relu.
Fazy: --phase tune (η / lr i a, b regulatora; sieć 99, 10% walidacji) → --phase run (sieci 0–9 × kolejności 0, 1).
Wyjście: results/e41/{hparams.json, {family}_{rule}_T{T}_s{seed}_o{order}.json}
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

from cl_bench import load, masked_ce, summarize
from learning import Controller, Readout
from run_hidden import update_json
from run_knobs import F_C, F_GRID, nearest_f

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'results', 'e41')
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
R_SPAN = 4.0
DOSES = (-1.0, -0.5, 0.5, 1.0)
RULES = {'local': ('rgate', 'delta'), 'deep': ('masked', 'seen')}
ETAS = {'rgate': [0.01, 0.05, 0.2, 0.5], 'delta': [0.01, 0.05, 0.2]}
LRS = (0.01, 0.03, 0.1)
N_LOCAL, FAN_IN, H_DEEP, EPOCHS, BATCH, TAU_B = 5000, 30, 2000, 5, 32, 50.0 / 32
CHUNK = 2000


def f_pair(g):
    return F_C * R_SPAN ** (g / 2), F_C * R_SPAN ** (-g / 2)      # (spoczynek, nowość)


def task_split(n_cls, n_tasks, order):
    """order 0 = kolejność z E4.0 (ziarno 1993); order 1 = inna permutacja klas."""
    p = np.random.default_rng(1993 + order).permutation(n_cls)
    per = n_cls // n_tasks
    return [p[k * per:(k + 1) * per] for k in range(n_tasks)]


def stream_of(y, tasks, seed, epochs=1):
    g = np.random.default_rng(seed)
    return [(t, np.concatenate([g.permutation(np.where(np.isin(y, c))[0]) for _ in range(epochs)])) for t, c in enumerate(tasks)]


def kwta_np(D, f):
    k = max(1, int(round(f * D.shape[-1])))
    idx = np.argpartition(D, -k, axis=-1)[..., -k:]
    out = np.zeros(D.shape, np.float32)
    np.put_along_axis(out, idx, 1.0, axis=-1)
    return out


# ---------------------------------------------------------------- rodzina local
class Local:
    def __init__(self, Xtr, Xte, seed):
        g = np.random.default_rng(7000 + seed)
        n_in = Xtr.shape[1]
        self.M = np.zeros((n_in, N_LOCAL), np.float32)
        for j in range(N_LOCAL):
            self.M[g.choice(n_in, FAN_IN, replace=False), j] = 1.0
        self.Xtr, self.Xte = Xtr, Xte
        self.Dte = np.concatenate([Xte[i:i + CHUNK] @ self.M for i in range(0, len(Xte), CHUNK)])
        self._te = {}

    def test_idx(self, f):
        key = round(f, 6)
        if key not in self._te:
            k = max(1, int(round(f * N_LOCAL)))
            self._te[key] = np.concatenate([np.argpartition(self.Dte[i:i + CHUNK], -k, axis=1)[:, -k:].astype(np.int32)
                                            for i in range(0, len(self.Dte), CHUNK)])
        return self._te[key]

    def scores(self, W, f):
        idx = self.test_idx(f)
        return np.concatenate([W[idx[i:i + 500]].sum(1) for i in range(0, len(idx), 500)])


class SparseReadout(Readout):
    """`learning.Readout` (rgate, delta) dla kodu binarnego podanego indeksami k aktywnych jednostek. Ta sama matematyka
    i ta sama sekwencja losowań co Readout.step na wektorze 0/1 (sprawdzone: test_sparse_equiv), ale koszt O(k·n_out)."""

    def step_idx(self, idx, y):
        k = len(idx)
        if self.rule == 'rgate':
            c = 1.0 / math.sqrt(k)
            s = self.W[idx].sum(0) * c
            z = self.beta * s
            p = np.exp(z - z.max())
            p /= p.sum()
            if self.rng.random() < self.eps:
                win = int(self.rng.integers(self.n_out))
            else:
                win = int(self.rng.choice(self.n_out, p=p))
            R = 1.0 if win == y else -1.0
            if R > 0:
                col = self.W[:, win].copy()
                col[idx] += self.eta * c
                self.W[:, win] = col / max(float(np.linalg.norm(col)), 1e-9)
            return win, R, p
        if self.rule == 'delta':
            s = self.W[idx].sum(0)
            pred = int(np.argmax(s))
            R = 1.0 if pred == y else -1.0
            t = np.zeros(self.n_out, np.float32)
            t[y] = 1.0
            self.W[idx] += (self.eta / (k + 1e-6)) * (t - s)
            return pred, R, s
        raise ValueError(self.rule)


def test_sparse_equiv(rule, n=300, N=500, k=25):
    """Readout.step na wektorze 0/1 i SparseReadout.step_idx dają te same wagi."""
    g = np.random.default_rng(0)
    a, b = Readout(N, rule, 0.05, 3, n_out=100), SparseReadout(N, rule, 0.05, 3, n_out=100)
    for _ in range(n):
        idx = g.choice(N, k, replace=False)
        x = np.zeros(N, np.float32)
        x[idx] = 1.0
        y = int(g.integers(100))
        assert a.step(x, y)[0] == b.step_idx(idx, y)[0]
    return float(np.abs(a.W - b.W).max())


def train_local(L, ytr, yte, tasks, rule, eta, seed, ctrl=None, f_fixed=F_C, eval_f=None, trace=None, f_seq=None, keep_fs=False):
    ro = SparseReadout(N_LOCAL, rule, eta, seed, n_out=100)
    A = np.full((len(tasks), len(tasks)), np.nan)
    fs = []
    for t, seq in stream_of(ytr, tasks, 1000 + seed):
        for c0 in range(0, len(seq), CHUNK):
            ids = seq[c0:c0 + CHUNK]
            for d, i in zip(L.Xtr[ids] @ L.M, ids):
                f = float(f_seq[len(fs)]) if f_seq is not None else (float(F_GRID[ctrl.level()]) if ctrl is not None else f_fixed)
                kk = max(1, int(round(f * N_LOCAL)))
                _, R, s = ro.step_idx(np.argpartition(d, -kk)[-kk:], int(ytr[i]))
                if ctrl is not None:
                    ctrl.update(s, R)
                    if trace is not None:
                        trace.append(ctrl.Nbar)
                fs.append(f)
        A[t] = eval_cl(L.scores(ro.W, eval_f if eval_f is not None else f_fixed), yte, tasks, t)
    return {**summarize(A), 'mean_f': float(np.mean(fs)), 'acc': A.tolist(), **({'_fs': np.array(fs)} if keep_fs else {})}


def eval_cl(S, y, tasks, upto):
    seen = np.concatenate(tasks[:upto + 1])
    pred = seen[np.asarray(S)[:, seen].argmax(1)]
    out = np.full(len(tasks), np.nan)
    for j in range(upto + 1):
        m = np.isin(y, tasks[j])
        out[j] = float((pred[m] == y[m]).mean())
    return out


# ---------------------------------------------------------------- rodzina deep
class Net(torch.nn.Module):
    def __init__(self, n_in, seed, dense=False):
        super().__init__()
        torch.manual_seed(seed)
        self.hid = torch.nn.Linear(n_in, H_DEEP)
        self.out = torch.nn.Linear(H_DEEP, 100)
        self.dense = dense

    def forward(self, x, f):
        h = F.relu(self.hid(x))
        if not self.dense:
            k = max(1, int(round(f * H_DEEP)))
            h = h * torch.zeros_like(h).scatter_(1, h.topk(k, 1).indices, 1.0)
        return self.out(h)


def novelty(logits):
    p = F.softmax(logits.detach(), 1).topk(2, 1).values
    return float((1.0 - (p[:, 0] - p[:, 1])).mean())


def train_deep(Xtr, ytr, Xte, yte, tasks, loss, lr, seed, ctrl=None, f_fixed=F_C, eval_f=None, dense=False, trace=None, f_seq=None, keep_fs=False):
    net = Net(Xtr.shape[1], seed, dense).to(DEV)
    opt = torch.optim.SGD(net.parameters(), lr=lr)
    A = np.full((len(tasks), len(tasks)), np.nan)
    fs = []
    yte_np = yte.cpu().numpy()
    for t, seq in stream_of(ytr.cpu().numpy(), tasks, 1000 + seed, EPOCHS):
        allowed = tasks[t] if loss == 'masked' else np.concatenate(tasks[:t + 1])
        for b0 in range(0, len(seq), BATCH):
            b = torch.from_numpy(seq[b0:b0 + BATCH]).to(DEV)
            f = float(f_seq[len(fs)]) if f_seq is not None else (float(F_GRID[ctrl.level()]) if ctrl is not None else f_fixed)
            logits = net(Xtr[b], f)
            l = masked_ce(logits, ytr[b], allowed)
            opt.zero_grad()
            l.backward()
            opt.step()
            if ctrl is not None:
                ctrl.Nbar += (novelty(logits) - ctrl.Nbar) / TAU_B
                if trace is not None:
                    trace.append(ctrl.Nbar)
            fs.append(f)
        net.eval()
        with torch.no_grad():
            S = torch.cat([net(Xte[i:i + 2000], eval_f if eval_f is not None else f_fixed) for i in range(0, len(Xte), 2000)])
        net.train()
        A[t] = eval_cl(S.cpu().numpy(), yte_np, tasks, t)
    return {**summarize(A), 'mean_f': float(np.mean(fs)), 'acc': A.tolist(), **({'_fs': np.array(fs)} if keep_fs else {})}


# ---------------------------------------------------------------- fazy
def make_trainer(a, data, seed, tasks, hp):
    Xtr, ytr, Xte, yte = data
    if a.family == 'local':
        L = Local(Xtr, Xte, seed)
        return lambda **k: train_local(L, ytr, yte, tasks, a.rule, hp['eta'], seed, **k)
    T = [torch.from_numpy(v).to(DEV) for v in (Xtr, ytr, Xte, yte)]
    return lambda **k: train_deep(*T, tasks, a.rule, hp['lr'], seed, **k)


def phase_tune(a, data):
    Xtr, ytr, _, _ = data
    p = np.random.default_rng(99).permutation(len(ytr))
    nv = len(ytr) // 10
    va, tr = p[:nv], p[nv:]
    sub = (Xtr[tr], ytr[tr], Xtr[va], ytr[va])
    tasks = task_split(100, a.tasks, 0)
    grid = [{'eta': e} for e in ETAS[a.rule]] if a.family == 'local' else [{'lr': l} for l in LRS]
    scores = []
    for hp in grid:
        r = make_trainer(a, sub, 99, tasks, hp)()
        scores.append({'hp': hp, 'ACC': r['ACC'], 'learn': r['learn']})
        print(a.family, a.rule, hp, f"ACC {r['ACC']:.3f} learn {r['learn']:.3f}", flush=True)
    best = max(scores, key=lambda s: s['ACC'])
    tr_, ab = [], None
    ctrl = Controller(F_GRID, F_C, F_C, signal='unc', tau=50.0, a=0.0, b=1.0)
    make_trainer(a, sub, 99, tasks, best['hp'])(ctrl=ctrl, trace=tr_)
    nb = np.array(tr_[len(tr_) // 50:])
    ab = {'a': float(np.percentile(nb, 5)), 'b': float(np.percentile(nb, 95))}
    update_json(os.path.join(RES, 'hparams.json'), f'{a.family}_{a.rule}_T{a.tasks}', {'best': best, 'scores': scores, 'pilot': ab})
    print('best', best, 'pilot', ab, flush=True)


def phase_run(a, data):
    t0 = time.time()
    key = f'{a.family}_{a.rule}_T{a.tasks}'
    hps = json.load(open(os.path.join(RES, 'hparams.json')))
    h = hps.get(key) or hps[f'{a.family}_{a.rule}_T10']          # T20: hiperparametry z T10 (prereg.md sek. 7.1)
    hp, pil = h['best']['hp'], h['pilot']
    seed = 1000 * a.seed + a.order
    tasks = task_split(100, a.tasks, a.order)
    T = make_trainer(a, data, seed, tasks, hp)
    mk = lambda fr, fn: Controller(F_GRID, fr, fn, signal='unc', tau=50.0, a=pil['a'], b=pil['b'])
    r = {'fixed': T()}
    if a.family == 'deep':
        r['relu'] = T(dense=True)
    for g in DOSES:
        fr, fn = f_pair(g)
        r[f'ctrl_{g:+}'] = T(ctrl=mk(fr, fn), eval_f=fr)
        fm = nearest_f(r[f'ctrl_{g:+}']['mean_f'])
        r[f'matched_{g:+}'] = T(f_fixed=fm, eval_f=fm)
        r[f'evalrest_{g:+}'] = T(f_fixed=fm, eval_f=fr)
    d = {g: r[f'ctrl_{g:+}']['old_final'] - r[f'evalrest_{g:+}']['old_final'] for g in DOSES}
    print(f"  {key} s{a.seed}o{a.order} fixed ACC {r['fixed']['ACC']:.3f} old {r['fixed']['old_final']:.3f} | Δold vs evalrest "
          + ' '.join(f'g{g:+}: {v:+.3f}' for g, v in d.items()), flush=True)
    os.makedirs(RES, exist_ok=True)
    fn = os.path.join(RES, f'{key}_s{a.seed}_o{a.order}.json')
    json.dump({'family': a.family, 'rule': a.rule, 'n_tasks': a.tasks, 'seed': a.seed, 'order': a.order, 'hp': hp, 'pilot': pil,
               'results': r, 'elapsed_s': time.time() - t0}, open(fn, 'w'))
    print('saved', fn, f'{time.time() - t0:.0f}s', flush=True)


def phase_timing(a, data):
    """E4.1b (prereg.md sek. 7.2): czy liczy się MOMENT sterowania? Dla g = ±1: ctrl_g (powtórzony, z zapisem przebiegu f),
    shift_g (ten sam przebieg f przesunięty cyklicznie o pół zadania: ten sam rozkład i autokorelacja, szczyty poza granicami
    zadań), shuf_g (ten sam przebieg f losowo permutowany). Wszystkie oceniane przy f_spocz, jak ctrl_g i evalrest_g."""
    t0 = time.time()
    key = f'{a.family}_{a.rule}_T{a.tasks}'
    hps = json.load(open(os.path.join(RES, 'hparams.json')))
    h = hps.get(key) or hps[f'{a.family}_{a.rule}_T10']
    hp, pil = h['best']['hp'], h['pilot']
    seed = 1000 * a.seed + a.order
    tasks = task_split(100, a.tasks, a.order)
    T = make_trainer(a, data, seed, tasks, hp)
    r = {}
    for g in (-1.0, 1.0):
        fr, fn = f_pair(g)
        c = T(ctrl=Controller(F_GRID, fr, fn, signal='unc', tau=50.0, a=pil['a'], b=pil['b']), eval_f=fr, keep_fs=True)
        fs = c.pop('_fs')
        L = len(fs) // a.tasks
        r[f'ctrl_{g:+}'] = c
        r[f'shift_{g:+}'] = T(f_seq=np.roll(fs, L // 2), eval_f=fr)
        r[f'shuf_{g:+}'] = T(f_seq=np.random.default_rng(9000 + seed).permutation(fs), eval_f=fr)
        b0 = np.arange(len(fs)) % L < L // 10                      # pierwsze 10% kroków każdego zadania
        r[f'ctrl_{g:+}']['f_boundary'], r[f'ctrl_{g:+}']['f_inside'] = float(np.mean(fs[b0])), float(np.mean(fs[~b0]))
    print(f"  {key} s{a.seed}o{a.order} " + ' '.join(f"g{g:+}: ctrl−shift {r[f'ctrl_{g:+}']['old_final'] - r[f'shift_{g:+}']['old_final']:+.3f} "
          f"ctrl−shuf {r[f'ctrl_{g:+}']['old_final'] - r[f'shuf_{g:+}']['old_final']:+.3f}" for g in (-1.0, 1.0)), flush=True)
    out = os.path.join(HERE, 'results', 'e41b')
    os.makedirs(out, exist_ok=True)
    fn = os.path.join(out, f'{key}_s{a.seed}_o{a.order}.json')
    json.dump({'family': a.family, 'rule': a.rule, 'n_tasks': a.tasks, 'seed': a.seed, 'order': a.order, 'hp': hp, 'pilot': pil,
               'results': r, 'elapsed_s': time.time() - t0}, open(fn, 'w'))
    print('saved', fn, f'{time.time() - t0:.0f}s', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['tune', 'run', 'timing'], required=True)
    ap.add_argument('--family', choices=list(RULES), required=True)
    ap.add_argument('--rule', required=True, help="local: rgate | delta; deep: masked | seen")
    ap.add_argument('--tasks', type=int, default=10)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--order', type=int, default=0)
    a = ap.parse_args()
    assert a.rule in RULES[a.family], (a.family, a.rule)
    torch.set_num_threads(1)
    os.makedirs(RES, exist_ok=True)
    data = load('cifar100f')
    {'tune': phase_tune, 'run': phase_run, 'timing': phase_timing}[a.phase](a, data)


if __name__ == '__main__':
    main()
