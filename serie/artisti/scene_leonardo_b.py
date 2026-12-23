"""Leonardo, scene 5 (cavallo) e 6 (sfumato)."""
import math

import numpy as np
from PIL import Image, ImageFilter

from serie.artisti import palco as P
from serie.artisti.opere import curva, opera
from serie.artisti.scena import (APERTA, BLU, FERRO, INDICA, INK, LEGNO, ORO, PALMO, RIPOSO, ROSSO, Scena, braccia, cartellino, fumo, macchia, stampa, timbro,
                                 vuoto)
from serie.artisti.scena_lettera import cannone


def _tubo(p, r):
    """Contorno di un arto che passa per i punti p con raggi r."""
    c = curva(p, False, 8)
    rr = np.interp(np.linspace(0, len(p) - 1, len(c)), range(len(p)), r)
    d = np.gradient(c, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1)[:, None] + 1e-6)
    return np.vstack([c + n * rr[:, None], (c - n * rr[:, None])[::-1]])


def cavallo():
    """Il cavallo di creta, al passo, muso a sinistra. Pezzi uniti: prima tutti i contorni, poi i colori."""
    c = P.Carta(124, 122)
    dietro = [_tubo([(44, 66), (30, 74), (28, 88), (38, 94)], [8, 5.5, 3.4, 3.2]), _tubo([(88, 66), (92, 82), (100, 94), (98, 112)], [10, 6, 3.6, 3.6])]
    coda = curva([(98, 46), (112, 52), (117, 74), (111, 94), (107, 74), (98, 58)])
    corpo = curva([(38, 50), (56, 44), (78, 45), (96, 42), (105, 54), (100, 72), (80, 76), (56, 78), (40, 74), (34, 62)])
    collo = curva([(38, 72), (34, 58), (31, 40), (29, 26), (38, 16), (50, 22), (60, 36), (66, 48), (56, 66)])
    testa = curva([(28, 14), (37, 11), (41, 20), (35, 29), (24, 38), (16, 45), (10, 43), (10, 36), (18, 25)])
    davanti = [_tubo([(44, 66), (42, 84), (43, 98), (42, 113)], [9, 5, 3.4, 3.6]), _tubo([(92, 60), (86, 78), (92, 94), (84, 112)], [12, 7, 3.6, 3.6])]
    orecchi = [[(30, 14), (30, 2), (36, 12)], [(35, 13), (39, 3), (41, 15)]]
    zoccoli = [[(37, 111), (47, 111), (48, 117), (35, 117)], [(79, 110), (89, 110), (90, 117), (77, 117)], [(93, 110), (103, 110), (104, 117), (92, 117)],
               [(35, 90), (43, 92), (42, 99), (34, 97)]]
    chiari = [(q, "#a8683e") for q in dietro + [coda]] + [(q, "#cc8a58") for q in [corpo, *davanti, collo, testa, *orecchi]] + [(q, "#8a5230") for q in zoccoli]
    for q, _ in chiari:
        c.poli(q, INK, sp=1.6)
    for q, col in chiari:
        c.poli(q, col, ink=None)
    c.poli(curva([(40, 14), (52, 20), (64, 36), (70, 48), (62, 46), (52, 32), (43, 23)]), "#a8683e")
    c.poli(curva([(46, 70), (60, 74), (80, 72), (98, 66), (90, 75), (62, 78)]), "#b47448", ink=None)
    c.ell(29, 22, 1.7, 1.7, INK, ink=None)
    c.ell(13, 40, .9, .9, INK, ink=None)
    c.linea([(12, 44), (19, 41)], INK, .7)
    for q in ([(60, 52), (66, 60)], [(84, 50), (90, 58)], [(44, 52), (47, 60)]):
        c.linea(q, "#e8b080", 1.4)
    return c.fine()


def righello():
    c = P.Carta(16, 124)
    c.rett(2, 2, 14, 122, "#f0c860", sp=.7)
    for k in range(24):
        c.linea([(2, 6 + k * 5), (9 if k % 4 == 0 else 5.5, 6 + k * 5)], INK, .7)
    return c.fine(.7)


