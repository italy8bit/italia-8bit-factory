"""Bernini, scena 4: APOLLO E DAFNE. Lui la tocca, la musica si ferma, le dita diventano rami; alla fine tutto è marmo."""
import functools
import math

import numpy as np

from serie.artisti import palco as P
from serie.artisti.marmo import M, M2, M3, SEGNO, _tubo, bordo, marmo
from serie.artisti.opere import curva
from serie.artisti.scena import APERTA, ORO, RIPOSO, braccia, macchia
from serie.artisti.scene_caravaggio_a import ellisse
from serie.artisti.scene_michelangelo_a import Chiara

ALBERO = "#c6c0c4"


def _viso(r, x, y, s=1., verso=1, bocca="o"):
    """Viso di tre quarti (verso 1 = guarda a destra)."""
    q, v = curva, verso
    r.pezzo(q([(x - 5 * s, y - 5 * s), (x, y - 8 * s), (x + 5 * s, y - 5 * s), (x + 5 * s, y + 2 * s), (x + 1.6 * v * s, y + 8 * s), (x - 5 * s, y + 3 * s)]), M, 4, 3.8, getta=1.2)
    for a, l in ((-1.4, 1.7), (3.2, 1.3)):
        cx = x + a * v * s
        r.linea(q([(cx - l * s, y - .6 * s), (cx, y - 1.5 * s), (cx + l * s, y - .6 * s)], False), SEGNO, .6)
        r.linea(q([(cx - l * s, y - 3 * s), (cx, y - 4.2 * s), (cx + l * s, y - 3.4 * s)], False), SEGNO, .5)
        r.linea([(cx, y - .9 * s), (cx + .1, y - .2 * s)], SEGNO, .8)
    r.pezzo(q([(x + 1.2 * v * s, y - 2 * s), (x + 3 * v * s, y + 2 * s), (x + 1 * v * s, y + 2.2 * s)]), M, 1, 4, ink=False)
    if bocca == "o":
        r.linea(q([(x + .4 * v * s, y + 4.4 * s), (x + 1.8 * v * s, y + 3.8 * s), (x + 3 * v * s, y + 4.5 * s), (x + 1.8 * v * s, y + 5.6 * s)]), SEGNO, .9)
    else:
        r.linea(q([(x + .2 * v * s, y + 4.6 * s), (x + 2 * v * s, y + 4.9 * s), (x + 3.2 * v * s, y + 4.3 * s)], False), SEGNO, .6)


