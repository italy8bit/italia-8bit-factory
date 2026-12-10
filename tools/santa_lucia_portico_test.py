"""Prova (un solo fotogramma): porticato gotico al posto delle vetrate gialle della stazione di Venezia.

python3 -m tools.santa_lucia_portico_test  ->  output/santa_lucia/test_portico.png (dopo)
                                              output/santa_lucia/test_portico_confronto.png (prima | dopo)
Stesso fotogramma della prova animata (t = 4,5 s, tenuta eroe dopo lo switch), stile V3.
"""
from __future__ import annotations

import numpy as np
from PIL import Image

from engine import web3d
from engine.gfx import components as G
from tools import santa_lucia_common as S
from tools import santa_lucia_venezia_anim as V

T = 4.5


def shot(portico):
    spec = dict(V.SPEC, portico=portico)
    fr = next(iter(web3d.frames(spec, [T]))).copy()
    an = web3d.anchors(spec, [T])[0]
    G.W, G.H = S.W, S.H
    try:
        V.overlay(fr, T, int(T * S.FPS), an)
    finally:
        G.W, G.H = 270, 480
    return fr


def main():
    before, after = shot(False), shot(True)
    up = lambda a: np.repeat(np.repeat(a, 3, 0), 3, 1)
    Image.fromarray(up(after)).save("output/santa_lucia/test_portico.png")
    gap = np.full((S.H, 8, 3), 20, np.uint8)
    Image.fromarray(up(np.concatenate([before, gap, after], 1))).save("output/santa_lucia/test_portico_confronto.png")
    print("ok")


if __name__ == "__main__":
    main()
