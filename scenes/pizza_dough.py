"""Scena 3, capitolo 1: l'impasto.

Mani infarinate che impastano sul piano (tempo reale), poi tilt verso il basso fino
al frigo aperto sotto il piano: ciotola di vetro con l'impasto che raddoppia nella
luce teal, mentre il tempo passa da 64x più lento a velocità reale (x2 a ogni battuta).
Parametri: rise_start / rise_end (secondi di scena) per la lievitazione.
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.px import Shape
from engine.scene import Layer
from scenes import kitchen as K
from scenes.common import build_scene, capsule, flour_air, smoothstep

DOUGH = (135.0, 318.0)
FRIDGE = (300.0, 392.0, 502.0, 590.0)     # x0, y0, x1, y1 (sotto il piano, fino al battiscopa)
BOWL = (390.0, 548.0)                    # ciotola sul ripiano basso


def draw_counter_dough(c: px.Canvas) -> None:
    K.draw_counter(c)
    _draw_fridge(c)
    # farina sparsa sul piano
    fl = px.ellipse(c, DOUGH[0] + 4, DOUGH[1] + 8, 78, 26)
    r = fl.reg
    n = px.smooth_noise(r.U, r.V, 7, 3)
    m = fl.mask & ((fl.nx ** 2 + fl.ny ** 2) < 0.55 + 0.5 * n)
    px.paint(c, Shape(r, m), "farina", 0.25 + 0.5 * (px.block_noise(r.U, r.V, 1, 4) > 0.35), outline=False)
    K.flour_dust(c, DOUGH[0], DOUGH[1] + 6, 95, 30, 120, 8)
    # caraffa d'acqua, sacco di farina, bustina di lievito, ciotolina di sale
    _jug(c, 36, 300)
    _sack(c, 226, 296)
    salt = px.ellipse(c, 196, 352, 12, 5)
    px.paint(c, salt, "legno", 0.4, outline=True)
    px.paint(c, px.ellipse(c, 196, 351, 9, 3), "farina", 0.85, outline=False)


def _jug(c, cx, base):
    K.shadow(c, cx + 5, base + 1, 15, 4)
    body = px.rrect(c, cx - 13, base - 40, cx + 13, base, 4)
    r = body.reg
    water = r.V > base - 28
    px.paint(c, body.where(~water), "vetro", 0.55 + 0.3 * np.clip(-body.nx, 0, 1), outline=False)
    px.paint(c, body.where(water), "mare", 0.45 + 0.4 * np.clip(-body.nx, 0, 1), outline=False)
    px.paint(c, Shape(r, px.outline_mask(body.mask)), "teal", 0.1, outline=False)
    for k in range(3):                                   # tacche di misura
        tick = px.rect(c, cx + 5, base - 34 + k * 9, cx + 10, base - 33 + k * 9)
        px.paint(c, tick, "ceramica", 0.9, outline=False)
    handle = px.ellipse(c, cx + 16, base - 22, 6, 11)
    handle = handle.where((handle.nx ** 2 + handle.ny ** 2) > 0.45)
    px.paint(c, handle, "vetro", 0.6, outline=True)
    px.paint(c, px.rect(c, cx - 10, base - 38, cx - 8, base - 6), "ceramica", 1.0, outline=False)


def _sack(c, cx, base):
    K.shadow(c, cx + 6, base + 1, 26, 5)
    bag = px.polygon(c, [(cx - 24, base), (cx - 20, base - 44), (cx - 26, base - 54), (cx - 8, base - 50),
                         (cx + 6, base - 56), (cx + 22, base - 48), (cx + 20, base - 40), (cx + 25, base)])
    r = bag.reg
    weave = ((np.floor(r.U) + np.floor(r.V)) % 2 == 0) * 0.05
    px.paint(c, bag, "crema", 0.45 + weave + 0.25 * np.clip(-(r.U - cx) / 25, -1, 1)
             + 0.05 * np.sin(r.U * 0.6), outline=True)
    band = bag.where(np.abs(r.V - (base - 22)) < 6)
    px.paint(c, band, "maiolica", 0.45 + 0.2 * (r.U < cx), outline=False)
    px.paint(c, px.ellipse(c, cx, base - 22, 4, 4), "oro", 0.7, outline=True)
    heap = px.ellipse(c, cx - 2, base - 52, 14, 5)
    px.paint(c, heap, "farina", 0.7 + 0.3 * px.dome_light(heap), outline=False)


def _draw_fridge(c: px.Canvas) -> None:
    x0, y0, x1, y1 = FRIDGE
    t_ = 4
    shell = px.rect(c, x0, y0, x1, y1)
    px.paint(c, shell, "ceramica", 0.75 + 0.1 * np.clip(-shell.nx, 0, 1), outline=True)
    cav = px.rect(c, x0 + t_, y0 + t_, x1 - t_, y1 - t_ - 6)
    r = cav.reg
    # luce teal dall'alto, più chiara al centro; nervature della parete di fondo
    light = 0.78 - 0.55 * (r.V - y0) / (y1 - y0) - 0.25 * np.abs(r.U - (x0 + x1) / 2) / ((x1 - x0) / 2)
    ribs = ((r.U - x0) % 14) < 1.2
    px.paint(c, cav, "frigo", np.where(ribs, light - 0.12, light), outline=False)
    # pareti laterali in prospettiva
    for side in (0, 1):
        xa = x0 + t_ if side == 0 else x1 - t_
        xb = xa + (14 if side == 0 else -14)
        wall = px.polygon(c, [(xa, y0 + t_), (xb, y0 + t_ + 10), (xb, y1 - t_ - 16), (xa, y1 - t_ - 6)])
        px.paint(c, wall, "frigo", 0.35 + 0.25 * side, outline=False)
    # lampadina
    bulb = px.rrect(c, (x0 + x1) / 2 - 12, y0 + t_, (x0 + x1) / 2 + 12, y0 + t_ + 5, 2)
    px.paint(c, bulb, "frigo", 1.0, outline=True)
    # ripiani di vetro
    for sy in (y0 + 80, y0 + 170):
        sh = px.rect(c, x0 + t_, sy, x1 - t_, sy + 3)
        px.paint(c, sh, "frigo", np.where(sh.reg.V < sy + 1, 1.0, 0.55), outline=False)
        px.paint(c, px.rect(c, x0 + t_, sy + 3, x1 - t_, sy + 5), "frigo", 0.15, outline=False)
    D = x0 - 34.0                                        # gli oggetti erano disegnati per x0 = 34
    # cose sul ripiano alto: limoni, vasetto, bottiglia d'acqua, uova
    for (u, rr) in ((62, 8), (76, 7)):
        lem = px.ellipse(c, u + D, y0 + 72, rr, rr * 0.8)
        px.paint(c, lem, "limone", 0.15 + 0.8 * px.dome_light(lem, 0.2), outline=True)
    jar = px.rect(c, 96 + D, y0 + 52, 116 + D, y0 + 80)
    px.paint(c, jar, "salsa", 0.3 + 0.5 * np.clip(-jar.nx, 0, 1), outline=True)
    px.paint(c, px.rect(c, 95 + D, y0 + 46, 117 + D, y0 + 53), "tessuto", 0.55, outline=True)
    bottle = px.rrect(c, 180 + D, y0 + 26, 198 + D, y0 + 80, 5)
    px.paint(c, bottle, "mare", 0.35 + 0.5 * np.clip(-bottle.nx, 0, 1), outline=True)
    px.paint(c, px.rect(c, 185 + D, y0 + 18, 193 + D, y0 + 27), "maiolica", 0.5, outline=True)
    for k in range(3):
        egg = px.ellipse(c, 138 + D + k * 11, y0 + 73, 5, 7)
        px.paint(c, egg, "crema", 0.3 + 0.7 * px.dome_light(egg, 0.3), outline=True)
    # mozzarella in confezione e lattina sul ripiano medio
    pack = px.rrect(c, 160 + D, y0 + 140, 214 + D, y0 + 168, 4)
    px.paint(c, pack, "ceramica", 0.75, outline=True)
    px.paint(c, px.ellipse(c, 176 + D, y0 + 156, 10, 9), "mozzarella", 0.8, outline=True)
    px.paint(c, px.ellipse(c, 198 + D, y0 + 157, 9, 8), "mozzarella", 0.7, outline=True)
    px.paint(c, px.rect(c, 54 + D, y0 + 128, 74 + D, y0 + 168), "pomodoro", 0.45, outline=True)
    # piedini e bordo inferiore (cassetto)
    drawer = px.rect(c, x0 + t_, y1 - t_ - 6, x1 - t_, y1 - t_)
    px.paint(c, drawer, "frigo", 0.6, outline=True)


def draw_bowl(c: px.Canvas) -> None:
    """Ciotola di vetro con l'impasto che lievita (rise 0..1 da c.t, vedi build)."""
    rise = c.rise
    cx, base = BOWL
    rx = 40
    # impasto dentro: la cupola cresce (volume doppio a rise=1)
    dome_h = 10 + 22 * rise
    dough_rx = 33 + 4 * rise
    dough = px.ellipse(c, cx, base - 16, dough_rx, dome_h)
    dough = dough.where(dough.reg.V < base - 6)
    r = dough.reg
    bubbles = (px.block_noise(r.U, r.V, 2, 17) > 0.93 - 0.08 * rise)
    val = 0.25 + 0.7 * px.dome_light(dough, 0.2)
    px.paint(c, dough, "impasto", np.where(bubbles, val - 0.25, val), outline=True)
    # ciotola di vetro: corpo trasparente (dithering), bordo e riflessi
    body = px.ellipse(c, cx, base - 20, rx, 26) & px.rect(c, cx - rx - 1, base - 20, cx + rx + 1, base + 7)
    br = body.reg
    h, w = br.U.shape
    yy = np.arange(br.ys.start, br.ys.start + h) % 2
    xx = np.arange(br.xs.start, br.xs.start + w) % 2
    tint = body.mask & ((yy[:, None] + xx[None, :]) % 2 == 0)
    px.paint(c, Shape(br, tint), "frigo", 0.75, outline=False)
    px.paint(c, Shape(br, px.outline_mask(body.mask)), "frigo", 0.95, outline=False)
    hl = px.line(c, cx - rx + 7, base - 14, cx - rx + 12, base + 1, 1.5)
    px.paint(c, hl, "frigo", 1.0, outline=False)
    rim = px.ellipse(c, cx, base - 20, rx + 1, 6)
    rim = rim.where((rim.nx ** 2 + rim.ny ** 2) > 0.6)
    px.paint(c, rim, "frigo", 0.95, outline=False)
    # pellicola trasparente sopra la ciotola che si gonfia
    film = px.ellipse(c, cx, base - 20 - 4 * rise, rx, 6 + 4 * rise)
    film = film.where(film.ny < -0.35)
    px.paint(c, Shape(film.reg, px.outline_mask(film.mask) & film.mask), "frigo", 1.0, outline=False)


