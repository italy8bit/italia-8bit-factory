"""PARTE 5 (72,7 - 90,0 s): le dimissioni, la libertà e l'azienda nuova. L'ultimo fotogramma si riattacca al primo (loop)."""
import math

import numpy as np

from characters import lupo_mani as M
from engine.gfx import arcade_font as AF
from tools import storyboard_azienda as SB
from tools.azienda import parte4 as P4
from tools.proof_azienda import C, DECISO, H, STANCO, W, batte, braccio, cam_mix, ease, moneta, out, proietta, puff, talk

INIZIO, FINE = 72.7, 90.0
INQ = [("9a", 72.7, 74.6), ("9b", 74.6, 77.05), ("9c", 77.05, 78.95), ("9c2", 78.95, 80.2), ("10a", 80.2, 82.7), ("10a2", 82.7, 85.3), ("10b", 85.3, 87.9), ("10c", 87.9, 90.0)]
_DIR = dict(extra={"direzione": True}, ora=1025)
_PIAZZA = dict(luogo="piazzetta", sole={"front": 1.0, "side": -0.7, "elev": 44, "hemi_i": 1.9})
MONDO = {"9a": _DIR, "9b": _DIR, "9c": _DIR, "9c2": _DIR, "10a": _PIAZZA, "10a2": _PIAZZA, "10b": dict(ora=540), "10c": {}}
SUB = [(73.35, 74.6, "*Mi dimetto*."), (74.68, 77.05, "Dopo *tutto quello* che abbiamo fatto per te?"), (77.1, 78.95, "Vorrei solo essere *pagato meglio*."), (78.95, 80.2, "E avere *una vita*."),
       (80.75, 82.7, "Il lavoro *nobilita* l'uomo."), (82.7, 85.45, "Soprattutto quando non gli lascia il tempo di fare *nient'altro*."), (86.0, 87.9, "Benvenuto! Qui siamo *una famiglia*."), (88.25, 89.5, "*Capisci*?")]
TITOLI = [(73.5, 74.6, "MI DIMETTO", "gold", 2, 108), (80.5, 82.7, "LIBERO!", "gold", 2, 108), (84.05, 85.3, "CONTO IN BANCA", "cream", 1, 108), (84.2, 85.3, "12 EURO", "gold", 2, 138),
          (85.45, 87.9, "AZIENDA", "cream", 2, 104), (85.6, 87.9, "NUOVA", "gold", 2, 138)]
KICK_DB, KICK_CODA = -4, 5
KICK_PAUSA = (73.3, 76.9)                                     # su "Mi dimetto" si ferma tutto
PLAN = [(72.7, 1), (73.3, 0), (77.0, 1), (80.0, 6), (84.0, 0), (85.3, 2), (88.0, 0)]
FAM = 87.05                                                   # "famiglia": Alex capisce


