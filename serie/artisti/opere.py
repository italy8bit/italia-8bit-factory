"""LE 10 OPERE SIMBOLO della serie "Italian Artists Explained": ridisegnate in codice (nessuna foto, nessuna AI).

Ogni opera è una funzione che dipinge su una tela vettoriale 100x150 (forme morbide con volume: luce da alto-sinistra).
`opera(nome, w, h)` la porta alla misura nativa richiesta: ogni misura è ridisegnata, niente bitmap ingrandite;
poi palette di 28 colori con dithering Bayer 4x4 tra colori vicini.

    python3 -m serie.artisti.opere   -> output/artisti/01_opere.png
"""
from __future__ import annotations

import functools
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 6                                   # la tela si dipinge a 600x900
LW, LH = 100, 150
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47


def hx(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)


def curva(pts, chiusa=True, n=10):
    """Catmull-Rom: una linea morbida che passa per tutti i punti."""
    p = np.array(pts, float)
    p = np.vstack([p[-1], p, p[:2]]) if chiusa else np.vstack([p[0], p, p[-1]])
    u = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = [0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
           for a, b, c, d in zip(p[:-3], p[1:-2], p[2:-1], p[3:])]
    if not chiusa:
        out.append(p[-1:])
    return np.vstack(out)


class Tela:
    dy = 0                              # sposta in verticale tutto ciò che si dipinge dopo

    def __init__(self, *fasce):
        """fasce: (y, colore) -> sfondo sfumato in verticale."""
        ys = [f[0] for f in fasce]
        cs = np.array([hx(f[1]) for f in fasce])
        y = np.arange(LH * S) / S
        self.a = np.repeat(np.stack([np.interp(y, ys, cs[:, k]) for k in range(3)], 1)[:, None], LW * S, 1)

    def maschera(self, pts):
        im = Image.new("L", (LW * S, LH * S))
        ImageDraw.Draw(im).polygon([(x * S, (y + self.dy) * S) for x, y in pts], fill=255)
        return im

    def _posa(self, m, rampa, vol, luce=(-0.6, -0.7), base=0.55, forza=1.0):
        a = np.asarray(m, float) / 255
        cs = np.array([hx(c) for c in rampa])
        if vol > 0 and len(cs) > 1:
            h = np.asarray(m.filter(ImageFilter.GaussianBlur(vol * S)), float) / 255
            gy, gx = np.gradient(h)
            k = vol * S * 2.0
            t = np.clip(base + forza * k * (gx * -luce[0] + gy * -luce[1]) * 0.55, 0, 1) * (len(cs) - 1)
        else:
            t = np.full(a.shape, base * (len(cs) - 1))
        col = np.stack([np.interp(t, range(len(cs)), cs[:, c]) for c in range(3)], -1)
        self.a = self.a * (1 - a[..., None]) + col * a[..., None]

    def forma(self, pts, rampa, vol=3, dritta=False, **k):
        self._posa(self.maschera(pts if dritta else curva(pts)), rampa, vol, **k)

    def ell(self, cx, cy, rx, ry, rampa, vol=3, rot=0, **k):
        t = np.linspace(0, 2 * math.pi, 60)
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        x, y = rx * np.cos(t), ry * np.sin(t)
        self.forma(np.stack([cx + x * c - y * s, cy + x * s + y * c], 1), rampa, vol, dritta=True, **k)

    def tubo(self, pts, r, rampa, vol=2, **k):
        """Arto, dito, ciocca, serpente: linea morbida con spessore che cambia (r = raggi ai punti)."""
        c = curva(pts, False)
        rr = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(r)), r) if hasattr(r, "__len__") else np.full(len(c), r)
        im = Image.new("L", (LW * S, LH * S))
        d = ImageDraw.Draw(im)
        for (x0, y0), (x1, y1), r0, r1 in zip(c[:-1], c[1:], rr[:-1], rr[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
            for q in range(n + 1):
                u = q / n
                x, y, q_ = (x0 + (x1 - x0) * u) * S, (y0 + (y1 - y0) * u + self.dy) * S, (r0 + (r1 - r0) * u) * S
                d.ellipse([x - q_, y - q_, x + q_, y + q_], fill=255)
        self._posa(im, rampa, vol, **k)

    def linea(self, pts, col, w=0.8, alfa=1.0):
        c = curva(pts, False)
        im = Image.new("L", (LW * S, LH * S))
        ImageDraw.Draw(im).line([(x * S, (y + self.dy) * S) for x, y in c], fill=int(255 * alfa), width=max(1, int(w * S)), joint="curve")
        a = np.asarray(im, float)[..., None] / 255
        self.a = self.a * (1 - a) + hx(col) * a

    def velo(self, cx, cy, rx, ry, col, alfa=0.5, blur=4):
        """Sfumato: macchia morbida di colore."""
        im = Image.new("L", (LW * S, LH * S))
        ImageDraw.Draw(im).ellipse([(cx - rx) * S, (cy + self.dy - ry) * S, (cx + rx) * S, (cy + self.dy + ry) * S], fill=int(255 * alfa))
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(blur * S)), float)[..., None] / 255
        self.a = self.a * (1 - a) + hx(col) * a

    def viso(self, x, y, s=1.0, verso=0, iride="#3a2414", pelle_s="#8a5230", bocca="#a04a38", bianco="#f4ead8",
             ciglia="#3a2014", chiusi=False, sorriso=0.6):
        """Occhi, naso e bocca di un volto largo circa 24*s, centro tra gli occhi in (x, y)."""
        for l in (-1, 1):
            ex = x + l * 5.6 * s + verso * s
            if chiusi:
                self.linea([(ex - 2.6 * s, y), (ex, y + 1.2 * s), (ex + 2.6 * s, y)], ciglia, 0.9 * s)
            else:
                self.ell(ex, y, 2.9 * s, 1.5 * s, [bianco], 0)
                self.ell(ex + verso * 0.5 * s, y, 1.45 * s, 1.5 * s, [iride], 0)
                self.linea([(ex - 3.1 * s, y + .2), (ex, y - 1.7 * s), (ex + 3.1 * s, y + .2)], ciglia, 0.8 * s)
            self.linea([(ex - 3.4 * s, y - 3.8 * s), (ex, y - 5 * s), (ex + 3.4 * s, y - 3.9 * s)], pelle_s, 0.7 * s, 0.7)
        nx = x + verso * 1.8 * s
        self.linea([(x + verso * s + 1.4 * s, y - 1 * s), (nx + 1.8 * s, y + 5 * s), (nx + 1.8 * s, y + 7.4 * s), (nx - 1.4 * s, y + 7.8 * s)],
                   pelle_s, 0.8 * s, 0.75)
        by = y + 12 * s
        self.linea([(nx - 3.8 * s, by - sorriso * s), (nx - 1.5 * s, by), (nx + 1.5 * s, by), (nx + 3.8 * s, by - sorriso * s)], bocca, 1.3 * s)
        self.linea([(nx - 2 * s, by + 1.9 * s), (nx + 2 * s, by + 1.9 * s)], pelle_s, 0.7 * s, 0.6)


