"""Mappa di Columbus in stile "carta del tesoro" del 1400 (PROVA 3, 17/12/2026; reference in reference/columbus_mappa/,
ref3_mappa_tesoro.jpg: solo ispirazione, niente copiato).

Giulio: niente rilievi, niente 3D; terra e mare color carta; coste a inchiostro marrone con tratteggio; macchie e pieghe
della carta vecchia; qualche disegno a inchiostro (teschio, rosa dei venti, serpente di mare, balena, nave).
Tutto disegnato qui in codice. Proiezione equirettangolare come xy() di world/places/mappa_1492.js, 20 px per grado:
- "vera": coste vettoriali Natural Earth 1:50m (assets/geo/mondo/terre_ne50.json), lon -100..45, lat -10..70, più
  due toppe più definite per le inquadrature vicine (TOPPE: Mediterraneo occidentale e Caraibi);
- "1492": il mondo come lo immaginava Colombo (assets/geo/mondo/mondo_1492.json, Asia spostata), lon -112..52,
  lat -14..74.
Escono: assets/geo/nasa/tesoro_vera.png, tesoro_1492.png (RGB), tesoro_vera_med.png, tesoro_vera_caraibi.png
(RGBA, toppe) e tesoro_spagna.png (la Spagna che si accende, sobria, sull'area della toppa med).

Uso: python3 -m tools.mappa_1492_pergamena
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from tools import mappa_1492_nasa as NASA

OUT = os.path.dirname(NASA.OUT)
PXG = 20                                                     # pixel per grado
CARTA = np.array((224, 200, 154), np.float32)                # carta vecchia
MACCHIA = np.array((150, 104, 62), np.float32)               # bruciature e macchie
INCHIOSTRO = (70, 40, 22)
INCH_CHIARO = (124, 84, 52)
ROSSO = (182, 40, 30)
ESTENSIONI = {"vera": (-100.0, 45.0, -10.0, 70.0), "1492": (-112.0, 52.0, -14.0, 74.0)}
# disegni a inchiostro nel mare (lon, lat): solo dove c'è mare, lontano dalla rotta di Colombo (lat 24-29)
DISEGNI = [("rosa", -36.0, 45.0), ("teschio", -48.0, 36.0), ("serpente", -45.0, 14.0), ("balena", -24.0, 54.0),
           ("nave", -28.0, 16.0), ("teschio", -20.0, 2.0), ("serpente", -60.0, 44.0)]


def _rumore(h, w, scala, seme):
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
    """Distanza (passi di 1 px, fino a n) dalla maschera verso l'esterno; passi alterni in diagonale: bordo tondo."""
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


def maschera_vera(est, pxg=PXG):
    """Terre vere dalle coste vettoriali Natural Earth 1:50m (come l'Asia del 1492: stesse coste pulite, 17/12)."""
    lo0, lo1, la0, la1 = est
    im = Image.new("L", (int(round((lo1 - lo0) * pxg)), int(round((la1 - la0) * pxg))), 0)
    d = ImageDraw.Draw(im)
    px = lambda r: [((lo - lo0) * pxg, (la1 - la) * pxg) for lo, la in r]
    for p in json.load(open(os.path.join(NASA.M.ROOT, "assets", "geo", "mondo", "terre_ne50.json")))["poligoni"]:
        d.polygon(px(p[0]), fill=255)
        for buco in p[1:]:
            d.polygon(px(buco), fill=0)
    return np.asarray(im) > 127


def maschera_1492():
    lo0, lo1, la0, la1 = ESTENSIONI["1492"]
    im = Image.new("L", (int((lo1 - lo0) * PXG), int((la1 - la0) * PXG)), 0)
    d = ImageDraw.Draw(im)
    for p in json.load(open(os.path.join(NASA.M.ROOT, "assets", "geo", "mondo", "mondo_1492.json")))["poligoni"]:
        if len(p["r"]) >= 3:
            d.polygon([((lo - lo0) * PXG, (la1 - la) * PXG) for lo, la in p["r"]], fill=255)
    return np.asarray(im) > 127


