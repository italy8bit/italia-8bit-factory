"""ALEX DONGHI: accessori (PROVA, 12/12/2026, video "Who is Alex Donghi?").

Il disegno approvato di Alex (`characters/alex.py`) NON cambia: gli accessori si disegnano sopra, dopo Alex, nel
sistema del pezzo giusto del rig (la testa per gli occhiali, la zampa "presa" per il calice), quindi seguono pose,
viste e specchio. Stesse regole di pittura: forme morbide, luce da alto-sinistra, contorno scuro, pixel interi.

- occhiali(F, ctx, pos): occhiali da sole scuri. pos = "su" (sugli occhi) oppure "giu" (abbassati sul muso: gli
  occhi guardano da sopra). Viste: davanti, 34, profilo.
- spritz(F, x, y, k): calice di spritz senza marchio. La zampa "presa" (senza pollice) stringe lo stelo:
  `presa = Presa(); lupo_mani.Arm(..., "presa", prop=presa)`, si disegna Alex, poi `presa.calice(F)` mette il
  calice davanti (lo stelo passa dietro alle dita).

Foglio di prova: python3 -m characters.alex_accessori -> output/who_is_alex/accessori.png
"""
from __future__ import annotations

import numpy as np

from characters import alex as A
from characters.base import lupo_base_v2 as B

LENTE = B._r("#06060a", "#121220", "#22243a", "#3a3e5e")      # lenti scure con un riflesso blu notte
MONT = B._r("#0c0808", "#1c1416", "#2e2428")                   # montatura nera
VETRO = B._r("#7aa0b0", "#b8d8e0", "#e4f4f8", "#ffffff")       # vetro del calice
SPRITZ = B._r("#8e2a0c", "#c8481a", "#ec6e26", "#fc9a3c", "#ffc070")   # arancio dello spritz
ARANCIA = B._r("#b0500c", "#f08a1c", "#ffc24a", "#fff0b0")


def _ramps(F):
    for n, r in (("lente", LENTE), ("mont", MONT), ("vetro", VETRO), ("spritz", SPRITZ), ("arancia", ARANCIA)):
        F.P.setdefault(n, r)


def _lente(F, cx, cy, rx, ry, k):
    """Una lente: goccia morbida (più larga in alto), con un riflesso obliquo in alto a sinistra."""
    m = B.oval(F, cx, cy, rx, ry) | B.oval(F, cx, cy - 0.35 * ry, rx * 1.06, ry * 0.7)
    v = np.clip(0.9 - (F.Y - (cy - ry)) / (2.2 * ry), 0, 1)
    B.layer(F, m, [(None, "lente")], blur=1.5 * k, fur=False, v=v)
    hl = m & (np.abs((F.X - cx) + (F.Y - cy) + 0.45 * rx) < 0.9 * k) & (F.Y < cy) & (F.X < cx)
    F.rgb[hl] = F.P["white"][1]
    return m


def occhiali(F, c, pos="su"):
    """Occhiali da sole sopra Alex già disegnato (c = Ctx restituito da alex.draw)."""
    _ramps(F)
    x, y, k = A._head_xy(c)
    u = pos if isinstance(pos, (int, float)) else (1.0 if pos == "giu" else 0.0)   # 0 su .. 1 giu (anche a metà)
    pos = "giu" if u >= 0.5 else "su"
    giu = u * (3.6 if c.view == "davanti" else 5.5)       # abbassati: sul dorso del muso
    with c.under("testa"):
        if c.view == "davanti":
            ey = y + (-1.5 + 7.1 * u) * k
            ry = 7.0 - 2.0 * u
            for s in (-1, 1):
                _lente(F, x + s * 10.8 * k, ey, 9.4 * k, ry * k, k)
            br = B.tube(F, [(x - 4 * k, ey - 3.2 * k), (x + 4 * k, ey - 3.2 * k)], [1.1 * k, 1.1 * k])[0]
            st = (B.tube(F, [(x - 18.6 * k, ey - 3.5 * k), (x - 24 * k, ey - 4.5 * k)], [1.0 * k, 1.0 * k])[0] |
                  B.tube(F, [(x + 18.6 * k, ey - 3.5 * k), (x + 24 * k, ey - 4.5 * k)], [1.0 * k, 1.0 * k])[0])
            B.layer(F, br | st, [(None, "mont")], blur=1 * k, fur=False)
        elif c.view == "34":
            ey = y + (-4.5 + 7.5 * u) * k
            ry = 7.0 - 1.6 * u
            nx, fx = x + A.EYE34["vicino"][0] * k, x + A.EYE34["lontano"][0] * k
            _lente(F, nx, ey, 9.2 * k * 0.92, ry * k, k)
            far = _lente(F, fx, ey - 0.5 * k, 9.2 * k * 0.62, (ry - 0.4) * k, k)
            br = B.tube(F, [(nx + 6.5 * k, ey - 3.4 * k), (fx - 4 * k, ey - 3.6 * k)], [1.1 * k, 1.1 * k])[0]
            st = B.tube(F, [(nx - 7 * k, ey - 3.4 * k), (nx - 17 * k, ey - 5.5 * k)], [1.0 * k, 1.0 * k])[0]
            B.layer(F, (br | st) & ~far, [(None, "mont")], blur=1 * k, fur=False)
        else:                                            # profilo: una lente e l'asta verso l'orecchio
            ex, ey = x + A.EYE_SIDE[0] * k, y + (A.EYE_SIDE[1] + giu) * k
            _lente(F, ex + 1.5 * k, ey, 6.4 * k, 7.0 * k, k)
            st = B.tube(F, [(ex - 3.5 * k, ey - 4 * k), (ex - 17 * k, ey - 6 * k)], [1.0 * k, 1.0 * k])[0]
            B.layer(F, st, [(None, "mont")], blur=1 * k, fur=False)