def apollo():
    r = marmo(108, 128)
    q = curva
    pieghe = lambda x, y: .5 * np.sin(x * .5 + y * .75 + 1.4 * np.sin(x * .13))
    r.pezzo(q([(50, 66), (36, 58), (20, 50), (6, 52), (2, 62), (12, 60), (22, 66), (34, 80), (46, 82)]), M2, 5, 3.4, pieghe=pieghe)            # mantello al vento
    r.pezzo(_tubo([(47, 74), (34, 92), (14, 98)], [8, 6.6, 4.4]), M, 5, 3.6, getta=2)                                                      # gamba dietro
    r.pezzo(q([(16, 94), (12, 102), (6, 110), (3, 108), (5, 100), (10, 94)]), M, 2, 4)
    r.pezzo(_tubo([(48, 42), (32, 50), (20, 38)], [5.8, 5, 3.6]), M, 4, 3.8, getta=1.6)                                                    # braccio dietro
    r.pezzo(q([(22, 40), (17, 38), (13, 31), (16, 28), (21, 32), (24, 36)]), M, 1.6, 4)
    r.pezzo(_tubo([(52, 74), (62, 94), (55, 114)], [9, 7.4, 4.6]), M, 5, 3.6, getta=2)                                                     # gamba davanti
    r.pezzo(q([(51, 112), (59, 112), (70, 119), (69, 123), (52, 123)]), M, 2, 4)
    r.pezzo(q([(43, 40), (54, 33), (66, 37), (67, 48), (62, 62), (60, 76), (43, 77), (41, 62)]), M, 9, 2.6, getta=1.4)                       # busto
    r.linea(q([(56, 44), (54, 56), (51, 68)], False), SEGNO, .5, op=.6)
    for a in ([(45, 50), (50, 53), (55, 51)], [(57, 51), (61, 52), (65, 48)], [(47, 60), (52, 62), (56, 60)]):
        r.linea(q(a, False), SEGNO, .5, op=.5)
    r.pezzo(q([(40, 66), (52, 70), (64, 62), (68, 70), (64, 84), (54, 92), (44, 88), (36, 78)]), M2, 5, 3.6, getta=1.6, pieghe=lambda x, y: .5 * np.sin(x * .35 - y * .7))
    r.pezzo(_tubo([(56, 38), (59, 30)], [4.2, 3.8]), M, 3, 3.6)
    _viso(r, 63, 21, 1.05, 1, "-")
    for giro, n, ra in ((0, 13, 8.2), (1, 8, 4.4)):                                                                                        # riccioli
        for k in range(n):
            a = math.radians(38 + k * 200 / (n - 1))
            r.pezzo(ellisse(60.6 + ra * math.cos(a) * 1.02, 17.4 - ra * math.sin(a), 2.7, 2.5), M3, 1.3, 4.2)
    r.pezzo(_tubo([(62, 42), (78, 50), (95, 45)], [5.8, 4.8, 3.2]), M, 4, 3.8, getta=2)                                                    # la mano che la tocca
    r.pezzo(q([(93, 41.6), (99, 40), (106, 41), (105, 44), (100, 48.6), (94, 48.4)]), M, 1.6, 4)
    for k in range(3):
        r.linea([(100, 43 + k * 1.6), (105, 42 + k * 1.7)], SEGNO, .45)
    return r


# mani di Dafne e punte dei rami, in unità della sagoma (100 x 150)
MANO_S, MANO_D = (26, 22), (72, 20)
RAMI = [((26, 22), (20, 10), (10, 3)), ((26, 22), (29, 9), (27, -4)), ((26, 22), (36, 13), (43, 3)), ((72, 20), (65, 9), (60, -2)), ((72, 20), (75, 6), (73, -8)), ((72, 20), (83, 10), (91, 1)),
        ((56, 40), (70, 42), (84, 36)), ((58, 46), (74, 52), (92, 54))]
DX, DY = 14, 16                                                               # margine in più attorno alla sagoma


