"""PROVA B (10,5 - 22 s): "si è fatto da solo. Come me." Stacco in bianco e nero: il capo da bambino riceve l'azienda dal papà."""
import math

import numpy as np

from characters import lupo_mani as M
from tools import proof_azienda as PA
from tools.proof_azienda import C, H, STANCO, W, batte, cam_mix, ease, out, proietta, stella, talk

INIZIO, FINE = 10.5, 22.0
INQ = [("b1", 10.5, 14.0), ("b2", 14.0, 16.0), ("b3", 16.0, 20.5), ("b4", 20.5, 22.0)]
_DIR = dict(extra={"direzione": True}, ora=600)
MONDO = {"b1": dict(ora=550), "b2": dict(ora=550), "b3": _DIR, "b4": dict(ora=550)}
TITOLI = [(16.2, 18.0, "1962", "cream", 3, 104)]
SUB = []
KICK_DB, KICK_CODA = -5, 5
PLAN = [(10.5, 2), (14.0, 1), (16.0, 3), (20.5, 1)]
ALEX, FIGL, CAPO = (0.0, -0.1, -0.75), (0.95, 0.0, -1.5), (1.72, 0.0, -1.62)
PAPA, BIMBO = (-0.5, 0.0, 0.45), (0.5, 0.0, 0.55)
PARTE_CH, ARRIVA_CH = 17.4, 18.1                              # le chiavi vanno dal padre al figlio


def camera(idd, t, q):
    if idd == "b1":
        a = C((0.45, 1.62, 4.0), (0.45, 1.4, -2.0), 24)
        return cam_mix(a, C((0.62, 1.52, 2.15), (0.68, 1.42, -1.6), 25), ease((t - 11.2) / 0.5))
    if idd == "b2":
        return cam_mix(C((1.3, 1.5, 1.35), (1.38, 1.4, -1.6), 25), C((1.36, 1.5, 0.95), (1.46, 1.42, -1.6), 26), ease(q))
    if idd == "b3":
        c = cam_mix(C((0.0, 1.45, 4.5), (0.0, 1.2, -1.5), 24), C((0.02, 1.35, 3.7), (0.02, 1.12, -1.5), 24.5), ease(q * 1.3))
        return cam_mix(c, C((0.42, 1.1, 2.45), (0.5, 0.98, 0.5), 25), ease((t - 18.75) / 0.2))
    return cam_mix(C((0.5, 1.6, 4.1), (0.55, 1.4, -1.8), 24), C((0.46, 1.58, 3.7), (0.52, 1.4, -1.8), 24.5), ease(q))


def valori(idd):
    return {}


def luce(idd, t):
    return 1.0


def scena(idd, t):
    A, N = None, []
    if idd == "b1":                                           # entra il figlio, ciuffo e gel; Alex lo guarda
        x = 2.9 - 1.95 * out((t - 11.0) / 0.32)
        e = STANCO if t < 11.15 else "sorpreso" if t < 11.6 else dict(STANCO, look=(0.7, 0.0))
        A = dict(p=(ALEX[0], ALEX[1] + (batte(t) if t < 11.1 else 0), ALEX[2]), expr=e)
        N = [("figlio", (x, 0.02 * abs(math.sin(8 * t)) * bool(talk("p3", t)), FIGL[2]), False, talk("p3", t))]
        if t > 13.45:
            N.append(("capo", (3.0 - 1.28 * out((t - 13.45) / 0.3), 0, CAPO[2]), False, 0))
        N.append(("collega", (-1.75, 0.06 + batte(t), -2.95), False, 0))
    elif idd == "b2":
        N = [("figlio", (FIGL[0] + 0.02, 0.05 * abs(math.sin(math.pi * 2 * t)) * (t > 15.75), FIGL[2]), False, 0),
             ("capo", (CAPO[0], 0.02 * abs(math.sin(7 * t)) * bool(talk("p4", t)), CAPO[2]), False, talk("p4", t), {"lid": 0.3})]
    elif idd == "b3":                                         # bianco e nero: il padre consegna, il bambino (coi baffi) riceve
        su = 0.12 * abs(math.sin(math.pi * 2.5 * (t - ARRIVA_CH))) if ARRIVA_CH < t < 18.9 else 0
        N = [("fondatore", (PAPA[0], 0.05 * out((t - PARTE_CH) / 0.2) * (t < 17.8), PAPA[2]), False, 0),
             ("capo_bimbo", (BIMBO[0], su, BIMBO[2]), False, talk("p5", t))]
    elif idd == "b4":                                         # si torna al presente: fierissimi. Alex guarda noi
        v = 0.06 * abs(math.sin(math.pi * 2 * t)) * (t < 21.3)
        A = dict(p=ALEX, expr=dict(STANCO, look=(0.6, 0)) if t < 20.95 else dict(STANCO, look=(0, 0), brow_r=5))
        N = [("figlio", (FIGL[0] - 0.06, v, FIGL[2]), False, 0), ("capo", (CAPO[0] - 0.14, v, CAPO[2]), False, 0, {"lid": 0.3}), ("collega", (-1.75, 0.06 + batte(t), -2.95), False, 0)]
    return A, N


