"""Aiuti condivisi dai builder di scena."""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.camera import Camera
from engine.scene import Layer, LayeredScene


def build_scene(layers: list[Layer], params: dict, camera_spec: dict | None, default_camera: dict,
                fps: int = 30) -> LayeredScene:
    cam = Camera.from_spec(camera_spec or default_camera, fps)
    if params.get("static"):                       # per i test: solo i livelli fissi
        layers = [l for l in layers if l.static]
    return LayeredScene(layers, cam, duration=params.get("duration"), tau_end=params.get("tau_end"))


def flour_air(c: px.Canvas, n: int = 34, seed: int = 11, y0: float = 90, y1: float = 470) -> None:
    """Farina sospesa: particelle che salgono lente e brillano (usa canvas.t)."""
    t = c.t
    rng = np.random.default_rng(seed)
    bx = rng.uniform(-20, 290, n)
    by = rng.uniform(y0, y1, n)
    sp = rng.uniform(3, 9, n)
    ph = rng.uniform(0, 6.28, n)
    h = y1 - y0
    x = bx + 6 * np.sin(t * 0.7 + ph)
    y = (by - t * sp - y0) % h + y0
    val = 0.55 + 0.45 * np.sin(t * 2.5 + ph * 3) ** 2
    px.dots(c, np.stack([x, y], 1), "farina", val)


def sparkles(c: px.Canvas, spots, speed: float = 0.9, size: int = 3, rmp: str = "oro") -> None:
    for (u, v, ph) in spots:
        p = (c.t * speed + ph) % 1.0
        if p < 0.5:
            px.sparkle(c, u, v, size, rmp, p)


def smoothstep(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def capsule(c: px.Canvas, x0, y0, x1, y1, w) -> px.Shape:
    """Capsula (linea spessa) con normali per la luce: nx lungo la sezione."""
    sh = px.line(c, x0, y0, x1, y1, w)
    r = sh.reg
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    side = ((r.U - x0) * (-dy) + (r.V - y0) * dx) / L / (w / 2)
    nx = np.clip(side * (-dy / L), -1, 1)
    ny = np.clip(side * (dx / L), -1, 1)
    return px.Shape(r, sh.mask, nx, ny)
