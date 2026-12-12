"""SPRITE DELLE ETICHETTE (PROVA, 12/12/2026, video "Who is Alex Donghi?"): FOOD, HISTORY, CULTURE, STATS.

Ogni etichetta = uno sprite disegnato in codice (piatto di pasta, elmo romano, bandiera italiana, grafico) con il suo
contorno, e sopra la parola nel font ARCADE che si sovrappone alla parte bassa dello sprite. Livello grafico separato
(Bibbia 5.4), mai dentro la scena. Ridisegnato a ogni fotogramma alla griglia nativa: le forme sono in unità della
scatola (0..1) e si scalano con `k`, così il "pop" d'entrata non ingrandisce una bitmap.

Pittura come Alex: luce da alto-sinistra, toni a gradini con Bayer 4x4, contorno scuro #160A08 di 1 px e fuori un
bordo crema di 1 px (si legge su ogni sfondo).

Uso: draw(frame, cx, cy, "food", k=1.0) disegna lo sprite centrato in (cx, cy) con la parola sopra.
Foglio: python3 -m engine.gfx.sprite_etichette -> output/who_is_alex/etichette.png
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from engine.gfx import arcade_font as AF

BOX = 46                                       # lato della scatola a k = 1 (pixel nativi)
INK = (22, 10, 8)
CREMA = (255, 246, 228)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 + 1 / 32

R = {   # rampe scuro -> chiaro
    "piatto": ["#7a6e88", "#a89ca8", "#d0c4c0", "#ece0d6", "#fff6ec"],
    "pasta": ["#a8702c", "#cc9440", "#e4b45a", "#f4d07c", "#fde6a8"],
    "sugo": ["#7c141c", "#b01e1e", "#d83424", "#f05a34", "#ff8a5a"],
    "basilico": ["#1a4a30", "#2c7a44", "#48ac5c", "#84d67c"],
    "acciaio": ["#4a4060", "#7a7490", "#b0aac0", "#e0dcec"],
    "bronzo": ["#4a2a08", "#7a4a0c", "#b07414", "#dca024", "#f4c63c", "#fde680"],
    "cresta": ["#5a0c12", "#8e161a", "#c4261f", "#e8432c", "#ff7550"],
    "verde": ["#00502a", "#007a3e", "#009246", "#3cb46a"],
    "bianco": ["#a89ca8", "#d0c4c0", "#ece0d6", "#fff6ec"],
    "rosso": ["#7c141c", "#a8222c", "#ce2b37", "#ec5a5a"],
    "legno": ["#3a1e10", "#5e3418", "#8a5426", "#b07636"],
    "teal": ["#12444c", "#1d5c63", "#2a7a7c", "#48a09a", "#80c8b8"],
    "oro": ["#7a4a0c", "#b07414", "#dca024", "#f4c63c", "#fde680"],
    "carta": ["#c4b6aa", "#e2d6c8", "#f4ece0", "#fffaf2"],
}
R = {k: np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in v], np.uint8) for k, v in R.items()}


class Tela:
    """Tela RGBA a pixel interi; le forme sono in unità della scatola (0..1) scalate da s = BOX * k."""

    def __init__(self, k=1.0, pad=4):
        self.s = BOX * k
        self.n = int(math.ceil(self.s)) + 2 * pad
        self.pad = pad
        self.rgb = np.zeros((self.n, self.n, 3), np.uint8)
        self.a = np.zeros((self.n, self.n), bool)
        y, x = np.mgrid[0:self.n, 0:self.n].astype(np.float32) + 0.5
        self.u, self.v = (x - pad) / self.s, (y - pad) / self.s       # coordinate della scatola
        self.by = BAYER[np.arange(self.n)[:, None] % 4, np.arange(self.n)[None, :] % 4]

    def P(self, pts):
        return [(self.pad + px * self.s, self.pad + py * self.s) for px, py in pts]

    def poly(self, pts):
        im = Image.new("1", (self.n, self.n), 0)
        ImageDraw.Draw(im).polygon(self.P(pts), fill=1)
        return np.asarray(im, bool)

    def ell(self, cx, cy, rx, ry, ang=0.0):
        a = math.radians(ang)
        du, dv = self.u - cx, self.v - cy
        p, q = du * math.cos(a) + dv * math.sin(a), -du * math.sin(a) + dv * math.cos(a)
        return (p / rx) ** 2 + (q / ry) ** 2 <= 1

    def rect(self, x0, y0, x1, y1):
        return (self.u >= x0) & (self.u < x1) & (self.v >= y0) & (self.v < y1)

    def linea(self, a, b, w):
        """Segmento spesso w (unità della scatola)."""
        ax, ay = a; bx, by = b
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy or 1e-9
        t = np.clip(((self.u - ax) * dx + (self.v - ay) * dy) / L2, 0, 1)
        return (self.u - ax - t * dx) ** 2 + (self.v - ay - t * dy) ** 2 <= (w / 2) ** 2

    def dipingi(self, m, rampa, v=None, base=0.6, luce=0.45):
        """Riempie la maschera con la rampa: tono = base + luce da alto-sinistra (dentro il bounding box), Bayer."""
        if not m.any():
            return
        if v is None:
            ys, xs = np.nonzero(m)
            u0, u1 = self.u[m].min(), self.u[m].max()
            v0, v1 = self.v[m].min(), self.v[m].max()
            g = 1 - ((self.u - u0) / max(1e-6, u1 - u0) * 0.5 + (self.v - v0) / max(1e-6, v1 - v0) * 0.5)
            v = base + luce * (g - 0.5)
        r = R[rampa]
        t = np.clip(v, 0, 1) * (len(r) - 1)
        i = np.floor(t).astype(int)
        i = np.minimum(len(r) - 1, i + ((t - i) > self.by))
        self.rgb[m] = r[i[m]]
        self.a |= m

    def contorno(self):
        """Contorno scuro di 1 px attorno a tutto lo sprite, poi un bordo crema di 1 px fuori."""
        def grow(m):
            g = m.copy()
            g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
            return g
        ink = grow(self.a) & ~self.a
        self.rgb[ink] = INK
        a2 = self.a | ink
        cr = grow(a2) & ~a2
        self.rgb[cr] = CREMA
        self.a = a2 | cr

    def linee_dentro(self, m, col=INK):
        """Linea scura di 1 px sul bordo di una parte interna (pezzi separati, come la linea morbida di Alex)."""
        e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
        self.rgb[e & self.a] = col


# ---------------------------------------------------------------- i quattro sprite
def pasta(T):
    """Piatto di spaghetti al pomodoro con il basilico e la forchetta che gira la pasta (vista di 3/4)."""
    piatto = T.ell(0.5, 0.66, 0.48, 0.22)
    T.dipingi(piatto, "piatto", base=0.55)
    T.dipingi(T.ell(0.5, 0.64, 0.36, 0.15), "piatto", base=0.85, luce=0.2)
    T.linee_dentro(T.ell(0.5, 0.64, 0.36, 0.15), np.array([168, 156, 168], np.uint8))
    nido = T.ell(0.5, 0.52, 0.3, 0.22) & (T.v < 0.72)
    T.dipingi(nido, "pasta", base=0.6, luce=0.6)
    for i in range(7):                                         # fili di spaghetti (archi)
        a0 = -0.9 + i * 0.3
        fil = np.abs(np.hypot((T.u - 0.5) / 0.3, (T.v - 0.55 + 0.03 * i) / 0.18) - (0.55 + 0.06 * (i % 3))) < 0.045
        T.rgb[fil & nido & (T.u > 0.22 + 0.02 * i)] = R["pasta"][1 + (i % 2)]
    sugo = T.ell(0.5, 0.42, 0.17, 0.1) | T.ell(0.42, 0.47, 0.08, 0.06) | T.ell(0.6, 0.46, 0.07, 0.05)
    T.dipingi(sugo, "sugo", base=0.55, luce=0.7)
    T.rgb[T.ell(0.45, 0.39, 0.04, 0.025)] = R["sugo"][4]
    T.dipingi(T.ell(0.56, 0.35, 0.07, 0.035, -30) | T.ell(0.63, 0.37, 0.05, 0.03, 25), "basilico", base=0.6)
    manico = T.linea((0.72, 0.36), (0.96, 0.04), 0.06)
    T.dipingi(manico & ~nido, "acciaio", base=0.55)
    for dx in (-0.025, 0.0, 0.025):                            # i rebbi affondano nella pasta
        T.dipingi(T.linea((0.70 + dx, 0.38), (0.66 + dx, 0.47), 0.022) & ~sugo, "acciaio", base=0.7)


def elmo(T):
    """Elmo romano (galea) di profilo: calotta di bronzo, cresta rossa, paraguance e paranuca."""
    cresta = T.ell(0.5, 0.2, 0.4, 0.14) & (T.v < 0.24)
    T.dipingi(cresta, "cresta", base=0.55, luce=0.6)
    for i in range(9):                                         # ciuffi della cresta
        x = 0.16 + i * 0.085
        T.rgb[T.linea((x, 0.08 + 0.02 * abs(i - 4)), (x + 0.02, 0.22), 0.018) & cresta] = R["cresta"][1]
    T.dipingi(T.rect(0.46, 0.21, 0.54, 0.3), "bronzo", base=0.4)
    calotta = T.ell(0.5, 0.56, 0.34, 0.3) & (T.v < 0.62)
    T.dipingi(calotta, "bronzo", base=0.62, luce=0.7)
    fascia = T.rect(0.16, 0.56, 0.84, 0.63)
    T.dipingi(fascia, "bronzo", base=0.45, luce=0.3)
    paranuca = T.poly([(0.62, 0.58), (0.86, 0.6), (0.98, 0.76), (0.9, 0.8), (0.66, 0.68)])
    T.dipingi(paranuca, "bronzo", base=0.5)
    visiera = T.poly([(0.08, 0.6), (0.2, 0.56), (0.22, 0.64), (0.06, 0.66)])
    T.dipingi(visiera, "bronzo", base=0.55)
    T.linee_dentro(visiera)
    guancia = T.poly([(0.2, 0.62), (0.46, 0.62), (0.44, 0.84), (0.34, 0.97), (0.24, 0.92), (0.18, 0.76)])
    T.dipingi(guancia, "bronzo", base=0.58)
    T.linee_dentro(guancia); T.linee_dentro(fascia); T.linee_dentro(paranuca)
    for (x, y) in ((0.32, 0.72), (0.3, 0.82)):                 # borchie
        T.rgb[T.ell(x, y, 0.025, 0.025)] = R["bronzo"][5]
    T.rgb[T.ell(0.36, 0.42, 0.06, 0.08) & calotta] = R["bronzo"][5]   # riflesso


def bandiera(T, fase=0.0):
    """Bandiera italiana che sventola su un'asta (verde, bianco, rosso in verticale). fase = ciclo dell'onda (0..1)."""
    T.dipingi(T.rect(0.08, 0.06, 0.14, 0.96), "legno", base=0.6)
    T.dipingi(T.ell(0.11, 0.06, 0.05, 0.04), "oro", base=0.7)
    x0, x1 = 0.14, 0.96
    onda = 0.05 * np.sin(2 * math.pi * ((T.u - x0) / (x1 - x0) * 1.2 - fase)) * ((T.u - x0) / (x1 - x0))
    tela = (T.u >= x0) & (T.u < x1) & (T.v >= 0.12 + onda) & (T.v < 0.66 + onda)
    luce = 0.55 + 0.35 * np.cos(2 * math.pi * ((T.u - x0) / (x1 - x0) * 1.2 - fase))
    terzo = (x1 - x0) / 3
    for i, rampa in enumerate(("verde", "bianco", "rosso")):
        m = tela & (T.u >= x0 + i * terzo) & (T.u < x0 + (i + 1) * terzo)
        T.dipingi(m, rampa, v=luce - 0.25 * (T.v - 0.12))


def grafico(T):
    """Grafico a barre che salgono, con la freccia arancio verso l'alto (statistiche)."""
    T.dipingi(T.rect(0.06, 0.06, 0.94, 0.86), "carta", base=0.7, luce=0.3)
    for y in (0.3, 0.5, 0.7):                                  # righe della griglia
        T.rgb[T.rect(0.1, y, 0.9, y + 1 / T.s) & T.a] = R["carta"][0]
    for i, (h, rampa) in enumerate(((0.22, "verde"), (0.36, "teal"), (0.5, "oro"), (0.64, "rosso"))):
        x = 0.14 + i * 0.19
        bar = T.rect(x, 0.8 - h, x + 0.13, 0.8)
        T.dipingi(bar, rampa, base=0.6, luce=0.6)
        T.linee_dentro(bar)
    T.dipingi(T.rect(0.1, 0.8, 0.9, 0.83), "legno", base=0.3)
    punti = [(0.16, 0.6), (0.36, 0.48), (0.54, 0.4), (0.8, 0.14)]
    fr = np.zeros_like(T.a)
    for a, b in zip(punti, punti[1:]):
        fr |= T.linea(a, b, 0.06)
    fr |= T.poly([(0.88, 0.04), (0.9, 0.24), (0.7, 0.12)])
    T.dipingi(fr, "sugo", base=0.75, luce=0.3)


