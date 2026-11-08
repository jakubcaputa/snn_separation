"""
E3.19 — mapa wariantów przełączania podsieci (prereg.md sek. 6u).
Fazy: --phase prep (θ detektora `inf`: sieć 99, stały kod) → --phase run. Parametry sieci i regulatora z E3.17.
Wyjście: results/e319/{theta.json, {scen}_D{D}_H{H}_s{seed}_o{order}.json}
"""
from __future__ import annotations

import argparse
import json
import os
import time
from types import SimpleNamespace

import numpy as np
import torch

from learning import Controller
from run_hidden import update_json
from run_knobs import F_C, F_GRID
from run_scenarios import Tasks, train
from run_split import RES

VARIANTS = {'base': {}, 'frac10': {'frac': 0.10}, 'frac50': {'frac': 0.50}, 'max5': {'max_ctx': 5}, 'max20': {'max_ctx': 20},
            'gap6000': {'min_gap': 6000}, 'ens': {'test_rule': 'ens'}, 'loss': {'detector': 'loss'},
            'inf': {'detector': 'inf'}, 'inf_max20': {'detector': 'inf', 'max_ctx': 20}}


VARIANTS_E320 = {'hold': {'detector': 'inf_hold'}, 'hold_gap6000': {'detector': 'inf_hold', 'min_gap': 6000},
                 'hold_max20': {'detector': 'inf_hold', 'max_ctx': 20}, 'hold_gap6000_max20': {'detector': 'inf_hold', 'min_gap': 6000, 'max_ctx': 20}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=['prep', 'run'], required=True)
    ap.add_argument('--scen', required=True)
    ap.add_argument('--D', type=int, default=1)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--order-seed', type=int, default=0)
    ap.add_argument('--dataset', default='mnist')
    ap.add_argument('--hp-sub', default='e317')
    ap.add_argument('--out-sub', default='e319')
    ap.add_argument('--e322', action='store_true', help='prereg.md sek. 6x: potwierdzenie hold_gap6000')
    ap.add_argument('--theta-sub', default='e319')
    ap.add_argument('--e320', action='store_true', help='prereg.md sek. 6v: tylko warianty inf_hold; θ z e319, porównania z e319 (te same sieci)')
    a = ap.parse_args()
    torch.set_num_threads(1)
    t0 = time.time()
    key = f'{a.scen}_D{a.D}_H2000'
    h = json.load(open(os.path.join(RES, a.hp_sub, 'hparams.json')))[key]
    T = Tasks(a.scen, a.dataset)
    net = SimpleNamespace(D=a.D, H=2000)
    out = os.path.join(RES, a.out_sub)
    os.makedirs(out, exist_ok=True)
    if a.phase == 'prep':
        tr = []
        train(T, net, h['lr'], 99, T.stream(99), conf_trace=tr)
        theta = float(np.percentile(tr, 10))
        update_json(os.path.join(out, 'theta.json'), key, theta)
        print(key, 'theta', theta, flush=True)
        return
    theta = json.load(open(os.path.join(RES, a.theta_sub, 'theta.json')))[key]
    seed = 1000 * a.seed + a.order_seed
    stream = T.stream(seed)
    mk = lambda: Controller(F_GRID, F_C, F_C, signal='unc', tau=50.0, a=h['pilot']['a'], b=h['pilot']['b'])
    if a.e322:
        Tr = lambda **k: train(T, net, h['lr'], seed, stream, **k)
        r = {'fixed': Tr(), 'ewc': Tr(lam=h['lam']), 'ctx_o': Tr(mode='ctx_o'), 'er1000': Tr(dense=True, er=1000),
             'hold_gap6000': Tr(mode='ctx_n', ctrl=mk(), theta=theta, **VARIANTS_E320['hold_gap6000'])}
        g = np.random.default_rng(9000 + seed)
        at = sorted(g.integers(0, r['hold_gap6000']['n_seen'], len(r['hold_gap6000']['switches'])).tolist())
        r['hold_rand'] = Tr(mode='ctx_rand', switch_at=at)
        fn = os.path.join(out, f'{key}_s{a.seed}_o{a.order_seed}.json')
        json.dump({'dataset': a.dataset, 'scen': a.scen, 'D': a.D, 'seed': a.seed, 'order_seed': a.order_seed, 'theta': theta, 'results': r,
                   'elapsed_s': time.time() - t0}, open(fn, 'w'))
        print('saved', fn, {k: round(v['ACC'], 3) for k, v in r.items()}, flush=True)
        return
    r = {} if a.e320 else {'fixed': train(T, net, h['lr'], seed, stream), 'ctx_o': train(T, net, h['lr'], seed, stream, mode='ctx_o')}
    for name, kw in (VARIANTS_E320 if a.e320 else VARIANTS).items():
        r[name] = train(T, net, h['lr'], seed, stream, mode='ctx_n', ctrl=mk(), theta=theta, **kw)
        print(f"  {key} s{a.seed}o{a.order_seed} {name}: ACC {r[name]['ACC']:.3f} old {r[name]['old_final']:.3f} n_ctx {r[name]['n_ctx']}", flush=True)
    if not a.e320:
        g = np.random.default_rng(9000 + seed)
        at = sorted(g.integers(0, r['base']['n_seen'], len(r['base']['switches'])).tolist())
        r['base_rand'] = train(T, net, h['lr'], seed, stream, mode='ctx_rand', switch_at=at)
    fn = os.path.join(out, f'{key}_s{a.seed}_o{a.order_seed}.json')
    json.dump({'dataset': a.dataset, 'scen': a.scen, 'D': a.D, 'seed': a.seed, 'order_seed': a.order_seed, 'hp': h, 'theta': theta,
               'results': r, 'elapsed_s': time.time() - t0}, open(fn, 'w'))
    print('saved', fn, f'{time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
