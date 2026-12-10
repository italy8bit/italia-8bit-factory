"""Santa Lucia: prova animata di Venezia con lo switch 2D -> 3D (6 s, 30 fps).

python3 -m tools.santa_lucia_venezia_anim  ->  output/santa_lucia/prova_venezia.mp4 (+ _contact.png, _frame.png)

Regia (reference/switch_2d_3d.md):
  0,00-3,00  vista "2D": camera di lato sul canale (focale lunga) che segue Lucia; lei cammina di profilo,
             PIANO sui PALI in primo piano (un saltello a palo, 6 m in 3 s, 6 fotogrammi a posa). Cartello 9.
             La gondola col gondoliere scivola sul canale.
  3,00-3,35  INNESCO: si ferma, si gira verso di noi (profilo -> davanti).
  3,35-3,70  SWITCH (0,35 s): la camera gira attorno a lei (pitch 3 -> 14, yaw 0 -> -30, mm 90 -> 36).
             Il cartello 9 si sfalda a dither, il contatore corre da 1204 a 1861.
  3,70-6,00  TENUTA EROE: deriva lenta dell'orbita, braccio alzato verso la stazione, cartello 10.
Stelline attorno a Lucia per tutta la scena (piu' fitte nella tenuta eroe).
Banner: VENEZIA + SANTA LUCIA FS (il nome della stazione).
"""
from __future__ import annotations

import math

from characters import chibi as C
from engine.gfx import components as G
from engine.gfx import draw as D
from tools import santa_lucia_common as S

DUR = 6.0
T_STOP, T_TURN, T_SW0, T_SW1 = 3.0, 3.15, 3.35, 3.70
X0, X1 = -18.0, -12.0
CAM_2D = dict(dist=75, pitch=3, yaw=0, mm=90)
SPEC = {
    "place": "venezia", "width": S.W, "height": S.H,
    "camera": [
        dict(t=0.0, target=[X0 + 4, 8.5, 0], **CAM_2D),
        dict(t=1.5, target=[(X0 + X1) / 2 + 3.5, 8.5, 0], **CAM_2D),
        dict(t=T_STOP, target=[X1 + 2.5, 8.5, 0], **CAM_2D),
        dict(t=T_SW0, target=[X1 + 2.5, 8.5, 0], **CAM_2D),
        dict(t=T_SW1, target=[X1, 5.6, 3.0], dist=30, pitch=14, yaw=-30, mm=36),
        dict(t=DUR, target=[X1, 5.6, 3.0], dist=30, pitch=11, yaw=-21, mm=36),
    ],
    "lucia": [],
}
POLE_X0, POLE_STEP, POLE_Z, POLE_TOP = -30.0, 1.5, 4.6, 3.0          # come POLES in world/places/venezia.js


def lucia_pos(t):
    """Lucia cammina sui pali: x lineare, a ogni palo un saltello (cima del palo + arco)."""
    x = X0 + (X1 - X0) * S.ramp(t, 0.0, T_STOP)
    hop = abs(math.sin(math.pi * (x - POLE_X0) / POLE_STEP)) if t < T_STOP else 0.0
    return x, POLE_TOP + 0.5 * hop


for _i in range(int(DUR * 60) + 1):
    _x, _y = lucia_pos(_i / 60)
    SPEC["lucia"].append({"t": _i / 60, "x": _x, "y": _y, "z": POLE_Z})
CARD9 = "...finisce a Costantinopoli, e nel 1204 i *Veneziani* lo *rubano*."
CARD10 = "Per questo la stazione di Venezia si chiama *Santa Lucia*."


def lucia_sprite(t, i):
    if t < T_STOP:
        return C.compose_side(C.SANTA_LUCIA, step=(i // 6) % 4)     # passi piu' lenti: 6 fotogrammi a posa
    if t < T_TURN:
        return C.compose_side(C.SANTA_LUCIA, step=1, bob=False)
    if t < T_SW0:
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "fianco"), faccia="calma"))
    return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "lancio"), faccia="calma"), blink=4.6 <= t < 4.67)


def year(t):
    if t < T_SW0:
        return "1204"
    u = S.ramp(t, T_SW0, T_SW1)
    return f"{int(round(1204 + (1861 - 1204) * u)):04d}"


def overlay(fr, t, i, an):
    fx, fy = an["piedi"][:2]
    S.put_sprite(fr, lucia_sprite(t, i), fx, fy)
    S.sparkles(fr, t, fx, fy - 40, rate=9 if t >= T_SW1 else 5)
    G.hud(fr, "SANTA LUCIA", D.GOLD, 0.6 + 0.1 * t / DUR, year(t))
    G.banner(fr, "VENEZIA|*SANTA LUCIA FS*", 40, 1.0)
    S.card(fr, CARD9, S.ramp(t, 0.0, 0.2) * (1 - S.ramp(t, T_SW0, T_SW0 + 0.2)))
    S.card(fr, CARD10, S.ramp(t, T_SW1 - 0.05, T_SW1 + 0.15))
    G.signature(fr)


def main(out="output/santa_lucia/prova_venezia.mp4"):
    cues = [(T_TURN, "pop"), (T_SW0 - 0.02, "whoosh"), (T_SW1, "burst"), (4.3, "burst"), (5.0, "burst")]
    S.render(out, SPEC, DUR, overlay, cues, nostab=[(T_SW0 - 0.05, T_SW1 + 0.1)], frame_at=4.5,
             title="Santa Lucia - Venezia, switch 2D->3D")


if __name__ == "__main__":
    main()
