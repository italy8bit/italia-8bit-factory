"""BIBBIA DELLE TEXTURE 8BIT ITALY (regole in docs/texture_bible.md).

La stessa grana dello sfondo blueprint (blocchi 2x2 più scuri, puntini a griglia, stelline a croce, ordine Bayer)
viene stesa su OGNI superficie, scurendo i pixel di UN gradino nella loro famiglia di colore. Quanta grana va
dove lo decide il codice in base all'ombra del pixel:
  luce        10%  dei pixel (tutte le texture)
  ombra       50%  (zone ombreggiate)
  ombra fonda 70%  (zone ancora più in ombra)
L'ombra si legge dal colore stesso: ogni colore ha una "famiglia" (stessa tinta) e la sua posizione dal più scuro
al più chiaro della famiglia dice se è luce, ombra o ombra fonda. Niente maschere a mano: funziona su qualunque
fotogramma già in tavolozza (3D, 2D, figure Anatomy). La grana è fissa sullo schermo come il dithering del progetto
(regola "pixel stabili"): i livelli sono annidati (il 10% è dentro il 50%, il 50% dentro il 70%).

Uso nel codice:   frame = texture_bible.apply(frame)                     # livelli standard
                   frame = texture_bible.apply(frame, levels=(0.1, 0.5, 0.7), protect=maschera)
Nel JSON di un video 3D: "texture_bible": true  (oppure {"levels": [0.1, 0.5, 0.7]}).
Prova: python3 -m engine.gfx.texture_bible output/<nome>_frame0.png  -> output/texture_bible_<nome>.png
"""
from __future__ import annotations

import colorsys
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

LEVELS = (0.10, 0.50, 0.70)                 # luce, ombra, ombra fonda
SHADE_AT, DEEP_AT = 0.5, 0.25              # posizione nella famiglia sotto cui è ombra / ombra fonda
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
ROOT = Path(__file__).resolve().parents[2]


def _hash(x, y, s):
    h = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 0xFFFFFFFF


@lru_cache(maxsize=4)
def rank_map(h: int, w: int, seed: int = 8) -> np.ndarray:
    """Ordine di comparsa della grana per ogni pixel dello schermo, 0..1 uniforme.
    Prima le stelline e i puntini a griglia, poi i blocchi 2x2 mescolati all'ordine Bayer."""
    y, x = np.mgrid[0:h, 0:w]
    raw = 0.6 * _hash(x // 2, y // 2, seed) + 0.4 * BAYER[y % 4, x % 4]
    raw = raw + 0.1                                            # lascia spazio ai motivi in testa alla fila
    dots = (x % 10 == 5) & (y % 10 == 5)
    raw[dots] = 0.02 + 0.03 * _hash(x[dots], y[dots], seed + 1)
    # stelline a croce (5 pixel) su una griglia larga, sfalsata
    dx, dy = x % 50 - 25, (y - 15) % 50 - 25
    star = ((np.abs(dx) <= 1) & (dy == 0)) | ((dx == 0) & (np.abs(dy) <= 1))
    raw[star] = 0.01 * _hash(x[star], y[star], seed + 2)
    order = np.argsort(raw, axis=None, kind="stable")
    r = np.empty(h * w); r[order] = (np.arange(h * w) + 0.5) / (h * w)
    return r.reshape(h, w)


def _palette() -> np.ndarray:
    pal = json.loads((ROOT / "world/palette.json").read_text())
    extra = []
    try:                                                       # colori della mascotte (non sono nella tavolozza)
        src = (ROOT / "world/lib/wolfsdf.js").read_text()
        line = src[src.index("export const WOLF_COLORS"):].split("];")[0]
        extra = [h for h in line.split("'")[1::2] if h.startswith("#")]
    except (OSError, ValueError):
        pass
    return np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in pal + extra], np.int32)


def _lum(c):
    return c[..., 0] * 0.299 + c[..., 1] * 0.587 + c[..., 2] * 0.114


@lru_cache(maxsize=1)
def _ramps():
    r = json.loads((ROOT / "world/ramps.json").read_text())
    return [np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in v], np.int32) for v in r.values() if len(v) >= 3]


