"""PARTE 3 (41,0 - 57,3 s): la famiglia e il traduttore del capo."""
import math

import numpy as np

from characters import lupo_mani as M
from engine.gfx import arcade_font as AF
from tools import storyboard_azienda as SB
from tools.proof_azienda import C, H, STANCO, W, batte, braccio, cam_mix, ease, out, proietta, stella, talk

INIZIO, FINE = 41.0, 57.3
INQ = [("5a", 41.0, 43.5), ("5b", 43.5, 45.15), ("5b2", 45.15, 47.5), ("6a", 47.5, 50.6), ("6b", 50.6, 52.6), ("6c", 52.6, 54.95), ("6d", 54.95, 57.3)]
_DIR = dict(extra={"direzione": True}, ora=600)
_NOTTE = dict(ora=1275, sky="notte", luce="notte")
MONDO = {"5a": dict(ora=1015), "5b": dict(_NOTTE, auto={"x": -2.4, "z": -9.6, "ry": 0.42}, extra={"carte": 0.9}), "5b2": dict(_NOTTE, extra={"carte": 1.0}),
         "6a": _DIR, "6b": _DIR, "6c": _DIR, "6d": _DIR}
SUB = [(41.65, 43.5, "Ragazzi, qui siamo una *famiglia*!"), (43.6, 45.15, "E in *famiglia* ci si aiuta."), (45.15, 47.5, "Soprattutto con gli *straordinari non pagati*."),
       (48.2, 50.6, "Per capire il capo, serve un *traduttore*."), (50.7, 52.6, "Ti devi *fare le ossa*."), (52.7, 54.95, "L'aumento? Vediamo *più avanti*."), (55.05, 57.3, "Siamo tutti sulla *stessa barca*.")]
TITOLI = [(43.7, 45.15, "21:15", "gold", 3, 104), (45.6, 47.5, "+ 4 ORE", "cream", 2, 104), (46.15, 47.5, "0 EURO", "gold", 2, 138), (49.3, 50.6, "TRADUTTORE", "gold", 2, 108)]
KICK_DB, KICK_CODA = -4, 5                                    # cassa continua: polso a 120 BPM
PLAN = [(41.0, 3), (43.5, 1), (45.0, 5), (47.5, 2), (50.6, 1), (56.0, 3)]
FOTO = 43.1                                                   # scatta il flash
VERITA = {"6b": (51.4, 52.6, "TI PAGHERÒ", "POCO"), "6c": (53.6, 54.95, "NON", "SUCCEDERÀ"), "6d": (55.95, 57.3, "IO HO", "LO YACHT")}


def gadget(F, x, y, k):
    """Il traduttore: scatoletta con antenna, schermo verde e due pulsanti (nessuna scritta)."""
    def r(cx, cy, w, h, col):
        m = (np.abs(F.X - x - cx * k) <= w * k) & (np.abs(F.Y - y + cy * k) <= h * k)
        F.rgb[m] = col
        F.alpha[m] = True
    r(9, 31, 1.0, 9, (40, 34, 40))
    r(9, 41, 2.2, 2.2, (232, 67, 44))
    r(1, 10, 12.5, 14.5, (34, 24, 28))
    r(1, 10, 11.3, 13.3, (224, 168, 28))
    r(1, 14.5, 8.8, 6.4, (20, 44, 34))
    for j, w in enumerate((6, 3.5, 5)):
        r(1 - 6.5 + w, 18 - 3.4 * j, w, 0.8, (120, 232, 130))
    r(-4, 2.5, 2.4, 2.0, (196, 44, 34))
    r(5, 2.5, 2.4, 2.0, (58, 138, 74))


MOSTRA = M.Arm(34, -108, "presa", f2=0.9, front=True, prop=gadget)


def camera(idd, t, q):
    if idd == "5a":
        c = SB.S["5a"]["cam"]
        if t >= FOTO:                                         # la foto è scattata più da lontano: ci stanno tutti
            return dict(c, eye=[0.1, 1.55, 4.9], mm=16.5)
        return cam_mix(dict(c, eye=[0.1, 1.6, 5.15]), dict(c, eye=[0.1, 1.55, 4.75]), ease((min(t, FOTO) - 41.0) / 2.1))
    if idd == "5b":
        return cam_mix(C((-0.45, 1.75, 0.0), (-1.3, 1.5, -4.4), 21), C((-0.55, 1.75, -0.2), (-1.36, 1.5, -4.4), 21), ease(q))
    if idd == "5b2":
        return cam_mix(C((0.0, 1.68, 3.7), (0.05, 1.4, -2.0), 22), C((0.0, 1.62, 2.9), (0.03, 1.36, -2.0), 22), ease(q))
    if idd == "6a":
        return cam_mix(C((0.0, 1.55, -0.95), (0.0, 1.42, 2.3), 23), C((0.0, 1.55, -0.75), (0.0, 1.44, 2.3), 23), ease(q))
    if idd == "6b":
        return cam_mix(SB.CAPO_PP, dict(SB.CAPO_PP, eye=[0.0, 1.55, 0.15]), ease(q))
    if idd == "6c":
        c = SB.S["6c"]["cam"]
        return cam_mix(dict(c, eye=[0.55, 1.45, 0.2]), c, ease(q))
    a, b = C((0.35, 1.55, 0.75), (0.2, 1.22, -2.0), 26), C((0.66, 1.5, 0.75), (0.5, 1.12, -2.0), 28)
    return cam_mix(a, b, ease((t - 55.9) / 0.8))


