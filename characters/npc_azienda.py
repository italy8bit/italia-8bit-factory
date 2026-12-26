"""PERSONE DELL'AZIENDA (PROVA, 25/12/2026, video "Come funziona un'azienda italiana"): 4 NPC da `npc_base`.

Stesse regole dei 6 abitanti (docs/NPC_BIBBIA.md): niente braccia e gambe, busto a uovo che fluttua 3 px, dietro Alex
e mai più grandi di lui. Tipi inventati, nessuna persona reale.
- capo:    il titolare: calvo coi ciuffi grigi, occhiali, baffi, giacca blu, gilet, cravatta rossa, spilla d'oro.
- figlio:  il figlio del titolare: ciuffo col gel, occhiali da sole sulla testa, gilet imbottito, camicia bianca.
- collega: il collega modello: riga di lato, maglione marrone a V, cravatta, penne nel taschino, spilla dei 35 anni.
- capo2:   il titolare dell'azienda NUOVA: identico al capo, cambia solo la cravatta (verde) e la giacca (marrone).

    python3 -m characters.npc_azienda   -> output/azienda/01_personaggi.png
"""
from __future__ import annotations

import numpy as np

from characters import npc_base as NB
from characters.npc_base import BG, C, P, Fig, bez, collo_e_testa, dot, layer, line, ombra, oval, poly, volto
from engine.px import hx

NPC = {
    "capo":    dict(eta="anziano", sesso="m", pelle="pelle", capelli="grigio", fase=0.5, rughe="guance", bocca_giu=1.0),
    "capo2":   dict(eta="anziano", sesso="m", pelle="pelle", capelli="grigio", fase=0.5, rughe="guance", bocca_giu=1.0),
    "figlio":  dict(eta="adulto", sesso="m", pelle="pelle2", capelli="nero", fase=2.0),
    "collega": dict(eta="adulto", sesso="m", pelle="pelle", capelli="castano", fase=3.5, bocca_giu=0.6),
    # solo per le scene di prova del 26/12: il capo in barca (cappello da capitano), il capo da bambino (coi baffi), suo padre
    "capo_mare":  dict(eta="anziano", sesso="m", pelle="pelle", capelli="grigio", fase=0.5, rughe="guance", bocca_giu=1.0),
    "capo_bimbo": dict(eta="bimbo", sesso="m", pelle="pelle", capelli="grigio", fase=1.0),
    "fondatore":  dict(eta="anziano", sesso="m", pelle="pelle", capelli="grigio", fase=2.5, rughe="guance", bocca_giu=1.0),
}
CALVI = ("capo", "capo2", "capo_mare", "capo_bimbo", "fondatore")
ORDINE = ("capo", "figlio", "collega", "capo2")
for _n, _d in NPC.items():
    NB.FASI[_n] = _d["fase"]
    NB.ETA_DI[_n] = _d["eta"]
fluttua, palpebra = NB.fluttua, NB.palpebra


def _giacca(F, c, giacca, gilet, cravatta):
    x, k, top, base, kx, ky = c.x, c.k, c.top, c.base, c.ux, c.uy
    body = c.corpo()
    layer(F, body, [(None, giacca)], blur=6 * k)
    if c.dietro:
        line(F, [(x, top + 3 * ky), (x, base - 2 * ky)], 1.0, P[giacca][0])
        return
    v = poly(F, [(x - 7 * kx, top - 2 * ky), (x + 7 * kx, top - 2 * ky), (x + 5 * kx, base), (x - 5 * kx, base)]) & body
    layer(F, v, [(None, gilet)], blur=3 * k)
    sh = poly(F, [(x - 6 * kx, top - 2 * ky), (x + 6 * kx, top - 2 * ky), (x, top + 12 * ky)]) & body
    layer(F, sh, [(None, "bianco")], blur=2 * k)
    tie = poly(F, [(x - 1.6 * kx, top + 2 * ky), (x + 1.6 * kx, top + 2 * ky), (x + 2.6 * kx, top + 13 * ky),
                   (x, top + 16 * ky), (x - 2.6 * kx, top + 13 * ky)]) & body
    layer(F, tie, [(None, cravatta)], blur=1.5 * k)
    layer(F, oval(F, x, top + 1.4 * ky, 2.2 * k, 1.7 * k) & body, [(None, cravatta, 0.1)], blur=1 * k)
    for s in (-1, 1):                                  # risvolti
        lap = poly(F, [(x + s * 6 * kx, top - 1 * ky), (x + s * 11 * kx, top + 2 * ky), (x + s * 9 * kx, top + 7 * ky),
                       (x + s * 5.4 * kx, top + 15 * ky)]) & body
        layer(F, lap, [(None, giacca, 0.15)], blur=2 * k)
    for i in range(2):
        dot(F, x, top + (19 + 4 * i) * ky, P["oro"][3], max(1, int(k)))
    dot(F, x - 9 * kx, top + 5 * ky, P["oro"][3], max(1, int(round(1.4 * k))))


