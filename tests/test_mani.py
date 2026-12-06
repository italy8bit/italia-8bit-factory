"""Test delle zampe nuove del Lupo V2 (characters/lupo_mani.py), vista davanti e di 3/4.
Uso: python3 -m tests.test_mani   (deve dire TUTTO OK)"""
from __future__ import annotations

import hashlib
import math
import subprocess
import sys

import numpy as np

from characters import lupo_mani as M
from characters import lupo_pose as LP
from characters.base import lupo_base_v2 as B

P = B.palette("notte", eyes="verde")
ok_all = True


def check(name, cond, info=""):
    global ok_all
    ok_all &= bool(cond)
    print(("OK   " if cond else "NO   ") + name + (f"  ({info})" if info else ""))


# 1) il file base non è cambiato rispetto all'ultimo commit
diff = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "characters/base/lupo_base_v2.py"]).returncode
check("disegno base non modificato", diff == 0)

# 2) le pose vecchie passano identiche (anche dentro new_arms)
for pose_name, pose in LP.POSES.items():
    F1 = B.Fig(160, 250, P)
    LP.draw_front(F1, 80, 240, 0.95, pose)
    F2 = B.Fig(160, 250, P)
    with M.new_arms():
        LP.draw_front(F2, 80, 240, 0.95, pose)
    n = int((F1.rgb != F2.rgb).any(axis=2).sum())
    check(f"posa vecchia '{pose_name}' identica", n == 0, f"{n} pixel diversi")
check("draw_arm del disegno base rimesso a posto", B.draw_arm.__module__ == B.__name__)

# 2b) anche la vista di 3/4 vecchia passa identica
from characters import lupo_34 as L34
F1 = B.Fig(160, 250, P)
L34.body_34(F1, 80, 240, 0.95)
F2 = B.Fig(160, 250, P)
with M.new_arms(turn=45):
    L34.body_34(F2, 80, 240, 0.95)
n = int((F1.rgb != F2.rgb).any(axis=2).sum())
check("3/4 vecchia identica", n == 0, f"{n} pixel diversi")
check("rotazione del lupo rimessa a zero", M._TURN[0] == 0.0)

# 2c) niente pollice: nessuna zampa ha più la forma "pollice"
check("niente pollice (è una zampa)", "pollice" not in M.HANDS and all(
    "pollice" not in [a.hand for a in arms if isinstance(a, M.Arm)] for arms in M.POSES.values()))

# 3) ogni zampa è speculare tra destra e sinistra dello schermo (sagoma), anche mentre gira su se stessa
for name in M.HANDS:
    for ang, roll in ((90, 0), (0, 0), (-60, 0), (120, 0), (90, 45), (90, -45), (0, 30)):
        k, n = 2.0, 140
        Fa, Fb = B.Fig(n, n, P), B.Fig(n, n, P)
        M.paint_hand(Fa, (n / 2, n / 2), ang, k, 1, name, roll=roll)
        M.paint_hand(Fb, (n / 2, n / 2), 180 - ang, k, -1, name, roll=roll)
        d = int((Fa.alpha != Fb.alpha[:, ::-1]).sum())
        if d:
            break
    check(f"mano '{name}' speculare", d == 0, f"{d} pixel diversi")

# 4) le pose nuove si disegnano tutte e il lupo resta dentro la tela
for pose_name, arms in M.POSES.items():
    F = B.Fig(200, 250, P)
    M.draw_front(F, 100, 240, 0.95, arms)
    ys, xs = np.nonzero(F.alpha)
    inside = xs.min() > 0 and xs.max() < 199 and ys.min() > 0
    check(f"posa nuova '{pose_name}'", inside, f"{int(F.alpha.sum())} pixel")

# 4b) le pose nuove di 3/4
for pose_name, arms in M.POSES_34.items():
    F = B.Fig(200, 250, P)
    M.draw_34(F, 100, 240, 0.95, arms)
    ys, xs = np.nonzero(F.alpha)
    inside = xs.min() > 0 and xs.max() < 199 and ys.min() > 0
    check(f"posa nuova di 3/4 '{pose_name}'", inside, f"{int(F.alpha.sum())} pixel")

# 4c) la zampa che gira: il palmo (cuscinetti) si vede solo quando guarda chi guarda
for roll, want in ((0, False), (60, False), (150, True), (180, True)):
    F = B.Fig(140, 140, P)
    fr = M.Frame(F, (70, 70), 90, 2.0, 1)
    parts = M.paw_parts(fr, "open", roll, 0.0)
    check(f"cuscinetti a {roll} gradi: {'sì' if want else 'no'}", parts["cream"].any() == want)

# 4d) profilo: con le braccia di prima è identico al profilo approvato, e lupo_walk torna com'era
from characters import lupo_walk as Lw
keep = (Lw.X, Lw.G, Lw.K, Lw.arm)
F1 = B.Fig(200, 250, P)
M.draw_side(F1, 100, 240, 0.95, ((0, 0, "mitt"), (0, 0, "mitt")))
F2 = B.Fig(200, 250, P)
Lw.X, Lw.G, Lw.K = 100, 240, 0.95
Lw.frame(0, amp=0.0, F=F2, ground=False)
Lw.X, Lw.G, Lw.K = keep[:3]
n = int((F1.rgb != F2.rgb).any(axis=2).sum())
check("profilo con le braccia di prima identico", n == 0, f"{n} pixel diversi")
check("lupo_walk rimesso a posto", (Lw.X, Lw.G, Lw.K, Lw.arm) == keep)

# 4e) le pose nuove di profilo: dentro il foglio, e la zampa vicina gira come nel 3/4 (90 gradi in più)
for pose_name, arms in M.POSES_SIDE.items():
    F = B.Fig(200, 250, P)
    M.draw_side(F, 100, 240, 0.95, arms)
    ys, xs = np.nonzero(F.alpha)
    inside = xs.min() > 0 and xs.max() < 199 and ys.min() > 0
    check(f"posa nuova di profilo '{pose_name}'", inside, f"{int(F.alpha.sum())} pixel")
# di profilo i cuscinetti non si vedono mai (deciso dal titolare): nessuna zampa mostra il palmo
for pose_name, arms in M.POSES_SIDE.items():
    for a, s_ in zip(arms, (-1, 1)):
        phi = M.HANDS[a.hand][1] + a.roll + 90 * s_
        check(f"profilo '{pose_name}' ({'vicina' if s_ < 0 else 'lontana'}): niente cuscinetti",
              math.cos(math.radians(phi)) >= -0.3, f"rollio {phi % 360:.0f}")
check("ogni posa ha il suo nome nelle tre viste", all(
    a in M.POSES and b in M.POSES_34 and c in M.POSES_SIDE for a, b, c in M.VIEW_POSES.values()))

# 5) le pose nuove cambiano solo braccia e mani: la testa resta quella del lupo base
F0 = B.Fig(200, 250, P)
B.body_front(F0, 100, 240, 0.95, dict(B.TPOSE, arms=((76, 4, "mitt"), (76, 4, "mitt"))))
F1 = B.Fig(200, 250, P)
M.draw_front(F1, 100, 240, 0.95, M.POSES["riposo"])
head = slice(0, 240 - int(84 * 0.95))
n = int((F0.rgb[head] != F1.rgb[head]).any(axis=2).sum())
check("testa identica al lupo base (posa riposo)", n == 0, f"{n} pixel diversi")

print()
print("TUTTO OK" if ok_all else "CI SONO ERRORI")
sys.exit(0 if ok_all else 1)
