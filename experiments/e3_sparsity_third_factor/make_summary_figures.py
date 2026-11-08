"""
E3 — figury podsumowujące do README (results/figures/summary/).

Zapis: figures/ (w repo; results/ jest w .gitignore).

  fig1_e31_accuracy_vs_f.png   dokładność i dekorelacja vs f (H-E3a)
  fig2_e32_phasic.png          dokładność vs hamowanie fazowe przy stałym f (H-E3b)
  fig3_e33_contrasts.png       różnice w zapominaniu parami (H-E3c, H-E3d, H-E3e)
  fig4_e33_conditions.png      zapominanie i dokładność każdego warunku (R-STDP)
  fig5_e34_code_vs_rule.png    kod × reguła czytnika (E3.4)
  fig6_regulator_trace.png     jak regulator reaguje na granice zadań

Zasady: jedna oś Y na panel (dwie miary → dwa panele), stała kolejność kolorów,
etykiety w kolorze tekstu, legenda przy ≥ 2 seriach.
"""
from __future__ import annotations

import glob
import json
import os

import matplotlib
import matplotlib.ticker
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'results')
OUT = os.path.join(HERE, 'figures')   # śledzone w gicie (wyjątek w .gitignore) — README się do nich odwołuje

# paleta referencyjna (skill dataviz, tryb jasny), kolejność stała
BLUE, ORANGE, AQUA, YELLOW, MAGENTA = '#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4'
GREY, INK, INK2, SURF = '#8a8985', '#0b0b0b', '#52514e', '#fcfcfb'

plt.rcParams.update({
    'figure.facecolor': SURF, 'axes.facecolor': SURF, 'savefig.facecolor': SURF,
    'axes.edgecolor': '#c9c8c3', 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
    'text.color': INK, 'axes.titlecolor': INK, 'axes.titlesize': 11, 'axes.titleweight': 'bold',
    'axes.labelsize': 9.5, 'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5, 'legend.fontsize': 8.5,
    'axes.grid': True, 'grid.color': '#e6e5e1', 'grid.linewidth': 0.8,
    'axes.spines.top': False, 'axes.spines.right': False, 'lines.linewidth': 2.0,
    'legend.frameon': False, 'font.family': 'DejaVu Sans',
})
NEUR = {'izh': 'Izhikevich', 'lif': 'LIF'}


def load(pattern):
    return [json.load(open(f)) for f in sorted(glob.glob(os.path.join(RES, pattern))) if '_quick' not in f]


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name), dpi=160, bbox_inches='tight')
    plt.close(fig)
    print('saved', name)


# ── Fig. 1 — E3.1 ────────────────────────────────────────────────────────────
def fig1():
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.4), sharex=True, gridspec_kw={'height_ratios': [2.2, 1]})
    for ci, n in enumerate(('izh', 'lif')):
        R = load(f'e31/{n}_s*_o0.json')
        # 2026-10-29 (prereg.md sek. 6k): poziomy f 70% i 90% z osobnych kodów — dołączane, gdy są dla wszystkich sieci
        hi = {r['seed']: r for r in load(f'e31_hi/{n}_s*_o0_hi.json')}
        use_hi = bool(hi) and all(r['seed'] in hi for r in R)

        def curve(code, key):
            rows = []
            for r in R:
                recs = r['records'] + (hi[r['seed']]['records'] if use_hi else [])
                rec = sorted([x for x in recs if x['code'] == code], key=lambda x: x['f_target'])
                rows.append([x[key] for x in rec])
            return np.array(rows)
        F = curve('dg', 'f_train').mean(0)
        ax = axes[0, ci]
        series = [('dg', 'acc_rstdp', BLUE, '-', 'DG, czytnik R-STDP'),
                  ('dg', 'acc_delta', ORANGE, '-', 'DG, czytnik delta'),
                  ('random_projection', 'acc_rstdp', AQUA, '-', 'losowa projekcja, R-STDP'),
                  ('dg', 'acc_logistic', GREY, '--', 'DG, regresja logistyczna (sufit)')]
        for code, key, col, ls, lab in series:
            A = curve(code, key)
            ax.plot(F, A.mean(0), color=col, ls=ls, marker='o', ms=4, label=lab)
            ax.fill_between(F, A.mean(0) - A.std(0), A.mean(0) + A.std(0), color=col, alpha=0.12, lw=0)
        A = curve('dg', 'acc_rstdp').mean(0)
        k = int(np.argmax(A))
        ax.annotate(f'maksimum R-STDP\nf = {F[k]:.0%}', (F[k], A[k]), xytext=(F[k] * 1.25, 0.62),
                    fontsize=8, color=INK2, arrowprops=dict(arrowstyle='-', color=INK2, lw=0.8))
        lo = min(0.55, min(curve(c, k).mean(0).min() for c, k, *_ in series) - 0.03)
        ax.set_ylim(lo, 0.97)
        ax.set_title(NEUR[n])
        ax.set_ylabel('dokładność (test, 1 epoka)' if ci == 0 else '')
        D = curve('dg', 'dec')
        axes[1, ci].plot(F, D.mean(0), color=MAGENTA, marker='s', ms=4)
        axes[1, ci].set_ylabel('dekorelacja dec\n= r_in − r_out' if ci == 0 else '')
        axes[1, ci].set_xscale('log')
        axes[1, ci].set_xlabel('odsetek aktywnych neuronów DG, f')
        ticks = [0.01, 0.03, 0.1, 0.3, 0.5] + ([0.9] if use_hi else [])
        axes[1, ci].set_xticks(ticks)
        axes[1, ci].set_xticklabels([f'{t:.0%}' for t in ticks])
    axes[0, 0].legend(loc='lower center', ncol=1)
    fig.suptitle('E3.1 · Optimum rzadkości dla uczenia istnieje, dekorelacja go nie widzi (H-E3a ✓)',
                 x=0.01, y=1.0, ha='left', fontsize=12, fontweight='bold')
    fig.text(0.01, 0.945, 'Średnia ± SD po 5 sieciach. Dekorelacja rośnie monotonicznie, gdy kod rzednie; '
             'dokładność ma maksimum przy f ≈ 10–25%.', fontsize=9, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, 'fig1_e31_accuracy_vs_f.png')


