"""
P2 (README, „P2 — identyfikowalność”; kryteria zapisane 2026-12-10 przed uruchomieniem): profil straty po bloku tonicznym gabazyny
z ponowną optymalizacją pozostałych osi, alternatywa „tylko blok fazowy 71%”, bootstrap po 7 parach komórek.
Użycie (z experiments/): python -m calib_exvivo.grid_p2 --chunk 0 --n-chunks 2 --jobs 16 | --analyze
"""
from __future__ import annotations

import argparse
import glob
import itertools
import json
import math
import os
import time

import numpy as np

from calib_exvivo.grid import PROTOCOL, TARGET, k_for_vrest, summarize
from dg_core import DGConfig, make_connectivity
from dg_core import io_madar as M
from dg_core.exvivo import EXVIVO_BEST, exvivo_config, run_protocol

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'results', 'p2')
TONIC = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
PHASIC = [0.3, 0.71]
W_FS = [2.0, 4.0, 8.0, 12.0]
K_SD = [2.5, 5.0]
TAU = 8.0
N_BOOT = 2000


def cfg(K, ksd, wfs, ph, ton):
    b = dict(EXVIVO_BEST)
    b['W_FS_GC'] = wfs
    Wv, p = b.pop('W_volley'), b.pop('p_rel')
    return exvivo_config(DGConfig(K_GC=K, tau_in_gc=TAU, K_GC_sd=ksd), Wv, p, gabazine_block=ph, gabazine_tonic_block=ton, **b)


def fr_cells(run):
    return np.array([sum(len(t) for t in cell) / (len(cell) * 2.0) for cell in run['gc']])


def run(a):
    os.makedirs(OUT, exist_ok=True)
    stim = M.read_protocol(M._index()[PROTOCOL])
    K = k_for_vrest(-76.0)
    pts = list(itertools.product(K_SD, W_FS, PHASIC, TONIC))
    for ksd, wfs, ph, ton in pts[a.chunk::a.n_chunks]:
        fn = os.path.join(OUT, f'pt_ksd{ksd}_fs{wfs}_ph{ph}_ton{ton}.json')
        if os.path.exists(fn):
            continue
        t0 = time.time()
        cfn = os.path.join(OUT, f'ctrl_ksd{ksd}_fs{wfs}.json')
        if os.path.exists(cfn):
            ctrl = json.load(open(cfn))
        else:
            c = cfg(K, ksd, wfs, 0.0, 0.0)
            r = run_protocol(c, make_connectivity(c, seed=0), stim, n_repeats=10, seed=0, jobs=a.jobs)
            ctrl = {'summary': summarize(r, stim), 'fr': fr_cells(r).tolist()}
            json.dump(ctrl, open(cfn, 'w'))
        g = cfg(K, ksd, wfs, ph, ton)
        r = run_protocol(g, make_connectivity(g, seed=0), stim, n_repeats=10, seed=0, jobs=a.jobs)
        fc, fg = np.array(ctrl['fr']), fr_cells(r)
        ok = fc > 0.2
        ratio = fg[ok] / fc[ok]
        rec = {'K_GC_sd': ksd, 'W_FS_GC': wfs, 'phasic': ph, 'tonic': ton, 'control': ctrl['summary'], 'gabazine': summarize(r, stim),
               'ratio_median': float(np.median(ratio)), 'ratio_q25': float(np.percentile(ratio, 25)), 'ratio_q75': float(np.percentile(ratio, 75)),
               'elapsed_s': time.time() - t0}
        json.dump(rec, open(fn, 'w'))
        print(f"ksd {ksd} W {wfs} ph {ph} ton {ton}: GC {rec['control']['gc_fr']:.2f} Hz ×{rec['ratio_median']:.2f} "
              f"Rw {rec['control']['gc_rw']:.2f}→{rec['gabazine']['gc_rw']:.2f} ({rec['elapsed_s']:.0f}s)", flush=True)


