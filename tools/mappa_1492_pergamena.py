"""Mappa di Columbus in stile carta del 1492, semplice (PROVA 2, 16/12/2026, reference in reference/columbus_mappa/).

Giulio: tutta uguale, niente rilievi NASA; continenti tutti dello stesso ocra, mare tutto dello stesso azzurro tenue.
- terra: un solo ocra, costa a inchiostro marrone, qualche segno leggero color sabbia (come le onde nel mare);
  niente rilievo attorno ai continenti (Giulio, 16/12: tolta la scogliera 3D);
- mare: un solo azzurro tenue e un'onda ogni tanto (niente righe attorno alle coste).
Due mappe, stessa resa (20 px per grado, proiezione equirettangolare come xy() di world/places/mappa_1492.js):
- "vera": coste dal rilievo SRTM (solo dove la quota è sopra il mare), lon -100..45, lat -10..70;
- "1492": il mondo come lo immaginava Colombo (assets/geo/mondo/mondo_1492.json, Asia spostata), lon -112..52,
  lat -14..74.
Ognuna esce in due texture: terra (RGBA, trasparente sul mare) e mare (RGB).

Uso: python3 -m tools.mappa_1492_pergamena  ->  assets/geo/nasa/pergamena_{vera,1492}_{terra,mare}.png
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from tools import mappa_1492_nasa as NASA

OUT = os.path.dirname(NASA.OUT)
PXG = 20                                                     # pixel per grado
OCRA = (238, 202, 124)
INCHIOSTRO = (82, 52, 32)
AZZURRO = (170, 204, 214)                                    # azzurro tenue
SABBIA = (214, 170, 96)                                      # segni sulla terra: stesso ocra, più scuro
RIGA = (128, 168, 186)                                       # righe lungo la costa e onde: stesso azzurro, più scuro
ESTENSIONI = {"vera": (-100.0, 45.0, -10.0, 70.0), "1492": (-112.0, 52.0, -14.0, 74.0)}


def _dist(mask, n):
    """Distanza (in passi di 1 px, fino a n) dalla maschera, verso l'esterno; passi alterni in diagonale: bordo tondo."""
    d = np.full(mask.shape, n + 1, np.int16)
    cur = mask.copy()
    d[cur] = 0
    for k in range(1, n + 1):
        g = cur.copy()
        g[1:] |= cur[:-1]
        g[:-1] |= cur[1:]
        g[:, 1:] |= cur[:, :-1]
        g[:, :-1] |= cur[:, 1:]
        if k % 2:
            g[1:, 1:] |= cur[:-1, :-1]
            g[:-1, :-1] |= cur[1:, 1:]
            g[1:, :-1] |= cur[:-1, 1:]
            g[:-1, 1:] |= cur[1:, :-1]
        d[g & ~cur] = k
        cur = g
    return d


def maschera_vera(tile_dir):
    E, _, _ = NASA.elevazione(tile_dir)
    return E > 0


def maschera_1492():
    lo0, lo1, la0, la1 = ESTENSIONI["1492"]
    w, h = int((lo1 - lo0) * PXG), int((la1 - la0) * PXG)
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    for p in json.load(open(os.path.join(NASA.M.ROOT, "assets", "geo", "mondo", "mondo_1492.json")))["poligoni"]:
        if len(p["r"]) >= 3:
            d.polygon([((lo - lo0) * PXG, (la1 - la) * PXG) for lo, la in p["r"]], fill=255)
    return np.asarray(im) > 127


def texture(land):
    h, w = land.shape
    yy, xx = np.mgrid[:h, :w]
    terra = np.empty((h, w, 3), np.uint8)
    terra[:] = OCRA
    dm = _dist(~land, 40)
    ti = Image.fromarray(terra)
    segni(ti, dm)
    terra = np.asarray(ti).copy()
    terra[dm <= 2] = INCHIOSTRO                               # costa a inchiostro
    mare = np.empty((h, w, 3), np.uint8)
    mare[:] = AZZURRO
    dt = _dist(land, 40)
    # (16/12, Giulio: niente alone attorno ai continenti -> tolte le 2 righe parallele alla costa)
    im = Image.fromarray(mare)
    onde(im, dt)
    return Image.fromarray(np.dstack([terra, (land * 255).astype(np.uint8)]), "RGBA"), im


def segni(im, dm):
    """Sulla terra, qualche segno leggero color sabbia (archetti come dune), lontano dalla costa."""
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(1493)
    w, h = im.size
    passo = 150
    for gy in range(0, h, passo):
        for gx in range(0, w, passo):
            if rng.random() < 0.35:
                continue
            x = gx + int(rng.integers(10, passo - 60))
            y = gy + int(rng.integers(10, passo - 40))
            if dm[min(y, h - 1), min(x, w - 1)] < 30 or dm[min(y + 20, h - 1), min(x + 50, w - 1)] < 30:
                continue
            for k, dy in enumerate((0, 12)):
                xo = x + (14 if k else 0)
                d.arc((xo, y + dy, xo + 34, y + dy + 16), 200, 340, fill=SABBIA, width=4)


def spagna_rossa():
    """La Spagna che si accende, in rosso (Giulio, 16/12), per la mappa "vera"."""
    g = json.load(open(os.path.join(NASA.M.ROOT, "assets", "geo", "mondo", "spagna_ne50.json")))
    lo0, lo1, la0, la1 = ESTENSIONI["vera"]
    im = Image.new("RGBA", (int((lo1 - lo0) * PXG), int((la1 - la0) * PXG)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for poly in g["coordinates"]:
        d.polygon([((lo - lo0) * PXG, (la1 - la) * PXG) for lo, la in poly[0]], fill=(200, 44, 34, 200),
                  outline=(120, 20, 16, 255), width=3)
    im.save(os.path.join(OUT, "pergamena_spagna.png"))


def onde(im, dt):
    """Un'onda a inchiostro ogni tanto (due "~" una sull'altra), lontano dalle coste."""
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(1492)
    w, h = im.size
    passo = 170
    for gy in range(0, h, passo):
        for gx in range(0, w, passo):
            if rng.random() < 0.4:
                continue
            x = gx + int(rng.integers(10, passo - 60))
            y = gy + int(rng.integers(10, passo - 40))
            if dt[min(y, h - 1), min(x, w - 1)] < 40 or dt[min(y + 26, h - 1), min(x + 60, w - 1)] < 40:
                continue
            for k, dy in enumerate((0, 14)):
                xo = x + (12 if k else 0)
                for j in range(2):
                    d.arc((xo + j * 22, y + dy, xo + j * 22 + 22, y + dy + 16), 200, 340, fill=RIGA, width=4)


def main():
    tile_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(NASA.M.ROOT, "output", "_tile_z5")
    os.makedirs(tile_dir, exist_ok=True)
    for nome, land in (("vera", maschera_vera(tile_dir)), ("1492", maschera_1492())):
        terra, mare = texture(land)
        terra.save(os.path.join(OUT, f"pergamena_{nome}_terra.png"))
        mare.save(os.path.join(OUT, f"pergamena_{nome}_mare.png"))
        print(nome, terra.size)
    spagna_rossa()


if __name__ == "__main__":
    main()
