"""A2 - Il Colosseo all'alba: archi accesi dal sole radente, lo scooter azzurro e il tram
arancione che passano, le rondini in stormo, i lampioni ancora accesi."""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.px import Shape
from engine.scene import Layer
from scenes.italy import lib as L

MOOD = "alba"
CX, TOP, BASE, RX = 135.0, 150.0, 345.0, 128.0


def draw_far(c):
    L.sky(c, MOOD, 330, sun=(40, 300))
    L.clouds(c, MOOD, [(70, 110, 46, 3.5, 0.55), (200, 90, 40, 3, 0.45), (150, 140, 36, 2.5, 0.68)])
    L.sun_disc(c, 30, 300, 12, MOOD)


def draw_colosseum(c):
    """Facciata curva: archi su 3 ordini, attico con finestre, lato destro crollato."""
    r = c.region(CX - RX, TOP - 10, CX + RX, BASE)
    a = np.clip((r.U - CX) / RX, -1, 1)
    theta = np.arcsin(a)                              # angolo sulla pianta ellittica
    bend = 16 * (1 - np.sqrt(1 - a * a))              # le linee orizzontali si curvano (cilindro visto dal basso)
    Vb = r.V - bend
    top_edge = TOP + np.where(a > 0.35, (a - 0.35) * 160, 0) + 4 * np.sin(r.U * 0.5) * (a > 0.35)
    body = (r.V >= top_edge + bend) & (Vb < BASE) & (np.abs(r.U - CX) < RX)
    n_arch = 26
    col = theta * n_arch / math.pi                    # indice di arco (si stringono ai lati)
    fu = col % 1
    tiers = [(BASE - 60, BASE - 4), (BASE - 118, BASE - 66), (BASE - 172, BASE - 124)]
    arches = np.zeros(r.U.shape, bool)
    for (y0, y1) in tiers:
        w = 0.32
        inside = (np.abs(fu - 0.5) < w) & (Vb < y1) & (Vb > y0 + 6)
        cap = (Vb <= y0 + 6 + 8) & (((fu - 0.5) / w) ** 2 + ((Vb - (y0 + 14)) / 8) ** 2 > 1)
        arches |= inside & ~cap
    attic_win = (Vb > TOP + 8) & (Vb < TOP + 16) & (np.abs((col * 0.5) % 1 - 0.5) < 0.12)
    cornices = np.zeros(r.U.shape, bool)
    for y in (BASE - 62, BASE - 120, BASE - 174):
        cornices |= np.abs(Vb - y) < 2
    light = 0.45 + 0.35 * np.clip(-np.sin(theta) * 0.9 + 0.25, -1, 1) - 0.25 * np.abs(a) ** 3 + 0.04 * (px.block_noise(r.U, r.V, 2, 6) - 0.5)
    px.paint(c, Shape(r, body & ~arches), "pietra", np.where(cornices, light + 0.15, light), outline=False)
    # dentro gli archi: luce che filtra dall'altro lato (alba) o ombra
    see_through = arches & body & (Vb < BASE - 66)
    px.paint(c, Shape(r, see_through), "alba", 0.75 + 0.15 * (fu < 0.5), outline=False)
    px.paint(c, Shape(r, arches & body & ~see_through), "bordeaux", 0.15 + 0.1 * (fu > 0.5), outline=False)
    px.paint(c, Shape(r, attic_win & body), "bordeaux", 0.2, outline=False)
    edge = px.outline_mask(body)
    px.paint(c, Shape(r, edge & body), "roccia", 0.2, outline=False)
    # strada, marciapiede, pini marittimi
    road = L.rect_shape(c, -80, BASE, 350, 520)
    rr = road.reg
    lane = (np.abs(rr.V - 420) < 1) & ((rr.U % 24) < 12)
    px.paint(c, road, "acciaio", 0.35 + 0.15 * (rr.V < BASE + 20) + 0.04 * (px.block_noise(rr.U, rr.V, 1, 2) - 0.5),
             outline=False)
    px.paint(c, road.where(lane), "crema", 0.8, outline=False)
    for (x, s) in ((-6, 1.2), (262, 1.0)):
        trunk = px.line(c, x, BASE + 10, x + 6 * s, 120, 4 * s)
        px.paint(c, trunk, "legno", 0.3, outline=True)
        crown = px.ellipse(c, x + 8 * s, 116, 46 * s, 20 * s)
        px.paint(c, crown, "prato", 0.2 + 0.35 * px.dome_light(crown, 0.1) + 0.1 * (px.block_noise(crown.reg.U, crown.reg.V, 3, 4) > 0.6),
                 outline=True)
    for x in (40, 222):
        pole = px.rect(c, x - 1.5, 250, x + 1.5, BASE + 8)
        px.paint(c, pole, "bordeaux", 0.25, outline=False)
        lamp = px.ellipse(c, x, 248, 5, 6)
        px.paint(c, lamp, "oro", 0.85, outline=True)


def draw_traffic(c):
    t = c.t
    # tram arancione da destra
    tx = 300 - 90 * t
    body = px.rrect(c, tx, 352, tx + 120, 396, 4)
    px.paint(c, body, "tessuto", 0.0, outline=False)
    px.paint(c, body, "ocra", 0.55 + 0.2 * (body.reg.V < 362), outline=True)
    for k in range(6):
        wnd = px.rect(c, tx + 6 + k * 19, 358, tx + 20 + k * 19, 372)
        px.paint(c, wnd, "alba", 0.8, outline=True)
    px.paint(c, px.line(c, tx + 40, 352, tx + 60, 330, 1), "bordeaux", 0.2, outline=False)
    for wx in (tx + 20, tx + 100):
        px.paint(c, px.ellipse(c, wx, 398, 5, 4), "bordeaux", 0.1, outline=True)
    L.scooter(c, -20 + 160 * t, 450, 2.4, "azzurro", 2, t)
    L.birds(c, t, 9, 60, 80, seed=11, spread=150)


DEFAULT_CAMERA = {"focus": [135, 260], "subject_z": 10,
                  "moves": [{"type": "dolly", "start": 0, "dur": 1.2, "from": 0, "to": 0.3, "ease": "linear"},
                            {"type": "orbit", "start": 0, "dur": 1.2, "from": -4, "to": 4, "ease": "linear"}]}


def build(params, camera_spec=None, fps=30):
    layers = [Layer("far", 60.0, draw_far), Layer("colosseum", 14.0, draw_colosseum),
              Layer("traffic", 8.0, draw_traffic, static=False)]
    return L.scene(layers, params, camera_spec, DEFAULT_CAMERA, fps, MOOD)
