"""Leonardo, scene 7 (Gioconda), 8 (eredità) e 9 (saluto e loop)."""
import math

import numpy as np
from PIL import Image

from serie.artisti import palco as P
from serie.artisti import ruota as R
from serie.artisti.scena import (APERTA, BLU, FPS, INDICA, INK, LEGNO, ORO, RIPOSO, ROSSO, Scena, braccia, carta_geo, cartellino, cornice, figura, fumo, macchia,
                                 posa_figura, stampa, timbro, vuoto)


def monte(k):
    c = P.Carta(48, 42)
    c.poli([(3, 40), (20 + k * 3, 6), (28, 18), (34, 11), (46, 40)], "#8a90a8")
    c.poli([(20 + k * 3, 6), (28, 18), (34, 11), (46, 40), (26, 40)], "#6a6e8a", ink=None)
    c.poli([(20 + k * 3, 6), (14 + k * 2, 17), (18 + k * 2, 15), (22 + k, 19), (27, 16)], "#fbf8f0", ink=None)
    return c.fine()


def museo():
    c = P.Carta(110, 60)
    c.rett(4, 20, 106, 56, "#e8d0a0")
    c.poli([(2, 20), (8, 10), (102, 10), (108, 20)], "#7a8098")
    c.rett(42, 14, 68, 56, "#f0dcb0")
    c.poli([(40, 14), (44, 3), (66, 3), (70, 14)], "#686e88")
    for x in list(range(9, 38, 8)) + list(range(73, 102, 8)):
        c.rett(x, 26, x + 4, 36, "#5a6a8a", ink=None)
        c.rett(x, 41, x + 4, 52, "#5a6a8a", ink=None)
    c.poli([(50, 56), (50, 36), (55, 30), (60, 36), (60, 56)], "#5a3a2a")
    return c.fine()


def piramide():
    c = P.Carta(56, 36)
    c.poli([(3, 34), (28, 3), (53, 34)], "#a8dce4", sp=.8)
    c.poli([(28, 3), (53, 34), (34, 34)], "#78b4c8", ink=None)
    for k in range(1, 5):
        x = 25 * k / 5
        c.linea([(28 - x, 3 + 31 * k / 5), (28 + x, 3 + 31 * k / 5)], "#fbf8f0", .6)
        c.linea([(28 - x, 3 + 31 * k / 5), (28 + 25 - 2 * x + x - 25 + x, 34)], "#fbf8f0", .5)
        c.linea([(28 + x, 3 + 31 * k / 5), (28 - x + 0, 34)], "#fbf8f0", .5)
    return c.fine(.9)


def misura(k):
    """Barra OVER IT? con k decimi pieni."""
    c = P.Carta(118, 44)
    c.rett(2, 2, 116, 42, "#fbf0d0", sp=.8)
    c.titolo("ARE WE OVER IT?", 59, 7, .78, INK, True)
    c.rett(8, 20, 82, 36, "#d8c294", sp=.8)
    if k:
        c.rett(9, 21, 9 + 72 * k / 10, 35, "#58a868" if k > 3 else ROSSO, ink=None)
    c.titolo(f"{k * 10}%", 99, 24, .9, ROSSO, True)
    return c.fine(.8)


