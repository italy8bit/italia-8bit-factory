"""Bernini, scene 2 (nascita e "nuovo Michelangelo"), 3 (il David che lancia) e 5 (il campanile crollato)."""
import math

import numpy as np
from PIL import Image

from serie.artisti import palco as P
from serie.artisti.marmo import DH, M, M2, M3, SEGNO, _tubo, bordo, david, ellisse, foglia, marmo, schegge
from serie.artisti.opere import curva
from serie.artisti.scena import (APERTA, INDICA, INK, LEGNO, ORO, PALMO, RIPOSO, ROSSO, braccia, carta_geo, cartellino, cornice, fumo, macchia, persona, timbro, stampa)
from serie.artisti.scene_bernini_a import mantovana, quinta, quinta_specchio, tramonto
from serie.artisti.scene_leonardo_a import borgo, spillo
from serie.artisti.scene_michelangelo_a import Chiara, attrezzi

SERA = (np.linspace(0, 1, P.H)[:, None, None] * np.array((240., 130., 90.)) + (1 - np.linspace(0, 1, P.H))[:, None, None] * np.array((80., 44., 120.))).astype(np.float32)
VIOLA = np.array([(92, 78, 104), (128, 112, 132), (170, 152, 160)], float)


class Barocca(Chiara):
    """Luce e colori dell'episodio di Bernini: tramonto, sipario, oro; ombre del marmo viola."""

    def tinta(self, t):
        return np.array((1.06, .98, .92))

    @P.functools.cached_property
    def tab(self):
        return P.tabella(np.concatenate([P.tavolozza([self.mondo(t, self.C)[0] for t in self.PALETTE], 53), VIOLA]))

    def teatro(self):
        q = P.Carta(76, 240)
        q.im = quinta_specchio()
        return dict(quinta=quinta(), quinta2=q.fine(1.2), mant=mantovana(), cielo=tramonto(), macchia=macchia())

    def sipario(self, fr, cam, C, x, apre=1., y=4, largo=74):
        for l, q in ((-1, "quinta"), (1, "quinta2")):
            P.popup(fr, cam, C[q], x + l * (largo + 22 * apre), y, 1, 1, piega=89, ombra=False)
        P.popup(fr, cam, C["mant"], x, y - 1, 1, 1, piega=89, z=165, ombra=False)


def foglio(w, h, seme):
    return P.pergamena(w, h, seme, (250, 238, 214), (228, 190, 150))


# =========================================================================================== scena 2
def officina():
    """La bottega del padre scultore, a Napoli: dalla finestra si vede il vulcano."""
    c = P.Carta(150, 104)
    c.rett(2, 2, 148, 102, "#eec08a")
    c.poli([(48, 70), (48, 26), (56, 15), (75, 10), (94, 15), (102, 26), (102, 70)], "#f79a50")
    c.ell(88, 32, 7, 7, "#ffe690", ink=None)
    c.poli(curva([(49, 62), (58, 50), (68, 34), (72, 36), (77, 34), (88, 50), (101, 60), (101, 69), (49, 69)]), "#7a4a8a", sp=.4)
    c.rett(48.6, 62, 101.4, 69.6, "#4a8ac0", ink=None)
    c.linea([(75, 10), (75, 70)], LEGNO, 2), c.rett(44, 69, 106, 73, LEGNO)
    for x0 in (6, 110):
        for y in (34, 62):
            c.rett(x0, y, x0 + 34, y + 3.4, LEGNO)
    for x, y in ((14, 34), (32, 34), (120, 62), (136, 34)):                      # teste di gesso sulle mensole
        c.rett(x - 4, y - 4, x + 4, y, "#d2d6e8", sp=.4), c.ell(x, y - 10, 4.6, 6, "#f0f0f6", sp=.5), c.linea([(x - 2, y - 11), (x - .6, y - 11)], SEGNO, .6), c.linea([(x + 1, y - 11), (x + 2.4, y - 11)], SEGNO, .6)
    c.rett(118, 14, 140, 27, "#c8603a", sp=.4)
    for x in (10, 20, 29):
        c.rett(x, 52, x + 5, 62, ("#c83a4a", "#e8b040", "#4a8ac0")[x % 3], sp=.4)
    return c.fine(1.2)


def padre():
    c = P.Carta(34, 62)
    c.poli([(8, 27), (26, 27), (28, 60), (6, 60)], "#8a5a9a"), c.poli([(11, 34), (23, 34), (25, 58), (9, 58)], "#f0e2c6")
    c.linea([(8, 30), (4, 45)], "#6a3a7a", 2.4), c.linea([(26, 30), (30, 45)], "#6a3a7a", 2.4)
    c.ell(17, 17, 7, 8.4, "#e8b088")
    c.poli(curva([(10, 18), (13, 22.4), (17, 22), (21, 22.4), (24, 18), (23, 27), (17, 31), (11, 27)]), "#4a2a20"), c.poli(curva([(9.6, 13), (11, 6), (17, 4), (23, 6), (24.4, 13), (17, 9.6)]), "#4a2a20")
    for x in (14, 20):
        c.ell(x, 16.6, .9, 1.1, INK, ink=None), c.linea([(x - 1.6, 13.8), (x + 1.6, 13.4)], INK, .7)
    c.linea(curva([(14.6, 23.6), (17, 25), (19.6, 23.6)], False), "#f4e8dc", .9)
    return c.fine(.9)


