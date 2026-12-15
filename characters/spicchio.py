"""SPICCHIO: la fetta di pizza provocatrice del video "The history of pizza" (PROVA, 14/12/2026).

Personaggio nuovo, NON ancora nella Bibbia (decisione di Giulio, 14/12). Richiesta di Giulio:
- uno spicchio di Margherita: punta in basso, cornicione in alto, faccia sulla mozzarella, basilico come ciuffo;
- braccia e gambe a bastoncino, stilizzate al massimo, con GUANTI BIANCHI come mani;
- alta circa 1,3 m (era 1 m nella prima prova): mai più grande di Alex, mai sul suo muso.
Pittura identica ad Alex e agli NPC (primitive di `characters/npc_base.py`: forme gonfie, Bayer 4x4, luce da
alto-sinistra, contorno scuro). Tutto in codice, ridisegnato a ogni fotogramma.

Unità: a k = 1 Spicchio è alto 50 px (dal cornicione ai piedi) = 1,3 m (Giulio, 14/12: ok alla proposta 1,3 m).
Foglio: python3 -m characters.spicchio -> output/spicchio/01_foglio_spicchio.png
"""
from __future__ import annotations

import math

import numpy as np

from characters import npc_base as NB
from characters.npc_base import P, Fig, bez, disc, flat, half, layer, line, oval, poly, seg
from engine.px import hx

P.update(
    pomodoro=NB._r("#5a0c10", "#8e1a16", "#c42c1c", "#e84a2a", "#ff7a4a"),
    mozzarella=NB._r("#b8aa98", "#dcd0bc", "#f2ead8", "#fbf6ea", "#ffffff"),
    crosta=NB._r("#6a3410", "#a05a1c", "#d08a34", "#eab45a", "#f8d88a"),
    impasto=NB._r("#7a4818", "#b47c34", "#dcac5c", "#f0cc84", "#fce8b4"),
    ananas=NB._r("#8a6008", "#c89a10", "#f0c828", "#fde060", "#fff4a0"),
    guanto=NB._r("#a8a4a8", "#d2d0d4", "#eeecee", "#faf9fa", "#ffffff"),
    scarpa=NB._r("#2a0e0c", "#4a1a14", "#6e2a1e", "#94402a", "#b85a38"),
)
BRUCIATO = hx("#3a1a0a")

# ---------------------------------------------------------------------------
# MISURE (k = 1). top = cima del cornicione, tip = punta dello spicchio.
# ---------------------------------------------------------------------------
H_TOT = 50.0          # 1,3 m
METRI = 1.3
GAMBA = 11.0          # dalla punta ai piedi
LARGO = 18.0          # mezza larghezza in alto
ALTO = 38.0           # cornicione -> punta
CROSTA = 7.0          # spessore del cornicione
SPALLA = 21.0        # altezza delle spalle (sotto la faccia)
SPESSORE = 2.2        # spessore della fetta (si vede di 3/4 e sotto)

# ESPRESSIONI: sopracciglia (alzata interna, alzata esterna) per lato sinistro/destro (px, + = su),
# palpebra, bocca ("sorriso", "furba", "o", "broncio", 0-3 = parla), guance.
EXPR = {
    "neutro":   dict(br=((0.0, 0.0), (0.0, 0.0)), lid=0.0, bocca="sorriso"),
    "furba":    dict(br=((-0.8, 0.4), (1.2, 2.2)), lid=0.38, bocca="furba"),
    "sorpresa": dict(br=((1.6, 1.0), (1.6, 1.0)), lid=0.0, bocca="o"),
    "offesa":   dict(br=((-1.6, 0.6), (-1.6, 0.6)), lid=0.25, bocca="broncio"),
    "parla":    dict(br=((0.4, 0.2), (0.4, 0.2)), lid=0.0, bocca=2),
    "ride":     dict(br=((0.8, 0.4), (0.8, 0.4)), lid=1.0, bocca=3),
}

# POSE delle braccia: per lato (-1 sinistra dello schermo, +1 destra) gomito e mano rispetto alla spalla (k = 1),
# e il tipo di guanto ("pugno", "aperta", "indice", "su" = palmo aperto in su).
POSE = {
    "riposo":   {-1: ((-4, 5), (-5, 11), "pugno"), 1: ((4, 5), (5, 11), "pugno")},
    "fianchi":  {-1: ((-6, 2), (-3, 7), "pugno"), 1: ((6, 2), (3, 7), "pugno")},
    "aperte":   {-1: ((-6, -3), (-11, -9), "aperta"), 1: ((6, -3), (11, -9), "aperta")},
    "provoca":  {-1: ((-6, 2), (-3, 7), "pugno"), 1: ((6, -1), (10, -7), "su")},
    "indica":   {-1: ((-4, 5), (-5, 11), "pugno"), 1: ((6, -1), (11, -4), "indice")},
    "saluto":   {-1: ((-4, 5), (-5, 11), "pugno"), 1: ((6, -5), (9, -14), "aperta")},
}

