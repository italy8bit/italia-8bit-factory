"""NPC DEL MONDO: 6 abitanti (bimbo, bimba, uomo, donna, nonno, nonna) in 2.5D, come Alex Donghi.

Nascono dalla base piatta `characters/npc_base.py` (proporzioni, volto vivo, animazione, pittura): qui ci sono
solo i loro DATI, VESTITI e CAPELLI. Niente arti: testa, collo e busto a uovo che fluttua sopra l'ombra.
- Palpebre come Alex (socchiuso, chiuso, chiuso, socchiuso), ognuno sfasato; bocca 0 chiusa + 3 aperture.
- Fluttuazione: chiavi sulle battute (120 BPM), ease in/out, pixel interi, pose a due (vedi npc_base).

Uso:
    from characters import npc
    npc.draw(F, "nonna", x=40, g=112, k=1.5, vista="davanti", lid=npc.palpebra(f, "nonna"), talk=2,
             hover=npc.fluttua(f, "nonna"))
    python3 -m characters.npc        -> output/npc/01_npc_sheet.png (foglio fronte/retro + volti)
"""
from __future__ import annotations

import math

import numpy as np

from characters.npc_base import (BG, C, ETA, FPB, LOOP_CIGLIA, LOOP_FLUTTUA, P, Fig, _edge, bez, bocca_da_volume,
                                 collo_e_testa, disc, flat, half, inflate, layer, line, dot, ombra, oval, poly, seg,
                                 tones, volto)
from characters import npc_base as NB
from engine.px import hx

NPC = {
    # nome: età, sesso, pelle, capelli, fase (battute) per non sbattere le palpebre / fluttuare tutti insieme
    "bimbo": dict(eta="bimbo", sesso="m", pelle="pelle", capelli="castano", fase=0.0),
    "bimba": dict(eta="bimbo", sesso="f", pelle="pelle", capelli="ramato", fase=2.5),
    "uomo":  dict(eta="adulto", sesso="m", pelle="pelle2", capelli="nero", fase=1.0, labbra="lingua"),
    "donna": dict(eta="adulto", sesso="f", pelle="pelle2", capelli="nero", fase=3.5),
    "nonno": dict(eta="anziano", sesso="m", pelle="pelle", capelli="grigio", fase=5.0, rughe="guance", bocca_giu=1.2),
    "nonna": dict(eta="anziano", sesso="f", pelle="pelle", capelli="grigio", fase=6.5, rughe="occhi"),
}
ORDINE = ("bimbo", "bimba", "uomo", "donna", "nonno", "nonna")
for _n, _d in NPC.items():
    NB.FASI[_n] = _d["fase"]
    NB.ETA_DI[_n] = _d["eta"]
fluttua, palpebra = NB.fluttua, NB.palpebra

# ---------------------------------------------------------------------------
# I 6 PERSONAGGI: vestiti (busto) e capelli. Ognuno restituisce le maschere per davanti e dietro.
# ---------------------------------------------------------------------------
def _righe(F, top, k, n, h=3.0):
    """Indice della riga orizzontale (0..n-1) per ogni pixel."""
    return (((F.Y - top) / (h * k)).astype(int) % n)


def _pois(F, x0, y0, k, passo=4.0, r=0.9, sfasa=True):
    gx = (F.X - x0) / (passo * k)
    gy = (F.Y - y0) / (passo * k)
    row = np.floor(gy)
    gx = gx + (0.5 * (row % 2) if sfasa else 0)
    dx = (gx - np.floor(gx) - 0.5) * passo * k
    dy = (gy - row - 0.5) * passo * k
    return dx * dx + dy * dy <= (r * k) ** 2


def _fiori(F, x0, y0, k, passo=7.0):
    """Fiorellini: centro + 4 petali in croce, foglioline verdi accanto."""
    gx = (F.X - x0) / (passo * k)
    gy = (F.Y - y0) / (passo * k)
    row = np.floor(gy)
    gx = gx + 0.5 * (row % 2)
    dx = (gx - np.floor(gx) - 0.5) * passo * k
    dy = (gy - row - 0.5) * passo * k
    r = 1.2 * k
    pet = ((np.abs(dx) <= r * 1.4) & (np.abs(dy) <= r * 0.5)) | ((np.abs(dy) <= r * 1.4) & (np.abs(dx) <= r * 0.5))
    cen = (np.abs(dx) <= 0.5) & (np.abs(dy) <= 0.5)
    leaf = (np.abs(dx - 2.4 * k) <= 0.9 * k) & (np.abs(dy - 1.6 * k) <= 0.6 * k)
    return pet & ~cen, cen, leaf


