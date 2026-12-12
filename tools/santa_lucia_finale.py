"""Santa Lucia, PEZZO 8 (finale): torna la notte nel borgo del Nord (5 s, testo v6 "finale").

python3 -m tools.santa_lucia_finale  ->  output/santa_lucia/pezzo8_finale.mp4 (+ _contact.png, _frame.png)

Regia sulla frase "Stanotte lascia carote e fieno per l'asinello, e vai a letto: passa solo se dormi!":
  0,00-0,35  si schiarisce dal nero: borgo di notte, neve. Davanti alla finestra del bambino: carote e fieno.
  0,20-1,90  Lucia arriva IN GROPPA ALL'ASINELLO da sinistra (lui trotta, lei saluta).
  1,90-3,40  l'asinello mangia (testa giu', carote e fieno spariscono a morsi). Il bambino guarda ("!"),
             sbadiglia e si addormenta ("z").
  3,40-3,75  switch 3D; tenuta eroe: Lucia felice, occhiolino. Ultimi 0,4 s: buio (il video riparte dalla mappa).
"""
from __future__ import annotations

import math

import numpy as np

from characters import chibi as C
from engine.gfx import components as G
from engine.gfx import draw as D
from tools import santa_lucia_common as S
from tools import santa_lucia_testo as T

DUR = 5.0
T_FADE, T_IN0, T_STOP = 0.35, 0.2, 1.9
T_EAT0, T_EAT1 = 2.0, 3.3
T_SEE, T_SLEEP = 2.2, 3.05
T_SW0, T_SW1 = 3.4, 3.75
T_WINK = 4.2
T_OUT = 4.45
X0, X1, FOOD_X, FOOD_Z = -9.0, 0.7, 1.75, 0.4
NPC_K = 1.5
CAM_2D = dict(dist=75, pitch=3, yaw=0)
VOICE = [(0.3, T.battuta("finale")[1], None, T.STILE)]
CARDS = [c.strip() for c in T.battuta("finale")[2].split("|")]


def donkey_x(t):
    return X0 + (X1 - X0) * S.ease_out(S.ramp(t, T_IN0, T_STOP))


SPEC = {
    "place": "borgo", "width": S.W, "height": S.H, "babbo": FOOD_X,
    "camera": [
        dict(t=0.0, target=[0.3, 4.6, 0], mm=118, **CAM_2D),
        dict(t=T_SW0, target=[0.5, 4.5, 0], mm=126, **CAM_2D),
        dict(t=T_SW1, target=[1.2, 1.6, 0.3], dist=27, pitch=12, yaw=22, mm=36),
        dict(t=DUR, target=[1.2, 1.6, 0.3], dist=25, pitch=10, yaw=17, mm=36),
    ],
    "lucia": [dict(t=i / 60, x=donkey_x(i / 60), a=0.0, z=0.3) for i in range(int(DUR * 60) + 1)],
}

CARROT, CARROT_D, LEAF = D.hx("#f08a2c"), D.hx("#b44a14"), D.hx("#7cba44")
HAY, HAY_D, HAY_L = D.hx("#e8c050"), D.hx("#a87c28"), D.hx("#fceb7d")


