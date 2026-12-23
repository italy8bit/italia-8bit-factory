"""Caravaggio, scene 6 (Roma e fuga), 7 (Vocazione di San Matteo), 8 (ultimi anni) e 9 (saluto e loop)."""
import math

import numpy as np

from serie.artisti import palco as P
from serie.artisti.luce import Buia, Rilievo, tavolo_scuro
from serie.artisti.opere import curva
from serie.artisti.scena import (APERTA, BLU, FPS, INDICA, INK, LEGNO, ORO, PALMO, RIPOSO, ROSSO, braccia, carta_geo, cartellino, macchia, persona, stampa, timbro)
from serie.artisti.scene_caravaggio_a import _tubo, ellisse
from serie.artisti.scene_caravaggio_b import carciofo, foglio
from serie.artisti.scene_leonardo_a import cavalletto
from serie.artisti.scene_leonardo_c import Saluto as SalutoBase
from serie.artisti.scene_leonardo_c import candela


# =========================================================================================== scena 6
def roma():
    c = P.Carta(130, 74)
    for k in range(3):                                                        # anfiteatro
        y = 70 - k * 13
        c.rett(4 + k * (k > 1) * 4, y - 13, 58 - k * (k > 1) * 9, y, "#d8b078")
        for x in range(8 + k * (k > 1) * 4, 52 - k * (k > 1) * 9, 9):
            c.poli([(x, y), (x, y - 7), (x + 2.5, y - 10), (x + 5, y - 7), (x + 5, y)], "#5a3422", ink=None)
    c.rett(66, 44, 126, 72, "#ecd4a0")                                       # la cupola
    for x in range(70, 124, 9):
        c.rett(x, 48, x + 3, 72, "#c8a46a", ink=None)
    c.rett(78, 34, 114, 44, "#e0c08a")
    c.poli(curva([(79, 34), (82, 20), (96, 11), (110, 20), (113, 34)]), "#7a98a8")
    for x in (88, 96, 104):
        c.linea(curva([(x, 33), (96 + (x - 96) * .8, 22), (96, 12)], False), "#50707e", .6)
    c.rett(93, 5, 99, 12, "#ecd4a0")
    c.linea([(96, 5), (96, 1)], ORO, 1)
    return c.fine()


def cardinale():
    c = P.Carta(34, 54)
    c.poli(curva([(9, 26), (17, 21), (25, 26), (30, 52), (4, 52)]), "#c02a24")
    c.poli(curva([(10, 26), (17, 24), (24, 26), (25, 35), (9, 35)]), "#e04a3a")
    c.ell(17, 15, 6.6, 7.6, "#ecb890")
    c.ell(17, 8.5, 13, 2.6, "#c02a24"), c.poli(curva([(11, 8), (13, 3), (21, 3), (23, 8)]), "#c02a24")
    for x in (14.4, 19.6):
        c.ell(x, 14.6, .8, 1, INK, ink=None)
    c.linea([(14.6, 19), (17, 20), (19.4, 19)], INK, .6)
    return c.fine(.9)


def spada():
    c = P.Carta(16, 78)
    c.poli([(6.6, 18), (9.4, 18), (9, 71), (8, 76), (7, 71)], "#d4d8e0", sp=.6)
    c.linea([(8, 20), (8, 70)], "#8a90a0", .5)
    c.linea([(2, 17.5), (14, 17.5)], "#c89030", 2.4), c.linea([(8, 16), (8, 6)], "#5a3020", 2.6), c.ell(8, 4, 2.6, 2.6, "#c89030")
    return c.fine(.6)


def porta(chiusa):
    c = P.Carta(70, 66)
    for x in (2, 50):
        c.rett(x, 14, x + 18, 64, "#c89a68")
        for k in range(3):
            c.rett(x + k * 6.5, 9, x + 5 + k * 6.5, 15, "#c89a68")
        c.rett(x + 7, 24, x + 11, 34, "#4a2a1c", ink=None)
    c.rett(20, 20, 50, 64, "#b88858")
    c.poli([(24, 64), (24, 42), (29, 34), (35, 31.5), (41, 34), (46, 42), (46, 64)], "#5a3420" if chiusa else "#1a1010")
    if chiusa:
        c.linea([(35, 32), (35, 64)], "#2a1610", 1)
        for y in (43, 55):
            c.linea([(25, y), (45, y)], "#8a8a94", 1.6)
        c.linea(curva([(30.6, 48), (31, 42), (35, 40), (39, 42), (39.4, 48)], False), "#d0d4dc", 1.8)
        c.rett(28.5, 47, 41.5, 57, "#e0a844"), c.ell(35, 51, 1.6, 1.6, INK, ink=None), c.rett(34.3, 51, 35.7, 55, INK, ink=None)
    c.rett(17, 20, 53, 30, "#fbf0d0")
    c.titolo("ROME", 35, 21.4, .95, ROSSO, True)
    return c.fine(.9)


