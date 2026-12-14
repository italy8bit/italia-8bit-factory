"""NPC: IL PARCHEGGIATORE ABUSIVO (PROVA, 15/12/2026, video "The history of pizza", scena 1889).

NPC classico come gli altri 6 (Giulio 15/12: "va bene come npc classico senza mani e gambe, molto semplice"):
nasce da `characters/npc_base.py` (stesse proporzioni da adulto, volto vivo, fluttuazione), qui ci sono solo i suoi
vestiti. Uomo adulto: coppola grigia, baffi neri folti, gilet scuro su camicia bianca a maniche arrotolate (Ottocento
napoletano, ma si capisce subito chi è), fazzoletto rosso al collo, un fischietto sul petto.

    from characters import npc_parcheggiatore as PA
    PA.draw(F, x, g, k=1.5, lid=..., talk=..., hover=...)
    python3 -m characters.npc_parcheggiatore -> output/storia_pizza/npc_parcheggiatore.png
"""
from __future__ import annotations

import numpy as np

from characters import npc_base as NB
from characters.npc_base import C, P, Fig, _edge, bez, collo_e_testa, dot, half, inflate, layer, line, oval, poly, tones, volto

NOME = "parcheggiatore"
DATI = dict(eta="adulto", sesso="m", pelle="pelle2", capelli="nero", fase=4.0, labbra="lingua")
NB.FASI[NOME] = DATI["fase"]
NB.ETA_DI[NOME] = DATI["eta"]


def vesti(F, c):
    x, k, top = c.x, c.k, c.top
    kx, ky = c.ux, c.uy
    body = c.corpo()
    layer(F, body, [(None, "bianco")], blur=6 * k)                                   # camicia
    if c.dietro:
        gil = body & (F.Y > top + 1 * ky)
        layer(F, gil, [(None, "scuro", 0.25)], blur=5 * k)
        line(F, [(x, top + 3 * ky), (x, c.base - 2 * ky)], 1.0, P["scuro"][1])
        return
    for s in (-1, 1):                                                                 # gilet aperto
        g = poly(F, [(x + s * 4.5 * kx, top - 1 * ky), (x + s * 20 * kx, top), (x + s * 20 * kx, c.base), (x + s * 3 * kx, c.base)]) & body
        layer(F, g, [(None, "scuro", 0.28)], blur=4 * k)
        for b in range(3):
            dot(F, x + s * 4.2 * kx, top + (12 + 5 * b) * ky, P["oro"][3], max(1, int(round(0.8 * k))))
    fz = poly(F, [(x - 6 * kx, top - 1.5 * ky), (x + 6 * kx, top - 1.5 * ky), (x, top + 6 * ky)])        # fazzoletto
    layer(F, fz, [(None, "rosso")], blur=2 * k)
    # fischietto appeso al collo (cordino + fischietto argento)
    line(F, bez([(x - 3 * kx, top + 2 * ky), (x + 1 * kx, top + 10 * ky), (x + 3 * kx, top + 13 * ky)], 6), 1.0, P["scuro"][2])
    fi = oval(F, x + 4.2 * kx, top + 14 * ky, 2.4 * k, 1.3 * k)
    layer(F, fi, [(None, "grigio", 0.2)], blur=1 * k)


def coppola(F, c):
    """Berretto piatto con la visiera, inclinato sull'occhio destro."""
    x, hy, k, hrx = c.x, c.hy, c.k, c.hrx
    cap = oval(F, x + 1 * k, hy - 8.5 * k, hrx + 2.5 * k, 8.5 * k, ang=-5) & (F.Y < hy - 4 * k + (F.X - x) * 0.08)
    if not c.dietro:
        cap |= oval(F, x + 3 * k, hy - 4.2 * k, hrx * 0.85, 2.4 * k, ang=-6)                 # visiera
    v = inflate(cap, 4 * k) - 0.05
    col = tones(F, P["grigio"], v * 0.85)
    F.rgb[cap] = col[cap]
    F.alpha |= cap if hasattr(F, "alpha") else False
    F.rgb[_edge(cap)] = P["ink"]
    q = cap & ((((F.X - x) / k).astype(int) + ((F.Y - hy) / k).astype(int)) % 3 == 0)    # spina di pesce appena accennata
    F.rgb[half(F, q)] = P["grigio"][1]
    if c.dietro:                                                                          # nuca: capelli corti neri
        h = c.testa() & (F.Y < hy + 7 * k) & ~cap
    else:                                                                                 # basette sotto la coppola
        h = np.zeros_like(cap)
        for s in (-1, 1):
            h |= oval(F, x + s * (hrx - 1.6 * k), hy - 2.5 * k, 1.8 * k, 3.4 * k) & c.testa() & ~cap
    layer(F, h, [(None, "nero")], blur=2 * k)


def baffi(F, c):
    x, hy, k = c.x, c.hy, c.k
    my = hy + 8.0 * k
    m = oval(F, x - 2.6 * k, my, 3.6 * k, 1.5 * k, ang=10) | oval(F, x + 2.6 * k, my, 3.6 * k, 1.5 * k, ang=-10)
    layer(F, m, [(None, "nero")], blur=1.5 * k)


def draw(F, x, g, k=1.0, vista="davanti", lid=0.0, talk=0, hover=0.0):
    c = C(F, DATI, x, g, k, vista, hover, NOME)
    NB.ombra(F, x, g, k, hover, c)
    collo_e_testa(F, c, lambda: vesti(F, c))
    if not c.dietro:
        volto(F, c, lid, talk)
        baffi(F, c)
    coppola(F, c)
    return c


def foglio(out="output/storia_pizza/npc_parcheggiatore.png", S=3):
    from pathlib import Path

    from PIL import Image
    F = Fig(300, 130)
    for i, (v, talk, lid) in enumerate((("davanti", 0, 0.0), ("davanti", 2, 0.0), ("davanti", 0, 1.0), ("dietro", 0, 0.0))):
        draw(F, 40 + i * 72, 122, 1.5, v, lid, talk)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(F.rgb).resize((300 * S, 130 * S), Image.NEAREST).save(out)
    print("  scritto", out)


if __name__ == "__main__":
    foglio()
