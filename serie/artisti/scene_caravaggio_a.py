"""Caravaggio, scena 5: CHIAROSCURO. Luce piatta -> buio totale -> un raggio solo, e la pittura prende vita."""
import math

import numpy as np

from serie.artisti import palco as P
from serie.artisti.luce import X, Y, Rilievo, raggio
from serie.artisti.opere import curva
from serie.artisti.scena import (APERTA, FPS, INDICA, INK, ORO, PALMO, RIPOSO, ROSSO, Scena, alex, braccia, macchia)


def tavolo_scuro():
    """Il tavolo dell'episodio di Caravaggio: lo stesso legno, molto più scuro."""
    t = P.legno(900, 900)
    for a in t.liv:
        a[..., :3] *= np.array((.62, .52, .5))
    return t


def _tubo(p, r):
    c = curva(p, False, 10)
    rr = np.interp(np.linspace(0, len(p) - 1, len(c)), range(len(p)), r)
    d = np.gradient(c, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1)[:, None] + 1e-6)
    return [tuple(q) for q in np.vstack([c + n * rr[:, None], (c - n * rr[:, None])[::-1]])]


def ellisse(cx, cy, rx, ry, rot=0):
    a, r = np.linspace(0, 2 * math.pi, 60, endpoint=False), math.radians(rot)
    x, y = rx * np.cos(a), ry * np.sin(a)
    return [(cx + p * math.cos(r) - q * math.sin(r), cy + p * math.sin(r) + q * math.cos(r)) for p, q in zip(x, y)]


TW, TH = 100, 104                                             # tela del quadro
PELLE, BARBA, PANNO = "#dca070", "#ddd6c4", "#c42a1c"


def tela():
    """Fondo del quadro: parete, tavolo, libri, teschio (omaggio al San Girolamo scrivente)."""
    r = Rilievo(TW, TH)
    r.piatto[:], r.lit[:], r.al[:] = (150, 128, 96), (9, 6, 7), 1
    r.pezzo([(0, 80), (100, 80), (100, 104), (0, 104)], "#7a4a28", 2, 2.4)
    r.pezzo([(3, 78), (30, 78), (31, 99), (24, 96), (17, 101), (9, 97), (3, 100)], "#e6dcc4", 2, 3, pieghe=lambda x, y: .32 * np.sin(x * .62 + 1.2 * np.sin(y * .12)))
    r.pezzo([(6, 74), (34, 74), (35, 80), (5, 80)], "#8a5a2c", 1.4, 3, getta=1.5)
    r.pezzo([(9, 69), (32, 70), (32, 74.5), (8, 74.5)], "#b89058", 1.4, 3, getta=1)
    r.pezzo(ellisse(19, 58, 9.5, 8.6), "#d8c49a", 5, 4.6, getta=2, lucido=.25)          # teschio
    r.pezzo(curva([(13, 62), (25, 62), (25.5, 69), (20, 71), (13.5, 69)]), "#ccb488", 2, 4)
    for x in (15.6, 22.4):
        r.pezzo(ellisse(x, 60.5, 2.5, 2.7), "#1a0e0a", .6, .2, ink=False)
    r.pezzo([(19, 63), (20.6, 66), (17.6, 66)], "#1a0e0a", .4, .2, ink=False)
    for x in (15.5, 17.5, 19.5, 21.5, 23.3):
        r.linea([(x, 67.6), (x, 69.8)], "#2a1a10", .4)
    return r


