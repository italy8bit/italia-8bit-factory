"""Santa Lucia 60 s, PEZZO 2: Siracusa, anno 304 (scene 2 e 3 della sceneggiatura v3, 11,5 s: da 7,0 a 18,5).

python3 -m tools.santa_lucia_siracusa  ->  output/santa_lucia/pezzo2_siracusa.mp4 (+ _contact.png, _frame.png)

Regia:
  0,00-0,30  entrata con un lampo di sole a dither (12/12: tolto il REWIND, rubava spazio alla scena);
             solo il contatore in alto corre da 2026 a 304.
  1,00-1,75  Lucia SPUNTA da dietro la casetta bassa (si vede solo sopra il tetto) e si guarda intorno.
  1,75-2,25  salta e si SIEDE sul bordo del tetto, gambe che dondolano.
  2,60-2,95  switch 3D sul tetto; tenuta eroe. Su "luce": raggi dorati e lampo.
  7,30-7,65  ritorno alla vista 2D.
  7,70-8,20  salta giu' in strada; 8,3-9,4 lancia monete ai due poveri (contenti).
  9,6-11,5   il fidanzato, arrabbiato, la indica: "!".
L'asinello sbircia da dietro il muretto (tormentone). Voce provvisoria: stile "racconto" (si sceglie dopo).
"""
from __future__ import annotations

import math

from characters import chibi as C
from engine.gfx import components as G
from engine.gfx import draw as D
from tools import santa_lucia_common as S
from tools import santa_lucia_testo as T

DUR = 13.3
T_REW = 0.3
T_PEEK0, T_PEEK1, T_SIT = 1.0, 1.75, 2.25
T_SW0, T_SW1, T_BACK0, T_BACK1 = 2.6, 2.95, 7.95, 8.30
T_LUCE = 7.35
T_SWING0, T_SWING1 = 5.0, 5.35                 # cambi d'inquadratura ogni 3-4 s (attenzione)
T_PUSH0, T_PUSH1 = 10.45, 10.7
T_DOWN0, T_DOWN1 = 8.35, 8.85
T_COIN0, T_COIN1 = 8.95, 10.1
T_ANGRY, T_POINT = 10.6, 11.9
NPC_K = 1.5
LOW_X, LOW_H, FACADE, BACK_Z = 0.5, 3.4, -3.0, -8.6
ROOF = LOW_H + 0.22
STREET_X = -1.2
PUNTI = {"povero": [1.9, 0, 0.6], "povera": [3.0, 0, 0.3], "fidanzato": [-4.3, 0, 0.5], "asino": [5.4, 0, -2.2]}
VOICE = [(0.85, T.battuta("siracusa")[1], None, T.STILE), (8.1, T.battuta("poveri")[1], None, T.STILE)]
CARDS = [c.strip() for c in T.battuta("siracusa")[2].split("|")] + [c.strip() for c in T.battuta("poveri")[2].split("|")]


def lucia_pos(t):
    """(x, a, z): dietro la casa -> spunta -> salto sul tetto (seduta) -> salto giu' in strada."""
    if t < T_PEEK0:
        return LOW_X, -3.0, BACK_Z
    if t < T_PEEK1:
        u = S.ease_out(S.ramp(t, T_PEEK0, T_PEEK0 + 0.3))
        return LOW_X, -3.0 + 4.4 * u, BACK_Z
    if t < T_SIT:
        u = S.ramp(t, T_PEEK1, T_SIT)
        return LOW_X, 1.4 + (ROOF - 1.4) * u + 2.2 * math.sin(math.pi * u), BACK_Z + (FACADE - BACK_Z) * u
    if t < T_DOWN0:
        return LOW_X, ROOF, FACADE
    if t < T_DOWN1:
        u = S.ramp(t, T_DOWN0, T_DOWN1)
        return LOW_X + (STREET_X - LOW_X) * u, ROOF * (1 - u) + 1.4 * math.sin(math.pi * u), FACADE + 3.0 * u
    return STREET_X, 0.0, 0.0