def testina(k):
    """La testa che scolpisce da bambino: k = quanto è finita."""
    r = marmo(30, 40)
    if k == 0:
        r.pezzo([(6, 6), (13, 3), (24, 5), (26, 20), (25, 37), (5, 37), (4, 20)], M3, 3, 3)
        return r
    r.pezzo(curva([(4, 38), (6, 31), (12, 28), (18, 28), (24, 31), (26, 38)]), M2, 3, 3.4), r.pezzo([(11.6, 23), (18.6, 23), (19, 30), (11, 30)], M2, 2, 3)
    r.pezzo(ellisse(15, 16, 7.4, 9.4), M, 4, 3.6, getta=1)
    for x in (12, 18.4):
        r.linea(curva([(x - 1.8, 15.4), (x, 14.4), (x + 1.8, 15.4)], False), SEGNO, .7), r.linea(curva([(x - 2, 12.6), (x, 11.6), (x + 2, 12.6)], False), SEGNO, .6)
    r.pezzo(curva([(14.4, 14), (15.8, 14), (16.6, 18.4), (14, 18.6)]), M, 1, 4, ink=False), r.linea(curva([(12.8, 21), (15.2, 22), (17.6, 21)], False), SEGNO, .7)
    for a in np.linspace(math.pi, 2 * math.pi, 9):
        r.pezzo(ellisse(15 + 7.4 * math.cos(a), 12 + 7.6 * math.sin(a), 2.6, 2.4), M3, 1.2, 4.2)
    return r


def pontefice(col="#c02c34", barba="#8a7868", barbone=False):
    """Papa di carta. barbone=False: pizzetto secco (il papa nuovo)."""
    c = P.Carta(40, 66)
    c.poli(curva([(9, 34), (20, 30), (31, 34), (34, 64), (6, 64)]), "#f6f0e4")
    for x in (13, 20, 27):
        c.linea([(x, 48), (x + (x - 20) * .2, 63)], "#d8ccb8", .8)
    c.poli(curva([(8, 33), (20, 26), (32, 33), (34, 47), (20, 51), (6, 47)]), col)
    c.ell(20, 17.4, 7, 8.8, "#e8b088")
    if barbone:
        c.poli(curva([(12.8, 19), (15, 23), (20, 23.4), (25, 23), (27.2, 19), (26, 28), (20, 34), (14, 28)]), barba)
    else:
        c.poli(curva([(17.4, 25), (20, 24.4), (22.6, 25), (20, 32)]), barba, sp=.4), c.linea(curva([(15.6, 22.4), (20, 21.4), (24.4, 22.4)], False), barba, 1.2)
    c.poli(curva([(11.8, 13), (13, 5), (27, 5), (28.2, 13), (20, 11.4)]), col), c.linea(curva([(12, 13), (20, 11.4), (28, 13)], False), "#fbf6ee", 1.8)
    for x in (17, 23):
        c.ell(x, 17.4, .9, 1.1, INK, ink=None)
    c.linea([(14.8, 14.6), (18.4, 15.6)] if not barbone else [(15, 14.8), (18.6, 14.6)], barba, 1.1), c.linea([(25.2, 14.6), (21.6, 15.6)] if not barbone else [(25, 14.8), (21.4, 14.6)], barba, 1.1)
    c.linea([(20, 17), (21.4, 20.6), (19.2, 20.8)], "#9a5a38", .6), c.linea([(17.8, 23.8), (22.2, 23.8)], INK, .7)
    c.linea([(20, 37), (20, 44)], ORO, 1.1), c.linea([(17.6, 39.4), (22.4, 39.4)], ORO, 1.1)
    return c.fine(.9)


def insegna():
    c = P.Carta(128, 46)
    c.rett(2, 2, 126, 44, "#c88a34", sp=1), c.rett(5, 5, 123, 41, "#fff0c4", sp=.6)
    c.titolo("THE NEXT", 64, 9.6, 1.1, INK, True), c.titolo("MICHELANGELO", 64, 24, 1.32, ROSSO, True)
    return c.fine(1)


