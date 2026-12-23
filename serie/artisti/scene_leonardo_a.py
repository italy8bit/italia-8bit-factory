"""Leonardo, scene 2 (nascita) e 3 (bottega)."""
import math

import numpy as np

from serie.artisti import palco as P
from serie.artisti.scena import (APERTA, BLU, FERRO, INDICA, INK, LEGNO, ORO, RIPOSO, ROSSO, Scena, braccia, carta_geo, cartellino, cornice, macchia,
                                 persona, stampa, timbro, vuoto)


def cuore(lato=0, col=ROSSO):
    """lato 0 = intero, -1 / 1 = le due metà spezzate."""
    c = P.Carta(30, 28)
    t = np.linspace(0, 2 * math.pi, 60)
    x, y = 15 + .75 * 16 * np.sin(t) ** 3, 13 - .75 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    pts = list(zip(x, y))
    if lato:
        zig = [(15, 0), (12, 8), (18, 13), (12, 18), (15, 28)]
        from PIL import Image, ImageDraw
        c.poli(pts, col)
        m = Image.new("L", c.im.size, 0)
        lati = zig + ([(0, 28), (0, 0)] if lato < 0 else [(30, 28), (30, 0)])
        ImageDraw.Draw(m).polygon([(a * P.S * c.q, b * P.S * c.q) for a, b in lati], fill=255)
        c.im.putalpha(Image.composite(c.im.getchannel("A"), Image.new("L", c.im.size, 0), m))
    else:
        c.poli(pts, col)
    return c.fine(.8)


def borgo():
    c = P.Carta(76, 52)
    c.poli([(2, 50), (12, 41), (38, 35), (64, 41), (74, 50)], "#7a9a4a")
    for x, y, w, h, m in ((12, 30, 13, 14, "#e8c890"), (50, 30, 14, 14, "#dca870"), (24, 24, 14, 18, "#f0d8a8")):
        c.rett(x, y, x + w, y + h, m)
        c.poli([(x - 1.5, y), (x + w / 2, y - 6), (x + w + 1.5, y)], "#b0502e")
        c.rett(x + w / 2 - 1.5, y + 5, x + w / 2 + 1.5, y + 9, "#5a3020", ink=None)
    c.rett(39, 10, 49, 42, "#d8b078")
    for k in range(3):
        c.rett(39 + k * 3.9, 7, 41.2 + k * 3.9, 10.5, "#d8b078")
    c.rett(42.5, 17, 45.5, 22, "#5a3020", ink=None)
    for x in (8, 68):
        c.linea([(x, 46), (x, 38)], "#6a4020", 1.6)
        c.ell(x, 36, 5, 5, "#4a7a3a")
    return c.fine()


def spillo():
    c = P.Carta(16, 26)
    c.poli([(8, 25), (3.5, 12), (12.5, 12)], ROSSO)
    c.ell(8, 9, 6.5, 6.5, ROSSO)
    c.ell(8, 9, 2.6, 2.6, "#fbf0d0")
    return c.fine(.7)


def etichetta():
    c = P.Carta(120, 34)
    c.poli([(3, 17), (12, 4), (117, 4), (117, 30), (12, 30)], "#fbf0d0", sp=.8)
    c.ell(11, 17, 2, 2, INK)
    c.testo("HELLO, MY NAME IS", 66, 7, .62, "#8a6a4a", True)
    c.titolo("LEONARDO", 48, 17, .82, INK, True)
    c.titolo("DA VINCI", 94, 17, .66, ROSSO, True)
    return c.fine(.8)


