"""PROVA 2 "golden hour" (solo test, rompe i paletti ma resta pixel art): rispetto alla prova 1 aggiunge
- ombre del sole anche sulla città (le case si fanno ombra tra loro), mappa 4096, tutte le mesh fanno e ricevono ombra;
- AO in spazio schermo (angoli, pieghe, contatti più scuri);
- niente tavolozza fissa a 64 nel filtro: la palette (40 colori) si ricava dall'immagine stessa e i colori vengono
  ridotti con dithering Bayer SOLO tra colori vicini -> resta pixel art ma tutto è amalgamato;
- glow caldo sulle parti più illuminate dal sole (tetti, cupola), grade oro/blu e velo caldo in lontananza.
Uso: python3 -m tools.golden_test2 -> output/prova_golden2.png (prova 1 | prova 2 | riferimento)"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.gfx import sky as SKY
from engine.gfx.glow import glow
from engine.web3d import frames
from engine.world_video import KEY, anim_time, noglow_mask, put_sky, world_spec
from tools.golden_test import GOLDEN, REF, SHOT, grade
from tools.palette_ref_test import dquant

L2 = dict(GOLDEN, elev=22, front=0.7, sun="#ffb060", sun_i=3.0, hemi_sky="#7f96cc", hemi_ground="#8a5a3a", hemi_i=1.25,
          fill=0.9, fill_col="#ffcf9a")


def render2():
    spec = json.loads(Path("videos/balcone_v2.json").read_text())
    spec["sky"] = "giorno"; spec["world3d"].update(wolf=True, wolfMask=True, shots=SHOT, shadowWide=True)
    ws = world_spec(spec)
    ws.update(width=540, height=960, light=L2, softShadows=True, noPalette=True, ao=0.9)
    ws["stylePost"] = dict(ws["stylePost"], rim=[1.0, 0.8, 0.5], fogColor=[0.62, 0.66, 0.85], fogNear=25, fogFar=150,
                           fogMax=0.38, fogSteps=8, sat=1.05)
    bd = SKY.Backdrop("giorno", spec, period=None, w=540, h=960, soft=True)
    raw = next(iter(frames(ws, [(0.5, anim_time(spec, 0.5))])))
    sky = (raw == KEY).all(-1)
    fg = next(iter(frames(dict(ws, hideBg=True), [(0.5, anim_time(spec, 0.5))])))
    bg = (fg == KEY).all(-1) & ~sky                              # case, tetti, cupola: solo lì il glow del sole
    wolf = noglow_mask(raw, spec)
    img = put_sky(raw, bd, 0.5)
    f = img.astype(np.float32)                                   # lupo: più chiaro e caldo, come nel riferimento
    f[wolf] = np.clip(f[wolf] * np.array([1.32, 1.22, 1.05]) + 12, 0, 255)
    img = grade(f.astype(np.uint8))
    # glow caldo sui punti più illuminati (non sul lupo)
    img = glow(img, strength=0.55, threshold=0.7, radius=6, exclude=~bg)
    # palette ricavata dall'immagine (40 colori) + dithering solo tra colori vicini
    pal_img = Image.fromarray(img).quantize(colors=56, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = pal_img.getpalette()[:56 * 3]
    hexes = ["#%02x%02x%02x" % tuple(pal[i:i + 3]) for i in range(0, len(pal), 3)]
    out = dquant(img, hexes)
    out[sky] = img[sky]
    return out


def main():
    a = Image.open("output/prova_golden_solo.png").convert("RGB")
    b = Image.fromarray(render2()); b.save("output/prova_golden2_solo.png")
    r = Image.open(REF).convert("RGB"); r = r.resize((540, int(r.height * 540 / r.width)), Image.LANCZOS).crop((0, 0, 540, 960))
    g = 14
    sheet = Image.new("RGB", (3 * 540 + 4 * g, 960 + 70), (14, 18, 28)); dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 24)
    except OSError:
        f = ImageFont.load_default()
    for i, (im, t) in enumerate([(a, "PROVA 1"), (b, "PROVA 2"), (r, "RIFERIMENTO")]):
        sheet.paste(im, (g + i * (540 + g), g)); dr.text((g + i * (540 + g), 960 + 26), t, font=f, fill=(236, 244, 248))
    sheet.save("output/prova_golden2.png")
    print("scritto output/prova_golden2.png")


if __name__ == "__main__":
    main()
