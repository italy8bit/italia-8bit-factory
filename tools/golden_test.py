"""PROVA (solo test, nessuno stile modificato): riprodurre in codice l'immagine di riferimento "golden hour" del
titolare sul set del balcone col lupo. Cambia SOLO per questa prova: risoluzione 540x960 (più dettaglio), luce
calda bassa da sinistra con ombre fredde, ombre morbide (PCF), filo di luce dorato, e un grade in Python
(split toning: ombre blu, luci oro; contrasto morbido; vignettatura) sopra il render normale.
Uso: python3 -m tools.golden_test -> output/prova_golden.png (attuale | prova | riferimento)"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.gfx import sky as SKY
from engine.web3d import frames
from engine.world_video import anim_time, noglow_mask, put_sky, style_glow, world_spec

REF = "/root/.claude/uploads/84edc95f-7687-5dac-b568-2a805ef71074/c1a9ba6a-image.png"
SHOT = [{"eye": [0.0, 1.22, 1.75], "target": [0, 1.0, -1.6], "mm": 26}]
GOLDEN = {"side": -1, "elev": 30, "front": 1.0, "sun": "#ffb46a", "sun_i": 2.3, "hemi_sky": "#8aa0d0",
          "hemi_ground": "#6a4030", "hemi_i": 1.35, "fog": [0.55, 0.6, 0.8], "fog_near": 30, "fog_far": 160,
          "fog_max": 0.35, "rim": [1.0, 0.82, 0.5], "fill": 1.1, "fill_col": "#ffd8a8", "lamps": 0, "windows": 0.08, "fountain": 0}


def grade(img):
    f = img.astype(np.float32) / 255
    l = f @ np.array([0.299, 0.587, 0.114], np.float32)
    sh = np.clip(1 - l / 0.5, 0, 1)[..., None]; hi = np.clip((l - 0.45) / 0.55, 0, 1)[..., None]
    f = f + sh * np.array([-0.04, -0.01, 0.06]) * 1.2 + hi * np.array([0.08, 0.035, -0.06])   # ombre blu, luci oro
    f = 0.5 + (f - 0.5) * 1.0 + 0.03 * sh                                                         # ombre sollevate (niente neri)
    H, W = l.shape; y, x = np.mgrid[0:H, 0:W]
    v = 1 - 0.28 * np.clip(np.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2)) - 0.55, 0, 1) ** 1.5
    return (np.clip(f * v[..., None], 0, 1) * 255).astype(np.uint8)


def render(golden):
    spec = json.loads(Path("videos/balcone_v2.json").read_text())
    spec["sky"] = "giorno"; spec["world3d"].update(wolf=True, shots=SHOT)
    ws = world_spec(spec)
    if golden:
        ws.update(width=540, height=960, light=GOLDEN, softShadows=True)
        ws["stylePost"] = dict(ws["stylePost"], rim=GOLDEN["rim"], fogColor=GOLDEN["fog"], fogNear=30, fogFar=160, fogMax=0.35)
    bd = SKY.Backdrop("giorno", spec, period=None, w=int(ws["width"]), h=int(ws["height"]), soft=True)
    raw = next(iter(frames(ws, [(0.5, anim_time(spec, 0.5))])))
    out = style_glow(put_sky(raw, bd, 0.5), spec, noglow_mask(raw, spec))
    return grade(out) if golden else out


def main():
    a = Image.fromarray(render(False)).resize((540, 960), Image.NEAREST)
    b = Image.fromarray(render(True))
    r = Image.open(REF).convert("RGB"); r = r.resize((540, int(r.height * 540 / r.width)), Image.LANCZOS).crop((0, 0, 540, 960))
    g = 14
    sheet = Image.new("RGB", (3 * 540 + 4 * g, 960 + 70), (14, 18, 28)); dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 24)
    except OSError:
        f = ImageFont.load_default()
    for i, (im, t) in enumerate([(a, "ATTUALE (v2)"), (b, "PROVA IN CODICE"), (r, "RIFERIMENTO")]):
        sheet.paste(im, (g + i * (540 + g), g)); dr.text((g + i * (540 + g), 960 + 26), t, font=f, fill=(236, 244, 248))
    sheet.save("output/prova_golden.png"); b.save("output/prova_golden_solo.png")
    print("scritto output/prova_golden.png")


if __name__ == "__main__":
    main()
