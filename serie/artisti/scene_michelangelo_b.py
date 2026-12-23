"""Michelangelo, scene 2 (nascita), 3 (giardino dei Medici) e 4 (Pietà)."""
import math

import numpy as np

from serie.artisti import palco as P
from serie.artisti.marmo import PH, blocco, bordo, pieta
from serie.artisti.opere import curva
from serie.artisti.scena import (APERTA, INDICA, INK, LANCIO, LEGNO, ORO, PALMO, RIPOSO, ROSSO, braccia, carta_geo, cartellino, cornice, fumo, macchia, stampa, timbro)
from serie.artisti.scene_caravaggio_b import ideale
from serie.artisti.scene_leonardo_a import borgo, bottega, cavalletto, cuore, spillo
from serie.artisti.scene_michelangelo_a import Chiara, attrezzi, fondale

CIELO = (np.linspace(0, 1, P.H)[:, None, None] * np.array((150., 205., 240.)) + (1 - np.linspace(0, 1, P.H))[:, None, None] * np.array((44., 120., 200.))).astype(np.float32)


def foglio(w, h, seme):
    return P.pergamena(w, h, seme, (250, 244, 226), (226, 206, 168))


def pennello():
    c = P.Carta(8, 40)
    c.linea([(4, 14), (4, 38)], "#a8683a", 2)
    c.rett(2.4, 10, 5.6, 15, "#c8ccd4", sp=.4)
    c.poli([(2.4, 10), (1.8, 6), (4, 1), (6.2, 6), (5.6, 10)], ROSSO, sp=.4)
    return c.fine(.5)


