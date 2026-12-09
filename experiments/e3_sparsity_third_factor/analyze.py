"""
E3 — analiza: łączy wyniki E3.1, E3.2, E3.3, liczy kryteria zapisane w prereg.md sek. 6
i rysuje figury. Wyjście: results/summary.json, results/figures/*.png.

Kryteria (ustalone przed uruchomieniem pełnych przebiegów):
  H-E3a  maksimum dokładności (kod DG) w punkcie WEWNĘTRZNYM siatki f w ≥ 4/5 ziaren,
         osobno dla każdego czytnika i typu neuronu; dodatkowo: dec maleje z f
         (ujemna korelacja Spearmana f–dec) — „dekorelacja rośnie do ciszy”.
  H-E3b  brak zależności dokładności od W_FS_GC: nachylenie OLS (punkty ze wszystkich
         ziaren) nieistotne po korekcie Bonferroniego (2 poziomy f × 2 czytniki).
  H-E3c  BWT(mod_novelty) − BWT(fixed_matched) > 0, Wilcoxon (parowany po ziarnach)
         p < 0.05 i ten sam znak w ≥ 8/10 ziaren.
  H-E3d  BWT(mod_novelty) − BWT(3f_lr) > 0, to samo kryterium.
"""
from __future__ import annotations

import glob
import json
import os
from collections import defaultdict

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'results')
FIG = os.path.join(RES, 'figures')
OKABE = ['#E69F00', '#56B4E9', '#009E73', '#F0E442', '#0072B2', '#D55E00', '#CC79A7', '#000000']


def _load(pattern):
    out = []
    for fn in sorted(glob.glob(os.path.join(RES, pattern))):
        if '_quick' in fn:
            continue
        with open(fn) as f:
            out.append(json.load(f))
    return out


def analyze_e31(plt):
    runs = _load('e31/*.json')
    summary = {}
    for neuron in ('izh', 'lif'):
        rs = [r for r in runs if r['neuron'] == neuron]
        if not rs:
            continue
        s = {}
        fig, axes = plt.subplots(1, 2, figsize=(11, 4))
        for ai, rule in enumerate(('rstdp', 'delta')):
            interior, spear = [], []
            curves = []
            for r in rs:
                dg = sorted([x for x in r['records'] if x['code'] == 'dg'], key=lambda x: x['level'])
                f = np.array([x['f_train'] for x in dg])
                acc = np.array([x[f'acc_{rule}'] for x in dg])
                dec = np.array([x['dec'] for x in dg])
                k = int(np.argmax(acc))
                interior.append(0 < k < len(acc) - 1)
                spear.append(stats.spearmanr(f, dec).correlation)
                curves.append((f, acc, dec, r))
            s[rule] = {'interior_max_seeds': int(sum(interior)), 'n_seeds': len(interior),
                       'H_E3a_pass': bool(sum(interior) >= max(4, int(0.8 * len(interior)))),
                       'spearman_f_dec_mean': float(np.mean(spear)),
                       'f_at_max_acc': [float(c[0][int(np.argmax(c[1]))]) for c in curves],
                       'max_acc': [float(np.max(c[1])) for c in curves]}
            ax = axes[ai]
            F = np.mean([c[0] for c in curves], 0)
            for key, col, lab in (('dg', OKABE[4], 'DG (impulsy)'),
                                  ('random_projection', OKABE[0], 'losowa projekcja')):
                A = np.array([[x[f'acc_{rule}'] for x in sorted([y for y in c[3]['records'] if y['code'] == key],
                                                                key=lambda y: y['level'])] for c in curves])
                ax.errorbar(F, A.mean(0), A.std(0), color=col, marker='o', ms=3, label=f'{lab} — {rule}')
            L = np.array([[x['acc_logistic'] for x in sorted([y for y in c[3]['records'] if y['code'] == 'dg'],
                                                             key=lambda y: y['level'])] for c in curves])
            ax.plot(F, L.mean(0), color=OKABE[7], ls='--', label='DG — regresja logistyczna (sufit)')
            pix = [x for x in curves[0][3]['records'] if x['code'] == 'pixels'][0]
            ax.axhline(pix[f'acc_{rule}'], color='grey', ls=':', label=f'piksele — {rule}')
            ax.set_xscale('log')
            ax.set_xlabel('odsetek aktywnych neuronów DG, f')
            ax.set_ylabel('dokładność (test)')
            ax2 = ax.twinx()
            D = np.array([c[2] for c in curves])
            ax2.plot(F, D.mean(0), color=OKABE[5], marker='s', ms=3)
            ax2.set_ylabel('dec = r_in − r_out', color=OKABE[5])
            ax.set_title(f'{neuron.upper()} · czytnik {rule}')
            ax.legend(fontsize=7, loc='lower center')
        fig.tight_layout()
        fig.savefig(os.path.join(FIG, f'e31_{neuron}.png'), dpi=150)
        plt.close(fig)
        summary[neuron] = s
    return summary


def analyze_e32(plt):
    runs = _load('e32/*.json')
    summary = {}
    for neuron in ('izh', 'lif'):
        rs = [r for r in runs if r['neuron'] == neuron]
        if not rs:
            continue
        s = {}
        n_tests = 4
        fig, ax = plt.subplots(figsize=(6, 4))
        for ci, rule in enumerate(('rstdp', 'delta')):
            for fi, f in enumerate((0.05, 0.20)):
                W, A = [], []
                for r in rs:
                    for x in r['records']:
                        if abs(x['f_target'] - f) < 1e-9:
                            W.append(x['W_FS_GC'])
                            A.append(x[f'acc_{rule}'])
                res = stats.linregress(W, A)
                s[f'{rule}_f{f}'] = {'slope': float(res.slope), 'p': float(res.pvalue),
                                     'significant_bonferroni': bool(res.pvalue < 0.05 / n_tests)}
                Wu = sorted(set(W))
                means = [np.mean([a for w, a in zip(W, A) if w == u]) for u in Wu]
                ax.plot(Wu, means, marker='o', color=OKABE[ci * 2 + fi], label=f'{rule}, f={f:.0%}')
        s['H_E3b_pass'] = not any(v['significant_bonferroni'] for k, v in s.items() if isinstance(v, dict))
        ax.set_xlabel('hamowanie fazowe W_FS_GC (przy stałym f)')
        ax.set_ylabel('dokładność (test)')
        ax.set_title(f'E3.2 · {neuron.upper()}')
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(FIG, f'e32_{neuron}.png'), dpi=150)
        plt.close(fig)
        summary[neuron] = s
    return summary


def _contrast(by_seed, a, b, metric='BWT'):
    d = np.array([v[a][metric] - v[b][metric] for v in by_seed.values() if a in v and b in v])
    if len(d) < 2:
        return {'n': int(len(d))}
    try:
        p = float(stats.wilcoxon(d).pvalue)
    except ValueError:
        p = 1.0
    same_sign = int((d > 0).sum())
    return {'n': int(len(d)), 'mean_diff': float(d.mean()), 'sd_diff': float(d.std(ddof=1)),
            'p_wilcoxon': p, 'n_positive': same_sign,
            'pass': bool(d.mean() > 0 and p < 0.05 and same_sign >= int(np.ceil(0.8 * len(d))))}


def analyze_e33(plt):
    runs = _load('e33/*.json')
    summary = {}
    groups = defaultdict(dict)
    for r in runs:
        # sieci 0–4 = przebieg główny; 5–9 = test potwierdzający H-E3e (nowe sieci)
        phase = 'main' if r['seed'] < 5 else 'confirm'
        key = f"{phase}_{r['neuron']}_{r['rule']}"
        groups[key][(r['seed'], r['order_seed'])] = {x['condition']: x for x in r['results']}
    conds = ['fixed_dense', 'fixed_sparse', 'mod_novelty', 'fixed_matched', '3f_lr', '3f_both',
             'mod_novelty_inv', 'fixed_matched_inv', 'oracle_boundary', 'kwta_fly']
    for key, by_seed in groups.items():
        s = {'n_runs': len(by_seed), 'conditions': {}}
        for c in conds:
            vals = [v[c] for v in by_seed.values() if c in v]
            if vals:
                s['conditions'][c] = {m: [float(np.mean([x[m] for x in vals])), float(np.std([x[m] for x in vals]))]
                                      for m in ('ACC', 'BWT', 'mean_level_f')}
        s['H_E3c'] = _contrast(by_seed, 'mod_novelty', 'fixed_matched')
        s['H_E3d'] = _contrast(by_seed, 'mod_novelty', '3f_lr')
        s['inv_vs_matched'] = _contrast(by_seed, 'mod_novelty_inv', 'fixed_matched')
        s['H_E3e_inv_vs_matched_inv'] = _contrast(by_seed, 'mod_novelty_inv', 'fixed_matched_inv')
        s['ACC_mod_vs_matched'] = _contrast(by_seed, 'mod_novelty', 'fixed_matched', 'ACC')
        summary[key] = s
        # figura: ACC i BWT per warunek
        present = [c for c in conds if c in s['conditions']]
        fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
        for ax, m in zip(axes, ('ACC', 'BWT')):
            mu = [s['conditions'][c][m][0] for c in present]
            sd = [s['conditions'][c][m][1] for c in present]
            cols = [OKABE[5] if c == 'mod_novelty' else OKABE[4] if c == 'fixed_matched' else 'grey' for c in present]
            ax.bar(range(len(present)), mu, yerr=sd, color=cols)
            ax.set_xticks(range(len(present)))
            ax.set_xticklabels(present, rotation=40, ha='right', fontsize=8)
            ax.set_ylabel(m)
        axes[0].set_title(f'E3.3 · {key} · {len(by_seed)} przebiegów')
        fig.tight_layout()
        fig.savefig(os.path.join(FIG, f'e33_{key}.png'), dpi=150)
        plt.close(fig)
        # przebieg regulatora (pierwszy przebieg)
        first = next(iter(by_seed.values()))
        if 'trace' in first.get('mod_novelty', {}):
            tr = first['mod_novelty']['trace']
            fig, ax = plt.subplots(figsize=(9, 3))
            x = np.arange(len(tr['f'])) * 50
            ax.plot(x, tr['level_f'], color=OKABE[5], lw=1, label='f wybrane przez regulator')
            ax.set_yscale('log')
            ax.set_xlabel('obraz treningowy (zadania 0/1 → 8/9)')
            ax.set_ylabel('f')
            ax2 = ax.twinx()
            ax2.plot(x, tr['n'], color=OKABE[1], lw=0.8, alpha=0.7)
            ax2.set_ylabel('nowość n', color=OKABE[1])
            ax.set_title(f'Regulator K · {key}')
            fig.tight_layout()
            fig.savefig(os.path.join(FIG, f'e33_trace_{key}.png'), dpi=150)
            plt.close(fig)
    return summary


