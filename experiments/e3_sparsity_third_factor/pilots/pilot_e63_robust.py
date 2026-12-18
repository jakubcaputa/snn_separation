"""PILOT eksploracyjny (2026-12-18, bez prereg; cifar100f, walidacja 2000 obrazow, ziarno 99). Skad odpornosc odtwarzania impulsowego na blad wag L (pilot e62)?
Kontrole na TEJ SAMEJ zaburzonej macierzy M: (a) dokladne rozwiazanie; (b) dokladne + dodatkowa przekatna eps (najlepsze eps na tych danych = gorna granica);
(c) dynamika czestotliwosciowa (liniowa) po T krokach, bez przecieku i z przeciekiem; (d) siec impulsowa bez przecieku i z przeciekiem.
Odniesienia o tej samej tresci: (e) RLS: zaszumiona zapisana odwrotnosc R = A^-1, wynik S^T R x; (f) zaszumiony gotowy klasyfikator W = A^-1 S.
Szum: mnozny, niezalezny dla kazdej synapsy (niesymetryczny) albo symetryczny; kwantyzacja jednostajna."""
import sys, numpy as np, torch
sys.path.insert(0, '.'); sys.path.insert(0, 'pilots')
import run_e52 as E, run_e53 as R3, run_e54 as S
from pilot_e62_lif import lif_recall, perturb
class A: dataset = 'cifar100f'
(X, y, Xte, yte), n_cls, _ = E.setup(A, val=True); Xte, yte = Xte[:2000], yte[:2000]
acc = lambda Sc: float((Sc.argmax(1) == yte).double().mean())
g = torch.Generator(device=E.DEV).manual_seed(5)
mult = lambda M, s: M * (1 + s * torch.randn(M.shape, generator=g, device=E.DEV))
quant = lambda M, b: torch.round(M / (M.abs().max() / (2 ** (b - 1) - 1))) * (M.abs().max() / (2 ** (b - 1) - 1))


def rate(M, Sm, Xr, w, T, leak):
    M32, S32, x = M.float(), Sm.float(), Xr.float(); v = torch.zeros_like(x); o = torch.zeros(len(x), S32.shape[1], device=E.DEV)
    for k in range(T):
        v = (1 - leak) * v + w * (x - v @ M32)
        if k >= T // 2: o += v @ S32
    return acc(torch.nan_to_num(o))


for N in (2000, 10000):
    lam = R3.lam_for(N); enc = E.encoder(X.shape[1], N, 99); H = enc(X); Am, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = enc(Xte) - mu; I = torch.eye(N, device=E.DEV)
    sig = torch.linalg.solve(Am, (H[:5000] - mu).T).T.std(0).clamp_min(1e-9); ev = torch.linalg.eigvalsh(Am); w = float(2 / (ev[-1] + ev[0])); R = torch.linalg.inv(Am); W = R @ Sm; del H
    print(f'\n== N={N} dokladne {acc(Xr @ W):.4f} | mu {float(ev[0]):.2f}..{float(ev[-1]):.0f}', flush=True)
    for tag, kw, f in [('bez zaburzen', {}, lambda Z: Z)] + [(f'szum {s}', {'noise': s}, lambda Z, s=s: mult(Z, s)) for s in (0.01, 0.05, 0.1)] + [('szum sym. 0.05', 'sym', lambda Z: mult(Z, .05))] + [(f'{b} bit', {'bits': b}, lambda Z, b=b: quant(Z, b)) for b in (8, 6, 4)]:
        if kw == 'sym':
            U = torch.triu(torch.randn(N, N, generator=g, device=E.DEV)); U = U + torch.triu(U, 1).T; M = I + (Am - I) * (1 + 0.05 * U)
        else: M = perturb(Am, **kw)
        sol = lambda e: acc(torch.linalg.solve((M + e * I).T, Xr.T).T @ Sm)
        eps = [(sol(e), e) for e in np.logspace(0, 4, 9)]; be = max(eps)
        r = {f'liniowa T{T} a{a}': rate(M, Sm, Xr, w, T, a) for T, a in ((300, 0.0), (3000, 0.0), (3000, 1e-3))}
        p = (4.0 / R3.local_r(M)).clamp(max=1).float()
        sp = {f'impulsowa a{a}': acc(torch.nn.functional.one_hot(lif_recall(M, Sm, Xr, sig, 0.1, p, 3000, 99, leak=a)[0], n_cls).double()) for a in (0.0, 1e-3)}
        print(f'{tag:15s} dokl {sol(0.0):.3f} | dokl+eps {be[0]:.3f} (eps {be[1]:.0f}) | ' + ' | '.join(f'{k} {v:.3f}' for k, v in {**r, **sp}.items()) + f' | RLS R {acc(Xr @ f(R) @ Sm):.3f} | W {acc(Xr @ f(W)):.3f}', flush=True)
