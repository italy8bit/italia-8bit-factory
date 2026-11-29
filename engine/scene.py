"""Scena a livelli: compone i piani dal più lontano al più vicino.

Ogni livello è una funzione draw(canvas) ridisegnata alla scala esatta di ogni
fotogramma (niente ricampionamento = niente pixel che fremono). I livelli
statici vengono messi in cache finché la loro trasformazione non cambia.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np

from .camera import Camera
from .px import Canvas
from .video import NATIVE_H, NATIVE_W


@dataclass
class Layer:
    name: str
    z: float                                  # profondità: 10 = piano medio, più piccolo = più vicino
    draw: Callable[[Canvas], None]
    static: bool = True                       # False se dipende dal tempo (vapore, scintille...)


class LayeredScene:
    def __init__(self, layers: list[Layer], camera: Camera, blur: bool = True,
                 duration: float | None = None, tau_end: float | None = None):
        self.layers = sorted(layers, key=lambda l: -l.z)   # dal più lontano
        self.camera = camera
        self.blur = blur
        # tau_end: tempo di animazione voluto all'ULTIMO fotogramma (per i loop perfetti)
        self.tau_shift = 0.0
        if duration is not None and tau_end is not None:
            last = duration - 1.0 / camera.fps
            self.tau_shift = tau_end - camera.tau(last)
        self._cache: dict[str, tuple[tuple, np.ndarray, np.ndarray]] = {}
        self._alpha: dict[str, np.ndarray] = {}         # copertura dei livelli nell'ultimo fotogramma

    def render_layer(self, layer: Layer, t: float, tau: float) -> Canvas:
        v = self.camera.view(t, layer.z)
        key = (round(v.s, 6), round(v.ox, 4), round(v.oy, 4), v.fx, v.fy, v.snapped)
        if layer.static and layer.name in self._cache and self._cache[layer.name][0] == key:
            _, rgb, a = self._cache[layer.name]
            c = Canvas(NATIVE_W, NATIVE_H, v.s, (v.ox, v.oy), (v.fx, v.fy), tau, v.snapped)
            c.rgb, c.alpha = rgb, a
            return c
        c = Canvas(NATIVE_W, NATIVE_H, v.s, (v.ox, v.oy), (v.fx, v.fy), tau, v.snapped)
        layer.draw(c)
        if layer.static:
            self._cache[layer.name] = (key, c.rgb, c.alpha)
        return c

    def stable(self, t: float):
        """Maschera (H, W) dei pixel dove lo stabilizzatore anti-fremito può intervenire.

        Solo pixel di livelli in zoom (dolly) che si muovono a meno di 1 pixel per
        fotogramma: lì un A->B->A non può essere movimento vero, è campionamento.
        Nelle panoramiche i livelli scorrono rigidi a pixel interi e sono già esatti
        (e un motivo a scacchi che scorre farebbe A->B->A legittimamente)."""
        allow = np.zeros((NATIVE_H, NATIVE_W), bool)
        if self.camera.is_fast(t):
            return allow
        dt = 1.0 / self.camera.fps
        xs = np.arange(NATIVE_W, dtype=np.float32)[None, :] + 0.5
        ys = np.arange(NATIVE_H, dtype=np.float32)[:, None] + 0.5
        for layer in self.layers:                       # dal più lontano al più vicino
            a, b = self.camera.view(t, layer.z), self.camera.view(t - dt, layer.z)
            alpha = self._alpha.get(layer.name)
            if alpha is None:
                continue
            if a.snapped and b.snapped:
                allow[alpha] = False
                continue
            k = a.s / b.s - 1.0
            vx = k * (xs - a.fx) + a.s * (b.ox - a.ox)
            vy = k * (ys - a.fy) + a.s * (b.oy - a.oy)
            slow = (vx * vx + vy * vy) < 0.95 ** 2
            allow[alpha] = np.broadcast_to(slow, allow.shape)[alpha]
        return allow

    def frame(self, t: float, tau: float | None = None) -> np.ndarray:
        self._t_now = t                       # i builder possono leggerlo (stati legati al tempo di scena)
        tau = self.camera.tau(t) + self.tau_shift if tau is None else tau
        out = np.zeros((NATIVE_H, NATIVE_W, 3), np.uint8)
        for layer in self.layers:
            c = self.render_layer(layer, t, tau)
            out[c.alpha] = c.rgb[c.alpha]
            self._alpha[layer.name] = c.alpha
        if getattr(self, "grade", None) is not None:
            # "luce" della scena: moltiplica e solleva i canali (colori pieni, nessuna sfumatura)
            mul, add = self.grade
            out = np.clip(out.astype(np.float32) * np.array(mul) + np.array(add), 0, 255).astype(np.uint8)
        if self.blur:
            vx = abs(self.camera.screen_velocity_x(t))
            if vx > 2.0:
                out = hblur(out, int(min(vx, 120)))
        return out


def hblur(img: np.ndarray, length: int) -> np.ndarray:
    """Sfocatura di movimento solo orizzontale (media su `length` pixel), poi
    riquantizzata a gradini per mantenere il look pixel."""
    if length < 2:
        return img
    f = img.astype(np.float32)
    pad = np.pad(f, ((0, 0), (length, length), (0, 0)), mode="edge")
    cs = np.cumsum(pad, axis=1)
    half = length // 2
    idx = np.arange(img.shape[1]) + length
    out = (cs[:, idx + half] - cs[:, idx - half - 1]) / (2 * half + 1)
    out = np.floor(out / 8.0) * 8.0 + 4.0                    # posterizzazione leggera
    return np.clip(out, 0, 255).astype(np.uint8)