def analyze_e34(plt):
    """E3.4 (eksploracyjnie): kod {kwta, dg5} × reguła {fly, rstdp, delta}, f = 5%.
    Kontrasty parowane po przebiegach (10 sieci × 2 kolejności): efekt reguły przy
    stałym kodzie i efekt kodu przy stałej regule."""
    runs = _load('e34/*.json')
    summary = {}
    for neuron in ('izh', 'lif'):
        rs = [r for r in runs if r['neuron'] == neuron]
        if not rs:
            continue
        cell = defaultdict(list)
        by_run = {}
        for r in rs:
            d = {(x['code'], x['rule']): x for x in r['results']}
            by_run[(r['seed'], r['order_seed'])] = d
            for k, x in d.items():
                cell[k].append(x)
        s = {'n_runs': len(rs), 'cells': {f'{c}_{ru}': {m: [float(np.mean([x[m] for x in v])), float(np.std([x[m] for x in v]))]
                                                        for m in ('ACC', 'BWT')} for (c, ru), v in cell.items()}}

        def contrast(a, b, metric='BWT'):
            d = np.array([v[a][metric] - v[b][metric] for v in by_run.values() if a in v and b in v])
            try:
                p = float(stats.wilcoxon(d).pvalue)
            except ValueError:
                p = 1.0
            return {'n': int(len(d)), 'mean_diff': float(d.mean()), 'n_positive': int((d > 0).sum()), 'p_wilcoxon': p}
        s['rule_effect_fly_minus_rstdp'] = {c: contrast((c, 'fly'), (c, 'rstdp')) for c in ('kwta', 'dg5', 'dg5n')}
        s['rule_effect_fly_minus_delta'] = {c: contrast((c, 'fly'), (c, 'delta')) for c in ('kwta', 'dg5', 'dg5n')}
        s['code_effect_kwta_minus_dg5'] = {ru: contrast(('kwta', ru), ('dg5', ru)) for ru in ('fly', 'rstdp', 'delta')}
        s['code_effect_dg5n_minus_dg5'] = {ru: contrast(('dg5n', ru), ('dg5', ru)) for ru in ('fly', 'rstdp', 'delta')}
        s['code_effect_kwta_minus_dg5n'] = {ru: contrast(('kwta', ru), ('dg5n', ru)) for ru in ('fly', 'rstdp', 'delta')}
        summary[neuron] = s
        fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
        for ax, m in zip(axes, ('ACC', 'BWT')):
            for ci, code in enumerate(('kwta', 'dg5', 'dg5n')):
                if f'{code}_fly' not in s['cells']:
                    continue
                mu = [s['cells'][f'{code}_{ru}'][m][0] for ru in ('fly', 'rstdp', 'delta')]
                sd = [s['cells'][f'{code}_{ru}'][m][1] for ru in ('fly', 'rstdp', 'delta')]
                ax.bar(np.arange(3) + 0.26 * ci, mu, 0.24, yerr=sd, color=OKABE[[4, 0, 2][ci]],
                       label=['k-WTA (FlyModel)', 'DG, impulsy', 'DG, znormalizowany per obraz'][ci])
            ax.set_xticks(np.arange(3) + 0.19)
            ax.set_xticklabels(['reguła FlyModel', 'R-STDP (R − R̄)', 'delta'])
            ax.set_ylabel(m)
        axes[0].legend(fontsize=8)
        axes[0].set_title(f'E3.4 · {neuron.upper()} · f = 5%')
        fig.tight_layout()
        fig.savefig(os.path.join(FIG, f'e34_{neuron}.png'), dpi=150)
        plt.close(fig)
    return summary


def analyze_e35():
    """E3.5 — kryteria z prereg.md sek. 6b. Efekt Δ(g) = BWT(mod g) − BWT(stałe f g)."""
    runs = _load('e35/*.json')
    cells = defaultdict(list)
    for r in runs:
        cells[(r['n_dg'], r['fan_in'], r['neuron'], r['rule'])].append(r)
    out = {'cells': {}}
    neg, sig_pos, tot = 0, 0, 0
    neg_rg, sig_pos_rg, tot_rg = 0, 0, 0
    mono = 0
    for (N, k, n, rule), rs in sorted(cells.items()):
        c = {'n_runs': len(rs)}
        for g in (-1.0, -0.5, 0.5, 1.0):
            d = []
            for r in rs:
                m = [x for x in r['results'] if x['g'] == g and x['kind'] == 'mod'][0]
                f = [x for x in r['results'] if x['g'] == g and x['kind'] == 'matched'][0]
                d.append(m['BWT'] - f['BWT'])
            d = np.array(d)
            try:
                p = float(stats.wilcoxon(d).pvalue) if len(d) > 1 and np.any(d != 0) else 1.0
            except ValueError:
                p = 1.0
            c[f'delta_g{g:+.1f}'] = {'mean': float(d.mean()), 'sd': float(d.std()), 'n_positive': int((d > 0).sum()),
                                     'n': int(len(d)), 'p_wilcoxon': p, 'values': d.tolist()}
        d1 = c['delta_g+1.0']
        tot += 1
        neg += d1['mean'] < 0
        sig_pos += (d1['mean'] > 0 and d1['p_wilcoxon'] < 0.05)
        if rule == 'rgate':
            tot_rg += 1
            neg_rg += d1['mean'] < 0
            sig_pos_rg += (d1['mean'] > 0 and d1['p_wilcoxon'] < 0.05)
        mono += d1['mean'] <= c['delta_g+0.5']['mean'] <= 0
        out['cells'][f'N{N}_k{k}_{n}_{rule}'] = c
    out['criterion1'] = {'cells': tot, 'mean_delta_plus1_negative': int(neg), 'significantly_positive': int(sig_pos),
                         'pass': bool(tot and neg >= int(np.ceil(0.9 * tot)) and sig_pos == 0)}
    out['criterion2_rgate'] = {'cells': tot_rg, 'mean_delta_plus1_negative': int(neg_rg),
                               'significantly_positive': int(sig_pos_rg),
                               'pass': bool(tot_rg and neg_rg >= tot_rg - 1 and sig_pos_rg == 0)}
    out['monotone_cells'] = int(mono)
    return out


def analyze_e36(sub: str = 'e36'):
    """E3.6 — kryterium z prereg.md sek. 6c (zadanie separacji wzorców, dg_core);
    sub='e36x' — wariant na modelu skalibrowanym do skrawka (sek. 6e)."""
    runs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(RES, sub, 'learn_*.json')))]
    cells = defaultdict(list)
    for r in runs:
        cells[(r['r_in'], r['rule'])].append(r)
    out = {'cells': {}}
    neg = sig_pos = 0
    for (rin, rule), rs in sorted(cells.items()):
        c = {'n_runs': len(rs)}
        for g in (-1.0, -0.5, 0.5, 1.0):
            d = np.array([[x for x in r['results'] if x['g'] == g and x['kind'] == 'mod'][0]['BWT']
                          - [x for x in r['results'] if x['g'] == g and x['kind'] == 'matched'][0]['BWT'] for r in rs])
            try:
                p = float(stats.wilcoxon(d).pvalue) if len(d) > 1 and np.any(d != 0) else 1.0
            except ValueError:
                p = 1.0
            c[f'delta_g{g:+.1f}'] = {'mean': float(d.mean()), 'n_positive': int((d > 0).sum()), 'n': int(len(d)),
                                     'p_wilcoxon': p}
        c['ACC_fixed'] = float(np.mean([[x for x in r['results'] if x['kind'] == 'fixed'][0]['ACC'] for r in rs]))
        neg += c['delta_g+1.0']['mean'] < 0
        sig_pos += c['delta_g+1.0']['mean'] > 0 and c['delta_g+1.0']['p_wilcoxon'] < 0.05
        out['cells'][f'rin{rin:.2f}_{rule}'] = c
    n = len(out['cells'])
    out['criterion'] = {'cells': n, 'mean_delta_plus1_negative': int(neg), 'significantly_positive': int(sig_pos),
                        'pass': bool(n and neg >= n - 1 and sig_pos == 0)}
    return out


def _wilc(d):
    d = np.asarray(d, float)
    try:
        p = float(stats.wilcoxon(d).pvalue) if len(d) > 1 and np.any(d != 0) else 1.0
    except ValueError:
        p = 1.0
    return {'mean': float(d.mean()), 'n_positive': int((d > 0).sum()), 'n': int(len(d)), 'p_wilcoxon': p}


