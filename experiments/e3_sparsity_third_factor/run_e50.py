"""
E5.0 — metody analityczne i prototypowe jako odniesienie (prereg.md sek. 8.0). Cechy cifar100f; wszystkie metody akumulują statystyki
(średnie klas, macierz Grama), więc dokładność końcowa class-IL nie zależy od kolejności zadań. λ / kurczenie wybierane na 10% zbioru
uczącego (ziarno 99), potem uczenie na całości i test. Ziarna projekcji 0–4.
Wyjście: results/e50/cifar100f.json
"""
from __future__ import annotations

import json
import os
import time

import numpy as np
import torch

from cl_bench import load

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'results', 'e50')
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
LAMS = (1e-2, 1e-1, 1.0, 10.0, 1e2, 1e3, 1e4, 1e5)
N_EXP, FAN_IN, K_FLYCL, K_FLY = 10_000, 300, 1000, 500
nrm = lambda v: v / v.norm(dim=1, keepdim=True).clamp_min(1e-9)
acc = lambda S, y: float((S.argmax(1) == y).float().mean())
onehot = lambda y: torch.nn.functional.one_hot(y, 100).float()


def ridge_fit(H, y, lam):
    return torch.linalg.solve(H.T @ H + lam * torch.eye(H.shape[1], device=DEV), H.T @ onehot(y))


def ridge(enc, D):
    Xtr, ytr, Xva, yva, Xall, yall, Xte, yte = D
    Htr, Hva = enc(Xtr), enc(Xva)
    val = {lam: acc(Hva @ ridge_fit(Htr, ytr, lam), yva) for lam in LAMS}
    lam = max(val, key=val.get)
    return {'ACC': acc(enc(Xte) @ ridge_fit(enc(Xall), yall, lam), yte), 'lam': lam}


def slda(D):
    Xtr, ytr, Xva, yva, Xall, yall, Xte, yte = D

    def fit(X, y, sh):
        mu = torch.stack([X[y == c].mean(0) for c in range(100)])
        Xc = X - mu[y]
        C = Xc.T @ Xc / len(X)
        P = torch.linalg.inv((1 - sh) * C + sh * torch.eye(C.shape[0], device=DEV) * C.diag().mean())
        W = mu @ P
        return W, -0.5 * (W * mu).sum(1)
    val = {}
    for sh in (1e-3, 1e-2, 1e-1, 0.3):
        W, b = fit(Xtr, ytr, sh)
        val[sh] = acc(Xva @ W.T + b, yva)
    sh = max(val, key=val.get)
    W, b = fit(Xall, yall, sh)
    return {'ACC': acc(Xte @ W.T + b, yte), 'shrink': sh}


def main():
    t0 = time.time()
    os.makedirs(RES, exist_ok=True)
    Xall, yall, Xte, yte = [torch.from_numpy(v).to(DEV) for v in load('cifar100f')]
    p = torch.from_numpy(np.random.default_rng(99).permutation(len(yall))).to(DEV)
    nv = len(yall) // 10
    D = (Xall[p[nv:]], yall[p[nv:]], Xall[p[:nv]], yall[p[:nv]], Xall, yall, Xte, yte)
    mu = torch.stack([Xall[yall == c].mean(0) for c in range(100)])
    out = {'ncm': [{'ACC': acc(nrm(Xte) @ nrm(mu).T, yte)}], 'slda': [slda(D)], 'ridge': [ridge(lambda X: X, D)],
           'ranpac_like': [], 'flycl_like': [], 'flymodel_like': []}
    d = Xall.shape[1]
    for seed in range(5):
        g = torch.Generator(device=DEV).manual_seed(seed)
        R = torch.randn(d, N_EXP, generator=g, device=DEV) / d ** 0.5
        out['ranpac_like'].append(ridge(lambda X: torch.relu(X @ R), D))
        W = torch.zeros(d, N_EXP, device=DEV)
        for j in range(N_EXP):
            W[torch.randperm(d, generator=g, device=DEV)[:FAN_IN], j] = torch.randn(FAN_IN, generator=g, device=DEV)
        W /= FAN_IN ** 0.5

        def topk(X, k=K_FLYCL):
            H = X @ W
            i = H.abs().topk(k, 1).indices
            return torch.zeros_like(H).scatter_(1, i, H.gather(1, i))
        out['flycl_like'].append(ridge(topk, D))
        B = lambda X: torch.zeros(len(X), N_EXP, device=DEV).scatter_(1, (X @ W).topk(K_FLY, 1).indices, 1.0)
        Htr = B(Xall)
        proto = torch.stack([Htr[yall == c].mean(0) for c in range(100)])
        out['flymodel_like'].append({'ACC': acc(nrm(B(Xte)) @ nrm(proto).T, yte)})
        print('seed', seed, {k: round(v[-1]['ACC'], 4) for k, v in out.items()}, f'{time.time() - t0:.0f}s', flush=True)
    json.dump(out, open(os.path.join(RES, 'cifar100f.json'), 'w'), indent=1)
    for k, v in out.items():
        a = np.array([x['ACC'] for x in v])
        print(f'{k:14s} ACC {a.mean():.4f} ± {a.std():.4f} (n={len(a)})', flush=True)


if __name__ == '__main__':
    main()
