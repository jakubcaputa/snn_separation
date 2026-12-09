"""E5.6 (prereg.md sek. 8.12): interneurony o wagach wejsciowych uczonych hebbowsko (przyblizenie Nystroma), bez rozkladu na skladowe glowne.
python run_e56.py --N 10000 --seed 0"""
import argparse, json, os, sys, numpy as np, torch
sys.path.insert(0, '.')
import run_e52 as E, run_e54 as S, run_e53 as R3
from cl_bench import task_split
RES = 'results/e56'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--N', type=int, required=True); ap.add_argument('--seed', type=int, default=0); a = ap.parse_args()
    os.makedirs(RES, exist_ok=True)
    class A: dataset = 'cifar100f'
    (X, y, Xte, yte), n_cls, nt = E.setup(A, val=False)
    N, lam = a.N, R3.lam_for(a.N); enc = E.encoder(X.shape[1], N, a.seed); H, Hte = enc(X), enc(Xte)
    Am, Sm, mu = S.learn(H, y, n_cls, lam, True); Xr = Hte - mu; I = torch.eye(N, device=H.device); C = (Am - I) * lam
    acc = lambda Sc: float((Sc.argmax(1) == yte).double().mean())
    solve = lambda M: acc(torch.linalg.solve(M, Xr.T).T @ Sm)
    # statystyki pierwszego zadania (do wag wejsciowych interneuronow w wariancie power1)
    t1 = torch.as_tensor(task_split(y.cpu().numpy(), nt)[0], device=y.device); m1 = torch.isin(y, t1); H1 = H[m1] - H[m1].mean(0); C1 = H1.T @ H1
    r = {'lam': lam, 'full': solve(Am), 'n_task1': int(m1.sum())}
    ev, V = torch.linalg.eigh(C); ev, V = ev.flip(0), V.flip(1); g = torch.Generator(device=H.device).manual_seed(a.seed)
    for k in (N // 10, N // 5):
        rest = float(ev[k:].mean()) / lam
        r[f'pca_k{k}'] = solve((1 + rest) * I + (V[:, :k] * (ev[:k] / lam - rest)) @ V[:, :k].T)
        Wg = torch.randn(N, k, generator=g, device=H.device, dtype=H.dtype)
        nrm = lambda M: M / M.norm(dim=0, keepdim=True)
        for name, W in (('gauss', Wg), ('power', nrm(C @ Wg)), ('power1', nrm(C1 @ Wg))):
            Bm = C @ W; K = W.T @ Bm; K = 0.5 * (K + K.T)
            Ln = Bm @ torch.linalg.solve(K + 1e-8 * torch.trace(K) / k * torch.eye(k, device=H.device), Bm.T)
            res = (torch.diagonal(C) - torch.diagonal(Ln)).clamp_min(0) / lam
            r[f'{name}_k{k}'] = solve((1 + float(res.mean())) * I + Ln / lam)
        print(k, {q: round(v, 4) for q, v in r.items()}, flush=True)
    json.dump({'N': N, 'seed': a.seed, 'results': r}, open(os.path.join(RES, f'N{N}_s{a.seed}.json'), 'w'))


if __name__ == '__main__':
    main()
