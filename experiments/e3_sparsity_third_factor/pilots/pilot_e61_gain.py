"""PILOT eksploracyjny (2026-12-18, bez prereg; tylko walidacja = 10% danych uczacych, ziarno projekcji 99).
Pytanie: lam dziala w obwodzie jak wzmocnienie hamowania przy ODTWARZANIU (L = C/lam), wiec mozna je zmieniac bez ponownego uczenia.
Czy jedna wspolna nastawa homeostatyczna (bez etykiet) zastepuje strojenie lam na kazdym zbiorze i etapie?
Statystyki nienadzorowane na etapie t: pow = E|y|^2/E|x|^2; dofN = tr(C(C+lam)^-1)/N; dofn = to samo/n; self = tr(C)/(N lam).
Odniesienia: lam stale (najlepsze po A-sr), wyrocznia (najlepsze na kazdym etapie), GCV z zapisanych sum (nadzorowane, bez bufora).
Zapis: results/pilot_e61/{name}_N{N}.json; analiza: --analyze"""
import sys, os, json, glob, argparse, numpy as np, torch
sys.path.insert(0, '.')
import run_e52 as E, run_e52b as B
from run_e41 import task_split
OUT = 'results/pilot_e61'; LAMS = np.logspace(-2, 7, 37)


def run(name, N):
    fn = f'{OUT}/{name}_N{N}.json'
    if os.path.exists(fn): return
    Xtr, ytr, _, _ = E.load(name) if name == 'cifar100f' else B.load(name)
    n_cls = int(ytr.max()) + 1; tasks = task_split(n_cls, 10, 0)
    p = np.random.default_rng(99).permutation(len(ytr)); nv = len(ytr) // 10
    X, y, Xv, yv = [torch.from_numpy(v).to(E.DEV) for v in (Xtr[p[nv:]], ytr[p[nv:]], Xtr[p[:nv]], ytr[p[:nv]])]
    enc = E.encoder(X.shape[1], N, 99); H, Hv = enc(X), enc(Xv); D = H.shape[1]
    C, m, S, n = torch.zeros(D, D, device=E.DEV), torch.zeros(D, device=E.DEV), torch.zeros(D, n_cls, device=E.DEV), 0
    out = []
    for t, cl in enumerate(tasks):
        i = torch.isin(y, torch.as_tensor(cl, device=E.DEV)); h = H[i]
        C += h.T @ h; m += h.sum(0); S.index_add_(1, y[i], h.T); n += len(h)
        mu = m / n; cnt = torch.zeros(n_cls, device=E.DEV).index_add_(0, y[torch.isin(y, torch.as_tensor(np.concatenate(tasks[:t + 1]), device=E.DEV))], torch.ones(n, device=E.DEV))
        Cc, Sc = C - n * torch.outer(mu, mu), S - torch.outer(mu, cnt)
        ev, V = torch.linalg.eigh(Cc); ev = ev.clamp_min(0)
        seen = torch.as_tensor(np.concatenate(tasks[:t + 1]), device=E.DEV); j = torch.isin(yv, seen)
        P, Q = (Hv[j] - mu) @ V, V.T @ Sc; px = float((P ** 2).sum()); yy = yv[j]
        T2 = float((cnt - cnt ** 2 / n).sum())                                  # suma kwadratow scentrowanych etykiet
        row = []
        for lam in LAMS:
            g = 1 / (1 + ev / lam); Y = P * g
            acc = float((seen[(Y @ Q)[:, seen].argmax(1)] == yy).double().mean())
            dof = float((ev / (ev + lam)).sum()); W = Q / (ev + lam)[:, None]
            rss = T2 - 2 * float((W * Q).sum()) + float((W ** 2 * ev[:, None]).sum())
            row.append([acc, float((Y ** 2).sum()) / px, dof / D, dof / n, float(ev.sum()) / (D * lam), rss / n / max(1 - (dof + 1) / n, 1e-6) ** 2])
        out.append({'n': n, 'rows': row}); del V, P, Q
    json.dump({'name': name, 'N': N, 'D': D, 'stages': out}, open(fn, 'w')); print('zapis', fn, flush=True)


def analyze():
    F = [json.load(open(f)) for f in sorted(glob.glob(OUT + '/*_N*.json'))]
    A = {(f['name'], f['N']): np.array([s['rows'] for s in f['stages']]) for f in F}     # etap x lam x statystyka
    K = list(A); print('zestawy:', len(K))
    fix = {k: A[k][:, :, 0].mean(0) for k in K}
    ora = {k: A[k][:, :, 0].max(1).mean() for k in K}; best = {k: fix[k].max() for k in K}
    gcv = {k: np.mean([A[k][t, A[k][t, :, 5].argmin(), 0] for t in range(10)]) for k in K}
    glob_i = int(np.argmin([np.mean([best[k] - fix[k][i] for k in K]) for i in range(len(LAMS))]))
    last = {k: fix[k][int(np.median(np.flatnonzero(A[k][9, :, 0] == A[k][9, :, 0].max())))] for k in K}
    def follow(k, s, v):                                                         # lam, przy ktorym statystyka s osiaga nastawe v
        return np.mean([A[k][t, np.abs(np.log(A[k][t, :, s] + 1e-12) - np.log(v)).argmin(), 0] for t in range(10)])
    col = {'stale lam dostrojone na zbiorze': best, 'wyrocznia na etap': ora, 'GCV': gcv, f'jedno lam dla wszystkich ({LAMS[glob_i]:.0f})': {k: fix[k][glob_i] for k in K}, 'lam wg konca strumienia': last}
    for s, nm in ((1, 'pow'), (2, 'dofN'), (3, 'dofn'), (4, 'self')):
        vs = np.logspace(-4, 3, 85) if s == 4 else np.logspace(-4, -0.005, 80)
        M = np.array([[follow(k, s, v) for k in K] for v in vs]); b = np.array([best[k] for k in K]); i = (b - M).mean(1).argmin()
        col[f'{nm} nastawa {vs[i]:.4f}'] = dict(zip(K, M[i]))
        loo = [M[np.delete(b - M, kk, 1).mean(1).argmin(), kk] for kk in range(len(K))]   # nastawa wybrana na pozostalych zestawach
        names = np.array([k[0] for k in K]); lod = [M[(b - M)[:, names != names[kk]].mean(1).argmin(), kk] for kk in range(len(K))]
        col[f'{nm} nastawa z innych zbiorow'] = dict(zip(K, lod))
    print('%-42s' % 'sr. strata do lam dostrojonego (A-sr)', 'srednia  najgorsza')
    for c, d in col.items():
        g = np.array([best[k] - d[k] for k in K]); print('%-42s %+.4f  %+.4f  %s' % (c, g.mean(), g.max(), K[int(g.argmax())]))
    for k in K: print(k, 'A-sr dostrojone %.4f' % best[k], '| lam*', '%.1f' % LAMS[fix[k].argmax()], '| ' + ' '.join('%s %.4f' % (c[:12], d[k]) for c, d in col.items()))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--analyze', action='store_true'); ap.add_argument('--N', type=int, nargs='+', default=[0, 2000]); a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.analyze: analyze()
    else:
        for N in a.N:
            for nm in ['cifar100f', 'cifar100_resnet50', 'cifar100_vit_b_16', 'cifar100_vit_b_16_in21k', 'cub200_resnet50', 'cub200_vit_b_16', 'cub200_vit_b_16_in21k', 'imagenet_r_resnet50', 'imagenet_r_vit_b_16', 'imagenet_r_vit_b_16_in21k', 'shd_counts']: run(nm, N)
