"""Figura Anatomy (PNG pulito) -> pixel art 8BIT ITALY: ridotta alla griglia nativa 270x480, colori sulla tavolozza
fissa a 64 colori (world/palette.json, senza dithering), contorno scuro di 1 px e ingrandita 4x nearest.
Uso: python3 -m tools.anatomy.pixelize in.png [in2.png ...] out.png   (più ingressi = affiancati)"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

PAL = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in json.loads(Path("world/palette.json").read_text())], float)
BG = np.array([0x20, 0x27, 0x55], float)
INK = np.array([0x12, 0x0a, 0x0e])


def pixel(path, size=(270, 480)):
    im = Image.open(path).convert("RGB")
    im.thumbnail(size, Image.LANCZOS)
    canvas = Image.new("RGB", size, tuple(int(c) for c in BG))
    canvas.paste(im, ((size[0] - im.width) // 2, (size[1] - im.height) // 2))
    a = np.asarray(canvas, float)
    d = ((a[:, :, None, :] - PAL[None, None]) ** 2).sum(-1)
    q = PAL[d.argmin(-1)].astype(np.uint8)
    bg = (np.abs(a - BG).sum(-1) < 40)
    q[bg] = BG.astype(np.uint8)
    # contorno: pixel di sfondo che toccano la figura diventano inchiostro
    fig = ~bg
    edge = np.zeros_like(fig)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        edge |= np.roll(np.roll(fig, dy, 0), dx, 1)
    q[edge & bg] = INK
    return q


if __name__ == "__main__":
    outs = [pixel(p) for p in sys.argv[1:-1]]
    sheet = np.concatenate(outs, 1) if len(outs) > 1 else outs[0]
    Image.fromarray(sheet).resize((sheet.shape[1] * 4, sheet.shape[0] * 4), Image.NEAREST).save(sys.argv[-1])
    print("scritto", sys.argv[-1], sheet.shape)