# ── Fig. 0 — schemat symulowanej sieci E3 (2026-11-01) ──────────────────────
def fig0():
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
    from tasks import load_mnist
    Xtr, ytr, _, _ = load_mnist(normalize=False)
    img = Xtr[np.where(ytr == 3)[0][0]].reshape(28, 28)
    rng = np.random.default_rng(3)

    fig = plt.figure(figsize=(12.5, 6.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 25)
    ax.set_ylim(0, 13)
    ax.axis('off')

    def box(x, y, w, h, col, text=None, fs=9, alpha=0.10):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.15', fc=col, ec=col, alpha=alpha, lw=0))
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.15', fc='none', ec=col, lw=1.4))
        if text:
            ax.text(x + w / 2, y + h + 0.35, text, ha='center', va='bottom', fontsize=fs, fontweight='bold', color=INK)

    def arrow(p, q, col=INK2, ls='-', lw=1.6, rad=0.0, text=None, tx=0, ty=0, fs=8.2):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=14, color=col, lw=lw, ls=ls,
                                     connectionstyle=f'arc3,rad={rad}'))
        if text:
            ax.text((p[0] + q[0]) / 2 + tx, (p[1] + q[1]) / 2 + ty, text, ha='center', va='center', fontsize=fs, color=col)

    # 1) obraz
    box(0.6, 5.0, 3.6, 3.6, GREY, '1. Obraz (MNIST)')
    ax.imshow(img, cmap='Greys', extent=(0.75, 4.05, 5.15, 8.45), zorder=3)
    ax.text(2.4, 4.45, '784 piksele → impulsy Poissona\n(jasność znormalizowana,\n100 ms)', ha='center', va='top', fontsize=8, color=INK2)

    # 2) warstwa DG
    box(6.2, 4.2, 6.0, 5.2, BLUE, '2. Warstwa „DG” — stała, nie uczy się')
    gx, gy = np.meshgrid(np.linspace(6.55, 11.85, 16), np.linspace(4.5, 9.1, 12))
    on = rng.random(gx.size) < 0.10
    ax.scatter(gx.ravel()[~on], gy.ravel()[~on], s=16, color='#c9c8c3', zorder=3)
    ax.scatter(gx.ravel()[on], gy.ravel()[on], s=22, color=BLUE, zorder=4)
    ax.text(9.2, 3.75, '2000 neuronów impulsowych (Izhikevich albo LIF)\nkażdy widzi 30 losowych pikseli (połączenia stałe)\n'
            'niebieskie = odpaliły na ten obraz → odsetek f', ha='center', va='top', fontsize=8, color=INK2)
    for _ in range(6):
        arrow((4.3, rng.uniform(5.6, 8.0)), (6.4, rng.uniform(4.8, 8.8)), col='#b5b4af', lw=0.8)

    # hamowanie toniczne K
    box(7.4, 10.6, 3.6, 1.2, MAGENTA, None, alpha=0.12)
    ax.text(9.2, 11.2, 'hamowanie toniczne K\n(jeden prąd dla wszystkich neuronów)', ha='center', va='center', fontsize=8.2, color=INK)
    arrow((9.2, 10.55), (9.2, 9.75), col=MAGENTA, lw=2.2, text='większe K → rzadszy kod (mniejsze f)', tx=2.9, ty=0.0, fs=7.8)

    # 3) czytnik
    box(14.4, 4.2, 3.0, 5.2, ORANGE, '3. Czytnik — uczony')
    ys = np.linspace(4.55, 9.05, 10)
    for k, y in enumerate(ys):
        hit = k == 3
        ax.scatter([15.2], [y], s=110 if hit else 70, color=ORANGE if hit else '#f3c2ad', zorder=4, ec=INK if hit else 'none', lw=0.8)
        ax.text(15.65, y, str(k), va='center', fontsize=8.5, color=INK)
    for _ in range(9):
        arrow((12.3, rng.uniform(4.6, 9.0)), (14.9, ys[rng.integers(10)]), col='#e9b49d', lw=0.7)
    ax.text(15.9, 3.75, '10 wyjść (cyfry 0–9);\nwagi DG → wyjście uczone\nregułą trójczynnikową', ha='center', va='top', fontsize=8, color=INK2)

    # nagroda (czynnik B)
    box(19.0, 6.5, 4.6, 1.6, AQUA, None, alpha=0.12)
    ax.text(21.3, 7.3, 'nagroda R = +1 / −1\n(odpowiedź zgodna z etykietą?)', ha='center', va='center', fontsize=8.2, color=INK)
    arrow((17.55, 6.9), (18.95, 7.1), col=AQUA, lw=1.8)
    ax.text(18.25, 7.55, 'odpowiedź „3”', ha='center', va='bottom', fontsize=7.8, color=INK)
    arrow((21.3, 6.45), (16.3, 4.0), col=AQUA, lw=1.8, rad=-0.25)
    ax.text(22.2, 4.7, 'czynnik B: nagroda decyduje,\nCZY zmienić wagi\n(R-STDP, delta, rgate)', ha='center', va='center',
            fontsize=7.8, color=AQUA)

    # regulator nowości (czynnik A)
    box(15.6, 10.4, 7.6, 1.6, MAGENTA, None, alpha=0.12)
    ax.text(19.4, 11.2, 'regulator: nowość N = niepewność czytnika\n(dwa najsilniejsze wyjścia prawie równe)', ha='center', va='center',
            fontsize=8.2, color=INK)
    arrow((17.55, 8.8), (19.0, 10.35), col=MAGENTA, lw=1.8)
    arrow((15.55, 11.2), (11.1, 11.2), col=MAGENTA, lw=2.2,
          text='czynnik A:\nN → docelowe f → K\n(„nowość → rzadziej”\nalbo „→ gęściej”)', tx=0, ty=0.85, fs=7.6)

    # oś zadań
    ax.text(0.6, 1.75, 'Zadanie Split-MNIST (class-incremental):', fontsize=8.6, fontweight='bold', color=INK)
    for i, t in enumerate(('0/1', '2/3', '4/5', '6/7', '8/9')):
        x = 7.6 + i * 2.6
        ax.add_patch(FancyBboxPatch((x, 1.35), 1.6, 0.8, boxstyle='round,pad=0.08', fc=SURF, ec=INK2, lw=1))
        ax.text(x + 0.8, 1.75, f'zadanie {i + 1}\ncyfry {t}', ha='center', va='center', fontsize=7.6)
        if i < 4:
            arrow((x + 1.7, 1.75), (x + 2.5, 1.75), col=INK2, lw=1.2)
    ax.text(0.6, 0.75, 'jeden czytnik 10-klasowy, zadania po kolei, bez informacji o granicach; po każdym zadaniu test na wszystkich '
            'dotychczasowych → ACC, BWT (zapominanie). Wariant E3.7: między DG a czytnikiem warstwa ukryta (500 jednostek).',
            fontsize=7.8, color=INK2)
    save(fig, 'fig0_e3_schema.png')