SPEC = {
    "place": "siracusa", "width": S.W, "height": S.H, "punti": PUNTI,
    "camera": [
        dict(t=0.0, target=[0.3, 4.6, 0], dist=75, pitch=3, yaw=0, mm=120),
        dict(t=T_SW0, target=[0.3, 4.6, 0], dist=75, pitch=3, yaw=0, mm=124),
        dict(t=T_SW1, target=[LOW_X, 3.2, -3.0], dist=30, pitch=12, yaw=-25, mm=36),
        dict(t=T_SWING0, target=[LOW_X, 3.2, -3.0], dist=29, pitch=11, yaw=-21, mm=36),
        dict(t=T_SWING1, target=[LOW_X, 3.4, -3.0], dist=25, pitch=17, yaw=24, mm=36),     # 12/12: giro dall'altra parte
        dict(t=T_BACK0, target=[LOW_X, 3.4, -3.0], dist=24, pitch=15, yaw=19, mm=36),
        dict(t=T_BACK1, target=[0.0, 4.6, 0], dist=75, pitch=3, yaw=0, mm=120),
        dict(t=T_PUSH0, target=[-0.4, 4.6, 0], dist=75, pitch=3, yaw=0, mm=122),
        dict(t=T_PUSH1, target=[-2.6, 3.6, 0.5], dist=75, pitch=3, yaw=0, mm=170),     # 12/12: stacco sul fidanzato
        dict(t=DUR, target=[-2.7, 3.6, 0.5], dist=75, pitch=3, yaw=0, mm=176),
    ],
    "lucia": [dict(zip(("x", "a", "z"), lucia_pos(i / 60)), t=i / 60) for i in range(int(DUR * 60) + 1)],
}


