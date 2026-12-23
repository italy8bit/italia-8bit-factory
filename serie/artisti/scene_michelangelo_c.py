"""Michelangelo, scene 6 (volta della Sistina), 7 (Creazione di Adamo e torcicollo), 8 (ultimi anni) e 9 (saluto)."""
import math

import numpy as np
from PIL import Image, ImageFilter

from serie.artisti import palco as P
from serie.artisti.marmo import blocco, bordo, foglia, incompiuta, schegge
from serie.artisti.opere import S as OS
from serie.artisti.opere import _tela, curva, opera
from serie.artisti.scena import (APERTA, INDICA, INK, LANCIO, LEGNO, ORO, PALMO, RIPOSO, ROSSO, braccia, cartellino, fumo, macchia)
from serie.artisti.scene_caravaggio_c import roma
from serie.artisti.scene_leonardo_c import Saluto as SalutoBase
from serie.artisti.scene_michelangelo_a import Chiara, attrezzi, fondale, raggiera
from serie.artisti.scene_michelangelo_b import CIELO, foglio, pennello


def papa():
    """Giulio II, visto come figurina: mantellina rossa, berretto, barba bianca."""
    c = P.Carta(38, 64)
    c.poli(curva([(9, 34), (19, 30), (29, 34), (32, 62), (6, 62)]), "#f4f0e6")
    c.poli(curva([(8, 32), (19, 25), (30, 32), (32, 46), (19, 50), (6, 46)]), "#c02c34")
    c.ell(19, 17, 7, 8.4, "#e8b088")
    c.poli(curva([(11.6, 18), (14, 22), (19, 23), (24, 22), (26.4, 18), (26, 29), (19, 37), (12, 29)]), "#f6f4f0")
    c.poli(curva([(10.8, 13), (12, 5), (26, 5), (27.2, 13), (19, 11.4)]), "#c02c34"), c.linea(curva([(11, 13), (19, 11.4), (27, 13)], False), "#f6f4f0", 1.8)
    for x in (16, 22):
        c.ell(x, 17.4, .9, 1.1, INK, ink=None), c.linea([(x - 1.8, 14.8 + (x > 19) * .0), (x + 1.8, 15)], "#d8d4cc", 1)
    c.linea([(19, 17), (20.2, 20.4), (18.2, 20.6)], "#9a5a38", .6), c.linea([(16.6, 24.6), (21.4, 24.6)], INK, .7)
    c.linea([(19, 37), (19, 43)], ORO, 1), c.linea([(17, 39.4), (21, 39.4)], ORO, 1)
    return c.fine(.9)


def stelle(w=65, h=150, seme=1):
    """Il soffitto com'era prima: blu con le stelle d'oro."""
    c = P.Carta(w, h)
    c.rett(0, 0, w, h, "#2450a0", sp=1)
    for j in range(11):
        for k in range(5):
            x, y = 8 + k * 13 + (j % 2) * 5, 8 + j * 13.6
            if x < w - 3:
                c.poli([(x + (2.6 if q % 2 == 0 else 1.0) * math.sin(q * math.pi / 5), y - (2.6 if q % 2 == 0 else 1.0) * math.cos(q * math.pi / 5)) for q in range(10)], "#ffd860", ink=None)
    return c.fine(1)


def _seduto(c, x, y, col, manto, verso):
    """Una grande figura seduta sul suo trono."""
    c.rett(x - 9, y - 13, x + 9, y + 12, "#efe6d6", sp=.6), c.rett(x - 7, y - 11, x + 7, y + 9, "#c4b498", ink=None)
    c.poli(curva([(x - 4, y - 5), (x + 4, y - 5), (x + 7, y + 2), (x + 6, y + 11), (x - 6, y + 11), (x - 7, y + 2)]), col, sp=.6)
    c.poli(curva([(x - 6 * verso, y - 3), (x + 1 * verso, y + 1), (x + 5 * verso, y + 8), (x - 4 * verso, y + 9)]), manto, sp=.5)
    c.ell(x + verso, y - 8, 2.7, 3.2, "#e0a872", sp=.6), c.poli(curva([(x + verso - 3, y - 8), (x + verso, y - 12), (x + verso + 3, y - 9), (x + verso, y - 10)]), "#6a3a20", ink=None)
    c.rett(x + verso * 4 - 2.4, y - 2, x + verso * 4 + 2.4, y + 2, "#fbf4e0", sp=.5)