def vesti(F, c):
    """Busto dipinto con i suoi materiali e i dettagli."""
    x, k, top, E = c.x, c.k, c.top, c.E
    kx, ky = c.ux, c.uy                            # i vestiti sono disegnati sulle misure VESTI_REF
    body = c.corpo()
    d = c.dietro
    n = c.nome
    mats = []
    if n == "bimbo":                               # maglietta a righe blu, crema, arancio, crema, rosso
        r = _righe(F, top, k, 5, 2.6)
        mats = [(None, "blu"), (r == 1, "crema"), (r == 2, "arancio"), (r == 3, "crema"), (r == 4, "rosso")]
        layer(F, body, mats, blur=5 * k)
        if not d:
            col = oval(F, x, top - 0.2 * ky, 5.6 * k, 3.6 * k) & body
            layer(F, col, [(None, "blu", -0.15)], blur=2 * k)
            layer(F, oval(F, x, top - 0.8 * ky, 4.4 * k, 2.6 * k) & body, [(None, c.pelle, -0.2)], blur=2 * k)
    elif n == "bimba":                             # vestitino crema a fiori rossi, spalline
        pet, cen, leaf = _fiori(F, x, top, k, 6.5)
        mats = [(None, "crema"), (leaf, "verde"), (pet, "rosso"), (cen, "oro", 0.2)]
        layer(F, body, mats, blur=5 * k)
        if not d:
            sk = oval(F, x, top + 0.5 * ky, 9.5 * k, 4.6 * k) & body & (F.Y < top + 3.0 * ky)
            sk &= ~(np.abs(np.abs(F.X - x) - 7.2 * k) < 1.6 * k)
            layer(F, sk, [(None, c.pelle)], blur=3 * k, bias=0.05)
        else:
            for s in (-1, 1):                      # nastri incrociati dietro
                line(F, [(x + s * 7 * kx, top + 1 * ky), (x - s * 4 * kx, top + 9 * ky)], 1.4 * k, P["rosso"][2])
    elif n == "uomo":                              # camicia-giacca oliva aperta su maglietta nera
        layer(F, body, [(None, "oliva")], blur=6 * k)
        if not d:
            tee = poly(F, [(x - 5 * kx, top - 2 * ky), (x + 5 * kx, top - 2 * ky), (x + 7 * kx, c.base), (x - 7 * kx, c.base)]) & body
            layer(F, tee, [(None, "nero", 0.1)], blur=3 * k)
            for s in (-1, 1):
                lap = poly(F, [(x + s * 5 * kx, top - 1 * ky), (x + s * 10 * kx, top + 1 * ky), (x + s * 6.5 * kx, top + 10 * ky)]) & body
                layer(F, lap, [(None, "oliva", 0.1)], blur=2 * k)
                pk = (np.abs(F.X - (x + s * 12 * kx)) <= 3.5 * k) & (F.Y >= top + 9 * ky) & (F.Y <= top + 15 * ky) & body
                layer(F, pk, [(None, "oliva", -0.05)], blur=2 * k)
                line(F, [(x + s * 8.5 * kx, top + 11 * ky), (x + s * 15.5 * kx, top + 11 * ky)], 1.0, P["oliva"][0])
                dot(F, x + s * 12 * kx, top + 12.5 * ky, P["oro"][2], 1)
        else:
            layer(F, oval(F, x, top - 0.5 * ky, 8 * k, 3 * k) & body, [(None, "oliva", 0.1)], blur=2 * k)
            line(F, [(x, top + 3 * ky), (x, c.base - 2 * ky)], 1.0, P["oliva"][1])
            line(F, [(x - 14 * kx, top + 8 * ky), (x + 14 * kx, top + 8 * ky)], 1.0, P["oliva"][1])
    elif n == "donna":                             # camicetta blu a pois bianchi con volant sulle spalle
        dots = _pois(F, x, top, k, 3.8, 0.8)
        layer(F, body, [(None, "navy"), (dots, "bianco", 0.4)], blur=6 * k)
        sk = oval(F, x, top - 1.0 * ky, 13.5 * k, 5.0 * k) & body
        if not d:                                  # scollo a cuore
            sk |= poly(F, [(x - 7 * kx, top), (x + 7 * kx, top), (x + 2 * kx, top + 6 * ky), (x, top + 4.5 * ky),
                           (x - 2 * kx, top + 6 * ky)]) & body
        layer(F, sk, [(None, c.pelle)], blur=4 * k, bias=0.05)
        if not d:
            line(F, [(x - 2.0 * kx, top + 1.5 * ky), (x - 0.6 * kx, top + 3.5 * ky)], 1.0, P[c.pelle][1])
        for s in (-1, 1):                          # volant: ovali a smerlo sopra le spalle
            vol = oval(F, x + s * 15 * kx, top + 3.2 * ky, 7.6 * k, 4.4 * k, ang=s * 18, zig=0.18, nz=11)
            layer(F, vol, [(None, "navy", 0.1), (_pois(F, x, top, k, 3.8, 0.8), "bianco", 0.5)], blur=3 * k)
    elif n == "nonno":                             # giacca a quadri, gilet arancio, camicia e cravatta
        q1 = (((F.X - x) / k) % 7 < 1.0) | (((F.Y - top) / k) % 7 < 1.0)
        q2 = (((F.X - x) / k + 3.5) % 7 < 1.0) | (((F.Y - top) / k + 3.5) % 7 < 1.0)
        layer(F, body, [(None, "marrone"), (q2, "oliva", 0.1), (q1, "arancio", -0.15)], blur=6 * k)
        if not d:
            vest = poly(F, [(x - 6.5 * kx, top - 1 * ky), (x + 6.5 * kx, top - 1 * ky), (x + 8 * kx, c.base), (x - 8 * kx, c.base)]) & body
            layer(F, vest, [(None, "arancio", -0.05)], blur=3 * k)
            shirt = poly(F, [(x - 5 * kx, top - 1.5 * ky), (x + 5 * kx, top - 1.5 * ky), (x, top + 9 * ky)]) & body
            layer(F, shirt, [(None, "bianco")], blur=2 * k)
            tie = poly(F, [(x - 1.4 * kx, top + 0.8 * ky), (x + 1.4 * kx, top + 0.8 * ky), (x + 2 * kx, top + 9 * ky),
                           (x, top + 11 * ky), (x - 2 * kx, top + 9 * ky)])
            layer(F, tie, [(None, "navy", 0.1), (_pois(F, x, top, k, 2.6, 0.5, False), "rosso", 0.3)], blur=1.5 * k)
            for s in (-1, 1):
                lap = poly(F, [(x + s * 5.5 * kx, top - 1 * ky), (x + s * 11 * kx, top + 1 * ky), (x + s * 8.2 * kx, top + 14 * ky)]) & body
                layer(F, lap, [(None, "marrone", 0.15), (q1 & lap, "arancio", -0.1)], blur=2 * k)
                dot(F, x + s * 8.6 * kx, top + 20 * ky, P["oro"][3], 1)
        else:
            layer(F, oval(F, x, top - 0.5 * ky, 8 * k, 3 * k) & body, [(None, "marrone", 0.15)], blur=2 * k)
            line(F, [(x, top + 4 * ky), (x, c.base - 1 * ky)], 1.0, P["marrone"][0])
    elif n == "nonna":                             # vestito blu a fiorellini bianchi + grembiule crema
        pet, cen, leaf = _fiori(F, x, top, k, 6.0)
        layer(F, body, [(None, "blu"), (pet, "bianco", 0.3), (cen, "oro", 0.3)], blur=6 * k)
        if not d:
            layer(F, poly(F, [(x - 5 * kx, top - 1.5 * ky), (x + 5 * kx, top - 1.5 * ky), (x, top + 4 * ky)]) & body,
                  [(None, c.pelle)], blur=2 * k)
            bib = (np.abs(F.X - x) <= 8.5 * k) & (F.Y >= top + 4 * ky) & body
            skirt = oval(F, x, c.base - 6 * ky, 15 * k, 13 * k) & body & (F.Y >= top + 13 * ky)
            apron = bib | skirt
            layer(F, apron, [(None, "crema")], blur=4 * k)
            for s in (-1, 1):
                line(F, [(x + s * 8 * kx, top + 4.5 * ky), (x + s * 11 * kx, top - 0.5 * ky)], 1.4 * k, P["crema"][2])
            line(F, [(x - 14 * kx, top + 13 * ky), (x + 14 * kx, top + 13 * ky)], 1.0, P["crema"][1])
            hem = apron & (F.Y >= c.base - 3 * ky) & (((F.xi // max(1, int(2 * k))) % 2) == 0)
            F.rgb[hem & ~_edge(apron)] = P["crema"][4]
        else:
            for s in (-1, 1):                      # bretelle incrociate e fiocco in vita
                line(F, [(x + s * 9 * kx, top), (x - s * 6 * kx, top + 13 * ky)], 1.4 * k, P["crema"][2])
            line(F, [(x - 19 * kx, top + 13 * ky), (x + 19 * kx, top + 13 * ky)], 1.6 * k, P["crema"][2])
            for s in (-1, 1):
                lp = oval(F, x + s * 4 * kx, top + 12.5 * ky, 3.6 * k, 2.4 * k, ang=s * 12)
                layer(F, lp, [(None, "crema", 0.1)], blur=2 * k)
                tail = poly(F, [(x + s * 0.6 * kx, top + 13 * ky), (x + s * 3.5 * kx, top + 21 * ky), (x + s * 1.2 * kx, top + 21 * ky)])
                layer(F, tail, [(None, "crema")], blur=2 * k)
            layer(F, disc(F, x, top + 13 * ky, 1.6 * k), [(None, "crema", -0.1)], blur=1 * k)



def orecchini(F, c, cerchio=False):
    x, hy, k = c.x, c.hy, c.k
    for s in (-1, 1):
        ox, oy = x + s * (c.hrx - 0.3 * k), hy + 7.6 * k
        if cerchio:
            ring = disc(F, ox, oy + 1.4 * k, 2.2 * k) & ~disc(F, ox, oy + 1.4 * k, 1.1 * k)
            layer(F, ring, [(None, "oro", 0.15)], blur=1 * k)
        else:
            layer(F, disc(F, ox, oy, 1.5 * k), [(None, "oro", 0.2)], blur=1 * k)


def _riccioli(F, cx, cy, rx, ry, k, a0, a1, r=4.6, n=9):
    """Unione di dischi lungo un arco (chioma riccia), più l'interno."""
    m = oval(F, cx, cy, rx, ry)
    ds = []
    for a in np.linspace(math.radians(a0), math.radians(a1), n):
        px_, py_ = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        m |= disc(F, px_, py_, r * k)
        ds.append((px_, py_))
    return m, ds


def _ombre_ricci(F, ds, k, r):
    """Mezzaluna scura in basso a destra di ogni riccio: si legge il ricciolo."""
    out = np.zeros(F.X.shape, bool)
    for (a, b) in ds:
        out |= disc(F, a, b, r * k) & ~disc(F, a - 1.2 * k, b - 1.2 * k, r * k)
    return out


def capelli(F, c, fase):
    """fase = "dietro" (sotto la testa) oppure "davanti" (sopra la faccia)."""
    x, hy, k, d = c.x, c.hy, c.k, c.dietro
    hrx, hry = c.hrx, c.hry
    n, cap = c.nome, c.cap
    head = c.testa()
    if n == "bimbo":
        if fase == "dietro":
            return
        zig = hy - 7.5 * k + 2.6 * k * np.abs(((F.X - x) / (5 * k)) % 1.0 - 0.5) * 2
        if d:
            zig = hy + 9 * k + 2.4 * k * np.abs(((F.X - x) / (4 * k)) % 1.0 - 0.5) * 2
        m = (oval(F, x, hy - 2.5 * k, hrx + 1.4 * k, hry + 0.5 * k) & (F.Y < zig)) | \
            (oval(F, x, hy - 4 * k, hrx + 2.0 * k, hry - 3 * k, zig=0.35, nz=13, phase=0.3) & (F.Y < hy + (8 if d else -2) * k))
        fs = c.E["hry"] / 15.0                     # ciuffi disegnati su una testa alta 15
        for ax, ay, w in ((-5, -17.5, 4), (1, -19, 4.5), (7, -17, 4), (-11, -13.5, 3.5), (12, -12.5, 3.5)):
            m |= poly(F, [(x + (ax - w) * fs * k, hy - 11 * fs * k), (x + ax * fs * k, hy + ay * fs * k),
                          (x + (ax + w) * fs * k, hy - 10 * fs * k)])
        layer(F, m, [(None, cap)], blur=4 * k)
    elif n == "bimba":
        if fase == "dietro":                       # codini ai lati
            for s in (-1, 1):
                pt = oval(F, x + s * (hrx + 3.5 * k), hy + 5 * k, 6 * k, 10 * k, ang=-s * 12, zig=0.3, nz=10)
                layer(F, pt, [(None, cap)], blur=3 * k)
            return
        if d:
            m = oval(F, x, hy - 1 * k, hrx + 1.2 * k, hry + 0.5 * k) & (F.Y < hy + 10 * k)
            layer(F, m, [(None, cap)], blur=4 * k)
            line(F, [(x, hy - hry), (x, hy + 2 * k)], 1.0, P[cap][1])
        else:
            m = oval(F, x, hy - 2 * k, hrx + 1.2 * k, hry) & ((F.Y < hy - 7 * k) | (np.abs(F.X - x) > hrx - 2.6 * k))
            m &= F.Y < hy + 6 * k
            m |= oval(F, x - 4 * k, hy - 8.5 * k, 6.5 * k, 2.8 * k, ang=12) | oval(F, x + 5 * k, hy - 8.5 * k, 6 * k, 2.6 * k, ang=-14)
            layer(F, m, [(None, cap)], blur=4 * k)
            line(F, [(x + 1 * k, hy - hry - 0.5 * k), (x + 0.5 * k, hy - 9 * k)], 1.0, P[cap][1])
        for s in (-1, 1):                          # fiocchi rossi
            bx, by = x + s * (hrx - 0.5 * k), hy - 9 * k
            bow = poly(F, [(bx, by), (bx - 4 * k, by - 3 * k), (bx - 4 * k, by + 3 * k)]) | \
                poly(F, [(bx, by), (bx + 4 * k, by - 3 * k), (bx + 4 * k, by + 3 * k)])
            layer(F, bow, [(None, "rosso")], blur=2 * k)
            layer(F, disc(F, bx, by, 1.3 * k), [(None, "rosso", -0.15)], blur=1 * k)
    elif n == "uomo":
        if fase == "dietro":
            m, ds = _riccioli(F, x, hy - 3 * k, hrx + 0.5 * k, hry - 2 * k, k, -200, 20, 4.6, 11)
            m &= F.Y < hy + (12 if d else 5) * k
            layer(F, m, [(None, cap), (_ombre_ricci(F, ds, k, 4.6) & m, cap, -0.25)], blur=4 * k)
            return
        if d:
            m, ds = _riccioli(F, x, hy, hrx - 1 * k, hry - 4 * k, k, -190, 10, 4.2, 12)
            m &= F.Y < hy + 11 * k
            layer(F, m, [(None, cap), (_ombre_ricci(F, ds, k, 4.2) & m, cap, -0.25)], blur=4 * k)
            return
        # ciuffo riccio sulla fronte
        ds = [(x + a * k, hy + b * k) for a, b in ((-9, -9), (-4, -11), (1, -11.5), (6, -10.5), (10.5, -8))]
        m = oval(F, x, hy - 9.5 * k, hrx, 5 * k)
        for a, b in ds:
            m |= disc(F, a, b, 3.6 * k)
        layer(F, m, [(None, cap), (_ombre_ricci(F, ds, k, 3.6) & m, cap, -0.25)], blur=3 * k)
    elif n == "donna":
        if fase == "dietro":
            # chignon basso dietro a destra
            layer(F, oval(F, x + 12 * k, hy + 3 * k, 7 * k, 6.5 * k, zig=0.12, nz=8), [(None, cap)], blur=3 * k)
            return
        if d:
            m = oval(F, x, hy - 1 * k, hrx + 1.2 * k, hry + 0.5 * k) & (F.Y < hy + 10 * k)
            layer(F, m, [(None, cap)], blur=4 * k)
            for i in range(3):                     # ciocche raccolte verso il chignon
                line(F, bez([(x - 9 * k + i * 4 * k, hy - 11 * k), (x - 4 * k + i * 4 * k, hy - 2 * k),
                             (x + 8 * k, hy + 3 * k)], 8), 1.0, P[cap][1])
            layer(F, oval(F, x + 6 * k, hy + 6 * k, 7 * k, 6.5 * k, zig=0.12, nz=8), [(None, cap)], blur=3 * k)
            line(F, bez([(x + 2 * k, hy + 5 * k), (x + 6 * k, hy + 2 * k), (x + 10 * k, hy + 6 * k)], 8), 1.0, P[cap][1])
            return
        side = (F.Y < hy - 7 * k) | ((np.abs(F.X - x) > hrx - 2.8 * k) & (F.Y < hy + 4 * k))
        m = oval(F, x, hy - 2 * k, hrx + 1.4 * k, hry + 0.5 * k) & side
        m |= oval(F, x - 5.5 * k, hy - 9.5 * k, 8 * k, 3.4 * k, ang=22) | oval(F, x + 6 * k, hy - 10 * k, 7 * k, 2.6 * k, ang=-10)
        layer(F, m, [(None, cap)], blur=4 * k)
        line(F, [(x - 2 * k, hy - hry - 0.5 * k), (x - 3 * k, hy - 11 * k)], 1.0, P[cap][1])
        # ricciolo libero sulla tempia sinistra
        ric = seg(F, bez([(x - hrx + 1 * k, hy - 2 * k), (x - hrx - 2.5 * k, hy + 4 * k), (x - hrx + 1 * k, hy + 8 * k),
                          (x - hrx - 2 * k, hy + 12 * k)], 12), 1.8 * k)
        layer(F, ric, [(None, cap, 0.1)], blur=1 * k)
    elif n == "nonno":
        if fase == "dietro":
            return
        # capelli grigi ai lati / sulla nuca
        if d:
            zz = hy + 6 * k + 2.2 * k * np.abs(((F.X - x) / (3 * k)) % 1.0 - 0.5) * 2
            m = oval(F, x, hy + 1 * k, hrx + 0.8 * k, hry - 1 * k) & (F.Y > hy - 5 * k) & (F.Y < zz)
            wave = (((F.X - x) / k) % 3 < 1.0) & m
            layer(F, m, [(None, "grigio", -0.2), (wave, "grigio", -0.4)], blur=3 * k)
        else:
            for s in (-1, 1):
                t = oval(F, x + s * (hrx - 1.5 * k), hy - 1.5 * k, 3.4 * k, 5 * k, zig=0.35, nz=7)
                layer(F, t, [(None, "grigio")], blur=2 * k)
            # baffi grigi grandi
            for s in (-1, 1):
                b = oval(F, x + s * 3.0 * k, hy + 8.2 * k, 4.2 * k, 2.2 * k, ang=-s * 14)
                layer(F, b, [(None, "grigio", 0.05)], blur=2 * k)
        # cappello di paglia con nastro nero
        cr = poly(F, [(x - 12 * k, hy - 7 * k), (x - 10 * k, hy - 19 * k), (x - 3 * k, hy - 22 * k),
                      (x + 4 * k, hy - 22 * k), (x + 10 * k, hy - 19 * k), (x + 12 * k, hy - 7 * k)])
        brim = oval(F, x, hy - 7.5 * k, hrx + 9 * k, 4.2 * k)
        layer(F, brim, [(None, "paglia", -0.05)], blur=3 * k)
        band = cr & (F.Y > hy - 13 * k) & (F.Y < hy - 8.5 * k)
        layer(F, cr, [(None, "paglia"), (band, "scuro", 0.1)], blur=4 * k)
        line(F, [(x - 2 * k, hy - 21.5 * k), (x + 1 * k, hy - 18 * k)], 1.0, P["paglia"][1])
    elif n == "nonna":
        if fase == "dietro":
            return
        top_bun = oval(F, x, hy - hry - 2.5 * k, 8.5 * k, 6 * k, zig=0.12, nz=10)
        if d:
            m = oval(F, x, hy - 1 * k, hrx + 1.2 * k, hry + 0.5 * k) & (F.Y < hy + 9 * k)
        else:
            m = oval(F, x, hy - 2 * k, hrx + 1.4 * k, hry + 0.5 * k) & ((F.Y < hy - 6.5 * k) | (np.abs(F.X - x) > hrx - 2.6 * k))
            m &= F.Y < hy + 4 * k
            m |= oval(F, x - 5 * k, hy - 9 * k, 7.5 * k, 3.2 * k, ang=14) | oval(F, x + 5 * k, hy - 9 * k, 7.5 * k, 3.2 * k, ang=-14)
        wave = (((F.X - x) / k + 1.5 * np.sin((F.Y - hy) / (2 * k))) % 4 < 1.0) & m
        layer(F, m, [(None, "grigio"), (wave, "grigio", -0.18)], blur=4 * k)
        layer(F, top_bun, [(None, "grigio", 0.05)], blur=3 * k)
        line(F, bez([(x - 5 * k, hy - hry - 2 * k), (x, hy - hry - 6 * k), (x + 5 * k, hy - hry - 2.5 * k)], 8), 1.0,
             P["grigio"][1])
        line(F, bez([(x - 3 * k, hy - hry), (x + 1 * k, hy - hry - 3.5 * k), (x + 4 * k, hy - hry - 0.5 * k)], 8), 1.0,
             P["grigio"][1])


def barba(F, c):
    """Uomo: barba corta piena sul mento, rada (retino 50%) sulle guance, baffi sottili."""
    x, hy, k = c.x, c.hy, c.k
    head = c.testa()
    full = head & (F.Y > hy + 10.5 * k) | (head & (F.Y > hy + 7 * k) & (np.abs(F.X - x) > c.hrx - 3.5 * k))
    rada = head & (F.Y > hy + 6.5 * k) & ~full
    must = oval(F, x, hy + 8.4 * k, 4.4 * k, 1.1 * k)
    v = inflate(head, 6 * k) - 0.05
    col = tones(F, P[c.cap], v)
    for m in (full, half(F, rada), must):
        F.rgb[m] = col[m]
    F.rgb[(full | must) & _edge(head)] = P["ink"]



# ---------------------------------------------------------------------------
# DISEGNO COMPLETO
# ---------------------------------------------------------------------------
def draw(F, nome, x, g, k=1.0, vista="davanti", lid=0.0, talk=0, hover=0.0):
    """Disegna l'NPC `nome` centrato in x, ombra a terra in g. vista: "davanti" | "dietro".
    lid: palpebra 0..1 (1 = chiusa); talk: 0 chiusa, 1-3 aperture; hover: pixel sopra la quota di riposo."""
    c = C(F, NPC[nome], x, g, k, vista, hover, nome)
    ombra(F, x, g, k, hover, c)
    if c.dietro:
        if nome == "bimba":
            capelli(F, c, "dietro")
        collo_e_testa(F, c, lambda: vesti(F, c))
        capelli(F, c, "davanti")
        if nome == "donna":
            orecchini(F, c, cerchio=True)
        return c
    capelli(F, c, "dietro") if nome != "bimba" else None
    collo_e_testa(F, c, lambda: vesti(F, c))
    if nome == "bimba":
        capelli(F, c, "dietro")
    if nome == "uomo":
        barba(F, c)
    volto(F, c, lid, talk)
    capelli(F, c, "davanti")
    if nome == "donna":
        orecchini(F, c, cerchio=True)
    if nome in ("nonna", "bimba"):
        orecchini(F, c)
    return c


# ---------------------------------------------------------------------------
# FOGLIO
# ---------------------------------------------------------------------------
TITOLI = {"bimbo": "BIMBO", "bimba": "BIMBA", "uomo": "UOMO", "donna": "DONNA", "nonno": "NONNO", "nonna": "NONNA"}


def figura(nome, vista="davanti", k=1.5, lid=0.0, talk=0, hover=0.0, w=84, h=124):
    F = Fig(w, h)
    draw(F, nome, w / 2, h - 8, k, vista, lid, talk, hover)
    return F.rgb


def volto_crop(nome, k=1.5, lid=0.0, talk=0, w=56, h=52):
    F = Fig(84, 124)
    c = draw(F, nome, 42, 116, k, "davanti", lid, talk)
    cy = int(round(c.hy + 1 * k))
    y0 = max(0, cy - h // 2)
    return F.rgb[y0:y0 + h, 42 - w // 2:42 + w // 2]


def sheet(path="output/npc/01_npc_sheet.png", S=3):
    from pathlib import Path
    from PIL import Image
    from engine.gfx import draw as D
    k = 1.5
    CW, CH = 84, 124
    pad = 6
    # parte alta: 2 righe x 3 personaggi, ognuno davanti + dietro
    W = 3 * (2 * CW + pad) + pad
    blocks = []
    for r in range(2):
        row = np.zeros((CH + 14, W, 3), np.uint8)
        row[:] = hx(BG)
        for i in range(3):
            nome = ORDINE[r * 3 + i]
            x0 = pad + i * (2 * CW + pad)
            row[14:, x0:x0 + CW] = figura(nome, "davanti", k)
            row[14:, x0 + CW:x0 + 2 * CW] = figura(nome, "dietro", k)
        blocks.append(row)
    # parte bassa: volti vivi (bocca 0-3 e palpebre)
    FW, FH = 56, 52
    cols = [("CHIUSA", 0, 0.0), ("1", 1, 0.0), ("2", 2, 0.0), ("3", 3, 0.0), ("SOCCH.", 0, 0.55), ("CHIUSI", 0, 1.0)]
    faces = []
    half_w = (W - 3 * pad) // 2
    fw = half_w // len(cols)
    for r in range(3):
        row = np.zeros((FH + 4, W, 3), np.uint8)
        row[:] = hx(BG)
        for j in range(2):
            nome = ORDINE[r * 2 + j]
            x0 = pad + j * (half_w + pad)
            for ci, (_, t, l) in enumerate(cols):
                cr = volto_crop(nome, k, l, t, fw - 2, FH)
                row[2:2 + cr.shape[0], x0 + ci * fw + 1:x0 + ci * fw + 1 + cr.shape[1]] = cr
        faces.append(row)
    sep = np.zeros((34, W, 3), np.uint8)
    sep[:] = hx(BG)
    top = np.zeros((20, W, 3), np.uint8)
    top[:] = hx(BG)
    img = np.concatenate([top] + blocks + [sep] + faces + [np.full((6, W, 3), hx(BG), np.uint8)], axis=0)
    big = np.array(Image.fromarray(img).resize((img.shape[1] * S, img.shape[0] * S), Image.NEAREST))
    brown, cream = hx("#4a2414"), hx("#fbf2dc")
    D.text(big, big.shape[1] // 2, 14, "NPC DEL MONDO - DAVANTI E DIETRO", cream, scale=4, align="center", outline=brown)
    y = 20
    for r in range(2):
        for i in range(3):
            nome = ORDINE[r * 3 + i]
            x0 = (pad + i * (2 * CW + pad)) * S
            D.text(big, x0 + CW * S, (y + 2) * S, TITOLI[nome], cream, scale=3, align="center", outline=brown)
        y += CH + 14
    D.text(big, big.shape[1] // 2, (y + 6) * S, "VOLTI VIVI: BOCCA 0-1-2-3, PALPEBRE", cream, scale=3, align="center",
           outline=brown)
    y += 22
    for j in range(2):
        x0 = pad + j * (half_w + pad)
        for ci, (lab, _, _) in enumerate(cols):
            D.text(big, (x0 + ci * fw + fw // 2) * S, (y + 1) * S, lab, cream, scale=2, align="center", outline=brown)
    y += 12
    for r in range(3):
        for j in range(2):
            nome = ORDINE[r * 2 + j]
            x0 = pad + j * (half_w + pad)
            D.text(big, x0 * S + 4, (y + 2) * S + 2, TITOLI[nome], cream, scale=2, outline=brown)
        y += FH + 4
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(big).save(path)
    print(" ", path, big.shape[1], "x", big.shape[0])
    return path


if __name__ == "__main__":
    sheet()