def lucia(t, i):
    if t < T_SIT:
        face = "occhi_chiusi" if 1.45 <= t < 1.52 else "calma"
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "fianco"), faccia=face))
    if t < T_DOWN0:
        legs = "seduta" if (i // 8) % 2 == 0 else "seduta2"
        arms = ("su", "su") if T_LUCE <= t < T_LUCE + 0.6 else ("fianco", "fianco")
        return C.compose(C.SANTA_LUCIA, dict(braccia=arms, faccia="felice", gambe=legs))
    if t < T_DOWN1:
        return C.compose(C.SANTA_LUCIA, dict(braccia=("lancio", "lancio"), faccia="felice"))
    arms = ("fianco", "lancio") if T_COIN0 <= t < T_COIN1 + 0.2 else ("fianco", "fianco")
    return C.compose(C.SANTA_LUCIA, dict(braccia=arms, faccia="calma"), blink=12.3 <= t < 12.37)


def poor(char, t, k):
    got = t >= T_COIN0 + 0.4 + 0.3 * k
    return C.compose(char, dict(braccia=("su", "su") if got else ("fianco", "fianco"), faccia="felice" if got else "calma"))


def fiance(t):
    if t < T_POINT:
        return C.compose(C.FIDANZATO, dict(braccia="incrociate", faccia="arrabbiata" if t >= T_ANGRY else "calma"))
    return C.compose(C.FIDANZATO, dict(braccia=("fianco", "lancio"), faccia="arrabbiata"))


def counter(t):
    if t >= T_REW:
        return " 304"
    u = S.ease_out(S.ramp(t, 0.0, T_REW))
    return f"{int(round(2026 + (304 - 2026) * u)):4d}"


def overlay(fr, t, i, an):
    # asinello: sbircia da dietro il muretto (solo sopra il bordo)
    ax, ay = an["asino"][:2]
    wy = int(min(an["muretto_sx"][1], an["muretto_dx"][1]))
    peek = 0 if (t % 2.0) < 1.4 else 6
    S.put_sprite(fr, C.compose_quad(C.ASINELLO, 0, blanket=False), ax, ay, clip=(0, 0, S.W, wy), dy=peek, k=NPC_K)
    # poveri e fidanzato (piu' piccoli)
    for k, (name, char) in enumerate((("povero", C.POVERO), ("povera", C.POVERA))):
        S.put_sprite(fr, poor(char, t, k), *an[name][:2], k=NPC_K)
    fx_, fy_ = an["fidanzato"][:2]
    S.put_sprite(fr, fiance(t), fx_, fy_, k=NPC_K)
    if t >= T_POINT:
        G.effect_word(fr, "!", int(fx_) + 6, int(fy_) - 70, S.ramp(t, T_POINT, T_POINT + 0.8), color=D.RED)
    # Lucia: dietro la casa e' ritagliata sopra il tetto; seduta = gambe sul bordo
    lx, ly = an["piedi"][:2]
    x, a, z = lucia_pos(t)
    clip = (0, 0, S.W, int(an["tetto_dietro"][1])) if z < BACK_Z + 0.6 else None
    sit = T_SIT <= t < T_DOWN0
    x0, y0 = S.put_sprite(fr, lucia(t, i), lx, ly, clip=clip, dy=16 if sit else 0)
    cy = ly - 40 + (16 if sit else 0)
    S.sparkles(fr, t, lx, cy, rate=9 if T_SW1 <= t < T_BACK0 else 5)
    S.rays(fr, lx, y0 + 6, S.ramp(t, T_LUCE, T_LUCE + 0.6))
    # monete ai poveri
    if T_COIN0 <= t < T_COIN1 + 0.4:
        hx_, hy_ = C.HAND["lancio"]
        hx, hy = x0 + hx_ * S.K, y0 + hy_ * S.K
        for k in range(6):
            tgt = an["povero" if k % 2 == 0 else "povera"]
            u = S.ramp(t, T_COIN0 + k * 0.15, T_COIN0 + k * 0.15 + 0.45)
            if 0 < u < 1:
                tx, ty = tgt[0], tgt[1] - 50
                S.coin(fr, hx + (tx - hx) * u, hy + (ty - hy) * u - 40 * math.sin(math.pi * u))
    # grafica
    G.hud(fr, "SANTA LUCIA", D.GOLD, S.progress("siracusa", t), counter(t))
    G.banner(fr, "SIRACUSA|*ANNO 304*", 40, S.ramp(t, T_REW, T_REW + 0.35))
    S.card(fr, CARDS[0], S.ramp(t, 1.0, 1.2) * (1 - S.ramp(t, 5.0, 5.15)))
    S.card(fr, CARDS[1], S.ramp(t, 5.15, 5.3) * (1 - S.ramp(t, T_BACK0, T_BACK0 + 0.15)))
    S.card(fr, CARDS[2], S.ramp(t, 8.1, 8.25) * (1 - S.ramp(t, 10.4, 10.55)))
    S.card(fr, CARDS[3], S.ramp(t, 10.55, 10.7))
    if t < T_REW:                                          # lampo di sole a dither
        fr[S.BAY >= S.ramp(t, 0.0, T_REW)] = D.hx("#fff6ec")
    G.signature(fr)


def main(out="output/santa_lucia/pezzo2_siracusa.mp4"):
    cues = [(0.0, "ping"), (0.05, "swish"), (T_PEEK0, "pop"), (T_SIT, "pop"), (T_SW0 - 0.02, "whoosh"),
            (T_SW1, "burst"), (T_LUCE, "ping"), (T_LUCE + 0.1, "burst"), (T_BACK0, "whoosh"), (T_DOWN1, "pop"),
            (T_COIN0, "ping"), (T_COIN0 + 0.3, "ping"), (T_COIN0 + 0.6, "ping"), (T_POINT, "boom"), (T_SWING0, "swish"), (T_PUSH0, "swish")]
    S.render(out, SPEC, DUR, overlay, cues, nostab=[(0, T_REW), (T_SW0 - 0.05, T_SW1 + 0.1), (T_BACK0 - 0.05, T_BACK1 + 0.1), (T_SWING0 - 0.05, T_SWING1 + 0.1), (T_PUSH0 - 0.05, T_PUSH1 + 0.1)],
             frame_at=3.6, title="Santa Lucia - pezzo 2: Siracusa", voice=VOICE)


if __name__ == "__main__":
    main()