def volta():
    """La volta dipinta: disegno nostro, con la struttura vera (riquadri al centro, figure sedute ai lati)."""
    w, h = 130, 150
    c = P.Carta(w, h)
    c.rett(0, 0, w, h, "#e6d8bc", sp=1)
    for l in (-1, 1):                                                        # vele triangolari sul bordo
        for k in range(4):
            y, x0 = 19 + k * 37, 65 + l * 64
            c.poli([(x0, y - 15), (x0 - l * 19, y), (x0, y + 15)], "#3a7ab8", sp=.7)
            c.ell(x0 - l * 6, y + 1, 3.2, 5.4, ("#d86a4a", "#e0a040")[k % 2], sp=.5), c.ell(x0 - l * 6, y - 5.4, 2, 2.3, "#e0a872", sp=.5)
    colori = (("#e08a3a", "#4a9a5a"), ("#4a8ac8", "#e0b040"), ("#5aa870", "#d8604a"), ("#d86a7a", "#5a7ac0"))
    for l in (-1, 1):
        for k in range(4):
            _seduto(c, 65 + l * 37, 19 + k * 37, *colori[(k + (l > 0) * 2) % 4], -l)
    y = 5
    for k, q in enumerate((19, 34, 19, 34, 19)):
        r = 21 if k % 2 else 15
        c.rett(65 - r - 2, y - 1.6, 65 + r + 2, y + q + 1.6, "#f8f0de", sp=.7), c.rett(65 - r, y, 65 + r, y + q, "#a8ccdc", sp=.6)
        m = y + q / 2
        if k == 0:                                                            # la luce e il buio
            c.poli([(65 - r, y), (65 + 3, y), (65 - 6, y + q), (65 - r, y + q)], "#4a5470", ink=None), c.poli(curva([(58, m + 5), (64, m - 6), (73, m - 2), (70, m + 6)]), "#d88aa0", sp=.5)
            c.ell(65, m - 5, 2.4, 2.8, "#e0a872", sp=.5)
        elif k == 1:                                                          # sole e luna
            c.ell(66, m - 1, 9, 9, "#ffc040", sp=.6), c.ell(49.6, m + 6, 4.4, 4.4, "#d8e0e8", sp=.5)
            c.poli(curva([(71, m - 7), (81, m - 3), (84, m + 9), (74, m + 6)]), "#d87a94", sp=.6), c.ell(74, m - 8, 2.8, 3.2, "#e0a872", sp=.5), c.linea([(73, m - 3), (63, m - 1)], "#e0a872", 2.4)
        elif k == 3:                                                          # la Creazione di Adamo, la stessa della ruota
            f = P.S * c.q
            im = Image.fromarray(opera("creazione", 420, 630)).crop((0, 152, 420, 492)).convert("RGBA").resize((int(2 * r * f), int(q * f)), Image.BICUBIC)
            c.im.paste(im, (int((65 - r) * f), int(y * f)))
            c.linea([(65 - r, y), (65 + r, y), (65 + r, y + q), (65 - r, y + q), (65 - r, y)], INK, .6)
        elif k == 2:                                                          # la terra e le acque
            c.rett(65 - r, m + 3, 65 + r, y + q, "#3a7ab0", ink=None), c.poli(curva([(56, m + 1), (64, m - 6), (75, m - 3), (72, m + 4), (60, m + 5)]), "#c86a88", sp=.5), c.ell(58, m - 3, 2.4, 2.8, "#e0a872", sp=.5)
        else:                                                                 # l'arca nel diluvio
            c.rett(65 - r, m + 3, 65 + r, y + q, "#4a90b0", ink=None), c.poli([(55, m), (75, m), (72, m + 6), (58, m + 6)], "#8a5a34", sp=.6), c.poli([(59, m), (59, m - 4), (65, m - 7), (71, m - 4), (71, m)], "#c89058", sp=.5)
        y += q + 4
    return c.fine(1.1)


