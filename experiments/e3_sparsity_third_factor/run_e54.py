"""
E5.4 — odtwarzanie w sieci impulsowej (prereg.md sek. 8.3; zapisane przed uruchomieniem).

Uczenie: sumy hebbowskie na pobudzeniu x (jak wariant xx w E5.2) + suma pobudzeń i liczniki klas (do odjęcia średniej jednostki).
Odtwarzanie: pary neuronów integrate-and-fire z hamowaniem bocznym; asynchroniczne impulsy zmieniają y o kwant i hamują pozostałe jednostki.
Fazy: --phase tune (ziarno 99, walidacja) → --phase run.   Wyjście: results/e54/{hparams.json, N{N}_s{seed}.json}
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import time

import numpy as np
import torch

import run_e52 as E
from run_hidden import update_json

RES = os.path.join(E.HERE, 'results', 'e54')
DEV = E.DEV
T_STEPS = (100, 300, 1000)


def learn(H, y, n_cls, lam, centered):
    """Statystyki z jednego przejścia: C = sum x x^T, S = sum x t^T, m = sum x, liczniki klas. Odjęcie średniej jednostki liczone z tych sum."""
    n = len(H)
    C, m = H.T @ H, H.sum(0)
    S = torch.zeros(H.shape[1], n_cls, device=DEV).index_add_(1, y, H.T)
    mu = m / n if centered else torch.zeros_like(m)
    if centered:
        cnt = torch.bincount(y, minlength=n_cls).double()
        C = C - n * torch.outer(mu, mu)
        S = S - torch.outer(mu, cnt)
    return torch.eye(H.shape[1], device=DEV) + C / lam, S, mu


def spike_recall(Am, S, X, sig, q, p, seed, steps=T_STEPS, chunk=2500):
    """Zwraca {T: (wyniki, impulsy na obraz)}; symulacja w float32, porcjami po obrazach."""
    A32, S32, d = Am.float(), S.float(), torch.diagonal(Am).float()
    dq = q * sig.float()
    thr = dq * d / 2
    g = torch.Generator(device=DEV).manual_seed(11000 + seed)
    out = {T: ([], []) for T in steps}
    for c0 in range(0, len(X), chunk):
        x = X[c0:c0 + chunk].float()
        yv, nsp, k = torch.zeros_like(x), torch.zeros(len(x), device=DEV), 0
        for T in steps:
            while k < T:
                V = x - yv @ A32
                fire = (V.abs() > thr) & (torch.rand(V.shape, generator=g, device=DEV) < p)
                yv = yv + fire * torch.sign(V) * dq
                nsp += fire.sum(1)
                k += 1
            out[T][0].append((yv @ S32).argmax(1))
            out[T][1].append(nsp.clone())
    return {T: (torch.cat(a), float(torch.cat(b).mean())) for T, (a, b) in out.items()}


def rate_recall(Am, S, X, steps=T_STEPS):
    ev = torch.linalg.eigvalsh(Am)
    w = 2.0 / float(ev[-1] + ev[0])
    A32, S32, x = Am.float(), S.float(), X.float()
    yv, k, out = torch.zeros_like(x), 0, {}
    for T in steps:
        while k < T:
            yv = yv + w * (x - yv @ A32)
            k += 1
        out[T] = (yv @ S32).argmax(1)
    return out


def evaluate(H, y, Hte, yte, n_cls, lam, q, p, seed, centered, steps=T_STEPS, rate=True):
    Am, S, mu = learn(H, y, n_cls, lam, centered)
    acc = lambda pred: float((pred == yte).double().mean())
    Xr = Hte - mu
    r = {'exact': acc((torch.linalg.solve(Am, Xr.T).T @ S).argmax(1))}
    sig = torch.linalg.solve(Am, (H[:5000] - mu).T).T.std(0).clamp_min(1e-9)         # typowa amplituda odpowiedzi (5000 obrazów uczących)
    for T, (pred, nsp) in spike_recall(Am, S, Xr, sig, q, p, seed, steps).items():
        r[f'spike_T{T}'] = acc(pred)
        r[f'spikes_T{T}'] = nsp
    if rate:
        for T, pred in rate_recall(Am, S, Xr, steps).items():
            r[f'rate_T{T}'] = acc(pred)
    return r


def phase_tune(a):
    class A:
        dataset = 'cifar100f'
    (X, y, Xte, yte), n_cls, _ = E.setup(A, val=True)
    enc = E.encoder(X.shape[1], 2000, 99)
    H, Hte = enc(X), enc(Xte)
    sc = {}
    for lam, q, p in itertools.product((10.0, 100.0, 1000.0), (0.1, 0.2, 0.5), (0.01, 0.02, 0.05)):
        r = evaluate(H, y, Hte, yte, n_cls, lam, q, p, 99, True, steps=(300,), rate=False)
        sc[f'{lam}_{q}_{p}'] = r['spike_T300']
        print(lam, q, p, round(r['spike_T300'], 4), 'exact', round(r['exact'], 4), int(r['spikes_T300']), flush=True)
    best = max(sc, key=sc.get)
    lam, q, p = map(float, best.split('_'))
    update_json(os.path.join(RES, 'hparams.json'), 'cifar100f', {'lam': lam, 'q': q, 'p': p, 'scores': sc})
    print('best', best, sc[best], flush=True)


def phase_run(a):
    t0 = time.time()
    hp = json.load(open(os.path.join(RES, 'hparams.json')))['cifar100f']

    class A:
        dataset = 'cifar100f'
    (X, y, Xte, yte), n_cls, _ = E.setup(A)
    enc = E.encoder(X.shape[1], a.N, a.seed)
    H, Hte = enc(X), enc(Xte)
    r = {'centered': evaluate(H, y, Hte, yte, n_cls, hp['lam'], hp['q'], hp['p'], a.seed, True)}
    if a.N <= 2000:
        r['uncentered'] = evaluate(H, y, Hte, yte, n_cls, hp['lam'], hp['q'], hp['p'], a.seed, False)
    print(f"  N{a.N} s{a.seed}: " + ' | '.join(f"{k}: exact {v['exact']:.4f} spike " + '/'.join(f"{v[f'spike_T{T}']:.4f}" for T in T_STEPS)
          + f" impulsy@1000 {v['spikes_T1000']:.0f}" for k, v in r.items()), f'{time.time() - t0:.0f}s', flush=True)
    json.dump({'N': a.N, 'seed': a.seed, 'hp': {k: hp[k] for k in ('lam', 'q', 'p')}, 'results': r, 'elapsed_s': time.time() - t0},
              open(os.path.join(RES, f'N{a.N}_s{a.seed}.json'), 'w'))


def rho_of(Am):
    """Największa wartość własna D^-1/2 (I+L) D^-1/2 — iteracja potęgowa."""
    d = torch.diagonal(Am).sqrt()
    v = torch.ones(Am.shape[0], device=DEV)
    r = 1.0
    for _ in range(80):
        v = (Am @ (v / d)) / d
        r = float(v.norm())
        v = v / r
    return r


def evaluate_b(H, y, Hte, yte, n_cls, lam, q, c, seed, steps):
    Am, S, mu = learn(H, y, n_cls, lam, True)
    acc = lambda pred: float((pred == yte).double().mean())
    Xr = Hte - mu
    rho = rho_of(Am)
    p = min(1.0, c / rho)
    r = {'exact': acc((torch.linalg.solve(Am, Xr.T).T @ S).argmax(1)), 'rho': rho, 'p': p}
    sig = torch.linalg.solve(Am, (H[:5000] - mu).T).T.std(0).clamp_min(1e-9)
    for T, (pred, nsp) in spike_recall(Am, S, Xr, sig, q, p, seed, steps).items():
        r[f'spike_T{T}'] = acc(pred)
        r[f'spikes_per_unit_T{T}'] = nsp / Am.shape[0]
    return r


def phase_tune_b(a):
    class A:
        dataset = 'cifar100f'
    (X, y, Xte, yte), n_cls, _ = E.setup(A, val=True)
    enc = E.encoder(X.shape[1], 2000, 99)
    H, Hte = enc(X), enc(Xte)
    sc = {}
    for lam, q, c in itertools.product((10.0, 100.0), (0.1, 0.3), (1.0, 2.0, 4.0)):
        r = evaluate_b(H, y, Hte, yte, n_cls, lam, q, c, 99, (1000,))
        sc[f'{lam}_{q}_{c}'] = r['spike_T1000']
        print(lam, q, c, round(r['spike_T1000'], 4), 'exact', round(r['exact'], 4), flush=True)
    lam, q, c = map(float, max(sc, key=sc.get).split('_'))
    update_json(os.path.join(RES + 'b', 'hparams.json'), 'cifar100f', {'lam': lam, 'q': q, 'c': c, 'scores': sc})
    print('best', lam, q, c, max(sc.values()), flush=True)


def phase_run_b(a):
    t0 = time.time()
    hp = json.load(open(os.path.join(RES + 'b', 'hparams.json')))['cifar100f']

    class A:
        dataset = 'cifar100f'
    (X, y, Xte, yte), n_cls, _ = E.setup(A)
    enc = E.encoder(X.shape[1], a.N, a.seed)
    r = evaluate_b(enc(X), y, enc(Xte), yte, n_cls, hp['lam'], hp['q'], hp['c'], a.seed, (300, 1000, 3000))
    print(f"  N{a.N} s{a.seed}: exact {r['exact']:.4f} rho {r['rho']:.0f} p {r['p']:.4f} spike " + '/'.join(f"{r[f'spike_T{T}']:.4f}" for T in (300, 1000, 3000))
          + f" impulsy/jedn. {r['spikes_per_unit_T3000']:.1f}", f'{time.time() - t0:.0f}s', flush=True)
    json.dump({'N': a.N, 'seed': a.seed, 'hp': {k: hp[k] for k in ('lam', 'q', 'c')}, 'results': r, 'elapsed_s': time.time() - t0},
              open(os.path.join(RES + 'b', f'N{a.N}_s{a.seed}.json'), 'w'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['tune', 'run', 'tune_b', 'run_b'], required=True)
    ap.add_argument('--N', type=int, default=2000)
    ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    torch.set_num_threads(2)
    os.makedirs(RES, exist_ok=True)
    os.makedirs(RES + 'b', exist_ok=True)
    {'tune': phase_tune, 'run': phase_run, 'tune_b': phase_tune_b, 'run_b': phase_run_b}[a.phase](a)


if __name__ == '__main__':
    main()
