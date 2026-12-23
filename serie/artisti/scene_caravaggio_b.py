"""Caravaggio, scene 2 (nascita), 3 (guai) e 4 (persone vere)."""
import math

import numpy as np

from serie.artisti import palco as P
from serie.artisti.luce import Buia, tavolo_scuro
from serie.artisti.opere import curva
from serie.artisti.scena import (APERTA, FERRO, FPS, INDICA, INK, LANCIO, LEGNO, ORO, PALMO, RIPOSO, ROSSO, braccia, carta_geo, cartellino, cornice, fumo, macchia,
                                 stampa, timbro)
from serie.artisti.scene_leonardo_a import cavalletto, spillo

SCURA = dict(chiaro=(226, 204, 160), scuro=(172, 132, 84))                  # la pergamena di questo episodio


def foglio(w, h, seme):
    return P.pergamena(w, h, seme, SCURA["chiaro"], SCURA["scuro"])


def etichetta():
    c = P.Carta(120, 50)
    c.poli([(3, 25), (14, 4), (117, 4), (117, 46), (14, 46)], "#fbf0d0", sp=.8)
    c.ell(12, 25, 2.2, 2.2, INK)
    c.testo("HELLO, MY NAME IS", 66, 8, .7, "#8a6a4a", True)
    c.titolo("MICHELANGELO", 67, 18, 1.0, INK, True)
    c.titolo("MERISI", 67, 31, 1.0, INK, True)
    return c.fine(.8)


def castello():
    """Milano: mura rosse, torre al centro."""
    c = P.Carta(84, 62)
    c.rett(6, 28, 78, 60, "#b8583a")
    for x in range(6, 78, 8):
        c.rett(x, 24, x + 5, 28.5, "#b8583a")
    for x in (2, 66):
        c.rett(x, 18, x + 16, 60, "#a04a30")
        for k in range(3):
            c.rett(x + k * 6, 14, x + 4 + k * 6, 18.5, "#a04a30")
    c.rett(33, 14, 51, 60, "#c4644a")
    c.rett(36, 6, 48, 14, "#b8583a")
    c.poli([(34.5, 6), (42, 1.5), (49.5, 6)], "#6a3a30")
    c.poli([(37, 60), (37, 48), (42, 42), (47, 48), (47, 60)], "#3a1a14")
    for x, y in ((40.5, 20), (9, 28), (73, 28), (24, 38), (58, 38)):
        c.rett(x, y, x + 3, y + 6, "#3a1a14", ink=None)
    return c.fine()


def aureola():
    c = P.Carta(34, 14)
    for r, col, s in ((0, "#8a5a10", 3), (0, "#ffd860", 2)):
        c.linea([(17 + 14 * math.cos(a), 7 + 4.6 * math.sin(a)) for a in np.linspace(0, 6.4, 50)], col, s)
    return c.piatta()


def corna():
    c = P.Carta(44, 20)
    for s in (-1, 1):
        c.poli([(22 + s * x, y) for x, y in curva([(8, 19), (15, 15), (18, 8), (16, 1), (12, 8), (5, 12)])], "#d8301e", sp=.9)
    return c.fine(.7)