def cappella():
    """La parete di fondo, con le finestre ad arco."""
    c = P.Carta(300, 230)
    c.rett(0, 0, 300, 230, "#f0dfba", ink=None)
    for k in range(9):
        x = 6 + k * 34
        c.poli([(x, 150)] + [(x + 11 + 11 * math.cos(a), 100 - 13 * math.sin(a)) for a in np.linspace(math.pi, 0, 14)] + [(x + 22, 150)], "#5aa4e0", sp=1)
        c.linea([(x + 11, 88), (x + 11, 150)], "#f8ecd0", 1), c.linea([(x, 122), (x + 22, 122)], "#f8ecd0", 1)
        c.rett(x + 25, 60, x + 31, 230, "#e0c48c", sp=.6)
    c.rett(0, 158, 300, 166, "#d8a850", sp=.8)
    for k in range(13):                                                       # drappi dipinti
        x = k * 24 - 4
        c.poli(curva([(x, 168), (x + 24, 168), (x + 22, 214), (x + 12, 222), (x + 2, 214)]), ("#c84a4a", "#d8a040")[k % 2], sp=.7)
    return c.fine(1.4)


def ponteggio():
    c = P.Carta(116, 34)
    for x in (10, 58, 106):
        c.linea([(x, 4), (x, 33)], LEGNO, 3.4)
    for a, b in ((10, 58), (58, 106)):
        c.linea([(a, 31), (b, 9)], LEGNO, 2), c.linea([(a, 9), (b, 31)], LEGNO, 2)
    c.rett(2, 2, 114, 8, "#c89058", sp=.8)
    for x in range(14, 114, 14):
        c.linea([(x, 2.6), (x, 7.4)], "#8a5a30", .6)
    return c.fine(.9)


