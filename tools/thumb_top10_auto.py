"""THUMBNAIL di "Top 10 auto 2026" (Giulio, 17/12): la scena 1 in IMPACT coi titoli com'è, ma al posto dell'auto la
sagoma blu "da sbloccare" della n.1 (la Panda), con un punto di domanda al centro.
    python3 -m tools.thumb_top10_auto   -> output/top10_auto/top10_auto_2026_thumbnail.png (1080x1920)
"""
import os

import numpy as np
from PIL import Image

from engine.gfx import arcade_font as AF
from tools import storyboard_top10_auto as SB

BLU = np.array([40, 70, 190], np.uint8)          # sagoma "bloccata"
BLU_SCURO = np.array([22, 38, 120], np.uint8)
BLU_LUCE = np.array([110, 156, 255], np.uint8)


def sagoma(key="panda", s=60.0):
    im, _ = SB.AS.sprite(key, SB.COL[key], s=s, ombra=False)    # senza ombra a terra
    a = im[..., 3] > 0
    a = np.pad(a, 1)
    out = np.zeros((*a.shape, 4), np.uint8)
    out[a, :3] = BLU                                             # sagoma piena, nessun dettaglio (auto "bloccata")
    out[a, 3] = 255
    fuori = ~a
    bordo = a & (np.roll(fuori, 1, 0) | np.roll(fuori, -1, 0) | np.roll(fuori, 1, 1) | np.roll(fuori, -1, 1))
    out[bordo, :3] = BLU_SCURO                                   # bordo scuro tutto attorno
    su = a & ~bordo & (np.roll(bordo, 1, 0) & np.roll(fuori, 2, 0))
    out[su, :3] = BLU_LUCE                                       # filo di luce sotto il bordo alto
    return out


def main():
    fr = np.zeros((SB.H, SB.W, 3), np.uint8)
    SB.fondo_impact(fr, 0)
    im = np.asarray(AF.render("BEST SELLING CARS", "cream"))
    SB.incolla(fr, im, (SB.W - im.shape[1]) // 2, 104)
    SB.parola_impact(fr, "TOP 10", 150, 7)
    sg = SB.contorno(sagoma())
    x0, y0 = 180 - sg.shape[1] // 2, 392 - sg.shape[0]
    SB.incolla(fr, sg, x0, y0)
    q = np.asarray(AF.render("?", "cream", 3))
    SB.incolla(fr, q, x0 + sg.shape[1] // 2 - q.shape[1] // 2, y0 + sg.shape[0] // 2 - q.shape[0] // 2 - 4)
    im = np.asarray(AF.render("OF 2026 IN ITALY", "cream"))
    SB.incolla(fr, im, (SB.W - im.shape[1]) // 2, 470)
    SB.firma(fr)
    out = os.path.join(SB.OUT, "top10_auto_2026_thumbnail.png")
    Image.fromarray(fr).resize((SB.W * 3, SB.H * 3), Image.NEAREST).save(out)
    print(out)


if __name__ == "__main__":
    main()