class Gioconda(Scena):
    n, T0, DUR = 7, 47., 9.
    CAMERA = [(0, 102, 34, 214, 28, 10), (1.6, 104, 26, 222, 26, 3), (3.2, 104, 24, 214, 26, -4), (3.75, 76, 50, 210, 42, 4), (4.35, 10, -10, 214, 40, 8),
              (4.95, -66, -50, 206, 38, 0), (5.4, -58, -66, 214, 32, -6), (6.1, -58, -66, 200, 30, 0), (6.6, -54, 32, 236, 42, 6), (9, -54, 30, 224, 40, 0)]
    esce = (230, 0)
    EFFETTI = [("choir", .4, .6), ("pop", .25, .8), ("sparkle", 1.6, .8), ("boom", 2.85, .9), ("whoosh", 3.7, .6), ("steps", 3.9, .5), ("pop", 4.0, .6),
               ("pop", 4.1, .6), ("ping", 4.85, .6), ("pop", 5.05, 1), ("pop", 5.3, 1), ("whoosh", 6.1, .6), ("pop", 6.35, .8), ("riser", 6.5, .6), ("badum", 7.6, .8)]
    PALETTE = (.8, 2.9, 4.3, 5.7, 7.4)
    trema = (2.88,)
    PARTE, ARRIVA = 3.6, 4.95

    def cose(self):
        c, geo = carta_geo(6.5, 46., 15.3, 22, 330, 260, fonte="mondo", seme=31)
        self.geo = geo
        for n, lon, lat, u in (("ITALY", 11.2, 43.6, 1.0), ("FRANCE", 2.6, 46.6, 1.1)):
            x, y = geo(lon, lat)
            c.titolo(n, x + 165, y + 130, u, ROSSO, True)
        p = P.Carta(3, 3)
        p.ell(1.5, 1.5, 1.3, 1.3, ROSSO, ink=None)
        C = dict(tavolo=P.legno(1000, 900), mappa=c.piatta(), quadro=cornice("gioconda", 50, 75, 4), non=cartellino(["NOT", "DELIVERED"], 78, 32, ROSSO, 1.0, bordo=ROSSO), museo=museo(),
                 piramide=piramide(), punto=p.piatta(), macchia=macchia(), nome=cartellino(["MONA LISA"], 70, 18, INK, .9), louvre=cartellino(["LOUVRE"], 52, 17, INK, .95))
        C.update({f"monte{k}": monte(k) for k in range(3)})
        C.update({f"mis{k}": misura(k) for k in range(11)})
        return C

    def strada(self, u):
        """Dall'Italia ad Amboise, passando sopra le Alpi."""
        p = [(92, 62), (74, 30), (40, 6), (6, 14), (-36, -10), (-90, -22)]
        q = np.linspace(0, 1, len(p))
        return float(np.interp(u, q, [a for a, _ in p])), float(np.interp(u, q, [b for _, b in p]))

    def dove(self, t):
        if t < 5.0:
            u = P.liscio((t - self.PARTE) / (self.ARRIVA - self.PARTE))
            x, y = self.strada(u)
            if t < self.PARTE:
                x += 46
                return x, y + 12, 0
            k = min(1, (t - self.PARTE) / .3)
            return x + 46 * (1 - k), y + 12 * (1 - k), 26 * math.exp(-((u - .42) / .16) ** 2) + 5 * abs(math.sin(t * 13)) * (u < .99)
        k = P.liscio((t - 5.7) / .6)
        return -90 + 42 * k, -22 + 44 * k, 0

    def mondo(self, t, C):
        fr, cam = vuoto(), self.cam(t)
        P.piano(fr, cam, C["tavolo"], 0, -80)
        P.piano(fr, cam, C["mappa"], 0, 0)
        ax, ay, az = self.dove(t)
        u = P.liscio((t - self.PARTE) / (self.ARRIVA - self.PARTE))
        if t > self.PARTE:
            for k in range(1, 26):
                if k / 26 < u:
                    P.piano(fr, cam, C["punto"], *self.strada(k / 26), .9, z=.3)
        if t > 4.9:
            P.popup(fr, cam, C["museo"], -63, -72, P.molla((t - 5.0) / .35), .95)
            P.popup(fr, cam, C["piramide"], -48, -58, P.molla((t - 5.25) / .3), .7)
            P.popup(fr, cam, C["louvre"], -40, -42, P.molla((t - 5.45) / .3), .9)
        cose = [(y, "monte%d" % (k % 3), x, y, P.molla((t - 3.75 - k * .05) / .3), s) for k, (x, y, s) in
                enumerate(((4, 22, .8), (10, 2, .9), (30, -8, 1.0), (52, -12, .9), (72, -10, .75)))]
        for y, n, x, yy, su, s in sorted(cose):
            P.popup(fr, cam, C[n], x, yy, su, s)
        # il quadro: grande all'inizio, poi in spalla ad Alex, poi abbracciato
        if t < self.PARTE + .3:
            k = P.liscio((t - self.PARTE) / .3)
            x, y, s, z = 92 + (ax - 92) * k, 62 + (ay - 1 - 62) * k, (.86 - .44 * k) * min(1, .2 + P.molla((t - .15) / .35)), (az + 10) * k
        elif t < 5.7:
            x, y, s, z = ax - 11, ay - 1, .42, az + 10
        else:
            k = P.liscio((t - 5.7) / .6)
            x, y, s, z = ax - 11 - 8 * k, ay - 1, .42 + .16 * k, 10 * (1 - k)
        P.popup(fr, cam, C["quadro"], x, y, 1, s, piega=80, z=z)
        if t < self.PARTE:
            if .9 < t:
                P.popup(fr, cam, C["nome"], 82, 80, P.molla((t - 1.55) / .3), .95)
            v = min(1, (t - 2.75) / .13)
            if v > 0:
                s = 1.9 - 1.1 * v
                P.popup(fr, cam, C["non"], 88, 66, 1, s, piega=80, z=22, op=v, ombra=False, gira=0)
        if t > 6.2:
            k = int(np.interp(t, [6.45, 7.15, 7.35, 7.7], [0, 6, 6, 0]))
            P.popup(fr, cam, C[f"mis{k}"], -54, 92, P.molla((t - 6.3) / .3), .9)
        P.piano(fr, cam, C["macchia"], ax, ay, .8, z=.4, op=max(.2, 1 - az / 40))
        return fr, cam

    def lupo(self, t):
        x, y, z = self.dove(t)
        if t < self.PARTE:
            ex = "sorriso vero" if t < 2.6 else "ma che fai" if t < 3.2 else "capisci"
            return dict(px=x, py=y, alto=44, ex=ex, br=INDICA if 1.3 < t < 2.6 else APERTA if t >= 2.6 else RIPOSO, costume="viaggio")
        ex = "sicuro" if t < 5.1 else "sorriso vero" if t < 6.4 else "sicuro" if t < 7.3 else "ma che fai" if t < 7.9 else "capisci"
        return dict(px=x, py=y, z=z, alto=40, ex=ex, br=APERTA if 5.2 < t < 6.2 or t > 7.3 else RIPOSO, costume="viaggio")


