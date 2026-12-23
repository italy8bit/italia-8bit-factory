"""Bernini, scene 6 (il trucco della fontana), 7 (baldacchino e colonnato), 8 (ultimi anni, il marmo si muove) e 9 (saluto)."""
import math

import numpy as np

from serie.artisti import palco as P
from serie.artisti.marmo import bordo
from serie.artisti.opere import curva
from serie.artisti.scena import APERTA, INDICA, INK, LEGNO, ORO, PALMO, RIPOSO, ROSSO, braccia, cartellino, macchia
from serie.artisti.scene_bernini_a import RAMI, Dafne, alloro, dafne
from serie.artisti.scene_bernini_b import SERA, Barocca, testina, fionda, foglio, pontefice, sanpietro, sasso
from serie.artisti.scene_leonardo_c import Saluto as SalutoBase
from serie.artisti.scene_michelangelo_a import raggiera
from serie.artisti.scene_michelangelo_c import lapide

PIETRA, PIETRA2 = "#e8d4b4", "#c4a684"


# =========================================================================================== scena 6
def fontana():
    """La Fontana dei Quattro Fiumi: obelisco, roccia, i fiumi seduti, la vasca. Disegno nostro."""
    c = P.Carta(130, 186)
    c.poli([(58, 104), (60.6, 24), (65, 15), (69.4, 24), (72, 104)], "#d88a78"), c.poli([(66, 18), (69.4, 24), (72, 104), (67, 104)], "#b86a64", ink=None)
    for k in range(6):                                                           # segni sull'obelisco: solo forme
        y = 32 + k * 11.6
        c.ell(63.4, y, 1.4, 1.8, "#8a4450", ink=None), c.linea([(62, y + 4.4), (65, y + 4.4)], "#8a4450", .9), c.linea([(63.4, y + 6.4), (63.4, y + 8.6)], "#8a4450", .9)
    c.poli(curva([(61, 14), (65, 10.4), (70, 12), (74, 9), (71, 14.4), (66, 16)]), "#f6f6fa", sp=.5)                 # colomba
    c.rett(53, 102, 77, 110, PIETRA)
    c.poli(curva([(40, 158), (42, 134), (48, 120), (54, 110), (76, 110), (83, 120), (89, 134), (92, 158)]), PIETRA2)
    c.poli(curva([(54, 160), (56, 142), (65, 133), (75, 142), (78, 160)]), "#5a3a4a", sp=.6)
    for a in ([(47, 126), (52, 131), (49, 138)], [(84, 126), (79, 132), (83, 140)], [(60, 114), (62, 122), (58, 128)], [(72, 114), (70, 124)]):
        c.linea(curva(a, False), "#8a6a5a", .9)
    c.poli(curva([(88, 122), (95, 104), (92, 92), (97, 104), (96, 124)]), "#6a9a4a", sp=.5)                            # palma
    for a in (-60, -20, 25, 70):
        c.linea(curva([(93, 95), (93 + 7 * math.sin(math.radians(a)), 87 - 3 * math.cos(math.radians(a))), (93 + 14 * math.sin(math.radians(a)), 92)], False), "#4a8a4a", 2.2)
    for v, x in ((-1, 33), (1, 97)):                                             # due fiumi: vecchi barbuti seduti sulla roccia
        g = lambda pp: curva([(x + v * a, b) for a, b in pp])
        c.poli(g([(-4, 124), (4, 122), (9, 130), (7, 144), (-6, 146), (-9, 134)]), "#f4f0ee")
        c.poli(g([(-8, 140), (6, 138), (18, 143), (22, 155), (15, 157), (10, 150), (-6, 152)]), "#e4dee4")
        c.poli(g([(-3, 126), (-11, 118), (-9, 108), (-6, 109), (-6, 117), (1, 123)]), "#f4f0ee"), c.poli(g([(5, 125), (13, 131), (15, 141), (12, 141), (9, 134), (3, 130)]), "#f4f0ee")
        c.ell(x + v * 1, 115.4, 5, 6, "#f4f0ee"), c.poli(g([(-3.6, 116), (1, 119), (5.8, 116), (5, 124), (1, 128), (-3, 124)]), "#d2ccd8", sp=.5), c.poli(g([(-4.6, 115), (-3, 108), (3, 107.6), (6.6, 113), (1, 111)]), "#d2ccd8", sp=.5)
        for a in (-1, 3):
            c.ell(x + v * a, 115, .8, .9, "#5a4a62", ink=None)
    c.poli(curva([(6, 162), (30, 154), (65, 152), (100, 154), (124, 162), (110, 168), (65, 170), (20, 168)]), "#58b4dc")
    for y, a in ((160, 34), (164, 46)):
        c.linea(curva([(65 - a, y), (65 - a / 2, y + 1.6), (65, y), (65 + a / 2, y + 1.6), (65 + a, y)], False), "#c4ecf8", 1)
    c.poli([(3, 162), (12, 183), (118, 183), (127, 162)] + [tuple(q) for q in curva([(127, 161), (110, 169), (65, 172), (20, 169), (3, 161)], False)], PIETRA)
    c.rett(8, 180, 122, 185, PIETRA2)
    return c.fine(1.2)


