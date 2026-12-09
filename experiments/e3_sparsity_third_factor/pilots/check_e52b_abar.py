"""Sprawdzenie eksploracyjne po E5.2b (2026-11-13): dlaczego Ā < ACC końcowej przy N = 10 000 (cifar100_resnet50)?
Hipoteza: λ strojone na całym zbiorze jest za małe we wczesnych zadaniach, gdy liczba przykładów ≈ N (podwójny spadek)."""
import sys, numpy as np, torch
sys.path.insert(0, '.')
import run_e52 as E, run_e52b as B
from run_e41 import task_split
Xtr, ytr, Xte, yte = B.load('cifar100_resnet50'); tasks = task_split(100, 10, 0)
Xa, ya, Xt, yt = [torch.from_numpy(v).to(E.DEV) for v in (Xtr, ytr, Xte, yte)]
enc = E.encoder(Xa.shape[1], 10000, 0); H, Ht = enc(Xa), enc(Xt)
for lam in (0.01, 100.0, 1000.0, 10000.0, 100000.0):
    r, _ = E.run_xx(H, ya, Ht, yt, tasks, 100, lam, 0)
    A = np.array(r['acc']); per = [float(np.nanmean(A[t, :t + 1])) for t in range(10)]
    print(f'lam={lam}: ACC koncowa {r["ACC"]:.4f} | Ā {np.mean(per):.4f} | po zadaniach {np.round(per, 3).tolist()}', flush=True)
