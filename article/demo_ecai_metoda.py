"""
demo_ecai_metoda.py — metoda z artykułu ECAI na małym przykładzie, w trzech rysunkach.

Uruchomienie (ok. pół minuty, tylko numpy i matplotlib):
    python article/demo_ecai_metoda.py
Wynik: article/demo_ecai/1_uczenie.png, 2_odtwarzanie.png, 3_impulsy.png (poza gitem; odtwarza je ten skrypt)
oraz opis krok po kroku w terminalu.

Przykład: 4 klasy w kształcie ramion spirali na płaszczyźnie, przychodzą w dwóch zadaniach (klasy 0–1, potem 2–3).
Warstwa: N = 400 jednostek, stała losowa ekspansja z ReLU (jak w artykule, tylko mniejsza). Wszystko inne jak w artykule:
  uczenie    — hamowanie wyłączone; dwie reguły Hebba: L += x xᵀ/λ, S += x tᵀ (x = pobudzenie minus średnia),
  odtwarzanie — hamowanie włączone; warstwa ustala się w y* = (I + L)⁻¹ x, wyjście Sᵀ y* = λ · predykcja regresji grzbietowej,
  przyspieszenie — każda jednostka pamięta swój poprzedni stan (Theorem 1),
  impulsy stopniowane — jednostka wysyła komunikat tylko, gdy jej stan zmienił się o więcej niż pół kwantu.
"""
from __future__ import annotations

import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                    # noqa: E402
import numpy as np                                                 # noqa: E402
from matplotlib.colors import ListedColormap                       # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'demo_ecai')
C, N, LAM = 4, 400, 30.0          # λ dobrane tak, by κ ≈ 8000, jak dla CIFAR-100 z ResNet-18 w artykule
COL = ['#0072B2', '#D55E00', '#009E73', '#CC79A7']
TASKS = [(0, 1), (2, 3)]
rng = np.random.default_rng(0)
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10})


def say(*a):
    print(*a, flush=True)


# ── dane i ekspansja ───────────────────────────────────────────────────────────
def spiral(n_per, noise=0.05):
    X, y = [], []
    for c in range(C):
        t = rng.uniform(0.12, 1.0, n_per)
        a = 2 * np.pi * c / C + 3.0 * t
        X.append(np.c_[t * np.cos(a), t * np.sin(a)] + noise * rng.standard_normal((n_per, 2)))
        y.append(np.full(n_per, c))
    return np.vstack(X), np.concatenate(y)


Xtr, ytr = spiral(300)
Xte, yte = spiral(150)
Wp, bp = rng.standard_normal((2, N)) * 3.0, rng.uniform(-2.5, 2.5, N)
enc = lambda X: np.maximum(X @ Wp + bp, 0.0)                       # stała losowa ekspansja, ReLU
Htr, Hte = enc(Xtr), enc(Xte)
GRID = np.linspace(-1.25, 1.25, 160)
GX, GY = np.meshgrid(GRID, GRID)
Hgrid = enc(np.c_[GX.ravel(), GY.ravel()])


# ── obwód: dwie reguły Hebba, hamowanie wyłączone podczas uczenia ──────────────
class Circuit:
    """Przechowuje tylko sumy, jak synapsy: Σxxᵀ (przyszłe hamowanie), Σx t ᵀ (wyjście), Σx i liczniki.
    W artykule jednostki odejmują bieżącą średnią i poprawiają sumy członem rzędu 1; tu trzymamy sumy surowe
    i odejmujemy średnią przy odczycie, co daje dokładnie to samo."""

    def __init__(self):
        self.G, self.sx, self.n = np.zeros((N, N)), np.zeros(N), 0
        self.Sx, self.nc = np.zeros((N, C)), np.zeros(C)

    def learn(self, h, c):                                         # jedna próbka, bez bufora
        self.G += np.outer(h, h); self.sx += h; self.n += 1
        self.Sx[:, c] += h; self.nc[c] += 1

    def weights(self):
        mu = self.sx / self.n
        L = (self.G - self.n * np.outer(mu, mu)) / LAM               # ΔL = x xᵀ / λ na pobudzeniu bez średniej
        S = self.Sx - np.outer(mu, self.nc)                         # ΔS = x tᵀ
        return np.eye(N) + L, S, mu                                 # A = I + L