def goccia(k=0):
    c = P.Carta(9, 13)
    c.poli(curva([(4.5, 1), (7.4, 6.6), (6.6, 10.6), (4.5, 11.8), (2.4, 10.6), (1.6, 6.6)]), ("#58b4dc", "#9adcf4")[k], ink="#2a6a9a", sp=.5)
    return c.fine(.4)


def salone():
    """Sala del palazzo: parete rossa, porta, quadri vuoti d'oro."""
    c = P.Carta(260, 176)
    c.rett(0, 0, 260, 176, "#b84a4a", ink=None)
    for x in range(0, 260, 14):
        c.rett(x, 0, x + 7, 176, "#a83e44", ink=None)
    c.rett(0, 0, 260, 12, "#e0a844"), c.rett(0, 150, 260, 176, "#7a3a3a"), c.rett(0, 147, 260, 152, "#e0a844", sp=.5)
    c.rett(196, 62, 238, 176, "#e0a844"), c.rett(201, 68, 233, 176, "#4a2438")
    for x, y, w, h in ((30, 40, 40, 52), (104, 34, 52, 40)):
        c.rett(x, y, x + w, y + h, "#e0a844"), c.rett(x + 5, y + 5, x + w - 5, y + h - 5, "#7a5a8a"), c.poli(curva([(x + 5, y + h - 6), (x + w * .4, y + h * .5), (x + w * .7, y + h * .62), (x + w - 5, y + h * .4), (x + w - 5, y + h - 5), (x + 5, y + h - 5)]), "#4a6a8a", ink=None)
    return c.fine(1)


def tavolino():
    c = P.Carta(52, 30)
    c.rett(3, 5, 49, 11, "#e0a844"), c.rett(1, 2, 51, 6.4, "#f0e6e4")
    for x, v in ((8, -1), (44, 1)):
        c.linea(curva([(x, 11), (x + v * 3, 17), (x - v * 1, 23), (x + v * 2, 28)], False), "#c88a34", 3)
    return c.fine(.9)


def colonna(w=26, h=120, col="#f0dcd0"):
    c = P.Carta(w, h)
    c.rett(4, 10, w - 4, h - 8, col)
    c.rett(w - 9, 11, w - 5, h - 9, "#c8a4a4", ink=None), c.rett(6, 11, 8.4, h - 9, "#fffaf2", ink=None)
    c.rett(1.5, 3, w - 1.5, 10, "#e0a844"), c.rett(1.5, h - 9, w - 1.5, h - 1.5, "#e0a844")
    return c.fine(.9)


