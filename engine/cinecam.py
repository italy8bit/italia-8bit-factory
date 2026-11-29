"""Camera cinematografica per le scene 3D: percorsi fluidi a chiavi.

Ogni chiave: tempo, posizione dell'occhio, punto guardato, focale in mm, rollio.
Posizioni e mire passano per curve Catmull-Rom (niente spigoli nel movimento),
il tempo è "ammorbidito" all'inizio e alla fine (ease in/out), la focale cambia
in modo logaritmico (come uno zoom vero). Le chiavi possono essere relative a un
soggetto che si muove (camera che lo accompagna).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from engine.r3d import Camera3D


def _catmull(p0, p1, p2, p3, u):
    u2, u3 = u * u, u * u * u
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)


def ease(x, kind="inOut"):
    x = min(max(x, 0.0), 1.0)
    if kind == "inOut":
        return x * x * (3 - 2 * x)
    if kind == "out":
        return 1 - (1 - x) ** 2
    if kind == "in":
        return x * x
    return x


@dataclass
class Key:
    t: float
    eye: tuple
    target: tuple
    mm: float = 35.0
    roll: float = 0.0


class Shot:
    def __init__(self, keys: list[Key], easing: str = "inOut"):
        self.keys = sorted(keys, key=lambda k: k.t)
        self.easing = easing

    def at(self, t: float, offset=(0.0, 0.0, 0.0)) -> Camera3D:
        ks = self.keys
        if len(ks) == 1:
            k = ks[0]
            return Camera3D.lens(np.add(k.eye, offset), np.add(k.target, offset), k.mm, k.roll)
        t0, t1 = ks[0].t, ks[-1].t
        # tempo globale ammorbidito, poi ricerca del segmento
        g = t0 + (t1 - t0) * ease((t - t0) / max(t1 - t0, 1e-6), self.easing)
        i = max(0, min(len(ks) - 2, int(np.searchsorted([k.t for k in ks], g, "right") - 1)))
        a, b = ks[i], ks[i + 1]
        u = (g - a.t) / max(b.t - a.t, 1e-6)
        P = lambda j, attr: np.asarray(getattr(ks[max(0, min(len(ks) - 1, j))], attr), float)
        eye = _catmull(P(i - 1, "eye"), P(i, "eye"), P(i + 1, "eye"), P(i + 2, "eye"), u)
        tgt = _catmull(P(i - 1, "target"), P(i, "target"), P(i + 1, "target"), P(i + 2, "target"), u)
        mm = math.exp(math.log(a.mm) + (math.log(b.mm) - math.log(a.mm)) * u)
        roll = a.roll + (b.roll - a.roll) * u
        off = np.asarray(offset, float)
        return Camera3D.lens(eye + off, tgt + off, mm, roll)
