"""PROVE DI PALETTE sulla stessa scena (lupo al balcone, stile v2, giorno). Solo immagini.
La scena 3D si rende una volta; il lupo viene separato con la maschera (userData.noGlow sul lupo, `wolfMask`), poi:
  1. COME LA FAREI IO: sfondo con pochi colori (14) caldi e smorzati, contrasto basso; lupo a colori pieni con contorno scuro
  2. TONO AZZURRO: tutto lo sfondo in una sola rampa blu (ombre blu notte, luci quasi bianche); lupo nei suoi colori caldi
  3. ITALIANA SCIAPA: terracotte, ocra, salvia, crema, tutto smorzato e chiaro; lupo un filo smorzato
  4. A MODO MIO, POSTER: sfondo in duotono (ombre viola-blu, luci pesca), lupo pieno con filo di luce azzurro
Uso: python3 -m tools.palette_test -> output/palette_prove.png"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.web3d import frames
from engine.world_video import anim_time, noglow_mask, put_sky, sky_backdrop, world_spec

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
LUMW = np.array([0.299, 0.587, 0.114], np.float32)


def ramp_map(img, ramp, lo=0.0, hi=1.0, gamma=1.0):
    """Luminanza -> rampa di colori, con dithering Bayer tra due gradini (stile pixel)."""
    cols = np.array([hx(c) for c in ramp])
    l = np.clip(((img.astype(np.float32) @ LUMW) / 255 - lo) / (hi - lo), 0, 1) ** gamma
    H, W = l.shape
    y, x = np.mgrid[0:H, 0:W]
    v = l * (len(cols) - 1)
    i0 = np.floor(v).astype(int)
    i = np.clip(i0 + ((v - i0) > BAYER[y % 4, x % 4]), 0, len(cols) - 1)
    return cols[i].astype(np.uint8)


def quantize(img, pal):
    p = np.array([hx(c) for c in pal])
    f = img.astype(np.float32)
    return p[((f[:, :, None, :] - p[None, None]) ** 2).sum(-1).argmin(-1)].astype(np.uint8)


def desat(img, k, warm=(0, 0, 0), lift=0.0):
    f = img.astype(np.float32)
    l = (f @ LUMW)[..., None]
    out = l + (f - l) * k + np.array(warm, np.float32)
    return np.clip(out * (1 - lift) + 255 * lift, 0, 255).astype(np.uint8)


def outline(img, m, col="#120a0e"):
    p = np.pad(m, 1)
    ring = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m
    out = img.copy(); out[ring] = hx(col).astype(np.uint8)
    return out


def rimlight(img, m, col="#bfe9ff"):
    """Filo di luce sul bordo del lupo, dal lato sinistro-alto."""
    p = np.pad(m, 1)
    edge = m & ~(p[1:-1, :-2] & p[:-2, 1:-1])
    out = img.copy(); out[edge] = hx(col).astype(np.uint8)
    return out


def main():
    spec = json.loads(Path("videos/balcone_v2.json").read_text())
    spec["sky"] = "giorno"
    spec["world3d"].update(wolf=True, wolfMask=True, shots=[{"eye": [0.0, 1.22, 1.75], "target": [0, 1.0, -1.6], "mm": 26}])
    ws = world_spec(spec); bd = sky_backdrop(spec)
    raw = next(iter(frames(ws, [(0.5, anim_time(spec, 0.5))])))
    m = noglow_mask(raw, spec)
    base = put_sky(raw, bd, 0.5)
    wolf = m

    def comp(bg, wf):
        out = bg.copy(); out[wolf] = wf[wolf]; return out

    # 1. come la farei io
    pal1 = ["#120a0e", "#3e171e", "#76504c", "#ae5835", "#c78577", "#d27c50", "#d0af90", "#eaa65a", "#f4e1cd",
            "#fff6ec", "#336ba3", "#7bbbdc", "#b8deef", "#25552b", "#4c923e"]
    v1 = comp(quantize(desat(base, 0.6, (6, 2, -4)), pal1), base)
    v1 = outline(v1, wolf)
    # 2. tono azzurro + lupo contrastante
    blue = ["#0e1a33", "#1a2f5a", "#254987", "#336ba3", "#4994c6", "#7bbbdc", "#b8deef", "#eaf6fb"]
    v2 = comp(ramp_map(base, blue, 0.05, 0.98, 0.9), desat(base, 1.15))
    v2 = outline(v2, wolf, "#0e1a33")
    # 3. italiana sciapa
    pal3 = ["#5a4a48", "#8a6a5a", "#b08a70", "#cfae8e", "#e6d2b4", "#f4ead8", "#9aa58a", "#c4c9ae",
            "#a8b8c0", "#d2dde0", "#b87a5e", "#d8a080"]
    v3 = comp(quantize(desat(base, 0.45, (10, 4, -6), 0.12), pal3), desat(base, 0.8))
    v3 = outline(v3, wolf, "#3e2a26")
    # 4. poster duotono
    duo = ["#1d1440", "#3a2468", "#6a3a8a", "#a85a8e", "#e08a86", "#f6b89a", "#fde2c8"]
    v4 = comp(ramp_map(base, duo, 0.05, 0.97, 0.95), desat(base, 1.2))
    v4 = rimlight(outline(v4, wolf, "#1d1440"), wolf)
    names = ["1. COME LA FAREI IO", "2. TONO AZZURRO", "3. ITALIANA SCIAPA", "4. POSTER DUOTONO"]
    notes = ["sfondo 15 colori caldi smorzati, lupo pieno", "sfondo blu monocromo, lupo caldo", "toni polverosi e chiari", "ombre viola, luci pesca"]
    W, H = base.shape[1], base.shape[0]
    g = 12
    sheet = Image.new("RGB", (4 * (W + g) + g, H + 120), (14, 18, 28))
    dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 20); s = ImageFont.truetype("DejaVuSans.ttf", 16)
    except OSError:
        f = s = ImageFont.load_default()
    for i, (im, n, t) in enumerate(zip([v1, v2, v3, v4], names, notes)):
        x = g + i * (W + g)
        sheet.paste(Image.fromarray(im), (x, 14))
        dr.text((x, H + 24), n, font=f, fill=(236, 244, 248)); dr.text((x, H + 52), t, font=s, fill=(110, 200, 224))
    sheet.save("output/palette_prove.png")
    Image.fromarray(base).save("output/tmp/palette_base.png")
    print("scritto output/palette_prove.png", sheet.size, "pixel lupo:", int(wolf.sum()))


if __name__ == "__main__":
    main()