# ── Fig. 2 — E3.2 ────────────────────────────────────────────────────────────
def fig2():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ci, n in enumerate(('izh', 'lif')):
        R = load(f'e32/{n}_s*_o0.json')
        ax = axes[ci]
        for rule, ls, rl in (('rstdp', '-', 'R-STDP'), ('delta', '--', 'delta')):
            for f, col in ((0.05, BLUE), (0.20, ORANGE)):
                Ws = [0, 1, 2, 3, 5]
                M = [[x[f'acc_{rule}'] for r in R for x in r['records'] if x['W_FS_GC'] == W and abs(x['f_target'] - f) < 1e-9] for W in Ws]
                mu, sd = np.array([np.mean(m) for m in M]), np.array([np.std(m) for m in M])
                ax.errorbar(Ws, mu, sd, color=col, ls=ls, marker='o', ms=4, capsize=2, label=f'f = {f:.0%}, {rl}')
        ax.set_title(NEUR[n])
        ax.set_xlabel('siła hamowania fazowego W_FS_GC (K dobrane tak, by f było stałe)')
        ax.set_xticks([0, 1, 2, 3, 5])
    axes[0].set_ylabel('dokładność (test)')
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=BLUE, lw=2, label='f = 5%'), Line2D([], [], color=ORANGE, lw=2, label='f = 20%'),
         Line2D([], [], color=INK2, lw=2, ls='-', label='czytnik R-STDP'), Line2D([], [], color=INK2, lw=2, ls='--', label='czytnik delta')]
    axes[0].legend(handles=h, loc='lower left', ncol=2)
    fig.suptitle('E3.2 · Hamowanie fazowe przy stałym f obniża dokładność (H-E3b ✗)',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, 'fig2_e32_phasic.png')


# ── Fig. 3 — E3.3, kontrasty parami ─────────────────────────────────────────
def _e33_runs():
    out = {}
    for r in load('e33/*.json'):
        key = (r['neuron'], r['rule'])
        phase = 'główny (sieci 0–4)' if r['seed'] < 5 else 'potwierdzający (sieci 5–9)'
        out.setdefault(key, {}).setdefault(phase, []).append({x['condition']: x for x in r['results']})
    return out


def fig3():
    runs = _e33_runs()
    contrasts = [('mod_novelty', 'fixed_matched', 'H-E3c: nowość → RZADZIEJ\nvs stałe f o tej samej średniej'),
                 ('mod_novelty', '3f_lr', 'H-E3d: ten sam sygnał nowości użyty do zmiany\nRZADKOŚCI (f) vs do zmiany TEMPA UCZENIA (η)'),
                 ('mod_novelty_inv', 'fixed_matched_inv', 'H-E3e: nowość → GĘŚCIEJ\nvs stałe f o tej samej średniej')]
    combos = [('izh', 'rstdp'), ('lif', 'rstdp'), ('izh', 'delta'), ('lif', 'delta')]
    phases = ['główny (sieci 0–4)', 'potwierdzający (sieci 5–9)']
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.6), sharey=True)
    for ai, (a, b, title) in enumerate(contrasts):
        ax = axes[ai]
        ax.axvline(0, color=INK2, lw=1)
        for yi, (n, rule) in enumerate(combos):
            for pi, ph in enumerate(phases):
                rr = runs.get((n, rule), {}).get(ph, [])
                d = np.array([v[a]['BWT'] - v[b]['BWT'] for v in rr if a in v and b in v])
                if not len(d):
                    continue
                y = yi + (pi - 0.5) * 0.32
                col = BLUE if pi == 0 else ORANGE
                ax.scatter(d, np.full(len(d), y) + np.random.default_rng(yi * 10 + pi).uniform(-0.07, 0.07, len(d)),
                           s=12, color=col, alpha=0.55, lw=0)
                ax.plot([d.mean()], [y], marker='D', ms=7, color=col, mec=SURF, mew=1.2,
                        label=ph if (ai == 0 and yi == 0) else None)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel('różnica zapominania ΔBWT\n(> 0 = pierwszy warunek zapomina MNIEJ)')
        ax.grid(axis='y', visible=False)
    axes[0].set_yticks(range(len(combos)))
    axes[0].set_yticklabels([f'{NEUR[n]} × {"R-STDP" if r == "rstdp" else "delta"}' for n, r in combos])
    axes[0].invert_yaxis()
    axes[0].legend(loc='lower left', title='przebieg', title_fontsize=8.5)
    fig.suptitle('E3.3 · Sterowanie rzadkością nowością: kierunek „rzadziej” szkodzi, „gęściej” pomaga, ale nie wszędzie',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.text(0.01, 0.90, 'Punkty: pojedyncze przebiegi (sieć × kolejność zadań), romby: średnie. '
             'H-E3e: kryterium (oba R-STDP w przebiegu potwierdzającym) niespełnione — Izhikevich × R-STDP p = 0.28.',
             fontsize=8.8, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    save(fig, 'fig3_e33_contrasts.png')


# ── Fig. 4 — E3.3, wszystkie warunki (R-STDP) ───────────────────────────────
def fig4():
    runs = _e33_runs()
    conds = [('kwta_fly', 'FlyModel (k-WTA 5%, własna reguła)'), ('mod_novelty_inv', 'nowość → gęściej'),
             ('fixed_sparse', 'stałe f rzadkie'), ('fixed_matched_inv', 'stałe f = średnia „gęściej”'),
             ('fixed_matched', 'stałe f = średnia „rzadziej”'), ('oracle_boundary', 'rzadziej na granicy (wyrocznia)'),
             ('fixed_dense', 'stałe f gęste'), ('3f_lr', 'nowość → tempo uczenia'),
             ('mod_novelty', 'nowość → rzadziej'), ('3f_both', 'nowość → rzadziej + tempo')]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), sharey=True)
    for mi, metric in enumerate(('BWT', 'ACC')):
        ax = axes[mi]
        for ni, (n, col) in enumerate((('izh', BLUE), ('lif', ORANGE))):
            allr = [v for ph in runs.get((n, 'rstdp'), {}).values() for v in ph]
            for ci, (c, _) in enumerate(conds):
                vals = [v[c][metric] for v in allr if c in v]
                if vals:
                    y = ci + (ni - 0.5) * 0.3
                    ax.errorbar(np.mean(vals), y, xerr=np.std(vals), fmt='o', ms=6, color=col, capsize=2,
                                label=NEUR[n] if ci == 0 else None)
        ax.set_xlabel('zapominanie BWT (bliżej 0 = lepiej)' if metric == 'BWT' else 'końcowa dokładność ACC (10 klas)')
        ax.grid(axis='y', visible=False)
    axes[0].set_yticks(range(len(conds)))
    axes[0].set_yticklabels([l for _, l in conds])
    axes[0].invert_yaxis()
    fig.legend(*axes[0].get_legend_handles_labels(), loc='upper right', ncol=2, bbox_to_anchor=(0.99, 0.95))
    fig.suptitle('E3.3 · Split-MNIST, czytnik R-STDP: wszystkie warunki (średnia ± SD, 20 przebiegów)',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, 'fig4_e33_conditions.png')


