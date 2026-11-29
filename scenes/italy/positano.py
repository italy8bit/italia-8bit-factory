"""B1 - Positano al tramonto (apertura e chiusura del video).

Case colorate a cascata sulla scogliera, cupola di maiolica, spiaggia con gli ombrelloni,
una barca di legno che entra lasciando la scia. In primo piano un pergolato di limoni.
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.scene import Layer
from scenes.italy import lib as L

MOOD = "tramonto"
HORIZON = 232
SUN = (214, 222)
COLORS = ["rosa", "ocra", "bianco", "muro", "limone", "bianco", "rosa", "intonaco"]


def draw_far(c):
    L.sky(c, MOOD, HORIZON, SUN)
    L.clouds(c, MOOD, [(80, 150, 44, 3.5, 0.5), (190, 128, 36, 3, 0.42), (150, 186, 52, 3, 0.68), (240, 200, 26, 2, 0.75)])
    L.sun_disc(c, *SUN, 13, MOOD)
    L.ridge(c, [(150, HORIZON), (200, HORIZON - 8), (250, HORIZON - 14), (330, HORIZON - 10)], "roccia", 0.35, 0.06, HORIZON + 2, 2)


def draw_sea(c):
    L.sea(c, MOOD, HORIZON, 520, SUN[0], c.t)


def slope_x(y):
    """Bordo destro della scogliera alla quota y."""
    return np.interp(y, EDGE_Y, EDGE_X)


EDGE_Y = [90, 118, 150, 182, 210, 248, 282, 318, 350, 388, 420, 470]
EDGE_X = [8, 34, 52, 74, 100, 116, 140, 150, 176, 192, 214, 240]


def draw_town(c):
    cliff = px.polygon(c, [(-40, 520), (-40, 80)] + [(x + 6, y) for x, y in zip(EDGE_X, EDGE_Y)] + [(260, 520)])
    r = cliff.reg
    px.paint(c, cliff, "roccia", 0.3 + 0.15 * (px.block_noise(r.U, r.V, 3, 5) - 0.5) - 0.002 * (r.V - 200), outline=False)
    # vegetazione sparsa
    veg = cliff.where(px.smooth_noise(r.U, r.V, 9, 8) > 0.62)
    px.paint(c, veg, "prato", 0.25 + 0.2 * px.block_noise(r.U, r.V, 2, 3), outline=False)
    # case a cascata: file oblique seguendo la scogliera, dall'alto verso il basso
    rng = np.random.default_rng(14)
    for row in range(16):
        y = 104 + row * 21 + (row % 2) * 4
        xr = float(slope_x(y)) - 6 - (row % 3) * 5
        x = xr
        while x > -40:
            w = rng.uniform(10, 18)
            h = rng.uniform(9, 15)
            col = COLORS[int(rng.integers(len(COLORS)))]
            if rng.random() < 0.3 or (row % 3 == 2 and rng.random() < 0.4):
                x -= w + rng.uniform(4, 12)          # varco: si vede la scogliera
                continue
            house = px.rect(c, x - w, y - h, x, y + 6)
            px.paint(c, house, col, 0.5 + 0.3 * np.clip(-house.nx, 0, 1) + 0.15 * (x > xr - 30), outline=True)
            for wx in np.arange(x - w + 3, x - 2, 5):
                for wy in (y - h + 3, y - h + 8):
                    if wy < y + 2 and rng.random() < 0.7:
                        px.paint(c, px.rect(c, wx, wy, wx + 2, wy + 3), "bordeaux", 0.2, outline=False)
            if rng.random() < 0.3:                       # terrazza con pergola
                px.paint(c, px.rect(c, x - w, y - h - 2, x, y - h), "basilico", 0.4, outline=False)
            x -= w + rng.uniform(0, 3)
    # chiesa con la cupola di maiolica gialla e verde
    dome_x, dome_y = 92, 300
    drum = px.rect(c, dome_x - 16, dome_y, dome_x + 16, dome_y + 20)
    px.paint(c, drum, "bianco", 0.5 + 0.3 * np.clip(-drum.nx, 0, 1), outline=True)
    dome = px.ellipse(c, dome_x, dome_y, 18, 18) & px.rect(c, dome_x - 19, dome_y - 19, dome_x + 19, dome_y)
    ang = np.arctan2(dome.reg.V - dome_y, dome.reg.U - dome_x)
    tiles = (np.floor(ang * 8) % 2 == 0)
    px.paint(c, dome.where(tiles), "oro", 0.45 + 0.45 * px.dome_light(dome, 0.2), outline=False)
    px.paint(c, dome.where(~tiles), "persiana", 0.3 + 0.5 * px.dome_light(dome, 0.2), outline=False)
    px.paint(c, px.rect(c, dome_x - 3, dome_y - 25, dome_x + 3, dome_y - 17), "bianco", 0.7, outline=True)
    # spiaggia con gli ombrelloni arancioni
    beach = px.polygon(c, [(150, 430), (270, 400), (300, 440), (300, 470), (160, 470)])
    px.paint(c, beach, "pietra", 0.55 + 0.1 * (px.block_noise(beach.reg.U, beach.reg.V, 1, 2) - 0.5), outline=False)
    for row in range(3):
        for k in range(6):
            ux = 170 + k * 18 + row * 8
            uy = 430 + row * 12 - k * 4
            pole = px.line(c, ux, uy, ux, uy + 7, 1)
            px.paint(c, pole, "legno", 0.3, outline=False)
            top = px.ellipse(c, ux, uy, 7, 3) & px.rect(c, ux - 8, uy - 4, ux + 8, uy + 1)
            px.paint(c, top, "pomodoro", 0.5 + 0.35 * px.dome_light(top, 0.2), outline=True)


def draw_boat(c):
    t = c.t
    L.boat(c, 120 + 30 * t, 372, 1.5, "bianco", "maiolica", t)
    L.boat(c, 228 - 8 * t, 300, 0.8, "crema", "tessuto", t, wake=False)
    L.birds(c, t, 4, 140, 110, seed=8, spread=70)


def draw_pergola(c):
    t = c.t
    beam = px.line(c, -10, 62, 170, 30, 5)
    px.paint(c, beam, "legno", 0.35, outline=True)
    beam2 = px.line(c, 40, 0, 60, 90, 4)
    px.paint(c, beam2, "legno", 0.3, outline=True)
    rng = np.random.default_rng(21)
    for k in range(34):
        u = rng.uniform(-10, 160)
        v = 62 - (u + 10) * 32 / 180 + rng.uniform(-10, 22)
        lf = px.leaf(c, u, v, rng.uniform(12, 18), 6, rng.uniform(0.6, 2.6), 0.08)
        px.paint(c, lf, "basilico", 0.2 + 0.5 * rng.random(), outline=True)
    for (u, v) in ((22, 90), (60, 78), (98, 70), (130, 56), (40, 100)):
        sw = 1.5 * math.sin(t * 2 + u)
        stem = px.line(c, u, v - 10, u + sw, v - 5, 1)
        px.paint(c, stem, "basilico", 0.3, outline=False)
        lem = px.ellipse(c, u + sw, v, 6, 8)
        px.paint(c, lem, "limone", 0.15 + 0.85 * px.dome_light(lem, 0.2), outline=True)
    # ringhiera della terrazza in basso
    rail = px.rect(c, -10, 452, 140, 458)
    px.paint(c, rail, "bianco", 0.7, outline=True)
    for k in range(9):
        post = px.rect(c, -6 + k * 17, 458, -1 + k * 17, 490)
        px.paint(c, post, "bianco", 0.55 + 0.2 * np.clip(-post.nx, 0, 1), outline=True)


DEFAULT_CAMERA = {"focus": [150, 300], "subject_z": 10,
                  "moves": [{"type": "dolly", "start": 0, "dur": 1.2, "from": 0, "to": 0.25, "ease": "linear"},
                            {"type": "truck", "start": 0, "dur": 1.2, "from": 0, "to": 4, "ease": "linear"}]}


def build(params, camera_spec=None, fps=30):
    layers = [Layer("far", 60.0, draw_far), Layer("sea", 30.0, draw_sea, static=False), Layer("town", 12.0, draw_town),
              Layer("boat", 11.0, draw_boat, static=False), Layer("pergola", 4.0, draw_pergola, static=False)]
    return L.scene(layers, params, camera_spec, DEFAULT_CAMERA, fps, MOOD)