def train(order, seed):
    r, cc = np.random.default_rng(seed), Circuit()
    for task in order:
        idx = np.flatnonzero(np.isin(ytr, task)); r.shuffle(idx)
        for i in idx:
            cc.learn(Htr[i], ytr[i])
    return cc


acc = lambda out, y, cls=None: float(((out[:, list(cls)] if cls else out).argmax(1) == (np.searchsorted(cls, y) if cls else y)).mean())


def seen(t):
    cls = sorted(c for tk in TASKS[:t + 1] for c in tk)
    m = np.isin(yte, cls)
    return cls, m


# ── 1. uczenie ─────────────────────────────────────────────────────────────────
def part1():
    say('\n=== 1. UCZENIE: dwie reguły Hebba, bez bufora ===')
    res = {'proto': [], 'delta': [], 'circuit': []}
    cc, Wd, r = Circuit(), np.zeros((N, C)), np.random.default_rng(1)
    for t, task in enumerate(TASKS):
        idx = np.flatnonzero(np.isin(ytr, task)); r.shuffle(idx)
        for i in idx:
            h = Htr[i]; cc.learn(h, ytr[i])
            tgt = np.eye(C)[ytr[i]]
            Wd += 0.5 * np.outer(h, tgt - h @ Wd) / (h @ h)          # reguła delta po kolei, bez ochrony
        A, S, mu = cc.weights()
        cls, m = seen(t)
        proto = cc.Sx / np.maximum(cc.nc, 1)                         # prototypy = średnie kodów klas
        dist = ((Hte[m, None, :] - proto.T[None]) ** 2).sum(-1)
        res['proto'].append(acc(-dist, yte[m], cls))
        res['delta'].append(acc(Hte[m] @ Wd, yte[m], cls))
        res['circuit'].append(acc((Hte[m] - mu) @ np.linalg.solve(A, S), yte[m], cls))
        say(f'po zadaniu {t + 1} (klasy {cls}): prototypy {res["proto"][-1]:.2f}, reguła delta {res["delta"][-1]:.2f}, obwód {res["circuit"][-1]:.2f}')

    # równoważność z regresją grzbietową
    Xc = Htr - mu
    W_ridge = np.linalg.solve(Xc.T @ Xc + LAM * np.eye(N), Xc.T @ np.eye(C)[ytr])
    o_c, o_r = (Hte - mu) @ np.linalg.solve(A, S), LAM * (Hte - mu) @ W_ridge
    say(f'Proposition 1: wyjście obwodu = λ · regresja grzbietowa; największa różnica {np.abs(o_c - o_r).max():.1e} '
        f'(przy wartościach do {np.abs(o_r).max():.2g})')
    A2, S2, _ = train(TASKS[::-1], seed=7).weights()
    say(f'Kolejność zadań odwrócona, próbki przetasowane: największa różnica w L {np.abs(A2 - A).max():.1e}, w S {np.abs(S2 - S).max():.1e}')

    # dekorelacja
    ys = np.linalg.solve(A, (Htr - mu).T).T
    act = np.argsort(-Htr.std(0))[:30]
    cx, cy = np.corrcoef((Htr - mu)[:, act].T), np.corrcoef(ys[:, act].T)
    iu = np.triu_indices(len(act), 1)
    say(f'Wagi L: {100 * ((A - np.eye(N))[np.ix_(act, act)] > 0).mean():.0f}% dodatnich (hamowanie między jednostkami, które odpalały razem); '
        'ujemne to pobudzenie między jednostkami, które odpalały na przemian.')
    say(f'Dekorelacja: średnia |korelacja| między jednostkami w pobudzeniu x {np.abs(cx[iu]).mean():.2f}, po ustaleniu się y* {np.abs(cy[iu]).mean():.2f}')

    fig, ax = plt.subplots(2, 3, figsize=(13, 8.2))
    a = ax[0, 0]
    for c in range(C):
        m = ytr == c
        a.scatter(*Xtr[m].T, s=5, color=COL[c], marker='o' if c < 2 else '^', label=f'klasa {c} (zadanie {1 if c < 2 else 2})')
    a.set(title='(a) Dane: 4 klasy, dwa zadania po kolei', aspect='equal', xticks=[], yticks=[]); a.legend(fontsize=7, loc='lower right', markerscale=2, framealpha=0.9)
    cmap = ListedColormap(COL)
    proto = cc.Sx / cc.nc
    for a, out, name, key in ((ax[0, 1], -((Hgrid[:, None, :] - proto.T[None]) ** 2).sum(-1), 'prototypy', 'proto'),
                              (ax[0, 2], Hgrid @ Wd, 'reguła delta, po kolei', 'delta'),
                              (ax[1, 0], (Hgrid - mu) @ np.linalg.solve(A, S), 'obwód (= regresja grzbietowa)', 'circuit')):
        a.contourf(GX, GY, out.argmax(1).reshape(GX.shape), levels=np.arange(-0.5, C), cmap=cmap, alpha=0.35)
        for c in range(C):
            a.scatter(*Xte[yte == c].T, s=3, color=COL[c])
        a.set(title=f'({"bcd"[["proto", "delta", "circuit"].index(key)]}) {name}\ndokładność po zad. 1: {res[key][0]:.2f}, po zad. 2: {res[key][1]:.2f}',
              aspect='equal', xticks=[], yticks=[])
    a = ax[1, 1]
    Lsub = (A - np.eye(N))[np.ix_(act, act)]
    v = np.abs(Lsub).max()
    im = a.imshow(Lsub, cmap='PuOr', vmin=-v, vmax=v); plt.colorbar(im, ax=a, fraction=0.046)
    a.set(title='(e) Wagi L (30 jednostek). Fioletowe: odpalały razem,\nwięc się hamują; pomarańczowe: na przemian, więc się pobudzają',
          xlabel='jednostka', ylabel='jednostka')
    a = ax[1, 2]
    b = np.linspace(-1, 1, 41)
    a.hist(cx[iu], b, color='0.6', alpha=0.8, label=f'pobudzenie x (średnio |r| = {np.abs(cx[iu]).mean():.2f})')
    a.hist(cy[iu], b, color='#D55E00', alpha=0.7, label=f'po hamowaniu y* (|r| = {np.abs(cy[iu]).mean():.2f})')
    a.set(title='(f) Dekorelacja: korelacje par jednostek', xlabel='korelacja między dwiema jednostkami', ylabel='liczba par'); a.legend(fontsize=7)
    fig.suptitle('Uczenie: dwie reguły Hebba dają wynik regresji grzbietowej na wszystkich danych, bez bufora i bez zapominania', fontsize=11)
    fig.tight_layout(); fig.savefig(f'{OUT}/1_uczenie.png', dpi=130); plt.close(fig)
    return A, S, mu