def analyze_e38():
    """E3.8 — kryteria z prereg.md sek. 6f (mechanizm „rozcieńczać / izolować”)."""
    runs = _load('e38/*.json')
    out = {}
    for neuron in ('izh', 'lif'):
        rs = [r for r in runs if r['neuron'] == neuron]
        if not rs:
            continue
        s = {'n_runs': len(rs), 'A': {}, 'B': {}}
        for rule in ('rstdp', 'delta', 'rstdp_raw', 'delta_raw'):
            A = [r['A'][rule] for r in rs]
            s['A'][rule] = {
                'delta_plus1': _wilc([x['mod']['BWT'] - x['matched_mod']['BWT'] for x in A]),
                'delta_minus1': _wilc([x['inv']['BWT'] - x['matched_inv']['BWT'] for x in A]),
                'delta_minus1_evalrest': _wilc([x['inv']['BWT'] - x['matched_inv_evalrest']['BWT'] for x in A]),
                'damage_inv_minus_matched_evalrest': _wilc([x['inv']['damage_frac_novel'] - x['matched_inv_evalrest']['damage_frac_novel'] for x in A]),
                'damage_mod_minus_matched': _wilc([x['mod']['damage_frac_novel'] - x['matched_mod']['damage_frac_novel'] for x in A]),
                'damage_frac_novel': {k: float(np.mean([x[k]['damage_frac_novel'] for x in A]))
                                      for k in ('mod', 'inv', 'matched_mod', 'matched_inv', 'matched_inv_evalrest')}}
        for base in ('rstdp', 'delta'):
            d = [r['A'][f'{base}_raw']['inv']['BWT'] - r['A'][f'{base}_raw']['matched_inv']['BWT']
                 - (r['A'][base]['inv']['BWT'] - r['A'][base]['matched_inv']['BWT']) for r in rs]
            s['A'][f'H_M2_{base}_raw_minus_norm_delta_minus1'] = _wilc(d)
        for lam in ('0.0', '0.25', '0.5', '0.75', '1.0'):
            B = [r['B'][lam] for r in rs if lam in r['B']]
            s['B'][lam] = {'delta_plus1': _wilc([x['mod']['BWT'] - x['matched_mod']['BWT'] for x in B]),
                           'delta_minus1': _wilc([x['inv']['BWT'] - x['matched_inv']['BWT'] for x in B]),
                           'ACC_fixed': float(np.mean([x['matched_mod']['ACC'] for x in B]))}
        lam_means = [s['B'][l]['delta_plus1']['mean'] for l in ('0.0', '0.25', '0.5', '0.75', '1.0')]
        s['H_M4'] = {'spearman_lambda_delta_plus1': float(stats.spearmanr([0, .25, .5, .75, 1], lam_means).correlation),
                     'sign_change': bool(s['B']['0.0']['delta_plus1']['mean'] > 0 > s['B']['1.0']['delta_plus1']['mean']),
                     'pass': bool(s['B']['0.0']['delta_plus1']['mean'] > 0 and s['B']['0.0']['delta_plus1']['p_wilcoxon'] < 0.05
                                  and s['B']['1.0']['delta_plus1']['mean'] < 0 and s['B']['1.0']['delta_plus1']['p_wilcoxon'] < 0.05)}
        out[neuron] = s
    return out


def analyze_e37():
    """E3.7 — kryterium z prereg.md sek. 6g (sieć z warstwą ukrytą)."""
    runs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(RES, 'e37', 'run_*.json')))]
    out = {}
    for variant, expect in (('agrel', -1), ('agrel_pos', +1)):
        for neuron in ('izh', 'lif'):
            rs = [r for r in runs if r['variant'] == variant and r['neuron'] == neuron]
            if not rs:
                continue
            get = lambda r, g, k: [x for x in r['results'] if x['g'] == g and x['kind'] == k][0]
            dp = _wilc([get(r, 1.0, 'mod')['BWT'] - get(r, 1.0, 'matched')['BWT'] for r in rs])
            dm = _wilc([get(r, -1.0, 'mod')['BWT'] - get(r, -1.0, 'matched')['BWT'] for r in rs])
            n_ok = dp['n_positive'] if expect > 0 else dp['n'] - dp['n_positive']
            out[f'{variant}_{neuron}'] = {'delta_plus1': dp, 'delta_minus1': dm,
                                          'ACC_fixed': float(np.mean([get(r, 0.0, 'fixed')['ACC'] for r in rs])),
                                          'BWT_fixed': float(np.mean([get(r, 0.0, 'fixed')['BWT'] for r in rs])),
                                          'expected_sign': expect,
                                          'pass': bool(np.sign(dp['mean']) == expect and dp['p_wilcoxon'] < 0.05
                                                       and n_ok >= int(np.ceil(0.8 * dp['n'])))}
    out['H_L1_pass'] = bool(out) and all(v['pass'] for v in out.values() if isinstance(v, dict))
    return out


def analyze_e37b():
    """E3.7b — kryterium H-L1b z prereg.md sek. 6i (warstwa ukryta bez osłabiania heterosynaptycznego)."""
    runs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(RES, 'e37', 'run_*.json')))]
    get = lambda r, g, k: [x for x in r['results'] if x['g'] == g and x['kind'] == k][0]
    out = {}
    for variant, expect in (('pos_bound', +1), ('pos_pool', +1), ('agrel_bound', -1)):
        for neuron in ('izh', 'lif'):
            rs = [r for r in runs if r['variant'] == variant and r['neuron'] == neuron]
            if not rs:
                continue
            dp = _wilc([get(r, 1.0, 'mod')['BWT'] - get(r, 1.0, 'matched')['BWT'] for r in rs])
            dm = _wilc([get(r, -1.0, 'mod')['BWT'] - get(r, -1.0, 'matched')['BWT'] for r in rs])
            acc = float(np.mean([get(r, 0.0, 'fixed')['ACC'] for r in rs]))
            n_ok = dp['n_positive'] if expect > 0 else dp['n'] - dp['n_positive']
            out[f'{variant}_{neuron}'] = {
                'delta_plus1': dp, 'delta_minus1': dm, 'ACC_fixed': acc,
                'BWT_fixed': float(np.mean([get(r, 0.0, 'fixed')['BWT'] for r in rs])),
                'expected_sign': expect, 'decisive': acc > 0.25,
                'pass': bool(np.sign(dp['mean']) == expect and dp['p_wilcoxon'] < 0.05
                             and n_ok >= int(np.ceil(0.8 * dp['n'])))}
    dec = {k: v for k, v in out.items() if v['decisive']}
    pos_ok = any(all(out.get(f'{v}_{n}', {}).get('decisive') and out[f'{v}_{n}']['pass']
                     for v in ('pos_bound', 'pos_pool')) for n in ('izh', 'lif'))
    out['n_decisive'] = len(dec)
    out['H_L1b_pass'] = bool(len(dec) >= 4 and all(v['pass'] for v in dec.values()) and pos_ok)
    return out


def analyze_e39(sub: str = 'e39'):
    """E3.9 — kryteria H-R1…H-R4 z prereg.md sek. 6h (przewaga nowych klas vs zniszczenie wag);
    sub='e39_confirm' — potwierdzenie na sieciach 5–9 (E3.11, sek. 6m)."""
    runs = _load(f'{sub}/*.json')
    out = {}
    for neuron in ('izh', 'lif'):
        rs = [r for r in runs if r['neuron'] == neuron]
        if not rs:
            continue
        s = {'n_runs': len(rs)}
        for rule in ('rstdp', 'delta', 'rgate'):
            R = [r['rules'][rule] for r in rs]
            m = lambda c, k: np.array([x[c][k] for x in R])
            desc = {c: {k: float(m(c, k).mean()) for k in ('acc_class', 'acc_within', 'acc_debiased', 'err_newer',
                                                         'err_last', 'err_same_task', 'err_older')}
                    for c in ('mod', 'matched_mod', 'inv', 'matched_inv', 'matched_inv_evalrest')}
            gap = m('matched_mod', 'acc_within') - m('matched_mod', 'acc_class')
            gw = _wilc(gap)
            r1 = bool(desc['matched_mod']['acc_within'] >= 0.80 and gw['mean'] >= 0.30
                      and gw['p_wilcoxon'] < 0.05 and int((gap >= 0.30).sum()) >= 8)
            en = m('matched_mod', 'err_newer')
            r2 = bool(en.mean() >= 0.80 and int((en >= 0.80).sum()) >= 8)
            dl = _wilc(m('matched_inv_evalrest', 'err_last') - m('inv', 'err_last'))
            dwin = float((m('inv', 'acc_within') - m('matched_inv_evalrest', 'acc_within')).mean())
            r3 = bool(dl['mean'] > 0 and dl['p_wilcoxon'] < 0.05 and dl['n_positive'] >= 8 and abs(dwin) < 0.03)
            db = _wilc(m('matched_mod', 'acc_debiased') - m('matched_mod', 'acc_class'))
            r4 = bool(db['mean'] >= 0.20 and db['p_wilcoxon'] < 0.05)
            s[rule] = {'conditions': desc, 'H_R1': {'gap': gw, 'pass': r1},
                       'H_R2': {'err_newer_mean': float(en.mean()), 'n_ge_0.8': int((en >= 0.80).sum()), 'pass': r2},
                       'H_R3': {'err_last_evalrest_minus_inv': dl, 'acc_within_diff': dwin, 'pass': r3},
                       'H_R4': {'debias_gain': db, 'pass': r4}}
        out[neuron] = s
    out['recency_supported'] = bool(len(out) == 2 and all(
        out[n][r][h]['pass'] for n in ('izh', 'lif') for r in ('rstdp', 'delta') for h in ('H_R1', 'H_R2', 'H_R3')))
    return out


