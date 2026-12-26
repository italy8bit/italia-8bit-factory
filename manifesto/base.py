"""Attrezzi di base per i pixel: griglia dei puntini (dithering), spostamenti, contorni, alone, salvataggio."""
import os
import numpy as np
from PIL import Image


def bayer(h, w, n=8):
    b = np.array([[0]])
    while len(b) < n: b = np.block([[4*b, 4*b+2], [4*b+3, 4*b+1]])
    return np.tile((b + .5) / n**2, (h//n+1, w//n+1))[:h, :w]


def sposta(a, dy, dx, vuoto=0):
    o = np.full_like(a, vuoto); h, w = a.shape[:2]
    o[max(dy,0):h+min(dy,0), max(dx,0):w+min(dx,0)] = a[max(-dy,0):h-max(dy,0), max(-dx,0):w-max(dx,0)]
    return o


def disco(r):
    return sorted([(y, x) for y in range(-r, r+1) for x in range(-r, r+1) if (x or y) and x*x+y*y <= r*r + (1 if r < 3 else 0)], key=lambda q: q[0]**2+q[1]**2)


def distanza(m, R):
    d = np.full(m.shape, 99.); d[m] = 0
    for dy, dx in disco(R):
        k = np.hypot(dy, dx); d = np.where(sposta(m, dy, dx, False) & (d > k), k, d)
    return d


def alone(img, dove, m, toni, R=13, forza=.85):
    """Alone attorno alle cose: due toni (vicino, lontano), accesi pixel per pixel coi puntini."""
    d = distanza(m, R); b = bayer(*m.shape)
    i = np.where((d > 0) & (d <= R), forza * np.clip(1 - d/(R+1), 0, 1)**1.35, 0)
    img[dove & (i > b)] = toni[1]
    img[dove & (i - .38 > b * .75)] = toni[0]


def salva(img, path, k=3):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(np.asarray(img, np.uint8)).resize((img.shape[1]*k, img.shape[0]*k), 0).save(path, optimize=True); print(path)
