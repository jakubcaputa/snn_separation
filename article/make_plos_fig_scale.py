"""Rysunek „skala” do plos_cb_draft.tex (P5, P5b): dec wobec hamowania fazowego przy wyrownanym odsetku aktywnych. Dane: experiments/e1_regime_map/results/p5_p6/. Wyjscie: figures/fig9-scale.png"""
import glob, json, os, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R = [json.load(open(f)) for f in glob.glob(f'{H}/../experiments/e1_regime_map/results/p5_p6/*_bg_*.json')]
plt.rcParams.update({'font.size': 9, 'font.family': 'DejaVu Sans', 'axes.spines.top': False, 'axes.spines.right': False}); fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.7), sharey=True)
for a, af in zip(ax, (.05, .10, .20)):
    for v, c, m, l in (('ref', '#777777', 's', '200 GCs'), ('n2000', '#c0392b', 'o', '2000 GCs'), ('n2000dense', '#1f6fb2', '^', '2000 GCs, even inhibition')):
        W = (0, 1, 2, 3, 5); D = [[r['dec'] for r in R if r['variant'] == v and r['x'] == af and r['W'] == w and r['matched']] for w in W]; y, s = np.array([np.mean(d) for d in D]), np.array([np.std(d, ddof=1) for d in D])
        a.plot(W, y, color=c, marker=m, ms=4, lw=1.4, label=l); a.fill_between(W, y - s, y + s, color=c, alpha=.15, lw=0)
    a.set_title(f'{af:.0%} active GCs', fontsize=9, loc='left'); a.set_xlabel('phasic inhibition (FS→GC weight)'); a.set_ylim(0, .68)
ax[0].set_ylabel('separation (dec)'); fig.legend(*ax[0].get_legend_handles_labels(), frameon=False, ncol=3, loc='lower center', bbox_to_anchor=(.53, .97)); fig.tight_layout(pad=.5); fig.savefig(f'{H}/figures/fig9-scale.png', dpi=300, bbox_inches='tight', pad_inches=.03)