def dafne(k):
    """k = 0 fanciulla che corre, 1 dita che si allungano, 2 rami e radici, 3 albero fino alla vita."""
    r = marmo(100 + 2 * DX, 150 + DY)
    q0 = curva
    sp = lambda pp: [(x + DX, y + DY) for x, y in pp]
    q = lambda pp, ch=True: q0(sp(pp), ch)
    T = lambda pp, rr: _tubo(sp(pp), rr)
    veste = lambda x, y: .42 * np.sin((x - DX) * .75 + 1.5 * np.sin(y * .07))
    # capelli al vento (poi rami)
    for pp in ([(44, 34), (60, 28), (76, 34), (88, 30)], [(44, 38), (62, 40), (76, 48), (90, 46)], [(44, 42), (58, 50), (70, 60), (82, 62)]):
        r.pezzo(T(pp, [5.6, 5, 3.6, 1.4]), M3 if k < 3 else ALBERO, 2, 4, pieghe=lambda x, y: .3 * np.sin(y * 1.3 + x * .3))
    if k:                                                                      # rami dalle dita
        u = (0, .45, .85, 1)[k]
        for a, b, c in RAMI[:6 if k < 3 else 8]:
            b2 = (a[0] + (b[0] - a[0]) * min(1, u * 2), a[1] + (b[1] - a[1]) * min(1, u * 2))
            c2 = (b2[0] + (c[0] - b[0]) * max(.12, u * 2 - 1), b2[1] + (c[1] - b[1]) * max(.12, u * 2 - 1))
            r.pezzo(T([a, b2, c2], [2.2, 1.7, .9]), ALBERO, 1.4, 4)
    # gambe (o tronco)
    if k < 3:
        r.pezzo(T([(50, 100), (62, 120), (74, 132)], [7, 5.4, 3.6]), M, 4, 3.6, getta=1.6), r.pezzo(q([(73, 129), (80, 131), (86, 137), (84, 140), (74, 136)]), M, 1.6, 4)
        r.pezzo(T([(44, 100), (46, 122), (44, 138)], [7.4, 5.8, 3.6]), M, 4, 3.6, getta=1.6), r.pezzo(q([(41, 136), (47, 136), (56, 143), (55, 146), (41, 146)]), M, 1.6, 4)
    # busto e veste
    r.pezzo(T([(36, 57), (24, 42), (26, 25)], [5, 4.2, 2.8]), M, 3.4, 3.8, getta=1), r.pezzo(T([(54, 56), (68, 40), (72, 23)], [5, 4.2, 2.8]), M, 3.4, 3.8, getta=1)
    for (x, y), v in ((MANO_S, -1), (MANO_D, 1)):
        for d, l in ((-2.6, 7), (-.8, 9), (1, 8.6), (2.6, 6.6)):
            r.pezzo(T([(x + d * .8, y - 1), (x + d * 1.2, y - l * .6), (x + d * 1.7, y - l)], [1.25, 1.1, .8]), M, .8, 4.2)
        r.pezzo(T([(x - v * 2, y + 2), (x - v * 4.6, y - 1), (x - v * 5.4, y - 4)], [1.4, 1.2, .8]), M, .8, 4.2)
        r.pezzo(q([(x - 3, y + 4), (x - 3.4, y - 1), (x, y - 3), (x + 3.4, y - 1), (x + 3, y + 4)]), M, 1.6, 4)
    r.pezzo(q([(36, 55), (46, 52), (56, 54), (58, 66), (56, 80), (38, 80), (35, 66)]), M, 7, 2.6, getta=1.2)
    r.pezzo(q([(35, 62), (45, 66), (58, 59), (59, 76), (64, 94), (74, 112), (62, 116), (48, 113), (34, 118), (32, 96), (35, 78)]), M2, 7, 3.2, getta=1.4, pieghe=veste)
    r.linea(q([(36, 77), (46, 80), (58, 76)], False), SEGNO, .8)
    r.pezzo(T([(46, 53), (44, 46)], [3.8, 3.4]), M, 3, 3.6)
    _viso(r, 39 + DX, 38 + DY, 1.0, -1, "o")
    r.pezzo(q([(35, 32), (39, 27), (46, 28), (50, 36), (48, 46), (45, 41), (44, 34), (39, 32)]), M3, 2, 4, pieghe=lambda x, y: .3 * np.sin(y * 1.2 + x * .6))
    if k >= 2:                                                                  # corteccia che sale e radici
        cima = 104 if k == 2 else 74
        c = lambda x, y: .75 * np.sin((x - DX) * .95 + 1.6 * np.sin(y * .1)) * np.clip((y - DY - cima) / 10, 0, 1)
        r.pezzo(q([(35, cima + 6), (41, cima - 5), (47, cima + 4), (54, cima - 7), (60, cima + 3), (64, 118), (72, 136), (88, 147), (62, 146), (50, 149), (36, 146), (14, 148), (28, 136), (34, 118)]), ALBERO, 6, 3.6, getta=1.6, pieghe=c)
        for pp in ([(34, 138), (22, 143), (6, 147)], [(62, 138), (78, 142), (96, 148)], [(48, 140), (44, 146), (34, 149)]):
            r.pezzo(T(pp, [3.4, 2.6, 1]), ALBERO, 2, 4)
    return r


