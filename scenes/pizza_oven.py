"""Scena 5, capitolo 3: il forno di casa a raggi X.

Il guscio del forno è trasparente: dentro si vedono le resistenze incandescenti,
la teglia rovesciata e rovente sulla griglia e la pizza che scivola dentro sulla pala.
L'interno è un livello più profondo del guscio (z 10.8): con l'orbita si vede la profondità.
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.px import Shape
from engine.scene import Layer
from scenes import kitchen as K
from scenes.common import build_scene, capsule, smoothstep

WX0, WY0, WX1, WY1 = K.OVEN_WIN
RACK_Y = (WY0 + WY1) / 2 + 16          # bordo anteriore della griglia (circa 512)


def draw_counter_oven(c: px.Canvas) -> None:
    K.draw_counter(c, "xray")
    K.oil_bottle(c, 26, 300)
    K.mozzarella_bowl(c, 240, 284)
    K.tomato(c, 190, 290, 8, 0.5)
    K.tomato(c, 204, 296, 7, 1.7)


def draw_interior(c: px.Canvas) -> None:
    t = c.t
    op = px.rect(c, WX0 - 6, WY0 - 6, WX1 + 6, WY1 + 8)
    K.oven_cavity(c, op, glow=1.0, t=t)
    # teglia rovesciata e rovente sulla griglia
    tray = px.polygon(c, [(WX0 + 12, RACK_Y - 2), (WX1 - 12, RACK_Y - 2), (WX1 - 30, RACK_Y - 14), (WX0 + 30, RACK_Y - 14)])
    r = tray.reg
    pulse = 0.5 + 0.5 * math.sin(t * 5 + 1)
    val = 0.35 + 0.3 * pulse * np.clip(1 - np.abs(r.U - 150) / 70, 0, 1) + 0.15 * (px.block_noise(r.U, r.V, 2, 3) > 0.8)
    px.paint(c, tray, "brace", val, outline=False)
    lip = px.rect(c, WX0 + 10, RACK_Y - 2, WX1 - 10, RACK_Y + 2)
    px.paint(c, lip, "brace", 0.75 + 0.2 * pulse, outline=True)
    # pizza che scivola dentro sulla pala (da davanti verso la teglia)
    k = smoothstep((t - 0.8) / 2.2)
    pcx = 150.0
    pcy = RACK_Y + 24 - k * 31
    rx = 46 - 4 * k
    pal = px.ellipse(c, pcx, pcy + 2, rx + 8, 8)
    if k < 0.98:
        px.paint(c, pal, "legno", 0.55, outline=True)
    K.pizza(c, pcx, pcy - 2, rx, 8.5, seed=5)


def draw_peel_handle(c: px.Canvas) -> None:
    """Il manico della pala esce dal forno (davanti al guscio) finché la pizza non è dentro."""
    t = c.t
    k = smoothstep((t - 0.8) / 2.2)
    if k >= 0.98:
        return
    pcy = RACK_Y + 24 - k * 31
    out = 1 - k
    hnd = capsule(c, 150 + 40, pcy + 6, 150 + 60 + 80 * out, pcy + 30 + 60 * out, 9)
    px.paint(c, hnd, "legno", 0.45 + 0.35 * np.clip(-hnd.ny, 0, 1), outline=True)


DEFAULT_CAMERA = {
    "focus": [150, 340], "subject_z": 10.4,
    "moves": [
        {"type": "tilt", "start": 0.0, "dur": 0.0, "from": 170, "to": 170},
        {"type": "whip", "start": 0.0, "dur": 0.35, "from": -320, "to": 0, "ease": "outCubic"},
        {"type": "orbit", "start": 0.0, "dur": 4.5, "from": -14, "to": 14},
        {"type": "dolly", "start": 4.5, "dur": 3.5, "to": 1.4, "ease": "inOutSine"},
        {"type": "orbit", "start": 4.5, "dur": 3.5, "from": 0, "to": -10},
    ],
}


def build(params: dict, camera_spec: dict | None = None, fps: int = 30):
    layers = [
        Layer("far", 60.0, K.draw_far),
        Layer("wall", 14.0, K.draw_wall),
        Layer("interior", 10.8, draw_interior, static=False),
        Layer("counter", 10.0, draw_counter_oven),
        Layer("handle", 9.8, draw_peel_handle, static=False),
        Layer("front", 5.0, K.draw_front_basil),
    ]
    return build_scene(layers, params, camera_spec, DEFAULT_CAMERA, fps)