class Nascita(Buia):
    n, T0, DUR = "caravaggio2", 7., 10.
    CAMERA = [(0, -320, 0, 0, 89, 0), (.12, -320, 0, 0, 89, 0), (.95, 0, 116, 224, 40, 5), (2.3, 0, 116, 212, 38, 0), (3.1, 0, 116, 208, 38, -2),
              (3.9, 4, -18, 214, 40, 6), (6.6, 4, -14, 196, 37, -3), (7.15, 330, 4, 216, 30, 5), (8.3, 330, 4, 206, 28, 0), (10, 330, 6, 184, 26, -4)]
    EFFETTI = [("whoosh", .15, .8), ("pop", .95, 1), ("scratch", 1.85, .5), ("boom", 2.45, .8), ("whoosh", 3.2, .6), ("pop", 3.95, 1), ("click", 4.25, 1),
               ("tick", 4.75, 1), ("tick", 4.9, 1), ("tick", 5.05, 1), ("ping", 5.25, .7), ("whoosh", 6.7, .7), ("pop", 7.2, .8), ("sparkle", 7.72, .7), ("pop", 7.75, .7),
               ("scratch", 8.4, .5), ("dundun", 8.75, .6), ("pop", 8.82, 1)]
    PALETTE = (.0, .6, 1.6, 2.8, 4.6, 5.8, 7.9, 9.0)
    trema = (2.46, 8.84)
    esce = (230, 0)

    def vista(self, t):
        self.CAMERA[0] = (0, -320, -7.6, P.FOC * (54.6 + 24) / 184, 89, 0)   # ridà il quadro grande come nella ruota
        self.CAMERA[1] = (.12, *self.CAMERA[0][1:])
        v = P.chiavi(self.CAMERA, t)
        v[0] += max(0, (t - self.DUR + .27) / .27) ** 2 * self.esce[0]
        for b in self.trema:
            if t > b:
                v[1] += 2 * math.exp(-(t - b) * 9) * math.cos(t * 77)
        return v

    def lampada(self, t):
        k = P.liscio((t - .1) / .8)                                           # dalla luce della ruota alla lampada
        return 1 - .6 * k, .74 * k, 180, 262, 1.

    def cose(self):
        c, geo = carta_geo(9.35, 45.15, 116, 160, 330, 420, evidenzia="Lombardia", seme=5)
        for n, lon, lat in (("CARAVAGGIO", 9.64, 45.50),):
            pass                                                              # il paese da cui viene il nome: non detto nel video, quindi non scritto
        self.V = geo(9.19, 45.464)
        b = foglio(220, 230, 12)
        b.linea([(12, 116), (208, 116)], "#a8804e", .6)
        C = dict(tavolo=tavolo_scuro(1200, 1000), mappa=c.piatta(), quadro=cornice("medusa", 80, 120, 4), etichetta=etichetta(), milano=castello(), spillo=spillo(),
                 vero=cartellino(["CARAVAGGIO"], 108, 26, ROSSO, 1.4), nome=timbro("MILAN", 60, 22, u=1.1), bottega=b.piatta(), cavalletto=cavalletto(),
                 pittore=cartellino(["PAINTER"], 60, 18, INK, .95), guaio=cartellino(["TROUBLEMAKER"], 94, 20, ROSSO, 1.0), aureola=aureola(), corna=corna(), macchia=macchia())
        for k, a in enumerate((1600, 1590, 1580, 1571)):
            C[f"anno{k}"] = cartellino([str(a)], 64, 26, INK if k < 3 else ROSSO, 1.6)
        r = P.Carta(100, 4)
        r.linea([(1, 2.4), (30, 1.4), (62, 2.6), (99, 1.6)], ROSSO, 2)
        C["riga"] = r.piatta()
        return C

    def scenario(self, t, C, fr, cam):
        P.piano(fr, cam, C["tavolo"], 0, -80)
        if t < 1.1:
            P.piano(fr, cam, C["quadro"], -320, 0, z=.2)
        P.piano(fr, cam, C["mappa"], 0, 10)
        P.piano(fr, cam, C["bottega"], 330, 10)
        vx, vy = self.V
        if .7 < t < 3.9:                                                      # il nome vero, poi l'adesivo
            su = P.molla((t - .95) / .3)
            P.popup(fr, cam, C["etichetta"], 0, 140, su, .98, piega=70)
            for k, z in ((0, 27.5), (1, 14.5)):
                u = min(1, max(0, (t - 1.85 - k * .14) / .16))
                if u and su > .5:
                    a = math.radians(70)
                    P.quad(fr, cam, C["riga"], (-46, 140.4 - z * math.cos(a), z * math.sin(a) + 2), (108, 0, 0), (0, 4 * math.cos(a), -4 * math.sin(a)), u1=u)
            v = min(1, (t - 2.36) / .1)
            if v > 0:
                P.popup(fr, cam, C["vero"], 2, 143, 1, 1.9 - .86 * v, piega=70, z=8, op=v, ombra=False, gira=0)
        if t > 3.3:
            stampa(fr, cam, C["nome"], vx - 30, vy + 38, t, 4.12, -7)
            P.popup(fr, cam, C["milano"], vx - 26, vy - 4, P.molla((t - 3.9) / .35), .8)
            if t > 4.1:
                P.popup(fr, cam, C["spillo"], vx + 4, vy + 6, 1, .9, z=90 * max(0, 1 - (t - 4.1) / .2) ** 2 + .5)
            if t > 4.7:
                k = int(np.clip((t - 4.75) / .15, 0, 3))
                P.popup(fr, cam, C[f"anno{k}"], 2, vy + 66, P.molla((t - 4.7) / .3), 1.06 + (.2 * math.exp(-(t - 5.2) * 8) if k == 3 else 0))
        if 3.6 < t < 7:
            P.piano(fr, cam, C["macchia"], 38, vy + 22, .9, z=.4)
        if t > 6.6:
            P.popup(fr, cam, C["cavalletto"], 300, -4, P.molla((t - 7.0) / .3), 1.12)
            if t < 8.45:
                P.popup(fr, cam, C["pittore"], 328, 56, P.molla((t - 7.65) / .3) * (1 - P.liscio((t - 8.3) / .15)), 1)
            P.popup(fr, cam, C["guaio"], 328, 56, P.molla((t - 8.75) / .3), 1)
            P.piano(fr, cam, C["macchia"], 354, 22, .9, z=.4)

    def davanti(self, t, C, fr, cam):
        if t < 7.7:
            return False
        if t < 8.95:                                                          # aureola... poi le corna
            giu = max(0, t - 8.5)
            P.popup(fr, cam, C["aureola"], 354 + 30 * giu, 22.5, 1, min(1, P.molla((t - 7.72) / .3)) + .01, z=57 + math.sin(t * 5) - 260 * giu * giu, ombra=False,
                    gira=120 * giu)
        if t > 8.8:
            P.popup(fr, cam, C["corna"], 354, 22.5, 1, .8 * P.molla((t - 8.82) / .25) + .01, z=43, ombra=False)

    def lupo(self, t):
        if 3.75 < t < 6.95:
            ex = "sicuro" if t < 5.2 else "sorriso vero"
            return dict(px=38, py=self.V[1] + 22, alto=max(4, 44 * P.molla((t - 3.85) / .3)), ex=ex, br=braccia(RIPOSO, INDICA, (t - 4.2) / .25), costume="garzone")
        if t > 6.6:
            ex = "sorriso vero" if t < 8.45 else "sicuro" if t < 8.75 else "capisci"
            return dict(px=354, py=22, alto=50, ex=ex, br=braccia(RIPOSO, APERTA, (t - 7.4) / .3) if t < 8.6 else PALMO, costume="garzone")


