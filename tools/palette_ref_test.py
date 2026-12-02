"""Prova della palette di riferimento del titolare (8 colori, costa ligure) sul balcone col lupo. Solo immagini.
  1. CASE in palette: solo lo sfondo (case, tetti, alberi, cupola) nei colori della palette; lupo, tavolo, cielo invariati
  2. TUTTA LA SCENA in palette (+ inchiostro e crema solo per contorni e occhi)
  3. CASE in palette più SATURA e ACCESA; lupo invariato con contorno, così resta il soggetto
Quantizzazione con dithering Bayer tra i due colori più vicini (pixel art, niente colori fuori palette).
Uso: python3 -m tools.palette_ref_test -> output/palette_riferimento.png"""
import colorsys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.world_video import KEY, noglow_mask, put_sky, style_glow
from tools.depth_test import BAYER, hx, render

REF = ["#7E0808", "#DB6E5F", "#213253", "#638FB3", "#6C8569", "#C9C8A3", "#E9AB42", "#F7DC89"]
EXTRA = ["#120a0e", "#fff6ec"]                       # solo per contorni e bianco degli occhi


def boost(h, s=1.35, v=1.08):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hh, ss, vv = colorsys.rgb_to_hsv(r, g, b)
    r, g, b = colorsys.hsv_to_rgb(hh, min(1, ss * s), min(1, vv * v))
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))


def dquant(img, pal, lift=0.0):
    """Due colori più vicini + soglia Bayer (dithering ordinato)."""
    p = np.array([hx(c) for c in pal])
    f = img.astype(np.float32) * (1 - lift) + 255 * lift
    d = ((f[:, :, None, :] - p[None, None]) ** 2).sum(-1)
    o = np.argsort(d, -1)
    i1, i2 = o[..., 0], o[..., 1]
    d1 = np.sqrt(np.take_along_axis(d, i1[..., None], -1)[..., 0]); d2 = np.sqrt(np.take_along_axis(d, i2[..., None], -1)[..., 0])
    r = d1 / (d1 + d2 + 1e-6)
    H, W = r.shape; y, x = np.mgrid[0:H, 0:W]
    close = np.sqrt(((p[i1] - p[i2]) ** 2).sum(-1)) < 110          # dithering solo tra colori vicini (niente rumore)
    pick = np.where(close & (r * 2 > BAYER[y % 4, x % 4] + 0.35), i2, i1)
    return p[pick].astype(np.uint8)


def outline(img, m, col):
    p = np.pad(m, 1)
    ring = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m
    out = img.copy(); out[ring] = hx(col).astype(np.uint8); return out


def main():
    raw, spec, bd = render({})
    rawfg, _, _ = render({"hideBg": True})
    wolfraw, specw, _ = render({"wolfMask": True})
    full = style_glow(put_sky(raw, bd, 0.5), spec, noglow_mask(raw, spec))
    bg = (rawfg == KEY).all(-1) & ~(raw == KEY).all(-1)
    wolf = noglow_mask(wolfraw, specw) & ~bg
    v1 = full.copy(); v1[bg] = dquant(full, REF)[bg]
    v2 = dquant(full, REF + EXTRA)
    v2[wolf] = dquant(full, ["#120a0e", "#fff6ec", "#4e2a1e", "#865236", "#B38459", "#F6D7A3", "#c62a24", "#E08A1C"])[wolf]   # il pelo resta riconoscibile
    v2 = outline(v2, wolf, "#213253")
    hot = [boost(c) for c in REF]
    v3 = full.copy(); v3[bg] = dquant(full, hot, lift=0.06)[bg]
    v3 = outline(v3, wolf, "#120a0e")
    vers = [(full, "ATTUALE", "riferimento"), (v1, "1. CASE IN PALETTE", "solo lo sfondo, lupo e tavolo invariati"),
            (v2, "2. TUTTO IN PALETTE", "8 colori + inchiostro e crema"), (v3, "3. CASE SATURE", "palette più accesa, lupo con contorno")]
    W, H = full.shape[1], full.shape[0]; g = 12
    sheet = Image.new("RGB", (len(vers) * (W + g) + g, H + 150), (14, 18, 28)); dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 19); s = ImageFont.truetype("DejaVuSans.ttf", 15)
    except OSError:
        f = s = ImageFont.load_default()
    for i, (im, n, t) in enumerate(vers):
        x = g + i * (W + g)
        sheet.paste(Image.fromarray(im), (x, 12))
        dr.text((x, H + 22), n, font=f, fill=(236, 244, 248)); dr.text((x, H + 50), t, font=s, fill=(110, 200, 224))
    for k, (c, c2) in enumerate(zip(REF, hot)):                # strisce della palette (sopra: originale, sotto: accesa)
        dr.rectangle([g + k * 60, H + 84, g + k * 60 + 54, H + 108], fill=c)
        dr.rectangle([g + k * 60, H + 112, g + k * 60 + 54, H + 136], fill=c2)
    dr.text((g + 8 * 60 + 10, H + 88), "palette di riferimento", font=s, fill=(236, 244, 248))
    dr.text((g + 8 * 60 + 10, H + 116), "versione accesa (prova 3)", font=s, fill=(236, 244, 248))
    sheet.save("output/palette_riferimento.png")
    print("scritto output/palette_riferimento.png; lupo px", int(wolf.sum()))


if __name__ == "__main__":
    main()
