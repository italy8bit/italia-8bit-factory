"""Santa Lucia: COPERTINE per i social (thumbnail).

python3 -m tools.santa_lucia_thumb  ->  output/santa_lucia/THUMB_9x16.png (Reels, TikTok, Shorts, 1080x1920)
                                        THUMB_4x5.png (anteprima nel feed Instagram, 1080x1350)
                                        THUMB_3x4.png (griglia del profilo Instagram, 1080x1440)
                                        THUMB_foglio.png (le tre affiancate, per controllo)
Venezia, stazione Santa Lucia (tenuta eroe), Lucia GRANDE al centro che saluta, domanda nel riquadro natalizio.
Tutto l'importante sta nella fascia y 110-540 (nativi): resta intero anche nei ritagli 4:5 e 3:4.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from characters import chibi as C
from engine.gfx import draw as D
from tools import santa_lucia_common as S
from tools import santa_lucia_venezia as VZ

OUT = Path("output/santa_lucia")
T = 4.4                                                    # tenuta eroe, camera in 3D


def title(fr):
    """Domanda grande nel riquadro blu con neve e lucine (stesso stile dei titoli del video)."""
    st = dict(S.CARD_STYLES[S.CARD_STYLE[0]], **S.BANNER_STYLE)
    l1, l2 = "PERCHÉ SI CHIAMA", "SANTA LUCIA?"
    w = max(D.F.measure(l1, "sans", 3), D.F.measure(l2, "sans", 4))
    bw, bh = w + 34, 92
    x0, y0 = (S.W - bw) // 2, 118
    S._box(fr, x0, y0, bw, bh, st)
    D.text(fr, S.W // 2, y0 + 14, l1, D.WHITE, "sans", 3, align="center", shadow=False)
    D.text(fr, S.W // 2, y0 + 48, l2, D.GOLD, "sans", 4, align="center", shadow=False)
    S._deco(fr, x0, y0, bw, bh, st)


def overlay(fr, t, i, an):
    gx, gy = an["gondola"][:2]
    S.put_sprite(fr, C.compose_quad(C.ASINELLO, 0, blanket=True), gx, gy,
                 clip=(0, 0, S.W, int(an["gondola_bordo"][1])), k=1.5, still=True)
    fx, fy = an["piedi"][:2]
    lucia = C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "su"), faccia="furba"))
    S.put_sprite(fr, lucia, S.W // 2, fy + 8, k=4, still=True)
    for t_ in (0.05, 0.17, 0.29, 0.41):                    # stelline attorno a Lucia (piu' istanti sovrapposti)
        S.sparkles(fr, t_, S.W // 2, fy - 80, rate=9, spread=100)
    title(fr)
    D.text(fr, S.W // 2, 520, "@8bititaly", D.WHITE, "sans", 2, align="center")


def main():
    fr = S.still_frames(VZ.SPEC, [T], overlay)[0][1]
    big = Image.fromarray(fr).resize((1080, 1920), Image.NEAREST)
    big.save(OUT / "THUMB_9x16.png")
    c45 = big.crop((0, (1920 - 1350) // 2, 1080, (1920 + 1350) // 2))
    c34 = big.crop((0, (1920 - 1440) // 2, 1080, (1920 + 1440) // 2))
    c45.save(OUT / "THUMB_4x5.png")
    c34.save(OUT / "THUMB_3x4.png")
    sheet = Image.new("RGB", (1080 * 3 + 80, 1960), (24, 22, 34))
    for k, im in enumerate((big, c45, c34)):
        sheet.paste(im, (20 + k * 1100, 20 + (1920 - im.height) // 2))
    sheet.resize((sheet.width // 2, sheet.height // 2)).save(OUT / "THUMB_foglio.png")
    print(OUT / "THUMB_9x16.png", OUT / "THUMB_4x5.png", OUT / "THUMB_3x4.png")


if __name__ == "__main__":
    main()
