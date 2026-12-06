"""4 MOMENTI sul balcone (stile v2): alba, giorno, tramonto, notte. Il lupo sempre seduto al tavolo nella stessa
posizione; ogni momento ha un'inquadratura e una focale diverse. Solo immagini.
Uso: python3 -m tools.four_moments -> output/balcone_4_momenti.png"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from engine.web3d import frames
from engine.world_video import anim_time, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec

MOMENTS = [
    ("alba", "ALBA", "largo 22 mm, da destra", {"eye": [1.3, 1.55, 2.3], "target": [-0.3, 0.95, -3.0], "mm": 22}),
    ("giorno", "GIORNO", "frontale 35 mm", {"eye": [0.0, 1.2, 1.9], "target": [0, 1.0, -1.6], "mm": 35}),
    ("tramonto", "TRAMONTO", "tre quarti da sinistra, 30 mm", {"eye": [-1.6, 1.35, 0.7], "target": [0.4, 1.0, -1.6], "mm": 30}),
    ("notte", "NOTTE", "mezzo primo piano 50 mm, dal basso", {"eye": [0.5, 1.0, 1.7], "target": [0.0, 1.12, -0.8], "mm": 50}),
]


def main():
    imgs = []
    for sky, *_rest, shot in MOMENTS:
        spec = json.loads(Path("videos/balcone_v2.json").read_text())
        spec["sky"] = sky; spec["world3d"].update(wolf=True, shots=[shot])
        ws = world_spec(spec); bd = sky_backdrop(spec)
        raw = next(iter(frames(ws, [(0.5, anim_time(spec, 0.5))])))
        imgs.append(style_glow(put_sky(raw, bd, 0.5), spec, noglow_mask(raw, spec)))
    W, H = imgs[0].shape[1], imgs[0].shape[0]; g = 12
    sheet = Image.new("RGB", (4 * (W + g) + g, H + 110), (14, 18, 28)); dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); s = ImageFont.truetype("DejaVuSans.ttf", 16)
    except OSError:
        f = s = ImageFont.load_default()
    dr.text((g, 10), "Il lupo al balcone: 4 momenti (stile v2)", font=f, fill=(236, 244, 248))
    for i, (im, (_, n, t, _s)) in enumerate(zip(imgs, MOMENTS)):
        x = g + i * (W + g)
        sheet.paste(Image.fromarray(im), (x, 44))
        dr.text((x, H + 56), f"{i + 1}. {n}", font=f, fill=(236, 244, 248)); dr.text((x, H + 84), t, font=s, fill=(110, 200, 224))
    sheet.save("output/balcone_4_momenti.png")
    print("scritto output/balcone_4_momenti.png")


if __name__ == "__main__":
    main()