class Nascita(Barocca):
    n, T0, DUR = "bernini2", 7., 10.
    CADE = 9.0
    CAMERA = [(0, -320, 0, 0, 89, 0, 0), (.12, -320, 0, 0, 89, 0, 0), (.95, 0, 14, 236, 46, 5, 0), (2.6, 0, 10, 216, 42, 0, 0), (3.85, 2, 8, 208, 40, -3, 0), (4.45, 330, 0, 252, 13, 5, 42), (6.4, 330, 0, 226, 13, 0, 42),
              (8.6, 332, 0, 214, 13, -2, 42), (10, 332, 0, 200, 13, -3, 42)]
    EFFETTI = [("whoosh", .15, .8), ("pop", 1.0, .8), ("pop", 1.3, 1), ("click", 1.5, 1), ("tick", 2.05, 1), ("tick", 2.2, 1), ("tick", 2.35, 1), ("tick", 2.5, 1), ("ping", 2.7, .8), ("whoosh", 4.0, .7),
               ("pop", 4.5, .8), ("click", 4.75, 1), ("clang", 4.75, .3), ("click", 5.0, 1), ("clang", 5.0, .3), ("sparkle", 5.1, .8), ("scratch", 5.6, .6), ("pop", 5.65, .8), ("pop", 6.75, 1), ("riser", 8.4, .5), ("boom", 9.0, 1.1), ("clang", 9.0, .5)]
    PALETTE = (.0, .6, 1.8, 3.2, 4.8, 5.8, 7.4, 9.4)
    trema = (9.02,)

    def vista(self, t):
        self.CAMERA[0] = (0, -320, -7.6, P.FOC * (54.6 + 24) / 184, 89, 0, 0)
        self.CAMERA[1] = (.12, *self.CAMERA[0][1:])
        v = P.chiavi(self.CAMERA, t)
        v[0] += max(0, (t - self.DUR + .27) / .27) ** 2 * 230
        for b in self.trema:
            if t > b:
                v[1] += 2.4 * math.exp(-(t - b) * 9) * math.cos(t * 77)
        return v

    def cose(self):
        c, geo = carta_geo(14.1, 40.95, 90, 120, 330, 420, evidenzia="Campania", seme=25)
        self.V = geo(14.25, 40.85)
        m, s = attrezzi()
        C = dict(tavolo=P.legno(1300, 1000), mappa=c.piatta(), f2=foglio(240, 200, 17).piatta(), quadro=cornice("apollo", 80, 120, 4), borgo=borgo(), spillo=spillo(), nome=timbro("NAPOLI", 74, 22, u=1.1),
                 officina=officina(), padre=padre(), papa=pontefice("#c8303c", "#a89888", True), insegna=insegna(), mazzuolo=m, scalpello=s, otto=cartellino(["AGE 8"], 56, 22, ROSSO, 1.2), dubbio=cartellino(["AGE 8?"], 62, 22, ROSSO, 1.2),
                 **self.teatro())
        for k, a in enumerate((1700, 1650, 1620, 1600, 1598)):
            C[f"anno{k}"] = cartellino([str(a)], 74, 30, INK if k < 4 else ROSSO, 1.9)
        C.update({f"testa{k}": bordo(testina(k)) for k in range(2)})
        C.update({f"polv{k}": fumo(k, "#fff0dc") for k in range(3)})
        return C

    def scenario(self, t, C, fr, cam):
        fr[:] = SERA
        P.piano(fr, cam, C["tavolo"], 0, -60)
        if t < 1.1:
            P.piano(fr, cam, C["quadro"], -320, 0, z=.2)
        vx, vy = self.V
        if t < 4.9:
            P.piano(fr, cam, C["mappa"], 0, 10)
            stampa(fr, cam, C["nome"], vx + 4, vy + 28, t, 1.42, -6, .8)
            P.popup(fr, cam, C["borgo"], vx + 4, vy, P.molla((t - 1.25) / .35), .74)
            if t > 1.4:
                P.popup(fr, cam, C["spillo"], vx + 30, vy + 8, 1, .8, z=90 * max(0, 1 - (t - 1.4) / .2) ** 2 + .5)
            k = int(np.clip((t - 2.05) / .15, 0, 4))
            P.popup(fr, cam, C[f"anno{k}"], 4, 86, P.molla((t - 1.85) / .3), .95 + (.2 * math.exp(-(t - 2.68) * 8) if k == 4 and t > 2.65 else 0), piega=64)
            P.piano(fr, cam, C["macchia"], -34, 26, .9, z=.4)
        if t > 3.9:
            x = 330
            P.popup(fr, cam, C["cielo"], x, -60, 1, 1.1, piega=89, ombra=False)
            P.piano(fr, cam, C["f2"], x, 30)
            P.popup(fr, cam, C["officina"], x, -34, P.molla((t - 4.1) / .35), 1.1, piega=88)
            g = P.liscio((t - 6.5) / .25)                                     # il padre lascia il posto al papa
            P.popup(fr, cam, C["padre"], x + 42, -8, P.molla((t - 4.35) / .3) * (1 - g), 1.05, piega=86)
            P.popup(fr, cam, C["papa"], x + 42, -8, P.molla((t - 6.7) / .32), 1.12, piega=86, z=1.4 * abs(math.sin(t * 6)) * (t < 8.6))
            fatta = t > 5.08
            P.popup(fr, cam, C["testa1" if fatta else "testa0"], x + 6, 22, P.molla((t - 4.4) / .3) * (1 - P.liscio((t - 8.4) / .2)), .72 + (.1 * math.exp(-(t - 5.08) * 9) if fatta else 0), piega=86)
            P.piano(fr, cam, C["macchia"], x - 22, 26, .9, z=.4)

    def davanti(self, t, C, fr, cam):
        x, fatto = 330, False
        if 4.45 < t < 5.15:                                                     # due colpi e la testa è finita
            f = P.liscio(min(1, min(abs(t - 4.75), abs(t - 5.0)) / .12))
            P.popup(fr, cam, C["scalpello"], x - 6, 28, 1, .5, piega=86, z=17, ombra=False), P.popup(fr, cam, C["mazzuolo"], x - 13 - 3 * f, 30, 1, .42, piega=86, z=10 + 5 * f, ombra=False)
            fatto = True
        if 5.1 < t < 8.7:
            d = t > 5.62
            P.popup(fr, cam, C["dubbio" if d else "otto"], x - 22, 20, 1, .01 + .62 * P.molla((t - 5.15) / .28) * (1 - P.liscio((t - 8.4) / .25)) + (.12 * math.exp(-(t - 5.62) * 9) if d else 0), piega=88, z=48, ombra=False)
            fatto = True
        if t > 7.4:                                                             # la targa: prima appesa in alto, poi gli cade addosso
            u = min(1, max(0, (t - self.CADE + .22) / .22))
            w = P.molla((t - 7.55) / .35)
            P.popup(fr, cam, C["insegna"], x + 2, 36, 1, .74, piega=88, z=72 + 60 * (1 - min(1.1, w)) - 72 * u * u, ombra=False, gira=0)
            fatto = True
        if t > self.CADE:
            u = t - self.CADE
            for k in range(10):
                a = k * .628
                P.popup(fr, cam, C[f"polv{k % 3}"], x + 2 + 62 * (1 - math.exp(-u * 5)) * math.cos(a), 40 + 6 * math.sin(a), 1, .3 + .5 * u, piega=84, z=1, op=max(0, .9 - u * 1.3), ombra=False)
        return fatto

    def lupo(self, t):
        if 1.0 < t < 4.2:
            return dict(px=-34, py=26, alto=max(4, 46 * P.molla((t - 1.05) / .3)), ex="sicuro" if t < 2.7 else "sorriso vero", br=braccia(RIPOSO, INDICA, (t - 1.3) / .25), costume="garzone")
        if t > 4.2:
            ex = "determinato" if t < 5.08 else "sorriso vero" if t < 5.6 else "ma che fai" if t < 6.6 else "sicuro" if t < 7.7 else "sorriso vero" if t < 8.75 else "spaventato"
            return dict(px=308 + 22 * P.liscio((t - 8.4) / .3), py=26, alto=38 if t < 8.4 else 38 + 8 * P.liscio((t - 8.4) / .3), ex=ex, br=PALMO if t < 5.1 else APERTA if t < 6.6 else RIPOSO, costume="scultore")


