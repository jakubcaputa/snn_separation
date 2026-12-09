"""PILOT (2026-11-12): metody analityczne / prototypowe na cechach cifar100f (ResNet-18 ImageNet) - punkt odniesienia.
Wszystkie akumuluja statystyki (srednie klas, macierz Grama), wiec wynik koncowy class-IL nie zalezy od kolejnosci zadan."""
import sys, time, numpy as np, torch
sys.path.insert(0, '.')
from cl_bench import load
Xtr, ytr, Xte, yte = [torch.from_numpy(v).cuda() for v in load('cifar100f')]
g = torch.Generator(device='cuda').manual_seed(0)
p = torch.randperm(len(ytr), generator=g, device='cuda'); nv = 5000; va, tr = p[:nv], p[nv:]
Y = lambda y: torch.nn.functional.one_hot(y, 100).float()
acc = lambda S, y: float((S.argmax(1) == y).float().mean())

def ridge(Htr, ytr_, Hva, yva, Hte, lams=(1e-2, 1e-1, 1, 10, 1e2, 1e3, 1e4, 1e5)):
    G = Htr.T @ Htr; S = Htr.T @ Y(ytr_); I = torch.eye(G.shape[0], device='cuda'); best = (-1, None)
    for lam in lams:
        W = torch.linalg.solve(G + lam * I, S); a = acc(Hva @ W, yva)
        if a > best[0]: best = (a, lam)
    return best[1]

def ridge_full(H, y, Hte, lam):
    G = H.T @ H; W = torch.linalg.solve(G + lam * torch.eye(G.shape[0], device='cuda'), H.T @ Y(y)); return Hte @ W

def report(name, fn):
    t0 = time.time(); lam = ridge(fn(Xtr[tr]), ytr[tr], fn(Xtr[va]), ytr[va], None)
    a = acc(ridge_full(fn(Xtr), ytr, fn(Xte), lam), yte); print(f'{name:38s} ACC {a:.4f} (lambda {lam}) {time.time() - t0:.0f}s', flush=True)

mu = torch.stack([Xtr[ytr == c].mean(0) for c in range(100)])
print(f"{'NCM (euklides)':38s} ACC {acc(-torch.cdist(Xte, mu), yte):.4f}")
n = lambda v: v / v.norm(dim=1, keepdim=True)
print(f"{'NCM (kosinus)':38s} ACC {acc(n(Xte) @ n(mu).T, yte):.4f}")
Xc = Xtr - mu[ytr]; C = Xc.T @ Xc / len(Xtr)
for sh in (1e-2, 1e-1, 1.0):
    P = torch.linalg.inv((1 - sh) * C + sh * torch.eye(512, device='cuda') * C.diag().mean() if sh < 1 else C + torch.eye(512, device='cuda') * 1e-4)
    W = mu @ P; b = -0.5 * (W * mu).sum(1)
    print(f"{'SLDA (wspolna kowariancja), shrink ' + str(sh):38s} ACC {acc(Xte @ W.T + b, yte):.4f}")
report('ridge na cechach (512)', lambda X: X)
for m in (2000, 5000, 10000):
    R = torch.randn(512, m, generator=g, device='cuda') / 512 ** 0.5
    report(f'RanPAC-like: RP {m} + ReLU + ridge', lambda X, R=R: torch.relu(X @ R))
m = 10000
Wf = torch.zeros(512, m, device='cuda')
for j in range(m):
    ix = torch.randperm(512, generator=g, device='cuda')[:300]; Wf[ix, j] = torch.randn(300, generator=g, device='cuda')
Wf /= 300 ** 0.5
def topk(H, k):
    v, i = H.abs().topk(k, 1); return torch.zeros_like(H).scatter_(1, i, H.gather(1, i))
for k in (100, 500, 1000, 3000):
    report(f'Fly-CL-like: sparse RP 10000, top-{k} + ridge', lambda X, k=k: topk(X @ Wf, k))
# prototypy hebbowskie na rzadkim kodzie binarnym (FlyModel): bez odwracania macierzy
for k in (100, 500, 1000, 3000):
    B = lambda X: torch.zeros(len(X), m, device='cuda').scatter_(1, (X @ Wf).topk(k, 1).indices, 1.0)
    Htr = B(Xtr); proto = torch.stack([Htr[ytr == c].mean(0) for c in range(100)]); Hte = B(Xte)
    print(f"{'FlyModel-like: top-' + str(k) + ' binarne, prototypy':38s} ACC suma {acc(Hte @ proto.T, yte):.4f} kosinus {acc(n(Hte) @ n(proto).T, yte):.4f} wycentrowane {acc(n(Hte - Htr.mean(0)) @ n(proto - Htr.mean(0)).T, yte):.4f}", flush=True)
