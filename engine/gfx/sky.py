"""CIELI BASE 8BIT ITALY (2D, griglia nativa 270x480) + NUVOLE su livelli separati.

Quattro cieli: "alba", "giorno", "tramonto", "notte". Sfumatura a bande come nei giochi 16-bit: ogni banda è un colore
della tavolozza fissa (world/palette.json) e il passaggio tra due bande è un dithering Bayer 4x4 (niente colori nuovi).
Sole/luna e stelle (che brillano) fanno parte del cielo. Le nuvole NO: sono sprite RGBA disegnati in codice
(sbuffi di cerchi, luce dall'alto verso il sole, ombra sotto) su 3 livelli (lontano, medio, vicino) che scorrono
a velocità diverse, a pixel interi (scorrimento rigido, regola "pixel stabili"), periodici in `period` secondi.

Uso:
    from engine.gfx import sky
    base = sky.sky("tramonto", t)                 # ndarray (480, 270, 3), t solo per le stelle
    layer = sky.Clouds("tramonto", seed=3)        # nuvole del tramonto
    frame = layer.draw(base.copy(), t)            # tutte le nuvole sopra il cielo
    layer.draw_layer(frame, t, "near")            # oppure un livello alla volta (per metterci in mezzo altro)
Libreria: python3 -m engine.gfx.sky --export -> assets/sky/*.png (texture fisse, catalogo assets/catalog.json).
Prova: python3 -m engine.gfx.sky -> output/cieli.png (cielo / nuvole / insieme) e output/cieli_loop.mp4 (8 s, loop)
Nei video: "sky": "tramonto" | "auto" | {"hour": 19} (vedi resolve/pick e Backdrop).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np

W, H = 270, 480
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)

# bande dall'alto (y = 0) all'orizzonte (y = H): [posizione 0..1, colore]. Solo colori di world/palette.json.
SKIES = {
    "alba": [(0.00, "#202755"), (0.16, "#254987"), (0.34, "#6a7fb4"), (0.52, "#8a5a9a"), (0.64, "#c182a4"),
             (0.75, "#e99a9d"), (0.85, "#f3bea1"), (0.93, "#feebb9"), (1.00, "#fff6ec")],
    "giorno": [(0.00, "#254987"), (0.22, "#336ba3"), (0.48, "#4994c6"), (0.72, "#7bbbdc"), (0.90, "#b8deef"),
               (1.00, "#fff6ec")],
    "tramonto": [(0.00, "#202755"), (0.18, "#762c41"), (0.36, "#a34551"), (0.52, "#d0584c"), (0.65, "#e95631"),
                 (0.77, "#ee8049"), (0.87, "#eaa65a"), (0.95, "#f9d180"), (1.00, "#fceb7d")],
    "notte": [(0.00, "#120a0e"), (0.40, "#202755"), (0.78, "#254987"), (1.00, "#336ba3")],
    # tempesta (14/12/2026, video Columbus): blu ardesia cupo, orizzonte grigio-azzurro; niente stelle
    "tempesta": [(0.00, "#0e0e1a"), (0.30, "#1a2036"), (0.62, "#2a3450"), (0.86, "#3e4c6a"), (1.00, "#56647e")],
}
NIGHT = ("notte", "tempesta")
# sole / luna: centro (x, y), raggio, colori [nucleo, bordo, alone]
BODIES = {
    "alba": ((196, 448), 22, ["#fff6ec", "#fceb7d", "#f9d180"]),
    "giorno": ((62, 70), 13, ["#fff6ec", "#fff6ec", "#b8deef"]),
    "tramonto": ((92, 430), 30, ["#fceb7d", "#f4d13c", "#ee8049"]),
    "notte": ((206, 92), 12, ["#f4e1cd", "#d1c9cb", "#254987"]),
    "tempesta": ((214, 300), 7, ["#e8ecf4", "#b8c0d0", "#3e4c6a"]),     # luna piccola, tra le nuvole basse
}
# nuvole: [luce, corpo, ombra, ombra fonda] per ora del giorno
CLOUD_COLORS = {
    "alba": ["#feebb9", "#f3bea1", "#c182a4", "#8a5a9a"],
    "giorno": ["#fff6ec", "#f4e1cd", "#b8deef", "#7bbbdc"],
    "tramonto": ["#f9d180", "#ee8049", "#a34551", "#762c41"],
    "notte": ["#6a7fb4", "#336ba3", "#254987", "#202755"],
    "tempesta": ["#6a7894", "#46526c", "#2c3450", "#1a2034"],
}


def _hash(x, y, s):
    h = (np.asarray(x, np.int64) * 374761393 + np.asarray(y, np.int64) * 668265263 + s * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 0xFFFFFFFF




def gradient(name: str, w=W, h=H, soft=False) -> np.ndarray:
    """Sfumatura a bande con passaggi in dithering Bayer (il colore cambia solo tra due bande vicine)."""
    keys = SKIES[name]   # colori originali (il giorno più chiaro era stato annullato dal titolare)
    y, x = np.mgrid[0:h, 0:w]
    v = y / (h - 1)
    img = np.zeros((h, w, 3), np.uint8)
    th = BAYER[y % 4, x % 4]
    for (a, ca), (b, cb) in zip(keys, keys[1:]):
        m = (v >= a) & (v <= b)
        f = (v - a) / max(1e-6, b - a)
        if not soft:
            f = np.clip((f - 0.35) / 0.65, 0, 1)        # v1: banda piena per il primo terzo, poi passaggio a dithering
        # v2 (soft): dithering su tutta la banda = sfumatura continua a puntini, come nel riferimento
        img[m] = np.where((f[m] > th[m])[:, None], hx(cb), hx(ca))
    return img


def _disc(img, cx, cy, r, col, mask_fn=None):
    y, x = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    d = np.hypot(x - cx, (y - cy))
    m = d <= r
    if mask_fn is not None:
        m &= mask_fn(x, y)
    img[m] = hx(col)
    return d


def sky(name: str, t: float = 0.0, period: float = 8.0, w=W, h=H, soft=False) -> np.ndarray:
    img = gradient(name, w, h, soft)
    (cx, cy), r, (core, rim, glow) = BODIES[name]
    cx, cy, r = int(cx * w / W), int(cy * h / H), int(round(r * w / W))
    y, x = np.mgrid[0:h, 0:w]
    th = BAYER[y % 4, x % 4]
    d = np.hypot(x - cx, y - cy)
    if name not in NIGHT:
        # alone: due anelli in dithering attorno al disco
        img[(d < r * 2.0) & ((1 - (d - r) / r) * 0.55 > th)] = hx(glow)
        img[(d < r * 1.35) & ((1 - (d - r) / (r * 0.35)) * 0.8 > th)] = hx(rim)
        img[d <= r] = hx(rim)
        img[d <= r - 2] = hx(core)
        if name in ("alba", "tramonto"):              # disco che tocca l'orizzonte: righe orizzontali scure (16-bit)
            for k, yy in enumerate(range(cy + 4, min(h, cy + r + 1), 5)):
                img[yy:yy + 1 + k // 2][(d[yy:yy + 1 + k // 2] <= r)] = hx(glow)
    else:
        # luna: disco con crateri e piccolo alone
        img[(d < r + 5) & ((1 - (d - r) / 5) * 0.5 > th)] = hx("#336ba3")
        img[d <= r] = hx(rim)
        img[np.hypot(x - cx + 2, y - cy + 2) <= r - 1] = hx(core)
        for ox, oy, rr in ((3, -2, 2.2), (-4, 3, 1.6), (4, 5, 1.2)):
            img[np.hypot(x - cx - ox, y - cy - oy) <= rr] = hx(rim)
        if name != "notte":
            return img
        # stelle: pixel sparsi, più fitte in alto, brillano in modo periodico; alcune a croce
        rnd = _hash(x, y, 11)
        dens = 0.012 * (1 - y / h) ** 1.5
        st = (rnd < dens) & (d > r + 6)
        ph = _hash(x, y, 12)
        k = np.round(1 + 2 * _hash(x, y, 13))                       # 1..3 lampi per periodo: loop esatto
        tw = 0.5 + 0.5 * np.sin(2 * np.pi * (k * t / period + ph))
        img[st & (tw > 0.35)] = hx("#b8deef")
        img[st & (tw > 0.8)] = hx("#fff6ec")
        big = st & (rnd < dens * 0.12) & (y < h * 0.6)
        for yy, xx in zip(*np.nonzero(big)):
            on = tw[yy, xx] > 0.5
            col = hx("#fff6ec") if on else hx("#7bbbdc")
            for dy, dx in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= yy + dy < h and 0 <= xx + dx < w and (on or (dy, dx) == (0, 0)):
                    img[yy + dy, xx + dx] = col
    return img


# ---------------------------------------------------------------- cielo continuo (stili v2 e v3)
def _lerp_keys(keys, v):
    """Colore continuo (float 0..255) lungo la verticale v (0 in alto, 1 all'orizzonte)."""
    pos = np.array([k for k, _ in keys]); cols = np.array([hx(c) for _, c in keys], np.float32)
    out = np.empty(v.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(v, pos, cols[:, c])
    return out


def smooth_sky(name: str, t: float = 0.0, period: float = 8.0, w=W, h=H) -> np.ndarray:
    """Cielo a sfumatura CONTINUA (niente fasce): stessi colori chiave del cielo originale, interpolati in modo
    continuo, con un velo di dithering fine solo per non far vedere i gradini degli 8 bit. Dinamico: le fasce
    respirano piano (periodo = loop del video) e il cielo si scalda in modo morbido attorno al sole."""
    keys = SKIES[name]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = y / (h - 1)
    ph = 2 * np.pi * t / period
    # respiro lento: la sfumatura sale e scende di pochi punti, con una leggera onda orizzontale
    v = np.clip(v + 0.025 * np.sin(ph) + 0.012 * np.sin(2 * np.pi * x / w + ph) * (1 - v), 0, 1)
    img = _lerp_keys(keys, v)
    (cx, cy), r, (core, rim, glow) = BODIES[name]
    cx, cy, r = cx * w / W, cy * h / H, r * w / W
    d = np.hypot(x - cx, y - cy)
    if name not in NIGHT:                                 # alone del sole: luce morbida che si allarga e pulsa piano
        k = (1 + 0.06 * np.sin(ph)) * (2.2 if name == "giorno" else 4.5)
        a = np.exp(-((d / (r * k)) ** 2))[..., None] * (0.55 if name == "giorno" else 0.75)
        img = img * (1 - a) + hx(glow).astype(np.float32) * a
        a2 = np.exp(-((d / (r * 1.6)) ** 2))[..., None] * 0.8
        img = img * (1 - a2) + hx(rim).astype(np.float32) * a2
        img[d <= r] = hx(rim); img[d <= r - 2 * w / W] = hx(core)
    else:                                                 # luna con alone freddo
        a = np.exp(-((d / (r * 3.0)) ** 2))[..., None] * 0.45
        img = img * (1 - a) + hx("#4994c6").astype(np.float32) * a
    if name == "tempesta":
        img = _storm(img, x, y, t, period, w, h)
    img = img + (BAYER[y.astype(int) % 4, x.astype(int) % 4] - 0.5)[..., None] * 3.0   # anti-gradini, invisibile
    img = np.clip(img, 0, 255).astype(np.uint8)
    if name in NIGHT:                                     # luna, crateri e stelle come nel cielo originale
        st = sky(name, t, period, w, h, soft=True)
        m = (np.hypot(x - cx, y - cy) <= r) | np.isin(st.reshape(-1, 3).view([("", np.uint8)] * 3).ravel(),
            np.array([tuple(hx(c)) for c in ("#fff6ec", "#b8deef", "#7bbbdc")], dtype=[("", np.uint8)] * 3)).reshape(h, w)
        m &= (y < h * 0.95)
        img[m] = st[m]
    return img


def _vnoise(x, y, cell, seed):
    """Rumore a valori morbido (deterministico) su una griglia di `cell` pixel."""
    gx, gy = x / cell, y / cell
    x0, y0 = np.floor(gx).astype(np.int64), np.floor(gy).astype(np.int64)
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(x0, y0, seed), _hash(x0 + 1, y0, seed)
    c, d = _hash(x0, y0 + 1, seed), _hash(x0 + 1, y0 + 1, seed)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def _storm(img, x, y, t, period, w, h):
    """Tempesta: banchi di nuvole scure a strati (scorrono piano, periodici) e un lampo per periodo, con fulmine."""
    sc = w / W
    drift = 6 * sc * np.sin(2 * np.pi * t / period)                  # avanti e indietro: loop esatto
    n = 0.55 * _vnoise(x + drift, y * 1.8, 46 * sc, 31) + 0.3 * _vnoise(x - drift * 1.5, y * 2.2, 20 * sc, 32) \
        + 0.15 * _vnoise(x + drift * 2, y * 2.5, 9 * sc, 33)
    v = y / (h - 1)
    band = np.clip(1 - np.abs(v - 0.42) / 0.42, 0, 1) ** 0.7                     # più fitte a metà cielo
    cover = np.clip((n - 0.42) / 0.18, 0, 1) * band
    lit = np.clip((n - 0.62) / 0.15, 0, 1) * band                                  # bordi alti illuminati dalla luna
    dark = np.array(hx("#141a2c"), np.float32); rim = np.array(hx("#56647e"), np.float32)
    img = img * (1 - cover[..., None] * 0.85) + dark * cover[..., None] * 0.85
    img = img * (1 - lit[..., None] * 0.35) + rim * lit[..., None] * 0.35
    # lampo: un solo colpo per periodo, a 62% del giro, lungo 4 fotogrammi (2 accesi, 1 spento, 1 acceso)
    ph = ((t / period) % 1.0) * period - 0.62 * period
    on = (0 <= ph < 2 / 30) or (3 / 30 <= ph < 4 / 30)
    if on:
        img = img + np.clip(1.0 - cover, 0.25, 1.0)[..., None] * np.array([34, 38, 54], np.float32)
        rng = np.random.default_rng(7)
        px, py = 70 * sc, 150 * sc
        pts = [(px, py)]
        while py < h * 0.86:
            py += rng.uniform(8, 16) * sc; px += rng.uniform(-9, 9) * sc; pts.append((px, py))
        bolt = np.zeros((h, w), bool)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            for k in np.linspace(0, 1, int(max(abs(bx - ax), abs(by - ay))) + 2):
                xi, yi = int(round(ax + (bx - ax) * k)), int(round(ay + (by - ay) * k))
                if 0 <= yi < h and 0 <= xi < w:
                    bolt[yi, max(0, xi - int(sc)):xi + 1] = True
        glow = np.zeros((h, w), bool)
        glow[:, 1:] |= bolt[:, :-1]; glow[:, :-1] |= bolt[:, 1:]
        img[glow & ~bolt] = hx("#9ab0e0"); img[bolt] = hx("#f4f8ff")
    return img


# ---------------------------------------------------------------- nuvole
def cloud_sprite(name: str, seed: int, size: float = 1.0, soft: bool = False) -> np.ndarray:
    """Una nuvola pixel art RGBA: sbuffi di cerchi su una base piatta, 4 toni (luce in alto verso il sole)."""
    rng = np.random.default_rng(seed)
    cw = int(70 * size + rng.integers(0, int(40 * size) + 1)); ch = int(28 * size)
    puffs = []
    n = int(4 + rng.integers(0, 3))
    for i in range(n):
        px = cw * (0.15 + 0.7 * i / (n - 1)) + rng.normal(0, 3 * size)
        r = (9 + 7 * np.sin(np.pi * i / (n - 1)) + rng.uniform(-2, 3)) * size
        puffs.append((px, ch - r * 0.7, r))
    hh = int(ch + 4)
    y, x = np.mgrid[0:hh, 0:cw + 8]
    inside = np.zeros(x.shape, bool)
    nz = np.full(x.shape, -1.0)
    for px, py, r in puffs:
        d2 = ((x - px - 4) ** 2 + ((y - py) * 1.15) ** 2) / r ** 2
        m = d2 <= 1
        inside |= m
        # "altezza" della superficie dello sbuffo: per la luce
        nz = np.where(m, np.maximum(nz, (y - (py - r)) / (2 * r)), nz)
    inside &= y <= ch                                         # base piatta
    (sx, sy), _, _ = BODIES[name]
    lx = -0.35 if sx < W / 2 else 0.35                        # luce dal lato del sole
    shade = nz + lx * ((x - cw / 2) / cw) * 0.6 + (y / ch) * 0.35
    th = BAYER[y % 4, x % 4]
    tone = np.where(shade < 0.42, 0, np.where(shade < 0.62, 1, np.where(shade < 0.8, 2, 3)))
    # passaggi morbidi: un pizzico di dithering tra i toni vicini
    edge = ((shade % 0.2) / 0.2 > 0.75) & (th > 0.6)
    tone = np.clip(tone + edge, 0, 3)
    tone[(y >= ch - 2) & inside] = 3                          # pancia piatta in ombra fonda
    cols = np.array([hx(c) for c in CLOUD_COLORS[name]])
    rgba = np.zeros((hh, cw + 8, 4), np.uint8)
    rgba[inside, :3] = cols[tone[inside]]
    rgba[inside, 3] = 255
    if soft:                                                   # v2: bordo a puntini + filo di luce dal lato del sole
        p = np.pad(inside, 1)
        border = inside & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
        sunside = (np.sign(x - cw / 2) == np.sign(lx)) | (y < ch * 0.45)
        rgba[border & sunside, :3] = hx(CLOUD_COLORS[name][0]) if name != "notte" else hx("#7bbbdc")
        rgba[border & ~sunside & ((x + y) % 2 == 0), 3] = 0
        rgba[(tone == 3) & inside & ((x + y) % 2 == 0) & (y >= ch - 2), 3] = 0
    return rgba


ASSETS = Path(__file__).resolve().parents[2] / "assets" / "sky"


class Clouds:
    """Tre livelli di nuvole lente che scorrono a velocità diverse (pixel nativi al secondo: lontane 1, medie 2,
    vicine 3 = 4/8/12 px al secondo sul video finale). Gli sprite vengono dalla libreria `assets/sky/clouds/`
    (texture fisse) se ci sono, altrimenti sono disegnati in codice.
    period = None: scorrono sempre in avanti (video lunghi, non in loop).
    period = P:    video in loop di P secondi: ogni nuvola ondeggia avanti e indietro con la stessa velocità massima,
                   così il primo e l'ultimo fotogramma coincidono senza farle correre."""
    LAYERS = {"far": (0.55, 1.0, (120, 250)), "mid": (0.85, 2.0, (60, 200)), "near": (1.25, 3.0, (20, 160))}  # scala, px/s, fascia y

    def __init__(self, name: str, seed: int = 1, period: float | None = None, count=(4, 3, 2), speed: float = 1.0, w=W, h=H, soft=False):
        self.name, self.period, self.w, self.h, self.speed, self.soft = name, period, w, h, speed, soft
        rng = np.random.default_rng(seed)
        self.items = {}
        for li, ((layer, (scale, v, (y0, y1))), n) in enumerate(zip(self.LAYERS.items(), count)):
            its = []
            for i in range(n):
                spr = self._sprite(name, layer, i, seed * 100 + li * 17 + i, scale)
                its.append((spr, (i + rng.uniform(0.1, 0.6)) / n, int(rng.uniform(y0, y1) * h / H)))
            self.items[layer] = (its, v)

    def _sprite(self, name, layer, i, sd, scale):
        f = ASSETS / "clouds" / f"{name}_{layer}_{i}.png"
        if self.soft:
            spr = cloud_sprite(name, sd, scale * self.w / W, soft=True)
            return self._fade(spr) if layer == "far" else spr
        if f.exists():
            from PIL import Image
            return np.asarray(Image.open(f).convert("RGBA")).copy()
        spr = cloud_sprite(name, sd, scale)
        return self._fade(spr) if layer == "far" else spr

    def _fade(self, spr):
        cols = np.array([hx(c) for c in CLOUD_COLORS[self.name]])
        out = spr.copy()
        a = out[..., 3] > 0
        m = a & (out[..., :3] == cols[0]).all(-1)                    # lontane: niente luce piena
        out[m, :3] = cols[1]
        return out

    def x_of(self, spr, off, v, t):
        sw = spr.shape[1]
        span = self.w + sw
        v = v * self.speed
        if self.period:
            amp = v * self.period / (2 * np.pi)
            return int(round(off * span - sw + amp * np.sin(2 * np.pi * t / self.period)))
        return int(round((off * span + v * t) % span)) - sw          # pixel interi: scorrimento rigido

    def draw_layer(self, frame: np.ndarray, t: float, layer: str) -> np.ndarray:
        its, v = self.items[layer]
        for spr, off, yy in its:
            self._blit(frame, spr, self.x_of(spr, off, v, t), yy)
        return frame

    def draw(self, frame: np.ndarray, t: float) -> np.ndarray:
        for layer in ("far", "mid", "near"):
            self.draw_layer(frame, t, layer)
        return frame

    @staticmethod
    def _blit(frame, spr, x, y):
        h, w = spr.shape[:2]
        H_, W_ = frame.shape[:2]
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        s = spr[y0 - y:y1 - y, x0 - x:x1 - x]
        m = s[..., 3] > 0
        frame[y0:y1, x0:x1][m] = s[..., :3][m]


def base(name: str, t: float = 0.0, period: float = 8.0) -> np.ndarray:
    """Cielo dalla libreria (`assets/sky/<nome>.png`, texture fissa); la notte ridisegna solo lo scintillio."""
    f = ASSETS / f"{name}.png"
    if name not in NIGHT and f.exists():
        from PIL import Image
        return np.asarray(Image.open(f).convert("RGB")).copy()
    return sky(name, t, period)


# --------------------------------------------------------------- scelta del cielo per un video
HOURS = [(5.0, "notte"), (7.5, "alba"), (17.5, "giorno"), (20.5, "tramonto"), (24.0, "notte")]
WORDS = {"alba": ["alba", "sunrise", "dawn", "mattina presto", "early morning"],
         "tramonto": ["tramonto", "sunset", "dusk", "sera", "evening", "aperitivo", "golden hour"],
         "notte": ["notte", "night", "midnight", "mezzanotte", "stelle", "stars", "moon", "luna"],
         "giorno": ["giorno", "day", "pomeriggio", "afternoon", "mezzogiorno", "noon", "soleggiato", "sunny", "mattina", "morning"]}


def pick(hour: float | None = None, text: str = "") -> str:
    """Cielo per un video: 1) orario se comunicato (ore 0-24), 2) parole del prompt, 3) giorno."""
    if hour is not None:
        h = float(hour) % 24
        return next(n for lim, n in HOURS if h < lim)
    low = text.lower()
    for n in ("alba", "tramonto", "notte", "giorno"):
        if any(wd in low for wd in WORDS[n]):
            return n
    return "giorno"


def resolve(cfg, spec: dict | None = None) -> dict:
    """Configurazione del cielo da JSON: "tramonto" | {"name"|"hour", "clouds", "seed", "speed"} | "auto"."""
    spec = spec or {}
    if isinstance(cfg, str):
        cfg = {"name": cfg}
    cfg = dict(cfg or {})
    name = cfg.get("name", "auto")
    if name == "auto":
        text = " ".join(str(spec.get(k, "")) for k in ("title", "caption", "prompt", "name"))
        name = pick(cfg.get("hour", spec.get("hour")), text)
    return {"name": name, "clouds": cfg.get("clouds", True), "seed": int(cfg.get("seed", 3)),
            "speed": float(cfg.get("speed", 1.0)),
            "count": tuple(cfg.get("count", (5, 5, 4) if name == "tempesta" else (4, 3, 2)))}


class Backdrop:
    """Cielo + nuvole pronti per il montaggio: frame(t) -> (480, 270, 3)."""

    def __init__(self, cfg, spec=None, period=None, w=W, h=H, soft=False):
        self.timeline = None
        if isinstance(cfg, dict) and cfg.get("timeline"):      # più cieli nel tempo: [[t, nome], ...]
            self.timeline = [(float(t), n) for t, n in cfg["timeline"]]
            self.subs = {n: Backdrop(n, spec, period, w, h, soft) for _, n in self.timeline}
            cfg = self.timeline[0][1]
        self.cfg = resolve(cfg, spec)
        self.period, self.w, self.h, self.soft = period, w, h, soft
        self.clouds = Clouds(self.cfg["name"], self.cfg["seed"], period, self.cfg["count"], self.cfg["speed"], w, h, soft) if self.cfg["clouds"] else None

    def frame(self, t: float) -> np.ndarray:
        if self.timeline:
            tl = self.timeline
            if t <= tl[0][0]:
                return self.subs[tl[0][1]].frame(t)
            for (t0, a), (t1, b) in zip(tl, tl[1:]):
                if t < t1:
                    k = (t - t0) / (t1 - t0); k = k * k * (3 - 2 * k)
                    A, B = self.subs[a].frame(t), self.subs[b].frame(t)
                    y, x = np.mgrid[0:self.h, 0:self.w]
                    return np.where((k > BAYER[y % 4, x % 4])[..., None], B, A)   # dissolvenza a puntini
            return self.subs[tl[-1][1]].frame(t)
        if (self.w, self.h) == (W, H):
            img = base(self.cfg["name"], t, self.period or 8.0)
        elif self.soft:                             # stili v2/v3: sfumatura continua e dinamica
            img = smooth_sky(self.cfg["name"], t, self.period or 8.0, self.w, self.h)
        else:
            img = sky(self.cfg["name"], t, self.period or 8.0, self.w, self.h, self.soft)
        return self.clouds.draw(img, t) if self.clouds else img


def export_assets():
    """Salva la libreria di texture fisse: assets/sky/<nome>.png e assets/sky/clouds/<nome>_<livello>_<i>.png."""
    from PIL import Image
    (ASSETS / "clouds").mkdir(parents=True, exist_ok=True)
    cat = {}
    for n in NAMES:
        Image.fromarray(sky(n, 0.0)).save(ASSETS / f"{n}.png")
        files = [f"sky/{n}.png"]
        for li, (layer, (scale, _, _)) in enumerate(Clouds.LAYERS.items()):
            for i in range(4):
                spr = cloud_sprite(n, 3 * 100 + li * 17 + i, scale)
                if layer == "far":
                    cols = np.array([hx(c) for c in CLOUD_COLORS[n]]); m = (spr[..., 3] > 0) & (spr[..., :3] == cols[0]).all(-1)
                    spr[m, :3] = cols[1]
                Image.fromarray(spr, "RGBA").save(ASSETS / "clouds" / f"{n}_{layer}_{i}.png")
                files.append(f"sky/clouds/{n}_{layer}_{i}.png")
        cat[n] = files
    return cat


NAMES = ["alba", "giorno", "tramonto", "notte"]


def _sheet(t=0.0):
    rows = []
    for row in range(3):
        cols = []
        for i, n in enumerate(NAMES):
            cl = Clouds(n, seed=3)
            if row == 0:
                img = sky(n, t)
            elif row == 1:
                img = np.zeros((H, W, 3), np.uint8); img[:] = (40, 40, 44)
                img[(np.indices((H, W)).sum(0) // 8) % 2 == 0] = (52, 52, 58)
                cl.draw(img, t)
            else:
                img = cl.draw(sky(n, t), t)
            cols.append(img)
            cols.append(np.full((H, 4, 3), 18, np.uint8))
        rows.append(np.concatenate(cols[:-1], 1))
        rows.append(np.full((4, rows[-1].shape[1], 3), 18, np.uint8))
    return np.concatenate(rows[:-1], 0)


if __name__ == "__main__":
    import json, sys
    from PIL import Image
    if "--export" in sys.argv:
        cat = export_assets()
        cf = ASSETS.parent / "catalog.json"
        allc = json.loads(cf.read_text()) if cf.exists() else {}
        allc["sky"] = cat
        cf.write_text(json.dumps(allc, indent=1, ensure_ascii=False))
        print("libreria salvata in assets/sky (catalogo assets/catalog.json)")
    out = Path("output"); out.mkdir(exist_ok=True)
    s = _sheet()
    Image.fromarray(s).resize((s.shape[1] * 2, s.shape[0] * 2), Image.NEAREST).save(out / "cieli.png")
    # loop di 8 s: 4 cieli in griglia 2x2, 1080x1920
    fps, period = 30, 8.0
    clouds = [Clouds(n, seed=3, period=period) for n in NAMES]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W * 2}x{H * 2}", "-r", str(fps),
                          "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                          "-vf", "scale=1080:1920:flags=neighbor", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                          "-c:a", "aac", "-movflags", "+faststart", str(out / "cieli_loop.mp4")], stdin=subprocess.PIPE)
    first = last = None
    for f in range(int(fps * period)):
        t = f / fps
        tiles = [c.draw(base(n, t), t) for n, c in zip(NAMES, clouds)]
        fr = np.concatenate([np.concatenate(tiles[:2], 1), np.concatenate(tiles[2:], 1)], 0)
        if f == 0:
            first = fr
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    t = period
    loop = np.concatenate([np.concatenate([c.draw(base(n, t), t) for n, c in list(zip(NAMES, clouds))[:2]], 1),
                           np.concatenate([c.draw(base(n, t), t) for n, c in list(zip(NAMES, clouds))[2:]], 1)], 0)
    print("scritto output/cieli.png e output/cieli_loop.mp4; loop: pixel diversi a t=8 s:", int((loop != first).any(-1).sum()))