# =========================================================================================== scena 8
def candela(f):
    c = P.Carta(24, 56)
    if f < 3:
        d = (0, 1.2, -1)[f]
        c.poli([(12, 21), (7, 14), (10 + d, 8), (12 + d, 2), (15 + d, 9), (17, 14)], "#f0932a", ink=None)
        c.poli([(12, 20), (9.5, 15), (12 + d * .5, 9), (14.5, 15)], "#fff0a0", ink=None)
    c.linea([(12, 24), (12, 20)], INK, .8)
    c.rett(8.5, 24, 15.5, 48, "#fbf4e0")
    c.poli([(8.5, 24), (15.5, 24), (15.5, 30), (13.5, 33), (12, 29), (8.5, 27)], "#e8d8b0", ink=None)
    c.ell(12, 49, 10, 3.6, ORO)
    return c.fine(.8)


def pagina(k):
    """Foglio di appunti con uno schizzo inventato e righe che sembrano scrittura (nessuna parola)."""
    c = P.pergamena(34, 44, 40 + k, (250, 238, 206), (226, 198, 146))
    r = np.random.default_rng(k)
    for y in range(28, 40, 3):
        x = 5.
        while x < 28:
            w = r.uniform(1.5, 4)
            c.linea([(x, y), (x + w, y)], "#7a5a3a", .7)
            x += w + 1
    if k == 0:
        c.poli([(17, 14), (4, 8), (6, 17), (12, 16), (17, 20), (22, 16), (28, 17), (30, 8)], "#c89a5a", sp=.5)
    elif k == 1:
        c.ell(13, 14, 7, 7, "#c89a5a", sp=.6), c.ell(13, 14, 2, 2, "#fbf0d0", sp=.5), c.ell(24, 18, 4.4, 4.4, "#c89a5a", sp=.6)
    elif k == 2:
        c.ell(17, 14, 9, 9, "#fbf0d0", sp=.6), c.rett(9, 6, 25, 22, "#fbf0d0", sp=.6), c.linea([(17, 7), (17, 21)], INK, .6), c.linea([(10, 12), (24, 12)], INK, .6)
    else:
        c.poli([(6, 20), (17, 6), (28, 20)], "#fbf0d0", sp=.6), c.linea([(17, 6), (17, 24)], INK, .6), c.ell(17, 15, 4, 4, "#c89a5a", sp=.5)
    return c.piatta()


