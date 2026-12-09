"""
Cechy z zamrożonych sieci do E5.x (prereg.md sek. 8.4): zbiory cifar100 | cub200 | imagenet_r, sieci resnet18 | resnet50 | vit_b_16
(wagi torchvision ImageNet-1k, pliki w dataset/_download/weights; sumy sha256 zgodne z nazwami plików).
CUB-200: oficjalny podział train/test. ImageNet-R: brak oficjalnego podziału — losowe 80/20 (ziarno 1993), jak w pracach o CL na zamrożonych cechach.
Użycie (GPU): PYTHONPATH=../../dataset/_pylib python extract_features.py --dataset cub200 --backbone vit_b_16
Wyjście: dataset/features/{dataset}_{backbone}.npz (Xtr, ytr, Xte, yte)
"""
import argparse
import os
import pickle

import numpy as np
import torch
import torch.nn.functional as F
import torchvision
from PIL import Image

DS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'dataset')
W = {'resnet18': os.path.join(DS, 'cifar10_features', 'resnet18-f37072fd.pth'),
     'resnet50': os.path.join(DS, '_download', 'weights', 'resnet50-0676ba61.pth'),
     'vit_b_16': os.path.join(DS, '_download', 'weights', 'vit_b_16-c867db91.pth'),
     'vit_b_16_in21k': os.path.join(DS, '_download', 'weights', 'vit_base_patch16_224.augreg_in21k.safetensors')}   # prereg.md sek. 8.11 (timm)
MEAN, STD = np.array([0.485, 0.456, 0.406], np.float32), np.array([0.229, 0.224, 0.225], np.float32)


class Files(torch.utils.data.Dataset):
    def __init__(self, paths):
        self.paths = paths

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, i):
        im = Image.open(self.paths[i]).convert('RGB').resize((256, 256), Image.BILINEAR)
        x = (np.asarray(im, np.float32)[16:240, 16:240] / 255.0 - MEAN) / STD          # zmiana rozmiaru do 256, wycinek środkowy 224
        return torch.from_numpy(x.transpose(2, 0, 1).copy())


def file_lists(name):
    if name == 'cub200':
        root = os.path.join(DS, '_download', 'cub200', 'CUB_200_2011')
        rd = lambda f: dict(l.split() for l in open(os.path.join(root, f)))
        img, lab, tr = rd('images.txt'), rd('image_class_labels.txt'), rd('train_test_split.txt')
        ids = sorted(img, key=int)
        P = [os.path.join(root, 'images', img[i]) for i in ids]
        y = np.array([int(lab[i]) - 1 for i in ids])
        m = np.array([tr[i] == '1' for i in ids])
    else:
        root = os.path.join(DS, '_download', 'imagenet_r', 'imagenet-r')
        cls = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))
        P, y = [], []
        for k, c in enumerate(cls):
            for f in sorted(os.listdir(os.path.join(root, c))):
                P.append(os.path.join(root, c, f))
                y.append(k)
        y = np.array(y)
        m = np.random.default_rng(1993).random(len(y)) < 0.8
    P = np.array(P)
    return P[m].tolist(), y[m], P[~m].tolist(), y[~m]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dataset', choices=['cifar100', 'cub200', 'imagenet_r'], required=True)
    ap.add_argument('--backbone', choices=list(W), required=True)
    a = ap.parse_args()
    dev = 'cuda'
    global MEAN, STD
    if a.backbone == 'vit_b_16_in21k':
        import timm
        from safetensors.torch import load_file
        net = timm.create_model('vit_base_patch16_224', pretrained=False, num_classes=0)
        net.load_state_dict({k: v for k, v in load_file(W[a.backbone]).items() if not k.startswith('head')}, strict=True)
        MEAN, STD = np.array([0.5, 0.5, 0.5], np.float32), np.array([0.5, 0.5, 0.5], np.float32)     # normalizacja wag augreg
    else:
        net = getattr(torchvision.models, a.backbone)()
        net.load_state_dict(torch.load(W[a.backbone], weights_only=True))
        if a.backbone.startswith('resnet'):
            net.fc = torch.nn.Identity()
        else:
            net.heads = torch.nn.Identity()
    net.eval().to(dev)

    @torch.no_grad()
    def feats_loader(paths):
        dl = torch.utils.data.DataLoader(Files(paths), batch_size=128, num_workers=12)
        return np.concatenate([net(x.to(dev)).float().cpu().numpy() for x in dl])

    @torch.no_grad()
    def feats_array(X):
        mean, std = torch.tensor(MEAN, device=dev).view(1, 3, 1, 1), torch.tensor(STD, device=dev).view(1, 3, 1, 1)
        out = []
        for i in range(0, len(X), 256):
            x = F.interpolate(torch.from_numpy(X[i:i + 256]).to(dev), size=224, mode='bilinear', align_corners=False)
            out.append(net((x - mean) / std).float().cpu().numpy())
        return np.concatenate(out)
    if a.dataset == 'cifar100':
        root = os.path.join(DS, 'cifar100_raw', 'cifar-100-python')

        def batch(name):
            d = pickle.load(open(os.path.join(root, name), 'rb'), encoding='bytes')
            return d[b'data'].reshape(-1, 3, 32, 32).astype(np.float32) / 255.0, np.array(d[b'fine_labels'])
        (Xtr, ytr), (Xte, yte) = batch('train'), batch('test')
        Ftr, Fte = feats_array(Xtr), feats_array(Xte)
    else:
        Ptr, ytr, Pte, yte = file_lists(a.dataset)
        Ftr, Fte = feats_loader(Ptr), feats_loader(Pte)
    out = os.path.join(DS, 'features')
    os.makedirs(out, exist_ok=True)
    np.savez(os.path.join(out, f'{a.dataset}_{a.backbone}.npz'), Xtr=Ftr, ytr=ytr, Xte=Fte, yte=yte)
    print('saved', a.dataset, a.backbone, Ftr.shape, Fte.shape, 'klasy', len(np.unique(ytr)), flush=True)


if __name__ == '__main__':
    main()
