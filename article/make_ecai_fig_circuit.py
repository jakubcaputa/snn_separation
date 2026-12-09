"""Rysunek 1 do ecai_draft.tex: obwod w trybie kodowania i odtwarzania. Wyjscie: figures/ecai-fig1-circuit.{pdf,png}
Uruchomienie: python make_ecai_fig_circuit.py"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

EXC, INH, OFF, INK, MUT = '#1f6fb2', '#c0392b', '#c9c9c9', '#222222', '#666666'
plt.rcParams.update({'font.size': 8, 'font.family': 'DejaVu Sans', 'mathtext.fontset': 'dejavusans'})
fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.5))
XS, YL, YC, YIN = (1.0, 2.5, 4.0), 2.0, 3.9, 0.55


def arrow(ax, a, b, color, lw=1.2, style='-|>', ls='-', rad=0.0, z=2):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=9, lw=lw, color=color, linestyle=ls,
                                 connectionstyle=f'arc3,rad={rad}', shrinkA=0, shrinkB=0, zorder=z))


def panel(ax, encode):
    ax.set_xlim(-0.75, 7.35); ax.set_ylim(0.05, 5.75); ax.axis('off'); ax.set_aspect('equal')
    inh = OFF if encode else INH
    # hamowanie boczne: luki pod warstwa, zakonczone kropka (synapsa hamujaca)
    for i, j, rad in ((0, 1, 0.55), (1, 2, 0.55), (0, 2, 0.5)):
        for a, b in ((XS[i], XS[j]), (XS[j], XS[i])):
            s = 0.12 if a < b else -0.12
            arrow(ax, (a + s, YL - 0.33), (b - s, YL - 0.33), inh, lw=1.1, style='-', ls=(0, (2, 2)) if encode else '-', rad=rad if a < b else -rad, z=1)
            ax.add_patch(Circle((b - s, YL - 0.33), 0.055, color=inh, zorder=3))
    for x in XS:
        arrow(ax, (x, YIN + 0.12), (x, YL - 0.31), EXC, z=4)                                   # pobudzenie x
        ax.add_patch(Circle((x, YL), 0.3, fc='white', ec=INK, lw=1.2, zorder=5))
    for k, xc in enumerate((1.75, 3.25)):                                                      # jednostki klas
        ax.add_patch(Circle((xc, YC), 0.3, fc='white', ec=INK, lw=1.2, zorder=5))
        for x in XS:
            arrow(ax, (x + (xc - x) * 0.14, YL + 0.3), (xc - (xc - x) * 0.12, YC - 0.31), EXC, lw=0.9, z=2)
    ax.add_patch(FancyBboxPatch((0.55, YIN - 0.38), 3.9, 0.46, boxstyle='round,pad=0.02,rounding_size=0.08', fc='#f2f2f2', ec=MUT, lw=0.8))
    ax.text(2.5, YIN - 0.15, 'features (optional expansion)', ha='center', va='center', color=INK, fontsize=7)
    ax.text(4.45, YL, r'layer, $N$ units', ha='left', va='center', color=INK)
    ax.text(4.45, YC, 'class units', ha='left', va='center', color=INK)
    ax.text(0.72, 1.12, r'drive $x$', ha='right', va='center', color=EXC)
    ax.text(0.85, 3.0, r'readout $S$', ha='right', va='center', color=EXC)
    if encode:
        ax.text(-0.7, 5.5, '(a) Encoding mode: inhibition suppressed', ha='left', va='center', fontsize=8.5, color=INK, fontweight='bold')
        ax.text(4.45, 1.38, 'lateral inhibition $L$\n(silent)', ha='left', va='center', color=MUT)
        for xc in (1.75, 3.25):
            arrow(ax, (xc, YC + 0.75), (xc, YC + 0.33), INK, lw=1.0)
        ax.text(2.5, YC + 0.9, r'label $t$', ha='center', va='bottom', color=INK)
        ax.text(4.45, 3.0, 'Hebbian, on the drive:\n' + r'$\Delta L = x\,x^{\top}/\lambda$' + '\n' + r'$\Delta S = x\,t^{\top}$', ha='left', va='center', color=INK, linespacing=1.5)
    else:
        ax.text(-0.7, 5.5, '(b) Recall mode: inhibition active', ha='left', va='center', fontsize=8.5, color=INK, fontweight='bold')
        ax.text(4.45, 1.38, 'lateral inhibition $L$\n(active)', ha='left', va='center', color=INH)
        for xc in (1.75, 3.25):
            arrow(ax, (xc, YC + 0.33), (xc, YC + 0.75), INK, lw=1.0)
        ax.text(2.5, YC + 0.9, r'output $o = S^{\top}y$', ha='center', va='bottom', color=INK)
        ax.text(4.45, 3.0, 'no plasticity;\nlayer settles to\n' + r'$y = (I+L)^{-1}x$', ha='left', va='center', color=INK, linespacing=1.5)


panel(axes[0], True); panel(axes[1], False)
fig.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0, wspace=0.0)
for ext in ('pdf', 'png'):
    fig.savefig(f'figures/ecai-fig1-circuit.{ext}', dpi=300)
