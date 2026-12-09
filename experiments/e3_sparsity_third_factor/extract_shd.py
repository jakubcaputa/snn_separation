"""
Dane zdarzeniowe do E5.x (prereg.md sek. 8.7): Spiking Heidelberg Digits (Cramer i in. 2020; 700 kanałów, 20 klas, 8156 / 2264 nagrań).
Cechy = liczby impulsów: 70 grup po 10 sąsiednich kanałów × 20 przedziałów po 50 ms (0–1 s), pierwiastek z liczby impulsów → 1400 wymiarów.
Użycie: PYTHONPATH=../../dataset/_pylib python extract_shd.py     Wyjście: dataset/features/shd_counts.npz
"""
import os

import h5py
import numpy as np

DS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'dataset')


def feats(path):
    h = h5py.File(path, 'r')
    T, U, y = h['spikes']['times'], h['spikes']['units'], h['labels'][:].astype(np.int64)
    X = np.zeros((len(y), 70, 20), np.float32)
    for i in range(len(y)):
        t, u = T[i], U[i]
        m = t < 1.0
        np.add.at(X[i], (u[m] // 10, np.minimum((t[m] / 0.05).astype(int), 19)), 1.0)
    return np.sqrt(X).reshape(len(y), -1), y


Xtr, ytr = feats(os.path.join(DS, '_download', 'shd', 'shd_train.h5'))
Xte, yte = feats(os.path.join(DS, '_download', 'shd', 'shd_test.h5'))
np.savez(os.path.join(DS, 'features', 'shd_counts.npz'), Xtr=Xtr, ytr=ytr, Xte=Xte, yte=yte)
print('saved', Xtr.shape, Xte.shape, 'klasy', len(np.unique(ytr)), 'średnia liczba impulsów na nagranie', float((Xtr ** 2).sum(1).mean()))
