"""
E5.1 — dekorelacja uczona lokalnie i reguły trójczynnikowe (prereg.md sek. 8.1; zapisane przed uruchomieniem).

Warstwa: y = (I + L)^-1 x (stan ustalony sieci z hamowaniem bocznym), reguła lokalna dL = eta (y y^T - I) na batchu 32, jedno przejście.
Część A: czytnik prototypowy; warunki none / exact_all / exact_task1 / local / local_task1 / global / diag.
Część B: nowość bramkuje plastyczność hamowania (reguła trójczynnikowa na synapsach hamujących): gate / gate_anti / gate_const / gate_shift.
Część C: czytniki trójczynnikowe (rgate, rstdp) i delta na kodzie raw i dec.
Fazy: --phase tune (ziarno 99, 10% walidacji) → --phase run (ziarna 0–9 × kolejności klas 0, 1).
Wyjście: results/e51/{hparams.json, T{T}_s{seed}_o{order}.json}
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np
import torch

from cl_bench import load, summarize
from learning import Readout
from run_e41 import task_split
from run_hidden import update_json

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'results', 'e51')
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
BATCH, BETA_N, TAU_B = 32, 20.0, 50.0 / 32
ETAS_DEC = (3e-4, 1e-3, 3e-3, 1e-2)
ETAS_RO = {'rgate': (0.01, 0.05, 0.2, 0.5), 'rstdp': (0.1, 0.25, 0.5, 1.0, 2.0), 'delta': (0.01, 0.05, 0.2)}
nrm = lambda v: v / v.norm(dim=1, keepdim=True).clamp_min(1e-9)


def order_stream(y, tasks, seed):
    g = np.random.default_rng(1000 + seed)
    return [g.permutation(np.where(np.isin(y, c))[0]) for c in tasks]


def acc_row(S, yte, tasks, upto):
    """S: wyniki [n_test, 100]; ocena class-IL po klasach już widzianych."""
    seen = torch.as_tensor(np.concatenate(tasks[:upto + 1]), device=S.device)
    pred = seen[S[:, seen].argmax(1)]
    out = np.full(len(tasks), np.nan)
    for j in range(upto + 1):
        m = torch.isin(yte, torch.as_tensor(tasks[j], device=S.device))
        out[j] = float((pred[m] == yte[m]).float().mean())
    return out


def whitener(X, y):
    cls = y.unique()
    mu = torch.stack([X[y == c].mean(0) for c in cls])
    Xc = X - mu[torch.searchsorted(cls, y)]
    e, V = torch.linalg.eigh(Xc.T @ Xc / len(X) + 1e-3 * torch.eye(X.shape[1], device=X.device))
    return V @ torch.diag(e ** -0.5) @ V.T


def project(dL, mode):
    """Ograniczenie reguły: 'local' pełna; 'diag' tylko wzmocnienie własne; 'global' jedna wspólna siła hamowania między wszystkimi parami."""
    if mode == 'local':
        return dL
    d = torch.diag(torch.diagonal(dL))
    if mode == 'diag':
        return d
    D = dL.shape[0]
    off = (dL.sum() - torch.diagonal(dL).sum()) / (D * (D - 1))
    return d + off * (1.0 - torch.eye(D, device=dL.device))


def stream(X, y, Xte, yte, tasks, seed, mode='local', eta=1e-3, P_fixed=None, freeze_after=None, eta_seq=None, gate=None,
           trace=None, keep_codes=False):
    """Jedno przejście po strumieniu. Zwraca miary czytnika prototypowego; opcjonalnie kody (część C) i przebieg eta (część B).
    gate: None albo dict(a, b, sign) — eta_t = 2·eta·n_t (sign = +1) albo 2·eta·(1 − n_t) (sign = −1)."""
    D = X.shape[1]
    I = torch.eye(D, device=DEV)
    L = torch.zeros(D, D, device=DEV)
    P = P_fixed if P_fixed is not None else I.clone()
    cnt = torch.zeros(100, device=DEV)
    s_in, s_out = torch.zeros(100, D, device=DEV), torch.zeros(100, D, device=DEV)
    A_out, A_in = np.full((len(tasks), len(tasks)), np.nan), np.full((len(tasks), len(tasks)), np.nan)
    Nbar, etas, step = 1.0, [], 0
    codes, Ps = ([], []) if keep_codes else (None, None)
    for t, idx in enumerate(order_stream(y.cpu().numpy(), tasks, seed)):
        idx = torch.from_numpy(idx).to(DEV)
        for b0 in range(0, len(idx), BATCH):
            b = idx[b0:b0 + BATCH]
            x, yb = X[b], y[b]
            yv = x @ P.T
            # nowość z czytnika prototypowego (przed aktualizacją)
            seen_now = cnt > 0
            if gate is not None or trace is not None:
                if int(seen_now.sum()) >= 2:
                    mu = s_out[seen_now] / cnt[seen_now][:, None]
                    p = torch.softmax(BETA_N * nrm(yv) @ nrm(mu).T, 1).topk(2, 1).values
                    u = float((1.0 - (p[:, 0] - p[:, 1])).mean())
                else:
                    u = 1.0
                Nbar += (u - Nbar) / TAU_B
                if trace is not None:
                    trace.append(Nbar)
            e = eta
            if eta_seq is not None:
                e = float(eta_seq[step])
            elif gate is not None:
                n = float(np.clip((Nbar - gate['a']) / max(gate['b'] - gate['a'], 1e-9), 0.0, 1.0))
                e = 2.0 * eta * (n if gate['sign'] > 0 else 1.0 - n)
            plastic = mode in ('local', 'global', 'diag') and P_fixed is None and not (freeze_after is not None and t > freeze_after)
            if plastic and e > 0:
                L = L + e * project(yv.T @ yv / len(b) - I, mode)
                L = 0.5 * (L + L.T)
                P = torch.linalg.inv(I + L)
            etas.append(e if plastic else 0.0)
            s_in.index_add_(0, yb, x)
            s_out.index_add_(0, yb, yv)
            cnt.index_add_(0, yb, torch.ones(len(b), device=DEV))
            if keep_codes:
                codes.append(yv.cpu().numpy())
            step += 1
        c = cnt.clamp_min(1)[:, None]
        Yte = nrm(Xte @ P.T)
        A_out[t] = acc_row(Yte @ nrm(s_out / c).T, yte, tasks, t)
        A_in[t] = acc_row(Yte @ nrm((s_in / c) @ P.T).T, yte, tasks, t)
        if keep_codes:
            Ps.append(P.cpu().numpy())
    C = torch.corrcoef((Xte @ P.T).T)
    r = {**summarize(A_out), 'acc': A_out.tolist(), 'proto_in': summarize(A_in), 'eta_mean': float(np.mean(etas)), 'eta_sum': float(np.sum(etas)),
         'chan_corr': float((C - torch.diag(torch.diagonal(C))).abs().mean())}
    return (r, np.array(etas), codes, Ps)


def readout_run(rule, eta, codes, Ps, y_stream, Xte, yte, tasks, seed):
    """Czytnik obraz po obrazie na zapisanym strumieniu kodów; test na kodach testowych z dekorelatorem z końca każdego zadania."""
    ro = Readout(Xte.shape[1], rule, eta, seed, n_out=100)
    A = np.full((len(tasks), len(tasks)), np.nan)
    i0 = 0
    for t in range(len(tasks)):
        n_t = len(y_stream[t])
        for x, lab in zip(codes[i0:i0 + n_t], y_stream[t]):
            ro.step(x, int(lab))
        i0 += n_t
        S = torch.from_numpy(ro.scores(Xte @ Ps[t].T).astype(np.float32))
        A[t] = acc_row(S, torch.from_numpy(yte), tasks, t)
    return {**summarize(A), 'acc': A.tolist()}


def prepare(a, val=False):
    Xtr, ytr, Xte, yte = load('cifar100f')
    if val:
        p = np.random.default_rng(99).permutation(len(ytr))
        nv = len(ytr) // 10
        Xte, yte, Xtr, ytr = Xtr[p[:nv]], ytr[p[:nv]], Xtr[p[nv:]], ytr[p[nv:]]
    T = [torch.from_numpy(v).to(DEV) for v in (Xtr, ytr, Xte, yte)]
    return T, (Xtr, ytr, Xte, yte)


def codes_for(T, np_data, tasks, seed, mode, eta):
    """Strumień kodów i dekorelatory po każdym zadaniu (część C)."""
    X, y, Xte, yte = T
    if mode == 'raw':
        _, _, codes, Ps = stream(X, y, Xte, yte, tasks, seed, mode='none', keep_codes=True)
    else:
        _, _, codes, Ps = stream(X, y, Xte, yte, tasks, seed, mode='local', eta=eta, keep_codes=True)
    ys = [np_data[1][i] for i in order_stream(np_data[1], tasks, seed)]
    return np.concatenate(codes), Ps, ys


def phase_tune(a):
    T, npd = prepare(a, val=True)
    tasks = task_split(100, a.tasks, 0)
    hp = {'dec': {}}
    for eta in ETAS_DEC:
        hp['dec'][str(eta)] = stream(*T, tasks, 99, mode='local', eta=eta)[0]['ACC']
        print('dec eta', eta, round(hp['dec'][str(eta)], 4), flush=True)
    eta_d = float(max(hp['dec'], key=hp['dec'].get))
    tr = []
    stream(*T, tasks, 99, mode='local', eta=eta_d, trace=tr)
    nb = np.array(tr[len(tr) // 50:])
    hp.update(eta_dec=eta_d, pilot={'a': float(np.percentile(nb, 5)), 'b': float(np.percentile(nb, 95))}, readout={})
    for code in ('raw', 'dec'):
        C, Ps, ys = codes_for(T, npd, tasks, 99, code, eta_d)
        for rule, grid in ETAS_RO.items():
            sc = {str(e): readout_run(rule, e, C, Ps, ys, npd[2], npd[3], tasks, 99)['ACC'] for e in grid}
            hp['readout'][f'{rule}_{code}'] = {'eta': float(max(sc, key=sc.get)), 'scores': sc}
            print(rule, code, sc, flush=True)
    update_json(os.path.join(RES, 'hparams.json'), f'T{a.tasks}', hp)
    print('eta_dec', eta_d, hp['pilot'], flush=True)


def phase_tune_ext(a):
    """Poprawka do prereg 8.1 (2026-11-12): optimum eta czytnika na brzegu siatki → rozszerz siatkę ×2.5 w tę stronę, najwyżej 4 wartości."""
    path = os.path.join(RES, 'hparams.json')
    hp = json.load(open(path))[f'T{a.tasks}']
    T, npd = prepare(a, val=True)
    tasks = task_split(100, a.tasks, 0)
    for code in ('raw', 'dec'):
        C, Ps, ys = codes_for(T, npd, tasks, 99, code, hp['eta_dec'])
        for rule in ETAS_RO:
            sc = {float(k): v for k, v in hp['readout'][f'{rule}_{code}']['scores'].items()}
            for _ in range(10):
                best, lo, hi = max(sc, key=sc.get), min(sc), max(sc)
                if best not in (lo, hi):
                    break
                e = best * 2.5 if best == hi else best / 2.5
                sc[e] = readout_run(rule, e, C, Ps, ys, npd[2], npd[3], tasks, 99)['ACC']
                print(rule, code, 'ext', e, round(sc[e], 4), flush=True)
            hp['readout'][f'{rule}_{code}'] = {'eta': float(max(sc, key=sc.get)), 'scores': {str(k): v for k, v in sorted(sc.items())}}
            print(rule, code, '→', hp['readout'][f'{rule}_{code}']['eta'], round(max(sc.values()), 4), flush=True)
    update_json(path, f'T{a.tasks}', hp)


def phase_run(a):
    t0 = time.time()
    hps = json.load(open(os.path.join(RES, 'hparams.json')))
    hp = hps.get(f'T{a.tasks}') or hps['T10']
    eta = hp['eta_dec']
    T, npd = prepare(a)
    X, y, Xte, yte = T
    tasks = task_split(100, a.tasks, a.order)
    seed = 1000 * a.seed + a.order
    S = lambda **k: stream(X, y, Xte, yte, tasks, seed, **k)
    r = {}
    # część A
    r['none'] = S(mode='none')[0]
    r['exact_all'] = S(mode='none', P_fixed=whitener(X, y))[0]
    m1 = torch.isin(y, torch.as_tensor(tasks[0], device=DEV))
    r['exact_task1'] = S(mode='none', P_fixed=whitener(X[m1], y[m1]))[0]
    r['local'] = S(mode='local', eta=eta)[0]
    r['local_task1'] = S(mode='local', eta=eta, freeze_after=0)[0]
    r['global'] = S(mode='global', eta=eta)[0]
    r['diag'] = S(mode='diag', eta=eta)[0]
    # część B
    g, etas, _, _ = S(mode='local', eta=eta, gate={**hp['pilot'], 'sign': 1})
    r['gate'] = g
    r['gate_anti'] = S(mode='local', eta=eta, gate={**hp['pilot'], 'sign': -1})[0]
    r['gate_const'] = S(mode='local', eta=float(etas.mean()))[0]
    r['gate_shift'] = S(mode='local', eta=eta, eta_seq=np.roll(etas, len(etas) // a.tasks // 2))[0]
    Lb = len(etas) // a.tasks
    b0 = np.arange(len(etas)) % Lb < Lb // 10
    r['gate']['eta_boundary'], r['gate']['eta_inside'] = float(etas[b0].mean()), float(etas[~b0].mean())
    # część C
    for code in ('raw', 'dec'):
        C, Ps, ys = codes_for(T, npd, tasks, seed, code, eta)
        for rule in ETAS_RO:
            r[f'{rule}_{code}'] = readout_run(rule, hp['readout'][f'{rule}_{code}']['eta'], C, Ps, ys, npd[2], npd[3], tasks, seed)
    print(f"  T{a.tasks} s{a.seed}o{a.order} none {r['none']['ACC']:.3f} local {r['local']['ACC']:.3f} exact {r['exact_all']['ACC']:.3f} global {r['global']['ACC']:.3f} "
          f"diag {r['diag']['ACC']:.3f} | gate {r['gate']['ACC']:.3f} const {r['gate_const']['ACC']:.3f} shift {r['gate_shift']['ACC']:.3f} | "
          + ' '.join(f"{k} {r[k + '_raw']['ACC']:.3f}->{r[k + '_dec']['ACC']:.3f}" for k in ETAS_RO), flush=True)
    fn = os.path.join(RES, f'T{a.tasks}_s{a.seed}_o{a.order}.json')
    json.dump({'n_tasks': a.tasks, 'seed': a.seed, 'order': a.order, 'hp': {k: hp[k] for k in ('eta_dec', 'pilot')}, 'results': r,
               'elapsed_s': time.time() - t0}, open(fn, 'w'))
    print('saved', fn, f'{time.time() - t0:.0f}s', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['tune', 'tune_ext', 'run'], required=True)
    ap.add_argument('--tasks', type=int, default=10)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--order', type=int, default=0)
    a = ap.parse_args()
    torch.set_num_threads(1)
    os.makedirs(RES, exist_ok=True)
    {'tune': phase_tune, 'tune_ext': phase_tune_ext, 'run': phase_run}[a.phase](a)


if __name__ == '__main__':
    main()