# ── Fig. 5 — E3.4 ────────────────────────────────────────────────────────────
def fig5():
    R = load('e34/*.json')
    rules = [('fly', 'reguła FlyModel\n(tylko klasa docelowa)'), ('rstdp', 'R-STDP\n(R − R̄)'), ('delta', 'delta')]
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 6.2), sharex=True)
    for ni, n in enumerate(('izh', 'lif')):
        rs = [r for r in R if r['neuron'] == n]
        for mi, metric in enumerate(('ACC', 'BWT')):
            ax = axes[mi, ni]
            for ci, (code, col, lab) in enumerate((('kwta', BLUE, 'k-WTA (FlyModel)'), ('dg5', ORANGE, 'DG, impulsy (globalny próg)'),
                                                   ('dg5n', AQUA, 'DG, znormalizowany per obraz'))):
                mu, sd = [], []
                for rule, _ in rules:
                    v = [x[metric] for r in rs for x in r['results'] if x['code'] == code and x['rule'] == rule]
                    mu.append(np.mean(v))
                    sd.append(np.std(v))
                if not np.isfinite(mu).all():
                    continue
                xs = np.arange(3) + (ci - 1) * 0.27
                ax.bar(xs, mu, 0.25, yerr=sd, color=col, capsize=2, label=lab, edgecolor=SURF, linewidth=1)
            ax.axhline(0, color=INK2, lw=0.8)
            ax.set_ylabel(('końcowa dokładność ACC' if metric == 'ACC' else 'zapominanie BWT') if ni == 0 else '')
            if mi == 0:
                ax.set_title(NEUR[n])
            ax.set_xticks(range(3))
            ax.set_xticklabels([l for _, l in rules])
            ax.grid(axis='x', visible=False)
    axes[0, 0].legend(loc='upper right')
    fig.suptitle('E3.4 · O zapominaniu decyduje reguła czytnika, nie kod (f = 5%, 20 przebiegów na neuron)',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.text(0.01, 0.925, 'Reguła FlyModelu na kodzie DG prawie się nie uczy (ACC ≈ 0.2): liczba aktywnych neuronów '
             'na obraz waha się 18–242, a reguła wymaga stałej (k-WTA: zawsze 100).', fontsize=8.8, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    save(fig, 'fig5_e34_code_vs_rule.png')


# ── Fig. 6 — przebieg regulatora ────────────────────────────────────────────
def fig6():
    import sys
    sys.path.insert(0, HERE)
    from tasks import load_mnist, task_stream
    _, ytr, _, _ = load_mnist(normalize=False)
    r = json.load(open(os.path.join(RES, 'e33', 'izh_rstdp_s0_o0.json')))
    st = task_stream(ytr, 1000 * r['seed'] + r['order_seed'])
    bounds = np.cumsum([0] + [len(s) for _, s in st])
    mod = [x for x in r['results'] if x['condition'] == 'mod_novelty'][0]['trace']
    inv = [x for x in r['results'] if x['condition'] == 'mod_novelty_inv'][0]['trace']
    x = np.arange(len(mod['n'])) * 50
    fig, axes = plt.subplots(2, 1, figsize=(10.5, 4.6), sharex=True, gridspec_kw={'height_ratios': [1, 1.3]})
    axes[0].plot(x, mod['n'], color=INK2, lw=1)
    axes[0].set_ylabel('nowość n\n(wygładzona)')
    axes[1].plot(x, mod['level_f'], color=BLUE, lw=1.4, label='nowość → rzadziej (mod_novelty)')
    axes[1].plot(x, inv['level_f'], color=ORANGE, lw=1.4, label='nowość → gęściej (mod_novelty_inv)')
    axes[1].set_yscale('log')
    axes[1].set_yticks([0.03, 0.05, 0.1])
    axes[1].set_yticklabels(['3%', '5%', '10%'])
    axes[1].yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    axes[1].set_ylabel('f wybrane\nprzez regulator')
    axes[1].set_xlabel('obraz treningowy')
    axes[1].legend(loc='upper center', ncol=2, bbox_to_anchor=(0.5, -0.32))
    for ax in axes:
        for b in bounds[1:-1]:
            ax.axvline(b, color=GREY, lw=0.8, ls=':')
    for k, (t, _) in enumerate(st):
        axes[0].text((bounds[k] + bounds[k + 1]) / 2, 1.04, f'{2 * k}/{2 * k + 1}', ha='center', fontsize=8.5,
                     color=INK2, transform=axes[0].get_xaxis_transform())
    fig.suptitle('Regulator K reaguje na każdą granicę zadania (Izhikevich × R-STDP, sieć 0, przebieg główny)',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, 'fig6_regulator_trace.png')


# ── Fig. 7 — E3.5, dawka–odpowiedź ──────────────────────────────────────────
def fig7():
    R = load('e35/*.json')
    if not R:
        return
    archs = [(500, 30), (1000, 30), (2000, 30), (5000, 30), (2000, 10), (2000, 100)]
    cols = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA, '#6250d6']
    gains = [-1.0, -0.5, 0.0, 0.5, 1.0]
    rules = [('rstdp', 'czytnik R-STDP (R − R̄)'), ('delta', 'czytnik delta'), ('rgate', 'czytnik bez osłabiania (rgate)')]
    fig, axes = plt.subplots(3, 2, figsize=(10.5, 9.5), sharex=True)
    for ri, (rule, rl) in enumerate(rules):
        for ni, n in enumerate(('izh', 'lif')):
            ax = axes[ri, ni]
            ax.axhline(0, color=INK2, lw=1)
            ax.axvline(0, color=GREY, lw=0.8, ls=':')
            for (N, k), col in zip(archs, cols):
                rs = [r for r in R if r['neuron'] == n and r['rule'] == rule and r['n_dg'] == N and r['fan_in'] == k]
                if not rs:
                    continue
                mu, sd = [], []
                for g in gains:
                    if g == 0:
                        mu.append(0.0)
                        sd.append(0.0)
                        continue
                    d = [[x for x in r['results'] if x['g'] == g and x['kind'] == 'mod'][0]['BWT']
                         - [x for x in r['results'] if x['g'] == g and x['kind'] == 'matched'][0]['BWT'] for r in rs]
                    mu.append(np.mean(d))
                    sd.append(np.std(d) / np.sqrt(len(d)))
                ax.errorbar(gains, mu, sd, color=col, marker='o', ms=4, capsize=2, lw=1.6,
                            label=f'N = {N}, fan-in {k}')
            if ri == 0:
                ax.set_title(NEUR[n])
            if ni == 0:
                ax.set_ylabel(f'{rl}\nΔ zapominania vs stałe f')
            if ri == 2:
                ax.set_xlabel('siła modulacji g  (− : nowość → gęściej,  + : nowość → rzadziej)')
            ax.set_xticks(gains)
    axes[0, 0].legend(loc='lower left', fontsize=7.5, ncol=2)
    fig.suptitle('E3.5 · Czy „nowość → rzadziej” zawsze zapomina więcej? Krzywa dawka–odpowiedź w 6 architekturach',
                 x=0.01, y=1.0, ha='left', fontsize=12, fontweight='bold')
    fig.text(0.01, 0.965, 'Δ > 0: modulacja zapomina mniej niż stały kod o tej samej średniej rzadkości. '
             'Średnia ± błąd standardowy po przebiegach (sieć × kolejność).', fontsize=8.8, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.955))
    save(fig, 'fig7_e35_dose_response.png')


