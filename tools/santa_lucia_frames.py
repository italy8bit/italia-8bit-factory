"""Santa Lucia: 3 fotogrammi di prova (niente video) per vedere il look della sceneggiatura v2.

python3 -m tools.santa_lucia_frames  ->  output/santa_lucia/prova_cartello_02.png, _05.png, _10.png
                                          e output/santa_lucia/prova_3_cartelli.png (affiancati)
Impaginazione: HUD (y 6-26), banner luogo (y 32), scena (y 72-300), cartello di testo 2x (y 306-380),
firma in basso. Lucia chibi ingrandita 3x nella griglia nativa 270x480.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from characters import chibi as C
from engine.gfx import components as G
from engine.gfx import draw as D
from engine.px import BAYER4, hx

W, H = 270, 480
GROUND = 298
K = 3
YY, XX = np.mgrid[0:H, 0:W]
BAY = BAYER4[YY % 4, XX % 4]
INK = hx("#140c10")


# ---------------------------------------------------------------------------
# Primitive (contorno nero come gli sprite chibi)
# ---------------------------------------------------------------------------
def fill(f, m, col, outline=False):
    if outline:
        d = m.copy()
        d[1:] |= m[:-1]
        d[:-1] |= m[1:]
        d[:, 1:] |= m[:, :-1]
        d[:, :-1] |= m[:, 1:]
        f[d & ~m] = INK
    f[m] = hx(col)


def R(x0, y0, x1, y1):
    return (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)


def tri(x0, x1, ytop, ybase):
    """Tetto: triangolo con base da x0 a x1."""
    cx = (x0 + x1) / 2
    half = (x1 - x0) / 2
    t = (YY - ytop) / max(1, ybase - ytop)
    return (YY >= ytop) & (YY < ybase) & (np.abs(XX + 0.5 - cx) <= half * t)


def disc(cx, cy, r, sy=1.0):
    return ((XX + 0.5 - cx) ** 2 + ((YY + 0.5 - cy) / sy) ** 2) <= r * r


def sky(f, cols, y0, y1):
    """Cielo a bande con retino Bayer tra una banda e l'altra."""
    n = len(cols) - 1
    t = np.clip((YY - y0) / max(1, y1 - y0), 0, 0.999) * n
    i = np.floor(t + (BAY - 0.5) * 0.9).clip(0, n).astype(int)
    pal = np.stack([hx(c) for c in cols])
    m = (YY >= y0) & (YY < y1)
    f[m] = pal[i[m]]


def stars(f, n, y0, y1, seed=3):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, y = int(r.integers(0, W)), int(r.integers(y0, y1))
        f[y, x] = hx("#ffffff") if r.random() < 0.7 else hx("#ffd860")


def windows(f, x0, y0, cols, rows, lit, seed=1, w=6, h=8, gx=11, gy=14):
    r = np.random.default_rng(seed)
    for j in range(rows):
        for i in range(cols):
            x, y = x0 + i * gx, y0 + j * gy
            on = r.random() < lit
            fill(f, R(x, y, x + w, y + h), "#ffc850" if on else "#2a2a48", outline=True)
            if on:
                f[y:y + 2, x:x + w] = hx("#fff0a0")