def _suv(t):
    d = 7.5 * max(0.0, (t - 43.75) / 1.4) ** 2
    return [-2.4 - 0.408 * d, -9.6 - 0.913 * d, 0.42, 0.03 if 43.75 < t < 44.2 else 0.0]


def valori(idd):
    if idd == "5b":
        return {"auto": _suv}
    if idd == "5b2":                                          # si spengono i neon: resta solo il monitor
        return {"neon": lambda t: 1.0 if t < 45.4 else 0.35 if t < 45.5 else 0.0, "schermo": lambda t: 0.0 if t < 45.4 else 1.0, "ora": lambda t: 1275 + 140 * ease((t - 45.5) / 1.6)}
    if idd == "6d":
        return {"barca": lambda t: 0.16 * math.sin(2 * math.pi * (t - 54.95) / 1.2)}
    return {}


def luce(idd, t):
    return 1.0 if idd != "5b2" or t < 45.4 else 0.5


def tempo(idd, t):
    return min(t, FOTO) if idd == "5a" else t                 # dopo lo scatto tutti fermi: è la fotografia


def scena(idd, t):
    A, N = None, []
    if idd == "5a":                                           # si infilano nella foto uno dopo l'altro e lo schiacciano
        st = sum(math.exp(-(t - a) * 9) * s for a, s in ((41.35, 1), (41.6, -1), (41.85, -1)) if t > a) * 0.07
        A = dict(p=(-0.25 + st, 0, 1.0), expr="sicuro" if t < 41.35 else "ma che fai" if t < 42.0 else STANCO)
        N = [("collega", (-3.0 + 1.94 * out((t - 41.1) / 0.3), 0, 0.75), False, 0), ("figlio", (3.0 - 1.88 * out((t - 41.35) / 0.3), 0, 0.55), False, 0),
             ("capo", (3.0 - 2.5 * out((t - 41.6) / 0.3), 0, 0.8), False, talk("5a", t))]
    elif idd == "5b":
        A = dict(p=(-0.62, 0, -2.95), vista="34dietro", expr="sicuro")
    elif idd == "5b2":                                        # scrive, scrive... e crolla
        g = ease((t - 46.7) / 0.35)
        A = dict(p=(0, -0.1 - 0.1 * g + batte(t) * (1 - g), -0.75), expr=STANCO if t < 46.75 else dict(STANCO, eyes="closed"))
    elif idd == "6a":
        u = (t - 48.3) / 0.25
        e = "sicuro" if t < 48.3 else "capisci" if t < 49.7 else "sorriso vero"
        A = dict(p=(0.12, 0, 2.3), expr=e, br=(M.RIPOSO, braccio(M.RIPOSO, MOSTRA, u)))
    elif idd == "6b":
        N = [("capo", (0, 0.2 + 0.02 * math.sin(2 * math.pi * t), -2.2), False, talk("6b", t))]
    elif idd == "6c":                                         # "vediamo più avanti": e sparisce sotto la scrivania
        N = [("capo", (0, 0.2 - 0.62 * ease((t - 54.4) / 0.4), -2.2), False, talk("6c", t))]
    elif idd == "6d":
        N = [("capo", (0, 0.2, -2.2), False, talk("6d", t), {"lid": 0.35 if t > 56.1 else 0})]
    return A, N


def polaroid(fr):
    x0, x1, y0, y1 = 20, 340, 84, 520
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = True
    d = np.zeros((H, W), bool)
    d[y0 + 14:y1 - 62, x0 + 14:x1 - 14] = True
    fr[~m] = (fr[~m] * 0.3).astype(np.uint8)
    fr[m & ~d] = (250, 242, 222)
    fr[y1 - 3:y1, x0:x1] = (196, 176, 146)
    fr[y0:y1, x1 - 3:x1] = (214, 196, 166)


