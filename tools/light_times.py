"""LUCE FISICA PER ORARIO (stili v2 e v3, PBR): il lupo al balcone, stessa camera e stessa geometria, cambia solo la
luce (alba, giorno, tramonto, notte) + una striscia di PASSAGGIO graduale alba -> giorno -> tramonto -> notte.
Uso: python3 -m tools.light_times -> output/luce_orari.png"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from engine.web3d import frames
from engine.world_video import anim_time, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec

SHOT = {"eye": [0.0, 1.25, 1.85], "target": [0, 1.0, -1.6], "mm": 32}
NAMES = ["alba", "giorno", "tramonto", "notte"]


def shot(style, sky, t=0.5):
    spec = json.loads(Path("videos/balcone_v2.json").read_text())
    spec.update(style=style, sky=sky); spec["world3d"].update(wolf=True, shots=[SHOT] * 20)
    ws = world_spec(spec); bd = sky_backdrop(spec)
    raw = next(iter(frames(ws, [(t, anim_time(spec, t))])))
    img = style_glow(put_sky(raw, bd, t), spec, noglow_mask(raw, spec))
    return Image.fromarray(img).resize((360, 640), Image.NEAREST)


def main():
    rows = [("v2", [shot("v2", n) for n in NAMES]), ("v3", [shot("v3", n) for n in NAMES])]
    tl = {"timeline": [[0, "alba"], [3, "giorno"], [6, "tramonto"], [9, "notte"]]}
    ts = [0.0, 1.5, 3.0, 4.5, 6.0, 7.5, 9.0]
    trans = [shot("v2", tl, t).resize((180, 320), Image.NEAREST) for t in ts]
    g = 12
    sheet = Image.new("RGB", (4 * (360 + g) + g, 2 * (640 + 44) + 320 + 150), (14, 18, 28)); dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); s = ImageFont.truetype("DejaVuSans.ttf", 16)
    except OSError:
        f = s = ImageFont.load_default()
    dr.text((g, 12), "Luce fisica per orario (PBR) - stessa camera, stessa geometria, cambia solo la luce", font=f, fill=(236, 244, 248))
    for r, (st, ims) in enumerate(rows):
        for c, im in enumerate(ims):
            x, y = g + c * (360 + g), 50 + r * (640 + 44)
            sheet.paste(im, (x, y)); dr.text((x, y + 646), f"{NAMES[c].upper()}  (stile {st})", font=s, fill=(110, 200, 224))
    y0 = 50 + 2 * (640 + 44) + 10
    dr.text((g, y0), "Passaggio graduale (stile v2): alba -> giorno -> tramonto -> notte", font=f, fill=(236, 244, 248))
    for i, im in enumerate(trans):
        sheet.paste(im, (g + i * (180 + 28), y0 + 36))
    sheet.save("output/luce_orari.png"); print("scritto output/luce_orari.png")


if __name__ == "__main__":
    main()