class Nascita(Chiara):
    n, T0, DUR = "michelangelo2", 7., 9.
    CAMERA = [(0, -320, 0, 0, 89, 0), (.12, -320, 0, 0, 89, 0), (.95, 0, 14, 236, 46, 5), (3.6, 0, 10, 216, 42, 0), (5.0, 2, 8, 206, 40, -3), (5.55, 330, 8, 232, 24, 5), (6.8, 330, 8, 218, 22, 0),
              (7.8, 330, 8, 212, 22, -2), (9, 330, 8, 196, 20, -4)]
    EFFETTI = [("whoosh", .15, .8), ("pop", 1.0, .8), ("tick", 1.66, 1), ("tick", 1.82, 1), ("tick", 1.98, 1), ("tick", 2.14, 1), ("ping", 2.3, .8), ("pop", 3.9, 1), ("click", 4.15, 1),
               ("boom", 4.3, .4), ("whoosh", 5.1, .7), ("pop", 5.5, .8), ("scratch", 5.9, .5), ("scratch", 6.4, .5), ("swish", 7.0, 1), ("boom", 8.0, 1.1), ("ping", 8.2, .7), ("pop", 8.25, .8), ("pop", 8.4, .7)]
    PALETTE = (.0, .6, 1.8, 3.2, 4.6, 6.2, 7.4, 8.6)
    trema = (4.32, 8.02)
    CADE = 8.0

    def vista(self, t):
        self.CAMERA[0] = (0, -320, -7.6, P.FOC * (54.6 + 24) / 184, 89, 0)
        self.CAMERA[1] = (.12, *self.CAMERA[0][1:])
        v = P.chiavi(self.CAMERA, t)
        v[0] += max(0, (t - self.DUR + .27) / .27) ** 2 * 230
        for b in self.trema:
            if t > b:
                v[1] += 2.4 * math.exp(-(t - b) * 9) * math.cos(t * 77)
        return v

    def cose(self):
        c, geo = carta_geo(11.75, 43.55, 116, 160, 330, 420, evidenzia="Toscana", seme=15)
        self.V = geo(11.985, 43.64)
        C = dict(tavolo=P.legno(1300, 1000), mappa=c.piatta(), f2=foglio(240, 200, 17).piatta(), quadro=cornice("creazione", 80, 120, 4), borgo=borgo(), spillo=spillo(),
                 nome=timbro("CAPRESE", 82, 22, u=1.1), bottega=bottega(False), cavalletto=cavalletto(), pennello=pennello(), blocco=bordo(blocco()), cuore=cuore(), macchia=macchia())
        for k, a in enumerate((1600, 1550, 1500, 1480, 1475)):
            C[f"anno{k}"] = cartellino([str(a)], 74, 30, INK if k < 4 else ROSSO, 1.9)
        C.update({f"polv{k}": fumo(k, "#eef0f8") for k in range(3)})
        return C

    def scenario(self, t, C, fr, cam):
        fr[:] = CIELO
        P.piano(fr, cam, C["tavolo"], 0, -60)
        if t < 1.1:
            P.piano(fr, cam, C["quadro"], -320, 0, z=.2)
        P.piano(fr, cam, C["mappa"], 0, 10)
        vx, vy = self.V
        if 1.2 < t < 6:
            k = int(np.clip((t - 1.66) / .16, 0, 4))
            P.popup(fr, cam, C[f"anno{k}"], -4, 74, P.molla((t - 1.35) / .3), .95 + (.2 * math.exp(-(t - 2.3) * 8) if k == 4 else 0), piega=64)
        if 3.5 < t < 6:
            stampa(fr, cam, C["nome"], vx - 22, vy + 36, t, 4.28, -6, .8)
            P.popup(fr, cam, C["borgo"], vx - 14, vy, P.molla((t - 3.85) / .35), .74)
            if t > 4.0:
                P.popup(fr, cam, C["spillo"], vx + 12, vy + 8, 1, .8, z=90 * max(0, 1 - (t - 4.0) / .2) ** 2 + .5)
        if 1.0 < t < 5.6:
            P.piano(fr, cam, C["macchia"], -34, 22, .9, z=.4)
        if t > 4.8:
            P.piano(fr, cam, C["f2"], 330, 10)
            P.popup(fr, cam, C["bottega"], 330, -34, P.molla((t - 5.2) / .35), 1.1, piega=80)
            P.popup(fr, cam, C["cavalletto"], 300, 6, P.molla((t - 5.4) / .3), .84, piega=78)
            P.piano(fr, cam, C["macchia"], self.dove(t), 26, .9, z=.4)
            if t > self.CADE - .28:                                           # il blocco piove dal cielo
                u = min(1, (t - self.CADE + .28) / .28)
                P.popup(fr, cam, C["blocco"], 356, 16, 1, .31, piega=82, z=130 * (1 - u * u))

    def dove(self, t):
        return 326 + 10 * P.liscio((t - 8.15) / .2)

    def davanti(self, t, C, fr, cam):
        fatto = False
        if 5.6 < t < 7.8:
            if t < 6.98:
                w = 2.5 * math.sin(t * 15)
                P.popup(fr, cam, C["pennello"], 313 + w, 27, 1, .62, piega=84, z=17 + .5 * w, ombra=False)
            else:                                                             # il pennello vola via
                u = t - 6.98
                P.popup(fr, cam, C["pennello"], 313 - 110 * u, 27 + 50 * u, 1, .62, piega=84 + 200 * u, z=17 + 150 * u - 170 * u * u, ombra=False, gira=0)
            fatto = True
        if t > 8.2:
            for k, (dx, b) in enumerate(((-22, 8.2), (2, 8.32), (-10, 8.46))):
                u = t - b
                if u > 0:
                    P.popup(fr, cam, C["cuore"], 350 + dx + 2 * math.sin(t * 7 + k), 28, 1, .34 * P.molla(u / .25) + .01, piega=84, z=48 + 14 * u + k * 4, ombra=False)
                    fatto = True
        if self.CADE < t < self.CADE + .7:
            u = t - self.CADE
            for k in range(8):
                a = k * .785
                P.popup(fr, cam, C[f"polv{k % 3}"], 356 + 34 * (1 - math.exp(-u * 5)) * math.cos(a), 20 + 5 * math.sin(a), 1, .3 + .5 * u, piega=84, z=2, op=max(0, .9 - u * 1.3), ombra=False)
            fatto = True
        return fatto

    def lupo(self, t):
        if 1.0 < t < 5.6:
            ex = "sicuro" if t < 2.3 else "sorriso vero" if t < 4 else "sicuro"
            return dict(px=-34, py=22, alto=max(4, 46 * P.molla((t - 1.05) / .3)), ex=ex, br=braccia(RIPOSO, INDICA, (t - 3.9) / .25), costume="garzone")
        if t > 4.9:
            ex = "sicuro" if t < 6.5 else "odio amo" if t < 7.2 else "sicuro" if t < 7.9 else "sorpreso" if t < 8.15 else "sorriso vero"
            br = PALMO if t < 6.85 else LANCIO if t < 7.05 else RIPOSO if t < 8.15 else APERTA
            return dict(px=self.dove(t), py=26, alto=46, ex=ex, br=br, costume="pittore" if t < 7.0 else "scultore")


