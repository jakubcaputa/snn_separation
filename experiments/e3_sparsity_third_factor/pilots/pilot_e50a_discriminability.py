"""PILOT eksploracyjny (2026-11-12, bez prereg; sieci 0-4 MNIST juz uzyte w E3.1): czy miara dyskryminowalnosci kodu
(podobienstwo wewnatrz klasy - miedzy klasami) wskazuje optimum rzadkosci z E3.1, ktorego dekorelacja nie widzi."""
import json, numpy as np, sys
from scipy import stats
sys.path.insert(0, '.')
from tasks import load_mnist
_, ytr, _, yte = load_mnist(normalize=False)
out = {}
for nrn in ('izh', 'lif'):
    for s in range(5):
        try:
            meta = json.load(open(f'results/codes/{nrn}_s{s}.json')); codes = np.load(f'results/codes/{nrn}_s{s}.npy', mmap_mode='r')
            e31 = json.load(open(f'results/e31/{nrn}_s{s}_o0.json'))
        except FileNotFoundError:
            continue
        n_tr = meta['n_train']; idx = np.arange(2000); y = yte[idx]
        same = (y[:, None] == y[None, :]); iu = np.triu_indices(len(idx), 1)
        rows = []
        for l, f in enumerate(meta['f_levels']):
            X = np.asarray(codes[n_tr + idx, l, :], np.float32)
            Xc = X - X.mean(1, keepdims=True)
            Xn = Xc / np.maximum(np.linalg.norm(Xc, axis=1, keepdims=True), 1e-9)
            C = (Xn @ Xn.T)[iu]; sm = same[iu]
            rw, rb = float(C[sm].mean()), float(C[~sm].mean())
            pooled = np.sqrt(0.5 * (C[sm].var() + C[~sm].var()))
            rows.append({'f': f, 'r_w': rw, 'r_b': rb, 'disc': rw - rb, 'dprime': (rw - rb) / pooled, 'ratio': (1 - rb) / max(1 - rw, 1e-9)})
        dg = sorted([x for x in e31['records'] if x['code'] == 'dg'], key=lambda x: x['level'])
        lv = [x['level'] for x in dg]
        for k in [k for k in dg[0] if k.startswith('acc_')] + ['dec']:
            v = np.array([x[k] for x in dg])
            for m in ('disc', 'dprime', 'r_b'):
                mv = np.array([rows[l][m] for l in lv])
                out.setdefault((nrn, k, m), []).append((stats.spearmanr(mv, v).correlation, meta['f_levels'][lv[int(np.argmax(mv))]], meta['f_levels'][lv[int(np.argmax(v))]]))
        if s == 0:
            print(nrn, 'f      r_w    r_b    disc   dprime | acc_delta acc_rstdp dec')
            for l, x in zip(lv, dg):
                r = rows[l]; print(f"  {r['f']:.2f}  {r['r_w']:.3f}  {r['r_b']:.3f}  {r['disc']:.3f}  {r['dprime']:.2f} | {x.get('acc_delta', float('nan')):.3f} {x.get('acc_rstdp', float('nan')):.3f} {x['dec']:.3f}")
for k, v in sorted(out.items()):
    v = np.array(v); print(k, 'spearman %.2f' % v[:, 0].mean(), 'f@max(miara)', v[:, 1].tolist(), 'f@max(cel)', v[:, 2].tolist())
