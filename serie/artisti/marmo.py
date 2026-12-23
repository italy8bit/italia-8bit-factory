"""MARMO: sculture di carta a rilievo, blocco grezzo che si crepa e si rompe in schegge. Nato per Michelangelo.
- marmo(w, h) -> Rilievo chiaro; schegge(tex, colonne, righe) -> pezzi della stessa immagine, per farli volare via.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from serie.artisti import palco as P
from serie.artisti.luce import Rilievo
from serie.artisti.opere import curva
from serie.artisti.scene_caravaggio_a import _tubo as _tubo_piatto
from serie.artisti.scene_caravaggio_a import ellisse

M, M2, M3 = "#e6e8f4", "#d2d6e8", "#b4bcd6"                                  # marmo: luce, mezza luce, fondo
SEGNO = "#6c749a"


def _tubo(p, r):
    """Come il tubo di Caravaggio, ma con le punte tonde."""
    n = len(p)
    a, b, c, d = (np.array(p[k], float) for k in (0, 1, n - 2, n - 1))
    u, v = (a - b) / np.linalg.norm(a - b), (d - c) / np.linalg.norm(d - c)
    q = [tuple(a + u * r[0] * k) for k in (.96, .7)] + list(p) + [tuple(d + v * r[-1] * k) for k in (.7, .96)]
    return _tubo_piatto(q, [r[0] * .25, r[0] * .74, *r, r[-1] * .74, r[-1] * .25])


def tono(a):
    """Colora il marmo: ombre azzurre, luci avorio. Quello che è già colorato (muschio) resta com'è."""
    l = np.clip(a.mean(-1, keepdims=True) / 268, 0, 1) ** 1.12
    c = np.array((84, 92, 142)) * (1 - l) + np.array((255, 251, 242)) * l
    c = c * (.35 + .65 * np.clip(l * 2.2, 0, 1))
    verde = np.clip((a[..., 1:2] - a[..., 0:1] - 8) / 14, 0, 1)
    return c * (1 - verde) + a * verde


def marmo(w, h, luce=(-.62, -.52, .6)):
    return Rilievo(w, h, luce, ambiente=.4)


def bordo(r, sp=1.1):
    """Rilievo -> texture con il bordo di carta chiaro, come gli altri pop-up."""
    t = Image.fromarray(np.dstack([tono(r.lit), r.al * 255]).clip(0, 255).astype(np.uint8), "RGBA")
    m = t.getchannel("A").point(lambda v: 255 if v > 120 else 0)
    k = int(sp * P.S) * 2 + 1
    scuro, chiaro = m.filter(ImageFilter.MaxFilter(k + 4)), m.filter(ImageFilter.MaxFilter(k))
    out = Image.new("RGBA", t.size, (0, 0, 0, 0))
    out.paste((58, 40, 52, 255), (0, 0), scuro)
    out.paste((255, 252, 244, 255), (0, 0), chiaro)
    out.alpha_composite(t)
    return P.Tex(out, r.w, r.h)


DW, DH = 84, 204


