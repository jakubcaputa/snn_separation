"""
E5.3 — hamowanie przez interneurony (część A) i lokalna reguła strzelania (część B); prereg.md sek. 8.8.
Fazy: --phase tune (c dla części B) → --phase run.   Wyjście: results/e53/{hparams.json, N{N}_s{seed}.json}
"""
from __future__ import annotations

import argparse
import json
import os
import time

import torch

import run_e52 as E
import run_e54 as S
from run_hidden import update_json

RES = os.path.join(E.HERE, 'results', 'e53')
DEV = E.DEV
Q = 0.1


def lam_for(N):
    d = json.load(open(os.path.join(E.HERE, 'results', 'e52c', 'cifar100f.json')))
    return next(r['lam'] for r in d['runs'] if r['N'] == N)


def local_r(Am):
    d = torch.diagonal(Am).sqrt()
    return (Am / (d[:, None] * d[None, :])).abs().sum(1)


def spike_local(Am, Sm, Xr, H, mu, c, seed, steps):
    sig = torch.linalg.solve(Am, (H[:5000] - mu).T).T.std(0).clamp_min(1e-9)
    p = (c / local_r(Am)).clamp(max=1.0).float()
    return S.spike_recall(Am, Sm, Xr, sig, Q, p, seed, steps), float(p.mean())


def setup(val):
    class A:
        dataset = 'cifar100f'
    return E.setup(A, val=val)


def phase_tune(a):
    (X, y, Xte, yte), n_cls, _ = setup(True)
    enc = E.encoder(X.shape[1], 2000, 99)
    H, Hte = enc(X), enc(Xte)
    Am, Sm, mu = S.learn(H, y, n_cls, lam_for(2000), True)
    sc = {}
    for c in (1.0, 2.0, 4.0, 8.0):
        r, pm = spike_local(Am, Sm, Hte - mu, H, mu, c, 99, (1000,))
        sc[str(c)] = float((r[1000][0] == yte).double().mean())
        print('c', c, round(sc[str(c)], 4), 'p średnie', round(pm, 4), flush=True)
    update_json(os.path.join(RES, 'hparams.json'), 'cifar100f', {'c': float(max(sc, key=sc.get)), 'scores': sc})


def phase_run(a):
    t0 = time.time()
    c = json.load(open(os.path.join(RES, 'hparams.json')))['cifar100f']['c']
    (X, y, Xte, yte), n_cls, _ = setup(False)
    N = a.N
    enc = E.encoder(X.shape[1], N, a.seed)
    H, Hte = enc(X), enc(Xte)
    lam = lam_for(N)
    Am, Sm, mu = S.learn(H, y, n_cls, lam, True)
    Xr = Hte - mu
    acc = lambda pred: float((pred == yte).double().mean())
    solve = lambda M: acc((torch.linalg.solve(M, Xr.T).T @ Sm).argmax(1))
    r = {'lam': lam, 'exact': solve(Am), 'rho': S.rho_of(Am), 'r_mean': float(local_r(Am).mean())}
    sp, pm = spike_local(Am, Sm, Xr, H, mu, c, a.seed, (300, 1000, 3000))
    r.update({f'spike_T{T}': acc(pred) for T, (pred, _) in sp.items()})
    r.update({f'spikes_per_unit_T{T}': nsp / N for T, (_, nsp) in sp.items()}, p_mean=pm)
    if N in (2000, 10000):
        I = torch.eye(N, device=DEV)
        L = Am - I
        ev, V = torch.linalg.eigh(L)
        ev, V = ev.flip(0), V.flip(1)
        for k in (N // 20, N // 10, N // 5):
            rest = float(ev[k:].mean())
            r[f'inter_k{k}'] = solve((1 + rest) * I + (V[:, :k] * (ev[:k] - rest)) @ V[:, :k].T)
        del V
        g = torch.Generator(device=DEV).manual_seed(a.seed)
        perm = torch.randperm(N, generator=g, device=DEV)
        for G in (2, 5, 10):
            grp = torch.empty(N, dtype=torch.long, device=DEV)
            grp[perm] = torch.arange(N, device=DEV) % G
            r[f'block_G{G}'] = solve(I + L * (grp[:, None] == grp[None, :]))
    print(f'  N{N} s{a.seed}:', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, f'{time.time() - t0:.0f}s', flush=True)
    json.dump({'N': N, 'seed': a.seed, 'c': c, 'results': r}, open(os.path.join(RES, f'N{N}_s{a.seed}.json'), 'w'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['tune', 'run'], required=True)
    ap.add_argument('--N', type=int, default=2000)
    ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    torch.set_num_threads(2)
    os.makedirs(RES, exist_ok=True)
    {'tune': phase_tune, 'run': phase_run}[a.phase](a)


if __name__ == '__main__':
    main()
