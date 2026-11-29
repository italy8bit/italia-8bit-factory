"""D1 - Venezia all'alba: canale tra i palazzi, nebbiolina rosa, il ponte ad arco in fondo,
la gondola che scivola con il gondoliere che rema."""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.px import Shape
from engine.scene import Layer
from scenes.italy import lib as L

MOOD = "alba"
left = [(8, 13, "rosa", 0.55), (10, 15, "ocra", 0.6), (7, 12, "bianco", 0.55), (9, 14, "muro", 0.6), (30, 13, "rosa", 0.7)]
right = [(9, 14, "ocra", 0.5), (8, 12, "rosa", 0.55), (10, 15, "muro", 0.55), (8, 13, "bianco", 0.6), (30, 14, "ocra", 0.7)]
COR = L.Corridor(vx=140, vy=300, S=30, half=5.5, eye=1.4, depth=60, left=left, right=right, floor="water", seed=12,
                 shutters="persiana", balconies=False)


def draw_far(c):
    L.sky(c, MOOD, horizon=305, sun=(140, 280))
    L.clouds(c, MOOD, [(90, 220, 38, 3, 0.55), (190, 205, 30, 2.5, 0.6), (140, 250, 44, 3, 0.75)])
    L.sun_disc(c, 140, 284, 10, MOOD)
    # ponte ad arco con il porticato in cima
    arch = px.ellipse(c, 140, 312, 46, 26) & px.rect(c, 92, 284, 188, 312)
    hole = px.ellipse(c, 140, 314, 34, 18)
    r = arch.reg
    px.paint(c, arch.where(~hole.mask if hole.reg.ys == arch.reg.ys and hole.reg.xs == arch.reg.xs else arch.mask),
             "bianco", 0.65, outline=True)
    px.paint(c, hole, "alba", 0.85, outline=False)
    porch = px.rect(c, 120, 276, 160, 288)
    px.paint(c, porch, "bianco", 0.55 + 0.25 * (np.floor(porch.reg.U / 4) % 2), outline=True)
    roof = px.polygon(c, [(118, 277), (140, 268), (162, 277)])
    px.paint(c, roof, "muro", 0.45, outline=True)


def draw_canal(c):
    COR.draw(c, y0=-140)
    # pali d'ormeggio a strisce
    for (X, d) in ((-4.6, 3), (-4.4, 9), (4.5, 6), (4.6, 14)):
        xa, ya = COR.to_screen(X, COR.eye + 0.3, d)
        xb, yb = COR.to_screen(X, -3.5, d)
        k = 1 / (1 + d / 10)
        pole = px.rect(c, xa - 2.2 * k * 3, yb, xa + 2.2 * k * 3, ya)
        stripes = (np.floor((pole.reg.V - yb) / (8 * k + 1)) % 2) == 0
        px.paint(c, pole.where(stripes), "maiolica", 0.5, outline=False)
        px.paint(c, pole.where(~stripes), "bianco", 0.75, outline=False)


def draw_mist(c):
    t = c.t
    for i, (y, a) in enumerate(((292, 0.45), (300, 0.35), (312, 0.25))):
        reg = c.region(-60, y - 5, 330, y + 5)
        if reg.empty:
            continue
        al = a * np.clip(1 - np.abs(reg.V - y) / 5, 0, 1) * (0.7 + 0.3 * np.sin(reg.U * 0.05 + t + i))
        px.paint(c, Shape(reg, L.dither_mask(reg, al)), "alba", 0.92, outline=False)


def draw_gondola(c):
    t = c.t
    with c.zoom(1.6, 120, 420):
        _gondola(c, t)


def _gondola(c, t):
    x0 = 100 + 25 * t
    y = 420
    hull = px.polygon(c, [(x0 - 70, y - 14), (x0 - 50, y - 2), (x0 + 50, y - 2), (x0 + 84, y - 22), (x0 + 78, y - 6),
                          (x0 + 40, y + 6), (x0 - 46, y + 6)])
    px.paint(c, hull, "bordeaux", 0.08 + 0.2 * (hull.reg.V < y), outline=True)
    ferro = px.polygon(c, [(x0 + 80, y - 22), (x0 + 88, y - 30), (x0 + 90, y - 24), (x0 + 84, y - 18)])
    px.paint(c, ferro, "acciaio", 0.8, outline=True)
    seat = px.rect(c, x0 - 10, y - 8, x0 + 16, y - 2)
    px.paint(c, seat, "tessuto", 0.45, outline=True)
    # gondoliere a poppa con la maglia a righe e il remo
    gx = x0 - 52
    L.person(c, gx, y - 10, 46, outfit=3, facing=1)
    stripe = px.rect(c, gx - 5, y - 46, gx + 5, y - 30)
    px.paint(c, stripe.where((np.floor(stripe.reg.V) % 4) < 2), "maiolica", 0.45, outline=False)
    hat = px.rect(c, gx - 6, y - 58, gx + 6, y - 55)
    px.paint(c, hat, "limone", 0.7, outline=True)
    sweep = math.sin(t * 3.0)
    oar = px.line(c, gx - 4, y - 38, gx - 22 - 6 * sweep, y + 8, 1.8)
    px.paint(c, oar, "legno", 0.5, outline=True)
    # riflesso e scia
    for k in range(8):
        px.dots(c, [(x0 - 50 - k * 8, y + 9 + (k % 2))], "alba", 0.9 - k * 0.08, size=1.5)


DEFAULT_CAMERA = {"focus": [135, 330], "subject_z": 10,
                  "moves": [{"type": "truck", "start": 0, "dur": 1.2, "from": 0, "to": 8, "ease": "linear"},
                            {"type": "dolly", "start": 0, "dur": 1.2, "to": 0.2, "ease": "linear"}]}


def build(params, camera_spec=None, fps=30):
    layers = [Layer("far", 40.0, draw_far), Layer("canal", 10.0, draw_canal, static=False),
              Layer("mist", 9.8, draw_mist, static=False), Layer("gondola", 7.0, draw_gondola, static=False)]
    return L.scene(layers, params, camera_spec, DEFAULT_CAMERA, fps, MOOD)
