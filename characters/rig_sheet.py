"""Foglio dello SCHELETRO 2D sul Lupo base v1 (3 viste): ossa colorate per gruppo, giunti, archi di movimento.
Uso: python3 -m characters.rig_sheet -> output/lupo_base/01_scheletro.png"""
from __future__ import annotations

import math
import os

import numpy as np
from PIL import Image

from characters import rig
from characters.base import lupo_base_v1 as B
from engine.gfx import draw as D

OUT = "output/lupo_base"
K = 1.2
G = 238
VIEWS = (("front", 96), ("side", 250), ("back", 390))
COL = {"centro": (250, 204, 60), "testa": (236, 96, 200), "braccio": (60, 200, 236),
       "gamba": (96, 214, 96), "coda": (250, 140, 50)}
INK = (22, 14, 12)
# archi di movimento mostrati (gli altri limiti sono nel codice)
ARCS = {"front": ("neck", "arm_l", "forearm_l", "thigh_l", "ear_l", "tail1"),
        "side": ("neck", "thigh_r", "shin_r", "foot_r", "spine"),
        "back": ("arm_r", "forearm_r", "thigh_r")}


def _line(rgb, p0, p1, color, w=1):
    n = int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1])) * 2) + 1
    h, wd = rgb.shape[:2]
    for t in np.linspace(0, 1, n):
        x = int(round(p0[0] + (p1[0] - p0[0]) * t - 0.5))
        y = int(round(p0[1] + (p1[1] - p0[1]) * t - 0.5))
        for dx in range(w):
            for dy in range(w):
                if 0 <= x + dx < wd and 0 <= y + dy < h:
                    rgb[y + dy, x + dx] = color


def _disc(rgb, c, r, color, ring=None):
    h, w = rgb.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = (xx + 0.5 - c[0]) ** 2 + (yy + 0.5 - c[1]) ** 2
    if ring is not None:
        rgb[d <= (r + 1) ** 2] = ring
    rgb[d <= r * r] = color


def _arc(rgb, c, r, a0, a1, color):
    """Arco tratteggiato da a0 ad a1 (gradi schermo) + due raggi ai limiti."""
    n = max(8, int(abs(a1 - a0) / 4))
    for i, a in enumerate(np.linspace(a0, a1, n)):
        if i % 2 == 0:
            x = c[0] + r * math.cos(math.radians(a))
            y = c[1] + r * math.sin(math.radians(a))
            _line(rgb, (x, y), (x + 0.6, y + 0.6), color)
    for a in (a0, a1):
        _line(rgb, (c[0] + r * 0.45 * math.cos(math.radians(a)), c[1] + r * 0.45 * math.sin(math.radians(a))),
              (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))), color)


def main():
    P = B.palette("notte", eyes="verde")
    F = B.Fig(480, 250, P)
    B.body_front(F, 96, G, K)
    B.body_side(F, 250, G, K)
    B.body_front(F, 390, G, K, back=True)
    rgb = F.rgb.copy()
    bg = np.array(B.hx(B.BG), np.float32)
    # lupo schiarito: lo scheletro deve leggersi sopra
    rgb[F.alpha] = (rgb[F.alpha].astype(np.float32) * 0.42 + bg * 0.58).astype(np.uint8)
    for view, x in VIEWS:
        Jw = rig.world(rig.solve(view), x, G, K)
        bl = rig.bones(view)
        for b in bl:
            if b.name in ARCS[view] and b.lim != (0, 0):
                pa, pb = Jw[b.a], Jw[b.b]
                base = math.degrees(math.atan2(pb[1] - pa[1], pb[0] - pa[0]))
                L = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
                _arc(rgb, pa, min(max(L * 0.8, 9), 16), base + b.lim[0], base + b.lim[1], COL[b.group])
        for b in bl:
            if b.name in ("root",) or b.name.startswith("hipb"):
                _line(rgb, Jw[b.a], Jw[b.b], (150, 140, 120))
                continue
            _line(rgb, Jw[b.a], Jw[b.b], INK, 2)
            _line(rgb, Jw[b.a], Jw[b.b], COL[b.group])
        ends = {b.b for b in bl} | {b.a for b in bl}
        for j in ends:
            grp = next((b.group for b in bl if b.b == j or b.a == j), "centro")
            _disc(rgb, Jw[j], 1.6, (255, 255, 255) if j != "root" else (150, 140, 120), ring=INK)
    # legenda
    D.text(rgb, 6, 4, "LUPO BASE v1 - SCHELETRO 2D", (40, 32, 28), font="serif", outline=None, shadow=False)
    x = 6
    for name, c in (("CENTRO", COL["centro"]), ("TESTA", COL["testa"]), ("BRACCIA", COL["braccio"]),
                    ("GAMBE", COL["gamba"]), ("CODA", COL["coda"])):
        rgb[22:27, x:x + 5] = INK
        rgb[23:26, x + 1:x + 4] = c
        x += 8 + D.text(rgb, x + 8, 21, name, (60, 50, 44), outline=None, shadow=False) + 6
    D.text(rgb, 474, 21, "ARCHI TRATTEGGIATI: QUANTO SI PIEGA", (60, 50, 44), outline=None, shadow=False, align="right")
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/01_scheletro.png"
    Image.fromarray(rgb).resize((480 * 4, 250 * 4), Image.NEAREST).save(path)
    print(" ", path)


if __name__ == "__main__":
    main()
