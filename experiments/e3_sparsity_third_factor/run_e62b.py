"""E6.2b (prereg.md sek. 8.15). python run_e62b.py --tune | --name X --seed s | --analyze"""
import argparse, glob, json, os, sys, time, numpy as np, torch
sys.path.insert(0, 'pilots')
import run_e52 as E, run_e52b as B, run_e53 as R3, run_e54 as S, run_e55 as R5
from pilot_e62_lif import lif_recall
RES = os.path.join(E.HERE, 'results', 'e62b'); DEV = E.DEV; N = 10000


def q8(M, row):
    d = torch.diagonal(M).clone(); Z = M - torch.diag(d); s = (Z.abs().amax(1, keepdim=True) if row else Z.abs().max()) / 127; return torch.round(Z / s) * s + torch.diag(d)


def core(H, y, Ht, yt, n_cls, lam, seed, ks, quant):
    acc = lambda p: float((p == yt).double().mean()); sc = lambda o: acc(torch.nan_to_num(o).argmax(1)); A, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = Ht - mu; r = {}
    loc = (H[:5000] - mu).std(0) / torch.diagonal(A); p = (4.0 / R3.local_r(A)).clamp(max=1).float()
    lif = lambda sig: lif_recall(A, Sm, Xr, sig.clamp_min(1e-9), 0.1, p, 3000, seed, leak=1e-3, delay=1)
    R = torch.linalg.inv(A); r['exact'] = sc(Xr @ R @ Sm); sig = ((H[:5000] - mu) @ R).std(0); r['sigma_ratio_median'] = float((sig / loc).median())
    r['lif_exactsig'] = acc(lif(sig)[0])
    for k in ks:
        pr, ns = lif(k * loc); r[f'lif_local_k{k}'] = acc(pr); r[f'spk_k{k}'] = ns
    if quant:
        ev = torch.linalg.eigvalsh(A); w = float(2 / (ev[-1] + ev[0]))
        def lin(M):
            M32, S32, x = M.float(), Sm.float(), Xr.float(); v = torch.zeros_like(x); o = 0
            for t in range(300):
                v = v + w * (x - v @ M32)
                if t >= 150: o = o + v @ S32
            return sc(o)
        for row in (0, 1): r[f'lin300_q8_row{row}'] = lin(q8(A, row)); r[f'RLS_q8_row{row}'] = sc(Xr @ q8(R, row) @ Sm)
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--name', default='cifar100f'); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--tune', action='store_true'); ap.add_argument('--analyze', action='store_true'); a = ap.parse_args()
    os.makedirs(RES, exist_ok=True); hp = RES + '/hparams.json'; t0 = time.time()
    if a.analyze:
        for nm in ('cifar100f', 'shd_counts'):
            R = [json.load(open(f)) for f in sorted(glob.glob(f'{RES}/{nm}_s*.json'))]; k = json.load(open(hp))['k']; m = lambda f: float(np.mean([r[f] for r in R]))
            print(nm, len(R), {f: round(m(f), 4) for f in R[0]}); print('  H-L3b:', [sum(r[f'lin300_q8_row{w}'] > r[f'RLS_q8_row{w}'] for r in R) for w in (0, 1)], ' H-L4 strata: %.4f' % (m('lif_exactsig') - m(f'lif_local_k{k}')))
        return
    if a.tune:
        class A_: dataset = 'cifar100f'
        (X, y, Xv, yv), n_cls, _ = E.setup(A_, val=True); enc = E.encoder(X.shape[1], N, 99); ks = (0.5, 1, 2, 4, 8)
        r = core(enc(X), y, enc(Xv[:2000]), yv[:2000], n_cls, R3.lam_for(N), 99, ks, False); r['k'] = max(ks, key=lambda k: r[f'lif_local_k{k}']); json.dump(r, open(hp, 'w')); print(r, flush=True); return
    fn = f'{RES}/{a.name}_s{a.seed}.json'
    if os.path.exists(fn): return
    Xtr, ytr, Xte, yte = E.load('cifar100f') if a.name == 'cifar100f' else B.load(a.name); n_cls = int(ytr.max()) + 1
    X, y, Xt, yt = [torch.from_numpy(v).to(DEV) for v in (Xtr, ytr, Xte, yte)]; enc = E.encoder(X.shape[1], N, a.seed)
    r = core(enc(X), y, enc(Xt), yt, n_cls, R5.lam_for(a.name), a.seed, (json.load(open(hp))['k'],), True); json.dump(r, open(fn, 'w')); print(a.name, a.seed, r, f'{time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
