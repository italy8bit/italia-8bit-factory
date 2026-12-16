"""Mappa di Columbus in stile carta del 1492 (PROVA, 16/12/2026, reference di Giulio in reference/columbus_mappa/).

Stessi dati della versione NASA (tools/mappa_1492_nasa.py: rilievo SRTM/ETOPO, pubblico dominio), stessa proiezione
(lon -100..45, lat -10..70, 20 px per grado), ma colori e segni da pergamena:
- terra ocra chiaro, colline verde oliva spento, montagne marroni; fascia più scura lungo la costa;
- costa a inchiostro marrone scuro; nel mare, acquerello azzurro lungo la costa e 2 righe parallele (come le carte
  antiche); mare carta azzurro-grigio con qualche onda a inchiostro ogni tanto;
- macchie di carta vecchia su tutto.
Escono due texture: terra (RGBA, trasparente sul mare: la terra si alza in 3D e la costa si vede in prospettiva)
e mare (RGB).

Uso: python3 -m tools.mappa_1492_pergamena  ->  assets/geo/nasa/pergamena_terra.png, pergamena_mare.png
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from tools import mappa_1492_nasa as NASA

OUT = os.path.dirname(NASA.OUT)
INCHIOSTRO = np.array((74, 46, 30), np.float32)


def _rumore(h, w, scala, seme):
    """Rumore morbido 0..1 (somma di griglie casuali ingrandite): macchie della carta."""
    rng = np.random.default_rng(seme)
    out = np.zeros((h, w), np.float32)
    amp = 1.0
    for s in scala:
        g = rng.random((h // s + 2, w // s + 2)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((g.shape[1] * s, g.shape[0] * s), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32)[:h, :w] / 255
        amp *= 0.5
    return (out - out.min()) / (out.max() - out.min())


def _dist(mask, n):
    """Distanza (in passi di 1 px, fino a n) dal bordo della maschera, verso l'esterno."""
    d = np.full(mask.shape, n + 1, np.int16)
    cur = mask.copy()
    d[cur] = 0
    for k in range(1, n + 1):
        g = cur.copy()
        g[1:] |= cur[:-1]
        g[:-1] |= cur[1:]
        g[:, 1:] |= cur[:, :-1]
        g[:, :-1] |= cur[:, 1:]
        if k % 2:                                                # passi alterni anche in diagonale: bordo tondo
            g[1:, 1:] |= cur[:-1, :-1]
            g[:-1, :-1] |= cur[1:, 1:]
            g[1:, :-1] |= cur[:-1, 1:]
            g[:-1, 1:] |= cur[1:, :-1]
        d[g & ~cur] = k
        cur = g
    return d


def texture(E):
    h, w = E.shape
    land = E > 0
    # isolette di 1-2 px: via (rumore); laghi interni lasciati come terra
    macchie = _rumore(h, w, (160, 60, 18), 7)
    carta = 0.86 + 0.14 * macchie                               # macchie scure della carta vecchia

    # ---- terra
    terra = np.empty((h, w, 3), np.float32)
    terra[:] = (240, 204, 120)                                 # ocra chiaro
    e = np.clip(E, 0, None)
    oliva = np.clip((e - 250) / 500, 0, 1)[..., None] * (0.55 + 0.45 * _rumore(h, w, (40, 12), 3)[..., None] > 0.6)
    terra = terra * (1 - 0.55 * oliva) + np.array((150, 158, 92), np.float32) * 0.55 * oliva
    monte = np.clip((e - 1200) / 1200, 0, 1)[..., None]
    terra = terra * (1 - 0.75 * monte) + np.array((160, 116, 76), np.float32) * 0.75 * monte
    # tratteggio delle montagne (righe oblique a inchiostro, come nelle carte antiche)
    yy, xx = np.mgrid[:h, :w]
    tratt = ((xx + yy) % 7 == 0) & (e > 1400)
    terra[tratt] = terra[tratt] * 0.45 + INCHIOSTRO * 0.55
    gy, gx = np.gradient(E)
    terra *= np.clip(1.0 + (-gx * 0.5 - gy * 0.5) * 0.003, 0.82, 1.12)[..., None]
    dmare = _dist(~land, 8)                                    # distanza dal mare, dentro la terra
    banda = (dmare <= 6)[..., None]
    terra = np.where(banda, terra * 0.86 + np.array((196, 150, 90), np.float32) * 0.14, terra)
    costa = dmare <= 2
    terra[costa] = INCHIOSTRO
    terra *= carta[..., None]

    # ---- mare
    mare = np.empty((h, w, 3), np.float32)
    mare[:] = (164, 196, 194)                                  # carta azzurro-grigio
    mare = mare * (0.92 + 0.08 * _rumore(h, w, (90, 30), 11)[..., None])
    dterra = _dist(land, 30)
    acq = np.clip(1 - dterra / 16.0, 0, 1)[..., None] ** 1.3   # acquerello azzurro lungo la costa
    mare = mare * (1 - 0.7 * acq) + np.array((84, 150, 188), np.float32) * 0.7 * acq
    for r in (9, 17):                                          # 2 righe parallele alla costa (a tratti)
        riga = (dterra == r) & (((xx // 5) + (yy // 5)) % 3 != 0)
        mare[riga] = mare[riga] * 0.55 + np.array((60, 100, 124), np.float32) * 0.45
    mare *= carta[..., None]
    im = Image.fromarray(np.clip(mare, 0, 255).astype(np.uint8))
    onde(im, dterra)

    t = np.clip(terra, 0, 255).astype(np.uint8)
    a = (land * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([t, a]), "RGBA"), im


def onde(im, dterra):
    """Qualche onda a inchiostro ogni tanto (due archi uno sull'altro), lontano dalle coste."""
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(1492)
    w, h = im.size
    passo = 150
    for gy in range(0, h, passo):
        for gx in range(0, w, passo):
            if rng.random() < 0.45:
                continue
            x = gx + int(rng.integers(10, passo - 50))
            y = gy + int(rng.integers(10, passo - 30))
            if dterra[min(y, h - 1), min(x, w - 1)] < 30 or dterra[min(y + 18, h - 1), min(x + 50, w - 1)] < 30:
                continue
            col = (70, 104, 120)
            for k, dy in enumerate((0, 12)):
                xo = x + (10 if k else 0)
                for j in range(2):                              # "~": due gobbe
                    d.arc((xo + j * 18, y + dy, xo + j * 18 + 18, y + dy + 14), 200, 340, fill=col, width=3)


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(NASA.M.ROOT, "output", "_tile_z5")
    os.makedirs(d, exist_ok=True)
    E, lat, lon = NASA.elevazione(d)
    terra, mare = texture(E)
    terra.save(os.path.join(OUT, "pergamena_terra.png"))
    mare.save(os.path.join(OUT, "pergamena_mare.png"))
    print(os.path.join(OUT, "pergamena_terra.png"))


if __name__ == "__main__":
    main()