# Ananas: pezzi (dx, dy dal centro in alto, gradi) sulla salsa, lontano dalla faccia.
ANANAS = ((-9.0, 10.0, -20), (9.5, 11.0, 25), (-5.0, 27.0, 10), (5.5, 25.5, -15), (0.0, 32.5, 0))


class S:
    """Geometria di Spicchio in una posa. specchio = coordinate ribaltate (luce sempre da sinistra)."""

    def __init__(self, x, g, k, hover=0.0, sx=1.0):
        self.x, self.g, self.k, self.sx = x, g, k, sx
        self.top = g - (H_TOT + hover) * k
        self.tip = self.top + ALTO * k

    def p(self, dx, dy):
        """Punto a (dx, dy) dal centro del cornicione, in unità k."""
        return (self.x + dx * self.sx * self.k, self.top + dy * self.k)

    def halfw(self, dy):
        return max(0.0, LARGO * (1 - dy / ALTO)) * self.sx


def _fetta(F, s, ox=0.0, oy=0.0):
    """Sagoma della fetta: triangolo smussato + arco del cornicione in alto."""
    k = s.k
    x, top = s.x + ox, s.top + oy
    w = LARGO * k * s.sx
    tri = poly(F, [(x - w, top + 3 * k), (x + w, top + 3 * k), (x, s.tip + oy)])
    punta = disc(F, x, s.tip + oy - 2.2 * k, 2.4 * k)
    arco = oval(F, x, top + 6 * k, w + 1.0 * k, 6.2 * k)
    return (tri | punta | arco) & (F.Y <= s.tip + oy + 0.4 * k)


def _crosta(F, s):
    """Cornicione: bolle gonfie lungo l'arco in alto."""
    k = s.k
    m = np.zeros(F.X.shape, bool)
    n = 7
    for i in range(n):
        u = (i / (n - 1)) * 2 - 1
        dx = u * (LARGO - 1.5)
        dy = 3.0 - 2.6 * math.cos(u * math.pi / 2) + (0.4 if i % 2 else 0.0)
        r = 3.9 + (0.5 if i in (2, 4) else 0.0)
        cx, cy = s.p(dx, dy + 1.0)
        m |= oval(F, cx, cy, (r + 0.8) * k, r * k)
    return m


def _mozzarella(F, s):
    """Macchie di mozzarella: una grande per la faccia, altre piccole."""
    k = s.k
    m = oval(F, *s.p(0, 17.5), 10.5 * k * abs(s.sx), 9.0 * k, 0, 0.10, 7, 0.3)
    for dx, dy, rx, ry in ((-12.0, 9.5, 3.4, 2.4), (11.5, 9.0, 3.0, 2.2), (0.5, 30.5, 2.6, 2.6)):
        m |= oval(F, *s.p(dx, dy), rx * k * abs(s.sx), ry * k, 0, 0.18, 6, 0.6)
    return m


def _basilico(F, s, dx, dy, ang, size=1.0):
    k = s.k
    cx, cy = s.p(dx, dy)
    a = ang * s.sx
    m = oval(F, cx, cy, 4.2 * k * size, 2.1 * k * size, a)
    layer(F, m, [(None, "verde", 0.05)], blur=1.5 * k)
    r = math.radians(a)
    L = 3.4 * k * size
    line(F, [(cx - math.cos(r) * L, cy - math.sin(r) * L), (cx + math.cos(r) * L * 0.8, cy + math.sin(r) * L * 0.8)],
         1.0, P["verde"][1])


def _gamba(F, s, side, passo=0.0):
    k = s.k
    hip = s.p(side * 2.6, ALTO - 3.0)
    foot = (hip[0] + side * 1.5 * k * s.sx + passo * k, s.g - 1.2 * k)
    line(F, [hip, foot], max(1.0, 1.3 * k))
    scarpa = oval(F, foot[0] + side * 1.6 * k * s.sx, foot[1], 3.2 * k, 1.9 * k)
    layer(F, scarpa, [(None, "scarpa", 0.1)], blur=1.2 * k)


