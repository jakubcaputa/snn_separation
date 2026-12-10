"""
P1 (calib_exvivo/README.md, „Artykuł PLOS — analizy P1, P3”; kryteria zapisane 2026-12-09 przed uruchomieniem):
walidacja poza próbą — model v4 (bez ponownego dopasowania) na wszystkich protokołach, na których nagrano GC u Madara.
Użycie (z experiments/):  python -m calib_exvivo.validate_all_gc --jobs 16   |   --analyze
Wyjście: results/p1/{protokół}_s{sieć}.json, results/p1_summary.json, results/p1_summary.md
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np

from calib_exvivo.grid import k_for_vrest
from calib_exvivo.grid_v4 import cfg_for
from dg_core import io_madar as M
from dg_core import make_connectivity
from dg_core.exvivo import run_protocol

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'results', 'p1')
NET_SEEDS = [0, 1, 2]
BINS = [0.010, 0.020, 0.050]
FR_MIN = 0.2
MIN_CELLS = 5
CALIB_PROTOCOL = '10Hz_R0.750_CorrelatedPoisson.prt.axgx'


def protocols(key):
    return sorted({os.path.basename(g['stim']) for g in M.parse_namefile(key) if g['stim']})


def cell_rows(cells, stim):
    rows = []
    for cell in cells:
        fr = sum(len(t) for t in cell) / (len(cell) * M.T_SWEEP_S)
        r = {'fr': fr}
        for b in BINS:
            s = M.similarity(stim, cell, b, n_repeats_used=10)
            r.update({f'R_in_{int(b*1000)}': s['R_in'], f'R_w_{int(b*1000)}': s['R_w'], f'R_b_{int(b*1000)}': s['R_b']})
        rows.append(r)
    return rows


def run(a):
    os.makedirs(OUT, exist_ok=True)
    best = json.load(open(os.path.join(HERE, 'results', 'grid_v4_all.json')))[0]
    cfg = cfg_for(k_for_vrest(-76.0), best['tau_in_gc'], best['K_GC_sd'], best['W_FS_GC'], False, 0.0)
    idx = M._index()
    for fn in sorted(set(protocols('gc_all')) | set(protocols('fs'))):
        stim = M.read_protocol(idx[fn])
        for seed in NET_SEEDS:
            path = os.path.join(OUT, f'{fn}_s{seed}.json')
            if os.path.exists(path):
                continue
            res = run_protocol(cfg, make_connectivity(cfg, seed=seed), stim, n_repeats=10, seed=seed, jobs=a.jobs)
            out = {'protocol': fn, 'seed': seed, 'gc': cell_rows(res['gc'], stim), 'fs': cell_rows(res['fs'], stim)}
            json.dump(out, open(path, 'w'))
            g = [r for r in out['gc'] if r['fr'] > FR_MIN]
            print(f'{fn} s{seed}: GC aktywne {len(g)}/{len(out["gc"])}, FR {np.median([r["fr"] for r in g]) if g else 0:.2f}, '
                  f'R_w {np.nanmedian([r["R_w_10"] for r in g]) if g else np.nan:.2f}, R_b {np.nanmedian([r["R_b_10"] for r in g]) if g else np.nan:.2f}', flush=True)


def med(v):
    v = np.asarray([x for x in v if np.isfinite(x)], float)
    return float(np.median(v)) if len(v) else float('nan')


def boot_ci(v, n=10000, seed=0):
    v = np.asarray([x for x in v if np.isfinite(x)], float)
    if len(v) < 2:
        return [float('nan')] * 2
    rng = np.random.default_rng(seed)
    m = np.median(v[rng.integers(0, len(v), (n, len(v)))], axis=1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def analyze():
    from scipy import stats
    data = {}
    for key in ('gc_all', 'fs'):
        for b in BINS:
            for i, r in enumerate(M.dataset_table(key, b, n_repeats_used=10)):     # klucz = pozycja na liście (nazwy plików się powtarzają)
                if 'stim' in r:
                    data.setdefault((key, r['stim'], i), {})[int(b * 1000)] = r
    summ = {'protocols': {}, 'fs': {}}
    for key, label in (('gc_all', 'protocols'), ('fs', 'fs')):
        for fn in protocols(key):
            d = [v for (k, s, _), v in data.items() if k == key and s == fn]
            files = [f for f in os.listdir(OUT) if f.startswith(fn + '_s')]
            mc = [r for f in files for r in json.load(open(os.path.join(OUT, f)))['gc' if key == 'gc_all' else 'fs']]
            act = [r for r in mc if r['fr'] > FR_MIN]
            row = {'n_data': len(d), 'n_data_defined': int(sum(np.isfinite(x[10]['R_b']) for x in d)),
                   'data_silent_frac': float(np.mean([x[10]['fr_hz'] == 0 for x in d])) if d else float('nan'),
                   'model_n_active': len(act), 'model_n_cells': len(mc),
                   'model_silent_frac': float(np.mean([r['fr'] == 0 for r in mc])) if mc else float('nan'),
                   'R_in': med([x[10]['R_in'] for x in d]), 'calibration_protocol': fn == CALIB_PROTOCOL}
            row['data_fr'] = med([x[10]['fr_hz'] for x in d if x[10]['fr_hz'] > 0])
            row['model_fr'] = med([r['fr'] for r in act])
            for b in (10, 20, 50):
                for m in ('R_w', 'R_b'):
                    dv = [x[b][m] for x in d]
                    row[f'data_{m}_{b}'], row[f'data_{m}_{b}_ci'] = med(dv), boot_ci(dv)
                    row[f'model_{m}_{b}'] = med([r[f'{m}_{b}'] for r in act])
                row[f'data_sep_{b}'] = med([x[b]['R_in'] - x[b]['R_b'] for x in d])
                row[f'model_sep_{b}'] = med([r[f'R_in_{b}'] - r[f'R_b_{b}'] for r in act])
            summ[label][fn] = row
    P = {fn: r for fn, r in summ['protocols'].items() if r['n_data_defined'] >= MIN_CELLS and np.isfinite(r['model_R_b_10'])}
    rb_d, rb_m = [P[f]['data_R_b_10'] for f in P], [P[f]['model_R_b_10'] for f in P]
    rho = stats.spearmanr(rb_d, rb_m)
    v2 = [abs(P[f]['data_R_b_10'] - P[f]['model_R_b_10']) <= 0.10 for f in P]
    v3 = [abs(P[f]['data_R_w_10'] - P[f]['model_R_w_10']) <= 0.10 for f in P]
    v4 = [np.sign(P[f]['data_sep_10']) == np.sign(P[f]['model_sep_10']) for f in P if P[f]['R_in'] >= 0.5]
    H = {'V1_spearman': float(rho.statistic), 'V1_p': float(rho.pvalue), 'V1': bool(rho.statistic >= 0.7),
         'V2_frac': float(np.mean(v2)), 'V2': bool(np.mean(v2) >= 2 / 3),
         'V3_frac': float(np.mean(v3)), 'V3': bool(np.mean(v3) >= 2 / 3),
         'V4_agree': f'{sum(v4)}/{len(v4)}', 'V4': bool(all(v4)), 'n_protocols': len(P), 'protocols_tested': list(P)}
    H['verdict'] = ('odtwarza' if H['V1'] and H['V2'] and H['V4'] else 'częściowo' if H['V1'] and H['V4'] else 'nie odtwarza')
    summ['tests'] = H
    json.dump(summ, open(os.path.join(HERE, 'results', 'p1_summary.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    L = ['# P1 — walidacja poza próbą na nagraniach GC Madara', '', f'Werdykt: **{H["verdict"]}**. ' + json.dumps({k: v for k, v in H.items() if k != 'protocols_tested'}), '',
         'Bin 10 ms, 10 powtórzeń. Dane: mediana [bootstrap 95% CI] po komórkach ze zdefiniowanym R_b; model: mediana po aktywnych GC (FR > 0.2 Hz), 3 sieci.', '',
         '| protokół | R_in | n danych (zdef.) | nieme: dane / model | FR [Hz] dane / model | R_w dane / model | R_b dane / model | R_in − R_b dane / model |',
         '|---|---|---|---|---|---|---|---|']
    for fn, r in sorted(summ['protocols'].items(), key=lambda kv: kv[1]['R_in']):
        tag = ' (kalibr.)' if r['calibration_protocol'] else '' if fn in P else ' (poza testem)'
        ci = lambda m: f'{r["data_" + m + "_10"]:.2f} [{r["data_" + m + "_10_ci"][0]:.2f}–{r["data_" + m + "_10_ci"][1]:.2f}] / {r["model_" + m + "_10"]:.2f}'
        L.append(f'| {fn.replace(".prt.axgx", "").replace(".axgx", "")}{tag} | {r["R_in"]:.2f} | {r["n_data"]} ({r["n_data_defined"]}) | '
                 f'{r["data_silent_frac"]:.2f} / {r["model_silent_frac"]:.2f} | {r["data_fr"]:.2f} / {r["model_fr"]:.2f} | {ci("R_w")} | {ci("R_b")} | '
                 f'{r["data_sep_10"]:+.2f} / {r["model_sep_10"]:+.2f} |')
    L += ['', '## FS (protokoły VariablePatterns)', '', '| protokół | n | FR dane / model | R_w dane / model | R_b dane / model |', '|---|---|---|---|---|']
    for fn, r in summ['fs'].items():
        L.append(f'| {fn} | {r["n_data"]} | {r["data_fr"]:.2f} / {r["model_fr"]:.2f} | {r["data_R_w_10"]:.2f} / {r["model_R_w_10"]:.2f} | {r["data_R_b_10"]:.2f} / {r["model_R_b_10"]:.2f} |')
    open(os.path.join(HERE, 'results', 'p1_summary.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=16)
    ap.add_argument('--analyze', action='store_true')
    a = ap.parse_args()
    analyze() if a.analyze else run(a)