def draw_hands(c: px.Canvas) -> None:
    """Impasto e mani infarinate: spinta alternata col tempo di animazione."""
    t = c.t
    if c.knead_off:
        return
    cx, cy = DOUGH
    ph = 2 * math.pi * 1.0 * t
    sq = math.sin(ph)
    # palla d'impasto che si schiaccia e si allunga
    dough = px.ellipse(c, cx + 2 * sq, cy - 2, 40 + 5 * sq, 19 - 2 * sq)
    r = dough.reg
    fold = np.abs(np.sin((r.U - cx) * 0.18 + sq + (r.V - cy) * 0.1)) < 0.12
    val = 0.3 + 0.65 * px.dome_light(dough, 0.2)
    px.paint(c, dough, "impasto", np.where(fold & (dough.ny > -0.4), val - 0.2, val), outline=True)
    px.dots(c, [(cx - 14, cy - 12), (cx + 6, cy - 14), (cx + 18, cy - 8)], "farina", 1.0)
    for side in (-1, 1):
        push = math.sin(ph + (0 if side < 0 else math.pi))
        wx = cx + side * 20 + push * 2
        wy = cy - 16 + push * 4                                 # mani sulla parte alta della palla
        ex, ey = cx + side * 60, 500                           # gomito fuori campo in basso
        # manica arrotolata lungo lo stesso asse del braccio
        mx, my = ex + (wx - ex) * 0.42, ey + (wy - ey) * 0.42
        sleeve = capsule(c, ex, ey, mx, my, 30)
        px.paint(c, sleeve, "teal", 0.35 + 0.35 * np.clip(-sleeve.nx * 0.8 + 0.2, 0, 1), outline=True)
        arm = capsule(c, mx, my, wx, wy + 10, 23)
        px.paint(c, arm, "pelle", 0.35 + 0.45 * np.clip(-arm.nx * 0.7 - arm.ny * 0.5 + 0.3, 0, 1), outline=True)
        palm = px.ellipse(c, wx, wy + 3, 13, 10)
        px.paint(c, palm, "pelle", 0.3 + 0.65 * px.dome_light(palm, 0.2), outline=True)
        for k in range(4):
            fx = wx - side * 3 + (k - 1.5) * 5.5
            fing = capsule(c, fx, wy - 1, fx - side * 2, wy - 11 + abs(k - 1.5) * 2, 5)
            px.paint(c, fing, "pelle", 0.4 + 0.45 * np.clip(-fing.nx - fing.ny * 0.5, 0, 1), outline=True)
        thumb = capsule(c, wx - side * 10, wy + 6, wx - side * 15, wy - 1, 5)
        px.paint(c, thumb, "pelle", 0.45, outline=True)
        rng = np.random.default_rng(3 if side < 0 else 4)
        pts = np.stack([wx + rng.uniform(-12, 12, 12), wy + rng.uniform(-10, 12, 12)], 1)
        px.dots(c, pts, "farina", rng.uniform(0.6, 1, 12))     # mani infarinate


