"""PILOT eksploracyjny 2 (2026-11-12): indeks = dyskryminowalnosc x efektywna wymiarowosc (participation ratio)."""
import json, numpy as np, sys
from scipy import stats
sys.path.insert(0, '.')
from tasks import load_mnist
_, ytr, _, yte = load_mnist(normalize=False)
res = {}
for nrn in ('izh', 'lif'):
    for s in range(5):
        meta = json.load(open(f'results/codes/{nrn}_s{s}.json')); codes = np.load(f'results/codes/{nrn}_s{s}.npy', mmap_mode='r')
        e31 = json.load(open(f'results/e31/{nrn}_s{s}_o0.json'))
        n_tr = meta['n_train']; idx = np.arange(2000); y = yte[idx]
        same = (y[:, None] == y[None, :]); iu = np.triu_indices(len(idx), 1); sm = same[iu]
        rows = {}
        for l, f in enumerate(meta['f_levels']):
            X = np.asarray(codes[n_tr + idx, l, :], np.float32)
            Xm = X - X.mean(0, keepdims=True)                      # centrowanie po neuronach
            G = Xm @ Xm.T
            pr = float(np.trace(G) ** 2 / (G ** 2).sum())          # participation ratio
            mu = np.stack([X[y == c].mean(0) for c in range(10)]); within = X - mu[y]
            sig = np.linalg.norm(mu - mu.mean(0), axis=1).mean() ** 2      # sygnal: rozrzut srodkow klas
            noise = (within ** 2).sum(1).mean()                              # szum: rozrzut wewnatrz klasy
            Xn = Xm / np.maximum(np.linalg.norm(Xm, axis=1, keepdims=True), 1e-9); C = (Xn @ Xn.T)[iu]
            d = C[sm].mean() - C[~sm].mean()
            rows[l] = {'f': f, 'pr': pr, 'disc': d, 'snr': sig / noise, 'disc_sqrtpr': d * np.sqrt(pr), 'snr_pr': sig / noise * pr, 'disc2_pr': d * d * pr}
        dg = sorted([x for x in e31['records'] if x['code'] == 'dg'], key=lambda x: x['level']); lv = [x['level'] for x in dg]
        for tgt in ('acc_delta', 'acc_logistic', 'acc_rstdp'):
            v = np.array([x[tgt] for x in dg])
            for m in ('pr', 'snr', 'disc_sqrtpr', 'snr_pr', 'disc2_pr'):
                mv = np.array([rows[l][m] for l in lv])
                res.setdefault((nrn, tgt, m), []).append((stats.spearmanr(mv, v).correlation, rows[lv[int(np.argmax(mv))]]['f'], rows[lv[int(np.argmax(v))]]['f'], float(v[int(np.argmax(mv))] - v.max())))
        if s == 0:
            print(nrn, ' f     PR    snr   disc*sqrtPR snr*PR')
            for l in lv:
                r = rows[l]; print(f"  {r['f']:.2f} {r['pr']:6.1f} {r['snr']:.3f} {r['disc_sqrtpr']:.3f} {r['snr_pr']:.2f}")
for k, v in sorted(res.items()):
    v = np.array(v); print(k, 'spearman %.2f' % v[:, 0].mean(), 'f@max(miara)', v[:, 1].tolist(), 'f@max(acc)', v[:, 2].tolist(), 'strata acc %.3f' % v[:, 3].mean())