def tables(colors: np.ndarray):
    """Per ogni colore: livello d'ombra (0 luce, 1 ombra, 2 ombra fonda) e colore un gradino più scuro.
    Si cerca la rampa del progetto (world/ramps.json) che contiene un colore più vicino: la posizione nella rampa
    dice l'ombra, il gradino sotto (riportato al colore più vicino della tavolozza + colori del lupo, purché più
    scuro e della stessa tinta) è il colore della grana. Colori lontani da ogni rampa: tinta vicina più scura."""
    pal = _palette().astype(float)
    pl = _lum(pal)
    level, darker = {}, {}
    for c in colors:
        cf = c.astype(float); lc = _lum(cf)
        best = None
        for r in _ramps():
            d = np.sqrt(((r - cf) ** 2).sum(1)); k = int(d.argmin())
            if best is None or d[k] < best[0]:
                best = (d[k], r, k)
        dist, r, k = best
        pos = k / (len(r) - 1)
        level[tuple(c)] = 0 if pos >= SHADE_AT else (1 if pos >= DEEP_AT else 2)
        dk = c
        for step in (1, 2):
            if k - step < 0:
                break
            tgt = r[k - step].astype(float)
            ok = pl < lc - 4
            if not ok.any():
                break
            j = np.where(ok)[0][np.argmin(((pal[ok] - tgt) ** 2).sum(1))]
            if np.sqrt(((pal[j] - tgt) ** 2).sum()) < 40:
                dk = pal[j].astype(np.int32); break
        darker[tuple(c)] = dk
    return level, darker


_cache: dict = {}


def apply(frame: np.ndarray, levels=LEVELS, protect: np.ndarray | None = None) -> np.ndarray:
    """Stende la grana sulla scena. `protect` (bool HxW) = pixel da non toccare (es. testi già disegnati)."""
    h, w = frame.shape[:2]
    R = rank_map(h, w)
    flat = frame.reshape(-1, 3).astype(np.int32)
    keys = (flat[:, 0] << 16) | (flat[:, 1] << 8) | flat[:, 2]
    uk, inv = np.unique(keys, return_inverse=True)
    new = [k for k in uk.tolist() if k not in _cache]
    if new:
        cols = np.array([[(k >> 16) & 255, (k >> 8) & 255, k & 255] for k in new], np.int32)
        lv, dk = tables(cols)
        for k, c in zip(new, cols):
            _cache[k] = (lv[tuple(c)], dk[tuple(c)])
    lvl = np.array([_cache[k][0] for k in uk.tolist()])[inv].reshape(h, w)
    dark = np.array([_cache[k][1] for k in uk.tolist()], np.uint8)[inv].reshape(h, w, 3)
    p = np.array(levels)[lvl]
    hit = R < p
    if protect is not None:
        hit &= ~protect
    out = frame.copy()
    out[hit] = dark[hit]
    return out


def level_map(frame: np.ndarray) -> np.ndarray:
    """Mappa dei livelli (0/1/2) per controllo visivo."""
    apply(frame)                                              # riempie la cache
    flat = frame.reshape(-1, 3).astype(np.int32)
    keys = (flat[:, 0] << 16) | (flat[:, 1] << 8) | flat[:, 2]
    return np.array([_cache[k][0] for k in keys.tolist()]).reshape(frame.shape[:2])


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    src = Path(sys.argv[1])
    im = Image.open(src).convert("RGB")
    if im.width > 270:
        im = im.resize((im.width // 4, im.height // 4), Image.NEAREST)
    a = np.asarray(im)
    b = apply(a)
    lv = level_map(a)
    lvc = np.array([[0xd1, 0xc9, 0xcb], [0x81, 0x77, 0x88], [0x20, 0x27, 0x55]], np.uint8)[lv]
    sheet = np.concatenate([a, np.full((a.shape[0], 4, 3), 18, np.uint8), lvc, np.full((a.shape[0], 4, 3), 18, np.uint8), b], 1)
    big = Image.fromarray(sheet).resize((sheet.shape[1] * 3, sheet.shape[0] * 3), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for i, t in enumerate(["PRIMA", "LIVELLI: chiaro 10% / medio 50% / blu 70%", "DOPO (bibbia applicata)"]):
        d.text((i * (a.shape[1] + 4) * 3 + 6, 6), t, fill=(255, 255, 255))
    out = Path("output") / f"texture_bible_{src.stem.replace('_frame0', '')}.png"
    big.save(out)
    print("scritto", out, "pixel scuriti:", f"{(b != a).any(-1).mean() * 100:.1f}%")
