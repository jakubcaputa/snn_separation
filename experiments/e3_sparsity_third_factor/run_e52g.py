"""E5.2g (prereg.md, dopisek do sek. 8.6): uzupelnienie E5.2c do 10 ziaren projekcji na cifar100f przy N = 5000 i 10 000 (ziarna 5-9), lam z E5.2c bez zmian.
Wynik nie zalezy od kolejnosci klas, wiec 10 ziaren = '20 przebiegow' z E5.2. Wyjscie: results/e52c/cifar100f_seeds5_9.json"""
import json, os, numpy as np, torch
import run_e52 as E, run_e52c as C
from run_e41 import task_split
Xtr, ytr, Xte, yte = E.load('cifar100f'); n_cls = int(ytr.max()) + 1; tasks = task_split(n_cls, 10, 0)
Xa, ya, Xt, yt = [torch.from_numpy(x).to(E.DEV) for x in (Xtr, ytr, Xte, yte)]
old = json.load(open(os.path.join(C.RES, 'cifar100f.json'))); out = []
for N in (5000, 10000):
    lam = next(r['lam'] for r in old['runs'] if r['N'] == N)
    for seed in range(5, 10):
        ef = E.encoder(Xa.shape[1], N, seed); H, Ht = ef(Xa), ef(Xt)
        r, _ = E.run_xx(H, ya, Ht, yt, tasks, n_cls, lam, seed); pt = C.per_task(r['acc'], yte, tasks)
        out.append({'N': N, 'seed': seed, 'lam': lam, 'ACC': pt[-1], 'abar': float(np.mean(pt)), 'per_task': pt}); print(N, seed, round(pt[-1], 4), flush=True); del H, Ht
json.dump(out, open(os.path.join(C.RES, 'cifar100f_seeds5_9.json'), 'w'), indent=1)