def _guanto(F, s, hx_, hy_, side, kind, ang):
    """Guanto bianco da cartone animato: polsino arrotolato, palmo gonfio, dita a salsicciotto separate da una
    linea morbida, pollice. ang = direzione dell'avambraccio (gradi)."""
    k = s.k
    r = math.radians(ang)
    ux, uy = math.cos(r), math.sin(r)          # lungo il braccio
    nx, ny = -uy, ux                           # di traverso
    # pollice dal lato "alto" dello schermo
    tside = -1.0 if ny > 0 else 1.0
    cx, cy = hx_ + ux * 3.2 * k, hy_ + uy * 3.2 * k
    palmo = oval(F, cx, cy, 3.3 * k, 3.0 * k, ang)
    layer(F, palmo, [(None, "guanto", 0.1)], blur=1.8 * k)
    if kind in ("aperta", "su"):
        for t in (-0.62, 0.0, 0.62):                       # tre dita aperte, una per strato
            fa = r + t
            a0 = (cx + math.cos(fa) * 1.8 * k, cy + math.sin(fa) * 1.8 * k)
            a1 = (cx + math.cos(fa) * 5.0 * k, cy + math.sin(fa) * 5.0 * k)
            layer(F, seg(F, [a0, a1], 2.5 * k), [(None, "guanto", 0.12)], blur=1.0 * k)
    elif kind == "indice":
        a0 = (cx + ux * 1.5 * k, cy + uy * 1.5 * k)
        a1 = (cx + ux * 6.2 * k, cy + uy * 6.2 * k)
        layer(F, seg(F, [a0, a1], 2.4 * k), [(None, "guanto", 0.12)], blur=1.0 * k)
    else:                                                  # pugno: due solchi tra le dita
        for t in (-0.9, 0.9):
            p0 = (cx + ux * 1.2 * k + nx * t * k, cy + uy * 1.2 * k + ny * t * k)
            p1 = (cx + ux * 3.0 * k + nx * t * k, cy + uy * 3.0 * k + ny * t * k)
            line(F, [p0, p1], 1.0, P["guanto"][1])
    th = (cx + nx * tside * 2.9 * k - ux * 0.4 * k, cy + ny * tside * 2.9 * k - uy * 0.4 * k)
    layer(F, oval(F, th[0], th[1], 1.5 * k, 1.9 * k, ang), [(None, "guanto", 0.12)], blur=1.0 * k)
    # polsino arrotolato: più largo del polso, con il solco del risvolto
    pc = (hx_ + ux * 0.6 * k, hy_ + uy * 0.6 * k)
    pol = oval(F, pc[0], pc[1], 1.5 * k, 3.3 * k, ang)
    layer(F, pol, [(None, "guanto", -0.02)], blur=1.0 * k)
    line(F, [(pc[0] + nx * 2.6 * k, pc[1] + ny * 2.6 * k), (pc[0] - nx * 2.6 * k, pc[1] - ny * 2.6 * k)], 1.0,
         P["guanto"][1])


def _braccio(F, s, side, pose):
    """side = lato dello schermo (-1 sinistra, +1 destra). Di 3/4 le spalle si stringono."""
    k, w = s.k, abs(s.sx)
    (ex, ey), (hx_, hy_), kind = POSE[pose][side]
    sh = (s.x + side * (LARGO * (1 - SPALLA / ALTO) - 1.0) * w * k, s.top + SPALLA * k)
    el = (sh[0] + ex * k, sh[1] + ey * k)
    ha = (sh[0] + hx_ * k, sh[1] + hy_ * k)
    line(F, bez([sh, el, ha], 10), max(1.0, 1.3 * k))
    ang = math.degrees(math.atan2(ha[1] - el[1], ha[0] - el[0]))
    _guanto(F, s, ha[0], ha[1], side, kind, ang)


def _off(s):
    """Di 3/4 la faccia e le spalle scivolano verso il lato in cui guarda."""
    return 0.0 if abs(s.sx) == 1 else math.copysign(2.0 * s.k, s.sx)