# =========================================================================================== scena 3
FW, FH = 150, 140


def fionda(k):
    """Il David di Bernini, disegno nostro. k = 0 carica il colpo, 1 ha appena lanciato."""
    r = marmo(FW, FH)
    q = curva
    dx = (0, 13)[k]                                                              # il busto passa da indietro ad avanti
    sod = lambda x, y: .5 * np.sin(x * .45 + y * .55 + 1.2 * np.sin(x * .11))
    r.pezzo(q([(18, 132), (30, 126), (74, 127), (116, 125), (128, 132), (124, 139), (22, 139)]), M3, 3, 3)                         # roccia
    r.pezzo(_tubo([(66, 84), (50, 100), (38, 124)], [10, 8.4, 5]), M, 5, 3.6, getta=2), r.pezzo(q([(33, 122), (42, 122), (48, 129), (46, 133), (28, 133), (28, 127)]), M, 2, 4)
    r.pezzo(_tubo([(74, 84), (96, 96), (98, 122)], [10.4, 8.8, 5.2]), M, 5, 3.6, getta=2), r.pezzo(q([(93, 120), (102, 120), (114, 126), (114, 131), (92, 131)]), M, 2, 4)
    a = (58 + dx, 46)                                                            # spalle
    if k == 0:                                                                   # braccio dietro col sasso nella fionda
        r.pezzo(_tubo([(a[0] - 10, 48), (32, 58), (22, 74)], [6.8, 5.8, 4]), M, 4, 3.8, getta=2)
        r.pezzo(ellisse(21, 78, 5, 5), M, 2, 4)
        r.pezzo(ellisse(19, 86, 5.4, 4.8), "#8a90a8", 2.4, 4)
        r.linea(q([(16, 82), (34, 70), (60, 74), (84, 66)], False), "#8a5a3a", 1.8, fuori=True)
    r.pezzo(q([(a[0] - 14, 46), (a[0], 39), (a[0] + 14, 42), (a[0] + 16, 54), (84, 72), (84, 90), (58, 91), (57, 76), (a[0] - 12, 62)]), M, 9, 2.8, getta=1.6)
    r.linea(q([(a[0] + 1, 48), (a[0] + 4, 62), (71, 80)], False), SEGNO, .6, op=.7)
    for y in (58, 66, 74):
        x = a[0] + 2 + (71 - a[0]) * (y - 48) / 36
        for l in (-1, 1):
            r.linea(q([(x + l * 1.6, y), (x + l * 5, y + 1.6), (x + l * 8.6, y - .6)], False), SEGNO, .5, op=.6)
    r.pezzo(q([(55, 80), (68, 86), (86, 78), (90, 90), (84, 102), (70, 96), (58, 102), (52, 92)]), M2, 5, 3.6, getta=1.8, pieghe=sod)                 # drappo
    r.pezzo(q([(56, 84), (46, 92), (38, 94), (34, 104), (44, 104), (56, 98)]), M2, 3, 3.6, pieghe=sod)
    if k == 0:
        r.pezzo(_tubo([(a[0] + 12, 48), (88, 58), (84, 68)], [6.6, 5.6, 3.8]), M, 4, 3.8, getta=2), r.pezzo(ellisse(83, 70, 4.6, 4.6), M, 2, 4)
    else:
        r.pezzo(_tubo([(a[0] - 11, 48), (44, 58), (36, 48)], [6.8, 5.6, 3.8]), M, 4, 3.8, getta=2), r.pezzo(ellisse(35, 45, 4.6, 4.8), M, 2, 4)
        r.pezzo(_tubo([(a[0] + 11, 48), (104, 44), (124, 34)], [6.8, 5.8, 3.8]), M, 4, 3.8, getta=2), r.pezzo(ellisse(128, 32, 5, 4.6), M, 2, 4)
        r.linea(q([(129, 31), (140, 40), (146, 58), (143, 74)], False), "#8a5a3a", 1.8, fuori=True)
    r.pezzo(_tubo([(a[0] + 1, 44), (a[0] + 3, 37)], [5.6, 5.2]), M, 3, 3.6)
    volto(r, a[0] + 5, 28, .6)
    return r


