"""
E5.5 — impulsy poza CIFAR-100 (prereg.md sek. 8.10).
  --part recall : odtwarzanie siecią impulsową z lokalną regułą strzelania, parametry z E5.3 (bez strojenia), N = 10 000.
  --part encode : uczenie z impulsów Poissona (liczby impulsów zamiast pobudzenia analogowego), odtwarzanie dokładne.
Wyjście: results/e55/{part}_{name}_s{seed}.json
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np
import torch

import run_e52 as E
import run_e52b as B
import run_e53 as R3
import run_e54 as S

RES = os.path.join(E.HERE, 'results', 'e55')
DEV = E.DEV
N = 10000
NBARS = (0.3, 1.0, 3.0, 10.0, 30.0)


def lam_for(name):
    d = json.load(open(os.path.join(E.HERE, 'results', 'e52c', name + '.json')))
    return next(r['lam'] for r in d['runs'] if r['N'] == N)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--part', choices=['recall', 'encode'], required=True)
    ap.add_argument('--name', required=True)
    ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    os.makedirs(RES, exist_ok=True)
    t0 = time.time()
    Xtr, ytr, Xte, yte = E.load('cifar100f') if a.name == 'cifar100f' else B.load(a.name)
    n_cls = int(ytr.max()) + 1
    X, y, Xt, yt = [torch.from_numpy(v).to(DEV) for v in (Xtr, ytr, Xte, yte)]
    enc = E.encoder(X.shape[1], N, a.seed)
    H, Ht = enc(X), enc(Xt)
    lam = lam_for(a.name)
    acc = lambda pred: float((pred == yt).double().mean())
    r = {'lam': lam}
    if a.part == 'recall':
        c = json.load(open(os.path.join(E.HERE, 'results', 'e53', 'hparams.json')))['cifar100f']['c']
        Am, Sm, mu = S.learn(H, y, n_cls, lam, True)
        Xr = Ht - mu
        r['exact'] = acc((torch.linalg.solve(Am, Xr.T).T @ Sm).argmax(1))
        sp, pm = R3.spike_local(Am, Sm, Xr, H, mu, c, a.seed, (300, 1000, 3000))
        r.update({f'spike_T{T}': acc(pred) for T, (pred, _) in sp.items()})
        r.update({f'spikes_per_unit_T{T}': nsp / N for T, (_, nsp) in sp.items()}, p_mean=pm, c=c)
    else:
        Am, Sm, mu = S.learn(H, y, n_cls, lam, True)
        r['analog'] = acc((torch.linalg.solve(Am, (Ht - mu).T).T @ Sm).argmax(1))
        g = torch.Generator(device=DEV).manual_seed(12000 + a.seed)
        m = float(H.mean())
        for nb in NBARS:
            gam = nb / m                                             # średnia liczba impulsów na jednostkę i przykład = nb
            Hs = torch.empty_like(H)
            for i in range(0, len(H), 5000):
                Hs[i:i + 5000] = torch.poisson(H[i:i + 5000] * gam, generator=g) / gam
            Am_s, Sm_s, mu_s = S.learn(Hs, y, n_cls, lam, True)
            del Hs
            r[f'enc_n{nb}'] = acc((torch.linalg.solve(Am_s, (Ht - mu_s).T).T @ Sm_s).argmax(1))
            Hts = torch.poisson(Ht * gam, generator=g) / gam
            r[f'enc_test_n{nb}'] = acc((torch.linalg.solve(Am_s, (Hts - mu_s).T).T @ Sm_s).argmax(1))
            del Am_s, Sm_s, Hts
    print(a.part, a.name, a.seed, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, f'{time.time() - t0:.0f}s', flush=True)
    json.dump({'part': a.part, 'name': a.name, 'seed': a.seed, 'results': r}, open(os.path.join(RES, f'{a.part}_{a.name}_s{a.seed}.json'), 'w'))


if __name__ == '__main__':
    main()