def _occhi_e_bocca(F, s, e, talk=None):
    k = s.k
    c = type("C", (), {})()
    c.D = dict(eta="bimbo", sesso="f")
    ex0 = 4.6
    ey = s.top + 15.5 * k
    for side, (bi, bo) in zip((-1, 1), e["br"]):
        ex = s.x + side * ex0 * k * abs(s.sx) + _off(s)
        NB.occhio(F, ex, ey, k, side, e["lid"], c)
        # sopracciglio: castano scuro, alzata interna/esterna
        ix, ox = ex - side * 2.4 * k, ex + side * 3.0 * k
        pts = bez([(ix, ey - (4.4 + bi) * k), (ex, ey - (5.6 + (bi + bo) / 2) * k), (ox, ey - (4.6 + bo) * k)], 8)
        flat(F, seg(F, pts, 1.3 * k), P["castano"][1])
    # guance rosate
    for side in (-1, 1):
        F.rgb[half(F, oval(F, s.x + side * 7.2 * k * abs(s.sx) + _off(s), ey + 4.4 * k, 1.9 * k, 1.0 * k))] = P["guance"]
    mx, my = s.x + _off(s), s.top + 22.5 * k
    b = e["bocca"] if talk is None else talk
    if isinstance(b, int):
        NB.bocca(F, mx, my - 1.0 * k, k, b, c)
    elif b == "sorriso":
        line(F, bez([(mx - 3.2 * k, my - 1.2 * k), (mx, my + 1.4 * k), (mx + 3.2 * k, my - 1.2 * k)], 10),
             max(1.0, 0.9 * k), P["bocca"][0])
    elif b == "furba":                                   # mezzo sorriso storto, sale a destra
        line(F, bez([(mx - 3.0 * k, my - 0.2 * k), (mx + 0.8 * k, my + 1.0 * k), (mx + 3.6 * k, my - 2.2 * k)], 10),
             max(1.0, 0.9 * k), P["bocca"][0])
        line(F, [(mx + 3.6 * k, my - 2.2 * k), (mx + 4.3 * k, my - 1.4 * k)], 1.0, P["bocca"][0])
    elif b == "o":
        m = oval(F, mx, my, 1.7 * k, 2.1 * k)
        F.rgb[m] = P["bocca"][1]
        F.rgb[NB._edge(m)] = P["ink"]
    elif b == "broncio":
        line(F, bez([(mx - 3.0 * k, my + 0.6 * k), (mx, my - 1.2 * k), (mx + 3.0 * k, my + 0.6 * k)], 10),
             max(1.0, 0.9 * k), P["bocca"][0])


def _ananas(F, s):
    k = s.k
    for dx, dy, a in ANANAS:
        cx, cy = s.p(dx, dy)
        w = 3.0 * k * abs(s.sx)
        pts = [(-w, -1.6 * k), (w, -1.6 * k), (w * 0.6, 1.8 * k), (-w * 0.6, 1.8 * k)]
        r = math.radians(a * s.sx)
        pts = [(cx + px * math.cos(r) - py * math.sin(r), cy + px * math.sin(r) + py * math.cos(r)) for px, py in pts]
        m = poly(F, pts) | oval(F, cx, cy, w * 0.85, 1.9 * k, a * s.sx)
        layer(F, m, [(None, "ananas", 0.1)], blur=1.4 * k)


def draw(F, x, g, k=1.0, expr="neutro", pose="riposo", vista="davanti", ananas=False, hover=0.0, talk=None, ombra=True):
    """Disegna Spicchio. vista: "davanti", "34", "34specchio", "dietro". Restituisce la geometria (S).
    ombra=False: niente ombra sotto i piedi (Spicchio che vola: l'ombra la mette chi lo disegna, a terra)."""
    e = EXPR[expr] if isinstance(expr, str) else expr
    sx = {"davanti": 1.0, "dietro": 1.0, "34": 0.74, "34specchio": -0.74}[vista]
    s = S(x, g, k, hover, sx)
    # ombra a terra
    if ombra:
        sh = oval(F, x, g, 9.0 * k, 2.0 * k)
        F.rgb[sh] = (F.rgb[sh].astype(np.float32) * 0.82).astype(np.uint8)
    # gambe (dietro alla fetta)
    for side in (-1, 1):
        _gamba(F, s, side)
    # spessore della fetta: si vede sotto (davanti) o di lato (3/4)
    ox = math.copysign(1.8 * k, -sx) if abs(sx) < 1 else 0.0
    spess = _fetta(F, s, ox, SPESSORE * k * (0.5 if ox else 1.0))
    if ox:
        spess |= np.roll(_crosta(F, s), int(round(ox)), axis=1)
    layer(F, spess, [(None, "impasto", -0.25)], blur=2 * k)
    corpo = _fetta(F, s)
    crosta = _crosta(F, s)
    if vista == "dietro":
        layer(F, corpo | crosta, [(None, "impasto"), (crosta, "crosta", 0.05)], blur=5 * k)
        for dx, dy in ((-6, 10), (5, 15), (-2, 22), (3, 29), (-9, 6), (10, 6)):   # macchie di cottura sotto
            F.rgb[half(F, oval(F, *s.p(dx, dy), 1.8 * k, 1.2 * k)) & corpo] = P["crosta"][0]
    else:
        moz = _mozzarella(F, s) & corpo & ~crosta
        layer(F, corpo | crosta, [(None, "pomodoro"), (moz, "mozzarella", 0.12), (crosta, "crosta", 0.05)], blur=5 * k)
        # bordo della mozzarella: linea morbida (non nera)
        F.rgb[NB._edge(moz) & ~NB._edge(corpo | crosta)] = P["mozzarella"][1]
    # leopardatura del cornicione (macchiette bruciate)
    for dx, dy in ((-13, 2.5), (-7, 0.4), (-1, -0.2), (6, 0.6), (12.5, 2.8), (3, 2.5)):
        F.rgb[disc(F, *s.p(dx, dy), 0.9 * k) & crosta] = BRUCIATO
    if vista != "dietro":
        _basilico(F, s, -9.0, 25.0, 30, 0.7)
        if ananas:
            _ananas(F, s)
        _occhi_e_bocca(F, s, e, talk)
    # ciuffo di basilico sul cornicione (si vede anche da dietro)
    _basilico(F, s, 3.5, -1.5, -35, 1.0)
    _basilico(F, s, 7.5, -0.5, 20, 0.8)
    for side in (-1, 1):
        _braccio(F, s, side, pose)
    return s