PELLE = ["#7a4424", "#b87648", "#e0a872", "#f2cc98", "#fbe6bc"]
MARMO = ["#5a5468", "#948ca0", "#c8c0c4", "#ece4dc", "#fffaf0"]
BRONZO = ["#0e1612", "#223228", "#3e5440", "#7a7a44", "#d0b060"]


# --------------------------------------------------------------------------------------------- le opere
def gioconda():
    T = Tela((0, "#8fa08a"), (34, "#c2b67c"), (60, "#a89a58"), (95, "#6a5a2e"), (150, "#3a2c18"))
    T.forma([(0, 44), (8, 34), (14, 40), (20, 30), (28, 42), (36, 38), (40, 70), (0, 74)], ["#3e5a58", "#5e7c70", "#86a086"], 3, dritta=True)
    T.forma([(60, 46), (68, 32), (74, 38), (82, 24), (90, 34), (100, 28), (100, 72), (60, 72)], ["#3e5a58", "#5e7c70", "#86a086"], 3, dritta=True)
    T.forma([(62, 54), (80, 50), (100, 54), (100, 62), (62, 62)], ["#7c9c94", "#a4bca4"], 2)
    T.forma([(-4, 70), (16, 62), (40, 68), (40, 104), (-4, 104)], ["#4a3c1c", "#7a6230", "#a08040"], 5)
    T.forma([(58, 70), (84, 62), (104, 68), (104, 104), (58, 104)], ["#4a3c1c", "#7a6230", "#94783c"], 5)
    T.linea([(4, 100), (18, 90), (8, 82), (22, 74), (14, 66)], "#c8a45c", 3)
    T.linea([(74, 82), (88, 76), (100, 78)], "#b89450", 2.4)
    T.forma([(0, 100), (100, 100), (100, 108), (0, 108)], ["#3c2c18"], 0, dritta=True)
    T.forma([(6, 156), (9, 122), (20, 98), (36, 84), (67, 84), (82, 98), (92, 122), (95, 156)], ["#14100c", "#2a2014", "#46351e", "#6a5028"], 7)
    T.forma([(34, 40), (38, 24), (51, 16), (64, 23), (69, 40), (72, 66), (75, 90), (63, 97), (39, 97), (28, 90), (31, 64)], ["#120a08", "#281810", "#442a18"], 4)
    T.forma([(44, 56), (59, 56), (60, 72), (69, 84), (52, 97), (35, 84), (43, 72)], PELLE, 6)
    T.velo(52, 63, 9, 4, "#7a4424", .7, 3)
    T.ell(51, 42, 12.6, 18.5, PELLE, 6, base=.66)
    T.linea([(38, 36), (42, 25), (51, 21), (60, 25), (64, 36)], "#281810", 1.6)
    for l in (-1, 1):
        T.tubo([(51 + l * 13, 32), (51 + l * 16, 52), (51 + l * 18, 72), (51 + l * 17, 90)], [2.5, 3.6, 4, 3], ["#120a08", "#301c10", "#5a3a20"], 2)
    T.velo(60, 46, 4, 10, "#a8683c", .55, 3)
    T.viso(50, 40, .98, -.4, pelle_s="#94582e", bocca="#8e3e2c", sorriso=1.7, ciglia="#4a2814")
    T.linea([(35, 85), (42, 93), (52, 97), (62, 93), (69, 85)], "#8a6a34", 1.8)
    for x in (24, 32, 70, 78):
        T.linea([(x, 106), (x + (50 - x) * .12, 126)], "#14100c", .9, .7)
    T.tubo([(92, 146), (80, 136), (62, 136)], [11, 9, 6], ["#3a1e0c", "#7a4418", "#b87830", "#dca850"], 4)
    T.tubo([(8, 148), (22, 138), (38, 134)], [11, 9, 6], ["#3a1e0c", "#7a4418", "#b87830", "#dca850"], 4)
    T.tubo([(60, 138), (46, 142), (36, 145)], [5, 4.6, 2.6], PELLE, 3)
    T.tubo([(38, 133), (50, 130), (60, 132)], [5, 5.4, 4.4], PELLE, 3, base=.68)
    for k in range(4):
        T.tubo([(58, 129.5 + k * 2.7), (66, 131 + k * 2.9), (72, 134.5 + k * 2.7)], [1.8, 1.6, 1.2], PELLE, 1.2, base=.68)
    return T


def _dito(T, pts, r, **k):
    T.tubo(pts, [x + .7 for x in r], ["#6a3a28"], 0)
    T.tubo(pts, r, k.pop("rampa", PELLE), 1.8, base=.62, **k)