SPRITE = {"food": (pasta, "FOOD"), "history": (elmo, "HISTORY"), "culture": (bandiera, "CULTURE"),
          "stats": (grafico, "STATS")}


def sprite(nome, k=1.0, fase=0.0):
    """Sprite RGBA (numpy) a scala k, già con contorno."""
    fn, _ = SPRITE[nome]
    T = Tela(k)
    fn(T, fase) if fn is bandiera else fn(T)
    T.contorno()
    return np.dstack([T.rgb, T.a.astype(np.uint8) * 255])


def draw(frame, cx, cy, nome, k=1.0, fase=0.0, testo=True):
    """Sprite centrato in (cx, cy) e la parola ARCADE sopra, che copre la parte bassa dello sprite."""
    sp = sprite(nome, k, fase)
    n = sp.shape[0]
    x0, y0 = int(round(cx - n / 2)), int(round(cy - n / 2))
    H, W = frame.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + n), min(H, y0 + n)
    if xb > xa and yb > ya:
        sub = sp[ya - y0:yb - y0, xa - x0:xb - x0]
        m = sub[..., 3] > 0
        frame[ya:yb, xa:xb][m] = sub[..., :3][m]
    if testo:
        sc = 1 if k < 1.6 else 2
        AF.draw(frame, int(cx), int(y0 + n * 0.72), SPRITE[nome][1], "gold", sc, "center")
    return frame


def foglio(out="output/who_is_alex/etichette.png"):
    import os
    W, H = 4 * 110, 2 * 110
    fr = np.zeros((H, W, 3), np.uint8)
    fr[:H // 2] = (72, 160, 200)                 # su un cielo
    fr[H // 2:] = (232, 196, 120)                # e sulla sabbia
    for i, n in enumerate(SPRITE):
        draw(fr, 55 + 110 * i, 50, n, 1.0)
        draw(fr, 55 + 110 * i, 160, n, 1.3, fase=0.25)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    Image.fromarray(fr).resize((W * 4, H * 4), Image.NEAREST).save(out)
    print("  scritto", out)


if __name__ == "__main__":
    foglio()
