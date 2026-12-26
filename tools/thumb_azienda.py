"""Copertine 9:16 di "Come funziona un'azienda italiana", stile IMPACT come La freccia e Columbus (chieste da Andrei, 26/12/2026).

    python3 -m tools.thumb_azienda [1 2]     -> output/azienda/thumb_1_yacht.png, thumb_2_reato.png (1080x1920) + thumb_foglio.png

1 = Alex rema e tira lo yacht del capo; 2 = foto segnaletica: il reato di uscire alle 17:00.
Fondo verde, soggetto coi suoi colori e bordo avorio, "AZIENDA" crema + "ITALIANA" rossa, @8bititaly in basso.
Titoli dentro y 80-560 (griglia nativa): così restano interi anche nel ritaglio 3:4 del profilo Instagram.
"""
import math
import sys

import numpy as np
from PIL import Image

from characters import alex_anim as AA
from characters import alex_ufficio as AU
from characters import lupo_mani as M
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from tools import azienda_finale as G
from tools import impact_frame as IF
from tools import proof_azienda as PA
from tools.azienda import finale as F
from tools.thumb_columbus import parola
from tools.thumb_la_freccia import firma

W, H, OUT = PA.W, PA.H, "output/azienda"


def stacca(out, fr, m):
    """Il soggetto coi suoi colori, bordo avorio e filo scuro."""
    m = IF.fill_holes(m)
    out[m] = fr[m]
    out[IF.dilate(m, 5) & ~m] = IF.PAL[0]
    out[IF.dilate(m, 4) & ~m] = IF.IVORY
    return out


def titolo(out, y1, y2):
    parola(out, "AZIENDA", "crema", 3, 6, y1)
    parola(out, "ITALIANA", "rosso", 3, 6, y2)


def yacht():
    from engine.web3d import frames
    s = G.T["y3"]
    G.attiva(s)
    mo, t = PA.modulo("d1"), 26.93
    cam = PA.C((0.95, 2.45, 20.0), (0.05, 3.2, 11.0), 22)
    PA.camera = lambda idd, t, *_: cam
    def mondo(via):
        g = lambda f: (lambda t: [f(t)[0], f(t)[1] - 80, *f(t)[2:]]) if via else f
        b = lambda t: [F.Y.barca(t)[0] - (80 if via else 0), *F.Y.barca(t)[1:]]
        mo.valori = lambda idd: {"barca": b, "gommone": g(F.Y.gommone), "tesa": F.Y.tesa}
        return PA.mondo("d1")
    tt, prof = [(t, t % PA.P)], []
    for via in (True, False):
        spec, ws, bd = mondo(via)
        prof.append(PA.profondita(next(iter(frames(dict(ws, depthPass=True), tt)))))
    spec["_palette_v3"] = PA._pal()
    fin = PA.finish_frame(next(iter(frames(ws, tt))), spec, bd, t)
    fr = PA.personaggi(fin.copy(), prof[1], "d1", t, cam)
    PA.PROF = prof[1]
    prima = fr.copy()
    F.Y.alex_rema(fr, prof[1], t, cam, 811, dict(look=(0, 0.1), brow=(1, -2.4, 0), slant=-1.0, lid=0.35, ears=50, mouth="wavy"), 0)
    m = (prof[0] - prof[1] > 0.4) | np.any(fr != prima, -1)
    lab, sizes = IF.components(m)
    m = np.isin(lab, [k for k, n in sizes.items() if n > 250])
    out = IF.to_green(fin.astype(float)).astype(np.uint8)
    titolo(out, 108, 188)
    return stacca(out, fr, m)


def reato():
    im = np.array(Image.open(f"{G.VECCHI}/0000.png").convert("RGB"))
    out = np.zeros_like(im)
    yy, xx = np.mgrid[0:H, 0:W]
    out[:] = IF.PAL[2]                                        # muro della foto segnaletica: righe dell'altezza
    for k, y in enumerate(range(250, 600, 25)):
        out[(yy >= y) & (yy < y + (4 if k % 2 == 0 else 2))] = IF.PAL[1]
    v = np.hypot((xx - 180) / 260, (yy - 370) / 380) + 0.12 * IF.BAYER4[yy % 4, xx % 4]
    out[v > 0.98] = IF.PAL[1]
    out[(v > 1.16)] = IF.PAL[0]
    titolo(out, 108, 188)
    fr = out.copy()
    k, x, y = 2.35, 180, 632
    f = B.Fig(W, H, PA.SB.PAL)
    f.rgb[:] = fr
    f.alpha[:] = False
    sin_, des = M.Arm(8, 40, "pugno", front=True), M.Arm(8, 40, "pugno", front=True)
    e = dict(F.FACCE["ma che fai"], look=(0, 0.0))
    AU.draw(f, x, y, k, "davanti", set(), (sin_, des), posa=AA.posa("davanti", 40, k), expr=e)
    fr, m = f.rgb.copy(), f.alpha.copy()
    return out, fr, m, (x, y, k, sin_, des)


def cartello(fr, m, dati):
    x, y, k, a, b = dati
    wl, wr = M.chain(x, y, k, -1, a)[2], M.chain(x, y, k, 1, b)[2]
    yy, xx = np.mgrid[0:H, 0:W]
    pugni = np.zeros((H, W), bool)
    for q in (wl, wr):
        pugni |= (xx - q[0]) ** 2 + (yy - q[1]) ** 2 < (7.5 * k) ** 2
    pugni &= m
    y0 = int((wl[1] + wr[1]) / 2 - 4)
    x0, x1, y1 = 40, 320, y0 + 108
    for g, c in ((0, (26, 12, 20)), (4, (255, 246, 224)), (8, (30, 34, 48))):
        q = (xx >= x0 + g) & (xx < x1 - g) & (yy >= y0 + g) & (yy < y1 - g) & ~pugni
        fr[q] = c
        m |= q
    AF.draw(fr, 180, y0 + 15, "REATO: USCIRE ALLE", "cream", 1, "center")
    AF.draw(fr, 180, y0 + 36, "17:00", "gold", 3, "center")
    return fr, m


def main(a):
    fogli = []
    if not a or "1" in a:
        fogli.append(("1_yacht", yacht()))
    if not a or "2" in a:
        out, fr, m, d = reato()
        fr, m = cartello(fr, m, d)
        fogli.append(("2_reato", stacca(out, fr, m)))
    for n, im in fogli:
        firma(im)
        Image.fromarray(im).resize((W * 3, H * 3), Image.NEAREST).save(f"{OUT}/thumb_{n}.png")
    Image.fromarray(np.concatenate([np.pad(im, ((0, 0), (0, 6), (0, 0)), constant_values=20) for _, im in fogli], 1)).save(f"{OUT}/thumb_foglio.png")


if __name__ == "__main__":
    main(sys.argv[1:])