def creazione():
    T = Tela((0, "#aeb8b4"), (60, "#d6d4c0"), (110, "#c8c4ac"), (150, "#a4aa9c"))
    T.velo(22, 32, 26, 14, "#e8e2cc", .8, 9)
    T.velo(80, 120, 28, 16, "#8e9a94", .7, 9)
    for p in ([(0, 24), (14, 30), (24, 26), (40, 36), (58, 30)], [(24, 26), (22, 12), (28, 0)], [(100, 104), (84, 110), (72, 124), (54, 128), (48, 150)],
              [(72, 124), (80, 136), (78, 150)], [(58, 30), (72, 18), (76, 0)]):
        T.linea(p, "#7c847c", .8, .8)
    O = ["#6a3a28"]
    # mano di Dio (da destra, in alto)
    T.tubo([(116, 34), (98, 44), (84, 52)], [15, 11.5, 8.6], ["#8a5a78", "#b888a0", "#dcb4bc"], 5)
    T.tubo([(104, 42), (92, 49), (82, 55)], [9.6, 8.2, 8], O, 0)
    T.tubo([(104, 42), (92, 49), (82, 55)], [9, 7.5, 7.4], PELLE, 4)
    _dito(T, [(76, 60), (71, 70), (74, 77), (79, 78)], [3.4, 3.1, 2.7, 2.2])
    _dito(T, [(79, 63), (77, 73), (81, 79), (86, 79)], [3.3, 3, 2.6, 2.1])
    _dito(T, [(83, 64), (83, 73), (87, 78), (91, 78)], [3.1, 2.7, 2.3, 2])
    T.forma([(72, 52), (82, 46), (92, 52), (91, 64), (80, 69), (71, 63)], O, 0)
    T.forma([(73, 53), (82, 47), (91, 52), (90, 63), (80, 68), (72, 62)], PELLE, 4, base=.64)
    _dito(T, [(75, 58), (66, 63), (59, 69), (52.5, 73)], [3.7, 3.2, 2.7, 1.9])
    _dito(T, [(80, 65), (73, 70), (67, 73.5)], [3.4, 2.9, 2.2])
    T.linea([(77, 52), (84, 51)], "#b87648", .8, .7)
    # mano di Adamo (da sinistra, in basso, molle)
    T.tubo([(-14, 124), (4, 110), (16, 99)], [15.5, 12.5, 8.6], O, 0)
    T.tubo([(-14, 124), (4, 110), (16, 99)], [15, 11.8, 7.9], PELLE, 5)
    _dito(T, [(24, 96), (32, 104), (34, 112), (31, 118)], [3.2, 3, 2.6, 2])
    _dito(T, [(27, 94), (36, 101), (39, 109), (37, 116)], [3.3, 3.1, 2.7, 2])
    _dito(T, [(29, 91), (39, 96), (43, 103), (43, 111)], [3.4, 3.1, 2.7, 2])
    T.forma([(12, 94), (20, 84), (31, 83), (35, 91), (30, 99), (18, 105)], O, 0)
    T.forma([(13, 94), (20, 85), (30, 84), (34, 91), (29, 98), (18, 104)], PELLE, 4, base=.64)
    _dito(T, [(29, 86), (37, 83), (43, 82), (47.5, 78)], [3.5, 3.1, 2.6, 1.8])
    _dito(T, [(22, 90), (28, 96), (35, 97)], [3.4, 3, 2.1])
    T.velo(50, 75.5, 4, 4, "#fffbe4", .9, 2.2)
    return T


def _putto(T, x, y, ali, capelli, verso, sguardo_su=True, s=1.0):
    P = ["#a85c40", "#dc946c", "#f6c096", "#fddcb4", "#fff0d2"]
    T.ell(x, y, 13.4 * s, 13.8 * s, capelli, 3)
    T.ell(x + verso * 1.5, y + 2 * s, 11 * s, 11.6 * s, P, 5, base=.66)
    for k in range(7):
        a = math.radians(200 + k * 23)
        T.ell(x + 11 * s * math.cos(a), y + 10.6 * s * math.sin(a), 4 * s, 3.8 * s, capelli, 1.6)
    ey = y + 1.5 * s
    for l in (-1, 1):
        ex = x + l * 4.7 * s + verso * 2.4
        T.ell(ex, ey, 2.4 * s, 2 * s, ["#fff6e4"], 0)
        T.ell(ex + verso * .6, ey - (.8 if sguardo_su else 0), 1.4 * s, 1.4 * s, ["#3a2014"], 0)
        T.linea([(ex - 2.6 * s, ey - .8), (ex, ey - 2.4 * s), (ex + 2.6 * s, ey - .8)], "#7a3c20", .8)
    T.velo(x - 5 * s + verso * 2, y + 7 * s, 2.4, 1.8, "#f08868", .7, 1.6)
    T.velo(x + 7 * s + verso * 2, y + 7 * s, 2.4, 1.8, "#f08868", .7, 1.6)
    T.linea([(x + verso * 3 - 1, y + 6 * s), (x + verso * 3 + 1.4, y + 6 * s)], "#c0704a", 1)
    T.linea([(x + verso * 2.6 - 2.2, y + 9.4 * s), (x + verso * 2.6 + 2.2, y + 9.4 * s)], "#c04a3c", 1.4)


def angeli():
    T = Tela((0, "#d8c890"), (50, "#f2e6bc"), (100, "#dcd6bc"), (150, "#b0a48c"))
    T.forma([(-5, -5), (40, -5), (30, 14), (14, 36), (-5, 62)], ["#143c28", "#245c3a", "#3c8250", "#68a868"], 5)
    T.forma([(105, -5), (60, -5), (70, 14), (86, 36), (105, 62)], ["#143c28", "#245c3a", "#3c8250", "#68a868"], 5)
    for x0, x1 in ((8, 6), (18, 13), (28, 20)):
        T.linea([(x0, -2), (x1, 20), (x1 - 8, 40)], "#143c28", 1.2, .7)
        T.linea([(100 - x0, -2), (100 - x1, 20), (108 - x1, 40)], "#143c28", 1.2, .7)
    for x, y, r in ((18, 72, 14), (40, 60, 15), (64, 62, 16), (86, 74, 14), (52, 78, 18), (8, 92, 14), (94, 94, 14), (50, 100, 20)):
        T.ell(x, y, r, r * .72, ["#b8b098", "#dcd4b8", "#f6eed2", "#fffbe8"], 5)
    P = ["#a85c40", "#dc946c", "#f6c096", "#fddcb4", "#fff0d2"]
    A1 = ["#2c1c30", "#5c2c38", "#a84838", "#dc8848"]
    A2 = ["#1c2c38", "#345460", "#7c8c78", "#d8b878"]
    T.dy = -17
    for pts in ([(8, 122), (1, 104), (4, 84), (13, 94), (22, 112)], [(34, 124), (42, 108), (50, 98), (47, 116), (42, 130)]):
        T.forma(pts, A1, 3)
    for pts in ([(58, 126), (53, 108), (56, 96), (64, 108), (68, 126)], [(88, 124), (94, 104), (100, 90), (103, 112), (98, 130)]):
        T.forma(pts, A2, 3)
    T.forma([(8, 136), (12, 116), (25, 110), (38, 116), (43, 136)], P, 5)
    T.forma([(58, 136), (63, 119), (76, 112), (90, 119), (95, 136)], P, 5)
    _putto(T, 26, 97, A1, ["#4a2814", "#8a5424", "#c08838"], .5, s=1.05)
    _putto(T, 76, 100, A2, ["#3a2010", "#6a3c1c", "#a06a30"], -1.2, s=1.05)
    # braccia: a sinistra il mento sulla mano, a destra le braccia conserte
    T.tubo([(8, 130), (20, 131), (34, 130)], [5, 4.6, 3.6], P, 3)
    T.tubo([(40, 131), (37, 121), (30, 113)], [4.8, 4.2, 3.4], P, 3)
    T.ell(29, 111, 4.6, 3, P, 2)
    T.tubo([(92, 129), (78, 127), (66, 129)], [5.2, 4.8, 3.6], P, 3)
    T.tubo([(60, 130), (74, 132), (88, 131)], [5, 4.6, 3.4], P, 3)
    T.forma([(-9, 134), (109, 134), (109, 190), (-9, 190)], ["#4a2c18", "#7a4c28", "#a8743c"], 3, dritta=True)
    T.linea([(0, 139), (100, 139)], "#4a2c18", 1.2)
    T.linea([(0, 148), (100, 148)], "#4a2c18", .8)
    return T


