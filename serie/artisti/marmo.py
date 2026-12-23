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


PW, PH = 124, 112


def pieta():
    """La Pietà: disegno nostro, composizione a triangolo riconoscibile."""
    r = marmo(PW, PH, (-.6, -.55, .58))
    q = curva
    v = lambda f, a, k=.4: (lambda x, y: a * np.sin(x * f + k * np.sin(y * .17) * 3) * np.clip((y - 40) / 40, .15, 1))
    r.pezzo(q([(6, 104), (14, 97), (60, 94), (108, 97), (118, 104), (116, 111), (8, 111)]), M3, 3, 3)                       # roccia
    r.pezzo(q([(46, 44), (60, 38), (78, 42), (92, 62), (106, 84), (110, 101), (84, 104), (60, 102), (36, 104), (14, 101), (18, 84), (30, 62)]), M, 8, 3.2,
            pieghe=lambda x, y: 1.1 * np.sin((x - 62) * .42 * (1 + (y - 104) * -.006) + .9 * np.sin(y * .09)) * np.clip((y - 48) / 34, 0, 1))         # il grande manto
    r.pezzo(q([(48, 34), (60, 31), (73, 34), (79, 48), (76, 62), (47, 62), (43, 48)]), M2, 5, 3.4, pieghe=v(.95, .5))         # busto di Maria
    r.pezzo(q([(70, 33), (75, 36), (54, 60), (48, 57)]), M, 1.6, 4, getta=.8)                                                # la fascia, dove c'è la firma
    # velo e volto, chino verso il figlio
    r.pezzo(q([(59, 5), (70, 9), (74, 21), (74, 36), (66, 39), (60, 36), (50, 38), (47, 28), (48, 14)]), M2, 4, 3.8, getta=1.4, pieghe=lambda x, y: .28 * np.sin(x * .9 + y * .35))
    r.pezzo(q([(53, 16), (60, 13), (66, 17), (66, 26), (61, 33), (56, 32), (52, 25)]), M, 4, 3.6, getta=1)
    for x, w in ((56, 2.2), (62.4, 2.1)):
        r.linea(q([(x - w, 22.6), (x, 23.8), (x + w, 22.8)], False), SEGNO, .7)
        r.linea(q([(x - w, 19.8), (x, 18.8), (x + w, 19.8)], False), SEGNO, .5, op=.8)
    r.pezzo(q([(58.2, 20), (60, 20), (59.8, 26.6), (57.2, 26.4)]), M, 1, 4.4, ink=False)
    r.linea(q([(56.6, 29), (58.6, 29.5), (60.6, 29)], False), SEGNO, .6)
    # il figlio sulle ginocchia
    r.pezzo(_tubo([(70, 66), (86, 64), (94, 72)], [6.8, 5.8, 5]), M, 4, 3.6, getta=2)                                          # gambe
    r.pezzo(_tubo([(94, 72), (97, 84), (98, 95)], [5, 4.6, 2.8]), M, 3.6, 3.8, getta=1.4)
    r.pezzo(_tubo([(68, 69), (81, 71), (87, 79), (89, 92)], [6.6, 5.6, 4.8, 2.8]), M, 4, 3.8, getta=1.6)
    r.pezzo(q([(86, 90), (92, 91), (95, 97), (92, 100), (87, 98)]), M, 1.6, 4), r.pezzo(q([(96, 92), (101, 93), (104, 98), (101, 100.6), (96, 99)]), M, 1.6, 4)
    r.pezzo(q([(34, 51), (42, 49), (56, 55), (70, 60), (74, 68), (68, 75), (54, 73), (42, 69), (34, 62)]), M, 6, 3.4, getta=2.4)  # busto
    for k in range(4):
        r.linea(q([(46 + k * 3.6, 57 + k * 1.1), (48 + k * 3.6, 61 + k * 1.1), (47 + k * 3.6, 65 + k)], False), SEGNO, .45, op=.5)
    r.pezzo(q([(62, 58), (74, 60), (78, 68), (74, 77), (62, 76), (59, 67)]), M2, 3, 3.6, getta=1, pieghe=lambda x, y: .55 * np.sin(x * .9 - y * .9))       # panno
    r.pezzo(_tubo([(39, 57), (37, 72), (39, 84), (38, 91)], [4.8, 4.2, 3.4, 2.1]), M, 3.4, 4, getta=1.6)                       # braccio che cade
    r.pezzo(q([(36, 90), (40, 90), (42, 96), (40, 101), (36.4, 99), (35, 94)]), M, 1.6, 4)
    r.pezzo(_tubo([(34, 54), (31, 50)], [3.4, 3.2]), M, 2, 3.4)
    r.pezzo(q([(20, 45), (25, 39), (32, 41), (35, 47), (32, 53), (25, 54), (20, 51)]), M2, 2.6, 4, getta=1)                    # capelli
    r.pezzo(q([(23, 43), (29, 41.6), (33, 46), (31, 52), (26, 52.6), (22.4, 48.6)]), M, 3, 4)
    r.pezzo(q([(22, 49.4), (26, 50), (31, 51.6), (28.6, 55.6), (23.6, 54.6)]), M3, 1.6, 4)                                      # barba, naso, occhio chiuso
    r.pezzo(q([(23.4, 45.6), (25.4, 46.2), (24.4, 48.8), (21, 48)]), M, .8, 4, ink=False)
    r.linea(q([(26, 44.4), (27.6, 45.6), (29.6, 45)], False), SEGNO, .8), r.linea([(24.4, 50.4), (27, 51)], SEGNO, .6)
    # le mani di Maria: una regge, l'altra si apre
    r.pezzo(_tubo([(47, 42), (40, 50), (38, 57)], [5.4, 4.6, 3]), M2, 3, 3.8, getta=1)
    r.pezzo(q([(35, 54), (41, 54), (43, 60), (38, 62.4), (34.4, 59)]), M, 1.4, 4)
    r.pezzo(_tubo([(77, 44), (87, 54), (96, 55)], [5.6, 5, 3]), M2, 3, 3.8, getta=1.6, pieghe=lambda x, y: .12 * np.sin(x * .7 + y * .5))
    r.pezzo(q([(95, 52), (101, 50), (107, 52), (106, 55.6), (99, 58.4), (95, 57.4)]), M, 1.6, 4)
    for k in range(3):
        r.linea([(102 + k * .4, 52 + k * 1.5), (106.4 - k * .4, 52.6 + k * 1.2)], SEGNO, .4)
    return r