def lingotti():
    c = P.Carta(60, 36)
    for x, y in ((3, 24), (21, 24), (39, 24), (12, 14), (30, 14), (21, 4)):
        c.poli([(x, y + 9), (x + 3, y), (x + 14, y), (x + 17, y + 9)], "#d08a34")
        c.poli([(x + 3, y), (x + 14, y), (x + 13, y + 2.6), (x + 4, y + 2.6)], "#f6c868", ink=None)
    return c.fine()


def bersaglio():
    c = P.Carta(42, 42)
    for r, col in ((19, "#fbf4e0"), (14.5, ROSSO), (10, "#fbf4e0"), (5, ROSSO)):
        c.ell(21, 21, r, r, col, sp=.7)
    return c.fine(.7)


def freccia():
    c = P.Carta(30, 8)
    c.linea([(3, 4), (24, 4)], "#6a3a20", 1.3)
    c.poli([(23, 1), (29, 4), (23, 7)], FERRO)
    c.poli([(1, 1), (7, 1), (9, 4), (7, 7), (1, 7), (3, 4)], "#fbf0d0")
    return c.fine(.5)


def arciere():
    c = P.Carta(34, 44)
    c.poli([(8, 20), (20, 20), (22, 42), (6, 42)], "#34509a")
    c.ell(14, 13, 5, 6, "#ecb890")
    c.poli([(6.5, 10), (9, 3), (19, 3), (21.5, 10)], FERRO)
    c.ell(16, 13, .9, 1, INK, ink=None)
    c.linea([(16, 25), (27, 23)], "#ecb890", 2.6)
    c.linea(curva([(24, 8), (31, 16), (31, 30), (24, 38)], False), "#6a3a20", 1.5)
    c.linea([(24, 8), (24, 38)], INK, .4)
    c.poli([(14, 26), (12, 29), (14, 34), (16, 29)], "#f0c850", ink=None)
    return c.fine()


def orecchio():
    c = P.Carta(14, 18)
    c.poli([(2, 16), (5, 2), (12, 15)], "#cc8a58")
    c.poli([(4.5, 14), (6, 6), (9.5, 13.5)], "#a8683e", ink=None)
    return c.fine(.7)


