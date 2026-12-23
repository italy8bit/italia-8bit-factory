"""Michelangelo, scena 5: IL DAVID. Prima si vede solo quanto è grande; poi il blocco abbandonato si crepa e la statua esce."""
import math

import numpy as np
from PIL import Image

from serie.artisti import palco as P
from serie.artisti.luce import Buia
from serie.artisti.marmo import BH, BW, DH, blocco, bordo, crepe, david, foglia, schegge
from serie.artisti.scena import (APERTA, INDICA, INK, LEGNO, ORO, PALMO, RIPOSO, ROSSO, braccia, cartellino, fumo, macchia, persona)


class Chiara(Buia):
    """Scena luminosa dell'episodio di Michelangelo: luce di giorno, cielo azzurro sullo sfondo, cose di carta davanti ad Alex."""

    def lampada(self, t):
        return .9, .16, 180, 250, 1.25

    def tinta(self, t):
        return np.array((1.02, 1., .97))


def fondale(w, h, sole=True, seme=1):
    """Cielo di carta con nuvole e i tetti di Firenze."""
    c = P.Carta(w, h)
    c.rett(0, 0, w, h, "#2f7fd0", ink=None)
    for k, col in enumerate(("#3a8cda", "#4c9ee4", "#68b2ec", "#8cc8f2")):       # fasce di cielo
        y = h * (.22 + .17 * k)
        c.poli([(0, h), (0, y)] + [(x, y + 3.5 * math.sin(x * .045 + k * 2)) for x in range(0, w + 4, 4)] + [(w, h)], col, ink=None)
    g = np.random.default_rng(seme)
    for x, y, s in ((w * .16, h * .2, 1.1), (w * .84, h * .3, 1.3), (w * .42, h * .1, .8), (w * .66, h * .16, .7)):
        for o, col in ((1.2, "#d4e6f6"), (0, "#ffffff")):
            for a, b, q in ((-10, 1, 6), (0, -3, 8.5), (10, 0, 6.5), (4, 2, 6)):
                c.ell(x + a * s, y + b * s + o, q * s * 1.25, q * s, col, ink=None)
    y0 = h * .8
    for k in range(34):                                                          # case
        x, a = k * w / 33 - 6, g.uniform(8, 20)
        c.rett(x, y0 - a + 12, x + w / 26, h, ("#f0cc94", "#e8b87c", "#f6dcac")[k % 3], sp=.4)
        c.poli([(x - 1, y0 - a + 12), (x + w / 52, y0 - a + 7), (x + w / 26 + 1, y0 - a + 12)], "#c8603a", sp=.4)
        for b in (0, 1):
            c.rett(x + 2.4 + b * 4.4, y0 - a + 16, x + 4.4 + b * 4.4, y0 - a + 20, "#5a3a2a", ink=None)
    return c


def piazza():
    """Piazza della Signoria: il palazzo con la torre (il David stava lì davanti)."""
    w, h = 330, 216
    c = fondale(w, h, seme=2)
    x, y = 214, h
    c.rett(x, y - 92, x + 86, y, "#d8a468")
    c.rett(x - 4, y - 104, x + 90, y - 90, "#e0b078")
    for k in range(10):
        c.rett(x - 4 + k * 9.6, y - 110, x + 2 + k * 9.6, y - 103, "#e0b078")
    c.rett(x + 30, y - 158, x + 48, y - 104, "#d8a468"), c.rett(x + 26, y - 168, x + 52, y - 154, "#e0b078")
    for k in range(3):
        c.rett(x + 26 + k * 9.6, y - 174, x + 32.6 + k * 9.6, y - 167, "#e0b078")
    c.rett(x + 32, y - 184, x + 46, y - 168, "#d8a468"), c.poli([(x + 30, y - 184), (x + 39, y - 198), (x + 48, y - 184)], "#c8603a")
    for r in range(2):
        for k in range(5):
            c.rett(x + 7 + k * 16, y - 82 + r * 30, x + 14 + k * 16, y - 68 + r * 30, "#5a3a2a", sp=.4)
    return c.fine(1.4)


