"""Santa Lucia, PEZZO 5: il porto di Palermo, cuccia' e arancine, la nave del grano (8 s, testo v6).

python3 -m tools.santa_lucia_palermo  ->  output/santa_lucia/pezzo5_palermo.mp4 (+ _contact.png, _frame.png)

Luogo: world/places/palermo.js (vela a strisce, bandierine, marinai, barchette colorate, cassette di agrumi).
Regia sulla frase v6 "In Sicilia si mangiano cuccia' e arancine, per ricordare la nave di grano che salvo' Palermo":
  0,00-0,50  si schiarisce dal nero (alba dopo la notte del pezzo 4).
  0,60       Lucia SPUNTA DA UN SACCO DI GRANO (fontana di chicchi); 1,0-3,4 giocoliera con tre arancine.
             I poveri, affamati, guardano le arancine ("?"); l'asinello mangia la cuccia'.
  2,20-4,50  arriva la nave del grano e attracca: i poveri esultano, le ciotole si riempiono.
  5,00-5,35  switch 3D, tenuta eroe fino alla fine (il pezzo dopo entra dalla mappa). Gabbiani in cielo.
"""
from __future__ import annotations

import math

import numpy as np

from characters import chibi as C
from engine.gfx import components as G
from engine.gfx import draw as D
from tools import santa_lucia_common as S
from tools import santa_lucia_testo as T

DUR = 8.0
T_FADE, T_POP, T_SHIP0, T_DOCK = 0.5, 0.6, 2.2, 4.5
T_SW0, T_SW1 = 5.0, 5.35
T_JUG, T_JUG_END = 1.0, 3.4
T_GULP = 3.85                       # l'asinello acchiappa l'arancina
NPC_K = 1.5
SACK_X, SACK_Z, SACK_H = -1.2, 0.2, 1.05
PUNTI = {"povero": [1.6, 0, 1.2], "povera": [2.8, 0, 1.0], "asino": [-6.6, 0, 0.6]}
VOICE = [(0.5, T.battuta("cuccia")[1], None, T.STILE)]
CARDS = [c.strip() for c in T.battuta("cuccia")[2].split("|")]
ARANCINA, ARANCINA_L = D.hx("#e0a048"), D.hx("#f8dc98")


def lucia_a(t):
    if t < T_POP:
        return -1.2
    u = S.ramp(t, T_POP, T_POP + 0.3)
    return -1.2 + (SACK_H + 0.9 - -1.2) * S.ease_out(u) if u < 1 else SACK_H + 0.9 * max(0.0, 1 - (t - T_POP - 0.3) / 0.15) ** 2


def ship_x(t):
    return 18 - 14 * S.ease_out(S.ramp(t, T_SHIP0, T_DOCK))


SPEC = {
    "place": "palermo", "width": S.W, "height": S.H, "punti": PUNTI,
    "camera": [
        dict(t=0.0, target=[-0.5, 4.6, 0], dist=75, pitch=3, yaw=0, mm=118),
        dict(t=T_SW0, target=[-0.3, 4.6, 0], dist=75, pitch=3, yaw=0, mm=124),
        dict(t=T_SW1, target=[SACK_X + 0.6, 2.2, SACK_Z + 0.5], dist=23, pitch=10, yaw=-24, mm=36),
        dict(t=DUR, target=[SACK_X + 0.8, 2.2, SACK_Z + 0.5], dist=21, pitch=9, yaw=-18, mm=36),
    ],
    "lucia": [dict(t=i / 60, x=SACK_X, a=lucia_a(i / 60), z=SACK_Z) for i in range(int(DUR * 60) + 1)],
    "nave": [dict(t=i / 30, x=ship_x(i / 30)) for i in range(int(DUR * 30) + 1)],
}