class Fontana(Barocca):
    n, T0, DUR = "bernini6", 41., 8.
    X2, NASCE, FERMO = 330, 6.0, 4.9
    CAMERA = [(0, -14, 0, 236, 12, 5, 40), (1.6, -14, 0, 214, 12, 1, 40), (2.6, -2, 0, 236, 12, -1, 40), (4.0, 3, 0, 232, 12, -2, 40), (4.95, 4, 0, 204, 11, -3, 42), (5.45, 4, 0, 198, 11, -3, 42), (5.95, 330, 0, 240, 7, 4, 58),
              (6.4, 330, 0, 304, 7, 0, 72), (8, 330, 0, 282, 7, -3, 72)]
    EFFETTI = [("whoosh", 0, .5), ("sadviolin", .1, .4), ("pop", 1.3, .6), ("tick", 1.9, .7), ("tick", 2.05, .7), ("tick", 2.2, .7), ("swish", 2.3, .8), ("clink", 2.75, .9), ("steps", 3.2, .9), ("steps", 4.0, .9), ("ping", 4.95, 1), ("pop", 4.95, .9), ("sparkle", 5.0, .8),
               ("whoosh", 5.5, .7), ("boom", 6.0, 1), ("splash", 6.05, 1), ("choir", 6.1, .7), ("water", 6.4, .8), ("pop", 6.9, .7)]
    PALETTE = (.5, 2.0, 3.6, 5.2, 6.3, 6.9, 7.6)
    trema = (6.02,)

    def cose(self):
        C = dict(tavolo=P.legno(1300, 900), f1=foglio(270, 190, 51).piatta(), f2=foglio(290, 190, 52).piatta(), salone=salone(), tavolino=tavolino(), colonna=colonna(), fontana=fontana(), papa=pontefice("#b82a4a", "#5a4a44"),
                 bang=cartellino(["!"], 18, 24, ROSSO, 1.8), raggi=raggiera(), **self.teatro())
        C.update({f"g{k}": goccia(k) for k in range(2)})
        return C

    def papa_x(self, t):
        return 92 - 52 * min(1, max(0, (t - 3.1) / 1.75))

    def scenario(self, t, C, fr, cam):
        fr[:] = SERA
        P.piano(fr, cam, C["tavolo"], 160, 100)
        if t < 5.72:
            P.popup(fr, cam, C["salone"], 0, -50, 1, 1, piega=89, ombra=False), P.piano(fr, cam, C["f1"], 0, 30)
            P.popup(fr, cam, C["tavolino"], -2, 2, 1, .9, piega=88)
            m = P.liscio((t - 2.3) / .4)
            if t > 2.25:                                                         # il modellino scivola sul tavolo
                b = P.molla((t - self.FERMO) / .3) if t > self.FERMO else 0
                P.popup(fr, cam, C["fontana"], -34 + 32 * m, 3, 1, .27 + .03 * b, piega=88, z=26 + 7 * math.sin(math.pi * m), ombra=False)
            cammina = 3.1 < t < 4.85
            P.popup(fr, cam, C["papa"], self.papa_x(t), 14, 1, 1.0, piega=88, z=2 * abs(math.sin(t * 9)) * cammina, gira=0)
            P.piano(fr, cam, C["macchia"], -38, 14, .9, z=.4)
        else:
            x, u = self.X2, t - self.NASCE
            P.popup(fr, cam, C["cielo"], x, -70, 1, 1.25, piega=89, ombra=False), P.piano(fr, cam, C["f2"], x, 30)
            if u > 0:
                P.popup(fr, cam, C["raggi"], x, -56, 1, 1.05 * P.liscio(u / .3) + .01, piega=89, z=-14, op=.85, ombra=False)
                P.popup(fr, cam, C["fontana"], x, -8, 1, .27 + .55 * P.molla(u / .5), piega=88)
                self.acqua(fr, cam, C, x, u, False)
            P.piano(fr, cam, C["macchia"], x - 50, 34, .9, z=.4)

    def acqua(self, fr, cam, C, x, u, avanti):
        """Quattro getti dalla roccia; davanti, all'inizio, gocce verso chi guarda."""
        if not avanti:
            for j, (dx, z0, vx) in enumerate(((-12, 40, -34), (12, 40, 34), (-22, 30, -26), (22, 30, 26))):
                for k in range(9):
                    v = (u * 1.5 + k / 9 + j * .06) % 1
                    if u > .25 + v * .5:
                        P.popup(fr, cam, C[f"g{(k + j) % 2}"], x + dx + vx * v, -5, 1, .62, piega=88, z=z0 + 46 * v - 66 * v * v, ombra=False, gira=0)
            return False
        f = False
        for k in range(26):
            a, v = k * 2.4, u - (k % 5) * .05
            if 0 < v < 1.3:
                q = 1 + (k % 4) * .35
                z = 60 + (70 + 20 * math.sin(k)) * v - 130 * v * v
                if z > 0:
                    P.popup(fr, cam, C[f"g{k % 2}"], x + 46 * q * v * math.cos(a), 10 + 105 * v * (.5 + .5 * abs(math.sin(a * 1.3))), 1, 1., piega=88, z=z, ombra=False)
                    f = True
        return f

    def davanti(self, t, C, fr, cam):
        if t < 5.72:
            P.popup(fr, cam, C["colonna"], -56 + 3 * P.liscio((t - 2.8) / .4), 34, 1, .92, piega=88)     # la colonna dietro cui si nasconde
            if t > self.FERMO:
                P.popup(fr, cam, C["bang"], self.papa_x(t), 16, 1, .01 + .8 * P.molla((t - self.FERMO) / .25), piega=88, z=66, ombra=False)
            return True
        u = t - self.NASCE
        return self.acqua(fr, cam, C, self.X2, u, True) if u > 0 else False

    def lupo(self, t):
        if t < 5.72:
            spinge = P.liscio((t - 2.0) / .3) * (1 - P.liscio((t - 2.75) / .3))
            ex = "imbronciato" if t < 1.2 else "sicuro" if t < 2.8 else "preoccupato" if t < self.FERMO else "sorriso vero"
            return dict(px=-38 + 6 * spinge - 5 * P.liscio((t - 2.9) / .3) + 9 * P.liscio((t - self.FERMO) / .2), py=14, alto=42, ex=ex, br=braccia(RIPOSO, PALMO, spinge), costume="elegante")
        if t > 5.9:
            return dict(px=self.X2 - 50, py=34, alto=40, ex="sorpreso" if t < 6.35 else "sorriso vero" if t < 7.4 else "occhiolino", br=braccia(RIPOSO, APERTA, (t - 6.3) / .2), costume="elegante")


