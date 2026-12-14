"""MARINAI DEL 1492 (APPROVATO da Giulio il 14/12/2026, video "Columbus"): 4 NPC 2D nati da `characters/npc_base.py`.

Stesse regole dei 6 abitanti (docs/NPC_BIBBIA.md): niente braccia e gambe, busto a uovo che fluttua 3 px,
sempre dietro Alex e mai più grandi di lui. Qui ci sono solo DATI, VESTITI e COPRICAPI.
- mozzo:     ragazzo, capelli spettinati, camicia larga di lino, corda in vita.
- marinaio:  berretto di lana rosso a calza, camicia di lino con lacci, fascia rossa, braghe, barba corta.
- marinaio2: fazzoletto blu annodato, camicia color paglia, fascia verde, braghe.
- nostromo:  anziano, berretto di lana marrone, giubbetto di cuoio, fascia blu, barba grigia piena.

Uso:
    from characters import npc_marinai as M
    M.draw(F, "nostromo", x, g, k, vista="davanti", lid=M.palpebra(f, "nostromo"), talk=0, hover=M.fluttua(f, "nostromo"))
    python3 -m characters.npc_marinai   -> output/columbus/03_marinai.png
"""
from __future__ import annotations

import numpy as np

from characters import npc as N
from characters import npc_base as NB
from characters.npc_base import BG, C, P, Fig, bez, collo_e_testa, layer, line, ombra, oval, poly, volto
from engine.px import hx

NPC = {
    "mozzo":     dict(eta="bimbo", sesso="m", pelle="pelle2", capelli="castano", fase=0.5),
    "marinaio":  dict(eta="adulto", sesso="m", pelle="pelle2", capelli="nero", fase=1.5, labbra="lingua"),
    "marinaio2": dict(eta="adulto", sesso="m", pelle="pelle", capelli="ramato", fase=3.0),
    "nostromo":  dict(eta="anziano", sesso="m", pelle="pelle2", capelli="grigio", fase=4.5, rughe="guance", bocca_giu=1.2),
}
ORDINE = ("mozzo", "marinaio", "marinaio2", "nostromo")
for _n, _d in NPC.items():
    NB.FASI[_n] = _d["fase"]
    NB.ETA_DI[_n] = _d["eta"]
fluttua, palpebra = NB.fluttua, NB.palpebra

# camicia, fascia (None = corda), braghe, giubbetto
VESTI = {
    "mozzo":     ("crema", None, "marrone", None),
    "marinaio":  ("crema", "rosso", "marrone", None),
    "marinaio2": ("paglia", "verde", "navy", None),
    "nostromo":  ("crema", "blu", "scuro", "marrone"),
}


def vesti(F, c):
    x, k, top, base, d = c.x, c.k, c.top, c.base, c.dietro
    kx, ky = c.ux, c.uy
    body = c.corpo()
    cam, fascia, braghe, giub = VESTI[c.nome]
    sash_y0, sash_y1 = base - 10.5 * ky, base - 6 * ky
    layer(F, body, [(None, cam), (body & (F.Y > sash_y1), braghe, -0.05)], blur=6 * k)
    # pieghe morbide della camicia di lino
    for s in (-1, 0, 1):
        if s == 0 and not d:
            continue
        line(F, bez([(x + s * 8 * kx, top + 7 * ky), (x + s * 9.5 * kx, top + 13 * ky), (x + s * 8 * kx, sash_y0)], 8),
             1.0, P[cam][1])
    if giub:                                       # giubbetto di cuoio, aperto davanti
        jb = body & (F.Y < sash_y0 + 1 * ky)
        if not d:
            jb &= ~poly(F, [(x - 5 * kx, top - 2 * ky), (x + 5 * kx, top - 2 * ky), (x + 3 * kx, sash_y0 + 2 * ky),
                            (x - 3 * kx, sash_y0 + 2 * ky)])
        layer(F, jb, [(None, giub)], blur=4 * k)
        if not d:
            for s in (-1, 1):
                line(F, [(x + s * 5 * kx, top), (x + s * 3.2 * kx, sash_y0)], 1.0, P[giub][0])
                for i in range(3):
                    NB.dot(F, x + s * 4.6 * kx, top + (4 + 5 * i) * ky, P["oro"][2], 1)
        else:
            line(F, [(x, top + 2 * ky), (x, sash_y0)], 1.0, P[giub][1])
    if not d:                                      # scollo a V con il laccio incrociato
        v = poly(F, [(x - 3.6 * kx, top - 2 * ky), (x + 3.6 * kx, top - 2 * ky), (x, top + 7 * ky)]) & body
        layer(F, v, [(None, c.pelle, -0.15)], blur=2 * k)
        for i in range(2):
            yy = top + (1.5 + 2.4 * i) * ky
            w = (3.0 - 1.0 * i) * kx
            line(F, [(x - w, yy), (x + w, yy + 1.6 * ky)], 1.0, P["marrone"][1])
            line(F, [(x + w, yy), (x - w, yy + 1.6 * ky)], 1.0, P["marrone"][1])
    band = body & (F.Y >= sash_y0) & (F.Y <= sash_y1)
    if fascia:                                     # fascia di stoffa con nodo e due code sul fianco
        layer(F, band, [(None, fascia), (((F.Y - sash_y0) / k % 3) < 1, fascia, -0.15)], blur=2 * k)
        s = 1 if not d else -1
        kn = oval(F, x + s * 8 * kx, (sash_y0 + sash_y1) / 2, 2.6 * k, 2.2 * k)
        tails = poly(F, [(x + s * 7 * kx, sash_y1), (x + s * 5.5 * kx, base - 0.5 * ky), (x + s * 7.6 * kx, base - 1.5 * ky),
                         (x + s * 8.5 * kx, sash_y1)]) | \
            poly(F, [(x + s * 9 * kx, sash_y1), (x + s * 10.5 * kx, base - 1 * ky), (x + s * 12 * kx, base - 2.5 * ky),
                     (x + s * 10 * kx, sash_y1)])
        layer(F, tails & body, [(None, fascia, -0.1)], blur=2 * k)
        layer(F, kn, [(None, fascia, 0.1)], blur=2 * k)
    else:                                          # mozzo: corda in vita
        cy = (sash_y0 + sash_y1) / 2
        rope = body & (np.abs(F.Y - cy) <= 1.2 * k)
        twist = rope & ((((F.X - x) + (F.Y - cy)) / k % 3) < 1.2)
        layer(F, rope, [(None, "paglia"), (twist, "paglia", -0.3)], blur=1 * k)
        if not d:
            line(F, [(x + 4 * kx, cy), (x + 3 * kx, cy + 6 * ky)], 1.0, P["paglia"][1])
            line(F, [(x + 5 * kx, cy), (x + 6.5 * kx, cy + 5 * ky)], 1.0, P["paglia"][1])