def lucia(t, i):
    if not T_JUG <= t < T_JUG_END:
        wave = t >= T_DOCK and (i // 8) % 2
        arms = ("su", "su") if t < T_JUG or wave else ("fianco", "su")
        return C.compose(C.SANTA_LUCIA, dict(braccia=arms, faccia="felice"))
    up = (i // 7) % 2
    return C.compose(C.SANTA_LUCIA, dict(braccia=("lancio", "fianco") if up else ("fianco", "lancio"), faccia="furba"),
                     blink=2.6 <= t < 2.67)


def poor(char, t, k):
    happy = t >= T_DOCK + 0.1 * k
    if happy:
        arms = ("su", "su") if (int(t * 4) + k) % 2 == 0 else ("lancio", "lancio")
        return C.compose(char, dict(braccia=arms, faccia="felice"))
    return C.compose(char, dict(braccia=("fianco", "fianco"), faccia="perplessa"))


def arancina(fr, x, y):
    x, y = int(x), int(y)
    m = D.disc_mask(5)
    D.blit(fr, D.dilate(m, 1), x - 6, y - 6, D.INK)
    D.blit(fr, m, x - 5, y - 5, ARANCINA)
    D.rect(fr, x - 3, y - 3, x - 1, y - 1, ARANCINA_L)
    D.rect(fr, x + 1, y + 2, x + 3, y + 4, D.hx("#a8561e"))


def juggle(fr, t, cx, cy):
    """Tre arancine a cascata sopra la testa (periodo 0,9 s)."""
    for k in range(3):
        ph = ((t - T_JUG) / 0.9 + k / 3) % 1.0
        side = 1 if int((t - T_JUG) / 0.9 + k / 3) % 2 else -1
        x = cx + side * (26 - 52 * ph)
        y = cy - 64 * 4 * ph * (1 - ph)
        arancina(fr, x, y)


def gulls(fr, t):
    """Tre gabbiani a "v" che planano in cielo (ali su e giu')."""
    for k in range(3):
        x = (40 + k * 110 + t * (14 + 5 * k)) % (S.W + 40) - 20
        y = 120 + k * 28 + 6 * math.sin(t * 1.3 + k)
        up = int(t * 5 + k) % 2
        for sd in (-1, 1):
            for q in range(5):
                yy = int(y - (q if up else q // 2) + (2 if not up and q > 2 else 0))
                xx = int(x + sd * q)
                if 0 <= xx < S.W and 0 <= yy < S.H:
                    fr[yy, xx] = D.WHITE if q < 4 else D.INK


def bowl(fr, x, y, full):
    D.rect(fr, x - 8, y - 5, x + 9, y + 1, D.INK)
    D.rect(fr, x - 7, y - 4, x + 8, y, D.hx("#cc7c56"))
    if full:
        D.rect(fr, x - 6, y - 6, x + 7, y - 4, D.INK)
        D.rect(fr, x - 5, y - 6, x + 6, y - 4, D.hx("#f2dcb6"))


def overlay(fr, t, i, an):
    # asinello che mangia la cuccia' (testa su e giu')
    ax, ay = an["asino"][:2]
    happy = T_GULP <= t < T_GULP + 0.6
    S.put_sprite(fr, C.compose_quad(C.ASINELLO, (i // 3) % 2 if happy else 0), ax, ay,
                 dy=(-4 if (i // 3) % 2 else 0) if happy else (2 if (i // 9) % 2 else 0), k=NPC_K)
    # i due poveri con la ciotola: vuota (brontola) -> piena dopo la nave
    for k, (name, char) in enumerate((("povero", C.POVERO), ("povera", C.POVERA))):
        px, py = an[name][:2]
        S.put_sprite(fr, poor(char, t, k), px, py, k=NPC_K)
        bowl(fr, int(px) + 14, int(py) - 2, full=t >= T_DOCK + 0.6)
        if 1.0 <= t < T_DOCK and int(t * 2 + k) % 3 == 0:
            S.glyph(fr, "?", int(px), int(py - 70), D.GOLD)
    # Lucia: dentro il sacco finche' non spunta (ritagliata al bordo del sacco)
    lx, ly = an["piedi"][:2]
    sy = int(an["sacco"][1])
    inside = t < T_POP + 0.25
    if t >= T_POP - 0.05:
        x0, y0 = S.put_sprite(fr, lucia(t, i), lx, ly, clip=(0, 0, S.W, sy) if inside else None)
        S.sparkles(fr, t, lx, ly - 40, rate=9 if t >= T_SW1 else 5)
    if T_POP <= t < T_POP + 0.6:                                     # fontana di chicchi di grano
        S.puff(fr, t, T_POP, lx, sy - 6, n=22, seed=6, spread=36, dur=0.6, cols=("#f4dc3c", "#e0a048"), up=1.2)
    if T_JUG <= t < T_JUG_END:
        juggle(fr, t, lx, ly - 50)
    # SORPRESA (12/12): l'ultima arancina scappa e l'asinello la acchiappa al volo
    u = S.ramp(t, T_JUG_END, T_GULP)
    if 0 < u < 1:
        tx, ty = ax + 22, ay - 38
        arancina(fr, lx + (tx - lx) * u, (ly - 50) + ((ty) - (ly - 50)) * u - 70 * math.sin(math.pi * u))
    if t >= T_GULP:
        S.puff(fr, t, T_GULP, ax + 22, ay - 36, n=10, seed=3, spread=14, dur=0.3, cols=("#e0a048", "#f8dc98"), up=0.6)
        if t < T_GULP + 0.9:
            G.effect_word(fr, "!", max(int(ax) + 18, 26), int(ay) - 66, S.ramp(t, T_GULP, T_GULP + 0.9))
    gulls(fr, t)
    # grafica
    G.hud(fr, "SANTA LUCIA", D.GOLD, S.progress("palermo", t), "1646")
    S.banner(fr, "PALERMO|*ANNO 1646*", 40, S.ramp(t, 0.3, 0.6))
    S.card(fr, CARDS[0], S.ramp(t, 0.55, 0.7) * (1 - S.ramp(t, 2.85, 3.0)))
    S.card(fr, CARDS[1], S.ramp(t, 3.0, 3.15) * (1 - S.ramp(t, 4.65, 4.8)))
    S.card(fr, CARDS[2], S.ramp(t, 4.8, 4.95))
    G.signature(fr)
    if t < T_FADE:                                                   # alba: dal nero a dither
        m = S.BAY >= t / T_FADE
        fr[m] = (fr[m] * 0.15).astype(np.uint8)


def main(out="output/santa_lucia/pezzo5_palermo.mp4"):
    cues = [(0.0, "riser"), (T_POP, "pop"), (T_POP + 0.05, "burst"), (T_SHIP0, "whoosh"), (T_DOCK, "boom"),
            (T_DOCK + 0.1, "ping"), (T_SW0 - 0.02, "whoosh"), (T_SW1, "burst")] + \
           [(T_JUG + k * 0.3, "tick") for k in range(8)] + [(T_JUG_END, "swish"), (T_GULP, "pop"), (T_GULP + 0.1, "ping")]
    S.render(out, SPEC, DUR, overlay, cues, nostab=[(0, T_FADE), (T_SW0 - 0.05, T_SW1 + 0.1)],
             frame_at=2.5, title="Santa Lucia - pezzo 5: Palermo", voice=VOICE)


if __name__ == "__main__":
    main()
