"""Tabela szumu wag (E6.9) do dodatku F ecai_draft.tex; wstawia ją między znaczniki NOISE-TABLE. python make_ecai_noise_table.py"""
import glob, json, os, re, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'experiments', 'e3_sparsity_third_factor', 'results', 'e69')
D = {'CIFAR-100, ResNet-18': 'cifar100f', 'CIFAR-100, ViT-B/16': 'cifar100_vit_b_16_in21k', 'CUB-200, ViT-B/16': 'cub200_vit_b_16_in21k', 'ImageNet-R, ViT-B/16': 'imagenet_r_vit_b_16_in21k', 'SHD (event-based)': 'shd_counts'}
C = [(f'{s}|{m}', T) for s in ('0.02', '0.05', '0.1') for m, T in ((1, 30), (1, 100), (10, 50), (100, 50))]; TS = (30, 50, 100, 200); rows, n = [], []
for lab, nm in D.items():
    d = [json.load(open(f)) for f in sorted(glob.glob(f'{R}/{nm}_s*.json'))]; n.append(len(d))
    rows.append(f'    {lab} & {np.mean([r["exact"] for r in d]):.3f} & ' + ' & '.join(f'{np.mean([r[k][TS.index(T)] for r in d]):.3f}' for k, T in C) + r' \\')
print('ziaren na zbior:', n); assert min(n) == 5, 'niepelne dane: tabeli nie wstawiam'
tab = '\n'.join([r'\begin{table}[h]', r'  \centering\footnotesize\setlength{\tabcolsep}{4pt}', r'  \caption{\textbf{Accelerated recall with noisy inhibitory weights.} Final accuracy on the test set, 5 seeds, graded spikes.}', r'  \label{tab:noise}',
    r'  \begin{tabular}{@{}lc' + 'cccc' * 3 + '@{}}', r'    \toprule', r'    & exact, & \multicolumn{4}{c}{2\% noise} & \multicolumn{4}{c}{5\% noise} & \multicolumn{4}{c}{10\% noise} \\',
    r'    \cmidrule(lr){3-6}\cmidrule(lr){7-10}\cmidrule(l){11-14}', r'    spectral floor $\mu_0$ & no noise' + ' & 1 & 1 & 10 & 100' * 3 + r' \\', r'    steps &' + ' & 30 & 100 & 50 & 50' * 3 + r' \\', r'    \midrule', *rows, r'    \bottomrule', r'  \end{tabular}', r'\end{table}'])
p = os.path.join(H, 'ecai_draft.tex'); t = open(p, encoding='utf8').read()
t = re.sub(r'(%%NOISE-TABLE-BEGIN[^\n]*\n).*?(%%NOISE-TABLE-END)', lambda m: m[1] + tab + '\n' + m[2], t, flags=re.S); open(p, 'w', encoding='utf8').write(t); print('wstawione')