class Fuga(Buia):
    n, T0, DUR = "caravaggio6", 38., 9.
    BUIO, SPADA, FUGA = 5.55, 6.12, 7.0
    CAMERA = [(0, 0, 0, 236, 30, 6), (1.2, 0, 4, 246, 28, 0), (3.2, 0, 6, 238, 28, -3), (3.7, 0, 20, 226, 30, 0), (5.5, 0, 22, 210, 30, -4), (5.6, 0, 10, 212, 40, 0), (6.95, 0, 10, 200, 38, 3),
              (7.3, 296, -16, 236, 40, 6), (9, 366, 26, 226, 38, -4)]
    EFFETTI = [("whoosh", 0, .6), ("pop", .3, 1), ("pop", 1.0, .9), ("pop", 1.3, .9), ("pop", 1.7, .9), ("pop", 2.0, .8), ("crowd", 1.1, .7), ("ping", 2.4, .6), ("whoosh", 3.4, .6),
               ("dundun", 3.9, .8), ("click", BUIO, 1.3), ("clang", SPADA + .28, .9), ("clink", SPADA + .5, .7), ("whoosh", FUGA + .1, .8), ("steps", FUGA + .35, .9), ("steps", FUGA + 1.1, .9)]
    PALETTE = (.8, 2.2, 3.4, 4.6, 5.9, 6.6, 7.6, 8.6)
    trema = (3.94, SPADA + .3)

    def lampada(self, t):
        if t < self.BUIO:
            k = P.liscio((t - 3.4) / .8)                                      # si stringe piano intorno alla data
            return .4 - .22 * k, .74, 180, 262 + 30 * k, 1 - .3 * k
        if t < self.FUGA + .1:
            return .012, 0, 180, 262, 1.
        k = P.liscio((t - self.FUGA - .1) / .3)
        return .02 + .1 * k, .95 * k, *self.fuoco(t), .52                       # solo un cerchio di luna intorno a chi scappa

    def tinta(self, t):
        return np.array((.74, .86, 1.12)) if t > self.FUGA + .05 else super().tinta(t)

    def fuoco(self, t):
        x, y = self.strada(t)
        q = self.cam(t).punto((x, y, 18))
        return float(q[0]), float(q[1])

    def lama(self, t, cam):
        if self.BUIO + .3 < t < self.FUGA + .05:
            return (160, -110), (196, 330), 11, .95 * min(1, (t - self.BUIO - .3) / .12)

    def strada(self, t):
        u = P.liscio((t - self.FUGA - .25) / 2.3) if t > self.FUGA + .25 else 0
        u = min(1, max(0, (t - self.FUGA - .25) / 1.95))
        p = [(290, 0), (318, 18), (340, 10), (366, 34), (392, 44)]
        q = np.linspace(0, 1, len(p))
        return float(np.interp(u, q, [a for a, _ in p])), float(np.interp(u, q, [b for _, b in p]))

    def cose(self):
        f = foglio(230, 230, 61)
        c, geo = carta_geo(12.9, 41.7, 116, 160, 330, 420, seme=63)
        p = P.Carta(4, 4)
        p.ell(2, 2, 1.6, 1.6, ROSSO, ink=None)
        C = dict(tavolo=tavolo_scuro(1300, 1000), foglio=f.piatta(), mappa=c.piatta(), roma=roma(), cavalletto=cavalletto(), cardinale=cardinale(),
                 dama=persona("#3a6a5a", "#6a3018", True), uomo=persona("#3a3a6a", "#c89030"), macchia=macchia(), spada=spada(), porta=porta(False), punto=p.piatta(),
                 anno=cartellino(["1606"], 84, 34, ROSSO, 2.1), nome=cartellino(["ROME"], 46, 18, INK, 1.1))
        for k, s in enumerate(("ONE FOR ME!", "ME TOO!", "I SAW IT FIRST!")):
            C[f"voglio{k}"] = cartellino([s], (66, 50, 86)[k], 17, INK, .82)
        for k in range(3):                                                    # richieste col sigillo
            q = P.pergamena(24, 30, 70 + k)
            for y in range(6, 21, 4):
                q.linea([(5, y), (19 - y % 3 * 2, y)], "#7a5a3a", .7)
            q.ell(17, 24, 3, 3, ROSSO, sp=.5)
            C[f"rich{k}"] = q.piatta()
        return C

    def scenario(self, t, C, fr, cam):
        P.piano(fr, cam, C["tavolo"], 150, -80)
        P.piano(fr, cam, C["foglio"], 0, 16)
        if t < self.BUIO:
            giu = 1 - P.liscio((t - 3.4) / .3)                                # la festa si chiude come un libro
            P.popup(fr, cam, C["roma"], 0, -46, P.molla((t - .25) / .35), .92, piega=80)
            P.popup(fr, cam, C["nome"], 0, 72, P.molla((t - .5) / .3) * giu, 1.1)
            for n, x, y, b in (("cardinale", -42, 0, .95), ("dama", 40, -4, 1.25), ("uomo", -12, -10, 1.65)):
                h = abs(math.sin((t - b) * 7)) * 3 * (t > b + .3)
                P.popup(fr, cam, C[n], x, y, P.molla((t - b) / .3) * giu, 1, piega=80, z=h)
            for k, (x, y, z, b) in enumerate(((-22, 1, 57, 1.1), (30, -3, 57, 1.4), (4, -9, 75, 1.75))):
                if t > b and giu > .3:
                    P.popup(fr, cam, C[f"voglio{k}"], x, y, 1, .72 * P.molla((t - b) / .25) * giu + .01, piega=84, z=z, ombra=False)
            P.popup(fr, cam, C["cavalletto"], -20, 30, P.molla((t - .4) / .3) * giu, .8, piega=80)
            if 2.3 < t < 4.6:
                for k in range(26):                                           # piovono richieste
                    v = t - 2.3 - k * .045
                    if v > 0:
                        a = k * 2.399
                        z = max(.4, 110 - v * 120)
                        x, y = 62 * math.cos(a) * (.4 + (k % 5) * .15), 36 + 40 * math.sin(a)
                        if z > .4:
                            P.popup(fr, cam, C[f"rich{k % 3}"], x + 6 * math.sin(v * 6 + k), y, 1, .62, piega=60 + 25 * math.sin(v * 7 + k), z=z, gira=30 * math.sin(v * 5 + k), ombra=False)
                        else:
                            P.piano(fr, cam, C[f"rich{k % 3}"], x, y, .62, rot=k * 47, z=.3 + k * .02)
            elif t >= 4.6:
                for k in range(26):
                    a = k * 2.399
                    P.piano(fr, cam, C[f"rich{k % 3}"], 62 * math.cos(a) * (.4 + (k % 5) * .15), 36 + 40 * math.sin(a), .62, rot=k * 47, z=.3 + k * .02)
            P.piano(fr, cam, C["macchia"], 18, 40, .9, z=.9)
            if t > 3.75:
                v = min(1, (t - 3.8) / .13)
                P.popup(fr, cam, C["anno"], 0, 88, 1, 2.2 - 1.3 * v, piega=62, z=20 * (1 - v) + .5, op=max(0, v), ombra=v >= 1)
        elif t < self.FUGA + .35:
            u = (t - self.SPADA) / .3                                         # una spada sola, che cade
            if u < 1:
                P.popup(fr, cam, C["spada"], 2, 22, 1, 1.05, piega=86, z=130 * (1 - max(0, u) ** 2) - 9)
            else:
                r = math.exp(-(t - self.SPADA - .3) * 4) * math.sin((t - self.SPADA) * 38) * 9
                s = C["spada"]                                                # si pianta nel tavolo e vibra
                P.popup(fr, cam, s, 2, 22, 1, 1.05, piega=86, z=-4, gira=r)
        if t > self.FUGA - .1:
            P.piano(fr, cam, C["mappa"], 340, 10)
            for k in range(1, 40):
                s = self.FUGA + .25 + 1.95 * k / 40
                if s < t:
                    P.piano(fr, cam, C["punto"], *self.strada(s), .8, z=.3)
            P.popup(fr, cam, C["porta"], 282, -10, 1, .8, piega=80)
            P.piano(fr, cam, C["macchia"], *self.strada(t), .8, z=.4)

    def lupo(self, t):
        if t < self.BUIO:
            ex = "sicuro" if t < 1.3 else "sorriso vero" if t < 2.4 else "ma che fai" if t < 3.3 else "sicuro" if t < 4.2 else "preoccupato"
            return dict(px=18, py=40, alto=44, ex=ex, br=braccia(RIPOSO, APERTA, (t - 1.2) / .25) if t < 3.3 else RIPOSO, costume="pittore")
        if t > self.FUGA + .15:
            x, y = self.strada(t)
            return dict(px=x, py=y, z=4 * abs(math.sin(t * 14)), alto=38, ex="spaventato" if t < 8.2 else "preoccupato", br=PALMO if int(t * 7) % 2 else APERTA, costume="viaggio")


