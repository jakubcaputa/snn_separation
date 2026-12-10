"""
P2, konsekwencja zapisana z góry (README, „P2”): dane nie rozstrzygają między blokiem tonicznym a silniejszym blokiem fazowym,
więc przewidywanie podajemy też dla wariantu B: gabazyna = −71% hamowania fazowego FS→GC, toniczne bez zmian (Stell i Mody 2002),
punkt z siatki P2 z najmniejszą stratą przy bloku tonicznym 0 i K_sd 2.5 jak w wariancie A (τ 8 ms, W_FS_GC 2; ×1.59 na protokole kalibracyjnym).
Liczone 2026-12-10, nadal PRZED jakimkolwiek kontaktem z danymi Oli i Kingi. Wariant A (zarejestrowany 2026-10-27) bez zmian: PREDICTION_gabazine.md.
Użycie (z experiments/): python -m calib_exvivo.predict_gabazine_phasic --jobs 16
"""
from __future__ import annotations

import argparse
import datetime
import json
import os

import numpy as np

from calib_exvivo.grid import k_for_vrest
from calib_exvivo.grid_p2 import cfg
from calib_exvivo.predict_gabazine import NET_SEEDS, PROTOCOLS, cell_metrics, q
from dg_core import io_madar as M
from dg_core import make_connectivity
from dg_core.exvivo import run_protocol

HERE = os.path.dirname(os.path.abspath(__file__))
KSD, WFS, PH, TON = 2.5, 2.0, 0.71, 0.0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--jobs', type=int, default=16); a = ap.parse_args()
    K = k_for_vrest(-76.0)
    res = {'variant': 'B: phasic 0.71, tonic 0', 'model': {'K_GC_sd': KSD, 'W_FS_GC': WFS, 'phasic': PH, 'tonic': TON},
           'date': datetime.date.today().isoformat(), 'protocols': {}}
    for rin, fn in PROTOCOLS.items():
        stim = M.read_protocol(M._index()[fn])
        per = {f'rep{n}': {'control': [], 'gabazine': []} for n in (5, 10)}
        for seed in NET_SEEDS:
            runs = {}
            for name, (ph, ton) in (('control', (0.0, 0.0)), ('gabazine', (PH, TON))):
                c = cfg(K, KSD, WFS, ph, ton)
                runs[name] = run_protocol(c, make_connectivity(c, seed=seed), stim, n_repeats=10, seed=seed, jobs=a.jobs)
            for n in (5, 10):
                mc, mg = cell_metrics(runs['control'], stim, n), cell_metrics(runs['gabazine'], stim, n)
                keep = [i for i, m in enumerate(mc) if m['fr'] > 0.2]
                per[f'rep{n}']['control'] += [mc[i] for i in keep]
                per[f'rep{n}']['gabazine'] += [mg[i] for i in keep]
        summ = {}
        for rep, d in per.items():
            s = {}
            for key in d['control'][0]:
                c = [m[key] for m in d['control']]; g = [m[key] for m in d['gabazine']]
                s[key] = {'control': q(c), 'gabazine': q(g), 'paired_diff': q([gg - cc for cc, gg in zip(c, g) if np.isfinite(cc) and np.isfinite(gg)])}
                if key == 'fr':
                    s[key]['paired_ratio'] = q([gg / cc for cc, gg in zip(c, g) if cc > 0])
            summ[rep] = s
        res['protocols'][str(rin)] = summ
        s = summ['rep5']
        print(f"R_in {rin}: ×FR {s['fr']['paired_ratio'][1]:.2f}, R_w {s['Rw_10']['control'][1]:.2f}→{s['Rw_10']['gabazine'][1]:.2f}, "
              f"R_b {s['Rb_10']['control'][1]:.2f}→{s['Rb_10']['gabazine'][1]:.2f}, sep {s['sep_10']['control'][1]:.2f}→{s['sep_10']['gabazine'][1]:.2f}", flush=True)
    json.dump(res, open(os.path.join(HERE, 'results', 'prediction_gabazine_phasic71.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
