"""LIBRERIA DI TEXTURE FISSE 8BIT ITALY (assets/, catalogo assets/catalog.json).

Si generano UNA volta in codice e si salvano come PNG; il montaggio le carica con `load(...)`. Solo colori della
tavolozza fissa (world/palette.json): le rampe di world/ramps.json vengono riportate al colore più vicino.

Gruppi:
  materials/<nome>.png        quadrotti 32x32 che si ripetono senza giunte (muri e pavimenti italiani)
  water/<nome>.png            acqua animata: striscia di N fotogrammi 32x32 affiancati, loop esatto
  fx/<nome>.png               effetti animati RGBA (vapore, fumo, fiamma, fuoco): striscia di fotogrammi
  props/<nome>.png            oggetti RGBA con contorno scuro (lampioni, scooter, tavolino, balcone, vasi)

Uso:
  from engine import library as L
  tile = L.load("materials", "sampietrini")            # (32, 32, 3)
  frames = L.frames("water", "mare")                   # lista di (32, 32, 3)
  img = L.tiled(tile, 270, 120)                        # riempie un'area ripetendo il quadrotto
  L.blit(frame, L.load("props", "lampione"), x, y)     # incolla un oggetto (alfa netta)
Genera tutto: python3 -m engine.library   (salva assets/ e le prove output/libreria_*.png e .mp4)
"""
from __future__ import annotations

import json
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
T = 32                                                       # lato dei quadrotti


# ---------------------------------------------------------------- colori
@lru_cache(maxsize=1)
def _pal():
    return np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in json.loads((ROOT / "world/palette.json").read_text())], np.int32)


def near(c) -> np.ndarray:
    c = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) if isinstance(c, str) else np.asarray(c)
    p = _pal()
    return p[((p - c) ** 2).sum(1).argmin()].astype(np.uint8)


@lru_cache(maxsize=None)
def ramp(name: str) -> tuple:
    """Rampa del progetto riportata alla tavolozza, dal più scuro al più chiaro, senza doppioni."""
    r = json.loads((ROOT / "world/ramps.json").read_text())[name]
    out = []
    for h in r:
        c = tuple(near(h))
        if c not in out:
            out.append(c)
    return tuple(out)


def C(*hexes):
    return [near(h) for h in hexes]


