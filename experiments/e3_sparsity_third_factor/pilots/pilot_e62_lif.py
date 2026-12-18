"""PILOT eksploracyjny (2026-12-18, bez prereg; cifar100f, walidacja 2000 obrazow, ziarno 99). Odtwarzanie siecia LIF:
dekodowana odpowiedz zanika, y <- (1-a) y + impulsy; V = x - A y  =>  V_{t+1} = (1-a) V_t + a x - A*impulsy, czyli neuron LIF o stalej
czasowej 1/a krokow ze stalym pradem a*x i hamowaniem bocznym. Wynik = srednia S^T y z drugiej polowy okna. Regula strzelania lokalna p_i = c/r_i (E5.3: c=4, q=0.1).
Zaburzenia: opoznienie hamowania od innych jednostek o d krokow, szum wag (mnozny, niesymetryczny), kwantyzacja L do b bitow."""
import sys, json, numpy as np, torch
sys.path.insert(0, '.')
import run_e52 as E, run_e53 as R3, run_e54 as S


def lif_recall(Am, Sm, Xr, sig, q, p, T, seed, leak=0.0, delay=0, chunk=2000):
    A32, S32, d = Am.float(), Sm.float(), torch.diagonal(Am).float(); dq = q * sig.float(); thr = dq * d / 2; g = torch.Generator(device=E.DEV).manual_seed(11000 + seed)
    pred, nsp = [], 0.0
    for c0 in range(0, len(Xr), chunk):
        x = Xr[c0:c0 + chunk].float(); y = torch.zeros_like(x); o = torch.zeros(len(x), S32.shape[1], device=E.DEV); buf = [y] * (delay + 1)
        for k in range(T):
            yd = buf[0]; V = x - yd @ A32 - (y - yd) * d if delay else x - y @ A32          # wlasny reset natychmiast, hamowanie od innych z opoznieniem
            f = (V.abs() > thr) & (torch.rand(V.shape, generator=g, device=E.DEV) < p)
            y = (1 - leak) * y + f * torch.sign(V) * dq; nsp += float(f.sum())
            if delay: buf = buf[1:] + [y]
            if k >= T // 2: o += y @ S32
        pred.append(o.argmax(1))
    return torch.cat(pred), nsp / len(Xr) / Xr.shape[1]


def perturb(Am, noise=0.0, bits=0, seed=0):
    L = Am - torch.eye(len(Am), device=E.DEV); g = torch.Generator(device=E.DEV).manual_seed(seed)
    if noise: L = L * (1 + noise * torch.randn(L.shape, generator=g, device=E.DEV))
    if bits:
        dg = torch.diagonal(L).clone(); off = L - torch.diag(dg); m = off.abs().max(); s = m / (2 ** (bits - 1) - 1); L = torch.round(off / s) * s + torch.diag(dg)
    return L + torch.eye(len(Am), device=E.DEV)


if __name__ == '__main__':
    class A: dataset = 'cifar100f'
    (X, y, Xte, yte), n_cls, _ = E.setup(A, val=True); Xte, yte = Xte[:2000], yte[:2000]
    for N in (2000, 10000):
        lam = R3.lam_for(N); enc = E.encoder(X.shape[1], N, 99); H = enc(X); Am, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = enc(Xte) - mu
        sig = torch.linalg.solve(Am, (H[:5000] - mu).T).T.std(0).clamp_min(1e-9); acc = lambda pr: round(float((pr == yte).double().mean()), 4)
        print(f'\n== N={N} dokladne', acc((torch.linalg.solve(Am, Xr.T).T @ Sm).argmax(1)), flush=True)
        def go(tag, M, T=3000, **kw):
            pr, ns = lif_recall(M, Sm, Xr, sig, 0.1, (4.0 / R3.local_r(M)).clamp(max=1).float(), T, 99, **kw); print(f'  {tag}: ACC {acc(pr)} | impulsy/jednostke {ns:.1f}', flush=True)
        for leak in (0.0, 1e-4, 1e-3, 1e-2): go(f'przeciek {leak}', Am, leak=leak)
        for dl in (1, 2, 5): go(f'przeciek 1e-3, opoznienie {dl}', Am, leak=1e-3, delay=dl)
        for nz in (0.05, 0.1, 0.2):
            M = perturb(Am, noise=nz); print('   dokladne z szumem', nz, acc((torch.linalg.solve(M.T, Xr.T).T @ Sm).argmax(1))); go(f'przeciek 1e-3, szum wag {nz}', M, leak=1e-3)
        for b in (8, 6, 4):
            M = perturb(Am, bits=b); ev = torch.linalg.eigvalsh(M)[0]; print(f'   {b} bitow: min wartosc wlasna {float(ev):.3f}, dokladne', acc((torch.linalg.solve(M, Xr.T).T @ Sm).argmax(1))); go(f'przeciek 1e-3, {b} bitow', M, leak=1e-3)
        del H