def sprite(f, char, pose, cx, ground, k=K, clip=None, flip=False):
    img, a = C.compose(char, pose)
    if flip:
        img, a = img[:, ::-1], a[:, ::-1]
    big = np.repeat(np.repeat(img, k, 0), k, 1)
    ba = np.repeat(np.repeat(a, k, 0), k, 1)
    x0 = cx - C.W * k // 2
    y0 = ground - 37 * k
    h, w = ba.shape
    m = np.zeros((H, W), bool)
    ys, xs = slice(max(0, y0), min(H, y0 + h)), slice(max(0, x0), min(W, x0 + w))
    m[ys, xs] = ba[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    if clip is not None:
        m &= clip
    canvas = np.zeros((H, W, 3), np.uint8)
    canvas[ys, xs] = big[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    f[m] = canvas[m]
    return x0, y0


def shadow(f, cx, w=60):
    m = disc(cx, GROUND + 1, w / 2, 0.12) & (YY > GROUND - 2)
    f[m] = (f[m] * 0.6).astype(np.uint8)


# ---------------------------------------------------------------------------
# Paesaggi
# ---------------------------------------------------------------------------
def borgo_notte(f):
    sky(f, ["#070a22", "#0e1640", "#1c2a64", "#2c3e82"], 0, GROUND)
    stars(f, 80, 60, 200)
    fill(f, disc(214, 96, 14), "#fff4c8", outline=True)            # luna
    fill(f, disc(220, 92, 11), "#0e1640")                           # falce
    # colline innevate lontane
    hill = (YY > 200 + 14 * np.sin(XX / 30.0)) & (YY < GROUND)
    fill(f, hill, "#5a6aa8")
    # case (contorno nero, tetti con neve)
    houses = [(-6, 70, 150, "#c8743c"), (62, 128, 132, "#d8a050"), (124, 196, 160, "#b85a3a"),
              (190, 276, 140, "#d89058")]
    for i, (x0, x1, top, col) in enumerate(houses):
        fill(f, R(x0, top, x1, GROUND), col, outline=True)
        fill(f, R(x1 - 4, top, x1, GROUND), "#8a4a2a")   # ombra a destra
        fill(f, tri(x0 - 6, x1 + 6, top - 26, top + 1), "#6a2a20", outline=True)
        fill(f, tri(x0 - 4, x1 + 4, top - 24, top - 16) | R(x0 - 6, top - 2, x1 + 6, top + 1), "#eef2ff")
        windows(f, x0 + 8, top + 14, max(1, (x1 - x0 - 10) // 14), 3, 0.55, seed=i, gx=14, gy=24)
    # neve a terra e strada
    fill(f, R(0, GROUND - 4, W, H), "#d8e0f8")
    f[(YY >= GROUND + 2) & (YY < GROUND + 6) & (BAY > 0.5)] = hx("#a8b4e0")
    f[(YY >= GROUND - 4) & (YY < GROUND - 3)] = hx("#ffffff")
    # fiocchi di neve
    r = np.random.default_rng(9)
    for _ in range(60):
        x, y = int(r.integers(0, W)), int(r.integers(70, GROUND))
        f[y:y + 2, x:x + 2] = hx("#ffffff")


def siracusa_giorno(f):
    sky(f, ["#3a8ee0", "#5aa8f0", "#8cc8fa", "#c8e6ff"], 0, 210)
    # nuvole a blocchi
    for cx, cy, s in [(60, 110, 1.0), (200, 90, 0.8)]:
        fill(f, disc(cx, cy, 16 * s, 0.5) | disc(cx + 16 * s, cy - 4, 12 * s, 0.6) | disc(cx - 16 * s, cy + 2, 10 * s, 0.6),
             "#ffffff", outline=True)
    # mare a bande
    sky(f, ["#1c5aa8", "#2a74c4", "#3c90d8"], 210, 246)
    for y in range(214, 246, 6):
        f[y, (XX[y] // 9 + y) % 4 == 0] = hx("#9ad0f8")
    # tempio greco a sinistra (colonne doriche)
    fill(f, R(4, 150, 128, 160), "#f0dcb0", outline=True)            # trabeazione
    fill(f, tri(0, 132, 128, 151), "#e8d0a0", outline=True)           # frontone
    for i in range(6):
        x = 10 + i * 20
        fill(f, R(x, 160, x + 10, 262), "#f4e4c0", outline=True)
        f[160:262, x + 7:x + 10] = hx("#c8ae80")
        fill(f, R(x - 2, 158, x + 12, 163), "#e8d0a0", outline=True)
    fill(f, R(0, 262, 136, 272), "#d8c090", outline=True)             # basamento
    # ulivo a destra
    fill(f, R(222, 200, 230, 272), "#6a4a2a", outline=True)
    for cx, cy, r in [(214, 190, 18), (238, 182, 20), (226, 168, 16), (250, 200, 14)]:
        fill(f, disc(cx, cy, r, 0.7), "#6a8a3a", outline=True)
    for cx, cy, r in [(210, 186, 8), (234, 176, 9), (224, 162, 6)]:
        fill(f, disc(cx, cy, r, 0.7), "#8aaa50")
    # piazza in pietra calda
    fill(f, R(0, 246, W, H), "#e0c08a")
    fill(f, R(0, 246, W, 250), "#c8a070")
    for y in range(254, H, 10):
        f[y, :] = hx("#c8a070")
        for x in range((y // 10) % 2 * 12, W, 24):
            f[y:y + 10, x] = hx("#c8a070")


def venezia_sera(f):
    sky(f, ["#2a1a5a", "#6a2a78", "#c8506a", "#f89060", "#ffc070"], 0, 200)
    stars(f, 18, 60, 110, seed=5)
    # stazione: edificio lungo e basso, moderno
    fill(f, R(20, 150, 250, 228), "#e8dcc4", outline=True)
    fill(f, R(20, 150, 250, 160), "#c8b89c")
    for i in range(9):
        x = 30 + i * 24
        fill(f, R(x, 166, x + 14, 210), "#ffc860", outline=True)       # vetrate accese
        f[166:170, x:x + 14] = hx("#fff0a0")
    fill(f, R(20, 210, 250, 228), "#b8a888", outline=True)
    # campanile lontano a destra
    fill(f, R(252, 96, 266, 228), "#c86a48", outline=True)
    fill(f, tri(250, 268, 76, 97), "#4a8a6a", outline=True)
    # banchina e canale
    fill(f, R(0, 228, W, 240), "#a89c8c", outline=True)
    sky(f, ["#3a2a6a", "#2a2a5a", "#1e2448"], 240, GROUND + 40)
    for y in range(244, GROUND + 40, 5):                               # riflessi delle vetrate
        for i in range(9):
            x = 30 + i * 24 + (y // 5 % 2) * 2
            f[y, x:x + 10] = hx("#e8a050")
    # gondola
    hull = (R(150, 262, 236, 272) | tri(136, 164, 248, 263) & (XX < 152) | R(232, 250, 238, 266)
            | R(236, 246, 244, 252))
    fill(f, hull, "#1a1420", outline=True)
    f[264:266, 156:230] = hx("#c8a040")                                # filo d'oro
    fill(f, R(196, 240, 200, 262), "#c8a040", outline=True)            # remo del gondoliere
    # fondamenta dove sta Lucia
    fill(f, R(0, GROUND - 8, 120, H), "#b8aa98", outline=True)
    for y in range(GROUND - 4, H, 8):
        f[y, 0:120] = hx("#988a78")
    fill(f, R(120, GROUND + 40, W, H), "#1e2448")
    # lampione
    fill(f, R(12, 200, 16, GROUND - 8), "#2a2a3a", outline=True)
    fill(f, R(6, 188, 22, 202), "#ffe090", outline=True)


# ---------------------------------------------------------------------------
# Grafica: cartello di testo grande (fino a 3 righe a 2x)
# ---------------------------------------------------------------------------
def card(f, s, y=308):
    words = D.tokens(s)
    lines = D.wrap_tokens(words, W - 24, "sans", 2)
    lh = 20
    bw = max(D.line_width(l, "sans", 2) for l in lines) + 16
    bh = len(lines) * lh + 8
    x0 = (W - bw) // 2
    D.rect(f, x0 + 2, y + 3, x0 + bw + 2, y + bh + 3, D.PLUM_D)
    D.rect(f, x0 - 1, y - 1, x0 + bw + 1, y + bh + 1, D.INK)
    D.rect(f, x0, y, x0 + bw, y + bh, D.PLUM)
    D.rect(f, x0 + 1, y + 1, x0 + bw - 1, y + 2, D.hx("#6a2448"))
    for i, ln in enumerate(lines):
        lw = D.line_width(ln, "sans", 2)
        D.rich_line(f, W // 2 - lw // 2, y + 6 + i * lh, ln, D.CREAM, D.GOLD, "sans", 2, shadow=False)


def graphics(f, place, year, progress, text):
    G.hud(f, "SANTA LUCIA", D.GOLD, progress, year)
    G.banner(f, place, 32, 1.0)
    card(f, text)
    G.signature(f)


# ---------------------------------------------------------------------------
# I 3 cartelli di prova
# ---------------------------------------------------------------------------
def kid():
    return {"nome": "Bambino", "pal": dict(h="#5a3018", H="#3a1c0c", i="#8a5030", c="#4a78c8", C="#2a4a90"),
            "capelli": [C.P(C.sym("""
....hhhh
..hhhhhh
.hhhhhhh
hhhhhhhh
hhhhhhh.
hh......
"""), 16, 6)]}


def frame_02():
    f = np.zeros((H, W, 3), np.uint8)
    borgo_notte(f)
    # bambino alla finestra della casa di sinistra (finestra grande)
    win = R(14, 196, 56, 236)
    fill(f, R(12, 194, 58, 238), "#3a2010", outline=True)
    f[win] = hx("#ffd070")
    sprite(f, kid(), dict(braccia=("fianco", "fianco"), faccia="calma"), 35, 258, k=2, clip=win)
    f[214:216, 14:56] = hx("#3a2010")                                  # traversa
    # Lucia a destra, braccio verso il bambino (posa furba specchiata)
    cx = 180
    shadow(f, cx)
    x0, y0 = sprite(f, C.SANTA_LUCIA, C.POSE_LUCIA["furba"], cx, GROUND, flip=True)
    # nuvola di cenere dalla mano verso la finestra
    hx0, hy0 = x0 + (C.W - 1 - C.HAND["lancio"][0]) * K, y0 + C.HAND["lancio"][1] * K
    r = np.random.default_rng(4)
    for i in range(70):
        t = r.random()
        x = int(hx0 + (50 - hx0) * t + r.normal(0, 6 + 10 * t))
        y = int(hy0 + (214 - hy0) * t + r.normal(0, 4 + 8 * t))
        s = 2 + int(t * 4)
        f[max(0, y):y + s, max(0, x):x + s] = hx("#8a8a98") if r.random() < 0.5 else hx("#c8c8d4")
    graphics(f, "NORD ITALIA", "2026", 0.1, "...li porta *lei*. E se la spii, ti butta la *cenere negli occhi*.")
    return f


def frame_05():
    f = np.zeros((H, W, 3), np.uint8)
    siracusa_giorno(f)
    cx = 168
    shadow(f, cx)
    sprite(f, C.SANTA_LUCIA, C.POSE_LUCIA["arrivo"], cx, GROUND)
    graphics(f, "SIRACUSA", "0304", 0.4, "...per questo la disegnano con gli occhi *su un piatto*.")
    return f


def frame_10():
    f = np.zeros((H, W, 3), np.uint8)
    venezia_sera(f)
    cx = 66
    shadow(f, cx, 56)
    sprite(f, C.SANTA_LUCIA, dict(braccia=("fianco", "lancio"), faccia="calma"), cx, GROUND)
    graphics(f, "VENEZIA", "1861", 0.8, "Per questo la stazione di Venezia si chiama *Santa Lucia*.")
    return f


def main(out="output/santa_lucia"):
    Path(out).mkdir(parents=True, exist_ok=True)
    frames = {"02": frame_02(), "05": frame_05(), "10": frame_10()}
    for k, fr in frames.items():
        Image.fromarray(np.repeat(np.repeat(fr, 4, 0), 4, 1)).save(f"{out}/prova_cartello_{k}.png")
    gap = np.full((H, 6, 3), 20, np.uint8)
    row = np.concatenate([frames["02"], gap, frames["05"], gap, frames["10"]], 1)
    Image.fromarray(np.repeat(np.repeat(row, 2, 0), 2, 1)).save(f"{out}/prova_3_cartelli.png")
    print("ok", list(frames))


if __name__ == "__main__":
    main()