# =========================================================================================== scena 3
def loggia():
    c = fondale(330, 200, seme=9)
    for k in range(7):                                                        # siepi tonde
        c.ell(20 + k * 48, 176, 32, 24, ("#4f8f4a", "#5fa055")[k % 2])
    c.rett(20, 84, 310, 100, "#f4ead8")
    for k in range(6):
        x = 24 + k * 47
        c.rett(x, 100, x + 7, 200, "#e6e8f0")
        c.rett(x - 2, 98, x + 9, 103, "#f6f6fa")
        if k < 5:
            c.poli([(x + 7, 126)] + [(x + 27 + 20 * math.cos(a), 126 - 20 * math.sin(a)) for a in np.linspace(math.pi, 0, 14)] + [(x + 47, 126), (x + 47, 100), (x + 7, 100)], "#f4ead8")
    c.poli([(14, 84), (24, 72), (306, 72), (316, 84)], "#c8603a")
    return c.fine(1.4)


def lorenzo():
    c = P.Carta(36, 62)
    c.poli(curva([(8, 30), (18, 25), (28, 30), (33, 60), (3, 60)]), "#a8283a")
    c.poli([(15, 28), (21, 28), (21.6, 60), (14.4, 60)], "#d8a840", sp=.5)
    c.linea([(8, 34), (5, 46)], "#7a1a2a", 1), c.linea([(28, 34), (31, 46)], "#7a1a2a", 1)
    c.poli(curva([(10, 11), (18, 6), (26, 11), (27.4, 25), (22, 24), (14, 24), (8.6, 25)]), "#2a1a18")
    c.ell(18, 17, 6.6, 7.8, "#e8b088")
    c.poli(curva([(10.6, 12), (18, 8.4), (25.4, 12), (21, 11.6), (15, 11.6)]), "#2a1a18", ink=None)
    c.poli(curva([(9, 9), (12, 3), (24, 3), (27, 9), (18, 7.4)]), "#a8283a")
    for x in (15.2, 20.8):
        c.ell(x, 16.6, .9, 1.1, INK, ink=None), c.linea([(x - 1.6, 14.2), (x + 1.6, 14)], INK, .6)
    c.linea([(18, 17), (19.4, 20), (17.6, 20.4)], "#9a5a38", .6), c.linea([(15.6, 22.6), (18, 23.2), (20.6, 22.4)], INK, .6)
    return c.fine(.9)


def pagella(k):
    """k = righe già scritte."""
    c = P.Carta(104, 72)
    c.rett(2, 2, 102, 70, "#fbf6e4", sp=.8)
    c.titolo("REPORT CARD", 52, 7, 1.0, "#2f5f9f", True)
    c.linea([(9, 20), (95, 20)], "#2f5f9f", .8)
    for j, (a, v, col) in enumerate((("TALENT", "10", "#3a8a4a"), ("AMBITION", "10", "#3a8a4a"), ("SATISFIED", "0", ROSSO))):
        y = 26 + j * 14
        c.titolo(a, 9, y, .86, INK)
        if k > j:
            c.titolo(v, 86, y - 1.4, 1.15, col, True)
            if v == "0":
                c.linea([(86 + 9 * math.cos(q), y + 3 + 6.4 * math.sin(q)) for q in np.linspace(.4, 6.9, 40)], ROSSO, .9)
    return c.fine(.9)


