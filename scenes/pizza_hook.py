"""Scena 1 (hook): pizza margherita finita sul tagliere, nella cucina italiana.

Composizione di riferimento: la scena 7 (loop) la riusa identica.
Effetti animati (vapore, scintille, farina nell'aria) sono livelli non statici
e seguono il tempo di animazione `tau` (così il time ramping li rallenta).
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.camera import Camera
from engine.px import BAYER4, Shape
from engine.scene import Layer, LayeredScene
from scenes import kitchen as K

PIZZA = (128.0, 316.0, 70.0, 30.0)       # cx, cy, rx, ry
BOARD = (132.0, 320.0, 86.0, 37.0)


def draw_counter_back(c: px.Canvas, oven: str = "closed") -> None:
    """Piano, forno e oggetti dietro la pizza."""
    K.draw_counter(c, oven)
    K.oil_bottle(c, 34, 300)
    K.mozzarella_bowl(c, 76, 274)
    K.tomato(c, 176, 288, 9, 0.3)
    K.tomato(c, 192, 294, 8, 1.1)
    K.tomato(c, 184, 279, 7, 2.0)
    K.basil_vase(c, 232, 300)
    K.flour_dust(c, 60, 352, 40, 10, 70, 4)


def draw_counter_front(c: px.Canvas) -> None:
    """Oggetti davanti alla pizza."""
    K.towel(c, 4, 50, 342)
    K.tomato(c, 236, 358, 10, 0.7)


def _wedge(cx, cy, rx, ry, a0=0.35, a1=1.25):
    def inside(U, V):
        ang = np.arctan2((V - cy) / ry, (U - cx) / rx)
        return (ang >= a0) & (ang <= a1)
    return inside


def draw_board_pizza(c: px.Canvas, lift: float = 0.0) -> None:
    """Tagliere e pizza. lift 0..1 solleva una fetta con la mozzarella filante."""
    K.board(c, *BOARD)
    cx, cy, rx, ry = PIZZA
    if lift <= 0.001:
        K.pizza(c, cx, cy, rx, ry, seed=2)
        return
    wedge = _wedge(cx, cy, rx, ry)
    c.clip = lambda U, V: ~wedge(U, V)
    K.pizza(c, cx, cy, rx, ry, seed=2)
    c.clip = None
    dy = 26.0 * lift
    # ombra della fetta sul tagliere
    sh = px.ellipse(c, cx, cy, rx, ry)
    px.paint(c, sh.where(wedge(sh.reg.U, sh.reg.V)), "legno", 0.12, outline=False)
    # fili di mozzarella tra la pizza e la fetta sollevata
    for k, a in enumerate((0.5, 0.72, 0.95, 1.12)):
        u = cx + math.cos(a) * rx * 0.45
        v = cy + math.sin(a) * ry * 0.45
        sag = 2.5 * math.sin(k * 1.7)
        ln = px.line(c, u, v, u + sag, v - dy + 2, 2.0)
        px.paint(c, ln, "mozzarella", 0.7 + 0.25 * (k % 2), outline="sel")
    # spessore della fetta (bordo di crosta sotto) e fetta
    c.clip = lambda U, V: wedge(U, V + dy - 3) & ~wedge(U, V + dy)
    under = px.ellipse(c, cx, cy - dy + 3, rx, ry)
    px.paint(c, under, "crosta", 0.3, outline=True)
    c.clip = lambda U, V: wedge(U, V + dy)
    K.pizza(c, cx, cy - dy, rx, ry, seed=2)
    c.clip = None


def draw_steam(c: px.Canvas) -> None:
    """Vapore: nastri sinuosi che salgono dalla pizza. Trasparenza resa con dithering
    ordinato (mai sfumature lisce): nucleo quasi pieno, bordi a scacchi."""
    cx, cy, rx, _ = PIZZA
    t = c.t
    for k in range(4):
        x0 = cx - rx * 0.45 + k * rx * 0.3
        period = 3.2 + 0.4 * k
        for j in range(3):
            ph0 = ((t / period) + j / 3 + k * 0.21) % 1.0
            # un nastro = una catena di piccoli cerchi lungo una curva che sale
            for q in range(8):
                ph = ph0 - q * 0.03
                if ph <= 0:
                    continue
                y = cy - 4 - ph * 130
                x = x0 + 12 * math.sin(ph * 5.0 + k * 1.9 + t * 0.6) * (0.25 + ph)
                rr = 3.0 + ph * 8.0
                fade = math.sin(math.pi * min(1.0, ph * 1.1)) ** 0.8
                reg = c.region(x - rr, y - rr, x + rr, y + rr)
                if reg.empty or fade <= 0.02:
                    continue
                d = ((reg.U - x) ** 2 + (reg.V - y) ** 2) / (rr * rr)
                a = fade * (0.75 - 0.65 * d)
                h, w = reg.U.shape
                yy = np.arange(reg.ys.start, reg.ys.start + h) % 4
                xx = np.arange(reg.xs.start, reg.xs.start + w) % 4
                m = (d < 1) & (a > BAYER4[yy[:, None], xx[None, :]])
                px.paint(c, Shape(reg, m), "farina", 0.75 + 0.25 * (reg.U < x), outline=False)


def draw_sparkles(c: px.Canvas) -> None:
    t = c.t
    spots = [(96, 300, 0.0), (150, 306, 0.35), (170, 322, 0.7), (118, 330, 0.5), (60, 250, 0.2), (34, 232, 0.85)]
    for (u, v, ph) in spots:
        p = (t * 0.9 + ph) % 1.0
        if p < 0.5:
            px.sparkle(c, u, v, 3, "oro", p)


def draw_front(c: px.Canvas) -> None:
    K.draw_front_basil(c)


def draw_flour_air(c: px.Canvas) -> None:
    """Farina sospesa: particelle che salgono lente e brillano."""
    t = c.t
    rng = np.random.default_rng(11)
    n = 34
    bx = rng.uniform(-20, 290, n)
    by = rng.uniform(90, 470, n)
    sp = rng.uniform(3, 9, n)
    ph = rng.uniform(0, 6.28, n)
    x = bx + 6 * np.sin(t * 0.7 + ph)
    y = (by - t * sp - 80) % 400 + 80
    val = 0.55 + 0.45 * np.sin(t * 2.5 + ph * 3) ** 2
    px.dots(c, np.stack([x, y], 1), "farina", val, size=1.0)
    big = rng.choice(n, 6, replace=False)
    px.dots(c, np.stack([x[big] + 1, y[big]], 1), "farina", val[big], size=1.0)


DEFAULT_CAMERA = {
    "focus": [128, 300], "subject_z": 10,
    "moves": [
        {"type": "dolly", "start": 0.0, "dur": 2.6, "to": 0.9, "ease": "inOutSine"},
        {"type": "orbit", "start": 0.0, "dur": 2.6, "from": -5, "to": 5, "ease": "inOutSine"},
        {"type": "whip", "start": 2.6, "dur": 0.4, "to": 320, "ease": "inCubic"},
    ],
}


def layers(loop: bool = False, oven: str = "closed", lift_fn=None) -> list[Layer]:
    if lift_fn is None:
        pizza_layer = Layer("pizza", 10.0, draw_board_pizza)
    else:
        pizza_layer = Layer("pizza", 10.0, lambda c: draw_board_pizza(c, lift_fn()), static=False)
    return [
        Layer("far", 60.0, K.draw_far),
        Layer("wall", 14.0, K.draw_wall),
        Layer("counter", 10.0, lambda c: draw_counter_back(c, oven)),
        pizza_layer,
        Layer("counter_front", 10.0, draw_counter_front),
        Layer("steam", 9.9, draw_steam, static=False),
        Layer("sparkles", 9.8, draw_sparkles, static=False),
        Layer("front", 5.0, draw_front),
        Layer("flour", 6.0, draw_flour_air, static=False),
    ]


LOOP_CAMERA = {
    "focus": [128, 300], "subject_z": 10,
    "moves": [
        {"type": "whip", "start": 0.0, "dur": 0.35, "from": -320, "to": 0, "ease": "outCubic"},
        {"type": "dolly", "start": 0.35, "dur": 3.45, "from": 0.7, "to": 0.0, "ease": "inOutSine"},
        {"type": "orbit", "start": 0.35, "dur": 3.45, "from": 6, "to": -5, "ease": "inOutSine"},
    ],
}


def build(params: dict, camera_spec: dict | None = None, fps: int = 30):
    """params.loop = true: scena 7 (ritorno identico alla scena 1, fetta sollevata a metà).
    params.tau_end = 0 fa coincidere l'ultimo fotogramma col primo della scena 1."""
    from scenes.common import build_scene
    loop = bool(params.get("loop"))
    holder = {}
    lift_fn = None
    if loop:
        dur = float(params.get("duration", 4.0))

        def lift_fn():
            t = holder["scene"]._t_now
            x = (t - 0.6) / max(dur - 1.4, 0.1)            # sale e riscende prima della fine
            return math.sin(math.pi * min(max(x, 0.0), 1.0)) ** 2
    if loop:
        params = dict(params)
        params.setdefault("tau_end", 0.0)
    scene = build_scene(layers(loop, "closed", lift_fn), params, camera_spec,
                        LOOP_CAMERA if loop else DEFAULT_CAMERA, fps)
    holder["scene"] = scene
    return scene