class Nascita(Scena):
    n, T0, DUR = 2, 7., 9.
    esce = (230, 0)
    # il quadro della ruota resta fermo sullo schermo, poi la camera lo lascia e corre sulla mappa
    CAMERA = [(0, -320, 0, 0, 89, 0), (.12, -320, 0, 0, 89, 0), (.95, -6, 14, 214, 44, 6), (2.5, -4, 10, 196, 42, 2), (3.2, -24, -6, 200, 38, -8),
              (4.5, -24, -4, 186, 37, -4), (5.05, -14, 100, 206, 44, 6), (6.0, -14, 100, 190, 42, 2), (6.55, 8, 172, 232, 50, -4),
              (7.6, 8, 172, 218, 48, 0), (8.15, -24, 6, 206, 40, 4), (9, -24, 4, 190, 38, 0)]
    EFFETTI = [("whoosh", .15, .8), ("tick", 1.35, 1), ("tick", 1.5, 1), ("tick", 1.65, 1), ("tick", 1.8, 1), ("ping", 2.0, .7), ("pop", 3.2, 1), ("click", 3.5, 1),
               ("boom", 4.05, .5), ("whoosh", 4.7, .5), ("pop", 4.95, .8), ("pop", 5.1, .8), ("pop", 5.3, .7), ("scratch", 5.62, .5), ("whoosh", 6.15, .5),
               ("pop", 6.5, 1), ("whoosh", 7.85, .8), ("ping", 8.1, .8)]
    PALETTE = (.0, .6, 2.2, 3.8, 5.6, 7.0, 8.6)
    trema = (4.08,)
    V = (-40, -22)                                       # Vinci sul foglio

    def vista(self, t):
        d = P.FOC * (54.6 + 24) / 184 / 1.0               # distanza che ridà il quadro grande come nella ruota
        self.CAMERA[0] = (0, -320, -7.6, d, 89, 0)
        self.CAMERA[1] = (.12, -320, -7.6, d, 89, 0)
        v = P.chiavi(self.CAMERA, t)
        k = max(0, (t - self.DUR + .27) / .27) ** 2
        v[0] += k * self.esce[0]
        if t > 4.08:
            v[1] += 2 * math.exp(-(t - 4.08) * 9) * math.cos(t * 77)
        return v

    def cose(self):
        c, geo = carta_geo(11.09, 43.65, 116, 160, 330, 420, evidenzia="Toscana")
        self.geo = geo
        for lon, lat, n in ((11.256, 43.77, "FLORENCE"),):
            x, y = geo(lon, lat)
            c.ell(x + 165, y + 210, 2.4, 2.4, INK)
            c.titolo(n, x + 171, y + 207, .7, INK)
        r = np.random.default_rng(1)
        for _ in range(26):
            x, y = r.uniform(30, 300), r.uniform(30, 400)
            if abs(x - 165) < 70 and 130 < y < 400:
                continue
            c.ell(x, y, 3.4, 3.4, "#8aa050", sp=.4)
            c.linea([(x, y + 3), (x, y + 7)], "#6a4020", .9)
        C = dict(tavolo=P.legno(1000, 1100), mappa=c.piatta(), borgo=borgo(), spillo=spillo(), padre=persona("#8a2a3a", "#6a1a2a"),
                 madre=persona("#5a7a4a", "#6a4020", True), cuoreS=cuore(-1), cuoreD=cuore(1), cuore=cuore(), etichetta=etichetta(),
                 toscana=timbro("TUSCANY", 78, 20), macchia=macchia(), quadro=cornice("gioconda", 160 // 2, 240 // 2, 4), nota=cartellino(["NOT", "MARRIED"], 58, 28))
        for k, a in enumerate((2026, 1900, 1789, 1650, 1600, 1550, 1500, 1470, 1460, 1452)):
            C[f"anno{k}"] = cartellino([str(a)], 74, 30, INK if k < 9 else ROSSO, 1.9)
        c = P.Carta(60, 60)
        c.poli([(6, 57), (10, 34), (26, 17), (38, 13), (36, 6), (55, 15), (42, 30), (40, 21), (29, 25), (18, 38), (15, 57)], ROSSO)
        C["freccia"] = c.fine(.8)
        return C

    def mondo(self, t, C):
        fr, cam = vuoto(), self.cam(t)
        P.piano(fr, cam, C["tavolo"], -100, -80)
        vx, vy = self.V
        if t < 1.1:
            P.piano(fr, cam, C["quadro"], -320, 0, z=.2, scala=1)
        P.piano(fr, cam, C["mappa"], 0, 40)
        if 3.95 < t:
            stampa(fr, cam, C["toscana"], -24, 34, t, 3.98, -7, 1.0)
        if 1.05 < t < 3.1:
            k = int(np.clip((t - 1.3) / .07, 0, 9))
            su = P.molla((t - 1.1) / .3) if t < 2.85 else max(.02, 1 - (t - 2.85) / .2)
            P.popup(fr, cam, C[f"anno{k}"], -4, 20, su, 1.12 if k < 9 else 1.12 + .2 * math.exp(-(t - 1.93) * 8))
        P.popup(fr, cam, C["borgo"], vx, vy, P.molla((t - 3.05) / .35))
        if t > 3.3:
            z = 90 * max(0, 1 - (t - 3.3) / .2) ** 2
            P.popup(fr, cam, C["spillo"], vx + 7, vy + 8, 1, .9 + (.35 * math.exp(-(t - 8.1) * 5) if t > 8.1 else 0), z=z + .5)
        if 4.6 < t < 7.6:
            y = 116
            rotto = P.liscio((t - 5.6) / .25)
            P.popup(fr, cam, C["padre"], -44 - 8 * rotto, y, P.molla((t - 4.85) / .3), 1.05)
            P.popup(fr, cam, C["madre"], 16 + 8 * rotto, y, P.molla((t - 5.0) / .3), 1.05)
            if t > 5.2 and rotto <= 0:
                P.popup(fr, cam, C["cuore"], -14, y, P.molla((t - 5.2) / .3), .9, z=16)
            elif rotto > 0:
                g = 26 * rotto
                P.popup(fr, cam, C["cuoreS"], -14 - 5 * rotto, y, 1, .9, z=16 - 3 * rotto, gira=0)
                P.popup(fr, cam, C["cuoreD"], -14 + 5 * rotto, y, 1, .9, z=16 - 5 * rotto, gira=0)
                P.popup(fr, cam, C["nota"], -14, y + 20, P.molla((t - 5.65) / .3), .9)
        if t > 6.3:
            P.popup(fr, cam, C["etichetta"], 8, 190, P.molla((t - 6.4) / .3), .98)
        if t > 7.75:                                       # freccia dal nome al borgo
            P.popup(fr, cam, C["freccia"], vx - 18, vy + 44, P.molla((t - 8.0) / .3), .72)
        if 3.0 < t < 4.7 or t > 7.9:
            P.piano(fr, cam, C["macchia"], 10, vy + 18, 1, z=.4)
        return fr, cam

    def lupo(self, t):
        if 2.95 < t < 4.75 or t > 7.8:
            u = P.molla((t - 3.05) / .35) if t < 5 else 1
            ex = "sicuro" if t < 3.9 else "sorriso vero" if t < 5 else "capisci"
            br = braccia(RIPOSO, APERTA, (t - 3.6) / .25) if t < 5 else braccia(RIPOSO, INDICA, (t - 8.0) / .25)
            return dict(px=10, py=self.V[1] + 18, alto=max(4, 46 * u), ex=ex, br=br, costume="contadino")


# =========================================================================================== scena 3
def bottega(davanti):
    c = P.Carta(130, 92)
    if davanti:
        c.rett(4, 18, 126, 90, "#dca870")
        c.poli([(0, 18), (12, 4), (118, 4), (130, 18)], "#b0502e")
        for x in range(8, 124, 9):
            c.linea([(x + 3, 5), (x, 18)], "#8a3a20", .7)
        for x in (12, 92):
            c.rett(x, 32, x + 24, 56, "#5a3020")
            c.linea([(x + 12, 32), (x + 12, 56)], "#dca870", 1.4)
        c.poli([(48, 90), (48, 52), (53, 44), (65, 40), (77, 44), (82, 52), (82, 90)], "#6a3a20", sp=.9)
        c.linea([(65, 41), (65, 90)], "#3a1a10", .8)
        c.rett(26, 21, 104, 31, "#fbf0d0")
        c.titolo("VERROCCHIO", 65, 22.6, .82, INK, True)
    else:
        c.rett(2, 2, 128, 90, "#f0d8a8")
        for x in (8, 48, 88):
            c.poli([(x, 60), (x, 26), (x + 5, 15), (x + 16, 10), (x + 27, 15), (x + 32, 26), (x + 32, 60)], "#8ac0d0")
        c.poli([(48, 60), (48, 44), (58, 36), (70, 42), (80, 38), (80, 60)], "#7a9a4a")
        c.ell(64, 32, 9, 9, "#c8603a")                      # la cupola, dalla finestra
        c.rett(55, 33, 73, 44, "#f0d8a8")
        c.linea([(64, 23), (64, 18)], INK, 1)
        c.rett(2, 66, 128, 70, LEGNO)
        for k, x in enumerate(range(8, 124, 11)):
            c.rett(x, 60 - k % 3 * 2, x + 6, 66, ("#c83a28", "#3a80b0", "#e8b040", "#58a868")[k % 4])
    return c.fine()


def cavalletto():
    c = P.Carta(44, 62)
    for a, b in ((8, 4), (36, 40), (22, 22)):
        c.linea([(22, 4), (b, 60)], "#6a3a20", 2.4)
    c.rett(6, 12, 38, 46, "#fbf4e0")
    c.rett(4, 46, 40, 49, LEGNO)
    c.ell(22, 26, 6, 7, "#ecb890")
    c.poli([(13, 44), (15, 34), (22, 32), (29, 34), (31, 44)], "#3a80b0")
    c.poli([(15, 28), (16, 19), (22, 16), (28, 19), (29, 28), (26, 22), (18, 22)], "#8a5020")
    return c.fine()


def statua():
    c = P.Carta(30, 58)
    c.rett(5, 46, 25, 56, "#b0a898")
    c.poli([(9, 46), (8, 24), (13, 19), (19, 19), (23, 24), (20, 46)], "#7a9a8a")
    c.ell(15.5, 12, 5.5, 6.5, "#7a9a8a")
    c.linea([(22, 25), (27, 36), (24, 45)], "#4a6a5a", 1.6)
    return c.fine()


def modulo():
    c = P.pergamena(120, 150, 9)
    c.titolo("LEONARDO", 60, 14, .95, INK, True)
    c.linea([(12, 28), (108, 28)], "#a8804e", .8)
    c.testo("Married?", 14, 42, 1.0)
    c.testo("Children?", 14, 92, 1.0)
    return c.piatta()


def cuore_pieno(k):
    c = P.Carta(100, 92)
    t = np.linspace(0, 2 * math.pi, 80)
    f = 2.85
    pts = [(50 + f * 16 * math.sin(a) ** 3, 40 - f * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in t]
    from PIL import Image, ImageDraw
    c.poli(pts, "#fbf0d0", sp=1.2)
    m = Image.new("L", c.im.size, 0)
    ImageDraw.Draw(m).polygon([(a * P.S * c.q, b * P.S * c.q) for a, b in pts], fill=255)
    y0 = int((90 - 88 * k / 10) * P.S * c.q)
    col = Image.new("RGBA", c.im.size, (216, 67, 46, 255))
    ImageDraw.Draw(m).rectangle([0, 0, m.width, y0], fill=0)
    c.im.paste(col, (0, 0), m)
    c.d = ImageDraw.Draw(c.im)
    c.linea(pts + pts[:2], INK, 1.2)
    if k >= 5:
        c.titolo("CURIOSITY", 50, 36, .92, "#fff4d0", True)
    if k == 10:
        c.titolo("100%", 50, 50, 1.1, "#ffd860", True)
    return c.fine(1.2)


def icona(q):
    c = P.Carta(34, 32)
    if q == 0:                                            # uccello
        c.poli([(2, 10), (14, 14), (18, 4), (21, 14), (31, 12), (22, 20), (12, 21)], "#3a80b0")
    elif q == 1:                                          # ingranaggio
        c.poli([(17 + (13 if k % 4 < 2 else 9.5) * math.cos(k * math.pi / 16), 16 + (13 if k % 4 < 2 else 9.5) * math.sin(k * math.pi / 16)) for k in range(32)], ORO)
        c.ell(17, 16, 4, 4, "#fbf0d0")
    elif q == 2:                                          # occhio
        c.poli([(2, 16), (9, 8), (17, 5.5), (25, 8), (32, 16), (25, 24), (17, 26.5), (9, 24)], "#fbf4e0")
        c.ell(17, 16, 7, 7, "#58a868")
        c.ell(17, 16, 3.2, 3.2, INK)
    elif q == 3:                                          # foglia
        c.poli([(5, 28), (5, 14), (14, 5), (29, 3), (28, 17), (19, 26)], "#58a040")
        c.linea([(4, 30), (24, 8)], "#2a5a20", 1)
    else:                                                 # ali della macchina volante
        c.poli([(17, 12), (2, 6), (4, 16), (9, 15), (12, 20), (17, 19), (22, 20), (25, 15), (30, 16), (32, 6)], LEGNO)
        c.linea([(17, 8), (17, 26)], INK, 1.4)
    return c.fine(.9)


def farfalla(a):
    c = P.Carta(20, 18)
    w = 8 * a
    for s in (-1, 1):
        c.poli([(10, 9), (10 + s * w, 2), (10 + s * (w + 1), 8)], "#f0a030")
        c.poli([(10, 9), (10 + s * w, 10), (10 + s * w * .7, 16)], "#e06030")
    c.linea([(10, 4), (10, 14)], INK, 1.2)
    return c.fine(.6)


class Bottega(Scena):
    n, T0, DUR = 3, 16., 8.
    CAMERA = [(0, 0, 14, 232, 36, 10), (1.3, 0, 10, 224, 32, 5), (2.2, 0, 8, 232, 30, 0), (3.3, 0, 12, 204, 28, -6), (3.85, 200, 4, 226, 60, 0),
              (5.55, 200, 6, 210, 58, 0), (6.0, 400, 0, 236, 38, -8), (6.8, 400, 0, 228, 36, 0), (8, 400, 0, 212, 34, 4)]
    EFFETTI = [("pop", .5, .8), ("pop", 1.45, 1), ("whoosh", 2.15, .7), ("pop", 2.45, .8), ("pop", 2.55, .8), ("whoosh", 3.5, .6), ("boom", 4.2, .5),
               ("boom", 5.02, .5), ("whoosh", 5.65, .6), ("pop", 5.95, 1), ("riser", 6.0, .5), ("sparkle", 6.85, 1), ("pop", 6.9, .7), ("pop", 7.0, .7), ("pop", 7.1, .7)]
    PALETTE = (.8, 1.9, 3.0, 5.2, 6.3, 7.4)

    def cose(self):
        c = P.pergamena(290, 230, 11)
        r = np.random.default_rng(3)
        for _ in range(60):                                # pianta della città: isolati a inchiostro leggero
            x, y = r.uniform(12, 262), r.uniform(12, 205)
            c.rett(x, y, x + r.uniform(8, 18), y + r.uniform(6, 14), "#e4cc98", ink="#c0a068", sp=.4)
        c.poli([(0, 176), (80, 168), (160, 182), (290, 170), (290, 190), (160, 202), (80, 188), (0, 196)], "#8ab8c0", ink="#5a8a98")
        c.rett(78, 146, 212, 172, "#f4e4be", ink=INK, sp=.7)
        c.titolo("FLORENCE", 145, 152, 1.4, ROSSO, True)
        c2 = P.pergamena(150, 130, 13)
        C = dict(tavolo=P.legno(1050, 900), pianta=c.piatta(), facciata=bottega(True), dentro=bottega(False), cavalletto=cavalletto(), statua=statua(),
                 modulo=modulo(), no=timbro("NO", 34, 20, u=1.3), nessuno=timbro("NONE KNOWN", 92, 18, u=.8), foglio3=c2.piatta(), macchia=macchia(),
                 eta=cartellino(["TEENAGER!"], 72, 20, BLU, .85))
        C.update({f"cuore{k}": cuore_pieno(k) for k in range(11)})
        C.update({f"ico{k}": icona(k) for k in range(5)})
        C.update({f"farf{k}": farfalla((1, .6, .25)[k]) for k in range(3)})
        return C

    def farfalla_pos(self, t):
        if t < 5.6:
            return 18 + 10 * math.sin(t * 3), 30 + 4 * math.sin(t * 5), 46 + 6 * math.sin(t * 7)
        u = t - 5.6
        return min(446, 352 + 80 * u) + 5 * math.sin(t * 6), 22, 40 + 14 * min(1, u) + 6 * math.sin(t * 7)

    def mondo(self, t, C):
        fr, cam = vuoto(), self.cam(t)
        P.piano(fr, cam, C["tavolo"], 180, -120)
        if t < 4.2:
            P.piano(fr, cam, C["pianta"], 0, 0)
            if t > 2.0:
                P.popup(fr, cam, C["dentro"], 0, -28, 1, .88, piega=78)
                P.popup(fr, cam, C["statua"], 46, -8, P.molla((t - 2.4) / .3), .95)
                P.popup(fr, cam, C["cavalletto"], -36, 2, P.molla((t - 2.5) / .3), .95)
            if t < .1 + 3.9:
                apre = P.liscio((t - 2.05) / .45)
                su = P.molla((t - 1.4) / .3) * (1 + 1.42 * apre)
                if apre < .999:
                    P.popup(fr, cam, C["facciata"], 0, -10, su, .88, ombra=apre == 0)
            if .35 < t < 1.6:
                P.popup(fr, cam, C["eta"], -34, 14, P.molla((t - .45) / .3) * (1 if t < 1.4 else max(0, 1 - (t - 1.4) / .2)), .9)
            P.piano(fr, cam, C["macchia"], 6 if t > 2 else 26, 30, 1.0, z=.4)
        if t > 3.3:
            P.piano(fr, cam, C["modulo"], 200, 0)
            stampa(fr, cam, C["no"], 230, -28, t, 4.2, 8, 1.1)
            stampa(fr, cam, C["nessuno"], 198, 42, t, 5.0, -6, 1.05)
        if t > 5.4:
            P.piano(fr, cam, C["foglio3"], 400, 0)
            k = int(np.clip((t - 6.05) / .07, 0, 10))
            batte = 1 + .06 * max(0, math.sin(t * 4 * math.pi)) ** 4
            P.popup(fr, cam, C[f"cuore{k}"], 400, 2, P.molla((t - 5.9) / .32), .8 * batte)
            for q in range(5):
                u = t - 6.82 - q * .05
                if u > 0:
                    a = math.radians((200, 248, 292, 340, 270)[q])
                    r = 58 * P.molla(u / .4) * (1.0 if q < 4 else .95)
                    P.popup(fr, cam, C[f"ico{q}"], 400 + r * math.cos(a) * .92, 4, 1, .85, z=30 - r * math.sin(a) * .72 - 12 + 3 * math.sin(t * 5 + q), ombra=False)
            P.piano(fr, cam, C["macchia"], 362 + 74 * P.liscio((t - 5.7) / .9), 34, 1.0, z=.4)
        if t > 2.6 and (t < 4.2 or t > 5.5):
            x, y, z = self.farfalla_pos(t)
            P.popup(fr, cam, C[f"farf{(0, 1, 2, 1)[int(t * 15) % 4]}"], x, y, 1, .8, z=z, ombra=False)
        return fr, cam

    def lupo(self, t):
        if t < 1.95:
            return dict(px=26, py=30, alto=46, ex="sicuro", br=APERTA if t > .5 else RIPOSO, costume="pittore")
        if t < 4.1:
            ex = "sicuro" if t < 2.9 else "sorriso vero"
            return dict(px=6, py=30, alto=50, ex=ex, br=braccia(RIPOSO, INDICA, (t - 2.8) / .25), costume="pittore")
        if t > 5.4:
            u = P.liscio((t - 5.7) / .9)
            return dict(px=362 + 74 * u, py=34, alto=48, z=6 * abs(math.sin(t * 9)) * (u < 1), ex="sorriso vero" if t > 6.7 else "sicuro",
                        br=INDICA if t < 6.8 else APERTA, costume="pittore")
