"""
e1_regime_map/run_matched_slice.py

E1x — E1′ W REŻIMIE SKRAWKA (2026-11-01; kryterium zapisane przed uruchomieniem:
calib_exvivo/README.md, sek. „E1x”, implementacja: `prereg_test`).

Po co: wynik E1′ („przy wyrównanej aktywności hamowanie fazowe nie zmienia separacji”,
STATUS sek. 3.4) policzono w reżimie z ciągłym tłem 400 Hz, przed kalibracją do skrawka.
Tu to samo pytanie w modelu skalibrowanym do danych Madara (`calib_exvivo`, punkt v4):
wejście = salwy z protokołów Madara, miary jak u Madara (per komórka, biny 10 ms).

Układ: R_in protokołu ∈ {0.5, 0.75, 0.95} × docelowa średnia częstotliwość GC
∈ {1.5, 3, 6} Hz × W_FS_GC ∈ {0, 1, 2, 4, 8} × sieci 0–4.
1) bisekcja po K_GC (hamowanie TONICZNE; zróżnicowanie między GC SD 2.5 bez zmian),
   aż średnia częstotliwość GC trafi w cel (1 powtórzenie każdego z 5 pociągów);
2) pomiar: 5 powtórzeń (jak u Oli i Kingi), inny szum; dla każdego GC z częstotliwością
   > 0.2 Hz: R_w, R_b, separacja R_in − R_b, dyskryminowalność R_w − R_b; mediany po GC.

Użycie:
    python run_matched_slice.py --seeds 0 --jobs 16        # jedna sieć (45 punktów)
    python run_matched_slice.py --analyze                  # scalenie + kryterium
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

from calib_exvivo.grid_v4 import cfg_for            # noqa: E402
from dg_core import io_madar as M                   # noqa: E402
from dg_core import make_connectivity               # noqa: E402
from dg_core.exvivo import K_GC_VREST76, run_protocol  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'results', 'matched_slice')
PROTOCOLS = {0.50: '10Hz_R0.500_CorrelatedPoisson.prt.axgx', 0.75: '10Hz_R0.750_CorrelatedPoisson.prt.axgx',
             0.95: '10Hz_R0.950_CorrelatedPoisson.prt.axgx'}
RATES = [1.5, 3.0, 6.0]
W_FS = [0.0, 1.0, 2.0, 4.0, 8.0]
TAU_IN, K_SD = 8.0, 2.5                             # najlepszy punkt v4
RATE_TOL = 0.15                                     # trafienie: |fr − cel| ≤ 15% celu
K_RANGE = (-15.0, 35.0)
N_ITER = 8
FR_MIN = 0.2

# kryterium (calib_exvivo/README.md, sek. E1x)
METRICS = ('sep', 'disc')
ALPHA = 0.05
EQUIV = 0.10                                        # granica równoważności zmiany na pełnym zakresie W


def mean_rate(cfg, conn, stim, seed):
    run = run_protocol(cfg, conn, stim, n_repeats=1, seed=seed, jobs=1)
    return float(np.mean([sum(len(t) for t in cell) / (len(cell) * 2.0) for cell in run['gc']]))


def solve_k(base, conn, stim, target, seed):
    f = lambda k: mean_rate(replace(base, K_GC=k), conn, stim, seed)
    lo, hi = K_RANGE
    a_lo, a_hi = f(lo), f(hi)
    if a_lo < target:
        return lo, a_lo
    if a_hi > target:
        return hi, a_hi
    best = (hi, a_hi)
    for _ in range(N_ITER):
        mid = 0.5 * (lo + hi)
        a = f(mid)
        if abs(a - target) < abs(best[1] - target):
            best = (mid, a)
        if abs(a - target) <= RATE_TOL * target:
            return mid, a
        lo, hi = (mid, hi) if a > target else (lo, mid)
    return best


def run_point(args):
    r_in, rate, w, seed = args
    stim = M.read_protocol(M._index()[PROTOCOLS[r_in]])
    base = cfg_for(K_GC_VREST76, TAU_IN, K_SD, w, False, 0.0)
    conn = make_connectivity(base, seed=seed)
    k, fr_hit = solve_k(base, conn, stim, rate, seed=100 + seed)   # run_protocol mnoży ziarno przez ~1e6 (limit Briana 2**32)
    cfg = replace(base, K_GC=k)
    run = run_protocol(cfg, conn, stim, n_repeats=5, seed=200 + seed, jobs=1)
    rows = []
    for cell in run['gc']:
        fr = sum(len(t) for t in cell) / (len(cell) * 2.0)
        if fr <= FR_MIN:
            continue
        s = M.similarity(stim, cell, 0.010)
        rows.append((s['R_in'], s['R_w'], s['R_b']))
    R = np.array(rows) if rows else np.full((1, 3), np.nan)
    fr_all = [sum(len(t) for t in c) / (len(c) * 2.0) for c in run['gc']]
    fs_all = [sum(len(t) for t in c) / (len(c) * 2.0) for c in run['fs']]
    return {'R_in_target': r_in, 'rate_target': rate, 'W_FS_GC': w, 'seed': seed,
            'K_GC': k, 'fr_hit': fr_hit, 'fr_measured': float(np.mean(fr_all)),
            'matched': bool(abs(fr_hit - rate) <= RATE_TOL * rate),
            'frac_responsive': float(np.mean(np.array(fr_all) > FR_MIN)), 'fs_rate': float(np.mean(fs_all)),
            'n_cells': len(rows), 'R_in': float(np.nanmedian(R[:, 0])),
            'R_w': float(np.nanmedian(R[:, 1])), 'R_b': float(np.nanmedian(R[:, 2])),
            'sep': float(np.nanmedian(R[:, 0] - R[:, 2])), 'disc': float(np.nanmedian(R[:, 1] - R[:, 2]))}


def prereg_test(rows):
    """Kryterium zapisane przed uruchomieniem (calib_exvivo/README.md, sek. E1x)."""
    from scipy import stats
    n_tests = len(PROTOCOLS) * len(RATES) * len(METRICS)
    thr = ALPHA / n_tests
    cells = {}
    for m in METRICS:
        for rate in RATES:
            for r_in in PROTOCOLS:
                pts = [r for r in rows if r['matched'] and r['rate_target'] == rate and r['R_in_target'] == r_in
                       and np.isfinite(r[m])]
                if len(pts) < 6:
                    cells[(m, rate, r_in)] = None
                    continue
                x = np.array([p['W_FS_GC'] for p in pts])
                y = np.array([p[m] for p in pts])
                lr = stats.linregress(x, y)
                span = max(W_FS) - min(W_FS)
                tcrit = stats.t.ppf(0.975, len(pts) - 2)
                ci = ((lr.slope - tcrit * lr.stderr) * span, (lr.slope + tcrit * lr.stderr) * span)
                cells[(m, rate, r_in)] = {'slope': lr.slope, 'p': lr.pvalue, 'change_full_range': lr.slope * span,
                                          'ci95_change': ci, 'n': len(pts), 'sig': lr.pvalue < thr,
                                          'equiv': ci[0] > -EQUIV and ci[1] < EQUIV}
    r_ins = list(PROTOCOLS)
    dependencies = []
    for (m, rate, r_in), c in cells.items():
        if not c or not c['sig']:
            continue
        i = r_ins.index(r_in)
        for j in (i - 1, i + 1):
            if 0 <= j < len(r_ins):
                n = cells.get((m, rate, r_ins[j]))
                if n and n['sig'] and np.sign(n['slope']) == np.sign(c['slope']):
                    if (m, rate, r_in) not in dependencies:
                        dependencies.append((m, rate, r_in))
    tested = [c for c in cells.values() if c]
    verdict = ('ZALEŻNOŚĆ (wynik E1′ się nie przenosi)' if dependencies else
               'BRAK EFEKTU POTWIERDZONY (równoważność w każdej komórce)' if tested and all(c['equiv'] for c in tested) else
               'BRAK ZALEŻNOŚCI, ALE NIEROZSTRZYGAJĄCE (równoważność nie we wszystkich komórkach)')
    return {'threshold_p': thr, 'n_tests': n_tests, 'dependencies': dependencies, 'verdict': verdict,
            'cells': {f'{m}|{rate}|{r_in}': c for (m, rate, r_in), c in cells.items()}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, nargs='+', default=[0, 1, 2, 3, 4])
    ap.add_argument('--jobs', type=int, default=16)
    ap.add_argument('--quick', action='store_true', help='1 R_in × 1 częstotliwość × W {0, 4}')
    ap.add_argument('--analyze', action='store_true')
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.analyze:
        rows = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(OUT, 'pt_*.json')))]
        res = prereg_test(rows)
        res['n_points'] = len(rows)
        res['n_matched'] = sum(r['matched'] for r in rows)
        json.dump(res, open(os.path.join(HERE, 'results', 'matched_slice_summary.json'), 'w'), indent=1, default=str)
        print(f"punkty {res['n_points']}, trafione {res['n_matched']}; próg p {res['threshold_p']:.4f}")
        for k, c in res['cells'].items():
            if c:
                print(f"  {k:18s} zmiana 0→8: {c['change_full_range']:+.3f} [{c['ci95_change'][0]:+.3f}, "
                      f"{c['ci95_change'][1]:+.3f}] p={c['p']:.3g} n={c['n']}")
        print('WERDYKT:', res['verdict'], res['dependencies'])
        return
    grid = ([(0.75, 3.0, w, s) for w in (0.0, 4.0) for s in a.seeds] if a.quick else
            [(r, f, w, s) for s in a.seeds for r in PROTOCOLS for f in RATES for w in W_FS])
    todo = [g for g in grid if not os.path.exists(os.path.join(OUT, 'pt_{}_{}_{}_{}.json'.format(*g)))]
    print(f'E1x: {len(todo)}/{len(grid)} punktów do policzenia', flush=True)
    t0 = time.time()
    from multiprocessing import Pool
    with Pool(a.jobs) as p:
        for row in p.imap_unordered(run_point, todo):
            fn = os.path.join(OUT, 'pt_{}_{}_{}_{}.json'.format(row['R_in_target'], row['rate_target'],
                                                                row['W_FS_GC'], row['seed']))
            json.dump(row, open(fn, 'w'))
            print(f"  R_in {row['R_in_target']} cel {row['rate_target']} Hz W {row['W_FS_GC']} s{row['seed']}: "
                  f"K {row['K_GC']:.2f} fr {row['fr_hit']:.2f}/{row['fr_measured']:.2f} sep {row['sep']:.3f} "
                  f"disc {row['disc']:.3f} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == '__main__':
    main()