def capelli(F, c, fase):
    """fase "dietro" (sotto la testa) o "davanti" (copricapo sopra la testa)."""
    x, hy, k, d, n = c.x, c.hy, c.k, c.dietro, c.nome
    hrx, hry, cap = c.hrx, c.hry, c.cap
    if fase == "dietro":
        return
    if d:                                          # nuca coperta di capelli
        m = oval(F, x, hy - 1 * k, hrx + 1.2 * k, hry + 0.5 * k) & (F.Y < hy + 8 * k)
        layer(F, m, [(None, cap)], blur=4 * k)
    elif n != "mozzo":                             # basette che escono dal copricapo
        for s in (-1, 1):
            layer(F, oval(F, x + s * (hrx - 1.2 * k), hy - 3.5 * k, 2.4 * k, 4.2 * k) & c.testa(), [(None, cap)], blur=2 * k)
    s = -1 if d else 1                             # la punta del berretto cade sempre dallo stesso lato
    if n == "mozzo":
        zig = hy - 6.5 * k + 2.6 * k * np.abs(((F.X - x) / (4.5 * k)) % 1.0 - 0.5) * 2
        if d:
            zig = hy + 9 * k + 2.4 * k * np.abs(((F.X - x) / (4 * k)) % 1.0 - 0.5) * 2
        m = (oval(F, x, hy - 2.5 * k, hrx + 1.4 * k, hry + 0.5 * k) & (F.Y < zig)) | \
            (oval(F, x, hy - 4 * k, hrx + 1.0 * k, hry - 3 * k, zig=0.3, nz=12, phase=0.6) & (F.Y < hy + (8 if d else -3) * k))
        fs = c.E["hry"] / 15.0
        for ax, ay, w in ((-6, -18, 4), (0, -20, 4.5), (6, -17.5, 4), (11, -13, 3.5), (-11, -12.5, 3.5)):
            m |= poly(F, [(x + (ax - w) * fs * k, hy - 11 * fs * k), (x + ax * fs * k, hy + ay * fs * k),
                          (x + (ax + w) * fs * k, hy - 10 * fs * k)])
        layer(F, m, [(None, cap)], blur=4 * k)
    elif n == "marinaio":                          # berretto di lana a calza, punta che cade di lato
        dome = oval(F, x, hy - 7 * k, hrx + 1.6 * k, 12.5 * k) & (F.Y < hy - 5 * k)
        tip = poly(F, [(x - s * 4 * k, hy - 17 * k), (x + s * 4 * k, hy - 22 * k), (x + s * (hrx + 3 * k), hy - 18 * k),
                       (x + s * (hrx + 7 * k), hy - 9 * k), (x + s * (hrx + 6 * k), hy - 2 * k),
                       (x + s * (hrx + 2 * k), hy - 3 * k), (x + s * (hrx + 1 * k), hy - 10 * k), (x + s * 4 * k, hy - 15 * k)])
        layer(F, dome | tip, [(None, "rosso")], blur=4 * k)
        rib = (dome | tip) & ((((F.X - x) / k) % 3) < 1)
        F.rgb[rib & (F.Y < hy - 9 * k) & ~NB._edge(dome | tip)] = P["rosso"][1]
        fold = oval(F, x, hy - 6 * k, hrx + 2.2 * k, 11 * k) & (F.Y >= hy - 8.5 * k) & (F.Y < hy - 4.5 * k)
        layer(F, fold, [(None, "rosso", -0.1)], blur=2 * k)
    elif n == "marinaio2":                         # fazzoletto annodato dietro
        sc = oval(F, x, hy - 4.5 * k, hrx + 1.3 * k, hry - 2 * k) & (F.Y < hy - 3.5 * k)
        stripes = sc & ((((F.Y - hy) / k) % 4) < 1)
        layer(F, sc, [(None, "blu"), (stripes, "crema", 0.1)], blur=4 * k)
        kx0 = x - s * (hrx + 0.5 * k)              # nodo e code sul lato opposto alla fascia
        layer(F, oval(F, kx0, hy - 6 * k, 2.6 * k, 2.4 * k), [(None, "blu", 0.1)], blur=2 * k)
        for a in (0, 1):
            t = poly(F, [(kx0, hy - 6 * k), (kx0 - s * (3 + 2 * a) * k, hy + (1 + 2 * a) * k),
                         (kx0 - s * (1 + 2 * a) * k, hy + (2 + 2 * a) * k)])
            layer(F, t, [(None, "blu", -0.05)], blur=1.5 * k)
    elif n == "nostromo":                          # berretto di lana tondo con risvolto
        dome = oval(F, x, hy - 9.5 * k, hrx - 0.5 * k, 7.5 * k) & (F.Y < hy - 6 * k)
        layer(F, dome, [(None, "marrone")], blur=4 * k)
        brim = oval(F, x, hy - 6 * k, hrx + 1.8 * k, 2.8 * k)
        layer(F, brim, [(None, "marrone", 0.1), (brim & ((((F.X - x) / k) % 3) < 1), "marrone", -0.1)], blur=2 * k)
        layer(F, oval(F, x, hy - 17 * k, 2 * k, 1.6 * k), [(None, "marrone", 0.15)], blur=1 * k)