def display(fr, t, a, uno, due):
    """Lo schermo del traduttore: scende dall'alto, la verità si scrive lettera per lettera."""
    y = int(82 - 130 * (1 - out((t - a) / 0.15)))
    def r(x0, y0, x1, y1, c):
        fr[max(0, y0):max(0, y1), x0:x1] = c
    r(28, y, 332, y + 100, (34, 24, 28))
    r(31, y + 3, 329, y + 97, (224, 168, 28))
    r(38, y + 10, 322, y + 90, (16, 38, 30))
    if y >= 0:
        fr[y + 10:y + 90:4, 38:322] = (22, 50, 38)
    c = (88, 224, 112) if int(t * 4) % 2 else (40, 96, 56)
    r(300, y + 16, 310, y + 22, c)
    n = int((t - a - 0.08) * 60)
    if n > 0:
        AF.draw(fr, 180, y + 14, uno[:n], "cream", 1, "center")
    if n > len(uno):
        AF.draw(fr, 180, y + 36, due[:n - len(uno)], "gold", 2, "center")


def sopra(fr, idd, t, cam, i):
    if idd == "5a":
        if t >= FOTO:
            polaroid(fr)
            AF.draw(fr, 168, 468, "FAMIGLIA", "gold", 2, "center")            # scritta sul bordo bianco della foto
            SB.cuore(fr, 180 + AF.render("FAMIGLIA", "gold", 2).width // 2 - 2, 480, 3)
            u = max(0.0, 1 - (t - FOTO) / 0.22)
            fr[:] = (fr + (255 - fr.astype(np.float32)) * u).astype(np.uint8)
        elif t >= 42.35:
            y = int(108 - 36 * (1 - out((t - 42.35) / 0.17)))
            AF.draw(fr, 168, y, "FAMIGLIA", "gold", 2, "center")
            SB.cuore(fr, 180 + AF.render("FAMIGLIA", "gold", 2).width // 2 - 6, y + 10 - (2 if int(t * 4) % 2 else 0), 3)
    if idd == "5b2" and t >= 46.85:                           # ronf
        x, y, _ = proietta(cam, (0.36, 1.45, -0.75))
        for j in range(3):
            u = t - 46.85 - 0.2 * j
            if u > 0:
                AF.draw(fr, int(x + 14 * j + 5 * math.sin(u * 5)), int(y - 18 * j - 26 * u), "Z", "cream", 1 + (j == 2), "center")
    if idd == "6a" and t >= 48.6:                             # onde radio dall'antenna
        x, y, pxm = proietta(cam, (0.12, 0, 2.3))
        for j in range(2):
            u = ((t - 48.6) * 1.2 + j / 2) % 1
            yy, xx = np.mgrid[0:H, 0:W]
            ax, ay = _antenna(cam)
            d = np.hypot(xx - ax, yy - ay)
            fr[(np.abs(d - 6 - 22 * u) < 0.9) & (np.abs(xx - ax) > np.abs(yy - ay))] = (255, 224, 104)
    if idd in VERITA:
        a, b, uno, due = VERITA[idd]
        if a - 0.4 <= t < a:                                  # la riga verde che legge il capo
            y = int(230 + 250 * (t - a + 0.4) / 0.4)
            fr[y:y + 3] = (120, 232, 130)
            fr[y - 14:y:2] = (fr[y - 14:y:2] * 0.6 + np.array([88, 224, 112]) * 0.4).astype(np.uint8)
        if t >= a:
            display(fr, t, a, uno, due)
    if idd == "6d" and 56.4 <= t < 57.0:
        x, y, _ = proietta(cam, (0.95, 1.18, -1.3))
        stella(fr, x, y, 16 * math.sin(math.pi * (t - 56.4) / 0.6))


def _antenna(cam):
    from tools.proof_azienda import ALTEZZA_M, PX_K1
    x, y, pxm = proietta(cam, (0.12, 0, 2.3))
    k = ALTEZZA_M * pxm / PX_K1
    return x + ANT[0] * k, y - ANT[1] * k


ANT = (52, 118)


def effetti(S, X):
    f = [(41.1, S.sfx("whoosh", 1), 0.6), (41.35, S.sfx("whoosh", 2), 0.6), (41.6, S.sfx("whoosh", 3), 0.7), (42.35, S.sfx("pop"), 0.5), (FOTO, S.sfx("click"), 1.4), (FOTO + 0.03, S.sfx("swish"), 0.9),
         (43.75, X.motore(1.4)[::-1].copy(), 0.7), (45.4, S.sfx("click"), 1.0), (45.6, S.sfx("pop"), 0.4), (46.45, S.sfx("sadviolin"), 0.6), (48.3, S.sfx("swish"), 0.5), (48.6, S.sfx("ping"), 0.6),
         (49.7, S.sfx("sparkle"), 0.6), (54.4, S.sfx("whoosh", 6), 0.6), (56.4, S.sfx("sparkle"), 0.6)]
    for a, *_ in VERITA.values():
        f += [(a - 0.4, S.sfx("riser"), 0.35), (a, S.sfx("ping"), 1.0), (a + 0.12, S.sfx("ping"), 0.8)]
    return f