def venere():
    T = Tela((0, "#9cc4c0"), (60, "#cfe0c8"), (72, "#e0e6cc"), (73, "#5c9c98"), (150, "#8cc0a8"))
    for k in range(9):
        y = 80 + k * 8
        for j in range(5):
            x = j * 24 - (k % 2) * 12
            T.linea([(x, y), (x + 4, y + 2.4), (x + 8, y)], "#e4f0d8", .8, .8)
    H = ["#7a3c10", "#b86c1c", "#e09c38", "#f8cc68", "#ffeca4"]
    P = ["#b07050", "#dca47c", "#f4cca4", "#fde4c4", "#fff4de"]
    # capelli al vento (verso destra)
    for pts, r in (([(54, 24), (74, 30), (88, 46), (104, 44)], [8, 6, 4, 2]), ([(58, 36), (76, 48), (86, 66), (104, 70)], [8, 7, 4, 2]),
                   ([(60, 50), (72, 68), (80, 88), (98, 98)], [7, 7, 5, 2]), ([(56, 60), (66, 84), (70, 110), (84, 126)], [7, 7, 6, 3]),
                   ([(54, 66), (60, 96), (62, 126), (70, 152)], [7, 7, 7, 6])):
        T.tubo(pts, r, H, 2.6)
    T.forma([(16, 156), (15, 126), (18, 104), (34, 92), (56, 91), (70, 101), (74, 124), (72, 156)], P, 8)
    T.forma([(38, 62), (51, 62), (52, 80), (59, 93), (46, 99), (32, 94), (38, 80)], P, 5)
    T.velo(45, 71, 8, 4, "#c08058", .6, 3)
    T.forma([(26, 42), (28, 24), (42, 14), (57, 20), (62, 38), (58, 58), (50, 40), (30, 34)], H, 4)
    T.ell(43, 46, 14, 20.5, P, 7, rot=8, base=.68)
    T.forma([(27, 44), (28, 26), (42, 15), (56, 21), (61, 42), (57, 38), (50, 27), (40, 25), (32, 32)], H, 3)
    T.velo(35, 56, 3.4, 2.6, "#f09c80", .6, 2)
    T.velo(51, 57, 3, 2.6, "#f09c80", .6, 2)
    T.viso(42, 46, 1.1, -.5, iride="#5a7048", pelle_s="#b07448", bocca="#cc5a48", ciglia="#6a3818", sorriso=.3)
    # ciocca lunga che scende davanti
    T.tubo([(57, 42), (62, 62), (58, 86), (50, 108), (46, 130), (50, 154)], [4, 5, 5.5, 6.5, 8, 9], H, 2.6)
    for d in (-3, 1, 4):
        T.linea([(60 + d * .4, 58), (56 + d, 88), (47 + d, 116), (49 + d, 152)], "#b86c1c", .8, .8)
    T.tubo([(12, 158), (16, 138), (30, 126), (42, 122)], [8, 7, 5.4, 4.4], P, 4)
    for k in range(4):
        T.tubo([(40, 119.5 + k * 2.7), (48, 120 + k * 3), (53, 123 + k * 3)], [1.9, 1.7, 1.2], P, 1.2, base=.66)
    # rose
    for x, y in ((10, 20), (90, 16), (12, 84), (18, 58), (76, 8), (90, 128)):
        T.ell(x, y, 2.6, 2.2, ["#d87c74", "#f4b4a4", "#ffe0d0"], 1)
        T.linea([(x + 2, y + 2), (x + 4, y + 4)], "#4c7c48", .9)
    return T


def medusa():
    T = Tela((0, "#1a100c"), (150, "#2a160e"))
    T.ell(50, 75, 48.5, 60, ["#5a3a10", "#a87420", "#e4b850"], 3)
    T.ell(50, 75, 45, 56, ["#121a10", "#283a20", "#4a5e30", "#748440"], 11)
    V = ["#141c10", "#34441c", "#6a7a30", "#a8a850", "#dcd484"]
    rng = [((50, 50), -90), ((38, 52), -128), ((62, 52), -52), ((32, 62), -170), ((68, 62), -10), ((30, 74), 160), ((70, 74), 20),
           ((44, 48), -108), ((56, 48), -72), ((34, 56), -150), ((66, 56), -30)]
    for k, ((x, y), ang) in enumerate(rng):
        a = math.radians(ang)
        ux, uy, px, py = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        s = 1 if k % 2 else -1
        q = [(x + ux * d + px * o * s, y + uy * d + py * o * s) for d, o in ((0, 0), (9, 6), (16, -3), (23, 3), (22, 10))]
        T.tubo(q, [4.6, 4.2, 3.6, 3, 2.6], ["#0c100a"], 0)
        T.tubo(q, [3.9, 3.5, 2.9, 2.4, 2.1], V, 1.6)
        hx_, hy_ = q[-1]
        T.ell(hx_, hy_, 3.2, 2.5, V, 1.2, rot=ang + 90)
        T.ell(hx_, hy_ - .4, .8, .8, ["#f8e060"], 0)
    # sangue stilizzato
    for x, l in ((40, 14), (45, 20), (50, 17), (55, 21), (60, 13)):
        T.tubo([(x, 100), (x + (x - 50) * .08, 104 + l)], [2.4, 1.3], ["#5a0c10", "#a81c1c", "#dc4030"], 1)
    P = ["#6a3820", "#a8683c", "#d89c64", "#f0c48c", "#fbe0b0"]
    T.forma([(32, 62), (36, 50), (50, 45), (64, 50), (68, 62), (67, 80), (60, 96), (50, 103), (40, 96), (33, 80)], ["#1a0e08"], 0)
    T.forma([(33, 62), (37, 51), (50, 46), (63, 51), (67, 62), (66, 80), (59, 95), (50, 102), (41, 95), (34, 80)], P, 6, base=.6)
    T.velo(62, 80, 4, 12, "#7a4424", .7, 3)
    for l in (-1, 1):
        ex = 50 + l * 7.6
        T.linea([(ex - l * 5, 58.6), (ex, 56), (ex + l * 5.5, 60)], "#4a2410", 2)
        T.ell(ex, 65, 4.7, 3.7, ["#2a140c"], 0)
        T.ell(ex, 65, 4, 3, ["#fff6e0"], 0)
        T.ell(ex - .8, 66.4, 1.9, 1.9, ["#2a1408"], 0)
    T.linea([(48, 62), (47, 73), (45.6, 77), (50, 79), (54.4, 77), (53, 73)], "#8a5028", 1)
    T.linea([(46, 57), (48, 61)], "#8a5028", 1)
    T.linea([(54, 57), (52, 61)], "#8a5028", 1)
    T.ell(50, 89, 7.6, 6.6, ["#8e3424"], 0)
    T.ell(50, 89.4, 6, 5.2, ["#2a0608"], 0)
    T.forma([(45, 85.6), (55, 85.6), (54, 87.6), (46, 87.6)], ["#fff0d8"], 0, dritta=True)
    T.ell(50, 93, 3.4, 1.6, ["#b84a40"], 0)
    return T