def david():
    """Il David: disegno nostro, posa riconoscibile (peso su una gamba, mano grande, fionda sulla spalla)."""
    r = marmo(DW, DH)
    q = lambda pts, n=True: curva(pts, n)
    sod = lambda pts, c=M, g=2., f=1.5: r.pezzo(q(pts), c, g, f, ink=False)
    r.pezzo([(12, 184), (70, 184), (72, 202), (10, 202)], M2, 2, 3)                                     # basamento
    r.pezzo(q([(17, 185), (18, 164), (16, 148), (21, 134), (29, 132), (32, 150), (33, 185)]), M3, 4, 3.6,
            pieghe=lambda x, y: .35 * np.sin(x * 1.3 + .6 * np.sin(y * .3)))                             # tronco
    # gamba libera (a destra di chi guarda), poi quella che porta il peso
    r.pezzo(_tubo([(48, 98), (51.5, 118), (54, 137), (54.5, 152), (55, 174)], [11.5, 9.6, 6.6, 7.4, 3.9]), M, 6, 3.6, getta=2)
    r.pezzo(q([(51, 172), (59, 171), (66, 179), (68, 184.5), (52, 185)]), M, 2.4, 4)
    r.pezzo(_tubo([(35, 98), (34, 118), (32.6, 138), (32, 152), (32, 174)], [12, 10, 6.8, 7.8, 4]), M, 6, 3.6, getta=2)
    r.pezzo(q([(27.5, 172), (36, 171), (39, 179), (38.5, 185), (26, 185)]), M, 2.4, 4)
    for x, y in ((32.8, 137), (54, 136)):                                                               # ginocchia
        r.pezzo(ellisse(x, y, 4.4, 4.6), M, 2.6, 2.6, ink=False)
        r.linea(q([(x - 3.6, y + 4.4), (x, y + 6), (x + 3.6, y + 4.4)], False), SEGNO, .5, op=.7)
    for x0, d in ((28.6, 2.2), (59, 2)):                                                                # dita dei piedi
        for k in range(4):
            r.linea([(x0 + k * d, 181 + (k % 2) * .3), (x0 + k * d + .2, 184.4)], SEGNO, .5)
    r.linea(q([(40, 108), (39, 122), (37, 132)], False), SEGNO, .5, op=.5)
    # braccio disteso, con la mano grande
    r.pezzo(_tubo([(22.5, 51), (17.4, 66), (15, 82), (16, 96), (19, 109)], [7.8, 6.8, 5.2, 5.2, 3.3]), M, 5, 3.8, getta=2)
    r.pezzo(q([(16.4, 107), (22.5, 106), (26, 113), (25.6, 121), (21.6, 126), (17, 123), (15.4, 114)]), M, 3, 4, getta=1.4)
    for k in range(3):
        r.linea(q([(18.4 + k * 2.2, 115 + k * .3), (18.8 + k * 2.3, 120), (19.4 + k * 1.6, 124)], False), SEGNO, .6)
    r.linea(q([(12.8, 80), (15.4, 82.4), (18.4, 81)], False), SEGNO, .5, op=.6)
    r.pezzo(_tubo([(60, 51), (66.4, 63), (71, 77)], [7.6, 6.4, 4.8]), M, 5, 3.8, getta=1.6)
    # busto
    r.pezzo(q([(37, 43), (36, 30), (47, 29), (49, 42)]), M2, 4, 3.4)
    r.pezzo(q([(20, 50), (27, 42.5), (37, 40), (49, 40), (58, 43), (63, 51), (59, 64), (55, 78), (56, 92), (59, 103), (50, 109), (41, 112), (31, 108), (24, 101), (26, 88), (27, 77),
               (23, 64)]), M, 8, 3.4, getta=1.6)
    r.pezzo(q([(25, 52), (33, 47), (41, 49), (41, 59), (34, 63.5), (26, 60)]), M, 6, 1.7, ink=False)         # petto
    r.pezzo(q([(43, 49), (51, 46.5), (58, 51), (57, 59.5), (50, 63), (43, 59)]), M, 6, 1.7, ink=False)
    for x, y, a, b in ((37, 68, 4.4, 3.4), (46, 67.6, 4.4, 3.4), (37, 76, 4.3, 3.6), (46, 75.6, 4.3, 3.6), (37.4, 86, 4.2, 5), (46, 85.8, 4.2, 5)):
        r.pezzo(ellisse(x, y, a, b), M, 3, 1.1, ink=False)
    for s, x in ((-1, 29), (1, 53.6)):                                                                  # fianchi
        for k in range(3):
            r.linea(q([(x - s * 2.6, 64 + k * 4.4), (x + s * 1, 66 + k * 4.4)], False), SEGNO, .6, op=.5)
        r.linea(q([(41.5 + s * 14, 90), (41.5 + s * 11, 98), (41.5 + s * 3.5, 106)], False), SEGNO, .8, op=.75)
    r.linea([(41.6, 47), (41.6, 62)], SEGNO, .6, op=.6)
    r.pezzo(ellisse(41.6, 81.4, 1, 1.3), SEGNO, .4, .3, ink=False)
    r.linea(q([(33, 43.4), (38, 45.6), (41.5, 46.4), (46, 45), (51, 43)], False), SEGNO, .6, op=.7)      # clavicole
    # braccio piegato: la mano torna alla spalla con la fionda
    r.pezzo(_tubo([(71, 77), (70.4, 62), (64, 46)], [4.8, 5.2, 3.2]), M2, 4, 4, getta=1.8)
    r.pezzo(q([(66.4, 47), (60.6, 48.6), (56.6, 43), (57.4, 38), (62.6, 37), (66.8, 41)]), M, 2.6, 4.2, getta=1)
    for k in range(3):
        r.linea(q([(58 + k * 2.2, 38.6 - k * .2), (58.8 + k * 2.1, 41.4), (58.6 + k * 2.2, 44)], False), SEGNO, .55)
    r.pezzo(q([(56, 38.4), (62, 35), (66, 38), (60, 40), (53, 44), (49, 44)]), M3, 1.2, 4)                  # fionda
    # testa girata verso destra
    r.pezzo(ellisse(34.4, 24, 1.8, 3), M2, 1, 4)
    r.pezzo(q([(34, 19), (37.5, 12.4), (45, 11.6), (49.6, 16), (50, 23), (49, 29.4), (45.4, 34), (40, 33.6), (36, 29.4), (34.2, 24.6)]), M, 5, 3.8, getta=1.8)
    for x, w in ((42, 2.5), (48, 1.8)):                                                                 # occhi
        r.pezzo(q([(x - w, 21.7), (x, 20.4), (x + w, 21.7), (x, 22.9)]), M3, .7, 2, ink=False)
        r.pezzo(ellisse(x + .5, 21.6, .75, .95), "#5a6286", .3, .3, ink=False)
        r.linea(q([(x - w - .4, 19), (x, 17.7), (x + w + .2, 18.8)], False), SEGNO, .9)
    r.pezzo(q([(45, 19.4), (47, 19.4), (50.4, 25), (48.6, 26.6), (45.4, 26)]), M, 1.6, 4.6, getta=.7, ink=False)
    r.linea(q([(43.4, 29.8), (46, 29.2), (48.2, 29.7)], False), "#5a6286", .8)
    r.linea(q([(44.4, 31.6), (46.2, 32), (47.6, 31.5)], False), SEGNO, .5, op=.7)
    rr = np.random.default_rng(5)                                                                       # ricci
    ric = [(41.8 + 9.6 * math.cos(a) + rr.uniform(-.5, .5), 16.4 + 8.4 * math.sin(a), 2.9) for a in np.linspace(math.pi * .93, math.pi * 1.98, 11)]
    ric += [(41.4 + 6 * math.cos(a), 13.6 + 4.4 * math.sin(a), 2.7) for a in np.linspace(math.pi * 1.0, math.pi * 2.0, 7)] + [(33.4, 21, 2.3), (33.8, 27.4, 2)]
    for x, y, a in ric:
        r.pezzo(ellisse(x, y, a, a * .92), M2, 1.7, 4.4, getta=.5, ink=False)
        r.linea(q([(x - a * .4, y + a * .1), (x, y - a * .4), (x + a * .45, y + a * .1), (x, y + a * .4)], False), SEGNO, .4, op=.7)
    return r