def vesti(F, c):
    x, k, top, base, kx, ky, n = c.x, c.k, c.top, c.base, c.ux, c.uy, c.nome
    body = c.corpo()
    if n in ("capo", "capo_mare", "capo_bimbo"):
        _giacca(F, c, "navy", "grigio", "rosso")
    elif n == "fondatore":
        _giacca(F, c, "marrone", "crema", "oro")
    elif n == "capo2":
        _giacca(F, c, "marrone", "crema", "verde")
    elif n == "figlio":                                # gilet imbottito sopra la camicia bianca aperta
        layer(F, body, [(None, "bianco")], blur=6 * k)
        g = body & (np.abs(F.X - x) < 12.5 * kx)
        if not c.dietro:
            g &= ~poly(F, [(x - 4.5 * kx, top - 2 * ky), (x + 4.5 * kx, top - 2 * ky), (x + 2.6 * kx, base), (x - 2.6 * kx, base)])
        trap = g & (((F.Y - top) / k % 5) < 1)
        layer(F, g, [(None, "blu"), (trap, "blu", -0.3)], blur=4 * k)
        if not c.dietro:
            sk = poly(F, [(x - 3.4 * kx, top - 2 * ky), (x + 3.4 * kx, top - 2 * ky), (x, top + 8 * ky)]) & body
            layer(F, sk, [(None, c.pelle, -0.05)], blur=2 * k)
            line(F, bez([(x - 3 * kx, top), (x, top + 5.5 * ky), (x + 3 * kx, top)], 8), 1.0, P["oro"][3])
    elif n == "collega":                               # maglione a V, camicia azzurra, cravatta scura, penne
        layer(F, body, [(None, "oliva")], blur=6 * k)
        layer(F, body & (F.Y > base - 3.5 * ky), [(None, "oliva", -0.2)], blur=2 * k)
        if c.dietro:
            return
        v = poly(F, [(x - 6 * kx, top - 2 * ky), (x + 6 * kx, top - 2 * ky), (x, top + 12 * ky)]) & body
        layer(F, v, [(None, "blu", 0.35)], blur=2 * k)
        layer(F, poly(F, [(x - 1.4 * kx, top + 1 * ky), (x + 1.4 * kx, top + 1 * ky), (x + 1.8 * kx, top + 9 * ky),
                          (x - 1.8 * kx, top + 9 * ky)]) & v, [(None, "marrone")], blur=1 * k)
        for i, col in enumerate(("rosso", "blu", "bianco")):
            px = x + (8 + 1.8 * i) * kx
            line(F, [(px, top + 7 * ky), (px, top + 11 * ky)], max(1.0, 0.8 * k), P[col][3])
        line(F, [(x + 6.6 * kx, top + 11.4 * ky), (x + 13 * kx, top + 11.4 * ky)], 1.0, P["oliva"][0])
        layer(F, oval(F, x - 9 * kx, top + 9 * ky, 2.2 * k, 2.2 * k), [(None, "oro", 0.15)], blur=1 * k)


def _occhiali(F, c, scuri=False, dy=0.0):
    """Montatura sottile attorno agli occhi (o lenti scure alzate sulla testa)."""
    k, E = c.k, c.E
    ey = c.hy + (E["oy"] + dy) * k
    for s in (-1, 1):
        ex = c.x + s * E["occhi"] * k
        m = oval(F, ex, ey, 4.4 * k, 3.9 * k)
        if scuri:
            layer(F, m, [(None, "scuro", 0.05)], blur=2 * k)
            dot(F, ex - 1.6 * k, ey - 1.4 * k, P["bianco"][1], max(1, int(k)))
        else:
            F.rgb[NB._edge(m)] = P["oro"][1]
        line(F, [(ex + s * 4.2 * k, ey - 0.6 * k), (c.x + s * (c.hrx - 0.3 * k), ey - 1.4 * k)], 1.0,
             P["scuro" if scuri else "oro"][1])
    line(F, [(c.x - 1.0 * k, ey - 0.8 * k), (c.x + 1.0 * k, ey - 0.8 * k)], 1.0, P["scuro" if scuri else "oro"][1])


