"""THUMBNAIL di "5 pastas, 5 pairings" (1080x1920, stesso mondo e stessa grafica del video). Stato: IN REVISIONE.

Le 5 paste insieme sopra il piedistallo, sulla griglia azzurra, col cielo notturno; titolo ARCADE grande.
Niente sottotitoli (non c'è voce); firma @8bititaly come nel video.
Uso: python3 -m tools.thumbnail_pasta  -> output/pasta/5_pastas_thumbnail.png
"""
from __future__ import annotations

import numpy as np
from PIL import Image

from engine.gfx import arcade_font as AF
from engine.gfx import hud_v2 as HV
from tools import storyboard_pasta as SB

W, H = 360, 640
CAM = SB.cam([0, 0.27, 1.2], [0, 0.12, 0], 50)
# (pasta, x, y, z, rot, tilt): ad arco, la penne davanti al centro
POSTI = [("spaghetti", 0.0, 0.03, -0.07, 10, [0, 0]),
         ("farfalle", -0.105, 0.0, -0.02, -20, [0, 0]),
         ("fusilli", 0.105, -0.01, -0.02, 30, [0, 0]),
         ("conchiglie", -0.06, -0.08, 0.08, -30, [35, 0]),
         ("penne", 0.065, -0.08, 0.09, 40, [0, 0])]


def main(out="output/pasta/5_pastas_thumbnail.png"):
    items = []
    for n, x, y, z, rot, tilt in POSTI:
        items.append({"what": n, "x": x, "y": y, "z": z, "rot": rot, "tilt": tilt, "scale": SB.SCALA[n] * 0.52})
    import json, os
    from engine.web3d import frames
    from engine.world_video import finish_frame, sky_backdrop, world_spec
    w3d = {"cam": CAM, "items": items}
    v = SB.vspec(w3d)
    pal = "output/pasta/_cache/palette.json"
    if os.path.exists(pal):                        # stessi 56 colori del video
        v = dict(v, _palette_v3=json.load(open(pal)))
    raw = next(frames(world_spec(v), [(0.5, 0.5)]))
    img = finish_frame(raw, v, SB.cielo(sky_backdrop(v), CAM), 0.5)
    AF.draw(img, W // 2, 104, "5 PASTAS", "gold", 2, "center")
    AF.draw(img, W // 2, 146, "5 PAIRINGS", "cream", 2, "center")
    HV.text(img, "@8bititaly", 12, H - 18)
    Image.fromarray(img).resize((W * 3, H * 3), Image.NEAREST).save(out)
    print("scritto", out)


if __name__ == "__main__":
    main()