def _foglia(T, x, y, ang, l, rampa):
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    T.forma([(x, y), (x + ux * l * .5 - uy * l * .24, y + uy * l * .5 + ux * l * .24), (x + ux * l, y + uy * l),
             (x + ux * l * .5 + uy * l * .24, y + uy * l * .5 - ux * l * .24)], rampa, 1)


def _volto_marmo(T, x, y, rx, ry, rot, verso):
    T.ell(x, y, rx, ry, MARMO, 3, rot=rot, base=.64)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    def p(u, v):
        return (x + (u * c - v * s) * rx, y + (u * s + v * c) * ry)
    for l in (-.45, .45):
        T.linea([p(l + verso * .25 - .26, -.12), p(l + verso * .25, -.2), p(l + verso * .25 + .26, -.12)], "#5a5468", 1)
        T.linea([p(l + verso * .25 - .18, .02), p(l + verso * .25 + .18, .02)], "#948ca0", .8)
    T.linea([p(verso * .3, -.1), p(verso * .42, .28), p(verso * .2, .32)], "#948ca0", .9)
    T.ell(*p(verso * .25, .58), rx * .24, ry * .1, ["#5a5468"], 0)


def apollo():
    T = Tela((0, "#241c34"), (70, "#4a2c40"), (150, "#1c1424"))
    T.velo(50, 60, 34, 50, "#80485a", .7, 14)
    M = MARMO
    F = ["#5a5468", "#a8a0a4", "#e4dcd0", "#fffaf0"]
    # rami dietro
    # Dafne (davanti, a destra): corteccia e drappo, busto, braccia alzate che diventano alloro
    T.tubo([(24, 74), (12, 92), (4, 116)], [4, 6, 9], M, 3)                                    # mantello di Apollo
    # Apollo (a sinistra, dietro)
    T.forma([(14, 156), (16, 122), (18, 100), (26, 86), (40, 86), (50, 98), (48, 126), (46, 156)], M, 7)
    T.tubo([(33, 88), (33, 78)], [5.5, 5], M, 3)
    T.ell(31, 63, 10.5, 11.5, ["#5a5468", "#948ca0", "#c8c0c4", "#ece4dc"], 2)
    _volto_marmo(T, 34, 67, 8.4, 11, 6, .6)
    for k in range(6):
        a = math.radians(170 + k * 34)
        T.ell(32 + 9.6 * math.cos(a), 61 + 9 * math.sin(a), 3.8, 3.4, ["#5a5468", "#a8a0a4", "#dcd4d0", "#fffaf0"], 1.4)
    T.forma([(8, 156), (10, 128), (24, 108), (40, 122), (54, 128), (50, 156)], ["#4a4458", "#948ca0", "#d4ccc8", "#fffaf0"], 4)
    for x in (16, 24, 32, 41):
        T.linea([(x + 6, 120), (x + 1, 136), (x - 1, 152)], "#5a5468", 1.2, .7)
    # Dafne
    T.tubo([(70, 72), (82, 54), (88, 34), (84, 16)], [5.4, 4.6, 3.8, 2.6], ["#3a3448"], 0)
    T.tubo([(70, 72), (82, 54), (88, 34), (84, 16)], [4.8, 4, 3.2, 2], M, 2.6)
    T.tubo([(58, 72), (52, 52), (54, 34), (48, 16)], [5.4, 4.6, 3.8, 2.6], ["#3a3448"], 0)
    T.tubo([(58, 72), (52, 52), (54, 34), (48, 16)], [4.8, 4, 3.2, 2], M, 2.6)
    for cx, cy in ((84, 14), (48, 14)):
        for k in range(9):
            _foglia(T, cx + (k % 3 - 1) * 3, cy + (k % 2) * 7, -170 + k * 21, 13 - (k % 3) * 2, F)
    for x, y, a in ((88, 34, -20), (89, 40, 25), (53, 36, 200), (53, 42, 160), (84, 50, 10), (90, 28, -50)):
        _foglia(T, x, y, a, 10, F)
    T.forma([(54, 72), (66, 68), (76, 74), (78, 92), (74, 110), (80, 130), (84, 156), (48, 156), (50, 130), (56, 110), (52, 90)], ["#3a3448"], 0)
    T.forma([(55, 73), (66, 69), (75, 75), (77, 92), (73, 110), (79, 130), (83, 156), (49, 156), (51, 130), (57, 110), (53, 90)], M, 6)
    T.tubo([(66, 72), (69, 62)], [4.6, 4], M, 2.4)
    for pts in ([(74, 46), (86, 56), (92, 70), (96, 90)], [(76, 52), (84, 66), (86, 82), (92, 98)], [(72, 44), (90, 48), (99, 60)]):
        T.tubo(pts, [5, 4, 3, 1.6], ["#4a4458", "#948ca0", "#d8d0cc", "#fffaf0"], 1.6)
    T.ell(72, 51, 8.6, 9.6, ["#5a5468", "#948ca0", "#d8d0cc", "#fffaf0"], 2)
    _volto_marmo(T, 68, 54, 7.4, 10, 14, -.5)
    # corteccia e drappo che la avvolgono
    T.forma([(50, 88), (62, 80), (78, 84), (80, 104), (76, 116), (84, 156), (46, 156), (54, 116)], ["#4a4458", "#847c90", "#c0b8bc", "#ece4dc"], 4)
    for x in (54, 60, 66, 73):
        T.linea([(x + 3, 88), (x, 110), (x - 1, 130), (x + 1, 152)], "#5a5468", 1.1, .75)
    for x, y, a in ((78, 96, -30), (80, 112, 0), (82, 128, -20), (52, 132, 200)):
        _foglia(T, x, y, a, 11, F)
    T.tubo([(28, 100), (42, 106), (58, 101)], [5.4, 4.4, 3.4], ["#3a3448"], 0)                      # braccio di Apollo che la cinge
    T.tubo([(28, 100), (42, 106), (58, 101)], [4.8, 3.8, 2.8], M, 2.6)
    for k in range(4):
        T.tubo([(57, 98.5 + k * 2), (62, 97.6 + k * 2.4), (66, 98.6 + k * 2.7)], [1.4, 1.3, 1], M, 1, base=.7)
    return T