def food(fr, x, y, left):
    """Fieno e carote disegnati a scala 1 su un foglietto e incollati a scala 2 (come Lucia)."""
    pad = np.full((30, 44, 3), 255, np.uint8)
    pad[:, :, 1] = 0
    _food(pad, 18, 24, left)
    key = (pad[:, :, 0] == 255) & (pad[:, :, 1] == 0) & (pad[:, :, 2] == 255)
    big, bm = np.repeat(np.repeat(pad, 2, 0), 2, 1), ~np.repeat(np.repeat(key, 2, 0), 2, 1)
    x0, y0 = int(x) - 36, int(y) - 48
    ys, xs = slice(max(y0, 0), min(y0 + 60, S.H)), slice(max(x0, 0), min(x0 + 88, S.W))
    sub, m = big[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0], bm[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    fr[ys, xs][m] = sub[m]


def _food(fr, x, y, left):
    x, y = int(x), int(y)
    r = np.random.default_rng(11)
    w = int(22 * left)
    if w > 1:                                   # fieno: si accorcia mangiato da sinistra
        h = max(3, int(13 * left))
        for dx in range(w):
            hh = int(h * math.sqrt(max(0.0, 1 - ((dx - w / 2) / (w / 2 + 1)) ** 2))) + 1
            D.rect(fr, x + 2 + dx, y - hh - 1, x + 3 + dx, y + 1, D.INK)
            for dy in range(hh):
                c = HAY_L if (dx + 2 * dy) % 5 == 0 else (HAY_D if r.random() < 0.3 else HAY)
                D.rect(fr, x + 2 + dx, y - dy, x + 3 + dx, y - dy + 1, c)
    n = 3 if left > 0.66 else 2 if left > 0.33 else 1 if left > 0.05 else 0
    for k in range(n):                          # carote sdraiate davanti al fieno
        cx, cy = x - 8 + k * 7, y + 2 - (k % 2)
        D.rect(fr, cx - 1, cy - 2, cx + 9, cy + 3, D.INK)
        D.rect(fr, cx, cy - 1, cx + 8, cy + 2, CARROT)
        D.rect(fr, cx + 6, cy - 1, cx + 8, cy, CARROT_D)
        D.rect(fr, cx - 3, cy - 3, cx, cy - 1, LEAF)
        D.rect(fr, cx - 3, cy + 1, cx - 1, cy + 2, LEAF)


def kid(t):
    if t < T_SEE:
        return C.compose(C.BAMBINO, dict(braccia=("fianco", "fianco"), faccia="calma"), blink=0.9 <= t < 0.97)
    if t < T_SLEEP:
        return C.compose(C.BAMBINO, dict(braccia=("fianco", "su"), faccia="sorpresa"))
    return C.compose(C.BAMBINO, dict(braccia=("fianco", "fianco"), faccia="calma"), blink=True)


def lucia(t, i):
    if t < T_STOP:          # arriva salutando
        arms = ("fianco", "su") if (i // 8) % 2 else ("fianco", "lancio")
        return C.compose(C.SANTA_LUCIA, dict(braccia=arms, faccia="felice", gambe="seduta"))
    if t < T_SW1:           # indica la finestra: "vai a letto!"
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "lancio"), faccia="calma",
                                             gambe="seduta2" if (i // 10) % 2 else "seduta"))
    if T_WINK <= t < T_WINK + 0.25:
        return C.compose(C.SANTA_LUCIA, dict(braccia=("su", "su"), faccia="furba", gambe="seduta"))
    return C.compose(C.SANTA_LUCIA, dict(braccia=("su", "su"), faccia="felice", gambe="seduta"))


def head_down(img_alpha, down):
    """Asinello che mangia: abbassa testa e collo (colonne a destra) di 'down' pixel."""
    img, a = img_alpha
    img, a = img.copy(), a.copy()
    if down:
        cols = slice(31, 48)
        img[:, cols] = np.roll(img[:, cols], down, axis=0)
        a[:, cols] = np.roll(a[:, cols], down, axis=0)
        a[:down, cols] = False
        img[37:, cols] = 0
        a[38:, cols] = False
    return img, a


def overlay(fr, t, i, an):
    # bambino alla finestra
    xs = [an[k][0] for k in ("win_bl", "win_br", "win_tl", "win_tr")]
    ys = [an[k][1] for k in ("win_bl", "win_br", "win_tl", "win_tr")]
    clip = (int(min(xs)) + 1, int(min(ys)) + 1, int(max(xs)), int(max(ys)))
    sx, sy = an["davanzale"][:2]
    droop = 0 if t < T_SLEEP + 0.1 else min(3, int((t - T_SLEEP - 0.1) * 15))
    S.put_sprite(fr, kid(t), sx, sy + 23, clip=clip, dy=droop, k=NPC_K)
    if T_SEE <= t < T_SEE + 0.6:
        G.effect_word(fr, "!", int(sx), int(min(ys)) - 14, S.ramp(t, T_SEE, T_SEE + 0.6))
    for k in range(3):                                   # "z" del sonno
        tz = T_SLEEP + 0.25 + k * 0.3
        if t >= tz:
            u = ((t - tz) % 0.9) / 0.9
            S.glyph(fr, "z", int(max(xs) + 4 + 8 * u + k * 3), int(min(ys) - 4 - 26 * u), D.WHITE, scale=1 + (k == 1))
    # carote e fieno (ancora "babbo" = punto a terra del cibo)
    fx_, fy_ = an["babbo"][:2]
    left = 1 - S.ramp(t, T_EAT0, T_EAT1)
    food(fr, fx_, fy_, round(left * 6) / 6)
    # asinello con Lucia in groppa
    px, py = an["piedi"][:2]
    moving = T_IN0 <= t < T_STOP
    step = (i // 4) % 2 if moving else 0
    hop = -2 if moving and (i // 4) % 2 else 0
    eating = T_EAT0 <= t < T_EAT1 + 0.1
    down = (8 if (i // 5) % 2 else 5) if eating else 0
    donkey = head_down(C.compose_quad(C.ASINELLO, step), down)
    S.put_sprite(fr, donkey, px, py, dy=hop, still=True)
    for k in range(3):                                   # briciole di fieno mentre mangia
        if eating and (i + k * 3) % 9 < 4:
            D.rect(fr, int(fx_) - 14 + 8 * k, int(fy_) - 16 - 2 * (i % 4), int(fx_) - 11 + 8 * k, int(fy_) - 13 - 2 * (i % 4), HAY_L)
    lx, ly = px - 4 * S.K, py - 17 * S.K + hop          # seduta sulla coperta rossa
    S.put_sprite(fr, lucia(t, i), lx, ly, still=True)
    S.sparkles(fr, t, lx, ly - 30, rate=9 if t >= T_SW1 else 5)
    S.snow(fr, t)
    # grafica
    G.hud(fr, "SANTA LUCIA", D.GOLD, S.progress("finale", t), "2026")
    if t < T_SW1:
        G.banner(fr, "NOTTE DEL 12 DICEMBRE|*TUTTI A LETTO!*", 40, S.ramp(t, 0.15, 0.5))
    else:                                                # 12/12: domanda per i commenti
        G.banner(fr, "E DA TE|*CHI LI PORTA?*", 40, S.ramp(t, T_SW1, T_SW1 + 0.25))
    S.card(fr, CARDS[0], S.ramp(t, 0.35, 0.55) * (1 - S.ramp(t, 2.6, 2.75)))
    S.card(fr, CARDS[1], S.ramp(t, 2.75, 2.9))
    G.signature(fr)
    # entrata dal nero (dither Bayer)
    if t < T_FADE:
        fr[S.BAY < 1 - S.ramp(t, 0.0, T_FADE)] = 0
    # LOOP (12/12): il finale si scioglie nel PRIMO fotogramma del video (mappa + domanda): l'ultimo
    # fotogramma e' identico al primo, cosi' il video riparte senza stacco
    if t >= T_OUT:
        first = loop_frame()
        m = S.BAY < S.ramp(t, T_OUT, DUR - 1 / 30)
        fr[m] = first[m]


_FIRST = []


def loop_frame():
    """Il primo fotogramma del video: Venezia a t=0 (mondo 3D + grafica, con la domanda d'aggancio)."""
    if not _FIRST:
        from tools import santa_lucia_venezia as VZ
        now = S.NOW[0]
        f = S.still_frames(VZ.SPEC, [0.0], VZ.overlay)[0][1]
        S.NOW[0] = now
        S.G.W, S.G.H = S.W, S.H
        _FIRST.append(f)
    return _FIRST[0]


def main(out="output/santa_lucia/pezzo8_finale.mp4"):
    cues = [(0.25, "pop"), (0.6, "tick"), (1.0, "tick"), (1.4, "tick"), (T_STOP, "pop"),
            (T_EAT0 + 0.1, "click"), (T_EAT0 + 0.5, "click"), (T_EAT0 + 0.9, "click"), (T_SEE, "ping"),
            (T_SLEEP + 0.25, "tick"), (T_SW0 - 0.02, "whoosh"), (T_SW1, "burst"), (T_WINK, "ping"), (T_OUT, "swish")]
    loop_frame()                                          # primo fotogramma del video (Venezia), calcolato prima
    S.render(out, SPEC, DUR, overlay, cues, nostab=[(T_SW0 - 0.05, T_SW1 + 0.1)], frame_at=4.0, voice=VOICE,
             title="Santa Lucia - pezzo 8: finale nel borgo")


if __name__ == "__main__":
    main()