def pila():
    c = P.Carta(44, 150)
    r = np.random.default_rng(8)
    for y in range(148, 1, -2):
        d = r.uniform(-1.6, 1.6)
        c.rett(3 + d, y - 2, 41 + d, y, ("#fbf0d0", "#f0dcae", "#e6cc98")[r.integers(3)], ink="#8a6a44", sp=.3)
    return c.fine(.6)


def ritratto(col, capo):
    """Piccolo dipinto generico (non un'opera precisa)."""
    c = P.Carta(30, 40)
    c.rett(1.5, 1.5, 28.5, 38.5, "#d8a040")
    c.rett(4.5, 4.5, 25.5, 35.5, "#4a5a4a")
    c.poli([(6, 35), (9, 25), (15, 22.5), (21, 25), (24, 35)], col, sp=.4)
    c.ell(15, 16, 4.6, 5.8, "#ecb890", sp=.4)
    c.poli([(10, 17), (10.5, 10), (15, 8), (19.5, 10), (20, 17), (18, 12.5), (12, 12.5)], capo, ink=None)
    return c.fine(.8)


class Eredita(Scena):
    n, T0, DUR = 8, 56., 7.
    esce = (0, 0)
    CAMERA = [(0, 0, -46, 282, 42, 8, 0), (1.3, 0, -48, 270, 40, 3, 0), (2.9, 0, -48, 254, 38, 0, 0), (3.9, 2, 46, 238, 38, -8, 0), (4.8, 2, 46, 226, 36, -3, 0),
              (5.5, 0, 52, 226, 24, 2, 26), (6.4, 0, 52, 230, 14, 6, 70), (7, 0, 52, 214, 8, 8, 110)]
    EFFETTI = [("click", .55, .5), ("swish", .7, .6), ("ping", 1.35, .7), ("pop", 2.95, .8), ("pop", 4.1, .8), ("pop", 4.25, .8), ("pop", 4.4, .8), ("riser", 5.1, .9),
               ("whoosh", 5.6, .7), ("whoosh", 6.1, .8), ("swish", 6.5, .9)]
    PALETTE = (.8, 2.6, 4.6, 5.6, 6.6)

    def cose(self):
        c = P.pergamena(230, 260, 51)
        c.titolo("1452", 44, 50, 1.0, INK, True), c.titolo("1519", 186, 50, 1.0, ROSSO, True)
        c.linea([(34, 72), (196, 72)], "#d0b484", 1.2)
        q = P.Carta(120, 12)
        q.titolo("A FEW PAINTINGS", 60, 2, .9, INK, True)
        lin = P.Carta(170, 8)
        lin.rett(2, 2.6, 168, 5.4, ROSSO, sp=.5)
        C = dict(pochi=q.piatta(), tavolo=P.legno(900, 900), foglio=c.piatta(), linea=lin.piatta(), anni=cartellino(["67 YEARS"], 74, 22, ROSSO, 1.05), pila=pila(), macchia=macchia(),
                 gioconda=cornice("gioconda", 20, 30, 3), dama=ritratto("#8a3a3a", "#5a3418"), uomo=ritratto("#3a5a8a", "#8a5a2a"))
        C.update({f"candela{k}": candela(k) for k in range(4)})
        C.update({f"pag{k}": pagina(k) for k in range(4)})
        C.update({f"fumo{k}": fumo(k, "#e8e4ea") for k in range(2)})
        return C

    SPENTA = 6.0

    def mondo(self, t, C):
        fr, cam = vuoto(), self.cam(t)
        P.piano(fr, cam, C["tavolo"], 0, -60)
        P.piano(fr, cam, C["foglio"], 0, 0)
        u = P.liscio((t - .45) / 1.0)
        if u > 0:
            P.piano(fr, cam, C["linea"], 0, -58, z=.3, u1=max(.01, u))
        P.popup(fr, cam, C["anni"], 0, -66, P.molla((t - 2.95) / .3), 1)
        P.popup(fr, cam, C[f"candela{int(t * 9) % 3}"], 62, -94, P.molla((t - .15) / .3), .9)
        if t > 3.75:
            P.piano(fr, cam, C["pochi"], -14, 62, z=.3, op=min(1, (t - 3.75) / .2))
        for k, (n, x) in enumerate((("dama", -49), ("gioconda", -14), ("uomo", 20))):
            P.popup(fr, cam, C[n], x, 46, P.molla((t - 4.05 - k * .14) / .3), 1.0)
        if t > 5.0:                                             # la pila di pagine cresce fuori dallo schermo
            for x, b, s in ((-66, 5.35, .9), (64, 5.2, .95), (2, 5.05, 1.0)):
                h = 150 * P.liscio((t - b) / .9)
                if h > 1:
                    w, y = 44 * s, 30 if x else 32
                    P.quad(fr, cam, C["pila"], (x - w / 2, y, h * s), (w, 0, 0), (0, 0, -h * s), v1=1)
        if t > 5.3:                                             # pagine in volo, sempre di più e sempre più vicine
            for k in range(64):
                b = 5.3 + k * .022
                v = t - b
                if v > 0:
                    a, vv = k * 2.399, 1 + (k % 5) * .15
                    r = 30 + 12 * (k % 4)
                    x, z = r * math.cos(a + v * 2.2), 8 + v * 88 * vv
                    y = 60 + r * math.sin(a + v * 2.2) * .5 + v * v * (34 + 10 * (k % 3))
                    P.popup(fr, cam, C[f"pag{k % 4}"], x, y, 1, .6 + .42 * v, piega=80 + 24 * math.sin(v * 6 + k), z=z, gira=28 * math.sin(v * 5 + k * 1.7), ombra=False)
        ax, ay = self.dove(t)
        P.piano(fr, cam, C["macchia"], ax, ay, .9, z=.4)
        return fr, cam

    def dove(self, t):
        k = P.liscio((t - 3.2) / .6)
        return 26 + 24 * k, -2 + 86 * k

    def lupo(self, t):
        x, y = self.dove(t)
        ex = "sicuro" if t < 2.4 else "capisci" if t < 3.2 else "sorriso vero" if t < 4.9 else "ma che fai" if t < 5.9 else "sorriso vero"
        return dict(px=x, py=y, z=5 * abs(math.sin(t * 12)) * (3.2 < t < 3.8), alto=46, ex=ex, br=INDICA if 1.0 < t < 2.4 else APERTA if t > 4 else RIPOSO, costume="maestro")


