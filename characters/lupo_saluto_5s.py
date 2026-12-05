"""SALUTO 5 s del LUPO V2 in stile v3 (sfondo porto v3 estate, luce di scena): il lupo è già di fronte,
respira, alza la zampa ad arco, saluta, parla (bocca a tempo, senza audio) e abbassa la zampa.
Riusa i tempi e le pose di lupo_scena_saluto. 150 fotogrammi, 360x640 x3 = 1080x1920.
Uso: python3 -m characters.lupo_saluto_5s [giorno|tramonto] -> output/lupo_base/11_saluto_5s_<ora>.mp4"""
from __future__ import annotations

import math
import sys

import numpy as np
from PIL import Image

from characters import lupo_luce as LU
from characters import lupo_scena_saluto as S
from characters import lupo_walk as L
from characters.base import lupo_base_v2 as B
from characters.lupo_pose import POSES
from engine.video import VideoWriter

N, LEAD = 150, 10            # 5 s; 10 fotogrammi fermo prima di alzare la zampa
K, X, GY = 1.3, 180, 505     # lupo un po' più grande, al centro del molo


def wolf(i, F):
    if i < LEAD:
        dy = int(round(1 - math.cos(2 * math.pi * i / 60))) // 2
        S.front(F, L.X, L.G, K, POSES["braccia giu"], "sicuro", dy=dy)
    else:
        S.wolf_frame(S.T_RAISE + i - LEAD, F, 0)


def main(ora="giorno"):
    S.K = L.K = K
    bg = np.array(Image.open(f"reference/sfondi/porto_v3_estate_{ora}.png").convert("RGB"))[1::3, 1::3].copy()
    pal = B.palette(LU.LUCI[ora]["palette"], eyes="verde")
    vw = VideoWriter(f"output/lupo_base/11_saluto_5s_{ora}.mp4", size=(360, 640), scale=3)
    keep = []
    for i in range(N):
        F = B.Fig(L.W, L.H, pal)
        wolf(i, F)
        rgb = LU.grade(F.rgb, F.alpha, ora)
        out = bg.copy()
        yy, xx = np.mgrid[GY - 7:GY + 7, X - 40:X + 40]
        sh = ((xx + 0.5 - X) / (30 * K)) ** 2 + ((yy + 0.5 - GY) / (4.5 * K)) ** 2 < 1
        reg = out[GY - 7:GY + 7, X - 40:X + 40]
        reg[sh] = (reg[sh] * np.array([0.55, 0.6, 0.75])).astype(np.uint8)
        ys, xs = np.nonzero(F.alpha)
        tx, ty = xs + X - L.X, ys + GY - L.G
        ok = (tx >= 0) & (tx < 360) & (ty >= 0) & (ty < 640)
        out[ty[ok], tx[ok]] = rgb[ys[ok], xs[ok]]
        vw.write(out)
        if i in (0, 14, 22, 40, 60, 80, 110, 149):
            keep.append(out[250:540, 80:280])
    vw.close()
    sheet = np.concatenate(keep, axis=1)
    Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST) \
        .save(f"output/lupo_base/11_saluto_5s_{ora}_contact.png")
    print(f"  output/lupo_base/11_saluto_5s_{ora}.mp4")


if __name__ == "__main__":
    main(*sys.argv[1:])