def david():
    T = Tela((0, "#c8683c"), (70, "#e09050"), (150, "#8a3c2c"))
    T.forma([(14, 156), (14, 56), (22, 28), (50, 10), (78, 28), (86, 56), (86, 156)], ["#5a2424", "#7c3830", "#a45440"], 8)
    B = BRONZO
    O = ["#080c0a"]
    # capelli lunghi dietro
    for l in (-1, 1):
        T.tubo([(50 + l * 9, 40), (50 + l * 13, 54), (50 + l * 13, 68)], [5, 5.6, 3.6], B, 2)
    # braccio sinistro sul fianco (a destra), braccio destro con la spada (a sinistra)
    T.tubo([(66, 82), (85, 100), (84, 114), (68, 128)], [7.6, 6, 5.4, 4], O, 0)
    T.tubo([(66, 82), (85, 100), (84, 114), (68, 128)], [6.9, 5.3, 4.7, 3.4], B, 3)
    T.forma([(34, 156), (36, 132), (31, 108), (28, 86), (36, 76), (50, 73), (64, 76), (72, 86), (68, 108), (67, 132), (72, 156)], O, 0)
    T.forma([(35, 156), (37, 132), (32, 108), (29, 87), (37, 77), (50, 74), (63, 77), (71, 87), (67, 108), (66, 132), (71, 156)], B, 8, forza=1.2)
    T.linea([(50, 82), (49, 100), (50, 126)], "#0e1612", 1, .7)
    T.linea([(34, 96), (42, 100), (49, 97), (57, 100), (66, 96)], "#0e1612", 1.1, .75)
    T.linea([(39, 114), (49, 118), (60, 114)], "#0e1612", .8, .6)
    T.ell(50, 126, .9, 1.2, O, 0)
    T.velo(42, 88, 5, 3, "#d0b060", .5, 2)
    T.velo(60, 88, 4, 3, "#a89850", .5, 2)
    # drappo sui fianchi (scelta nostra)
    T.forma([(30, 137), (50, 141), (74, 135), (78, 158), (26, 158)], ["#0e1612", "#2c4030", "#566848", "#94905a"], 3)
    for x in (36, 46, 56, 66):
        T.linea([(x, 141), (x - 2, 152)], "#0e1612", 1, .8)
    T.linea([(19, 118), (12, 156)], "#080c0a", 5)
    T.linea([(19, 118), (12, 156)], "#b8a868", 2.6)
    T.linea([(11, 118), (27, 121)], "#080c0a", 4)
    T.linea([(11, 118), (27, 121)], "#8c8448", 2)
    T.tubo([(33, 84), (22, 98), (20, 113)], [7.6, 6, 4.6], O, 0)
    T.tubo([(33, 84), (22, 98), (20, 113)], [6.9, 5.3, 3.9], B, 3)
    T.ell(20, 113, 4.2, 4, B, 2)
    # testa
    T.tubo([(50, 76), (50, 62)], [6.4, 5.8], B, 3)
    T.ell(50, 49, 10.6, 14, O, 0)
    T.ell(50, 49, 9.8, 13.2, B, 5, base=.6)
    T.viso(50, 47.5, .85, -.4, iride="#080c0a", pelle_s="#0e1612", bocca="#1a2a20", bianco="#a89c58", ciglia="#080c0a", sorriso=.8)
    for l in (-1, 1):
        T.tubo([(50 + l * 9.6, 40), (50 + l * 11.4, 52), (50 + l * 10.6, 64)], [3, 3.4, 2.2], B, 1.5)
    # cappello con l'alloro
    T.ell(50, 36, 23.5, 6.8, O, 0)
    T.ell(50, 35.4, 22.8, 6, B, 3, base=.62)
    T.forma([(37, 34), (38, 23), (50, 16), (62, 23), (63, 34), (50, 37)], O, 0)
    T.forma([(38, 33), (39, 24), (50, 17), (61, 24), (62, 33), (50, 36)], B, 4)
    for k in range(9):
        x = 32 + k * 4.5
        _foglia(T, x, 34.5 + math.sin(k / 8 * math.pi) * 3, -60 if k % 2 else -120, 7, ["#223228", "#7a7a44", "#e0c878"])
    return T


