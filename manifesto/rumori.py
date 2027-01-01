"""I rumori dei luoghi nuovi: versi degli animali, mezzi, attrezzi, quiz, e il sottofondo di ogni luogo. Tutto in codice, come effetti.py (che lo carica da solo: nella regia si usano i nomi e basta).
Ascoltare: python3 -m manifesto.effetti gatto      Tutti i nomi: python3 -m manifesto.effetti
Verificati con un orecchio automatico (studio/orecchio_rumori.py): ogni verso deve essere riconosciuto per quello che e'."""
from __future__ import annotations
import numpy as np
from . import effetti as F, suono as S
from .effetti import _e, _g, _largo, _p, _sparsi, _t, AMBIENTI, COLPI, EFFETTI, P2, SR, Z, borbotto, busta, filtra, modi, rumore, somma, tempo
hz = S.hz; st = lambda y, p=.5: np.stack([y * np.sqrt(1 - p) * 1.414, y * np.sqrt(p) * 1.414], 1)


# ------------------------------------------------------------------ la gola degli animali
def verso(d, nota, gola, forza=((0, 0), (.08, 1), (.75, .8), (1, 0)), aspro=0., fiato=0., trema=(0, 0, 0), seme=0, cima=9000):
    """Un verso: nota = [(quando 0..1, Hz)], gola = [(quando, [(Hz, larghezza, volume), ...])] cioe' come cambia la bocca, forza = [(quando, 0..1)].
    aspro = raucedine 0..1, fiato = rumore 0..1, trema = (volte al secondo, quanto si muove la nota, quanto si muove il volume)."""
    t = tempo(d); u = t / d; r = np.random.default_rng(800 + seme); f = np.interp(u, *zip(*nota)); v = np.sin(P2 * trema[0] * t); f = f * (1 + trema[1] * v)
    if aspro: f = f * (1 + aspro * .10 * np.interp(t, np.arange(0, d + .01, .006), r.normal(0, 1, len(np.arange(0, d + .01, .006)))))
    w = P2 * np.cumsum(f) / SR; q = [g[0] for g in gola]; B = [[np.interp(u, q, [g[1][i][j] for g in gola]) for j in range(3)] for i in range(len(gola[0][1]))]; y = np.zeros(len(t)); k = 1
    while k * f.min() < cima and k < 90: H = f * k; y += sum(c * np.exp(-((H - a) / b) ** 2) for a, b, c in B) * np.sin(k * w + r.uniform(0, 6.28)) * (H < 15000); k += 1
    if fiato: n = rumore(d, 801 + seme); N = np.zeros(len(t)); [N.__iadd__(filtra(n, max(60, float(np.mean(a - b))), float(np.mean(a + b)), 1) * np.mean(c)) for a, b, c in B]; y = y * (1 - fiato) + N * fiato * 3.2
    if aspro: y = y * (1 - .55 * aspro + .55 * aspro * np.sign(np.sin(w * .5)))
    return y * np.interp(u, *zip(*forza)) * (1 - trema[2] * .5 + trema[2] * .5 * v) * busta(len(t), .003, .02)
def fila(pezzi, coda=.05): return somma(max(t + len(x) / SR for t, x, _g in pezzi) + coda, pezzi)


SECCO = ((0, 0), (.06, 1), (.45, .75), (1, 0))
def bau(k=1., s=0): return verso(.21 / k ** .4, [(0, 330 * k), (.25, 560 * k), (.6, 430 * k), (1, 230 * k)], [(0, [(520 * k, 200, 1), (1200, 330, .8), (2500, 600, .35)]), (.35, [(960 * k ** .5, 260, 1), (1650, 380, .9), (2900, 700, .4)]), (1, [(560 * k, 200, 1), (1100, 300, .5), (2400, 600, .2)])], SECCO, .8, .34, seme=s)
_e(EFFETTI, "cane", "un cane che abbaia")(lambda: fila([(0, bau(), 1), (.33, bau(.96, 1), .9), (.95, bau(1.03, 2), 1)]))
_e(EFFETTI, "cagnolino", "un cagnolino isterico", .8)(lambda: fila([(i * .19, bau(1.9, i), 1 - .1 * (i % 2)) for i in range(5)]))
@_e(EFFETTI, "ululato", "l'ululato del lupo")
def ululato(): return verso(3., [(0, 260), (.18, 470), (.3, 505), (.72, 490), (1, 330)], [(0, [(420, 260, 1), (900, 260, .16)]), (.3, [(560, 260, 1), (1050, 300, .12)]), (1, [(400, 240, 1), (800, 260, .10)])], ((0, 0), (.12, .8), (.6, 1), (1, 0)), 0, .02, (5.2, .012, .12))
@_e(EFFETTI, "gatto", "miao")
def gatto(k=1., s=0): return verso(.85, [(0, 520 * k), (.25, 780 * k), (.6, 700 * k), (1, 440 * k)], [(0, [(380, 160, .5), (2500, 400, .35), (3600, 500, .2)]), (.22, [(620, 260, .8), (2700, 420, .9), (3700, 500, .4)]), (.55, [(1150, 330, 1), (1900, 380, .9), (3400, 500, .3)]), (1, [(620, 240, 1), (1050, 260, .5), (3000, 500, .1)])], ((0, 0), (.12, .55), (.45, 1), (.8, .6), (1, 0)), .08, .04, (6, .01, .1), s)
_e(EFFETTI, "gatto_arrabbiato", "il gatto soffia", .8)(lambda: fila([(0, filtra(rumore(.9, 811), 2200, 9000, 1) * np.interp(tempo(.9), [0, .05, .4, .9], [0, 1, .7, 0]) * 1.1, 1), (.72, verso(.55, [(0, 620), (.3, 900), (1, 480)], [(0, [(900, 300, 1), (2100, 500, .9), (3500, 700, .5)]), (1, [(700, 260, 1), (1700, 400, .6), (3000, 600, .3)])], SECCO, .9, .3), .9)]))
@_e(EFFETTI, "fusa", "un gatto che fa le fusa (3 s)", .6)
def fusa(d=3.): t = tempo(d); r = 25 + 1.5 * np.sin(P2 * .4 * t); p = np.exp(-((np.cumsum(r) / SR) % 1) * 5.5); q = .55 + .45 * np.sin(P2 * .55 * t - 1) ** 2; return (filtra(rumore(d, 812), 70, 900, 1) * 1.6 + np.sin(P2 * 95 * t) * .35) * p * q * busta(len(t), .2, .3)
def co(s, k=1.): return verso(.085, [(0, 430 * k), (1, 300 * k)], [(0, [(760, 200, 1), (1750, 350, .7), (3000, 500, .25)]), (1, [(620, 180, 1), (1500, 320, .4), (2800, 500, .12)])], SECCO, .55, .12, seme=s)
@_e(EFFETTI, "gallina", "coccode'", .9)
def gallina(): return fila([(i * .17 + (.05 if i % 3 == 2 else 0), co(i, 1 + .06 * (i % 3)), .55 + .08 * i) for i in range(5)] + [(.95, verso(.42, [(0, 420), (.3, 760), (.6, 700), (1, 480)], [(0, [(800, 220, 1), (1900, 380, .9), (3200, 600, .4)]), (1, [(900, 240, 1), (2000, 380, .8), (3100, 600, .3)])], ((0, 0), (.1, .8), (.4, 1), (1, 0)), .5, .1, seme=9), 1)])
@_e(EFFETTI, "pulcini", "pio pio pio", .6)
def pulcini(): r = np.random.default_rng(813); P = lambda k: (lambda t: np.sin(P2 * np.cumsum(k * (1.18 - .42 * t / .085)) / SR) * np.sin(np.pi * t / .085) ** .7)(tempo(.085)); return fila([(i * .16 + r.uniform(0, .05), P(r.uniform(3300, 4100)), r.uniform(.5, 1)) for i in range(11)])
@_e(EFFETTI, "pecora", "beee")
def pecora(k=1., s=0): return verso(1.05, [(0, 300 * k), (.2, 345 * k), (1, 290 * k)], [(0, [(500, 200, 1), (1300, 350, .5), (2600, 500, .3)]), (.2, [(720, 220, 1), (1750, 330, .9), (2700, 450, .5)]), (1, [(650, 220, 1), (1600, 330, .6), (2600, 450, .3)])], ((0, 0), (.1, .9), (.6, 1), (1, 0)), .25, .06, (7.5, .045, .75), s)
_e(EFFETTI, "capra", "meee, piu' secca", .9)(lambda: fila([(0, verso(.7, [(0, 430), (.2, 520), (1, 400)], [(0, [(700, 220, 1), (1900, 350, .8), (3000, 500, .4)]), (1, [(640, 220, 1), (1700, 350, .6), (2900, 500, .3)])], ((0, 0), (.08, 1), (.6, .9), (1, 0)), .3, .08, (11, .07, .8), 5), 1)]))
@_e(EFFETTI, "mucca", "muuu", 1.1)
def mucca(): return verso(2.1, [(0, 108), (.25, 150), (.6, 172), (.85, 150), (1, 105)], [(0, [(230, 110, 1), (620, 160, .12), (2300, 400, .01)]), (.3, [(330, 140, 1), (760, 200, .4), (2300, 500, .05)]), (.65, [(520, 190, 1), (980, 260, .55), (2400, 600, .10)]), (1, [(300, 130, 1), (700, 200, .2), (2300, 400, .02)])], ((0, 0), (.12, .7), (.6, 1), (.85, .7), (1, 0)), .16, .05, (4, .008, .05))
@_e(EFFETTI, "asino", "i-ho', i-ho'")
def asino():
    I = lambda s: verso(.42, [(0, 700), (.5, 980), (1, 820)], [(0, [(1100, 350, 1), (2400, 600, .8), (3800, 700, .4)]), (1, [(1200, 350, 1), (2500, 600, .7), (3800, 700, .3)])], ((0, 0), (.2, 1), (.8, .8), (1, 0)), .55, .42, seme=s); O = lambda s: verso(.44, [(0, 330), (.3, 300), (1, 230)], [(0, [(620, 240, 1), (1150, 300, .9), (2500, 600, .35)]), (1, [(520, 220, 1), (980, 280, .6), (2300, 600, .2)])], ((0, 0), (.08, 1), (.6, .9), (1, 0)), .85, .12, seme=s + 1)
    return fila([(k * .86, I(3 * k), .7 - .1 * k) for k in range(3)] + [(k * .86 + .40, O(3 * k), 1. - .12 * k) for k in range(3)])
