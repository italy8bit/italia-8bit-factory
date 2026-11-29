"""Scena 4, capitolo 2: salsa e mozzarella.

Impasto steso sulla pala con la salsa che si allarga (mestolo a spirale), ciotola
di pomodori schiacciati; a destra, fuori campo all'inizio, la mozzarella a fette
che scola su uno strofinaccio a righe (whip-pan per arrivarci).
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.px import Shape
from engine.scene import Layer
from scenes import kitchen as K
from scenes.common import build_scene, capsule, flour_air, smoothstep, sparkles

PEEL = (118.0, 322.0)
MOZZ = (436.0, 322.0)


def peel(c: px.Canvas, cx, cy) -> None:
    K.shadow(c, cx + 6, cy + 8, 76, 30, 0.2)
    handle = capsule(c, cx - 60, cy + 14, cx - 130, cy + 48, 12)
    px.paint(c, handle, "legno", 0.45 + 0.35 * np.clip(-handle.ny, 0, 1), outline=True)
    side = px.ellipse(c, cx, cy + 2.5, 74, 30)
    px.paint(c, side, "legno", 0.3, outline=True)
    blade = px.ellipse(c, cx, cy, 74, 30)
    r = blade.reg
    grain = 0.06 * np.sin(r.U * 0.35 + 2.5 * px.smooth_noise(r.U, r.V, 12, 4))
    px.paint(c, blade, "legno", 0.62 + grain - 0.15 * blade.nx * 0.5 - 0.1 * blade.ny, outline=True)
    K.flour_dust(c, cx, cy, 70, 26, 70, 12)


def dough_disc(c: px.Canvas, cx, cy) -> None:
    d = px.ellipse(c, cx, cy - 1, 58, 23)
    rad = np.sqrt(d.nx ** 2 + d.ny ** 2)
    rim = rad > 0.82
    val = np.where(rim, 0.55 + 0.35 * np.clip(-(d.nx * 0.6 + d.ny * 0.8), -1, 1), 0.6 - 0.12 * d.ny)
    val = val + 0.05 * (px.block_noise(d.reg.U, d.reg.V, 2, 7) - 0.5)
    px.paint(c, d, "impasto", val, outline=True)


def draw_counter_sauce(c: px.Canvas) -> None:
    K.draw_counter(c, "closed")
    K.oil_bottle(c, 26, 296)
    peel(c, *PEEL)
    dough_disc(c, *PEEL)
    # ciotola di pomodori schiacciati
    K.shadow(c, 220, 316, 30, 6)
    body = px.ellipse(c, 214, 300, 28, 16) & px.rect(c, 185, 298, 243, 318)
    px.paint(c, body, "maiolica", 0.25 + 0.6 * np.clip(-body.nx * 0.6 + 0.3, 0, 1), outline=True)
    rim = px.ellipse(c, 214, 298, 28, 7)
    px.paint(c, rim, "ceramica", 0.75, outline=True)
    sauce = px.ellipse(c, 214, 298.5, 24, 5)
    r = sauce.reg
    chunks = px.smooth_noise(r.U, r.V, 3, 5)
    px.paint(c, sauce, "pomodoro", 0.25 + 0.5 * chunks, outline=False)
    px.dots(c, [(206, 297), (219, 299), (226, 297), (211, 300)], "crema", 0.9)
    spoon = capsule(c, 226, 296, 250, 274, 4)
    px.paint(c, spoon, "legno", 0.55, outline=True)
    K.tomato(c, 252, 300, 9, 0.4)
    K.tomato(c, 178, 290, 8, 1.4)
    K.basil_vase(c, 300, 300)
    # strofinaccio a righe con la mozzarella che scola
    mx, my = MOZZ
    cloth = px.polygon(c, [(mx - 62, my - 22), (mx + 64, my - 26), (mx + 72, K.COUNTER_FRONT + 1),
                           (mx - 70, K.COUNTER_FRONT + 1)])
    hang = px.polygon(c, [(mx - 70, K.COUNTER_FRONT), (mx + 72, K.COUNTER_FRONT), (mx + 66, K.COUNTER_FRONT + 40),
                          (mx + 20, K.COUNTER_FRONT + 46), (mx - 30, K.COUNTER_FRONT + 40), (mx - 66, K.COUNTER_FRONT + 44)])
    for sh, dark in ((cloth, 0.0), (hang, 0.15)):
        rr = sh.reg
        stripe = ((rr.V - my) % 12) < 3
        wet = px.smooth_noise(rr.U, rr.V, 9, 2) > 0.62
        val = 0.85 - dark - 0.2 * wet
        px.paint(c, sh.where(~stripe), "ceramica", val, outline=False)
        px.paint(c, sh.where(stripe), "maiolica", 0.5 - dark - 0.15 * wet, outline=False)
        px.paint(c, Shape(rr, px.outline_mask(sh.mask)), "maiolica", 0.1, outline=False)
    for k, (u, v) in enumerate(((-38, -6), (-14, -10), (12, -8), (36, -6), (-24, 8), (4, 8), (30, 9))):
        sl = px.ellipse(c, mx + u, my + v, 12, 5.5)
        px.paint(c, sl, "mozzarella", 0.25 + 0.75 * px.dome_light(sl, 0.2), outline="sel")
        hole = px.ellipse(c, mx + u - 2, my + v - 0.5, 2, 1)
        px.paint(c, hole, "mozzarella", 0.35, outline=False)


def draw_sauce_fx(c: px.Canvas) -> None:
    """La salsa che si allarga sull'impasto e il mestolo che gira a spirale."""
    t = c.t
    cx, cy = PEEL
    k = 0.1 + 0.9 * smoothstep((t - 0.4) / 2.4)
    rx, ry = 48 * k, 18 * k
    reg = c.region(cx - 50, cy - 20, cx + 50, cy + 20)
    nx, ny = (reg.U - cx) / max(rx, 1), (reg.V - cy + 1) / max(ry, 1)
    n = px.smooth_noise(reg.U, reg.V, 4, 9)
    m = nx * nx + ny * ny < 0.85 + 0.3 * n
    sh = Shape(reg, m, np.clip(nx, -1, 1), np.clip(ny, -1, 1))
    val = 0.4 + 0.25 * (px.smooth_noise(reg.U, reg.V, 3, 4) - 0.5) - 0.12 * (sh.nx * 0.5 + sh.ny)
    px.paint(c, sh, "salsa", val, outline="sel")
    # mestolo: si muove lungo il bordo della salsa
    a = t * 4.2
    lx, ly = cx + math.cos(a) * rx * 0.75, cy + math.sin(a) * ry * 0.75
    hnd = capsule(c, lx, ly - 4, lx + 30, ly - 46, 3.5)
    px.paint(c, hnd, "acciaio", 0.5 + 0.4 * np.clip(-hnd.nx, 0, 1), outline=True)
    cup = px.ellipse(c, lx, ly - 2, 8, 4)
    px.paint(c, cup, "acciaio", 0.3 + 0.6 * px.dome_light(cup), outline=True)
    px.paint(c, px.ellipse(c, lx, ly - 2.5, 6, 2.5), "salsa", 0.45, outline=False)
    # gocce di siero che cadono dalle fette di mozzarella
    mx, my = MOZZ
    for i, (u, v) in enumerate(((-38, -1), (12, -3), (-24, 13), (30, 14))):
        ph = (t * 0.9 + i * 0.37) % 1.0
        px.dots(c, [(mx + u + 4, my + v + ph * 8)], "frigo", 0.9 - 0.4 * ph)
    sparkles(c, [(mx - 30, my - 10, 0.1), (mx + 10, my - 12, 0.55), (cx - 30, cy - 10, 0.3)], 0.8, 2, "farina")


DEFAULT_CAMERA = {
    "focus": [118, 322], "subject_z": 10,
    "moves": [
        {"type": "whip", "start": 0.0, "dur": 0.35, "from": -320, "to": 0, "ease": "outCubic"},
        {"type": "dolly", "start": 0.3, "dur": 2.7, "to": 0.8},
        {"type": "orbit", "start": 0.0, "dur": 3.0, "from": -6, "to": 4},
        {"type": "whip", "start": 3.0, "dur": 0.4, "from": 0, "to": 300, "ease": "inOutCubic"},
        {"type": "orbit", "start": 3.4, "dur": 2.6, "from": 0, "to": 10},
    ],
}


def build(params: dict, camera_spec: dict | None = None, fps: int = 30):
    layers = [
        Layer("far", 60.0, K.draw_far),
        Layer("wall", 14.0, K.draw_wall),
        Layer("counter", 10.0, draw_counter_sauce),
        Layer("fx", 9.9, draw_sauce_fx, static=False),
        Layer("front", 5.0, K.draw_front_basil),
        Layer("flour", 6.0, lambda c: flour_air(c, 26, 21), static=False),
    ]
    return build_scene(layers, params, camera_spec, DEFAULT_CAMERA, fps)
