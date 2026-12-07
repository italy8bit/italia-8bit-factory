"""Test delle gambe e dei piedi del Lupo V2 (characters/lupo_gambe.py), nelle tre viste.
Uso: python3 -m tests.test_gambe   (deve dire TUTTO OK)"""
from __future__ import annotations

import subprocess
import sys

import numpy as np

from characters import lupo_gambe as G
from characters import lupo_mani as M
from characters import lupo_walk as Lw
from characters.base import lupo_base_v2 as B

P = B.palette("notte", eyes="verde")
ok_all = True


def check(name, cond, info=""):
    global ok_all
    ok_all &= bool(cond)
    print(("OK   " if cond else "NO   ") + name + (f"  ({info})" if info else ""))


def diff(a, b):
    return int((a.rgb != b.rgb).any(axis=2).sum())


# 1) il disegno base non è cambiato
d = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "characters/base/lupo_base_v2.py"]).returncode
check("disegno base non modificato", d == 0)

# 2) in piedi = disegni approvati, al pixel, in tutte e tre le viste
for name in M.POSES:
    F1, F2 = B.Fig(200, 250, P), B.Fig(200, 250, P)
    M.draw_front(F1, 100, 240, 0.95, M.POSES[name])
    G.body_front(F2, 100, 240, 0.95, M.POSES[name])
    check(f"davanti in piedi identico ({name})", diff(F1, F2) == 0, f"{diff(F1, F2)} pixel diversi")
for name in M.POSES_34:
    F1, F2 = B.Fig(200, 250, P), B.Fig(200, 250, P)
    M.draw_34(F1, 100, 240, 0.95, M.POSES_34[name])
    G.body_34(F2, 100, 240, 0.95, M.POSES_34[name])
    check(f"3/4 in piedi identico ({name})", diff(F1, F2) == 0, f"{diff(F1, F2)} pixel diversi")
F1, F2 = B.Fig(200, 250, P), B.Fig(200, 250, P)
M.draw_side(F1, 100, 240, 0.95, M.POSES_SIDE["riposo"])
G.body_side(F2, 100, 240, 0.95, M.POSES_SIDE["riposo"])
check("profilo in piedi identico", diff(F1, F2) == 0, f"{diff(F1, F2)} pixel diversi")

# 3) dopo ogni disegno tutto torna a posto (lupo_walk, coda, braccia)
keep = (Lw.X, Lw.G, Lw.K, Lw.leg, Lw.arm, B.tail, B.draw_arm)
for v in range(3):
    G.draw_pose(B.Fig(200, 250, P), 100, 240, 0.95, "seduto", v)
check("lupo_walk, coda e braccia rimessi a posto", (Lw.X, Lw.G, Lw.K, Lw.leg, Lw.arm, B.tail, B.draw_arm) == keep)

# 4) ogni posa in ogni vista: dentro il foglio, niente sotto il suolo, piedi a terra (in aria solo nel salto)
g = 240
for name in G.LEG_POSES:
    for v, lab in enumerate(("davanti", "3/4", "profilo")):
        F = B.Fig(220, 260, P)
        G.draw_pose(F, 110, g, 0.95, name, v)
        ys, xs = np.nonzero(F.alpha)
        inside = xs.min() > 0 and xs.max() < 219 and ys.min() > 0
        below = int(F.alpha[g + 1:].sum())
        touch = bool(F.alpha[g - 2:g].any())
        want_touch = name != "salto"
        check(f"{name} ({lab})", inside and below == 0 and touch == want_touch,
              f"sotto il suolo {below} px, a terra {'sì' if touch else 'no'}")

# 5) i cuscinetti si vedono solo con la pianta del piede (seduto)
for name in G.LEG_POSES:
    for v in range(2):
        legs = G.LEG_POSES[name][v][0]
        has = any(l is not None and l.foot == "pianta" for l in legs)
        F = B.Fig(60, 60, P)
        m, pads, _ = G.foot_shape(F, (30, 25), 1.0, 1, "pianta" if has else "piatto", ("front", "34")[v])
        check(f"cuscinetti solo con la pianta ({name}, {('davanti', '3/4')[v]})", pads.any() == has)

print()
print("TUTTO OK" if ok_all else "CI SONO ERRORI")
sys.exit(0 if ok_all else 1)
