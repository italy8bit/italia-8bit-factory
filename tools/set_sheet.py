"""Foglio di un SET (luogo fisso) senza video: le inquadrature del luogo (una per secondo: t = 0.5, 1.5, ...)
per ogni cielo richiesto, in stile v2. Uso:
python3 -m tools.set_sheet videos/balcone_v2.json giorno,notte "LARGO,TAVOLO,CITTÀ,ANGOLO" output/balcone_storyboard.png"""
import copy
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from engine.web3d import frames
from engine.world_video import anim_time, put_sky, sky_backdrop, style_glow, noglow_mask, world_spec


def main(video, skies, names, out):
    base = json.loads(Path(video).read_text())
    names = names.split(",")
    rows = []
    for sk in skies.split(","):
        spec = copy.deepcopy(base); spec["sky"] = sk
        ws = world_spec(spec); bd = sky_backdrop(spec)
        ts = [i + 0.5 for i in range(len(names))]
        rows.append((sk, [style_glow(put_sky(f, bd, t), spec, noglow_mask(f, spec)) for f, t in zip(frames(ws, [(t, anim_time(spec, t)) for t in ts]), ts)]))
    W, H = rows[0][1][0].shape[1], rows[0][1][0].shape[0]
    g = 10
    sheet = Image.new("RGB", (len(names) * (W + g) + g, len(rows) * (H + 40 + g) + 60), (14, 18, 28))
    dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 26); s = ImageFont.truetype("DejaVuSans.ttf", 18)
    except OSError:
        f = s = ImageFont.load_default()
    dr.text((g, 14), f"{base.get('title', base['name'])}  -  stile {base.get('style', 'v1')}", font=f, fill=(236, 244, 248))
    for r, (sk, imgs) in enumerate(rows):
        for c, im in enumerate(imgs):
            x, y = g + c * (W + g), 60 + r * (H + 40 + g)
            sheet.paste(Image.fromarray(im), (x, y))
            dr.text((x, y + H + 8), f"{c + 1}. {names[c]}  ({sk})", font=s, fill=(110, 200, 224))
    sheet.save(out)
    print("scritto", out, sheet.size)


if __name__ == "__main__":
    main(*sys.argv[1:5])