class Presa:
    """Prop "segnaposto" della zampa: si ricorda dove stringe (x, y, k); il calice si disegna dopo Alex."""

    def __init__(self, pieno=1.0):
        self.pieno, self.at = pieno, None

    def __call__(self, F, x, y, k):
        self.at = (x, y, k)

    def calice(self, F):
        if self.at is None:
            return
        x, y, k = self.at
        keep = (F.rgb.copy(), F.alpha.copy())
        spritz(F, x, y, k, self.pieno)
        dita = (np.abs(F.Y - y) < 6.5 * k) & (np.abs(F.X - x) < 9 * k)          # lo stelo passa dietro alle dita
        F.rgb[dita], F.alpha[dita] = keep[0][dita], keep[1][dita]


# pezzi del disegno che stanno DAVANTI agli occhiali (si ridipingono dopo): il naso quando sono abbassati sul muso
# (la punta del muso sporge verso di noi), il braccio vicino che passa davanti al viso.
DOPO = {"davanti": {"su": (), "giu": ("naso",)}, "34": {"su": ("braccio vicino",), "giu": ("braccio vicino",)},
        "profilo": {"su": ("braccio vicino",), "giu": ("braccio vicino",)}}


def draw(F, x, g, k, view, pos="su", **kw):
    """Alex con gli occhiali (pos "su", "giu" o None): stesso alex.draw, con gli occhiali nell'ordine giusto."""
    if pos is None or pos == "" or pos is False:
        return A.draw(F, x, g, k, view, **kw)
    chiave = pos if isinstance(pos, str) else ("giu" if pos >= 0.5 else "su")
    dopo = set(DOPO.get(view, {}).get(chiave, ()))
    tutti = {n for n, _, _ in A.STRATI[view]}
    c = A.draw(F, x, g, k, view, solo=tutti - dopo, **kw)
    occhiali(F, c, pos)
    if dopo:
        A.draw(F, x, g, k, view, solo=dopo, **kw)
    return c


def spritz(F, x, y, k, pieno=1.0):
    """Calice di spritz tenuto per lo stelo (la zampa stringe lo stelo in (x, y)). Niente marchi.
    pieno = quanto è pieno (1 = pieno, 0 = vuoto)."""
    _ramps(F)
    k = k * 1.3                                          # un calice da spritz è grande
    by = y - 17 * k                                      # centro della coppa
    coppa = B.oval(F, x, by, 7.2 * k, 7.6 * k) & (F.Y > by - 6.0 * k)
    stelo = B.tube(F, [(x, by + 6 * k), (x, y + 9 * k)], [1.2 * k, 1.0 * k])[0]
    piede = B.oval(F, x, y + 9.5 * k, 5.2 * k, 1.6 * k)
    B.layer(F, stelo | piede, [(None, "vetro")], blur=1 * k, fur=False, v=np.full(F.X.shape, 0.55, np.float32))
    B.layer(F, coppa, [(None, "vetro")], blur=1.5 * k, fur=False, v=np.full(F.X.shape, 0.72, np.float32))
    liv = by - 6.0 * k + (1 - pieno) * 12 * k + 1.5 * k
    liq = coppa & B.oval(F, x, by, 6.0 * k, 6.4 * k) & (F.Y > liv)
    if liq.any():
        v = np.clip(0.95 - (F.Y - liv) / (12 * k) - np.clip((F.X - x) / (14 * k), 0, 1), 0, 1)
        B.layer(F, liq, [(None, "spritz")], blur=1 * k, fur=False, ink=False, v=v)
        fetta = B.oval(F, x + 5.5 * k, liv + 0.5 * k, 3.6 * k, 3.6 * k) & ~B.oval(F, x + 5.5 * k, liv + 3.4 * k, 4 * k, 2.2 * k)
        B.layer(F, fetta, [(None, "arancia")], blur=1 * k, fur=False, v=np.full(F.X.shape, 0.6, np.float32))
    hl = coppa & (np.abs(F.X - (x - 4.2 * k)) < 0.8 * k) & (F.Y > by - 4 * k) & (F.Y < by + 2 * k)
    F.rgb[hl] = F.P["vetro"][3]


def foglio(out="output/who_is_alex/accessori.png"):
    """Foglio di prova: occhiali su e giù nelle tre viste, il calice, Alex disteso visto dall'alto."""
    from pathlib import Path

    from PIL import Image

    from characters import lupo_mani as M
    PAL = B.palette("notte", eyes="verde")
    W, H = 1200, 420
    F = B.Fig(W, H, PAL)
    F.rgb[:] = (238, 214, 160)
    F.alpha[:] = 0
    k = 1.6
    pr = Presa()
    tiene = {"braccio destro": M.Arm(78, 95, "presa", f2=0.8, prop=pr)}
    casi = [("davanti", "su", "capisci", {}), ("davanti", "giu", "capisci", {}), ("34", "su", "sorriso vero", {}),
            ("34", "giu", "capisci", {}), ("profilo", "su", "sicuro", {}), ("davanti", "su", "sorriso vero", tiene)]
    for i, (v, pos, ex, op) in enumerate(casi):
        draw(F, 100 + i * 200, 400, k, v, pos, expr=ex, opzioni=op)
    pr.calice(F)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(F.rgb).resize((W * 2, H * 2), Image.NEAREST).save(out)
    print("  scritto", out)


if __name__ == "__main__":
    foglio()
