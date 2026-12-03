"""Fogli del lupo v2 (più tondo, più espressivo, corpo unico).

    python3 -m characters.lupo2_sheets      # scrive output/lupo_v2/*.png
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

from engine import px
from engine.gfx import draw as D
from . import lupo2 as W

OUT = "output/lupo_v2"
TXT = px.hx("#4a2414")
TXT2 = px.hx("#9a6a40")


def save(rgb, name, scale=4):
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.png"
    h, w = rgb.shape[:2]
    Image.fromarray(rgb).resize((w * scale, h * scale), Image.NEAREST).save(path)
    print(f"  {path}  {w * scale}x{h * scale}")
    return path


def title(rgb, s, sub=None):
    D.text(rgb, 6, 4, s, TXT, font="serif", outline=None, shadow=False)
    if sub:
        D.text(rgb, 6, 21, sub, TXT2, outline=None, shadow=False)


def label(rgb, x, y, s, color=TXT):
    D.text(rgb, x, y, s, color, outline=None, shadow=False, align="center")


def sheet_turnaround():
    F = W.Fig(480, 250, W.palette("notte", eyes="verde"))
    g = 238
    W.body_front(F, 96, g, 1.2)
    W.body_side(F, 250, g, 1.2)
    W.body_front(F, 390, g, 1.2, back=True)
    return save(F.rgb, "01_model_sheet_v2")


HERO = dict(W.TPOSE, expr="sicuro", spread=3, arms=((70, -122, "point_view"), (55, 70, "fist")),
            arms_front=(-1,), tail=[(-8, -38), (-30, -24), (-48, -36), (-40, -64)])


def sheet_hero():
    F = W.Fig(270, 480, W.palette())
    # fondo caldo a bande (solo per presentare la posa)
    top, bot = px.hx("#f4b860").astype(float), px.hx("#fbe4b0").astype(float)
    for y in range(480):
        t = y / 479
        F.rgb[y] = (top * (1 - t) + bot * t).astype(np.uint8)
    W.body_front(F, 146, 446, 2.1, HERO)
    return save(F.rgb, "02_posa_eroe_v2")


EXPR_GEST = [("sicuro", "none"), ("risata", "belly"), ("arrabbiato", "point"),
             ("imbronciato", "cross"), ("sorpreso", "open"), ("occhiolino", "thumb"),
             ("spaventato", "open"), ("preoccupato", "none"), ("determinato", "fists")]


def sheet_expressions():
    cw, chh, lab = 156, 150, 12
    rgb = np.zeros((30 + 3 * (chh + lab), 3 * cw, 3), np.uint8)
    rgb[:] = px.hx(W.BG)
    title(rgb, "ESPRESSIONI V2", "stessa testa, cambiano occhi, palpebre, sopracciglia, bocca, orecchie e mani")
    for i, (ex, ge) in enumerate(EXPR_GEST):
        c, r = i % 3, i // 3
        F = W.Fig(cw, chh, W.palette())
        W.bust(F, cw / 2, 74, 1.2, ex, ge)
        y0 = 30 + r * (chh + lab)
        rgb[y0:y0 + chh, c * cw:(c + 1) * cw] = F.rgb
        label(rgb, c * cw + cw // 2, y0 + chh + 1, ex.upper())
    return save(rgb, "03_espressioni_v2")


def sheet_palettes():
    cw, chh = 160, 196
    rgb = np.zeros((30 + 2 * (chh + 12), 3 * cw, 3), np.uint8)
    rgb[:] = px.hx(W.BG)
    title(rgb, "PROVE DI PALETTE", "stesso lupo, pelo e crema diversi; bandana rossa e occhi ambra restano il marchio")
    for i, name in enumerate(W.PALETTES):
        c, r = i % 3, i // 3
        P = W.palette(name)
        F = W.Fig(cw, chh, P)
        W.body_front(F, cw / 2 + 8, chh - 6, 1.0, dict(W.APOSE, expr="sicuro" if i % 2 == 0 else "occhiolino"))
        # campioni di colore
        for j, col in enumerate(list(P["fur"]) + list(P["cream"])):
            F.rgb[chh - 5:chh - 1, 4 + j * 6:9 + j * 6] = col
        y0 = 30 + r * (chh + 12)
        rgb[y0:y0 + chh, c * cw:(c + 1) * cw] = F.rgb
        label(rgb, c * cw + cw // 2, y0 + chh + 1, name.upper())
    return save(rgb, "04_palette_v2")


def sheet_compare():
    """Confronto: v1 (pezzi montati) e v2 (corpo unico) fianco a fianco."""
    from . import lupo as L1
    c = px.Canvas(320, 210)
    c.fill(W.BG)
    L1.body_front(c, 80, 198, 1.0)
    F = W.Fig(320, 210, W.palette())
    F.rgb[:] = c.rgb
    W.body_front(F, 236, 198, 1.0)
    label(F.rgb, 80, 4, "V1")
    label(F.rgb, 236, 4, "V2")
    return save(F.rgb, "00_confronto_v1_v2")


SHEETS = [sheet_compare, sheet_turnaround, sheet_hero, sheet_expressions, sheet_palettes]

if __name__ == "__main__":
    only = sys.argv[1:]
    for fn in SHEETS:
        if not only or any(o in fn.__name__ for o in only):
            fn()