def analyze_e39h():
    """E3.9h — prereg.md sek. 6j: przewaga nowych klas czy zniszczenie reprezentacji w warstwie ukrytej."""
    runs = _load('e37/errors/*.json')
    out = {}
    keys = ('acc_class', 'acc_within', 'acc_debiased', 'err_newer', 'err_last', 'err_same_task', 'err_older')
    for variant in ('pos_bound', 'agrel_pos', 'pos_pool'):
        for neuron in ('izh', 'lif'):
            rs = [r['conditions'] for r in runs if r['variant'] == variant and r['neuron'] == neuron]
            if not rs:
                continue
            m = lambda c, k: np.array([x[c][k] for x in rs])
            desc = {c: {k: float(m(c, k).mean()) for k in keys} for c in rs[0]}
            gap = m('fixed', 'acc_within') - m('fixed', 'acc_class')
            gw = _wilc(gap)
            aw = desc['fixed']['acc_within']
            recency = bool(aw >= 0.80 and gw['mean'] >= 0.30 and gw['p_wilcoxon'] < 0.05
                           and int((gap >= 0.30).sum()) >= 8 and desc['fixed']['err_newer'] >= 0.80)
            verdict = 'recency' if recency else ('destruction' if aw < 0.65 else 'mixed')
            out[f'{variant}_{neuron}'] = {
                'n_runs': len(rs), 'conditions': desc, 'gap_within_minus_class': gw, 'verdict': verdict,
                'mod_vs_matched_acc_within': _wilc(m('mod', 'acc_within') - m('matched_mod', 'acc_within')),
                'mod_vs_matched_err_last': _wilc(m('mod', 'err_last') - m('matched_mod', 'err_last'))}
    return out


def analyze_e310():
    """E3.10 — kryteria H-W1…H-W3 z prereg.md sek. 6l (WA vs sterowanie rzadkością)."""
    runs = _load('e310/*.json')
    out = {}
    for neuron in ('izh', 'lif'):
        for rule in ('rstdp', 'delta'):
            R = [r['rules'][rule] for r in runs if r['neuron'] == neuron]
            if not R:
                continue
            g = lambda wa, c, k='BWT': np.array([x[wa][c][k] for x in R])
            ok = lambda w, expect=1: bool(np.sign(w['mean']) == expect and w['p_wilcoxon'] < 0.05
                                          and (w['n_positive'] if expect > 0 else w['n'] - w['n_positive']) >= 8)
            w1 = _wilc(g('wa', 'matched_inv') - g('plain', 'matched_inv'))
            w2 = _wilc(g('wa', 'inv') - g('wa', 'matched_inv'))
            out[f'{neuron}_{rule}'] = {
                'n_runs': len(R),
                'H_W1_wa_helps': {**w1, 'pass': ok(w1)},
                'H_W2_inv_beyond_wa': {**w2, 'pass': ok(w2)},
                'inv_beyond_wa_evalrest': _wilc(g('wa', 'inv') - g('wa', 'matched_inv_evalrest')),
                'mod_beyond_wa': _wilc(g('wa', 'mod') - g('wa', 'matched_mod')),
                'inv_plain_delta': _wilc(g('plain', 'inv') - g('plain', 'matched_inv')),
                'H_W3': {f'{w}_{c}': {'BWT': float(g(w, c).mean()), 'ACC': float(g(w, c, 'ACC').mean())}
                         for w in ('plain', 'wa') for c in ('matched_inv', 'inv')}}
    cells = [v for v in out.values() if isinstance(v, dict)]
    n_pass = sum(v['H_W2_inv_beyond_wa']['pass'] for v in cells)
    out['verdict'] = ('sterowanie dodaje coś ponad WA' if n_pass >= 3 else
                      'WA zastępuje sterowanie' if cells and n_pass == 0 and all(v['H_W2_inv_beyond_wa']['mean'] <= 0.02 for v in cells)
                      else 'częściowo')
    out['n_cells_pass_H_W2'] = int(n_pass)
    return out


def analyze_e311():
    """E3.11 — potwierdzenie na sieciach 5–9 (prereg.md sek. 6m)."""
    runs = _load('e35_confirm/*.json')
    e35 = {}
    for neuron in ('izh', 'lif'):
        for rule, expect in (('rstdp', -1), ('delta', -1), ('rgate', 1)):
            rs = [r for r in runs if r['neuron'] == neuron and r['rule'] == rule]
            if not rs:
                continue
            get = lambda r, g, k: [x for x in r['results'] if x['g'] == g and x['kind'] == k][0]['BWT']
            w = _wilc([get(r, 1.0, 'mod') - get(r, 1.0, 'matched') for r in rs])
            n_ok = w['n_positive'] if expect > 0 else w['n'] - w['n_positive']
            e35[f'{neuron}_{rule}'] = {**w, 'expected_sign': expect,
                                        'pass': bool(np.sign(w['mean']) == expect and w['p_wilcoxon'] < 0.05 and n_ok >= 8),
                                        'delta_minus1': _wilc([get(r, -1.0, 'mod') - get(r, -1.0, 'matched') for r in rs])}
    e39 = analyze_e39('e39_confirm')
    return {'e35': e35, 'e35_confirmed': bool(len(e35) == 6 and all(v['pass'] for v in e35.values())), 'e39': e39}


def analyze_e312():
    """E3.12/E3.13 — mapa warunków i reguła wyboru kandydatów z prereg.md sek. 6n."""
    runs = _load('e312/*_s?_o?.json')
    cells = defaultdict(list)
    for r in runs:
        cells[(r['knob'], r['rule'], r['N'])].append(r['results'])
    out = {'cells': {}, 'candidates': []}
    is_cand = lambda w, dacc: bool(w['mean'] >= 0.02 and w['p_wilcoxon'] < 0.01 and w['n_positive'] >= 9 and dacc >= -0.01)
    for (knob, rule, N), rs in sorted(cells.items()):
        g = lambda c, k='BWT': np.array([x[c][k] for x in rs])
        c = {'n_runs': len(rs)}
        if knob == 'kwta':
            for name in ('mod', 'inv'):
                w = _wilc(g(name) - g(f'matched_{name}'))
                dacc = float((g(name, 'ACC') - g(f'matched_{name}', 'ACC')).mean())
                c[name] = {**w, 'dACC': dacc, 'ACC_fixed': float(g(f'matched_{name}', 'ACC').mean()),
                           'BWT_fixed': float(g(f'matched_{name}').mean()), 'candidate': is_cand(w, dacc)}
            c['inv_evalrest'] = _wilc(g('inv') - g('matched_inv_evalrest'))
            for name in ('mod', 'inv'):
                if c[name]['candidate']:
                    out['candidates'].append(f'{knob}|{rule}|N{N}|{name}')
        else:
            ws = {ctl: _wilc(g('rec') - g(ctl)) for ctl in ('fixed', 'rec_always', 'rec_rand')}
            daccs = {ctl: float((g('rec', 'ACC') - g(ctl, 'ACC')).mean()) for ctl in ws}
            c.update({f'rec_vs_{ctl}': {**w, 'dACC': daccs[ctl]} for ctl, w in ws.items()})
            c['ACC_fixed'], c['BWT_fixed'] = float(g('fixed', 'ACC').mean()), float(g('fixed').mean())
            c['ACC_rec'], c['BWT_rec'] = float(g('rec', 'ACC').mean()), float(g('rec').mean())
            c['candidate'] = all(is_cand(ws[ctl], daccs[ctl]) for ctl in ws)
            if c['candidate']:
                out['candidates'].append(f'{knob}|{rule}|N{N}|rec')
        out['cells'][f'{knob}|{rule}|N{N}'] = c
    out['n_cells_tested'] = len(out['cells'])
    return out


def _knob_cell(rs):
    """Efekty A2/A3 względem kontroli; wspólne dla E3.14 (run_deep) i potwierdzenia E3.15."""
    g = lambda c, k='BWT': np.array([x[c][k] for x in rs])
    out = {'n_runs': len(rs)}
    for name in ('mod', 'inv'):
        if name in rs[0]:
            w = _wilc(g(name) - g(f'matched_{name}'))
            out[name] = {**w, 'dACC': float((g(name, 'ACC') - g(f'matched_{name}', 'ACC')).mean()),
                         'ACC_fixed': float(g(f'matched_{name}', 'ACC').mean()), 'BWT_fixed': float(g(f'matched_{name}').mean())}
    if 'matched_inv_evalrest' in rs[0]:
        out['inv_evalrest'] = _wilc(g('inv') - g('matched_inv_evalrest'))
    if 'rec' in rs[0]:
        for ctl in ('fixed', 'rec_always', 'rec_rand'):
            out[f'rec_vs_{ctl}'] = {**_wilc(g('rec') - g(ctl)), 'dACC': float((g('rec', 'ACC') - g(ctl, 'ACC')).mean())}
    return out