# =========================================================================================== scena 3
def spade():
    c = P.Carta(56, 50)
    for s in (-1, 1):
        x = lambda q: 28 + s * q
        c.poli([(x(-21), 3), (x(-17.5), 4), (x(13), 36), (x(10), 39)], "#c8ccd4", sp=.6)
        c.linea([(x(5), 40), (x(17), 30)], "#c89030", 2.4)
        c.linea([(x(12), 36), (x(20), 46)], "#6a3a20", 2.8)
        c.ell(x(20.5), 46.5, 2.2, 2.2, "#c89030")
    return c.fine(.8)


def insulto():
    c = P.Carta(60, 44)
    c.poli([(4, 4), (56, 4), (56, 32), (26, 32), (14, 42), (16, 32), (4, 32)], "#fbf0d0", sp=.8)
    c.titolo("!?#!", 30, 11, 1.5, ROSSO, True)
    return c.fine(.8)


def prigione():
    c = P.Carta(50, 50)
    c.rett(3, 3, 47, 47, "#7a7078")
    c.rett(9, 9, 41, 41, "#1a1218")
    for x in (21, 31):
        c.ell(x, 26, 2.6, 2.2, "#fbf0d0", ink=None), c.ell(x, 26, .9, 1.2, INK, ink=None)      # due occhi al buio
    for x in (14, 21, 28, 35):
        c.linea([(x, 9), (x, 41)], "#b0b4bc", 2)
    return c.fine(.9)


def carciofo(foglia=False):
    c = P.Carta(26, 30)
    if foglia:
        c.poli(curva([(13, 4), (18, 13), (13, 24), (8, 13)]), "#7a9a4a")
        return c.fine(.6)
    c.linea([(13, 20), (13, 28)], "#6a8a3a", 3)
    c.poli(curva([(13, 2), (22, 9), (23, 17), (13, 24), (3, 17), (4, 9)]), "#5a7a3a")
    for y, n, col in ((18, 4, "#86a452"), (13, 3, "#7a9a4a"), (8.5, 2, "#8a7a8a")):
        for k in range(n):
            x = 13 + (k - (n - 1) / 2) * 5
            c.poli(curva([(x, y - 6), (x + 3.2, y), (x, y + 4), (x - 3.2, y)]), col, sp=.4)
    return c.fine(.7)