def santo():
    """Il vecchio col mantello rosso: figura a parte, così può uscire dalla cornice."""
    r = Rilievo(TW, TH)
    def pieghe(x, y):                                         # panno: poche pieghe larghe che scendono a ventaglio dalla spalla
        a, d = np.arctan2(y - 40, x - 66), np.hypot(x - 66, y - 40)
        q = np.sin(a * 7.5 + .8 * np.sin(d * .11) + .5)
        return (1.5 * q + .5 * np.sin(a * 17 + d * .13)) * np.clip(d / 34, 0, 1.15)
    r.pezzo(curva([(60, 44), (76, 42), (90, 52), (97, 72), (97, 92), (70, 95), (44, 92), (40, 80), (47, 60)]), PANNO, 6, 3.4, pieghe=pieghe)
    r.pezzo(curva([(47, 50), (58, 46), (70, 50), (70, 68), (58, 76), (48, 68)]), PELLE, 5, 3.4)                       # petto
    for y in (58, 62, 66):
        r.linea(curva([(51, y), (57, y + 1.6), (64, y)], False), "#7a4426", .5, op=.7)
    r.pezzo(curva([(64, 46), (80, 45), (92, 58), (94, 82), (78, 90), (66, 78), (69, 60)]), PANNO, 6, 3.8, getta=2, pieghe=pieghe)
    r.pezzo(_tubo([(53, 55), (46, 68), (38, 76), (31, 75)], [6.2, 5.4, 4, 3]), PELLE, 4, 4.4, getta=2.4)               # braccio
    r.pezzo(curva([(33, 71), (27, 70.5), (22.5, 74), (25, 78), (32, 79)]), PELLE, 2.4, 4)
    for k in range(3):
        r.pezzo(_tubo([(28, 72.5 + k * 1.9), (23, 73.2 + k * 1.9), (20.6, 75.4 + k * 1.5)], [1.2, 1.1, .9]), PELLE, 1, 4)
    r.linea([(23, 77), (33, 58)], "#f2ead4", .8, fuori=True)                                                                       # penna
    r.pezzo([(38, 49), (35.6, 58), (29, 67), (31.6, 56)], "#f2ead4", .8, 3)
    # testa
    r.linea(ellisse(57, 13, 14, 3.6, -6), "#ffd878", .75, fuori=True)                                                   # aureola
    r.pezzo(curva([(52, 44), (64, 44), (66, 52), (58, 56), (51, 52)]), PELLE, 3, 3)
    r.pezzo(ellisse(66.8, 34.5, 2.4, 3.8, 8), PELLE, 1.4, 4)                                                           # orecchio
    r.pezzo(curva([(45, 28), (47, 18), (56, 13.5), (65, 17), (68, 28), (66, 39), (59, 46), (50, 45), (45.5, 38)]), PELLE, 7, 4.4, getta=2.4, lucido=.5)
    r.pezzo(curva([(45.5, 40), (52, 42.5), (60, 41.5), (67, 35), (67.5, 45), (62, 56), (54, 63), (48, 57), (44.5, 48)]), BARBA, 4, 4,
            pieghe=lambda x, y: .15 * np.sin(x * 1.9 + 1.4 * np.sin(y * .33)) + .1 * np.sin(x * 3.7 - y * .4))
    r.pezzo(curva([(47, 41), (52, 39.2), (58, 41), (59, 44), (52, 42.8), (46.4, 44.6)]), "#ece6d6", 1.4, 4)              # baffi
    r.linea(curva([(49.5, 45), (52.5, 45.8), (56, 45)], False), "#4a1a12", .9)
    for y, a, b in ((21.5, 49.5, 60), (24, 48.5, 61.5), (26.4, 49, 61)):                                                # rughe
        r.linea(curva([(a, y + .5), ((a + b) / 2, y - .6), (b, y + .6)], False), "#7a4426", .5, op=.85)
    for x in (49.3, 58.6):
        r.pezzo(ellisse(x, 32, 3.1, 1.9), "#b07848", 1, 1, ink=False)
        r.linea(curva([(x - 2.4, 32.3), (x, 33.3), (x + 2.4, 32.3)], False), INK, .7)
        r.linea(curva([(x - 2.6, 35.2), (x, 36.2), (x + 2.4, 35)], False), "#8a5230", .4, op=.8)
        r.pezzo(curva([(x - 3.4, 29.6), (x, 27.8), (x + 3.4, 29.4), (x, 30.2)]), "#ece6d6", .8, 3.6, ink=False)
    r.pezzo(curva([(52.4, 29), (54.6, 29), (55.6, 37), (53.6, 39.4), (50.4, 38), (51.6, 34)]), PELLE, 1.8, 5, getta=1)  # naso
    return r


def cornice_vuota():
    c = P.Carta(TW + 14, TH + 14)
    w, h = TW + 14, TH + 14
    for a, col in ((1.5, "#8a5a20"), (2.4, "#c88a34"), (4, "#f0c060"), (5.6, "#a8702a")):
        c.rett(a, a, w - a, h - a, col, sp=.5)
    c.im.paste((0, 0, 0, 0), tuple(int(q * P.S * c.q) for q in (7, 7, w - 7, h - 7)))
    im = c.piatta()
    return im


