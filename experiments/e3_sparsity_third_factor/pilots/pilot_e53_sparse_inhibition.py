"""PILOT eksploracyjny (2026-11-13, bez prereg): hamowanie przez mniej synaps i lokalne oszacowanie sily sprzezenia.
cifar100f, walidacja (ziarno 99, 2000 obrazow), lam = 100, z odejmowaniem sredniej jednostki. Warianty macierzy hamowania:
  full        : kazdy z kazdym (dokladne)
  block-G     : hamowanie tylko wewnatrz G losowych grup jednostek (domeny lokalne); N^2/G synaps
  topm-m      : kazda jednostka zachowuje m najsilniejszych synaps hamujacych (symetrycznie)
  lowrank-k   : k interneuronow (k glownych skladowych) + jednakowe wzmocnienie wlasne dla reszty widma
  diag        : tylko wzmocnienie wlasne (brak hamowania miedzy jednostkami)
Dodatkowo: rho (globalne) a lokalna suma wag hamujacych jednostki (ograniczenie Gerszgorina)."""
import sys, numpy as np, torch
sys.path.insert(0, '.')
import run_e52 as E, run_e54 as S
class A: dataset = 'cifar100f'
(X, y, Xte, yte), n_cls, _ = E.setup(A, val=True); Xte, yte = Xte[:2000], yte[:2000]
acc = lambda Sc: float((Sc.argmax(1) == yte).double().mean())
for N in (2000, 10000):
    enc = E.encoder(X.shape[1], N, 99); H, Hte = enc(X), enc(Xte)
    Am, Sm, mu = S.learn(H, y, n_cls, 100.0, True); Xr = Hte - mu; I = torch.eye(N, device='cuda'); L = Am - I
    solve = lambda M: acc(torch.linalg.solve(M, Xr.T).T @ Sm)
    d = torch.diagonal(Am); An = Am / torch.sqrt(d[:, None] * d[None, :]); rs = An.abs().sum(1)
    print(f'\n== N={N}: full {solve(Am):.4f} | rho {S.rho_of(Am):.1f} | lokalna suma wag (Gerszgorin): max {float(rs.max()):.1f} srednia {float(rs.mean()):.1f} min {float(rs.min()):.1f}', flush=True)
    print(f'  diag: {solve(torch.diag(d)):.4f}', flush=True)
    g = torch.Generator(device='cuda').manual_seed(0); perm = torch.randperm(N, generator=g, device='cuda')
    for G in (2, 5, 10, 20, 50):
        grp = torch.empty(N, dtype=torch.long, device='cuda'); grp[perm] = torch.arange(N, device='cuda') % G
        M = I + L * (grp[:, None] == grp[None, :])
        print(f'  block-{G} (gestosc {1 / G:.3f}): {solve(M):.4f}', flush=True)
    Lo = L - torch.diag(torch.diagonal(L))
    for m in (N // 2, N // 5, N // 10, N // 20, N // 50):
        th = Lo.abs().topk(m, 1).values[:, -1:]; keep = Lo.abs() >= th; keep = keep | keep.T
        M = I + torch.diag(torch.diagonal(L)) + Lo * keep; ev = torch.linalg.eigvalsh(M)[0]
        print(f'  topm-{m} (gestosc {float(keep.double().mean()):.3f}): {solve(M):.4f} | min wart. wlasna {float(ev):.2f}', flush=True)
    ev, V = torch.linalg.eigh(L); ev, V = ev.flip(0), V.flip(1)
    for k in (20, 50, 100, 200, 500, 1000):
        if k >= N: continue
        rest = float(ev[k:].mean()); M = (1 + rest) * I + (V[:, :k] * (ev[:k] - rest)) @ V[:, :k].T
        print(f'  lowrank-{k} + jednakowe wzmocnienie: {solve(M):.4f}', flush=True)
    del H, Hte