def piatto():
    c = P.Carta(44, 14)
    c.ell(22, 7, 20, 5, "#e8e0cc", sp=.7)
    c.ell(22, 6.4, 13, 2.8, "#cfc4a8", sp=.4)
    return c.fine(.6)


def cameriere(k):
    """0 = sereno, 1 = colpito."""
    c = P.Carta(40, 66)
    c.poli([(11, 28), (29, 28), (32, 63), (8, 63)], "#7a4a34")
    c.poli([(14, 36), (26, 36), (29, 61), (11, 61)], "#f0e8d4")
    if k:
        c.linea([(12, 32), (3, 22), (6, 13)], "#ecb890", 3.4), c.linea([(28, 32), (37, 22), (34, 13)], "#ecb890", 3.4)
    else:
        c.linea([(12, 32), (7, 42), (13, 47)], "#7a4a34", 3.4), c.linea([(28, 32), (34, 40), (30, 47)], "#7a4a34", 3.4)
    c.ell(20, 17, 8, 9.4, "#ecb890")
    c.poli([(11.5, 13), (13, 6), (20, 3.6), (27, 6), (28.5, 13), (24, 9.6), (16, 9.6)], "#3a2218")
    if k:
        for x in (16.6, 23.4):
            c.ell(x, 16.4, 2.5, 2.7, "#fbf8f0", sp=.4), c.ell(x, 16.4, .9, .9, INK, ink=None)
        c.ell(20, 22.6, 2.2, 2.4, "#4a1a14")
    else:
        for x in (16.8, 23.2):
            c.ell(x, 17, .9, 1.2, INK, ink=None)
        c.linea([(17, 21.6), (20, 22.8), (23, 21.6)], INK, .7)
    return c.fine(.9)


def banco():
    c = P.Carta(150, 62)
    c.rett(3, 3, 147, 59, "#5a3426")
    for x in range(3, 147, 18):
        c.linea([(x, 3), (x, 59)], "#3a2018", .7)
    for y in (22, 42):
        c.rett(8, y, 142, y + 3, "#8a5a34")
        for k, x in enumerate(range(13, 138, 12)):
            if k % 5 != 3:
                c.poli(curva([(x, y), (x - .5, y - 7), (x + 2, y - 10), (x + 2, y - 14), (x + 5, y - 14), (x + 5, y - 10), (x + 7.5, y - 7), (x + 7, y)]),
                       ("#6a8a4a", "#8a3a2a", "#c89a50")[k % 3], sp=.5)
    return c.fine()