def cantiere():
    """Il cortile dietro il duomo: la cupola e il muro."""
    w, h = 330, 216
    c = fondale(w, h, seme=6)
    x, y = 236, h * .8
    c.rett(x - 34, y - 30, x + 34, h, "#f4ead8")
    from serie.artisti.opere import curva
    c.poli(curva([(x - 33, y - 30), (x - 30, y - 54), (x - 14, y - 76), (x, y - 82), (x + 14, y - 76), (x + 30, y - 54), (x + 33, y - 30)]), "#c8603a")
    for k in (-20, -8, 8, 20):
        c.linea(curva([(x + k * 1.4, y - 31), (x + k * 1.1, y - 56), (x + k * .2, y - 81)], False), "#fbf4e8", 1.3)
    c.rett(x - 5, y - 94, x + 5, y - 81, "#f4ead8"), c.poli([(x - 6, y - 94), (x, y - 104), (x + 6, y - 94)], "#c8603a"), c.ell(x, y - 106, 2, 2, ORO)
    c.rett(0, h - 34, w, h, "#d8b48a")
    for r in range(4):
        for k in range(24):
            c.rett(k * 15 - (r % 2) * 7, h - 34 + r * 8.6, k * 15 + 14.4 - (r % 2) * 7, h - 26 + r * 8.6, ("#d8b48a", "#cca47a", "#e2c29a")[(k + r) % 3], sp=.3)
    return c.fine(1.4)


def righello():
    c = P.Carta(17, 128)
    c.rett(1.5, 1.5, 15.5, 126.5, "#ffd860", sp=.8)
    for k in range(26):
        y = 126.5 - k * 4.88
        c.linea([(1.8, y), (4.5 if k % 5 else 8, y)], INK, .7)
    for k in range(1, 6):
        c.titolo(str(k), 11, 126.5 - k * 24.4 + 2.4, .9, ROSSO, True)
    return c.fine(.8)


def attrezzi():
    m, s = P.Carta(20, 30), P.Carta(22, 6)
    m.linea([(10, 28), (10, 8)], LEGNO, 3)
    m.rett(2.5, 2.5, 17.5, 12, "#c89058")
    s.poli([(1.5, 2), (15, 1.6), (20.5, 3), (15, 4.4), (1.5, 4)], "#a8b0c0")
    return m.fine(.7), s.fine(.5)


def raggiera():
    c = P.Carta(230, 230)
    for k in range(18):
        a, b = k * math.pi / 9, k * math.pi / 9 + math.pi / 18
        c.poli([(115, 115), (115 + 114 * math.cos(a), 115 + 114 * math.sin(a)), (115 + 114 * math.cos(b), 115 + 114 * math.sin(b))], "#ffd860", ink=None)
    c.ell(115, 115, 62, 62, "#fff0b0", ink=None)
    return c.piatta()


