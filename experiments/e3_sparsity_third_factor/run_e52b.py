"""
E5.2b — wariant xx na innych zbiorach i sieciach cech (prereg.md sek. 8.5). Cechy: dataset/features/{dataset}_{backbone}.npz.
Wyjście: results/e52b/{dataset}_{backbone}.json
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np
import torch

import run_e52 as E
from run_e41 import task_split

RES = os.path.join(E.HERE, 'results', 'e52b')
DS = os.path.join(E.HERE, '..', '..', 'dataset', 'features')
DEV = E.DEV
nrm = lambda v: v / v.norm(dim=1, keepdim=True).clamp_min(1e-9)


def load(name):
    d = np.load(os.path.join(DS, name + '.npz'))
    Xtr, Xte = d['Xtr'].astype(np.float64), d['Xte'].astype(np.float64)
    mu, sd = Xtr.mean(0), Xtr.std(0)
    sd = np.where(sd < 1e-3, 1.0, sd)
    return (Xtr - mu) / sd, d['ytr'].astype(np.int64), (Xte - mu) / sd, d['yte'].astype(np.int64)


def abar(acc, yte, tasks):
    """Ā: średnia po zadaniach z dokładności na wszystkich próbkach testowych klas widzianych (ważona liczbą próbek)."""
    n = np.array([int(np.isin(yte, t).sum()) for t in tasks], float)
    A = np.array(acc)
    return float(np.mean([np.nansum(A[t, :t + 1] * n[:t + 1]) / n[:t + 1].sum() for t in range(len(tasks))]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--name', required=True, help='np. cub200_vit_b_16')
    a = ap.parse_args()
    os.makedirs(RES, exist_ok=True)
    Xtr, ytr, Xte, yte = load(a.name)
    n_cls = int(ytr.max()) + 1
    tasks = task_split(n_cls, 10, 0)
    p = np.random.default_rng(99).permutation(len(ytr))
    nv = len(ytr) // 10
    T = lambda *v: [torch.from_numpy(x).to(DEV) for x in v]
    Xa, ya, Xt, yt = T(Xtr, ytr, Xte, yte)
    Xf, yf, Xv, yv = T(Xtr[p[nv:]], ytr[p[nv:]], Xtr[p[:nv]], ytr[p[:nv]])
    mu = torch.stack([Xa[ya == c].mean(0) for c in range(n_cls)])
    out = {'n_cls': n_cls, 'n_train': len(ytr), 'n_test': len(yte), 'ncm': float(((nrm(Xt) @ nrm(mu).T).argmax(1) == yt).double().mean()), 'runs': []}
    for N in (0, 10000):
        for seed in range(1 if N == 0 else 5):
            ev, ef = E.encoder(Xa.shape[1], N, 99), E.encoder(Xa.shape[1], N, seed)
            Hf, Hv = ev(Xf), ev(Xv)
            val = {lam: E.ridge_acc(Hf, yf, Hv, yv, n_cls, lam) for lam in E.LAMS}
            lam = max(val, key=val.get)
            del Hf, Hv
            H, Ht = ef(Xa), ef(Xt)
            r, rn = E.run_xx(H, ya, Ht, yt, tasks, n_cls, lam, seed)
            row = {'N': N, 'seed': seed, 'lam': lam, 'xx': r['ACC'], 'ridge': E.ridge_acc(H, ya, Ht, yt, n_cls, lam), 'none': rn['ACC'], 'abar': abar(r['acc'], yte, tasks)}
            out['runs'].append(row)
            print(a.name, row, flush=True)
            del H, Ht
    json.dump(out, open(os.path.join(RES, a.name + '.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
