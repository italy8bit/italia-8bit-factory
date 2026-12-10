"""Test di Alex a strati (characters/alex.py).
1) posa vuota = lupo approvato identico al pixel (profilo e 3/4, varie scale e posizioni);
2) spostare un pezzo sposta anche i figli (perni);
3) spostamento senza rotazione = pixel interi (il pezzo scorre rigido, niente formicolio);
4) il file base non è cambiato.
Uso: python3 -m tests.test_alex   (deve dire TUTTO OK)"""
from __future__ import annotations

import subprocess

import numpy as np

from characters import alex as A
from characters import lupo_gambe as G
from characters.base import lupo_base_v2 as B

P = B.palette("notte", eyes="verde")
ok_all = True


def check(name, cond, info=""):
    global ok_all
    ok_all &= bool(cond)
    print(("OK   " if cond else "NO   ") + name + (f"  ({info})" if info else ""))


diff = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "characters/base/lupo_base_v2.py"]).returncode
check("disegno base non modificato", diff == 0)

for view, vi in (("profilo", 2), ("34", 1)):
    for (x, g, k) in ((100, 250, 1.0), (93, 240, 1.2), (80, 200, 0.8)):
        F1 = B.Fig(200, 260, P)
        G.draw_pose(F1, x, g, k, "in piedi", vi)
        F2 = B.Fig(200, 260, P)
        # profilo: dal 7/12 l'occhio sta alla radice del muso; "occhio_v1" ridisegna quello di prima
        A.draw(F2, x, g, k, view, opzioni={"occhio_v1": True} if view == "profilo" else {"occhio34_v1": True})
        n = int((F1.rgb != F2.rgb).any(axis=2).sum())
        check(f"{view} k={k}: posa vuota identica al lupo approvato", n == 0, f"{n} pixel diversi")
    # 2) i figli seguono il genitore
    F = B.Fig(200, 260, P)
    c0 = A.draw(F, 100, 250, 1.0, view)
    c1 = A.draw(B.Fig(200, 260, P), 100, 250, 1.0, view, posa={"testa": (3, -2, 0)})
    d = np.subtract(c1.perno("naso"), c0.perno("naso"))
    check(f"{view}: muovendo la testa si muove anche il naso", np.allclose(d, (3, -2)), f"{d}")
    c2 = A.draw(B.Fig(200, 260, P), 100, 250, 1.0, view, posa={"testa": (0, 0, 20)})
    check(f"{view}: ruotando la testa il perno della testa resta fermo",
          np.allclose(c2.perno("testa"), c0.perno("testa")))
    # 3) spostamento intero: il naso traslato di 2 px è identico al naso fermo spostato di 2 px
    Fa = B.Fig(200, 260, P)
    A.draw(Fa, 100, 250, 1.0, view, solo={"naso"})
    Fb = B.Fig(200, 260, P)
    A.draw(Fb, 100, 250, 1.0, view, posa={"naso": (2, 1, 0)}, solo={"naso"})
    bg = np.array(B.px.hx(B.BG))
    ma = (Fa.rgb != bg).any(2)
    mb = (Fb.rgb != bg).any(2)
    same = np.array_equal(np.roll(np.roll(ma, 1, 0), 2, 1), mb)
    check(f"{view}: spostamento senza rotazione = sagoma rigida a pixel interi", same)

# 5) da dietro (180) = disegno base B.body_front(back=True) con le braccia nuove, identico al pixel
from characters import lupo_mani as M
for (x, g, k) in ((100, 250, 1.0), (93, 240, 1.2), (80, 200, 0.8)):
    F1 = B.Fig(200, 260, P)
    with M.new_arms():
        B.body_front(F1, x, g, k, dict(B.TPOSE, arms=(M.RIPOSO, M.RIPOSO)), back=True)
    F2 = B.Fig(200, 260, P)
    A.draw(F2, x, g, k, "dietro")
    n = int((F1.rgb != F2.rgb).any(axis=2).sum())
    check(f"dietro k={k}: identico al disegno base da dietro", n == 0, f"{n} pixel diversi")

# 6) specchio: la sagoma è esattamente quella ribaltata (si ridisegna, quindi la luce resta da sinistra)
for view in ("profilo", "34", "34dietro", "dietro"):
    F1 = B.Fig(200, 260, P)
    A.draw(F1, 100, 250, 1.0, view)
    F2 = B.Fig(200, 260, P)
    A.draw(F2, 100, 250, 1.0, view, specchio=True)
    a1 = F1.alpha[:, :200]
    a2 = F2.alpha[:, ::-1]
    n = int((a1 != a2).sum())
    check(f"{view}: specchiato = sagoma ribaltata", n <= 0, f"{n} pixel diversi")