@_e(EFFETTI, "cavallo", "un nitrito")
def cavallo(): return fila([(0, verso(1.7, [(0, 900), (.12, 1350), (.35, 1180), (.7, 820), (1, 420)], [(0, [(1200, 500, 1), (2600, 700, .7), (4200, 900, .3)]), (.5, [(1000, 450, 1), (2300, 700, .6), (3900, 900, .25)]), (1, [(700, 350, 1), (1700, 600, .5), (3300, 900, .2)])], ((0, 0), (.06, 1), (.5, .9), (.85, .55), (1, 0)), .3, .14, (10.5, .085, .7)), 1), (1.66, filtra(rumore(.55, 814), 300, 2600, 1) * (.4 + .6 * (np.sin(P2 * 27 * tempo(.55)) > 0)) * np.interp(tempo(.55), [0, .05, .3, .55], [0, 1, .6, 0]) * 1.5, .6)])
_e(EFFETTI, "maiale", "grufola", .9)(lambda: fila([(i * .30 + (.12 if i > 1 else 0), verso(.20, [(0, 95 + 12 * i), (.5, 150), (1, 100)], [(0, [(420, 200, 1), (1200, 380, .9), (2500, 600, .4)]), (1, [(700, 240, 1), (1600, 400, .7), (2700, 600, .3)])], SECCO, .9, .42, seme=20 + i), 1 - .15 * (i % 2)) for i in range(5)]))
@_e(EFFETTI, "gufo", "uh, uh-uuuh", .8)
def gufo(): U = lambda d, f: verso(d, [(0, f * .93), (.3, f), (1, f * .9)], [(0, [(f, 120, 1), (2 * f, 100, .10)]), (1, [(f, 120, 1), (2 * f, 100, .06)])], ((0, 0), (.2, 1), (.7, .9), (1, 0)), 0, .02, (6, .012, .1)); return fila([(0, U(.22, 340), .8), (.55, U(.18, 335), .6), (.80, U(.85, 345), 1)])
@_e(EFFETTI, "rana", "cra cra", .9)
def rana(): G = lambda d, k: (lambda t: filtra(np.exp(-((t * k) % 1) * 9) - .1, 700, 2600, 1) * np.sin(P2 * 1350 * t + 2 * np.sin(P2 * k * t)) * 2.2 * np.interp(t / d, [0, .15, .8, 1], [0, 1, .8, 0]))(tempo(d)); return fila([(0, G(.34, 46), 1), (.48, G(.40, 44), .9), (1.12, G(.34, 47), 1)])
_e(EFFETTI, "corvo", "gra, gra", .9)(lambda: fila([(i * .52, verso(.34, [(0, 520), (.3, 600), (1, 470)], [(0, [(1200, 300, 1), (1850, 350, .9), (3000, 600, .5)]), (1, [(1100, 300, 1), (1700, 350, .7), (2900, 600, .3)])], ((0, 0), (.07, 1), (.7, .8), (1, 0)), 1., .35, (34, .06, .8), 30 + i), 1) for i in range(3)]))
_e(EFFETTI, "anatra", "qua qua qua", .9)(lambda: fila([(i * .21, verso(.15, [(0, 250), (.3, 285), (1, 225)], [(0, [(900, 220, .8), (1650, 300, 1), (2700, 450, .6)]), (1, [(1000, 220, .7), (1500, 300, .8), (2600, 450, .3)])], SECCO, .75, .10, seme=40 + i), 1 - .12 * i) for i in range(5)]))
@_e(EFFETTI, "leone", "il ruggito", 1.2)
def leone(): return np.tanh(verso(2.5, [(0, 78), (.2, 112), (.45, 98), (1, 52)], [(0, [(260, 160, 1), (620, 240, .5), (1500, 600, .15)]), (.25, [(480, 240, 1), (980, 360, .7), (2000, 800, .25)]), (1, [(240, 150, 1), (560, 240, .3), (1300, 600, .08)])], ((0, 0), (.15, 1), (.45, .85), (1, 0)), 1., .45, (22, .03, .5)) * 1.6)
@_e(EFFETTI, "elefante", "il barrito")
def elefante(): return np.tanh(verso(1.5, [(0, 300), (.15, 560), (.5, 690), (.8, 600), (1, 380)], [(0, [(900, 500, 1), (1900, 700, .8), (3300, 900, .5)]), (1, [(800, 450, 1), (1700, 700, .6), (3000, 900, .3)])], ((0, 0), (.1, 1), (.7, .95), (1, 0)), .5, .10, (27, .02, .3)) * 1.8)
_e(EFFETTI, "topolino", "squit", .5)(lambda: fila([(i * .13, (lambda t: np.sin(P2 * np.cumsum(5200 + 1500 * np.sin(np.pi * t / .07)) / SR) * np.sin(np.pi * t / .07))(tempo(.07)), 1 - .2 * (i % 2)) for i in range(4)]))
_e(EFFETTI, "russare", "qualcuno russa (3 s)", .9)(lambda: fila([(0, filtra(np.exp(-((tempo(1.25) * 31) % 1) * 5) - .2 + rumore(1.25, 815) * .5, 130, 1100, 1) * np.interp(tempo(1.25), [0, .35, 1., 1.25], [0, 1, .9, 0]) * 1.5, 1), (1.6, filtra(rumore(1.1, 816), 500, 2600, 1) * np.sin(np.pi * tempo(1.1) / 1.1) ** 1.5 * .5, 1)]))
_e(EFFETTI, "starnuto", "etciu'")(lambda: fila([(0, filtra(rumore(.35, 817), 700, 3000, 1) * np.linspace(0, 1, int(.35 * SR)) ** 2 * .5, 1), (.46, filtra(rumore(.42, 818), 900, 9000, 1) * np.exp(-tempo(.42) * 8) * 1.6, 1), (.46, verso(.3, [(0, 420), (1, 210)], [(0, [(600, 250, 1), (1500, 400, .7), (2600, 600, .4)]), (1, [(350, 200, 1), (900, 300, .4), (2400, 600, .1)])], SECCO, .4, .3), .8)]))
# i versi accordati: numeri cercati a tentativi e scelti dal riconoscitore di suoni (versi.json), al posto di quelli scritti a mano qui sopra
def _versi():
    import json, os
    A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "versi.json"), encoding="utf8")); V = lambda q, s=0: verso(q["d"], q["nota"], q["gola"], q["forza"], q["aspro"], q["fiato"], tuple(q.get("trema", (0, 0, 0))), s)
    def aria(x, coda, q):      # un po' di spazio attorno: all'aperto, contro un muro
        n = int(coda * SR); r = np.random.default_rng(5).normal(0, 1, n) * np.exp(-tempo(coda) * 11)[:n]; r[:int(.012 * SR)] = 0; N = len(x) + n; k = 1 << (N - 1).bit_length(); y = filtra(np.fft.irfft(np.fft.rfft(x, k) * np.fft.rfft(r, k), k)[:N], 150, 4500, 1); return np.concatenate([x, np.zeros(n)]) + q * y * np.abs(x).max() / max(1e-9, np.abs(y).max())
    def cane(p): return aria(somma(3 * p["passo"] + p["d"] + .1, [(i * p["passo"] + (.25 if i > 1 else 0), V(p, i), 1) for i in range(3)]), .5, p["eco"])
    def gallina(p):
        f = p["nota"][0][1]; q = dict(p, d=p["ultimo"], nota=[(0, f), (.3, f * p["su"]), (.6, f * p["su"] * .92), (1, f * 1.1)], forza=[(0, 0), (.1, .8), (.4, 1), (1, 0)]); return aria(somma(6 * p["passo"] + p["ultimo"] + .2, [(i * p["passo"] + (.05 if i % 3 == 2 else 0), V(p, i), .6 + .08 * i) for i in range(5)] + [(5.6 * p["passo"], V(q, 9), 1)]), .4, p["eco"])
    def uno(coda): return lambda p: aria(V(p), coda, p["eco"])
    def corvo(p): return aria(somma(3 * p["passo"] + .3, [(i * p["passo"], V(p, 30 + i), 1) for i in range(3)]), .6, p["eco"])
    def maiale(p): return aria(somma(5 * p["passo"] + .4, [(i * p["passo"] + (.12 if i > 1 else 0), V(p, 20 + i), 1 - .15 * (i % 2)) for i in range(5)]), .35, p["eco"])
    F_ = dict(cane=cane, gallina=gallina, mucca=uno(.6), cavallo=uno(.5), corvo=corvo, maiale=maiale)
    def pari(x): return x * 1.5 / np.abs(x).max()      # forti come gli altri versi
    for n, f in F_.items(): EFFETTI[n] = (lambda f=f, p=A[n]: pari(f(p)), *EFFETTI[n][1:])