class Guai(Buia):
    n, T0, DUR = "caravaggio3", 17., 6.
    CAMERA = [(0, 0, -18, 236, 42, 6), (.7, 0, -14, 216, 42, 2), (1.9, 0, -8, 206, 42, -3), (2.35, 270, 4, 226, 24, 5), (3.6, 270, 4, 216, 22, 0), (4.3, 278, 4, 200, 22, -3),
              (6, 272, 6, 208, 24, -5)]
    TIRA, COLPO = 3.62, 4.06
    EFFETTI = [("whoosh", 0, .6), ("clang", .28, .8), ("click", .4, .8), ("pop", .74, .9), ("click", .9, .8), ("clink", 1.36, 1), ("click", 1.5, .8), ("whoosh", 2.0, .7),
               ("pop", 2.4, .8), ("pop", 2.9, .7), ("swish", TIRA, 1.2), ("splash", COLPO, .5), ("boom", COLPO, .9), ("clink", 4.2, .8), ("click", 4.78, 1.2), ("badum", 4.95, .8)]
    PALETTE = (.5, 1.2, 1.8, 3.0, 3.9, 4.3, 5.4)
    trema = (4.08, 4.8)

    def cose(self):
        c = foglio(156, 190, 23)
        c.titolo("POLICE FILE", 78, 12, 1.15, INK, True)
        c.linea([(14, 28), (142, 28)], "#8a6238", .9)
        c.testo("ROME, 1600s", 78, 33, .8, "#7a4a2a", True)
        for y, s in ((58, "FIGHTS"), (92, "INSULTS"), (126, "ARRESTS")):
            c.rett(14, y - 1, 24, y + 9, "#fbf0d0", sp=.7)
            c.titolo(s, 30, y, 1.0, INK)
        o = foglio(230, 210, 27)
        for y in range(20, 200, 22):
            c2 = [(8, y), (222, y)]
            o.linea(c2, "#a07848", .5)
        v = P.Carta(16, 16)
        v.linea([(2, 8), (6, 13), (14, 2)], ROSSO, 2.4)
        return dict(tavolo=tavolo_scuro(1200, 1000), foglio=c.piatta(), osteria=o.piatta(), v=v.piatta(), i0=spade(), i1=insulto(), i2=prigione(), banco=banco(), c0=cameriere(0),
                    c1=cameriere(1), carciofo=carciofo(), foglia=carciofo(True), piatto=piatto(), macchia=macchia(), vero=timbro("TRUE STORY", 92, 24, u=1.25),
                    insegna=cartellino(["TAVERN"], 54, 17, INK, .95))

    def scenario(self, t, C, fr, cam):
        P.piano(fr, cam, C["tavolo"], 150, -80)
        P.piano(fr, cam, C["foglio"], 0, 0)
        P.piano(fr, cam, C["osteria"], 270, 20)
        if t < 2.4:
            for k, (b, y) in enumerate(((.25, -32), (.72, 2), (1.34, 36))):
                P.popup(fr, cam, C[f"i{k}"], 46, y + 6, P.molla((t - b) / .28), .72, z=.5)
                u = min(1, max(0, (t - b - .12) / .12))
                P.piano(fr, cam, C["v"], -58, y - 1, 1, z=.4, u1=u) if u else None
        if t > 1.9:
            P.popup(fr, cam, C["banco"], 270, -34, P.molla((t - 2.1) / .3), 1.05, piega=82)
            P.popup(fr, cam, C["insegna"], 270, -30, P.molla((t - 2.3) / .3), 1, z=60, ombra=False)
            colpito = t > self.COLPO
            rin = 7 * math.exp(-(t - self.COLPO) * 6) * math.sin((t - self.COLPO) * 18) if colpito else 0
            P.popup(fr, cam, C["c1" if colpito else "c0"], 306 + (5 * P.liscio((t - self.COLPO) / .15) if colpito else 0), 16, P.molla((t - 2.4) / .3), .86, piega=80 + rin)
            if colpito:                                                       # un carciofo resta in testa
                P.popup(fr, cam, C["carciofo"], 311, 16.6, 1, .62, z=47 + 22 * math.exp(-(t - self.COLPO) * 9), ombra=False, gira=rin)
            stampa(fr, cam, C["vero"], 268, 64, t, 4.76, -6, 1.05)
            P.piano(fr, cam, C["macchia"], 236, 30, .95, z=.4)

    def davanti(self, t, C, fr, cam):
        if not 2.5 < t < 5.9:
            return False
        if t < self.TIRA:                                                     # il piatto in mano ad Alex
            u = P.molla((t - 2.85) / .25)
            P.popup(fr, cam, C["piatto"], 252, 31, 1, .62 * u + .01, z=22, ombra=False)
            for k in range(3):
                P.popup(fr, cam, C["carciofo"], 246 + k * 6, 31.2, 1, .46 * u + .01, z=25 + (k == 1) * 3, ombra=False)
        elif t < self.COLPO:
            v = (t - self.TIRA) / (self.COLPO - self.TIRA)
            for k in range(5):
                q = min(1, max(0, v * 1.15 - k * .035))
                P.popup(fr, cam, C["carciofo"], 250 + 56 * q, 31 - 12 * q, 1, .5, z=24 + 14 * q + (14 + k * 4) * math.sin(math.pi * q), ombra=False, gira=500 * q + k * 50)
            P.popup(fr, cam, C["piatto"], 252 + 50 * v, 31 - 12 * v, 1, .62, z=24 + 12 * v + 10 * math.sin(math.pi * v), ombra=False, gira=0)
        else:
            u = t - self.COLPO
            for k in range(12):                                               # foglie dappertutto
                a = k * 2.399
                z = 34 + (26 + 9 * (k % 3)) * u * 2 - 150 * u * u
                if z > 0:
                    P.popup(fr, cam, C["foglia" if k % 3 else "carciofo"], 306 + math.cos(a) * 60 * u, 18 + 14 * u, 1, .42, z=z, ombra=False, gira=300 * u + k * 40)

    def lupo(self, t):
        if t > 2.05:
            ex = "sicuro" if t < 2.9 else "odio amo" if t < 4.2 else "capisci" if t < 4.9 else "sorriso vero"
            br = braccia(RIPOSO, PALMO, (t - 2.7) / .2) if t < 3.45 else LANCIO if t < self.TIRA else APERTA if t < 4.5 else RIPOSO
            return dict(px=236, py=30, alto=48, ex=ex, br=br, costume="garzone")