# =========================================================================================== scena 7
QW, QH = 150, 102
CARNE = "#dca070"
LUCE = (.76, -.46, .46)                                                       # da destra in alto, come nel quadro


def _capo(r, x, y, verso=1, capelli="#5a3018", cappello=None, piuma=False, barba=None, giu=0, s=1.):
    """Testa di tre quarti; verso 1 = guarda a destra. giu = testa china."""
    q = lambda pts: [(x + verso * a * s, y + (b + giu * a * .35) * s) for a, b in pts]
    r.pezzo(curva(q([(-6.5, -2), (-4, -8), (2, -9), (6, -5), (6, 2), (3, 7), (-1, 9), (-5, 5)])), CARNE, 4, 4.4, getta=1.6, lucido=.3)
    r.pezzo(curva(q([(-7.4, 3), (-8, -5), (-3, -10.5), (3, -10), (5, -6.4), (-1, -6), (-3.4, -1), (-4, 5)])), capelli, 2, 4)
    if barba:
        r.pezzo(curva(q([(-3.6, 3), (1, 4.4), (5.6, 2.4), (5.4, 8), (2, 13), (-2.4, 9)])), barba, 2.4, 4)
    r.pezzo(curva(q([(4.6, -2.6), (7.6, 1), (5, 2.4)])), CARNE, 1, 4)              # naso
    for a in (1.2, 4.8):
        r.linea(q([(a - 1.1, -1.7), (a + .9, -1.7)]), "#1a0e0a", .8)
    r.linea(q([(2, 4.6), (5, 4.2)]), "#6a2418", .7)
    if cappello:
        r.pezzo(curva(q([(-8, -5), (-6, -13), (2, -14.5), (7, -10), (6, -6)])), cappello, 3, 4)
        r.pezzo(curva(q([(-11, -4.4), (-2, -7.8), (10, -6), (4, -3.6), (-4, -3)])), cappello, 1.6, 4, getta=1)
    if piuma:
        r.pezzo(curva(q([(-3, -11), (-9, -17), (-15, -15), (-13, -10), (-7, -8)])), "#ece4d0", 1.6, 4, pieghe=lambda a, b: .16 * np.sin(a * 2 + b))


