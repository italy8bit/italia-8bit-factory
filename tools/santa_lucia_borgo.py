"""Santa Lucia, PEZZO 1: borgo del Nord di notte (0-6 s del video, cartelli 1 e 2), con VOCE narrante.

python3 -m tools.santa_lucia_borgo  ->  output/santa_lucia/pezzo1_borgo.mp4 (+ _contact.png, _frame.png)

Regia:
  0,00-1,60  vista "2D" (focale lunga, lieve avvicinamento): neve, Babbo Natale (piu' piccolo di Lucia)
             a braccia incrociate e perplesso (?). Il bambino spia dalla finestra. Cartello 1 + voce.
  1,60-1,95  si apre la porta di una stanza accesa: Lucia e' li', come una persona alla porta, e saluta (Babbo "!").
  2,25-2,95  esce e cammina in strada verso di noi. Cartello 2 + voce.
  3,20-3,55  SWITCH 3D (0,35 s): orbita verso destra (yaw 0 -> 25, pitch 3 -> 13, mm 128 -> 36).
  3,55-6,00  tenuta eroe: Lucia furba lancia la cenere verso la finestra, il bambino si addormenta, "z".
Voce: Piper (gratuito, locale), voce femminile italiana "paola" (engine/audio/voice.py).
"""
from __future__ import annotations

import math

from characters import chibi as C
from engine.gfx import components as G
from engine.gfx import draw as D
from engine.px import hx
from tools import santa_lucia_common as S

DUR = 6.0
T_OPEN0, T_OPEN1, T_SEEN, T_STEP, T_OUT = 1.6, 1.95, 1.75, 2.25, 2.95
T_LAND = T_OUT                     # da qui: cartello 2
T_SW0, T_SW1 = 3.2, 3.55
T_THROW, T_HIT = 3.8, 4.25
DOOR_X, LX, BX, FACADE = -1.2, -0.6, -3.9, -3.0
NPC_K = 1.5                        # comparse piu' piccole di Lucia (lei 2x)
CAM_2D = dict(dist=75, pitch=3, yaw=0)
CARD1 = "In tante città del Nord i regali *non* li porta Babbo Natale..."
CARD2 = "...li porta *lei*. E se la spii, ti butta la *cenere negli occhi*."
VOICE = [(0.15, "In tante città del Nord, i regali non li porta Babbo Natale...", 0.82),
         (3.05, "...li porta lei. E se la spii, ti butta la cenere negli occhi!", 0.82)]


def lucia_pos(t):
    """Lucia esce dalla stanza: prima dentro la porta, poi cammina in strada verso di noi."""
    u = S.ramp(t, T_STEP, T_OUT)
    return DOOR_X + (LX - DOOR_X) * u, FACADE - 0.5 + (0.0 - (FACADE - 0.5)) * u


SPEC = {
    "place": "borgo", "width": S.W, "height": S.H, "babbo": BX, "porta": [T_OPEN0, T_OPEN1],
    "camera": [
        dict(t=0.0, target=[0, 4.6, 0], mm=120, **CAM_2D),
        dict(t=T_OUT, target=[0, 4.4, 0], mm=128, **CAM_2D),
        dict(t=T_SW0, target=[0, 4.4, 0], mm=128, **CAM_2D),
        dict(t=T_SW1, target=[0.5, 1.8, 0], dist=30, pitch=13, yaw=25, mm=36),
        dict(t=DUR, target=[0.5, 1.8, 0], dist=29, pitch=11, yaw=19, mm=36),
    ],
    "lucia": [{"t": i / 60, "x": lucia_pos(i / 60)[0], "a": 0.0, "z": lucia_pos(i / 60)[1]}
              for i in range(int(DUR * 60) + 1)],
}


def lucia(t, i):
    if t < T_STEP:          # sulla porta: saluta
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "lancio"), faccia="calma"))
    if t < T_OUT:           # cammina verso di noi (passo: su e giu' di 1 pixel)
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "fianco"), faccia="calma"))
    if t < T_THROW - 0.15:
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "fianco"), faccia="calma"), blink=3.3 <= t < 3.37)
    return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "lancio"), faccia="furba"))


def babbo(t):
    if t < T_LAND:
        return C.compose(C.BABBO_NATALE, dict(braccia="incrociate", faccia="perplessa"), blink=1.3 <= t < 1.37)
    return C.compose(C.BABBO_NATALE, dict(braccia=("fianco", "fianco"), faccia="sorpresa"))


def kid(t):
    asleep = t >= T_HIT + 0.08
    return C.compose(C.BAMBINO, dict(braccia=("fianco", "fianco"), faccia="calma"), blink=asleep or 0.9 <= t < 0.97)