# =========================================================================================== scena 4
def pennello():
    c = P.Carta(28, 112)
    c.poli([(11, 40), (17, 40), (15.5, 110), (12.5, 110)], "#a8683a")
    c.linea([(13, 46), (13, 104)], "#d89a60", .8)
    c.rett(9.5, 28, 18.5, 42, "#c8ccd4")
    c.linea([(9.5, 33), (18.5, 33)], "#7a7e8a", .7)
    c.poli(curva([(14, 1), (20, 13), (19, 29), (9, 29), (8, 13)]), "#5a3424")
    c.poli(curva([(14, 1), (19.6, 12), (17, 17), (13, 15), (10, 18), (8.4, 12)]), ROSSO, ink=None)
    return c.fine()


def ideale():
    """Busto classico di marmo, perfetto."""
    c = P.Carta(52, 76)
    c.rett(14, 64, 38, 74, "#cfc8bc")
    c.poli(curva([(8, 64), (10, 48), (20, 43), (21, 36), (31, 36), (32, 43), (42, 48), (44, 64)]), "#ece8de")
    c.poli(curva([(26, 8), (35, 13), (36.5, 24), (33, 34), (26, 38), (19, 34), (15.5, 24), (17, 13)]), "#f6f2ea")
    for k in range(7):
        a = math.pi * (1.05 + k * .15)
        c.ell(26 + 11 * math.cos(a), 18 + 11 * math.sin(a), 3.4, 3.4, "#dcd6ca", sp=.5)
    for x in (21.6, 30.4):
        c.poli(curva([(x - 2.6, 22.6), (x, 21.2), (x + 2.6, 22.6), (x, 24)]), "#d0c8bc", sp=.4)
    c.linea([(26, 20), (27, 28), (25, 28.6)], "#8a8074", .6)
    c.linea(curva([(22.6, 32), (26, 33), (29.4, 32)], False), "#8a8074", .7)
    return c.fine()


def reale():
    """Un vecchio pellegrino: rughe, toppe, piedi nudi."""
    c = P.Carta(56, 84)
    c.poli(curva([(14, 40), (22, 34), (36, 34), (44, 42), (46, 72), (11, 72)]), "#6a5038")
    c.rett(30, 52, 39, 61, "#8a7048", sp=.5)
    c.linea([(31.5, 54), (37, 59)], INK, .4)
    for x in (16, 32):
        c.rett(x, 70, x + 6, 77, "#c89468")
        c.poli(curva([(x - 3, 82), (x - 2, 77), (x + 7, 76), (x + 9, 82)]), "#a87848")
    c.linea([(50, 14), (48, 82)], "#5a3a24", 2)
    c.linea([(40, 42), (49, 48)], "#6a5038", 4), c.ell(49, 48, 2.6, 2.6, "#d8a070")
    c.poli(curva([(18, 26), (19, 14), (28, 9), (37, 14), (38, 26), (34, 35), (28, 38), (22, 35)]), "#d8a070")
    c.poli(curva([(19, 27), (24, 30), (32, 30), (37, 27), (35, 37), (28, 45), (21, 37)]), "#cfc8b8")
    c.poli(curva([(16, 16), (20, 7), (28, 4.5), (36, 7), (40, 16), (28, 13)]), "#7a6a50")
    for x in (23.6, 32.4):
        c.ell(x, 21, .9, 1.1, INK, ink=None)
        c.linea([(x - 2.6, 18.4), (x + 2.6, 18)], "#cfc8b8", 1.2)
        c.linea(curva([(x - 2.4, 23.4), (x, 24.4), (x + 2.4, 23.4)], False), "#9a6238", .5)
    c.linea([(24, 15.4), (32, 15)], "#9a6238", .5)
    c.linea([(28, 20), (29.4, 26), (27, 26.6)], "#8a5230", .7)
    return c.fine()


