"""Foglio dei 4 cieli in stile v2: sopra il cielo da solo (con nuvole v2), sotto la stessa piazza illuminata dalla
scheda luce di quel cielo (styles/lights.json). Nessun video.
Uso: python3 -m tools.sky_light_sheet -> output/cieli_v2_piazza.png"""
import copy
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.gfx import hud_v2 as HV
from engine.web3d import frames
from engine.world_video import anim_time, put_sky, sky_backdrop, world_spec

NAMES = [("alba", "ALBA  06:30"), ("giorno", "GIORNO  13:00"), ("tramonto", "TRAMONTO  19:30"), ("notte", "NOTTE  22:30")]


def main(video="videos/piazza_v2.json", t=1.0, out="output/cieli_v2_piazza.png", title="la stessa piazza"):
    base = json.loads(Path(video).read_text())
    base["style"] = "v2"
    tops, bots = [], []
    for n, cap in NAMES:
        spec = copy.deepcopy(base); spec["sky"] = n
        spec.get("world3d", {}).pop("sky", None)
        for sc in spec["scenes"]:
            sc["events"] = []
        ws = world_spec(spec)
        bd = sky_backdrop(spec)
        tops.append(bd.frame(t))
        img = next(iter(frames(ws, [(t, anim_time(spec, t))])))
        img = put_sky(img, bd, t).copy()
        HV.OverlayV2(spec, [(0, 99, None, {"caption": cap, "events": []})], 30).draw(img, 5.0, {})
        bots.append(img)
    W, H = tops[0].shape[1], tops[0].shape[0]
    gap = 12
    sheet = Image.new("RGB", (4 * W + 5 * gap, 2 * H + 3 * gap + 110), (14, 18, 28))
    dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 26); s = ImageFont.truetype("DejaVuSans.ttf", 17)
    except OSError:
        f = s = ImageFont.load_default()
    dr.text((gap, 14), f"CIELI + LUCE  -  stile v2  (sopra: cielo e nuvole, sotto: {title} con la sua scheda luce)", font=f, fill=(236, 244, 248))
    L = json.loads(Path("styles/lights.json").read_text())
    for i, ((n, cap), a, b) in enumerate(zip(NAMES, tops, bots)):
        x = gap + i * (W + gap)
        sheet.paste(Image.fromarray(a), (x, 56)); sheet.paste(Image.fromarray(b), (x, 56 + H + gap))
        l = L[n]
        info = [f"{n.upper()}: sole/luna a {'destra' if l['side'] > 0 else 'sinistra'}, {l['elev']}° di altezza",
                f"lampioni {'accesi' if l['lamps'] else 'spenti'}, finestre accese {int(l['windows'] * 100)}%"]
        for k, line in enumerate(info):
            dr.text((x, 56 + 2 * H + 2 * gap + k * 22), line, font=s, fill=(110, 200, 224))
    out = Path(out)
    sheet.save(out)
    print("scritto", out, sheet.size)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        main(sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "il luogo")
    else:
        main()