def analyze_e314():
    """E3.14 — mapa 18 komórek i reguła kandydatów (prereg.md sek. 6n, 6o)."""
    runs = _load('e314/*_s?_o?.json')
    cells = defaultdict(list)
    for r in runs:
        cells[(r['loss'], r['D'], r['H'])].append(r['results'])
    out = {'cells': {}, 'candidates': []}
    cand = lambda w: bool(w['mean'] >= 0.02 and w['p_wilcoxon'] < 0.01 and w['n_positive'] >= 9 and w['dACC'] >= -0.01)
    for (l, d, h), rs in sorted(cells.items()):
        c = _knob_cell(rs)
        for b in ('fixed', 'relu', 'ewc'):
            c[f'{b}_ACC'] = float(np.mean([x[b]['ACC'] for x in rs]))
            c[f'{b}_BWT'] = float(np.mean([x[b]['BWT'] for x in rs]))
            c[f'{b}_within'] = float(np.mean([x[b]['acc_within_old'] for x in rs]))
        key = f'{l}|D{d}|H{h}'
        out['cells'][key] = c
        out['candidates'] += [f'{key}|{n}' for n in ('mod', 'inv') if cand(c[n])]
        if all(cand(c[f'rec_vs_{t}']) for t in ('fixed', 'rec_always', 'rec_rand')):
            out['candidates'].append(f'{key}|rec')
    return out


def analyze_e315():
    """E3.15 — potwierdzenie na sieciach 5–9: efekt > 0, p < 0.05, ≥ 8/10 (prereg.md sek. 6n, 6p)."""
    out = {}
    for ds in ('mnist', 'fashion', 'cifar10f', 'cifar10f_retuned'):
        cells = defaultdict(list)
        for r in _load(f'e315_{ds}/*_s?_o?.json'):
            cells[(r['knob'], r['rule'], r['N'])].append(r['results'])
        res = {}
        for (knob, rule, N), rs in sorted(cells.items()):
            c = _knob_cell(rs)
            for name in ('mod', 'inv'):
                if name in c:
                    w = c[name]
                    w['confirmed'] = bool(w['mean'] > 0 and w['p_wilcoxon'] < 0.05 and w['n_positive'] >= 8)
            res[f'{knob}|{rule}|N{N}'] = c
        out[ds] = res
    return out


def analyze_e315d():
    """Potwierdzenie kandydatów E3.14 (prereg.md sek. 6q)."""
    out = {}
    for ds in ('mnist', 'fashion', 'cifar10f'):
        cells = defaultdict(list)
        for r in _load(f'e315d_{ds}/*_s?_o?.json'):
            cells[(r['loss'], r['D'], r['H'])].append(r['results'])
        res = {}
        for (l, d, h), rs in sorted(cells.items()):
            c = _knob_cell(rs)
            for name in ('mod', 'inv'):
                w = c[name]
                w['confirmed'] = bool(w['mean'] > 0 and w['p_wilcoxon'] < 0.05 and w['n_positive'] >= 8)
            for b in ('fixed', 'relu', 'ewc'):
                c[f'{b}_ACC'] = float(np.mean([x[b]['ACC'] for x in rs]))
            res[f'{l}|D{d}|H{h}'] = c
        out[ds] = res
    return out


def split_acc(A):
    """Macierz dokładności → (nauka tuż po zadaniu, stare zadania na końcu, ostatnie zadanie, ACC)."""
    A = np.array(A, float)
    T = len(A) - 1
    return {'learn': float(np.mean([A[j, j] for j in range(T + 1)])), 'old_final': float(A[T, :T].mean()),
            'last': float(A[T, T]), 'ACC': float(A[T].mean())}


def analyze_e316():
    """E3.16 — kryteria H-S1…H-S3 z prereg.md sek. 6r."""
    ok = lambda w: bool(w['mean'] > 0 and w['p_wilcoxon'] < 0.05 and w['n_positive'] >= 8)
    out = {}
    for ds in ('mnist', 'fashion', 'cifar10f'):
        cells = defaultdict(list)
        for r in _load(f'e316_{ds}/*_s*_o?.json'):
            cells[r['H']].append({c: split_acc(v['acc']) for c, v in r['results'].items()})
        res = {}
        for H, rs in sorted(cells.items()):
            g = lambda c, k: np.array([x[c][k] for x in rs])
            s1 = _wilc(g('matched_mod_wa', 'old_final') - g('matched_mod', 'old_final'))
            s2o = _wilc(g('mod_wa', 'old_final') - g('matched_mod_wa', 'old_final'))
            s2a = _wilc(g('mod_wa', 'ACC') - g('matched_mod_wa', 'ACC'))
            s3 = _wilc(g('mod', 'ACC') - g('matched_mod_wa', 'ACC'))
            res[H] = {'n_runs': len(rs), 'H_S1': {**s1, 'pass': ok(s1)}, 'H_S2_old': s2o, 'H_S2_acc': s2a,
                      'H_S2_pass': ok(s2o) and ok(s2a), 'H_S3': {**s3, 'pass': ok(s3)},
                      'means': {c: {k: float(g(c, k).mean()) for k in rs[0][c]} for c in rs[0]}}
        if res:
            v = list(res.values())
            verdict = ('nie rozstrzyga' if not all(x['H_S1']['pass'] for x in v) else
                       'sterowanie wnosi' if all(x['H_S2_pass'] or x['H_S3']['pass'] for x in v) else
                       'korekta wystarcza' if not any(x['H_S2_pass'] or x['H_S3']['pass'] for x in v) else 'mieszane')
            res['verdict'] = verdict
        out[ds] = res
    return out


def analyze_e317():
    """E3.17 — mapa i kandydaci wg prereg.md sek. 6s; miary old_final i ACC."""
    runs = _load('e317/*_s?_o?.json')
    cells = defaultdict(list)
    for r in runs:
        cells[(r['scen'], r['D'], r['H'])].append(r['results'])
    out = {'cells': {}, 'candidates': []}
    ok = lambda w, da: bool(w['mean'] >= 0.02 and w['p_wilcoxon'] < 0.01 and w['n_positive'] >= 9 and da >= -0.01)
    plans = {'mod': ('matched_mod', 'matched_mod_evalrest'), 'inv': ('matched_inv', 'matched_inv_evalrest'),
             'rec': ('fixed', 'rec_always', 'rec_rand'), 'ctx_n': ('fixed', 'ctx_rand')}
    for (sc, d, h), rs in sorted(cells.items()):
        g = lambda c, k: np.array([x[c][k] for x in rs])
        c = {'n_runs': len(rs), 'means': {k: {m: float(g(k, m).mean()) for m in ('old_final', 'ACC', 'learn', 'last')} for k in rs[0]},
             'n_ctx': float(g('ctx_n', 'n_ctx').mean()) if 'ctx_n' in rs[0] else None}
        key = f'{sc}|D{d}|H{h}'
        for cond, ctls in plans.items():
            res, cand = {}, True
            for ctl in ctls:
                w = _wilc(g(cond, 'old_final') - g(ctl, 'old_final'))
                da = float((g(cond, 'ACC') - g(ctl, 'ACC')).mean())
                res[ctl] = {**w, 'dACC': da}
                cand = cand and ok(w, da)
            c[cond] = res
            if cand:
                out['candidates'].append(f'{key}|{cond}')
        out['cells'][key] = c
    return out


def analyze_eval_ctl():
    """Kontrole poziomu oceny (prereg.md sek. 6s): CE maskowana i E3.6x."""
    out = {'masked': {}, 'e36x': {}}
    for ds in ('mnist', 'fashion', 'cifar10f'):
        cells = defaultdict(list)
        for r in _load(f'e317_evalctl_{ds}/*_s*_o?.json'):
            cells[r['H']].append(r['results'])
        for H, rs in sorted(cells.items()):
            g = lambda c, k: np.array([x[c][k] for x in rs])
            out['masked'][f'{ds}|H{H}'] = {f'{n}_vs_{ctl}': {m: _wilc(g(n, m) - g(ctl, m)) for m in ('old_final', 'ACC')}
                                           for n, ctl in (('mod', 'matched_mod'), ('mod', 'matched_mod_evalrest'),
                                                          ('inv', 'matched_inv'), ('inv', 'matched_inv_evalrest'))}
    cells = defaultdict(list)
    for r in _load('e36x/ctl/learn_*.json'):
        cells[(r['r_in'], r['rule'])].append(r['results'])
    pick = lambda r, g, k: [x for x in r if x['g'] == g and x['kind'] == k][0]
    for (ri, rule), rs in sorted(cells.items()):
        c = {}
        for g in (1.0, -1.0):
            for ctl in ('matched', 'matched_evalrest'):
                A = [split_acc(pick(r, g, 'mod')['acc']) for r in rs]
                B = [split_acc(pick(r, g, ctl)['acc']) for r in rs]
                c[f'g{g:+.0f}_vs_{ctl}'] = {m: _wilc([x[m] - y[m] for x, y in zip(A, B)]) for m in ('old_final', 'ACC')}
            c[f'g{g:+.0f}_ACC_evalrest'] = float(np.mean([split_acc(pick(r, g, 'matched_evalrest')['acc'])['ACC'] for r in rs]))
        out['e36x'][f'Rin{ri}|{rule}'] = c
    return out