# =========================================================================================== scena 9
class Saluto(Scena):
    """Piazzetta: le pagine lasciano il posto ad Alex; i quadri tornano in giro e la ruota accelera fino al primo fotogramma."""
    n, T0, DUR = 9, 63., 7.
    EFFETTI = [("whoosh", 0, .8), ("pop", .35, .8), ("pop", .7, 1), ("pop", 1.7, .5), ("whoosh", 3.3, .7), ("tick", 4.0, .6), ("tick", 4.8, .6), ("tick", 5.4, .6),
               ("sparkle", 6.1, .9), ("riser", 6.0, .9), ("tick", 6.3, .6), ("tick", 6.5, .6), ("tick", 6.65, .6), ("tick", 6.8, .6), ("tick", 6.9, .6)]
    LENTA, ACC, CHI = 1.35, 1.0, "leonardo"
    INIZIO = 3.35
    RIT = 0                                              # secondi in più del saluto (episodi col saluto più lungo)
    SPARSO = 0                                           # quanto le cose in volo escono dalle file

    def cose(self):
        R._piazza()
        return {f"pag{k}": pagina(k) for k in range(4)}

    tab = None                                           # ha già i suoi colori (piazza e ruota)

    def giro(self, t):
        """Posto della ruota: arriva a 0 a fine scena con la velocità iniziale dell'intro."""
        u = t - self.DUR + 1 / FPS                             # l'ultimo fotogramma coincide col primo dell'intro
        if u >= 0:
            return u * R.VEL0
        a = self.ACC
        if u > -a:
            s = (u + a) / a
            return self.LENTA * u - (R.VEL0 - self.LENTA) * a / 4 * (1 - s ** 4)
        return self.LENTA * u - (R.VEL0 - self.LENTA) * a / 4

    def _ruota(self, fr, t):
        alza = 500 * (1 - P.liscio((t - self.INIZIO) / .5))
        cy, posto, sc, vv = R.CY, R.posto, R.T_SCELTO, self._intro
        R.CY = int(R.CY - alza)
        R.posto = lambda _: self.giro(t)
        try:
            vv._carosello(fr, 0)
        finally:
            R.CY, R.posto = cy, posto

    def disegna(self, i):
        t = i / FPS
        k = (i + 1 - int(self.DUR * FPS)) % int(R.PERIODO * FPS)
        g = P.liscio((t - 5.7 - self.RIT) / .9)
        base = (R._piazza()[k].astype(np.float32) * (1 - g) + R.verde(k) * g).astype(np.uint8)
        self._intro = R.Intro(self.CHI)
        if t > self.INIZIO:
            passo = abs(self.giro(t + .5 / FPS) - self.giro(t - .5 / FPS)) * R.PASSO
            n = min(16, 2 + int(passo * .75 / 7)) if passo > 26 else 1
            acc = 0
            for q in range(n):
                f = base.copy()
                self._ruota(f, t + ((q / (n - 1) - .5) * .75 / FPS if n > 1 else 0))
                acc = acc + f.astype(np.float32)
            fr = (acc / n).astype(np.uint8)
        else:
            fr = base
        self._titolo(fr, t)
        self._alex(fr, t, i)
        if t < 1.1:                                             # le ultime pagine se ne vanno verso l'alto
            f, cam = fr.astype(np.float32), P.Cam(0, 0, 200, 8)
            for q in range(46):
                a, b = q * 2.399, (q % 7) * .035
                v = max(0, t - b)
                x, z = 12 * (q % 8) - 42 + 5 * math.sin(a + v * 6) + self.SPARSO * math.sin(q * 7.3), self.SPARSO * math.cos(q * 4.1) + 24 * (q // 8) - 88 + v * v * 420 + v * 40
                P.popup(f, cam, self.C[f"pag{q % 4}"], x, 60 + q % 5 * 4, 1, 1.0, piega=80 + 20 * math.sin(v * 7 + q), z=z, gira=24 * math.sin(v * 6 + q * 1.7), ombra=False)
            fr[:] = np.clip(f, 0, 255).astype(np.uint8)
        return fr

    def _titolo(self, fr, t):
        for testo, cella, oro, y, b in (("FOLLOW", 5, False, 104, .5), ("8BIT ITALY", 4, True, 164, .68)):
            if b < t < self.INIZIO + .35:
                s = P.molla((t - b) / .3)
                a = R.scritta(testo, cella, oro)
                giu = int(-(1 - min(1, s)) * 200 - 500 * P.liscio((t - self.INIZIO + .1) / .45))
                R.incolla(fr, a, 180 - a.shape[1] // 2, y + giu)

    def _alex(self, fr, t, i):
        x, y, k = 180, 452, 1.48
        r = self.RIT
        m = P.liscio((t - 3.3 - r) / .5)
        x, k = x - 84 * m, k - .15 * m
        fuori = max(0, (t - 6.62 - r) / .3)
        x -= 260 * fuori ** 2
        y -= 60 * math.sin(min(1, fuori) * math.pi) * (fuori < 1)
        if t < .25 or x < -110:
            return
        y += 300 * (1 - min(1, P.molla((t - .25) / .35))) if t < .6 else 0
        ex = "sicuro" if t < .9 else "sorriso vero" if t < 3.4 + r else "sicuro" if t < 4.2 + r else "sorriso vero" if t < 5.7 + r else "capisci" if t < 6.12 + r else "occhiolino"
        br = braccia(RIPOSO, INDICA, (t - .8) / .2) if t < 3.3 + r else braccia(RIPOSO, APERTA, (t - 3.7 - r) / .25) if t < 5.8 + r else INDICA
        posa_figura(fr, figura(k, i, ex, br), x, y)