def volto(r, x, y, s):
    """La faccia che dicono sia la sua: sopracciglia strette, labbra serrate."""
    q = lambda pp, ch=True: curva([(x + a * s, y + b * s) for a, b in pp], ch)
    r.pezzo(q([(-14, -8), (-8, -17), (6, -18), (14, -10), (15, 3), (12.4, 14), (4, 20.6), (-7, 18), (-13.4, 8)]), M, 7 * s, 3.8, getta=1.6 * s)
    for a in ([(-11, -2), (-6, -4.4), (0, -.4)], [(5, -.6), (10, -4.6), (14, -2.4)]):                                                             # sopracciglia a V
        r.pezzo(_tubo(q(a, False)[::5], [1.9 * s] * len(q(a, False)[::5])), M2, 1.2 * s, 4.6, getta=.8 * s)
    for cx, w in ((-5, 4), (9.4, 3.2)):
        r.pezzo(q([(cx - w, 1.6), (cx, -.6), (cx + w, 1.8), (cx, 3.6)]), M3, .8 * s, 3), r.pezzo(ellisse(x + (cx + .8) * s, y + 1.4 * s, 1.3 * s, 1.5 * s), "#5a6286", .4 * s, .4, ink=False)
    r.linea(q([(1.4, -5), (2, -1)], False), SEGNO, 1.1 * s), r.linea(q([(4.6, -5), (4, -1)], False), SEGNO, 1.1 * s)
    r.pezzo(q([(1, 0), (4.6, 0), (7.4, 7), (4, 9), (-.4, 8)]), M, 2 * s, 4.6, getta=1 * s)
    r.linea(q([(-3, 13), (1, 11.6), (4, 12.4), (8.6, 11.8)], False), "#5a6286", 1.5 * s), r.linea(q([(0, 15.2), (3.4, 15.6), (6.4, 15)], False), SEGNO, .8 * s)
    r.linea(q([(-5, 9.6), (-5.4, 13), (-3.6, 15)], False), SEGNO, .8 * s, op=.8)
    g = np.random.default_rng(6)
    for giro, n, ra in ((0, 12, 1.), (1, 8, .72)):
        for a in np.linspace(math.pi * .98, math.pi * 2.04, n):
            r.pezzo(ellisse(x + (0 + 15.4 * ra * math.cos(a)) * s, y + (-8 + 12.6 * ra * math.sin(a)) * s, 4.1 * s, 3.7 * s), M2, 2 * s, 4.4, getta=.6 * s)


def busto():
    r = marmo(68, 84)
    r.pezzo(curva([(5, 82), (9, 72), (22, 66), (46, 66), (58, 72), (63, 82)]), M, 6, 3.2), r.pezzo([(25, 54), (44, 54), (47, 72), (22, 72)], M2, 4, 3.4)
    volto(r, 34, 41, 1.42)
    return r


def specchio():
    """Lo specchio con la cornice d'oro: l'interno è vetro scuro, Alex ci si riflette davanti."""
    c = P.Carta(64, 88)
    for k in range(20):
        a = k * math.pi / 10
        c.ell(32 + 26 * math.cos(a), 42 + 36 * math.sin(a), 5, 5, ("#e0a844", "#c88a34")[k % 2], sp=.6)
    c.ell(32, 42, 26, 36, "#e0a844"), c.ell(32, 42, 21, 31, "#8ab0d0"), c.poli([(17, 30), (30, 14), (36, 13), (14, 44)], "#c0dcec", ink=None)
    c.poli([(20, 78), (44, 78), (50, 87), (14, 87)], "#c88a34")
    return c.fine(1)


def sasso():
    c = P.Carta(14, 13)
    c.poli(curva([(1.8, 6), (4.6, 2.2), (9, 1.8), (12.4, 5), (12, 9), (8, 11.6), (3.6, 10.4)]), "#8a90aa", sp=.7), c.poli(curva([(3, 6), (5.4, 3.2), (8.6, 3.2), (9, 5.6), (5, 8)]), "#c4c8da", ink=None), c.linea([(9.6, 8), (7.6, 9.6)], "#5a6080", .8)
    return c.fine(.6)