def schizzo(rotto=0):
    """Il suo disegno (una mano perfetta), poi scarabocchiato, poi appallottolato."""
    if rotto == 2:
        c = P.Carta(20, 18)
        c.poli([(3, 6), (8, 2), (13, 3), (18, 7), (17, 13), (12, 16.6), (6, 15.6), (2, 11)], "#f6eed8", sp=.6)
        for a in ([(4, 7), (9, 8), (8, 13)], [(9, 8), (14, 5)], [(9, 8), (15, 11), (12, 15)]):
            c.linea(a, "#b8a478", .6)
        return c.fine(.6)
    c = P.Carta(40, 48)
    c.rett(1.5, 1.5, 38.5, 46.5, "#fbf6e4", sp=.7)
    o = "#7a4a34"
    c.linea(curva([(15, 45), (15, 34), (11, 27), (9, 21), (11.6, 20.6), (15, 26), (14.4, 12), (16.6, 9), (18.4, 12), (19, 22), (20, 7.6), (22.4, 6), (24, 8), (23.4, 22), (26, 9.6), (28.4, 9.4),
                          (28.8, 12), (27, 24), (30, 16.4), (32, 16.6), (31.6, 21), (28.6, 31), (26, 36), (26, 45)], False), o, 1)
    for a in ([(16, 27), (20, 25.4), (25, 27)], [(17, 32), (21, 30)], [(18.4, 15), (17, 15)], [(23.6, 14), (21, 14)]):
        c.linea(curva(a, False), o, .5)
    if rotto:
        c.linea(curva([(5, 8), (34, 16), (6, 22), (35, 28), (7, 34), (33, 41)], False), ROSSO, 2)
    return c.fine(.7)