_versi()
# ------------------------------------------------------------------ mezzi
def passa(y, quando=.5, largo=.16, verso_=1):
    """Qualcosa che arriva, passa e se ne va: volume, colore e lato cambiano insieme."""
    n = len(y); u = np.arange(n) / n; d = np.sqrt((u - quando) ** 2 + largo ** 2) / largo; cupo = filtra(y, 0, 900, 1); g = 1 / d ** 1.5; p = .5 + verso_ * .46 * np.tanh((u - quando) * 5); return st((y * np.clip(g * 1.3, 0, 1) + cupo * (1 - np.clip(g * 1.3, 0, 1))) * g, p) * busta(n, .12, .3)[:, None]
def scoppi(d, giri, corpo=(70, 900), aspro=.4, seme=0):
    """Un motore: tanti scoppi al secondo quanti dice giri ([(quando 0..1, scoppi al secondo)])."""
    t = tempo(d); f = np.interp(t / d, *zip(*giri)); w = np.cumsum(f) / SR; r = np.random.default_rng(820 + seme); s = 1 + aspro * r.uniform(-1, 1, int(w[-1]) + 3)[w.astype(int)]; return filtra((np.exp(-(w % 1) * 6) - .16) * s + rumore(d, 821 + seme) * .16 * np.exp(-(w % 1) * 4), corpo[0], corpo[1], 1)
_e(EFFETTI, "auto_passa", "una macchina che passa (3 s)")(lambda: (lambda d: passa(scoppi(d, [(0, 92), (.45, 92), (.58, 74), (1, 74)], (70, 1400), .2) * .8 + filtra(rumore(d, 822), 250, 3200, 1) * .9))(3.))
_e(EFFETTI, "moto_passa", "una moto grossa che passa (3 s)")(lambda: (lambda d: passa(scoppi(d, [(0, 118), (.44, 124), (.56, 92), (1, 88)], (90, 2600), .5, 1) * 1.6 + filtra(rumore(d, 823), 300, 2500, 1) * .3, largo=.12))(3.))
@_e(EFFETTI, "auto_parte", "l'utilitaria si mette in moto e parte")
def auto_parte(): m = lambda d: filtra(np.sin(P2 * 11 * tempo(d)) ** 2 * rumore(d, 824) * .5 + np.sin(P2 * np.cumsum(230 + 40 * np.sin(P2 * 11 * tempo(d))) / SR) * .4 * np.sin(P2 * 11 * tempo(d)) ** 2, 150, 2400, 1) * busta(int(d * SR), .02, .03); return fila([(0, m(.75), .9), (.75, scoppi(2.2, [(0, 30), (.12, 95), (.3, 52), (.5, 60), (1, 150)], (55, 1300), .4, 2) * np.interp(tempo(2.2) / 2.2, [0, .1, .6, 1], [.3, 1.3, 1, 0]), 1.2)])
@_e(EFFETTI, "auto_non_parte", "la macchina prova, prova, e niente")
def auto_non_parte(): m = lambda d, k: filtra(np.sin(P2 * k * tempo(d)) ** 2 * rumore(d, 825) * .5 + np.sin(P2 * np.cumsum(210 + 50 * np.sin(P2 * k * tempo(d)) - 60 * tempo(d) / d) / SR) * .45 * np.sin(P2 * k * tempo(d)) ** 2, 150, 2200, 1) * np.interp(tempo(d) / d, [0, .05, .8, 1], [0, 1, .7, 0]); return fila([(0, m(.9, 10), 1), (1.1, m(.8, 8), .9), (2.1, m(1.1, 5.5), .7), (3.15, filtra(rumore(.3, 826), 60, 500, 1) * np.exp(-tempo(.3) * 14) * 3, 1)])
@_e(EFFETTI, "frenata", "gomme che stridono", .9)
def frenata(d=.95): t = tempo(d); f = 1050 - 260 * (t / d) + 25 * np.interp(t, np.arange(0, d + .02, .012), np.random.default_rng(827).normal(0, 1, len(np.arange(0, d + .02, .012)))); w = P2 * np.cumsum(f) / SR; return (np.sin(w) + .6 * np.sin(2.02 * w) + .35 * np.sin(3.1 * w) + filtra(rumore(d, 828), 700, 4500, 1) * .7) * np.interp(t / d, [0, .05, .75, 1], [0, 1, .8, 0]) * .6
@_e(EFFETTI, "sirena", "l'ambulanza: ni-no, ni-no (3 s)", .8)
def sirena(d=3.): t = tempo(d); f = np.where((t % 1.) < .5, 660., 466.); w = P2 * np.cumsum(filtra(np.pad(f, 4000, mode="edge"), 0, 60, 1)[4000:-4000]) / SR; return sum(np.sin(k * w) / k for k in (1, 2, 3, 4, 5)) * .5 * busta(len(t), .05, .2)
@_e(EFFETTI, "bitono", "la sirena bitonale: due trombe, mezzo secondo l'una, a tempo coi 120 BPM (dura d secondi)", .95)
def bitono(d=2.5):
    """Due note tenute (la bassa e la sua quinta di sopra meno un tono, come le trombe dei mezzi di soccorso), timbro di tromba: molte armoniche, attacco secco, un filo di battimento fra le due trombe."""
    t = tempo(d); due = (t % 1.) < .5; f = np.where(due, 622.25, 466.16); f = filtra(np.pad(f, 4000, mode="edge"), 0, 90, 1)[4000:-4000]; v = lambda k: P2 * np.cumsum(f * k) / SR; tromba = lambda w: sum(np.sin(n * w) * g for n, g in ((1, .55), (2, .85), (3, 1.), (4, .6), (5, .42), (6, .25), (7, .14)))
    u = t % .5; fiato = np.interp(u, [0, .018, .10, .44, .5], [.25, 1.15, 1, .95, .25]); x = np.tanh(.9 * (tromba(v(1.)) + .7 * tromba(v(1.0045)))) * fiato; eco = np.zeros_like(x); n = int(.085 * SR); eco[n:] = x[:-n] * .28; return filtra(x + eco, 260, 5200, 1) * .55 * busta(len(t), .006, .12)