def barba_piena(F, c):
    """Nostromo: barba grigia piena e baffi grandi."""
    x, hy, k = c.x, c.hy, c.k
    beard = oval(F, x, hy + 11 * k, c.hrx - 1 * k, 8 * k, zig=0.12, nz=9) & (F.Y > hy + 6 * k)
    beard |= c.testa() & (F.Y > hy + 6 * k) & (np.abs(F.X - x) > c.hrx - 3.5 * k)
    beard &= ~oval(F, x, hy + 9.6 * k, 2.6 * k, 1.6 * k)          # spazio della bocca
    layer(F, beard, [(None, "grigio"), (beard & ((((F.X - x) / k) % 3) < 1) & (F.Y > hy + 12 * k), "grigio", -0.15)],
          blur=3 * k)
    for s in (-1, 1):
        layer(F, oval(F, x + s * 3.2 * k, hy + 8.0 * k, 4.4 * k, 2.0 * k, ang=-s * 16), [(None, "grigio", 0.05)], blur=2 * k)


def draw(F, nome, x, g, k=1.0, vista="davanti", lid=0.0, talk=0, hover=0.0):
    c = C(F, NPC[nome], x, g, k, vista, hover, nome)
    ombra(F, x, g, k, hover, c)
    collo_e_testa(F, c, lambda: vesti(F, c))
    if not c.dietro:
        if nome == "marinaio":
            N.barba(F, c)
        volto(F, c, lid, talk)
        if nome == "nostromo":
            barba_piena(F, c)
    capelli(F, c, "davanti")
    return c


def figura(nome, vista="davanti", k=1.5, w=84, h=124, **kw):
    F = Fig(w, h)
    draw(F, nome, w / 2, h - 8, k, vista, **kw)
    return F.rgb


TITOLI = {"mozzo": "MOZZO", "marinaio": "MARINAIO", "marinaio2": "MARINAIO 2", "nostromo": "NOSTROMO"}


def foglio(out="output/columbus/03_marinai.png", S=3):
    from pathlib import Path
    from PIL import Image, ImageDraw
    CW, CH, pad = 84, 124, 6
    W = 4 * (2 * CW + pad) + pad
    row = np.zeros((CH + 14, W, 3), np.uint8)
    row[:] = hx(BG)
    for i, n in enumerate(ORDINE):
        x0 = pad + i * (2 * CW + pad)
        row[14:, x0:x0 + CW] = figura(n, "davanti", talk=1 if n == "marinaio" else 0)
        row[14:, x0 + CW:x0 + 2 * CW] = figura(n, "dietro")
    img = Image.fromarray(row).resize((W * S, (CH + 14) * S), Image.NEAREST)
    dr = ImageDraw.Draw(img)
    for i, n in enumerate(ORDINE):
        dr.text(((pad + i * (2 * CW + pad)) * S + 6, 8), TITOLI[n] + "  (davanti / dietro)", fill=(40, 30, 30))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print("  scritto", out)


if __name__ == "__main__":
    foglio()
