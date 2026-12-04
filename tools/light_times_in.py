"""LUCE FISICA PER ORARIO - DENTRO (cucina del caffè col lupo), stili v2 e v3, stessa camera e stesso istante.
Uso: python3 -m tools.light_times_in -> output/luce_orari_dentro.png"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from engine.web3d import frames
from engine.world_video import anim_time, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec

NAMES = ["alba", "giorno", "tramonto", "notte"]
T = 17.0


def shot(style, sky, t=T):
    spec = json.loads(Path("videos/coffee_talk.json").read_text())
    spec.update(style=style, sky=sky)
    ws = world_spec(spec); bd = sky_backdrop(spec)
    raw = next(iter(frames(ws, [(t, anim_time(spec, t))])))
    img = style_glow(put_sky(raw, bd, t), spec, noglow_mask(raw, spec))
    return Image.fromarray(img).resize((360, 640), Image.NEAREST)


def main():
    rows = [(st, [shot(st, n) for n in NAMES]) for st in ("v2", "v3")]
    g = 12
    sheet = Image.new("RGB", (4 * (360 + g) + g, 2 * (640 + 44) + 60), (14, 18, 28)); dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); s = ImageFont.truetype("DejaVuSans.ttf", 16)
    except OSError:
        f = s = ImageFont.load_default()
    dr.text((g, 12), "Luce fisica per orario - DENTRO (cucina): stessa camera, cambia solo la luce", font=f, fill=(236, 244, 248))
    for r, (st, ims) in enumerate(rows):
        for c, im in enumerate(ims):
            x, y = g + c * (360 + g), 50 + r * (640 + 44)
            sheet.paste(im, (x, y)); dr.text((x, y + 646), f"{NAMES[c].upper()}  (stile {st})", font=s, fill=(110, 200, 224))
    sheet.save("output/luce_orari_dentro.png"); print("scritto")


if __name__ == "__main__":
    main()
