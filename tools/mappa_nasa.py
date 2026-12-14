"""Mappa "dal satellite" in stile 8bit, la REGOLA per tutte le mappe (Giulio, 14/12/2026).

Stesso metodo della mappa di Columbus (tools/mappa_1492_nasa.py) e di Made in Italy: rilievo e fondali dai Terrain
Tiles su AWS (terrarium, dati SRTM/ETOPO/GEBCO di NASA e NOAA, pubblico dominio) -> colori per quota con la palette
"estate mediterranea" + ombra da nord-ovest + deserto ocra + ghiaccio in Groenlandia. Qui la zona e la proiezione
si scelgono: "merc" (Mercatore, come il plastico di storia_pizza) o "equi" (equirettangolare, come Columbus).

Uso: python3 -m tools.mappa_nasa <nome> <lon0> <lon1> <lat0> <lat1> <larghezza> [merc|equi] [z]
     -> assets/geo/nasa/<nome>_8bit.png
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from PIL import Image

from tools import italia_mappa_sheet as M
from tools import mappa_1492_nasa as N


def merc(lat):
    return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))


def elevazione(d, lon0, lon1, lat0, lat1, w, h, proj, z):
    N.Z = z
    n = 2 ** z
    lon = lon0 + (lon1 - lon0) * (np.arange(w) + 0.5) / w
    if proj == "merc":
        y = merc(lat1) - (merc(lat1) - merc(lat0)) * (np.arange(h) + 0.5) / h
        lat = np.degrees(2 * np.arctan(np.exp(np.radians(y))) - np.pi / 2)
    else:
        lat = lat1 - (lat1 - lat0) * (np.arange(h) + 0.5) / h
    mx = (lon + 180) / 360 * n * 256
    r = np.radians(lat)
    my = (1 - np.log(np.tan(r) + 1 / np.cos(r)) / math.pi) / 2 * n * 256
    tx0, tx1 = int(mx.min() // 256), int(mx.max() // 256)
    ty0, ty1 = int(my.min() // 256), int(my.max() // 256)
    mos = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
    for x in range(tx0, tx1 + 1):
        for yy in range(ty0, ty1 + 1):
            mos[(yy - ty0) * 256:(yy - ty0 + 1) * 256, (x - tx0) * 256:(x - tx0 + 1) * 256] = N._tile(d, x, yy)
    ix = np.clip((mx - tx0 * 256).astype(int), 0, mos.shape[1] - 1)
    iy = np.clip((my - ty0 * 256).astype(int), 0, mos.shape[0] - 1)
    return mos[iy[:, None], ix[None, :]], lat, lon


def colori(E, lat, lon):
    """Come N.colori, ma il ghiaccio va solo sulla Groenlandia (non sul Canada del nord né sull'Islanda)."""
    gy, gx = np.gradient(E)
    shade = np.clip(1.0 + (-gx * 0.7 - gy * 0.7) * 0.004, 0.6, 1.3)
    land = E > 0
    col = np.where(land[..., None], M._ramp(E, M.TERRA), M._ramp(E, M.MARE))
    sab = np.clip((34.5 - lat) / 4.0, 0, 1)[:, None] * land
    sabbia = M._ramp(E, [(0, (214, 178, 112)), (600, (196, 150, 96)), (1500, (168, 120, 84)), (2500, (150, 118, 98))])
    col = col * (1 - sab[..., None]) + sabbia * sab[..., None]
    gl = (lon[None, :] > -58) & (lon[None, :] < -26 + 0 * lat[:, None]) & (lat[:, None] > 59.5) & land
    col = col * (1 - gl[..., None]) + np.array((236, 240, 244), np.float32) * gl[..., None]
    col = np.where(land[..., None], col * shade[..., None], col)
    return np.clip(col, 0, 255).astype(np.uint8)


def main():
    a = sys.argv[1:]
    nome, lon0, lon1, lat0, lat1, w = a[0], *map(float, a[1:5]), int(a[5])
    proj = a[6] if len(a) > 6 else "merc"
    z = int(a[7]) if len(a) > 7 else 5
    span = (merc(lat1) - merc(lat0)) if proj == "merc" else (lat1 - lat0)
    h = int(round(w * span / (lon1 - lon0)))
    d = os.path.join(M.ROOT, "output", f"_tile_z{z}")
    os.makedirs(d, exist_ok=True)
    E, lat, lon = elevazione(d, lon0, lon1, lat0, lat1, w, h, proj, z)
    out = os.path.join(M.ROOT, "assets", "geo", "nasa", f"{nome}_8bit.png")
    Image.fromarray(colori(E, lat, lon)).save(out)
    print(out, w, h)


if __name__ == "__main__":
    main()
