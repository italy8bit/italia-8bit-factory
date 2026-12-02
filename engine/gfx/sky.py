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
Prova: python3 -m engine.gfx.sky -> output/cieli.png (cielo / nuvole / insieme) e output/cieli_loop.mp4 (8 s, loop)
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
}
# sole / luna: centro (x, y), raggio, colori [nucleo, bordo, alone]
BODIES = {
    "alba": ((196, 448), 22, ["#fff6ec", "#fceb7d", "#f9d180"]),
    "giorno": ((62, 70), 13, ["#fff6ec", "#fff6ec", "#b8deef"]),
    "tramonto": ((92, 430), 30, ["#fceb7d", "#f4d13c", "#ee8049"]),
    "notte": ((206, 92), 12, ["#f4e1cd", "#d1c9cb", "#254987"]),
}
# nuvole: [luce, corpo, ombra, ombra fonda] per ora del giorno
CLOUD_COLORS = {
    "alba": ["#feebb9", "#f3bea1", "#c182a4", "#8a5a9a"],
    "giorno": ["#fff6ec", "#f4e1cd", "#b8deef", "#7bbbdc"],
    "tramonto": ["#f9d180", "#ee8049", "#a34551", "#762c41"],
    "notte": ["#6a7fb4", "#336ba3", "#254987", "#202755"],
}


def _hash(x, y, s):
    h = (np.asarray(x, np.int64) * 374761393 + np.asarray(y, np.int64) * 668265263 + s * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 0xFFFFFFFF


def gradient(name: str, w=W, h=H) -> np.ndarray:
    """Sfumatura a bande con passaggi in dithering Bayer (il colore cambia solo tra due bande vicine)."""
    keys = SKIES[name]
    y, x = np.mgrid[0:h, 0:w]
    v = y / (h - 1)
    img = np.zeros((h, w, 3), np.uint8)
    th = BAYER[y % 4, x % 4]
    for (a, ca), (b, cb) in zip(keys, keys[1:]):
        m = (v >= a) & (v <= b)
        f = (v - a) / max(1e-6, b - a)
        f = np.clip((f - 0.35) / 0.65, 0, 1)            # banda piena per il primo terzo, poi passaggio a dithering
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


def sky(name: str, t: float = 0.0, period: float = 8.0, w=W, h=H) -> np.ndarray:
    img = gradient(name, w, h)
    (cx, cy), r, (core, rim, glow) = BODIES[name]
    y, x = np.mgrid[0:h, 0:w]
    th = BAYER[y % 4, x % 4]
    d = np.hypot(x - cx, y - cy)
    if name != "notte":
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


# ---------------------------------------------------------------- nuvole
def cloud_sprite(name: str, seed: int, size: float = 1.0) -> np.ndarray:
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
    return rgba


class Clouds:
    """Tre livelli di nuvole che scorrono a velocità diverse. Periodico: in `period` secondi ogni livello fa
    giri interi dello schermo, quindi il primo e l'ultimo fotogramma di un loop coincidono."""
    LAYERS = {"far": (0.55, 1, (120, 250)), "mid": (0.85, 2, (60, 200)), "near": (1.25, 3, (20, 160))}   # scala, giri, fascia y

    def __init__(self, name: str, seed: int = 1, period: float = 8.0, count=(4, 3, 2), w=W, h=H):
        self.name, self.period, self.w, self.h = name, period, w, h
        rng = np.random.default_rng(seed)
        self.items = {}
        for li, ((layer, (scale, laps, (y0, y1))), n) in enumerate(zip(self.LAYERS.items(), count)):
            its = []
            for i in range(n):
                spr = cloud_sprite(name, seed * 100 + li * 17 + i, scale)
                if layer == "far":                                   # lontane: più piccole e più vicine al cielo
                    spr = self._fade(spr)
                its.append((spr, (i + rng.uniform(0.1, 0.6)) / n, int(rng.uniform(y0, y1))))
            self.items[layer] = (its, laps)

    def _fade(self, spr):
        cols = np.array([hx(c) for c in CLOUD_COLORS[self.name]])
        out = spr.copy()
        a = out[..., 3] > 0
        lum = out[..., :3].astype(int) @ np.array([3, 6, 1])
        for k in (0,):                                                # lontane: niente luce piena
            m = a & (lum == int(cols[k].astype(int) @ np.array([3, 6, 1])))
            out[m, :3] = cols[1]
        return out

    def draw_layer(self, frame: np.ndarray, t: float, layer: str) -> np.ndarray:
        its, laps = self.items[layer]
        for spr, off, yy in its:
            sw = spr.shape[1]
            span = self.w + sw
            x = int(round(((off + laps * t / self.period) % 1.0) * span)) - sw   # pixel interi: scorrimento rigido
            self._blit(frame, spr, x, yy)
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


NAMES = ["alba", "giorno", "tramonto", "notte"]


def _sheet(t=0.0):
    rows = []
    for row in range(3):
        cols = []
        for i, n in enumerate(NAMES):
            cl = Clouds(n, seed=3 + i)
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
    from PIL import Image
    out = Path("output"); out.mkdir(exist_ok=True)
    s = _sheet()
    Image.fromarray(s).resize((s.shape[1] * 2, s.shape[0] * 2), Image.NEAREST).save(out / "cieli.png")
    # loop di 8 s: 4 cieli in griglia 2x2, 1080x1920
    fps, period = 30, 8.0
    clouds = [Clouds(n, seed=3 + i) for i, n in enumerate(NAMES)]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W * 2}x{H * 2}", "-r", str(fps),
                          "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                          "-vf", "scale=1080:1920:flags=neighbor", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                          "-c:a", "aac", "-movflags", "+faststart", str(out / "cieli_loop.mp4")], stdin=subprocess.PIPE)
    first = last = None
    for f in range(int(fps * period)):
        t = f / fps
        tiles = [c.draw(sky(n, t), t) for n, c in zip(NAMES, clouds)]
        fr = np.concatenate([np.concatenate(tiles[:2], 1), np.concatenate(tiles[2:], 1)], 0)
        if f == 0:
            first = fr
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    t = period
    loop = np.concatenate([np.concatenate([c.draw(sky(n, t), t) for n, c in list(zip(NAMES, clouds))[:2]], 1),
                           np.concatenate([c.draw(sky(n, t), t) for n, c in list(zip(NAMES, clouds))[2:]], 1)], 0)
    print("scritto output/cieli.png e output/cieli_loop.mp4; loop: pixel diversi a t=8 s:", int((loop != first).any(-1).sum()))
