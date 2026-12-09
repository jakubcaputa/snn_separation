"""PILOT eksploracyjny (2026-11-13, bez prereg):
(1) interneurony bez rozkladu na skladowe glowne. Interneuron j ma STALE losowe wagi wejsciowe w_j (z = W^T x). Uczone hebbowsko, w jednym przejsciu,
    sa tylko: B = sum x z^T (jednostka <-> interneuron) i K = sum z z^T (interneuron <-> interneuron). Hamowanie: L ~ B K^-1 B^T / lam (przyblizenie Nystroma)
    + wzmocnienie wlasne z reszty sladu (jednakowe 'u' albo osobne dla jednostki 'd'). Warianty W: gauss, sparse (30 losowych jednostek), power (W = znormalizowane B z gaussa,
    czyli wagi wejsciowe interneuronow uczone hebbowsko w pierwszym przejsciu). Porownanie: pca (k skladowych glownych).
(2) ograniczenie bledu po k krokach dynamiki: ||y_k - y*|| / ||y*|| <= ((kappa-1)/(kappa+1))^k dla kroku 2/(lmax+lmin); pomiar a ograniczenie.
cifar100f, walidacja (ziarno 99, 2000 obrazow), lam z E5.2c, z odejmowaniem sredniej."""
import sys, json, numpy as np, torch
sys.path.insert(0, '.')
import run_e52 as E, run_e54 as S, run_e53 as R3
class A: dataset = 'cifar100f'
(X, y, Xte, yte), n_cls, _ = E.setup(A, val=True); Xte, yte = Xte[:2000], yte[:2000]
acc = lambda Sc: float((Sc.argmax(1) == yte).double().mean())
for N in (2000, 10000):
    lam = R3.lam_for(N); enc = E.encoder(X.shape[1], N, 99); H, Hte = enc(X), enc(Xte)
    Am, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = Hte - mu; I = torch.eye(N, device='cuda'); C = (Am - I) * lam
    solve = lambda M: acc(torch.linalg.solve(M, Xr.T).T @ Sm)
    print(f'\n== N={N} lam={lam}: pelne {solve(Am):.4f}', flush=True)
    ev, V = torch.linalg.eigh(C); ev, V = ev.flip(0), V.flip(1); g = torch.Generator(device='cuda').manual_seed(0)
    for k in (N // 20, N // 10, N // 5, 2 * N // 5):
        rest = float(ev[k:].mean()) / lam; row = {'pca': solve((1 + rest) * I + (V[:, :k] * (ev[:k] / lam - rest)) @ V[:, :k].T)}
        Wg = torch.randn(N, k, generator=g, device='cuda')
        Ws = torch.zeros(N, k, device='cuda')
        for j in range(k): Ws[torch.randperm(N, generator=g, device='cuda')[:30], j] = 1.0
        Bp = C @ Wg; Wp = Bp / Bp.norm(dim=0, keepdim=True)
        for name, W in (('gauss', Wg), ('sparse', Ws), ('power', Wp)):
            Bm = C @ W; K = W.T @ Bm; K = 0.5 * (K + K.T)
            Ln = Bm @ torch.linalg.solve(K + 1e-8 * torch.trace(K) / k * torch.eye(k, device='cuda'), Bm.T)
            res = (torch.diagonal(C) - torch.diagonal(Ln)).clamp_min(0) / lam
            row[name + '_u'] = solve((1 + float(res.mean())) * I + Ln / lam); row[name + '_d'] = solve(I + torch.diag(res) + Ln / lam)
        print(f'  k={k} ({k / N:.0%}):', {a: round(b, 4) for a, b in row.items()}, flush=True)
    if N == 2000:
        evA = torch.linalg.eigvalsh(Am); kap = float(evA[-1] / evA[0]); w = 2.0 / float(evA[-1] + evA[0]); rate = (kap - 1) / (kap + 1)
        Ys = torch.linalg.solve(Am, Xr.T).T; yv = torch.zeros_like(Xr); n = 0
        print(f'  ograniczenie: kappa = {kap:.0f}, wspolczynnik zbieznosci {rate:.5f}')
        for T in (10, 100, 300, 1000, 3000, 10000):
            while n < T:
                yv = yv + w * (Xr - yv @ Am); n += 1
            err = float((yv - Ys).norm() / Ys.norm()); print(f'    k={T}: blad wzgledny {err:.2e} | ograniczenie {rate ** T:.2e} | ACC {acc(yv @ Sm):.4f}', flush=True)
    del H, Hte, V
