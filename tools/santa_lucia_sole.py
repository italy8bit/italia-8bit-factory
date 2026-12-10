"""Santa Lucia 60 s, PEZZO 4: "il giorno piu' corto" (scena 6, 5,5 s: da 29,5 a 35,0).

python3 -m tools.santa_lucia_sole  ->  output/santa_lucia/pezzo4_sole.mp4 (+ _contact.png, _frame.png)

Luogo: world/places/collina.js (collinetta sul mare). Tre passate (giorno, tramonto, notte) con la stessa camera,
fuse a dither Bayer: il cielo passa dal giorno alla notte mentre Lucia tira giu' il sole.
  0,00-0,80  la camera scende dal cielo (sole alto) e trova Lucia in cima alla collina.
  0,80-1,15  lancia il lazo: il cappio vola e si stringe attorno al sole (ingresso nuovo: col lazo).
  1,40-3,30  cinque strattoni: il sole scende a scatti, il cielo diventa tramonto.
  3,50       il sole finisce in mare (spruzzo), notte lampo, si accendono le stelle.
  3,90-4,25  switch 3D sotto le stelle, Lucia esulta. L'asinello sbuca da dietro il pagliaio.
"""
from __future__ import annotations

import math

import numpy as np

from characters import chibi as C
from engine import web3d
from engine.gfx import components as G
from engine.gfx import draw as D
from tools import santa_lucia_common as S
from tools import santa_lucia_testo as T

DUR = 5.5
T_TILT, T_THROW0, T_THROW1 = 0.8, 0.8, 1.15
TUGS = [1.4, 1.85, 2.3, 2.75, 3.15]
SUN_Y = [30, 22, 15.5, 10, 5.5, 2.0]
T_PLOP, T_SW0, T_SW1 = 3.5, 3.9, 4.25
NPC_K = 1.5
LX, LA, LZ = 3.2, 3.4, -2.0
VOICE = [(0.3, T.battuta("sole")[1], None, T.STILE)]
CARDS = [c.strip() for c in T.battuta("sole")[2].split("|")]
ROPE, ROPE_D = D.hx("#ca8c43"), D.hx("#7d580e")


def sun_y(t):
    if t < TUGS[0]:
        return SUN_Y[0]
    for k, tk in enumerate(TUGS):
        nxt = TUGS[k + 1] if k + 1 < len(TUGS) else T_PLOP
        if t < nxt:
            u = S.ease_out(S.ramp(t, tk, tk + 0.18))
            return SUN_Y[k] + (SUN_Y[k + 1] - SUN_Y[k]) * u
    u = S.ramp(t, T_PLOP, T_PLOP + 0.25)
    return SUN_Y[-1] - 18 * u * u


def mix(t):
    """(u1, u2): giorno->tramonto e tramonto->notte."""
    return S.ramp(t, 1.4, 3.0), S.ramp(t, T_PLOP - 0.1, T_PLOP + 0.5)


SPEC = {
    "place": "collina", "width": S.W, "height": S.H,
    "camera": [
        dict(t=0.0, target=[1.0, 16.0, 0], dist=75, pitch=3, yaw=0, mm=120),
        dict(t=T_TILT, target=[1.0, 6.5, 0], dist=75, pitch=3, yaw=0, mm=120),
        dict(t=T_SW0, target=[1.0, 6.5, 0], dist=75, pitch=3, yaw=0, mm=124),
        dict(t=T_SW1, target=[LX - 0.5, LA + 1.0, LZ + 0.5], dist=23, pitch=10, yaw=25, mm=36),
        dict(t=DUR, target=[LX - 0.5, LA + 1.0, LZ + 0.5], dist=21, pitch=9, yaw=19, mm=36),
    ],
    "lucia": [dict(t=0, x=LX, a=LA, z=LZ)],
    "sole": [dict(t=i / 60, y=sun_y(i / 60)) for i in range(int(DUR * 60) + 1)],
}


def frames(times):
    """Tre passate (giorno, tramonto, notte) fuse a dither: soglia Bayer fissa sullo schermo."""
    srcs = [web3d.frames(dict(SPEC, fase=f), times) for f in ("giorno", "tramonto", "notte")]
    for t, a, b, c in zip(times, *srcs):
        u1, u2 = mix(t)
        out = a.copy()
        m1, m2 = S.BAY < u1, S.BAY < u2
        out[m1] = b[m1]
        out[m2] = c[m2]
        yield out


def tug(t):
    """0..1: quanto e' piegata all'indietro (picco subito dopo ogni strattone)."""
    return max((math.exp(-((t - tk - 0.06) / 0.09) ** 2) for tk in TUGS), default=0.0)


