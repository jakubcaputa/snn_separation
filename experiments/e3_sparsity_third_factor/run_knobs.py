"""
E3.12 / E3.13 — „mapa warunków”: inne sposoby sterowania rzadkością DG niż hamowanie toniczne
(prereg.md sek. 6n; protokół zapisany przed uruchomieniem, 2026-11-03).

Kod DG = binarne k-WTA napędu X·M (te same połączenia co warstwa impulsowa: fan-in 30 z „żywych”
pikseli), bez symulacji impulsowej — więc dowolne N (1000–20000) jest tanie.

  --knob kwta     (E3.12, A2 — hamowanie zależne od aktywności): nowość przesuwa f między
                  F_DENSE a F_SPARSE; warunki mod (g = +1: nowość → rzadziej), inv (g = −1),
                  stałe f o ich średnich (matched_mod, matched_inv) i matched_inv_evalrest.
  --knob recruit  (E3.13, A3 — rekrutacja rzadko używanych neuronów, analog młodych GC): f stałe
                  (F_C); przy wyborze top-k napęd neuronu j dostaje premię n·β·σ·(1 − u_j/max u);
                  warunki rec (n = nowość), rec_always (n = 1), rec_rand (n = nowość, premia dla
                  losowej permutacji neuronów), fixed (bez premii). Test bez premii.

Fazy: --phase tune (η, sieć 99, MNIST statycznie) → --phase pilot (a, b regulatora, sieć 99) →
      --phase run (sieci 0–4 × kolejności 0, 1).
Wyjście: results/e312/{hparams.json, pilot.json, {knob}_{rule}_N{N}_s{seed}_o{order}.json}
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time

import numpy as np

from learning import Controller, Readout
from model import LayerCfg, live_pixels, make_connectivity
from run_hidden import update_json
from run_split import RES
from tasks import TASKS, load_dataset, task_stream

OUT = os.path.join(RES, 'e312')
F_C, R_SPAN = 0.05, 4.0
F_DENSE, F_SPARSE = F_C * math.sqrt(R_SPAN), F_C / math.sqrt(R_SPAN)
F_GRID = np.exp(np.linspace(math.log(0.01), math.log(0.25), 25))
BETA, TAU_U = 1.0, 2000.0
ETAS = {'rstdp': [0.1, 0.25, 0.5, 1.0], 'delta': [0.01, 0.05, 0.2], 'rgate': [0.005, 0.01, 0.02, 0.05], 'fly': [0.01]}
ETAS_RETUNE = {'rstdp': [0.25, 0.5, 1.0, 2.0], 'rgate': [0.01, 0.05, 0.2, 0.5], 'delta': [0.01, 0.05, 0.2], 'fly': [0.01]}   # prereg.md sek. 6q
CHUNK = 2000


class Codes:
    """Napęd X·M i binarne k-WTA; test liczony raz na przebieg."""

    def __init__(self, N, net_seed, Xtr, Xte):
        self.M = make_connectivity(LayerCfg(n_dg=N, fan_in=30), live_pixels(Xtr), net_seed, n_in=Xtr.shape[1])['M']
        self.N, self.Xtr, self.Xte = N, Xtr, Xte
        self._te_drive = None
        self._te = {}

    def kwta(self, D, f):
        k = max(1, int(round(f * self.N)))
        idx = np.argpartition(D, -k, axis=-1)[..., -k:]
        out = np.zeros(D.shape, np.float32)
        np.put_along_axis(out, idx, 1.0, axis=-1)
        return out

    def test_idx(self, f):
        """Indeksy k aktywnych neuronów każdego obrazu testowego [n_test, k]."""
        key = round(f, 6)
        if key not in self._te:
            if self._te_drive is None:
                self._te_drive = np.concatenate([self.Xte[i:i + CHUNK] @ self.M for i in range(0, len(self.Xte), CHUNK)])
            k = max(1, int(round(f * self.N)))
            # porcjami: argpartition całości to tablica int64 [n_test, N] (1.6 GB przy N = 20 000)
            self._te[key] = np.concatenate([np.argpartition(self._te_drive[i:i + CHUNK], -k, axis=1)[:, -k:].astype(np.int32)
                                            for i in range(0, len(self._te_drive), CHUNK)])
        return self._te[key]

    def predict(self, W, f):
        """Kod binarny z dokładnie k aktywnymi: wynik wyjścia = suma wag aktywnych neuronów
        (normalizacja ĉ = c/√k jest wspólna dla wszystkich obrazów, więc argmax się nie zmienia)."""
        idx = self.test_idx(f)
        return np.concatenate([W[idx[i:i + 500]].sum(1).argmax(1) for i in range(0, len(idx), 500)])


def train(C, ytr, yte, stream, rule, eta, seed, mode, ctrl=None, f_fixed=F_C, eval_f=None, perm=None):
    """mode: 'kwta' (f z regulatora albo stałe), 'fixed', 'rec', 'rec_always', 'rec_rand'."""
    ro = Readout(C.N, rule, eta, seed)
    test_task = [np.where(np.isin(yte, t))[0] for t in TASKS]
    acc = np.full((len(TASKS), len(TASKS)), np.nan)
    u = np.zeros(C.N, np.float32)
    fs = []
    for t, seq in stream:
        for c0 in range(0, len(seq), CHUNK):
            ids = seq[c0:c0 + CHUNK]
            D = C.Xtr[ids] @ C.M
            for d, i in zip(D, ids):
                if mode == 'kwta' and ctrl is not None:
                    f = F_GRID[ctrl.level()]
                else:
                    f = f_fixed
                if mode in ('rec', 'rec_always', 'rec_rand'):
                    n = 1.0 if mode == 'rec_always' else (ctrl.n() if ctrl is not None else 0.0)
                    fresh = 1.0 - u / max(float(u.max()), 1e-9)
                    if mode == 'rec_rand':
                        fresh = fresh[perm]
                    d = d + n * BETA * float(d.std()) * fresh
                x = C.kwta(d, f)
                _, R, s = ro.step(x, int(ytr[i]))
                if ctrl is not None:
                    ctrl.update(s, R)
                u += (x - u) / TAU_U
                fs.append(f)
        pred = C.predict(ro.W, eval_f if eval_f is not None else f_fixed)
        acc[t, :t + 1] = [float((pred[idx] == yte[idx]).mean()) for idx in test_task][:t + 1]
    T = len(TASKS) - 1
    return {'ACC': float(np.nanmean(acc[T])), 'BWT': float(np.mean([acc[T, j] - acc[j, j] for j in range(T)])),
            'mean_f': float(np.mean(fs)), 'acc': acc.tolist()}


def nearest_f(f):
    return float(F_GRID[int(np.argmin(np.abs(np.log(F_GRID) - math.log(f))))])


def phase_tune(a, Xtr, ytr, Xte, yte):
    C = Codes(a.N, 99, Xtr, Xte)
    n_fit = len(Xtr) - 10_000
    order = np.random.default_rng(99).permutation(n_fit)
    V = C.kwta(Xtr[n_fit:] @ C.M, F_C)
    scores = {}
    for eta in (ETAS_RETUNE if a.hp_sub != 'e312' else ETAS)[a.rule]:
        ro = Readout(a.N, a.rule, eta, 99)
        for c0 in range(0, n_fit, CHUNK):
            ids = order[c0:c0 + CHUNK]
            for x, i in zip(C.kwta(Xtr[ids] @ C.M, F_C), ids):
                ro.step(x, int(ytr[i]))
        scores[eta] = float((ro.predict(V) == ytr[n_fit:]).mean())
    best = max(scores, key=scores.get)
    update_json(os.path.join(RES, a.hp_sub, 'hparams.json'), f'{a.rule}_N{a.N}', {'eta': best, 'val_acc': scores})
    print(a.rule, a.N, scores, '→', best, flush=True)


def phase_pilot(a, Xtr, ytr, Xte, yte):
    eta = json.load(open(os.path.join(RES, a.hp_sub, 'hparams.json')))[f'{a.rule}_N{a.N}']['eta']
    C = Codes(a.N, 99, Xtr, Xte)
    ctrl = Controller(F_GRID, F_C, F_C, signal='unc', tau=50.0, a=0.0, b=1.0)
    trace = []
    ro = Readout(a.N, a.rule, eta, 99)
    for t, seq in task_stream(ytr, 99):
        for c0 in range(0, len(seq), CHUNK):
            ids = seq[c0:c0 + CHUNK]
            for x, i in zip(C.kwta(Xtr[ids] @ C.M, F_C), ids):
                _, R, s = ro.step(x, int(ytr[i]))
                ctrl.update(s, R)
                trace.append(ctrl.Nbar)
    nb = np.array(trace[500:])
    ab = {'a': float(np.percentile(nb, 5)), 'b': float(np.percentile(nb, 95))}
    update_json(os.path.join(RES, a.hp_sub, 'pilot.json'), f'{a.rule}_N{a.N}', ab)
    print(a.rule, a.N, ab, flush=True)


def phase_run(a, Xtr, ytr, Xte, yte):
    t0 = time.time()
    key = f'{a.rule}_N{a.N}'
    eta = json.load(open(os.path.join(RES, a.hp_sub, 'hparams.json')))[key]['eta']
    pil = json.load(open(os.path.join(RES, a.hp_sub, 'pilot.json')))[key]
    seed = 1000 * a.seed + a.order_seed
    stream = task_stream(ytr, seed)
    C = Codes(a.N, a.seed, Xtr, Xte)
    mk = lambda fr, fn: Controller(F_GRID, fr, fn, signal='unc', tau=50.0, a=pil['a'], b=pil['b'])
    r = {}
    if a.knob == 'kwta':
        for name, (fr, fn) in (('mod', (F_DENSE, F_SPARSE)), ('inv', (F_SPARSE, F_DENSE))):
            r[name] = train(C, ytr, yte, stream, a.rule, eta, seed, 'kwta', mk(fr, fn), eval_f=fr)
            fm = nearest_f(r[name]['mean_f'])
            r[f'matched_{name}'] = train(C, ytr, yte, stream, a.rule, eta, seed, 'fixed', f_fixed=fm, eval_f=fm)
            if name == 'inv':
                r['matched_inv_evalrest'] = train(C, ytr, yte, stream, a.rule, eta, seed, 'fixed', f_fixed=fm, eval_f=fr)
        print(f"  {key} s{a.seed}o{a.order_seed} Δ(+1) {r['mod']['BWT'] - r['matched_mod']['BWT']:+.3f} "
              f"Δ(−1) {r['inv']['BWT'] - r['matched_inv']['BWT']:+.3f}  ACC stałe {r['matched_mod']['ACC']:.3f}", flush=True)
    else:
        perm = np.random.default_rng(5_000 + seed).permutation(a.N)
        r['fixed'] = train(C, ytr, yte, stream, a.rule, eta, seed, 'fixed')
        for mode in ('rec', 'rec_always', 'rec_rand'):
            r[mode] = train(C, ytr, yte, stream, a.rule, eta, seed, mode, mk(F_C, F_C), perm=perm)
        print(f"  {key} s{a.seed}o{a.order_seed} rec−fixed {r['rec']['BWT'] - r['fixed']['BWT']:+.3f} "
              f"rec−always {r['rec']['BWT'] - r['rec_always']['BWT']:+.3f} rec−rand {r['rec']['BWT'] - r['rec_rand']['BWT']:+.3f} "
              f"ACC fixed {r['fixed']['ACC']:.3f} rec {r['rec']['ACC']:.3f}", flush=True)
    os.makedirs(os.path.join(RES, a.out_sub), exist_ok=True)
    fn = os.path.join(RES, a.out_sub, f'{a.knob}_{key}_s{a.seed}_o{a.order_seed}.json')
    json.dump({'dataset': a.dataset, 'knob': a.knob, 'rule': a.rule, 'N': a.N, 'seed': a.seed, 'order_seed': a.order_seed, 'eta': eta,
               'pilot': pil, 'results': r, 'elapsed_s': time.time() - t0}, open(fn, 'w'))
    print('saved', fn, f'{time.time() - t0:.0f}s', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['tune', 'pilot', 'run'], required=True)
    ap.add_argument('--knob', choices=['kwta', 'recruit'], default='kwta')
    ap.add_argument('--rule', choices=list(ETAS), required=True)
    ap.add_argument('--N', type=int, default=2000)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--order-seed', type=int, default=0)
    ap.add_argument('--dataset', choices=['mnist', 'fashion', 'cifar10f'], default='mnist')
    ap.add_argument('--out-sub', default='e312', help='E3.15: e315_{dataset}; η i regulator zawsze z e312 (bez zmian, prereg.md sek. 6n)')
    ap.add_argument('--hp-sub', default='e312', help='katalog hparams/pilot (prereg.md sek. 6q: e312_cifar10f)')
    a = ap.parse_args()
    os.makedirs(os.path.join(RES, a.hp_sub), exist_ok=True)
    data = load_dataset(a.dataset)
    {'tune': phase_tune, 'pilot': phase_pilot, 'run': phase_run}[a.phase](a, *data)


if __name__ == '__main__':
    main()