# 7) profilo nuovo: il muso sta davanti all'occhio (nessun pixel bianco dell'occhio dentro il muso)
F = B.Fig(200, 260, P)
A.draw(F, 100, 250, 1.0, "profilo")
Fm = B.Fig(200, 260, P)
x, y, kh = 100 + A.HEAD[0], 250 + A.HEAD[1], A.HS
muz = A._muz_side(Fm, x, y, kh)
white = (F.rgb == np.array(P["white"][2])).all(axis=2)
ex, ey = x + A.EYE_SIDE[0] * kh, y + A.EYE_SIDE[1] * kh
white &= (np.abs(Fm.X - ex) < 6 * kh) & (np.abs(Fm.Y - ey) < 9 * kh)      # solo la zona dell'occhio
check("profilo: il muso copre l'angolo dell'occhio", not (white & muz).any())

# 8) davanti = lupo approvato in piedi (lupo_gambe.body_front), identico al pixel
for (x, g, k) in ((100, 250, 1.0), (93, 240, 1.2), (80, 200, 0.8)):
    F1 = B.Fig(200, 260, P)
    G.draw_pose(F1, x, g, k, "in piedi", 0)
    F2 = B.Fig(200, 260, P)
    A.draw(F2, x, g, k, "davanti")
    n = int((F1.rgb != F2.rgb).any(axis=2).sum())
    check(f"davanti k={k}: identico al lupo approvato", n == 0, f"{n} pixel diversi")
F1 = B.Fig(200, 260, P)
A.draw(F1, 100, 250, 1.0, "davanti")
F2 = B.Fig(200, 260, P)
A.draw(F2, 100, 250, 1.0, "davanti", specchio=True)
check("davanti: specchiato = sagoma ribaltata", int((F1.alpha != F2.alpha[:, ::-1]).sum()) == 0)

# 9) coda a segmenti: piegando coda3 la radice della coda non si muove, la punta sì; la coda resta un pezzo unico
for view in A.VISTE:
    Fa = B.Fig(200, 260, P)
    A.draw(Fa, 100, 250, 1.0, view, solo={"coda"})
    Fb = B.Fig(200, 260, P)
    A.draw(Fb, 100, 250, 1.0, view, posa={"coda3": (0, 0, 30)}, solo={"coda"})
    r = A.Ctx(B.Fig(200, 260, P), 100, 250, 1.0, view, {}).perno("coda2")
    box = (np.abs(Fa.X - r[0]) < 40) & (np.abs(Fa.Y - r[1]) < 40)
    diff = (Fa.rgb != Fb.rgb).any(axis=2)
    root = A.Ctx(B.Fig(200, 260, P), 100, 250, 1.0, view, {}).perno("coda")
    near_root = (np.abs(Fa.X - root[0]) < 4) & (np.abs(Fa.Y - root[1]) < 4)
    # pezzo unico: nessuna riga vuota dentro la coda piegata (si percorre la sagoma per colonne e righe)
    m = Fb.alpha
    ys, xs = np.nonzero(m)
    rows_ok = all(m[y_, xs.min():xs.max() + 1].any() for y_ in range(ys.min(), ys.max() + 1))
    check(f"{view}: coda piegata, radice ferma e sagoma intera",
          diff.any() and not (diff & near_root).any() and rows_ok)

# 10) punto luce fisso: in ogni espressione con gli occhi aperti, a ogni altezza della palpebra e con lo sguardo
#     spostato, ogni occhio ha il suo riflesso bianco sull'iride (prima con la palpebra bassa spariva)
OCCHI = {"davanti": ("occhio sinistro", "occhio destro"), "34": ("occhio vicino", "occhio lontano"), "profilo": ("occhio",)}
iride = [tuple(c_) for c_ in P["iris"]] + [tuple(P["dark"][0])]
bad = []
for view, occhi in OCCHI.items():
    for nome in list(A.EXPR_ALEX) + list(B.EXPR):
        e0 = A.EXPR_ALEX.get(nome) or B.EXPR[nome]
        for lid in (None, 0.3, 0.45, 0.55, 0.62):
            for look in (None, (-0.6, 0.2), (0.6, 0)):
                e = dict(e0)
                if lid is not None:
                    e["lid"] = lid
                if look is not None:
                    e["look"] = look
                for occ in occhi:
                    modes = e.get("eyes", "open")
                    i = 0 if occ in ("occhio sinistro", "occhio vicino", "occhio") else 1
                    mode = modes if isinstance(modes, str) else modes[i]
                    if mode in ("happy", "closed"):
                        continue
                    F = B.Fig(200, 260, P)
                    A.draw(F, 90, 250, 1.25, view, expr=e, solo={"pelle della testa", occ})
                    w = (F.rgb == P["white"][2]).all(axis=2)
                    ir = np.zeros_like(w)
                    for c_ in iride:
                        ir |= (F.rgb == c_).all(axis=2)
                    vicino = np.zeros_like(w)
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        vicino |= np.roll(np.roll(ir, dy, 0), dx, 1)
                    if ir.sum() >= 2 and not (w & vicino).any():      # (iride invisibile = occhio chiuso)
                        bad.append((view, nome, lid, look, occ))
check("punto luce sempre presente (tutte le espressioni, palpebre e sguardi)", not bad)
if bad:
    print("    mancante:", bad[:6])

print("TUTTO OK" if ok_all else "CI SONO ERRORI")