def lente(quale):
    """Lente d'ingrandimento sui piedi sporchi (0) o sulle rughe (1)."""
    from PIL import Image, ImageDraw
    c = P.Carta(96, 104)
    c.poli([(68, 68), (74, 62), (93, 94), (86, 100)], "#6a3a20", sp=.9)
    d = P.Carta(96, 104)
    if quale == 0:
        d.rett(0, 0, 96, 104, "#7a5236", ink=None)
        for s, x0 in ((1, 26), (-1, 62)):
            q = lambda x: x0 + s * x
            d.poli([(q(a), b) for a, b in curva([(-9, 24), (2, 20), (10, 27), (9, 42), (6, 54), (6, 66), (-4, 70), (-11, 62), (-9, 44), (-12, 32)])], "#d8a070", sp=.8)
            for k, (a, b, r) in enumerate(((-9.5, 20, 4), (-3, 16.5, 3.2), (2.6, 17, 2.9), (7.2, 19.6, 2.6), (10.6, 23.6, 2.3))):
                d.ell(q(a), b, r, r * 1.15, "#d8a070", sp=.7)
            for a, b, r in ((-3, 31, 6.5), (4, 33, 4), (-4, 61, 5.4), (0, 48, 3), (-9.5, 20, 2), (2.6, 17, 1.4)):
                d.ell(q(a), b, r, r * .8, "#6a4228", ink=None)
            d.linea([(q(-7), 38), (q(0), 41), (q(6), 39)], "#8a5230", .7)
    else:
        d.rett(0, 0, 96, 104, "#d8a070", ink=None)
        for k in range(4):
            y = 12 + k * 5.4
            d.linea(curva([(12, y + 2), (28, y - 1), (44, y + 1.5), (60, y - 1), (78, y + 2)], False), "#8a5230", 1)
        for s in (-1, 1):
            x = 44 + s * 17
            d.poli(curva([(x - 10, 45), (x, 39), (x + 10, 45), (x, 50)]), "#fbf4e8", sp=.9)
            d.ell(x, 44.6, 4, 4.2, "#5a3a20"), d.ell(x, 44.6, 1.7, 1.8, INK, ink=None), d.ell(x - 1.4, 43.2, .9, .9, "#ffffff", ink=None)
            d.linea(curva([(x - 12, 37), (x, 32), (x + 12, 36)], False), "#cfc8b8", 3)
            for k in range(3):
                d.linea(curva([(x - 9 + k, 53 + k * 3.4), (x, 56 + k * 3.4), (x + 9 - k, 53 + k * 3.4)], False), "#8a5230", .8)
                d.linea([(x + s * 11, 44 + k * 2), (x + s * 18, 40 + k * 5)], "#8a5230", .8)
        d.linea(curva([(43, 46), (40, 60), (37, 66), (44, 70), (51, 66)], False), "#8a5230", 1.1)
    m = Image.new("L", c.im.size, 0)
    r = 33 * P.S * c.q
    x, y = 44 * P.S * c.q, 43 * P.S * c.q
    c.ell(44, 43, 39, 39, "#c89030", sp=1)
    ImageDraw.Draw(m).ellipse([x - r, y - r, x + r, y + r], fill=255)
    c.im.paste(d.im, (0, 0), m)
    c.linea([(44 + 33 * math.cos(a), 43 + 33 * math.sin(a)) for a in np.linspace(0, 6.4, 70)], INK, .9)
    c.linea([(44 + 27 * math.cos(a), 43 + 27 * math.sin(a)) for a in np.linspace(3.5, 4.4, 12)], "#ffffff", 1.6)
    return c.fine(.8)


def livello(k):
    c = P.Carta(104, 40)
    c.rett(2, 2, 102, 38, "#231c26", sp=.8, ink=ORO)
    c.titolo("LEVEL UP!", 52, 7, 1.15, "#ffd860", True)
    c.rett(10, 24, 94, 32, "#4a3a44", sp=.6)
    if k:
        c.rett(10.8, 24.8, 10.8 + 82.4 * k / 8, 31.2, "#58c868" if k == 8 else "#e0a030", ink=None)
    return c.fine(.8)


