"""
E3.10 — czy sterowanie rzadkością daje coś ponad standardową korektę przechylenia wyjść?
(prereg.md sek. 6l; kryteria zapisane przed uruchomieniem, 2026-11-01)

E3.9: przy czytnikach z osłabianiem zapominanie to głównie przewaga nowych klas, a „nowość →
gęściej” ogranicza przejmowanie starych obrazów. Standardowa korekta tego przechylenia bez dostępu
do starych danych to WA (weight aligning; Zhao i in. 2020, CVPR): po nauce zadania t wagi wyjść
klas zadania t mnożymy przez γ = średnia ‖w_k‖ klas starszych zadań / średnia ‖w_k‖ klas zadania t
(dalsza nauka startuje z wyrównanych wag). Pytanie: czy przewaga „nowość → gęściej” przetrwa WA?

Warunki (czytniki rstdp, delta; WA wyłączone / włączone): mod (g = +1), matched_mod, inv (g = −1),
matched_inv, matched_inv_evalrest — jak w E3.8/E3.9. `rgate` pominięty: normalizuje kolumny wag,
więc WA nic w nim nie zmienia.
Użycie: python run_wa.py --neuron izh --seed 0 --order-seed 0
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

from learning import Controller, Readout
from run_mechanism import Ctx
from run_split import RES, nearest_by_f
from tasks import TASKS

RULES = ('rstdp', 'delta')


def weight_align(W, t):
    """WA po zadaniu t: wyrównaj średnią normę wag klas zadania t do średniej klas starszych."""
    if t == 0:
        return
    old = [c for j in range(t) for c in TASKS[j]]
    new = list(TASKS[t])
    n = np.linalg.norm(W, axis=0)
    if n[new].mean() > 0:
        W[:, new] *= n[old].mean() / n[new].mean()


def train(ctx, rule, eta, level_fn, ctrl, eval_level, wa):
    ro = Readout(ctx.codes.shape[2], rule, eta, ctx.seed)
    acc = np.full((len(TASKS), len(TASKS)), np.nan)
    used = []
    C_eval = ctx.test_codes(eval_level)
    for t, seq in ctx.stream:
        for i in seq:
            l = level_fn()
            _, R, s = ro.step(np.asarray(ctx.codes[i, l, :], np.float32), int(ctx.ytr[i]))
            if ctrl is not None:
                ctrl.update(s, R)
            used.append(l)
        if wa:
            weight_align(ro.W, t)
        pred = ro.predict(C_eval)
        acc[t, :t + 1] = [float((pred[idx] == ctx.yte[idx]).mean()) for idx in ctx.test_task][:t + 1]
    T = len(TASKS) - 1
    return {'ACC': float(np.nanmean(acc[T])), 'BWT': float(np.mean([acc[T, j] - acc[j, j] for j in range(T)])),
            'mean_level_f': float(np.mean([ctx.f_mean[l] for l in used])), 'acc': acc.tolist()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--neuron', choices=['izh', 'lif'], required=True)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--order-seed', type=int, default=0)
    a = ap.parse_args()
    t0 = time.time()
    ctx = Ctx(a.neuron, a.seed, a.order_seed)
    hp, fm = ctx.hp, ctx.f_mean
    out = {'neuron': a.neuron, 'seed': a.seed, 'order_seed': a.order_seed, 'rules': {}}
    for rule in RULES:
        h = hp[a.neuron][rule]
        ch = {k: v for k, v in hp['controller'][f'{a.neuron}_{rule}'].items() if k in ('signal', 'a', 'b', 'tau')}
        ch.setdefault('tau', hp.get('tau', 50.0))
        out['rules'][rule] = {}
        for wa in (False, True):
            r = {}
            for name, (f_rest, f_novel) in (('mod', (h['f_dense'], h['f_sparse'])), ('inv', (h['f_sparse'], h['f_dense']))):
                ctrl = Controller(fm, f_rest, f_novel, **ch)
                l_rest = nearest_by_f(fm, f_rest)
                r[name] = train(ctx, rule, h['eta'], ctrl.level, ctrl, l_rest, wa)
                lm = nearest_by_f(fm, r[name]['mean_level_f'])
                r[f'matched_{name}'] = train(ctx, rule, h['eta'], lambda: lm, None, lm, wa)
                if name == 'inv':
                    r['matched_inv_evalrest'] = train(ctx, rule, h['eta'], lambda: lm, None, l_rest, wa)
            out['rules'][rule]['wa' if wa else 'plain'] = r
            print(f"  {rule:6s} WA={int(wa)}  BWT stałe {r['matched_inv']['BWT']:+.3f}  gęściej {r['inv']['BWT']:+.3f} "
                  f"(Δ {r['inv']['BWT'] - r['matched_inv']['BWT']:+.3f})  rzadziej Δ {r['mod']['BWT'] - r['matched_mod']['BWT']:+.3f}  "
                  f"ACC stałe {r['matched_inv']['ACC']:.3f} gęściej {r['inv']['ACC']:.3f}", flush=True)
    out['elapsed_s'] = time.time() - t0
    os.makedirs(os.path.join(RES, 'e310'), exist_ok=True)
    fn = os.path.join(RES, 'e310', f'{a.neuron}_s{a.seed}_o{a.order_seed}.json')
    json.dump(out, open(fn, 'w'))
    print('saved', fn, f'{time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()
