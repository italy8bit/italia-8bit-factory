"""Santa Lucia, PEZZO 5: il porto di Palermo, la nave del grano, cuccia' e arancine (scena 7, 10 s).

python3 -m tools.santa_lucia_palermo  ->  output/santa_lucia/pezzo5_palermo.mp4 (+ _contact.png, _frame.png)

Luogo: world/places/palermo.js. Regia (sulla frase v5: "niente pane e niente pasta... la nave di grano... cuccia'
e arancine!"):
  0,00-0,50  si schiarisce dal nero (alba dopo la notte del pezzo 4).
  0,60-3,40  due poveri affamati con le ciotole vuote (pancia che brontola: "?"). La nave entra da destra.
  3,60       la nave attracca: i poveri esultano.
  3,90       Lucia SPUNTA DA UN SACCO DI GRANO (fontana di chicchi) e ci resta sopra in piedi.
  4,40-4,75  switch 3D, tenuta eroe; 6,70-7,05 ritorno al 2D.
  7,10-10,0  Lucia fa la giocoliera con tre arancine. L'asinello mangia la cuccia' dalla ciotola.
"""
from __future__ import annotations

import math

import numpy as np

from characters import chibi as C
from engine.gfx import components as G
from engine.gfx import draw as D
from tools import santa_lucia_common as S
from tools import santa_lucia_testo as T

DUR = 10.0
T_FADE, T_SHIP0, T_DOCK, T_POP = 0.5, 0.8, 3.6, 3.9
T_SW0, T_SW1, T_BACK0, T_BACK1 = 4.4, 4.75, 6.7, 7.05
T_JUG = 7.1
NPC_K = 1.5
SACK_X, SACK_Z, SACK_H = -1.2, 0.2, 1.05
PUNTI = {"povero": [1.6, 0, 1.2], "povera": [2.8, 0, 1.0], "asino": [-6.6, 0, 0.6]}
VOICE = [(0.5, T.BATTUTE[6][1], None, T.STILE)]
CARDS = [c.strip() for c in T.BATTUTE[6][2].split("|")]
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
        dict(t=T_SW1, target=[SACK_X - 0.3, 2.2, SACK_Z + 0.5], dist=23, pitch=10, yaw=25, mm=36),
        dict(t=T_BACK0, target=[SACK_X - 0.3, 2.2, SACK_Z + 0.5], dist=22, pitch=9, yaw=17, mm=36),
        dict(t=T_BACK1, target=[-0.5, 4.6, 0], dist=75, pitch=3, yaw=0, mm=120),
        dict(t=DUR, target=[-0.8, 4.4, 0], dist=75, pitch=3, yaw=0, mm=128),
    ],
    "lucia": [dict(t=i / 60, x=SACK_X, a=lucia_a(i / 60), z=SACK_Z) for i in range(int(DUR * 60) + 1)],
    "nave": [dict(t=i / 30, x=ship_x(i / 30)) for i in range(int(DUR * 30) + 1)],
}


def lucia(t, i):
    if t < T_JUG:
        arms = ("su", "su") if t < T_POP + 0.8 or (T_SW1 <= t < T_BACK0 and (i // 8) % 2) else ("fianco", "su")
        return C.compose(C.SANTA_LUCIA, dict(braccia=arms, faccia="felice"))
    up = (i // 7) % 2
    return C.compose(C.SANTA_LUCIA, dict(braccia=("lancio", "fianco") if up else ("fianco", "lancio"), faccia="furba"),
                     blink=8.6 <= t < 8.67)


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


def bowl(fr, x, y, full):
    D.rect(fr, x - 8, y - 5, x + 9, y + 1, D.INK)
    D.rect(fr, x - 7, y - 4, x + 8, y, D.hx("#cc7c56"))
    if full:
        D.rect(fr, x - 6, y - 6, x + 7, y - 4, D.INK)
        D.rect(fr, x - 5, y - 6, x + 6, y - 4, D.hx("#f2dcb6"))


def overlay(fr, t, i, an):
    # asinello che mangia la cuccia' (testa su e giu')
    ax, ay = an["asino"][:2]
    S.put_sprite(fr, C.compose_quad(C.ASINELLO, 0), ax, ay, dy=2 if (i // 9) % 2 else 0, k=NPC_K)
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
        S.sparkles(fr, t, lx, ly - 40, rate=9 if T_SW1 <= t < T_BACK0 else 5)
    if T_POP <= t < T_POP + 0.6:                                     # fontana di chicchi di grano
        S.puff(fr, t, T_POP, lx, sy - 6, n=22, seed=6, spread=36, dur=0.6, cols=("#f4dc3c", "#e0a048"), up=1.2)
    if t >= T_JUG:
        juggle(fr, t, lx, ly - 50)
    # grafica
    G.hud(fr, "SANTA LUCIA", D.GOLD, (35.0 + t) / 60.0, "1646")
    G.banner(fr, "PALERMO|*ANNO 1646*", 40, S.ramp(t, 0.3, 0.6))
    S.card(fr, CARDS[0], S.ramp(t, 0.6, 0.75) * (1 - S.ramp(t, 3.45, 3.6)))
    S.card(fr, CARDS[1], S.ramp(t, 3.6, 3.75) * (1 - S.ramp(t, 6.85, 7.0)))
    S.card(fr, CARDS[2], S.ramp(t, 7.0, 7.15))
    G.signature(fr)
    if t < T_FADE:                                                   # alba: dal nero a dither
        m = S.BAY >= t / T_FADE
        fr[m] = (fr[m] * 0.15).astype(np.uint8)


def main(out="output/santa_lucia/pezzo5_palermo.mp4"):
    cues = [(0.0, "riser"), (T_SHIP0, "whoosh"), (T_DOCK, "boom"), (T_DOCK + 0.1, "ping"), (T_POP, "pop"),
            (T_POP + 0.05, "burst"), (T_SW0 - 0.02, "whoosh"), (T_SW1, "burst"), (T_BACK0, "whoosh")] + \
           [(T_JUG + k * 0.3, "tick") for k in range(9)]
    S.render(out, SPEC, DUR, overlay, cues, nostab=[(0, T_FADE), (T_SW0 - 0.05, T_SW1 + 0.1), (T_BACK0 - 0.05, T_BACK1 + 0.1)],
             frame_at=8.0, title="Santa Lucia - pezzo 5: Palermo", voice=VOICE)


if __name__ == "__main__":
    main()