def ash(fr, t, hand, target):
    """La cenere: una nuvoletta di granelli che vola dalla mano alla finestra ad arco."""
    u = S.ramp(t, T_THROW, T_HIT)
    if not 0 < u < 1:
        return
    (x0, y0), (x1, y1) = hand, target
    cols = [hx("#aba1ac"), hx("#817788"), hx("#d1c9cb"), hx("#564a68")]
    for k in range(18):
        v = max(0.0, u - k * 0.025)
        if v <= 0:
            continue
        x = x0 + (x1 - x0) * v + 3 * math.sin(k * 2.1)
        y = y0 + (y1 - y0) * v - 40 * math.sin(math.pi * v) + 3 * math.cos(k * 1.7)
        s = 3 if k < 6 else 2
        D.rect(fr, int(x), int(y), int(x) + s, int(y) + s, cols[k % 4])


def overlay(fr, t, i, an):
    # bambino alla finestra (dentro il rettangolo della finestra), piu' piccolo di Lucia
    xs = [an[k][0] for k in ("win_bl", "win_br", "win_tl", "win_tr")]
    ys = [an[k][1] for k in ("win_bl", "win_br", "win_tl", "win_tr")]
    clip = (int(min(xs)) + 1, int(min(ys)) + 1, int(max(xs)), int(max(ys)))
    sx, sy = an["davanzale"][:2]
    droop = 0 if t < T_HIT + 0.15 else min(3, int((t - T_HIT - 0.15) * 15))
    S.put_sprite(fr, kid(t), sx, sy + 23, clip=clip, dy=droop, k=NPC_K)
    # Babbo Natale (piu' piccolo di Lucia)
    bx, by = an["babbo"][:2]
    S.put_sprite(fr, babbo(t), bx, by, k=NPC_K)
    if 0.5 <= t < T_SEEN:
        p = S.ramp(t, 0.5, 0.62)
        S.glyph(fr, "?", int(bx) + 10, int(by - 72 + 2 * math.sin(t * 6) - (1 - p) * 8), D.GOLD, scale=2 if p >= 1 else 3)
    if T_SEEN <= t < T_SEEN + 0.7:
        G.effect_word(fr, "!", int(bx) + 10, int(by) - 70, S.ramp(t, T_SEEN, T_SEEN + 0.7))
    # Lucia: esce dalla stanza accesa (ritagliata nella porta finche' e' dentro), stelline per tutta la scena
    if t >= T_SEEN:
        fx, fy = an["piedi"][:2]
        dclip = None
        if t < T_STEP + 0.25:
            (x0d, y0d), (x1d, y1d) = an["door_tl"][:2], an["door_br"][:2]
            dclip = (int(min(x0d, x1d)), int(min(y0d, y1d)), int(max(x0d, x1d)) + 1, H_ALL)
        bob = -1 if (T_STEP <= t < T_OUT and (i // 5) % 2) else 0
        x0, y0 = S.put_sprite(fr, lucia(t, i), fx, fy, clip=dclip, dy=bob)
        S.sparkles(fr, t, fx, fy - 40, rate=9 if t >= T_SW1 else 5)
        hx_, hy_ = C.HAND["lancio"]
        ash(fr, t, (x0 + hx_ * S.K, y0 + hy_ * S.K), (sx, (min(ys) + max(ys)) / 2))
    S.puff(fr, t, T_HIT, sx, (min(ys) + max(ys)) / 2, n=16, spread=26, dur=0.5, seed=9,
           cols=("#aba1ac", "#817788", "#d1c9cb"), up=0)
    for k in range(3):                                   # "z" del sonno
        tz = T_HIT + 0.35 + k * 0.3
        if t >= tz:
            u = ((t - tz) % 0.9) / 0.9
            S.glyph(fr, "z", int(max(xs) + 4 + 8 * u + k * 3), int(min(ys) - 4 - 26 * u), D.WHITE, scale=1 + (k == 1))
    S.snow(fr, t)
    # grafica
    G.hud(fr, "SANTA LUCIA", D.GOLD, t / 30.0, "2026")
    G.banner(fr, "NORD ITALIA|*NOTTE DEL 12 DICEMBRE*", 40, S.ramp(t, 0.0, 0.35))
    S.card(fr, CARD1, S.ramp(t, 0.1, 0.3) * (1 - S.ramp(t, T_LAND - 0.15, T_LAND)))
    S.card(fr, CARD2, S.ramp(t, T_LAND + 0.02, T_LAND + 0.2))
    G.signature(fr)


H_ALL = S.H


def main(out="output/santa_lucia/pezzo1_borgo.mp4"):
    cues = [(0.5, "pop"), (T_OPEN0, "swish"), (T_SEEN, "ping"),
            (T_SW0 - 0.02, "whoosh"), (T_SW1, "burst"), (T_THROW, "swish"), (T_HIT, "pop"),
            (T_HIT + 0.35, "tick"), (T_HIT + 0.65, "tick")]
    S.render(out, SPEC, DUR, overlay, cues, nostab=[(T_SW0 - 0.05, T_SW1 + 0.1)], frame_at=2.1, voice=VOICE,
             title="Santa Lucia - pezzo 1: borgo del Nord")


if __name__ == "__main__":
    main()