def _panno(f, a):
    return lambda x, y: a * np.sin(x * f + .8 * np.sin(y * .21)) + a * .5 * np.sin(y * f * .8 - x * .3)


def parete():
    r = Rilievo(QW, QH, LUCE)
    yy, xx = np.mgrid[:r.al.shape[0], :r.al.shape[1]] / r.s
    fascio = np.clip((yy - (52 - (150 - xx) * -.02) + (xx - 150) * -.42 + 26) / 16, 0, 1)     # il taglio di luce sul muro
    fascio = 1 - np.clip((yy - (6 + (150 - xx) * .36)) / 14, 0, 1) if False else np.clip((yy - (6 + (150 - xx) * .2)) / 9, 0, 1) * np.clip((74 - yy) / 30, 0, 1)
    base = np.array((120, 88, 50), np.float32) * (.1 + .62 * fascio)[..., None]
    r.piatto[:], r.lit[:], r.al[:] = base, base, 1
    r.pezzo([(70, 4), (104, 4), (104, 38), (70, 38)], "#5a4028", 1.6, 3)               # finestra
    for x in (73, 88.5):
        for y in (7, 22):
            r.pezzo([(x, y), (x + 12.5, y), (x + 12.5, y + 13), (x, y + 13)], "#6a6248", 1, 1.4)
    r.pezzo([(103, 3), (112, 8), (112, 42), (103, 37)], "#3a2616", 1.4, 3)
    r.pezzo([(0, 92), (150, 92), (150, 102), (0, 102)], "#4a3220", 2, 1)
    return r


