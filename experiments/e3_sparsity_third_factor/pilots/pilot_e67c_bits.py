"""PILOT eksploracyjny (2026-12-19; jak pilot_e67b). Ile bitow musi niesc impuls stopniowany, zeby przyspieszone odtwarzanie dzialalo? Odczyt: y^ w kroku T oraz srednia y^ z ostatniej 1/3 krokow. Tlumienie mu0 in {1, 10}."""
import sys, numpy as np, torch
sys.path.insert(0, '.')
import run_e52 as E, run_e53 as R3, run_e54 as S
class A_: dataset = 'cifar100f'
(X, y, Xte, yte), n_cls, _ = E.setup(A_, val=True); Xte, yte = Xte[:2000], yte[:2000]
acc = lambda Sc: float((torch.nan_to_num(Sc).argmax(1) == yte).double().mean())
for N in (2000, 10000):
    lam = R3.lam_for(N); enc = E.encoder(X.shape[1], N, 99); H = enc(X); Am, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = enc(Xte) - mu; loc = ((H[:5000] - mu).std(0) / torch.diagonal(Am)).float(); del H
    v = torch.ones(N, device=E.DEV)
    for _ in range(20): v = Am @ v; l = v.norm(); v = v / l
    c = (1.05 * float(l)) ** .5; M, S32, x = Am.float(), Sm.float(), Xr.float(); print(f'\n== N={N} dokladne {acc(torch.linalg.solve(Am, Xr.T).T @ Sm):.4f}', flush=True); del Am
    for m0 in (1.0, 10.0):
        c0 = m0 ** .5; w, b = 4 / (c0 + c) ** 2, ((c - c0) / (c + c0)) ** 2
        for q in (0.0, 0.001, 0.003, 0.01, 0.03):
            row = []
            for T in (30, 50, 100, 200):
                z = torch.zeros_like(x); zp = z; h = z; ev = 0.0; mx = 0.0; o = 0
                for k in range(1, T + 1):
                    z, zp = z + w * (x - h @ M) + b * (z - zp), z
                    if q: n = torch.round((z - h) / (q * loc)); h = h + n * q * loc; ev += float((n != 0).sum()); mx = max(mx, float(n.abs().max())) if k > 1 else float(n.abs().max())
                    else: h = z; ev += h.numel()
                    if k > T - max(T // 3, 1): o = o + h
                row.append(f'T{T} {acc(h @ S32):.4f}/{acc(o @ S32):.4f} (zd. {ev / x.numel():.0f}, {np.log2(2 * mx + 1) if mx else 32:.0f} b)')
            print(f'  mu0={m0:<4.0f} q={q:<6} ' + ' | '.join(row), flush=True)
