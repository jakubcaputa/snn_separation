"""E6.2 (prereg.md sek. 8.14). python run_e62.py --name cifar100f|shd_counts --seed 0   |   --analyze"""
import argparse, glob, json, os, sys, time, numpy as np, torch
sys.path.insert(0, 'pilots')
import run_e52 as E, run_e52b as B, run_e53 as R3, run_e54 as S, run_e55 as R5
from pilot_e62_lif import lif_recall
RES = os.path.join(E.HERE, 'results', 'e62'); DEV = E.DEV; N = 10000


def lif_counts(H, gain, g, Tw=100.0, tau=20.0, ref=2.0):
    """Liczba impulsow LIF (prog 1) w oknie Tw przy stalym pradzie gain*H; losowa faza."""
    I = gain * H; isi = torch.where(I > 1, ref + tau * torch.log(I / (I - 1).clamp_min(1e-12)), torch.full_like(I, float('inf')))
    return torch.floor(Tw / isi + torch.rand(H.shape, generator=g, device=DEV, dtype=H.dtype)) * (I > 1)


def run(a):
    fn = f'{RES}/{a.name}_s{a.seed}.json'
    if os.path.exists(fn): return
    t0 = time.time(); Xtr, ytr, Xte, yte = E.load('cifar100f') if a.name == 'cifar100f' else B.load(a.name)
    n_cls = int(ytr.max()) + 1; X, y, Xt, yt = [torch.from_numpy(v).to(DEV) for v in (Xtr, ytr, Xte, yte)]
    enc = E.encoder(X.shape[1], N, a.seed); H, Ht = enc(X), enc(Xt); lam = R5.lam_for(a.name); I = torch.eye(N, device=DEV)
    acc = lambda p: float((p == yt).double().mean()); sc = lambda o: acc(o.argmax(1))
    def lif(M, Sm, Xr, sig):
        p, ns = lif_recall(M, Sm, Xr, sig, 0.1, (4.0 / R3.local_r(M)).clamp(max=1).float(), 3000, a.seed, leak=1e-3, delay=1); return acc(p), ns
    def lin(M, Sm, Xr, w):
        M32, S32, x = M.float(), Sm.float(), Xr.float(); v = torch.zeros_like(x); o = 0
        for k in range(300):
            v = v + w * (x - v @ M32)
            if k >= 150: o = o + v @ S32
        return sc(torch.nan_to_num(o))
    r = {'lam': lam}; A, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = Ht - mu; R = torch.linalg.inv(A); W = R @ Sm
    sig = ((H[:5000] - mu) @ R).std(0).clamp_min(1e-9); r['exact'] = sc(Xr @ W); r['lif'], r['lif_spk'] = lif(A, Sm, Xr, sig)
    ev = torch.linalg.eigvalsh(A); w = float(2 / (ev[-1] + ev[0])); r['lin300'] = lin(A, Sm, Xr, w); g = torch.Generator(device=DEV).manual_seed(600 + a.seed)
    nz = lambda M: M * (1 + 0.10 * torch.randn(M.shape, generator=g, device=DEV))
    def q8(M, keep=False):
        d = torch.diagonal(M).clone() if keep else None; Z = M - torch.diag(d) if keep else M; s = Z.abs().max() / 127; Z = torch.round(Z / s) * s; return Z + torch.diag(d) if keep else Z
    for tag, fL, f in (('szum10', lambda: I + nz(A - I), nz), ('8bit', lambda: q8(A, True), q8)):
        M = fL(); sol = lambda e: sc(torch.linalg.solve((M + e * I).T, Xr.T).T @ Sm)
        r[tag] = {'exact': sol(0.0), 'exact_eps100': sol(100.0), 'lin300': lin(M, Sm, Xr, w), 'lif': lif(M, Sm, Xr, sig)[0], 'RLS_R': sc(Xr @ f(R) @ Sm), 'W': sc(Xr @ f(W))}; del M
    del A, R
    lo, hi = 1e-3, 1e4                                                              # wzmocnienie: srednio 10 impulsow
    for _ in range(40):
        gn = (lo * hi) ** 0.5; m = float(lif_counts(H[:2000], gn, g).mean()); lo, hi = (gn, hi) if m < 10 else (lo, gn)
    scale = float(H.mean()) / 10.0
    for i in range(0, len(H), 5000): H[i:i + 5000] = lif_counts(H[i:i + 5000], gn, g) * scale
    Ht = lif_counts(Ht, gn, g) * scale; r['enc_mean'], r['enc_silent'] = float(H.mean()) / scale, float((H[:5000] == 0).double().mean())
    A, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = Ht - mu; R = torch.linalg.inv(A); r['lifenc_exact'] = sc(Xr @ R @ Sm); sig = ((H[:5000] - mu) @ R).std(0).clamp_min(1e-9); del R
    r['lifenc_lif'], r['lifenc_spk'] = lif(A, Sm, Xr, sig)
    json.dump({'name': a.name, 'seed': a.seed, 'results': r}, open(fn, 'w')); print(a.name, a.seed, r, f'{time.time() - t0:.0f}s', flush=True)


def analyze():
    H = {}; out = {}
    for nm in ('cifar100f', 'shd_counts'):
        R = [json.load(open(f))['results'] for f in sorted(glob.glob(f'{RES}/{nm}_s*.json'))]; m = lambda f: float(np.mean([f(r) for r in R]))
        o = {'n': len(R), **{k: m(lambda r: r[k]) for k in R[0] if not isinstance(R[0][k], dict)}}
        for t in ('szum10', '8bit'): o[t] = {k: m(lambda r: r[t][k]) for k in R[0][t]}; o[t]['lin300>RLS'] = sum(r[t]['lin300'] > r[t]['RLS_R'] for r in R)
        out[nm] = o; print(nm, json.dumps(o, indent=1)); H[nm] = {'L1': o['exact'] - o['lif'], 'L2': o['exact'] - o['lifenc_lif'], 'L3': [o[t]['lin300>RLS'] for t in ('szum10', '8bit')]}
    v = {'H-L1': all(h['L1'] <= .03 for h in H.values()), 'H-L2': all(h['L2'] <= .05 for h in H.values()), 'H-L3': all(min(h['L3']) >= 4 for h in H.values())}
    print(H, v); json.dump({'summary': out, 'straty': H, 'werdykt': v}, open(RES + '/summary_e62.json', 'w'), indent=1)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--name', default='cifar100f'); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--analyze', action='store_true'); a = ap.parse_args()
    os.makedirs(RES, exist_ok=True); analyze() if a.analyze else run(a)