class Vere(Buia):
    n, T0, DUR = "caravaggio4", 23., 6.
    CAMERA = [(0, 0, 0, 236, 24, 6), (1.2, 0, 0, 220, 24, 0), (2.2, 0, 2, 208, 24, -4), (2.75, 270, 0, 234, 24, 6), (3.7, 270, 0, 224, 24, 0), (4.1, 270, 22, 218, 24, 0),
              (6, 270, 22, 204, 24, -4)]
    EFFETTI = [("whoosh", 0, .6), ("pop", .3, 1), ("sparkle", .6, .6), ("riser", 1.3, .4), ("tick", 1.7, .8), ("tick", 1.8, .8), ("tick", 1.9, .8), ("ping", 2.05, 1),
               ("whoosh", 2.4, .7), ("pop", 2.7, .8), ("click", 3.0, 1.2), ("pop", 3.1, 1), ("pop", 4.08, 1), ("swish", 4.72, .8), ("pop", 4.8, 1), ("sparkle", 5.3, .5)]
    PALETTE = (.6, 1.4, 2.1, 3.3, 4.4, 5.2)

    def cose(self):
        c, e = foglio(230, 210, 41), foglio(230, 210, 43)
        for k in range(9):                                                    # schizzi di colore
            r = np.random.default_rng(k)
            c.ell(r.uniform(30, 200), r.uniform(110, 190), r.uniform(1.5, 4), r.uniform(1, 3), (ROSSO, "#c89030", "#5a7a3a")[k % 3], ink=None)
        C = dict(tavolo=tavolo_scuro(1200, 1000), f1=c.piatta(), f2=e.piatta(), pennello=pennello(), ideale=ideale(), reale=reale(), l0=lente(0), l1=lente(1), macchia=macchia(),
                 perfetto=cartellino(["PERFECT"], 56, 17, INK, .9), vero=cartellino(["REAL"], 40, 18, ROSSO, 1.1), no=timbro("NO", 40, 26, u=1.6))
        C.update({f"liv{k}": livello(k) for k in range(9)})
        return C

    def scenario(self, t, C, fr, cam):
        P.piano(fr, cam, C["tavolo"], 150, -80)
        P.piano(fr, cam, C["f1"], 0, 16)
        P.piano(fr, cam, C["f2"], 270, 16)
        if t < 2.7:
            P.popup(fr, cam, C["pennello"], -26, 4, P.molla((t - .28) / .35), .84 + .02 * math.sin(t * 6), piega=82)
            if t > 1.4:
                P.popup(fr, cam, C[f"liv{int(np.clip((t - 1.62) / .05, 0, 8))}"], -2, 50, P.molla((t - 1.5) / .3), .98)
            P.piano(fr, cam, C["macchia"], 26, 20, 1, z=.4)
        if t > 2.3:
            via = P.liscio((t - 3.02) / .3)
            P.popup(fr, cam, C["ideale"], 238 - 4 * via, -8, P.molla((t - 2.65) / .3), .92 - .12 * via, piega=80)
            P.popup(fr, cam, C["perfetto"], 238, 14, P.molla((t - 2.75) / .3), .86)
            v = min(1, (t - 2.98) / .1)
            if v > 0:
                P.popup(fr, cam, C["no"], 236, -4, 1, 2 - 1. * v, piega=80, z=20, op=v, ombra=False)
            P.popup(fr, cam, C["reale"], 288, 0, P.molla((t - 3.08) / .3), .92, piega=80)
            P.popup(fr, cam, C["vero"], 282, 20, P.molla((t - 3.25) / .3), .9)
            P.piano(fr, cam, C["macchia"], 320 - 6, 34, .9, z=.4)

    def davanti(self, t, C, fr, cam):
        if t < 4.0:
            return False
        k = 0 if t < 4.74 else 1
        b = 4.05 if k == 0 else 4.76
        s = P.molla((t - b) / .28)
        P.popup(fr, cam, C[f"l{k}"], 258, 50, 1, .01 + .86 * (s if k == 0 else .8 + .2 * s), piega=84, z=6 + math.sin(t * 3), ombra=False)

    def lupo(self, t):
        if t < 2.55:
            ex = "sicuro" if t < 1.6 else "capisci" if t < 2.0 else "sorriso vero"
            return dict(px=26, py=20, alto=48, ex=ex, br=braccia(RIPOSO, INDICA, (t - .5) / .25), costume="pittore")
        ex = "sicuro" if t < 3.1 else "sorriso vero" if t < 4.1 else "ma che fai" if t < 4.75 else "capisci"
        return dict(px=314, py=34, alto=42, ex=ex, br=APERTA if t > 4.1 else PALMO if t > 3.0 else RIPOSO, costume="pittore")
