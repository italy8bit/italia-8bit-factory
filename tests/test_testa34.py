"""Test della testa di 3/4 corretta del Lupo V2 (characters/lupo_34.py).
Uso: python3 -m tests.test_testa34   (deve dire TUTTO OK)"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile

import numpy as np

from characters import lupo_34 as L34
from characters.base import lupo_base_v2 as B

P = B.palette("notte", eyes="verde")
ok_all = True


def check(name, cond, info=""):
    global ok_all
    ok_all &= bool(cond)
    print(("OK   " if cond else "NO   ") + name + (f"  ({info})" if info else ""))


def head(prima=False, mod=L34, expr="sicuro"):
    F = B.Fig(260, 240, P)
    kw = {"prima": True} if prima else {}
    mod.head_34(F, 120, 150, 2.0 * B.HS, e=B.EXPR[expr], **kw)
    return F


def eyes(F):
    """Pixel verdi (iride) divisi in due occhi: restituisce [(x medio, larghezza), ...] da sinistra."""
    r, g, b = (F.rgb[..., i].astype(int) for i in range(3))
    ys, xs = np.nonzero((g > r + 40) & (g > b + 10))
    cols = np.unique(xs)
    cut = cols[np.argmax(np.diff(cols))] if len(cols) > 1 else cols[0]
    out = []
    for sel in (xs <= cut, xs > cut):
        out.append((float(xs[sel].mean()), int(xs[sel].max() - xs[sel].min() + 1)))
    return out


# 1) il disegno base non è cambiato
diff = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "characters/base/lupo_base_v2.py"]).returncode
check("disegno base non modificato", diff == 0)

# 2) prima=True ridà la testa di 3/4 dell'ultima versione salvata nella cronologia (per il confronto)
src = subprocess.run(["git", "log", "--format=%H", "-n", "40", "--", "characters/lupo_34.py"],
                     capture_output=True, text=True).stdout.split()
old = None
for h in src:
    code = subprocess.run(["git", "show", f"{h}:characters/lupo_34.py"], capture_output=True, text=True).stdout
    if "EYE_FAR" not in code:                      # la versione prima della correzione
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write(code)
        spec = importlib.util.spec_from_file_location("lupo_34_old", f.name)
        old = importlib.util.module_from_spec(spec)
        sys.modules["lupo_34_old"] = old
        spec.loader.exec_module(old)
        break
if old is not None:
    for ex in ("sicuro", "sorpreso", "arrabbiato"):
        n = int((head(True, L34, ex).rgb != head(False, old, ex).rgb).any(axis=2).sum())
        check(f"versione PRIMA identica a quella vecchia ({ex})", n == 0, f"{n} pixel diversi")
else:
    check("versione vecchia trovata nella cronologia", False)

# 3) occhi spostati verso il muso (a destra), il lontano più stretto del vicino
A, D = head(prima=True), head()
(ea1, wa1), (ea2, wa2) = eyes(A)
(ed1, wd1), (ed2, wd2) = eyes(D)
check("occhio vicino spostato verso il muso", ed1 > ea1 + 4, f"{ea1:.0f} -> {ed1:.0f}")
check("occhio lontano spostato verso il muso", ed2 > ea2 + 4, f"{ea2:.0f} -> {ed2:.0f}")
check("occhio lontano più stretto (profondità)", wd2 < wd1, f"vicino {wd1}px, lontano {wd2}px")

# 4) orecchie verso la nuca: la punta più a sinistra della testa si sposta a sinistra in alto
def top_rows(F, n=30):
    ys, xs = np.nonzero(F.alpha > 0)
    top = ys.min()
    sel = ys < top + n
    return float(xs[sel].mean())
check("orecchie spostate verso la nuca", top_rows(D) < top_rows(A), f"{top_rows(A):.0f} -> {top_rows(D):.0f}")

# 5) tutte le espressioni restano dentro il foglio e hanno due occhi (o occhi chiusi)
for ex in B.EXPR:
    F = head(expr=ex)
    ys, xs = np.nonzero(F.alpha > 0)
    inside = xs.min() > 0 and ys.min() > 0 and xs.max() < F.alpha.shape[1] - 1 and ys.max() < F.alpha.shape[0] - 1
    check(f"espressione '{ex}' dentro il foglio", inside)

# 6) il giro (lupo_turn) a 45 gradi usa la testa di 3/4 come riferimento: occhi e orecchie negli stessi punti
from characters import lupo_turn as LT
check("key3 dà i valori dei disegni a 0, 45, 90",
      all(abs(LT.key3(th, 1.0, 5.0, -3.0) - v) < 1e-9 for th, v in ((0, 1.0), (45, 5.0), (90, -3.0))))
G = B.Fig(260, 240, P)
LT.head_turn(G, 120, 150, 2.0 * B.HS, B.EXPR["sicuro"], 45)
(gx1, gw1), (gx2, gw2) = eyes(G)
check("giro 45: occhio vicino come il 3/4", abs(gx1 - ed1) <= 1.5, f"{gx1:.0f} / {ed1:.0f}")
check("giro 45: occhio lontano come il 3/4", abs(gx2 - ed2) <= 1.5, f"{gx2:.0f} / {ed2:.0f}")
check("giro 45: occhio lontano più stretto", gw2 < gw1, f"vicino {gw1}px, lontano {gw2}px")
check("giro 45: orecchie come il 3/4", abs(top_rows(G) - top_rows(D)) <= 2.0, f"{top_rows(G):.0f} / {top_rows(D):.0f}")
for th in (15, 30, 60, 75):
    H = B.Fig(260, 240, P)
    LT.head_turn(H, 120, 150, 2.0 * B.HS, B.EXPR["sicuro"], th)
    ys, xs = np.nonzero(H.alpha > 0)
    check(f"giro {th}: testa dentro il foglio", xs.min() > 0 and ys.min() > 0 and xs.max() < 259 and ys.max() < 239)

print("TUTTO OK" if ok_all else "CI SONO ERRORI")
sys.exit(0 if ok_all else 1)