def carta(h, w, seme):
    """Carta vecchia: macchie grandi e piccole, qualche bruciatura, pieghe chiare e scure."""
    n = _rumore(h, w, (240, 90, 30, 8), seme)
    col = CARTA[None, None] * (0.84 + 0.2 * n[..., None])
    b = _rumore(h, w, (180, 60), seme + 1)
    br = np.clip((b - 0.72) / 0.2, 0, 1)[..., None] ** 1.5      # bruciature sparse
    col = col * (1 - 0.55 * br) + MACCHIA * 0.55 * br
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seme + 2)
    a = np.asarray(im).astype(np.float32)
    for _ in range(14):                                          # pieghe: una riga scura e una chiara accanto
        x0, y0 = rng.random() * w, rng.random() * h
        ang = rng.random() * math.pi
        L = 300 + rng.random() * 900
        x1, y1 = x0 + math.cos(ang) * L, y0 + math.sin(ang) * L
        lay = Image.new("L", (w, h), 0)
        ImageDraw.Draw(lay).line((x0, y0, x1, y1), fill=255, width=3)
        m = np.asarray(lay) > 0
        a[m] *= 0.88
        lay = Image.new("L", (w, h), 0)
        ImageDraw.Draw(lay).line((x0 + 3, y0 + 3, x1 + 3, y1 + 3), fill=255, width=2)
        m2 = (np.asarray(lay) > 0) & ~m
        a[m2] = a[m2] * 0.9 + 255 * 0.1
    del d
    return a