@_e(EFFETTI, "tic", "uno scatto solo della lancetta dell'orologio (alto=True: tic, alto=False: tac)", .8)
def tic(alto=True): k = 1.28 if alto else 1.; return fila([(0, modi(.16, 1150 * k, ((1, 1, 60), (2.3, .5, 90), (.42, .7, 45)), 1.4, 90, 900, 7000, 5), 1), (.012, modi(.12, 620 * k, ((1, .6, 55), (1.9, .3, 80)), .6, 90, 400, 3000, 6), .5)])
@_e(EFFETTI, "cubetti", "una nuvola di cubetti che prende forma: tante note piccole che salgono (giu=True: risucchiata, scendono; dura d secondi)", .8)
def cubetti(d=.8, giu=False):
    r = np.random.default_rng(871); scala = [0, 3, 5, 7, 10]; N = int(46 * d); pezzi = []
    for i in range(N):
        u = (i + r.random() * .8) / N; h = (1 - u if giu else u) * 24; g = scala[int(h) % 5] + 12 * (int(h) // 5); q = .045 + .03 * r.random(); w = tempo(q); hz = 220 * 2 ** (min(g, 48) / 12); pezzi.append((u * d, np.sign(np.sin(P2 * hz * w)) * np.exp(-w * 60) * .5 + np.sin(P2 * 2 * hz * w) * np.exp(-w * 45) * .4, .35 + .5 * r.random()))
    x = filtra(fila(pezzi), 200, 6500, 1); t = np.arange(len(x)) / SR; v = filtra(r.normal(0, 1, len(x)), 500, 4200, 1) * (np.clip(t / d, 0, 1) ** 2 if giu else np.clip(1 - t / d, 0, 1)) * .35; return (x + v) * busta(len(x), .01, .06)
@_e(EFFETTI, "autobus_porte", "l'autobus sbuffa e apre le porte", .9)
def autobus_porte(): return fila([(0, filtra(rumore(.7, 829), 1800, 9000, 1) * np.interp(tempo(.7), [0, .02, .3, .7], [0, 1, .5, 0]), 1), (.55, modi(.3, 140, ((1, 1, 26), (2.7, .4, 40)), 1.2, 50, 120, 1800), .8), (.72, filtra(rumore(.35, 830), 300, 2200, 1) * np.sin(np.pi * tempo(.35) / .35) * .5, 1), (1.02, modi(.3, 120, ((1, 1, 30), (2.4, .5, 45)), 1.4, 50, 120, 2200, 2), .9)])
@_e(EFFETTI, "treno_frena", "il treno frena in stazione", .9)
def treno_frena(d=2.6): t = tempo(d); u = t / d; f = 2350 - 500 * u; w = P2 * np.cumsum(f) / SR; return ((np.sin(w) + .7 * np.sin(1.31 * w) + .5 * np.sin(1.77 * w)) * .30 * np.interp(u, [0, .15, .75, 1], [0, 1, .7, 0]) + filtra(rumore(d, 831), 60, 500, 1) * 1.4 * (1 - u) + somma(d, [(d - .75, filtra(rumore(.7, 832), 1500, 8000, 1) * np.exp(-tempo(.7) * 5), .9)])) * busta(len(t), .1, .15)
@_e(EFFETTI, "treno_passa", "un treno che passa veloce (3,5 s)", 1.1)
def treno_passa(d=3.5): t = tempo(d); K = somma(d, [(q + j, modi(.12, 150, ((1, 1, 45), (3.3, .3, 60)), 1.6, 60, 200, 2600, i % 5), .9) for i, q in enumerate(np.arange(.1, d - .3, .29)) for j in (0, .075)]); return passa(filtra(rumore(d, 833), 70, 2400, 1) * 1.6 + K, .5, .34)
@_e(EFFETTI, "nave_sirena", "la sirena del piroscafo")
def nave_sirena(d=2.4): t = tempo(d); return sum(np.tanh(2.2 * np.sin(P2 * f * t + .6 * np.sin(P2 * f * t))) * g for f, g in ((92, .5), (116, .45), (138, .3))) * np.interp(t / d, [0, .08, .85, 1], [0, 1, .95, 0]) * .8 + filtra(rumore(d, 834), 300, 1800, 1) * .08
@_e(EFFETTI, "aereo_passa", "un aereo sopra la testa (4 s)")
def aereo_passa(d=4.): t = tempo(d); f = np.interp(t / d, [0, .45, .62, 1], [2600, 2500, 1500, 1300]); return passa(filtra(rumore(d, 835), 90, 2200, 1) * 1.8 + np.sin(P2 * np.cumsum(f) / SR) * .10, .5, .26)
@_e(EFFETTI, "elicottero", "un elicottero (3 s)")
def elicottero(d=3.): t = tempo(d); p = np.exp(-((t * 12.5) % 1) * 7); return st((filtra(rumore(d, 836), 50, 750, 1) * p * 3.2 + filtra(rumore(d, 837), 900, 4000, 1) * .15 * (.4 + p) + np.sin(P2 * 92 * t) * .16) * np.sin(np.pi * t / d) ** .6)
_e(EFFETTI, "bici", "il campanello della bicicletta", .8)(lambda: fila([(i * .048 + (.32 if i > 5 else 0), modi(.5, 2350, ((1, 1, 9), (1.52, .6, 12), (2.7, .3, 20)), .4, 200, 3000, 9000, i), .55) for i in range(12)]))
_e(EFFETTI, "trattore", "un trattore che lavora (3 s)")(lambda: st(np.tanh(scoppi(3., [(0, 13), (.5, 15), (1, 13)], (45, 1100), .5, 3) * 2.6) * busta(3 * SR, .15, .3)))
_e(EFFETTI, "motoscafo", "una barca a motore (3 s)")(lambda: passa(scoppi(3., [(0, 58), (.5, 60), (1, 50)], (60, 900), .45, 4) * 1.6 + S.onde(3.).mean(1) * .8, .5, .3))
# ------------------------------------------------------------------ attrezzi, macchine, case
_e(EFFETTI, "martello", "tre martellate", .9)(lambda: fila([(i * .36, modi(.35, 820, ((1, 1, 20), (2.62, .7, 28), (4.4, .4, 40)), 1.3, 90, 600, 7000, i), 1 - .1 * (i == 1)) for i in range(3)]))
@_e(EFFETTI, "trapano", "il trapano del vicino", .9)
def trapano(d=1.7): t = tempo(d); f = np.interp(t / d, [0, .08, .3, .85, 1], [40, 210, 175, 185, 40]); w = np.cumsum(f) / SR; return filtra(((w % 1) - .5) * 1.1 + ((w * 3.02 % 1) - .5) * .6 + rumore(d, 840) * .5 * (.5 + .5 * np.sin(P2 * w * .5) ** 2), 180, 5200, 1) * np.interp(t / d, [0, .05, .9, 1], [0, 1, 1, 0])
_e(EFFETTI, "sega", "la sega sul legno", .8)(lambda: fila([(i * .42, filtra(rumore(.34, 841 + i), 900 if i % 2 else 600, 5200 if i % 2 else 3600, 1) * (.55 + .45 * np.sign(np.sin(P2 * (95 if i % 2 else 70) * tempo(.34)))) * np.sin(np.pi * tempo(.34) / .34) ** .5, 1) for i in range(4)]))
_e(EFFETTI, "timbro", "il timbro sul foglio")(lambda: fila([(0, modi(.12, 240, ((1, .6, 50),), .8, 80, 300, 2500), .4), (.20, modi(.35, 105, ((1, 1.3, 22), (2.3, .5, 38)), 2., 55, 120, 2600, 1), 1)]))
_e(EFFETTI, "scontrino", "la cassa: ka-ching", .8)(lambda: fila([(0, S.scatto(2), .9), (.05, modi(.12, 900, ((1, .5, 60), (2.2, .4, 80)), 1.4, 90, 800, 6000), .8), (.16, modi(1., 2637, ((1, 1, 5), (1.5, .5, 7), (2.76, .35, 11)), .2, 200, 3000, 9000), .9), (.30, modi(.25, 190, ((1, .8, 22),), 1., 50, 150, 1800, 2), .5)]))
_e(EFFETTI, "bip", "il lettore della cassa", .5)(lambda: np.sin(P2 * 2050 * tempo(.10)) * busta(int(.10 * SR), .002, .01) * .8)
_e(EFFETTI, "campanella", "la campanella della scuola (1,8 s)", .8)(lambda: (lambda t: filtra(sum(a * np.sin(P2 * f * t) for f, a in ((1480, 1), (2230, .7), (3510, .5), (4900, .3))) * np.exp(-((t * 24) % 1) * 2.2) + rumore(1.8, 842) * .2 * np.exp(-((t * 24) % 1) * 14), 600, 9000, 1) * np.interp(t, [0, .01, 1.45, 1.8], [0, 1, 1, 0]))(tempo(1.8)))
_e(EFFETTI, "annuncio", "din don dan: attenzione, prego", .8)(lambda: fila([(i * .42, S.campanella(f, 1.5, 2.2), .7) for i, f in enumerate((659.3, 523.3, 392.))]))
_e(EFFETTI, "notifica", "un messaggio sul telefono", .5)(lambda: fila([(0, S.campanella(1175, .35), .6), (.10, S.campanella(1568, .7), .7)]))
_e(EFFETTI, "vibra", "il telefono che vibra sul tavolo", .7)(lambda: (lambda t: filtra(np.sign(np.sin(P2 * 155 * t)) * .5 + rumore(1.3, 843) * .2, 90, 1500, 1) * (((t < .5) | (t > .75)) & (t < 1.25)))(tempo(1.3)))
_e(EFFETTI, "foto", "lo scatto della macchina fotografica", .7)(lambda: fila([(0, S.scatto(1), 1), (.055, modi(.07, 1500, ((1, .4, 90),), 1.6, 110, 1500, 8000), .8), (.13, S.scatto(4), .8)]))
_e(EFFETTI, "forbici", "zac zac", .7)(lambda: fila([(i * .26, somma(.2, [(0, filtra(rumore(.09, 844 + i), 2500, 11000, 1) * np.linspace(.2, 1, int(.09 * SR)), .7), (.085, modi(.1, 3300, ((1, .6, 45), (1.6, .4, 60)), 1., 130, 3000, 11000, i), .8)]), 1) for i in range(3)]))
_e(EFFETTI, "rasoio", "la macchinetta del barbiere (2 s)", .6)(lambda: (lambda t: filtra(((t * 100) % 1 - .5) * (1 + .15 * np.sin(P2 * .9 * t)) + rumore(2., 845) * .12, 160, 5000, 1) * busta(len(t), .03, .05))(tempo(2.)))
_e(EFFETTI, "tappo", "il tappo della bottiglia", .9)(lambda: fila([(0, (lambda t: np.sin(P2 * np.cumsum(330 + 900 * np.minimum(t / .03, 1)) / SR) * np.exp(-t * 45))(tempo(.18)), 1.1), (.0, filtra(rumore(.05, 846), 500, 5000, 1) * np.exp(-tempo(.05) * 90) * 1.6, 1), (.09, filtra(rumore(.9, 847), 3500, 12000, 1) * np.exp(-tempo(.9) * 4) * .35, 1)]))
_e(EFFETTI, "versa", "il vino nel bicchiere", .8)(lambda: (lambda t: filtra(rumore(1.6, 848), 700, 4200, 1) * .35 * np.sin(np.pi * t / 1.6) ** .4 + somma(1.6, [(q, (lambda x, f: np.sin(P2 * np.cumsum(f * (1 + 1.4 * x / .05)) / SR) * np.sin(np.pi * x / .05))(tempo(.05), 420 + 520 * q / 1.6 + 60 * (i % 5)), .5) for i, q in enumerate(np.arange(.05, 1.45, .055))]))(tempo(1.6)))
_e(EFFETTI, "frigge", "olio in padella (2,5 s)", .8)(lambda: filtra(rumore(2.5, 849), 1800, 11000, 1) * np.interp(tempo(2.5), [0, .05, .5, 2.5], [0, 1.2, .7, .55]) * busta(int(2.5 * SR), .01, .3) + filtra(_sparsi(2.5, .02, [modi(.02, 2600, ((1, 1, 260),), 1., 300, 2000, 9000, i) for i in range(4)], 41, (.1, .7)).mean(1), 900, 0, 1) * .8)
_e(EFFETTI, "sciacquone", "lo sciacquone (3 s)", .9)(lambda: (lambda t: filtra(rumore(3.2, 850), 180, 2600, 1) * np.interp(t, [0, .1, 1.2, 2.2, 3.2], [0, 1, .9, .4, 0]) * (1 + .3 * np.sin(P2 * 9 * t) * (t > 1.6)) + somma(3.2, [(q, S.plop("F3"), .7) for q in np.arange(2.0, 2.9, .13)]))(tempo(3.2)))
_e(EFFETTI, "spazza", "la scopa sul pavimento", .6)(lambda: fila([(i * .46, filtra(rumore(.32, 851 + i), 1200, 7500, 1) * np.sin(np.pi * tempo(.32) / .32) ** 1.4, 1) for i in range(3)]))
_e(EFFETTI, "lattine", "la piramide di barattoli che cade")(lambda: (lambda r: fila([(r.uniform(0, 1) ** 1.6 * 1.5, modi(.28, r.uniform(620, 1700), ((1, 1, 24), (2.4, .7, 34), (3.9, .4, 48)), .9, 90, 1200, 8000, i), r.uniform(.25, .9)) for i in range(26)]))(np.random.default_rng(852)))
_e(EFFETTI, "tuffo", "un tuffo in acqua")(lambda: fila([(0, modi(.4, 90, ((1, 1, 16),), 2.2, 30, 80, 1500), .8), (.03, filtra(rumore(1.3, 853), 400, 7000, 1) * np.exp(-tempo(1.3) * 4) * 1.3, 1)] + [(.35 + i * .09, S.plop(n), .45) for i, n in enumerate(("G3", "C4", "E4", "A3", "D4"))]))
_e(EFFETTI, "bolle", "bolle d'aria", .7)(lambda: (lambda r: fila([(t, (lambda x, f: np.sin(P2 * np.cumsum(f * (1 + .9 * x / .09)) / SR) * np.sin(np.pi * x / .09) ** .8)(tempo(.09), r.uniform(240, 720)), r.uniform(.3, 1)) for t in np.sort(r.uniform(0, 1.5, 17))]))(np.random.default_rng(854)))
_e(EFFETTI, "crollo", "qualcosa di grosso che crolla", 1.2)(lambda: (lambda r: fila([(0, filtra(rumore(2.6, 855), 40, 700, 1) * np.exp(-tempo(2.6) * 1.6) * 3, 1)] + [(r.uniform(0, 1.5), modi(.3, r.uniform(90, 420), ((1, 1, 26), (2.3, .5, 40)), 2., 60, 150, 3500, i), r.uniform(.3, 1)) for i in range(22)]))(np.random.default_rng(856)))
_e(EFFETTI, "pallone", "un calcio al pallone")(lambda: modi(.25, 118, ((1, 1.2, 26), (2.1, .6, 40)), 1.6, 80, 300, 4200))
@_e(EFFETTI, "scricchiolio", "una cosa enorme che sta per cedere: crrr... (dura = secondi)", 1.1)
def scricchiolio(dura=1.4):
    """Attrito: tanti piccoli scatti sempre piu' radi, dentro una cassa di pietra e legno."""
    r = np.random.default_rng(857); t, L = 0., []
    while t < dura: u = t / dura; g = .018 + .055 * u ** 1.4 + r.uniform(0, .012); L.append((t, modi(.16, r.uniform(250, 330) * (1 - .35 * u), ((1, 1, 30), (2.76, .7, 46), (5.1, .35, 70)), 1.5, 90, 120, 4200, len(L)), (.35 + .65 * np.sin(np.pi * min(1, u * 1.15)) ** .6) * r.uniform(.6, 1))); t += g
    return fila(L + [(0, filtra(rumore(dura, 858), 45, 190, 1) * np.sin(np.pi * tempo(dura) / dura) ** 2 * 1.6, 1)], .2)
# ------------------------------------------------------------------ feste, stadio, spettacolo
@_e(EFFETTI, "boato", "gol! la curva esplode (4 s)", 1.2)
def boato(d=4.): t = tempo(d); r = np.random.default_rng(860); C = sum(Z.gira(Z.onda("coroO" if i % 2 else "coroA", round(f, 1), i % 3), np.cumsum(f * (1 + .18 * np.minimum(t / .25, 1) + .02 * np.sin(P2 * r.uniform(3, 6) * t + i))) / SR) * np.clip((t - r.uniform(0, .18)) / .12, 0, 1) for i, f in enumerate(r.uniform(140, 420, 22))) / 5; N = filtra(np.stack([rumore(d, 861), rumore(d, 862)], 1), 350, 3800, 1); return (C[:, None] + N * 1.5) * (np.minimum(t / .10, 1) * np.exp(-np.maximum(t - 1.2, 0) * .55) * busta(len(t), .02, .8))[:, None]
@_e(EFFETTI, "fuoco_artificiale", "sale, scoppia, scintilla", 1.1)
def fuoco_artificiale(): t = tempo(.75); return fila([(0, np.sin(P2 * np.cumsum(900 + 1500 * (t / .75) ** .7 + 40 * np.sin(P2 * 30 * t)) / SR) * np.sin(np.pi * t / .75) * .25, 1), (.82, np.tanh(filtra(rumore(1.3, 863), 45, 1100, 1) * np.exp(-tempo(1.3) * 5) * 4), 1), (.95, filtra(_sparsi(1.7, .012, [modi(.02, 3500, ((1, .6, 300),), 1.4, 350, 2500, 11000, i) for i in range(5)], 42, (.1, .8)).mean(1), 1500, 0, 1) * np.exp(-tempo(1.7) * 1.8), 1.)])
@_e(EFFETTI, "giusto", "quiz: risposta giusta", .8)
def giusto(): return fila([(0, S.campanella(988, .5), .7), (.11, S.campanella(1319, 1.1, 2), .9)])
@_e(EFFETTI, "sbagliato", "quiz: risposta sbagliata", .8)
def sbagliato(d=.75): t = tempo(d); return filtra(((t * 98) % 1 - .5) + ((t * 103.8) % 1 - .5) + ((t * 196) % 1 - .5) * .6, 90, 3200, 1) * busta(len(t), .004, .05) * .9
_e(EFFETTI, "ticchettio", "il tempo che scade (4 s): tic tac, sempre piu' forte", .8)(lambda: fila([(i * .25, S.tictac(i % 2 == 0), .4 + .04 * i) for i in range(16)]))
@_e(EFFETTI, "gong", "un gong")
def gong(): t = tempo(3.2); return sum(a * np.sin(P2 * 108 * k * t * (1 - .012 * np.exp(-t * 3)) + k) * np.exp(-t * q) for k, a, q in ((1, 1, .9), (1.52, .6, 1.2), (2.03, .55, 1.5), (2.74, .5, 1.9), (3.61, .4, 2.6), (4.9, .3, 3.4))) * np.minimum(t / .02, 1) * .5 + filtra(rumore(3.2, 864), 400, 3500, 1) * np.exp(-t * 5) * .4
_e(EFFETTI, "trombe", "le trombe dell'imperatore")(lambda: fila([(a, S.ottoni(n.split(), d), 1) for a, d, n in ((0, .16, "D4 A4"), (.20, .16, "D4 A4"), (.40, .16, "D4 A4"), (.60, .95, "F#4 A4 D5"))]))
_e(EFFETTI, "tamburi", "i tamburi di guerra (2 s)", 1.1)(lambda: fila([(t, Z.tamburo(f, .5), g) for t, f, g in ((0, 62, 1), (.5, 62, .8), (.75, 78, .7), (1., 62, 1), (1.25, 78, .6), (1.5, 62, .9), (1.75, 78, .8))]))
_e(EFFETTI, "organo", "l'organo della chiesa", .9)(lambda: (lambda t: sum(np.sin(P2 * hz(n) * k * t) / k ** 1.1 for n in ("D3", "A3", "D4", "F4", "A4") for k in (1, 2, 3, 4, 6)) * .10 * np.interp(t, [0, .06, 2.4, 3.2], [0, 1, .95, 0]))(tempo(3.2)))
_e(EFFETTI, "campane_festa", "le campane a festa (4 s)", .9)(lambda: fila([(i * .37 + .03 * (i % 3), _p.campana(f, 2.6), .6) for i, f in enumerate((330, 392, 440, 330, 494, 392, 440, 330))]))
_e(EFFETTI, "sigla", "la siglina del programma (2 s)", .9)(lambda: fila([(i * .125, S.ottoni([n], .11), .7) for i, n in enumerate(("E4", "G4", "A4", "C5"))] + [(.5, S.ottoni("A3 C#4 E4 A4".split(), .20), .8), (.75, S.ottoni("B3 D#4 F#4 B4".split(), .20), .8), (1., S.ottoni("C#4 E4 G#4 C#5".split(), .9), 1.), (1., Z.piatti(1.), .4)]))


# ------------------------------------------------------------------ ambienti: funzione(durata) -> stereo
def _voci(d, n, seme, acuto=1.6):
    """Il mormorio dei grandi, piu' veloce e piu' acuto: diventano bambini."""
    x = borbotto(d * acuto + .1, n, seme); q = np.arange(int(d * SR)) * acuto; return np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
def _rumore_di(nome, k=1., **o): x = EFFETTI[nome][0](**o); return (x if x.ndim == 2 else st(x)) * k
def _giro(d, ogni, suoni):
    """Una macchina: gli stessi colpi, sempre uguali, a tempo."""
    y = somma(d, [(t + q, x, g) for t in np.arange(0, d, ogni) for q, x, g in suoni if t + q < d - .02]); return st(y)
_e(AMBIENTI, "bimbi", "bambini che giocano", .8)(lambda d: _voci(d, 9, 21, 1.75) + _sparsi(d, 1.6, [verso(.35, [(0, 620 + 60 * i), (.4, 880 + 50 * i), (1, 640)], [(0, [(900, 300, 1), (1500, 400, .7), (3000, 600, .3)]), (1, [(700, 260, 1), (1900, 400, .6), (3000, 600, .3)])], seme=50 + i) * .25 for i in range(4)], 22))
_e(AMBIENTI, "classe", "una classe che bisbiglia", .5)(lambda d: _voci(d, 10, 23, 1.6) * .6 + _sparsi(d, 2.6, [EFFETTI["sedia"][0]() * .15, EFFETTI["carta"][0]() * .4], 24))
_e(AMBIENTI, "curva", "lo stadio che canta", 1.)(lambda d: _largo(d, 250, 2200, 25) * (1 + .35 * np.sin(P2 * .5 * tempo(d)))[:, None] * .7 + borbotto(d, 30, 26) * .8 + _giro(d, 1., [(0, Z.tamburo(70., .3), .35), (.5, Z.tamburo(70., .3), .25), (.75, Z.tamburo(80., .3), .2)]) * .6)
_e(AMBIENTI, "chiesa", "chiesa vuota: passi lontani, una sedia", .5)(lambda d: _eco(_sparsi(d, 1.9, [F.passo("marmo", i) * .5 for i in range(4)] + [EFFETTI["sedia"][0]() * .10, modi(.2, 420, ((1, .5, 30),), .5) * .3], 27)) + _largo(d, 60, 380, 28) * .10)
_e(AMBIENTI, "festa", "gente che ride e brinda", .9)(lambda d: borbotto(d, 18, 29, .05) + _sparsi(d, 2.4, [F.cincin()[:SR // 2] * .35, S.ceramica(.4)], 30) + _sparsi(d, 5., [EFFETTI["risate"][0]() * .30], 31))
_e(AMBIENTI, "officina", "ferro, chiavi inglesi, compressore", .8)(lambda d: _largo(d, 60, 300, 32) * .5 + _sparsi(d, 1.1, [modi(.4, f, ((1, 1, 14), (2.7, .6, 22), (4.6, .4, 34)), .8, 90, 900, 7000, i) * .5 for i, f in enumerate((640, 910, 1240, 480))], 33) + _sparsi(d, 6., [filtra(rumore(.6, 870), 2500, 9000, 1) * np.exp(-tempo(.6) * 6) * .4], 34))
_e(AMBIENTI, "cantiere", "martelli, ruspa, retromarcia", .9)(lambda d: st(scoppi(d, [(0, 21), (.4, 26), (1, 22)], (45, 700), .4, 7)) * 1.1 + _sparsi(d, 1.5, [EFFETTI["martello"][0]() * .32], 35) + _sparsi(d, 7., [EFFETTI["trapano"][0]() * .16, somma(1.8, [(i * .6, np.sin(P2 * 1180 * tempo(.28)) * busta(int(.28 * SR)) * .10, 1) for i in range(3)])], 36))
_e(AMBIENTI, "fabbrica", "macchine che vanno a tempo", .8)(lambda d: _largo(d, 70, 420, 37) * .5 + _giro(d, 1., [(0, modi(.3, 95, ((1, 1, 20), (2.6, .4, 34)), 1.6, 50, 100, 1600), .7), (.36, filtra(rumore(.22, 871), 2200, 8000, 1) * np.exp(-tempo(.22) * 14), .28), (.5, modi(.2, 380, ((1, .7, 34), (2.4, .4, 50)), 1., 70, 500, 4000, 2), .35), (.75, S.scatto(2), .4)]))
_e(AMBIENTI, "porto", "gabbiani, acqua, corde", .8)(lambda d: S.onde(d, 6) * .45 + _sparsi(d, 2.8, [_t.gabbiano() * .30], 38) + _sparsi(d, 2.2, [filtra(F.porta_apre()[int(.1 * SR):], 100, 800, 1) * .35], 39) + _sparsi(d, 9., [modi(1.4, 880, ((1, 1, 4), (2.76, .4, 8)), .2) * .18], 40))
_e(AMBIENTI, "sottacqua", "in fondo al mare", .8)(lambda d: _largo(d, 40, 240, 41) * .9 + _sparsi(d, 1.4, [_bolla(i) for i in range(5)], 42) * .7)
_e(AMBIENTI, "spazio", "il silenzio dello spazio, con la radio", .5)(lambda d: st(np.sin(P2 * 55 * tempo(d)) * .10 * (1 + .3 * np.sin(P2 * .11 * tempo(d)))) + _largo(d, 60, 260, 43) * .2 + _sparsi(d, 4.5, [fila([(0, np.sin(P2 * 1450 * tempo(.12)) * busta(int(.12 * SR)) * .12, 1), (.16, filtra(rumore(.25, 872), 700, 2600, 1) * .12, 1)])], 44))
_e(AMBIENTI, "tempesta", "vento, pioggia e tuoni", 1.)(lambda d: _t.pioggia(d) * .8 + _t.vento(d) * .7 + _sparsi(d, 6., [_t.tuono() * .5], 45))
_e(AMBIENTI, "stazione", "l'atrio della stazione", .8)(lambda d: _eco(borbotto(d, 18, 46) * .7) + _sparsi(d, 8., [_rumore_di("annuncio", .16)], 47) + _largo(d, 50, 300, 48) * .35)
_e(AMBIENTI, "cabina", "la cabina dell'aereo", .7)(lambda d: _largo(d, 60, 900, 49) * 1. + _sparsi(d, 11., [S.campanella(880, 1.) * .10], 50))
_e(AMBIENTI, "cassa", "supermercato: carrelli e bip", .7)(lambda d: borbotto(d, 9, 51) * .7 + _sparsi(d, .95, [EFFETTI["bip"][0]() * .16], 52) + _sparsi(d, 3.4, [filtra(rumore(.8, 873), 700, 4500, 1) * np.sin(np.pi * tempo(.8) / .8) * .10], 53))
_e(AMBIENTI, "attesa", "sala d'attesa: orologio e colpi di tosse", .6)(lambda d: st(somma(d, [(t, S.tictac(i % 2 == 0), .30) for i, t in enumerate(np.arange(0, d - .1, 1.))])) + _sparsi(d, 4.5, [EFFETTI["carta"][0]() * .4, filtra(rumore(.16, 874), 300, 2600, 1) * np.exp(-tempo(.16) * 22) * .7], 54) + _largo(d, 100, 500, 55) * .12)
_e(AMBIENTI, "gocce", "cantina: una goccia ogni tanto", .5)(lambda d: _eco(_sparsi(d, 1.5, [S.plop(n) * .7 for n in ("A4", "D5", "G4")], 56)) + _largo(d, 50, 260, 57) * .14)
_e(AMBIENTI, "fontana", "acqua che cade in una vasca", .7)(lambda d: _largo(d, 700, 6500, 58) * .55 + _sparsi(d, .06, [S.plop(n)[:SR // 14] * .30 for n in ("A4", "C5", "E5", "G4")], 59, (.05, .4)))
_e(AMBIENTI, "fattoria", "galline, mucca, uccellini", .8)(lambda d: AMBIENTI["uccellini"][0](d) * .6 + _sparsi(d, 1.1, [co(i, .9 + .1 * i) * .35 for i in range(4)], 60) + _sparsi(d, 9., [mucca() * .18, pecora() * .20], 61))
_e(AMBIENTI, "deserto", "vento basso e campanacci", .7)(lambda d: _t.vento(d) * .5 + _sparsi(d, 1.3, [modi(.6, f, ((1, 1, 10), (2.4, .5, 16)), .3, 90, 800, 5000, i) * .22 for i, f in enumerate((520, 610, 720))], 62))
_e(AMBIENTI, "coda", "l'autostrada d'agosto", .8)(lambda d: _largo(d, 60, 520, 63) + _sparsi(d, 3.2, [filtra(EFFETTI["clacson"][0](), 0, 1500, 1) * .4], 64) + st(scoppi(d, [(0, 24), (1, 25)], (50, 420), .3, 8)) * .5)
_e(AMBIENTI, "giostre", "luna park", .9)(lambda d: borbotto(d, 16, 65) * .7 + _voci(d, 6, 66, 1.8) * .6 + _sparsi(d, 2.1, [S.campanella(f, .5) * .16 for f in (1319, 1568, 1047)], 67))
_e(AMBIENTI, "gufi", "notte sui tetti: vento leggero, un gufo, un cane lontano", .6)(lambda d: _t.vento(d) * .30 + _sparsi(d, 7., [gufo() * .35, filtra(EFFETTI["cane"][0](), 0, 900, 1) * .20], 68))
_e(AMBIENTI, "battaglia", "ferro, grida e tamburi lontani", 1.)(lambda d: borbotto(d, 26, 69, .1) * .8 + _sparsi(d, .7, [F.spade() * .20], 70) + _giro(d, 1., [(0, Z.tamburo(60., .4), .5), (.5, Z.tamburo(72., .4), .3)]) * .8 + _largo(d, 60, 600, 71) * .4)
_e(AMBIENTI, "palestra", "pesi e tapis roulant", .7)(lambda d: _giro(d, .5, [(0, modi(.12, 150, ((1, 1, 45),), 1., 60, 150, 1800), .35)]) + _largo(d, 90, 700, 72) * .5 + _sparsi(d, 2.8, [modi(.5, 260, ((1, 1, 12), (2.7, .6, 20), (5.1, .3, 30)), 1.2, 60, 500, 5000, i) * .4 for i in range(3)], 73))
_e(AMBIENTI, "strada_vecchia", "voci in strada, un carretto", .8)(lambda d: borbotto(d, 12, 74) * .8 + _sparsi(d, 4.5, [F.zoccoli() * .22], 75) + _sparsi(d, 6., [EFFETTI["persiana"][0]() * .2], 76))
def _bolla(i): x = tempo(.11); return np.sin(P2 * np.cumsum((210 + 70 * i) * (1 + .8 * x / .11)) / SR) * np.sin(np.pi * x / .11)
def _eco(x, coda=.9, seme=77):
    """Una sala grande: il suono resta in aria."""
    n = int(coda * SR); r = np.random.default_rng(seme).normal(0, 1, (n, 2)) * np.exp(-tempo(coda) * 5.2)[:len(range(n)), None]; L = len(x) + n; k = 1 << (L - 1).bit_length(); y = np.stack([np.fft.irfft(np.fft.rfft(x[:, c], k) * np.fft.rfft(r[:, c], k), k)[:len(x)] for c in (0, 1)], 1); return x * .5 + filtra(y, 200, 3200, 1) / np.sqrt((r ** 2).sum(0).mean()) * .8


# ------------------------------------------------------------------ chi mette che cosa: luogo -> sottofondo, pavimento, eco della voce
F.DEI_LUOGHI.update(
    aereo="cabina", ambulatorio="attesa", arena="curva", ascensore="aria", attesa="attesa", autostrada="coda", bagno="gocce", balconi=dict(notte="grilli", _="strada_vecchia"), barbiere="aria", battaglia="battaglia", bosco=dict(notte="gufi", _="uccellini"), camera=dict(notte="attesa", _="aria"), cameretta="aria", cantiere="cantiere", cantina="gocce", carovana=dict(notte=("fuoco", "deserto"), _="deserto"),
    castello="chiesa", chiesa="chiesa", cinema="festa", colosseo=dict(notte="grilli", _="mercato"), cortile=dict(notte="gufi", _="strada_vecchia"), discoteca="festa", distributore="cicale", domus="fontana", duomo=dict(notte="gufi", _="mercato"), fabbrica="fabbrica", fattoria=dict(notte="grilli", _="fattoria"), fermata="citta", giardino=("uccellini", "fontana"), isola="mare", laboratorio="camino", luna="spazio", lunapark="giostre",
    lungomare="mare", monumento=dict(notte="grilli", _="mercato"), natale="festa", negozio="aria", neve="vento", officina="officina", palestra="palestra", parco=dict(notte="grilli", _=("uccellini", "bimbi")), pisa="mercato", pompei="strada_vecchia", porto="porto", radio="aria", sagra=("festa", "grilli"), scogliera=dict(temporale="tempesta", _=("mare", "vento")), scriptorium="chiesa", scuola="classe", sottomare="sottacqua",
    sportelli="ufficio", stadio="curva", stazione="stazione", studio="aria", supermercato="cassa", taverna=("bar", "fuoco"), terme=("fontana", "folla"), terrazza=dict(notte="grilli", _="uccellini"), tetti="gufi", trattoria="bar", vagone="treno", via=dict(notte="gufi", _="strada_vecchia"), vigna="cicale")
F.SUOLO.update(
    aereo="legno", ambulatorio="piastrelle", arena="sabbia", ascensore="legno", attesa="piastrelle", autostrada="pietra", bagno="piastrelle", balconi="pietra", barbiere="piastrelle", battaglia="erba", bosco="erba", camera="legno", cameretta="legno", cantiere="sabbia", cantina="pietra", carovana="sabbia", castello="pietra", chiesa="marmo", cinema="legno", colosseo="pietra", cortile="pietra", discoteca="legno", distributore="pietra",
    domus="marmo", duomo="pietra", fabbrica="pietra", fattoria="erba", fermata="pietra", giardino="erba", isola="sabbia", laboratorio="legno", luna="sabbia", lunapark="pietra", lungomare="pietra", monumento="pietra", natale="erba", negozio="piastrelle", neve="erba", officina="pietra", palestra="legno", parco="erba", pisa="erba", pompei="pietra", porto="pietra", radio="legno", sagra="pietra", scogliera="erba",
    scriptorium="pietra", scuola="legno", sottomare="sabbia", sportelli="piastrelle", stadio="erba", stazione="pietra", studio="legno", supermercato="piastrelle", taverna="legno", terme="marmo", terrazza="pietra", tetti="pietra", trattoria="piastrelle", vagone="legno", via="pietra", vigna="erba")
#: quanto rimbomba la voce (partitura.STANZA): 0,05 all'aperto, 0,30 in un salone di marmo
STANZA = dict(aereo=.06, ambulatorio=.12, arena=.10, ascensore=.16, attesa=.12, bagno=.22, barbiere=.10, camera=.07, cameretta=.07, cantina=.24, castello=.28, chiesa=.32, cinema=.12, cortile=.12, discoteca=.12, domus=.18, fabbrica=.20, laboratorio=.12, luna=.02, negozio=.09, officina=.18, palestra=.18, radio=.03, scriptorium=.24, scuola=.16, sottomare=.20, sportelli=.16, stazione=.22, studio=.06, supermercato=.14, taverna=.14, terme=.30, trattoria=.10, vagone=.09)