# ── 2. odtwarzanie ─────────────────────────────────────────────────────────────
def run(A, x, T, mode, mu_hat, q=None):
    """Generator kolejnych kroków odtwarzania: zwraca (z_k, h_k, komunikat_k); h i komunikat tylko dla 'graded'."""
    z = zp = h = np.zeros_like(x)
    if mode == 'plain':                                             # z_{k+1} = z_k + ω (x − A z_k)
        w = 2.0 / (1.0 + mu_hat)
        for _ in range(T):
            z = z + w * (x - z @ A)
            yield z, None, None
        return
    s = np.sqrt(mu_hat); w, b = 4 / (s + 1) ** 2, ((s - 1) / (s + 1)) ** 2       # ω = (1−ρ)², β = ρ²
    for k in range(1, T + 1):
        drive = x - (h if mode == 'graded' else z) @ A              # inni widzą tylko to, co zostało wysłane
        z, zp = z + (w / (1 + b) if k == 1 else w) * drive + b * (z - zp), z
        m = None
        if mode == 'graded':
            m = np.round((z - h) / q); h = h + m * q
        yield z, h, m


def part2(A, S, mu):
    say('\n=== 2. ODTWARZANIE: hamowanie ustala stan warstwy ===')
    ev = np.linalg.eigvalsh(A)
    v = np.ones(N)
    for _ in range(20):
        v = A @ v; lam_v = np.linalg.norm(v); v /= lam_v
    mu_hat = 1.05 * lam_v
    say(f'Widmo A = I + L: najmniejsza wartość własna {ev.min():.3f} (z budowy ≥ 1: przeciek), największa {ev.max():.0f}; '
        f'κ = {ev.max() / ev.min():.0f}. Iteracja potęgowa (20 kroków) × 1.05 daje μ = {mu_hat:.0f}.')
    sel = np.random.default_rng(3).choice(len(Hte), 300, replace=False)
    x = Hte[sel] - mu; y = yte[sel]
    ystar = np.linalg.solve(A, x.T).T
    T, TP = 300, 3000
    rel = lambda z: np.linalg.norm(z - ystar, axis=-1) / np.linalg.norm(ystar, axis=-1)
    ep, ac_p = map(np.array, zip(*[(np.median(rel(z)), acc(z @ S, y)) for z, _, _ in run(A, x, TP, 'plain', mu_hat)]))
    ra, ac_a = map(np.array, zip(*[(rel(z), acc(z @ S, y)) for z, _, _ in run(A, x, T, 'acc', mu_hat)]))
    ea = np.median(ra, axis=1)
    ks = np.arange(1, TP + 1)
    rho = (np.sqrt(mu_hat) - 1) / (np.sqrt(mu_hat) + 1)
    bound_a = rho ** ks[:T] * (1 + ks[:T] * (1 - rho ** 2) / (1 + rho ** 2))
    bound_p = ((mu_hat - 1) / (mu_hat + 1)) ** ks
    worst = ra.max(1) / bound_a
    say(f'Theorem 1: błąd ≤ ρ^k (1 + k(1−ρ²)/(1+ρ²)), ρ = {rho:.3f}; największy stosunek błąd/ograniczenie w krokach 1–{T}: {worst.max():.3f} (≤ 1)')
    for k in (30, 100):
        say(f'  po {k} krokach: błąd stanu zwykłe {ep[k - 1]:.3f}, przyspieszone {ea[k - 1]:.4f}')
    say(f'Kroki na e-krotny spadek błędu: zwykłe ≈ μ/2 = {mu_hat / 2:.0f}, przyspieszone ≈ √μ/2 = {np.sqrt(mu_hat) / 2:.1f}')
    ex = acc(ystar @ S, y)
    say(f'Dokładność: rozwiązanie dokładne {ex:.3f}; po 30 krokach zwykłe {ac_p[29]:.3f}, przyspieszone {ac_a[29]:.3f}; '
        f'po 100: {ac_p[99]:.3f} i {ac_a[99]:.3f}')

    fig, ax = plt.subplots(2, 2, figsize=(11.5, 8.6))
    # (a) dolina: macierz 2×2 o tym samym typie widma
    a = ax[0, 0]
    th = 0.5; R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    A2 = R @ np.diag([1.0, 150.0]) @ R.T; x2 = A2 @ np.array([2.0, 1.0])
    g = np.linspace(-0.7, 3.2, 200); P, Q = np.meshgrid(g, g); Zg = np.stack([P, Q], -1)
    f = 0.5 * np.einsum('...i,ij,...j', Zg, A2, Zg) - Zg @ x2
    a.contour(P, Q, f, levels=np.quantile(f, np.linspace(0.005, 0.6, 14)), colors='0.75', linewidths=0.7)
    for mode, col, lab in (('plain', '#0072B2', 'zwykłe hamowanie'), ('acc', '#D55E00', 'z pamięcią poprzedniego stanu')):
        tr = np.vstack([[0, 0]] + [z[0] for z, _, _ in run(A2, x2[None], 25, mode, 150.0)])
        a.plot(*tr.T, '-o', color=col, ms=2.5, lw=1.2, label=f'{lab}: po 25 krokach błąd {np.linalg.norm(tr[-1] - [2, 1]) / np.sqrt(5):.2f}')
    a.plot(2, 1, '*', color='k', ms=12, label='y* = A⁻¹x')
    a.set(title='(a) Intuicja na 2 jednostkach: długa, płaska dolina\n(kulka bez bezwładności pełznie, z bezwładnością się rozpędza)',
          xlabel='stan jednostki 1', ylabel='stan jednostki 2', aspect='equal'); a.legend(fontsize=7, loc='upper left')
    a = ax[0, 1]
    a.hist(ev, bins=np.geomspace(0.9, ev.max() * 1.2, 50), color='#7F7F7F')
    a.set_xscale('log'); a.set_yscale('log')
    a.axvline(1, color='#009E73', lw=2, label='dolna granica = 1, znana z budowy\n(przeciek + hamowanie ≥ 0)')
    a.axvline(mu_hat, color='#D55E00', lw=2, label=f'górna: μ = {mu_hat:.0f} z iteracji potęgowej\n(jedna liczba na warstwę)')
    a.set(title=f'(b) Widmo A = I + L: κ ≈ {ev.max():.0f}', xlabel='wartość własna', ylabel='liczba'); a.legend(fontsize=7)
    a = ax[1, 0]
    a.loglog(ks, ep, color='#0072B2', label='zwykłe hamowanie'); a.loglog(ks, bound_p, ':', color='#0072B2', label='jego ograniczenie')
    a.loglog(ks[:T], ea, color='#D55E00', label='z pamięcią poprzedniego stanu'); a.loglog(ks[:T], bound_a, ':', color='#D55E00', label='Theorem 1')
    a.set(ylim=(1e-4, 2), title='(c) Błąd stanu warstwy (mediana po próbkach testowych)', xlabel='krok odtwarzania', ylabel='‖z_k − y*‖ / ‖y*‖'); a.legend(fontsize=7)
    a = ax[1, 1]
    a.semilogx(ks, ac_p, color='#0072B2', label='zwykłe hamowanie'); a.semilogx(ks[:T], ac_a, color='#D55E00', label='z pamięcią poprzedniego stanu')
    a.axhline(ex, color='k', ls='--', lw=0.8, label=f'rozwiązanie dokładne ({ex:.3f})')
    a.set(title='(d) Dokładność: dochodzi szybciej niż stan', xlabel='krok odtwarzania', ylabel='dokładność', ylim=(max(0.0, ac_p.min() - 0.05), 1.0)); a.legend(fontsize=7)
    fig.suptitle('Odtwarzanie: pamięć poprzedniego stanu skraca ustalanie z ~κ do ~√κ kroków', fontsize=11)
    fig.tight_layout(); fig.savefig(f'{OUT}/2_odtwarzanie.png', dpi=130); plt.close(fig)
    return x, y, ystar, mu_hat, ex, ac_a