def analyze_e318():
    """E3.18 — potwierdzenie i kontrola oceny E3.5 (prereg.md sek. 6t)."""
    ok = lambda w, da: bool(w['mean'] > 0 and w['p_wilcoxon'] < 0.05 and w['n_positive'] >= 8 and da >= -0.01)
    plans = {'ctx_n': ('fixed', 'ctx_rand'), 'inv': ('matched_inv', 'matched_inv_evalrest')}
    out = {'confirm': {}, 'e35_ctl': {}}
    for ds in ('mnist', 'fashion', 'cifar10f'):
        cells = defaultdict(list)
        for r in _load(f'e318_{ds}/*_s?_o?.json'):
            cells[(r['scen'], r['D'])].append(r['results'])
        for (sc, d), rs in sorted(cells.items()):
            g = lambda c, k: np.array([x[c][k] for x in rs])
            c = {'n_runs': len(rs), 'means': {k: {m: float(g(k, m).mean()) for m in ('old_final', 'ACC', 'learn', 'last')} for k in rs[0]}}
            cond = 'ctx_n' if 'ctx_n' in rs[0] else 'inv'
            c['n_ctx'] = float(g('ctx_n', 'n_ctx').mean()) if cond == 'ctx_n' else None
            conf = True
            for ctl in plans[cond]:
                w, da = _wilc(g(cond, 'old_final') - g(ctl, 'old_final')), float((g(cond, 'ACC') - g(ctl, 'ACC')).mean())
                c[ctl] = {**w, 'dACC': da}
                conf = conf and ok(w, da)
            c['confirmed'] = conf
            out['confirm'][f'{ds}|{sc}|D{d}|{cond}'] = c
    cells = defaultdict(list)
    for r in _load('e35_ctl/*.json'):
        cells[(r['neuron'], r['rule'])].append(r['results'])
    pick = lambda r, g, k: [x for x in r if x['g'] == g and x['kind'] == k][0]
    want = {('rgate', 1.0): 1, ('rstdp', 1.0): -1, ('delta', 1.0): -1, ('rstdp', -1.0): 1, ('delta', -1.0): 1}
    passed = {}
    for (n, rule), rs in sorted(cells.items()):
        for (ru, g), sign in want.items():
            if ru != rule:
                continue
            A = [split_acc(pick(r, g, 'mod')['acc']) for r in rs]
            res = {}
            for ctl in ('matched', 'matched_evalrest'):
                B = [split_acc(pick(r, g, ctl)['acc']) for r in rs]
                res[ctl] = {m: _wilc([x[m] - y[m] for x, y in zip(A, B)]) for m in ('old_final', 'ACC', 'learn', 'last')}
                res[ctl]['BWT'] = _wilc([pick(r, g, 'mod')['BWT'] - pick(r, g, ctl)['BWT'] for r in rs])
            w = res['matched_evalrest']['old_final']
            n_ok = w['n_positive'] if sign > 0 else w['n'] - w['n_positive']
            res['pass'] = bool(np.sign(w['mean']) == sign and w['p_wilcoxon'] < 0.05 and n_ok >= int(np.ceil(0.8 * w['n'])))
            out['e35_ctl'][f'{n}|{rule}|g{g:+.0f}'] = res
            passed[(n, rule, g)] = res['pass']
    if passed:
        out['direction_rule_holds'] = all(passed.get((n, 'rgate', 1.0)) and any(passed.get((n, r, g)) for r, g in want if r != 'rgate') for n in ('izh', 'lif'))
    return out


def analyze_e319():
    """E3.19, E3.19c, E3.20 — reguły z prereg.md sek. 6u, 6v."""
    runs = _load('e319/*_s?_o?.json')
    hold = {(r['scen'], r['D'], r['seed'], r['order_seed']): r['results'] for r in _load('e320/*_s?_o?.json')}
    cells = defaultdict(list)
    for r in runs:
        cells[(r['scen'], r['D'])].append(r)
    out = {'map': {}, 'selected': [], 'selected_e320': [], 'confirm': {}}
    for (sc, d), rs in sorted(cells.items()):
        base = np.array([r['results']['base']['ACC'] for r in rs])
        c = {'base_ACC': float(base.mean())}
        for v in rs[0]['results']:
            a = np.array([r['results'][v]['ACC'] for r in rs])
            w = _wilc(a - base)
            c[v] = {'ACC': float(a.mean()), 'old_final': float(np.mean([r['results'][v]['old_final'] for r in rs])), 'vs_base': w}
            if v not in ('base', 'fixed', 'ctx_o', 'base_rand') and w['mean'] >= 0.02 and w['p_wilcoxon'] < 0.01 and w['n_positive'] >= 9:
                out['selected'].append(f'{sc}|D{d}|{v}')
        for v in (next(iter(hold.values()), {})):
            pairs = [(hold[(sc, d, r['seed'], r['order_seed'])][v], r['results']['base']) for r in rs if (sc, d, r['seed'], r['order_seed']) in hold]
            if pairs:
                w = _wilc([x['ACC'] - y['ACC'] for x, y in pairs])
                c[v] = {'ACC': float(np.mean([x['ACC'] for x, _ in pairs])), 'old_final': float(np.mean([x['old_final'] for x, _ in pairs])),
                        'n_ctx': float(np.mean([x['n_ctx'] for x, _ in pairs])), 'vs_base': w}
                if w['mean'] >= 0.02 and w['p_wilcoxon'] < 0.01 and w['n_positive'] >= 9:
                    out['selected_e320'].append(f'{sc}|D{d}|{v}')
        out['map'][f'{sc}|D{d}'] = c
    for ds in ('mnist', 'fashion', 'cifar10f'):
        for tag in ('f10', 'f25'):
            rs = [r['results'] for r in _load(f'e319c_{ds}_{tag}/*_s*_o?.json')]
            if not rs:
                continue
            g = lambda c, k: np.array([x[c][k] for x in rs])
            c = {'n_runs': len(rs), 'means': {k: {m: float(g(k, m).mean()) for m in ('old_final', 'ACC')} for k in rs[0]}}
            ok = True
            for ctl in ('fixed', 'ctx_rand', 'ewc'):
                wa, wo = _wilc(g('ctx_n', 'ACC') - g(ctl, 'ACC')), _wilc(g('ctx_n', 'old_final') - g(ctl, 'old_final'))
                c[ctl] = {'ACC': wa, 'old_final': wo}
                ok = ok and all(w['mean'] > 0 and w['p_wilcoxon'] < 0.05 and w['n_positive'] >= 8 for w in (wa, wo))
            c['confirmed'] = ok
            out['confirm'][f'{ds}|{tag}'] = c
    return out


def analyze_e321():
    """E3.21 — ctx_n a replay (prereg.md sek. 6w); ctx_n i odniesienia z e319c, te same ziarna."""
    out = {}
    key = lambda r: (r['seed'], r['order_seed'])
    for ds in ('mnist', 'fashion', 'cifar10f'):
        for tag in ('f10', 'f25'):
            base = {key(r): r['results'] for r in _load(f'e319c_{ds}_{tag}/*_s*_o?.json')}
            new = {key(r): r['results'] for r in _load(f'e321_{ds}_{tag}/*_s*_o?.json')}
            er = {key(r): r['results'] for r in _load(f'e321_{ds}_f10/*_s*_o?.json')}
            ks = sorted(set(base) & set(new) & set(er))
            if not ks:
                continue
            get = lambda src, c, m: np.array([src[k][c][m] for k in ks])
            c = {'n_runs': len(ks), 'means': {}}
            for name, src in (('fixed', base), ('ewc', base), ('ctx_n', base), ('er200', er), ('er1000', er), ('er1000_kwta', er), ('ctx_er', new)):
                c['means'][name] = {m: float(get(src, name, m).mean()) for m in ('ACC', 'old_final')}
            for ctl in ('er200', 'er1000'):
                c[f'ctx_n_vs_{ctl}'] = {m: _wilc(get(base, 'ctx_n', m) - get(er, ctl, m)) for m in ('ACC', 'old_final')}
            c['ctx_er_vs_er1000'] = {m: _wilc(get(new, 'ctx_er', m) - get(er, 'er1000', m)) for m in ('ACC', 'old_final')}
            out[f'{ds}|{tag}'] = c
    return out


def analyze_e322():
    """E3.22 — potwierdzenie inf_hold w class-IL (prereg.md sek. 6x)."""
    out = {}
    for ds in ('mnist', 'fashion', 'cifar10f'):
        cells = defaultdict(list)
        for r in _load(f'e322_{ds}/*_s*_o?.json'):
            cells[r['D']].append(r['results'])
        for d, rs in sorted(cells.items()):
            g = lambda c, m: np.array([x[c][m] for x in rs])
            c = {'n_runs': len(rs), 'means': {k: {m: float(g(k, m).mean()) for m in ('ACC', 'old_final')} for k in rs[0]}}
            ok = True
            for ctl in ('fixed', 'hold_rand', 'ewc', 'er1000'):
                wa, wo = _wilc(g('hold_gap6000', 'ACC') - g(ctl, 'ACC')), _wilc(g('hold_gap6000', 'old_final') - g(ctl, 'old_final'))
                c[ctl] = {'ACC': wa, 'old_final': wo}
                if ctl != 'er1000':
                    ok = ok and all(w['mean'] > 0 and w['p_wilcoxon'] < 0.05 and w['n_positive'] >= 8 for w in (wa, wo))
            c['confirmed'] = ok
            out[f'{ds}|D{d}'] = c
    return out