class Fionda(Barocca):
    n, T0, DUR = "bernini3", 17., 7.
    X2, X3, LANCIA = 330, 660, 3.5
    CAMERA = [(0, 0, 0, 276, 10, 5, 62), (1.0, 0, 0, 262, 10, 1, 62), (2.0, 0, 0, 254, 10, 0, 62), (2.5, 330, 0, 250, 9, 5, 52), (3.35, 330, 0, 226, 9, 2, 52), (3.6, 334, 0, 252, 9, -2, 52), (4.15, 334, 0, 240, 9, -3, 52),
              (4.7, 660, 0, 218, 9, 4, 44), (5.8, 660, 0, 200, 9, 0, 44), (7, 660, 0, 188, 9, -3, 44)]
    EFFETTI = [("whoosh", 0, .5), ("pop", .4, .8), ("tick", 1.5, .7), ("tick", 1.75, .7), ("tick", 2.0, .7), ("whoosh", 2.1, .6), ("riser", 2.7, .6), ("swish", 3.45, 1), ("boom", 3.5, .7), ("whoosh", 3.55, .8), ("whoosh", 4.3, .6), ("pop", 4.75, .9),
               ("pop", 5.3, .9), ("ping", 5.95, .9), ("sparkle", 6.0, .6)]
    PALETTE = (.4, 1.6, 2.8, 3.3, 3.8, 4.9, 6.2)
    trema = (3.52,)

    def cose(self):
        return dict(tavolo=P.legno(1900, 900), f1=foglio(250, 190, 31).piatta(), f2=foglio(250, 190, 32).piatta(), david=bordo(david()), foglia=foglia(), l0=bordo(fionda(0)), l1=bordo(fionda(1)), busto=bordo(busto()), specchio=specchio(),
                    sasso=sasso(), chi1=cartellino(["1504"], 50, 20, INK, 1.1), chi2=cartellino(["1624"], 50, 20, ROSSO, 1.1), zzz=cartellino(["..."], 26, 16, INK, 1.1), **self.teatro())

    def scenario(self, t, C, fr, cam):
        fr[:] = SERA
        P.piano(fr, cam, C["tavolo"], 330, 100)
        x = 0 if t < 2.25 else 330 if t < 4.42 else 660
        P.popup(fr, cam, C["cielo"], x, -62, 1, 1.1, piega=89, ombra=False)
        if t < 2.6:
            P.piano(fr, cam, C["macchia"], 6, -6, 2.6, z=.3)
            s = .66
            P.popup(fr, cam, C["david"], 6, -8, 1, s, piega=88, ombra=False)
            P.popup(fr, cam, C["foglia"], 6 - .4 * s, -7.2, 1, .68 * s / .75, piega=88, z=(DH - 108) * s - 9.6 * s / .75, ombra=False)
            P.popup(fr, cam, C["chi1"], 42, 14, P.molla((t - .4) / .3), .8, piega=82)
            P.piano(fr, cam, C["macchia"], -40, 18, .9, z=.4)
        if 2.0 < t < 4.75:
            k = t > self.LANCIA
            P.piano(fr, cam, C["macchia"], x, -8, 3.4, z=.3)
            g = -4 * P.liscio((t - 2.7) / .7) if not k else 5 * math.exp(-(t - 3.5) * 6) * math.cos((t - 3.5) * 20)
            P.popup(fr, cam, C["l1" if k else "l0"], 330 + g, -8, 1, .84, piega=88, ombra=False)
            P.popup(fr, cam, C["chi2"], 330 + 40, 18, P.molla((t - 2.45) / .3), .8, piega=82)
        if t > 4.2:
            P.piano(fr, cam, C["f2"], 660, 30)
            P.popup(fr, cam, C["busto"], 631, 4, P.molla((t - 4.7) / .32), .86, piega=88)
            P.popup(fr, cam, C["specchio"], 690, 0, P.molla((t - 5.25) / .32), 1., piega=88)
        self.sipario(fr, cam, C, x, .6 if x < 660 else .4)

    def davanti(self, t, C, fr, cam):
        u = (t - self.LANCIA) / .5
        if 0 < u < 1:                                                           # il sasso arriva in faccia a chi guarda
            P.popup(fr, cam, C["sasso"], 380 - 62 * u, 0 + 235 * u ** 1.6, 1, .9, piega=88, z=88 - 26 * u + 30 * u * (1 - u), ombra=False, gira=0)
            return True
        return False

    def lupo(self, t):
        if t < 2.3:
            return dict(px=-40, py=18, alto=38, ex="sicuro" if t < 1.3 else "ma che fai", br=braccia(RIPOSO, INDICA, (t - .5) / .25) if t < 1.6 else RIPOSO, costume="elegante")
        if t < 4.42:
            return dict(px=290 - 8 * P.liscio((t - 3.4) / .15), py=20, alto=36, ex="sicuro" if t < 3.2 else "spaventato", br=APERTA if t > 3.4 else RIPOSO, costume="elegante")
        if t > 5.25:                                                            # riflesso: stessa smorfia del marmo
            return dict(px=690, py=3, alto=50 * P.molla((t - 5.3) / .3), z=9, ex="determinato" if t < 5.9 else "arrabbiato" if t < 6.6 else "occhiolino", br=RIPOSO, costume="elegante")