def cappello(F, x, hy, k, hrx):
    """Da capitano: cupola bianca, fascia blu, visiera nera, fregio d'oro (nessun marchio). hrx in pixel, come c.hrx."""
    layer(F, oval(F, x, hy - 13.5 * k, hrx + 3 * k, 6.4 * k) & (F.Y < hy - 10 * k), [(None, "bianco")], blur=3 * k)
    layer(F, (np.abs(F.X - x) < hrx - 0.5 * k) & (np.abs(F.Y - hy + 9.6 * k) < 2.0 * k), [(None, "navy")], blur=2 * k)
    layer(F, oval(F, x, hy - 7.6 * k, hrx * 0.86, 2.3 * k) & (F.Y > hy - 8.4 * k), [(None, "scuro")], blur=1.5 * k)
    layer(F, oval(F, x, hy - 11.6 * k, 2.6 * k, 2.4 * k), [(None, "oro", 0.2)], blur=1 * k)


def capelli(F, c):
    x, hy, k, d, n, hrx, hry, cap = c.x, c.hy, c.k, c.dietro, c.nome, c.hrx, c.hry, c.cap
    if n in CALVI:                                      # calvo: corona di capelli grigi, riporto sottile, baffi
        if d:
            m = oval(F, x, hy + 1 * k, hrx + 1 * k, hry - 1 * k) & (F.Y > hy - 3 * k) & (F.Y < hy + 9 * k)
            layer(F, m, [(None, "grigio")], blur=3 * k)
        else:
            for s in (-1, 1):
                t = oval(F, x + s * (hrx - 0.6 * k), hy - 1.5 * k, 3.4 * k, 5.6 * k, zig=0.3, nz=7)
                layer(F, t, [(None, "grigio")], blur=2 * k)
            for i in range(3):
                line(F, bez([(x - (9 - i) * k, hy - (9.5 + i) * k), (x, hy - (13.2 + 0.8 * i) * k), (x + (8 - i) * k, hy - (10 + i) * k)], 10),
                     1.0, P["grigio"][1])
            for s in (-1, 1):
                layer(F, oval(F, x + s * 2.9 * k, hy + 7.9 * k, 3.7 * k, 1.8 * k, ang=-s * 16), [(None, "grigio", 0.05)], blur=2 * k)
            _occhiali(F, c)
        if n == "capo_mare":
            cappello(F, x, hy, k, hrx)
    elif n == "figlio":                                # ciuffo alto col gel, lati corti, occhiali da sole sulla testa
        if d:
            layer(F, oval(F, x, hy - 1 * k, hrx + 1 * k, hry + 0.6 * k) & (F.Y < hy + 7 * k), [(None, cap)], blur=4 * k)
            return
        m = oval(F, x, hy - 3 * k, hrx + 1 * k, hry - 1 * k) & (F.Y < hy - 6.5 * k)
        m |= oval(F, x + 1 * k, hy - 13.5 * k, 11.5 * k, 5.6 * k, ang=-9)
        for s in (-1, 1):
            m |= oval(F, x + s * (hrx - 0.4 * k), hy - 4 * k, 1.6 * k, 4 * k)
        layer(F, m, [(None, cap)], blur=4 * k)
        for i in range(3):
            line(F, bez([(x - (7 - 4 * i) * k, hy - 9 * k), (x - (4 - 4 * i) * k, hy - 16 * k), (x + (2 + 4 * i) * k, hy - 17 * k)], 8), 1.0, P[cap][3])
        _occhiali(F, c, scuri=True, dy=-11.0)
    elif n == "collega":                               # riga di lato, pettinato con l'acqua
        if d:
            layer(F, oval(F, x, hy - 1 * k, hrx + 1 * k, hry + 0.6 * k) & (F.Y < hy + 9 * k), [(None, cap)], blur=4 * k)
            return
        m = oval(F, x, hy - 2 * k, hrx + 1.1 * k, hry + 0.6 * k) & ((F.Y < hy - 8.5 * k) | ((np.abs(F.X - x) > hrx - 2 * k) & (F.Y < hy + 1 * k)))
        m |= oval(F, x + 3 * k, hy - 9 * k, 9 * k, 3 * k, ang=8)
        layer(F, m, [(None, cap)], blur=4 * k)
        line(F, [(x - 6 * k, hy - 8 * k), (x - 4.5 * k, hy - hry - 1 * k)], 1.0, P[cap][0])
        for i in range(2):
            line(F, bez([(x - 4 * k, hy - (10 + 2 * i) * k), (x + 3 * k, hy - (12 + 1.6 * i) * k), (x + 10 * k, hy - 8 * k)], 8), 1.0, P[cap][3])