def lucia(t, i):
    if t < T_THROW0:
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "fianco"), faccia="furba"))
    if t < T_PLOP:
        arms = ("lancio", "lancio") if tug(t) > 0.3 else ("lancio", "fianco")
        face = "arrabbiata" if tug(t) > 0.3 else "furba"
        return C.compose(C.SANTA_LUCIA, dict(braccia=arms, faccia=face))
    up = (i // 6) % 2 == 0
    return C.compose(C.SANTA_LUCIA, dict(braccia=("su", "su") if up else ("lancio", "lancio"), faccia="felice"))


def stars(fr, t, an, u):
    """Stelline del cielo (solo sopra l'orizzonte), si accendono a dither e brillano; seguono la camera."""
    if u <= 0:
        return
    hx, hy = an["orizzonte"][:2]
    rng = np.random.default_rng(41)
    for k in range(90):
        sx, sy, ph = rng.uniform(-200, 560), rng.uniform(-260, -6), rng.uniform(0, 6.3)
        x, y = int(sx + hx - 88), int(sy + hy)
        if not (0 <= x < S.W - 1 and 30 <= y < hy - 3) or rng.random() > u:
            continue
        tw = math.sin(t * 7 + ph)
        col = D.WHITE if tw > -0.2 else D.GOLD_L
        fr[y, x] = col
        if tw > 0.75 and k % 4 == 0:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                fr[y + dy, x + dx] = D.GOLD_L


def overlay(fr, t, i, an):
    u1, u2 = mix(t)
    stars(fr, t, an, u2)
    # asinello: sbuca da dietro il pagliaio (si vede solo a destra del suo bordo)
    px, py = an["pagliaio_dx"][:2]
    peek = 1 - abs(((t + 0.6) % 2.4) / 1.2 - 1)
    S.put_sprite(fr, C.compose_quad(C.ASINELLO, 0), px - 34 + 40 * min(1.0, peek * 1.6), py,
                 clip=(int(px), 0, S.W, S.H), k=NPC_K)
    # Lucia in cima alla collina (si piega all'indietro a ogni strattone)
    lx, ly = an["piedi"][:2]
    lean = int(round(4 * tug(t))) if T_THROW1 <= t < T_PLOP else 0
    hop = int(round(6 * abs(math.sin((t - T_PLOP) * 9)))) if t >= T_PLOP + 0.2 else 0
    x0, y0 = S.put_sprite(fr, lucia(t, i), lx + lean, ly, dy=-hop)
    hx, hy = x0 + (C.CX - C.HAND["lancio"][0]) * S.K, y0 + C.HAND["lancio"][1] * S.K
    S.sparkles(fr, t, lx, ly - 40, rate=10 if t >= T_PLOP else 5)
    # lazo: il cappio vola verso il sole, poi la corda tesa (si allenta fra uno strattone e l'altro)
    sx, sy = an["sole"][:2]
    sr = abs(an["sole"][1] - an["sole_top"][1])
    if T_THROW0 <= t < T_PLOP:
        u = S.ease_out(S.ramp(t, T_THROW0, T_THROW1))
        ex, ey = hx + (sx - hx) * u, hy + (sy - hy) * u - 60 * math.sin(math.pi * u)
        loop_r = (sr + 5) if u >= 1 else 8
        sag = 0 if tug(t) > 0.3 else 10
        if u >= 1:                                                    # la corda arriva al bordo del cappio
            dx_, dy_ = hx - sx, hy - sy
            n_ = math.hypot(dx_, dy_) or 1
            ex, ey = sx + dx_ / n_ * loop_r, sy + dy_ / n_ * loop_r
        hor_y = an["orizzonte"][1]
        pts = [(hx + (ex - hx) * q, hy + (ey - hy) * q + sag * math.sin(math.pi * q)) for q in np.linspace(0, 1, 9)]
        for (a, b), (c, d) in zip(pts, pts[1:]):
            for dy, col in ((-1, D.INK), (2, D.INK), (0, ROPE), (1, ROPE_D)):
                D.line(fr, a, b + dy, c, d + dy, col)
        for k in range(48):
            a = k * 2 * math.pi / 48
            x, y = ex + math.cos(a) * loop_r, (ey if u < 1 else sy) + math.sin(a) * loop_r * (1 if u >= 1 else 0.5)
            if u >= 1:
                x = sx + math.cos(a) * loop_r
            if u >= 1 and y > hor_y - 1:                                 # sotto l'orizzonte: il cappio e' in mare
                continue
            D.rect(fr, int(x) - 1, int(y) - 1, int(x) + 2, int(y) + 2, D.INK)
            D.rect(fr, int(x), int(y), int(x) + 1, int(y) + 1, ROPE)
    if T_PLOP <= t < T_PLOP + 0.6:                                         # spruzzo dove il sole tocca il mare
        ox, oy = an["orizzonte"][:2]
        S.puff(fr, t, T_PLOP, ox, oy - 2, n=16, seed=12, spread=30, dur=0.55, cols=("#fff6ec", "#7cc8e0"), up=0.9)
    # grafica
    G.hud(fr, "SANTA LUCIA", D.GOLD, S.progress("sole", t), "1312")
    G.banner(fr, "SICILIA|*IL TRAMONTO*", 40, S.ramp(t, 0.2, 0.5))
    S.card(fr, CARDS[0], S.ramp(t, 0.35, 0.5) * (1 - S.ramp(t, 2.6, 2.75)))
    S.card(fr, CARDS[1], S.ramp(t, 2.75, 2.9))
    G.signature(fr)


def main(out="output/santa_lucia/pezzo4_sole.mp4"):
    cues = [(0.0, "whoosh"), (T_THROW0, "swish"), (T_THROW1, "pop")] + [(tk, "tick") for tk in TUGS] + \
           [(T_PLOP, "boom"), (T_PLOP + 0.05, "tapestop"), (T_PLOP + 0.3, "ping"), (T_SW0 - 0.02, "whoosh"),
            (T_SW1, "burst")]
    S.render(out, SPEC, DUR, overlay, cues, nostab=[(0, T_TILT + 0.1), (1.3, 3.9), (T_SW0 - 0.05, T_SW1 + 0.1)],
             frame_at=2.4, title="Santa Lucia - pezzo 4: il giorno piu' corto", voice=VOICE, frames=frames)


if __name__ == "__main__":
    main()