def gruppo():
    """I cinque al tavolo: disegno nostro, composizione riconoscibile."""
    r = Rilievo(QW, QH, LUCE)
    # vecchio con gli occhiali, in piedi, chino
    r.pezzo(curva([(20, 38), (32, 34), (40, 44), (40, 68), (18, 68)]), "#6a4a2c", 5, 3.6, pieghe=_panno(.7, .5))
    _capo(r, 30, 29, -1, "#cfc8b4", giu=.8)
    r.linea(ellisse(25.6, 29, 1.9, 1.9), "#e8d8a0", .5), r.linea(ellisse(29.6, 27.4, 1.9, 1.9), "#e8d8a0", .5)
    # Matteo: barba, berretto nero, si indica il petto
    r.pezzo(curva([(44, 44), (54, 40), (66, 46), (69, 68), (42, 70)]), "#3a2a3a", 5, 3.6, pieghe=_panno(.6, .5))
    _capo(r, 53, 33, 1, "#7a4a24", "#2a2228", barba="#a86a34")
    r.pezzo(_tubo([(66, 52), (62, 62), (53, 60), (50, 55)], [4.4, 4, 3, 2.4]), "#8a5a34", 3, 4, getta=1.4)
    r.pezzo(curva([(52, 57), (48, 51), (50, 49), (54, 52), (57, 55)]), CARNE, 1.4, 4.4)
    r.pezzo(_tubo([(50, 53), (55, 49), (58, 47.4)], [1, .9, .8]), CARNE, .9, 4)
    # ragazzo con la piuma, accanto a Matteo
    r.pezzo(curva([(66, 48), (75, 44), (84, 50), (85, 70), (66, 70)]), "#c43a24", 5, 3.8, getta=1.4, pieghe=lambda x, y: .75 * np.sin((x - y * .3) * 1.1))
    _capo(r, 73, 37, 1, "#8a5228", "#3a3038", piuma=True)
    # tavolo
    r.pezzo([(6, 66), (88, 66), (92, 73), (4, 73)], "#7a5230", 2, 3, getta=2)
    r.pezzo([(12, 73), (18, 73), (17, 98), (13, 98)], "#5a3a20", 2, 3), r.pezzo([(70, 73), (76, 73), (75, 98), (71, 98)], "#5a3a20", 2, 3)
    # giovane che conta le monete, testa bassa
    r.pezzo(curva([(4, 56), (12, 48), (22, 52), (25, 68), (22, 88), (4, 88)]), "#8a6a30", 5, 3.8, pieghe=lambda x, y: .7 * np.sin((x + y * .2) * 1.0))
    _capo(r, 16, 45, 1, "#6a3a1a", giu=1.1)
    r.pezzo(_tubo([(20, 58), (27, 65), (36, 66)], [4, 3.2, 2]), "#8a6a30", 3, 4, getta=1.4)
    r.pezzo(ellisse(38, 66, 3.4, 2.1), CARNE, 1.2, 4)
    for x, y in ((43, 67.6), (46, 69), (41.6, 69.6), (49, 67.6), (45, 66.6)):
        r.pezzo(ellisse(x, y, 1.6, .9), "#f0c040", .6, 4, ink=False)
    # giovane di spalle sullo sgabello, girato verso la luce
    r.pezzo([(78, 84), (98, 84), (97, 98), (80, 98)], "#5a3a20", 2, 3)
    r.pezzo(curva([(88, 76), (98, 78), (104, 86), (103, 99), (97, 99), (96, 89), (84, 88)]), "#3a3230", 3, 4)
    r.pezzo(curva([(80, 56), (90, 50), (99, 57), (100, 74), (95, 84), (80, 84), (77, 70)]), "#ddd0b0", 6, 3.8, getta=2, pieghe=lambda x, y: .5 * np.sin((x - y * .25) * 1.25))
    r.pezzo(curva([(83, 56), (90, 53), (95, 60), (93, 80), (84, 80)]), "#2e2624", 3, 3)
    _capo(r, 86, 46, 1, "#5a3018", "#2e262c", piuma=True)
    r.pezzo(_tubo([(82, 60), (76, 68), (70, 67)], [4, 3.4, 2]), "#ddd0b0", 3, 4)
    return r


def chiamata():
    """Le due figure a destra: la mano tesa è il centro di tutto."""
    r = Rilievo(QW, QH, LUCE)
    r.linea(ellisse(134, 11, 9, 2.2, 6), "#ffd878", .7, fuori=True)
    r.pezzo(curva([(126, 32), (136, 29), (145, 36), (148, 70), (146, 99), (126, 99), (124, 60)]), "#7a2a20", 6, 3.6, pieghe=_panno(.45, .7))
    _capo(r, 134, 21, -1, "#4a2814", barba="#5a3018")
    r.pezzo(_tubo([(131, 39), (121, 40), (113, 37.4)], [5, 4.2, 3]), "#7a2a20", 3, 4.2, getta=1.4)
    r.pezzo(_tubo([(114, 37.4), (109, 35.6), (105, 36.4)], [2.3, 1.9, 2]), CARNE, 1.8, 4.6)                 # polso piegato
    r.pezzo(_tubo([(105.4, 35.8), (101, 36.4), (97, 38.4)], [1.15, 1, .8]), CARNE, .9, 4.6)              # l'indice
    for k in range(2):
        r.pezzo(_tubo([(106, 37.6 + k * 1.3), (103.2, 39.4 + k * 1.2), (104.4, 41.2 + k)], [1.1, 1, .8]), CARNE, .9, 4.6)
    # l'altro, più avanti e di spalle, col mantello
    r.pezzo(curva([(116, 50), (125, 44), (136, 50), (141, 72), (139, 100), (112, 100), (111, 70)]), "#b08a4c", 6, 3.8, getta=2.6, pieghe=lambda x, y: .8 * np.sin((x - 126) * .62 + .7 * np.sin(y * .12)))
    _capo(r, 123, 40, -1, "#a8a08c", barba="#b8b09a", s=.95)
    r.linea([(114, 60), (108, 99)], "#8a6a3a", 1.2, fuori=True)
    return r