class Medici(Chiara):
    n, T0, DUR = "michelangelo3", 16., 7.
    X2 = 330
    CAMERA = [(0, 0, 0, 250, 22, 5, 10), (1.2, 0, 2, 232, 21, 0, 10), (3.3, 0, 4, 214, 20, -3, 10), (3.85, 328, 4, 238, 22, 5, 22), (5.2, 328, 6, 228, 22, 0, 22), (7, 328, 8, 218, 22, -3, 22)]
    EFFETTI = [("whoosh", 0, .6), ("pop", .3, 1), ("pop", .5, .8), ("steps", .9, .7), ("pop", 2.4, 1), ("ping", 2.6, .6), ("whoosh", 3.45, .7), ("pop", 3.9, .8), ("ping", 4.1, .9), ("ping", 4.7, .9),
               ("scratch", 5.45, .8), ("click", 5.6, 1), ("dundun", 5.62, .5), ("swish", 6.0, .9), ("pop", 6.35, .8)]
    PALETTE = (.6, 1.8, 3.0, 4.3, 5.2, 5.8, 6.5)
    STRAPPA, LANCIA = 5.45, 5.98

    def cose(self):
        C = dict(tavolo=P.legno(1300, 900), f1=foglio(260, 190, 21).piatta(), f2=foglio(260, 190, 22).piatta(), loggia=loggia(), lorenzo=lorenzo(), busto=ideale(), macchia=macchia(),
                 nome=cartellino(["LORENZO", "DE' MEDICI"], 84, 32, ROSSO, 1.05), palla=schizzo(2))
        C.update({f"pag{k}": pagella(k) for k in range(4)})
        C.update({f"sch{k}": schizzo(k) for k in range(2)})
        return C

    def scenario(self, t, C, fr, cam):
        fr[:] = CIELO
        P.piano(fr, cam, C["tavolo"], 160, 100)
        P.popup(fr, cam, C["loggia"], 0 if t < 3.6 else 330, -52, 1, 1, piega=88, ombra=False)
        if t < 3.9:
            P.piano(fr, cam, C["f1"], 0, 30)
            for x, b in ((-50, .25), (52, .4)):
                P.popup(fr, cam, C["busto"], x, -16, P.molla((t - b) / .35), .82, piega=84)
            P.popup(fr, cam, C["lorenzo"], -14, 4, P.molla((t - .5) / .35), 1.06, piega=82, z=1.2 * abs(math.sin(t * 5)))
            P.popup(fr, cam, C["nome"], -14, 44, P.molla((t - 2.38) / .3), .86, piega=68)
            P.piano(fr, cam, C["macchia"], self.entra_x(t), 24, .9, z=.4)
        if t > 3.3:
            P.piano(fr, cam, C["f2"], 330, 30)
            k = 0 if t < 4.05 else 1 if t < 4.65 else 2 if t < 5.6 else 3
            P.popup(fr, cam, C[f"pag{k}"], 320, -6, P.molla((t - 3.8) / .32), .92, piega=82, z=30)
            n = 5 + (t > 6.36)
            for j in range(n):                                                # la pila dei "non va bene"
                P.popup(fr, cam, C["palla"], 294 + (j % 3) * 9 + (j // 3) * 4, 40 + (j % 2) * 3, P.molla((t - 3.9 - j * .05) / .3) if j < 5 else 1, .56, piega=80, z=(j // 3) * 7)
            P.piano(fr, cam, C["macchia"], 360, 34, .9, z=.4)

    def entra_x(self, t):
        return 78 - 46 * P.liscio((t - .8) / .8)

    def davanti(self, t, C, fr, cam):
        if t < 4.4:
            return False
        if t < self.LANCIA:
            P.popup(fr, cam, C["sch1" if t > self.STRAPPA + .1 else "sch0"], 337, 38, 1, .01 + .74 * P.molla((t - 4.45) / .3), piega=84, z=5, ombra=False)
        elif t < 6.36:
            u = (t - self.LANCIA) / .38
            P.popup(fr, cam, C["palla"], 337 - 34 * u, 38 + 4 * u, 1, .56, piega=84, z=14 + 60 * u * (1 - u) - 2 * u, ombra=False, gira=400 * u)
        elif t > 6.5:                                                         # e ricomincia da capo
            P.popup(fr, cam, C["sch0"], 337, 38, 1, .01 + .74 * P.molla((t - 6.5) / .28), piega=84, z=5, ombra=False)
        else:
            return False

    def lupo(self, t):
        if t < 3.6:
            x = self.entra_x(t)
            ex = "sicuro" if t < 2.4 else "sorriso vero"
            return dict(px=x, py=24, z=3 * abs(math.sin(t * 13)) * (.8 < t < 1.55), alto=40, ex=ex, br=braccia(RIPOSO, APERTA, (t - 1.7) / .25), costume="elegante")
        ex = "sicuro" if t < 5.2 else "imbronciato" if t < 5.6 else "arrabbiato" if t < 6.3 else "determinato"
        return dict(px=360, py=34, alto=44, ex=ex, br=PALMO if t < self.LANCIA - .1 else LANCIO if t < 6.2 else PALMO, costume="elegante")


# =========================================================================================== scena 4
def nicchia():
    w, h = 300, 220
    c = P.Carta(w, h)
    c.rett(0, 0, w, h, "#24407a", ink=None)
    for x in range(0, w, 30):
        c.rett(x, 0, x + 15, h, "#284684", ink=None)
    arco = lambda r, y: [(150 - r, h), (150 - r, y)] + [(150 + r * math.cos(a), y - r * math.sin(a)) for a in np.linspace(math.pi, 0, 30)] + [(150 + r, h)]
    for r, col in ((82, "#e8c070"), (77, "#f6ecd8"), (69, "#d8b060")):
        c.poli(arco(r, 104), col)
    c.poli(arco(65, 104), "#3a68b0")
    for k in range(5):
        c.poli(arco(56 - k * 10, 108), ("#4274bc", "#4c82ca", "#5a92d6", "#6ca4e2", "#82b8ee")[k], ink=None)
    return c.fine(1.4)


def targa(k):
    """La firma, scolpita lettera per lettera su un pezzo di marmo."""
    c = P.Carta(120, 30)
    c.rett(2, 2, 118, 28, "#eceef6", sp=.9, ink="#6a7296")
    c.rett(4.6, 4.6, 115.4, 25.4, "#dde0ec", ink=None)
    s = "MICHELANGELO"
    for d, col in ((.7, "#ffffff"), (0, "#58608a")):
        for j, q in enumerate(s[:k]):
            c.titolo(q, 13 + j * 8.6 + d, 10.6 + d, 1.18, col, True)
    return c.fine(.9)


class Pieta(Chiara):
    n, T0, DUR = "michelangelo4", 23., 6.
    CAMERA = [(0, 0, 0, 262, 13, 4, 46), (1.0, 0, 0, 246, 12, 1, 46), (2.3, -6, 0, 176, 11, -4, 48), (3.0, -6, 0, 168, 11, -5, 48), (3.7, -4, 0, 258, 12, 0, 42), (6, -4, 0, 244, 12, 3, 42)]
    EFFETTI = [("whoosh", 0, .4), ("choir", .4, .7), ("sparkle", 1.9, .5)] + [("click", 3.75 + k * .125, .9) for k in range(12)] + [("ping", 5.3, .9)]
    PALETTE = (.4, 1.2, 2.2, 3.0, 4.2, 5.5)

    def lampada(self, t):
        return .74, .36, 180, 230, 1.

    def tinta(self, t):                                                       # la pietra fredda si scalda
        k = P.liscio((t - 1.5) / 1.0)
        return np.array((.84, .95, 1.1)) * (1 - k) + np.array((1.07, 1., .92)) * k

    def cose(self):
        C = dict(tavolo=P.legno(1100, 800), foglio=foglio(270, 190, 31).piatta(), nicchia=nicchia(), pieta=bordo(pieta()), macchia=macchia())
        C.update({f"t{k}": targa(k) for k in range(13)})
        C.update({f"polv{k}": fumo(k, "#eef0f8") for k in range(3)})
        return C

    def scenario(self, t, C, fr, cam):
        fr[:] = np.array((30., 52., 100.))
        P.piano(fr, cam, C["tavolo"], 0, 120)
        P.popup(fr, cam, C["nicchia"], 0, -46, 1, 1, piega=88, ombra=False)
        P.piano(fr, cam, C["foglio"], 0, 40)
        P.piano(fr, cam, C["macchia"], 0, -4, 3.4, z=.3)
        P.popup(fr, cam, C["pieta"], 0, 0, 1, .8, piega=87, ombra=False)
        if t > 3.3:
            k = int(np.clip((t - 3.75) / .125 + 1, 0, 12))
            P.popup(fr, cam, C[f"t{k}"], 10, 30, P.molla((t - 3.4) / .3), .74, piega=74)
            if 3.75 < t < 5.3:
                u = (t - 3.75) % .125 / .125
                P.popup(fr, cam, C["polv0"], 10 - 40 + 6.4 * k, 33, 1, .12 + .2 * u, piega=80, z=16 + 5 * u, op=1 - u, ombra=False)
        if t < 1.7 or t > 3.2:
            P.piano(fr, cam, C["macchia"], -48, 44, .8, z=.4)

    def lupo(self, t):
        if 1.75 < t < 3.15:
            return None
        u = 1 - P.liscio((t - 1.45) / .25) if t < 2 else P.molla((t - 3.2) / .3)
        ex = "sicuro" if t < 2 else "sorriso vero" if t < 5.2 else "capisci"
        return dict(px=-48, py=44, alto=max(3, 36 * u), ex=ex, br=RIPOSO if t < 5.2 else INDICA, costume="scultore")
