"""Prima/dopo della pulizia (vetri semplici, muri e tetti calmi, denoise) sulla scena del lupo al balcone. Solo immagini.
Uso: python3 -m tools.clean_test -> output/balcone_pulito.png (prima | dopo giorno | dopo notte) + zoom"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.web3d import frames
from engine.world_video import anim_time, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec

SHOT = [{"eye": [0.0, 1.22, 1.75], "target": [0, 1.0, -1.6], "mm": 26}]


def shot(sky):
    spec = json.loads(Path("videos/balcone_v2.json").read_text())
    spec["sky"] = sky
    spec["world3d"].update(wolf=True, shots=SHOT)
    ws = world_spec(spec); bd = sky_backdrop(spec)
    raw = next(iter(frames(ws, [(0.5, anim_time(spec, 0.5))])))
    return style_glow(put_sky(raw, bd, 0.5), spec, noglow_mask(raw, spec))


def main():
    before = np.asarray(Image.open("output/tmp/palette_base.png").convert("RGB"))
    a, b = shot("giorno"), shot("notte")
    W, H = a.shape[1], a.shape[0]; g = 12
    sheet = Image.new("RGB", (3 * (W + g) + g, H + 70), (14, 18, 28)); dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 20)
    except OSError:
        f = ImageFont.load_default()
    for i, (im, t) in enumerate([(before, "PRIMA"), (a, "DOPO - giorno"), (b, "DOPO - notte")]):
        sheet.paste(Image.fromarray(im), (g + i * (W + g), 12)); dr.text((g + i * (W + g), H + 26), t, font=f, fill=(236, 244, 248))
    sheet.save("output/balcone_pulito.png")
    crop = lambda im: Image.fromarray(im[120:380, 160:360]).resize((600, 780), Image.NEAREST)
    z = Image.new("RGB", (1212, 780), (14, 18, 28)); z.paste(crop(before), (0, 0)); z.paste(crop(a), (612, 0))
    z.save("output/balcone_pulito_zoom.png")
    print("scritto output/balcone_pulito.png e _zoom.png")


if __name__ == "__main__":
    main()