class Sistina(Chiara):
    n, T0, DUR = "michelangelo6", 37., 9.
    X2, APRE, ZS = 330, 7.12, 27
    CAMERA = [(0, 0, 0, 220, 14, 4, 34), (1.5, 0, 0, 206, 13, 1, 36), (1.95, 0, 0, 212, 11, 0, 46), (2.5, 330, 0, 272, 8, 5, 82), (3.6, 330, 0, 256, 8, 2, 80), (4.3, 330, 0, 190, 9, 0, 58), (5.5, 330, 0, 180, 9, -2, 57),
              (6.1, 330, 0, 250, 8, 0, 80), (7.1, 330, 0, 236, 8, 0, 82), (7.45, 330, 0, 292, 7, 0, 90), (9, 330, 0, 268, 6, 2, 92)]
    EFFETTI = [("whoosh", 0, .6), ("pop", .45, 1), ("pop", 1.5, 1), ("swish", 1.7, .5), ("whoosh", 2.1, .8), ("ping", 2.7, .7), ("pop", 3.1, .7), ("dundun", 3.75, .6), ("pop", 4.65, 1), ("whoosh", 5.6, .5),
               ("tick", 5.9, 1), ("tick", 6.03, 1), ("tick", 6.16, 1), ("tick", 6.29, 1), ("ping", 6.42, .9), ("riser", 6.0, .5), ("boom", 7.12, .9), ("choir", 7.15, 1), ("sparkle", 7.3, .9)]
    PALETTE = (.8, 1.8, 2.9, 4.8, 6.2, 7.3, 7.8, 8.6)
    trema = (7.16,)

    def cose(self):
        C = dict(tavolo=P.legno(1300, 900), f1=foglio(260, 190, 41).piatta(), f2=foglio(270, 190, 42).piatta(), palazzo=fondale(330, 216, seme=12).fine(1.4), papa=papa(), cappella=cappella(), ponte=ponteggio(),
                 volta=volta(), st0=stelle(), st1=stelle(), raggi=raggiera(), macchia=macchia(), pennello=pennello(),
                 ordine=cartellino(["PAINT", "THE CEILING"], 92, 32, ROSSO, 1.0), wrong=cartellino(["WRONG GUY."], 74, 20, INK, .98))
        for k in range(5):
            C[f"anno{k}"] = cartellino([str(1508 + k)], 62, 24, INK if k < 4 else ROSSO, 1.6)
        return C

    def scenario(self, t, C, fr, cam):
        fr[:] = CIELO
        P.piano(fr, cam, C["tavolo"], 160, 100)
        if t < 2.6:
            P.popup(fr, cam, C["palazzo"], 0, -60, 1, 1, piega=88, ombra=False)
            P.piano(fr, cam, C["f1"], 0, 30)
            P.popup(fr, cam, C["papa"], 24, 0, P.molla((t - .4) / .35), 1.05, piega=84)
            P.popup(fr, cam, C["ordine"], 6, -8, P.molla((t - 1.45) / .3), .84, piega=86, z=72, ombra=False)
            P.piano(fr, cam, C["macchia"], -30, 26, .9, z=.4)
        if t > 1.9:
            x = self.X2
            P.popup(fr, cam, C["cappella"], x, -72, 1, 1.15, piega=89, ombra=False)
            P.piano(fr, cam, C["f2"], x, 30)
            zv, yv = 60, -44
            a = P.liscio((t - self.APRE) / .5) * math.radians(118)
            if a > 0:
                P.popup(fr, cam, C["raggi"], x, yv - 16, 1, .3 + .8 * P.liscio((t - self.APRE) / .4), piega=89, z=40, ombra=False)
                P.popup(fr, cam, C["volta"], x, yv, 1, 1 + .06 * math.sin(min(1, (t - self.APRE) / .5) * math.pi), piega=89, z=zv, ombra=False)
            w = 65
            if a < math.radians(117):                                         # le due ante di stelle si spalancano verso chi guarda
                for l in (-1, 1):
                    hx, hy = x + l * w, yv + 2
                    p = np.array([hx - l * w * math.cos(a), hy + w * math.sin(a), zv + 150.])
                    h = np.array([hx, hy, zv + 150.])
                    O, U = (h, p - h) if l < 0 else (p, h - p)
                    P.quad(fr, cam, C["st0"], O, U, np.array([0, 0, -150.]))
            P.popup(fr, cam, C["ponte"], x, -6, P.molla((t - 2.35) / .4), .84, piega=88)
            if 5.75 < t < 7.6:
                k = int(np.clip((t - 5.9) / .13, 0, 4))
                giu = 1 - P.liscio((t - 7.05) / .15)
                P.popup(fr, cam, C[f"anno{k}"], x - 33, 0, P.molla((t - 5.75) / .3) * giu, .6 + (.1 * math.exp(-(t - 6.42) * 8) if k == 4 else 0), piega=88, z=self.ZS, ombra=False)

    def davanti(self, t, C, fr, cam):
        if 4.6 < t < 5.75:
            P.popup(fr, cam, C["wrong"], self.X2 + 27, 2, 1, .01 + .6 * P.molla((t - 4.62) / .3), piega=88, z=self.ZS + 24, ombra=False)
        elif 5.8 < t < 7.05:
            w = 2 * math.sin(t * 16)
            P.popup(fr, cam, C["pennello"], self.X2 + 12 + w, 2, 1, .62, piega=88, z=self.ZS + 14 + abs(w), ombra=False)
        else:
            return False

    def lupo(self, t):
        if t < 2.25:
            return dict(px=-30, py=26, alto=42, ex="sicuro" if t < 1.5 else "sorpreso", br=RIPOSO, costume="scultore")
        if t < 2.6:
            return None
        ex = "sicuro" if t < 3.7 else "preoccupato" if t < 4.7 else "ma che fai" if t < 5.7 else "determinato" if t < 7.1 else "sorpreso" if t < 7.9 else "capisci"
        br = RIPOSO if t < 4.6 else APERTA if t < 5.75 else LANCIO if t < 7.1 else APERTA
        return dict(px=self.X2 - 2, py=0, z=self.ZS, alto=max(2, 38 * P.molla((t - 2.6) / .3)), ex=ex, br=br, costume="scultore", collo=-7 if t > 5.8 else 0)