def cornice_grande():
    w, h = QW + 14, QH + 14
    c = P.Carta(w, h)
    for a, col in ((1.5, "#8a5a20"), (2.4, "#c88a34"), (4, "#f0c060"), (5.6, "#a8702a")):
        c.rett(a, a, w - a, h - a, col, sp=.5)
    return c.piatta()


def tenda():
    c = P.Carta(86, 122)
    for k in range(12):
        x = 1 + k * 7
        c.rett(x, 1, x + 7.4, 120, ("#7a1a1e", "#a02a2a", "#8a2024")[k % 3], ink=None)
        c.linea([(x, 2), (x, 119)], "#4a0e14", .8)
    c.rett(1, 112, 85, 118, ORO, sp=.5)
    return c.piatta()


class Vocazione(Buia):
    n, T0, DUR = "caravaggio7", 47., 6.
    APRE, RAGGIO = 1.2, 2.86
    CAMERA = [(0, 0, 14, 330, 20, 5, 4), (1.0, 0, 14, 306, 20, 0, 4), (2.6, 0, 12, 292, 20, -2, 4), (3.2, 0, 10, 284, 20, 0, 4), (3.8, 0, 10, 280, 20, 0, 4), (4.15, 25, 0, 150, 12, 3, 42),
              (4.5, 24, 0, 146, 12, 2, 42), (4.85, -20, 0, 152, 12, -3, 38), (5.1, -20, 0, 150, 12, -3, 38), (5.5, 0, 10, 270, 18, 0, 6), (6, 0, 10, 264, 18, 0, 6)]
    EFFETTI = [("whoosh", 0, .6), ("choir", .3, .5), ("swish", 1.2, 1), ("sparkle", 1.6, .6), ("riser", 1.95, .6), ("boom", 2.86, .7), ("ping", 2.92, .8), ("whoosh", 3.8, .5), ("whoosh", 4.5, .5),
               ("whoosh", 5.05, .5), ("click", 5.12, .8), ("dundun", 5.14, .6)]
    PALETTE = (.6, 1.8, 2.4, 3.2, 4.3, 4.9, 5.6)
    trema = (2.88,)

    def lampada(self, t):
        k = P.liscio((t - 2.3) / .5)
        b = P.liscio((t - 5.08) / .15)
        return .42 - .3 * k - .07 * b, .7 - .62 * k - .06 * b, 180, 230, 1.1

    def lama(self, t, cam):
        if t > self.RAGGIO:
            u = P.liscio((t - self.RAGGIO) / .5)                             # attraversa il quadro da destra a sinistra
            a = cam.punto((70, 0, 84))
            b = cam.punto((66 - 100 * u, 0, 40 - 12 * u))
            da = (float(a[0]) + (float(a[0]) - float(b[0])) * .7, float(a[1]) + (float(a[1]) - float(b[1])) * .7 - 40)
            return da, (float(b[0]), float(b[1])), 5 + 17 * u, .96

    def cose(self):
        f = foglio(250, 200, 81)
        return dict(tavolo=tavolo_scuro(1200, 1000), foglio=f.piatta(), cornice=cornice_grande(), parete=parete().tex(), gruppo=gruppo().tex(), chiamata=chiamata().tex(), tenda=tenda(),
                    targa=cartellino(["THE CALLING OF", "SAINT MATTHEW"], 102, 30, INK, .92), macchia=macchia())

    def scenario(self, t, C, fr, cam):
        P.piano(fr, cam, C["tavolo"], 0, -80)
        P.piano(fr, cam, C["foglio"], 0, 26)
        s = .86
        P.popup(fr, cam, C["cornice"], 0, 0, 1, s, piega=88)
        for n, y in (("parete", .3), ("gruppo", 2.5), ("chiamata", 5)):
            P.popup(fr, cam, C[n], 0, y, 1, s, piega=88, z=6, ombra=False)
        u = P.liscio((t - self.APRE) / .6)
        if u < 1:
            for lato in (-1, 1):                                              # il sipario si raccoglie ai lati
                w = 74 * (1 - u)
                x0 = -74 if lato < 0 else 74 - w
                P.quad(fr, cam, C["tenda"], (x0, 7, 104), (w, 0, 0), (0, 0, -104))
        P.popup(fr, cam, C["targa"], 22, 50, P.molla((t - 1.35) / .3) * (1 - P.liscio((t - 3.65) / .2)), .92, piega=66)
        if t < 3.7 or t > 5.2:
            P.piano(fr, cam, C["macchia"], -44, 56, .9, z=.4)

    def lupo(self, t):
        ex = "sicuro" if t < 1.5 else "sorriso vero" if t < 2.9 else "sorpreso" if t < 3.9 else "capisci"
        u = 1 - P.liscio((t - 3.65) / .2) if t < 4.5 else P.molla((t - 5.2) / .25)       # nei primi piani lascia la scena al quadro
        if u < .1:
            return None
        return dict(px=-44, py=56, alto=46 * u, ex=ex, br=braccia(RIPOSO, INDICA, (t - 1.6) / .25) if t < 5 else RIPOSO, costume="pittore")


