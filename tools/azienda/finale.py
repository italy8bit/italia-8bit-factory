"""COPIONE FINALE (Andrei, 26/12/2026): lista delle inquadrature e scene nuove. Il motore sta in tools/azienda_finale.py.

Ogni riga di TAGLI: (nome, parte da cui viene, inquadratura, primo e ultimo fotogramma nel tempo di quella parte, "riusa" | "nuova").
"riusa" = stessi fotogrammi puliti del video da 90 s (output/azienda/_puliti). "nuova" = si ridisegna, con le funzioni qui sotto se ci sono.
Le funzioni qui sotto ragionano nel tempo della parte d'origine (t), così gesti e tempi restano quelli delle parti.
"""
import math

import numpy as np

from characters import alex as AL
from characters import lupo_mani as M
from characters import npc_azienda as NA
from characters.base import lupo_base_v2 as B
from tools import proof_azienda as PA
from tools import storyboard_azienda as SB
from tools.azienda import parte4 as P4
from tools.azienda import parte5 as P5
from tools.azienda import prova_c as Y
from tools.azienda.parte2 import STARNUTO, TREMA, pellicola
from tools.azienda.parte3 import display
from tools.proof_azienda import C, DECISO, H, NPC_M, STANCO, W, batte, braccio, cam_mix, ease, fogli_volanti, goccia, out, proietta, puff, stella, talk

TAGLI = [                                                     # 1. IL REATO
    ("1a", 1, "1a", 0, 45, "riusa"), ("1a2", 1, "1a2", 69, 93, "riusa"), ("1a3", 1, "1a3", 96, 147, "riusa"), ("1b", 1, "1b", 150, 214, "nuova"), ("1c", 1, "1c", 214, 270, "nuova"),
    # 2. LA PUNTUALITÀ
    ("2a", 1, "2a", 270, 338, "riusa"), ("2a2", 1, "2a2", 338, 389, "riusa"), ("2a3", 1, "2a3", 389, 420, "riusa"), ("2b", 1, "2b", 420, 525, "nuova"),
    # 3. LA FEBBRE
    ("3a", 2, "3a", 492, 548, "nuova"), ("3a2", 2, "3a2", 548, 612, "nuova"), ("3b", 2, "3b", 612, 702, "nuova"), ("3b2", 2, "3b2", 708, 828, "nuova"), ("3c", 2, "3c", 843, 918, "nuova"),
    # 4. LA CARRIERA
    ("4a1", 2, "4a1", 906, 978, "riusa"), ("4a2", 2, "4a2", 978, 1038, "riusa"), ("4a3", 2, "4a3", 1038, 1098, "riusa"), ("4b", 2, "4b", 1098, 1181, "riusa"),
    ("4c", 2, "4c", 1181, 1242, "nuova"), ("4d", "b", "b2", 420, 465, "nuova"),
    # 5. LA FAMIGLIA
    ("5a", 3, "5a", 1230, 1305, "riusa"), ("5b", 3, "5b", 1305, 1355, "riusa"), ("5b2", 3, "5b2", 1355, 1425, "riusa"),
    # 6. IL TRADUTTORE
    ("6a", 3, "6a", 1425, 1518, "riusa"), ("6b", 3, "6b", 1518, 1578, "riusa"), ("6c", 3, "6c", 1578, 1649, "riusa"),
    # 7. LE FERIE E LO YACHT (tempi suoi: 22 s = primo piano "in ufficio")
    ("7a", 4, "7a", 1719, 1763, "riusa"), ("7a2", 4, "7a2", 1763, 1809, "riusa"),
    ("y1", "y", "c1", 660, 720, "nuova"), ("y2", "y", "c2", 720, 790, "nuova"), ("y3", "y", "d1", 790, 831, "nuova"), ("y4", "y", "d2", 831, 868, "nuova"),
    ("y5", "y", "d3", 868, 895, "nuova"), ("y6", "y", "d4", 895, 925, "nuova"), ("y7", "y", "c3", 925, 1043, "nuova"),
    # 8. IL COLLEGA MODELLO
    ("8a", 4, "8a", 1881, 1926, "nuova"), ("8an", 4, "8an", 1926, 1968, "nuova"), ("8b", 4, "8b", 2036, 2077, "nuova"), ("8b2", 4, "8b2", 2111, 2155, "nuova"),
    ("8c", 4, "8c", 2160, 2238, "nuova"), ("8d", 4, "8d", 2240, 2297, "nuova"),
    # 9. LE DIMISSIONI
    ("9a", 5, "9a", 2181, 2238, "riusa"), ("9b", 5, "9b", 2238, 2307, "nuova"), ("9c", 5, "9c", 2312, 2372, "nuova"), ("9c2", 5, "9c2", 2369, 2406, "riusa"),
    # 10. LIBERO, L'AZIENDA NUOVA E LA FRASE FINALE (che torna alla prima)
    ("10a", 5, "10a", 2406, 2475, "riusa"), ("10a2", 5, "10a2", 2481, 2547, "riusa"), ("10b", 5, "10b", 2523, 2637, "nuova"),
    ("f1", 5, "f1", 3000, 3090, "nuova"), ("f2", 1, "1a3", 96, 171, "manifesto"), ("10c", 5, "10c", 2637, 2700, "riusa"),
]
# voce -> (inquadratura in cui comincia, istante nel tempo di quella inquadratura)
VOCI = {"1a": ("1a", 0.3), "1b": ("1b", 5.2), "1c": ("1c", 7.22), "2a": ("2a", 9.72), "2b": ("2b", 14.12), "3a": ("3a", 17.12), "3b": ("3b", 20.55), "3b2": ("3b2", 23.72), "3c": ("3c", 28.49),
        "4a": ("4a1", 30.87), "4b": ("4b", 36.98), "4c": ("4c", 39.5), "4d": ("4d", 14.14), "5a": ("5a", 41.8), "5b": ("5b", 43.72), "6a": ("6a", 48.32), "6b": ("6b", 50.79), "6c": ("6c", 52.81),
        "7a": ("7a", 58.2), "y1": ("y1", 22.1), "y3": ("y3", 26.5), "y4": ("y4", 27.86), "y5": ("y5", 29.1), "y6": ("y6", 29.98), "y7": ("y7", 31.0),
        "8a": ("8a", 62.85), "8b": ("8b", 67.97), "8c": ("8c", 72.1), "8d": ("8d", 74.8), "9a": ("9a", 73.45), "9b": ("9b", 74.76), "9c": ("9c", 77.25),
        "10a": ("10a", 80.72), "10a2": ("10a2", 82.8), "10b": ("10b", 86.1), "f1": ("f1", 100.2), "f2": ("f2", 3.35), "10c": ("10c", 88.38)}