# =========================================================================================== scena 7
def baldacchino():
    """Il baldacchino di bronzo: quattro colonne a spirale, le volute, la croce."""
    w, h = 128, 200
    c = P.Carta(w, h)
    B1, B2, B3 = "#6a4a2a", "#9a6a34", "#e0a844"
    for x0, y1, r in ((34, 178, 5), (94, 178, 5), (16, 196, 7), (112, 196, 7)):                 # prima quelle dietro
        y0 = 84 if r == 5 else 78
        ys = np.linspace(y0, y1 - 14, 50)
        o = lambda y: r * .42 * math.sin((y - y0) * .2)
        c.poli([(x0 + o(y) - r, y) for y in ys] + [(x0 + o(y) + r, y) for y in ys[::-1]], B1 if r == 5 else B2)
        for y in ys[2:-2:4]:
            c.linea([(x0 + o(y) - r + .8, y + 2.4), (x0 + o(y) + r - .8, y - 2.4)], B3, 1.1)
        c.rett(x0 - r - 2.4, y1 - 15, x0 + r + 2.4, y1, PIETRA), c.rett(x0 - r - 2, y0 - 5, x0 + r + 2, y0 + 1, B3)
    for l in (-1, 1):                                                                              # volute
        c.linea(curva([(64 + l * 48, 62), (64 + l * 46, 48), (64 + l * 28, 40), (64 + l * 12, 26), (64, 20)], False), "#2a1a14", 7)
        c.linea(curva([(64 + l * 48, 62), (64 + l * 46, 48), (64 + l * 28, 40), (64 + l * 12, 26), (64, 20)], False), B2, 5.6)
        c.linea(curva([(64 + l * 47, 60), (64 + l * 45, 48.6), (64 + l * 28, 41), (64 + l * 12, 27), (64, 21)], False), B3, 1.4)
        c.poli(curva([(64 + l * 52, 64), (64 + l * 48, 52), (64 + l * 52, 44), (64 + l * 58, 50), (64 + l * 57, 64)]), B3), c.ell(64 + l * 53, 42, 3, 3.6, B3)
    c.rett(4, 62, 124, 74, B2), c.rett(4, 62, 124, 65, B3, sp=.5)
    for k in range(10):                                                                            # frange
        x = 5 + k * 11.9
        c.poli([(x, 73), (x + 11, 73), (x + 11, 82), (x + 5.5, 88), (x, 82)], (ROSSO, B2)[k % 2]), c.ell(x + 5.5, 89, 1.3, 1.6, B3, sp=.4)
    c.ell(64, 16, 7, 7, B3), c.linea([(64, 9), (64, 1)], B3, 2), c.linea([(60.6, 4), (67.4, 4)], B3, 2)
    return c.fine(1.2)