# =========================================================================================== scena 8
def rocca():
    c = P.Carta(84, 66)
    c.poli(curva([(2, 64), (10, 48), (30, 38), (56, 38), (76, 50), (82, 64)]), "#7a7a48")
    c.poli([(20, 42), (24, 22), (60, 22), (64, 42), (54, 47), (30, 47)], "#c89a68")
    for x in range(24, 60, 7):
        c.rett(x, 18, x + 4.4, 23, "#c89a68")
    c.rett(36, 6, 48, 24, "#dcb080"), c.poli([(34.5, 6), (42, 1), (49.5, 6)], "#9a4a30")
    c.rett(40.4, 11, 43.6, 16, "#4a2a1c", ink=None)
    for x, y in ((8, 54), (60, 50), (70, 55)):
        c.rett(x, y, x + 9, y + 9, "#e8c890"), c.poli([(x - 1, y), (x + 4.5, y - 4.5), (x + 10, y)], "#b0502e")
    return c.fine()


def barca():
    c = P.Carta(36, 38)
    c.linea([(17, 28), (17, 3)], "#5a3020", 1.4)
    c.poli(curva([(18.4, 4), (31, 13), (30, 23), (18.4, 24)]), "#efe4c8")
    c.poli(curva([(2, 26), (34, 26), (28, 35), (8, 35)]), "#8a4a28")
    return c.fine(.8)


