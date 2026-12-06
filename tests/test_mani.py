"""Test delle mani nuove del Lupo V2 (characters/lupo_mani.py).
Uso: python3 -m tests.test_mani   (deve dire TUTTO OK)"""
from __future__ import annotations

import hashlib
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

# 3) ogni mano è speculare tra destra e sinistra dello schermo (sagoma)
for name in M.HANDS:
    for ang in (90, 0, -60, 120):
        k, n = 2.0, 140
        Fa, Fb = B.Fig(n, n, P), B.Fig(n, n, P)
        M.paint_hand(Fa, (n / 2, n / 2), ang, k, 1, name)
        M.paint_hand(Fb, (n / 2, n / 2), 180 - ang, k, -1, name)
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
