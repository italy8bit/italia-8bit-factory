"""PROVE DI PROFONDITÀ sul balcone col lupo (stile v2, giorno). Solo immagini.
Lo sfondo (tutto oltre la ringhiera) si separa rendendo la scena una seconda volta con `hideBg`: dove la seconda
versione mostra il colore chiave, lì c'è lo sfondo. Il primo piano (lupo, tavolo, balcone) resta com'è.
  A. ATTUALE (cielo più azzurro, alberi più chiari)
  B. PROSPETTIVA AEREA: sfondo verso l'azzurro del cielo (35%), contrasto basso, dettagli semplificati
  C. B più forte: sfondo a 8 toni, ancora più chiaro e velato
  D. ANALOGHI AZZURRI: sfondo solo in azzurri (chiari chiari, scuri scuri), primo piano nei suoi colori
  E. PALETTE CORTA: tutta l'immagine in 16 colori (primo piano 11 caldi, sfondo 5 azzurri)
Uso: python3 -m tools.depth_test -> output/profondita_prove.png e _zoom.png"""
import copy
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.gfx.denoise import denoise
from engine.web3d import frames
from engine.world_video import KEY, anim_time, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
LUMW = np.array([0.299, 0.587, 0.114], np.float32)
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
SHOT = [{"eye": [0.0, 1.22, 1.75], "target": [0, 1.0, -1.6], "mm": 26}]


def render(extra):
    spec = json.loads(Path("videos/balcone_v2.json").read_text())
    spec["sky"] = "giorno"; spec["world3d"].update(wolf=True, shots=SHOT, **extra)
    ws = world_spec(spec); bd = sky_backdrop(spec)
    raw = next(iter(frames(ws, [(0.5, anim_time(spec, 0.5))])))
    return raw, spec, bd


def ramp_map(img, ramp, lo=0.0, hi=1.0):
    cols = np.array([hx(c) for c in ramp])
    l = np.clip(((img.astype(np.float32) @ LUMW) / 255 - lo) / (hi - lo), 0, 1)
    H, W = l.shape; y, x = np.mgrid[0:H, 0:W]
    v = l * (len(cols) - 1); i0 = np.floor(v).astype(int)
    return cols[np.clip(i0 + ((v - i0) > BAYER[y % 4, x % 4]), 0, len(cols) - 1)].astype(np.uint8)


def quant(img, pal):
    p = np.array([hx(c) for c in pal]); f = img.astype(np.float32)
    return p[((f[:, :, None, :] - p[None, None]) ** 2).sum(-1).argmin(-1)].astype(np.uint8)


def aerial(img, haze, k, contrast, levels=None):
    f = img.astype(np.float32); l = (f @ LUMW)[..., None]; m = l.mean()
    f = (l + (f - l) * 0.75 - m) * contrast + m           # meno saturo e meno contrasto
    f = f * (1 - k) + hx(haze) * k                         # velo del colore del cielo
    out = np.clip(f, 0, 255).astype(np.uint8)
    if levels:
        out = (np.round(out.astype(np.float32) / (256 / levels)) * (256 / levels)).clip(0, 255).astype(np.uint8)
    return denoise(out, soft=60, passes=3)


def main():
    raw, spec, bd = render({})
    rawfg, _, _ = render({"hideBg": True})
    full = style_glow(put_sky(raw, bd, 0.5), spec, noglow_mask(raw, spec))
    bg = (rawfg == KEY).all(-1) & ~(raw == KEY).all(-1)          # oggetti dello sfondo (il cielo resta a parte)
    sky = (raw == KEY).all(-1)

    def comp(bgimg):
        out = full.copy(); out[bg] = bgimg[bg]; return out

    A = full
    B = comp(aerial(full, "#b8deef", 0.35, 0.7))
    C = comp(aerial(full, "#cfe8f4", 0.5, 0.55, levels=8))
    azure = ["#1f4f86", "#2f6aa4", "#4b8cc2", "#73afd9", "#a6d0ea", "#d6ecf6", "#f2f9fc"]
    D = comp(ramp_map(full, azure, 0.08, 0.95))
    fgpal = ["#120a0e", "#3e171e", "#6e3a2a", "#865236", "#b38459", "#f6d7a3", "#d23424", "#fff6ec", "#aba1ac", "#367331", "#202755"]
    bgpal = ["#2f6aa4", "#4b8cc2", "#73afd9", "#a6d0ea", "#e6f4fa"]
    E = quant(full, fgpal); E[bg] = ramp_map(full, bgpal, 0.1, 0.95)[bg]; E[sky] = full[sky]
    vers = [(A, "A. ATTUALE", "cielo più azzurro, alberi più chiari"), (B, "B. PROSPETTIVA AEREA", "sfondo velato e meno contrastato"),
            (C, "C. AEREA FORTE", "sfondo a 8 toni, più chiaro"), (D, "D. ANALOGHI AZZURRI", "sfondo solo in azzurri"),
            (E, "E. PALETTE CORTA", "16 colori: 11 caldi + 5 azzurri")]
    W, H = full.shape[1], full.shape[0]; g = 12
    sheet = Image.new("RGB", (len(vers) * (W + g) + g, H + 96), (14, 18, 28)); dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 19); s = ImageFont.truetype("DejaVuSans.ttf", 15)
    except OSError:
        f = s = ImageFont.load_default()
    for i, (im, n, t) in enumerate(vers):
        x = g + i * (W + g)
        sheet.paste(Image.fromarray(im), (x, 12))
        dr.text((x, H + 22), n, font=f, fill=(236, 244, 248)); dr.text((x, H + 50), t, font=s, fill=(110, 200, 224))
    sheet.save("output/profondita_prove.png")
    crop = lambda im: Image.fromarray(im[60:330, 120:360]).resize((480, 540), Image.NEAREST)
    z = Image.new("RGB", (5 * 488, 540), (14, 18, 28))
    for i, (im, _, _) in enumerate(vers):
        z.paste(crop(im), (i * 488, 0))
    z.save("output/profondita_prove_zoom.png")
    print("scritto output/profondita_prove.png; pixel sfondo:", int(bg.sum()))


if __name__ == "__main__":
    main()