# ── Fig. 8 — E3.6, zadanie separacji wzorców (dg_core) ──────────────────────
def fig8(sub='e36', name='fig8_e36_dgcore_task.png',
         title='E3.6 · Zadanie separacji wzorców (dg_core, 200 GC): sterowanie K_GC nowością'):
    R = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(RES, sub, 'learn_*.json')))]
    if not R:
        return
    gains = [-1.0, -0.5, 0.0, 0.5, 1.0]
    rules = [('rstdp', 'R-STDP'), ('delta', 'delta'), ('rgate', 'rgate (bez osłabiania)')]
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.9), sharey=True)
    for ri, (rule, rl) in enumerate(rules):
        ax = axes[ri]
        ax.axhline(0, color=INK2, lw=1)
        for rin, col in ((0.5, BLUE), (0.75, ORANGE), (0.9, AQUA)):
            rs = [r for r in R if r['rule'] == rule and abs(r['r_in'] - rin) < 1e-9]
            if not rs:
                continue
            mu, se = [], []
            for g in gains:
                if g == 0:
                    mu.append(0.0)
                    se.append(0.0)
                    continue
                d = [[x for x in r['results'] if x['g'] == g and x['kind'] == 'mod'][0]['BWT']
                     - [x for x in r['results'] if x['g'] == g and x['kind'] == 'matched'][0]['BWT'] for r in rs]
                mu.append(np.mean(d))
                se.append(np.std(d) / np.sqrt(len(d)))
            ax.errorbar(gains, mu, se, color=col, marker='o', ms=4, capsize=2, lw=1.6, label=f'R_in = {rin}')
        ax.set_title(f'czytnik {rl}')
        ax.set_xticks(gains)
        ax.set_xlabel('siła modulacji g (+ : nowość → rzadziej)')
    axes[0].set_ylabel('Δ zapominania vs stałe f\n(> 0 = modulacja zapomina mniej)')
    axes[0].legend(loc='lower left')
    fig.suptitle(title, x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, name)


def fig9():
    fig8('e36x', 'fig9_e36x_dgcore_exvivo.png',
         'E3.6x · To samo zadanie na modelu skalibrowanym do skrawka (salwy, dane Madara)')


# ── Fig. 10 — E3.8, mechanizm ───────────────────────────────────────────────
def fig10():
    R = load('e38/*.json')
    if not R:
        return
    lams = ['0.0', '0.25', '0.5', '0.75', '1.0']
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.9))
    ax = axes[0]
    ax.axhline(0, color=INK2, lw=1)
    for n, col in (('izh', BLUE), ('lif', ORANGE)):
        rs = [r for r in R if r['neuron'] == n]
        mu, se = [], []
        for l in lams:
            d = [r['B'][l]['mod']['BWT'] - r['B'][l]['matched_mod']['BWT'] for r in rs]
            mu.append(np.mean(d))
            se.append(np.std(d) / np.sqrt(len(d)))
        ax.errorbar([float(x) for x in lams], mu, se, color=col, marker='o', ms=4, capsize=2, label=NEUR[n])
    ax.set_xlabel('udział osłabiania w regule λ (0 = rgate, 1 = pełne)')
    ax.set_ylabel('Δ zapominania „nowość → rzadziej”\nvs stałe f (> 0 = pomaga)')
    ax.set_title('Znak efektu a osłabianie wag', fontsize=10)
    ax.legend()
    ax = axes[1]
    ax.axhline(0, color=INK2, lw=1)
    rules = [('rstdp', 'R-STDP'), ('rstdp_raw', 'R-STDP\nbez norm.'), ('delta', 'delta'), ('delta_raw', 'delta\nbez norm.')]
    for ni, (n, col) in enumerate((('izh', BLUE), ('lif', ORANGE))):
        rs = [r for r in R if r['neuron'] == n]
        for ri, (rule, _) in enumerate(rules):
            d = [r['A'][rule]['inv']['BWT'] - r['A'][rule]['matched_inv']['BWT'] for r in rs]
            ax.bar(ri + (ni - 0.5) * 0.38, np.mean(d), 0.36, yerr=np.std(d) / np.sqrt(len(d)), color=col, capsize=2,
                   edgecolor=SURF, label=NEUR[n] if ri == 0 else None)
    ax.set_xticks(range(len(rules)))
    ax.set_xticklabels([l for _, l in rules], fontsize=8)
    ax.set_ylabel('Δ zapominania „nowość → gęściej”\nvs stałe f')
    ax.set_title('Rola normalizacji (rozcieńczania)', fontsize=10)
    ax.grid(axis='x', visible=False)
    ax = axes[2]
    for ni, (n, col) in enumerate((('izh', BLUE), ('lif', ORANGE))):
        rs = [r for r in R if r['neuron'] == n]
        for ri, rule in enumerate(('rstdp', 'delta')):
            for ci, c in enumerate(('inv', 'matched_inv_evalrest')):
                v = [r['A'][rule][c]['damage_frac_novel'] for r in rs]
                x = ri * 2.4 + ci + (ni - 0.5) * 0.38
                ax.bar(x, np.mean(v), 0.36, yerr=np.std(v) / np.sqrt(len(v)), color=col, alpha=1.0 if ci == 0 else 0.45,
                       capsize=2, edgecolor=SURF)
    ax.set_xticks([0, 1, 2.4, 3.4])
    ax.set_xticklabels(['R-STDP\nnowość→gęściej', 'R-STDP\nstałe f', 'delta\nnowość→gęściej', 'delta\nstałe f'], fontsize=8)
    ax.set_ylabel('część zmian wag trafiająca w stare klasy\n(okna nowości)')
    ax.set_title('„Szkoda” na starcie nowego zadania', fontsize=10)
    ax.grid(axis='x', visible=False)
    fig.suptitle('E3.8 · Mechanizm: dlaczego kierunek modulacji zależy od reguły uczenia',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, 'fig10_e38_mechanism.png')


