"""Scena 2: il banco di cucina visto dall'alto con tutti gli ingredienti.

Stesso marmo, stesso canovaccio a quadri e stessa luce da alto-sinistra della cucina.
Livelli: piano (z 10), ingredienti (z 8.5, più vicini alla camera dall'alto), farina nell'aria (z 6).
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.px import Shape
from engine.scene import Layer
from scenes import kitchen as K
from scenes.common import build_scene, capsule, flour_air, sparkles

SH = (5, 7)   # direzione dell'ombra (luce da alto-sinistra)


def shadow_of(c: px.Canvas, shape_fn, strength=0.22):
    sh = shape_fn(SH[0], SH[1])
    px.paint(c, sh, "pietra", strength, outline=False)


def draw_table(c: px.Canvas) -> None:
    top = K.full_shape(c, -420, -200, 700, 800)
    r = top.reg
    val = 0.74 - 0.0005 * (r.U - 40) - 0.0004 * (r.V - 100)
    vein = np.abs(np.sin(r.U * 0.05 + r.V * 0.08 + 4 * px.smooth_noise(r.U, r.V, 34, 3))) < 0.03
    vein2 = np.abs(np.sin(r.U * 0.11 - r.V * 0.04 + 3 * px.smooth_noise(r.U, r.V, 20, 8))) < 0.02
    val = np.where(vein, val - 0.12, np.where(vein2, val - 0.06, val + 0.05 * (px.block_noise(r.U, r.V, 2, 13) - 0.5)))
    # luce calda della finestra (che sta in alto, fuori campo)
    val = val + 0.12 * np.clip(1 - np.abs(r.U - 135) / 120, 0, 1) * np.clip(1 - (r.V - 60) / 260, 0, 1)
    px.paint(c, top, "pietra", val, outline=False)
    # canovaccio a quadri in basso a destra (stesso della cucina)
    cloth = px.polygon(c, [(170, 372), (300, 350), (320, 470), (196, 480)])
    cr = cloth.reg
    cu = np.floor((cr.U * 0.98 + cr.V * 0.17) / 8)
    cv = np.floor((cr.V * 0.98 - cr.U * 0.17) / 8)
    red = (cu % 2 == 0) | (cv % 2 == 0)
    both = (cu % 2 == 0) & (cv % 2 == 0)
    fold = 0.08 * np.sin(cr.U * 0.12 + cr.V * 0.05)
    px.paint(c, Shape(cr, cloth.mask & both), "tessuto", 0.35 + fold, outline=False)
    px.paint(c, Shape(cr, cloth.mask & red & ~both), "tessuto", 0.6 + fold, outline=False)
    px.paint(c, Shape(cr, cloth.mask & ~red), "crema", 0.75 + fold, outline=False)
    px.paint(c, Shape(cr, px.outline_mask(cloth.mask)), "tessuto", 0.0, outline=False)
    K.flour_dust(c, 60, 230, 50, 26, 90, 6)
    K.flour_dust(c, 160, 280, 30, 20, 40, 9)


def flour_sack(c: px.Canvas, cx, cy) -> None:
    shadow_of(c, lambda dx, dy: px.rrect(c, cx - 46 + dx, cy - 40 + dy, cx + 46 + dx, cy + 44 + dy, 12))
    bag = px.rrect(c, cx - 46, cy - 40, cx + 46, cy + 44, 12)
    r = bag.reg
    weave = ((np.floor(r.U) + np.floor(r.V)) % 2 == 0) * 0.06
    folds = 0.08 * np.sin((r.U - cx) * 0.25 + 1.5 * np.sin((r.V - cy) * 0.15))
    px.paint(c, bag, "crosta", 0.45 + weave + folds + 0.25 * np.clip(-(bag.nx + bag.ny) * 0.5, -0.5, 0.6), outline=True)
    # bordo arrotolato
    roll = px.ellipse(c, cx, cy - 2, 40, 33)
    px.paint(c, roll, "crosta", 0.62 + 0.25 * np.clip(-(roll.nx + roll.ny) * 0.6, -1, 1), outline=True)
    # farina dentro, a cupola
    fl = px.ellipse(c, cx, cy - 2, 33, 27)
    n = px.smooth_noise(fl.reg.U, fl.reg.V, 5, 4)
    px.paint(c, fl, "farina", 0.35 + 0.65 * px.dome_light(fl, 0.2) + 0.1 * (n - 0.5), outline="sel")
    # spago e cartellino senza testo
    tie = px.line(c, cx + 30, cy + 22, cx + 44, cy + 36, 2)
    px.paint(c, tie, "legno", 0.5, outline=False)
    tag = px.rect(c, cx + 40, cy + 33, cx + 52, cy + 41)
    px.paint(c, tag, "crema", 0.7, outline=True)
    # paletta di legno nella farina
    sc = capsule(c, cx + 4, cy - 6, cx + 30, cy - 30, 5)
    px.paint(c, sc, "legno", 0.45 + 0.3 * np.clip(-sc.nx - sc.ny, -1, 1), outline=True)
    bowl = px.ellipse(c, cx - 2, cy - 2, 9, 8)
    px.paint(c, bowl, "legno", 0.3 + 0.4 * px.dome_light(bowl), outline=True)
    inner = px.ellipse(c, cx - 2, cy - 3, 6, 5)
    px.paint(c, inner, "farina", 0.8, outline=False)


def yeast_packet(c: px.Canvas, cx, cy) -> None:
    shadow_of(c, lambda dx, dy: px.rect(c, cx - 18 + dx, cy - 13 + dy, cx + 18 + dx, cy + 13 + dy))
    p = px.rect(c, cx - 18, cy - 13, cx + 18, cy + 13)
    r = p.reg
    crimp = ((r.V < cy - 10) | (r.V > cy + 10)) & (np.floor(r.U) % 2 == 0)
    val = 0.55 + 0.3 * np.clip(-(p.nx * 0.5 + p.ny * 0.6), -1, 1)
    px.paint(c, p, "oro", np.where(crimp, 0.3, val), outline=True)
    band = px.rect(c, cx - 18, cy - 4, cx + 18, cy + 4)
    px.paint(c, band, "salsa", 0.5 + 0.2 * (band.reg.V < cy - 2), outline=False)
    # piccolo disegno di spiga (niente testo)
    for k in range(3):
        g = px.ellipse(c, cx - 8 + k * 5, cy, 2.2, 1.6)
        px.paint(c, g, "crema", 0.9, outline=False)
    px.sparkle(c, cx - 12, cy - 8, 2, "oro", 0.25)


def passata_jar(c: px.Canvas, cx, cy) -> None:
    shadow_of(c, lambda dx, dy: px.ellipse(c, cx + dx, cy + dy, 25, 25))
    glass = px.ellipse(c, cx, cy, 25, 25)
    px.paint(c, glass, "salsa", 0.35 + 0.4 * px.dome_light(glass, 0.2), outline=True)
    ring = px.ellipse(c, cx, cy, 25, 25)
    ring = ring.where((ring.nx ** 2 + ring.ny ** 2) > 0.78)
    px.paint(c, ring, "vetro", 0.5 + 0.4 * np.clip(-(ring.nx + ring.ny), 0, 1), outline=False)
    lid = px.ellipse(c, cx, cy, 19, 19)
    r = lid.reg
    d = np.sqrt(lid.nx ** 2 + lid.ny ** 2)
    ridges = (d > 0.82) & (np.floor(np.arctan2(lid.ny, lid.nx) * 10) % 2 == 0)
    gingham = ((np.floor((r.U - cx) / 4) + np.floor((r.V - cy) / 4)) % 2 == 0) & (d < 0.8)
    val = 0.45 + 0.35 * np.clip(-(lid.nx + lid.ny) * 0.6, -1, 1)
    px.paint(c, lid, "tessuto", np.where(ridges, 0.15, val), outline=True)
    px.paint(c, Shape(r, lid.mask & gingham), "crema", 0.75 + 0.2 * (lid.ny < 0), outline=False)
    px.sparkle(c, cx - 14, cy - 16, 2, "oro", 0.3)


def oil_bottle_lying(c: px.Canvas, x0, y0, x1, y1) -> None:
    shadow_of(c, lambda dx, dy: px.line(c, x0 + dx, y0 + dy, x1 + dx, y1 + dy, 20))
    body = capsule(c, x0, y0, x1, y1, 20)
    px.paint(c, body, "olio", 0.3 + 0.6 * np.clip(-body.nx * 0.6 - body.ny * 0.8, 0, 1), outline=True)
    # etichetta crema senza testo con rametto
    mx, my = x0 + (x1 - x0) * 0.45, y0 + (y1 - y0) * 0.45
    lab = capsule(c, mx - (x1 - x0) * 0.15, my - (y1 - y0) * 0.15, mx + (x1 - x0) * 0.15, my + (y1 - y0) * 0.15, 20)
    px.paint(c, lab, "crema", 0.5 + 0.4 * np.clip(-lab.ny - lab.nx * 0.5, 0, 1), outline=True)
    lf = px.leaf(c, mx - 5, my + 2, 10, 4, -0.3)
    px.paint(c, lf, "basilico", 0.45, outline=False)
    dxn, dyn = (x1 - x0), (y1 - y0)
    L = math.hypot(dxn, dyn)
    ux, uy = dxn / L, dyn / L
    nx0, ny0 = x1 + ux * 2, y1 + uy * 2
    neck = capsule(c, nx0, ny0, nx0 + ux * 18, ny0 + uy * 18, 8)
    px.paint(c, neck, "vetro", 0.4 + 0.4 * np.clip(-neck.ny, 0, 1), outline=True)
    cap = capsule(c, nx0 + ux * 18, ny0 + uy * 18, nx0 + ux * 25, ny0 + uy * 25, 10)
    px.paint(c, cap, "rame", 0.4 + 0.4 * np.clip(-cap.ny, 0, 1), outline=True)
    hl = px.line(c, x0 + 2, y0 - 5, x1 - 6, y1 - 5, 2)
    px.paint(c, hl, "olio", 1.0, outline=False)


def mozzarella_top(c: px.Canvas, cx, cy) -> None:
    shadow_of(c, lambda dx, dy: px.ellipse(c, cx + dx, cy + dy, 34, 32))
    bowl = px.ellipse(c, cx, cy, 34, 32)
    px.paint(c, bowl, "maiolica", 0.3 + 0.5 * np.clip(-(bowl.nx + bowl.ny) * 0.5 + 0.3, 0, 1), outline=True)
    band = Shape(bowl.reg, bowl.mask & (np.abs(np.sqrt(bowl.nx ** 2 + bowl.ny ** 2) - 0.9) < 0.04))
    px.paint(c, band, "oro", 0.6, outline=False)
    whey = px.ellipse(c, cx, cy, 27, 25)
    px.paint(c, whey, "ceramica", 0.72 + 0.15 * (px.block_noise(whey.reg.U, whey.reg.V, 3, 2) > 0.8), outline=True)
    for (u, v, r) in ((-6, -4, 15), (10, 9, 9)):
        b = px.ellipse(c, cx + u, cy + v, r, r)
        px.paint(c, b, "mozzarella", 0.15 + 0.85 * px.dome_light(b, 0.1), outline="sel")
    px.sparkle(c, cx - 12, cy - 12, 2, "farina", 0.25)


def basil_bunch(c: px.Canvas, cx, cy) -> None:
    rng = np.random.default_rng(5)
    for k in range(4):
        a = -0.4 + k * 0.25
        st = px.line(c, cx + 30, cy + 22, cx - 6 + k * 5, cy - 4 + k * 3, 2)
        px.paint(c, st, "basilico", 0.3, outline=False)
    for k in range(11):
        a = math.pi + rng.normal(-0.3, 0.7)
        d = rng.uniform(0, 18)
        u, v = cx + math.cos(a) * d * 0.7, cy + math.sin(a) * d * 0.6
        ln = rng.uniform(17, 24)
        sh = px.leaf(c, u + SH[0] * 0.5, v + SH[1] * 0.5, ln, ln * 0.6, a)
        px.paint(c, sh, "pietra", 0.25, outline=False)
        lf = px.leaf(c, u, v, ln, ln * 0.6, a, 0.06)
        vein = np.abs(lf.ny) < 0.12
        val = 0.3 + 0.5 * np.clip(1 - lf.nx * 0.7, 0, 1) * (0.6 + 0.4 * np.clip(-lf.ny * math.copysign(1, math.cos(a)), 0, 1))
        px.paint(c, lf, "basilico", np.where(vein, 0.18, val), outline=True)


def salt_bowl(c: px.Canvas, cx, cy) -> None:
    shadow_of(c, lambda dx, dy: px.ellipse(c, cx + dx, cy + dy, 19, 19))
    b = px.ellipse(c, cx, cy, 19, 19)
    px.paint(c, b, "legno", 0.3 + 0.5 * np.clip(-(b.nx + b.ny) * 0.5 + 0.3, 0, 1), outline=True)
    inner = px.ellipse(c, cx, cy, 14, 14)
    r = inner.reg
    crystals = px.block_noise(r.U, r.V, 1, 21)
    px.paint(c, inner, "farina", 0.45 + 0.5 * crystals * px.dome_light(inner, 0.4), outline=True)
    for k in range(6):
        px.dots(c, [(cx + 22 + k * 3 % 7, cy + 4 + (k * 5) % 9)], "farina", 1.0)


# posizioni (prima dello zoom 1.25 attorno a ITEMS_C); servono anche ai callout del JSON
ITEMS_K, ITEMS_C = 1.25, (135.0, 245.0)
ITEMS = {"flour": (80, 162), "yeast": (200, 136), "oil": (128, 226), "passata": (200, 222),
         "mozzarella": (82, 296), "basil": (148, 318), "salt": (210, 302)}


def draw_items(c: px.Canvas) -> None:
    with c.zoom(ITEMS_K, *ITEMS_C):
        flour_sack(c, *ITEMS["flour"])
        yeast_packet(c, *ITEMS["yeast"])
        oil_bottle_lying(c, 100, 238, 156, 216)
        passata_jar(c, *ITEMS["passata"])
        mozzarella_top(c, *ITEMS["mozzarella"])
        basil_bunch(c, *ITEMS["basil"])
        salt_bowl(c, *ITEMS["salt"])


def draw_fx(c: px.Canvas) -> None:
    sparkles(c, [(52, 140, 0.1), (214, 205, 0.4), (60, 288, 0.7), (130, 228, 0.25)])


DEFAULT_CAMERA = {
    "focus": [135, 240], "subject_z": 9.0,
    "moves": [
        {"type": "whip", "start": 0.0, "dur": 0.35, "from": -320, "to": 0, "ease": "outCubic"},
        {"type": "orbit", "start": 0.0, "dur": 4.0, "from": -9, "to": 9},
        {"type": "dolly", "start": 0.35, "dur": 3.65, "to": 0.5},
    ],
}


def build(params: dict, camera_spec: dict | None = None, fps: int = 30):
    layers = [
        Layer("table", 10.0, draw_table),
        Layer("items", 8.5, draw_items),
        Layer("fx", 8.4, draw_fx, static=False),
        Layer("flour", 6.0, lambda c: flour_air(c, 26, 5), static=False),
    ]
    return build_scene(layers, params, camera_spec, DEFAULT_CAMERA, fps)