def loss_nofs(r, t):
    lg = lambda a, b: (math.log(max(a, 1e-3)) - math.log(b)) ** 2
    ab = lambda a, b: (a - b) ** 2 if np.isfinite(a) else 1.0
    c, g = r['control'], r['gabazine']
    return (lg(c['gc_fr'], t['gc_fr']) + lg(max(r['ratio_median'], 1e-3), t['gzn_ratio']) + ab(c['gc_rw'], t['gc_rw'])
            + ab(c['gc_rb'], t['gc_rb']) + ab(g['gc_rw'], t['gzn_rw']) + ab(g['gc_rb'], t['gzn_rb']))


def analyze():
    R = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(OUT, 'pt_*.json')))]
    d = json.load(open(os.path.join(HERE, 'results', 'madar_targets.json')))
    bef, aft = d['gc_before_gzn']['bin10ms_rep10'], d['gc_after_gzn']['bin10ms_rep10']
    P = np.array([[b['fr_hz'], a['fr_hz'], b['R_w'], b['R_b'], a['R_w'], a['R_b']] for b, a in zip(bef, aft)])
    def targets(idx):
        x = P[idx]
        return {'gc_fr': float(np.median(x[:, 0])), 'gzn_ratio': float(np.median(x[:, 1] / np.maximum(x[:, 0], 1e-9))),
                'gc_rw': float(np.median(x[:, 2])), 'gc_rb': float(np.median(x[:, 3])), 'gzn_rw': float(np.median(x[:, 4])), 'gzn_rb': float(np.median(x[:, 5]))}
    t0 = {k: TARGET[k] for k in ('gc_fr', 'gc_rw', 'gc_rb', 'gzn_ratio', 'gzn_rw', 'gzn_rb')}
    L = np.array([loss_nofs(r, t0) for r in R])
    prof = {ton: float(min(L[i] for i, r in enumerate(R) if r['tonic'] == ton)) for ton in TONIC}
    best = R[int(np.argmin(L))]
    rng = np.random.default_rng(0)
    bt = []
    for _ in range(N_BOOT):
        t = targets(rng.integers(0, len(P), len(P)))
        bt.append(R[int(np.argmin([loss_nofs(r, t) for r in R]))]['tonic'])
    bt = np.array(bt)
    q25 = float(np.percentile(P[:, 1] / P[:, 0], 25))
    max_ratio_t0 = max(r['ratio_median'] for r in R if r['tonic'] == 0.0)
    arg_t0 = max((r for r in R if r['tonic'] == 0.0), key=lambda r: r['ratio_median'])
    res = {'n_points': len(R), 'profile_min_loss': prof, 'best': {k: best[k] for k in ('K_GC_sd', 'W_FS_GC', 'phasic', 'tonic', 'ratio_median')} | {'loss': float(L.min())},
           'boot_frac_tonic_gt0': float((bt > 0).mean()), 'boot_tonic_dist': {str(k): float((bt == k).mean()) for k in TONIC},
           'data_ratio_q25': q25, 'max_ratio_tonic0': max_ratio_t0, 'max_ratio_tonic0_point': {k: arg_t0[k] for k in ('K_GC_sd', 'W_FS_GC', 'phasic')},
           'H_T1': bool((bt > 0).mean() >= 0.95), 'H_T2': bool(max_ratio_t0 < q25)}
    json.dump(res, open(os.path.join(HERE, 'results', 'p2_summary.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))
    for ton in TONIC:
        rows = sorted([(loss_nofs(r, t0), r) for r in R if r['tonic'] == ton], key=lambda x: x[0])[:2]
        for l, r in rows:
            print(f"ton {ton}: loss {l:.3f} ph {r['phasic']} W {r['W_FS_GC']} ksd {r['K_GC_sd']} ×{r['ratio_median']:.2f} GC {r['control']['gc_fr']:.2f} "
                  f"Rw {r['control']['gc_rw']:.2f}/{r['gabazine']['gc_rw']:.2f} Rb {r['control']['gc_rb']:.2f}/{r['gabazine']['gc_rb']:.2f}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--chunk', type=int, default=0)
    ap.add_argument('--n-chunks', type=int, default=1)
    ap.add_argument('--jobs', type=int, default=16)
    ap.add_argument('--analyze', action='store_true')
    a = ap.parse_args()
    analyze() if a.analyze else run(a)