def alloro(col, nervo, ink):
    c = P.Carta(9, 20)
    c.poli(curva([(4.5, 1.6), (7, 7), (6.6, 12), (4.5, 17), (2.4, 12), (2, 7)]), col, ink=ink, sp=.6)
    c.linea([(4.5, 3), (4.5, 19)], nervo, .6)
    return c.fine(.5)


def quinta():
    """Mezzo sipario rosso."""
    c = P.Carta(76, 240)
    c.poli([(0, 0), (76, 0)] + [(76 - 34 * (y / 150) ** 1.6 if y < 150 else 42 - 6 * math.sin((y - 150) / 90 * math.pi), y) for y in range(4, 240, 6)] + [(0, 240)], "#a81e2c")
    for k in range(6):
        c.poli([(4 + k * 13, 0), (10 + k * 13, 0), (5 + k * 6.6, 150), (5 + k * 6.8, 240), (1 + k * 6.6, 240), (1 + k * 6.2, 150)], ("#7a1222", "#c8323c")[k % 2], ink=None)
    c.poli([(0, 146), (43, 146), (43, 154), (0, 154)], ORO, sp=.7)
    for k in range(6):
        c.linea([(4 + k * 7, 154), (4 + k * 7, 162)], ORO, 1.6)
    return c.fine(1.2)


def mantovana():
    c = P.Carta(240, 40)
    for k in range(6):
        x = k * 40
        c.poli([(x, 0)] + [(x + 20 - 20 * math.cos(a), 14 + 20 * math.sin(a)) for a in np.linspace(0, math.pi, 16)] + [(x + 40, 0)], ("#a81e2c", "#b8283a")[k % 2])
        c.linea([(x + 20 - 20 * math.cos(a), 14 + 20 * math.sin(a)) for a in np.linspace(0, math.pi, 16)], ORO, 2)
    c.rett(0, 0, 240, 7, ORO, sp=.7)
    return c.fine(1.2)


def tramonto():
    """Cielo di Roma al tramonto, con le cupole."""
    w, h = 300, 230
    c = P.Carta(w, h)
    c.rett(0, 0, w, h, "#5a3a86", ink=None)
    for k, col in enumerate(("#8a4690", "#c0548a", "#e87468", "#f79a50", "#ffc458")):
        y = 34 + k * 25
        c.poli([(0, h), (0, y)] + [(x, y + 4 * math.sin(x * .04 + k * 1.7)) for x in range(0, w + 4, 5)] + [(w, h)], col, ink=None)
    c.ell(176, 150, 27, 27, "#ffe690", ink=None), c.ell(176, 150, 21, 21, "#fff6c8", ink=None)
    for x, y, s in ((60, 70, 1.2), (236, 56, 1.4), (120, 40, .9)):
        for a, b, q in ((-14, 2, 6), (0, -2, 8), (13, 1, 6.6), (26, 3, 4)):
            c.ell(x + a * s, y + b * s, q * s * 1.5, q * s * .62, "#ffb890", ink=None)
    g = np.random.default_rng(8)
    for k in range(30):
        x, a = k * w / 29 - 6, g.uniform(4, 16)
        c.rett(x, 172 - a, x + 12, h, ("#7a3a5a", "#8a4460", "#6a3254")[k % 3], ink=None)
    for x, q in ((84, 1.5), (224, 1.), (30, .8)):
        c.rett(x - 13 * q, 160, x + 13 * q, h, "#6a3254", ink=None)
        c.poli([(x + 13 * q * math.cos(a), 160 - 17 * q * math.sin(a)) for a in np.linspace(0, math.pi, 20)], "#7a3a5a", ink=None)
        c.rett(x - 2.4 * q, 160 - 24 * q, x + 2.4 * q, 160 - 16 * q, "#6a3254", ink=None), c.ell(x, 160 - 25.6 * q, 1.4 * q, 1.6 * q, "#ffd870", ink=None)
    return c.piatta()


