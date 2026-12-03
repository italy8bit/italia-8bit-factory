"""PROVE LUCE in cucina col lupo (solo test, stili invariati). Stesso istante del video del caffè (t = 31 s).
  1. V2 ATTUALE        stile v2 con la scheda luce "giorno" di oggi
  2. V2 + LUCI         stesso stile ma luce più "da cinema": sole più forte e radente dalla finestra, cielo e
                       riempimento più deboli (ombre vere), ombre morbide, AO negli angoli e nei contatti
  3. CHAT + LUCI       come 2 + pipeline della prova golden: 540x960, niente tavolozza fissa (palette dall'immagine),
                       grade oro/blu, glow caldo sulle parti più illuminate
Uso: python3 -m tools.kitchen_test -> output/cucina_luci.png"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.gfx import sky as SKY
from engine.gfx.glow import glow
from engine.web3d import frames
from engine.world_video import KEY, anim_time, noglow_mask, put_sky, style_glow, world_spec
from tools.golden_test import grade
from tools.palette_ref_test import dquant

T = 17.0
LIGHT = {"side": -1, "elev": 28, "front": 0.4, "sun": "#ffd9a0", "sun_i": 3.4, "hemi_sky": "#9fb4dc", "hemi_ground": "#5a3a2a",
         "hemi_i": 0.75, "fog": [0.72, 0.87, 0.94], "fog_near": 40, "fog_far": 300, "fog_max": 0.3, "rim": [1.0, 0.86, 0.62],
         "fill": 0.6, "fill_col": "#ffe6c8", "lamps": 0, "windows": 0.0, "fountain": 0}


def shot(mode):
    spec = json.loads(Path("videos/coffee_talk.json").read_text())
    spec["style"] = "v2"; spec["sky"] = "giorno"
    ws = world_spec(spec)
    if mode >= 2:
        ws.update(light=LIGHT, softShadows=True, ao=0.85)
        ws["stylePost"] = dict(ws["stylePost"], rim=LIGHT["rim"])
    if mode == 3:
        ws.update(width=540, height=960, noPalette=True)
    W, H = int(ws["width"]), int(ws["height"])
    bd = SKY.Backdrop("giorno", spec, period=None, w=W, h=H, soft=True)
    raw = next(iter(frames(ws, [(T, anim_time(spec, T))])))
    if mode < 3:
        img = style_glow(put_sky(raw, bd, T), spec, noglow_mask(raw, spec))
        return np.asarray(Image.fromarray(img).resize((540, 960), Image.NEAREST))
    sky = (raw == KEY).all(-1)
    img = grade(put_sky(raw, bd, T))
    img = glow(img, strength=0.5, threshold=0.78, radius=6)
    pal = Image.fromarray(img).quantize(colors=56, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).getpalette()[:56 * 3]
    out = dquant(img, ["#%02x%02x%02x" % tuple(pal[i:i + 3]) for i in range(0, len(pal), 3)] + ["#865236", "#B38459", "#F6D7A3", "#5a3424", "#c62a24", "#E08A1C"])
    out[sky] = img[sky]
    return out


def main():
    ims = [shot(m) for m in (1, 2, 3)]
    g = 14
    sheet = Image.new("RGB", (3 * 540 + 4 * g, 960 + 70), (14, 18, 28)); dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 24)
    except OSError:
        f = ImageFont.load_default()
    for i, (im, t) in enumerate(zip(ims, ["1. V2 ATTUALE", "2. V2 + LUCI", "3. CHAT + LUCI"])):
        sheet.paste(Image.fromarray(im), (g + i * (540 + g), g)); dr.text((g + i * (540 + g), 960 + 26), t, font=f, fill=(236, 244, 248))
    sheet.save("output/cucina_luci.png")
    print("scritto output/cucina_luci.png")


if __name__ == "__main__":
    main()
