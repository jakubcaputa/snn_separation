"""
P4 (README, „P4 — miary informacyjne”; kryteria zapisane 2026-12-18 przed symulacjami). Miary wg Birda, Cuntza i Jedlicki (2024), implementacja WŁASNA:
  I   = informacja wzajemna słów przestrzennych (5 pociągów wejściowych / 5 odpowiedzi w tym samym przedziale czasu), max po przedziałach i opóźnieniach;
  R_X, R_Y = redundancja (min po pociągach z I(x_i ; reszta)); Y_M = rzadkość · I; Y_R = (R_X − R_Y) · I, ze znakiem.
Estymator z częstości + odjęcie obciążenia: średnia z wersji z losowym przesunięciem cyklicznym (ta sama maksymalizacja).
Użycie (z experiments/): python -m calib_exvivo.p4_info --selftest | --sim --net 0 --jobs 16 | --analyze
"""
from __future__ import annotations

import argparse
import glob
import json
import os
from dataclasses import replace

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'results', 'p4b')      # results/p4: przebiegi nieważne (częstotliwość niewyrównana na tym bodźcu, README)
E1X = os.path.join(HERE, '..', 'e1_regime_map', 'results', 'matched_slice')
M_TR, SEG, N_SEG, REPS, RATE, R_IN = 5, 2.0, 30, 5, 10.0, 0.75
T = SEG * N_SEG
BINS, LAGS = (0.010, 0.020, 0.050, 0.100), (0.0, 0.005, 0.010, 0.015)
RATES, WS, N_CELLS, N_SHUF = (1.5, 3.0, 6.0), (0.0, 8.0), 20, 5


def make_stim(seed):
    """5 skorelowanych pociągów (korelacja binarna w oknach 10 ms ≈ R_IN, 10 Hz), jako N_SEG segmentów po 2 s na pociąg."""
    g = np.random.default_rng(4000 + seed)
    n, p, c = int(round(SEG / 0.010)), RATE * 0.010, np.sqrt(R_IN)
    out = []
    for _ in range(N_SEG):
        mother, jit = g.random(n) < p, 0.001 + 0.008 * g.random(n)
        for _ in range(M_TR):
            s = np.where(g.random(n) < c, mother, g.random(n) < p)
            out.append((np.flatnonzero(s) * 0.010 + jit[s]))
    return [out[i * M_TR + m] for m in range(M_TR) for i in range(N_SEG)]          # kolejność: pociąg, segment


def words(trains, b, lag=0.0):
    """trains: lista M tablic czasów [s] → słowo 0…2^M−1 w każdym przedziale."""
    n = int(np.ceil(T / b - 1e-9))
    w = np.zeros(n, np.int64)
    for m, t in enumerate(trains):
        k = np.floor((np.asarray(t) - lag) / b).astype(int)
        x = np.zeros(n, np.int64)
        x[k[(k >= 0) & (k < n)]] = 1
        w += x << m
    return w


def mi(a, b, ka, kb):
    J = np.bincount(a * kb + b, minlength=ka * kb).reshape(ka, kb) / len(a)
    px, py = J.sum(1, keepdims=True), J.sum(0, keepdims=True)
    nz = J > 0
    return float((J[nz] * np.log2(J[nz] / (px @ py)[nz])).sum())


def info(inp, out, g):
    """inp: M pociągów; out[m][r]. Zwraca I skorygowane i surowe."""
    K = 2 ** M_TR
    def best(shift):
        v = []
        for b in BINS:
            x = words(inp, b)
            for lag in LAGS:
                ys = [words([out[m][r] for m in range(M_TR)], b, lag) for r in range(len(out[0]))]
                ys = [np.roll(y, int(s * len(y))) for y, s in zip(ys, shift)]
                v.append(mi(np.tile(x, len(ys)), np.concatenate(ys), K, K) / b)    # bity/s: przedziały różnej długości porównywalne
        return max(v)
    R = len(out[0])
    raw = best([0.0] * R)
    return raw - np.mean([best(g.uniform(0.1, 0.9, R)) for _ in range(N_SHUF)]), raw