class Dafne(Chiara):
    n, T0, DUR = "bernini4", 24., 9.
    TOCCA, SCATTA, MARMO = 2.42, 2.95, 6.62
    CAMERA = [(0, -8, 0, 296, 9, 6, 62), (1.0, -6, 0, 276, 9, 3, 60), (2.05, -4, 0, 262, 9, 0, 58), (2.42, 4, 0, 138, 8, -2, 98), (2.95, 5, 0, 130, 8, -2, 100), (3.4, 2, 0, 250, 9, -2, 60), (4.25, 6, 0, 236, 9, -3, 64),
              (4.65, 22, 0, 134, 8, -5, 128), (5.4, 22, 0, 128, 8, -5, 130), (6.25, -4, 0, 282, 8, 0, 66), (9, -4, 0, 264, 8, 3, 64)]
    EFFETTI = [("whoosh", 0, .5), ("steps", .3, .8), ("steps", 1.1, .8), ("ping", 2.42, .9), ("riser", 2.3, .5), ("crowd", 2.95, .15), ("pop", 2.95, .7), ("boom", 3.0, .5), ("swish", 3.6, .8), ("whoosh", 4.3, .5)] + \
              [("pop", 4.6 + k * .11, .45) for k in range(8)] + [("sparkle", 5.15, .8), ("boom", 6.62, .6), ("choir", 6.6, .8), ("ping", 6.65, .9), ("sparkle", 7.2, .5)]
    PALETTE = (.4, 1.6, 2.5, 2.6, 2.7, 2.8, 2.9, 3.3, 4.2, 5.2, 6.4, 6.9, 8.5)
    trema = (2.98, 6.64)
    S = .86

    @functools.cached_property
    def tab(self):                                                             # nelle ombre del marmo servono grigi viola, non il verde delle foglie
        p = P.tavolozza([self.mondo(t, self.C)[0] for t in self.PALETTE])
        return P.tabella(np.concatenate([p, np.array([(92, 78, 104), (128, 112, 132), (170, 152, 160)], float)]))

    def lampada(self, t):                                                      # un riflettore da teatro
        k = P.liscio((t - 2.2) / .3) * (1 - P.liscio((t - 2.95) / .5))
        return .72 - .34 * k, .34 + .3 * k, 180, 260, 1.05 - .2 * k

    def tinta(self, t):
        return np.array((1.08, .97, .9))

    def cose(self):
        C = dict(tavolo=P.legno(1000, 800), cielo=tramonto(), quinta=quinta(), mant=mantovana(), apollo=bordo(apollo()), macchia=macchia(), verde=alloro("#4a9a4a", "#a8d88a", "#1c4a26"), bianca=alloro("#f0f0f6", "#a8b0c8", "#5a6288"))
        q = P.Carta(76, 240)
        q.im = C["quinta"].__class__ and quinta_specchio()
        C["quinta2"] = q.fine(1.2)
        C.update({f"d{k}": bordo(dafne(k)) for k in range(4)})
        g = np.random.default_rng(2)
        self.foglie = []                                                       # (posto, angolo, istante, misura)
        for j, (a, b, c) in enumerate(RAMI):
            for u in np.linspace(.35, 1, 7):
                p = np.array(a) * (1 - u) ** 2 + 2 * u * (1 - u) * np.array(b) + u * u * np.array(c)
                d = np.array(c) - np.array(a)
                ang = math.degrees(math.atan2(d[0], -d[1])) + (g.choice((-1, 1)) * g.uniform(25, 70) if u < 1 else 0)
                self.foglie.append((p, ang, (4.45 if j < 6 else 5.0) + u * .9 + g.uniform(-.1, .15), g.uniform(.5, .72)))
        return C

    def corre(self, t):
        """Posizioni di lui e di lei: corrono, poi il tempo si ferma."""
        u = P.liscio(t / 2.45)
        return -70 + 34 * u, 6 + 16 * u

    def _foglia(self, fr, cam, tex, x, y, z, ang, s):
        a = math.radians(ang)
        U, V = np.array([math.cos(a), 0, -math.sin(a)]) * tex.w * s, np.array([-math.sin(a), 0, -math.cos(a)]) * tex.h * s
        P.quad(fr, cam, tex, np.array([x, y, z]) - U / 2 - V, U, V)

    def scenario(self, t, C, fr, cam):
        fr[:] = np.array((60., 22., 34.))
        P.piano(fr, cam, C["tavolo"], 0, 60)
        P.popup(fr, cam, C["cielo"], 0, -64, 1, 1, piega=89, ombra=False)
        xa, xd = self.corre(t)
        pa = 1 if t > self.TOCCA else 0
        salto = (1 - pa) * abs(math.sin(t * 6.5)) * 4
        k = 0 if t < self.SCATTA else 1 if t < 3.35 else 2 if t < 3.8 else 3
        s = self.S
        P.piano(fr, cam, C["macchia"], xa, -4, 2.1, z=.4), P.piano(fr, cam, C["macchia"], xd, -10, 2.1, z=.4)
        P.popup(fr, cam, C[f"d{k}"], xd, -10, 1, s, piega=90, z=salto * .8, ombra=False, gira=0)
        P.popup(fr, cam, C["apollo"], xa + 3 * (1 - pa) * math.sin(t * 6.5), -3, 1, s, piega=90, z=salto, ombra=False)
        bianche = t > self.MARMO
        for (px, py), ang, b, m in self.foglie:
            u = (t - b) / .3
            if u > 0:
                self._foglia(fr, cam, C["bianca" if bianche else "verde"], xd + (px - 50) * s, -8.6, (150 - py) * s, ang + (0 if bianche else 7 * math.sin(t * 5 + px)), m * s * 1.5 * P.molla(u))
        for l, q in ((-1, "quinta"), (1, "quinta2")):                          # il sipario incornicia la scena
            P.popup(fr, cam, C[q], l * (74 + 22 * P.liscio(t / .8)) - 4, 4, 1, 1, piega=89, ombra=False)
        P.popup(fr, cam, C["mant"], 0, 3, 1, 1, piega=89, z=165, ombra=False)

    def davanti(self, t, C, fr, cam):
        fatto = False
        if 4.6 < t < 7.6:                                                       # foglie che volano verso chi guarda
            for k in range(16):
                b = 4.6 + (k % 8) * .13
                u = t - b
                if 0 < u < 2.0:
                    a = k * 2.4
                    x, y, z = 26 + (34 * math.cos(a) + 6 * math.sin(u * 5 + k)) * (.4 + u), -6 + 70 * u, 120 + 26 * math.sin(a) * u - 26 * u * u
                    self._foglia(fr, cam, C["bianca" if t > self.MARMO else "verde"], x, y, z, a * 60 + u * 160, .8)
                    fatto = True
        return fatto

    def lupo(self, t):
        ex = "sicuro" if t < 2.3 else "sorpreso" if t < 5.9 else "sorriso vero" if t < 7.6 else "capisci"
        return dict(px=-12, py=16, alto=40, ex=ex, br=braccia(RIPOSO, APERTA, (t - 6.4) / .3), costume="elegante")


def quinta_specchio():
    from PIL import ImageOps
    c = P.Carta(76, 240)
    f = P.Carta.fine
    try:
        P.Carta.fine = lambda self, *a, **k: self
        c = quinta()
    finally:
        P.Carta.fine = f
    return ImageOps.mirror(c.im)


class Dafne8(Dafne):
    """La stessa scena con i pixel grandi il doppio e circa 27 colori: OTTO=2 python3 -m serie.artisti.clip bernini scene_bernini_a.Dafne8 ..."""
    n = "bernini4_8bit"
