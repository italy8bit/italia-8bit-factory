"""Copertine di "The history of pizza" (15/12/2026): tutto disegnato in codice, stile IMPACT del video.

  9:16  1080x1920  Instagram Reels, TikTok, YouTube Shorts  -> output/storia_pizza/copertina_9x16.png
  16:9  1280x720   YouTube (miniatura classica)              -> output/storia_pizza/copertina_16x9.png

Giulio 15/12: il fotogramma IMPACT di 1:08 ("CANADA?!", Alex coi baffi su) + titolo "PIZZA'S STORY" ("PIZZA'S" in
rosso); nel 9:16 anche Spicchio piccolino. Contorno avorio. Ogni pezzo è disegnato sulla griglia nativa 360x640 e poi ingrandito nearest (pixel puliti).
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


T_COP = 68.0                     # Giulio 15/12: "utilizza questo frame al secondo 1:08" (IMPACT "CANADA?!")
TITOLO = [("PIZZA'S", "rosso"), ("STORY", "crema")]     # titolo: "PIZZA'S" in rosso


def fondo_3d():
    """Il fotogramma 3D (diner, Ontario) di 1:08, prima di personaggi e scritte: rendi() con disegna() sostituito."""
    cache = os.path.join(PS.TMP, f"copertina_{T_COP:.2f}.npy")
    if os.path.exists(cache):
        return np.load(cache)
    preso = {}
    vero = PS.disegna
    PS.disegna = lambda i, fin, ta, ts: preso.setdefault("fin", fin.copy())
    try:
        PS.rendi([int(round(T_COP * PS.FPS))], lambda i, img: None)
    finally:
        PS.disegna = vero
    np.save(cache, preso["fin"])
    return preso["fin"]


def cam_imp(t=T_COP):
    u = (t - PS.T_IMP[0]) / (PS.T_IMP[1] - PS.T_IMP[0])
    return SB.lerp_cam(*PS.IMPACT_CAM, PS.ease_out(u))


def scala_per(parti, larga, smax=4):
    return next(s for s in range(smax, 0, -1)
                if sum(AF.text_mask(x).shape[1] for x, _ in parti) * s + 6 * s * (len(parti) - 1) + 8 * s <= larga)


def riga_bianca(fr, testo, sc, cy):
    """Riga IMPACT con la faccia bianca (invece di crema): stessa estrusione verde scuro."""
    prima = fr.copy()
    PW.parola_impact(fr, [(testo, "crema")], sc, cy)
    cambiato = np.any(fr != prima, 2)
    for da, a in ((IF.PAL[4], (255, 255, 255)), ((0xEE, 0xE8, 0x8C), (0xDC, 0xDC, 0xD8))):
        m = cambiato & np.all(fr == np.array(da, np.uint8), 2)
        fr[m] = a


def verticale():
    """Giulio 15/12: il fotogramma di 1:08 senza "CANADA?!" e senza sottotitolo; titolo su due righe
    "PIZZA'S" (rosso) e "STORY" (bianco); Spicchio piccolino."""
    fin = fondo_3d()
    g = PW.verde(fin)
    fr = g.copy()
    cam = cam_imp()
    sp, msp = spicchio_fuori(cam, (0.72, 1.95, 0.25), 0.55)
    al, ma = alex_fuori(cam)
    metti(fr, sp, msp & ~IF.dilate(ma, 5))
    metti(fr, al, ma)
    r1 = [("PIZZA'S", "rosso")]
    sc = scala_per(r1, W - 16, 6)
    h = AF.text_mask("PIZZA'S").shape[0] * sc
    PW.parola_impact(fr, r1, sc, 118 + h // 2)
    riga_bianca(fr, "STORY", sc, 118 + h + 6 * sc // 2 + 8 + h // 2)
    SB.firma(fr)
    p = os.path.join(OUT, "copertina_9x16.png")
    Image.fromarray(fr).resize((W * 3, H * 3), Image.NEAREST).save(p)
    return p


def orizzontale():
    """640x360 nativi -> 1280x720. Fondo: lo stesso diner verde di 1:08 (ritaglio 320x180 ingrandito 2x);
    Alex a sinistra, titolo e CANADA?! a destra (Spicchio solo nel 9:16)."""
    g = PW.verde(fondo_3d())
    r0 = 230
    fr = np.repeat(np.repeat(g[r0:r0 + 180, 20:340], 2, 0), 2, 1).copy()
    cam = cam_imp()
    al, ma = alex_fuori(cam)
    y0, x0 = 225, -85                                        # righe 225-585 della tela verticale, spostate a sinistra
    tela = np.zeros((360, 640, 3), np.uint8)
    m_al = np.zeros((360, 640), bool)
    m_sp = np.zeros((360, 640), bool)
    for img, m, dst in ((al, ma, m_al),):
        a, b = max(0, -x0), W
        tela_r = tela[:, a + x0:b + x0]
        mm = m[y0:y0 + 360, a:b]
        tela_r[mm] = img[y0:y0 + 360, a:b][mm]
        dst[:, a + x0:b + x0] = mm
    m_sp &= ~IF.dilate(m_al, 5)
    for m in (m_sp, m_al):
        ring = IF.dilate(m, 4) & ~m
        edge = IF.dilate(m, 5) & ~IF.dilate(m, 4)
        fr[edge] = IF.PAL[0]
        fr[ring] = IF.IVORY
        fr[m] = tela[m]
    t = fondo()
    canada = [("CANADA", "crema"), ("?!", "rosso")]
    PW.parola_impact(t, TITOLO, scala_per(TITOLO, 352, 4), 112)
    PW.parola_impact(t, canada, scala_per(canada, 352, 4), 172)
    dm = np.abs(t.astype(int) - fondo().astype(int)).sum(2) > 0
    ys, xs = np.nonzero(dm)
    blocco, bm = t[ys.min():ys.max() + 1, xs.min():xs.max() + 1], dm[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    bh, bw = bm.shape
    cx, cy = 640 - bw - 14, (360 - bh) // 2 - 20
    fr[cy:cy + bh, cx:cx + bw][bm] = blocco[bm]
    p = os.path.join(OUT, "copertina_16x9.png")
    Image.fromarray(fr).resize((1280, 720), Image.NEAREST).save(p)
    return p


if __name__ == "__main__":
    print(verticale())                     # Giulio 15/12: "solo 9:16" (orizzontale() resta, non si usa)
