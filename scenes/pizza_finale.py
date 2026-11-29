"""Scena 6: tutto insieme. Pull-back sull'intera cucina: la pizza è uscita dal forno
(porta aperta e ancora incandescente), il basilico cade a crudo sulla pizza,
scintille nell'aria. La composizione è quella della scena 1.
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.scene import Layer
from scenes import kitchen as K
from scenes import pizza_hook as H
from scenes.common import build_scene, flour_air, smoothstep, sparkles

LEAVES = [  # atterraggio sulla pizza (u, v), angolo finale, ritardo
    (104, 304, -0.5, 0.6), (146, 300, 2.6, 1.0), (126, 322, 0.3, 1.4), (160, 318, -2.4, 1.8),
    (94, 322, 2.1, 2.2), (138, 310, -1.2, 2.6),
]


def draw_counter_open(c: px.Canvas) -> None:
    H.draw_counter_back(c, "open")


def draw_falling_basil(c: px.Canvas) -> None:
    t = c.t
    for i, (u, v, a_end, delay) in enumerate(LEAVES):
        k = smoothstep((t - delay) / 1.1)
        if t < delay - 0.05:
            continue
        y = v - (1 - k) * 210
        x = u + (1 - k) * 22 * math.sin(t * 3 + i)
        a = a_end + (1 - k) * 4 * math.sin(t * 2.2 + i)
        lf = px.leaf(c, x, y, 13, 8, a, 0.05)
        vein = np.abs(lf.ny) < 0.14
        val = 0.4 + 0.35 * np.clip(-lf.ny * math.copysign(1, math.cos(a)), 0, 1) + 0.15 * (lf.nx < 0.4)
        px.paint(c, lf, "basilico", np.where(vein, 0.2, val), outline=True)


def draw_finale_fx(c: px.Canvas) -> None:
    rng = np.random.default_rng(4)
    spots = [(float(rng.uniform(10, 260)), float(rng.uniform(90, 380)), float(rng.uniform(0, 1))) for _ in range(16)]
    sparkles(c, spots, 1.3, 3)
    # bagliore che esce dal forno aperto
    x0, y0, x1, y1 = K.OVEN
    pulse = 0.5 + 0.5 * math.sin(c.t * 6)
    for k in range(5):
        u = x0 + 20 + k * 36 + 6 * math.sin(c.t * 2 + k)
        v = y1 + 30 + ((c.t * 40 + k * 23) % 60)
        px.dots(c, [(u, v)], "brace", 0.6 + 0.4 * pulse)


DEFAULT_CAMERA = {
    "focus": [128, 310], "subject_z": 10,
    "moves": [
        {"type": "whip", "start": 0.0, "dur": 0.35, "from": -320, "to": 0, "ease": "outCubic"},
        {"type": "pullback", "start": 0.0, "dur": 5.8, "from": 1.6, "to": -1.3, "ease": "inOutSine"},
        {"type": "orbit", "start": 0.0, "dur": 6.5, "from": -8, "to": 8},
        {"type": "whip", "start": 6.6, "dur": 0.4, "from": 0, "to": 320, "ease": "inCubic"},
    ],
    "speed": [{"t": 0, "speed": 1}, {"t": 3.0, "speed": 2}, {"t": 4.5, "speed": 4}],
}


def build(params: dict, camera_spec: dict | None = None, fps: int = 30):
    layers = [
        Layer("far", 60.0, K.draw_far),
        Layer("wall", 14.0, K.draw_wall),
        Layer("counter", 10.0, draw_counter_open),
        Layer("pizza", 10.0, H.draw_board_pizza),
        Layer("counter_front", 10.0, H.draw_counter_front),
        Layer("basil", 9.95, draw_falling_basil, static=False),
        Layer("steam", 9.9, H.draw_steam, static=False),
        Layer("fx", 9.7, draw_finale_fx, static=False),
        Layer("front", 5.0, K.draw_front_basil),
        Layer("flour", 6.0, lambda c: flour_air(c, 40, 31), static=False),
    ]
    return build_scene(layers, params, camera_spec, DEFAULT_CAMERA, fps)