def incompiuta():
    """L'ultima statua: due figure che escono appena dal blocco ancora grezzo (omaggio alla Pietà Rondanini)."""
    r = marmo(76, 122)
    q = curva
    ruv = lambda x, y: .34 * np.sin(x * .55 + y * .35 + 2 * np.sin(y * .13)) * np.sin(y * .5 - x * .2)
    r.pezzo([(6, 104), (70, 102), (72, 121), (4, 121)], "#c2c6d4", 2, 3, pieghe=ruv)
    r.pezzo([(12, 16), (24, 7), (44, 9), (62, 4), (66, 30), (61, 52), (67, 78), (64, 106), (10, 107), (14, 80), (8, 52)], "#b4bacb", 4, 3, pieghe=ruv)       # il blocco
    r.pezzo(q([(30, 30), (46, 29), (56, 42), (56, 66), (50, 104), (26, 104), (24, 70), (22, 46)]), "#d4d8e4", 6, 3.2)                                       # chi regge
    r.pezzo(q([(38, 13), (45, 14), (48, 21), (46, 29), (40, 33), (34, 28), (33, 19)]), M, 3.6, 3.8, getta=1.4)
    r.pezzo(q([(31, 21), (33, 11), (42, 8), (50, 14), (50, 28), (47, 25), (46, 16), (38, 14), (34, 20)]), M3, 2, 3.8)
    r.pezzo(_tubo([(50, 44), (52, 56), (40, 62)], [4.6, 4, 3]), "#dfe2ec", 3, 3.4, getta=1)
    r.pezzo(q([(24, 48), (37, 45), (44, 54), (42, 72), (30, 78), (22, 66)]), M, 5, 3.4, getta=1.6)                                                          # chi è retto
    r.pezzo(q([(27, 33), (33, 34), (36, 41), (33, 48), (27, 48), (23, 41)]), M, 3.2, 3.8, getta=1.2)
    r.pezzo(q([(22, 41), (24, 32), (32, 30), (37, 36), (34, 38), (28, 36), (25, 43)]), M3, 1.8, 3.6)
    r.pezzo(_tubo([(24, 53), (19, 66), (22, 80)], [4.4, 3.8, 2.8]), M, 3, 3.4, getta=1)
    r.pezzo(_tubo([(38, 74), (43, 88), (37, 103)], [6, 5, 3.4]), M, 4, 3.6, getta=1), r.pezzo(_tubo([(29, 75), (32, 89), (27, 103)], [5.6, 4.6, 3.2]), M, 4, 3.6, getta=1)
    for x, y in ((38.4, 21), (43.6, 21.4), (27, 41), (31.4, 41.6)):
        r.linea([(x - 1.4, y), (x, y + .7), (x + 1.4, y + .1)], SEGNO, .6)
    for a, b in ((40.6, 24), (29, 44)):
        r.linea([(a, b - 2.4), (a + .4, b), (a - .6, b + .1)], SEGNO, .5), r.linea([(a - 1.6, b + 2.6), (a + 1.4, b + 2.6)], SEGNO, .55)
    g = np.random.default_rng(5)
    for k in range(34):                                                                                                         # segni di scalpello
        x, y = (g.uniform(11, 21) if k % 2 else g.uniform(56, 63)), g.uniform(18, 100)
        r.linea([(x, y), (x + 2.8, y + 3.2)], SEGNO, .6, op=.7)
    return r
