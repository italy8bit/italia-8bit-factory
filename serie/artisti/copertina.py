"""COPERTINA 9:16 DELLA SERIE, stile IMPACT classico (come "Cristoforo Colombo"): un solo stampo per tutti gli artisti.
  python3 -m serie.artisti.copertina leonardo   -> output/artisti/copertine/leonardo.png (1080x1920)
  python3 -m serie.artisti.copertina            -> tutte + foglio.png
Cambiano da soli nome, cognome e opera (artisti.json). Facoltativi in artisti.json: "costume" ed "espressione" di Alex.
Tutto l'importante sta tra y 80 e 560: la griglia di Instagram (3:4) non taglia niente.
"""
import os
import sys

import numpy as np
from PIL import Image

from engine.gfx import arcade_font as AF
from engine.gfx import hud_v2 as HV
from serie.artisti import ruota as R
from serie.artisti import scena as SC
from tools import impact_frame as IF

W, H, OUT = 360, 640, "output/artisti/copertine"
ROSSO, ROSSO2, CREMA, CREMA2 = (0xE8, 0x43, 0x2C), (0xB0, 0x26, 0x1A), IF.PAL[4], (0xEE, 0xE8, 0x8C)
YY, XX = np.mgrid[:H, :W]
BAYER = np.asarray(IF.BAYER4, float)[YY % 4, XX % 4]


def parola(fr, testo, y0, alta, rossa, largo=328):
    """Scritta IMPACT allungata: larghezza la più grande che ci sta, altezza fissa. Bordo ed estrusione verdi."""
    vecchia, AF.CELL = AF.CELL, 4
    try:
        m = AF.text_mask(testo, spacing=4)
    finally:
        AF.CELL = vecchia
    w = min(largo, int(m.shape[1] * 1.55))
    m = np.asarray(Image.fromarray(m).resize((w, alta), Image.NEAREST))
    f = np.zeros((H, W), bool)
    f[y0:y0 + alta, (W - w) // 2:(W - w) // 2 + w] = m
    est = np.zeros_like(f)
    for k in range(1, 5):
        est |= IF.shift(f, k, k // 2)
    est &= ~f
    bordo = IF.dilate(f | est, 2) & ~(f | est)
    fr[bordo], fr[est] = IF.PAL[0], IF.PAL[1]
    u = (YY - y0) / alta
    basso = (u > .45) & ((u - .45) / .55 * 1.4 > BAYER)
    fr[f & ~basso], fr[f & basso] = (ROSSO, ROSSO2) if rossa else (CREMA, CREMA2)
    if not rossa:
        fr[f & ~IF.shift(f, 1, 0)] = (255, 255, 240)


def contorno(fr, sopra, m, r=4):
    """Appoggia i pixel m di `sopra` con contorno avorio e filo verde scuro (stile IMPACT)."""
    fr[IF.dilate(m, r + 1)] = IF.PAL[0]
    fr[IF.dilate(m, r)] = IF.IVORY
    fr[m] = sopra[m]


def fondo():
    """Piazza in verde IMPACT, con i raggi della ruota dietro al quadro."""
    fr = (R.verde(0) * .8).astype(np.uint8)
    cx, cy = 128, 400
    a, d = np.degrees(np.arctan2(YY - cy, XX - cx)), np.hypot(XX - cx, YY - cy)
    q = np.abs((a + 6) % 24 - 12)
    for largo, col, forza in ((7, R.VERDI[2], 1.), (3.6, R.VERDI[3], .8)):
        fr[np.clip((largo - q) / 1.2, 0, 1) * np.clip(1.25 - d / 480, 0, 1) * forza > BAYER] = col
    return fr


def copertina(chi):
    a = R.ARTISTI[chi]
    fr = fondo()
    if a["cognome"]:
        parola(fr, a["nome"], 92, 62, False)
        parola(fr, a["cognome"], 164, 62, True)
    else:
        parola(fr, a["nome"], 104, 104, True)
    # quadro
    q = R.quadro(chi, 1050)
    tela, m = np.zeros_like(fr), np.zeros((H, W), bool)
    h, w = q.shape[:2]
    x0, y0 = 116 - w // 2, 390 - h // 2
    tela[y0:y0 + h, x0:x0 + w] = q[..., :3]
    m[y0:y0 + h, x0:x0 + w] = q[..., 3] > 0
    contorno(fr, tela, m, 1)
    # Alex davanti al quadro, che lo presenta
    fig = SC.figura(1.42, 8, a.get("espressione", "capisci"), br=SC.INDICA, costume=a.get("costume", "pittore"))
    tela = np.zeros_like(fr)
    SC.posa_figura(tela, fig, 258, 540)
    m = np.zeros((H, W), bool)
    ys, xs = np.nonzero(fig[1])
    ys, xs = ys + 540 - fig[3], xs + 258 - fig[2]
    ok = (xs >= 0) & (xs < W) & (ys < H)
    m[ys[ok], xs[ok]] = True
    contorno(fr, tela, m)
    t = R.scritta("IN 1 MINUTE", 3)
    R.incolla(fr, t, 180 - t.shape[1] // 2, 548 - 6)
    f, y = "@8bititaly", H - 36
    w = HV.measure(f)
    HV.box(fr, (W - w) // 2 - 8, y - 4, (W + w) // 2 + 8, y + 13)
    HV.text(fr, f, (W - w) // 2, y)
    return fr


def main(chi=None):
    os.makedirs(OUT, exist_ok=True)
    fatte = []
    for c in [chi] if chi else R.ARTISTI:
        im = Image.fromarray(copertina(c)).resize((W * 3, H * 3), Image.NEAREST)
        im.save(f"{OUT}/{c}.png")
        fatte.append(im.resize((W, H), Image.BOX))
    if not chi:
        g = Image.new("RGB", (W * 5, H * -(-len(fatte) // 5)))
        for k, im in enumerate(fatte):
            g.paste(im, (k % 5 * W, k // 5 * H))
        g.save(f"{OUT}/foglio.png")


if __name__ == "__main__":
    main(*sys.argv[1:2])