UGUALI = ("2a", "4a", "4b", "5a", "6a", "6b", "6c", "7a", "9a", "10b", "10c")      # stesse battute di prima: stesso file di voce, stesse bocche
POSTER = 4.72                                                 # f2: il manifesto sbatte su "è reato" (tempo di 1a3)


# ================================================================ scene ridisegnate (t = tempo della parte d'origine)
def s_2b(t):                                                  # arriva con calma e... sbadiglia ("per dare l'esempio")
    x = 0.7 - 1.45 * ease((t - 14.95) / 0.75)
    sb = 16.15 <= t < 17.05
    return None, [("capo", (x, 0.03 * math.sin(math.pi * min(1, max(0, (t - 16.15) / 0.9))), -2.75), False, 3 if 16.27 < t < 16.95 else 1 if sb else 0, {"lid": 1.0 if sb else 0.35 if t > 15.7 else 0})] if t >= 14.9 else []


def s_3a(t):                                                  # "Va bene, dai": ci crede. "Oggi esci alle cinque": non ci crede più
    tr = TREMA[(int(round(t * 30)) // 2) % 4]
    e = "preoccupato" if t < 18.38 else "sorriso vero" if t < 19.42 else "ma che fai" if t < 19.95 else STANCO
    return dict(p=(tr, -0.3, -2.35), expr=e, cose={"febbre", "coperta"}, br=(M.RIPOSO, P2_TEL)), []


PILA = 22.45                                                  # su "fatturato" gli piomba davanti una pila di pratiche


def s_3b(t):
    tr = TREMA[(int(round(t * 30)) // 2) % 4]
    salto = 0.07 * math.sin(math.pi * min(1, max(0, (t - PILA) / 0.22)))
    e = STANCO if t < 21.0 else "sorriso vero" if t < 21.9 else "preoccupato" if t < PILA else "spaventato" if t < 22.85 else STANCO
    return dict(p=(tr * 0.7, -0.1 + salto, -0.75), expr=e, cose={"febbre", "coperta"}), []


OGGI = 26.4                                                   # "Ne parla ancora": si torna al presente, e lui sta ancora parlando


def s_3b2(t):
    s = 0.16 * math.sin(math.pi * min(1, max(0, (t - 25.35) / 0.28)))
    if t >= OGGI:
        return None, [("capo", (0.03 * math.sin(4.2 * (t - OGGI)), 0.24 + 0.015 * abs(math.sin(9 * t)), -2.2), False, (1, 3, 2, 3, 1, 2, 0, 3)[int((t - OGGI) * 9) % 8])]
    return None, [("capo", (0.0, 0.2 - s, -2.2 + s), False, 3 if 25.4 < t < 25.58 else 0, {"lid": 1.0} if 25.2 < t < 25.65 else {})]


def s_4c(t):
    dice = talk("4c", t)
    return (dict(p=(0.0, 0.0, -0.75), expr="ma che fai" if t < 40.5 else STANCO),
            [("figlio", (0.95, 0.03 * out((t - 39.4) / 0.2) + (0.02 * abs(math.sin(9 * t)) if dice else 0), -1.5), False, dice), ("capo", (1.55, 0.05 * out((t - 40.6) / 0.2), -1.9), False, 0, {"lid": 0.3})])


def s_4d(t):
    return None, [("figlio", (0.97, 0.05 * abs(math.sin(math.pi * 2 * t)) * (t > 15.1), -1.5), False, 0), ("capo", (1.72, 0.02 * abs(math.sin(9 * t)) * bool(talk("4d", t)), -1.62), False, talk("4d", t), {"lid": 0.25})]


# ---------------- lo yacht
CAPP = 25.05                                                  # il cappello gli cade in testa
Y.STOP, Y.CAPPELLO = 33.75, CAPP
APRE = 24.55                                                  # l'inquadratura si apre su "sacrifici"


def cam_y(idd, t, q):
    y = Y.LETTO[1] + 1.02
    vicino, piu = C((0.0, y + 0.02, 5.3), (0.06, y - 0.2, 3.0), 26), C((0.0, y, 4.9), (0.04, y - 0.17, 3.0), 26)
    if idd in ("c1", "c2"):
        if t < APRE:
            return cam_mix(vicino, piu, ease((t - 22.0) / 2.5))
        c = cam_mix(piu, C((0.35, 4.3, 11.8), (0.05, 2.9, 2.2), 25), ease((t - APRE) / 0.5))
        return cam_mix(c, C((0.7, 4.5, 12.6), (0.05, 2.9, 2.2), 25), ease((t - APRE - 0.5) / 1.3))
    if idd in ("d1", "d3"):                                   # Alex rema, lo yacht gli sta alle spalle
        z = 0.0 if idd == "d1" else -0.45
        return cam_mix(C((0.75, 1.95, 17.9 + z), (0.12, 1.3, 11.0), 24), C((0.7, 1.9, 17.65 + z), (0.12, 1.32, 11.0), 24), q)
    if idd in ("d2", "d4"):                                   # il capo dalla sdraio, col cappello
        z = 0.0 if idd == "d2" else -0.35
        return cam_mix(C((0.12, y - 0.02, 5.75 + z), (0.04, y - 0.1, 3.0), 25), C((0.1, y - 0.02, 5.6 + z), (0.04, y - 0.08, 3.0), 25), q)
    return cam_mix(C((1.7, 3.9, 20.6), (-0.1, 0.58, 6.0), 25), C((1.05, 3.45, 19.6), (-0.15, 0.46, 6.0), 25), ease(q))


def s_y(idd):
    def f(t):
        y, _, z = Y.barca(t)
        p = (Y.LETTO[0], Y.LETTO[1] + y, Y.LETTO[2] + z)
        if idd in ("c1", "c2"):
            return None, [("capo", p, t < APRE + 1.2, talk("y1", t), {"lid": 0.35 if t > APRE + 1.2 else 0.0})]
        tk = talk("y4", t) or talk("y6", t)
        return None, [("capo_mare", p, False, tk, {"lid": 0.3 if idd in ("d2", "d4") else 0.5})]
    return f


def sopra_y(fr, idd, t, cam, i):
    if idd == "c2":
        Y.sopra(fr, "c2", t, cam, i)
        return
    if idd in ("d1", "d3"):
        parla = min(1, talk("y3", t) or talk("y5", t))
        e = dict(look=(0.75, -0.45), brow=(1, -2.4, 0), slant=-1.2, brow_r=5, lid=0.3, ears=40) if idd == "d1" else dict(look=(0.7, -0.4), brow=(2, -2.8, 0), slant=-1.6, lid=0.1, ears=70)
        Y.alex_rema(fr, PA.PROF, t, cam, i, e, parla)
    if idd == "d4" and t >= 30.55:                            # occhiolino d'oro del capo: brilla lo stemma del cappello
        x, y, _ = proietta(cam, (0.0, Y.LETTO[1] + 1.52, 3.0))
        stella(fr, x, y, 20 * math.sin(math.pi * min(1, (t - 30.55) / 0.28)))
    if idd == "c3":
        Y.alex_rema(fr, PA.PROF, t, cam, i)
        if t >= DISPLAY_Y:
            display(fr, t, DISPLAY_Y, "= IO GUIDO", "TU REMI")


DISPLAY_Y = 32.75                                             # "Cambia solo chi rema"


# ---------------- il collega modello
def s_8a(t):                                                  # alba: è già lì. Notte: è ancora lì
    return None, [("collega", (-1.75, 0.03 + batte(t), -2.95), False, 0, {"lid": 0.0})]


def s_8an(t):
    return None, [("collega", (-1.75, 0.03 + batte(t), -2.95), False, 0, {"lid": 0.55})]


def cam_8a(idd, t, q):
    c = SB.S["8a"]["cam"]
    return cam_mix(c, dict(c, eye=[-1.25, 1.52, 0.7]), ease((t - 62.7) / 2.9))


def s_8b(t):                                                  # Alex esce, il collega gli parla dietro
    x = -0.95 + 0.84 * (t - 67.87)
    return (dict(p=(x, 0, 0.8), vista="profilo", expr="sicuro", passo=(t - 67.87) % 1.0),
            [("collega", (0.55, 0.02 + 0.03 * abs(math.sin(9 * t)) * bool(talk("8b", t)), -0.95), True, talk("8b", t)), ("figlio", (1.55, 0.0, -3.05), False, 0, {"lid": 1.0})])


def s_8c(t):                                                  # Alex si ferma, si gira a guardarlo e glielo chiede
    e = dict(FACCE["sicuro"], look=(-0.8, -0.1), lid=0.1) if t < 73.45 else dict(FACCE["sicuro"], look=(-0.6, 0.0)) if t < 74.35 else "sicuro"
    u = min((t - 73.0) / 0.2, (74.45 - t) / 0.15)
    return (dict(p=(0.4, 0, 0.62), expr=e, op={"talk": min(2, talk("8c", t))}, br=(braccio(M.RIPOSO, M.FIANCO, u), M.RIPOSO)),
            [("collega", (-0.6, 0.02 * math.sin(2 * math.pi * t), 0.42), t < 73.45, 0, {"lid": 0.0})])


def cam_8c(idd, t, q):
    if idd == "8d":
        return cam_mix(C((0.0, 1.55, 1.75), (0.0, 1.36, -2.0), 24), C((0.0, 1.55, 1.5), (0.0, 1.37, -2.0), 24), ease(q))
    return cam_mix(C((0.0, 1.55, 4.1), (-0.02, 1.38, -0.8), 25), C((0.02, 1.55, 3.85), (0.0, 1.4, -0.8), 25), ease(q))


ROTTA = 75.75                                                 # la penna, dopo trent'anni, si spezza


def s_8d(t):
    su = 0.08 * out((t - 74.72) / 0.18)
    return None, [("collega", (-0.12, su, -0.95), t >= ROTTA + 0.32, talk("8d", t) or (1 if ROTTA <= t < ROTTA + 0.32 else 0), {"lid": 0.0})]


def penna(fr, x, y, k, u):
    """La penna aziendale, fierissima. u > 0: si è spezzata, i due pezzi cadono."""
    yy, xx = np.mgrid[0:H, 0:W]
    for lato in (-1, 1):
        a = 0.42 + (lato * 2.6 * u if u > 0 else 0)
        cx, cy = x + (lato * 34 * u if u > 0 else 0), y + (520 * u * u - 90 * u if u > 0 else 0)
        X, Z = ((xx - cx) * math.cos(a) + (yy - cy) * math.sin(a)) / k, (-(xx - cx) * math.sin(a) + (yy - cy) * math.cos(a)) / k
        meta = (Z >= -0.01) if lato > 0 else (Z < 0.01)
        def m(c, col):
            fr[c & meta] = col
        punta = (Z > 24) & (Z < 34) & (np.abs(X) < 4.6 * (34 - Z) / 10 + 0.4)
        m(((np.abs(X) < 6.2) & (np.abs(Z) < 27.5)) | (Z >= 23) & (Z < 36) & (np.abs(X) < 4.6 * (36 - Z) / 10 + 1.6), (26, 12, 20))
        m((np.abs(X) < 4.6) & (np.abs(Z) < 26), (46, 96, 190))
        m((X > -3.2) & (X < -1.4) & (np.abs(Z) < 25), (124, 176, 240))
        m((np.abs(X) < 4.6) & (np.abs(Z + 2) < 2), ORO)
        m(punta, ORO)
        m((np.abs(X) < 3) & (Z > -30) & (Z < -26), ORO)
        m((X > 3.4) & (X < 6.4) & (Z > -25) & (Z < -8), ORO)


ORO = (255, 208, 84)


def sopra_8(fr, idd, t, cam, i):
    if idd in ("8a", "8an"):
        P4.sopra(fr, "8a", 63.95 + (t - 62.7) * 0.02 + 0.3 * min(1, (t - 62.7) / 0.3), cam, i)          # aureola da santo del lavoro
    if idd == "8b2":
        P4.sopra(fr, "8b2", t, cam, i)
    if idd == "8d" and t >= 74.72:
        x, y, pxm = proietta(cam, (0.42, 1.36, -0.95))
        y += 60 * (1 - out((t - 74.72) / 0.2))
        u = max(0.0, t - ROTTA)
        trema = math.sin(60 * t) * 1.5 if ROTTA - 0.18 < t < ROTTA else 0
        penna(fr, x + trema, y, 1.9, u)
        if 74.95 <= t < 75.5:
            stella(fr, x + 14, y - 40, 24 * math.sin(math.pi * (t - 74.95) / 0.55))
        if 0 < u < 0.25:
            puff(fr, x, y, u / 0.25)


# ---------------- le dimissioni: la nuvoletta col panettone passa ad Alex, che ora lo dice
FACCE = {**B.EXPR, **AL.EXPR_ALEX}
MUFFA = 77.95                                                 # "Scaduto."


def s_9c(t):
    u = (t - 77.12) / 0.2
    return dict(p=(0.24, 0, 2.3), expr="ma che fai" if t < MUFFA else STANCO if t < 78.5 else "capisci", br=(braccio(M.RIPOSO, M.FIANCO, u), braccio(M.RIPOSO, M.FIANCO, u)), op={"talk": min(2, talk("9c", t))}), []


def sopra_9(fr, idd, t, cam, i):
    if idd != "9c" or t < 77.2:
        return
    cx, cy, u = 252, 150, out((t - 77.2) / 0.2)
    P4.nuvola(fr, cx, cy, u, t)
    if u <= 0.3:
        return
    yy, xx = np.mgrid[0:H, 0:W]
    m = np.zeros((H, W), bool)
    for dx, dy, rx, ry in ((0, 0, 62, 42), (-48, 10, 30, 27), (50, 8, 32, 28), (-24, -26, 34, 26), (28, -26, 36, 26), (0, 28, 48, 24)):
        m |= ((xx - cx - dx * u) / (rx * u - 5)) ** 2 + ((yy - cy - dy * u) / (ry * u - 5)) ** 2 <= 1
    fr[m] = (255, 250, 236)
    P5.panettone(fr, cx, cy - 2, 1.45 * u)
    if t >= MUFFA:                                            # muffa verde, puzza e mosche
        v = out((t - MUFFA) / 0.25)
        for a, b, r in ((-22, -16, 11), (14, -20, 8), (20, 8, 9), (-12, 14, 8), (2, -4, 6)):
            d = np.hypot(xx - cx - a, yy - cy - b) + 1.5 * np.sin(xx * 1.7 + yy)
            fr[d < r * v] = (86, 138, 62)
            fr[d < (r - 4) * v] = (150, 196, 96)
        for j in range(3):
            g = 5.5 * t + 2.1 * j
            X, Z = int(cx + 46 * math.cos(g)), int(cy - 14 + 24 * math.sin(1.7 * g + j))
            fr[Z:Z + 4, X:X + 5] = (26, 12, 20)
            fr[Z - 3:Z, X + (0 if int(t * 20 + j) % 2 else 2):X + (2 if int(t * 20 + j) % 2 else 5)] = (150, 170, 190)
    for r, x, y in ((7, 206, 214), (4, 194, 232)):
        d = np.hypot(xx - x, yy - y)
        fr[d <= r + 2] = (34, 24, 40)
        fr[d <= r] = (255, 250, 236)


def s_10b(t):
    A, N = P5.scena("10b", t)
    return A, [n for n in N if t >= 85.5]


# ---------------- frase finale, prima metà: "non pagare gli straordinari è normale" (tempi 100-103 s)
def s_f1(t):                                                  # sera, tutti annuiscono insieme; Alex guarda noi
    cenno = 0.075 * abs(math.sin(math.pi * 2 * (t - 101.9))) if 101.9 <= t < 102.95 else 0.0
    guarda = t >= 102.2
    A = dict(p=(0, -0.1 + (0 if guarda else batte(t)), -0.75), expr=dict(STANCO, look=(0, 0), brow_r=6) if guarda else STANCO)
    return A, [("collega", (-1.0, 0.16 - cenno, -1.6), False, 0, {"lid": 1.0 if cenno > 0.055 else 0.15}), ("figlio", (1.6, 0.12 - cenno, -2.5), False, 0, {"lid": 1.0 if cenno > 0.055 else 0.0}),
               ("capo2", (0.84, 0.16 - cenno, -1.6), False, 0, {"lid": 1.0 if cenno > 0.055 else 0.1})]


def cam_f1(idd, t, q):
    return cam_mix(C((0.0, 1.66, 3.9), (0.02, 1.42, -2.0), 22), C((0.0, 1.6, 3.3), (0.02, 1.4, -2.0), 22), ease(q))


def manifesto(fr, t):
    """f2: sopra il saluto delle 17:00 sbatte il manifesto. t = tempo di 1a3."""
    if t >= POSTER:
        P4.POSTER = 66.45
        P4.ricercato(fr, 66.45 + (t - POSTER) * 1.3)
    return fr


from tools.azienda.parte2 import TEL as P2_TEL  # noqa: E402


# ================================================================ cosa cambia in ogni inquadratura "nuova"
def valori_3b(idd):
    return {"pila": lambda t: 9 if t < PILA - 0.16 else 1.5 * (1 - ((t - PILA + 0.16) / 0.16) ** 2) if t < PILA else 0.05 * abs(math.sin(math.pi * (t - PILA) / 0.12)) * (t < PILA + 0.12)}


def sopra_3b(fr, idd, t, cam, i):
    if PILA <= t < PILA + 0.25:
        x, y, _ = proietta(cam, (0.31, 0.82, 0.3))
        for s in (-1, 1):
            puff(fr, x + s * 46, y, (t - PILA) / 0.25)


def sopra_3b2(fr, idd, t, cam, i):
    from characters import npc_base as NB
    sx, sy, pxm = proietta(cam, s_3b2(t)[1][0][1])
    k = NPC_M * pxm
    if t < OGGI:
        m = NB.oval(NB.Fig(W, H), sx, sy - 45.5 * k, 2.6 * k, 2.0 * k)
        rosso = fr[m].astype(np.float32) * 0.35 + np.array([226, 60, 44]) * 0.65
        fr[:] = pellicola(fr, i)
        fr[m] = rosso.astype(np.uint8)
        if 24.0 < t < 25.3:
            goccia(fr, sx, sy - 43 * k + 10 * ease((t - 24.0) / 1.2))
        if 25.4 <= t < 25.75:
            puff(fr, sx, sy - 38 * k + 26, (t - 25.4) / 0.35)


def cam_3b2(idd, t, q):
    a, b = C((0.0, 1.55, 0.55), (0.0, 1.34, -2.0), 27), C((0.0, 1.52, 0.3), (0.0, 1.36, -2.0), 27)
    return cam_mix(a, b, ease((t - 23.6) / 2.6)) if t < OGGI else C((0.16, 1.55, 0.5), (0.05, 1.36, -2.0), 27)


NOTTE = dict(ora=1420, sky="notte", luce="notte", extra={"pianta": 0.0})
NUOVE = {                                                     # nome -> cosa sostituire (il resto viene dalla parte d'origine)
    "2b": dict(scena=s_2b), "3a": dict(scena=s_3a), "3a2": dict(scena=s_3a), "3b": dict(scena=s_3b, valori=valori_3b, sopra=sopra_3b), "3b2": dict(scena=s_3b2, sopra=sopra_3b2, camera=cam_3b2),
    "4c": dict(scena=s_4c), "4d": dict(scena=s_4d),
    **{n: dict(scena=s_y(i), camera=cam_y, sopra=sopra_y, mondo=Y.MONDO["c1"]) for n, i in (("y1", "c1"), ("y2", "c2"), ("y3", "d1"), ("y4", "d2"), ("y5", "d3"), ("y6", "d4"), ("y7", "c3"))},
    "8a": dict(scena=s_8a, camera=cam_8a, sopra=sopra_8), "8an": dict(scena=s_8an, camera=cam_8a, sopra=sopra_8, mondo=NOTTE), "8b": dict(scena=s_8b, sopra=sopra_8, camera=lambda idd, t, q: SB.S["8b"]["cam"]), "8b2": dict(sopra=sopra_8),
    "8c": dict(scena=s_8c, camera=cam_8c, sopra=sopra_8, mondo=dict(ora=1021)), "8d": dict(scena=s_8d, camera=cam_8c, sopra=sopra_8, mondo=dict(ora=1021)),
    "9b": dict(sopra=sopra_9), "9c": dict(scena=s_9c, sopra=sopra_9), "10b": dict(scena=s_10b),
    "f1": dict(scena=s_f1, camera=cam_f1, sopra=lambda *a: None, mondo=dict(ora=1275, sky="notte", luce="notte", extra={"carte": 0.2})),
}
# titoli: quelli della parte d'origine, tagliati sull'inquadratura; qui i cambi (tempi della parte d'origine)
TITOLI = {"3b": [(20.6, 22.35, "39 GRADI", "gold", 2, 108), (22.45, 23.4, "+39%", "gold", 3, 104)], "3b2": [(23.72, 26.3, "1987", "cream", 3, 104), (OGGI, 27.6, "OGGI", "gold", 3, 104)], "3c": [],
          "4c": [(39.5, 41.4, "IL FIGLIO", "gold", 2, 104), (39.65, 41.4, "DEL CAPO", "cream", 2, 138)], "4d": [], "8an": [(64.25, 65.6, "23:40", "gold", 3, 104)], "8b": [], "8b2": [], "8c": [], "8d": [],
          "9a": [], "10a": [], "10a2": [(84.05, 84.9, "12 EURO", "gold", 3, 104)], "10b": [], "f1": [(100.35, 103.0, "+ 4 ORE", "cream", 2, 104), (100.85, 103.0, "0 EURO", "gold", 2, 138)], "f2": []}
TITOLI.update({n: [] for n in ("y1", "y2", "y3", "y4", "y5", "y6", "y7")})
SUB_Y = {"y7": 512}                                                    # altezza dei sottotitoli, dove serve diversa


def effetti(S, X):
    """nome -> effetti (tempi della parte d'origine) al posto di quelli originali."""
    sf = S.sfx
    y = {"y1": [(22.0, sf("scratch"), 0.6), (22.02, sf("dundun"), 0.5)], "y2": [(APRE, sf("whoosh", 5), 0.8), (CAPP, sf("pop"), 1.0), (25.15, sf("sparkle"), 0.5), (25.8, sf("clink"), 0.7), (24.9, X.onda(1.9), 0.3)],
         "y3": [(26.35, X.onda(1.6), 0.3), (26.62, sf("splash", 1), 0.5), (27.12, sf("splash", 2), 0.5)], "y4": [(27.75, sf("clink"), 0.5)], "y5": [(29.12, sf("splash", 3), 0.5)], "y6": [(30.55, sf("sparkle"), 0.8)],
         "y7": [(30.9, X.onda(1.9), 0.3), (32.4, X.onda(1.9), 0.3), (DISPLAY_Y, sf("swish"), 0.6), (DISPLAY_Y + 0.3, sf("ping"), 0.6), (33.75, sf("tapestop"), 0.5), (34.1, sf("horn"), 0.5)]
         + [(31.12 + 0.5 * j, sf("splash", j), 0.5) for j in range(5)]}
    return {**y, "1a": [(0.5, X.campanella(), 1.0), (0.5, sf("click"), 0.7), (1.15, sf("whoosh", 2), 0.35)], "1a3": [(3.22, X.allarme(1.7), 0.35), (3.22, sf("pop"), 0.5)],
            "2b": [(14.02, X.motore(1.25), 0.9), (15.1, X.tonfo(8, 500), 1.6), (14.2, sf("pop"), 0.5), (16.25, sf("sadviolin"), 0.25)],
            "3a": [(16.45 + 0.09 * j, sf("ping"), 0.35) for j in range(5)] + [(17.0, sf("click"), 0.8)], "3a2": [(18.45, sf("sparkle"), 0.4), (19.42, sf("dundun"), 0.4)],
            "3b": [(PILA - 0.2, sf("whoosh", 4), 0.7), (PILA, X.tonfo(3, 700), 1.5), (PILA, sf("boom"), 0.5), (PILA + 0.1, sf("ping"), 0.6)],
            "3b2": [(23.6, sf("click"), 0.8), (25.4, X.starnuto(), 1.0), (OGGI, sf("scratch"), 0.7)], "4c": [(40.15, sf("sparkle"), 0.8)], "4d": [(15.2, sf("ping"), 0.6)],
            "8a": [(62.75, sf("pop"), 0.4), (63.0, sf("choir"), 0.4)], "8an": [(64.2, sf("whoosh", 8), 0.6), (64.25, sf("pop"), 0.4)], "8b": [(67.95 + 0.5 * j, X.tonfo(40 + j, 350), 0.7) for j in range(3)], "8b2": [],
            "8c": [(72.02, sf("scratch"), 0.6)], "8d": [(74.72, sf("pop"), 0.6), (74.9, sf("choir"), 0.6), (74.95, sf("sparkle"), 0.8), (ROTTA, sf("click"), 1.3), (ROTTA + 0.45, sf("clink"), 0.7), (ROTTA + 0.1, sf("sadviolin"), 0.35)],
            "9b": [(74.62, sf("sadviolin"), 0.5)], "9c": [(77.2, sf("pop"), 0.7), (77.35, sf("ping"), 0.5), (MUFFA, sf("dundun"), 0.4)],
            "f1": [(100.35, sf("pop"), 0.5), (100.85, sf("ping"), 0.6)] + [(102.12 + 0.5 * j, X.tonfo(60 + j, 420), 0.7) for j in range(2)],
            "f2": [(3.22, X.campanella(), 0.8), (3.25, X.allarme(1.1), 0.35), (POSTER, X.tonfo(9, 700), 1.6), (POSTER, sf("boom"), 0.7)]}


# musica: (inquadratura, livello) dal suo inizio, arrotondato al battito
PLAN = [("1a", 0), ("1a2", 1), ("1c", 3), ("2a", 1), ("2a3", 2), ("2b", 3), ("3a", 1), ("3b", 2), ("3b2", 4), ("3c", 3), ("4a1", 2), ("4a3", 1), ("4c", 3), ("5b", 1), ("5b2", 5), ("6a", 2), ("6b", 1), ("7a", 1), ("7a2", 3),
        ("y1", 1), ("y2", 6), ("y3", 3), ("y7", 2), ("8a", 1), ("8b", 2), ("8c", 1), ("8d", 3), ("9a", 0), ("9c2", 1), ("10a", 6), ("10b", 2), ("f1", 5), ("f2", 1), ("10c", 0)]