def volto_severo(F, c, lid, talk):
    """Come NB.volto, ma con le sopracciglia aggrottate, le palpebre a metà e la bocca all'ingiù."""
    x, hy, k, E = c.x, c.hy, c.k, c.E
    ey, ny, my = hy + E["oy"] * k, hy + E["naso"] * k, hy + (E["bocca"] + c.D.get("bocca_giu", 0.0)) * k
    line(F, bez([(x - 1.4 * k, ny), (x, ny + 0.9 * k), (x + 1.4 * k, ny)], 6), max(1.0, 0.8 * k), P[c.pelle][1])
    if talk:
        NB.bocca(F, x, my, k, talk, c)
    else:
        line(F, bez([(x - 3 * k, my + 1.6 * k), (x, my - 0.4 * k), (x + 3 * k, my + 1.6 * k)], 10), max(1.0, 0.8 * k), P["bocca"][0])
    for s in (-1, 1):
        ex = x + s * E["occhi"] * k
        NB.occhio(F, ex, ey, k, s, max(lid, 0.3), c)
        NB.flat(F, NB.seg(F, [(ex - s * 3.2 * k, ey - 2.2 * k), (ex + s * 3.2 * k, ey - 5.2 * k)], 1.8 * k), P["grigio" if c.cap == "grigio" else c.cap][1])


def draw(F, nome, x, g, k=1.0, vista="davanti", lid=0.0, talk=0, hover=0.0, severo=False):
    c = C(F, NPC[nome], x, g, k, vista, hover, nome)
    ombra(F, x, g, k, hover, c)
    collo_e_testa(F, c, lambda: vesti(F, c))
    if not c.dietro:
        (volto_severo if severo else volto)(F, c, lid, talk)
    capelli(F, c)
    return c


def figura(nome, vista="davanti", k=1.5, w=84, h=124, **kw):
    F = Fig(w, h)
    draw(F, nome, w / 2, h - 8, k, vista, **kw)
    return F.rgb


def ritratto(severo=True):
    """Il fondatore (stesso volto del capo) dipinto a olio, per il quadro in ufficio: PNG in dataURL."""
    import base64
    import io
    from PIL import Image
    F = Fig(68, 84)
    yy = np.linspace(0, 1, 84)[:, None, None]
    F.rgb[:] = (np.array([92, 58, 34]) * (1 - yy) + np.array([44, 24, 18]) * yy).astype(np.uint8)
    draw(F, "capo", 34, 122, 1.75, severo=severo)
    a = F.rgb.astype(np.float32)
    g = a.mean(-1, keepdims=True)
    a = (0.45 * a + 0.55 * g) * np.array([1.06, 0.9, 0.66])          # vernice ingiallita
    b = io.BytesIO()
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def foglio(out="output/azienda/01_personaggi.png", S=3):
    from pathlib import Path
    from PIL import Image
    from engine.gfx import arcade_font as AF
    CW, CH, pad, kk = 120, 172, 6, 2.2
    W = len(ORDINE) * (CW + pad) + pad
    righe = []
    for vista, tk in (("davanti", 0), ("davanti", 2), ("dietro", 0)):
        r = np.zeros((CH, W, 3), np.uint8)
        r[:] = hx(BG)
        for i, n in enumerate(ORDINE):
            x0 = pad + i * (CW + pad)
            r[:, x0:x0 + CW] = figura(n, vista, kk, CW, CH, talk=tk)
        righe.append(r)
    top = np.zeros((26, W, 3), np.uint8)
    top[:] = (39, 29, 25)
    for i, n in enumerate(("CAPO", "FIGLIO", "COLLEGA", "CAPO 2")):
        AF.draw(top, pad + i * (CW + pad) + CW // 2, 4, n, "cream", 1, "center")
    im = Image.fromarray(np.concatenate([top] + righe))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.resize((im.width * S, im.height * S), Image.NEAREST).save(out)
    print("  scritto", out)


if __name__ == "__main__":
    foglio()