def chiavi(fr, x, y, k, giro=0.0):
    """Mazzo gigante con fiocco: due chiavi d'oro, anello, nastro rosso (qui tutto diventa grigio, ma si legge)."""
    yy, xx = np.mgrid[0:H, 0:W]
    ca, sa = math.cos(giro), math.sin(giro)
    X, Y = ((xx - x) * ca + (yy - y) * sa) / k, (-(xx - x) * sa + (yy - y) * ca) / k
    def forma(d):
        m = np.zeros((H, W), bool)
        for g, b in ((-0.32, 0), (0.32, 1.5)):
            u, v = X * math.cos(g) + Y * math.sin(g), -X * math.sin(g) + Y * math.cos(g) - b
            m |= (np.abs(np.hypot(u, v - 5.5) - 3.6) <= 1.5 + d) | ((np.abs(u) <= 1.2 + d) & (v > 8 - d) & (v < 23 + d))
            for q in (16.5, 20.5):
                m |= (u > 0) & (u < 4.6 + d) & (np.abs(v - q) <= 1.1 + d)
        return m
    fr[forma(0.9)] = (40, 22, 10)
    fr[forma(0)] = (236, 180, 48)
    fr[forma(-0.7)] = (255, 226, 120)
    for s in (-1, 1):                                         # fiocco
        cap = (((X - s * 6.4) / 5.6) ** 2 + ((Y + 0.5 + 0.35 * s * X * 0) / 3.6) ** 2)
        fr[cap <= 1.3] = (70, 12, 16)
        fr[cap <= 1.0] = (214, 44, 38)
        coda = (np.abs(X - s * (2.4 + 0.42 * (Y - 2))) < 1.5) & (Y > 2) & (Y < 11)
        fr[coda] = (170, 30, 30)
    fr[X ** 2 + Y ** 2 <= 7.5] = (70, 12, 16)
    fr[X ** 2 + Y ** 2 <= 4.6] = (246, 92, 70)


