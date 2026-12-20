"""Rysunek 2 do ecai_draft.tex: dokladnosc i blad stanu wobec liczby krokow odtwarzania. Dane: results/e67c/*.json (run_e67_curves.py). Wyjscie: figures/ecai-fig2-acceleration.{pdf,png}"""
import glob, json, os, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'experiments', 'e3_sparsity_third_factor', 'results', 'e67c')
plt.rcParams.update({'font.size': 7, 'font.family': 'DejaVu Sans', 'axes.spines.top': False, 'axes.spines.right': False}); G, B, O, K = '#c0392b', '#1f6fb2', '#d98e04', '#777777'
fig, ax = plt.subplots(2, 2, figsize=(3.4, 2.9), sharex=True)
for j, (nm, t) in enumerate((('cifar100f', 'CIFAR-100'), ('shd_counts', 'SHD (events)'))):
    D = [json.load(open(f)) for f in sorted(glob.glob(f'{R}/{nm}_s*.json'))]; T, TB = D[0]['TS'], D[0]['TB']; m = lambda k, f='acc': np.array([d[k][f] for d in D]); a, b = ax[:, j]; ex = np.mean([d['exact'] for d in D])
    for k, c, l, x, mk in (('graded', G, 'accelerated, graded spikes', T, 'o'), ('plain', B, 'plain inhibition', T, 's'), ('binary', O, 'binary spikes', TB, '^'), ('cg', K, 'conjugate gradients', T, None)):
        v = m(k); a.plot(x, v.mean(0), color=c, lw=1, marker=mk, ms=2.5, label=l, ls='-' if mk else ':'); a.fill_between(x, v.min(0), v.max(0), color=c, alpha=.15, lw=0)
    a.axhline(ex, color='k', lw=.6, ls='--'); a.set_title(t, fontsize=7, loc='left'); a.set_xscale('log'); a.set_ylim(ex - .3, ex + .02)
    ks = np.arange(1, 301); mu = np.mean([d['mu1_hat'] for d in D]); rho = (mu ** .5 - 1) / (mu ** .5 + 1); q = (1 - rho ** 2) / (1 + rho ** 2)
    b.plot(ks, m('mom', 'err').mean(0), color=G, lw=1); b.plot(ks, rho ** ks * (1 + ks * q), color=G, lw=1, ls=':'); b.plot(ks, m('plain', 'err').mean(0), color=B, lw=1); b.plot(ks, ((mu - 1) / (mu + 1)) ** ks, color=B, lw=1, ls=':'); b.set_yscale('log'); b.set_ylim(1e-3, 2); b.set_xlabel('recall steps')
ax[0, 0].set_ylabel('final accuracy'); ax[1, 0].set_ylabel('state error'); h, l = ax[0, 0].get_legend_handles_labels(); fig.legend(h, l, frameon=False, fontsize=5.8, ncol=2, loc='lower center', bbox_to_anchor=(.53, .97)); fig.tight_layout(pad=.4, w_pad=.8, h_pad=.6)
for e in ('pdf', 'png'): fig.savefig(f'{H}/figures/ecai-fig2-acceleration.{e}', dpi=300, bbox_inches='tight', pad_inches=.02)