def analyze_e40():
    """E4.0 — tabela metod odniesienia i test poprawności środowiska (prereg.md sek. 7.0)."""
    runs = _load('e40/*_s?.json')
    cells = defaultdict(lambda: defaultdict(list))
    for r in runs:
        cells[(r['dataset'], r['n_tasks'])][r['method']].append(r)
    out = {}
    for (ds, T), ms in sorted(cells.items()):
        tab = {m: {k: (float(np.mean([x[k] for x in rs])), float(np.std([x[k] for x in rs]))) for k in ('ACC', 'old_final', 'learn', 'forgetting')}
               for m, rs in ms.items()}
        acc = lambda m: tab[m]['ACC'][0] if m in tab else float('nan')
        checks = {'finetune<=1.5/T': acc('finetune') <= 1.5 / T,
                  'joint>all': all(acc('joint') > acc(m) for m in tab if m != 'joint'),
                  'ER>finetune+0.10': acc('er') >= acc('finetune') + 0.10,
                  'BiC>=ER-0.02': acc('bic') >= acc('er') - 0.02,
                  'EWC,LwF<=ER': acc('ewc') <= acc('er') and acc('lwf') <= acc('er')}
        out[f'{ds}|T{T}'] = {'table': tab, 'n_seeds': {m: len(rs) for m, rs in ms.items()}, 'checks': checks, 'all_pass': all(checks.values())}
    return out


def analyze_e41():
    """E4.1 — zasada kierunku na Split-CIFAR-100 (prereg.md sek. 7.1): ctrl_g względem evalrest_g w old_final."""
    pred = {('rgate', 1.0): +1, ('masked', 1.0): +1, ('delta', 1.0): -1, ('seen', 1.0): -1, ('delta', -1.0): +1, ('seen', -1.0): +1}
    nodep, dep = ('rgate', 'masked'), ('delta', 'seen')
    hp_path = os.path.join(RES, 'e41', 'hparams.json')
    hps = json.load(open(hp_path)) if os.path.exists(hp_path) else {}
    cells = defaultdict(list)
    for r in _load('e41/*_s*_o?.json'):
        cells[(r['rule'], r['n_tasks'])].append(r)
    out = {}
    for (rule, T), rs in sorted(cells.items()):
        fam = 'local' if rule in ('rgate', 'delta') else 'deep'
        tune = hps.get(f'{fam}_{rule}_T10', {}).get('best', {})
        usable = tune.get('learn', 0.0) >= 0.30
        R = [r['results'] for r in rs]
        c = {'n': len(rs), 'usable': usable, 'tune': tune,
             'fixed': {m: float(np.mean([x['fixed'][m] for x in R])) for m in ('ACC', 'old_final', 'learn')}, 'doses': {}}
        if 'relu' in R[0]:
            c['relu'] = {m: float(np.mean([x['relu'][m] for x in R])) for m in ('ACC', 'old_final', 'learn')}
        for g in (-1.0, -0.5, 0.5, 1.0):
            k = f'{g:+}'
            row = {}
            for ref in ('evalrest', 'matched'):
                for m in ('old_final', 'ACC'):
                    d = np.array([x[f'ctrl_{k}'][m] - x[f'{ref}_{k}'][m] for x in R])
                    p = float(stats.wilcoxon(d).pvalue) if len(d) > 1 and np.any(d != 0) else 1.0
                    row[f'{m}_vs_{ref}'] = {'mean': float(d.mean()), 'p': p, 'n_pos': int((d > 0).sum()), 'n_neg': int((d < 0).sum())}
            row['mean_f'] = float(np.mean([x[f'ctrl_{k}']['mean_f'] for x in R]))
            sgn = pred.get((rule, g))
            if sgn is not None:
                e = row['old_final_vs_evalrest']
                n_right = e['n_pos'] if sgn > 0 else e['n_neg']
                row['prediction'] = sgn
                row['pass'] = bool(usable and e['p'] < 0.05 and np.sign(e['mean']) == sgn and n_right >= int(0.8 * len(R)))
            c['doses'][k] = row
        out[f'{rule}|T{T}'] = c
    for T in sorted({T for _, T in cells}):
        ok = lambda r, g: out.get(f'{r}|T{T}', {}).get('doses', {}).get(f'{g:+}', {}).get('pass', False)
        out[f'verdict|T{T}'] = {'rule_stands': any(ok(r, 1.0) for r in nodep) and any(ok(r, -1.0) for r in dep),
                                'full_replication': all(ok(r, g) for (r, g) in pred),
                                'passes': {f'{r} g{g:+}': ok(r, g) for (r, g) in pred}}
    return out


def analyze_e41b():
    """E4.1b — moment sterowania: ctrl_g względem shift_g (prereg.md sek. 7.2); opisowo shuf i rozkład względem E4.1."""
    pred = {('rgate', 1.0): +1, ('masked', 1.0): +1, ('delta', 1.0): -1, ('seen', 1.0): -1, ('delta', -1.0): +1, ('seen', -1.0): +1}
    nodep, dep = ('rgate', 'masked'), ('delta', 'seen')
    cells = defaultdict(list)
    for r in _load('e41b/*_s*_o?.json'):
        fam = r['family']
        e41 = os.path.join(RES, 'e41', f"{fam}_{r['rule']}_T{r['n_tasks']}_s{r['seed']}_o{r['order']}.json")
        r['e41'] = json.load(open(e41))['results'] if os.path.exists(e41) else None
        cells[(r['rule'], r['n_tasks'])].append(r)

    def test(d):
        d = np.asarray(d)
        p = float(stats.wilcoxon(d).pvalue) if len(d) > 1 and np.any(d != 0) else 1.0
        return {'mean': float(d.mean()), 'p': p, 'n_pos': int((d > 0).sum()), 'n_neg': int((d < 0).sum())}
    out = {}
    for (rule, T), rs in sorted(cells.items()):
        c = {'n': len(rs), 'doses': {}}
        for g in (-1.0, 1.0):
            k = f'{g:+}'
            R = [r['results'] for r in rs]
            row = {f'{m}_ctrl_vs_{ref}': test([x[f'ctrl_{k}'][m] - x[f'{ref}_{k}'][m] for x in R]) for ref in ('shift', 'shuf') for m in ('old_final', 'ACC')}
            if all(r['e41'] for r in rs):
                row['old_final_evalrest_minus_shift'] = test([r['e41'][f'evalrest_{k}']['old_final'] - r['results'][f'shift_{k}']['old_final'] for r in rs])
                row['old_final_matched_minus_shift'] = test([r['e41'][f'matched_{k}']['old_final'] - r['results'][f'shift_{k}']['old_final'] for r in rs])
            row['f_boundary'] = float(np.mean([x[f'ctrl_{k}']['f_boundary'] for x in R]))
            row['f_inside'] = float(np.mean([x[f'ctrl_{k}']['f_inside'] for x in R]))
            e = row['old_final_ctrl_vs_shift']
            sg = int(np.sign(e['mean']))
            row['timing_matters'] = bool(e['p'] < 0.05 and (e['n_pos'] if sg > 0 else e['n_neg']) >= int(0.8 * len(rs)))
            if (rule, g) in pred:
                row['prediction'] = pred[(rule, g)]
                row['pass'] = bool(row['timing_matters'] and sg == pred[(rule, g)])
            c['doses'][k] = row
        out[f'{rule}|T{T}'] = c
    for T in sorted({T for _, T in cells}):
        ok = lambda r, g: out.get(f'{r}|T{T}', {}).get('doses', {}).get(f'{g:+}', {}).get('pass', False)
        out[f'verdict|T{T}'] = {'rule_stands': any(ok(r, 1.0) for r in nodep) and any(ok(r, -1.0) for r in dep),
                                'full_replication': all(ok(r, g) for (r, g) in pred),
                                'passes': {f'{r} g{g:+}': ok(r, g) for (r, g) in pred},
                                'timing_matters': {f'{r} g{g:+}': out.get(f'{r}|T{T}', {}).get('doses', {}).get(f'{g:+}', {}).get('timing_matters')
                                                   for r in nodep + dep for g in (-1.0, 1.0)}}
    return out


def analyze_e41c():
    """E4.1c — kontrola momentu na Split-MNIST w ustawieniu E3.18 (prereg.md sek. 7.3): mod względem shift, old_final."""
    pred = {('rgate', 1.0): +1, ('rstdp', 1.0): -1, ('delta', 1.0): -1, ('rstdp', -1.0): +1, ('delta', -1.0): +1}

    def test(d):
        d = np.asarray(d)
        p = float(stats.wilcoxon(d).pvalue) if len(d) > 1 and np.any(d != 0) else 1.0
        return {'mean': float(d.mean()), 'p': p, 'n_pos': int((d > 0).sum()), 'n_neg': int((d < 0).sum())}
    cells = defaultdict(list)
    for r in _load('e41c/*_s*_o?.json'):
        old = os.path.join(RES, 'e35_ctl', f"{r['neuron']}_{r['rule']}_s{r['seed']}_o{r['order_seed']}.json")
        r['ctl'] = json.load(open(old))['results'] if os.path.exists(old) else None
        cells[(r['neuron'], r['rule'])].append(r)
    out = {}
    for (nrn, rule), rs in sorted(cells.items()):
        c = {'n': len(rs), 'doses': {}}
        for g in (-1.0, 1.0):
            get = lambda res, kind: next(split_acc(x['acc']) for x in res if x['kind'] == kind and x['g'] == g)
            row = {}
            for ref in ('shift', 'shuf'):
                for m in ('old_final', 'ACC'):
                    row[f'{m}_mod_vs_{ref}'] = test([get(r['results'], 'mod')[m] - get(r['results'], ref)[m] for r in rs])
            if all(r['ctl'] for r in rs):
                row['repro_max_abs'] = float(max(abs(get(r['results'], 'mod')['ACC'] - get(r['ctl'], 'mod')['ACC']) for r in rs))
                for k in ('matched', 'matched_evalrest'):
                    row[f'old_final_mod_vs_{k}'] = test([get(r['ctl'], 'mod')['old_final'] - get(r['ctl'], k)['old_final'] for r in rs])
                    row[f'old_final_{k}_minus_shift'] = test([get(r['ctl'], k)['old_final'] - get(r['results'], 'shift')['old_final'] for r in rs])
            e = row['old_final_mod_vs_shift']
            sg = int(np.sign(e['mean']))
            row['timing_matters'] = bool(e['p'] < 0.05 and (e['n_pos'] if sg > 0 else e['n_neg']) >= int(0.8 * len(rs)))
            if (rule, g) in pred:
                row['prediction'] = pred[(rule, g)]
                row['pass'] = bool(row['timing_matters'] and sg == pred[(rule, g)])
            c['doses'][f'{g:+}'] = row
        out[f'{nrn}|{rule}'] = c
    ok = lambda n, r, g: out.get(f'{n}|{r}', {}).get('doses', {}).get(f'{g:+}', {}).get('pass', False)
    nrns = sorted({n for n, _ in cells})
    out['verdict'] = {'rule_stands': all(ok(n, 'rgate', 1.0) and (ok(n, 'rstdp', -1.0) or ok(n, 'delta', -1.0)) for n in nrns) if nrns else False,
                      'delta_sparser_helps': {n: (lambda e: bool(e['p'] < 0.05 and e['mean'] > 0 and e['n_pos'] >= 16))(
                          out[f'{n}|delta']['doses']['+1.0']['old_final_mod_vs_shift']) for n in nrns if f'{n}|delta' in out},
                      'passes': {f'{n} {r} g{g:+}': ok(n, r, g) for n in nrns for (r, g) in pred}}
    return out