# ── 3. impulsy stopniowane ─────────────────────────────────────────────────────
def part3(A, S, mu, x, y, ystar, mu_hat, ex, ac_a):
    say('\n=== 3. IMPULSY STOPNIOWANE: komunikat tylko przy zmianie stanu ===')
    q = 0.01 * (Htr - mu).std(0) / np.diag(A)                       # kwant z wielkości dostępnych jednostce
    q[q == 0] = 1.0                                                 # jednostki, które nigdy nie odpalają (ReLU), i tak milczą
    T = 100
    i = 0
    alive = np.flatnonzero((Htr - mu).std(0) > 0)
    cnt = sum((m[i] != 0).astype(int) for _, _, m in run(A, x[:1], T, 'graded', mu_hat, q=q))   # komunikaty jednostek dla próbki i
    u = int(alive[np.argsort(cnt[alive])[len(alive) // 2]])         # jednostka o typowej (medianowej) liczbie komunikatów
    us = np.sort(np.random.default_rng(5).choice(alive, 40, replace=False))
    outs, Zu, Hu, Mu, Mus, nnz, bits = [], [], [], [], [], 0, []
    for z, h, m in run(A, x, T, 'graded', mu_hat, q=q):
        outs.append(h @ S); Zu.append(z[i, u]); Hu.append(h[i, u]); Mu.append(m[i, u]); Mus.append(m[i, us])
        nz = m != 0; nnz += nz.sum(); bits.append(np.log2(np.abs(m[nz])) + 2)    # bity: wartość bezwzględna + znak
    outs, Mus, bits = np.array(outs), np.array(Mus), np.concatenate(bits)
    read = lambda T_: outs[T_ - T_ // 3:T_].mean(0)                  # odczyt: średnia z ostatniej 1/3 kroków
    ag = {t: acc(read(t), y) for t in (30, 50, 100)}
    per_unit = nnz / (len(x) * N)
    say(f'Kwant q_i = 0.01 · std(x_i) / A_ii. W 100 krokach: średnio {per_unit:.0f} komunikatów na jednostkę i próbkę, '
        f'jednostka milczy w {100 * (1 - per_unit / T):.0f}% kroków, komunikat ma do {bits.max():.0f} bitów (mediana {np.median(bits):.0f}).')
    say(f'Dokładność z impulsami: po 30 krokach {ag[30]:.3f}, po 50 {ag[50]:.3f}, po 100 {ag[100]:.3f}; dokładne {ex:.3f}')

    fig, ax = plt.subplots(1, 3, figsize=(14, 4.2), gridspec_kw={'width_ratios': [1.2, 1.4, 1]})
    a = ax[0]
    k = np.arange(1, T + 1)
    a.plot(k, Zu, color='0.55', lw=1, label='stan wewnętrzny z_k')
    a.step(k, Hu, where='post', color='#D55E00', lw=1.4, label='to, co widzą inni (suma komunikatów)')
    a.axhline(ystar[i, u], color='k', ls='--', lw=0.8, label='y* (cel)')
    a.margins(y=0.15)
    mk = np.flatnonzero(np.array(Mu))
    a.plot(k[mk], np.full(len(mk), a.get_ylim()[0]), '|', color='#D55E00', ms=10, label=f'komunikaty ({len(mk)} w {T} krokach)')
    a.set(title='(a) Typowa jednostka: wysyła tylko zmiany większe niż pół kwantu', xlabel='krok', ylabel='stan'); a.legend(fontsize=7)
    a = ax[1]
    kk, uu = np.nonzero(Mus)
    mv = Mus[kk, uu]
    a.scatter(kk + 1, uu, s=np.clip(np.abs(mv), 1, 60) * 3, c=np.where(mv > 0, '#D55E00', '#0072B2'), lw=0)
    a.set(title='(b) 40 losowych jednostek: komunikaty (wielkość = liczba kwantów,\npomarańczowe +, niebieskie −; puste miejsca to cisza)', xlabel='krok', ylabel='jednostka', xlim=(0, T + 1))
    a = ax[2]
    a.plot(np.arange(1, 301), ac_a, color='0.55', label='przyspieszone, stany dokładne')
    tt = np.arange(6, T + 1, 3)
    a.plot(tt, [acc(read(t), y) for t in tt], color='#D55E00', label='przyspieszone, impulsy stopniowane')
    a.axhline(ex, color='k', ls='--', lw=0.8, label='rozwiązanie dokładne')
    a.set(xlim=(0, T), title='(c) Dokładność z impulsami', xlabel='krok', ylabel='dokładność', ylim=(max(0.0, ex - 0.25), 1.0)); a.legend(fontsize=7, loc='lower right')
    fig.suptitle('Impulsy stopniowane: kilka bitów na komunikat, cisza w części kroków, ta sama dokładność po 100 krokach', fontsize=11)
    fig.tight_layout(); fig.savefig(f'{OUT}/3_impulsy.png', dpi=130); plt.close(fig)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    say(f'Przykład: {C} klasy na płaszczyźnie, dwa zadania, N = {N} jednostek, λ = {LAM}.')
    A, S, mu = part1()
    x, y, ystar, mu_hat, ex, ac_a = part2(A, S, mu)
    part3(A, S, mu, x, y, ystar, mu_hat, ex, ac_a)
    say(f'\nRysunki: {OUT}/1_uczenie.png, 2_odtwarzanie.png, 3_impulsy.png')
    say('Czego ten przykład nie pokazuje: skali (10 000 jednostek, prawdziwe zbiory), kosztu (zysk to czas, nie liczba operacji),\n'
        'wrażliwości na szum wag. To jest w artykule: tabela 1, rysunek 2, Limitations, dodatek F.')
