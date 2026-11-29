"""A3 - Napoli, vicolo dei Quartieri al tramonto: la nonna cala il paniere dal balcone,
i bambini giocano a pallone, panni stesi ovunque, il Vesuvio rosa in fondo."""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.scene import Layer
from scenes.italy import lib as L

MOOD = "tramonto"
left = [(6, 18, "muro", 0.5), (7, 20, "ocra", 0.5), (5, 17, "rosa", 0.55), (8, 21, "muro", 0.55), (9, 19, "ocra", 0.6),
        (30, 18, "rosa", 0.6)]
right = [(7, 19, "ocra", 0.45), (6, 21, "rosa", 0.5), (8, 18, "muro", 0.5), (7, 20, "ocra", 0.55), (9, 17, "rosa", 0.6),
         (30, 19, "muro", 0.6)]
COR = L.Corridor(vx=128, vy=300, S=40, half=3.0, eye=1.8, depth=70, left=left, right=right, seed=9, sun_side=1)
BALC = (3.0, -5.6, 2.2)          # balcone della nonna: lato destro, altezza, profondità


def draw_far(c):
    L.sky(c, MOOD, horizon=300, sun=(150, 250))
    L.clouds(c, MOOD, [(100, 210, 30, 2.5, 0.6), (170, 196, 26, 2.2, 0.5)])
    # Vesuvio a due gobbe, rosa in controluce
    L.ridge(c, [(60, 300), (92, 268), (110, 256), (122, 262), (134, 250), (150, 246), (178, 270), (210, 300)],
            "roccia", 0.42, 0.1, 320, 3, rim=("roccia", 0.75))


def draw_street(c):
    COR.draw(c, y0=-160)
    # balconi con ringhiere su entrambi i lati, alcuni con vasi
    rng = np.random.default_rng(5)
    for side in (-1, 1):
        for d in (2.0, 7.5, 13.0, 19.0, 26.0):
            for Y in (-5.2, -8.4, -11.6):
                if rng.random() < 0.35:
                    continue
                xa, ya = COR.to_screen(side * COR.half, Y, d)
                xb, yb = COR.to_screen(side * (COR.half - 0.8), Y, d + 1.6)
                k = 1 / (1 + d / 10)
                rail = px.rect(c, min(xa, xb), min(ya, yb) - 5 * k * 4, max(xa, xb), max(ya, yb))
                rr = rail.reg
                bars = (np.floor(rr.U) % 3 == 0) | (rr.V < rail.reg.V.min() + 1.5) | (rr.V > rr.V.max() - 1)
                px.paint(c, rail.where(bars), "bordeaux", 0.18, outline=False)
                if rng.random() < 0.5:
                    px.dots(c, [((xa + xb) / 2, min(ya, yb) - 6 * k * 4)], "pomodoro", 0.6, size=3 * k * 3)


def draw_laundry(c):
    for d, Y, sd in ((5.0, -13, 1), (8, -11, 2), (10, -13, 3), (15, -9.5, 4), (22, -12.5, 5), (32, -10, 6), (44, -12, 7)):
        COR.laundry(c, d, Y, c.t, sd)


def draw_life(c):
    t = c.t
    # la nonna sul balcone e il paniere che scende
    X, Y, d = BALC
    bx, by = COR.to_screen(X - 0.7, Y, d)
    k = 1 / (1 + d / 10) * COR.S / 40
    L.person(c, bx, by + 8 * k, 40 * k, outfit=6, facing=-1, hair="bianco")
    rail = px.rect(c, bx - 16 * k, by - 4 * k, bx + 14 * k, by + 8 * k)
    px.paint(c, rail, "bordeaux", 0.2 + 0.15 * (np.floor(rail.reg.U / 2) % 2), outline=True)
    drop = 30 + 140 * min(1.0, t / 1.2)
    hx, hy = bx - 10 * k, by - 18 * k
    rope = px.line(c, hx, hy, hx - 2, hy + drop, 1)
    px.paint(c, rope, "crema", 0.6, outline=False)
    bask = px.ellipse(c, hx - 2, hy + drop + 6, 8, 6) & px.rect(c, hx - 11, hy + drop + 3, hx + 7, hy + drop + 14)
    px.paint(c, bask, "ocra", 0.35 + 0.3 * (np.floor(bask.reg.U) % 2), outline=True)
    px.dots(c, [(hx - 5, hy + drop + 2), (hx + 1, hy + drop + 2)], "pomodoro", 0.6, size=3)
    # bambini che giocano a pallone
    for i, (X2, d2) in enumerate(((-1.4, 5.0), (1.2, 8.0))):
        x, y = COR.to_screen(X2, COR.eye, d2)
        L.person(c, x, y, 58 / (1 + d2 / 10), outfit=i + 2, phase=t * 2 + i * 0.5, facing=1 if i == 0 else -1)
    xa, ya = COR.to_screen(-1.4, COR.eye, 5.0)
    xb, yb = COR.to_screen(1.2, COR.eye, 8.0)
    q = (t * 1.3) % 1.0
    bxp = xa + (xb - xa) * q
    byp = ya + (yb - ya) * q - math.sin(math.pi * q) * 40 - 6
    ball = px.ellipse(c, bxp, byp, 4, 4)
    px.paint(c, ball, "bianco", 0.3 + 0.7 * px.dome_light(ball), outline=True)
    L.birds(c, t, 4, 90, 170, seed=3, spread=60)


DEFAULT_CAMERA = {"focus": [135, 300], "subject_z": 10,
                  "moves": [{"type": "tilt", "start": 0, "dur": 1.2, "from": -60, "to": 0, "ease": "outQuad"},
                            {"type": "dolly", "start": 0, "dur": 1.2, "to": 0.2, "ease": "linear"}]}


def build(params, camera_spec=None, fps=30):
    layers = [Layer("far", 40.0, draw_far), Layer("street", 10.0, draw_street),
              Layer("laundry", 9.6, draw_laundry, static=False), Layer("life", 9.0, draw_life, static=False)]
    return L.scene(layers, params, camera_spec, DEFAULT_CAMERA, fps, MOOD)
