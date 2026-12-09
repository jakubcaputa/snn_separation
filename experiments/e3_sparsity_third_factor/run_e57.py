"""E5.7 (prereg.md sek. 8.13). --part e2e: uczenie z impulsow Poissona + odtwarzanie siecia impulsowa; --part bound: ograniczenie bledu po k krokach.
Wyjscie: results/e57/{part}_{name}_N{N}_s{seed}.json"""
import argparse, json, os, time, torch
import run_e52 as E, run_e52b as B, run_e53 as R3, run_e54 as S, run_e55 as R5
RES = os.path.join(E.HERE, 'results', 'e57'); DEV = E.DEV; NBAR = 10.0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--part', choices=['e2e', 'bound'], required=True)
    ap.add_argument('--name', default='cifar100f'); ap.add_argument('--N', type=int, default=10000); ap.add_argument('--seed', type=int, default=0); a = ap.parse_args()
    os.makedirs(RES, exist_ok=True); t0 = time.time(); N = a.N
    Xtr, ytr, Xte, yte = E.load('cifar100f') if a.name == 'cifar100f' else B.load(a.name)
    n_cls = int(ytr.max()) + 1
    X, y, Xt, yt = [torch.from_numpy(v).to(DEV) for v in (Xtr, ytr, Xte, yte)]
    enc = E.encoder(X.shape[1], N, a.seed); H, Ht = enc(X), enc(Xt)
    r = {}
    if a.part == 'e2e':
        assert N == 10000
        lam = R5.lam_for(a.name); acc = lambda pred: float((pred == yt).double().mean())
        c = json.load(open(os.path.join(E.HERE, 'results', 'e53', 'hparams.json')))['cifar100f']['c']
        Am, Sm, mu = S.learn(H, y, n_cls, lam, True)
        r.update(lam=lam, c=c, analog_exact=acc((torch.linalg.solve(Am, (Ht - mu).T).T @ Sm).argmax(1))); del Am, Sm
        g = torch.Generator(device=DEV).manual_seed(57000 + a.seed); gam = NBAR / float(H.mean())
        for i in range(0, len(H), 5000): H[i:i + 5000] = torch.poisson(H[i:i + 5000] * gam, generator=g) / gam      # H := dane uczace z impulsow
        Hts = torch.poisson(Ht * gam, generator=g) / gam
        Am, Sm, mu = S.learn(H, y, n_cls, lam, True)
        for tag, Xr in (('spk', Hts - mu), ('ana', Ht - mu)):
            r[f'enc_exact_{tag}'] = acc((torch.linalg.solve(Am, Xr.T).T @ Sm).argmax(1))
            sp, pm = R3.spike_local(Am, Sm, Xr, H, mu, c, a.seed, (1000, 3000))
            r.update({f'e2e_{tag}_T{T}': acc(pred) for T, (pred, _) in sp.items()})
            r.update({f'spikes_per_unit_{tag}_T{T}': nsp / N for T, (_, nsp) in sp.items()})
    else:
        lam = R3.lam_for(N); Ht, yt = Ht[:2000], yt[:2000]; acc = lambda Sc: float((Sc.argmax(1) == yt).double().mean())
        Am, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = Ht - mu
        ev = torch.linalg.eigvalsh(Am); kap = float(ev[-1] / ev[0]); w = 2.0 / float(ev[-1] + ev[0]); rate = (kap - 1) / (kap + 1)
        Ys = torch.linalg.solve(Am, Xr.T).T
        r.update(lam=lam, kappa=kap, rate=rate, mu_min=float(ev[0]), exact=acc(Ys @ Sm))
        A32, X32, yv, n = Am.float(), Xr.float(), torch.zeros_like(Xr, dtype=torch.float32), 0
        for T in (10, 100, 300, 1000, 3000):
            while n < T:
                yv = yv + w * (X32 - yv @ A32); n += 1
            d = yv.double() - Ys
            r[f'k{T}'] = {'err': float(d.norm() / Ys.norm()), 'err_max': float((d.norm(dim=1) / Ys.norm(dim=1)).max()), 'bound': rate ** T, 'acc': acc(yv.double() @ Sm)}
    print(a.part, a.name, N, a.seed, r, f'{time.time() - t0:.0f}s', flush=True)
    json.dump({'part': a.part, 'name': a.name, 'N': N, 'seed': a.seed, 'results': r}, open(os.path.join(RES, f'{a.part}_{a.name}_N{N}_s{a.seed}.json'), 'w'))


if __name__ == '__main__':
    main()