class Cavallo(Scena):
    n, T0, DUR = 5, 33., 8.
    CAMERA = [(0, -4, -30, 230, 24, 14), (1.2, 0, -42, 276, 24, 6), (2.15, 0, -44, 284, 24, 0), (2.65, 0, 104, 210, 40, -8), (3.7, 0, 104, 196, 38, 0),
              (4.3, -10, -40, 290, 24, 8), (6.0, -10, -40, 280, 24, -4), (6.6, 0, 0, 232, 28, -6), (8, 6, 10, 196, 28, -2)]
    H = (8, -14)
    FRECCE = [(5.15, 58, 62), (5.3, 70, 54), (5.42, 64, 70), (5.55, 80, 62), (5.68, 60, 52), (5.8, 74, 68), (5.95, 34, 78)]
    CADE = 6.15
    EFFETTI = [("pop", .2, .8), ("riser", .6, .5), ("ping", 1.55, .7), ("whoosh", 2.2, .6), ("clink", 2.5, 1), ("pop", 3.0, 1), ("pop", 3.12, 1), ("pop", 3.24, 1),
               ("boom", 3.5, .6), ("whoosh", 3.9, .6), ("pop", 4.35, .7), ("pop", 5.0, .8), ("swish", 5.05, .7), ("swish", 5.25, .7), ("swish", 5.45, .7),
               ("swish", 5.65, .7), ("click", 5.35, .8), ("click", 5.6, .8), ("boom", 6.4, 1), ("badum", 6.75, .7)]
    PALETTE = (.8, 2.0, 3.0, 3.6, 5.6, 7.2)
    trema = (3.5, 6.42)

    def cose(self):
        c = P.pergamena(230, 300, 17, (236, 222, 186))
        for x in range(10, 225, 10):
            c.linea([(x, 6), (x, 170)], "#d4bc8c", .3)
        for y in range(10, 171, 10):
            c.linea([(6, y), (224, y)], "#d4bc8c", .3)
        for r in (30, 42):
            c.linea([(115 + r * math.cos(a), 118 + r * .7 * math.sin(a)) for a in np.linspace(0, 6.3, 60)], "#b89a68", .5)
        c.titolo("GIANT HORSE", 115, 152, 1.15, ROSSO, True)
        b = P.Carta(80, 14)
        b.titolo("BRONZE", 40, 2, 1.2, INK, True)
        C = dict(bronzo=b.piatta(), tavolo=P.legno(900, 900), foglio=c.piatta(), cavallo=cavallo(), righello=righello(), lingotti=lingotti(), bersaglio=bersaglio(), freccia=freccia(),
                 arciere=arciere(), orecchio=orecchio(), macchia=macchia(), creta=cartellino(["CLAY"], 40, 18, ROSSO, .95),
                 affusto=cannone("a"), canna=cannone("canna"), rotto=timbro("OOPS", 56, 22, u=1.3))
        C.update({f"fumo{k}": fumo(k, "#e8d0a8") for k in range(3)})
        return C

    def mondo(self, t, C):
        fr, cam = vuoto(), self.cam(t)
        hx, hy = self.H
        P.piano(fr, cam, C["tavolo"], 0, -80)
        P.piano(fr, cam, C["foglio"], 0, 20)
        if 2.1 < t < 4.3:
            P.piano(fr, cam, C["bronzo"], 0, 122, z=.3, op=min(1, (t - 2.1) / .2, (4.3 - t) / .3))
        su = P.molla((t - .1) / .5)
        cade = min(1, max(0, (t - self.CADE) / .27))
        if cade:
            su = 1 - cade ** 2 * .97
        cresce = .46 + .36 * P.liscio((t - .5) / 1.0)
        trem = .8 * math.sin(t * 60) if 5.2 < t < self.CADE else 0
        P.popup(fr, cam, C["cavallo"], hx + trem, hy, su, cresce, piega=80)
        if t < 5.0:
            P.popup(fr, cam, C["righello"], -58, hy + 2, P.molla((t - .5) / .4), cresce, piega=80)
        if 4.2 < t < self.CADE:
            P.popup(fr, cam, C["creta"], 20, 14, P.molla((t - 4.3) / .3), 1)
        w = C["cavallo"].w
        if t > 4.95 and cade < .6:
            P.popup(fr, cam, C["bersaglio"], hx + 4 + trem, hy + 1.5, P.molla((t - 4.98) / .3) * (1 - cade ** 2), .85, z=36, ombra=False)
        for k in range(3):                                      # arcieri francesi
            if 4.6 < t < 7.6:
                P.popup(fr, cam, C["arciere"], -78 + k * 15, 24 + k * 11, P.molla((t - 4.7 - k * .08) / .3), .8)
        if cade < .5:
            for b, x, y in self.FRECCE:
                u = (t - b) / .16
                if u > 0:
                    v = min(1, u)
                    X, Z = hx + (x - w / 2) * cresce, (C["cavallo"].h - y) * cresce
                    P.popup(fr, cam, C["freccia"], -60 + (X - 10 + 60) * v, 40 + (hy + 3 - 40) * v, 1, .85, z=22 + (Z - 22) * v + 16 * math.sin(math.pi * v),
                            ombra=False)
        if cade > 0:
            u = t - self.CADE - .2
            if 0 < u < 1.3:
                for k in range(8):
                    P.popup(fr, cam, C[f"fumo{k % 3}"], hx - 56 + k * 16, hy + 4 + (k % 3) * 3, 1, .6 + 1.5 * min(1, u * 2.4), z=2 + u * 20 * (1 + k % 2 * .6),
                            op=max(0, 1 - u / 1.3), ombra=False)
            stampa(fr, cam, C["rotto"], hx - 24, 4, t, 6.75, -8, 1)
        if 2.2 < t < 4.4:                                       # il bronzo diventa cannoni
            f = P.liscio((t - 2.95) / .3)
            if f < 1:
                P.popup(fr, cam, C["lingotti"], 0, 104, P.molla((t - 2.42) / .3) * (1 - .9 * f), 1.25)
            for k in range(3):
                s = P.molla((t - 3.0 - k * .12) / .3)
                if s > 0:
                    rin = 5 * math.exp(-(t - 3.5) * 8) if t > 3.5 else 0
                    x, y = (-32, 26, -4)[k] - rin, (92, 96, 114)[k]
                    P.popup(fr, cam, C["canna"], x, y - 1, s, .72, z=3)
                    P.popup(fr, cam, C["affusto"], x, y, s, .72)
                    if 3.5 < t < 4.2:
                        u = t - 3.5
                        P.popup(fr, cam, C[f"fumo{k}"], x + 26 + u * 16, y + 1, 1, .4 + u, z=20 + u * 20, op=1 - u / .7, ombra=False)
        ax, ay = self.dove(t)
        P.piano(fr, cam, C["macchia"], ax, ay, .8, z=.4)
        if t > 6.55:
            P.popup(fr, cam, C["orecchio"], ax + 23, ay + 1, 1, 1.0, z=25 + math.sin(t * 5), ombra=False)
        return fr, cam

    def dove(self, t):
        return (44, 34)

    def lupo(self, t):
        x, y = self.dove(t)
        if 2.45 < t < 3.95:
            return dict(px=38, py=134, alto=40, ex="sicuro" if t < 3.0 else "ma che fai", br=braccia(RIPOSO, APERTA, (t - 3.0) / .2), costume="farsetto")
        ex = "sicuro" if t < 1.2 else "sorriso vero" if t < 4 else "sicuro" if t < 5.1 else "ma che fai" if t < 7.0 else "capisci"
        br = braccia(RIPOSO, INDICA, (t - .8) / .25) if t < 4 else PALMO if 5.1 < t < 6.5 else APERTA if t > 6.5 else RIPOSO
        return dict(px=x, py=y, alto=38, ex=ex, br=br, costume="farsetto")


