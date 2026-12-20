"""Rachunek bez danych: najlepsze możliwe tempo zbieżności odtwarzania A z = x, widmo A w [1, mu],
dla trzech postaci członu drugiego rzędu. Do porównania z Casco-Rodriguez i in. (arXiv 2611.29888).
  own      z+ = M z + w x + b (z - z_prev)              nasza postać: komórka pamięta własny stan
  nesterov z+ = M (z + b (z - z_prev)) + w x            pochodna na wejściu, bez opóźnienia
  delayed  z+ = M (z + b (z_prev - z_prev2)) + w x      pochodna na wejściu, opóźniona o krok (ich równ. 16)
M = I - w A. Tempo = największy moduł pierwiastka wielomianu charakterystycznego po widmie; minimalizacja po (w, b).
python analyze_momentum_forms.py"""
import numpy as np


def rate(w, b, a, kind):
    m = 1 - w * a; n = {'own': 2, 'nesterov': 2, 'delayed': 3}[kind]; C = np.zeros((len(a), n, n)); C[:, np.arange(1, n), np.arange(n - 1)] = 1
    row = {'own': (m + b, -b + 0 * m), 'nesterov': (m * (1 + b), -m * b), 'delayed': (m, m * b, -m * b)}[kind]
    for j, v in enumerate(row): C[:, 0, j] = v
    return np.abs(np.linalg.eigvals(C)).max()


def best(mu, kind):
    a = np.unique(np.r_[np.geomspace(1, mu, 120), np.linspace(1, mu, 120)]); W = np.geomspace(.05, 4, 30) / mu; G = np.geomspace(1e-3, 1, 30)   # G = 1 - b
    for _ in range(6):
        r = np.array([[rate(w, 1 - g, a, kind) for g in G] for w in W]); i, j = np.unravel_index(r.argmin(), r.shape)
        W = np.geomspace(W[max(i - 2, 0)], W[min(i + 2, len(W) - 1)], 16); G = np.geomspace(G[max(j - 2, 0)], G[min(j + 2, len(G) - 1)], 16)
    return r.min()


if __name__ == '__main__':
    for mu in (530, 2500, 3700, 4500, 8800):
        s = mu ** .5; exact = (s - 1) / (s + 1); st = lambda r: -1 / np.log(r); t = {k: st(best(mu, k)) for k in ('own', 'nesterov', 'delayed')}
        print(f'mu={mu}: kroki na e-krotny spadek bledu: zwykle {st((mu - 1) / (mu + 1)):.0f} | wlasny stan {t["own"]:.1f} (wzor {st(exact):.1f}) | nesterov {t["nesterov"]:.1f} | opozniona pochodna {t["delayed"]:.1f} = {t["delayed"] / st(exact):.2f}x, {t["delayed"] / s:.2f} sqrt(mu)', flush=True)
