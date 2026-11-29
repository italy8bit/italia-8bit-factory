"""Fase 2: tre livelli con un quadrato ciascuno, per provare camera e parallasse."""
from __future__ import annotations

from engine import px
from engine.camera import Camera
from engine.scene import Layer, LayeredScene


def draw_bg(c: px.Canvas) -> None:
    r = c.full()
    # cielo al tramonto: gradiente verticale con dithering
    sky = px.Shape(r, r.U == r.U)
    px.paint(c, sky, "cielo", 1.0 - (r.V + 40) / 520, outline=False)
    for i in range(-3, 6):                       # file di quadrati lontani
        sq = px.rect(c, 20 + i * 60, 120, 52 + i * 60, 152)
        px.paint(c, sq, "maiolica", px.edge_light(sq, 0.55), outline=True)


def draw_mid(c: px.Canvas) -> None:
    floor = px.rect(c, -200, 300, 470, 700)
    px.paint(c, floor, "muro", 0.35 + 0.25 * px.block_noise(floor.reg.U, floor.reg.V, 3, 1), outline=False)
    sq = px.rect(c, 95, 200, 175, 280)
    px.paint(c, sq, "crosta", px.edge_light(sq, 0.55, 0.5))
    ball = px.ellipse(c, 135, 240, 26, 26)
    px.paint(c, ball, "salsa", px.dome_light(ball))


def draw_fg(c: px.Canvas) -> None:
    for i, x in enumerate((10, 230)):
        sq = px.rect(c, x, 330 + i * 20, x + 40, 370 + i * 20)
        px.paint(c, sq, "basilico", px.edge_light(sq, 0.6, 0.5))


def build(params: dict, camera_spec: dict | None = None, fps: int = 30):
    cam = Camera.from_spec(camera_spec, fps)
    return LayeredScene([
        Layer("bg", 30.0, draw_bg),
        Layer("mid", 10.0, draw_mid),
        Layer("fg", 5.0, draw_fg),
    ], cam)
