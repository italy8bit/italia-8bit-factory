"""PROVE DI LUCE SUI PAESAGGI (stile v2): due set nuovi, la campagna toscana e il porticciolo ligure.
Per ogni set: stessa camera e stessa geometria, cambia solo il cielo (alba, giorno, tramonto, notte) e con lui la luce;
riga 1 senza lupo, riga 2 con il lupo (stessa inquadratura larga), riga 3 mezza figura del lupo.
Cieli e nuvole: quelli della libreria (assets/sky, nuvole a livelli), come in tutti i video v2.
Uso: python3 -m tools.landscape_light [campagna|porto|tutti] [v2|v3] -> output/luce_<set>[_v3].png"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from engine.web3d import frames
from engine.world_video import anim_time, finish_frame, sky_backdrop, world_spec

SKIES = ["alba", "giorno", "tramonto", "notte"]
SETS = {"campagna": ("videos/campagna_v2.json", "La campagna toscana"),
        "porto": ("videos/porto_v2.json", "Il porticciolo ligure")}


STYLE = "v2"
PALETTE = None


def render(video, sky, wolf, ts):
    spec = json.loads(Path(video).read_text())
    spec["style"] = STYLE
    if PALETTE:
        spec["palette"] = PALETTE
    spec["sky"] = sky
    spec["world3d"]["wolf"] = wolf
    ws = world_spec(spec); bd = sky_backdrop(spec)
    return [finish_frame(f, spec, bd, t)
            for f, t in zip(frames(ws, [(t, anim_time(spec, t)) for t in ts]), ts)]


def sheet(name):
    video, title = SETS[name]
    rows = [[], [], []]
    for sk in SKIES:
        rows[0] += render(video, sk, False, [0.5])
        a, b = render(video, sk, True, [0.5, 1.5])
        rows[1].append(a); rows[2].append(b)
    W, H = 360, 640; g = 12
    out = Image.new("RGB", (4 * (W + g) + g, 3 * (H + 40) + 64), (14, 18, 28)); dr = ImageDraw.Draw(out)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); s = ImageFont.truetype("DejaVuSans.ttf", 16)
    except OSError:
        f = s = ImageFont.load_default()
    dr.text((g, 14), f"{title}: la luce per orario (stile {STYLE}) - stessa camera, cambia solo il cielo", font=f, fill=(236, 244, 248))
    labels = ["senza lupo", "con il lupo", "mezza figura"]
    for r, ims in enumerate(rows):
        for c, im in enumerate(ims):
            x, y = g + c * (W + g), 52 + r * (H + 40)
            out.paste(Image.fromarray(im).resize((W, H), Image.NEAREST), (x, y))
            dr.text((x, y + H + 8), f"{SKIES[c].upper()}  -  {labels[r]}", font=s, fill=(110, 200, 224))
    sfx = ("" if STYLE == "v2" else "_" + STYLE) + (f"_{PALETTE}" if PALETTE else "")
    p = f"output/luce_{name}{sfx}.png"; out.save(p); print("scritto", p, out.size)
    # fotogrammi singoli a piena risoluzione (1080x1920) per guardarli da vicino
    for r, tag in [(0, "senza"), (1, "lupo")]:
        for c, sk in enumerate(SKIES):
            Image.fromarray(rows[r][c]).resize((1080, 1920), Image.NEAREST).save(f"output/luce_{name}{sfx}_{sk}_{tag}.png")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "tutti"
    if len(sys.argv) > 2:
        STYLE = sys.argv[2]
    if len(sys.argv) > 3:
        PALETTE = sys.argv[3]
    for n in (SETS if which == "tutti" else [which]):
        sheet(n)
