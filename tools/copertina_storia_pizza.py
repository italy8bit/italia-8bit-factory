"""Copertine di "The history of pizza" (15/12/2026): tutto disegnato in codice, stile IMPACT del video.

  9:16  1080x1920  Instagram Reels, TikTok, YouTube Shorts  -> output/storia_pizza/copertina_9x16.png
  16:9  1280x720   YouTube (miniatura classica)              -> output/storia_pizza/copertina_16x9.png

Fondo verde IMPACT, "PINEAPPLE PIZZA IS... CANADA?!", Alex coi baffi all'insù (scioccato) e Spicchio con l'ananas,
contorno avorio. Ogni pezzo è disegnato sulla griglia nativa 360x640 e poi ingrandito nearest (pixel puliti).
Uso: python3 -m tools.copertina_storia_pizza
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image

from characters import lupo_luce as LU
from characters import npc_base as NB
from characters import spicchio as SPI
from engine.gfx import arcade_font as AF
from tools import impact_frame as IF
from tools import proof_storia_pizza as PS
from tools import proof_who_is_alex as PW
from tools import storyboard_storia_pizza as SBP
from tools import storyboard_who_is_alex as SB

W, H = PS.W, PS.H
OUT = PS.OUT
RIGHE = [([("PINEAPPLE", "crema")], 3), ([("PIZZA IS...", "crema")], 3), ([("CANADA", "crema"), ("?!", "rosso")], 4)]


def fondo(alto=150, basso=60):
    """Verde IMPACT a gradini (dithering Bayer): più chiaro in alto."""
    lum = np.linspace(alto, basso, H)[:, None, None] * np.ones((1, W, 3))
    return PW.verde(lum)


def scritte(fr, y0, larga):
    """Le tre righe in stile IMPACT, una sotto l'altra; scala automatica perché stiano in `larga` px."""
    y = y0
    for parti, smax in RIGHE:
        sc = next(s for s in range(smax, 0, -1)
                  if sum(AF.text_mask(x).shape[1] for x, _ in parti) * s + 6 * s * (len(parti) - 1) + 8 * s <= larga)
        h = AF.text_mask(parti[0][0]).shape[0] * sc
        PW.parola_impact(fr, parti, sc, y + h // 2)
        y += h + 4 * sc + 6


def alex_fuori(cam):
    """Alex scioccato (baffi su, braccia aperte) e la sua maschera."""
    opz = {"braccio sinistro": PS.TA, "braccio destro": PS.TA}
    out, m = PS.alex(np.zeros((H, W, 3), np.uint8), (0.0, 0, 0.0), cam, "giorno", 0.0, 0, "davanti", "ma che fai",
                     opz, 0, scala=1.0, maschera=True, baffi_su=1.0)
    m = m > 0
    ys, xs = np.nonzero(m)                                 # tiene solo il pezzo attaccato al corpo (niente briciole)
    tiene = np.zeros_like(m)
    c = len(ys) // 2
    tiene[ys[c], xs[c]] = True
    while True:
        nuovo = IF.dilate(tiene, 1) & m
        if nuovo.sum() == tiene.sum():
            break
        tiene = nuovo
    return out, tiene


def spicchio_fuori(cam, punto, scala):
    """Spicchio con l'ananas e la sua maschera (alpha del disegno)."""
    sx, sy, pxm = SB.proietta(cam, punto)
    k = SBP.SPICCHIO_M * pxm / SPI.H_TOT * scala
    F = NB.Fig(W, H)
    SPI.draw(F, int(round(sx)), int(round(sy)), k, pose="provoca", expr="furba", ananas=True, vista="34specchio")
    return LU.grade(F.rgb, F.alpha, "giorno"), F.alpha > 0.5


def metti(fr, img, m):
    ring = IF.dilate(m, 4) & ~m
    edge = IF.dilate(m, 5) & ~IF.dilate(m, 4)
    fr[edge] = IF.PAL[0]
    fr[ring] = IF.IVORY
    fr[m] = img[m]


def personaggi(fr, cam, punto_sp, scala_sp):
    sp, msp = spicchio_fuori(cam, punto_sp, scala_sp)
    al, ma = alex_fuori(cam)
    metti(fr, sp, msp & ~ma)
    metti(fr, al, ma)


def verticale():
    fr = fondo()
    scritte(fr, 100, W - 16)
    cam = {"eye": [0.0, 1.3, 3.9], "target": [0.0, 1.95, 0.0], "mm": 30}
    personaggi(fr, cam, (0.52, 1.5, 0.5), 1.2)
    SB.firma(fr)
    p = os.path.join(OUT, "copertina_9x16.png")
    Image.fromarray(fr).resize((W * 3, H * 3), Image.NEAREST).save(p)
    return p


def orizzontale():
    """640x360 nativi -> 1280x720: personaggi a sinistra, scritte a destra (tele 360x640 ritagliate)."""
    g1 = fondo(150, 70)
    fr = np.concatenate([g1, g1], 1)[140:500, :640].copy()               # Bayer periodico: nessuna cucitura
    tela = fondo()
    cam = {"eye": [0.0, 1.2, 4.2], "target": [0.0, 1.35, 0.0], "mm": 30}
    personaggi(tela, cam, (0.62, 1.05, 0.5), 1.25)
    diff = np.abs(tela.astype(int) - fondo().astype(int)).sum(2) > 0
    pezzo = slice(140, 500)
    sx = slice(10, 10 + W)
    fr[:, sx][diff[pezzo]] = tela[pezzo][diff[pezzo]]
    t = fondo()
    scritte(t, 40, 300)
    dm = np.abs(t.astype(int) - fondo().astype(int)).sum(2) > 0
    ys, xs = np.nonzero(dm)
    blocco, bm = t[ys.min():ys.max() + 1, xs.min():xs.max() + 1], dm[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    bh, bw = bm.shape
    cx, cy = 640 - bw - 18, (360 - bh) // 2
    fr[cy:cy + bh, cx:cx + bw][bm] = blocco[bm]
    p = os.path.join(OUT, "copertina_16x9.png")
    Image.fromarray(fr).resize((1280, 720), Image.NEAREST).save(p)
    return p


if __name__ == "__main__":
    print(verticale())
    print(orizzontale())
