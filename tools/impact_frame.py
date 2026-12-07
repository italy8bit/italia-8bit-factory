"""IMPACT MODE: frame dimostrativo statico (proof of concept).

Livelli: 1) fondale verde (l'immagine di riferimento, già verde, rimappata sulla palette)
         2) parola gigante in pixel art dietro al soggetto
         3) lupo originale (colori intatti) + outline avorio spessa.
Tutto in codice (numpy + Pillow). Griglia nativa 360x640 (il riferimento è già pixel art 3x).
Uso: python3 -m tools.impact_frame [immagine] -> output/impact_mode_frame.png
"""
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
W, H, S = 360, 640, 3

PAL = np.array([[0x1E, 0x3E, 0x06], [0x42, 0x73, 0x08], [0x7E, 0x9B, 0x17],
                [0xB2, 0xC9, 0x46], [0xF9, 0xFA, 0xCD]], float)
IVORY = np.array([0xFB, 0xF6, 0xE2])
BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0

# --- font "impatto": 7x10, aste da 2 pixel --------------------------------
_G = {
 "A": [".#####.", "#######", "##...##", "##...##", "#######", "#######", "##...##", "##...##", "##...##", "##...##"],
 "S": [".######", "#######", "##.....", "##.....", "######.", ".######", ".....##", ".....##", "#######", "######."],
 "U": ["##...##"] * 8 + ["#######", ".#####."],
 "R": ["######.", "#######", "##...##", "##...##", "#######", "######.", "##.##..", "##..##.", "##...##", "##...##"],
 "D": ["######.", "#######"] + ["##...##"] * 6 + ["#######", "######."],
 "O": [".#####.", "#######"] + ["##...##"] * 6 + ["#######", ".#####."],
 "!": ["###"] * 6 + [".#.", "...", "###", "###"],
}


def text_mask(text, scale, gap=1):
    gl = [np.array([[c == "#" for c in r] for r in _G[ch]]) for ch in text]
    w = sum(g.shape[1] + gap for g in gl) - gap
    m = np.zeros((10, w), bool)
    x = 0
    for g in gl:
        m[:, x:x + g.shape[1]] = g
        x += g.shape[1] + gap
    return np.repeat(np.repeat(m, scale, 0), scale, 1)


def shift(m, dy, dx):
    out = np.zeros_like(m)
    h, w = m.shape
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = m[max(-dy, 0):h - max(dy, 0), max(-dx, 0):w - max(dx, 0)]
    return out