def foglia():
    """Foglia di fico di carta."""
    c = P.Carta(26, 28)
    lobi = [(13, 7.6, 4, 6), (6.6, 10.6, 4.6, 3.8), (19.4, 10.6, 4.6, 3.8), (7.4, 17.4, 4, 3.4), (18.6, 17.4, 4, 3.4), (13, 15, 5.4, 6)]
    for g, col in ((.8, "#1c4a26"), (0, "#4a9a4a")):                             # cinque lobi tondi: una foglia di fico
        for x, y, a, b in lobi:
            c.ell(x, y, a + g, b + g, col, ink=None)
    for a in ((13, 3.6), (4, 9.6), (22, 9.6), (5.4, 18), (20.6, 18)):
        c.linea([(13, 20), ((13 + a[0]) / 2, (18 + a[1]) / 2), a], "#8ac87a", .6)
    c.linea([(13, 26), (13, 19)], "#1c4a26", 1.4)
    return c.fine(1)


BW, BH = 70, 196


def blocco():
    """Blocco grezzo, sbozzato male e lasciato alla pioggia."""
    r = marmo(BW, BH)
    g = np.random.default_rng(12)
    lato = lambda x, d: [(x + g.uniform(-2, 2) * d, y) for y in range(8, 190, 14)]
    pts = [(9, 5), (30, 2), (47, 6), (62, 3)] + [(p[0], p[1]) for p in lato(65, 1)] + [(66, 194), (4, 194)] + lato(5, 1)[::-1]
    r.pezzo(pts, "#c8ccd8", 3, 3.4, pieghe=lambda x, y: .5 * np.sin(x * .17 + 2.2 * np.sin(y * .071 + 1)) * np.sin(y * .13 + 1.4 * np.sin(x * .09)) + .045 * np.sin(x * 1.1 + 3 * np.sin(y * .23)) * np.sin(y * .9 + 2 * np.sin(x * .31)))
    for _ in range(15):                                                         # scheggiature vecchie
        x, y, a = g.uniform(12, 58), g.uniform(14, 180), g.uniform(3, 7)
        r.pezzo([(x + a * math.cos(k * 1.05 + g.uniform(-.3, .3)) * g.uniform(.6, 1), y + a * .8 * math.sin(k * 1.05)) for k in range(6)], ("#b4bacc", "#d6dae6")[_ % 2], 1.6, -2.4, ink=False)
    r.pezzo(curva([(27, 194), (30, 158), (35, 146), (40, 158), (43, 194)]), "#a8aec2", 3, -3, ink=False)  # un buco tra le gambe: ci avevano già provato
    for x in range(4, 66, 5):                                                    # muschio
        r.pezzo(curva([(x, 195), (x + 1, 186 + g.uniform(-5, 2)), (x + 5, 185), (x + 7, 195)]), "#7a9a58", 1.4, 3, ink=False)
    return r