def cassa(aperta=False):
    c = P.Carta(76, 40)
    c.rett(2, 8, 74, 38, "#8a5a30", sp=.8)
    for y in (18, 28):
        c.linea([(2, y), (74, y)], "#5a3418", .7)
    for x in (4, 68):
        c.rett(x, 8, x + 4, 38, "#6a4220", sp=.5)
    c.rett(10, 13, 66, 33, "#fbf0d0", sp=.6)
    c.titolo("SECRET", 38, 15, .86, ROSSO, True), c.titolo("WEAPON", 38, 24, .86, INK, True)
    return c.fine(.8)


def lanterna():
    c = P.Carta(30, 42)
    c.linea([(15, 2), (15, 9)], "#3a2a20", 1.2)
    c.poli([(7, 14), (15, 7), (23, 14)], "#4a3a34")
    c.rett(8, 14, 22, 35, "#ffe9a0", sp=1)
    c.poli([(15, 18), (19, 26), (15, 32), (11, 26)], "#f49a30", ink=None)
    c.poli([(15, 23), (17, 27), (15, 31), (13, 27)], "#fff6d0", ink=None)
    c.rett(6, 35, 24, 39, "#4a3a34")
    return c.fine(.8)


def ciak(sopra):
    c = P.Carta(56, 46)
    if not sopra:
        c.rett(3, 14, 53, 43, "#231c26", sp=.7)
        c.titolo("SCENE 1", 28, 19, .86, "#fbf0d0", True)
        c.linea([(6, 30), (50, 30)], "#fbf0d0", .5)
        c.testo("CARAVAGGIO", 28, 33, .72, "#fbf0d0", True)
    else:
        c.rett(3, 36, 53, 43, "#fbf0d0", sp=.7)
        for k in range(5):
            x = 5 + k * 10
            c.poli([(x, 43), (x + 5, 43), (x + 8, 36), (x + 3, 36)], "#231c26", ink=None)
    return c.fine(.7)


