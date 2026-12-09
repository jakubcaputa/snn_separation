"""PILOT eksploracyjny (2026-11-13, bez prereg): skala sieci impulsowej. Dlaczego N = 10 000 nie dziala z p = 0.05 i co skaluje p.
Walidacja (ziarno 99, 2000 obrazow). Mierzymy rho = najwieksza wartosc wlasna D^-1/2 (I+L) D^-1/2 (sila sprzezenia miedzy jednostkami)
i ACC sieci impulsowej dla p = c / rho oraz dla stalych p."""
import sys, time, torch
sys.path.insert(0, '.')
import run_e52 as E, run_e54 as S
class A: dataset = 'cifar100f'
(X, y, Xte, yte), n_cls, _ = E.setup(A, val=True)
Xte, yte = Xte[:2000], yte[:2000]
acc = lambda pred: float((pred == yte).double().mean())
for N in (2000, 5000, 10000):
    enc = E.encoder(X.shape[1], N, 99); H, Hte = enc(X), enc(Xte)
    for lam in (10.0, 100.0, 1000.0):
        Am, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = Hte - mu
        d = torch.diagonal(Am); v = torch.randn(N, device='cuda')
        for _ in range(60):                                   # iteracja potegowa
            v = (Am @ (v / d.sqrt())) / d.sqrt(); rho = float(v.norm()); v = v / rho
        ex = acc((torch.linalg.solve(Am, Xr.T).T @ Sm).argmax(1))
        sig = torch.linalg.solve(Am, (H[:5000] - mu).T).T.std(0).clamp_min(1e-9)
        print(f'\n== N={N} lam={lam}: dokladne {ex:.4f} rho={rho:.1f}', flush=True)
        for q in (0.1, 0.3):
            for label, p in [(f'c={c}', min(1.0, c / rho)) for c in (0.5, 1.0, 2.0)] + [('p=0.05', 0.05)]:
                t0 = time.time(); r = S.spike_recall(Am, Sm, Xr, sig, q, p, 99, steps=(100, 300, 1000, 3000))
                print(f'  q={q} {label} (p={p:.4f}): ' + ' '.join(f'T{T}: {acc(pred):.4f} ({nsp / N:.0f}/jedn.)' for T, (pred, nsp) in r.items()), f'{time.time() - t0:.0f}s', flush=True)
    del H, Hte
