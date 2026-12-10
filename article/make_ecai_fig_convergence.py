"""Rysunek 2 do ecai_draft.tex: zbieżność odtwarzania. (a) sieć impulsowa z lokalną regułą strzelania (E5.3), ACC vs T;
(b) dynamika częstotliwościowa (E5.7): błąd stanu, ograniczenie z Prop. 2 i strata ACC vs liczba kroków k.
Dane: experiments/e3_sparsity_third_factor/results/e53/N*_s*.json, results/e57/bound_*.json. Wyjście: figures/ecai-fig2-convergence.{pdf,png}"""
import glob, json, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'experiments', 'e3_sparsity_third_factor', 'results')
C = {2000: '#1f6fb2', 5000: '#7a5195', 10000: '#c0392b'}
plt.rcParams.update({'font.size': 7, 'font.family': 'DejaVu Sans', 'axes.spines.top': False, 'axes.spines.right': False})
fig, (a, b) = plt.subplots(1, 2, figsize=(3.4, 1.65))

Ts = [300, 1000, 3000]
for N in (2000, 5000, 10000):
    rows = [json.load(open(f))['results'] for f in sorted(glob.glob(os.path.join(R, 'e53', f'N{N}_s*.json')))]
    if not rows:
        continue
    acc = np.array([[r[f'spike_T{T}'] for T in Ts] for r in rows])
    ex = np.mean([r['exact'] for r in rows])
    spk = np.mean([r['spikes_per_unit_T3000'] for r in rows])
    a.plot(Ts, acc.mean(0), 'o-', color=C[N], ms=2.5, lw=1, label=f'{N // 1000}k ({spk:.0f} sp.)')
    a.fill_between(Ts, acc.min(0), acc.max(0), color=C[N], alpha=0.15, lw=0)
    a.axhline(ex, color=C[N], ls=':', lw=0.8)
a.set_xscale('log'); a.set_xticks(Ts); a.set_xticklabels(['300', '1000', '3000'])
a.set_xlabel('steps $T$'); a.set_ylabel('final accuracy'); a.set_ylim(0.595, 0.71)
a.set_title('(a) spiking recall, local rule', fontsize=7, loc='left')
a.legend(frameon=False, fontsize=5.5, loc='lower right', title='$N$ (spikes/unit)', title_fontsize=5.5)

ks = [10, 100, 300, 1000, 3000]
for N in (2000, 10000):
    rows = [json.load(open(f))['results'] for f in sorted(glob.glob(os.path.join(R, 'e57', f'bound_cifar100f_N{N}_s*.json')))]
    err = np.mean([[r[f'k{k}']['err'] for k in ks] for r in rows], 0)
    bnd = np.mean([[r[f'k{k}']['bound'] for k in ks] for r in rows], 0)
    gap = np.mean([[max(r['exact'] - r[f'k{k}']['acc'], 1e-4) for k in ks] for r in rows], 0)
    b.plot(ks, err, '-', color=C[N], lw=1, label=f'state error, {N // 1000}k')
    b.plot(ks, bnd, ':', color=C[N], lw=1)
    b.plot(ks, gap, '--', color=C[N], lw=1, label=f'accuracy loss, {N // 1000}k')
b.set_xscale('log'); b.set_yscale('log'); b.set_ylim(1e-4, 1.5)
b.set_xlabel('steps $k$'); b.set_title('(b) rate dynamics', fontsize=7, loc='left')
b.legend(frameon=False, fontsize=5.2, loc='lower left')
b.text(12, 0.35, 'dotted: bound', fontsize=5.2, color='#555555')
fig.tight_layout(pad=0.3, w_pad=0.8); fig.subplots_adjust(left=0.14)
for ext in ('pdf', 'png'):
    fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures', f'ecai-fig2-convergence.{ext}'), dpi=300, bbox_inches='tight', pad_inches=0.02)