def redundancy(ens, g):
    """ens[r] = lista M pociągów w powtórzeniu r. Min po pociągach z I(x_i; reszta), bity/s, max po przedziałach, po odjęciu obciążenia."""
    def best(shuffled):
        v = []
        for b in BINS:
            X = []
            for tr in ens:
                bits = np.stack([(words(tr, b) >> m) & 1 for m in range(M_TR)])
                if shuffled:
                    bits = np.stack([np.roll(x, g.integers(len(x) // 10, 9 * len(x) // 10)) for x in bits])
                X.append(bits)
            X = np.concatenate(X, 1)
            r = []
            for i in range(M_TR):
                rest = sum(X[j] << k for k, j in enumerate(j for j in range(M_TR) if j != i))
                r.append(mi(X[i], rest, 2, 2 ** (M_TR - 1)) / b)
            v.append(min(r))
        return max(v)
    return best(False) - np.mean([best(True) for _ in range(N_SHUF)])


def corr_measures(inp, out, b=0.010):
    vec = lambda t: np.bincount(np.clip(np.floor(np.asarray(t) / b).astype(int), 0, int(T / b) - 1), minlength=int(T / b)).astype(float)
    ci = np.corrcoef([vec(t) for t in inp]); rin = ci[np.triu_indices(M_TR, 1)].mean()
    R = len(out[0]); V = np.array([vec(out[m][r]) for m in range(M_TR) for r in range(R)])
    if (V.std(1) == 0).any():
        return rin, np.nan, np.nan
    C, lab, iu = np.corrcoef(V), np.repeat(np.arange(M_TR), R), np.triu_indices(M_TR * R, 1)
    same = (lab[:, None] == lab[None, :])[iu]
    return rin, C[iu][same].mean(), C[iu][~same].mean()


def measures(inp, out, seed, r_x=None):
    g = np.random.default_rng(seed); R = len(out[0])
    I, raw = info(inp, out, g)
    rx = redundancy([inp], g) if r_x is None else r_x
    ry = redundancy([[out[m][r] for m in range(M_TR)] for r in range(R)], g)
    nin = sum(len(t) for t in inp); nout = sum(len(t) for m in out for t in m) / R
    rin, rw, rb = corr_measures(inp, out)
    return {'I': I, 'I_raw': raw, 'R_X': rx, 'R_Y': ry, 'sparsity': (nin - nout) / nin, 'Y_M': (nin - nout) / nin * I, 'Y_R': (rx - ry) * I,
            'fr': nout / M_TR / T, 'R_in': rin, 'R_w': rw, 'R_b': rb, 'sep': rin - rb, 'disc': rw - rb}


def make_stim_poisson(seed):
    """P4c: pociągi Poissona w czasie ciągłym (bez najmniejszego odstępu, jak protokoły Madara): przerzedzanie wspólnego procesu; korelacja par ≈ R_IN."""
    g = np.random.default_rng(8000 + seed); out = []
    for _ in range(N_SEG):
        mother = g.uniform(0.001, SEG - 0.001, g.poisson(RATE / R_IN * SEG))
        out += [np.sort(mother[g.random(len(mother)) < R_IN]) for _ in range(M_TR)]
    # Dwa impulsy w tym samym kroku symulacji (0.1 ms) Brian2 odrzuca — łączymy je (tylko sieć 2; pozostałe ich nie mają)
    step = lambda t: np.floor((t * 1000 + 1e-4) / 0.1).astype(int)
    out = [t[np.unique(step(t), return_index=True)[1]] for t in out]
    return [out[i * M_TR + m] for m in range(M_TR) for i in range(N_SEG)]


def join(segs):
    return np.concatenate([np.asarray(s) + i * SEG for i, s in enumerate(segs)])


def selftest():
    g = np.random.default_rng(0); st = make_stim(99); inp = [join(st[m * N_SEG:(m + 1) * N_SEG]) for m in range(M_TR)]
    mk = lambda f: [[f(m) for _ in range(REPS)] for m in range(M_TR)]
    thin = lambda p, j=0.0: mk(lambda m: np.sort((lambda s: s + 0.008 + j * g.standard_normal(len(s)))(inp[m][g.random(len(inp[m])) < p])))
    H = max((lambda w: -sum(q * np.log2(q) for q in np.bincount(w) / len(w) if q > 0))(words(inp, b)) / b for b in BINS)
    cases = {'kopia (I = entropia)': thin(1.0), 'przerzedzona 0.5': thin(0.5), 'przerzedzona 0.2': thin(0.2), 'przerzedzona 0.5 + rozrzut 20 ms': thin(0.5, 0.02),
             'niezalezna Poisson 5 Hz': mk(lambda m: np.sort(g.uniform(0, T, g.poisson(5 * T)))),
             'wspolna dla wszystkich wejsc (redundancja rosnie)': mk(lambda m: inp[0] + 0.008)}
    print(f'entropia wejscia (max po przedzialach): {H:.2f} bit/s')
    for k, o in cases.items():
        r = measures(inp, o, 1); print(f'{k:50s}', {a: round(float(r[a]), 3) for a in ('I', 'I_raw', 'R_X', 'R_Y', 'Y_M', 'Y_R', 'R_in', 'R_w', 'R_b', 'sep')})


def match_k(base, conn, stim, target, seed, jobs, tol=0.04, n_it=10, n_seg=8):
    """Bisekcja K_GC na TYM SAMYM bodźcu (8 odcinków × 5 pociągów, 1 powtórzenie); częstotliwość maleje z K."""
    from dg_core.exvivo import run_protocol
    sub = [stim[m * N_SEG + i] for m in range(M_TR) for i in range(n_seg)]
    def f(k):
        c = replace(base, K_GC=k)
        r = run_protocol(c, conn, sub, n_repeats=1, seed=100 + seed, jobs=jobs)
        return np.mean([sum(len(t) for t in x) for x in r['gc']]) / (len(sub) * SEG)
    lo, hi, best = -15.0, 35.0, None
    for _ in range(n_it):
        mid = 0.5 * (lo + hi); v = f(mid)
        if best is None or abs(v - target) < abs(best[1] - target):
            best = (mid, v)
        if abs(v - target) <= tol * target:
            break
        lo, hi = (mid, hi) if v > target else (lo, mid)
    return best


def sim(a):
    from calib_exvivo.grid_v4 import cfg_for
    from dg_core import make_connectivity
    from dg_core.exvivo import K_GC_VREST76, run_protocol
    os.makedirs(OUT, exist_ok=True)
    stim = (make_stim_poisson if a.poisson else make_stim)(a.net); inp = [join(stim[m * N_SEG:(m + 1) * N_SEG]) for m in range(M_TR)]
    rx = redundancy([inp], np.random.default_rng(a.net))
    for rate in RATES:
        for w in WS:
            fn = os.path.join(OUT, f'r{rate}_w{w}_s{a.net}.json')
            if os.path.exists(fn):
                continue
            base = cfg_for(K_GC_VREST76, 8.0, 2.5, w, False, 0.0)
            k, _ = match_k(base, make_connectivity(base, seed=a.net), stim, rate, a.net, a.jobs)
            cfg = replace(base, K_GC=k)
            run = run_protocol(cfg, make_connectivity(cfg, seed=a.net), stim, n_repeats=REPS, seed=300 + a.net, jobs=a.jobs)
            n_st = M_TR * N_SEG
            cells = [[[join([c[m * N_SEG + i + n_st * r] for i in range(N_SEG)]) for r in range(REPS)] for m in range(M_TR)] for c in run['gc']]
            fr = np.array([sum(len(t) for m in c for t in m) / (M_TR * REPS * T) for c in cells])
            g = np.random.default_rng(50 + a.net); pick = g.permutation(np.flatnonzero(fr > 0.2))[:N_CELLS]
            rows, null = [], []
            for c in pick:
                rows.append(measures(inp, cells[c], int(c), rx))
                null.append(measures(inp, [[np.sort(g.uniform(0, T, len(t))) for t in m] for m in cells[c]], int(c), rx))    # tasowanie czasów impulsów
            json.dump({'rate': rate, 'W': w, 'net': a.net, 'K_GC': k, 'fr_mean': float(fr.mean()), 'cells': rows, 'null': null}, open(fn, 'w'))
            md = lambda R, f: float(np.nanmedian([r[f] for r in R]))
            print(f'cel {rate} Hz W {w} s{a.net}: FR {fr.mean():.2f} | ' + ' '.join(f'{f} {md(rows, f):.3f}' for f in ('sep', 'disc', 'I', 'R_X', 'R_Y', 'Y_M', 'Y_R')) + f' | null sep {md(null, "sep"):.3f} I {md(null, "I"):.3f}', flush=True)


def analyze():
    D = {(d['rate'], d['W'], d['net']): d for d in (json.load(open(f)) for f in glob.glob(os.path.join(OUT, 'r*.json')))}
    md = lambda R, f: float(np.nanmedian([r[f] for r in R])); nets = sorted({k[2] for k in D}); res = {}
    for rate in RATES:
        print(f'== {rate} Hz (mediany po komórkach, średnia po sieciach); FR W0/W8:', [tuple(round(D[(rate, w, s)]['fr_mean'], 2) for w in WS) for s in nets])
        for f in ('sep', 'disc', 'R_w', 'I', 'R_X', 'R_Y', 'Y_M', 'Y_R'):
            a0, a1 = [np.array([md(D[(rate, w, s)]['cells'], f) for s in nets]) for w in WS]; d = a1 - a0
            res[f'{rate}|{f}'] = {'W0': float(a0.mean()), 'W8': float(a1.mean()), 'diff': d.tolist(), 'n_pos': int((d > 0).sum())}
            print(f'  {f:5s} W0 {a0.mean():+.3f}  W8 {a1.mean():+.3f}  zmiana {d.mean():+.3f}  rośnie w {int((d > 0).sum())}/{len(nets)}')
    ns = [(md(d['null'], 'sep') > md(d['cells'], 'sep'), md(d['null'], 'I') / max(md(d['cells'], 'I'), 1e-9)) for d in D.values()]
    bad = [(r, s) for r in RATES for s in nets if abs(D[(r, 0.0, s)]['fr_mean'] / D[(r, 8.0, s)]['fr_mean'] - 1) > 0.10]
    print('pary niewyrównane (> 10% różnicy częstotliwości):', bad)
    H = {'niewyrownane': bad, 'B1': res['1.5|sep']['n_pos'] >= 4 and res['1.5|I']['n_pos'] <= 1, 'B2': res['6.0|I']['n_pos'] >= 4, 'B3': all(x[0] for x in ns) and max(x[1] for x in ns) < 0.10,
         'null_sep_wyzsza': f'{sum(x[0] for x in ns)}/{len(ns)}', 'null_I_max_ulamek': max(x[1] for x in ns), 'n_nets': len(nets)}
    print(H); json.dump({'tests': H, 'res': res}, open(os.path.join(HERE, 'results', os.path.basename(OUT) + '_summary.json'), 'w'), indent=1, default=str)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--net', type=int, default=0); ap.add_argument('--jobs', type=int, default=16)
    for f in ('selftest', 'sim', 'analyze'): ap.add_argument('--' + f, action='store_true')
    ap.add_argument('--poisson', action='store_true', help='P4c')
    a = ap.parse_args()
    if a.poisson:
        OUT = os.path.join(HERE, 'results', 'p4c')
    selftest() if a.selftest else sim(a) if a.sim else analyze()