class Ultimi(Buia):
    n, T0, DUR = "caravaggio8", 53., 9.
    esce = (0, 0)
    ROMA, PE = (74, 4), (-72, -84)
    CHIUDE, SPEGNE = 2.62, 8.42
    CAMERA = [(0, 134, 74, 226, 40, 5), (1.5, 106, 48, 222, 38, 0), (2.4, 84, 30, 212, 36, -3), (3.3, 82, 30, 206, 36, -4), (4.4, -20, -8, 262, 50, 0), (5.6, -62, -56, 226, 40, 3), (7.2, -62, -52, 212, 38, -2),
              (9, -62, -48, 194, 35, 0)]
    EFFETTI = [("whoosh", 0, .5), ("steps", .3, .8), ("steps", 1.1, .8), ("pop", 1.75, .8), ("boom", CHIUDE, .8), ("click", CHIUDE + .1, 1), ("whoosh", 3.5, .5), ("water", 3.8, .5),
               ("ping", 4.2, .6), ("pop", 5.55, .8), ("click", 5.9, .8), ("pop", 7.4, .7), ("flame", 7.5, .4), ("swish", SPEGNE, .7), ("sadviolin", 7.7, .4)]
    PALETTE = (.8, 2.0, 3.0, 4.4, 6.2, 7.8, 8.8)
    trema = (CHIUDE + .02,)

    def lampada(self, t):
        g = P.liscio((t - 3.6) / 1.6)                                         # il sole scende
        n = P.liscio((t - 7.1) / .8)
        sp = 1 - P.liscio((t - self.SPEGNE) / .16)
        x, y = 180, 262
        if n > 0:
            q = self.cam(t).punto((-26, -14, 28))
            x, y = x + (float(q[0]) - x) * n, y + (float(q[1]) - y) * n
        return (.4 - .12 * g - .1 * n) * sp + .012, (.74 + .05 * g + .3 * n) * sp, x, y, 1.05 - .2 * n

    def tinta(self, t):
        g = P.liscio((t - 3.6) / 1.6)
        return np.array((1.08, .99 - .15 * g, .84 - .3 * g))

    def passo(self, t):
        u = min(1, max(0, (t - .1) / 2.2))
        p = [(178, 118), (152, 82), (128, 62), (108, 44)]
        q = np.linspace(0, 1, len(p))
        return float(np.interp(u, q, [a for a, _ in p])), float(np.interp(u, q, [b for _, b in p]))

    def rotta(self, u):
        p = [(58, 50), (22, 26), (-20, -8), (-66, -30), (-88, -52)]
        q = np.linspace(0, 1, len(p))
        return float(np.interp(u, q, [a for a, _ in p])), float(np.interp(u, q, [b for _, b in p]))

    def cose(self):
        c, geo = carta_geo(11.85, 41.9, 116, 160, 380, 440, evidenzia="Toscana", seme=91)
        p, b = P.Carta(4, 4), P.Carta(4, 4)
        p.ell(2, 2, 1.6, 1.6, ROSSO, ink=None), b.ell(2, 2, 1.4, 1.4, "#fbf0d0", ink=None)
        C = dict(tavolo=tavolo_scuro(1200, 1200), mappa=c.piatta(), p0=porta(False), p1=porta(True), rocca=rocca(), barca=barca(), punto=p.piatta(), onda=b.piatta(), macchia=macchia(),
                 anno=timbro("1610", 58, 26, u=1.5), nome=cartellino(["PORTO ERCOLE"], 84, 18, INK, .95), anni=cartellino(["ONLY 38"], 60, 22, ROSSO, 1.15))
        C.update({f"candela{k}": candela(k) for k in range(4)})
        return C

    def scenario(self, t, C, fr, cam):
        P.piano(fr, cam, C["tavolo"], 0, -60)
        P.piano(fr, cam, C["mappa"], 0, 0)
        rx, ry = self.ROMA
        if t < 5.2:
            for k in range(1, 34):
                s = .1 + 2.2 * k / 34
                if s < t:
                    P.piano(fr, cam, C["punto"], *self.passo(s), .8, z=.3)
            ch = t > self.CHIUDE
            P.popup(fr, cam, C["p1" if ch else "p0"], rx, ry, 1, .95 + (.12 * math.exp(-(t - self.CHIUDE) * 10) if ch else 0), piega=80)
        u = P.liscio((t - 3.5) / 2.0)
        if t > 3.4:
            for k in range(1, 26):
                if k / 26 < u:
                    P.piano(fr, cam, C["onda"], *self.rotta(k / 26), .9, z=.3)
            x, y = self.rotta(u)
            P.popup(fr, cam, C["barca"], x, y, P.molla((t - 3.4) / .3), .72, z=1 + math.sin(t * 5), gira=5 * math.sin(t * 3.4))
        px, py = self.PE
        if t > 5.3:
            P.popup(fr, cam, C["rocca"], px + 14, py, P.molla((t - 5.5) / .35), .78, piega=80)
            P.popup(fr, cam, C["nome"], px + 12, py + 18, P.molla((t - 5.8) / .3), .84)
        if t > 4.0:
            stampa(fr, cam, C["anno"], -88, -26, t, 4.2, -7, .8)
        if t > 7.2:
            k = 3 if t > self.SPEGNE else int(t * 9) % 3
            P.popup(fr, cam, C[f"candela{k}"], -26, -14, P.molla((t - 7.3) / .3), .72)
            P.popup(fr, cam, C["anni"], -58, 10, P.molla((t - 7.5) / .3), .9)
        if t < 4:
            P.piano(fr, cam, C["macchia"], *self.passo(t), .85, z=.4)

    def lupo(self, t):
        if t < 4.3:
            x, y = self.passo(t)
            corre = t < 2.3
            ex = "sicuro" if t < 1.4 else "sorriso vero" if t < self.CHIUDE else "preoccupato"
            return dict(px=x, py=y, z=3.4 * abs(math.sin(t * 13)) * corre, alto=40, ex=ex, br=(PALMO if int(t * 7) % 2 else APERTA) if corre else RIPOSO, costume="viaggio")


# =========================================================================================== scena 9
class Saluto(SalutoBase):
    """Come in ogni episodio; qui la luce si riaccende di colpo e volano via i carciofi."""
    n, CHI, SPARSO = "caravaggio9", "caravaggio", 13
    T0, DUR, RIT, INIZIO = 62., 8., 1., 4.35
    EFFETTI = [("click", .04, 1.2)] + [(e, t + (t > 3), g) for e, t, g in SalutoBase.EFFETTI]

    def cose(self):
        super().cose()
        return dict(pag0=carciofo(), pag1=carciofo(True), pag2=carciofo(), pag3=carciofo(True))

    def disegna(self, i):
        fr = super().disegna(i)
        k = (.012, .012, .35, .8)[i] if i < 4 else 1
        return fr if k == 1 else (fr * k).astype(np.uint8)