def analyze_e51():
    """E5.1 — lokalna dekorelacja i reguły trójczynnikowe (prereg.md sek. 8.1): H-D1…H-D4, H-G1, H-G2, H-R1 i bramka G1."""
    def test(d):
        d = np.asarray(d)
        p = float(stats.wilcoxon(d).pvalue) if len(d) > 1 and np.any(d != 0) else 1.0
        return {'mean': float(d.mean()), 'p': p, 'n_pos': int((d > 0).sum()), 'n': len(d)}
    ok = lambda w, thr=0.0: bool(w['mean'] > thr and w['p'] < 0.05 and w['n_pos'] >= int(0.8 * w['n']))
    out = {}
    for T in (10, 20):
        rs = [r['results'] for r in _load(f'e51/T{T}_s*_o?.json')]
        if not rs:
            continue
        g = lambda c, m='ACC': np.array([r[c][m] for r in rs])
        c = {'n': len(rs), 'ACC': {k: [float(g(k).mean()), float(g(k).std())] for k in rs[0]},
             'old_final': {k: float(g(k, 'old_final').mean()) for k in rs[0]}}
        d1, d3a, d3b, d4 = test(g('local') - g('none')), test(g('local') - g('global')), test(g('local') - g('diag')), test(g('local') - g('local_task1'))
        gap = float(g('local').mean() - g('exact_all').mean())
        c['H_D1'] = {**d1, 'pass': ok(d1) and d1['mean'] >= 0.05}
        c['H_D2'] = {'local_minus_exact': gap, 'pass': gap >= -0.02}
        c['H_D3'] = {'vs_global': d3a, 'vs_diag': d3b, 'pass': ok(d3a) and ok(d3b) and d3a['mean'] >= 0.02 and d3b['mean'] >= 0.02}
        c['H_D4'] = {**d4, 'pass': ok(d4)}
        c['G1'] = bool(c['H_D1']['pass'] and c['H_D2']['pass'])
        c['drift'] = {'proto_in_minus_out': float(np.mean([r['local']['proto_in']['ACC'] - r['local']['ACC'] for r in rs])),
                      'chan_corr': {k: float(np.mean([r[k]['chan_corr'] for r in rs])) for k in ('none', 'local', 'global', 'diag')}}
        g1a, g1b, g2 = test(g('gate') - g('gate_const')), test(g('gate') - g('gate_shift')), test(g('gate') - g('local'))
        c['H_G1'] = {'vs_const': g1a, 'vs_shift': g1b, 'vs_anti': test(g('gate') - g('gate_anti')), 'pass': ok(g1a) and ok(g1b)}
        budget = float(np.mean([r['gate']['eta_sum'] / r['local']['eta_sum'] for r in rs]))
        c['H_G2'] = {'gate_minus_local': g2, 'budget_ratio': budget, 'pass': bool(g2['mean'] >= -0.005 and budget < 1.0),
                     'eta_boundary_over_inside': float(np.mean([r['gate']['eta_boundary'] / max(r['gate']['eta_inside'], 1e-12) for r in rs]))}
        c['H_R1'] = {}
        for rule in ('rgate', 'rstdp', 'delta'):
            w = test(g(f'{rule}_dec') - g(f'{rule}_raw'))
            c['H_R1'][rule] = {**w, 'raw': float(g(f'{rule}_raw').mean()), 'dec': float(g(f'{rule}_dec').mean()), 'pass': ok(w) and w['mean'] >= 0.03}
        out[f'T{T}'] = c
    return out


def analyze_e52():
    """E5.2 — „ucz bez hamowania, odtwarzaj z hamowaniem” (prereg.md sek. 8.2): H-E1 (równoważność), H-E2 (poziom), H-E3 (przełącznik trybu)."""
    def test(d):
        d = np.asarray(d)
        p = float(stats.wilcoxon(d).pvalue) if len(d) > 1 and np.any(d != 0) else 1.0
        return {'mean': float(d.mean()), 'p': p, 'n_pos': int((d > 0).sum()), 'n': len(d)}
    out = {}
    for ds in ('cifar100f', 'cifar10f', 'mnist', 'fashion'):
        runs = _load(f'e52/{ds}_s*_o?.json')
        if not runs:
            continue
        Ns = sorted({int(k.split('_')[0][1:]) for k in runs[0]['results']})
        c = {'n': len(runs), 'ACC': {}, 'H_E1': {}, 'H_E3': {}}
        for N in Ns:
            g = lambda v: np.array([r['results'][f'N{N}_{v}']['ACC'] for r in runs])
            c['ACC'][f'N{N}'] = {v: [float(g(v).mean()), float(g(v).std())] for v in ('xx', 'ridge', 'none', 'xy', 'yx', 'yy') if f'N{N}_{v}' in runs[0]['results']}
            by_seed = defaultdict(dict)
            for r in runs:
                by_seed[r['seed']][r['order']] = r['results'][f'N{N}_xx']['ACC']
            d_ridge = float(np.abs(g('xx') - g('ridge')).max())
            d_order = float(max([abs(v[0] - v[1]) for v in by_seed.values() if len(v) == 2] or [float('nan')]))
            c['H_E1'][f'N{N}'] = {'max_abs_xx_minus_ridge': d_ridge, 'max_abs_between_orders': d_order, 'pass': bool(d_ridge <= 0.001 and d_order <= 0.001)}
            if f'N{N}_xy' in runs[0]['results']:
                tests = {v: test(g('xx') - g(v)) for v in ('xy', 'yx', 'yy')}
                margin = float(g('xx').mean() - max(g(v).mean() for v in ('xy', 'yx', 'yy')))
                c['H_E3'][f'N{N}'] = {'tests': tests, 'margin_to_best': margin,
                                      'pass': bool(margin >= 0.05 and all(w['mean'] > 0 and w['p'] < 0.05 and w['n_pos'] >= int(0.8 * w['n']) for w in tests.values()))}
        c['H_E1']['pass'] = all(v['pass'] for k, v in c['H_E1'].items() if k != 'pass')
        c['H_E3']['pass'] = all(v['pass'] for k, v in c['H_E3'].items() if k != 'pass')
        if ds == 'cifar100f' and 'N10000' in c['ACC']:
            c['H_E2'] = {'ACC_N10000': c['ACC']['N10000']['xx'][0], 'pass': bool(c['ACC']['N10000']['xx'][0] >= 0.67)}
        out[ds] = c
    if 'cifar100f' in out:
        sec = sum(out[d]['H_E3']['pass'] for d in ('cifar10f', 'mnist', 'fashion') if d in out)
        m = out['cifar100f']
        out['verdict'] = {'thesis_stands': bool(m['H_E1']['pass'] and m.get('H_E2', {}).get('pass', False) and m['H_E3']['pass'] and sec >= 2), 'secondary_H_E3_passes': int(sec)}
    return out


def main():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    os.makedirs(FIG, exist_ok=True)
    summary = {'e31': analyze_e31(plt), 'e32': analyze_e32(plt), 'e33': analyze_e33(plt),
               'e34': analyze_e34(plt), 'e35': analyze_e35(), 'e36': analyze_e36(), 'e36x': analyze_e36('e36x'),
               'e37': analyze_e37(), 'e37b': analyze_e37b(), 'e38': analyze_e38(), 'e39': analyze_e39(), 'e39h': analyze_e39h(),
               'e310': analyze_e310(), 'e311': analyze_e311(), 'e312': analyze_e312(), 'e314': analyze_e314(), 'e315': analyze_e315(), 'e315d': analyze_e315d(), 'e316': analyze_e316(), 'e317': analyze_e317(), 'eval_ctl': analyze_eval_ctl(), 'e318': analyze_e318(), 'e319': analyze_e319(), 'e321': analyze_e321(), 'e322': analyze_e322(), 'e40': analyze_e40(), 'e41': analyze_e41(), 'e41b': analyze_e41b(), 'e41c': analyze_e41c(), 'e51': analyze_e51(), 'e52': analyze_e52()}
    with open(os.path.join(RES, 'summary.json'), 'w') as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
