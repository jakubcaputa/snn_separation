"""E6.8 (prereg.md sek. 8.16): metody uczone LOKALNIE, jedno przejscie, bez bufora, na TYCH SAMYCH cechach i tej samej ekspansji.
python run_e67_local.py --name X --tune | --name X --seed s | --analyze"""
import argparse, glob, json, os, time, numpy as np, torch
import run_e52 as E, run_e52b as B, run_e55 as R5, run_e52c as C
from run_e41 import task_split
RES = os.path.join(E.HERE, 'results', 'e68'); DEV = E.DEV; BS = 32; NS = (0, 10000)
GRID = {'delta': (0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 1.8), 'delta_mask': (0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 1.8), 'softmax': (0.01, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0), 'softmax_mask': (0.01, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0), 'proto5': (0.0,), 'proto1': (0.0,)}


def feats(name, seed, N, val=False):
    Xtr, ytr, Xte, yte = E.load('cifar100f') if name == 'cifar100f' else B.load(name)
    if val:
        p = np.random.default_rng(99).permutation(len(ytr)); nv = len(ytr) // 10; Xte, yte, Xtr, ytr = Xtr[p[:nv]], ytr[p[:nv]], Xtr[p[nv:]], ytr[p[nv:]]
    X, y, Xt, yt = [torch.from_numpy(v).to(DEV) for v in (Xtr, ytr, Xte, yte)]; f = E.encoder(X.shape[1], N, seed); return f(X).float(), y, f(Xt).float(), yt, int(max(ytr.max(), yte.max())) + 1


def stream(H, y, Ht, yt, n_cls, tasks, rule, eta, seed):
    """Zwraca dokladnosc na wszystkich klasach widzianych po kazdym zadaniu (wszystkie probki testowe tych klas)."""
    D = H.shape[1]; g = np.random.default_rng(3000 + seed); out = []; F = torch.float32; W = torch.zeros(D, n_cls, device=DEV, dtype=F); s, n = torch.zeros(D, device=DEV, dtype=F), 0; K = 5 if rule == 'proto5' else 1
    P, c = torch.zeros(n_cls, K, D, device=DEV, dtype=F), torch.zeros(n_cls, K, device=DEV, dtype=F); yc = y.cpu().numpy()
    nrm = lambda v: v / v.norm(dim=-1, keepdim=True).clamp_min(1e-9)
    for t, cl in enumerate(tasks):
        cl_t = torch.as_tensor(cl, device=DEV); idx = torch.from_numpy(g.permutation(np.flatnonzero(np.isin(yc, cl)))).to(DEV)
        if rule.startswith('proto'):
            for k in cl:                                                          # k-srednich w jednym przejsciu (najblizszy prototyp klasy)
                Z = H[idx[y[idx] == k]]
                P[k, :, :] = 0; P[k, :min(K, len(Z))] = Z[:K]; c[k, :min(K, len(Z))] = 1
                if K == 1: P[k, 0] = Z.mean(0); continue
                for z in Z[K:]:
                    j = int(((P[k] - z) ** 2).sum(1).argmin()); c[k, j] += 1; P[k, j] += (z - P[k, j]) / c[k, j]
        else:
            for b in range(0, len(idx), BS):
                i = idx[b:b + BS]; x = H[i]; s += x.sum(0); n += len(i); x = x - s / n; o = x @ W; T = torch.nn.functional.one_hot(y[i], n_cls).float(); m = torch.zeros(n_cls, device=DEV, dtype=F)
                m[cl_t] = 1
                if not rule.endswith('mask'): m[torch.as_tensor(np.concatenate(tasks[:t + 1]), device=DEV)] = 1
                e = (T - (torch.softmax(o.masked_fill(m == 0, -1e9), 1) if rule.startswith('softmax') else o)) * m
                W += eta * x.T @ e / (x ** 2).sum(1).mean() / len(i)
        seen = torch.as_tensor(np.concatenate(tasks[:t + 1]), device=DEV); q = torch.isin(yt, seen); Z = Ht[q]
        if rule.startswith('proto'):
            mu = (P[seen] * c[seen][..., None]).sum((0, 1)) / c[seen].sum() if K == 5 else 0.0
            sc = torch.stack([(nrm(Z - mu) @ nrm(P[seen, j] - mu).T).masked_fill(c[seen, j] == 0, -9) for j in range(K)]).amax(0)
        else: sc = ((Z - s / n) @ W)[:, seen]
        out.append(float((seen[sc.argmax(1)] == yt[q]).double().mean()))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--name'); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--tune', action='store_true'); ap.add_argument('--analyze', action='store_true'); a = ap.parse_args(); os.makedirs(RES, exist_ok=True); t0 = time.time()
    if a.analyze:
        for f in sorted(glob.glob(RES + '/hp_*.json')):
            nm = os.path.basename(f)[3:-5]; R = [json.load(open(g)) for g in sorted(glob.glob(f'{RES}/{nm}_s*.json'))]
            if not R: continue
            ours = [r for r in json.load(open(f'results/e52c/{nm}.json'))['runs'] if r['N'] == 10000]; o = np.mean([r['ACC'] for r in ours]); v = {k: np.mean([r[k][-1] for r in R]) for k in R[0]}; b = max(v, key=v.get)
            print(f'{nm:26s} n={len(R)} obwod {o:.3f} (A-sr {np.mean([r["abar"] for r in ours]):.3f}) | najlepsza lokalna {b} {v[b]:.3f} | przewaga {o - v[b]:+.3f} | ' + ' '.join(f'{k} {x:.3f}' for k, x in v.items()))
        return
    hp = f'{RES}/hp_{a.name}.json'
    if a.tune:
        h = {}
        for N in NS:
            H, y, Hv, yv, nc = feats(a.name, 99, N, val=True); tasks = task_split(nc, 10, 0)
            for r, gr in GRID.items():
                v = {e: float(np.mean(stream(H, y, Hv, yv, nc, tasks, r, e, 99))) for e in gr}; h[f'N{N}_{r}'] = {'eta': max(v, key=v.get), 'val': v}; print(a.name, N, r, h[f'N{N}_{r}'], f'{time.time() - t0:.0f}s', flush=True)
        json.dump(h, open(hp, 'w')); return
    fn = f'{RES}/{a.name}_s{a.seed}.json'
    if os.path.exists(fn): return
    h = json.load(open(hp)); out = {}
    for N in NS:
        H, y, Ht, yt, nc = feats(a.name, a.seed, N); tasks = task_split(nc, 10, a.seed)
        for r in GRID: out[f'N{N}_{r}'] = stream(H, y, Ht, yt, nc, tasks, r, h[f'N{N}_{r}']['eta'], a.seed)
    json.dump(out, open(fn, 'w')); print(a.name, a.seed, {k: round(v[-1], 3) for k, v in out.items()}, f'{time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
