"""Krzywe do rys. 2 artykulu ECAI (opisowe, bez hipotez; ustawienia jak E6.7h i E5.3/E5.5): dokladnosc i blad stanu wobec liczby krokow.
python run_e67_curves.py --name cifar100f|shd_counts --seed s -> results/e67c/"""
import argparse, json, os, time, numpy as np, torch
import run_e52 as E, run_e52b as B, run_e53 as R3, run_e54 as S, run_e55 as R5
RES = os.path.join(E.HERE, 'results', 'e67c'); DEV = E.DEV; N = 10000; TS = (3, 5, 10, 20, 30, 50, 100, 200, 300); TB = (30, 100, 300, 1000, 3000)
ap = argparse.ArgumentParser(); ap.add_argument('--name', required=True); ap.add_argument('--seed', type=int, default=0); a = ap.parse_args(); os.makedirs(RES, exist_ok=True); fn = f'{RES}/{a.name}_s{a.seed}.json'
if not os.path.exists(fn):
    t0 = time.time(); Xtr, ytr, Xte, yte = E.load('cifar100f') if a.name == 'cifar100f' else B.load(a.name); n_cls = int(ytr.max()) + 1
    X, y, Xt, yt = [torch.from_numpy(v).to(DEV) for v in (Xtr, ytr, Xte, yte)]; enc = E.encoder(X.shape[1], N, a.seed); H = enc(X); A, Sm, mu = S.learn(H, y, n_cls, R5.lam_for(a.name), True); Xr = enc(Xt) - mu
    q = (0.01 * (H[:5000] - mu).std(0) / torch.diagonal(A)).float(); sc = lambda o: float((torch.nan_to_num(o).argmax(1) == yt).double().mean()); Ys = torch.linalg.solve(A, Xr.T).T; nY = Ys.norm()
    v = torch.ones(N, device=DEV)
    for _ in range(20): v = A @ v; l = v.norm(); v = v / l
    m1 = 1.05 * float(l); c = m1 ** .5; rho = (c - 1) / (c + 1); M, S32, x = A.float(), Sm.float(), Xr.float(); r = {'exact': sc(Ys @ Sm), 'mu1_hat': m1, 'TS': TS, 'TB': TB}
    for tag, w, b, gr in (('plain', 2 / (1 + m1), 0.0, False), ('mom', (1 - rho) ** 2, rho ** 2, False), ('graded', (1 - rho) ** 2, rho ** 2, True)):
        z = torch.zeros_like(x); zp = z; h = z; cs = [torch.zeros(len(x), n_cls, device=DEV, dtype=torch.float32)]; err, ev, evT = [], 0.0, []
        for k in range(1, max(TS) + 1):
            z, zp = z + (w / (1 + b) if k == 1 and b else w) * (x - h @ M) + b * (z - zp), z
            if gr: n = torch.round((z - h) / q); h = h + n * q; ev += float((n != 0).sum()) / x.numel()
            else: h = z
            cs.append(cs[-1] + h @ S32); err.append(float((z.double() - Ys).norm() / nY)); evT.append(ev)
        r[tag] = {'acc': [sc(cs[T] - cs[T - max(T // 3, 1)]) for T in TS], 'err': err, 'events': [evT[T - 1] for T in TS]}; del cs
    z = torch.zeros_like(x); rr = x.clone(); d = rr.clone(); g = (rr ** 2).sum(1); err, ac = [], []                     # gradienty sprzezone (odniesienie; iloczyny skalarne po calej warstwie)
    for k in range(1, max(TS) + 1):
        Ad = d @ M; al = g / (d * Ad).sum(1).clamp_min(1e-30); z = z + al[:, None] * d; rr = rr - al[:, None] * Ad; g2 = (rr ** 2).sum(1); d = rr + (g2 / g.clamp_min(1e-30))[:, None] * d; g = g2; err.append(float((z.double() - Ys).norm() / nY))
        if k in TS: ac.append(sc(z @ S32))
    r['cg'] = {'acc': ac, 'err': err}
    hp = json.load(open(os.path.join(E.HERE, 'results', 'e53', 'hparams.json')))['cifar100f']['c']; sp, _ = R3.spike_local(A, Sm, Xr, H, mu, hp, a.seed, TB)
    r['binary'] = {'acc': [float((sp[T][0] == yt).double().mean()) for T in TB], 'events': [sp[T][1] / N for T in TB]}
    json.dump(r, open(fn, 'w')); print(a.name, a.seed, {k: (r[k]['acc'] if isinstance(r[k], dict) else r[k]) for k in r}, f'{time.time() - t0:.0f}s', flush=True)
