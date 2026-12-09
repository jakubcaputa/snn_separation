"""PILOT eksploracyjny (2026-11-12, bez prereg): "ucz bez hamowania, odtwarzaj z hamowaniem".
Dwie reguly hebbowskie liczone na pobudzeniu x (przed hamowaniem):  dL = x x^T / lam  (synapsy hamujace miedzy jednostkami),  dS = x t^T  (czytnik).
Odtwarzanie: y = stan ustalony sieci z hamowaniem zwrotnym, y = x - L y;  wynik = S^T y.
Teza: to jest DOKLADNIE regresja grzbietowa na wszystkich dotychczasowych danych (czyli rozwiazanie typu RanPAC / ACIL), bez bufora,
niezaleznie od kolejnosci zadan. Sprawdzamy: (1) rownowaznosc liczbowa, (2) strumien Split-CIFAR-100 T10 w jednym przejsciu,
(3) co sie dzieje, gdy hamowanie jest wlaczone takze podczas uczenia (brak przelacznika trybu), (4) hamowanie przez k interneuronow (niski rzad),
(5) ile krokow dynamiki potrzeba."""
import sys, time, numpy as np, torch
sys.path.insert(0, '.')
from cl_bench import load
from run_e41 import task_split
torch.set_default_dtype(torch.float64)
Xtr, ytr, Xte, yte = [torch.from_numpy(v).cuda() for v in load('cifar100f')]
Xtr, Xte = Xtr.double(), Xte.double()
tasks = task_split(100, 10, 0)
acc = lambda S, y=yte: float((S.argmax(1) == y).float().mean())
oh = lambda y: torch.nn.functional.one_hot(y, 100).double()

def run(enc, N, lam, name):
    I = torch.eye(N, device='cuda')
    Htr, Hte = enc(Xtr), enc(Xte)
    # (1) regresja grzbietowa na calosci
    Wr = torch.linalg.solve(Htr.T @ Htr + lam * I, Htr.T @ oh(ytr)); a_ridge = acc(Hte @ Wr)
    # (2) strumien: zadania po kolei, batch 32, jedno przejscie; tryb uczenia: dL, dS z x; (3) wariant bez przelacznika: dS z y (hamowanie wlaczone)
    L = torch.zeros(N, N, device='cuda'); S = torch.zeros(N, 100, device='cuda'); S_on = torch.zeros(N, 100, device='cuda'); g = torch.Generator(device='cuda').manual_seed(0)
    per_task = []
    for t, cls in enumerate(tasks):
        idx = torch.where(torch.isin(ytr, torch.as_tensor(cls, device='cuda')))[0]; idx = idx[torch.randperm(len(idx), generator=g, device='cuda')]
        for b0 in range(0, len(idx), 512):                      # batch 512 tylko dla szybkosci pilota: sumy sa addytywne, wynik koncowy identyczny
            b = idx[b0:b0 + 512]; x = Htr[b]
            y_on = torch.linalg.solve(I + L, x.T).T            # odpowiedz z hamowaniem w chwili uczenia (dla wariantu bez przelacznika)
            S_on += y_on.T @ oh(ytr[b])
            L += x.T @ x / lam; S += x.T @ oh(ytr[b])
        seen = torch.as_tensor(np.concatenate(tasks[:t + 1]), device='cuda'); m = torch.isin(yte, seen)
        Y = torch.linalg.solve(I + L, Hte[m].T).T
        per_task.append(float((seen[(Y @ S)[:, seen].argmax(1)] == yte[m]).double().mean()))
    Yte = torch.linalg.solve(I + L, Hte.T).T
    a_stream, a_noswitch, a_noinh = acc(Yte @ S), acc(Yte @ S_on), acc(Hte @ S)
    print(f'\n== {name} (N={N}, lam={lam}) ==')
    print(f'ridge na calosci {a_ridge:.4f} | strumien: ucz bez hamowania, odtwarzaj z hamowaniem {a_stream:.4f} | max |roznica wynikow| {float((Yte @ S / lam - Hte @ Wr).abs().max()):.2e}')
    print(f'bez przelacznika trybu (czytnik uczony na y) {a_noswitch:.4f} | bez hamowania w ogole (suma hebbowska) {a_noinh:.4f} | po kolejnych zadaniach: {np.round(per_task, 3).tolist()}')
    # (4) hamowanie przez k interneuronow: L ~ V_k diag V_k^T; y = x - V_k diag(l/(1+l)) V_k^T x  (jedno przejscie w przod, bez ustalania)
    ev, V = torch.linalg.eigh(L); ev, V = ev.flip(0), V.flip(1)
    row = []
    for k in (5, 10, 20, 50, 100, 200, 500, N):
        k = min(k, N); G = ev[:k] / (1 + ev[:k]); Yk = Hte - (Hte @ V[:, :k]) * G @ V[:, :k].T; row.append((k, round(acc(Yk @ S), 4)))
    print('k interneuronow -> ACC:', row, '| najwieksza wartosc wlasna L:', f'{float(ev[0]):.1f}')
    # (5) dynamika: tau dy/dt = x - y - L y, Euler; ile krokow do ACC koncowej
    dt = 1.0 / (1.0 + float(ev[0])); y = torch.zeros_like(Hte); row = []; n = 0
    for target in (10, 100, 1000, 10000, 100000):
        while n < target:
            y = y + dt * (Hte - y - y @ L); n += 1
        row.append((target, round(acc(y @ S), 4)))
        if target >= 10000 and abs(row[-1][1] - a_stream) < 0.002: break
    print('kroki Eulera -> ACC:', row, flush=True)

run(lambda X: X, 512, 1.0, 'cechy bez ekspansji')
g = torch.Generator(device='cuda').manual_seed(0)
for N, lam in ((2000, 10.0), (5000, 100.0)):
    R = torch.randn(512, N, generator=g, device='cuda', dtype=torch.float64) / 512 ** 0.5
    run(lambda X, R=R: torch.relu(X @ R), N, lam, 'losowa ekspansja + ReLU (jak RanPAC)')
