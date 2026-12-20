"""E6.9 (prereg.md sek. 8.19). python run_e69_noise.py --name X --seed s | --analyze"""
import argparse, glob, json, os, time, numpy as np, torch
import run_e52 as E, run_e52b as B, run_e54 as S, run_e55 as R5
from run_e67 import NAMES
RES = os.path.join(E.HERE, 'results', 'e69'); DEV = E.DEV; N = 10000; TS = (30, 50, 100, 200); SG = (0.0, 0.02, 0.05, 0.1); M0 = (1.0, 10.0, 100.0)


def run(a):
    fn = f'{RES}/{a.name}_s{a.seed}.json'
    if os.path.exists(fn): return
    t0 = time.time(); Xtr, ytr, Xte, yte = E.load('cifar100f') if a.name == 'cifar100f' else B.load(a.name); n_cls = int(ytr.max()) + 1
    X, y, Xt, yt = [torch.from_numpy(v).to(DEV) for v in (Xtr, ytr, Xte, yte)]; enc = E.encoder(X.shape[1], N, a.seed); H = enc(X); A, Sm, mu = S.learn(H, y, n_cls, R5.lam_for(a.name), True); Xr = enc(Xt) - mu
    q = (0.01 * (H[:5000] - mu).std(0) / torch.diagonal(A)).float(); del H; sc = lambda o: float((torch.nan_to_num(o).argmax(1) == yt).double().mean()); r = {'exact': sc(torch.linalg.solve(A, Xr.T).T @ Sm)}
    L = (A - torch.eye(N, device=DEV)).float(); del A; S32, x, I = Sm.float(), Xr.float(), torch.eye(N, device=DEV, dtype=torch.float32); g = torch.Generator(device=DEV).manual_seed(900 + a.seed)
    for sg in SG:
        M = I + (L * (1 + sg * torch.randn(N, N, generator=g, device=DEV, dtype=torch.float32)) if sg else L); v = torch.ones(N, device=DEV, dtype=torch.float32)
        for _ in range(20): v = v @ M; l = v.norm(); v = v / l
        c = (1.05 * float(l)) ** .5
        for m0 in M0:
            s0 = m0 ** .5; w, b = 4 / (c + s0) ** 2, ((c - s0) / (c + s0)) ** 2; z = torch.zeros_like(x); zp = z; h = z; cs = [torch.zeros(len(x), n_cls, device=DEV, dtype=torch.float32)]; row = []
            for k in range(1, max(TS) + 1):
                z, zp = z + (w / (1 + b) if k == 1 else w) * (x - h @ M) + b * (z - zp), z; h = h + torch.round((z - h) / q) * q; cs.append(cs[-1] + h @ S32)
            r[f'{sg}|{m0:.0f}'] = [sc(cs[T] - cs[T - T // 3]) for T in TS]; del cs
    json.dump(r, open(fn, 'w')); print(a.name, a.seed, r, f'{time.time() - t0:.0f}s', flush=True)


def analyze():
    ok = []
    for nm in NAMES:
        R = [json.load(open(f)) for f in sorted(glob.glob(f'{RES}/{nm}_s*.json'))]
        if not R: continue
        ex = np.mean([r['exact'] for r in R]); m = {k: np.mean([r[k] for r in R], 0) for k in R[0] if k != 'exact'}; d = ex - m['0.1|100'][1]; ok.append(bool(d <= .04)); print(f'{nm} n={len(R)} dokladne {ex:.4f} | H-N1 strata {d:.4f}')
        for k, v in m.items(): print('   szum|mu0', k, np.round(v, 3))
    print('H-N1', all(ok), ok)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--name', choices=NAMES); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--analyze', action='store_true'); a = ap.parse_args(); os.makedirs(RES, exist_ok=True); analyze() if a.analyze else run(a)
