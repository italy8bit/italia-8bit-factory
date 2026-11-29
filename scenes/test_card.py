"""Cartella di prova (Fase 1): barre di palette e un quadrato che si muove a scatti di 1 pixel."""
from __future__ import annotations

import numpy as np

from engine.video import NATIVE_H, NATIVE_W

BARS = ["#c8553d", "#e0a040", "#f2c14e", "#f08070", "#2a6f97", "#f6ecd2", "#1d5c63", "#5c1f2e"]


def _hex(c: str) -> tuple[int, int, int]:
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


class TestCard:
    def __init__(self, params: dict, camera=None):
        self.bg = np.zeros((NATIVE_H, NATIVE_W, 3), np.uint8)
        bw = NATIVE_W / len(BARS)
        for i, c in enumerate(BARS):
            self.bg[72:384, int(i * bw):int((i + 1) * bw)] = _hex(c)
        self.bg[:72] = (40, 24, 36)
        self.bg[384:] = (40, 24, 36)

    def frame(self, t: float, tau: float | None = None) -> np.ndarray:
        f = self.bg.copy()
        x = int(round(20 + t * 60)) % (NATIVE_W - 32)  # posizione intera: niente sub-pixel
        f[220:252, x:x + 32] = (246, 236, 210)
        f[220:252, x] = f[220:252, x + 31] = (40, 24, 36)
        f[220, x:x + 32] = f[251, x:x + 32] = (40, 24, 36)
        return f


def build(params: dict, camera=None, fps: int = 30):
    return TestCard(params, camera)