def interno():
    """Dentro San Pietro: marmi scuri e i raggi dalla finestra dietro."""
    c = P.Carta(300, 260)
    c.rett(0, 0, 300, 260, "#8a5a7a", ink=None)
    for l in (-1, 1):
        for x0, w in ((62, 30), (118, 34)):
            x = 150 + l * x0 - w / 2
            c.rett(x, 60, x + w, 260, "#d8a890"), c.rett(x - 4, 50, x + w + 4, 61, "#f0cca0")
            for k in range(3):
                c.rett(x + 4 + k * 9, 64, x + 8 + k * 9, 260, "#b88480", ink=None)
    c.poli([(0, 0), (300, 0), (300, 50)] + [(150 + 150 * math.cos(a), 52 - 34 * math.sin(a)) for a in np.linspace(0, math.pi, 30)] + [(0, 50)], "#e0a844")
    c.poli([(104, 260), (104, 118)] + [(150 + 46 * math.cos(a), 118 - 50 * math.sin(a)) for a in np.linspace(math.pi, 0, 24)] + [(196, 260)], "#c87a6a")
    for k in range(16):
        a, b = k * math.pi / 8, k * math.pi / 8 + math.pi / 16
        c.poli([(150, 128), (150 + 42 * math.cos(a), 128 + 42 * math.sin(a)), (150 + 42 * math.cos(b), 128 + 42 * math.sin(b))], "#f8c468", ink=None)
    c.ell(150, 128, 17, 21, "#fff0b0")
    return c.fine(1)


def portico():
    """Un pezzo di colonnato, con le statue sopra."""
    c = P.Carta(30, 50)
    c.rett(0, 12, 30, 20, "#fff0d4", sp=.5), c.rett(0, 47, 30, 50, "#e8cca4", sp=.4)
    c.rett(0, 20, 30, 47, "#a8607a", ink=None)
    for x in (1.5, 9, 16.5, 24):
        c.rett(x, 20, x + 4.6, 47, "#fbe6c4", sp=.45), c.rett(x + 3.2, 20.4, x + 4.4, 46.6, "#d8a888", ink=None)
    for x in (6, 21):
        c.poli(curva([(x - 2, 12), (x - 1.8, 5), (x, 1.6), (x + 1.8, 5), (x + 2, 12)]), "#fff6e4", sp=.45)
    return c.piatta()


def fontanella():
    c = P.Carta(26, 32)
    c.linea(curva([(13, 12), (9, 5), (5, 13)], False), "#9adcf4", 1.8), c.linea(curva([(13, 12), (17, 5), (21, 13)], False), "#9adcf4", 1.8), c.linea([(13, 12), (13, 3)], "#9adcf4", 2)
    c.ell(13, 14, 7.6, 2.8, PIETRA), c.rett(11.4, 16, 14.6, 25, PIETRA), c.poli([(2, 24), (24, 24), (21, 30.6), (5, 30.6)], PIETRA), c.linea([(3, 24.4), (23, 24.4)], "#58b4dc", 1.6)
    return c.fine(.7)