def _hash(x, y, s):
    h = (np.asarray(x, np.int64) * 374761393 + np.asarray(y, np.int64) * 668265263 + s * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 0xFFFFFFFF


def pnoise(n, cell, seed, size=T):
    """Rumore morbido PERIODICO sul quadrotto (si ripete senza giunte)."""
    g = size // cell
    y, x = np.mgrid[0:size, 0:size] / cell
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    v = lambda a, b: _hash(a % g, b % g, seed)
    return (v(x0, y0) * (1 - fx) + v(x0 + 1, y0) * fx) * (1 - fy) + (v(x0, y0 + 1) * (1 - fx) + v(x0 + 1, y0 + 1) * fx) * fy


def tones(value, cols, dither=True):
    """Valore 0..1 -> colori di una rampa, con dithering Bayer tra due gradini vicini."""
    n = len(cols)
    h, w = value.shape
    y, x = np.mgrid[0:h, 0:w]
    v = np.clip(value, 0, 0.9999) * (n - 1)
    lo = np.floor(v).astype(int)
    f = v - lo
    idx = lo + ((f > BAYER[y % 4, x % 4]) if dither else (f > 0.5))
    return np.array(cols, np.uint8)[np.clip(idx, 0, n - 1)]


# ---------------------------------------------------------------- 1. MATERIALI (muri e pavimenti)
def plaster(rmp, seed, base=0.55):
    cols = [near(h) for h in rmp] if isinstance(rmp, (list, tuple)) else list(ramp(rmp))
    v = base + 0.22 * (pnoise(T, 16, seed) - 0.5) + 0.12 * (pnoise(T, 8, seed + 1) - 0.5)
    img = tones(v, cols)
    y, x = np.mgrid[0:T, 0:T]
    img[_hash(x, y, seed + 2) > 0.965] = cols[max(0, int(base * (len(cols) - 1)) - 1)]       # scrostature
    img[_hash(x, y, seed + 3) > 0.985] = cols[min(len(cols) - 1, int(base * (len(cols) - 1)) + 1)]
    return img


def bricks():
    cols = list(ramp("muro")); mortar = near("#d0af90"); mortar_d = near("#a17363")
    img = np.zeros((T, T, 3), np.uint8)
    y, x = np.mgrid[0:T, 0:T]
    row = y // 4; off = (row % 2) * 4
    bx = (x + off) // 8
    shade = 0.3 + 0.45 * _hash(bx % 4, row % 8, 5) + 0.1 * (pnoise(T, 8, 6) - 0.5)
    img[:] = tones(shade, cols)
    top = (y % 4 == 1)
    img[top & (_hash(x, y, 7) > 0.4)] = tones(shade + 0.15, cols)[top & (_hash(x, y, 7) > 0.4)]
    m = (y % 4 == 0) | ((x + off) % 8 == 0)
    img[m] = mortar
    img[m & (_hash(x, y, 8) > 0.7)] = mortar_d
    return img


def stone_wall():
    """Pietra a vista: pietre irregolari (celle di Voronoi periodiche), fughe scure, luce in alto a sinistra."""
    cols = list(ramp("pietra")); joint = near("#4d2d34")
    rng = np.random.default_rng(4)
    pts = rng.uniform(0, T, (14, 2))
    y, x = np.mgrid[0:T, 0:T]
    d = np.full((T, T, 2), 1e9); idx = np.zeros((T, T), int)
    for k, (px, py) in enumerate(pts):
        for ox in (-T, 0, T):
            for oy in (-T, 0, T):
                dd = np.hypot((x - px - ox) * 0.8, y - py - oy)
                closer = dd < d[..., 0]
                d[..., 1] = np.where(closer, d[..., 0], np.minimum(d[..., 1], dd))
                d[..., 0] = np.where(closer, dd, d[..., 0])
                idx = np.where(closer, k, idx)
    edge = d[..., 1] - d[..., 0]
    v = 0.35 + 0.4 * _hash(idx, 0, 9) + 0.15 * (pnoise(T, 8, 10) - 0.5)
    img = tones(v, cols)
    lit = (edge < 2.2) & (np.roll(edge, 1, 0) > edge)                    # bordo alto delle pietre più chiaro
    img[lit] = tones(v + 0.25, cols)[lit]
    img[edge < 1.1] = joint
    return img


def tufo():
    cols = list(ramp("ocra"))
    y, x = np.mgrid[0:T, 0:T]
    row = y // 8; off = (row % 2) * 8
    v = 0.5 + 0.18 * (_hash(((x + off) // 16) % 2, row % 4, 11) - 0.5) + 0.15 * (pnoise(T, 8, 12) - 0.5)
    img = tones(v, cols)
    img[_hash(x, y, 13) > 0.9] = cols[max(0, len(cols) // 2 - 1)]       # pori
    m = (y % 8 == 0) | ((x + off) % 16 == 0)
    img[m] = cols[max(0, len(cols) // 2 - 2)]
    return img


def travertine():
    cols = list(ramp("pietra"))
    y, x = np.mgrid[0:T, 0:T]
    band = np.sin(2 * np.pi * (y / 8 + 0.6 * pnoise(T, 16, 14)))
    v = 0.6 + 0.1 * (pnoise(T, 8, 15) - 0.5) - 0.2 * (band > 0.75)
    img = tones(v, cols)
    img[(_hash(x, y, 16) > 0.94) & (band > 0.2)] = cols[2]
    return img


def sampietrini():
    """Cubetti di porfido/basalto 6x6 con fughe scure, file sfalsate, luce in alto a sinistra."""
    cols = list(ramp("acciaio"))[:5]; gap = near("#120a0e")
    y, x = np.mgrid[0:T, 0:T]
    row = y // 8; off = (row % 2) * 4
    cx, cy = (x + off) % 8, y % 8
    sid = ((x + off) // 8) + 7 * row
    v = 0.35 + 0.35 * _hash(sid % 16, 0, 17) + 0.1 * (pnoise(T, 8, 18) - 0.5)
    v = v + 0.25 * ((cx <= 1) | (cy <= 1)) - 0.2 * ((cx >= 6) | (cy >= 6))
    img = tones(v, cols)
    img[(cx == 7) | (cy == 7)] = gap
    return img


def cotto():
    cols = list(ramp("muro")); grout = near("#d0af90")
    y, x = np.mgrid[0:T, 0:T]
    tid = (x // 16) + 2 * (y // 16)
    v = 0.45 + 0.25 * _hash(tid, 0, 19) + 0.14 * (pnoise(T, 8, 20) - 0.5) + 0.08 * (pnoise(T, 4, 21) - 0.5)
    img = tones(v, cols)
    img[(x % 16 == 0) | (y % 16 == 0)] = grout
    img[((x % 16 == 1) | (y % 16 == 1)) & ~((x % 16 == 0) | (y % 16 == 0))] = tones(v + 0.2, cols)[((x % 16 == 1) | (y % 16 == 1)) & ~((x % 16 == 0) | (y % 16 == 0))]
    return img


def maiolica():
    """Mattonella 32x32 a simmetria 4 (come quelle di Vietri/Capri): fondo bianco, motivo blu e giallo."""
    white, blue_d, blue, blue_l, yel, yel_d, green = C("#fff6ec", "#254987", "#336ba3", "#7bbbdc", "#f4d13c", "#dca024", "#6e8c30")
    img = np.zeros((T, T, 3), np.uint8); img[:] = white
    y, x = np.mgrid[0:T, 0:T] + 0.5
    u, v = np.abs(x - T / 2), np.abs(y - T / 2)                       # simmetria nei quattro quarti
    r = np.hypot(u, v)
    a = np.arctan2(v, u)
    petal = (r < 11) & (np.abs(np.sin(4 * a)) * 6 + 4 > r)               # fiore centrale a 8 petali
    img[petal] = blue
    img[petal & (r > 8)] = blue_d
    img[r < 3.2] = yel; img[r < 1.8] = yel_d
    corner = np.hypot(T / 2 - u, T / 2 - v)                               # quarti di fiore negli angoli
    img[(corner < 7.5) & (corner > 5.5)] = blue
    img[corner < 3.5] = yel
    leaf = (np.abs(u - v) < 1.2) & (r > 12) & (r < 17)
    img[leaf] = green
    img[(np.abs(u - v) < 0.6) & (r > 12) & (r < 17)] = blue_d
    ring = (r > 13.5) & (r < 14.5) & ~leaf
    img[ring & (_hash(x.astype(int), y.astype(int), 3) > 0.15)] = blue_l
    edge = (x < 1) | (y < 1)
    img[edge] = near("#d1c9cb")
    return img


def marble():
    cols = [near(h) for h in ("#aba1ac", "#d1c9cb", "#f4e1cd", "#fff6ec")]
    y, x = np.mgrid[0:T, 0:T]
    w = pnoise(T, 16, 22) * 2 + pnoise(T, 8, 23)
    vein = np.abs(np.sin(2 * np.pi * (x + y) / T + 4 * w))
    v = 0.75 + 0.15 * (pnoise(T, 8, 24) - 0.5)
    img = tones(v, cols)
    img[vein < 0.12] = cols[1]
    img[vein < 0.05] = cols[0]
    return img


def slabs():
    """Lastricato di pietra serena: lastre 16x10, fughe scure."""
    cols = list(ramp("grigi"))[:5]; gap = near("#564a68")
    y, x = np.mgrid[0:T, 0:T]
    row = y // 8; off = (row % 2) * 8
    sid = ((x + off) // 16) + 3 * row
    v = 0.35 + 0.3 * _hash(sid % 8, 0, 25) + 0.15 * (pnoise(T, 8, 26) - 0.5)
    img = tones(v, cols)
    img[(y % 8 == 0) | ((x + off) % 16 == 0)] = gap
    return img


def planks():
    cols = list(ramp("legno"))
    y, x = np.mgrid[0:T, 0:T]
    row = y // 6; off = (row * 11) % 32
    v = 0.4 + 0.25 * _hash(((x + off) // 32) + row, 0, 27) + 0.12 * np.sin((x + off) * 0.6 + pnoise(T, 8, 28) * 6)
    img = tones(v, cols)
    img[(y % 6 == 0)] = cols[0]
    img[((x + off) % 32 == 0) & (y % 6 != 0)] = cols[1]
    return img


MATERIALS = {
    "intonaco_ocra": lambda: plaster("ocra", 1), "intonaco_rosa": lambda: plaster("rosa", 2),
    "intonaco_giallo": lambda: plaster(("#ca8c43", "#eaa65a", "#f9d180", "#feebb9"), 3, 0.62),
    "intonaco_bianco": lambda: plaster(("#aba1ac", "#d1c9cb", "#f4e1cd", "#fff6ec"), 4, 0.72),
    "mattoni": bricks, "pietra_a_vista": stone_wall, "tufo": tufo, "travertino": travertine,
    "sampietrini": sampietrini, "cotto": cotto, "maiolica": maiolica, "marmo": marble,
    "lastricato": slabs, "parquet": planks,
}


# ---------------------------------------------------------------- 2. ACQUA ANIMATA (loop esatti)
def water(kind: str, n=12):
    y, x = np.mgrid[0:T, 0:T]
    out = []
    for f in range(n):
        ph = 2 * np.pi * f / n
        if kind == "mare":
            cols = [near(h) for h in ("#123953", "#1a556a", "#26797d", "#419c95")]
            w = 0.45 + 0.18 * np.sin(2 * np.pi * (x / 16 + y / 32) - ph + 2 * np.pi * pnoise(T, 16, 30)) \
                + 0.1 * np.sin(2 * np.pi * (2 * x / 32 - y / 16) + 2 * ph)
            img = tones(w, cols)
            crest = np.sin(2 * np.pi * (x / 32 + 2 * y / 32) - ph + 2 * np.pi * pnoise(T, 16, 31)) > 0.93
            img[crest] = near("#76c1ae"); img[crest & (_hash(x, y, f % 3) > 0.6)] = near("#fff6ec")
        elif kind == "fiume":
            cols = [near(h) for h in ("#1a556a", "#26797d", "#419c95", "#76c1ae")]
            # scorre verso destra: un giro intero del quadrotto per loop
            xs = (x - f * T / n)
            w = 0.45 + 0.2 * np.sin(2 * np.pi * (xs / 32 + 3 * y / 32) + 2 * np.pi * pnoise(T, 16, 32)) * 0.8
            img = tones(w, cols)
            streak = (np.sin(2 * np.pi * (xs / 32 + 2 * np.floor(y / 3) / 7)) > 0.95) & (y % 3 == 0)
            img[streak] = near("#b8deef")
        elif kind == "fontana":
            cols = [near(h) for h in ("#26797d", "#419c95", "#76c1ae", "#b8deef")]
            c1 = np.sin(2 * np.pi * (x / 16) + ph + 2 * np.pi * pnoise(T, 16, 33)) + np.sin(2 * np.pi * (y / 16) - ph + 2 * np.pi * pnoise(T, 16, 34))
            img = tones(0.4 + 0.12 * c1, cols)
            net = np.abs(c1) < 0.18                                       # reticolo di caustiche
            img[net] = near("#b8deef")
            img[net & (np.abs(c1) < 0.06)] = near("#fff6ec")
        else:                                                             # laguna (Venezia): verde calmo
            cols = [near(h) for h in ("#122b26", "#26797d", "#419c95", "#76c1ae")]
            w = 0.5 + 0.12 * np.sin(2 * np.pi * (y / 8) + ph + 2 * np.pi * pnoise(T, 16, 35)) + 0.08 * (pnoise(T, 8, 36) - 0.5)
            img = tones(w, cols)
            glint = (np.sin(2 * np.pi * (x / 32 + y / 8) - ph) > 0.97) & (y % 2 == 0)
            img[glint] = near("#b8deef")
        out.append(img)
    return out


WATER = ["mare", "fiume", "fontana", "laguna"]


# ---------------------------------------------------------------- 3. EFFETTI ANIMATI (RGBA)
def _rgba(h, w):
    return np.zeros((h, w, 4), np.uint8)


def _put(img, mask, col):
    img[mask, :3] = col; img[mask, 3] = 255


def puffs(kind: str, n=12):
    """Vapore (bianco, piccolo) o fumo (grigio, più grande): sbuffi che salgono, si allargano e svaniscono in dithering."""
    W_, H_ = (16, 32) if kind == "vapore" else (24, 48)
    cols = C("#d1c9cb", "#f4e1cd", "#fff6ec") if kind == "vapore" else C("#564a68", "#817788", "#aba1ac")
    y, x = np.mgrid[0:H_, 0:W_]
    th = BAYER[y % 4, x % 4]
    out = []
    k = 4                                                                  # sbuffi contemporanei
    for f in range(n):
        img = _rgba(H_, W_)
        for i in range(k):
            p = (i / k + f / n) % 1.0                                      # età dello sbuffo 0..1: periodico
            cy = H_ - 4 - p * (H_ - 8)
            cx = W_ / 2 + (W_ * 0.18) * np.sin(2 * np.pi * (p * 1.3 + i * 0.37))
            r = (2.0 + p * (W_ * 0.28))
            d = np.hypot(x - cx, (y - cy) * 1.1) / r
            alive = (1 - p) ** 1.2                                         # svanisce salendo (dithering)
            m = (d < 1) & (alive > th)
            tone = np.where(d < 0.45, 2, np.where(d < 0.8, 1, 0))
            tone = np.where((y - cy) > r * 0.3, np.maximum(tone - 1, 0), tone)   # sotto più scuro
            for t_ in range(3):
                _put(img, m & (tone == t_), cols[t_])
        out.append(img)
    return out


def gas_flame(n=8):
    """Corona di fiammelle blu del fornello, vista di fronte (32x12)."""
    W_, H_ = 32, 12
    y, x = np.mgrid[0:H_, 0:W_]
    cols = C("#254987", "#336ba3", "#4994c6", "#7bbbdc", "#b8deef")
    out = []
    for f in range(n):
        img = _rgba(H_, W_)
        for i in range(8):
            cx = 2 + i * 4
            hgt = 7 + 2.5 * np.sin(2 * np.pi * (f / n + i * 0.37)) + (1 if i % 2 else 0)
            hh = (H_ - 1 - y) / max(1, hgt)
            m = (hh >= 0) & (hh <= 1) & (np.abs(x - cx) <= 1.6 * (1 - hh ** 1.5))
            tone = np.clip((hh * 4).astype(int), 0, 3)
            for t_ in range(4):
                _put(img, m & (tone == t_), cols[3 - t_] if t_ else cols[4])
        _put(img, (y == H_ - 1) & (x % 4 != 3), cols[1])
        out.append(img)
    return out


def fire(n=8):
    """Fuoco di legna (forno, camino): lingue che tremolano, nucleo chiaro, bordo rosso scuro (24x32)."""
    W_, H_ = 24, 32
    y, x = np.mgrid[0:H_, 0:W_]
    cols = C("#7a1414" if False else "#6e201c", "#ac1f1f", "#e95631", "#ee8049", "#f4d13c", "#fceb7d")
    out = []
    for f in range(n):
        img = _rgba(H_, W_)
        heat = np.zeros((H_, W_))
        for i in range(5):
            cx = 4 + i * 4 + 1.2 * np.sin(2 * np.pi * (f / n * 2 + i * 0.3))
            hgt = (18 + 8 * np.sin(2 * np.pi * (f / n + i * 0.21)) + (6 if i == 2 else 0))
            hh = (H_ - 1 - y) / hgt
            wdt = 3.4 * (1 - np.clip(hh, 0, 1)) ** 0.8
            sway = 1.5 * np.sin(2 * np.pi * (hh * 1.2 - f / n))
            heat = np.maximum(heat, np.where((hh >= 0) & (hh <= 1), np.clip(1 - np.abs(x - cx - sway) / (wdt + 1e-3), 0, 1) * (1 - hh * 0.6), 0))
        th = BAYER[y % 4, x % 4]
        lv = heat * 5 + (th - 0.5) * 0.8
        for t_ in range(6):
            _put(img, (heat > 0.02) & (np.clip(lv, 0, 5.99).astype(int) == t_), cols[t_])
        # scintille
        for s in range(3):
            p = (s / 3 + f / n) % 1
            sy, sx = int(H_ - 10 - p * 20), int(W_ / 2 + 7 * np.sin(2 * np.pi * (s * 0.4 + p)))
            if 0 <= sy < H_ and 0 <= sx < W_ and p < 0.8:
                _put(img, (y == sy) & (x == sx), cols[5])
        out.append(img)
    return out


FX = {"vapore": lambda: puffs("vapore"), "fumo": lambda: puffs("fumo"), "fiamma_gas": gas_flame, "fuoco": fire}


# ---------------------------------------------------------------- 4. OGGETTI DA STRADA (RGBA, contorno scuro)
INK = near("#120a0e")


def _outline(img):
    a = img[..., 3] > 0
    p = np.pad(a, 1)
    ring = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~a
    img[ring, :3] = INK; img[ring, 3] = 255
    return img


def _canvas(w, h):
    return _rgba(h + 2, w + 2), np.mgrid[0:h + 2, 0:w + 2]


def _ell(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def _rect(x, y, x0, y0, x1, y1):
    return (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)


def _shade_cyl(mask, x, x0, x1, cols, img):
    """Ombreggiatura di un cilindro verticale: chiaro a sinistra (luce alto-sinistra), scuro a destra."""
    u = np.clip((x - x0) / max(1, x1 - x0), 0, 1)
    idx = np.where(u < 0.3, 2, np.where(u < 0.7, 1, 0))
    for i, c in enumerate(cols):
        _put(img, mask & (idx == i), c)


def lampione():
    """Lampione in ghisa a una lanterna (16x64)."""
    img, (y, x) = _canvas(16, 64)
    iron = C("#120a0e", "#202755", "#564a68")
    _shade_cyl(_rect(x, y, 7, 16, 9, 58), x, 7, 9, [iron[1], iron[2], iron[2]][::-1][::-1], img)
    _put(img, _rect(x, y, 5, 56, 11, 60) | _rect(x, y, 4, 60, 12, 64), iron[1])          # base
    _put(img, _rect(x, y, 5, 57, 6, 63), iron[2])
    _put(img, _rect(x, y, 6, 30, 10, 31) | _rect(x, y, 6, 44, 10, 45), iron[2])            # anelli
    lantern = (y >= 6) & (y <= 15) & (np.abs(x - 8) <= 2 + (y - 6) * 0.35)
    glass = lantern & (np.abs(x - 8) <= 1 + (y - 6) * 0.3) & (y >= 7) & (y <= 14)
    _put(img, lantern, iron[1])
    _put(img, glass, near("#fceb7d")); _put(img, glass & (x <= 7), near("#fff6ec"))
    _put(img, _rect(x, y, 4, 4, 12, 6), iron[1]); _put(img, _rect(x, y, 7, 1, 9, 3), iron[1])
    _put(img, _rect(x, y, 5, 4, 7, 4), iron[2])
    return _outline(img)


def lanterna_muro():
    """Lanterna a muro con braccio in ferro battuto (24x24)."""
    img, (y, x) = _canvas(24, 24)
    iron = C("#120a0e", "#202755", "#564a68")
    _put(img, _rect(x, y, 1, 3, 3, 13), iron[1])                                          # piastra al muro
    arm = (np.abs(y - 6 - 0.0 * x) <= 0.6) & (x >= 3) & (x <= 16)
    curl = np.abs(np.hypot(x - 8, y - 10) - 3) < 0.7
    _put(img, arm | (curl & (y > 8)), iron[1])
    lantern = (y >= 8) & (y <= 19) & (np.abs(x - 16) <= 2 + (y - 8) * 0.25)
    glass = lantern & (np.abs(x - 16) <= 1 + (y - 8) * 0.2) & (y >= 9) & (y <= 18)
    _put(img, _rect(x, y, 15, 6, 17, 8), iron[1])
    _put(img, lantern, iron[1]); _put(img, glass, near("#fceb7d")); _put(img, glass & (x <= 15), near("#fff6ec"))
    _put(img, _rect(x, y, 13, 19, 19, 20), iron[1])
    return _outline(img)


def scooter(body="#76c1ae", shade_="#419c95", hi="#b8deef"):
    """Scooter italiano anni '60 visto di lato (48x32): scudo, pedana, scocca tonda dietro, sella, ruote piccole."""
    img, (y, x) = _canvas(48, 32)
    b, s, h = near(body), near(shade_), near(hi)
    tire, rim, seat, chrome = near("#120a0e"), near("#aba1ac"), near("#4b2c0f"), near("#d1c9cb")
    rear = _ell(x, y, 33, 18, 12, 8.5) & (y <= 24)                       # scocca posteriore tonda
    _put(img, rear, b); _put(img, rear & (y > 19), s); _put(img, rear & (y < 13) & (x < 33), h)
    _put(img, _ell(x, y, 31, 18, 5, 3.2) & rear, s)                       # sportello motore
    floor_ = _rect(x, y, 10, 22, 26, 24)
    _put(img, floor_, b); _put(img, _rect(x, y, 10, 24, 26, 24), s)
    shield = (x >= 8) & (x <= 13) & (y >= 6) & (y <= 23) & (x - 8 >= (y - 23) * -0.12)
    _put(img, shield, b); _put(img, shield & (x <= 9), h); _put(img, shield & (x >= 12), s)
    _put(img, _rect(x, y, 9, 2, 11, 6), chrome)                            # sterzo
    _put(img, _rect(x, y, 6, 2, 16, 3), chrome); _put(img, _rect(x, y, 6, 1, 8, 3), seat)
    _put(img, _ell(x, y, 10, 4, 2.2, 1.8), h)                               # faro sul manubrio
    _put(img, _ell(x, y, 34, 9, 8, 2.6) & (y <= 10), seat); _put(img, _rect(x, y, 27, 10, 41, 10), seat)
    front_mud = _ell(x, y, 10, 25, 5.5, 4) & (y <= 25) & ~_ell(x, y, 10, 27, 4, 4)
    _put(img, front_mud, b)
    for cx in (10, 35):                                                     # ruote
        w = _ell(x, y, cx, 28, 4, 4)
        _put(img, w, tire); _put(img, _ell(x, y, cx, 28, 2, 2), rim); _put(img, _ell(x, y, cx, 28, 0.8, 0.8), tire)
    _put(img, _rect(x, y, 44, 15, 45, 17), near("#d23424"))                 # fanalino
    return _outline(img)


def tavolino():
    """Tavolino rotondo da bar con due sedie bistrot (48x32), vista frontale leggermente dall'alto."""
    img, (y, x) = _canvas(48, 32)
    iron = C("#120a0e", "#202755", "#564a68")
    marble_ = C("#aba1ac", "#d1c9cb", "#fff6ec")
    top = _ell(x, y, 24, 12, 10, 2.6)
    _put(img, top, marble_[2]); _put(img, top & (y >= 13), marble_[1])
    _put(img, _rect(x, y, 14, 13, 34, 14) & ~top, marble_[0])
    _put(img, _rect(x, y, 23, 15, 25, 28), iron[1]); _put(img, _rect(x, y, 23, 15, 23, 28), iron[2])
    _put(img, _ell(x, y, 24, 30, 6, 1.6), iron[1])
    for sx, d in ((6, 1), (42, -1)):                                        # sedie viste di 3/4
        legs = _rect(x, y, sx - 3, 20, sx - 3, 31) | _rect(x, y, sx + 3, 20, sx + 3, 31)
        back = (np.abs(np.hypot(x - sx, y - 10) - 5) < 0.8) & (y <= 12)
        posts = _rect(x, y, sx - 5, 10, sx - 5, 20) | _rect(x, y, sx + 5, 10, sx + 5, 20)
        seat_ = _ell(x, y, sx, 19.5, 5.5, 1.8)
        _put(img, legs | back | posts, iron[1]); _put(img, seat_, near("#ae5835")); _put(img, seat_ & (y < 19.5), near("#d27c50"))
    cup = _rect(x, y, 20, 8, 22, 10)
    _put(img, cup, marble_[2]); _put(img, _rect(x, y, 23, 9, 23, 9), marble_[2])
    glass = _rect(x, y, 27, 6, 29, 10)
    _put(img, glass, near("#ee8049")); _put(img, _rect(x, y, 27, 6, 29, 6), near("#f9d180"))   # aperitivo
    return _outline(img)


def balcone():
    """Balcone con ringhiera in ferro e fioriera di gerani (48x40), da appoggiare a un muro."""
    img, (y, x) = _canvas(48, 40)
    iron, slab = C("#120a0e", "#202755"), C("#aba1ac", "#d1c9cb", "#817788")
    _put(img, _rect(x, y, 0, 34, 48, 36), slab[1]); _put(img, _rect(x, y, 0, 37, 48, 38), slab[2])     # lastra
    _put(img, _rect(x, y, 2, 39, 4, 40) | _rect(x, y, 44, 39, 46, 40), slab[2])                       # mensole
    rail = _rect(x, y, 1, 16, 47, 17) | _rect(x, y, 1, 32, 47, 33) | ((x % 4 == 1) & (y >= 16) & (y <= 33))
    curls = (np.abs(np.hypot((x % 8) - 4, y - 25) - 2.2) < 0.6) & (x > 2) & (x < 46)
    _put(img, rail | curls, iron[1])
    box = _rect(x, y, 3, 11, 45, 15)
    _put(img, box, near("#ae5835")); _put(img, _rect(x, y, 3, 11, 45, 11), near("#d27c50")); _put(img, _rect(x, y, 3, 15, 45, 15), near("#833d26"))
    leaves = np.zeros_like(box)
    for i in range(12):
        lx, ly = 4 + i * 3.6, 9 + (i % 3) - 1
        leaves |= _ell(x, y, lx, ly, 2.4, 2.0)
    _put(img, leaves & (y <= 11), near("#367331")); _put(img, leaves & (y <= 8) & (x % 3 == 0), near("#4c923e"))
    for i in range(9):                                                      # fiori rossi e rosa
        fx, fy = 5 + i * 4.8 + (i % 2), 4 + (i % 3) * 1.5
        col = near("#d23424") if i % 3 else near("#e99a9d")
        fl = _ell(x, y, fx, fy, 1.8, 1.6)
        _put(img, fl, col); _put(img, fl & (x < fx) & (y < fy), near("#f3bea1") if i % 3 == 0 else near("#e95631"))
    return _outline(img)


def vaso(kind="basilico"):
    """Vaso di terracotta con basilico o geranio (16x20)."""
    img, (y, x) = _canvas(16, 20)
    pot = (y >= 11) & (y <= 19) & (np.abs(x - 8) <= 5 - (y - 11) * 0.25)
    _put(img, pot, near("#ae5835")); _put(img, pot & (x <= 5), near("#d27c50")); _put(img, pot & (x >= 11), near("#833d26"))
    _put(img, _rect(x, y, 2, 10, 14, 12), near("#d27c50")); _put(img, _rect(x, y, 2, 12, 14, 12), near("#833d26"))
    leaves = np.zeros_like(pot)
    for i, (lx, ly) in enumerate([(5, 7), (8, 5), (11, 7), (6, 3), (10, 3), (8, 8), (4, 9), (12, 9)]):
        leaves |= _ell(x, y, lx, ly, 2.2, 1.8)
    _put(img, leaves, near("#367331")); _put(img, leaves & (y <= 5), near("#4c923e")); _put(img, leaves & (y <= 3) & (x < 9), near("#7cba44"))
    if kind == "geranio":
        for fx, fy in ((6, 2), (10, 3), (8, 6)):
            fl = _ell(x, y, fx, fy, 1.8, 1.5)
            _put(img, fl, near("#d23424")); _put(img, fl & (y < fy), near("#e95631"))
    return _outline(img)


PROPS = {"lampione": lampione, "lanterna_muro": lanterna_muro, "scooter_menta": scooter,
         "scooter_rosso": lambda: scooter("#d23424", "#ac1f1f", "#e95631"),
         "scooter_azzurro": lambda: scooter("#7bbbdc", "#4994c6", "#b8deef"),
         "tavolino_bar": tavolino, "balcone_gerani": balcone, "vaso_basilico": vaso, "vaso_geranio": lambda: vaso("geranio")}


# ---------------------------------------------------------------- 5. FINESTRE (32x48) e PERSIANE in legno verde
WIN_W, WIN_H = 32, 48


def shutter_leaf(w=16, h=WIN_H, seed=1):
    """Anta di persiana in legno verde: cornice, stecche orizzontali (luce sopra, ombra sotto), venatura del legno."""
    g = [near(c) for c in ("#122b26", "#25552b", "#367331", "#4c923e", "#78a860")]
    y, x = np.mgrid[0:h, 0:w]
    slat = (y - 3) % 3                                      # stecche alte 3 px: luce sopra, corpo, ombra sotto
    grain = _hash(x // 3 + seed * 7, y // 3, 40) > 0.7     # venatura: qualche tratto più scuro lungo la stecca
    img = np.empty((h, w, 3), np.uint8)
    img[:] = g[3]
    img[slat == 0] = g[4]
    img[slat == 2] = g[1]
    img[(slat == 1) & grain] = g[2]
    frame = (x <= 1) | (x >= w - 2) | (y <= 2) | (y >= h - 3) | (np.abs(y - h // 2) <= 1)
    fv = 0.5 + 0.1 * np.sin(y * 0.9 + seed) - 0.25 * ((x == w - 2) | (y == h - 3))
    img[frame] = tones(fv, g[1:])[frame]
    img[(x == 0) | (x == w - 1) | (y == 0) | (y == h - 1)] = g[0]
    img[(x == 1) & ~((y == 0) | (y == h - 1))] = g[3]               # luce sul bordo sinistro
    img[(y == h // 2 - 1) & (x > 1) & (x < w - 2)] = g[3]
    img[h // 2 - 4:h // 2 - 1, w - 4:w - 3] = near("#120a0e")          # maniglia / fermo
    return img


def pnoise_rect(w, h, cell, seed):
    t = max(w, h)
    t = ((t + cell - 1) // cell) * cell
    return pnoise(t, cell, seed, size=t)[:h, :w]


def shutter_closed():
    return np.concatenate([shutter_leaf(16, WIN_H, 1), shutter_leaf(16, WIN_H, 2)[:, ::-1]], 1)


def window(kind="vetro"):
    """Finestra a due ante: cornice bianca, traverse, vetro con riflessi del cielo; tende chiuse o aperte."""
    W_, H_ = WIN_W, WIN_H
    y, x = np.mgrid[0:H_, 0:W_]
    white = [near(c) for c in ("#817788", "#aba1ac", "#d1c9cb", "#fff6ec")]
    glass = [near(c) for c in ("#120a0e", "#123953", "#1a556a", "#336ba3", "#4994c6", "#7bbbdc", "#b8deef")]
    img = np.zeros((H_, W_, 3), np.uint8)
    # vetro: interno scuro in basso, riflesso del cielo in alto, sfumato a bande
    v = 0.75 - 0.55 * (y / H_)
    img[:] = tones(v, glass[1:6])
    # interno della stanza visto attraverso (solo "vetro"): soffitto scuro e un quadro appeso
    if kind == "vetro":
        img[(y > H_ * 0.55)] = tones(np.full((H_, W_), 0.18), glass[0:3])[(y > H_ * 0.55)]
    if kind == "tende_chiuse":
        cur = [near(c) for c in ("#aba1ac", "#d1c9cb", "#f4e1cd", "#fff6ec")]
        fold = 0.55 + 0.35 * np.sin(2 * np.pi * x / 4) - 0.15 * (y / H_)
        img[:] = tones(fold, cur)
        img[(y >= H_ - 6) & ((x + y) % 3 == 0)] = cur[1]          # orlo
    if kind == "tende_aperte":
        cur = [near(c) for c in ("#aba1ac", "#d1c9cb", "#f4e1cd", "#fff6ec")]
        img[(y > H_ * 0.5)] = tones(np.full((H_, W_), 0.2), glass[0:3])[(y > H_ * 0.5)]
        for cx, sgn in ((3, 1), (W_ - 4, -1)):                     # tende raccolte ai lati, legate a metà
            wid = np.where(y < H_ * 0.55, 6 - 3.5 * (y / (H_ * 0.55)) ** 2, 2.5 + 2.5 * (y - H_ * 0.55) / (H_ * 0.45))
            m = (np.abs(x - cx) <= wid) & (y >= 3) & (y <= H_ - 3)
            fold = 0.6 + 0.3 * np.sin(2 * np.pi * (x - cx) / 3)
            img[m] = tones(fold, cur)[m]
            tie = (np.abs(y - H_ * 0.55) <= 0.6) & (np.abs(x - cx) <= 3)
            img[tie] = near("#d23424")
    # riflessi diagonali sul vetro (sempre, anche davanti alle tende)
    refl = (((x + y) % 23) < 2) & (y < H_ * 0.7) & ((x + y) % 46 < 23)
    img[refl] = glass[6] if kind != "tende_chiuse" else white[3]
    img[(((x + y) % 23) == 3) & (y < H_ * 0.6) & ((x + y) % 46 < 23) & (kind != "tende_chiuse")] = glass[5]
    # telaio: cornice esterna, montante centrale, traverse a 1/3 e 2/3
    frame = (x <= 1) | (x >= W_ - 2) | (y <= 1) | (y >= H_ - 2) | (np.abs(x - W_ / 2 + 0.5) <= 1)
    bars = ((y == H_ // 3) | (y == 2 * H_ // 3)) & ~frame
    img[frame | bars] = white[2]
    img[((x == 0) | (y == 0)) | ((np.abs(x - W_ / 2 + 0.5) <= 1) & (x == W_ // 2 - 1))] = white[3]       # luce
    img[(x == W_ - 1) | (y == H_ - 1) | ((x == W_ // 2) & ~((y == 0) | (y == H_ - 1)))] = white[1]      # ombra
    img[bars & (np.roll(bars, -1, 0) == False) & False] = white[1]
    img[(y == H_ // 3 + 1) | (y == 2 * H_ // 3 + 1)] = np.where(frame[(y == H_ // 3 + 1) | (y == 2 * H_ // 3 + 1)][:, None], img[(y == H_ // 3 + 1) | (y == 2 * H_ // 3 + 1)], white[0])
    img[H_ // 2 - 2:H_ // 2 + 1, W_ // 2 + 1] = near("#dca024")       # maniglia in ottone
    return img


WINDOWS = {"persiana": shutter_leaf, "persiana_chiusa": shutter_closed, "finestra_vetro": lambda: window("vetro"),
           "finestra_tende_chiuse": lambda: window("tende_chiuse"), "finestra_tende_aperte": lambda: window("tende_aperte")}


# ---------------------------------------------------------------- salvataggio e caricamento
def export():
    cat = json.loads((ASSETS / "catalog.json").read_text()) if (ASSETS / "catalog.json").exists() else {}
    for g in ("materials", "water", "fx", "props", "windows"):
        (ASSETS / g).mkdir(parents=True, exist_ok=True)
    cat["materials"] = {}
    for n, fn in MATERIALS.items():
        Image.fromarray(fn()).save(ASSETS / "materials" / f"{n}.png")
        cat["materials"][n] = {"file": f"materials/{n}.png", "tile": T}
    cat["water"] = {}
    for n in WATER:
        fr = water(n)
        Image.fromarray(np.concatenate(fr, 1)).save(ASSETS / "water" / f"{n}.png")
        cat["water"][n] = {"file": f"water/{n}.png", "tile": T, "frames": len(fr), "fps": 8}
    cat["fx"] = {}
    for n, fn in FX.items():
        fr = fn()
        Image.fromarray(np.concatenate(fr, 1), "RGBA").save(ASSETS / "fx" / f"{n}.png")
        cat["fx"][n] = {"file": f"fx/{n}.png", "size": [fr[0].shape[1], fr[0].shape[0]], "frames": len(fr), "fps": 12}
    cat["props"] = {}
    for n, fn in PROPS.items():
        im = fn()
        Image.fromarray(im, "RGBA").save(ASSETS / "props" / f"{n}.png")
        cat["props"][n] = {"file": f"props/{n}.png", "size": [im.shape[1], im.shape[0]]}
    cat["windows"] = {}
    for n, fn in WINDOWS.items():
        im = fn()
        Image.fromarray(im).save(ASSETS / "windows" / f"{n}.png")
        cat["windows"][n] = {"file": f"windows/{n}.png", "size": [im.shape[1], im.shape[0]]}
    (ASSETS / "catalog.json").write_text(json.dumps(cat, indent=1, ensure_ascii=False))
    return cat


@lru_cache(maxsize=None)
def _catalog():
    return json.loads((ASSETS / "catalog.json").read_text())


@lru_cache(maxsize=None)
def _image(rel):
    return np.asarray(Image.open(ASSETS / rel))


def load(group: str, name: str) -> np.ndarray:
    """Texture fissa dalla libreria (copia). Per acqua ed effetti restituisce il primo fotogramma."""
    e = _catalog()[group][name]
    a = _image(e["file"])
    if "frames" in e:
        fw = a.shape[1] // e["frames"]
        a = a[:, :fw]
    return a.copy()


def frames(group: str, name: str) -> list:
    e = _catalog()[group][name]
    a = _image(e["file"])
    fw = a.shape[1] // e["frames"]
    return [a[:, i * fw:(i + 1) * fw].copy() for i in range(e["frames"])]


def frame_at(group: str, name: str, t: float) -> np.ndarray:
    """Fotogramma dell'animazione al tempo t (secondi), in loop."""
    e = _catalog()[group][name]
    fr = frames(group, name)
    return fr[int(t * e["fps"]) % e["frames"]]


def tiled(tile: np.ndarray, w: int, h: int, ox: int = 0, oy: int = 0) -> np.ndarray:
    """Riempie un'area w x h ripetendo il quadrotto (ox, oy = scorrimento in pixel interi)."""
    th, tw = tile.shape[:2]
    reps = (h // th + 2, w // tw + 2) + ((1,) if tile.ndim == 3 else ())
    big = np.tile(tile, reps)
    return big[oy % th:oy % th + h, ox % tw:ox % tw + w].copy()


def blit(frame: np.ndarray, spr: np.ndarray, x: int, y: int) -> np.ndarray:
    h, w = spr.shape[:2]
    H_, W_ = frame.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if x1 > x0 and y1 > y0:
        s = spr[y0 - y:y1 - y, x0 - x:x1 - x]
        m = s[..., 3] > 0 if s.shape[-1] == 4 else np.ones(s.shape[:2], bool)
        frame[y0:y1, x0:x1][m] = s[..., :3][m]
    return frame


# ---------------------------------------------------------------- prove da guardare
def _label(img, text, x, y):
    from engine.gfx import font
    mk = np.asarray(font.render_mask(text, "sans", 1)[0], bool)
    h, w = mk.shape
    p = np.pad(mk, 1); ring = np.zeros_like(p)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            ring |= np.roll(np.roll(p, dy, 0), dx, 1)
    sub = img[y - 1:y + h + 1, x - 1:x + w + 1]
    if sub.shape[:2] == p.shape:
        sub[ring] = (18, 10, 14); sub[p] = (255, 246, 236)


def window_preview():
    """Le texture delle finestre da sole (4x) e montate su un muro d'intonaco: vetro, tende chiuse, tende aperte,
    persiane chiuse; davanzale e cornice di travertino."""
    out = ROOT / "output"
    names = list(WINDOWS)
    pad = 6
    row1 = []
    for n in names:
        im = load("windows", n)
        cell = np.full((WIN_H + 14, 46, 3), 24, np.uint8)
        cell[2:2 + im.shape[0], (46 - im.shape[1]) // 2:(46 - im.shape[1]) // 2 + im.shape[1]] = im
        row1.append(cell)
    top = np.concatenate(row1, 1)
    for i, n in enumerate(["anta", "2 ante", "vetro", "tende", "aperte"]):
        _label(top, n, i * 46 + 3, WIN_H + 4)
    WW = 8 + 3 * 74
    top = np.concatenate([top, np.full((top.shape[0], WW - top.shape[1], 3), 24, np.uint8)], 1)
    wall = tiled(load("materials", "intonaco_ocra"), WW, 70)
    trav = load("materials", "travertino")
    leaf = load("windows", "persiana")
    for i, kind in enumerate(["finestra_vetro", "finestra_tende_chiuse", "finestra_tende_aperte"]):
        x0 = 8 + i * 74 + 19
        y0 = 14
        wall[y0 - 3:y0 + WIN_H + 4, x0 - 3:x0 + WIN_W + 3] = tiled(trav, WIN_W + 6, WIN_H + 7)       # cornice in pietra
        wall[y0:y0 + WIN_H, x0:x0 + WIN_W] = load("windows", kind)
        wall[y0 + WIN_H + 1:y0 + WIN_H + 4, x0 - 5:x0 + WIN_W + 5] = near("#d1c9cb")               # davanzale
        wall[y0 + WIN_H + 3, x0 - 5:x0 + WIN_W + 5] = near("#817788")
        wall[y0:y0 + WIN_H, x0 - 19:x0 - 3] = leaf                                                  # persiane aperte
        wall[y0:y0 + WIN_H, x0 + WIN_W + 3:x0 + WIN_W + 19] = leaf[:, ::-1]
    sheet = np.concatenate([top, np.full((4, top.shape[1], 3), 24, np.uint8), wall], 0)
    Image.fromarray(sheet).resize((sheet.shape[1] * 5, sheet.shape[0] * 5), Image.NEAREST).save(out / "libreria_finestre.png")


def previews():
    out = ROOT / "output"
    # materiali: ogni quadrotto ripetuto 2x2 (64x64), 4 per riga
    names = list(MATERIALS)
    cols, cell = 3, 88
    rows = (len(names) + cols - 1) // cols
    sheet = np.full((rows * (cell + 14) + 4, cols * (cell + 4) + 4, 3), 24, np.uint8)
    for i, n in enumerate(names):
        r, c = divmod(i, cols)
        x0, y0 = 4 + c * (cell + 4), 4 + r * (cell + 14)
        sheet[y0:y0 + cell, x0:x0 + cell] = tiled(load("materials", n), cell, cell)
        _label(sheet, n.replace("_", " "), x0 + 1, y0 + cell + 3)
    Image.fromarray(sheet).resize((sheet.shape[1] * 4, sheet.shape[0] * 4), Image.NEAREST).save(out / "libreria_materiali.png")
    # oggetti su una via: muro d'intonaco, zoccolo di pietra, marciapiede di sampietrini, cielo della libreria
    from engine.gfx import sky as SKY
    sc = SKY.base("giorno").copy()
    sc[140:400] = tiled(load("materials", "intonaco_ocra"), 270, 260)
    sc[140:146] = near("#ad6434") if False else sc[140:146]
    sc[360:400] = tiled(load("materials", "travertino"), 270, 40)
    sc[400:480] = tiled(load("materials", "sampietrini"), 270, 80)
    for wx in (40, 170):                                                    # finestre con persiane
        sc[190:250, wx:wx + 44] = near("#2a1018") if False else near("#3e171e")
        sc[190:250, wx:wx + 10] = tiled(load("materials", "parquet"), 10, 60) * 0 + near("#367331")
        sc[190:250, wx + 34:wx + 44] = near("#367331")
    blit(sc, load("props", "balcone_gerani"), 38, 214)
    blit(sc, load("props", "balcone_gerani"), 168, 214)
    blit(sc, load("props", "lanterna_muro"), 112, 270)
    blit(sc, load("props", "lampione"), 238, 338)
    blit(sc, load("props", "tavolino_bar"), 118, 372)
    blit(sc, load("props", "scooter_menta"), 20, 372)
    blit(sc, load("props", "vaso_basilico"), 92, 384)
    blit(sc, load("props", "vaso_geranio"), 176, 384)
    Image.fromarray(sc).resize((1080, 1920), Image.NEAREST).save(out / "libreria_via.png")
    # oggetti da soli su sfondo neutro
    ps = list(PROPS)
    sheet = np.full((210, 270, 3), 40, np.uint8)
    x, y, rowh = 6, 6, 0
    for n in ps:
        im = load("props", n)
        if x + im.shape[1] > 266:
            x, y, rowh = 6, y + rowh + 14, 0
        blit(sheet, im, x, y)
        _label(sheet, n.split("_")[0], x, y + im.shape[0] + 2)
        x += max(im.shape[1], 40) + 8; rowh = max(rowh, im.shape[0])
    Image.fromarray(sheet[:y + rowh + 14]).resize((1080, (y + rowh + 14) * 4), Image.NEAREST).save(out / "libreria_oggetti.png")
    # animati: acqua (2x2 ripetuta) ed effetti, 3 s in loop, 1080x1920
    fps, dur = 24, 3.0
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "270x480", "-r", str(fps), "-i", "-",
                          "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-vf", "scale=1080:1920:flags=neighbor",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-movflags", "+faststart",
                          str(out / "libreria_animati.mp4")], stdin=subprocess.PIPE)
    for f in range(int(fps * dur)):
        t = f / fps
        img = np.full((480, 270, 3), 24, np.uint8)
        for i, n in enumerate(WATER):
            r, c = divmod(i, 2)
            x0, y0 = 10 + c * 130, 10 + r * 112
            img[y0:y0 + 96, x0:x0 + 120] = tiled(frame_at("water", n, t)[..., :3], 120, 96)
            _label(img, n, x0 + 2, y0 + 98)
        # fornello acceso, fumo da un comignolo, vapore da una tazzina, fuoco del forno
        stage = img[240:480]
        stage[:] = tiled(load("materials", "cotto"), 270, 240)
        stage[:120] = tiled(load("materials", "intonaco_bianco"), 270, 120)
        blit(img, np.dstack([tiled(near("#3a3440")[None, None].repeat(1, 0), 40, 6), np.full((6, 40), 255, np.uint8)]), 24, 330)
        blit(img, frame_at("fx", "fiamma_gas", t), 28, 318)
        _label(img, "fiamma gas", 18, 340)
        img[290:330, 100:150] = near("#3e171e")
        blit(img, frame_at("fx", "fuoco", t), 113, 298)
        _label(img, "fuoco", 108, 334)
        blit(img, frame_at("fx", "fumo", t), 190, 256)
        img[304:330, 192:212] = near("#ae5835")
        _label(img, "fumo", 186, 334)
        img[420:428, 60:70] = near("#fff6ec")
        blit(img, frame_at("fx", "vapore", t), 57, 388)
        _label(img, "vapore", 48, 432)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()


if __name__ == "__main__":
    cat = export()
    _catalog.cache_clear(); _image.cache_clear()
    previews()
    window_preview()
    print("libreria:", {k: len(v) for k, v in cat.items()})
    print("prove: output/libreria_materiali.png, libreria_oggetti.png, libreria_via.png, libreria_animati.mp4")
