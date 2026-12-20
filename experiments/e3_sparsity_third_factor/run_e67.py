"""E6.7 (prereg.md sek. 8.17): przyspieszone odtwarzanie (bezwladnosc) z wymiana ciagla albo impulsami stopniowanymi. python run_e67.py --name X --seed s | --analyze"""
import argparse, glob, json, os, time, numpy as np, torch
import run_e52 as E, run_e52b as B, run_e54 as S, run_e55 as R5
RES = os.path.join(E.HERE, 'results', 'e67'); DEV = E.DEV; N = 10000; HALF = False; Q = 0.01; TS = (30, 50, 100)
NAMES = ('cifar100f', 'cifar100_vit_b_16_in21k', 'cub200_vit_b_16_in21k', 'imagenet_r_vit_b_16_in21k', 'shd_counts')


def recall(M, S32, x, w, b, T, q=None, ref=None):
    """Zwraca wyjscie (srednia S^T y^ z ostatniej 1/3 krokow), zdarzenia na jednostke, najwieksza wartosc impulsu, bledy ||y_k - y*||/||y*||."""
    z = torch.zeros_like(x); zp = z; h = z; ev = mx = 0.0; o = 0; err = []
    for k in range(1, T + 1):
        z, zp = z + (w / (1 + b) if HALF and k == 1 and b else w) * (x - h @ M) + b * (z - zp), z
        if q is None: h = z
        else: n = torch.round((z - h) / q); h = h + n * q; ev += float((n != 0).sum()); mx = max(mx, float(n.abs().max()))
        if k > T - T // 3: o = o + h @ S32
        if ref is not None: err.append(float((z.double() - ref).norm() / ref.norm()))
    return o, ev / x.numel(), mx, err


def run(a):
    fn = f'{RES}/{a.name}_s{a.seed}.json'
    if os.path.exists(fn): return
    t0 = time.time(); Xtr, ytr, Xte, yte = E.load('cifar100f') if a.name == 'cifar100f' else B.load(a.name); n_cls = int(ytr.max()) + 1
    X, y, Xt, yt = [torch.from_numpy(v).to(DEV) for v in (Xtr, ytr, Xte, yte)]; enc = E.encoder(X.shape[1], N, a.seed); H = enc(X); lam = R5.lam_for(a.name)
    A, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = enc(Xt) - mu; q = (Q * (H[:5000] - mu).std(0) / torch.diagonal(A)).float(); del H
    sc = lambda o: float((torch.nan_to_num(o).argmax(1) == yt).double().mean()); Ys = torch.linalg.solve(A, Xr.T).T; r = {'lam': lam, 'exact': sc(Ys @ Sm)}
    v = torch.ones(N, device=DEV)
    for _ in range(20): v = A @ v; l = v.norm(); v = v / l
    m1 = 1.05 * float(l); ev = torch.linalg.eigvalsh(A); r.update(mu1_hat=m1, mu0=float(ev[0]), mu1=float(ev[-1])); c = m1 ** .5; w, b = 4 / (1 + c) ** 2, ((c - 1) / (c + 1)) ** 2
    M, S32, x = A.float(), Sm.float(), Xr.float()
    for T in TS:
        o, _, _, _ = recall(M, S32, x, 2 / (1 + m1), 0.0, T); r[f'zwykla_T{T}'] = sc(o); r[f'bezwl_T{T}'] = sc(recall(M, S32, x, w, b, T)[0])
        o, e, mx, _ = recall(M, S32, x, w, b, T, q); r[f'stopn_T{T}'] = sc(o); r[f'zdarzenia_T{T}'] = e; r[f'bity_T{T}'] = float(np.log2(2 * mx + 1))
    err = recall(A, Sm, Xr[:1000], w, b, 200, ref=Ys[:1000])[3]; rt = b ** .5; bd = [(1 + k * (1 - b) / (1 + b) if HALF else 2 * k + 1) * rt ** k for k in range(1, 201)]; r['naruszenia'] = int(sum(e > d * (1 + 1e-6) for e, d in zip(err, bd))); r['err_T100'], r['ogr_T100'] = err[99], bd[99]
    json.dump(r, open(fn, 'w')); print(a.name, a.seed, {k: round(v, 4) for k, v in r.items()}, f'{time.time() - t0:.0f}s', flush=True)


def analyze():
    ok = {'A1': [], 'A2': [], 'A3': []}
    for nm in NAMES:
        R = [json.load(open(f)) for f in sorted(glob.glob(f'{RES}/{nm}_s*.json'))]
        if not R: continue
        m = {k: float(np.mean([r[k] for r in R])) for k in R[0]}; ok['A1'].append(m['exact'] - m['stopn_T100'] <= .005); ok['A2'].append(all(r['naruszenia'] == 0 and r['mu1_hat'] >= r['mu1'] for r in R)); ok['A3'].append(m['exact'] - m['bezwl_T30'] <= .02)
        print(nm, len(R), {k: round(v, 4) for k, v in m.items()})
    print({k: (all(v), v) for k, v in ok.items()})


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--name', choices=NAMES); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--analyze', action='store_true'); ap.add_argument('--first', action='store_true', help='8.18: mniejszy pierwszy krok'); a = ap.parse_args()
    if a.first: HALF, RES = True, RES + 'h'
    os.makedirs(RES, exist_ok=True); analyze() if a.analyze else run(a)