DEFAULT_CAMERA = {
    "focus": [135, 318], "subject_z": 10,
    "moves": [
        {"type": "whip", "start": 0.0, "dur": 0.35, "from": -320, "to": 0, "ease": "outCubic"},
        {"type": "dolly", "start": 0.3, "dur": 3.2, "to": 0.5},
        {"type": "orbit", "start": 0.0, "dur": 3.5, "from": -6, "to": 6},
        {"type": "tilt", "start": 3.5, "dur": 1.5, "to": 250},
        {"type": "pan", "start": 3.5, "dur": 1.5, "to": 255},
        {"type": "dolly", "start": 5.0, "dur": 3.0, "to": 0.6, "ease": "inOutQuad"},
        {"type": "orbit", "start": 5.0, "dur": 3.0, "from": 0, "to": -8},
    ],
    "speed": [{"t": 0, "speed": 1}, {"t": 5.0, "speed": 0.015625}, {"t": 5.5, "speed": 0.03125},
              {"t": 6.0, "speed": 0.0625}, {"t": 6.5, "speed": 0.125}, {"t": 7.0, "speed": 0.25},
              {"t": 7.5, "speed": 0.5}],
}


def build(params: dict, camera_spec: dict | None = None, fps: int = 30):
    rs, re = float(params.get("rise_start", 5.0)), float(params.get("rise_end", 8.0))
    knead_end = float(params.get("knead_end", 4.6))
    holder = {}

    def with_state(fn):
        def draw(c):
            scene = holder["scene"]
            t_now = scene._t_now
            cam = scene.camera
            a, b = cam.tau(rs), cam.tau(re - 1.0 / fps)
            c.rise = smoothstep((cam.tau(t_now) - a) / max(b - a, 1e-6)) if t_now >= rs else 0.0
            c.knead_off = t_now > knead_end
            fn(c)
        return draw

    layers = [
        Layer("far", 60.0, K.draw_far),
        Layer("wall", 14.0, K.draw_wall),
        Layer("counter", 10.0, draw_counter_dough),
        Layer("bowl", 9.95, with_state(draw_bowl), static=False),
        Layer("hands", 9.6, with_state(draw_hands), static=False),
        Layer("front", 5.0, K.draw_front_basil),
        Layer("flour", 6.0, lambda c: flour_air(c, 30, 9, 90, 470), static=False),
    ]
    scene = build_scene(layers, params, camera_spec, DEFAULT_CAMERA, fps)
    holder["scene"] = scene
    return scene
