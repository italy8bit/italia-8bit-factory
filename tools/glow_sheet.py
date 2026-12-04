"""Prova del GLOW a pixel sul set del balcone (stile v2): per giorno e notte, senza e con glow. Nessun video.
Uso: python3 -m tools.glow_sheet -> output/balcone_glow_storyboard.png e output/balcone_glow_zoom.png"""
import copy
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.gfx.glow import glow
from engine.web3d import frames
from engine.world_video import anim_time, put_sky, sky_backdrop, world_spec

NAMES = ["LARGO", "TAVOLO", "CITTÀ", "ANGOLO"]
SETTINGS = {"giorno": dict(strength=0.55, threshold=0.88, radius=5), "notte": dict(strength=1.0, threshold=0.62, radius=8)}


def main():
    base = json.loads(Path("videos/balcone_v2.json").read_text())
    rows = []
    for sk in ("giorno", "notte"):
        spec = copy.deepcopy(base); spec["sky"] = sk
        ws = world_spec(spec); bd = sky_backdrop(spec)
        ts = [i + 0.5 for i in range(len(NAMES))]
        imgs = [put_sky(f, bd, t) for f, t in zip(frames(ws, [(t, anim_time(spec, t)) for t in ts]), ts)]
        rows.append((f"{sk} - senza glow", imgs))
        rows.append((f"{sk} - CON glow", [glow(im, **SETTINGS[sk]) for im in imgs]))
    W, H = rows[0][1][0].shape[1], rows[0][1][0].shape[0]
    g = 10
    sheet = Image.new("RGB", (len(NAMES) * (W + g) + g, len(rows) * (H + 36 + g) + 60), (14, 18, 28))
    dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 26); s = ImageFont.truetype("DejaVuSans.ttf", 18)
    except OSError:
        f = s = ImageFont.load_default()
    dr.text((g, 14), "GLOW a pixel sul balcone (stile v2): senza / con", font=f, fill=(236, 244, 248))
    for r, (lab, imgs) in enumerate(rows):
        for c, im in enumerate(imgs):
            x, y = g + c * (W + g), 60 + r * (H + 36 + g)
            sheet.paste(Image.fromarray(im), (x, y))
            dr.text((x, y + H + 6), f"{c + 1}. {NAMES[c]}  ({lab})", font=s, fill=(255, 210, 122) if "CON" in lab else (110, 200, 224))
    sheet.save("output/balcone_glow_storyboard.png")
    # dettaglio: notte, inquadratura LARGO, senza e con, ingrandito
    a, b = rows[2][1][0], rows[3][1][0]
    crop = lambda im: Image.fromarray(im[180:460, 0:360]).resize((720, 560), Image.NEAREST)
    z = Image.new("RGB", (1450, 560), (14, 18, 28)); z.paste(crop(a), (0, 0)); z.paste(crop(b), (730, 0))
    z.save("output/balcone_glow_zoom.png")
    print("scritto output/balcone_glow_storyboard.png", sheet.size)


if __name__ == "__main__":
    main()