def chiesetta(col="#f0c090"):
    c = P.Carta(34, 44)
    c.rett(5, 20, 29, 43, col), c.poli([(3, 20), (17, 11), (31, 20)], "#c8603a"), c.poli(curva([(12, 12), (13, 6), (17, 4), (21, 6), (22, 12)]), "#8a9ac8"), c.linea([(17, 4), (17, .8)], ORO, .9)
    c.poli([(13.6, 43), (13.6, 31), (17, 27.6), (20.4, 31), (20.4, 43)], "#7a3a4a", sp=.5), c.ell(17, 23, 2, 2, "#8ab0d0", sp=.4)
    return c.fine(.8)


class Roma(Barocca):
    n, T0, DUR = "bernini7", 49., 7.
    X2 = 400
    CAMERA = [(0, 0, 0, 150, 6, 5, 34), (.7, 0, 0, 170, 4, 3, 44), (1.75, 0, 0, 324, 6, -1, 88), (2.35, 0, 0, 314, 6, -2, 88), (2.95, 400, -4, 330, 32, 5, 14), (4.2, 400, -2, 300, 36, 0, 10), (5.4, 400, 6, 290, 36, -4, 6), (7, 400, 8, 276, 35, -7, 6)]
    EFFETTI = [("whoosh", 0, .5), ("riser", .5, .6), ("clang", .8, .4), ("boom", 1.4, .8), ("choir", 1.4, .6), ("sparkle", 1.6, .8), ("whoosh", 2.4, .7)] + [("tick", 2.95 + k * .1, .8) for k in range(11)] + [("boom", 4.05, .5)] + \
              [("pop", b, .9) for b in (4.5, 4.75, 5.0, 5.25, 5.5, 5.75)] + [("ping", 6.0, .7)]
    PALETTE = (.4, 1.4, 2.2, 3.6, 4.6, 5.6, 6.6)

    def cose(self):
        C = dict(tavolo=P.legno(1500, 1000), f1=foglio(290, 200, 71).piatta(), f2=foglio(360, 330, 72).piatta(), interno=interno(), bald=baldacchino(), chiesa=sanpietro(), portico=portico(), obelisco=None, acqua=fontanella(), ch0=chiesetta(), ch1=chiesetta("#e8a0a0"),
                 **self.teatro())
        c = P.Carta(12, 56)
        c.poli([(3, 46), (4.4, 9), (6, 4), (7.6, 9), (9, 46)], "#d88a78"), c.rett(1.5, 46, 10.5, 55, PIETRA)
        C["obelisco"] = c.fine(.7)
        return C

    def _braccio(self, fr, cam, C, x, l, t):
        """Un braccio del colonnato: pezzi messi in curva, che si alzano uno dopo l'altro."""
        N, A, B, cy, s = 9, 70, 60, 24, 1.0
        aa = np.radians(np.linspace(-58, 62, N + 1))
        pp = [np.array([x + l * A * math.cos(a), cy + B * math.sin(a), 0]) for a in aa]
        for k in sorted(range(N), key=lambda k: pp[k][1]):
            u = P.molla((t - 2.95 - k * .12) / .3)
            if u < .02:
                continue
            a, b = (pp[k], pp[k + 1]) if l < 0 else (pp[k + 1], pp[k])
            if a[0] > b[0]:
                a, b = b, a
            h = np.array([0, 0, 40 * u * s])
            P.quad(fr, cam, C["portico"], a + h, b - a, -h)

    def scenario(self, t, C, fr, cam):
        fr[:] = SERA
        P.piano(fr, cam, C["tavolo"], 200, 100)
        if t < 2.7:
            P.popup(fr, cam, C["interno"], 0, -60, 1, 1.05, piega=89, ombra=False), P.piano(fr, cam, C["f1"], 0, 30)
            u = P.liscio((t - .45) / .95)
            P.popup(fr, cam, C["bald"], 0, -14, 1, .25 + .72 * u + .03 * math.exp(-(t - 1.4) * 6) * (t > 1.4), piega=89)
            P.piano(fr, cam, C["macchia"], -4, 26, .9, z=.4)
        else:
            x = self.X2
            P.popup(fr, cam, C["cielo"], x, -130, 1, 1.5, piega=89, z=-10, ombra=False), P.piano(fr, cam, C["f2"], x, 20)
            P.popup(fr, cam, C["chiesa"], x, -58, 1, .62, piega=88)
            self._braccio(fr, cam, C, x, -1, t), self._braccio(fr, cam, C, x, 1, t)
            cose = [("obelisco", 0, 4, 4.5, 1.), ("acqua", -36, 12, 4.75, .95), ("acqua", 36, 12, 5.0, .95), ("ch0", -30, 58, 5.25, .8), ("ch1", 34, 56, 5.5, .8), ("acqua", 4, 76, 5.75, .8)]
            for q, dx, y, b, s in sorted(cose, key=lambda q: q[2]):
                P.popup(fr, cam, C[q], x + dx, y, P.molla((t - b) / .28), s, piega=84)
            P.piano(fr, cam, C["macchia"], x, 36, .8, z=.4)

    def lupo(self, t):
        if t < 2.7:
            return dict(px=-4, py=26, alto=30, ex="sicuro" if t < .6 else "sorpreso" if t < 1.5 else "sorriso vero", br=braccia(RIPOSO, APERTA, (t - 1.4) / .25), costume="elegante")
        ex = "sicuro" if t < 3.2 else "sorriso vero" if t < 4.5 else "determinato" if t < 5.9 else "ma che fai" if t < 6.4 else "sorriso vero"
        b = braccia(RIPOSO, APERTA, (t - 3.0) / .3) if t < 4.4 else INDICA if int(t * 4) % 2 and t < 5.9 else PALMO if t < 5.9 else APERTA
        return dict(px=self.X2, py=36, alto=30, ex=ex, br=b, costume="elegante")