# =========================================================================================== scena 5
def sanpietro():
    """La basilica vista dalla piazza."""
    c = P.Carta(230, 176)
    pal, om = "#f6dcb4", "#d8a878"
    c.rett(84, 74, 146, 96, pal)                                              # tamburo e cupola
    for x in range(88, 146, 8):
        c.rett(x, 78, x + 3, 95, om, ink=None)
    c.poli(curva([(84, 75), (88, 52), (102, 34), (115, 30), (128, 34), (142, 52), (146, 75)]), "#8a9ac8")
    for x in (94, 104, 115, 126, 136):
        c.linea(curva([(x, 74), (115 + (x - 115) * .86, 52), (115 + (x - 115) * .1, 31)], False), "#f6dcb4", 1.2)
    c.rett(110, 18, 120, 31, pal), c.poli([(108, 18), (115, 10), (122, 18)], "#8a9ac8"), c.ell(115, 8, 2, 2, ORO), c.linea([(115, 6), (115, 1)], ORO, 1), c.linea([(113, 3), (117, 3)], ORO, 1)
    c.rett(6, 100, 224, 175, pal), c.rett(4, 96, 226, 103, "#fff0d0"), c.rett(4, 112, 226, 117, "#fff0d0")
    for x in range(12, 224, 21):
        if not 96 < x < 130:
            c.rett(x + 2, 103.6, x + 9, 111, om, sp=.3)
    for k in range(12):                                                        # colonne
        x = 10 + k * 18.6
        c.rett(x, 117, x + 6, 172, "#fff0d0", sp=.5), c.rett(x + 4, 118, x + 6, 171, om, ink=None), c.rett(x - 1, 170, x + 7, 175, "#fff0d0", sp=.4)
        if k < 11:
            c.rett(x + 8.6, 140 if k not in (5,) else 134, x + 16, 174, "#7a4a5a", sp=.4), c.rett(x + 8.6, 122, x + 16, 131, "#a8687a", sp=.4)
    c.poli([(72, 117), (115, 100), (158, 117)], "#fff0d0", sp=.6), c.poli([(82, 115), (115, 103), (148, 115)], om, ink=None)
    for k in range(11):                                                        # statue in cima
        x = 14 + k * 20.4
        c.poli(curva([(x - 2, 96), (x - 1.6, 89), (x, 86), (x + 1.6, 89), (x + 2, 96)]), "#fff0d0", sp=.4)
    return c.fine(1.2)


CW, CH = 42, 104


def campanile(k):
    """Il campanile; k = quante crepe."""
    c = P.Carta(CW, CH)
    for j, (y, h) in enumerate(((70, 33), (38, 32))):
        w = 17 - j * 1.6
        c.rett(21 - w, y, 21 + w, y + h, "#fbe4c0"), c.rett(21 - w - 2, y - 3, 21 + w + 2, y + 2, "#fff4dc")
        c.poli([(14, y + h), (14, y + 14), (21, y + 7), (28, y + 14), (28, y + h)], "#7a4a6a", sp=.5)
        for l in (-1, 1):
            c.rett(21 + l * (w - 3.6) - 2, y + 3, 21 + l * (w - 3.6) + 2, y + h, "#fff4dc", sp=.4)
    c.rett(10, 25, 32, 36, "#fbe4c0"), c.poli([(8, 25), (21, 6), (34, 25)], "#8a9ac8"), c.ell(21, 5, 2, 2, ORO)
    c.ell(21, 56, 4.4, 5, ORO, sp=.5)
    vie = [[(14, 102), (17, 90), (11, 80), (16, 70)], [(36, 100), (31, 88), (35, 76), (29, 66), (33, 54)], [(16, 70), (24, 62), (18, 50), (23, 40)], [(33, 54), (27, 44), (30, 32), (22, 22), (24, 12)], [(11, 80), (5, 76)], [(24, 62), (30, 64)], [(18, 50), (8, 46)]]
    for v in vie[:(0, 2, 7)[k]]:
        c.linea(v, "#3a2440", 2. if k == 2 else 1.5)
    return c.fine(1)


def popcorn():
    c = P.Carta(18, 24)
    for x, y in ((5, 8), (9, 5), (13, 8), (7, 5.6), (11, 9), (9, 9)):
        c.ell(x, y, 3, 2.8, "#fff4c8", sp=.5)
    c.poli([(2.4, 9), (15.6, 9), (13.6, 23), (4.4, 23)], "#fbf6ee")
    for x in (4.6, 8.4, 12):
        c.poli([(x, 9), (x + 1.9, 9), (x + 1.6, 23), (x + .4, 23)], ROSSO, ink=None)
    return c.fine(.6)


def chicco():
    c = P.Carta(6, 6)
    for x, y in ((2.4, 2.6), (3.8, 2.4), (3, 3.8)):
        c.ell(x, y, 1.5, 1.4, "#fff4c8", sp=.4)
    return c.fine(.4)


