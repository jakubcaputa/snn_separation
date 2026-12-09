"""
E5.2c — wariant xx z λ wybieranym po Ā (prereg.md sek. 8.6). Wyjście: results/e52c/{name}.json
name: cifar100f (cechy ResNet-18 z E4.0) albo para z E5.2b, np. cub200_vit_b_16.
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np
import torch

import run_e52 as E
import run_e52b as B
from run_e41 import task_split

RES = os.path.join(E.HERE, 'results', 'e52c')
DEV = E.DEV


def per_task(acc, y, tasks):
    """Dokładność na wszystkich próbkach klas widzianych po każdym zadaniu."""
    n = np.array([int(np.isin(y, t).sum()) for t in tasks], float)
    A = np.array(acc)
    return [float(np.nansum(A[t, :t + 1] * n[:t + 1]) / n[:t + 1].sum()) for t in range(len(tasks))]


def ncm_stream(X, y, Xt, yt, tasks, n_cls):
    mu = torch.stack([X[y == c].mean(0) for c in range(n_cls)])
    S = B.nrm(Xt) @ B.nrm(mu).T
    A = np.full((len(tasks), len(tasks)), np.nan)
    for t in range(len(tasks)):
        A[t] = E.acc_row(S, yt, tasks, t)
    return A


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--name', required=True)
    a = ap.parse_args()
    os.makedirs(RES, exist_ok=True)
    Xtr, ytr, Xte, yte = E.load('cifar100f') if a.name == 'cifar100f' else B.load(a.name)
    n_cls = int(ytr.max()) + 1
    tasks = task_split(n_cls, 10, 0)
    p = np.random.default_rng(99).permutation(len(ytr))
    nv = len(ytr) // 10
    T = lambda *v: [torch.from_numpy(x).to(DEV) for x in v]
    Xa, ya, Xt, yt = T(Xtr, ytr, Xte, yte)
    Xf, yf, Xv, yv = T(Xtr[p[nv:]], ytr[p[nv:]], Xtr[p[:nv]], ytr[p[:nv]])
    pn = per_task(ncm_stream(Xa, ya, Xt, yt, tasks, n_cls), yte, tasks)
    out = {'ncm': {'ACC': pn[-1], 'abar': float(np.mean(pn))}, 'runs': []}
    for N in ((0, 2000, 5000, 10000) if a.name == 'cifar100f' else (0, 10000)):
        ev = E.encoder(Xa.shape[1], N, 99)
        Hf, Hv = ev(Xf), ev(Xv)
        val = {}
        for lam in E.LAMS:
            r, _ = E.run_xx(Hf, yf, Hv, yv, tasks, n_cls, lam, 99)
            val[lam] = float(np.mean(per_task(r['acc'], ytr[p[:nv]], tasks)))
        lam = max(val, key=val.get)
        del Hf, Hv
        for seed in range(1 if N == 0 else 5):
            ef = E.encoder(Xa.shape[1], N, seed)
            H, Ht = ef(Xa), ef(Xt)
            r, _ = E.run_xx(H, ya, Ht, yt, tasks, n_cls, lam, seed)
            pt = per_task(r['acc'], yte, tasks)
            row = {'N': N, 'seed': seed, 'lam': lam, 'ACC': pt[-1], 'abar': float(np.mean(pt)), 'min': float(min(pt)), 'per_task': pt, 'val_abar': val}
            out['runs'].append(row)
            print(a.name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items() if k not in ('per_task', 'val_abar')}, flush=True)
            del H, Ht
    json.dump(out, open(os.path.join(RES, a.name + '.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
