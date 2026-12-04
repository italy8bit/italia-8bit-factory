"""PROVA: il lupo blu DENTRO la scena 3D (non incollato): modello 3D del lupo (world/lib/wolfsdf.js, alto circa 1,5 m
come il lupo di prima) con la pelle 'blu' (colori del Lupo base v2: pelo blu, pancia crema, occhi verdi, bandana rossa).
Riceve luce, ombre e occlusioni della scena. Stesso istante (stesso tau), 3 angolazioni:
  A = inquadratura del set, B = 3/4 a mezza figura, C = dal basso, più vicino (eroe).
Uso: python3 -m tools.lupo3d_angoli [nome ...] -> output/lupo_blu_3d/<nome>_<A|B|C>.png + angolazioni.png"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from engine.web3d import frames
from engine.world_video import finish_frame, sky_backdrop, world_spec

OUT = Path("output/lupo_blu_3d")
TAU = 0.5

# nome: (video, cielo, modifiche a world3d, posizione del lupo, inquadratura A, limite x della camera, titolo)
SCENE = {
    "porto_giorno": ("videos/porto_v2.json", "giorno", {}, [-0.2, 0.0, 6.6],
                     {"eye": [0.4, 2.7, 13], "target": [-1.5, 6.5, -60], "mm": 24}, None, "Porticciolo ligure, mezzogiorno"),
    "salumeria_giorno": ("videos/interni_v3.json", "giorno", {"room": "salumeria"}, [-0.45, 0.0, 0.3],
                         {"eye": [0.55, 1.42, 4.35], "target": [-0.25, 1.38, -4], "mm": 21}, 2.0, "Salumeria, mezzogiorno"),
    "trattoria_sera": ("videos/interni_v3.json", "tramonto", {"room": "trattoria"}, [0.35, 0.0, -0.4],
                       {"eye": [0.55, 1.42, 4.35], "target": [-0.25, 1.38, -4], "mm": 21}, 2.0, "Trattoria, sera"),
}


def angles(p, A, xlim):
    """B e C costruiti attorno al lupo, partendo dalla direzione della camera A."""
    dx, dz = A["eye"][0] - p[0], A["eye"][2] - p[2]
    n = math.hypot(dx, dz); dx, dz = dx / n, dz / n
    rot = lambda a: (dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a))
    clamp = (lambda x: max(-xlim, min(xlim, x))) if xlim else (lambda x: x)
    bx, bz = rot(math.radians(38))
    cx, cz = rot(math.radians(-32))
    B = {"eye": [clamp(p[0] + bx * 2.9), p[1] + 1.3, p[2] + bz * 2.9], "target": [p[0], p[1] + 0.82, p[2]], "mm": 30}
    C = {"eye": [clamp(p[0] + cx * 1.75), p[1] + 0.45, p[2] + cz * 1.75], "target": [p[0], p[1] + 1.02, p[2]], "mm": 22}
    return [A, B, C]


def render(name):
    video, sky, w3, pos, A, xlim, title = SCENE[name]
    spec = json.loads(Path(video).read_text())
    spec["style"] = "v3"; spec["sky"] = sky
    spec["world3d"].update(w3)
    spec["world3d"]["wolf"] = False
    spec["world3d"]["guestWolf"] = {"pos": pos, "skin": "blu"}
    spec["world3d"]["camShots"] = angles(pos, A, xlim)
    ws = world_spec(spec)
    bd = sky_backdrop(spec)
    raws = frames(ws, [(0.5, TAU), (1.5, TAU), (2.5, TAU)])
    return [finish_frame(r, spec, bd, TAU) for r in raws], title


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for n in SCENE:
        if names and n not in names:
            continue
        ims, title = render(n)
        for k, im in zip("ABC", ims):
            Image.fromarray(im).resize((1080, 1920), Image.NEAREST).save(OUT / f"{n}_{k}.png")
        print("  scritto", n)
        rows.append((ims, title))
    W, H, g = 360, 640, 12
    sheet = Image.new("RGB", (3 * (W + g) + g, len(rows) * (H + 36) + 60), (14, 18, 28))
    dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 20); s = ImageFont.truetype("DejaVuSans.ttf", 15)
    except OSError:
        f = s = ImageFont.load_default()
    dr.text((g, 16), "PROVA: lupo blu in 3D nella scena - stesso istante, 3 angolazioni (stile v3)", font=f, fill=(236, 244, 248))
    lab = ["A set", "B 3/4", "C dal basso"]
    for r, (ims, title) in enumerate(rows):
        for c, im in enumerate(ims):
            x, y = g + c * (W + g), 52 + r * (H + 36)
            sheet.paste(Image.fromarray(im), (x, y))
            dr.text((x, y + H + 8), f"{lab[c]} - {title}", font=s, fill=(110, 200, 224))
    sheet.save(OUT / "angolazioni.png"); print("  scritto", OUT / "angolazioni.png")


if __name__ == "__main__":
    main(sys.argv[1:])