class Campanile(Barocca):
    n, T0, DUR = "bernini5", 33., 8.
    CROLLA, X, S = 4.5, -52, .92
    CAMERA = [(0, -10, 0, 330, 9, 6, 70), (.9, -18, 0, 300, 9, 2, 72), (2.3, -24, 0, 268, 9, 0, 74), (2.75, -46, 0, 214, 9, -2, 90), (3.4, -46, 0, 204, 9, -2, 89), (3.9, -26, 0, 250, 9, 0, 66), (4.9, -22, 0, 246, 9, 1, 62), (5.2, 0, 24, 214, 10, 0, 42), (8, 2, 24, 194, 10, -3, 42)]
    EFFETTI = [("whoosh", 0, .5), ("pop", .7, .9), ("pop", .95, .9), ("ping", 1.3, .8), ("scratch", 2.95, .9), ("click", 3.0, 1.1), ("click", 3.3, 1.1), ("dundun", 3.3, .5), ("pop", 3.9, .9), ("boom", 4.5, 1.1), ("clang", 4.5, .4), ("steps", 4.65, .5), ("splash", 4.6, .4),
               ("sadviolin", 4.9, .4), ("pop", 5.25, .9), ("pop", 5.4, .9), ("click", 6.0, .6), ("click", 6.3, .6), ("crowd", 5.7, .6), ("click", 6.7, .6)]
    PALETTE = (.5, 1.6, 3.1, 4.2, 4.8, 5.6, 7.2)
    trema = (3.0, 3.32, 4.52, 4.7)

    def cose(self):
        C = dict(tavolo=P.legno(1200, 900), f1=foglio(340, 200, 41).piatta(), chiesa=sanpietro(), papa=pontefice("#b82a4a", "#5a4a44"), via=cartellino(["DOWN!"], 58, 22, ROSSO, 1.25), pop=popcorn(), chicco=chicco(),
                 r1=persona("#4a6a9a", "#2a3a5a"), r2=persona("#6a8a4a", "#8a3a2a"), r3=persona("#b87a3a", "#4a2a3a"), **self.teatro())
        C.update({f"torre{k}": campanile(k) for k in range(3)})
        C.update({f"polv{k}": fumo(k, "#fbe4c8") for k in range(3)})
        self.pezzi = schegge(C["torre2"], 4, 8, 9)
        return C

    def scenario(self, t, C, fr, cam):
        fr[:] = SERA
        P.piano(fr, cam, C["tavolo"], 0, 100), P.popup(fr, cam, C["cielo"], 0, -90, 1, 1.35, piega=89, ombra=False), P.piano(fr, cam, C["f1"], 0, 20)
        P.popup(fr, cam, C["chiesa"], 10, -50, 1, .92, piega=88)
        s, x, zt = self.S, self.X, 74
        if t < self.CROLLA:
            k = 0 if t < 3.0 else 1 if t < 3.3 else 2
            u = P.molla((t - .75) / .5)
            if u > .02:
                P.popup(fr, cam, C[f"torre{k}"], x + (.5 * math.sin(t * 50) if t > 3.9 else 0), -48, 1, s * min(1.06, u), piega=88, z=zt, ombra=False, gira=0)
        g = P.liscio((t - 5.0) / .25)
        P.popup(fr, cam, C["papa"], 10, 4, P.molla((t - 3.85) / .3) * (1 - g), 1.05, piega=86)
        for q, dx, b in (("r1", 4, 5.2), ("r2", 25, 5.32), ("r3", 46, 5.44)):
            P.popup(fr, cam, C[q], dx, 22, P.molla((t - b) / .3), .98, piega=86, z=1.8 * abs(math.sin(t * 9 + dx)))
        P.piano(fr, cam, C["macchia"], self.dove(t), self.piede(t), .9, z=.4)
        if t > 4.9:                                                            # macerie rimaste a terra
            for k, (tex, cx, cy) in enumerate(self.pezzi[20:28]):
                P.piano(fr, cam, tex, -62 + (k % 4) * 14, 4 + (k // 4) * 9, .8, k * 50, z=.5)

    def dove(self, t):
        return -40 + 4 * P.liscio((t - 3.5) / .5)

    def piede(self, t):                                                       # vicino alla chiesa finché la camera guarda in alto
        return -30 + 70 * P.liscio((t - 3.5) / .5)

    def davanti(self, t, C, fr, cam):
        fatto = False
        if 4.05 < t < 5.2:
            P.popup(fr, cam, C["via"], 10, 8, 1, .01 + .8 * P.molla((t - 4.1) / .25) * (1 - P.liscio((t - 5.0) / .2)), piega=88, z=70, ombra=False)
            fatto = True
        if t > self.CROLLA and t < 6.2:
            u, g = t - self.CROLLA, np.random.default_rng(5)
            for k, (tex, cx, cy) in enumerate(self.pezzi):
                vx, vy, vz, gi = (cx - CW / 2) * g.uniform(1, 3) + g.uniform(-12, 12), g.uniform(20, 90), g.uniform(-10, 40), g.uniform(-200, 200)
                x, y, z = self.X + (cx - CW / 2) * self.S + vx * u, -44 + vy * u, 74 + (CH - cy) * self.S + vz * u - 150 * u * u - tex.h / 2
                if z > 0:
                    P.popup(fr, cam, tex, x, y, 1, self.S, piega=88 + 40 * math.sin(gi * u * .02), z=z, ombra=False, gira=gi * u * .3)
                    fatto = True
            for k in range(18):
                a, v = k * 2.4, 1 - math.exp(-u * 3)
                if u < 1.3:
                    P.popup(fr, cam, C[f"polv{k % 3}"], self.X + 62 * v * math.cos(a), -20 + 24 * math.sin(a), 1, .7 + 1.4 * v, piega=86, z=(70 * (1 - v) + 22 * (k % 3)) * .8, op=max(0, .95 - u * .75), ombra=False)
                    fatto = True
        if t > 5.3:
            for dx, b in ((4, 5.3), (25, 5.42), (46, 5.54)):
                P.popup(fr, cam, C["pop"], dx, 25, 1, .01 + .62 * P.molla((t - b) / .3), piega=86, z=6 + 1.8 * abs(math.sin(t * 9 + dx)), ombra=False)
                for k in range(4):
                    u = (t * 1.7 + k * .25 + dx * .01) % 1
                    if t > b + .4:
                        P.popup(fr, cam, C["chicco"], dx + (k - 1.5) * 5 * u, 26, 1, .7, piega=86, z=17 + 26 * u * (1 - u) * (1 + k * .15), ombra=False)
            fatto = True
        return fatto

    def lupo(self, t):
        ex = "sicuro" if t < 1.2 else "sorriso vero" if t < 2.9 else "sorpreso" if t < 4.4 else "spaventato" if t < 5.2 else "imbronciato" if t < 7.2 else "ma che fai"
        return dict(px=self.dove(t), py=self.piede(t), alto=38, ex=ex, br=braccia(RIPOSO, APERTA, (t - .8) / .25) if t < 2.9 else APERTA if t < 5 else RIPOSO, costume="elegante")
