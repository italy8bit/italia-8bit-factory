"""FASE 2: il Lupo base v2 disegnato con la posa dello scheletro (characters/rig.py), vista davanti.
Posa = {osso: gradi} con i nomi e i versi di rig.py (lati anatomici: _l = sinistra del lupo = destra dello schermo).
Braccia: angoli di arm_l/forearm_l -> arm_chain del disegno. Testa: neck+head ruotano le COORDINATE della griglia
attorno al collo, quindi le forme vengono ridisegnate ruotate (niente bitmap ruotate, regola dei pixel stabili).
Posa vuota = lupo base identico (test: python3 -m tests.test_rig)."""
from __future__ import annotations

import math
from contextlib import contextmanager

from characters import rig
from characters.base import lupo_base_v2 as B


@contextmanager
def rotated(F, cx, cy, deg):
    """Dentro il blocco tutto ciò che si disegna appare ruotato di deg (orario) attorno a (cx, cy)."""
    if not deg:
        yield
        return
    X, Y = F.X, F.Y
    a = math.radians(-deg)
    c, s = math.cos(a), math.sin(a)
    F.X = cx + (X - cx) * c - (Y - cy) * s
    F.Y = cy + (X - cx) * s + (Y - cy) * c
    try:
        yield
    finally:
        F.X, F.Y = X, Y


def arms_from(pose, kinds=("mitt", "mitt")):
    """(a1, a2) del disegno per (destra schermo = _l, sinistra schermo = _r); s = -1 è la sinistra dello schermo."""
    p = rig.clamp("front", pose)
    r = (-p.get("arm_r", 0), -p.get("forearm_r", 0), kinds[1])
    l = (p.get("arm_l", 0), p.get("forearm_l", 0), kinds[0])
    return (r, l)          # ordine di body_front: s = -1 poi s = +1


def draw_front(F, x, g, k, pose=None, expr="sicuro"):
    pose = pose or {}
    p = rig.clamp("front", pose)
    arms = arms_from(pose)
    # un braccio con la zampa sopra la spalla va disegnato davanti alla testa (saluto, mano alzata)
    front = tuple(s for s, a in zip((-1, 1), arms) if B.arm_chain(x, g, k, s, a[0], a[1])[2][1] < g + (B.SH[1] - 6) * k)
    bp = dict(B.TPOSE, arms=arms, expr=expr, arms_front=front)
    tilt = p.get("neck", 0) + p.get("head", 0)
    if not tilt and not front:
        B.body_front(F, x, g, k, bp)
        return
    B.body_front(F, x, g, k, bp, skip_head=True)
    with rotated(F, x, g + (B.NECK_Y + 2) * k, tilt):
        B.head(F, x, g + B.HEAD_Y * k, k * B.HS, B.EXPR[expr] if isinstance(expr, str) else expr)
    B.bandana_front(F, x, g + (B.NECK_Y + 2) * k, k)
    for s, a in zip((-1, 1), arms):
        if s in front:
            B.draw_arm(F, x, g, k, s, a)


POSES = {
    "riposo (T)": {},
    "braccia giu": {"arm_l": 75, "forearm_l": -10, "arm_r": -75, "forearm_r": 10},
    "saluto": {"arm_l": 75, "forearm_l": -10, "arm_r": -25, "forearm_r": 118, "head": -8},
    "testa inclinata": {"arm_l": 70, "forearm_l": -95, "arm_r": -70, "forearm_r": 95, "neck": 8, "head": 6},
}


def sheet():
    import numpy as np
    from PIL import Image
    from engine.gfx import draw as D
    F = B.Fig(480, 250, B.palette("notte", eyes="verde"))
    for i, (name, pose) in enumerate(POSES.items()):
        x = 60 + i * 120
        draw_front(F, x, 238, 0.95, pose)
        D.text(F.rgb, x, 6, name.upper(), (60, 50, 44), outline=None, shadow=False, align="center")
    path = "output/lupo_base/02_pose.png"
    Image.fromarray(F.rgb).resize((1920, 1000), Image.NEAREST).save(path)
    print(" ", path)


if __name__ == "__main__":
    sheet()