# =========================================================================================== scena 6
RX, RY, RW, RH = 24, 14, 52, 62                               # ritaglio del volto nella tela 100x150


def volti():
    """Il volto con lo sfumato e la versione 'dura' (pochi toni piatti e linee nere)."""
    k = 14
    a = opera("gioconda", 100 * k, 150 * k)[RY * k:(RY + RH) * k, RX * k:(RX + RW) * k]
    im = Image.fromarray(a).filter(ImageFilter.GaussianBlur(3))
    piatto = im.filter(ImageFilter.MedianFilter(9)).quantize(10, Image.MEDIANCUT, dither=0).convert("RGB").filter(ImageFilter.ModeFilter(9))
    b = np.asarray(piatto, float)
    g = b @ (.3, .59, .11)
    e = np.zeros(g.shape, bool)
    e[1:] |= np.abs(np.diff(g, axis=0)) > 30
    e[:, 1:] |= np.abs(np.diff(g, axis=1)) > 30
    e = np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    b[e] = (30, 14, 12)
    h, w = g.shape                                        # una macchia d'ombra sul collo: si uniforma alla pelle
    q = b[int(.66 * h):int(.86 * h), int(.45 * w):int(.665 * w)]
    q[q.sum(-1) < 360] = np.median(q.reshape(-1, 3), 0)
    return P.Tex(im.convert("RGBA"), RW * 2, RH * 2), P.Tex(Image.fromarray(b.astype(np.uint8)).convert("RGBA"), RW * 2, RH * 2)


def maniglia():
    c = P.Carta(18, 132)
    c.rett(7.6, 2, 10.4, 130, "#fbf4e0", sp=.6)
    c.ell(9, 66, 7, 7, ORO)
    c.poli([(4, 66), (7.5, 62.5), (7.5, 69.5)], INK, ink=None), c.poli([(14, 66), (10.5, 62.5), (10.5, 69.5)], INK, ink=None)
    return c.piatta()


