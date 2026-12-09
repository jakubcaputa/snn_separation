"""PILOT eksploracyjny (2026-11-13, bez prereg): czy odtwarzanie y = (I + L)^-1 x da sie policzyc dynamika sieci w rozsadnym czasie.
L, S z calego zbioru uczacego (wariant xx z E5.2), test: 2000 obrazow. Warianty:
  rate         : tau dy/dt = x - y - L y (Euler, krok 1/lmax)
  rate_gain    : to samo ze wzmocnieniem jednostki 1/(1 + L_ii) (normalizacja wlasna; iteracja Jacobiego z tlumieniem)
  spike        : siec impulsowa: kazda jednostka = para neuronow integrate-and-fire (+/-); impuls zmienia y_i o kwant d_i i hamuje pozostale przez L;
                 neuron strzela, gdy impuls zmniejsza energie (|V_i| > d_i (1 + L_ii) / 2), asynchronicznie z prawd. p na krok
Dodatkowo: 'centered' = jednostki odejmuja wlasna srednia aktywnosc (prog homeostatyczny) przed uczeniem i odtwarzaniem."""
import sys, time, numpy as np, torch
sys.path.insert(0, '.')
import run_e52 as E
class A: dataset = 'cifar100f'
(X, y, Xte, yte), n_cls, nt = E.setup(A)
sub = torch.arange(2000, device='cuda'); yt = yte[sub]
acc = lambda Sc: float((Sc.argmax(1) == yt).double().mean())
for N in (0, 2000):
    enc = E.encoder(X.shape[1], N, 0); H, Hte = enc(X), enc(Xte)[sub]
    for centered in (False, True):
        mu = H.mean(0) if centered else 0.0
        Hc, Htc = H - mu, Hte - mu
        C = Hc.T @ Hc; S = torch.zeros(Hc.shape[1], n_cls, device='cuda').index_add_(1, y, Hc.T)
        for lam in (100.0, 1000.0):
            n = Hc.shape[1]; I = torch.eye(n, device='cuda'); L = C / lam; Am = I + L
            Y = torch.linalg.solve(Am, Htc.T).T; a_exact = acc(Y @ S)
            ev = torch.linalg.eigvalsh(Am); d = torch.diagonal(Am); evg = torch.linalg.eigvalsh(Am / torch.sqrt(d[:, None] * d[None, :]))
            print(f'\n== N={N} centered={centered} lam={lam}: dokladne ACC {a_exact:.4f} | cond(I+L) {float(ev[-1] / ev[0]):.0f} | z normalizacja wzmocnienia {float(evg[-1] / evg[0]):.0f}', flush=True)
            A32, x32, S32, d32 = Am.float(), Htc.float(), S.float(), d.float()
            for name, pre, lmax, lmin in (('rate', torch.ones_like(d32), float(ev[-1]), float(ev[0])), ('rate_gain', 1.0 / d32, float(evg[-1]), float(evg[0]))):
                yv = torch.zeros_like(x32); k = 0; row = []; w = 2.0 / (lmax + lmin)
                for target in (10, 30, 100, 300, 1000, 3000):
                    while k < target:
                        yv = yv + w * pre * (x32 - yv @ A32); k += 1
                    row.append((target, round(acc((yv @ S32).double()), 4)))
                print(f'  {name:10s} kroki -> ACC {row}', flush=True)
            sig = Y.std(0).float().clamp_min(1e-9)                    # typowa amplituda odpowiedzi jednostki (punkt pracy)
            for q in (0.5, 0.2):
                for p in (0.02, 0.1):
                    g = torch.Generator(device='cuda').manual_seed(0)
                    dq = q * sig; thr = dq * d32 / 2; yv = torch.zeros_like(x32); nsp = torch.zeros(len(x32), device='cuda'); k = 0; row = []
                    for target in (30, 100, 300, 1000, 3000):
                        while k < target:
                            V = x32 - yv @ A32
                            fire = (V.abs() > thr) & (torch.rand(V.shape, generator=g, device='cuda') < p)
                            yv = yv + fire * torch.sign(V) * dq; nsp += fire.sum(1); k += 1
                        row.append((target, round(acc((yv @ S32).double()), 4), int(nsp.mean())))
                    print(f'  spike q={q} p={p}: (kroki, ACC, impulsy/obraz) {row}', flush=True)
    del H, Hte
