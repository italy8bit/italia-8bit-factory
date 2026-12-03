"""IL LUPO NEI SUOI AMBIENTI: dentro (cucina del caffè) e fuori (balcone nuovo), orari e focali diverse. Solo immagini.
Lo stesso foglio in stile v2 (luci aggiornate) e v3. La scheda luce del cielo cambia sole, ombre, riempimento e luci
accese, quindi lupo e oggetti cambiano davvero da un orario all'altro.
Uso: python3 -m tools.inout_sheet v2|v3 -> output/lupo_ambienti_<stile>.png"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from engine.web3d import frames
from engine.world_video import anim_time, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec

OUT = [  # fuori: balcone nuovo, lupo seduto al tavolo
    ("alba", "FUORI - ALBA", "largo 22 mm, da destra", {"eye": [1.3, 1.55, 2.3], "target": [-0.3, 0.95, -3.0], "mm": 22}),
    ("giorno", "FUORI - GIORNO", "frontale 35 mm", {"eye": [0.0, 1.2, 1.9], "target": [0, 1.0, -1.6], "mm": 35}),
    ("tramonto", "FUORI - TRAMONTO", "tre quarti 30 mm", {"eye": [-1.6, 1.35, 0.7], "target": [0.4, 1.0, -1.6], "mm": 30}),
    ("notte", "FUORI - NOTTE", "mezzo primo piano 50 mm", {"eye": [0.5, 1.0, 1.7], "target": [0.0, 1.12, -0.8], "mm": 50}),
]
IN = [  # dentro: cucina del caffè (istanti del video parlato con inquadrature diverse)
    ("giorno", 17.0, "DENTRO - GIORNO", "figura intera, grandangolo"),
    ("tramonto", 70.0, "DENTRO - TRAMONTO", "piano americano"),
    ("notte", 82.0, "DENTRO - NOTTE", "lampada accesa, primo piano"),
    ("giorno", 58.0, "DENTRO - GIORNO", "dettaglio moka, tele"),
]


def finish(spec, ws, t):
    bd = sky_backdrop(spec)
    raw = next(iter(frames(ws, [(t, anim_time(spec, t))])))
    img = style_glow(put_sky(raw, bd, t), spec, noglow_mask(raw, spec))
    return Image.fromarray(img).resize((360, 640), Image.NEAREST)


def main(style):
    panels = []
    for sky, name, focal, shot in OUT:
        spec = json.loads(Path("videos/balcone_v2.json").read_text())
        spec.update(style=style, sky=sky); spec["world3d"].update(wolf=True, shots=[shot])
        panels.append((finish(spec, world_spec(spec), 0.5), name, focal))
    for sky, t, name, focal in IN:
        spec = json.loads(Path("videos/coffee_talk.json").read_text())
        spec.update(style=style, sky=sky)
        panels.append((finish(spec, world_spec(spec), t), name, focal))
    g = 12
    sheet = Image.new("RGB", (4 * (360 + g) + g, 2 * (640 + 70) + 60), (14, 18, 28)); dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); s = ImageFont.truetype("DejaVuSans.ttf", 16)
    except OSError:
        f = s = ImageFont.load_default()
    dr.text((g, 14), f"Il lupo nei suoi ambienti - stile {style} (luci aggiornate)", font=f, fill=(236, 244, 248))
    for i, (im, n, t) in enumerate(panels):
        r, c = divmod(i, 4); x, y = g + c * (360 + g), 56 + r * (640 + 70)
        sheet.paste(im, (x, y)); dr.text((x, y + 646), n, font=f, fill=(236, 244, 248)); dr.text((x, y + 672), t, font=s, fill=(110, 200, 224))
    out = f"output/lupo_ambienti_{style}.png"
    sheet.save(out); print("scritto", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "v2")