# ── Fig. 11 — E3.7, warstwa ukryta ──────────────────────────────────────────
def fig11():
    R = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(RES, 'e37', 'run_*.json')))]
    if not R:
        return
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ai, g in enumerate((1.0, -1.0)):
        ax = axes[ai]
        ax.axvline(0, color=INK2, lw=1)
        rows = [('agrel', 'izh'), ('agrel', 'lif'), ('agrel_pos', 'izh'), ('agrel_pos', 'lif')]
        for yi, (v, n) in enumerate(rows):
            rs = [r for r in R if r['variant'] == v and r['neuron'] == n]
            if not rs:
                continue
            d = np.array([[x for x in r['results'] if x['g'] == g and x['kind'] == 'mod'][0]['BWT']
                          - [x for x in r['results'] if x['g'] == g and x['kind'] == 'matched'][0]['BWT'] for r in rs])
            col = ORANGE if v == 'agrel' else BLUE
            ax.scatter(d, np.full(len(d), yi) + np.random.default_rng(yi).uniform(-0.12, 0.12, len(d)), s=12, color=col, alpha=0.5, lw=0)
            ax.plot([d.mean()], [yi], marker='D', ms=7, color=col, mec=SURF)
        ax.set_yticks(range(4))
        ax.set_yticklabels(['z osłabianiem · Izhikevich', 'z osłabianiem · LIF', 'bez osłabiania · Izhikevich', 'bez osłabiania · LIF'])
        ax.set_title('nowość → rzadziej (g = +1)' if g > 0 else 'nowość → gęściej (g = −1)', fontsize=10)
        ax.set_xlabel('Δ zapominania vs stałe f (> 0 = pomaga)')
        ax.grid(axis='y', visible=False)
    axes[0].invert_yaxis()
    fig.suptitle('E3.7 · Sieć z warstwą ukrytą uczoną trójczynnikowo (AGREL)',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, 'fig11_e37_hidden_layer.png')


def fig12():
    R = load('e39/*.json')
    if not R:
        return
    conds = [('matched_mod', 'stałe f'), ('mod', 'nowość →\nrzadziej'), ('inv', 'nowość →\ngęściej'),
             ('matched_inv_evalrest', 'stałe f\n(ocena jak\n„gęściej”)')]
    mets = [('acc_class', '10 klas (zwykła)', ORANGE), ('acc_within', 'tylko 2 klasy właściwego zadania', BLUE),
            ('acc_debiased', 'po wyrównaniu wyjść', AQUA)]
    rules = [('rstdp', 'R-STDP'), ('delta', 'delta'), ('rgate', 'rgate (bez osłabiania)')]
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.4), sharey=True)
    for i, n in enumerate(('izh', 'lif')):
        for j, (rule, rl) in enumerate(rules):
            ax = axes[i, j]
            rs = [r['rules'][rule] for r in R if r['neuron'] == n]
            for k, (m, ml, col) in enumerate(mets):
                v = np.array([[x[c][m] for x in rs] for c, _ in conds])
                ax.bar(np.arange(len(conds)) + (k - 1) * 0.26, v.mean(1), 0.24, color=col, label=ml)
                ax.errorbar(np.arange(len(conds)) + (k - 1) * 0.26, v.mean(1), v.std(1), fmt='none', ecolor=INK2, lw=0.8)
            ax.set_xticks(range(len(conds)))
            ax.set_xticklabels([c[1] for c in conds], fontsize=7.5)
            ax.set_ylim(0, 1.02)
            ax.grid(axis='x', visible=False)
            ax.set_title(f'{rl} · {NEUR[n]}', fontsize=10)
    fig.supylabel('dokładność na starych zadaniach (cyfry 0–7)', fontsize=9.5, color=INK2)
    axes[0, 0].legend(loc='upper left', fontsize=7.5)
    fig.suptitle('E3.9 · Wiedza o starych klasach zostaje w wagach — przegrywa z nowymi klasami',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    save(fig, 'fig12_e39_error_breakdown.png')


def fig13():
    R = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(RES, 'e37', 'run_*.json')))]
    rows = [(v, n) for v in ('pos_pool', 'pos_bound', 'agrel_bound') for n in ('izh', 'lif')]
    lab = {'pos_pool': 'pule na klasę, tylko nagroda', 'pos_bound': 'wspólne, ograniczone, tylko nagroda',
           'agrel_bound': 'wspólne, ograniczone, z osłabianiem'}
    if not any(r['variant'] == 'pos_pool' for r in R):
        return
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    get = lambda r, g, k: [x for x in r['results'] if x['g'] == g and x['kind'] == k][0]
    for ai, g in enumerate((1.0, -1.0)):
        ax = axes[ai]
        ax.axvline(0, color=INK2, lw=1)
        for yi, (v, n) in enumerate(rows):
            rs = [r for r in R if r['variant'] == v and r['neuron'] == n]
            d = np.array([get(r, g, 'mod')['BWT'] - get(r, g, 'matched')['BWT'] for r in rs])
            acc = np.mean([get(r, 0.0, 'fixed')['ACC'] for r in rs])
            col = {'pos_pool': BLUE, 'pos_bound': AQUA, 'agrel_bound': ORANGE}[v]
            alpha = 1.0 if acc > 0.25 else 0.35
            ax.scatter(d, np.full(len(d), yi) + np.random.default_rng(yi).uniform(-0.12, 0.12, len(d)), s=12,
                       color=col, alpha=0.5 * alpha, lw=0)
            ax.plot([d.mean()], [yi], marker='D', ms=7, color=col, mec=SURF, alpha=alpha)
            if ai == 1:
                ax.text(1.02, yi, f'ACC {acc:.2f}', transform=ax.get_yaxis_transform(), va='center', fontsize=8, color=INK2)
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([f'{lab[v]} · {NEUR[n]}' for v, n in rows])
        ax.set_title('nowość → rzadziej (g = +1)' if g > 0 else 'nowość → gęściej (g = −1)', fontsize=10)
        ax.set_xlabel('Δ zapominania vs stałe f (> 0 = pomaga)')
        ax.grid(axis='y', visible=False)
    axes[0].invert_yaxis()
    fig.suptitle('E3.7b · Warstwa ukryta bez osłabiania heterosynaptycznego (blade = sieć nie uczy się, ACC ≤ 0.25)',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, 'fig13_e37b_hidden_no_hetero.png')


