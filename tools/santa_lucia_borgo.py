"""Santa Lucia, PEZZO 1: borgo del Nord di notte (0-5 s del video, cartelli 1 e 2).

python3 -m tools.santa_lucia_borgo  ->  output/santa_lucia/pezzo1_borgo.mp4 (+ _contact.png, _frame.png)

Regia:
  0,00-1,90  vista "2D" (focale lunga, lieve avvicinamento): neve che cade, Babbo Natale a braccia incrociate,
             perplesso (punto di domanda). Il bambino spia dalla finestra. Cartello 1.
  1,90-2,50  Lucia ARRIVA DALL'ALTO con le stelline e atterra al centro (sbuffo di neve, Babbo sorpreso "!").
  2,50-2,85  innesco: cartello 2.
  2,85-3,20  SWITCH 3D (0,35 s): orbita verso destra (yaw 0 -> 25, pitch 3 -> 13, mm 120 -> 36).
  3,20-5,00  tenuta eroe: Lucia furba lancia la cenere verso la finestra (3,40-3,85), il bambino si addormenta, "z".
"""
from __future__ import annotations

import math

from characters import chibi as C
from engine.gfx import components as G
from engine.gfx import draw as D
from engine.px import hx
from tools import santa_lucia_common as S

DUR = 5.0
T_DESC, T_LAND, T_SW0, T_SW1 = 1.9, 2.5, 2.85, 3.20
T_THROW, T_HIT = 3.40, 3.85
LX, BX, ALT = 0.0, -4.5, 17.0
CAM_2D = dict(dist=75, pitch=3, yaw=0)
CARD1 = "In tante città del Nord i regali *non* li porta Babbo Natale..."
CARD2 = "...li porta *lei*. E se la spii, ti butta la *cenere negli occhi*."


def altitude(t):
    if t < T_DESC:
        return 40.0
    u = S.ramp(t, T_DESC, T_LAND)
    return ALT * (1 - S.ease_out(u))


SPEC = {
    "place": "borgo", "width": S.W, "height": S.H, "babbo": BX,
    "camera": [
        dict(t=0.0, target=[0, 4.6, 0], mm=120, **CAM_2D),
        dict(t=T_LAND, target=[0, 4.4, 0], mm=128, **CAM_2D),
        dict(t=T_SW0, target=[0, 4.4, 0], mm=128, **CAM_2D),
        dict(t=T_SW1, target=[0.5, 1.8, 0], dist=30, pitch=13, yaw=25, mm=36),
        dict(t=DUR, target=[0.5, 1.8, 0], dist=29, pitch=11, yaw=19, mm=36),
    ],
    "lucia": [{"t": i / 60, "x": LX, "a": altitude(i / 60)} for i in range(int(DUR * 60) + 1)],
}


def lucia(t):
    if t < T_LAND:
        return C.compose(C.SANTA_LUCIA, dict(braccia=("lancio", "lancio"), faccia="calma"))
    if t < T_THROW - 0.15:
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "fianco"), faccia="calma"), blink=3.0 <= t < 3.07)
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
    # bambino alla finestra (dentro il rettangolo della finestra)
    xs = [an[k][0] for k in ("win_bl", "win_br", "win_tl", "win_tr")]
    ys = [an[k][1] for k in ("win_bl", "win_br", "win_tl", "win_tr")]
    clip = (int(min(xs)) + 1, int(min(ys)) + 1, int(max(xs)), int(max(ys)))
    sx, sy = an["davanzale"][:2]
    droop = 0 if t < T_HIT + 0.15 else min(4, int((t - T_HIT - 0.15) * 20))
    S.put_sprite(fr, kid(t), sx, sy + 25 * S.K // 2 + 6, clip=clip, dy=droop)
    # Babbo Natale
    bx, by = an["babbo"][:2]
    S.put_sprite(fr, babbo(t), bx, by)
    if 0.5 <= t < T_LAND - 0.1:
        p = S.ramp(t, 0.5, 0.62)
        S.glyph(fr, "?", int(bx) + 14, int(by - 92 + 2 * math.sin(t * 6) - (1 - p) * 8), D.GOLD, scale=2 if p >= 1 else 3)
    if T_LAND <= t < T_LAND + 0.7:
        G.effect_word(fr, "!", int(bx) + 12, int(by) - 92, S.ramp(t, T_LAND, T_LAND + 0.7))
    # Lucia (arriva dall'alto) + stelline per tutta la scena
    fx, fy = an["piedi"][:2]
    if fy > -10:
        x0, y0 = S.put_sprite(fr, lucia(t), fx, fy)
        S.sparkles(fr, t, fx, fy - 40, rate=9 if T_DESC <= t < T_LAND or t >= T_SW1 else 5)
        hx_, hy_ = C.HAND["lancio"]
        ash(fr, t, (x0 + hx_ * S.K, y0 + hy_ * S.K), (sx, (min(ys) + max(ys)) / 2))
    gx, gy = an["terra"][:2]
    S.puff(fr, t, T_LAND, gx, gy - 2, n=16, spread=44, dur=0.45)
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


def main(out="output/santa_lucia/pezzo1_borgo.mp4"):
    cues = [(0.5, "pop"), (T_DESC, "riser"), (T_LAND, "boom"), (T_LAND + 0.02, "ping"),
            (T_SW0 - 0.02, "whoosh"), (T_SW1, "burst"), (T_THROW, "swish"), (T_HIT, "pop"),
            (T_HIT + 0.35, "tick"), (T_HIT + 0.65, "tick")]
    S.render(out, SPEC, DUR, overlay, cues, nostab=[(T_SW0 - 0.05, T_SW1 + 0.1)], frame_at=4.2,
             title="Santa Lucia - pezzo 1: borgo del Nord")


if __name__ == "__main__":
    main()