class Chiaroscuro(Scena):
    n, T0, DUR = "caravaggio5", 29., 9.
    #          t    x   y    dist pitch yaw tz
    CAMERA = [(0, 0, 0, 262, 20, 7, 44), (1.3, 0, 0, 250, 18, 2, 46), (2.3, -2, 0, 214, 13, -2, 54), (3.0, 0, 0, 210, 12, -3, 55), (4.1, 0, 0, 200, 11, 3, 56),
              (5.2, 0, 0, 236, 12, 5, 50), (5.7, 0, 0, 240, 13, 3, 49), (7.4, 0, 0, 218, 14, -4, 50), (9, 0, 0, 206, 14, -6, 51)]
    CLIC, ACCENDE, CIAK, ESCE = 1.32, 2.36, 5.02, 6.55
    EFFETTI = [("pop", .15, .8), ("swish", .95, .7), ("click", CLIC, 1.4), ("click", CLIC + .05, 1.), ("boom", ACCENDE, 1.), ("ping", ACCENDE + .02, .4),
               ("pop", 4.15, .8), ("click", CIAK, 1.5), ("whoosh", 5.3, .5), ("riser", 5.75, .5), ("whoosh", ESCE, .8), ("sparkle", 7.5, .6)]
    PALETTE = (.7, 1.1, 2.7, 3.9, 4.9, 6.2, 7.6)
    trema = (ACCENDE,)

    def cose(self):
        q, s = tela(), santo()
        nero = P.Carta(TW, TH, (10, 6, 9, 255), q=1).piatta()
        f = P.pergamena(230, 230, 31, (226, 206, 164), (176, 138, 92))
        return dict(tavolo=tavolo_scuro(), foglio=f.piatta(), nero=nero, tela_p=q.tex("piatto"), tela_l=q.tex(), santo_p=s.tex("piatto"), santo_l=s.tex(),
                    cornice=cornice_vuota(), cassa=cassa(), lanterna=lanterna(), ciak=ciak(False), asta=ciak(True), macchia=macchia())

    # ---- luce
    def forza(self, t):
        """(luce di stanza, raggio, mezza apertura)"""
        stanza = 1. if t < self.CLIC else .028
        if t < self.ACCENDE:
            return stanza, 0., 1.
        u = t - self.ACCENDE
        lampo = 1 + .5 * math.exp(-u * 12)
        return stanza, lampo * min(1, u / .05), float(P.chiavi([(2.36, 13.5), (3.0, 13.5), (3.5, 8.6), (4.05, 8.6), (4.5, 17), (5.5, 17), (6.2, 15), (7.4, 18), (9, 18)], t)[0])

    def mappa(self, t, cam):
        st, r, lg = self.forza(t)
        if not r:
            return np.full((640, 360), st, np.float32), None
        x, y, _ = cam.punto((3, -4 + 14 * P.liscio((t - self.ESCE) / .9), 66))
        m = raggio((-150, -230), (x + 6, y + 26), lg) * r
        return st + m, m

    def mondo(self, t, C):
        fr, cam = np.zeros((640, 360, 3), np.float32), self.cam(t)
        fr[:] = np.linspace(.5, 1.1, 640)[:, None, None] * np.array((52, 28, 36))
        buio = t >= self.CLIC
        P.piano(fr, cam, C["tavolo"], 0, -80)
        P.piano(fr, cam, C["foglio"], 0, 4)
        w, h, by = TW + 14, TH + 14, -12
        su = P.molla((t - .05) / .45)
        P.quad(fr, cam, C["macchia"], (-w * .62, by - 8, .2), (w * 1.24, 0, 0), (0, 26, 0), .8)
        k = "l" if buio else "p"
        P.popup(fr, cam, C["cornice"], 0, by, su, 1, piega=86, z=2, ombra=False)
        if su > .5:
            P.popup(fr, cam, C[f"tela_{k}"], 0, by + .3, su, 1, piega=86, z=9, ombra=False)
            e = P.liscio((t - self.ESCE) / .9)                   # il santo esce dalla cornice
            s = 1 + .27 * e
            if e > 0:                                             # la sua ombra resta sulla tela
                P.popup(fr, cam, _ombra(C["santo_l"]), 7 * e, by + .5, 1, 1.02, piega=86, z=8, op=.75 * e, ombra=False)
            P.popup(fr, cam, C[f"santo_{k}"], 1 * e, by + .8 + 22 * e, su, s, piega=86 + 3 * e, z=9 - 5 * e + .5 * math.sin(t * 3) * e, ombra=False)
        if t < self.CLIC:
            P.popup(fr, cam, C["lanterna"], -34, 26, 1 if t > .8 else 0, .95, z=6 + 150 * max(0, t - .92) ** 1.4 * 1.6, ombra=False)
            P.popup(fr, cam, C["cassa"], -30, 32 + .01, P.molla((t - .15) / .35), .84, piega=80)
        if 4.1 < t < 5.75:                                        # ciak
            s = P.molla((t - 4.15) / .3) * (1 - P.liscio((t - 5.45) / .3))
            P.popup(fr, cam, C["ciak"], -16, 28, s, .84, piega=82, z=1)
            ap = 24 * (1 - min(1, max(0, (t - self.CIAK + .1) / .1)))
            if s > .5:
                _asta(fr, cam, C["asta"], -16, 28.2, .84, ap)
        ax, ay = self.dove(t)
        P.piano(fr, cam, C["macchia"], ax, ay, .9, z=.4)
        L, m = self.mappa(t, cam)
        fr *= L[..., None] if m is None else (L[..., None] * np.array((1.08, 1., .86)))
        if m is not None:                                         # aria e polvere nel raggio
            aria = m * np.clip(1.05 - Y / 560, .1, 1)
            fr += aria[..., None] * np.array((24, 17, 9))
            r = np.random.default_rng(5)
            for px, py, v, f in zip(r.uniform(0, 360, 46), r.uniform(0, 520, 46), r.uniform(5, 16, 46), r.uniform(0, 6, 46)):
                x, y = int(px + 9 * math.sin(t * .8 + f)) % 360, int(py + v * t) % 520
                fr[y, x] += m[y, x] * np.array((130, 104, 62))
        return fr, cam

    def dove(self, t):
        if t < self.CLIC:
            return 46, 34
        return 41 - 6 * P.liscio((t - 2.4) / .5) + 3 * P.liscio((t - self.ESCE) / .35), 34

    def lupo(self, t):
        x, y = self.dove(t)
        if t < self.CLIC:
            ex, br = "sicuro", braccia(RIPOSO, INDICA, (t - .5) / .3)
        elif t < self.ACCENDE:
            ex, br = "sicuro", RIPOSO
        elif t < 4.1:
            ex, br = "sorriso vero" if t > 2.9 else "ma che fai", APERTA
        elif t < 5.7:
            ex, br = "capisci", INDICA
        elif t < self.ESCE + .1:
            ex, br = "sicuro", PALMO
        else:
            ex, br = "ma che fai" if t < 7.9 else "sorriso vero", APERTA
        return dict(px=x, py=y, alto=44, ex=ex, br=br, costume="pittore")

    def disegna(self, i):
        t = i / FPS
        a, b = self.vista(max(0, t - .5 / FPS)), self.vista(min(self.DUR, t + .5 / FPS))
        v = float(np.hypot(*(b - a)[:2])) * P.FOC / a[2]
        n, acc = (1 if v < 14 else min(6, 2 + int(v / 14))), 0
        for q in range(n):
            acc = acc + self.mondo(t + ((q + .5) / n - .5) * .6 / FPS if n > 1 else t, self.C)[0]
        fr = P.quantizza(acc / n, self.tab, 11.)
        # Alex: stesso disegno, illuminato dalla stessa luce della scena (a gradini, come i pixel)
        cam, segno = self.cam(t), np.full((640, 360, 3), 255, np.uint8)
        segno[:] = (255, 0, 255)
        alex(segno, cam, i, **self.lupo(t))
        m = (segno != (255, 0, 255)).any(-1)
        L, r = self.mappa(t, cam)
        if t >= self.CLIC and m.any():
            xs = np.nonzero(m.any(0))[0]
            lato = np.clip(1.25 - (X - xs[0]) / max(1, xs[-1] - xs[0]), 0, 1)          # il lato verso il raggio è più chiaro
            k = .05 + (0 if r is None else 1) * np.clip(.20 + .95 * np.maximum(L, .32 * min(1, (t - self.ACCENDE) / .1)) * lato, 0, 1.05)
            k = np.floor(k * 9 + P._B + .5) / 9
            c = segno.astype(np.float32)
            verde = (c[..., 1] > c[..., 0] + 24) & (c[..., 1] > c[..., 2] + 10) & m
            occhi = verde.copy()
            for _ in range(3):                                    # gli occhi restano accesi nel buio
                g = occhi.copy()
                g[1:] |= occhi[:-1]; g[:-1] |= occhi[1:]; g[:, 1:] |= occhi[:, :-1]; g[:, :-1] |= occhi[:, 1:]
                occhi = g & m & (verde | (c.min(-1) > 170) | (c.max(-1) < 60))
            c = c * np.clip(k, .04, 1.05)[..., None] * (np.array((1.05, .98, .88)) if r is not None else 1)
            acceso = max(0, 1 - max(0, t - self.ACCENDE) / .15)
            if acceso > 0 and not (1.88 < t < 1.98):              # un battito di ciglia al buio
                c[occhi] = c[occhi] * (1 - acceso) + segno[occhi] * acceso
            segno = np.clip(c, 0, 255).astype(np.uint8)
        fr[m] = segno[m]
        s = P.liscio((t - 4.0) / .3) * (1 - P.liscio((t - 5.4) / .3))  # bande nere da cinema
        if s > 0:
            fr[:int(74 * s)] = (6, 4, 8)
            fr[640 - int(90 * s):] = (6, 4, 8)
        return fr


_OM = {}


def _ombra(tex):
    if id(tex) not in _OM:
        t = P.Tex.__new__(P.Tex)
        t.__dict__.update(tex.__dict__)
        t.liv = [np.concatenate([a[..., :3] * 0, a[..., 3:]], -1) for a in tex.liv]
        _OM[id(tex)] = t
    return _OM[id(tex)]


def _asta(fr, cam, tex, x, y, s, gradi):
    """Asta del ciak incernierata a sinistra: gradi = apertura."""
    a, g, w, h = math.radians(82), math.radians(gradi), tex.w * s, tex.h * s
    alto = np.array([0, -math.cos(a), math.sin(a)])
    U, V = np.array([math.cos(g), 0, 0]) + alto * math.sin(g), alto * math.cos(g) - np.array([math.sin(g), 0, 0])
    perno = np.array([x - w / 2 + 3 * s, y, 1]) + alto * (h - 14 * s)          # angolo basso sinistro dell'asta
    O = perno - U * 3 * s - V * 3 * s + V * h
    P.quad(fr, cam, tex, O, U * w, -V * h)