def fig14():
    R = load('e310/*.json')
    if not R:
        return
    conds = [('plain', 'matched_inv', 'stałe f', GREY, None), ('plain', 'inv', 'nowość →\ngęściej', BLUE, None),
             ('wa', 'matched_inv', 'stałe f\n+ WA', GREY, '//'), ('wa', 'inv', 'gęściej\n+ WA', BLUE, '//'),
             ('wa', 'matched_inv_evalrest', 'stałe f + WA\n(ocena jak\n„gęściej”)', AQUA, '//')]
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.6), sharey='row')
    for i, rule in enumerate(('rstdp', 'delta')):
        for j, n in enumerate(('izh', 'lif')):
            ax = axes[i, j]
            rs = [r['rules'][rule] for r in R if r['neuron'] == n]
            for k, (w, c, lab, col, hatch) in enumerate(conds):
                v = np.array([x[w][c]['BWT'] for x in rs])
                ax.bar(k, v.mean(), 0.7, color=col, alpha=0.85 if hatch is None else 0.45, hatch=hatch, edgecolor=col)
                ax.errorbar(k, v.mean(), v.std(), color=INK2, capsize=3, lw=1)
            ax.axhline(0, color=INK2, lw=0.8)
            ax.set_xticks(range(len(conds)))
            ax.set_xticklabels([c[2] for c in conds], fontsize=7.6)
            ax.set_title(f'{"R-STDP" if rule == "rstdp" else "delta"} · {NEUR[n]}', fontsize=10)
            ax.grid(axis='x', visible=False)
            if j == 0:
                ax.set_ylabel('zapominanie BWT\n(bliżej 0 = lepiej)')
    fig.suptitle('E3.10 · Czy „nowość → gęściej” daje coś ponad standardową korektę przechylenia wyjść (WA)?',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.text(0.01, 0.915, 'Słupki: średnia ± SD z 10 przebiegów. Kreskowane = z korektą WA. Górny wiersz: przy R-STDP WA '
             'zwiększa zapominanie. Dolny: przy delcie po WA „gęściej” nie bije stałego kodu ocenianego tak samo.',
             fontsize=8.6, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    save(fig, 'fig14_e310_wa.png')


# ── Fig. 15–17 — podsumowanie programu E3.12–E3.22 (2026-11-08) ─────────────
def _sa(A):
    A = np.array(A, float)
    return A[4, :4].mean(), A[4].mean(), np.mean([A[j, j] for j in range(5)])


def fig15():
    """Trzy pułapki pomiaru, każda z naszym przykładem zmiany wniosku."""
    import analyze as A
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.4))
    # (a) BWT a stare zadania na końcu
    ax = axes[0]
    rows = []
    for ds, lab in (('mnist', 'MNIST'), ('fashion', 'Fashion'), ('cifar10f', 'CIFAR-10')):
        R = load(f'e315d_{ds}/masked_D1_H2000_*.json')
        if not R:
            continue
        d = np.array([[a - b for a, b in zip((x['results']['mod']['BWT'],) + _sa(x['results']['mod']['acc'])[:2],
                                             (x['results']['matched_mod']['BWT'],) + _sa(x['results']['matched_mod']['acc'])[:2])] for x in R])
        rows.append((lab, d.mean(0)))
    xs = np.arange(len(rows))
    for k, (name, col) in enumerate((('BWT', GREY), ('stare zadania na końcu', BLUE), ('ACC', ORANGE))):
        ax.bar(xs + (k - 1) * 0.26, [r[1][k] for r in rows], 0.24, color=col, label=name)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(xs, [r[0] for r in rows])
    ax.set_ylabel('różnica: „rzadziej” − stały kod')
    ax.set_title('(a) BWT nagradza słabsze uczenie\n(CE maskowana, 1 warstwa)', fontsize=10)
    ax.legend(fontsize=7.5)
    ax.grid(axis='x', visible=False)
    # (b) poziom oceny: E3.6x
    ax = axes[1]
    c = A.analyze_eval_ctl()['e36x']
    labs, v1, v2 = [], [], []
    for key in ('Rin0.5|rgate', 'Rin0.5|rstdp', 'Rin0.5|delta', 'Rin0.75|rgate'):
        if key not in c:
            continue
        g = 'g+1'
        labs.append(key.replace('Rin', 'R_in ').replace('|', '\n'))
        v1.append(c[key][f'{g}_vs_matched']['ACC']['mean'])
        v2.append(c[key][f'{g}_vs_matched_evalrest']['ACC']['mean'])
    xs = np.arange(len(labs))
    ax.bar(xs - 0.18, v1, 0.34, color=GREY, label='kontrola oceniana na swoim poziomie')
    ax.bar(xs + 0.18, v2, 0.34, color=BLUE, label='kontrola na tym samym poziomie')
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(xs, labs, fontsize=8)
    ax.set_ylabel('Δ ACC „rzadziej” − stały kod')
    ax.set_title('(b) Poziom oceny tworzy efekt\n(E3.6x — wynik wycofany)', fontsize=10)
    ax.legend(fontsize=7.5)
    ax.grid(axis='x', visible=False)
    # (c) zasada kierunku po kontroli (E3.5, sieci 0–9)
    ax = axes[2]
    e = A.analyze_e318()['e35_ctl']
    items = [('izh|rgate|g+1', 'rgate\nrzadziej'), ('lif|rgate|g+1', None), ('izh|delta|g-1', 'delta\ngęściej'), ('lif|delta|g-1', None),
             ('izh|delta|g+1', 'delta\nrzadziej'), ('lif|delta|g+1', None), ('izh|rstdp|g+1', 'R-STDP\nrzadziej'), ('lif|rstdp|g+1', None)]
    for i, (k, lab) in enumerate(items):
        if k not in e:
            continue
        w = e[k]['matched_evalrest']['old_final']
        col = BLUE if k.startswith('izh') else ORANGE
        ax.bar(i, w['mean'], 0.8, color=col, alpha=1.0 if e[k]['pass'] else 0.4, label=('Izhikevich' if i == 0 else 'LIF' if i == 1 else None))
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks([0.5, 2.5, 4.5, 6.5], ['rgate\nrzadziej', 'delta\ngęściej', 'delta\nrzadziej', 'R-STDP\nrzadziej'], fontsize=8)
    ax.set_ylabel('Δ stare zadania na końcu')
    ax.set_title('(c) Zasada kierunku po kontroli\n(E3.5, sieci 0–9; blade = kryterium nie przeszło)', fontsize=10)
    ax.legend(fontsize=7.5)
    ax.grid(axis='x', visible=False)
    fig.suptitle('Pułapki pomiaru: każda z nich zmieniła u nas wniosek', x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, 'fig15_pitfalls.png')