def dilate(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + r:      # disco "pixel" pulito
                out |= shift(m, dy, dx)
    return out


def erode(m, r):
    return ~dilate(~m, r)


def components(m):
    lab = np.zeros(m.shape, int)
    n = 0
    sizes = {}
    for y, x in zip(*np.nonzero(m)):
        if lab[y, x]:
            continue
        n += 1
        q = deque([(y, x)]); lab[y, x] = n; c = 0
        while q:
            cy, cx = q.popleft(); c += 1
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < m.shape[0] and 0 <= nx < m.shape[1] and m[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = n; q.append((ny, nx))
        sizes[n] = c
    return lab, sizes


def fill_holes(m):
    lab, _ = components(~m)
    border = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
    return m | ~np.isin(lab, list(border))


def poly_mask(pts, shape):
    from PIL import ImageDraw
    im = Image.new("1", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon(pts, fill=1)
    return np.asarray(im, bool)


def wolf_mask(src):
    g_b = src[..., 1] - src[..., 2]
    m = g_b < 20                                   # il verde ha sempre G >> B; il lupo no
    # mani: bianche con riflessi verdastri, soglia più larga solo lì
    hands = poly_mask([(97, 392), (130, 392), (130, 429), (97, 429)], m.shape) | \
        poly_mask([(234, 378), (258, 378), (258, 428), (234, 428)], m.shape)
    m |= hands & (g_b < 46) & (src.mean(2) > 110)
    roi = np.zeros_like(m); roi[175:432, 60:300] = True
    m &= roi
    m = erode(m, 1); m = dilate(m, 1)              # via i puntini del fondale
    lab, sizes = components(m)
    m = lab == max(sizes, key=sizes.get)
    # punte delle orecchie: nel riferimento sono contaminate dal verde, le chiudo a triangolo
    m |= poly_mask([(104, 196), (121, 207), (128, 232), (112, 232)], m.shape)
    m |= poly_mask([(249, 185), (228, 214), (236, 232), (252, 226)], m.shape)
    m = dilate(erode(dilate(m, 2), 2), 0)          # chiusura: buchi fini nel pelo
    m = fill_holes(m)
    m &= g_b < 60 + 200 * poly_mask([(90, 180), (270, 180), (270, 300), (90, 300)], m.shape)
    return fill_holes(m)


def fix_ears(img, m):
    """Le punte verdi delle orecchie tornano blu (rampa del pelo, stessa luminanza)."""
    lum = img.mean(2)
    ear = m & (np.arange(H)[:, None] < 232) & (img[..., 1] > img[..., 2] + 10)
    blue = np.array([[22, 30, 90], [45, 70, 165], [80, 110, 210], [140, 170, 240]], float)
    t = np.clip((lum - 20) / 150, 0, 0.999) * 3
    i = t.astype(int)
    f = (t - i)[..., None]
    col = blue[i] * (1 - f) + blue[np.minimum(i + 1, 3)] * f
    img[ear] = col[ear]
    return img


def to_green(src):
    """Fondale: rampa a 5 verdi della palette, con dithering Bayer tra gradini vicini."""
    lum = (0.3 * src[..., 0] + 0.59 * src[..., 1] + 0.11 * src[..., 2])
    t = np.clip((lum - 25) / 205, 0, 1) * 4
    i = np.floor(t).astype(int)
    f = t - i
    b = BAYER4[np.arange(H)[:, None] % 4, np.arange(W)[None, :] % 4]
    i = np.minimum(i + (f > b), 4)
    return PAL[i]


def draw_word(img, text, scale, y0):
    face = text_mask(text, scale)
    h, w = face.shape
    x0 = (W - w) // 2
    full = np.zeros((H, W), bool)
    full[y0:y0 + h, x0:x0 + w] = face
    depth = 6
    ext = np.zeros_like(full)
    for k in range(1, depth + 1):
        ext |= shift(full, k, k // 2 + 1)
    ext &= ~full
    rim = dilate(full | ext, 2) & ~(full | ext)
    img[rim] = PAL[0]
    img[ext] = PAL[1]
    img[ext & shift(ext, 0, 1) & ~shift(ext, 1, 0)] = PAL[0] * 0.5 + PAL[1] * 0.5  # ombra interna
    # faccia: crema in alto, giallo pallido in basso, dithering ordinato
    yy = (np.arange(H)[:, None] - y0) / h
    b = BAYER4[np.arange(H)[:, None] % 4, np.arange(W)[None, :] % 4]
    pale = np.array([0xEE, 0xE8, 0x8C])
    lower = (yy > 0.45) & ((yy - 0.45) / 0.55 * 1.4 > b)
    face_col = np.where(lower[..., None], pale, PAL[4])
    img[full] = face_col[full]
    hi = full & ~shift(full, 1, 0)                 # luce sul bordo alto
    img[hi] = [255, 255, 240]
    sh = full & ~shift(full, -2, 0)                # ombra sul bordo basso
    img[sh] = [0xD8, 0xC8, 0x5A]
    return img


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "reference/lupo_impact_ref.jpg"
    big = np.asarray(Image.open(path).convert("RGB")).astype(float)
    src = big[1::S, 1::S][:H, :W]                  # centro di ogni blocco 3x3 = pixel nativo

    m = wolf_mask(src)
    bg = src.copy()                                # il fondale verde del riferimento, intatto
    bg = draw_word(bg, "ASSURDO!", 5, 150)         # dietro al soggetto: orecchie e testa lo coprono in parte

    wolf = fix_ears(src.copy(), m)
    out = bg
    ring = dilate(m, 4) & ~m                       # outline avorio: 4 px nativi = 12 px a 1080
    edge = dilate(m, 5) & ~dilate(m, 4)            # filo scuro esterno per staccare dal fondale
    out[edge] = PAL[0]
    out[ring] = IVORY
    out[m] = wolf[m]

    out = np.clip(out, 0, 255).astype(np.uint8)
    up = np.repeat(np.repeat(out, S, 0), S, 1)
    dst = ROOT / "output/impact_mode_frame.png"
    Image.fromarray(up).save(dst)
    Image.fromarray((m * 255).astype(np.uint8)).save(ROOT / "output/impact_mode_mask.png")
    print(dst, up.shape)


if __name__ == "__main__":
    main()
