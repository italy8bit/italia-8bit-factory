"""A1 - Scooter nei vicoli di Trastevere al tramonto.

Il vicolo in prospettiva vera con il sole basso in fondo, edera, panni stesi, tavolini
con le tovaglie a quadri, utilitaria gialla. In primo piano lo scooter azzurro con la
coppia attraversa da sinistra a destra (la camera lo segue: parallasse forte).
params.angle = "b": inquadratura alternativa (più bassa, scooter da destra).
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.scene import Layer
from scenes.italy import lib as L

MOOD = "tramonto"


def make_corridor():
    left = [(9, 15, "ocra", 0.5), (7, 12, "rosa", 0.5), (10, 16, "muro", 0.55), (8, 13, "ocra", 0.55),
            (12, 15, "rosa", 0.6), (20, 14, "ocra", 0.6)]
    right = [(8, 13, "muro", 0.55), (10, 16, "ocra", 0.5), (6, 12, "rosa", 0.5), (11, 15, "muro", 0.55),
             (9, 13, "ocra", 0.6), (22, 15, "rosa", 0.6)]
    return L.Corridor(vx=150, vy=282, S=38, half=4.2, eye=1.8, depth=66, left=left, right=right,
                      floor="cobbles", seed=4, sun_side=-1)


COR = make_corridor()


def draw_far(c):
    L.sky(c, MOOD, horizon=295, sun=(150, 258))
    L.clouds(c, MOOD, [(110, 170, 40, 3, 0.55), (200, 150, 34, 3, 0.45), (150, 200, 30, 2.5, 0.7)])
    L.sun_disc(c, 150, 262, 11, MOOD)
    # cupola e campanile in controluce in fondo al vicolo
    dome = px.ellipse(c, 168, 266, 9, 9) & px.rect(c, 158, 256, 178, 266)
    px.paint(c, dome, "bordeaux", 0.35, outline=False)
    px.paint(c, px.rect(c, 166, 252, 170, 258), "bordeaux", 0.35, outline=False)
    px.paint(c, px.rect(c, 138, 250, 142, 282), "bordeaux", 0.3, outline=False)
    roofs = px.polygon(c, [(120, 296), (120, 278), (134, 274), (146, 278), (158, 272), (182, 276), (190, 282), (190, 296)])
    px.paint(c, roofs, "bordeaux", 0.3, outline=False)


def draw_street(c):
    COR.draw(c)
    # edera su un muro a sinistra
    for k in range(70):
        rng = np.random.default_rng(k)
        d = rng.uniform(2, 12)
        Y = rng.uniform(-11, -2)
        x, y = COR.to_screen(-COR.half, Y, d)
        kk = 1 / (1 + d / 10)
        lf = px.leaf(c, x, y, 4 * kk * 3, 3 * kk * 2.4, rng.uniform(0, 6.28))
        px.paint(c, lf, "basilico", 0.25 + 0.5 * rng.random(), outline=False)
    # tavolini con tovaglie a quadri lungo il muro destro
    for d in (4.0, 8.0, 13.0):
        x, y = COR.to_screen(2.6, COR.eye, d)
        k = 1 / (1 + d / 10) * COR.S / 38
        top = px.ellipse(c, x, y - 26 * k, 14 * k, 4 * k)
        r = top.reg
        chk = ((np.floor((r.U - x) / (3 * k + 0.01)) + np.floor((r.V - y) / (2 * k + 0.01))) % 2 == 0)
        px.paint(c, top.where(chk), "tessuto", 0.55, outline=False)
        px.paint(c, top.where(~chk), "crema", 0.85, outline=False)
        cloth = px.rect(c, x - 14 * k, y - 26 * k, x + 14 * k, y - 16 * k)
        px.paint(c, cloth, "tessuto", 0.35, outline=True)
        L.person(c, x + 10 * k, y, 30 * k, outfit=int(d) % 5, facing=-1)
        px.dots(c, [(x - 4 * k, y - 29 * k)], "oro", 0.9, size=2 * k)          # calice
    x, y = COR.to_screen(-2.4, COR.eye, 9.5)
    L.small_car(c, x, y, 1.0 / (1 + 9.5 / 10) * 1.3, "limone", facing=1)
    # gente che passeggia in fondo
    for i, d in enumerate((18, 24, 31)):
        x, y = COR.to_screen((-1) ** i * 1.2, COR.eye, d)
        L.person(c, x, y, 42 / (1 + d / 10), outfit=i + 2, phase=0.0, back=True)


def draw_laundry(c):
    for d, Y, sd in ((9, -10, 1), (16, -11.5, 2), (26, -9.5, 3), (38, -11, 4)):
        COR.laundry(c, d, Y, c.t, sd)


def draw_life(c):
    t = c.t
    for i, d in enumerate((16, 22)):
        x, y = COR.to_screen((-1) ** i * 0.8 - 0.5 + 0.4 * t, COR.eye, d - 1.5 * t)
        L.person(c, x, y, 44 / (1 + d / 10), outfit=i, phase=t * 1.5 + i * 0.5, facing=1)
    L.birds(c, t, 5, 60, 150, seed=6)


def draw_scooter(c):
    t = c.t
    x = 40 + 110 * t
    L.scooter(c, x, 446, 2.8, "azzurro", 2, t)


def draw_front(c):
    # vasi di gerani e lanterna in primo piano
    for (x, y, s) in ((18, 478, 1.0), (258, 470, 0.9)):
        pot = px.rect(c, x - 16 * s, y - 22 * s, x + 16 * s, y)
        px.paint(c, pot, "muro", 0.35 + 0.4 * px.cyl_light(pot), outline=True)
        rng = np.random.default_rng(int(x))
        for k in range(14):
            a = -math.pi / 2 + rng.normal(0, 0.9)
            lf = px.leaf(c, x + rng.uniform(-12, 12) * s, y - 22 * s, rng.uniform(10, 16) * s, 7 * s, a)
            px.paint(c, lf, "basilico", 0.3 + 0.4 * rng.random(), outline=True)
        for k in range(7):
            fl = px.ellipse(c, x + rng.uniform(-14, 14) * s, y - rng.uniform(30, 44) * s, 3.5 * s, 3 * s)
            px.paint(c, fl, "pomodoro", 0.45 + 0.4 * px.dome_light(fl), outline=True)
    lamp_arm = px.line(c, 230, 96, 262, 96, 2)
    px.paint(c, lamp_arm, "bordeaux", 0.2, outline=False)
    lamp = px.polygon(c, [(222, 100), (238, 100), (242, 122), (218, 122)])
    px.paint(c, lamp, "oro", 0.75 + 0.2 * (lamp.reg.V > 108), outline=True)


DEFAULT_CAMERA = {"focus": [135, 300], "subject_z": 10,
                  "moves": [{"type": "truck", "start": 0, "dur": 1.2, "from": -6, "to": 10, "ease": "linear"},
                            {"type": "dolly", "start": 0, "dur": 1.2, "to": 0.25, "ease": "linear"}]}


def build(params, camera_spec=None, fps=30):
    layers = [
        Layer("far", 40.0, draw_far),
        Layer("street", 10.0, draw_street),
        Layer("laundry", 9.0, draw_laundry, static=False),
        Layer("life", 9.5, draw_life, static=False),
        Layer("scooter", 6.0, draw_scooter, static=False),
        Layer("front", 4.0, draw_front),
    ]
    return L.scene(layers, params, camera_spec, DEFAULT_CAMERA, fps, MOOD)
