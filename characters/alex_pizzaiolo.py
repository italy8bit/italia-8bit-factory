"""ALEX DONGHI vestito da PIZZAIOLO (PROVA, 15/12/2026, video "The history of pizza").

Stesso metodo degli accessori (`characters/alex_accessori.py`): il disegno approvato di Alex NON cambia, i capi si
dipingono sopra, ognuno nel sistema del pezzo giusto del rig, così seguono pose, viste e specchio.

- giacca da cuoco bianca a doppio petto (pezzo "busto"): bottoni rossi; il foulard rosso di Alex resta sopra
  (è già il fazzoletto da pizzaiolo delle reference). Maniche: niente, le braccia restano col pelo (come le maniche
  arrotolate della reference): semplice e leggibile anche a 360x640.
- grembiule bianco legato in vita, fino a metà coscia; baffoni castani all'insù (Giulio 15/12: "un baffo esagerato
  all'italiana"), sotto naso e bocca: il sorrisetto e la bocca che parla restano visibili.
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


GREMBIULE = {   # (mezza larghezza in alto, in basso, centro x) nel sistema del busto
    "davanti": (17, 21, 0), "34": (15, 18, 4), "profilo": (8, 9.5, 12),
}


def grembiule(F, c):
    """Grembiule bianco legato in vita: scende fino a metà coscia (copre un po' le gambe)."""
    _ramps(F)
    x, g, k = c.x, c.g, c.k
    wt, wb, cx = GREMBIULE[c.view]
    cx = x + cx * k
    with c.under("busto"):
        yt, yb = g - 44 * k, g - 15 * k
        m = B.poly(F, [(cx - wt * k, yt), (cx + wt * k, yt), (cx + wb * k, yb - 2 * k), (cx - wb * k, yb - 2 * k)])
        m |= B.oval(F, cx, yb - 2.5 * k, wb * k, 2.5 * k)
        v = np.clip(0.9 - (F.X - (cx - wb * k)) / (3 * wb * k), 0.25, 1)
        B.layer(F, m, [(None, "tela")], blur=3 * k, fur=False, v=v)
        for dx in (-0.4, 0.35):                                   # due pieghe morbide
            B.line(F, [(cx + dx * wb * k, yt + 6 * k), (cx + dx * wb * k * 1.1, yb - 3 * k)], max(1, 0.8 * k), F.P["tela"][2])
        laccio = B.poly(F, [(cx - (wt + 4) * k, yt - 2 * k), (cx + (wt + 4) * k, yt - 2 * k),
                            (cx + (wt + 4) * k, yt + 1.5 * k), (cx - (wt + 4) * k, yt + 1.5 * k)])
        laccio &= B.oval(F, cx, yt, (wt + 6) * k, 8 * k)
        B.layer(F, laccio, [(None, "tela")], blur=1 * k, fur=False, v=np.full(F.X.shape, 0.55, np.float32))


# ---------------------------------------------------------------------------
# BAFFI (nel sistema del muso: seguono la testa). Si disegnano PRIMA del naso e della bocca: naso e bocca restano
# sempre sopra, così il sorrisetto di "Capisci?" e la bocca che parla si vedono.
# ---------------------------------------------------------------------------
BAFFO = B._r("#2a1814", "#4a2e26", "#6e4636", "#92644c")      # castano scuro: la bocca nera ci si legge sopra
BAFFI = {   # centro sotto il naso (unità testa), lunghezza dei due lati (vicino/sinistro, lontano/destro), schiacciamento
    "davanti": dict(c=(0, 7.4), L=(23, 23), sq=(1.0, 1.0)),
    "34":      dict(c=(28, 6.6), L=(22, 15), sq=(1.0, 0.75)),
    "profilo": dict(c=(31, 5.6), L=(22, 9), sq=(1.0, 0.6)),
}


def _baffo(F, x, y, k, s, L, sq, su=0.0):
    """Un lato del baffo: parte spesso sotto il naso, si allarga e finisce con un ricciolo all'insù.
    su (0-1) = baffi che si drizzano per lo shock (le punte salgono)."""
    pts = B.bez([(x, y), (x + s * 0.4 * L * k, y + (3.4 - 2.4 * su) * k), (x + s * 0.85 * L * k, y + (2.2 - 5 * su) * k),
                 (x + s * L * (1 - 0.12 * su) * k, y - (4.5 + 9 * su) * k)], 12)
    w = np.interp(np.linspace(0, 1, len(pts)), [0, 0.35, 1], [3.2, 3.6, 1.0]) * k * (0.65 + 0.35 * sq)
    m = B.tube(F, pts, w)[0]
    m |= B.oval(F, x + s * L * (1 - 0.12 * su) * k - s * 1.6 * k, y - (4.8 + 9 * su) * k, 1.9 * k * sq, 1.9 * k)   # il ricciolo
    return m


def baffi(F, c, su=0.0):
    F.P.setdefault("baffo", BAFFO)
    x, y, k = A._head_xy(c)
    d = BAFFI[c.view]
    bx, by = x + d["c"][0] * k, y + d["c"][1] * k
    with c.under("muso"):
        m = np.zeros(F.X.shape, bool)
        sides = (-1, 1)
        for i, s in enumerate(sides):
            L, sq = d["L"][i], d["sq"][i]
            if c.view != "davanti":
                s = -1 if i == 0 else 1
            m |= _baffo(F, bx, by, k, s, L, sq, su)
        m |= B.oval(F, bx, by, 4.5 * k, 2.8 * k)
        B.layer(F, m, [(None, "baffo")], blur=2.5 * k, fur=False)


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


def draw(F, x, g, k, view="davanti", posa=None, expr="sicuro", opzioni=None, specchio=False, divisa=True, baffi_=True):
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
            if nome == "naso" and baffi_:
                baffi(F, c, o.get("baffi_su", 0.0))
            fn(c, F, e, {kk: v for kk, v in o.items() if kk != "baffi_su"})
            if nome == DOPO_GIACCA[view]:
                giacca(F, c)
                grembiule(F, c)
    finally:
        F.X, F.Y = c.X0, c.Y0
    return c


def foglio(out="output/storia_pizza/alex_pizzaiolo.png"):
    from pathlib import Path

    from PIL import Image

    PAL = B.palette("notte", eyes="verde")
    W, H = 1420, 300
    F = B.Fig(W, H, PAL)
    F.rgb[:] = (238, 214, 160)
    F.alpha[:] = 0
    k = 1.6
    casi = [("davanti", "sicuro", False, False, {}), ("davanti", "capisci", True, False, {}),
            ("davanti", "sicuro", True, False, {"talk": 2}), ("34", "sorriso vero", True, False, {}),
            ("34", "capisci", True, False, {"talk": 2}), ("profilo", "sicuro", True, False, {}),
            ("profilo", "sicuro", True, False, {"talk": 2}), ("34", "capisci", True, True, {})]
    for i, (v, ex, div, sp, op) in enumerate(casi):
        draw(F, 90 + i * 175, 285, k, v, expr=ex, specchio=sp, divisa=div, opzioni=op)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(F.rgb).resize((W * 2, H * 2), Image.NEAREST).save(out)
    print("  scritto", out)


if __name__ == "__main__":
    foglio()
