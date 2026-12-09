"""PILOT (2026-11-12): czy dekorelacje (wybielanie) da sie uczyc lokalnie i ciagle? Split-CIFAR-100 T10 (kolejnosc E4.0), jedno przejscie.
Czytnik: prototypy hebbowskie (srednie klas) w przestrzeni po dekorelacji. Warianty dekorelatora:
  none          - brak (NCM)
  exact_all     - dokladne wybielanie z calych danych (gorna granica = SLDA)
  exact_task1   - dokladne wybielanie tylko z zadania 1, potem zamrozone
  local_online  - siec rekurencyjna z hamowaniem bocznym, regula anty-hebbowska dL = eta (y y^T - I), y = (I + L)^-1 x; uczona caly czas;
                  prototypy liczone w przestrzeni wejsciowej i przepuszczane przez aktualny dekorelator przy tescie ("proto_in")
                  albo akumulowane w przestrzeni wyjsciowej w chwili uczenia ("proto_out" - narazone na dryf)
  local_task1   - to samo, plastycznosc hamowania wylaczona po zadaniu 1"""
import sys, numpy as np, torch
sys.path.insert(0, '.')
from cl_bench import load, task_split
Xtr, ytr, Xte, yte = [torch.from_numpy(v).cuda() for v in load('cifar100f')]
tasks = task_split(ytr.cpu().numpy(), 10); D = 512; I = torch.eye(D, device='cuda')
nrm = lambda v: v / v.norm(dim=1, keepdim=True).clamp_min(1e-9)
def ncm(P, mu, seen):
    s = nrm(Xte @ P.T) @ nrm(mu[seen] @ P.T).T
    pred = torch.as_tensor(seen, device='cuda')[s.argmax(1)]; m = torch.isin(yte, torch.as_tensor(seen, device='cuda'))
    return float((pred[m] == yte[m]).float().mean())
def whiten(X, y):
    mu = torch.stack([X[y == c].mean(0) for c in y.unique()]); idx = torch.searchsorted(y.unique(), y)
    C = (X - mu[idx]).T @ (X - mu[idx]) / len(X); e, V = torch.linalg.eigh(C + 1e-3 * I); return V @ torch.diag(e ** -0.5) @ V.T
mu_all = torch.stack([Xtr[ytr == c].mean(0) for c in range(100)]); allc = np.concatenate(tasks)
print('none (NCM)        ', round(ncm(I, mu_all, allc), 4))
print('exact_all (SLDA)  ', round(ncm(whiten(Xtr, ytr), mu_all, allc), 4))
m1 = torch.isin(ytr, torch.as_tensor(tasks[0], device='cuda'))
print('exact_task1       ', round(ncm(whiten(Xtr[m1], ytr[m1]), mu_all, allc), 4))
for eta in (1e-3, 3e-3, 1e-2):
    for freeze in (False, True):
        g = torch.Generator(device='cuda').manual_seed(0)
        L = torch.zeros(D, D, device='cuda'); cnt = torch.zeros(100, device='cuda'); s_in = torch.zeros(100, D, device='cuda'); s_out = torch.zeros(100, D, device='cuda'); accs = []
        for t, cls in enumerate(tasks):
            idx = torch.where(torch.isin(ytr, torch.as_tensor(cls, device='cuda')))[0]; idx = idx[torch.randperm(len(idx), generator=g, device='cuda')]
            for b0 in range(0, len(idx), 32):
                b = idx[b0:b0 + 32]; x, y = Xtr[b], ytr[b]
                P = torch.linalg.inv(I + L); yv = x @ P.T
                if not (freeze and t > 0):
                    # regula lokalna: korelacja aktywnosci pary neuronow wzmacnia ich wzajemne hamowanie; na przekatnej - homeostaza wariancji.
                    # Odejmujemy srednia klasy w batchu? NIE - bez etykiet: uzywamy surowych y (calkowita kowariancja)
                    L += eta * (yv.T @ yv / len(b) - I)
                    L = 0.5 * (L + L.T)
                s_in.index_add_(0, y, x); s_out.index_add_(0, y, yv); cnt.index_add_(0, y, torch.ones(len(b), device='cuda'))
            seen = np.concatenate(tasks[:t + 1]); P = torch.linalg.inv(I + L); mu_in = s_in / cnt.clamp_min(1)[:, None]; mu_out = s_out / cnt.clamp_min(1)[:, None]
            a_in = ncm(P, mu_in, seen)
            so = nrm(Xte @ P.T) @ nrm(mu_out[seen]).T; pred = torch.as_tensor(seen, device='cuda')[so.argmax(1)]; mm = torch.isin(yte, torch.as_tensor(seen, device='cuda'))
            accs.append((a_in, float((pred[mm] == yte[mm]).float().mean())))
        print(f"local eta={eta} {'task1-only' if freeze else 'online    '}: final proto_in {accs[-1][0]:.4f} proto_out {accs[-1][1]:.4f} | po zadaniu 1: {accs[0][0]:.3f} | off-diag |corr| wyjscia: "
              f"{float(torch.corrcoef((Xte @ torch.linalg.inv(I + L).T).T).fill_diagonal_(0).abs().mean()):.3f} (wejscie {float(torch.corrcoef(Xte.T).fill_diagonal_(0).abs().mean()):.3f})", flush=True)
