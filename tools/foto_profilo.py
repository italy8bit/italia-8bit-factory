"""Foto profilo 1:1 di Alex: primissimo piano su fondo verde IMPACT (Bibbia 8.2-8.3), outline avorio.

    python3 -m tools.foto_profilo        # -> output/foto_profilo/alex_profilo_1..5.png (1080x1080) + foglio

Tutto in codice: griglia nativa 360x360, poi 3x nearest = 1080x1080. Nessuna scritta (Bibbia: niente testo nelle
immagini di Alex fuori da IMPACT; qui la foto profilo resta pulita). Alex v4 invariato, colori suoi, escluso dal verde.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from PIL import Image

from characters import alex_accessori as AC
from characters import lupo_luce as LU
from characters.base import lupo_base_v2 as B
from tools import impact_frame as IF

N = 360                      # lato nativo
S = 3                        # 3x nearest -> 1080
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output", "foto_profilo")
PAL = B.palette("notte", eyes="verde")

# (nome, vista, espressione, occhiali 0 su .. 1 giu / None, specchio, k, dx, testa_y)
POSE = [
    ("capisci",   "davanti", "capisci",      None, False, 2.7, 0, 192),
    ("occhiolino", "34",     "occhiolino",   None, False, 2.7, -10, 192),
    ("sorriso",   "davanti", "sorriso vero", None, False, 2.7, 0, 192),
    ("occhiali",  "34",      "sicuro",       0.0,  True,  2.7, 10, 192),
    ("ma che fai", "davanti", "ma che fai",  None, False, 2.7, 0, 192),
]


def fondo(seme=0.0):
    """Verde IMPACT: raggiera dal centro (dietro la testa) a 5 verdi con dithering Bayer, bordi più scuri."""
    y, x = np.mgrid[0:N, 0:N].astype(float) + 0.5
    cx, cy = N / 2, N * 0.46
    r = np.hypot(x - cx, y - cy) / (N * 0.72)
    a = np.arctan2(y - cy, x - cx)
    raggi = (np.sin(a * 12 + seme) > 0.25).astype(float)       # 12 raggi larghi, alternati
    t = np.clip(3.3 - r * 3.2, 0, 3.6) + 0.55 * raggi * np.clip(1.1 - r, 0, 1)
    i = np.floor(t).astype(int)
    f = t - i
    b = IF.BAYER4[np.arange(N)[:, None] % 4, np.arange(N)[None, :] % 4]
    i = np.clip(i + (f > b), 0, 4)
    return IF.PAL[i].astype(np.uint8)


def outline(img, m):
    """Outline avorio 4 px nativi (12 px a 1080) + filo verde scuro esterno (come IMPACT del video)."""
    ring = IF.dilate(m, 4) & ~m
    edge = IF.dilate(m, 5) & ~IF.dilate(m, 4)
    img[edge] = IF.PAL[0].astype(np.uint8)
    img[ring] = IF.IVORY.astype(np.uint8)


def foto(vista, expr, occ, specchio, k, dx, testa_y, seme):
    F = B.Fig(N, N, PAL)
    g = testa_y - B.HEAD_Y * k                     # piedi fuori dall'inquadratura: la testa a testa_y
    x = N / 2 + dx
    if occ is None:
        from characters import alex as A
        A.draw(F, x, g, k, vista, expr=expr, specchio=specchio)
    else:
        AC.draw(F, x, g, k, vista, occ, expr=expr, specchio=specchio)
    alex = LU.grade(F.rgb, F.alpha, "giorno")
    img = fondo(seme)
    outline(img, F.alpha)
    img[F.alpha] = alex[F.alpha]
    return img


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    big = []
    for n, (nome, vista, expr, occ, sp, k, dx, ty) in enumerate(POSE, 1):
        img = foto(vista, expr, occ, sp, k, dx, ty, seme=n * 0.7)
        im = Image.fromarray(img).resize((N * S, N * S), Image.NEAREST)
        p = os.path.join(OUT, f"alex_profilo_{n}_{nome.replace(' ', '_')}.png")
        im.save(p)
        big.append(img)
        print(" ", p)
    # foglio di confronto: le 5 in fila (anteprima), con il cerchio dei social segnato a parte
    gap = 8
    sh = np.full((N, N * 5 + gap * 4, 3), 30, np.uint8)
    for j, img in enumerate(big):
        sh[:, j * (N + gap):j * (N + gap) + N] = img
    Image.fromarray(sh).resize((sh.shape[1] * 2, sh.shape[0] * 2), Image.NEAREST).save(
        os.path.join(OUT, "alex_profilo_foglio.png"))
    print(" ", os.path.join(OUT, "alex_profilo_foglio.png"))


if __name__ == "__main__":
    main(sys.argv[1:])
