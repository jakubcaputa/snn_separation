"""PILOT eksploracyjny (2026-12-19; jak pilot_e67). Bezwladnosc + komunikacja impulsowa, ktora nadaza za stanem:
(a) impulsy stopniowane: zdarzenie, gdy |y_i - y^_i| > q_i/2, niesie wielokrotnosc kwantu (Loihi 2: graded spikes); liczymy zdarzenia;
(b) jak (a), prog malejacy z czasem q_k = q * max(r^k, dol) (duze kwanty na poczatku, drobne na koncu);
(c) impulsy +-1 wysylane z prawdopodobienstwem p."""
import sys, numpy as np, torch
sys.path.insert(0, '.')
import run_e52 as E, run_e53 as R3, run_e54 as S
class A_: dataset = 'cifar100f'
(X, y, Xte, yte), n_cls, _ = E.setup(A_, val=True); Xte, yte = Xte[:2000], yte[:2000]; Ts = (30, 50, 100, 150, 200, 300)
acc = lambda Sc: float((torch.nan_to_num(Sc).argmax(1) == yte).double().mean())
for N in (2000, 10000):
    lam = R3.lam_for(N); enc = E.encoder(X.shape[1], N, 99); H = enc(X); Am, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = enc(Xte) - mu; loc = ((H[:5000] - mu).std(0) / torch.diagonal(Am)).float(); del H
    v = torch.ones(N, device=E.DEV)
    for _ in range(20): v = Am @ v; l = v.norm(); v = v / l
    c = (1.05 * float(l)) ** .5; w, b = 4 / (1 + c) ** 2, ((c - 1) / (c + 1)) ** 2; M, S32, x = Am.float(), Sm.float(), Xr.float(); del Am
    print(f'\n== N={N} dokladne {acc(torch.linalg.solve(M.double(), Xr.T).T @ Sm):.4f} w={w:.2e} b={b:.3f}', flush=True)
    def go(tag, q, r=1.0, floor=1.0, nmax=1e9, p=1.0, beta=b, om=w):
        g = torch.Generator(device=E.DEV).manual_seed(1); z = torch.zeros_like(x); zp = z; h = z; ev = 0.0; o = []
        for k in range(1, max(Ts) + 1):
            z, zp = z + om * (x - h @ M) + beta * (z - zp), z; qk = q * loc * max(r ** k, floor); n = torch.round((z - h) / qk).clamp(-nmax, nmax)
            if p < 1: n = n * (torch.rand(n.shape, generator=g, device=E.DEV) < p)
            h = h + n * qk; ev += float((n != 0).sum())
            if k in Ts: o.append(f'T{k} {acc(h @ S32):.4f} ({ev / x.numel():.1f})')
        print(f'  {tag:46s} ' + ' | '.join(o), flush=True)
    for q in (0.03, 0.1, 0.3, 1.0, 3.0): go(f'(a) stopniowane q={q}', q)
    for q, r in ((3.0, 0.97), (10.0, 0.97), (10.0, 0.95), (3.0, 0.95)): go(f'(b) malejacy prog q={q} r={r} dol 0.1/q', q, r, 0.1 / q)
    for q, p in ((1.0, 0.1), (1.0, 0.3), (3.0, 0.1)): go(f'(c) +-1, p={p}, q={q}', q, nmax=1, p=p)
    c10 = 10 ** .5; go('(a) q=0.3, mu0=10', 0.3, beta=((c - c10) / (c + c10)) ** 2, om=4 / (c + c10) ** 2); go('(a) q=0.3 bez bezwladnosci', 0.3, beta=0.0, om=2 / (c * c + 1))
