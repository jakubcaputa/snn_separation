"""
E5.2 — „ucz bez hamowania, odtwarzaj z hamowaniem” (prereg.md sek. 8.2; zapisane przed uruchomieniem).

Warstwa z hamowaniem zwrotnym L i czytnik S; reguły hebbowskie dL = a a^T / lam, dS = b t^T, a, b ∈ {x, y};
x = pobudzenie przed hamowaniem, y = (I + L)^-1 x = stan ustalony z hamowaniem. Odtwarzanie: S^T y.
Warianty: xx (proponowany; równoważny regresji grzbietowej na wszystkich dotychczasowych danych), xy, yx, yy; odniesienia: none, ridge.
Fazy: --phase tune (lambda; ziarno 99, 10% walidacji) → --phase run (ziarna 0–9 × kolejności klas 0, 1).
Wyjście: results/e52/{hparams.json, {dataset}_s{seed}_o{order}.json}
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np
import torch

from cl_bench import summarize
from run_e41 import task_split
from run_hidden import update_json

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'results', 'e52')
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
torch.set_default_dtype(torch.float64)
LAMS = (1e-2, 1e-1, 1.0, 10.0, 1e2, 1e3, 1e4, 1e5)
BATCH = 32
N_FULL = {'cifar100f': (0, 2000, 5000, 10000)}       # N dla H-E1 / H-E2; pozostałe zbiory: (0, 2000)
N_ABL = (0, 2000)                                    # N dla ablacji przełącznika (H-E3)
VARIANTS = ('xy', 'yx', 'yy')


def load(name):
    if name == 'cifar100f':
        from cl_bench import load as l
        Xtr, ytr, Xte, yte = l(name)
    else:
        from tasks import load_dataset
        Xtr, ytr, Xte, yte = load_dataset(name)
    Xtr, Xte = Xtr.reshape(len(Xtr), -1).astype(np.float64), Xte.reshape(len(Xte), -1).astype(np.float64)
    mu, sd = Xtr.mean(0), Xtr.std(0)
    sd = np.where(sd < 1e-3, 1.0, sd)      # piksele stałe w zbiorze uczącym (MNIST): bez tego wartości testowe rosną do 1e6
    return (Xtr - mu) / sd, ytr.astype(np.int64), (Xte - mu) / sd, yte.astype(np.int64)


def encoder(d, N, seed):
    if N == 0:
        return lambda X: X
    g = torch.Generator(device=DEV).manual_seed(7000 + seed)
    R = torch.randn(d, N, generator=g, device=DEV) / d ** 0.5
    return lambda X: torch.relu(X @ R)


def acc_row(S, yte, tasks, upto):
    seen = torch.as_tensor(np.concatenate(tasks[:upto + 1]), device=DEV)
    pred = seen[S[:, seen].argmax(1)]
    out = np.full(len(tasks), np.nan)
    for j in range(upto + 1):
        m = torch.isin(yte, torch.as_tensor(tasks[j], device=DEV))
        out[j] = float((pred[m] == yte[m]).double().mean())
    return out


def order_stream(y, tasks, seed):
    g = np.random.default_rng(1000 + seed)
    return [torch.from_numpy(g.permutation(np.where(np.isin(y, c))[0])).to(DEV) for c in tasks]


def run_xx(H, y, Hte, yte, tasks, n_cls, lam, seed):
    """Wariant proponowany. Sumy są addytywne, więc batch nie zmienia wyniku — akumulujemy porcjami (tak samo jak przy batchu 32)."""
    N = H.shape[1]
    I = torch.eye(N, device=DEV)
    L, S = torch.zeros(N, N, device=DEV), torch.zeros(N, n_cls, device=DEV)
    A, A_none = np.full((len(tasks), len(tasks)), np.nan), np.full((len(tasks), len(tasks)), np.nan)
    for t, idx in enumerate(order_stream(y.cpu().numpy(), tasks, seed)):
        for b0 in range(0, len(idx), 4096):
            x = H[idx[b0:b0 + 4096]]
            L += x.T @ x / lam
            S.index_add_(1, y[idx[b0:b0 + 4096]], x.T)
        A[t] = acc_row(torch.linalg.solve(I + L, Hte.T).T @ S, yte, tasks, t)
        A_none[t] = acc_row(Hte @ S, yte, tasks, t)
    return {**summarize(A), 'acc': A.tolist()}, {**summarize(A_none), 'acc': A_none.tolist()}


def run_variant(H, y, Hte, yte, tasks, n_cls, lam, seed, variant):
    """xy / yx / yy: co najmniej jedna reguła widzi odpowiedź z włączonym hamowaniem (brak przełącznika trybu). Batch 32, jedno przejście."""
    N = H.shape[1]
    I = torch.eye(N, device=DEV)
    L, S = torch.zeros(N, N, device=DEV), torch.zeros(N, n_cls, device=DEV)
    A = np.full((len(tasks), len(tasks)), np.nan)
    for t, idx in enumerate(order_stream(y.cpu().numpy(), tasks, seed)):
        for b0 in range(0, len(idx), BATCH):
            b = idx[b0:b0 + BATCH]
            x = H[b]
            yv = torch.linalg.solve(I + L, x.T).T
            a = x if variant[0] == 'x' else yv
            L += a.T @ a / lam
            S.index_add_(1, y[b], (x if variant[1] == 'x' else yv).T)
        A[t] = acc_row(torch.linalg.solve(I + L, Hte.T).T @ S, yte, tasks, t)
    return {**summarize(A), 'acc': A.tolist()}


def ridge_acc(H, y, Hte, yte, n_cls, lam):
    T = torch.nn.functional.one_hot(y, n_cls).double()
    W = torch.linalg.solve(H.T @ H + lam * torch.eye(H.shape[1], device=DEV), H.T @ T)
    return float(((Hte @ W).argmax(1) == yte).double().mean())


def setup(a, val=False):
    Xtr, ytr, Xte, yte = load(a.dataset)
    if val:
        p = np.random.default_rng(99).permutation(len(ytr))
        nv = len(ytr) // 10
        Xte, yte, Xtr, ytr = Xtr[p[:nv]], ytr[p[:nv]], Xtr[p[nv:]], ytr[p[nv:]]
    n_cls = int(ytr.max()) + 1
    T = [torch.from_numpy(v).to(DEV) for v in (Xtr, ytr, Xte, yte)]
    return T, n_cls, (10 if n_cls == 100 else 5)


def phase_tune(a):
    (X, y, Xte, yte), n_cls, nt = setup(a, val=True)
    tasks = task_split(n_cls, nt, 0)
    hp = {}
    for N in N_FULL.get(a.dataset, N_ABL):
        enc = encoder(X.shape[1], N, 99)
        H, Hte = enc(X), enc(Xte)
        sc = {lam: run_xx(H, y, Hte, yte, tasks, n_cls, lam, 99)[0]['ACC'] for lam in LAMS}
        hp[f'N{N}_xx'] = {'lam': max(sc, key=sc.get), 'scores': {str(k): v for k, v in sc.items()}}
        print(a.dataset, N, 'xx', hp[f'N{N}_xx']['lam'], round(max(sc.values()), 4), flush=True)
        if N in N_ABL:
            for v in VARIANTS:
                sc = {lam: run_variant(H, y, Hte, yte, tasks, n_cls, lam, 99, v)['ACC'] for lam in LAMS}
                hp[f'N{N}_{v}'] = {'lam': max(sc, key=sc.get), 'scores': {str(k): val for k, val in sc.items()}}
                print(a.dataset, N, v, hp[f'N{N}_{v}']['lam'], {k: round(val, 3) for k, val in sc.items()}, flush=True)
        del H, Hte
    update_json(os.path.join(RES, 'hparams.json'), a.dataset, hp)


def phase_run(a):
    t0 = time.time()
    hp = json.load(open(os.path.join(RES, 'hparams.json')))[a.dataset]
    (X, y, Xte, yte), n_cls, nt = setup(a)
    tasks = task_split(n_cls, nt, a.order)
    seed = 1000 * a.seed + a.order
    r = {}
    for N in N_FULL.get(a.dataset, N_ABL):
        enc = encoder(X.shape[1], N, a.seed)                  # projekcja zależy tylko od ziarna, nie od kolejności klas (H-E1)
        H, Hte = enc(X), enc(Xte)
        lam = hp[f'N{N}_xx']['lam']
        r[f'N{N}_xx'], r[f'N{N}_none'] = run_xx(H, y, Hte, yte, tasks, n_cls, lam, seed)
        r[f'N{N}_ridge'] = {'ACC': ridge_acc(H, y, Hte, yte, n_cls, lam)}
        if N in N_ABL:
            for v in VARIANTS:
                r[f'N{N}_{v}'] = run_variant(H, y, Hte, yte, tasks, n_cls, hp[f'N{N}_{v}']['lam'], seed, v)
        print(f"  {a.dataset} s{a.seed}o{a.order} N{N}: xx {r[f'N{N}_xx']['ACC']:.4f} ridge {r[f'N{N}_ridge']['ACC']:.4f} none {r[f'N{N}_none']['ACC']:.4f} "
              + ' '.join(f"{v} {r[f'N{N}_{v}']['ACC']:.4f}" for v in VARIANTS if f'N{N}_{v}' in r), f'{time.time() - t0:.0f}s', flush=True)
        del H, Hte
    json.dump({'dataset': a.dataset, 'seed': a.seed, 'order': a.order, 'results': r, 'elapsed_s': time.time() - t0},
              open(os.path.join(RES, f'{a.dataset}_s{a.seed}_o{a.order}.json'), 'w'))
    print('saved', f'{time.time() - t0:.0f}s', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['tune', 'run'], required=True)
    ap.add_argument('--dataset', choices=['cifar100f', 'cifar10f', 'mnist', 'fashion'], default='cifar100f')
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--order', type=int, default=0)
    a = ap.parse_args()
    torch.set_num_threads(2)
    os.makedirs(RES, exist_ok=True)
    {'tune': phase_tune, 'run': phase_run}[a.phase](a)


if __name__ == '__main__':
    main()