def amore():
    T = Tela((0, "#28405c"), (80, "#486c84"), (118, "#2c3c54"), (150, "#1c2438"))
    T.velo(50, 56, 36, 40, "#80a4ac", .6, 14)
    M = MARMO
    O = ["#343048"]
    A = ["#5a5468", "#a49cac", "#dcd4d0", "#fffaf0"]
    # ali grandi aperte
    for l, bx in ((-1, 42), (1, 56)):
        for k in range(7):
            a = math.radians(-90 + l * (6 + k * 8.5))
            ln = 60 - k * 6
            q = [(bx, 58), (bx + math.cos(a) * ln * .5 + l * 3, 58 + math.sin(a) * ln * .5), (bx + math.cos(a) * ln + l * 5, 58 + math.sin(a) * ln)]
            T.tubo(q, [4, 4.6, 2.2], O, 0)
            T.tubo(q, [3.4, 3.9, 1.6], A, 1.5)
        T.tubo([(bx, 60), (bx + l * 9, 46), (bx + l * 15, 34)], [6, 6, 4], A, 3)
    # roccia
    T.forma([(-4, 156), (0, 130), (20, 122), (54, 126), (84, 118), (104, 130), (104, 156)], ["#2c2838", "#544e60", "#847c88", "#b0a8ac"], 5)
    # Amore: gamba, busto chinato
    T.tubo([(58, 86), (76, 98), (84, 118), (94, 130)], [8, 7, 5, 3.4], O, 0)
    T.tubo([(58, 86), (76, 98), (84, 118), (94, 130)], [7.4, 6.4, 4.4, 2.8], M, 3.4)
    T.forma([(40, 58), (52, 53), (64, 62), (70, 80), (64, 96), (50, 90), (42, 74)], O, 0)
    T.forma([(41, 59), (52, 54), (63, 63), (69, 80), (63, 95), (51, 89), (43, 74)], M, 6)
    # Psiche distesa: drappo e busto
    T.forma([(26, 100), (44, 98), (64, 108), (88, 120), (98, 134), (70, 140), (36, 134), (20, 118)], ["#3e384e"], 0)
    T.forma([(27, 101), (44, 99), (64, 109), (87, 121), (96, 133), (70, 139), (36, 133), (21, 118)], A, 4)
    for q in ([(36, 104), (50, 118), (72, 130)], [(48, 103), (64, 115), (88, 128)], [(28, 112), (42, 126), (60, 135)]):
        T.linea(q, "#6a6478", 1.2, .8)
    T.forma([(18, 88), (28, 80), (40, 86), (44, 102), (34, 114), (20, 108)], O, 0)
    T.forma([(19, 88), (28, 81), (39, 87), (43, 102), (34, 113), (21, 107)], M, 5)
    # teste vicine
    T.ell(26, 74, 7.6, 7.4, ["#5a5468", "#948ca0", "#c8c0c4", "#ece4dc"], 1.8)
    T.ell(21, 80, 4.6, 4, ["#5a5468", "#948ca0", "#c8c0c4"], 1.6)
    T.ell(31, 72, 6, 7.4, O, 0, rot=48)
    T.ell(31, 72, 5.4, 6.8, M, 2.6, rot=48, base=.66)
    T.ell(43, 53, 8, 7.6, ["#5a5468", "#948ca0", "#c8c0c4", "#ece4dc"], 1.8)
    for k in range(6):
        a = math.radians(190 + k * 34)
        T.ell(44 + 7 * math.cos(a), 52 + 6.4 * math.sin(a), 2.8, 2.6, A, 1.1)
    T.ell(38, 60, 5.8, 7.4, O, 0, rot=42)
    T.ell(38, 60, 5.2, 6.8, M, 2.6, rot=42, base=.66)
    T.linea([(33.6, 58), (36, 57)], "#5a5468", 1)
    T.linea([(31, 69), (34, 71)], "#5a5468", 1)
    # braccia di Psiche in cerchio attorno alla testa di lui; braccio di Amore che la regge
    for q in ([(22, 88), (14, 68), (22, 48), (40, 39)], [(36, 88), (54, 76), (60, 56), (47, 40)]):
        T.tubo(q, [4.2, 3.7, 3.2, 2.2], O, 0)
        T.tubo(q, [3.6, 3.1, 2.6, 1.7], M, 2)
    T.tubo([(56, 66), (50, 84), (34, 92)], [4.4, 3.8, 2.6], O, 0)
    T.tubo([(56, 66), (50, 84), (34, 92)], [3.8, 3.2, 2], M, 2)
    return T


def modi():
    T = Tela((0, "#3c6c70"), (80, "#5c8c84"), (150, "#3c5c60"))
    T.forma([(62, -4), (104, -4), (104, 154), (66, 154), (64, 80)], ["#8a4428", "#b8683c", "#d08c54"], 8, dritta=True)
    T.velo(20, 40, 16, 34, "#7cac9c", .6, 9)
    T.velo(86, 60, 10, 40, "#e0a468", .5, 9)
    P = ["#a04c28", "#cc7840", "#e8a060", "#f6c084", "#fcd8a4"]
    H = ["#2a100c", "#5a2014", "#8e381c", "#c0602c"]
    T.forma([(4, 156), (8, 134), (24, 120), (42, 113), (60, 113), (78, 122), (90, 136), (94, 156)], ["#0c0c14", "#1c1c28", "#343444"], 6)
    T.forma([(33, 28), (40, 10), (56, 6), (70, 16), (73, 38), (68, 60), (56, 70), (40, 62)], H, 5)
    T.ell(70, 52, 9, 10, H, 4)
    T.forma([(43, 58), (58, 58), (57, 88), (61, 108), (72, 120), (50, 134), (32, 122), (42, 108), (44, 88)], ["#5a2414"], 0)
    T.forma([(44, 58), (57, 58), (56, 88), (60, 108), (71, 120), (50, 133), (33, 122), (43, 108), (45, 88)], P, 5)
    T.velo(53, 74, 6, 6, "#b05c30", .6, 3)
    T.ell(52, 42, 13.4, 24.6, ["#5a2414"], 0, rot=8)
    T.ell(52, 42, 12.8, 24, P, 6, rot=8, base=.64)
    T.forma([(38, 34), (41, 14), (56, 9), (68, 22), (67, 40), (61, 24), (52, 18), (44, 24)], H, 3)
    for ex, ey in ((46.4, 38.6), (58.6, 40.4)):
        T.forma([(ex - 4.4, ey + .4), (ex, ey - 2.3), (ex + 4.4, ey + .4), (ex, ey + 2.2)], ["#4a1c10"], 0)
        T.forma([(ex - 3.5, ey + .3), (ex, ey - 1.5), (ex + 3.5, ey + .3), (ex, ey + 1.5)], ["#78b0b8"], 0)
    T.linea([(41.4, 34), (46.6, 31.6), (51, 34)], "#6a2c14", 1)
    T.linea([(55, 35.4), (59.6, 33.6), (63.6, 37)], "#6a2c14", 1)
    T.linea([(51, 34), (51.2, 44), (49, 53), (51.6, 54.6), (53.6, 53.6)], "#9c4824", 1.1)
    T.linea([(47.4, 58.4), (49.4, 57.4), (50.6, 58), (52.4, 57.6), (54.2, 59)], "#a42c24", 1.6)
    T.linea([(48.6, 60.4), (52.8, 60.8)], "#c84c38", 1.3)
    T.linea([(33, 121), (50, 133), (71, 120)], "#e8e0cc", 2.2)
    for k in range(9):
        a = k / 8
        x, y = 39 + a * 25, 105 + math.sin(a * math.pi) * 9
        T.ell(x, y, 1.6, 1.6, ["#a83020", "#e86440"], .8)
    return T


