"""Il lupo v2 dentro una scena: sfondo 360x640 (render 3D del balcone, stile v3, giorno, senza lupo:
reference/sfondi/balcone_v3_giorno.png, fatto con world/places/balcone.js del branch affectionate-hamilton)
+ lupo disegnato in codice sulla stessa griglia, ombra a terra, uscita 3x = 1080x1920.
Uso: python3 -m characters.lupo2_scena [palette] [occhi]"""
import sys

import numpy as np
from PIL import Image

from characters import lupo2 as W
from engine import px


def main(pal="notte", eyes="verde"):
    bg = np.array(Image.open("reference/sfondi/balcone_v3_giorno.png").convert("RGB"))
    h, w = bg.shape[:2]
    F = W.Fig(w, h, W.palette(pal, eyes=eyes))
    x, g, k = 262, 612, 1.85
    # ombra a terra come quelle del tavolo (piena al centro, retinata sul bordo), spinta verso sinistra
    F2 = W.Fig(w, h, F.P)
    core = W.oval(F2, x - 22, g - 1, 46, 8)
    rim = W.oval(F2, x - 22, g - 1, 52, 10) & ~core
    th = px.BAYER4[F2.yi % 4, F2.xi % 4]
    out = bg.copy()
    dark = (out.astype(np.float32) * np.array([0.5, 0.52, 0.62])).astype(np.uint8)
    sh = core | (rim & (th < 0.5))
    out[sh] = dark[sh]
    W.body_front(F, x, g, k, dict(W.APOSE, expr="sicuro"))
    out[F.alpha] = F.rgb[F.alpha]
    img = Image.fromarray(out).resize((w * 3, h * 3), Image.NEAREST)
    path = "output/lupo_v2/02_lupo_balcone.png"
    img.save(path)
    print(" ", path, img.size)


if __name__ == "__main__":
    main(*sys.argv[1:])
