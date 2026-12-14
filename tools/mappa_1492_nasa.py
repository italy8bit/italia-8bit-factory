"""Texture "dal satellite" della mappa di Columbus, fatta come la mappa d'Italia di "Made in Italy" (PROVA).

Rilievo e fondali: Terrain Tiles su AWS (terrarium z5, dati SRTM/ETOPO/GEBCO della NASA e NOAA, pubblico dominio)
-> colori per quota con la palette "estate mediterranea" di tools/italia_mappa_sheet.py + ombra da nord-ovest
+ deserto ocra a sud. Proiezione equirettangolare lon -45..45, lat 10..70 (come xy() di world/places/mappa_1492.js).

Uso: python3 -m tools.mappa_1492_nasa [cartella_tile]  ->  assets/geo/nasa/europa_atlantico_8bit.png
"""
from __future__ import annotations

import math
import os
import sys
import urllib.request

import numpy as np
from PIL import Image

from tools import italia_mappa_sheet as M

Z = 5
LON0, LON1, LAT0, LAT1 = -45.0, 45.0, 10.0, 70.0
W, H = 2048, 1366
OUT = os.path.join(M.ROOT, "assets", "geo", "nasa", "europa_atlantico_8bit.png")
URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"


def _tile(d, x, y):
    f = os.path.join(d, f"{Z}_{x}_{y}.png")
    if not os.path.exists(f):
        urllib.request.urlretrieve(URL.format(z=Z, x=x, y=y), f)
    a = np.asarray(Image.open(f).convert("RGB")).astype(np.float32)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def elevazione(d):
    n = 2 ** Z
    lon = LON0 + (LON1 - LON0) * (np.arange(W) + 0.5) / W
    lat = LAT1 - (LAT1 - LAT0) * (np.arange(H) + 0.5) / H
    mx = (lon + 180) / 360 * n * 256
    r = np.radians(lat)
    my = (1 - np.log(np.tan(r) + 1 / np.cos(r)) / math.pi) / 2 * n * 256
    tx0, tx1 = int(mx.min() // 256), int(mx.max() // 256)
    ty0, ty1 = int(my.min() // 256), int(my.max() // 256)
    mos = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
    for x in range(tx0, tx1 + 1):
        for y in range(ty0, ty1 + 1):
            mos[(y - ty0) * 256:(y - ty0 + 1) * 256, (x - tx0) * 256:(x - tx0 + 1) * 256] = _tile(d, x, y)
    ix = np.clip((mx - tx0 * 256).astype(int), 0, mos.shape[1] - 1)
    iy = np.clip((my - ty0 * 256).astype(int), 0, mos.shape[0] - 1)
    return mos[iy[:, None], ix[None, :]], lat, lon


def colori(E, lat, lon):
    gy, gx = np.gradient(E)
    shade = np.clip(1.0 + (-gx * 0.7 - gy * 0.7) * 0.004, 0.6, 1.3)
    land = E > 0
    col = np.where(land[..., None], M._ramp(E, M.TERRA), M._ramp(E, M.MARE))
    # deserto (Sahara, Arabia): sabbia ocra sotto i 33-35 gradi
    sab = np.clip((34.5 - lat) / 4.0, 0, 1)[:, None] * land
    sabbia = M._ramp(E, [(0, (214, 178, 112)), (600, (196, 150, 96)), (1500, (168, 120, 84)), (2500, (150, 118, 98))])
    col = col * (1 - sab[..., None]) + sabbia * sab[..., None]
    # Groenlandia: calotta di ghiaccio
    gh = ((lon[None, :] < -20) & (lat[:, None] > 59.5) & land).astype(np.float32)[..., None]
    col = col * (1 - gh) + np.array((236, 240, 244), np.float32) * gh
    col = np.where(land[..., None], col * shade[..., None], col)
    return np.clip(col, 0, 255).astype(np.uint8)


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(M.ROOT, "output", "_tile_z5")
    os.makedirs(d, exist_ok=True)
    E, lat, lon = elevazione(d)
    Image.fromarray(colori(E, lat, lon)).save(OUT)
    print(OUT, W, H)


if __name__ == "__main__":
    main()
