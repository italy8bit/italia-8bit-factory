"""Font pixel TESORO (PROVA, 17/12/2026, video "Columbus"): titoli e scritte pop da "carta del tesoro" del 1400.

Ispirato alla reference di Giulio (reference/columbus_mappa/ref4_font_tesoro.jpg: un font con grazie da mappa pirata),
ma disegnato a mano qui, lettera per lettera, su una griglia di 11 righe: aste spesse 2 pixel, tratti sottili 1 pixel,
grazie piatte in alto e in basso. Bordo d'inchiostro marrone un po' irregolare (come inchiostro su carta) e ombra.
Stessa API di engine/gfx/arcade_font.py, così si scambia senza toccare il resto:
  render(text, style="cream"|"gold", scale=1) -> immagine RGBA (Pillow)
  sheet() -> scheda di prova (python3 -m engine.gfx.tesoro_font -> output/font_tesoro.png)
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image

INK = (58, 34, 20)                                            # bordo: inchiostro marrone
SHADOW = (28, 14, 8)
CREAM = [(252, 244, 222), (240, 226, 192), (218, 196, 152)]   # osso / carta chiara
GOLD = [(250, 222, 132), (232, 182, 78), (204, 136, 52), (170, 96, 38)]   # oro vecchio

G = {}


def _g(ch, *rows):
    assert len(rows) == 11, ch
    G[ch] = rows


_g("A", "    #    ", "   ###   ", "   ###   ", "  ## ##  ", "  ## ##  ", " ##   ## ", " ####### ", " ##   ## ",
   "##     ##", "##     ##", "###   ###")
_g("B", "######  ", " ##  ## ", " ##  ## ", " ##  ## ", " #####  ", " ##  ## ", " ##   ##", " ##   ##", " ##   ##",
   " ##  ## ", "######  ")
_g("C", "  #### #", " ##   ##", "##     #", "##      ", "##      ", "##      ", "##      ", "##      ", "##     #",
   " ##   # ", "  ####  ")
_g("D", "######  ", " ##  ## ", " ##   ##", " ##   ##", " ##   ##", " ##   ##", " ##   ##", " ##   ##", " ##   ##",
   " ##  ## ", "######  ")
_g("E", "########", " ##    #", " ##     ", " ##  #  ", " #####  ", " ##  #  ", " ##     ", " ##     ", " ##     ",
   " ##    #", "########")
_g("F", "########", " ##    #", " ##     ", " ##  #  ", " #####  ", " ##  #  ", " ##     ", " ##     ", " ##     ",
   " ##     ", "####    ")
_g("G", "  #### # ", " ##   ## ", "##     # ", "##       ", "##       ", "##   ####", "##    ## ", "##    ## ",
   "##    ## ", " ##   ## ", "  ####   ")
_g("H", "#### ####", " ##   ## ", " ##   ## ", " ##   ## ", " ##   ## ", " ####### ", " ##   ## ", " ##   ## ",
   " ##   ## ", " ##   ## ", "#### ####")
_g("I", "####", " ## ", " ## ", " ## ", " ## ", " ## ", " ## ", " ## ", " ## ", " ## ", "####")
_g("J", "  ####", "   ## ", "   ## ", "   ## ", "   ## ", "   ## ", "   ## ", "   ## ", "#  ## ", "## ## ", " ###  ")
_g("K", "#### ### ", " ##   #  ", " ##  #   ", " ## #    ", " ####    ", " #####   ", " ## ##   ", " ##  ##  ",
   " ##   ## ", " ##   ## ", "#### ####")
_g("L", "####    ", " ##     ", " ##     ", " ##     ", " ##     ", " ##     ", " ##     ", " ##     ", " ##     ",
   " ##    #", "########")
_g("M", "###     ###", " ##     ## ", " ###   ### ", " ###   ### ", " ## # # ## ", " ## # # ## ", " ##  #  ## ",
   " ##  #  ## ", " ##     ## ", " ##     ## ", "####   ####")
_g("N", "###   ###", " ###   # ", " ####  # ", " # ##  # ", " #  ## # ", " #  ## # ", " #   ### ", " #   ### ",
   " #    ## ", " #     # ", "###    # ")
_g("O", "  #####  ", " ##   ## ", "##     ##", "##     ##", "##     ##", "##     ##", "##     ##", "##     ##",
   "##     ##", " ##   ## ", "  #####  ")
_g("P", "######  ", " ##  ## ", " ##   ##", " ##   ##", " ##  ## ", " #####  ", " ##     ", " ##     ", " ##     ",
   " ##     ", "####    ")
_g("Q", "  #####  ", " ##   ## ", "##     ##", "##     ##", "##     ##", "##     ##", "##     ##", "##  #  ##",
   "##   # ##", " ##   ## ", "  ##### #")
_g("R", "######   ", " ##  ##  ", " ##   ## ", " ##   ## ", " ##  ##  ", " #####   ", " ## ##   ", " ##  ##  ",
   " ##  ##  ", " ##   ## ", "####   ##")
_g("S", "  #### #", " ##   ##", "##     #", "##      ", " ###    ", "  ####  ", "    ### ", "      ##", "#     ##",
   "##   ## ", "# ####  ")
_g("T", "##########", "#   ##   #", "    ##    ", "    ##    ", "    ##    ", "    ##    ", "    ##    ", "    ##    ",
   "    ##    ", "    ##    ", "   ####   ")
_g("U", "#### ### ", " ##   #  ", " ##   #  ", " ##   #  ", " ##   #  ", " ##   #  ", " ##   #  ", " ##   #  ",
   " ##   #  ", "  ## #   ", "   ##    ")
_g("V", "#### ### ", " ##   #  ", " ##   #  ", "  ##  #  ", "  ## #   ", "  ## #   ", "   ###   ", "   ###   ",
   "   ##    ", "   ##    ", "   #     ")
_g("W", "### ### ###", " ##  #   # ", " ##  ##  # ", "  #  ##  # ", "  ## ### # ", "  ## # # # ", "  ### # ## ",
   "   ##  ##  ", "   ##  ##  ", "   #   #   ", "   #   #   ")
_g("X", "#### ####", " ##   #  ", "  ## #   ", "  ## #   ", "   ###   ", "   ##    ", "   ###   ", "  # ##   ",
   "  #  ##  ", " #   ##  ", "### #####")
_g("Y", "#### ### ", " ##   #  ", "  ## #   ", "  ## #   ", "   ###   ", "   ##    ", "   ##    ", "   ##    ",
   "   ##    ", "   ##    ", "  ####   ")
_g("Z", "########", "#    ## ", "    ##  ", "    ##  ", "   ##   ", "   ##   ", "  ##    ", "  ##    ", " ##     ",
   "##     #", "########")
_g("0", "  ###  ", " ## ## ", "##   ##", "##   ##", "##   ##", "##   ##", "##   ##", "##   ##", "##   ##", " ## ## ",
   "  ###  ")
_g("1", "  ##  ", " ###  ", "# ##  ", "  ##  ", "  ##  ", "  ##  ", "  ##  ", "  ##  ", "  ##  ", "  ##  ", "######")
_g("2", " ####  ", "##  ## ", "#    ##", "     ##", "    ## ", "   ##  ", "  ##   ", " ##    ", "##     ", "##    #",
   "#######")
_g("3", " ####  ", "##  ## ", "     ##", "     ##", "    ## ", "  ###  ", "    ## ", "     ##", "     ##", "##  ## ",
   " ####  ")
_g("4", "    ## ", "   ### ", "  # ## ", "  # ## ", " #  ## ", "#   ## ", "#######", "    ## ", "    ## ", "    ## ",
   "   ####")
_g("5", "#######", "##     ", "##     ", "## ##  ", "### ## ", "     ##", "     ##", "     ##", "#    ##", "##  ## ",
   " ####  ")
_g("6", "  #### ", " ##    ", "##     ", "##     ", "## ##  ", "###  ##", "##   ##", "##   ##", "##   ##", " ## ## ",
   "  ###  ")
_g("7", "#######", "#    ##", "     ##", "    ## ", "    ## ", "   ##  ", "   ##  ", "   ##  ", "  ##   ", "  ##   ",
   "  ##   ")
_g("8", " ##### ", "##   ##", "##   ##", " ## ## ", "  ###  ", " ## ## ", "##   ##", "##   ##", "##   ##", "##   ##",
   " ##### ")
_g("9", "  ###  ", " ## ## ", "##   ##", "##   ##", "##   ##", " ##  ##", "  ## ##", "     ##", "     ##", "    ## ",
   " ####  ")
_g("?", " ####  ", "##  ## ", "#    ##", "     ##", "    ## ", "   ##  ", "   ##  ", "       ", "       ", "   ##  ",
   "   ##  ")
_g("!", "##", "##", "##", "##", "##", "##", "##", "##", "  ", "##", "##")
_g(".", "  ", "  ", "  ", "  ", "  ", "  ", "  ", "  ", "  ", "##", "##")
_g(",", "   ", "   ", "   ", "   ", "   ", "   ", "   ", "   ", "## ", "## ", " # ")
_g("'", "##", "##", "# ", "  ", "  ", "  ", "  ", "  ", "  ", "  ", "  ")
_g("-", "     ", "     ", "     ", "     ", "     ", "#####", "     ", "     ", "     ", "     ", "     ")
_g(":", "  ", "  ", "  ", "##", "##", "  ", "  ", "  ", "##", "##", "  ")
_g("·", "  ", "  ", "  ", "  ", "  ", "##", "##", "  ", "  ", "  ", "  ")
_g("…", "        ", "        ", "        ", "        ", "        ", "        ", "        ", "        ", "        ",
   "## ## ##", "## ## ##")
_g(" ", "    ", "    ", "    ", "    ", "    ", "    ", "    ", "    ", "    ", "    ", "    ")

ACCENTI = {"Ñ": ("N", ["  ##  # ", " #  ##  "]), "Í": ("I", [" ## ", "##  "]), "É": ("E", ["   ##   ", "  ##    "]),
           "Á": ("A", ["    ##   ", "   ##    "]), "Ó": ("O", ["    ##   ", "   ##    "]), "È": ("E", ["  ##    ", "   ##   "]),
           "À": ("A", ["   ##    ", "    ##   "]), "Ò": ("O", ["   ##    ", "    ##   "]), "Ú": ("U", ["    ##   ", "   ##    "])}


def glyph_mask(ch: str) -> np.ndarray:
    ch = ch.upper()
    acc = None
    if ch in ACCENTI:
        ch, acc = ACCENTI[ch]
    rows = G.get(ch, G["?"])
    w = max(len(r) for r in rows)
    m = np.array([[c == "#" for c in r.ljust(w)] for r in rows], bool)
    if acc:
        a = np.array([[c == "#" for c in r.ljust(w)[:w]] for r in acc], bool)
        m = np.vstack([a, np.zeros((1, w), bool), m])
    return m


def text_mask(text: str, spacing: int = 2) -> np.ndarray:
    gl = [glyph_mask(c) for c in text]
    h = max(g.shape[0] for g in gl)
    w = sum(g.shape[1] for g in gl) + spacing * (len(gl) - 1)
    m = np.zeros((h, w), bool)
    x = 0
    for g in gl:
        m[h - g.shape[0]:, x:x + g.shape[1]] = g
        x += g.shape[1] + spacing
    return m


def _dilate(m, r):
    out = m.copy()
    for _ in range(r):
        g = out.copy()
        g[1:] |= out[:-1]; g[:-1] |= out[1:]; g[:, 1:] |= out[:, :-1]; g[:, :-1] |= out[:, 1:]
        g[1:, 1:] |= out[:-1, :-1]; g[1:, :-1] |= out[:-1, 1:]; g[:-1, 1:] |= out[1:, :-1]; g[:-1, :-1] |= out[1:, 1:]
        out = g
    return out


def render(text: str, style: str = "cream", scale: int = 1, outline: int = 1, shadow: int = 2) -> Image.Image:
    """Testo -> RGBA. 'cream' (titoli, osso), 'gold' (parole chiave, oro vecchio a bande). Bordo d'inchiostro irregolare:
    1 px (x scala) dappertutto, qualche pixel in più qua e là, sempre negli stessi punti (deterministico)."""
    m = text_mask(text)
    if scale > 1:
        m = np.repeat(np.repeat(m, scale, 0), scale, 1)
    o = outline * max(1, scale)
    pad = o + 1 + shadow * max(1, scale) + 1
    M = np.pad(m, pad)
    edge = _dilate(M, o)
    H, W = M.shape
    yy, xx = np.mgrid[:H, :W]
    k = max(1, scale)
    rough = ((((yy // k) * 73856093) ^ ((xx // k) * 19349663)) % 7 == 0)   # inchiostro che "sbava" un poco
    edge |= _dilate(edge, k) & rough
    sh = np.zeros_like(edge)
    s = shadow * k
    sh[s:, s // 2:] = edge[:-s, :W - s // 2] if s // 2 else edge[:-s, :]
    img = np.zeros((H, W, 4), np.uint8)
    img[sh] = (*SHADOW, 255)
    img[edge] = (*INK, 255)
    rows = np.nonzero(M.any(1))[0]
    top, bot = rows.min(), rows.max()
    yy = (np.arange(H)[:, None] - top) / max(1, bot - top)
    if style == "gold":
        band = np.clip((yy * len(GOLD)).astype(int), 0, len(GOLD) - 1)
        col = np.array(GOLD, np.uint8)[np.broadcast_to(band, (H, W))]
    else:
        band = np.where(yy < 0.2, 0, np.where(yy < 0.75, 1, 2))
        col = np.array(CREAM, np.uint8)[np.broadcast_to(band, (H, W))]
    img[M, :3] = col[M]
    img[M, 3] = 255
    return Image.fromarray(img, "RGBA")


def sheet(path: str = "output/font_tesoro.png", k: int = 4) -> str:
    righe = [("ABCDEFGHIJKLM", "cream", 1), ("NOPQRSTUVWXYZ", "cream", 1), ("0123456789 ?!.,'-:", "gold", 1),
             ("TRAITOR", "gold", 2), ("SANTA MARÍA · NIÑA", "cream", 1), ("OCTOBER 12, 1492", "gold", 1),
             ("GENOA", "cream", 1)]
    ims = [render(t, s, sc) for t, s, sc in righe]
    W = max(i.width for i in ims) + 16
    H = sum(i.height + 6 for i in ims) + 10
    out = Image.new("RGB", (W, H), (196, 168, 120))
    y = 6
    for im in ims:
        out.paste(im, (8, y), im)
        y += im.height + 6
    out = out.resize((W * k, H * k), Image.NEAREST)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    return path


if __name__ == "__main__":
    print(sheet())
