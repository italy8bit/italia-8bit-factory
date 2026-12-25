"""SOTTOTITOLI GRANDI della serie: poche parole alla volta, font dei titoli, bordo scuro, parola pronunciata in arancio.
Livello separato: si applica al montaggio, sopra le scene già rese. Tempi: audio/voice/artisti/<chi>_parole.json (parole.py).
"""
import functools
import json

import numpy as np

from engine.gfx import arcade_font as AF
from engine.gfx import hud_v2 as HV

CELLA, RIGA, Y = 3, 32, 462                              # misura delle lettere, passo delle righe, centro del blocco
LARGO = 330                                              # larghezza massima (schermo 360)
CREMA, CREMA2, ARANCIO, ARANCIO2, SCURO = (255, 252, 240), (244, 226, 184), (255, 196, 72), (240, 140, 40), (26, 12, 20)


def _maschera(s):
    vecchia, AF.CELL = AF.CELL, CELLA
    try:
        return AF.text_mask(s, spacing=2)
    finally:
        AF.CELL = vecchia


@functools.lru_cache(512)
def largo(s):
    return _maschera(s).shape[1]


def righe(parole):
    """Una riga se ci sta, altrimenti due il più possibile uguali. None se non ci sta."""
    s = " ".join(parole)
    if largo(s) <= LARGO and len(parole) < 3 or len(parole) == 1:
        return [parole]
    tagli = [(max(largo(" ".join(parole[:k])), largo(" ".join(parole[k:]))), k) for k in range(1, len(parole))]
    m, k = min(tagli)
    return [parole[:k], parole[k:]] if m <= LARGO else None


def gruppi(chi, percorso=None, stacco=".?!"):
    """[(inizio, fine, [righe di (parola, istante)])]: spezza a fine frase e quando le due righe sono piene."""
    out = []
    for p in json.load(open(percorso or f"audio/voice/artisti/{chi}_parole.json")):
        g, tutti = [], []
        for w in p["parole"]:
            if g and (g[-1][0][-1] in stacco or g[-1][0][-1] == "," and w[1] - g[0][1] >= .5 or len(g) == 4 or righe([q for q, _ in g + [w]]) is None):
                tutti.append(g)
                g = []
            g.append(w)
        tutti.append(g)
        for k in range(1, len(tutti)):                     # niente parolina sola in coda alla frase
            a, b = tutti[k - 1], tutti[k]
            if len(b) == 1 and len(a) == 4 and a[-1][0][-1] not in ".?!," and righe([a[-1][0], b[0][0]]):
                b.insert(0, a.pop())
        for k, g in enumerate(tutti):
            fine = tutti[k + 1][0][1] if k + 1 < len(tutti) else p["fine"] + .3
            r, q = [], iter(g)
            for riga in righe([w for w, _ in g]):
                r.append([next(q) for _ in riga])
            out.append([g[0][1], fine, r])
    for a, b in zip(out, out[1:]):
        a[1] = min(a[1], b[0])
    return out


def _accento(parole):                                      # quanto spazio prende l'accento sopra le lettere: la riga resta alla stessa altezza
    if not any(c in AF.ACCENT for c in " ".join(parole).upper()):
        return 0
    vecchia, AF.CELL = AF.CELL, CELLA
    try:
        return AF.alto_accento()
    finally:
        AF.CELL = vecchia


@functools.lru_cache(64)
def _riga(parole, accesa, pieno=False):
    m = np.pad(_maschera(" ".join(parole)), 5)
    bordo = AF._dilate(m, 3)
    bordo[2:] |= bordo[:-2].copy()
    if pieno:                                              # niente sfondo che spunta tra una parola e l'altra
        c = np.arange(m.shape[1])
        for y in range(5 + _accento(parole) - 3, m.shape[0] - 5):
            if bordo[y].any():
                bordo[y] |= (c >= bordo[y].argmax()) & (c <= m.shape[1] - 1 - bordo[y][::-1].argmax())
    a = np.zeros((*m.shape, 4), np.uint8)
    a[bordo] = (*SCURO, 255)
    giu = (np.arange(m.shape[0]) > 5 + _accento(parole) + CELLA * 4)[:, None].repeat(m.shape[1], 1)
    x = 5
    for k, w in enumerate(parole):
        fin = 5 + largo(" ".join(parole[:k + 1]))
        q = np.zeros_like(m)
        q[:, x:fin] = m[:, x:fin]
        c1, c2 = (ARANCIO, ARANCIO2) if k == accesa else (CREMA, CREMA2)
        a[q & ~giu, :3], a[q & giu, :3] = c1, c2
        x = fin
    return a


def disegna(fr, gr, t, y=Y, firma=True, pieno=False):
    from serie.artisti.ruota import incolla
    for a, b, rr in gr:
        if a - .04 <= t < b - .04:
            su = int(round(max(0, 1 - (t - a + .04) / .1) * 7))    # entra salendo di pochi pixel
            y0 = y - RIGA * len(rr) // 2 + su
            for r in rr:
                acc = max([k for k, (_, q) in enumerate(r) if q - .04 <= t], default=-1)
                if r is not rr[-1] and rr[-1][0][1] - .04 <= t:
                    acc = -1
                pp = tuple(w for w, _ in r)
                im = _riga(pp, acc, pieno)
                incolla(fr, im, 180 - im.shape[1] // 2, y0 - 5 - _accento(pp))
                y0 += RIGA
            break
    if firma:
        HV.text(fr, "@8bititaly", 12, 622)
    return fr