# ---------------------------------------------------------------------------
# FOGLIO DEL PERSONAGGIO
# ---------------------------------------------------------------------------
def sheet(path="output/spicchio/01_foglio_spicchio.png", S_=3, k=2.0):
    from pathlib import Path
    from PIL import Image
    from characters import alex as A
    from characters import alex_anim as AA
    from characters.base import lupo_base_v2 as B
    from engine.gfx import draw as D

    CW, CH, TOP = 100, 128, 16
    righe = [
        [("NEUTRO", dict()), ("FURBA", dict(expr="furba", pose="provoca")),
         ("SORPRESA", dict(expr="sorpresa", pose="aperte")), ("OFFESA", dict(expr="offesa", pose="fianchi")),
         ("PARLA", dict(expr="parla", pose="indica"))],
        [("CON ANANAS", dict(expr="furba", pose="provoca", ananas=True)),
         ("RIDE", dict(expr="ride", pose="aperte", ananas=True)),
         ("3/4", dict(vista="34", pose="saluto")), ("3/4 ALTRO LATO", dict(vista="34specchio", expr="furba")),
         ("DIETRO", dict(vista="dietro"))],
    ]
    cols = 5
    W = cols * CW
    rows_img = []
    for riga in righe:
        F = Fig(W, CH)
        g = CH - 18
        for i, (_, kw) in enumerate(riga):
            draw(F, i * CW + CW / 2, g, k, **kw)
        rows_img.append(F.rgb.copy())
    # scala accanto ad Alex: Alex alla misura standard è alto 160 px x k = 2,04 m; Spicchio 1 m = 50 px a k=1
    kA = 1.0
    kS = 160 * kA / 2.04 * METRI / H_TOT
    SC_H = 190
    PAL = B.palette("notte", eyes="verde")
    FA = B.Fig(W, SC_H, PAL, bg=NB.BG)
    gA = SC_H - 12
    A.draw(FA, W * 0.40, gA, kA, "34", posa=AA.posa("34", 0, kA), expr=AA.espressione(0))
    FS = Fig(W, SC_H)
    FS.rgb[:] = FA.rgb
    draw(FS, W * 0.63, gA, kS, expr="furba", pose="provoca", vista="34specchio", ananas=True)
    img = np.concatenate([np.full((TOP, W, 3), hx(NB.BG), np.uint8)] + rows_img + [FS.rgb], axis=0)
    big = np.array(Image.fromarray(img).resize((img.shape[1] * S_, img.shape[0] * S_), Image.NEAREST))
    br, cr = hx("#4a2414"), hx("#fbf2dc")
    D.text(big, big.shape[1] // 2, 10, "SPICCHIO - FOGLIO DEL PERSONAGGIO (PROVA)", cr, scale=3, align="center", outline=br)
    for r, riga in enumerate(righe):
        for i, (nome, _) in enumerate(riga):
            D.text(big, (i * CW + CW // 2) * S_, (TOP + r * CH + CH - 13) * S_, nome, cr, scale=2, align="center", outline=br)
    D.text(big, big.shape[1] // 2, (TOP + 2 * CH + 6) * S_, "SCALA: ALEX 2,04 M - SPICCHIO 1,3 M", cr, scale=2, align="center",
           outline=br)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(big).save(path)
    print(" ", path, big.shape[1], "x", big.shape[0])
    return path


if __name__ == "__main__":
    sheet()
