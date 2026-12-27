"""ALEX DONGHI: il cappello di paglia del Nonno (PROVA 27/12/2026, video "Il vecchio italiano").

Il disegno di Alex non cambia: il cappello si dipinge sopra, nel sistema della testa, con le stesse forme e gli stessi
colori di quello del Nonno (`characters/npc.py`: paglia, nastro nero). Le orecchie restano fuori (Bibbia 2.13): escono
ai lati della cupola, davanti alla paglia, e la tesa ne copre solo la base.
    draw(F, x, g, k, "davanti", cade=0.0, storto=-6, expr=..., opzioni=...)   # cade = quanto è ancora in alto (unità)
"""
from __future__ import annotations

import math

from characters import alex as A
from characters import npc_base as NB
from characters.base import lupo_base_v2 as B

VISTE = {"davanti": ("orecchio sinistro", "orecchio destro"), "34": ("orecchio vicino", "orecchio lontano")}


def draw(F, x, g, k, view="davanti", cade=0.0, storto=-6.0, **kw):
    F.P.setdefault("paglia", NB.P["paglia"])
    F.P.setdefault("nastro", NB.P["scuro"])
    c = A.draw(F, x, g, k, view, **kw)
    with c.under("testa"):
        hx, hy, s = A._head_xy(c)
        cy = hy - (14.5 + cade) * s
        R = lambda pts: B.rotp(pts, storto, hx, cy, s)
        cupola = B.poly(F, R([(-13.5, 1), (-12.5, -9), (-10, -14.5), (-3, -17), (4, -17), (10.5, -14.5), (12.5, -9), (13.5, 1)]))
        nastro = cupola & B.poly(F, R([(-16, -6.5), (16, -6.5), (16, -1), (-16, -1)]))
        B.layer(F, cupola, [(None, "paglia"), (nastro, "nastro")], blur=4 * s, fur=False)
    if cade < 4:
        A.draw(F, x, g, k, view, solo=set(VISTE.get(view, ())), **kw)          # le orecchie davanti alla cupola
    with c.under("testa"):
        tesa = B.oval(F, hx, cy + 1.2 * s, 29 * s, 5.6 * s, storto)
        B.layer(F, tesa, [(None, "paglia")], blur=2.5 * s, fur=False)
        a = math.radians(storto)
        for u in (-0.72, -0.36, 0.0, 0.36, 0.72):                                # intreccio della paglia
            px, py = hx + 29 * u * s * math.cos(a), cy + 2.2 * s + 29 * u * s * math.sin(a)
            m = B.tube(F, [(px - 2.5 * s, py), (px + 2.5 * s, py + 0.3 * s)], [0.45 * s, 0.45 * s])[0] & tesa
            F.rgb[m] = F.P["paglia"][1]
    return c