def crepe(k):
    """Crepe sul blocco: k da 0 a 3, sempre di più."""
    c = P.Carta(BW, BH)
    vie = [[(38, 92), (33, 78), (40, 66), (34, 50), (39, 38)], [(38, 92), (46, 104), (42, 120), (50, 134)], [(38, 92), (24, 96), (17, 88), (7, 92)],
           [(38, 92), (50, 86), (56, 74), (65, 70)], [(39, 38), (30, 26), (33, 12), (28, 3)], [(39, 38), (50, 30), (55, 16), (62, 10)], [(50, 134), (44, 150), (49, 168), (45, 193)],
           [(42, 120), (28, 128), (22, 144), (6, 150)], [(34, 50), (20, 54), (6, 46)], [(50, 134), (60, 138), (66, 132)], [(22, 144), (26, 164), (18, 178), (20, 194)]]
    for v in vie[:(2, 5, 11)[k - 1]] if k else []:
        c.linea(v, "#3a3450", 2.2 if k == 3 else 1.6)
        if k == 3:
            c.linea(v, "#ffe28a", 1.)                                             # da dentro esce luce
    return c.piatta()


def schegge(t, col=4, righe=8, seme=4):
    """Taglia una texture in pezzi irregolari: [(Tex, cx, cy)] col centro in unità dall'alto a sinistra."""
    im = t if isinstance(t, Image.Image) else Image.fromarray(t.liv[0].clip(0, 255).astype(np.uint8), "RGBA")
    w, h = im.size
    g, out = np.random.default_rng(seme), []
    gx = np.linspace(0, w, col + 1)[None, :] + g.uniform(-.3, .3, (righe + 1, col + 1)) * w / col * (np.arange(col + 1) % col > 0)
    gy = np.linspace(0, h, righe + 1)[:, None] + g.uniform(-.3, .3, (righe + 1, col + 1)) * h / righe * (np.arange(righe + 1) % righe > 0)[:, None]
    for a in range(righe):
        for b in range(col):
            pts = [(gx[y, x], gy[y, x]) for y, x in ((a, b), (a, b + 1), (a + 1, b + 1), (a + 1, b))]
            m = Image.new("L", im.size, 0)
            ImageDraw.Draw(m).polygon(pts, fill=255)
            x0, y0, x1, y1 = [int(q) for q in (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts) + 1, max(p[1] for p in pts) + 1)]
            pz = im.copy()
            pz.putalpha(Image.fromarray(np.minimum(np.asarray(m), np.asarray(im.getchannel("A")))))
            pz = pz.crop((max(0, x0), max(0, y0), min(w, x1), min(h, y1)))
            out.append((P.Tex(pz, pz.width / P.S, pz.height / P.S), (x0 + x1) / 2 / P.S, (y0 + y1) / 2 / P.S))
    return out
