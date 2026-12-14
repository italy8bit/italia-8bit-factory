"""ALEX DONGHI vestito da PIZZAIOLO (PROVA, 15/12/2026, video "The history of pizza").

Stesso metodo degli accessori (`characters/alex_accessori.py`): il disegno approvato di Alex NON cambia, i capi si
dipingono sopra, ognuno nel sistema del pezzo giusto del rig, così seguono pose, viste e specchio.

- giacca da cuoco bianca a doppio petto (pezzo "busto"): bottoni rossi; il foulard rosso di Alex resta sopra
  (è già il fazzoletto da pizzaiolo delle reference). Maniche: niente, le braccia restano col pelo (come le maniche
  arrotolate della reference): semplice e leggibile anche a 360x640.
- cappello da pizzaiolo (pezzo "testa"): fascia bianca con la bandiera italiana (verde, bianco, rosso) e la parte
  morbida sopra a tre sbuffi. Le orecchie spuntano ai lati del cappello.

Viste: davanti, 34, profilo (anche specchiate).
Foglio di prova: python3 -m characters.alex_pizzaiolo -> output/storia_pizza/alex_pizzaiolo.png
"""
from __future__ import annotations

import numpy as np

from characters import alex as A
from characters.base import lupo_base_v2 as B

TELA = B._r("#8c7e86", "#bdb2b4", "#e2dad4", "#f6f0e8", "#fffcf6")     # bianco della divisa (caldo)
TRI = {"verde": "#1f9a4a", "bianco": "#fffcf6", "rosso": "#d8262a"}     # bandiera italiana


def _ramps(F):
    F.P.setdefault("tela", TELA)
    F.P.setdefault("bottone", B._r("#5a0c12", "#a8181c", "#e0402c", "#ff8a6a"))


# ---------------------------------------------------------------------------
# GIACCA (nel sistema del busto)
# ---------------------------------------------------------------------------
GIACCA = {   # (ovali del busto, x dei bottoni, colonne di bottoni, x della chiusura)
    "davanti": dict(ov=[(0, -62, 20, 21), (0, -46, 23.5, 16.5), (0, -75, 21, 9)], bx=(-6, 6), lin=0),
    "34":      dict(ov=[(1, -62, 18.5, 21), (2, -46, 21.5, 16.5), (0, -75, 18, 9)], bx=(4, 12), lin=8),
    "profilo": dict(ov=[(0, -62, 16, 21), (4, -46, 18, 16), (1, -75, 14, 9.5)], bx=(13,), lin=15),
}


def giacca(F, c):
    _ramps(F)
    x, g, k = c.x, c.g, c.k
    d = GIACCA[c.view]
    with c.under("busto"):
        m = np.zeros(F.X.shape, bool)
        for u, v, rx, ry in d["ov"]:
            m |= B.oval(F, x + u * k, g + v * k, rx * k, ry * k)
        m = (B._blur(B._blur(m.astype(np.float32), 2 * k), 2 * k) > 0.44)
        m &= (F.Y > g - 84 * k) & (F.Y < g - 31 * k)
        B.layer(F, m, [(None, "tela")], blur=7 * k, fur=False)
        # orlo in basso e chiusura a doppio petto (linee morbide, non nere)
        lx = x + d["lin"] * k
        cl = B.tube(F, [(lx, g - 64 * k), (lx + 0.5 * k, g - 33 * k)], [0.5 * k, 0.5 * k])[0] & m
        F.rgb[cl] = F.P["tela"][1]
        for bx in d["bx"]:
            for yy in (-58, -49, -40):
                q = B.oval(F, x + bx * k, g + yy * k, 1.6 * k, 1.6 * k) & m
                B.layer(F, q, [(None, "bottone")], blur=1 * k, fur=False)
        fin = m & (F.Y > g - 33 * k + 0.5)
        F.rgb[fin] = F.P["tela"][1]


# ---------------------------------------------------------------------------
# CAPPELLO (nel sistema della testa)
# ---------------------------------------------------------------------------
CAPPELLO = {   # cx = centro rispetto al cranio, w = mezza larghezza della fascia, sq = schiacciamento della vista
    "davanti": dict(cx=0.0, w=17.0, tilt=0),
    "34":      dict(cx=3.0, w=16.0, tilt=-4),
    "profilo": dict(cx=-1.0, w=16.0, tilt=-8),
}