def texture(land, nome, col=None, disegni=True):
    """Carta del tesoro sulla maschera `land`. col: carta già pronta (per le toppe: la carta della mappa intera,
    ingrandita, così macchie e pieghe combaciano). Spessori in pixel della texture: più pixel per grado = più fine."""
    h, w = land.shape
    if col is None:
        col = carta(h, w, 7 if nome == "vera" else 9)
    col = col.copy()
    col[land] = col[land] * 0.9                                  # terra 10% più scura del mare (Giulio, 17/12)
    # tratteggio lungo la costa, dentro la terra: righine perpendicolari alla costa che si accorciano
    dm = _dist(~land, 18)
    sm = np.asarray(Image.fromarray((land * 255).astype(np.uint8)).resize((w // 4, h // 4), Image.BILINEAR)
                    .resize((w, h), Image.BILINEAR), np.float32) / 255
    gy, gx = np.gradient(sm)                                  # verso l'interno della terra
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    ys, xs = np.nonzero(land & (dm == 3))
    cella = {}
    for y, x in zip(ys, xs):                                     # un punto di costa ogni cella di 6x6 px
        cella.setdefault((y // 6, x // 6), (y, x))
    for (cy, cx), (y, x) in cella.items():
        n = math.hypot(gx[y, x], gy[y, x])
        if n < 1e-4:
            continue
        L = 9 if (cy * 7 + cx * 3) % 3 == 0 else 5               # righine lunghe e corte alternate
        d.line((x, y, x + gx[y, x] / n * L, y + gy[y, x] / n * L), fill=INCH_CHIARO, width=2)
    # puntini delle colline: piccoli gruppi qua e là nella terra
    rng = np.random.default_rng(31)
    for _ in range(int(h * w / 9000)):
        cx, cy = int(rng.random() * w), int(rng.random() * h)
        if not land[cy, cx] or dm[cy, cx] < 24:
            continue
        for _ in range(9):
            px, py = cx + int(rng.normal(0, 9)), cy + int(rng.normal(0, 5))
            if 0 <= px < w - 3 and 0 <= py < h - 3 and land[py, px]:
                d.rectangle((px, py, px + 2, py + 2), fill=INCH_CHIARO)
    # onde a inchiostro ogni tanto nel mare
    dt = _dist(land, 40)
    for gy0 in range(0, h, 160):
        for gx0 in range(0, w, 160):
            if rng.random() < 0.45:
                continue
            x, y = gx0 + int(rng.integers(10, 100)), gy0 + int(rng.integers(10, 120))
            if dt[min(y, h - 1), min(x, w - 1)] < 40 or dt[min(y + 10, h - 1), min(x + 50, w - 1)] < 40:
                continue
            for j in range(2):
                d.arc((x + j * 20, y, x + j * 20 + 20, y + 14), 200, 340, fill=INCH_CHIARO, width=3)
    # disegni a inchiostro
    lo0, lo1, la0, la1 = ESTENSIONI[nome]
    for cosa, lo, la in (DISEGNI if disegni else []):
        x, y = int((lo - lo0) * PXG), int((la1 - la) * PXG)
        if not (80 < x < w - 80 and 80 < y < h - 80) or dt[y - 60:y + 60, x - 70:x + 70].min() < 8:
            continue                                              # solo in mare aperto
        DISEGNA[cosa](d, x, y)
    a = np.asarray(im).copy()
    a[land & (dm <= 2)] = INCHIOSTRO                                       # costa a inchiostro, spessa
    return Image.fromarray(a)


# ---------------------------------------------------------------- disegni a inchiostro (a pixel, niente antialias)
def _teschio(d, x, y):
    k = 2
    for a, b in ((-1, 1), (1, -1)):                               # ossa incrociate
        d.line((x - 26, y - 4 + a * 16, x + 26, y - 4 + b * 16), fill=INCHIOSTRO, width=6)
        for ex, ey in ((x - 26, y - 4 + a * 16), (x + 26, y - 4 + b * 16)):
            d.ellipse((ex - 5, ey - 5, ex + 5, ey + 5), fill=(236, 220, 186), outline=INCHIOSTRO, width=3)
    d.ellipse((x - 16, y - 34, x + 16, y - 4), fill=(236, 220, 186), outline=INCHIOSTRO, width=3)
    d.rectangle((x - 9, y - 8, x + 9, y + 4), fill=(236, 220, 186), outline=INCHIOSTRO, width=3)
    for ox in (-7, 7):
        d.ellipse((x + ox - 5, y - 24, x + ox + 5, y - 15), fill=INCHIOSTRO)
    d.polygon([(x, y - 14), (x - 3, y - 9), (x + 3, y - 9)], fill=INCHIOSTRO)
    for ox in (-4, 0, 4):
        d.line((x + ox, y - 3, x + ox, y + 3), fill=INCHIOSTRO, width=k)


def _rosa(d, x, y):
    R = 56
    d.ellipse((x - R, y - R, x + R, y + R), outline=INCHIOSTRO, width=3)
    d.ellipse((x - R + 8, y - R + 8, x + R - 8, y + R - 8), outline=INCH_CHIARO, width=2)
    for k in range(16):                                           # raggi sottili
        a = k * math.pi / 8
        d.line((x, y, x + math.cos(a) * (R - 4), y + math.sin(a) * (R - 4)), fill=INCH_CHIARO, width=2)
    for k in range(8):                                            # punte: le 4 grandi piene, le 4 piccole vuote
        a = k * math.pi / 4 - math.pi / 2
        L = R + 14 if k % 2 == 0 else R - 14
        p = (x + math.cos(a) * L, y + math.sin(a) * L)
        l = (x + math.cos(a - 0.5) * 12, y + math.sin(a - 0.5) * 12)
        r = (x + math.cos(a + 0.5) * 12, y + math.sin(a + 0.5) * 12)
        d.polygon([p, l, (x, y)], fill=INCHIOSTRO if k % 2 == 0 else (236, 220, 186), outline=INCHIOSTRO)
        d.polygon([p, r, (x, y)], fill=(236, 220, 186), outline=INCHIOSTRO)
    d.polygon([(x, y - R - 30), (x - 7, y - R - 16), (x + 7, y - R - 16)], fill=ROSSO, outline=INCHIOSTRO)   # nord
    d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=ROSSO, outline=INCHIOSTRO, width=2)


def _serpente(d, x, y):
    pts = [(x - 60 + i * 6, y + int(10 * math.sin(i * 0.7))) for i in range(21)]
    for i in range(0, 20, 4):                                     # gobbe fuori dall'acqua
        a, b = pts[i], pts[i + 3]
        d.arc((a[0], a[1] - 18, b[0], b[1] + 6), 180, 360, fill=INCHIOSTRO, width=5)
        d.line((a[0] - 4, a[1] + 4, b[0] + 4, b[1] + 4), fill=INCH_CHIARO, width=2)
    hx, hy = pts[-1][0] + 4, pts[-1][1] - 14                      # testa con la bocca aperta
    d.polygon([(hx, hy), (hx + 22, hy - 6), (hx + 26, hy + 2), (hx + 14, hy + 4), (hx + 24, hy + 10), (hx, hy + 12)],
              fill=(236, 220, 186), outline=INCHIOSTRO)
    d.ellipse((hx + 8, hy - 2, hx + 12, hy + 2), fill=INCHIOSTRO)


def _balena(d, x, y):
    d.chord((x - 40, y - 20, x + 40, y + 20), 180, 360, fill=(236, 220, 186), outline=INCHIOSTRO, width=4)
    d.line((x - 40, y, x + 40, y), fill=INCHIOSTRO, width=3)
    d.polygon([(x + 38, y - 2), (x + 56, y - 16), (x + 54, y + 2)], fill=INCHIOSTRO)       # coda
    d.ellipse((x - 26, y - 10, x - 20, y - 4), fill=INCHIOSTRO)
    for a in (-0.5, 0, 0.5):                                     # spruzzo
        d.line((x - 18, y - 20, x - 18 + 14 * math.sin(a), y - 40), fill=INCH_CHIARO, width=3)
    for j in range(3):
        d.arc((x - 50 + j * 34, y + 4, x - 30 + j * 34, y + 16), 200, 340, fill=INCH_CHIARO, width=3)


def _nave(d, x, y):
    d.polygon([(x - 34, y), (x + 34, y), (x + 24, y + 14), (x - 26, y + 14)], fill=(150, 98, 56), outline=INCHIOSTRO)
    for mx, hh in ((x - 14, 44), (x + 8, 54), (x + 26, 34)):
        d.line((mx, y, mx, y - hh), fill=INCHIOSTRO, width=3)
        d.rectangle((mx - 11, y - hh + 8, mx + 11, y - hh + 26), fill=(236, 220, 186), outline=INCHIOSTRO, width=2)
    d.rectangle((x + 4, y - 40, x + 12, y - 36), fill=ROSSO)
    for j in range(3):
        d.arc((x - 44 + j * 30, y + 12, x - 24 + j * 30, y + 24), 200, 340, fill=INCH_CHIARO, width=3)


DISEGNA = {"teschio": _teschio, "rosa": _rosa, "serpente": _serpente, "balena": _balena, "nave": _nave}


def spagna_sobria():
    """La Spagna che si accende: velatura appena più scura e contorno d'inchiostro spesso (Giulio: niente rosso)."""
    g = json.load(open(os.path.join(NASA.M.ROOT, "assets", "geo", "mondo", "spagna_ne50.json")))
    lo0, lo1, la0, la1, pxg = TOPPE["med"]                          # stessa area e definizione della toppa "med"
    im = Image.new("RGBA", (int((lo1 - lo0) * pxg), int((la1 - la0) * pxg)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for poly in g["coordinates"]:
        d.polygon([((lo - lo0) * pxg, (la1 - la) * pxg) for lo, la in poly[0]], fill=(120, 78, 44, 70),
                  outline=(60, 34, 18, 255), width=5)
    im.save(os.path.join(OUT, "tesoro_spagna.png"))


# toppe più definite per le inquadrature vicine (Genova e Spagna, Bahamas): stesso inchiostro "fine" dell'Asia
# (Giulio, 17/12). lon0, lon1, lat0, lat1, pixel per grado. Bordo che sfuma in 40 px sulla mappa intera.
TOPPE = {"med": (-14.0, 20.0, 30.0, 52.0, 60), "caraibi": (-90.0, -58.0, 8.0, 32.0, 50)}


def toppa(nome, carta_base):
    lo0, lo1, la0, la1, pxg = TOPPE[nome]
    blo0, _, _, bla1 = ESTENSIONI["vera"]
    land = maschera_vera((lo0, lo1, la0, la1), pxg)
    h, w = land.shape
    crop = carta_base[int((bla1 - la1) * PXG):int((bla1 - la0) * PXG), int((lo0 - blo0) * PXG):int((lo1 - blo0) * PXG)]
    col = np.asarray(Image.fromarray(np.clip(crop, 0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32)
    rgb = np.asarray(texture(land, "vera", col, disegni=False))
    yy, xx = np.mgrid[:h, :w]
    e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    a = (np.clip(e / 40.0, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb, a]), "RGBA")


def main():
    base = maschera_vera(ESTENSIONI["vera"])
    cb = carta(*base.shape, 7)
    texture(base, "vera", cb).save(os.path.join(OUT, "tesoro_vera.png"))
    texture(maschera_1492(), "1492").save(os.path.join(OUT, "tesoro_1492.png"))
    for nome in TOPPE:
        toppa(nome, cb).save(os.path.join(OUT, f"tesoro_vera_{nome}.png"))
        print(nome)
    spagna_sobria()


if __name__ == "__main__":
    main()
