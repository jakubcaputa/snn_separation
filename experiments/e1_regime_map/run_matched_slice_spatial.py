"""
E1xs — E1′ w reżimie skrawka, separacja PRZESTRZENNA (calib_exvivo/README.md, sek. E1xs; zapisane 2026-11-07, przed uruchomieniem).
Jak run_matched_slice.py (E1x), ale wzorzec wskazuje, które GC dostają salwy, a separację mierzymy na wektorach częstotliwości populacji (jak E1′).
Użycie: python run_matched_slice_spatial.py --seeds 0 --jobs 16 | --analyze
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from calib_exvivo.grid_v4 import cfg_for                                # noqa: E402
from dg_core import make_connectivity, make_patterns, simulate          # noqa: E402
from dg_core.exvivo import K_GC_VREST76, pattern_volley_input, poisson_train  # noqa: E402
from run_matched_slice import (ALPHA, EQUIV, K_RANGE, K_SD, N_ITER, RATE_TOL, RATES,  # noqa: E402
                               TAU_IN, W_FS)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'results', 'matched_slice_spatial')
R_INS = [0.5, 0.75, 0.9]
N_PAT, P_ACTIVE = 4, 0.25
FS_SCALE = False      # E1xs2 (calib_exvivo/README.md): W_PP_FS × 1/p_active, żeby FS dostawały taki napęd jak przy pełnej salwie


def sweep(cfg, conn, pattern, pulses, seed):
    from brian2 import seed as bseed
    bseed(int(seed))
    np.random.seed(int(seed))
    idx, ts = pattern_volley_input(cfg, pattern, pulses)
    out = simulate(cfg, idx, ts, conn)
    sweep.fs.append(float(out['fs_rates'].mean()))
    return out['gc_rates']


sweep.fs = []


def corr(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else float('nan')


def run_point(args):
    r_in, rate, w, seed = args
    base = cfg_for(K_GC_VREST76, TAU_IN, K_SD, w, False, 0.0)
    if FS_SCALE:
        base = replace(base, W_PP_FS=base.W_PP_FS / P_ACTIVE)
    conn = make_connectivity(base, seed=seed)
    pats, r_in_meas = make_patterns(base.N_GC, N_PAT, r_in, P_ACTIVE, seed=100 + seed)
    pulses = poisson_train(10.0, base.T_ms, np.random.default_rng(300 + seed))
    f = lambda k: float(np.mean([sweep(replace(base, K_GC=k), conn, pats[j], pulses, 1000 + seed).mean() for j in (0, 1)]))
    lo, hi = K_RANGE
    a_lo, a_hi = f(lo), f(hi)
    if a_lo < rate:
        k, hit = lo, a_lo
    elif a_hi > rate:
        k, hit = hi, a_hi
    else:
        k, hit = hi, a_hi
        for _ in range(N_ITER):
            mid = 0.5 * (lo + hi)
            am = f(mid)
            if abs(am - rate) < abs(hit - rate):
                k, hit = mid, am
            if abs(am - rate) <= RATE_TOL * rate:
                k, hit = mid, am
                break
            lo, hi = (mid, hi) if am > rate else (lo, mid)
    cfg = replace(base, K_GC=k)
    sweep.fs.clear()
    A = [sweep(cfg, conn, pats[j], pulses, 2000 + 10 * seed + j) for j in range(N_PAT)]
    fs_rate = float(np.mean(sweep.fs))
    B = [sweep(cfg, conn, pats[j], pulses, 3000 + 10 * seed + j) for j in range(N_PAT)]
    between = np.nanmean([corr(A[i], A[j]) for i in range(N_PAT) for j in range(i + 1, N_PAT)])
    rep = np.nanmean([corr(A[j], B[j]) for j in range(N_PAT)])
    return {'R_in_target': r_in, 'r_in': r_in_meas, 'rate_target': rate, 'W_FS_GC': w, 'seed': seed, 'K_GC': k, 'fr_hit': hit,
            'matched': bool(abs(hit - rate) <= RATE_TOL * rate), 'fr_measured': float(np.mean([x.mean() for x in A])),
            'frac_active': float(np.mean([(x > 0.5).mean() for x in A])), 'r_between': float(between), 'r_rep': float(rep),
            'dec': float(r_in_meas - between), 'disc': float(rep - between), 'fs_rate': fs_rate}


def prereg_test(rows):
    from scipy import stats
    metrics = ('dec', 'disc')
    thr = ALPHA / (len(R_INS) * len(RATES) * len(metrics))
    cells = {}
    for m in metrics:
        for rate in RATES:
            for r_in in R_INS:
                pts = [r for r in rows if r['matched'] and r['rate_target'] == rate and r['R_in_target'] == r_in and np.isfinite(r[m])]
                if len(pts) < 6:
                    cells[(m, rate, r_in)] = None
                    continue
                lr = stats.linregress([p['W_FS_GC'] for p in pts], [p[m] for p in pts])
                span = max(W_FS) - min(W_FS)
                tc = stats.t.ppf(0.975, len(pts) - 2)
                ci = ((lr.slope - tc * lr.stderr) * span, (lr.slope + tc * lr.stderr) * span)
                cells[(m, rate, r_in)] = {'change_full_range': lr.slope * span, 'ci95_change': ci, 'p': lr.pvalue, 'n': len(pts),
                                          'sig': lr.pvalue < thr, 'equiv': ci[0] > -EQUIV and ci[1] < EQUIV, 'slope': lr.slope}
    deps = []
    for (m, rate, r_in), c in cells.items():
        if c and c['sig']:
            i = R_INS.index(r_in)
            for j in (i - 1, i + 1):
                n = cells.get((m, rate, R_INS[j])) if 0 <= j < len(R_INS) else None
                if n and n['sig'] and np.sign(n['slope']) == np.sign(c['slope']) and (m, rate, r_in) not in deps:
                    deps.append((m, rate, r_in))
    tested = [c for c in cells.values() if c]
    verdict = ('ZALEŻNOŚĆ' if deps else 'BRAK EFEKTU POTWIERDZONY' if tested and all(c['equiv'] for c in tested) else 'BRAK ZALEŻNOŚCI, NIEROZSTRZYGAJĄCE')
    return {'threshold_p': thr, 'dependencies': deps, 'verdict': verdict, 'cells': {f'{m}|{r}|{ri}': c for (m, r, ri), c in cells.items()}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, nargs='+', default=[0, 1, 2, 3, 4])
    ap.add_argument('--jobs', type=int, default=16)
    ap.add_argument('--analyze', action='store_true')
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--fs-scale', action='store_true', help='E1xs2')
    a = ap.parse_args()
    global OUT, FS_SCALE
    if a.fs_scale:
        FS_SCALE, OUT = True, OUT + '_fs'
    os.makedirs(OUT, exist_ok=True)
    if a.analyze:
        rows = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(OUT, 'pt_*.json')))]
        res = prereg_test(rows)
        res['n_points'], res['n_matched'] = len(rows), sum(r['matched'] for r in rows)
        res['fs_rate_W_gt0'] = float(np.mean([r.get('fs_rate', np.nan) for r in rows if r['W_FS_GC'] > 0]))
        json.dump(res, open(OUT + '_summary.json', 'w'), indent=1, default=str)
        print('FS (W > 0):', res['fs_rate_W_gt0'])
        print(f"punkty {res['n_points']}, trafione {res['n_matched']}")
        for k, c in res['cells'].items():
            if c:
                print(f"  {k:16s} zmiana 0→8: {c['change_full_range']:+.3f} [{c['ci95_change'][0]:+.3f}, {c['ci95_change'][1]:+.3f}] p={c['p']:.3g}")
        print('WERDYKT:', res['verdict'], res['dependencies'])
        return
    grid = ([(0.75, 3.0, w, s) for w in (0.0, 4.0) for s in a.seeds] if a.quick else
            [(r, f, w, s) for s in a.seeds for r in R_INS for f in RATES for w in W_FS])
    todo = [g for g in grid if not os.path.exists(os.path.join(OUT, 'pt_{}_{}_{}_{}.json'.format(*g)))]
    print(f'E1xs: {len(todo)}/{len(grid)}', flush=True)
    t0 = time.time()
    from multiprocessing import Pool
    with Pool(a.jobs) as p:
        for row in p.imap_unordered(run_point, todo):
            json.dump(row, open(os.path.join(OUT, 'pt_{}_{}_{}_{}.json'.format(row['R_in_target'], row['rate_target'], row['W_FS_GC'], row['seed'])), 'w'))
            print(f"  R_in {row['R_in_target']} {row['rate_target']} Hz W {row['W_FS_GC']} s{row['seed']}: K {row['K_GC']:.2f} fr {row['fr_hit']:.2f} "
                  f"dec {row['dec']:.3f} disc {row['disc']:.3f} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == '__main__':
    main()
