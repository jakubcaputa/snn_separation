"""P5 (skala: N_GC = 2000) i P6 (neuron LIF) — te same testy co E1′, null-e i E1x. Kryteria: calib_exvivo/README.md, „P5 i P6” (2026-12-18, przed uruchomieniem).
Warianty: ref (200, izh), n2000 (2000, izh), lif (200, lif).
python run_p5_p6.py --variant n2000 --part bg|slice [--chunk i --n-chunks n] | --analyze"""
import argparse, glob, json, os, sys, time
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_matched_activity as A      # noqa: E402
import run_matched_slice as S         # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'p5_p6')
VAR = {'ref': (200, 'izh'), 'n2000': (2000, 'izh'), 'lif': (200, 'lif'),
       'n2000dense': (2000, 'izh'), 'n2000fixin': (2000, 'izh')}      # P5b: mechanizm efektu skali
AF, W_BG, SEEDS = (0.05, 0.10, 0.20), (0.0, 1.0, 2.0, 3.0, 5.0), (0, 1, 2, 3, 4)
RATES, W_SL = (1.5, 6.0), (0.0, 8.0)
_cfg_reg, _cfg_for, _conn = A.config_for_regime, S.cfg_for, A.make_connectivity


def conn_fixed_indegree(cfg, seed=0):
    """Każda GC dostaje dokładnie tyle samo synaps FS→GC (zamiast rozkładu dwumianowego)."""
    c = dict(_conn(cfg, seed=seed)); g = np.random.default_rng(90000 + seed); k = int(round(cfg.P_FS_GC * cfg.N_FS))
    src = np.concatenate([g.choice(cfg.N_FS, k, replace=False) for _ in range(cfg.N_GC)]); c['fs_gc'] = (src, np.repeat(np.arange(cfg.N_GC), k)); return c


def point(t):
    var, part, x, w, seed = t
    n, model = VAR[var]; t0 = time.time()
    if part == 'bg':
        dense = var == 'n2000dense'                                  # 10× więcej synaps FS→GC o 10× mniejszej wadze: hamowanie niemal jednakowe dla wszystkich GC
        A.config_for_regime = lambda r, N, T: replace(_cfg_reg(r, N, T), gc_model=model, **({'P_FS_GC': 0.5} if dense else {}))
        A.make_connectivity = conn_fixed_indegree if var == 'n2000fixin' else _conn
        r = A.run_cell(0.75, 'mc_inert', x, w / 10 if dense else w, 0.25, seed, {'n_patterns': 4, 'k_hi': 40.0}, n, 600.0)
    else:
        S.cfg_for = lambda *a: replace(_cfg_for(*a).scaled(n), gc_model=model)
        if model == 'lif':
            S.K_RANGE = (-15.0, 60.0)
        r = S.run_point((0.75, x, w, seed))
    r = {k: (v.item() if hasattr(v, 'item') else v) for k, v in r.items()}
    r.update(variant=var, part=part, x=x, W=w, seed=seed, elapsed=time.time() - t0)
    json.dump(r, open(fname(t), 'w'))
    return r


def fname(t):
    return os.path.join(OUT, '{}_{}_{}_{}_{}.json'.format(*t))


def analyze():
    from scipy import stats
    R = [json.load(open(f)) for f in glob.glob(OUT + '/*.json') if 'summary' not in f]; out = {}
    for var in VAR:
        bg = [r for r in R if r['variant'] == var and r['part'] == 'bg']; sl = [r for r in R if r['variant'] == var and r['part'] == 'slice']
        if not bg: continue
        o = {'bg_matched': f"{sum(r['matched'] for r in bg)}/{len(bg)}"}; s1, s2 = [], []
        for af in AF:
            p = [r for r in bg if r['x'] == af and r['matched'] and np.isfinite(r['dec'])]
            if len(p) < 10: s1.append(False); continue
            l = stats.linregress([r['W'] for r in p], [r['dec'] for r in p]); tc = stats.t.ppf(.975, len(p) - 2); ci = [(l.slope - tc * l.stderr) * 5, (l.slope + tc * l.stderr) * 5]
            m = lambda k: float(np.mean([r[k] for r in p])); rin = m('r_in'); rd, rp, rk = rin - m('dec'), rin - m('dec_null_shuffle'), rin - m('dec_null_kwta')
            s1.append(l.pvalue >= 0.05 / 3 and ci[0] > -0.10 and ci[1] < 0.10); s2.append(abs(rp) < 0.05 and rp < rd < rk)
            o[f'af{af}'] = {'n': len(p), 'zmiana_W0_5': l.slope * 5, 'ci': ci, 'p': l.pvalue, 'r_in': rin, 'r_out_DG': rd, 'r_out_perm': rp, 'r_out_kwta': rk}
        o['S1_brak_efektu'], o['S2_nulle_obejmuja'] = all(s1), all(s2)
        if not sl: out[var] = o; continue
        for rate in RATES:
            P = {(r['W'], r['seed']): r for r in sl if r['x'] == rate and r['matched']}; ss = [s for s in SEEDS if (0.0, s) in P and (8.0, s) in P]
            o[f'slice{rate}'] = {k: [round(P[(8.0, s)][k] - P[(0.0, s)][k], 3) for s in ss] for k in ('sep', 'R_w', 'disc', 'fr_measured')}
        d = o['slice1.5']; n = len(d['sep']); o['S3_przez_szum'] = bool(n >= 3 and all(v > 0 for v in d['sep']) and all(v < 0 for v in d['R_w']))
        out[var] = o
    json.dump(out, open(OUT + '_summary.json', 'w'), indent=1, default=lambda v: v.item() if hasattr(v, 'item') else str(v)); print(json.dumps(out, indent=1, default=lambda v: v.item() if hasattr(v, 'item') else str(v)))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--variant', choices=list(VAR)); ap.add_argument('--part', choices=['bg', 'slice']); ap.add_argument('--jobs', type=int, default=16)
    ap.add_argument('--chunk', type=int, default=0); ap.add_argument('--n-chunks', type=int, default=1); ap.add_argument('--analyze', action='store_true'); a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.analyze: analyze(); sys.exit()
    seeds = SEEDS[:3] if (a.variant, a.part) == ('n2000', 'slice') else SEEDS
    T = [(a.variant, a.part, x, w, s) for s in seeds for x in (AF if a.part == 'bg' else RATES) for w in (W_BG if a.part == 'bg' else W_SL)][a.chunk::a.n_chunks]
    T = [t for t in T if not os.path.exists(fname(t))]; print(a.variant, a.part, len(T), flush=True)
    with Pool(a.jobs) as p:
        for r in p.imap_unordered(point, T): print(r['variant'], r['part'], r['x'], 'W', r['W'], 's', r['seed'], 'K %.2f matched %s | %.3f | %.0fs' % (r['K_GC'], r['matched'], r['dec'] if r['part'] == 'bg' else r['sep'], r['elapsed']), flush=True)