class David(Chiara):
    n, T0, DUR = "michelangelo5", 29., 8.
    BOTTE, ROMPE = (5.5, 6.0), 6.5                                              # a tempo coi 120 BPM
    X2 = 330
    CAMERA = [(0, -16, 0, 140, 14, 4, 15), (.45, -14, 0, 136, 13, 2, 16), (1.35, 2, 0, 252, 11, -2, 54), (2.3, 4, 0, 238, 10, -4, 54), (2.6, 4, 0, 234, 10, -4, 54),
              (3.15, 330, 0, 268, 13, 6, 66), (5.2, 330, 0, 244, 12, 0, 63), (6.0, 325, 0, 232, 11, -2, 60), (6.48, 325, 0, 226, 11, -2, 60), (6.75, 330, 0, 306, 8, 0, 82),
              (8, 330, 0, 292, 7, 3, 84)]
    EFFETTI = [("whoosh", 0, .6), ("riser", .3, .4), ("tick", 1.32, .8), ("tick", 1.44, .8), ("tick", 1.56, .8), ("tick", 1.68, .8), ("ping", 1.8, .9), ("pop", 2.1, 1), ("whoosh", 2.65, .7),
               ("pop", 3.3, .8), ("pop", 3.75, .8), ("pop", 4.1, .8), ("swish", 4.95, .5), ("clang", 5.5, .5), ("click", 5.5, 1.2), ("clang", 6.0, .6), ("click", 6.0, 1.2),
               ("boom", 6.5, 1.1), ("splash", 6.52, .5), ("choir", 6.6, .7), ("sparkle", 6.9, .7), ("pop", 7.2, .9)]
    PALETTE = (.3, 1.8, 2.3, 3.8, 4.6, 5.8, 6.7, 7.5)
    trema = (5.52, 6.02, 6.52)

    def vista(self, t):
        v = super().vista(t)
        v[5] += 1.6 * sum(math.exp(-(t - b) * 9) * math.cos((t - b) * 60) for b in self.trema if t > b)
        return v

    def cose(self):
        b = blocco()
        tb = bordo(b)
        rotto = Image.fromarray(np.dstack([tb.liv[0][..., :3], tb.liv[0][..., 3]]).clip(0, 255).astype(np.uint8), "RGBA")
        cr = crepe(3)
        rotto.alpha_composite(Image.fromarray(cr.liv[0].clip(0, 255).astype(np.uint8), "RGBA"))
        m, s = attrezzi()
        C = dict(tavolo=P.legno(1300, 900), f1=P.pergamena(300, 190, 11, (250, 244, 226), (226, 206, 168)).piatta(), f2=P.pergamena(300, 190, 12, (246, 236, 208), (214, 190, 146)).piatta(),
                 piazza=piazza(), cantiere=cantiere(), david=bordo(david()), foglia=foglia(), blocco=tb, c1=crepe(1), c2=crepe(2), righello=righello(), mazzuolo=m, scalpello=s,
                 a=persona("#7a5a8a", "#4a2a5a"), b=persona("#4a7a6a", "#8a4a2a"), no1=cartellino(["NOPE."], 40, 17, INK, .95), no2=cartellino(["TOO HARD"], 58, 17, INK, .9),
                 trash=cartellino(["TRASH"], 52, 22, "#fbf0d0", 1.3, fondo="#4a4450"), raggi=raggiera(), macchia=macchia())
        C.update({f"polv{k}": fumo(k, "#eef0f8") for k in range(3)})
        self.pezzi = schegge(rotto)
        return C

    def _statua(self, fr, cam, C, x, y, s, t, nasce):
        P.popup(fr, cam, C["david"], x, y, 1, s, piega=86, ombra=False)
        z = (DH - 108) * s                                                    # la foglia, al posto giusto
        k = P.molla((t - nasce) / .28)
        P.popup(fr, cam, C["foglia"], x - .4 * s, y + .8, 1, .01 + .68 * s / .75 * k, piega=86, z=z - 9.6 * s / .75, ombra=False, gira=0)

    def scenario(self, t, C, fr, cam):
        fr[:] = np.linspace(0, 1, P.H)[:, None, None] * np.array((150., 205., 240.)) + (1 - np.linspace(0, 1, P.H))[:, None, None] * np.array((44., 120., 200.))
        P.piano(fr, cam, C["tavolo"], 160, 150)
        x2 = self.X2
        if t < 3.1:
            P.popup(fr, cam, C["piazza"], 0, -62, 1, 1, piega=88, ombra=False)
            P.piano(fr, cam, C["f1"], 0, 30)
            P.piano(fr, cam, C["macchia"], 0, -2, 2.6, z=.3)
            self._statua(fr, cam, C, 0, 0, .75, t, 2.08)
            u = P.molla((t - 1.3) / .5)
            if u > .02:                                                       # il metro sale: cinque metri e un po'
                w = C["righello"]
                P.popup(fr, cam, w, 45, 1, 1, .97 * min(1.04, u), piega=88, z=13)
        if t > 2.6:
            P.popup(fr, cam, C["cantiere"], x2, -62, 1, 1, piega=88, ombra=False)
            P.piano(fr, cam, C["f2"], x2, 30)
            s = .75
            if t < self.ROMPE:
                P.piano(fr, cam, C["macchia"], x2, -2, 2.6, z=.3)
                P.popup(fr, cam, C["blocco"], x2, 0, 1, s, piega=88)
                n = sum(t > b for b in self.BOTTE)
                if n:
                    P.popup(fr, cam, C[f"c{n}"], x2, .4, 1, s, piega=88, ombra=False)
                giu = 1 - P.liscio((t - 4.95) / .25)                          # gli altri scultori se ne vanno
                for q, dx, b, c in (("a", -42, 3.25, "no1"), ("b", 44, 3.7, "no2")):
                    via = P.liscio((t - 4.8) / .4) * 40 * np.sign(dx)
                    P.popup(fr, cam, C[q], x2 + dx + via, 12, P.molla((t - b) / .3) * giu, .92, piega=82)
                    P.popup(fr, cam, C[c], x2 + dx * .92 + via, 11, P.molla((t - b - .35) / .28) * giu, .78, piega=84, z=48, ombra=False)
            else:
                u = t - self.ROMPE
                P.popup(fr, cam, C["raggi"], x2, -40, 1, (.4 + .8 * P.liscio(u / .35)), piega=89, z=-14, op=.9, ombra=False)
                k = P.molla(u / .45)
                P.piano(fr, cam, C["macchia"], x2, 4 + 20 * k, 3.4, z=.3)
                self._statua(fr, cam, C, x2, 4 + 24 * k, .72 + .26 * k, t, 7.18)

    def davanti(self, t, C, fr, cam):
        x2, s = self.X2, .75
        fatto = False
        if t > 5.1 and t < self.ROMPE:                                        # etichetta e scalpello
            P.popup(fr, cam, C["trash"], x2 + 3, 3, 1, .01 + .9 * P.molla((t - 5.12) / .28), piega=86, z=20, ombra=False, gira=0)
            b = [q for q in (*self.BOTTE, self.ROMPE)]
            pr = min((q for q in b if q >= t), default=b[-1])
            f = min(1, (pr - t) / .32)                                        # 1 = mazzuolo alzato, 0 = colpo
            P.popup(fr, cam, C["scalpello"], x2 - 31, 22, 1, .85, piega=86, z=15, ombra=False)
            P.popup(fr, cam, C["mazzuolo"], x2 - 42 - 4 * P.liscio(f), 25, 1, .56, piega=86, z=3 + 7 * P.liscio(f), ombra=False, gira=0)
            for q in self.BOTTE:
                if 0 < t - q < .4:
                    for k in range(6):
                        a = k * 1.05 + q
                        P.popup(fr, cam, C[f"polv{k % 3}"], x2 - 24 + 34 * (t - q) * math.cos(a), 6, 1, .2 + .3 * (t - q), piega=86, z=15 + 40 * (t - q) * math.sin(a), op=1 - (t - q) / .4,
                                ombra=False)
            fatto = True
        if t >= self.ROMPE:
            u = t - self.ROMPE
            g = np.random.default_rng(3)
            for k, (tex, cx, cy) in enumerate(self.pezzi):                    # la pietra vola via, anche verso chi guarda
                dx, dz = cx - BW / 2, BH - cy
                vx, vy, vz, gi = dx * g.uniform(2.6, 5) + g.uniform(-14, 14), g.uniform(20, 190), g.uniform(20, 95) + (dz - 90) * .5, g.uniform(-300, 300)
                x, y, z = x2 + dx * s + vx * u, 2 + vy * u, dz * s + vz * u - 170 * u * u - tex.h * s / 2
                if z > -20 and y < 195:
                    P.popup(fr, cam, tex, x, y, 1, s, piega=88 + 40 * math.sin(gi * u * .02), z=z, ombra=False, gira=gi * u * .16)
                    fatto = True
            for k in range(16):
                a, v = k * 2.399, 1 - math.exp(-u * 4)
                if u < 1.0:
                    P.popup(fr, cam, C[f"polv{k % 3}"], x2 + 74 * v * math.cos(a), 24 + 12 * math.sin(a), 1, .7 + 1.5 * v, piega=86, z=26 * v * (k % 4) * .7, op=max(0, .95 - u), ombra=False)
                    fatto = True
        return fatto

    def lupo(self, t):
        if t < 2.85:
            ex = "sorpreso" if t < 1.3 else "ma che fai" if t < 2.1 else "sorriso vero"
            return dict(px=-31, py=26, alto=32, ex=ex, br=braccia(RIPOSO, APERTA, (t - 1.2) / .25), costume="scultore")
        if t < self.ROMPE:
            u = P.molla((t - 4.98) / .3) if t > 4.98 else 0
            if u > .05:
                return dict(px=self.X2 - 54, py=24, alto=36 * u, ex="determinato" if t > 5.4 else "capisci", br=PALMO, costume="scultore")
            return None
        ex = "sorpreso" if t < 7.15 else "sorriso vero" if t < 7.6 else "capisci"
        return dict(px=self.X2 - 52, py=46, alto=36, ex=ex, br=APERTA if t > 7.1 else RIPOSO, costume="scultore")