class Sfumato(Scena):
    n, T0, DUR = 6, 41., 6.
    CAMERA = [(0, 0, 12, 262, 60, -8), (1.6, 0, 10, 250, 62, -3), (2.6, 0, 8, 240, 63, 0), (4.4, 0, 6, 228, 63, 3), (6, 0, 4, 240, 60, 0)]
    EFFETTI = [("pop", .3, .7), ("ping", 1.0, .5), ("boom", 1.95, .6), ("sparkle", 2.0, .7), ("swish", 2.8, 1), ("swish", 3.5, .8), ("whoosh", 4.5, .9)]
    PALETTE = (.6, 2.2, 3.2, 4.2, 5.2)
    trema = (1.98,)

    def cose(self):
        c = P.pergamena(150, 200, 21)
        c.titolo("REALLY A LEONARDO?", 75, 12, .72, INK, True)
        c.rett(21, 27, 129, 155, INK, sp=1)
        m, d = volti()
        C = dict(tavolo=P.legno(900, 800), foglio=c.piatta(), morbido=m, duro=d, maniglia=maniglia(), titolo=cartellino(["SFUMATO"], 100, 28, ROSSO, 1.6),
                 duroT=cartellino(["HARD LINES"], 66, 16, INK, .8), morbidoT=cartellino(["SOFT SHADOWS"], 80, 16, INK, .8), macchia=macchia())
        C.update({f"fumo{k}": fumo(k + 5, "#e8e4ea") for k in range(3)})
        return C

    def cursore(self, t):
        """Quota del volto già sfumata: 0 = tutto duro, 1 = tutto morbido."""
        return float(P.chiavi([(2.75, 0), (3.35, .62), (3.7, .4), (4.35, 1)], t)[0])

    def mondo(self, t, C):
        fr, cam = vuoto(), self.cam(t)
        P.piano(fr, cam, C["tavolo"], 0, -40)
        P.piano(fr, cam, C["foglio"], 0, 0)
        w, h, x0, y0 = C["duro"].w, C["duro"].h, -52, -71
        P.quad(fr, cam, C["duro"], (x0, y0, .3), (w, 0, 0), (0, h, 0))
        q = self.cursore(t)
        if q > 0:
            P.quad(fr, cam, C["morbido"], (x0, y0, .4), (w, 0, 0), (0, h, 0), u1=q)
        if 2.6 < t < 4.5:
            P.piano(fr, cam, C["maniglia"], x0 + w * q, y0 + h / 2, z=.6)
        if t > 4.4:                                             # fumo: tutto si scioglie
            for k in range(12):
                u = t - 4.45 - (k % 4) * .1
                if u > 0:
                    a = k * 2.4
                    P.popup(fr, cam, C[f"fumo{k % 3}"], 44 * math.cos(a) * (1 + u * .5), 6 + 40 * math.sin(a), 1, .7 + u * 2.2, piega=60, z=4 + u * 34,
                            op=min(1, u * 4) * max(0, .85 - u * .5), ombra=False)
        if 1.8 < t < 2.9:
            P.popup(fr, cam, C["titolo"], -9, 30, .9 * P.molla((t - 1.88) / .3) * (1 if t < 2.7 else max(.02, 1 - (t - 2.7) / .2)), 1.0, z=2)
        if 2.8 < t < 4.4:
            P.piano(fr, cam, C["morbidoT"], -26, -60, .62 * P.molla((t - 2.85) / .3), z=1)
        if 3.55 < t < 4.4 or .3 < t < 1.8:
            P.piano(fr, cam, C["duroT"], 28 if t > 2 else 0, -60 if t > 2 else 62, (.66 if t > 2 else 1) * P.molla((t - (3.6 if t > 2 else .5)) / .3), z=1)
        P.piano(fr, cam, C["macchia"], 46, 70, .8, z=.5)
        return fr, cam

    def lupo(self, t):
        ex = "sicuro" if t < 1.7 else "sorriso vero" if t < 2.8 else "capisci" if t < 4.5 else "sorriso vero"
        br = braccia(RIPOSO, INDICA, (t - .4) / .25) if t < 2.6 else PALMO if t < 4.5 else APERTA
        return dict(px=46, py=70, alto=46, ex=ex, br=br, costume="pittore")
