"""Santa Lucia: prova 3D di Venezia (2 fotogrammi, niente video).

python3 -m tools.santa_lucia_3d  ->  output/santa_lucia/prova3d_1_cammina.png, prova3d_2_switch.png, prova3d_venezia.png
1) vista "2D": camera di lato sul canale, focale lunga; Lucia cammina di profilo verso destra (cartello 9).
2) switch 3D (reference/switch_2d_3d.md): la camera gira attorno a Lucia, ferma e girata verso di noi (cartello 10).
Mondo 3D V3 a 360x640 (world/places/venezia.js), Lucia chibi 3x disegnata sopra nel punto dato dagli ancoraggi.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from characters import chibi as C
from engine import web3d
from engine.gfx import components as G
from engine.gfx import draw as D

W, H, K = 360, 640, 3
SPEC = {
    "place": "venezia", "width": W, "height": H,
    "camera": [{"t": 0, "target": [-30, 8.5, 0], "dist": 75, "pitch": 3, "yaw": 0, "mm": 90},
               {"t": 1, "target": [-8, 6.5, 0], "dist": 30, "pitch": 14, "yaw": -30, "mm": 36}],
    "lucia": [{"t": 0, "x": -34}, {"t": 1, "x": -8}],
}
FEET_ROW = 37          # riga dello sprite su cui poggiano i piedi


def put_sprite(fr, img, a, fx, fy):
    big = np.repeat(np.repeat(img, K, 0), K, 1)
    ba = np.repeat(np.repeat(a, K, 0), K, 1)
    x0, y0 = int(round(fx)) - C.W * K // 2, int(round(fy)) - FEET_ROW * K
    h, w = ba.shape
    reg = fr[y0:y0 + h, x0:x0 + w]
    m = ba[:reg.shape[0], :reg.shape[1]]
    reg[m] = big[:reg.shape[0], :reg.shape[1]][m]


def card(f, s, y=522):
    """Cartello di testo grande (fino a 3 righe a 2x), largo quanto lo schermo da 360."""
    words = D.tokens(s)
    lines = D.wrap_tokens(words, W - 40, "sans", 2)
    lh = 20
    bw = max(D.line_width(l, "sans", 2) for l in lines) + 16
    bh = len(lines) * lh + 8
    x0 = (W - bw) // 2
    D.rect(f, x0 + 2, y + 3, x0 + bw + 2, y + bh + 3, D.PLUM_D)
    D.rect(f, x0 - 1, y - 1, x0 + bw + 1, y + bh + 1, D.INK)
    D.rect(f, x0, y, x0 + bw, y + bh, D.PLUM)
    D.rect(f, x0 + 1, y + 1, x0 + bw - 1, y + 2, D.hx("#6a2448"))
    for i, ln in enumerate(lines):
        lw = D.line_width(ln, "sans", 2)
        D.rich_line(f, W // 2 - lw // 2, y + 6 + i * lh, ln, D.CREAM, D.GOLD, "sans", 2, shadow=False)


def graphics(f, place, year, progress, text):
    G.W, G.H = W, H                       # i componenti leggono la larghezza dello schermo da qui
    G.hud(f, "SANTA LUCIA", D.GOLD, progress, year)
    S.banner(f, place, 40, 1.0)
    card(f, text)
    G.signature(f)
    G.W, G.H = 270, 480


def main(out="output/santa_lucia"):
    Path(out).mkdir(parents=True, exist_ok=True)
    times = [0.0, 1.0]
    frames = [f.copy() for f in web3d.frames(SPEC, times)]
    anch = web3d.anchors(SPEC, times)

    # 1) cammina di profilo verso destra
    f1 = frames[0]
    img, a = C.compose_side(C.SANTA_LUCIA, step=0)
    put_sprite(f1, img, a, *anch[0]["piedi"][:2])
    graphics(f1, "VENEZIA", "1204", 0.68, "...finisce a Costantinopoli, e nel 1204 i *Veneziani* lo *rubano*.")

    # 2) switch 3D: ferma, girata verso di noi, indica la stazione
    f2 = frames[1]
    img, a = C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "lancio"), faccia="calma"))
    put_sprite(f2, img, a, *anch[1]["piedi"][:2])
    graphics(f2, "VENEZIA", "1861", 0.75, "Per questo la stazione di Venezia si chiama *Santa Lucia*.")

    for name, fr in (("prova3d_1_cammina", f1), ("prova3d_2_switch", f2)):
        Image.fromarray(np.repeat(np.repeat(fr, 3, 0), 3, 1)).save(f"{out}/{name}.png")
    gap = np.full((H, 8, 3), 20, np.uint8)
    Image.fromarray(np.repeat(np.repeat(np.concatenate([f1, gap, f2], 1), 2, 0), 2, 1)).save(f"{out}/prova3d_venezia.png")
    print("ok", anch)


if __name__ == "__main__":
    main()
