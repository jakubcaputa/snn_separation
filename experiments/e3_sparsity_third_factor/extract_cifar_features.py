"""
Cechy CIFAR-10 do E3.15 (prereg.md sek. 6n): ResNet18 z ImageNet (stałe wagi), wyjście avgpool, 512 wymiarów,
nieujemne — jak w FlyModel (cechy z sieci wstępnie uczonej zamiast pikseli). Wejście: repo STDP, tylko odczyt.
Użycie (GPU): PYTHONPATH=../../dataset/_pylib python extract_cifar_features.py
Wyjście: dataset/cifar10_features/features.npz
"""
import argparse
import os
import pickle

import numpy as np
import torch
import torch.nn.functional as F
from torchvision.models import resnet18

CIFAR = '/net/tscratch/people/plgjakubcaputa/snn_stdp_vs_surrogate_gradient/data/cifar-10-batches-py'
DS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'dataset')
ROOT = os.path.join(DS, 'cifar10_features')
CIFAR100 = os.path.join(DS, 'cifar100_raw', 'cifar-100-python')   # E4.0 (plan_ecai.md); pobrane 2026-11-08, md5 sprawdzone


def batch(name, root=CIFAR, key=b'labels'):
    with open(os.path.join(root, name), 'rb') as f:
        d = pickle.load(f, encoding='bytes')
    return d[b'data'].reshape(-1, 3, 32, 32).astype(np.float32) / 255.0, np.array(d[key])


def main():
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    net = resnet18()
    net.load_state_dict(torch.load(os.path.join(ROOT, 'resnet18-f37072fd.pth'), weights_only=True))
    net.fc = torch.nn.Identity()
    net.eval().to(dev)
    mean = torch.tensor([0.485, 0.456, 0.406], device=dev).view(1, 3, 1, 1)
    std = torch.tensor([0.229, 0.224, 0.225], device=dev).view(1, 3, 1, 1)

    def feats(X):
        out = []
        with torch.no_grad():
            for i in range(0, len(X), 256):
                x = torch.from_numpy(X[i:i + 256]).to(dev)
                x = F.interpolate(x, size=224, mode='bilinear', align_corners=False)
                out.append(net((x - mean) / std).cpu().numpy())
        return np.concatenate(out)
    ap = argparse.ArgumentParser()
    ap.add_argument('--dataset', choices=['cifar10', 'cifar100'], default='cifar10')
    a = ap.parse_args()
    if a.dataset == 'cifar100':
        (Xtr, ytr), (Xte, yte) = batch('train', CIFAR100, b'fine_labels'), batch('test', CIFAR100, b'fine_labels')
        out = os.path.join(DS, 'cifar100_features')
    else:
        tr = [batch(f'data_batch_{i}') for i in range(1, 6)]
        Xtr, ytr = np.concatenate([t[0] for t in tr]), np.concatenate([t[1] for t in tr])
        Xte, yte = batch('test_batch')
        out = ROOT
    os.makedirs(out, exist_ok=True)
    Ftr, Fte = feats(Xtr), feats(Xte)
    np.savez(os.path.join(out, 'features.npz'), Xtr=Ftr, ytr=ytr, Xte=Fte, yte=yte)
    print('saved', Ftr.shape, Fte.shape, 'min', float(Ftr.min()), flush=True)


if __name__ == '__main__':
    main()
