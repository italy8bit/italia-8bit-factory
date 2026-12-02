"""Sfondo BLUEPRINT 8BIT ITALY per le scene "come funziona" (es. la moka in sezione).
Blu elettrico (tavolozza world/palette.json) con grana a pixel più scura, macchie morbide in dithering Bayer,
griglia da tavola tecnica a puntini, cornice con tacche agli angoli, vignettatura in dithering.
Titolo in tono (font ARCADE stile 'blue') e firma @8bititaly una riga sotto, allineati a sinistra (x 18),
in alto ma sotto la zona sicura (y >= 72).
Uso: python3 -m engine.gfx.blueprint ["HOW IT WORKS"] -> output/bg_how_it_works.png (1080x1920) e _native.png
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from engine.gfx import arcade_font, font

W, H = 270, 480
C = {k: np.array([int(v[i:i + 2], 16) for i in (1, 3, 5)], np.uint8) for k, v in {
    "navy": "#202755", "deep": "#254987", "base": "#336ba3", "light": "#4994c6", "pale": "#7bbbdc", "ice": "#b8deef"}.items()}
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def _hash(x, y, s):
    h = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 0xFFFFFFFF


def _value_noise(w, h, cell, seed):
    gx, gy = np.meshgrid(np.arange(w // cell + 2), np.arange(h // cell + 2))
    g = _hash(gx, gy, seed)
    y, x = np.mgrid[0:h, 0:w] / cell
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = x - x0, y - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = g[y0, x0], g[y0, x0 + 1], g[y0 + 1, x0], g[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def background(w=W, h=H, seed=8):
    y, x = np.mgrid[0:h, 0:w]
    th = BAYER[y % 4, x % 4]
    img = np.empty((h, w, 3), np.uint8); img[:] = C["base"]
    # macchie morbide più scure (due scale), in dithering: tono blu elettrico non piatto
    n = 0.65 * _value_noise(w, h, 40, seed) + 0.35 * _value_noise(w, h, 13, seed + 1)
    dark = np.clip((0.48 - n) / 0.25, 0, 1) * 0.5
    img[dark > th] = C["deep"]
    lite = np.clip((n - 0.74) / 0.2, 0, 1) * 0.3
    img[(lite > th) & (dark <= th)] = C["light"]
    # grana a pixel: blocchi 2x2 più scuri sparsi, qualche pixel chiaro
    bx, by = x // 2, y // 2
    img[_hash(bx, by, seed + 3) > 0.975] = C["deep"]
    img[(_hash(x, y, seed + 4) > 0.995)] = C["light"]
    # vignettatura in dithering verso i bordi
    r = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
    v = np.clip((r - 0.95) / 0.45, 0, 1)
    img[v > th] = C["deep"]
    img[(v - 0.55) * 2.2 > th] = C["navy"]
    # griglia da tavola tecnica: puntini ogni 10 px, crocette ogni 50 px (allineata al centro)
    gx, gy = (x - w // 2) % 10 == 0, (y - 40) % 10 == 0
    img[gx & gy & (v < 0.5)] = C["light"]
    mx, my = (x - w // 2) % 50 == 0, (y - 40) % 50 == 0
    cross = (mx & (np.abs((y - 40 + 25) % 50 - 25) <= 2)) | (my & (np.abs((x - w // 2 + 25) % 50 - 25) <= 2))
    img[cross & (v < 0.5)] = C["light"]
    # cornice della tavola: linea a 6 px dal bordo, tacche agli angoli
    m = 6
    frame = np.zeros((h, w), bool)
    frame[m, m:w - m] = frame[h - 1 - m, m:w - m] = True
    frame[m:h - m, m] = frame[m:h - m, w - 1 - m] = True
    img[frame & ((x + y) % 2 == 0)] = C["light"]
    for cx, cy, sx, sy in ((m, m, 1, 1), (w - 1 - m, m, -1, 1), (m, h - 1 - m, 1, -1), (w - 1 - m, h - 1 - m, -1, -1)):
        for i in range(12):
            img[cy, cx + sx * i] = C["pale"]; img[cy + sy * i, cx] = C["pale"]
    return img


def _paste(img, rgba, x, y):
    a = np.asarray(rgba); hh, ww = a.shape[:2]
    m = a[..., 3] > 0
    img[y:y + hh, x:x + ww][m] = a[..., :3][m]


MARGIN_X = 18          # margine sinistro (cornice a 6 px + aria): lontano dai bordi e dai pulsanti dei social
TITLE_Y = 76           # sotto la zona sicura alta (y < 72)


def title_card(img, title="HOW IT WORKS", handle="@8bititaly", x=MARGIN_X, y=TITLE_Y):
    """Titolo e firma allineati a SINISTRA, firma una riga sotto il titolo."""
    t = arcade_font.render(title, "blue", 1)
    _paste(img, t, x - 5, y)                      # -5: margine interno del font (bordo 2 + ombra 2 + 1)
    mk = np.asarray(font.render_mask(handle, "sans", 1)[0], bool)
    hh, ww = mk.shape
    x0, y0 = x, y + t.height + 3
    pad = np.pad(mk, 1)
    ring = np.zeros_like(pad)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            ring |= np.roll(np.roll(pad, dy, 0), dx, 1)
    sub = img[y0 - 1:y0 + hh + 1, x0 - 1:x0 + ww + 1]
    sub[ring] = C["navy"]; sub[pad] = C["pale"]
    # righello a tacche dopo la firma, come in una tavola tecnica
    yy = y0 + hh // 2
    img[yy, x0 + ww + 6:x0 + ww + 46] = C["light"]
    img[yy - 1, x0 + ww + 6:x0 + ww + 46:4] = C["light"]
    return img


if __name__ == "__main__":
    title = sys.argv[1] if len(sys.argv) > 1 else "HOW IT WORKS"
    img = title_card(background(), title)
    out = Path("output"); out.mkdir(exist_ok=True)
    Image.fromarray(img).save(out / "bg_how_it_works_native.png")
    Image.fromarray(img).resize((W * 4, H * 4), Image.NEAREST).save(out / "bg_how_it_works.png")
    print("scritto output/bg_how_it_works.png (1080x1920)")


# ---------------------------------------------------------------- STILE v2 (360x640): stesso blueprint, più fine e morbido
def background_v2(w=360, h=640, seed=8):
    """Blueprint v2: blu elettrico con sfumature a puntini su tutta la superficie (niente macchie piene), grana a 1 px,
    griglia a puntini ogni 12 px con crocette ogni 60, cornice con tacche, vignettatura a puntini morbida."""
    y, x = np.mgrid[0:h, 0:w]
    th = BAYER[y % 4, x % 4]
    img = np.empty((h, w, 3), np.uint8); img[:] = C["base"]
    n = 0.6 * _value_noise(w, h, 64, seed) + 0.4 * _value_noise(w, h, 20, seed + 1)
    img[np.clip((0.55 - n) / 0.35, 0, 1) * 0.55 > th] = C["deep"]          # ombre morbide a puntini
    img[(np.clip((n - 0.62) / 0.3, 0, 1) * 0.35 > th) & (img == C["base"]).all(-1)] = C["light"]
    img[_hash(x, y, seed + 4) > 0.992] = C["light"]                            # grana fine
    img[_hash(x, y, seed + 5) > 0.985] = C["deep"]
    r = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
    v = np.clip((r - 0.8) / 0.6, 0, 1)
    img[v > th] = C["deep"]
    img[(v - 0.5) * 2.0 > th] = C["navy"]
    gx, gy = (x - w // 2) % 12 == 0, (y - 48) % 12 == 0
    img[gx & gy & (v < 0.4)] = C["light"]
    mx, my = (x - w // 2) % 60 == 0, (y - 48) % 60 == 0
    cross = (mx & (np.abs((y - 48 + 30) % 60 - 30) <= 2)) | (my & (np.abs((x - w // 2 + 30) % 60 - 30) <= 2))
    img[cross & (v < 0.4)] = C["pale"]
    m = 8
    fr = np.zeros((h, w), bool)
    fr[m, m:w - m] = fr[h - 1 - m, m:w - m] = True
    fr[m:h - m, m] = fr[m:h - m, w - 1 - m] = True
    img[fr & ((x + y) % 2 == 0)] = C["light"]
    for cx, cy, sx, sy in ((m, m, 1, 1), (w - 1 - m, m, -1, 1), (m, h - 1 - m, 1, -1), (w - 1 - m, h - 1 - m, -1, -1)):
        for i in range(14):
            img[cy, cx + sx * i] = C["pale"]; img[cy + sy * i, cx] = C["pale"]
    return img


def title_card_v2(img, title="HOW IT WORKS", handle="@8bititaly", x=20, y=100):
    """Titolo e firma a sinistra, sotto la zona sicura alta (15% di 640 = 96)."""
    t = arcade_font.render(title, "blue", 1)
    _paste(img, t, x - 5, y)
    mk = np.asarray(font.render_mask(handle, "sans", 1)[0], bool)
    hh, ww = mk.shape
    x0, y0 = x, y + t.height + 3
    pad = np.pad(mk, 1); ring = np.zeros_like(pad)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            ring |= np.roll(np.roll(pad, dy, 0), dx, 1)
    sub = img[y0 - 1:y0 + hh + 1, x0 - 1:x0 + ww + 1]
    sub[ring] = C["navy"]; sub[pad] = C["pale"]
    yy = y0 + hh // 2
    img[yy, x0 + ww + 6:x0 + ww + 60] = C["light"]; img[yy - 1, x0 + ww + 6:x0 + ww + 60:4] = C["light"]
    return img