# =========================================================================================== scena 8
class Ultimi(Barocca):
    """Ultimo atto: le statue restano ferme quando Alex le guarda e si muovono appena si gira."""
    n, T0, DUR = "bernini8", 56., 6.
    CAMERA = [(0, 0, 0, 292, 9, 5, 56), (1.4, 0, 0, 272, 9, 1, 56), (3.4, 0, 0, 256, 9, 0, 56), (4.2, 0, 0, 276, 9, -1, 60), (6, 0, 0, 264, 9, -3, 60)]
    EFFETTI = [("whoosh", 0, .5), ("pop", .9, .9), ("tick", 1.35, .8), ("tick", 1.5, .8), ("tick", 1.65, .8), ("tick", 1.8, .8), ("boom", 2.0, .4), ("ping", 3.1, .8), ("choir", 3.0, .4), ("scratch", 4.25, .5), ("swish", 4.5, .8), ("swish", 4.85, .8), ("ping", 5.3, 1), ("sparkle", 5.3, .7)]
    PALETTE = (.5, 1.8, 3.3, 4.6, 5.0, 5.6)
    A, B = 4.3, 5.3                                                            # da quando a quando si muovono

    def lampada(self, t):
        k = P.liscio(t / 2.5) * (1 - P.liscio((t - 4.0) / .4))
        return .92 - .3 * k, .16 + .28 * k, 180, 300, 1.2 - .25 * k

    def cose(self):
        C = dict(tavolo=P.legno(1200, 900), l0=bordo(fionda(0)), l1=bordo(fionda(1)), dafne=bordo(dafne(3)), sasso=sasso(), bianca=alloro("#f0f0f6", "#a8b0c8", "#5a6288"), anno=lapide("1680", 78, 32, 2.0), **self.teatro())
        C.update({f"eta{k}": lapide(str(int(round(a))), 46, 32, 2.0) for k, a in enumerate(np.linspace(8, 81, 8))})
        return C

    def scenario(self, t, C, fr, cam):
        fr[:] = SERA
        P.piano(fr, cam, C["tavolo"], 0, 100), P.popup(fr, cam, C["cielo"], 0, -62, 1, 1.1, piega=89, ombra=False)
        m = self.A < t < self.B
        w = math.sin((t - self.A) * 12.6) if m else 0
        for x in (-38, 40):
            P.piano(fr, cam, C["macchia"], x, -10, 2.4, z=.3)
        P.popup(fr, cam, C["dafne"], 42 + 2.4 * w, -12, 1, .66, piega=89, z=abs(w) * 2, ombra=False)
        for j, (a, b, c) in enumerate(RAMI):                                   # le foglie di marmo della scena 4
            for i, u in enumerate((.4, .6, .8, 1)):
                p = np.array(a) * (1 - u) ** 2 + 2 * u * (1 - u) * np.array(b) + u * u * np.array(c)
                d = np.array(c) - np.array(a)
                ang = math.degrees(math.atan2(d[0], -d[1])) + (0 if u == 1 else (48, -48, 40)[i]) + 14 * w
                Dafne._foglia(self, fr, cam, C["bianca"], 42 + 2.4 * w + (p[0] - 50) * .66, -11, (150 - p[1]) * .66 + abs(w) * 2, ang, .66)
        P.popup(fr, cam, C["l1" if m and t > 4.62 else "l0"], -40 + 3 * w, -10, 1, .7, piega=89, z=abs(w) * 3, ombra=False)
        k = int(np.clip((t - 2.75) / .05, 0, 7))
        if t < 2.7:
            P.popup(fr, cam, C["anno"], 24, 32, P.molla((t - 1.2) / .3), .72, piega=80)
        else:
            P.popup(fr, cam, C[f"eta{k}"], 28, 32, P.molla((t - 2.7) / .3) * (1 - P.liscio((t - 4.0) / .25)), .8, piega=80)
        P.piano(fr, cam, C["macchia"], self.dove(t), 32, .9, z=.4)
        self.sipario(fr, cam, C, 0, 1.1)

    def dove(self, t):
        return -26 + 26 * P.liscio((t - 3.7) / .4)

    def davanti(self, t, C, fr, cam):
        u = (t - 4.62) / .66
        if 0 < u < 1:                                                          # il sasso gli passa sopra la testa
            P.popup(fr, cam, C["sasso"], 14 + 78 * u, 34, 1, .8, piega=88, z=62 + 40 * u * (1 - u), ombra=False)
            return True
        return False

    def lupo(self, t):
        if t < 3.7:
            ex = "sicuro" if t < 1.4 else "preoccupato" if t < 3.0 else "sorriso vero"
        else:
            ex = "sicuro" if t < 4.62 else "sorpreso" if t < 5.3 else "ma che fai" if t < 5.6 else "occhiolino"
        d = dict(px=self.dove(t), py=32, alto=42, ex=ex, br=RIPOSO if t < 5.35 else APERTA, costume="maestro")
        if 4.68 < t < 5.0:                                                     # segue il sasso con la testa
            d["collo"] = 9
        return d


# =========================================================================================== scena 9
class Saluto(SalutoBase):
    """Come in ogni episodio; volano via foglie d'alloro, verdi e di marmo, e qualche testa di marmo."""
    n, CHI, SPARSO = "bernini9", "bernini", 13
    T0, DUR, RIT, INIZIO = 62., 8., 1., 4.35
    EFFETTI = [(e, t + (t > 3), g) for e, t, g in SalutoBase.EFFETTI]

    def cose(self):
        super().cose()
        v, b = alloro("#4a9a4a", "#a8d88a", "#1c4a26"), alloro("#f0f0f6", "#a8b0c8", "#5a6288")
        return dict(pag0=v, pag1=b, pag2=v, pag3=bordo(testina(1)))
