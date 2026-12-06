"""PROVA DI SCENA: il Lupo base v2 entra da sinistra camminando sul molo del porto (stile v3 estate),
rallenta, si ferma e resta "fermo ma vivo" (respiro, coda, battito di ciglia). 8 s, 360x640 x3 = 1080x1920.
Il lupo è disegnato sulla sua tela fissa e incollato con spostamenti a PIXEL INTERI (texture ferme sul corpo).
Uso: python3 -m characters.lupo_scena_porto [giorno|tramonto] -> output/lupo_base/06_scena_porto_<ora>.mp4"""
from __future__ import annotations

import math
import sys

import numpy as np
from PIL import Image

from characters import lupo_luce as LU
from characters import lupo_walk as L
from characters.base import lupo_base_v2 as B
from engine.video import VideoWriter

FPS = 30
WALK, SLOW, STAND = 120, 30, 90          # fotogrammi: camminata, frenata, fermo
GY = 505                                  # linea dei piedi sul molo (nativo 360x640)
X0 = -60                                  # posizione di partenza (fuori campo a sinistra)
K = 1.0


def amp_at(i):
    if i < WALK:
        return 1.0
    if i < WALK + SLOW:
        s = (i - WALK) / SLOW
        return 1 - s * s * (3 - 2 * s)
    return 0.0


def main(ora="giorno"):
    bg = np.array(Image.open(f"reference/sfondi/porto_v3_estate_{ora}.png").convert("RGB"))[1::3, 1::3].copy()
    L.K = K                                  # il lupo sulla sua tela (180x320, piedi a L.G)
    n = WALK + SLOW + STAND
    xs, x = [], float(X0)
    for i in range(n):                       # avanzamento = velocità del piede a terra
        xs.append(x)
        x += 4 * L.A * K / L.N * amp_at(i)
    vw = VideoWriter(f"output/lupo_base/06_scena_porto_{ora}.mp4", size=(360, 640), scale=3)
    keep = []
    for i in range(n):
        a = amp_at(i)
        # fermo: fase bloccata a piedi uniti, respiro lento e battito di ciglia
        j = i if i < WALK + SLOW else WALK + SLOW
        k = i - (WALK + SLOW)
        breath = int(round(1 - math.cos(2 * math.pi * k / 60))) // 2 if k >= 0 else 0
        expr = dict(B.EXPR["sicuro"], eyes="closed") if k in (40, 41, 42) else "sicuro"
        F = B.Fig(L.W, L.H, B.palette(LU.LUCI[ora]["palette"], eyes="verde"))
        L.frame(j, amp=a, breath=breath, expr=expr, F=F, ground=False)
        ox, oy = int(round(xs[i] - L.X)), GY - L.G
        out = bg.copy()
        # ombra morbida sotto i piedi (scura e fredda come le ombre dello sfondo)
        cx = xs[i] + 2
        x0s, x1s = max(0, int(cx - 30)), min(360, int(cx + 30))
        yy, xx = np.mgrid[GY - 6:GY + 6, x0s:max(x0s, x1s)]
        if xx.size and xx.shape[1] > 0:
            d = ((xx + 0.5 - cx) / 26) ** 2 + ((yy + 0.5 - GY) / 4.5) ** 2
            sh = d < 1
            reg = out[GY - 6:GY + 6, xx[0, 0]:xx[0, -1] + 1]
            reg[sh] = (reg[sh] * np.array([0.55, 0.6, 0.75])).astype(np.uint8)
        # incolla il lupo (solo i suoi pixel) con spostamento intero
        F.rgb = LU.grade(F.rgb, F.alpha, ora)         # luce di scena (palette + colore + bordo di sole)
        ys, xs_ = np.nonzero(F.alpha)
        tx, ty = xs_ + ox, ys + oy
        ok = (tx >= 0) & (tx < 360) & (ty >= 0) & (ty < 640)
        out[ty[ok], tx[ok]] = F.rgb[ys[ok], xs_[ok]]
        vw.write(out)
        if i in (0, 30, 60, 100, 135, 150, 200, 239):
            keep.append(out)
    vw.close()
    sheet = np.concatenate([f[300:560] for f in keep], axis=1)
    Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST) \
        .save(f"output/lupo_base/06_scena_porto_{ora}_contact.png")
    Image.fromarray(keep[-1]).resize((1080, 1920), Image.NEAREST).save(f"output/lupo_base/06_scena_porto_{ora}_frame.png")
    print(f"  output/lupo_base/06_scena_porto_{ora}.mp4")


if __name__ == "__main__":
    main(*sys.argv[1:])