def fig16():
    """Mapa warunków: E3.12/E3.13 (czytniki × N) i E3.14 (sieci głębokie), Δ stare zadania na końcu."""
    from matplotlib.colors import TwoSlopeNorm
    R = load('e312/*_s?_o?.json')
    Q = load('e314/*_s?_o?.json')
    if not R:
        return
    rules, Ns = ['rgate', 'fly', 'rstdp', 'delta'], [1000, 2000, 5000, 10000, 20000]
    panels = [('kwta', 'mod', 'matched_mod', 'k-WTA: nowość → rzadziej'), ('kwta', 'inv', 'matched_inv', 'k-WTA: nowość → gęściej'),
              ('recruit', 'rec', 'fixed', 'rekrutacja rzadko używanych')]
    fig, axes = plt.subplots(1, 4, figsize=(18, 4.2), gridspec_kw={'width_ratios': [1, 1, 1, 0.8], 'wspace': 0.45})
    norm = TwoSlopeNorm(vcenter=0, vmin=-0.15, vmax=0.15)
    for ai, (knob, a_, b_, title) in enumerate(panels):
        M = np.full((len(rules), len(Ns)), np.nan)
        for i, ru in enumerate(rules):
            for j, n in enumerate(Ns):
                rs = [r['results'] for r in R if r['knob'] == knob and r['rule'] == ru and r['N'] == n]
                if rs:
                    M[i, j] = np.mean([_sa(x[a_]['acc'])[0] - _sa(x[b_]['acc'])[0] for x in rs])
        ax = axes[ai]
        im = ax.imshow(M, cmap='RdBu', norm=norm, aspect='auto')
        for i in range(len(rules)):
            for j in range(len(Ns)):
                if np.isfinite(M[i, j]):
                    ax.text(j, i, f'{M[i, j]:+.2f}', ha='center', va='center', fontsize=7.5)
        ax.set_xticks(range(len(Ns)), [f'{n // 1000}k' for n in Ns])
        ax.set_yticks(range(len(rules)), rules if ai == 0 else [''] * len(rules))
        ax.set_title(title, fontsize=10)
        ax.set_xlabel('N (rozmiar warstwy)')
        ax.grid(False)
    ax = axes[3]
    labs, M = [], []
    for loss in ('ce', 'masked'):
        for d in (1, 2, 3):
            row = []
            for h in (500, 2000, 5000):
                rs = [r['results'] for r in Q if r['loss'] == loss and r['D'] == d and r['H'] == h]
                row.append(np.mean([_sa(x['mod']['acc'])[0] - _sa(x['matched_mod']['acc'])[0] for x in rs]) if rs else np.nan)
            M.append(row)
            labs.append(f'{"CE" if loss == "ce" else "CE mask."} · D{d}')
    M = np.array(M)
    ax.imshow(M, cmap='RdBu', norm=norm, aspect='auto')
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            if np.isfinite(M[i, j]):
                ax.text(j, i, f'{M[i, j]:+.2f}', ha='center', va='center', fontsize=7.5)
    ax.set_xticks(range(3), ['500', '2000', '5000'])
    ax.set_yticks(range(len(labs)), labs, fontsize=8)
    ax.set_xlabel('jednostek w warstwie')
    ax.set_title('backprop: nowość → rzadziej', fontsize=10)
    ax.grid(False)
    fig.colorbar(im, ax=axes, shrink=0.8, label='Δ stare zadania na końcu\n(> 0 = sterowanie pomaga)')
    fig.suptitle('Mapa warunków (sieci 0–4, MNIST): efekt zależy od reguły uczenia, nie od rozmiaru',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    save(fig, 'fig16_conditions_map.png')


def fig17():
    """Podsieci przełączane nowością a replay (sieci 15–19)."""
    import analyze as A
    e = A.analyze_e321()
    e22 = A.analyze_e322()
    if not e:
        return
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.2), gridspec_kw={'width_ratios': [1.6, 1]})
    ax = axes[0]
    conds = [('fixed', 'stały kod', GREY), ('ewc', 'EWC', MAGENTA), ('ctx_n', 'nowość → podsieć (10%)', BLUE),
             ('ctx_er', 'podsieć + ER 1000', AQUA), ('er200', 'ER 200', YELLOW), ('er1000', 'ER 1000', ORANGE)]
    dss = [('mnist', 'MNIST'), ('fashion', 'Fashion-MNIST'), ('cifar10f', 'CIFAR-10 (cechy)')]
    for k, (c, lab, col) in enumerate(conds):
        ax.bar(np.arange(3) + (k - 2.5) * 0.13, [e[f'{d}|f10']['means'][c]['ACC'] for d, _ in dss], 0.12, color=col, label=lab)
    ax.set_xticks(range(3), [l for _, l in dss])
    ax.set_ylim(0.5, 1.0)
    ax.set_ylabel('ACC')
    ax.set_title('Domain-IL (parzystość cyfr), 1 warstwa', fontsize=10)
    ax.legend(fontsize=7.5, ncol=3, loc='upper center', bbox_to_anchor=(0.5, -0.1))
    ax.grid(axis='x', visible=False)
    ax = axes[1]
    conds = [('fixed', 'stały kod', GREY), ('ewc', 'EWC', MAGENTA), ('hold_gap6000', 'podsieci (dopasowanie)', BLUE), ('er1000', 'ER 1000', ORANGE)]
    for k, (c, lab, col) in enumerate(conds):
        ax.bar(np.arange(3) + (k - 1.5) * 0.2, [e22.get(f'{d}|D2', {}).get('means', {}).get(c, {}).get('ACC', np.nan) for d, _ in dss], 0.18, color=col, label=lab)
    ax.set_xticks(range(3), ['MNIST', 'Fashion', 'CIFAR-10'])
    ax.set_ylim(0, 1.0)
    ax.set_title('Class-IL (CE maskowana), 2 warstwy', fontsize=10)
    ax.legend(fontsize=7.5, ncol=2, loc='upper center', bbox_to_anchor=(0.5, -0.1))
    ax.grid(axis='x', visible=False)
    fig.suptitle('Podsieci przydzielane nowością: lepsze od EWC bez bufora, ale replay wygrywa wszędzie (sieci 15–19)',
                 x=0.01, ha='left', fontsize=12, fontweight='bold')
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, 'fig17_subnetworks_vs_replay.png')


if __name__ == '__main__':
    for fn in (fig0, fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9, fig10, fig11, fig12, fig13, fig14, fig15, fig16, fig17):
        fn()