def cappello(F, c):
    _ramps(F)
    x, y, k = A._head_xy(c)
    d = CAPPELLO[c.view]
    cx, w = x + d["cx"] * k, d["w"] * k
    y0, y1 = y - 17.5 * k, y - 28 * k                    # fascia: dal bordo in basso (sopra la fronte) in su
    with c.under("testa"):
        sl = np.tan(np.radians(d["tilt"]))              # inclinazione (profilo e 3/4: il cappello va un po' indietro)
        Yt = F.Y + (F.X - cx) * sl
        # parte morbida: tre sbuffi sopra la fascia, un po' più larghi
        top = (B.oval(F, cx, y1 - 8 * k, w * 1.12, 10 * k) | B.oval(F, cx - w * 0.55, y1 - 13 * k, w * 0.62, 8.5 * k) |
               B.oval(F, cx + w * 0.55, y1 - 13 * k, w * 0.62, 8.5 * k) | B.oval(F, cx, y1 - 17 * k, w * 0.6, 8 * k))
        top &= (F.Y < y1 + 1 * k)
        band = (np.abs(F.X - cx) < w - (y0 - Yt) * 0.12) & (Yt < y0) & (Yt > y1)          # appena più stretta in alto
        band |= B.oval(F, cx, y0, w, 2.2 * k) & (np.abs(F.X - cx) < w)          # bordo in basso tondo (cranio)
        v = np.clip(0.95 - (F.X - (cx - w)) / (2.6 * w) - 0.25 * (F.Y > y1 - 3 * k) * 0, 0.15, 1)
        B.layer(F, top, [(None, "tela")], blur=5 * k, fur=False)
        # pieghe degli sbuffi
        for s in (-1, 1):
            B.line(F, [(cx + s * w * 0.35, y1 - 2 * k), (cx + s * w * 0.42, y1 - 12 * k)], max(1, 0.8 * k), F.P["tela"][2])
        B.layer(F, band, [(None, "tela")], blur=3 * k, fur=False, v=v * 0.9 + 0.1)
        # bandiera: tre righe orizzontali sulla fascia (verde in alto, bianco, rosso in basso), come la reference
        h = (y0 - y1)
        for i, col in enumerate(("verde", "bianco", "rosso")):
            a = y1 + h * (0.14 + 0.24 * i)
            s_ = band & (Yt >= a) & (Yt < a + h * 0.24) & (np.abs(F.X - cx) < w - 1.2 * k)
            F.rgb[s_] = B.hx(TRI[col]) if hasattr(B, "hx") else np.array(bytes.fromhex(TRI[col][1:]))


# ---------------------------------------------------------------------------
# DISEGNO: Alex + divisa, con gli strati nell'ordine giusto
# ---------------------------------------------------------------------------
DOPO_GIACCA = {"davanti": "pelle del corpo", "34": "pelle del busto", "profilo": "gamba vicina"}
PRIMA_CAPPELLO = "naso"              # il cappello va subito dopo la pelle della testa: occhi e sopracciglia restano SOPRA
                                     # (le sopracciglia sono metà delle espressioni di Alex: non si coprono mai)


def draw(F, x, g, k, view="davanti", posa=None, expr="sicuro", opzioni=None, specchio=False, divisa=True):
    """Come alex.draw, con giacca e cappello da pizzaiolo (divisa=False: Alex normale)."""
    if not divisa or view not in GIACCA:
        return A.draw(F, x, g, k, view, posa=posa, expr=expr, opzioni=opzioni, specchio=specchio)
    e = (A.EXPR_ALEX.get(expr) or B.EXPR[expr]) if isinstance(expr, str) else expr
    c = A.Ctx(F, x, g, k, view, posa, specchio)
    o = opzioni or {}
    try:
        for nome, _, fn in A.STRATI[view]:
            if nome == PRIMA_CAPPELLO:
                cappello(F, c)
            fn(c, F, e, o)
            if nome == DOPO_GIACCA[view]:
                giacca(F, c)
    finally:
        F.X, F.Y = c.X0, c.Y0
    return c


def foglio(out="output/storia_pizza/alex_pizzaiolo.png"):
    from pathlib import Path

    from PIL import Image

    PAL = B.palette("notte", eyes="verde")
    W, H = 1000, 300
    F = B.Fig(W, H, PAL)
    F.rgb[:] = (238, 214, 160)
    F.alpha[:] = 0
    k = 1.6
    casi = [("davanti", "sicuro", False, False), ("davanti", "capisci", True, False), ("34", "sorriso vero", True, False),
            ("profilo", "sicuro", True, False), ("34", "capisci", True, True)]
    for i, (v, ex, div, sp) in enumerate(casi):
        draw(F, 100 + i * 200, 285, k, v, expr=ex, specchio=sp, divisa=div)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(F.rgb).resize((W * 2, H * 2), Image.NEAREST).save(out)
    print("  scritto", out)


if __name__ == "__main__":
    foglio()
