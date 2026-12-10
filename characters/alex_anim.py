"""ALEX DONGHI, animazione fase 1: "fermo ma vivo" (respiro, ciglia, coda a frusta, orecchie).

Un'animazione è fatta di POSE CHIAVE sulle battute (120 BPM: 1 battuta = 15 fotogrammi = 0,5 s); in mezzo il
programma calcola le pose con partenze e arrivi morbidi. I movimenti (clip) si ripetono senza scatti (il loop
torna identico al fotogramma 0) e SI SOMMANO: ognuno tocca i suoi pezzi della gerarchia di `characters/alex.py`.
Regole pixel art: spostamenti a pixel interi, ogni posa tenuta 2 fotogrammi ("a due"), tutto ridisegnato.

Uso: python3 -m characters.alex_anim -> output/alex/07_fermo_vivo.mp4 + 07_fermo_vivo.png
"""
from __future__ import annotations

import math

import numpy as np

from characters import alex as A
from characters.base import lupo_base_v2 as B

FPS, BPM = 30, 120
FPB = FPS * 60 // BPM            # fotogrammi per battuta (15)
LOOP = 8                         # battute del loop (4 s)


# ---------------------------------------------------------------------------
# POSE CHIAVE: {pezzo: [(battuta, (dx, dy, gradi)), ...]} su un loop di LOOP battute (l'ultima chiave si
# collega alla prima). "orecchio*" vale per tutte e due le orecchie (vicino/lontano o sinistro/destro).
# ---------------------------------------------------------------------------
def _ease(u):
    return u * u * (3 - 2 * u)                       # partenza e arrivo morbidi


def chiave(keys, b, loop=LOOP):
    """Valore (dx, dy, gradi) alla battuta b (anche frazionaria) da una lista di chiavi periodica."""
    keys = sorted(keys)
    b = b % loop
    for i, (b0, v0) in enumerate(keys):
        b1, v1 = keys[(i + 1) % len(keys)]
        span = (b1 - b0) % loop or loop
        if 0 <= (b - b0) % loop < span:
            u = _ease(((b - b0) % loop) / span)
            return tuple(a + (c - a) * u for a, c in zip(v0, v1))
    return keys[0][1]


def _onda(ampiezza, ritardo=0.0, giri=2):
    """Chiavi di un dondolio (giri per loop), spostato di `ritardo` battute: serve alla frusta della coda."""
    n = 2 * giri
    return [((i * LOOP / n + ritardo) % LOOP, (0, 0, ampiezza * (1 if i % 2 == 0 else -1))) for i in range(n)]


CLIP = {
    # il busto sale di 1 px a metà respiro: testa, braccia e foulard lo seguono (figli)
    "respiro": {"busto": [(0, (0, 0, 0)), (2, (0, -1, 0)), (4, (0, 0, 0)), (6, (0, -1, 0))]},
    # coda a frusta: base, metà e punta con lo stesso dondolio ma in ritardo (gli angoli si sommano lungo la catena)
    "coda": {"coda": _onda(5, 0.0), "coda2": _onda(5, 0.35), "coda3": _onda(6, 0.7)},
    # piccolo scatto delle orecchie dopo il battito di ciglia
    "orecchie": {"orecchio*": [(0, (0, 0, 0)), (5.4, (0, 0, 0)), (5.6, (0, 0, -6)), (6.0, (0, 0, 0))]},
}
# battito di ciglia: (battuta di inizio, fotogrammi). Ogni fotogramma: socchiuso, chiuso, chiuso, socchiuso
CIGLIA = ((1.0, 8), (5.0, 8), (5.6, 8))
CIGLIA_LID = (0.55, 1.0, 1.0, 0.55)


def _q(v, k):
    """Spostamento arrotondato a pixel interi di schermo (niente mezzi pixel che tremolano)."""
    return round(v * k) / k


def posa(view, f, k, clips=("respiro", "coda", "orecchie")):
    """Posa al fotogramma f (somma dei clip). Ogni posa resta 2 fotogrammi."""
    b = (f - f % 2) / FPB
    nomi = A.GERARCHIA[view]
    out = {}
    for cl in clips:
        for pezzo, keys in CLIP[cl].items():
            dx, dy, dg = chiave(keys, b)
            bersagli = [n for n in nomi if n.startswith(pezzo[:-1])] if pezzo.endswith("*") else \
                [pezzo] if pezzo in nomi else []
            for n in bersagli:
                s = -1 if ("lontano" in n or "destro" in n) else 1          # le due orecchie si aprono in specchio
                a = out.get(n, (0, 0, 0))
                out[n] = (a[0] + dx, a[1] + dy, a[2] + (dg * s if pezzo.endswith("*") else dg))
    return {n: (_q(dx, k), _q(dy, k), round(dg, 1)) for n, (dx, dy, dg) in out.items()
            if (dx, dy, dg) != (0, 0, 0)}


def palpebra(f):
    """0 = aperto, 0..1 = socchiuso, 1 = chiuso."""
    f -= f % 2
    for b0, n in CIGLIA:
        i = f - round(b0 * FPB)
        if 0 <= i < n:
            return CIGLIA_LID[min(i // 2, len(CIGLIA_LID) - 1)]
    return 0.0


def espressione(f, base="sicuro"):
    e = dict(B.EXPR[base])
    lid = palpebra(f)
    if lid >= 1.0:
        e["eyes"] = "closed"
    elif lid > 0:
        e["lid"] = max(e.get("lid", 0.0), lid)
    return e


def frame(view, f, x, g, k, W, H, specchio=False, P=None):
    F = B.Fig(W, H, P or B.palette("notte", eyes="verde"))
    A.draw(F, x, g, k, view, posa=posa(view, f, k), expr=espressione(f), specchio=specchio)
    return F.rgb


VISTE = (("davanti", 70), ("34", 66), ("profilo", 74))
PW, PH, G0, K0 = 140, 236, 226, 1.0


def fotogramma(f):
    return np.concatenate([frame(v, f, x, G0, K0, PW, PH) for v, x in VISTE], axis=1)


def main(path="output/alex/07_fermo_vivo"):
    from PIL import Image
    from engine.video import VideoWriter, probe
    N = LOOP * FPB
    frames = [fotogramma(f) for f in range(N)]
    fine = fotogramma(N)
    diff = int((fine != frames[0]).any(axis=2).sum())
    print(f"  loop: pixel diversi tra fotogramma 0 e {N}: {diff}")
    assert diff == 0
    H_, W_ = frames[0].shape[:2]
    vw = VideoWriter(path + ".mp4", size=(W_, H_), scale=4)
    for _ in range(3):
        for fr in frames:
            vw.write(fr)
    vw.close()
    # foglio: un fotogramma ogni 4 della vista davanti (prima metà) per vedere respiro e ciglia
    pick = [frames[i][:, :PW] for i in range(0, N, 8)]
    rows = [np.concatenate(pick[i:i + 8], axis=1) for i in range(0, len(pick), 8)]
    wmax = max(r.shape[1] for r in rows)
    rows = [np.pad(r, ((0, 0), (0, wmax - r.shape[1]), (0, 0)), mode="edge") for r in rows]
    sh = np.concatenate(rows, axis=0)
    Image.fromarray(sh).resize((sh.shape[1] * 2, sh.shape[0] * 2), Image.NEAREST).save(path + ".png")
    print(" ", path + ".mp4", probe(path + ".mp4"))
    print(" ", path + ".png")


if __name__ == "__main__":
    main()
