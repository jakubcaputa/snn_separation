"""
E5.2e — ablacja przełącznika trybu przy λ wybieranym po Ā (prereg.md sek. 8.9). Jak run_e52.py, inne kryterium wyboru λ.
Wyjście: results/e52e/{hparams.json, {dataset}_s{seed}_o{order}.json}
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import run_e52 as E
from run_e41 import task_split
from run_e52c import per_task
from run_hidden import update_json

RES = os.path.join(E.HERE, 'results', 'e52e')
ALL = ('xx',) + E.VARIANTS


def one(v, H, y, Hte, yte, tasks, n_cls, lam, seed):
    return E.run_xx(H, y, Hte, yte, tasks, n_cls, lam, seed)[0] if v == 'xx' else E.run_variant(H, y, Hte, yte, tasks, n_cls, lam, seed, v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['tune', 'run'], required=True)
    ap.add_argument('--dataset', default='cifar100f')
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--order', type=int, default=0)
    a = ap.parse_args()
    os.makedirs(RES, exist_ok=True)
    t0 = time.time()
    (X, y, Xte, yte), n_cls, nt = E.setup(a, val=(a.phase == 'tune'))
    yn = yte.cpu().numpy()
    if a.phase == 'tune':
        tasks = task_split(n_cls, nt, 0)
        hp = {}
        for N in E.N_ABL:
            enc = E.encoder(X.shape[1], N, 99)
            H, Hte = enc(X), enc(Xte)
            for v in ALL:
                sc = {lam: float(np.mean(per_task(one(v, H, y, Hte, yte, tasks, n_cls, lam, 99)['acc'], yn, tasks))) for lam in E.LAMS}
                hp[f'N{N}_{v}'] = {'lam': max(sc, key=sc.get), 'scores': {str(k): val for k, val in sc.items()}}
                print(a.dataset, N, v, hp[f'N{N}_{v}']['lam'], round(max(sc.values()), 4), flush=True)
        update_json(os.path.join(RES, 'hparams.json'), a.dataset, hp)
        return
    hp = json.load(open(os.path.join(RES, 'hparams.json')))[a.dataset]
    tasks = task_split(n_cls, nt, a.order)
    seed = 1000 * a.seed + a.order
    r = {}
    for N in E.N_ABL:
        enc = E.encoder(X.shape[1], N, a.seed)
        H, Hte = enc(X), enc(Xte)
        for v in ALL:
            x = one(v, H, y, Hte, yte, tasks, n_cls, hp[f'N{N}_{v}']['lam'], seed)
            pt = per_task(x['acc'], yn, tasks)
            r[f'N{N}_{v}'] = {'ACC': pt[-1], 'abar': float(np.mean(pt))}
        print(f'  {a.dataset} s{a.seed}o{a.order} N{N}:', {v: round(r[f"N{N}_{v}"]["ACC"], 4) for v in ALL}, f'{time.time() - t0:.0f}s', flush=True)
    json.dump({'dataset': a.dataset, 'seed': a.seed, 'order': a.order, 'results': r}, open(os.path.join(RES, f'{a.dataset}_s{a.seed}_o{a.order}.json'), 'w'))


if __name__ == '__main__':
    main()