# =========================================================================================== scena 7
def mani():
    """Le due mani della Creazione ritagliate dal quadro della ruota: (Adamo, Dio) con il posto in unità del quadro."""
    a = _tela("creazione").astype(int)
    m = Image.fromarray((((a.max(-1) - a.min(-1)) > 47) * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    out = []
    for x0, y0, x1, y1 in ((0, 74, 50, 134), (50, 26, 100, 86)):
        c = P.Carta(x1 - x0 + 6, y1 - y0 + 6)
        f = int(P.S * c.q)
        q = Image.fromarray(np.dstack([a.astype(np.uint8), np.asarray(m)]), "RGBA").crop((x0 * OS, y0 * OS, x1 * OS, y1 * OS)).resize(((x1 - x0) * f, (y1 - y0) * f), Image.BICUBIC)
        c.im.paste(q, (3 * f, 3 * f))
        out.append((c.fine(1.1), (x0 + x1) / 2, y1 + 3))
    return out


def intonaco():
    """L'affresco vuoto: cielo, terra e crepe."""
    c = P.Carta(150, 156)
    c.rett(0, 0, 150, 156, "#c89a3c", sp=1.2), c.rett(4, 4, 146, 152, "#f6e0a0", ink=None), c.rett(7, 7, 143, 149, "#8cc0e0", sp=1)
    for k, col in enumerate(("#a4d0e8", "#bcdcec", "#d4e6ea")):
        c.poli([(7.6, 148.4), (7.6, 40 + k * 22)] + [(x, 40 + k * 22 + 5 * math.sin(x * .06 + k)) for x in range(8, 143, 5)] + [(142.4, 148.4)], col, ink=None)
    c.poli(curva([(8, 148), (8, 118), (34, 112), (62, 128), (96, 140), (110, 148)]), "#7aa860", ink=None), c.poli(curva([(8, 148), (8, 130), (30, 126), (60, 142), (70, 148)]), "#4a8a58", ink=None)
    for q in ([(30, 8), (36, 24), (30, 36), (44, 48)], [(36, 24), (50, 28)], [(120, 148), (114, 130), (124, 118), (118, 104)], [(114, 130), (100, 126)]):
        c.linea(q, "#7c98a4", .8)
    return c.fine(1.2)


def scintilla(k):
    c = P.Carta(40, 40)
    for r, col in ((18, "#ffd860"), (10, "#fffbe0")):
        c.poli([(20 + (r if q % 2 == 0 else r * .3) * math.cos(q * math.pi / 8 + k * .2), 20 + (r if q % 2 == 0 else r * .3) * math.sin(q * math.pi / 8 + k * .2)) for q in range(16)], col, ink=None)
    return c.piatta()


def poesia():
    """La poesia sul mal di collo, con lo schizzo a margine (nel foglio vero c'è un omino che dipinge in piedi). Niente versi inventati."""
    c = P.Carta(74, 92)
    c.rett(4, 5, 70, 88, "#fbf2d8", sp=.8)
    for y in (5, 88):
        c.rett(1, y - 3.4, 73, y + 3.4, "#e6cc94", sp=.8)
    c.titolo("MY NECK:", 37, 13, 1.15, ROSSO, True), c.titolo("A POEM", 37, 25, .95, INK, True)
    g = np.random.default_rng(4)
    for k in range(9):
        y, x1 = 41 + k * 4.8, 40 + g.uniform(-4, 3)
        c.linea([(x, y + .9 * math.sin(x * 1.5 + k) * (.6 + .4 * math.sin(x * .7))) for x in np.arange(9, x1, .7)], "#5a4030", .8)
    o = "#5a4030"
    c.rett(46, 38, 68, 41, "#d8b878", sp=.5)                                   # soffitto
    c.linea(curva([(55, 80), (56, 70), (54, 60)], False), o, 1.4), c.linea([(55, 70), (60, 80)], o, 1.2), c.linea([(56, 70), (52, 80)], o, 1.2)
    c.linea(curva([(54, 60), (58, 53), (62, 43)], False), o, 1.2), c.ell(51.6, 55, 3.4, 3, "#e8c090", ink=o, sp=.7), c.linea([(50.6, 52.4), (50, 50.6)], o, .8)
    return c.fine(.9)


def fulmine():
    c = P.Carta(14, 20)
    c.poli([(8, 1.5), (2, 11), (6.4, 11), (4.4, 18.5), (12, 8), (7.6, 8), (10.6, 1.5)], "#ffd040", sp=.8)
    return c.fine(.6)


class Adamo(Chiara):
    n, T0, DUR = "michelangelo7", 46., 7.
    X2, TOCCA = 330, 2.42
    CAMERA = [(0, 0, 0, 268, 8, 4, 74), (1.5, 0, 0, 250, 8, 1, 74), (2.4, 0, 0, 226, 8, 0, 63), (3.0, 0, 0, 222, 8, 0, 63), (3.5, 330, 0, 200, 13, 4, 42), (4.9, 330, 0, 184, 13, 0, 42), (5.4, 338, 0, 222, 13, -2, 46),
              (7, 338, 0, 208, 13, -4, 46)]
    EFFETTI = [("whoosh", 0, .6), ("swish", .2, .6), ("swish", 1.4, .5), ("sparkle", TOCCA, 1), ("ping", TOCCA + .02, 1), ("whoosh", 3.05, .7), ("clink", 3.6, .8), ("click", 3.62, 1.3), ("pop", 3.66, .9), ("sadviolin", 4.2, .5),
               ("pop", 5.1, 1), ("swish", 5.15, .6), ("click", 6.3, 1)]
    PALETTE = (.5, 1.6, 2.6, 3.8, 4.6, 5.8, 6.6)
    trema = (3.64,)

    def cose(self):
        (ad, *pa), (di, *pd) = mani()
        self.pa, self.pd = pa, pd
        C = dict(tavolo=P.legno(1300, 900), f1=foglio(260, 190, 51).piatta(), f2=foglio(270, 190, 52).piatta(), cappella=cappella(), affresco=intonaco(), adamo=ad, dio=di, ponte=ponteggio(), poesia=poesia(), fulmine=fulmine(),
                 crac=cartellino(["CRACK!"], 62, 24, ROSSO, 1.35), macchia=macchia())
        C.update({f"sc{k}": scintilla(k) for k in range(2)})
        return C

    def _mano(self, fr, cam, tex, posto, dx, y):
        s = 1.24
        P.popup(fr, cam, tex, (posto[0] - 50) * s + dx, y, 1, s, piega=90, z=98 + (75.5 - posto[1]) * s, ombra=False)

    def scenario(self, t, C, fr, cam):
        fr[:] = CIELO
        P.piano(fr, cam, C["tavolo"], 160, 100)
        P.popup(fr, cam, C["cappella"], 0 if t < 3.25 else 330, -72, 1, 1.15, piega=89, ombra=False)
        if t < 3.6:
            P.piano(fr, cam, C["f1"], 0, 30)
            P.popup(fr, cam, C["affresco"], 0, -30, 1, 1, piega=90, z=22, ombra=False)
            a = 72 * (1 - P.liscio((t - .1) / 1.2)) + 9 * (1 - P.liscio((t - 1.4) / .95))
            tr = .5 * math.sin(t * 22) * (1.6 < t < self.TOCCA)                 # le dita tremano prima di sfiorarsi
            self._mano(fr, cam, C["adamo"], self.pa, -a - tr, -22), self._mano(fr, cam, C["dio"], self.pd, a, -18)
            u = t - self.TOCCA
            if u > 0:
                P.popup(fr, cam, C[f"sc{int(t * 12) % 2}"], 0, -14, 1, .01 + .55 * P.molla(u / .2) + .06 * math.sin(t * 20), piega=90, z=98 - 40 * (.275 + .03 * math.sin(t * 20)), ombra=False)
            P.piano(fr, cam, C["macchia"], 2, 2, .9, z=.4)
        if t > 2.9:
            x = self.X2
            P.piano(fr, cam, C["f2"], x, 30)
            P.popup(fr, cam, C["ponte"], x, -34, 1, 1, piega=88)
            P.popup(fr, cam, C["poesia"], x + 32, 4, P.molla((t - 5.05) / .4), .92, piega=84)
            P.piano(fr, cam, C["macchia"], x - 6 - 16 * self.sp(t), 26, 1.1, z=.4)

    def sp(self, t):
        return P.liscio((t - 4.85) / .3)

    def davanti(self, t, C, fr, cam):
        if not 3.6 < t < 5.1:
            return False
        P.popup(fr, cam, C["crac"], self.X2 + 25, 14, 1, .01 + .72 * P.molla((t - 3.62) / .25) * (1 - P.liscio((t - 4.95) / .12)), piega=88, z=60, ombra=False, gira=0)
        for k in range(3):
            if int(t * 7 + k) % 3:
                P.popup(fr, cam, C["fulmine"], self.X2 - 6 + (-27, -22, 22)[k], 28, 1, .6, piega=88, z=(40, 20, 24)[k], ombra=False)

    def lupo(self, t):
        if t < 3.25:
            ex = "sicuro" if t < 1.5 else "sorpreso" if t < self.TOCCA else "sorriso vero"
            return dict(px=2, py=2, alto=36, ex=ex, br=braccia(RIPOSO, INDICA, (t - 1.6) / .5), costume="scultore")
        s = self.sp(t)
        c = -24 * P.liscio((t - 3.6) / .08) + (2.5 * math.sin(t * 30) * math.exp(-(t - 3.64) * 5) if t > 3.64 else 0)
        ex = "sicuro" if t < 3.6 else "spaventato" if t < 4.2 else "imbronciato" if t < 5.2 else "ma che fai" if t < 6.3 else "capisci"
        return dict(px=self.X2 - 6 - 16 * s, py=26, alto=52, ex=ex, br=APERTA if 3.6 < t < 4.3 else INDICA if t > 5.5 else RIPOSO, costume="scultore", collo=c)


# =========================================================================================== scena 8
def lapide(testo, w, h, u):
    c = P.Carta(w, h)
    c.rett(1.5, 1.5, w - 1.5, h - 1.5, "#f0f2f8", sp=.9, ink="#6a7296"), c.rett(4, 4, w - 4, h - 4, "#dde0ec", ink=None)
    for d, col in ((.8, "#ffffff"), (0, "#58608a")):
        c.titolo(testo, w / 2 + d, h / 2 - 4 * u + d, u, col, True)
    return c.fine(.9)


class Ultimi(Chiara):
    n, T0, DUR = "michelangelo8", 53., 9.
    X2 = 330
    BOTTE = (.5, 1.0, 1.5, 2.0)
    CAMERA = [(0, 0, 0, 236, 12, 5, 42), (1.2, 0, 0, 216, 12, 1, 42), (2.2, 0, 0, 206, 12, 0, 42), (2.85, 330, 0, 232, 14, 5, 38), (4.2, 330, 0, 218, 14, 0, 38), (5.4, 330, 0, 210, 14, -3, 38), (6.0, 4, 0, 226, 12, -3, 44),
              (7.4, 4, 0, 212, 12, 1, 44), (9, -2, 0, 206, 11, 4, 46)]
    EFFETTI = [("whoosh", 0, .5)] + [("click", b, 1.2) for b in BOTTE] + [("clang", b, .35) for b in BOTTE] + \
              [("whoosh", 2.3, .7), ("pop", 2.6, .9), ("pop", 3.15, .8), ("boom", 3.85, .5), ("whoosh", 5.5, .6)] + [("tick", 6.05 + k * .05, .7) for k in range(9)] + [("ping", 6.55, 1), ("choir", 6.6, .5), ("sparkle", 7.6, .5)]
    PALETTE = (.6, 1.8, 3.0, 4.4, 6.2, 7.0, 8.4)

    def tinta(self, t):                                                       # la luce diventa oro
        k = P.liscio((t - 2.4) / 4)
        return np.array((1.02 + .05 * k, 1. - .06 * k, .97 - .2 * k))

    def cose(self):
        m, s = attrezzi()
        C = dict(tavolo=P.legno(1300, 900), f1=foglio(260, 190, 61).piatta(), f2=foglio(270, 190, 62).piatta(), cielo=fondale(330, 216, seme=21).fine(1.4), statua=bordo(incompiuta()), mazzuolo=m, scalpello=s, roma=roma(),
                 dove=cartellino(["ROME"], 52, 22, ROSSO, 1.25), anno=lapide("1564", 78, 32, 2.0), macchia=macchia())
        C.update({f"eta{k}": lapide(str(int(round(a))), 46, 32, 2.0) for k, a in enumerate(np.linspace(8, 88, 10))})
        C.update({f"polv{k}": fumo(k, "#eef0f8") for k in range(3)})
        return C

    def scenario(self, t, C, fr, cam):
        fr[:] = CIELO
        P.piano(fr, cam, C["tavolo"], 160, 100)
        P.popup(fr, cam, C["cielo"], 330 if 2.5 < t < 5.72 else 0, -60, 1, 1, piega=88, ombra=False)
        if t < 2.9 or t > 5.4:
            P.piano(fr, cam, C["f1"], 0, 30)
            P.piano(fr, cam, C["macchia"], 16, 0, 2.2, z=.3)
            P.popup(fr, cam, C["statua"], 16, 2, 1, .82, piega=88, ombra=False)
            if t > 5.4:
                k = int(np.clip((t - 6.05) / .05, 0, 9))
                P.popup(fr, cam, C[f"eta{k}"], 20, 32, P.molla((t - 5.8) / .3), .8 + (.14 * math.exp(-(t - 6.5) * 8) if k == 9 else 0), piega=78)
                P.piano(fr, cam, C["mazzuolo"], -8, 44, .7, 64, z=.6), P.piano(fr, cam, C["scalpello"], -14, 54, .8, 12, z=.6)
            P.piano(fr, cam, C["macchia"], self.dove(t), 26, .9, z=.4)
        if 2.2 < t < 6.0:
            P.piano(fr, cam, C["f2"], 330, 30)
            P.popup(fr, cam, C["roma"], 338, -14, P.molla((t - 2.55) / .4), .92, piega=84)
            P.popup(fr, cam, C["dove"], 312, -8, P.molla((t - 3.1) / .3), .8, piega=88, z=56, ombra=False)
            u = min(1, max(0, (t - 3.65) / .2))
            if u > 0:
                P.popup(fr, cam, C["anno"], 342, 30, 1, .8, piega=78, z=70 * (1 - u * u))
            P.piano(fr, cam, C["macchia"], 290, 30, .9, z=.4)

    def dove(self, t):
        return -28 if t < 3 else -33

    def davanti(self, t, C, fr, cam):
        if t > 2.5:
            return False
        pr = min((q for q in (*self.BOTTE, 9) if q >= t))
        f = P.liscio(min(1, (pr - t) / .3))
        P.popup(fr, cam, C["scalpello"], -4, 24, 1, .85, piega=86, z=25, ombra=False)
        P.popup(fr, cam, C["mazzuolo"], -14 - 4 * f, 27, 1, .56, piega=86, z=13 + 8 * f, ombra=False)
        for q in self.BOTTE:
            u = t - q
            if 0 < u < .4:
                for k in range(5):
                    P.popup(fr, cam, C[f"polv{k % 3}"], 5 + 30 * u * math.cos(k * 1.3 + q), 14, 1, .2 + .4 * u, piega=86, z=30 + 40 * u * math.sin(k * 1.3 + q), op=1 - u / .4, ombra=False)

    def lupo(self, t):
        if t < 2.55:
            return dict(px=self.dove(t), py=26, alto=46, ex="determinato" if t < 2 else "sorriso vero", br=PALMO, costume="maestro")
        if t < 5.65:
            return dict(px=290, py=30, alto=44, ex="sicuro" if t < 3.8 else "preoccupato", br=RIPOSO, costume="maestro")
        return dict(px=self.dove(t), py=30, alto=44, ex="sicuro" if t < 6.6 else "sorriso vero", br=braccia(RIPOSO, APERTA, (t - 6.6) / .3), costume="maestro")


# =========================================================================================== scena 9
class Saluto(SalutoBase):
    """Come in ogni episodio; volano via schegge di marmo e foglie di fico."""
    n, CHI, SPARSO = "michelangelo9", "michelangelo", 13
    T0, DUR, RIT, INIZIO = 62., 8., 1., 4.35
    EFFETTI = [(e, t + (t > 3), g) for e, t, g in SalutoBase.EFFETTI]

    def cose(self):
        super().cose()
        t = bordo(blocco())
        p = schegge(Image.fromarray(np.dstack([t.liv[0][..., :3], t.liv[0][..., 3]]).clip(0, 255).astype(np.uint8), "RGBA"))
        return dict(pag0=p[5][0], pag1=foglia(), pag2=p[14][0], pag3=p[22][0])