def film(fr, i, t):
    """Cinema muto: bianco e nero vero, graffi, granelli, tremolio di luce, iride che si apre e si chiude sul bambino."""
    g = fr.astype(np.float32) @ np.array([0.34, 0.5, 0.16])
    g = np.clip((g - 118) * 1.18 + 126 + 5 * math.sin(i * 1.9), 0, 255)
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - 180) / 240, (yy - 320) / 405)
    g *= np.where(r > 1.03, 0.35, np.where(r + 0.05 * ((xx + yy) % 2) > 0.93, 0.7, 1.0))
    rg = np.random.default_rng(i // 3)
    for _ in range(2):
        g[int(rg.integers(0, 200)):int(rg.integers(300, 640)), int(rg.integers(10, 350))] = 224
    for _ in range(12):
        x, y = int(rg.integers(4, 354)), int(rg.integers(4, 634))
        g[y:y + 2, x:x + int(rg.integers(1, 4))] = 26 if rg.random() < .6 else 236
    ap = min(1.0, (t - 16.0) / 0.35, max(0.0, (20.42 - t) / 0.4))
    if ap < 1:
        cx, cy, d = (180, 320, 420 * ease(ap)) if t < 17 else (182, 398, 420 * ease(ap) ** 1.6)
        g[np.hypot(xx - cx, yy - cy) > d] = 10
    return np.clip(np.stack([g * 1.01, g, g * 0.96], -1), 0, 255).astype(np.uint8)


def dietro(fr, idd, t, cam):
    pass


def sopra(fr, idd, t, cam, i):
    if idd == "b1" and 11.15 <= t < 11.75:                    # il gel brilla
        x, y, _ = proietta(cam, (0.86, 1.62, -1.5))
        stella(fr, x, y, 16 * math.sin(math.pi * (t - 11.15) / 0.6))
    if idd == "b2" and 15.2 <= t < 15.7:                      # orgoglio: brilla l'occhiale
        x, y, _ = proietta(cam, (1.86, 1.36, -1.6))
        stella(fr, x, y, 18 * math.sin(math.pi * (t - 15.2) / 0.5))
    if idd == "b3":
        u = ease((t - PARTE_CH) / (ARRIVA_CH - PARTE_CH))
        p = [a + (b - a) * u for a, b in zip((-0.16, 0.98, 0.75), (0.5, 0.42, 0.95))]
        p[1] += 0.42 * math.sin(math.pi * u) + (0.12 * abs(math.sin(math.pi * 2.5 * (t - ARRIVA_CH))) if ARRIVA_CH < t < 18.9 else 0)
        x, y, pxm = proietta(cam, p)
        if t >= 16.5:
            z = out((t - 16.5) / 0.2)
            chiavi(fr, x, y, 0.016 * pxm * max(0.05, z), 0.16 * math.sin(5 * t) * (1 - u) + 2 * math.pi * u)
        if ARRIVA_CH <= t < 18.75:                            # coriandoli e scintille
            v, rg = t - ARRIVA_CH, np.random.default_rng(7)
            for _ in range(46):
                X, Y = x + rg.uniform(-190, 190) * min(1, v * 2.6), y - 60 - rg.uniform(40, 330) * math.sin(min(1.0, v * 2.2) * math.pi / 2) + 320 * v * v
                c = ((255, 250, 236), (90, 20, 20), (30, 20, 40))[int(rg.integers(3))]
                X, Y = int(X), int(Y)
                if 0 < Y < H - 5 and 0 < X < W - 5 and not (abs(X - x) < 62 and Y > y - 200) and not (abs(X - 82) < 62 and Y > 285):
                    fr[Y:Y + 5, X:X + 4] = c
        fr[:] = film(fr, i, t)
    if idd == "b4":                                           # tre puntini di silenzio, uno alla volta
        for j in range(3):
            if t >= 21.0 + 0.2 * j:
                yy, xx = np.mgrid[0:H, 0:W]
                d = np.hypot(xx - 156 - 24 * j, yy - 128 - 5 * (1 - out((t - 21.0 - 0.2 * j) / 0.12)))
                fr[d <= 9.5] = (26, 12, 20)
                fr[d <= 6.6] = (255, 252, 240)


def effetti(S, X):
    fx = [(11.0, S.sfx("whoosh", 5), 0.7), (11.15, S.sfx("sparkle"), 0.7), (13.45, S.sfx("whoosh", 6), 0.6), (15.2, S.sfx("ping"), 0.5),
          (16.0, S.sfx("tapestop"), 0.7), (16.5, S.sfx("pop"), 0.8), (PARTE_CH, S.sfx("swish"), 0.7), (ARRIVA_CH, S.sfx("clink"), 1.0), (ARRIVA_CH + 0.05, S.sfx("horn"), 0.45),
          (ARRIVA_CH + 0.4, S.sfx("clink"), 0.6), (18.75, S.sfx("whoosh", 8), 0.35), (20.1, S.sfx("swish"), 0.5), (20.5, S.sfx("badum"), 0.9)]
    fx += [(16.0 + 0.125 * j, S.sfx("tick"), 0.22) for j in range(34)]           # il proiettore gira
    return fx + [(21.0 + 0.2 * j, S.sfx("pop"), 0.35) for j in range(3)]
