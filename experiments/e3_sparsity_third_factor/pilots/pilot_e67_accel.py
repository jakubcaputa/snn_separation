"""PILOT eksploracyjny (2026-12-19, bez prereg; cifar100f, walidacja 2000 obrazow, ziarno 99). Przyspieszone odtwarzanie: druga zmienna lokalna (bezwladnosc, Polyak).
  y <- y + w (x - A y^) + b (y - y_poprz);  bezwladnosc: w = 4/(sqrt(mu1)+sqrt(mu0))^2, b = ((sqrt(k)-1)/(sqrt(k)+1))^2, blad ~ ((sqrt(k)-1)/(sqrt(k)+1))^k.
Wersja impulsowa (sigma-delta): jednostka ma stan analogowy y_i i wysyla impuls +-d_i, gdy |y_i - y^_i| > d_i/2 (najwyzej jeden na krok); sasiedzi widza tylko y^ (sume impulsow).
mu0 = 1 (dolne ograniczenie z konstrukcji A = I + L, nie trzeba mierzyc) albo dokladne; mu1 z iteracji potegowej (20 krokow) * 1.05. Odczyt: ostatni stan y^."""
import sys, numpy as np, torch
sys.path.insert(0, '.')
import run_e52 as E, run_e53 as R3, run_e54 as S
class A_: dataset = 'cifar100f'
(X, y, Xte, yte), n_cls, _ = E.setup(A_, val=True); Xte, yte = Xte[:2000], yte[:2000]; Ts = (30, 100, 200, 300, 1000)
acc = lambda Sc: float((torch.nan_to_num(Sc).argmax(1) == yte).double().mean())


def power(M, n=20):
    v = torch.randn(len(M), device=M.device, dtype=M.dtype, generator=torch.Generator(device=M.device).manual_seed(0))
    for _ in range(n): v = M @ v; l = v.norm(); v = v / l
    return float(l)


def recall(M, Sm, Xr, w, b, q=None, spikes_max=1, Ts=Ts):
    """q=None: analogowo; q = wektor kwantow: sigma-delta. Zwraca {T: (ACC, impulsy/jednostke, blad?)}"""
    M32, S32, x = M.float(), Sm.float(), Xr.float(); v = torch.zeros_like(x); vp = v; h = v; ns = 0.0; out = {}
    for k in range(1, max(Ts) + 1):
        v, vp = v + w * (x - h @ M32) + b * (v - vp), v
        if q is None: h = v
        else:
            n = torch.round((v - h) / q).clamp(-spikes_max, spikes_max); h = h + n * q; ns += float(n.abs().sum())
        if k in Ts: out[k] = (acc(h @ S32), ns / x.numel(), h)
    return out


for N in (2000, 10000):
    lam = R3.lam_for(N); enc = E.encoder(X.shape[1], N, 99); H = enc(X); Am, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = enc(Xte) - mu
    ev = torch.linalg.eigvalsh(Am); m0, m1 = float(ev[0]), float(ev[-1]); Ys = torch.linalg.solve(Am, Xr.T).T; base = acc(Ys @ Sm); m1h = 1.05 * power(Am); loc = (H[:5000] - mu).std(0).float() / torch.diagonal(Am).float(); sig = torch.linalg.solve(Am, (H[:5000] - mu).T).T.std(0).float(); del H
    print(f'\n== N={N} dokladne {base:.4f} | mu {m0:.2f}..{m1:.0f} (potegowa x1.05: {m1h:.0f}) | sigma/lokalna mediana {float((sig / loc).median()):.2f}', flush=True)
    r0, r1 = m0 ** .5, m1 ** .5
    cfg = {'zwykla (Richardson)': (2 / (m1 + m0), 0.0), 'bezwladnosc, dokladne mu': (4 / (r1 + r0) ** 2, ((r1 - r0) / (r1 + r0)) ** 2)}
    for g in (1.0, 10.0, 100.0):
        a, c = g ** .5, m1h ** .5; cfg[f'bezwladnosc, mu0={g:.0f}, mu1 potegowa'] = (4 / (a + c) ** 2, ((c - a) / (c + a)) ** 2)
    for nm, (w, b) in cfg.items():
        r = recall(Am, Sm, Xr, w, b); print(f'{nm:40s} b={b:.3f} | ' + ' | '.join(f'T{T} {r[T][0]:.4f} blad {float((r[T][2].double() - Ys).norm() / Ys.norm()):.2e}' for T in Ts), flush=True)
    for nm in ('zwykla (Richardson)', 'bezwladnosc, mu0=10, mu1 potegowa', 'bezwladnosc, mu0=100, mu1 potegowa'):
        w, b = cfg[nm]
        for qn, qv in [(f'q={f}*sigma', f * sig) for f in (0.1, 0.3, 1.0)] + [(f'q={f}*lokalna', f * loc) for f in (0.3, 1.0, 3.0)]:
            r = recall(Am, Sm, Xr, w, b, q=qv.clamp_min(1e-9)); print(f'  impulsy {nm[:24]:24s} {qn:14s} | ' + ' | '.join(f'T{T} {r[T][0]:.4f} ({r[T][1]:.1f})' for T in Ts), flush=True)
    g = torch.Generator(device=E.DEV).manual_seed(5); I = torch.eye(N, device=E.DEV); M = I + (Am - I) * (1 + 0.1 * torch.randn(N, N, generator=g, device=E.DEV))
    for nm in ('zwykla (Richardson)', 'bezwladnosc, mu0=10, mu1 potegowa', 'bezwladnosc, mu0=100, mu1 potegowa'):
        r = recall(M, Sm, Xr, *cfg[nm]); print(f'  szum wag 10% {nm:36s} | ' + ' | '.join(f'T{T} {r[T][0]:.4f}' for T in Ts), flush=True)