def cono(F, x, y, k):
    """Gelato: cialda, due palline, nessun marchio."""
    def m(sel, col):
        F.rgb[sel] = col
        F.alpha[sel] = True
    h = (F.Y - (y - 12 * k)) / (16 * k)
    m((h > 0) & (h < 1) & (np.abs(F.X - x - k) < 6.4 * k * (1 - h) + 1), (214, 148, 72))
    m((h > 0) & (h < 1) & (np.abs(F.X - x - k) < 6.4 * k * (1 - h)) & (((F.X + F.Y) // max(2, int(2.4 * k))) % 2 == 0), (240, 188, 104))
    for cx, cy, r, c, l in ((1, -16, 7.6, (232, 104, 120), (255, 176, 180)), (1, -26, 6.6, (250, 236, 200), (255, 252, 240))):
        d = ((F.X - x - cx * k) ** 2 + (F.Y - y - cy * k) ** 2) ** 0.5
        m(d < (r + 0.9) * k, (44, 24, 30))
        m(d < r * k, c)
        m(((F.X - x - (cx - 2.4) * k) ** 2 + (F.Y - y - (cy - 2.4) * k) ** 2) ** 0.5 < r * 0.38 * k, l)


def busta(F, x, y, k):
    """La lettera di dimissioni: busta chiusa con la ceralacca rossa."""
    u, v = (F.X - x - 2 * k) / k, (F.Y - y + 13 * k) / k
    def m(sel, col):
        F.rgb[sel] = col
        F.alpha[sel] = True
    d = (np.abs(u) < 17) & (np.abs(v) < 11.5)
    m((np.abs(u) < 18) & (np.abs(v) < 12.5), (44, 24, 30))
    m(d, (255, 246, 224))
    m(d & (v > 7.5), (224, 204, 170))
    m(d & (np.abs(v - (2.5 - np.abs(u) * 0.82)) < 0.8), (150, 120, 100))
    m(d & (v < 1.7 - np.abs(u) * 0.82), (244, 226, 192))
    q = (u ** 2 + (v - 2.5) ** 2) ** 0.5
    m(q < 4.2, (150, 28, 26))
    m(q < 3.2, (222, 52, 40))


LETTERA = M.Arm(12, -74, "presa", f2=0.9, front=True, prop=busta)
GELATO = M.Arm(12, -72, "presa", f2=0.9, front=True, prop=cono)


def camera(idd, t, q):
    if idd == "9a":
        return cam_mix(C((0.0, 1.55, -0.6), (0.0, 1.5, 2.3), 24), C((0.0, 1.55, -0.45), (0.0, 1.53, 2.3), 25), ease((t - 73.3) / 0.25))
    if idd == "9b":
        return cam_mix(dict(SB.CAPO_PP, eye=[0.0, 1.55, 0.75]), dict(SB.CAPO_PP, eye=[0.0, 1.55, 0.4]), ease(q))
    if idd == "9c":
        return cam_mix(C((0.0, 1.55, -0.3), (0.0, 1.5, 2.3), 24), C((0.0, 1.55, -0.05), (0.0, 1.52, 2.3), 24), q)
    if idd == "9c2":
        return cam_mix(SB.DIREZ, dict(SB.DIREZ, eye=[0.35, 1.75, 3.9]), ease(q))
    if idd == "10a":
        a, b = C((6.9, 1.7, 9.4), (6.9, 1.45, 2.4), 24), C((7.5, 1.7, 9.0), (7.5, 1.45, 2.4), 24)
        return cam_mix(a, b, q)
    if idd == "10a2":
        return cam_mix(C((7.5, 1.7, 7.4), (7.5, 1.48, 2.4), 25), C((7.5, 1.65, 6.9), (7.5, 1.5, 2.4), 25), ease(q))
    if idd == "10b":
        c = cam_mix(SB.MEDIO, C((0.26, 1.55, 2.5), (0.3, 1.4, -1.5), 24), ease(q * 1.4))
        return cam_mix(c, C((0.1, 1.55, 1.95), (0.16, 1.45, -1.5), 26), ease((t - FAM) / 0.22))
    return cam_mix(C((0.04, 1.7, 3.7), (0.06, 1.44, -2.0), 22), SB.TOTALE, ease((t - 88.95) / 0.95))      # finisce ESATTAMENTE sulla prima inquadratura


def valori(idd):
    return {"ora": lambda t: 1019} if idd == "10c" else {}


def luce(idd, t):
    return 1.0


def giro(idd, t):
    """Tempo delle animazioni: nell'ultima inquadratura corre verso lo zero, così il video si riattacca."""
    return t - 90.0 if idd == "10c" else t


def scena(idd, t):
    A, N = None, []
    if idd == "9a":
        su = t >= 73.3
        br = (M.POSES["pugni"][0], LETTERA if su else M.RIPOSO)
        A = dict(p=(0.24 * out((t - 73.3) / 0.25), 0, 2.3), expr=DECISO, br=br, op={"talk": min(2, talk("9a", t))})
    elif idd == "9b":
        s = 0.1 * out((t - 74.62) / 0.2)
        N = [("capo", (0, 0.14 + s + (0.01 * (int(t * 15) % 2) if talk("9b", t) else 0), -2.2), True, talk("9b", t))]
    elif idd == "9c":
        u = (t - 77.3) / 0.2
        A = dict(p=(0.0, 0, 2.3), expr="sicuro" if t < 78.5 else "capisci", br=(braccio(M.RIPOSO, M.FIANCO, u), braccio(M.RIPOSO, M.FIANCO, u)), op={"talk": min(2, talk("9c", t))})
    elif idd == "9c2":                                        # se ne va a testa alta, il capo resta a bocca aperta
        A = dict(p=(-0.75 + 2.6 * (t - 78.95) / 1.25, 0, 0.45), vista="profilo", expr="sorriso vero", cose=set(), passo=(t - 78.95) * 1.2 % 1.0)
        N = [("capo", (0.05, 0.25, -2.2), False, 2)]
    elif idd == "10a":                                        # passeggia al sole
        A = dict(p=(6.0 + 1.8 * (t - 80.2) / 2.5, 0, 3.9), vista="profilo", expr="sorriso vero", cose=set(), passo=(t - 80.2) % 1.0)
        N = [("nonna", (8.35, 0, 2.2), False, 0), ("bimbo", (5.45, 0, 3.1), False, 0)]
    elif idd == "10a2":                                       # il gelato... poi guarda il conto
        e = "sorriso vero" if t < 83.95 else "spaventato" if t < 84.45 else "preoccupato"
        A = dict(p=(7.38, 0.03 * abs(math.sin(math.pi * 2 * t)) if t < 83.9 else 0, 3.6), expr=e, cose=set(), br=(braccio(M.POSES["ta-da"][0], M.RIPOSO, (t - 83.9) / 0.2), GELATO))
        N = [("nonna", (6.55, 0, 2.2), False, 0)]
    elif idd == "10b":
        x = 2.4 - 1.4 * out((t - 85.55) / 0.32)
        e = "sorriso vero" if t < 86.2 else "sicuro" if t < FAM else "ma che fai" if t < 87.45 else STANCO
        A = dict(p=(0.0, -0.1, -0.75), expr=e)
        N = [("capo2", (x, 0.04 * abs(math.sin(math.pi * 2 * t)) if talk("10b", t) else 0, -1.7), False, talk("10b", t))]
    elif idd == "10c":
        e = STANCO if t < 88.25 else "capisci" if t < 89.05 else "occhiolino" if t < 89.55 else "sicuro"
        b = batte(t - 74.0)                                   # stessa fase della prima inquadratura
        A = dict(p=(0, -0.1 + (b if t > 89.55 else 0), -0.75), expr=e, op={"talk": min(2, talk("10c", t))})
        N = [("collega", (-1.75, 0.06 + b, -2.95), False, 0), ("figlio", (1.55, batte(t - 74.0, .1), -3.05), False, 0)]
    return A, N


def panettone(fr, cx, cy, u):
    """"Tutto quello che abbiamo fatto per te": un panettone. Uno."""
    yy, xx = np.mgrid[0:H, 0:W]
    x, y = (xx - cx) / max(0.05, u), (yy - cy) / max(0.05, u)
    base = (np.abs(x) < 21 + (y - 6) * -0.12) & (y > -4) & (y < 23)
    cup = (x / 27) ** 2 + ((y + 5) / 18) ** 2 < 1
    cup &= y < 4
    fr[((np.abs(x) < 24) & (y > -6) & (y < 26)) | ((x / 30) ** 2 + ((y + 5) / 21) ** 2 < 1) & (y < 7)] = (44, 22, 20)
    fr[base] = (150, 78, 40)
    fr[base & ((np.floor(x / 5) % 2) == 0)] = (176, 98, 50)
    fr[cup] = (206, 128, 56)
    fr[cup & (y < -12 - x * 0.2)] = (232, 168, 88)
    for a, b in ((-13, -6), (-3, -14), (8, -8), (15, -3), (0, -3), (-8, 12), (6, 15)):
        fr[(np.abs(x - a) < 2) & (np.abs(y - b) < 1.6)] = (74, 34, 30)


def sopra(fr, idd, t, cam, i):
    if idd == "9a" and 73.3 <= t < 73.55:                     # la lettera schiocca
        x, y, _ = proietta(cam, (-0.36, 1.35, 2.3))
        puff(fr, max(40, min(310, x)), y, (t - 73.3) / 0.25)
    if idd == "9b" and t >= 75.55:                            # pensa a tutto quello che hanno fatto
        u = out((t - 75.55) / 0.2)
        P4.nuvola(fr, 104, 160, u, t)
        if u > 0.3:                                           # copre la spiaggia: qui dentro c'è solo un panettone
            yy, xx = np.mgrid[0:H, 0:W]
            m = np.zeros((H, W), bool)
            for dx, dy, rx, ry in ((0, 0, 62, 42), (-48, 10, 30, 27), (50, 8, 32, 28), (-24, -26, 34, 26), (28, -26, 36, 26), (0, 28, 48, 24)):
                m |= ((xx - 104 - dx * u) / (rx * u - 5)) ** 2 + ((yy - 160 - dy * u) / (ry * u - 5)) ** 2 <= 1
            fr[m] = (255, 250, 236)
            panettone(fr, 104, 158, 1.45 * u)
            for r, x, y in ((7, 132, 222), (4, 142, 238)):
                d = np.hypot(xx - x, yy - y)
                fr[d <= r + 2] = (34, 24, 40)
                fr[d <= r] = (255, 250, 236)
    if idd == "10a":                                          # coriandoli di libertà
        rg = np.random.default_rng(7)
        for _ in range(34):
            x, v, f, c = rg.uniform(0, W), rg.uniform(70, 150), rg.uniform(0, 640), rg.integers(0, 4)
            y = (f + v * (t - 80.2)) % 640
            xx, yy = int(x + 10 * math.sin(3 * t + f)) % (W - 5), int(y)
            h = 1 + int(3 * abs(math.sin(5 * t + f)))
            fr[yy:yy + h, xx:xx + 4] = ((232, 67, 44), (255, 224, 104), (58, 138, 74), (255, 246, 224))[c]
    if idd == "10a2" and 83.9 <= t < 84.5:                    # l'ultima moneta vola via
        x, y, _ = proietta(cam, (6.95, 1.3, 3.6))
        u = (t - 83.9) / 0.6
        moneta(fr, x - 40 * u, y - 60 * math.sin(math.pi * u), 8, u * 14)


def effetti(S, X):
    return [(73.28, S.sfx("scratch"), 1.0), (73.32, S.sfx("click"), 1.0), (74.62, S.sfx("sadviolin"), 0.4), (75.55, S.sfx("pop"), 0.7), (75.7, S.sfx("ping"), 0.5), (80.2, S.sfx("sparkle"), 0.8), (80.5, S.sfx("pop"), 0.6)] + \
        [(79.0 + 0.42 * j, X.tonfo(50 + j, 350), 0.8) for j in range(3)] + \
        [(83.9, S.sfx("ping"), 0.8), (84.05, S.sfx("scratch"), 0.4), (84.2, S.sfx("pop"), 0.6), (85.45, S.sfx("pop"), 0.5), (85.55, S.sfx("whoosh", 5), 0.7), (FAM, S.sfx("dundun"), 0.7), (89.05, S.sfx("sparkle"), 0.8)]