def cupola():
    T = Tela((0, "#1c64b4"), (60, "#4ca0dc"), (108, "#f4d49c"), (150, "#e8a868"))
    for x, y, r in ((12, 40, 9), (24, 36, 10), (34, 42, 7), (84, 60, 8), (94, 56, 10)):
        T.ell(x, y, r, r * .6, ["#b8d4e8", "#e8f0f0", "#fffdf4"], 3)
    C = ["#6a2014", "#a83c20", "#d86434", "#f4905c"]
    B = ["#8a7c78", "#c4b8a8", "#ece0c8", "#fffaec"]
    G = "#3c6c54"
    # colline e tetti lontani
    T.forma([(-4, 118), (20, 108), (50, 112), (80, 106), (104, 116), (104, 156), (-4, 156)], ["#3c6c50", "#5c9464", "#88b478"], 5)
    # tamburo
    T.forma([(18, 88), (82, 88), (82, 118), (18, 118)], B, 5, dritta=True)
    # cupola a spicchi: quattro facce visibili
    def prof(u):                                         # u: -1..1 sul bordo -> curva verso la lanterna
        return [(50 + u * 33 * math.cos(v * 1.32) ** .82, 88 - 60 * math.sin(v * 1.32)) for v in np.linspace(0, 1, 16)]
    bordi = [-1, -.52, 0.14, .68, 1]
    toni = [["#c4502a", "#ec7c44"], ["#d8602f", "#f8965a"], ["#b8441f", "#d8683a"], ["#7a2a18", "#a84426"]]
    for a, b, t in zip(bordi[:-1], bordi[1:], toni):
        T.forma(prof(a) + prof(b)[::-1], t, 5, dritta=True)
    for v in np.linspace(.1, .9, 9):
        r = 33 * math.cos(v * 1.32) ** .82
        T.linea([(50 - r, 88 - 60 * math.sin(v * 1.32)), (50, 89.5 - 60 * math.sin(v * 1.32)), (50 + r, 88 - 60 * math.sin(v * 1.32))], "#7a2a18", .5, .45)
    for u in bordi:
        T.linea(prof(u), "#8a7c78", 3)
        T.linea(prof(u), "#fffaec", 1.9)
    # lanterna
    T.forma([(43, 31), (57, 31), (55.5, 27), (44.5, 27)], B, 1, dritta=True)
    T.forma([(45.5, 28), (54.5, 28), (53.5, 15), (46.5, 15)], B, 2, dritta=True)
    for x in (48.4, 51.8):
        T.linea([(x, 26), (x, 18)], "#5a5468", 1.1)
    T.forma([(45, 15.4), (55, 15.4), (50.4, 6), (49.6, 6)], ["#a89c8c", "#ece0c8", "#fffaec"], 1.4, dritta=True)
    T.ell(50, 5, 1.9, 1.9, ["#b87820", "#f8d060"], .8)
    # finestre tonde e marmi verdi del tamburo
    for x0, x1 in ((18, 34), (36, 58), (60, 72), (73, 82)):
        T.linea([(x0 + 1, 92), (x1 - 1, 92)], G, 1)
        T.linea([(x0 + 1, 114), (x1 - 1, 114)], G, 1)
        T.linea([(x0 + 1, 92), (x0 + 1, 114)], G, 1)
        T.linea([(x1 - 1, 92), (x1 - 1, 114)], G, 1)
        cx, rx = (x0 + x1) / 2, min(5.4, (x1 - x0) * .3)
        T.ell(cx, 103, rx + 1.4, 6.6, [G], 0)
        T.ell(cx, 103, rx + .5, 5.7, ["#fffaec"], 0)
        T.ell(cx, 103, rx - .7, 4.4, ["#2c3048"], 0)
    T.forma([(15, 86.6), (85, 86.6), (85, 90), (15, 90)], B, 1, dritta=True)
    # tribune con le mezze cupole
    for cx, r in ((22, 14), (78, 14), (50, 17)):
        T.forma([(cx - r, 126), (cx + r, 126), (cx + r, 144), (cx - r, 144)], B, 3, dritta=True)
        q = [(cx - r, 126)] + [(cx + r * math.cos(a), 126 - r * .95 * math.sin(a)) for a in np.linspace(math.pi, 0, 14)] + [(cx + r, 126)]
        T.forma(q, C, 4, dritta=True)
        T.linea([(cx, 126 - r * .95), (cx, 126)], "#fffaec", 1.1)
        T.linea([(cx - r, 127), (cx + r, 127)], "#fffaec", 1.6)
        for d in (-.55, 0, .55):
            T.ell(cx + d * r, 136, 1.9, 4, ["#2c3048"], 0)
        T.linea([(cx - r + 1, 142), (cx + r - 1, 142)], G, 1)
    # tetti in primo piano
    for x, y, w in ((-4, 143, 24), (18, 146, 26), (42, 144, 22), (62, 146, 24), (84, 143, 22)):
        T.forma([(x, y + 4), (x + w / 2, y - 3), (x + w, y + 4), (x + w, 156), (x, 156)], ["#8a3420", "#c45c34"], 2, dritta=True)
    return T


OPERE = {"gioconda": gioconda, "creazione": creazione, "angeli": angeli, "venere": venere, "medusa": medusa,
         "apollo": apollo, "david": david, "amore": amore, "modi": modi, "cupola": cupola}


@functools.lru_cache(None)
def _tela(nome):
    return np.clip(OPERE[nome]().a, 0, 255).astype(np.uint8)


@functools.lru_cache(None)
def _palette(nome, n=28):
    im = Image.fromarray(_tela(nome)).resize((LW, LH), Image.BOX)
    return np.array(im.quantize(n, Image.MEDIANCUT, kmeans=3).getpalette()[:n * 3], float).reshape(-1, 3)


@functools.lru_cache(None)
def opera(nome, w=LW, h=LH):
    im = np.asarray(Image.fromarray(_tela(nome)).resize((w, h), Image.BOX), float)
    g = im.mean((0, 1))
    im = np.clip((im - g) * 1.08 + g, 0, 255)
    im = im + np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None] * 11
    p = _palette(nome)
    d = ((im[:, :, None] - p) ** 2 * (.3, .59, .11)).sum(-1)
    return p[d.argmin(-1)].astype(np.uint8)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    k = 3
    with ProcessPoolExecutor(4) as ex:
        ims = list(ex.map(opera, OPERE))
    sh = Image.new("RGB", (5 * (LW * k + 12) + 12, 2 * (LH * k + 12) + 12), (24, 20, 30))
    for i, a in enumerate(ims):
        sh.paste(Image.fromarray(a).resize((LW * k, LH * k), Image.NEAREST), (12 + i % 5 * (LW * k + 12), 12 + i // 5 * (LH * k + 12)))
    sh.save("output/artisti/01_opere.png")
