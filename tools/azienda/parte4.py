"""PARTE 4 (57,3 - 72,7 s): le ferie ad agosto e il collega modello."""
import math

import numpy as np

from characters import alex as AL
from characters import alex_anim as AA
from characters import lupo_mani as M
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from tools import storyboard_azienda as SB
from tools.proof_azienda import C, H, NPC_M, STANCO, W, batte, braccio, cam_mix, ease, out, proietta, puff, stella, talk

INIZIO, FINE = 57.3, 72.7
INQ = [("7a", 57.3, 58.75), ("7a2", 58.75, 60.3), ("7b", 60.3, 61.95), ("7b2", 61.95, 62.7), ("8a", 62.7, 65.1), ("8a2", 65.1, 67.85), ("8b", 67.85, 70.35), ("8b2", 70.35, 71.95), ("8b3", 71.95, 72.7)]
_DIR = dict(extra={"direzione": True}, ora=660)
MONDO = {"7a": _DIR, "7a2": _DIR, "7b": _DIR, "7b2": _DIR, "8a": dict(ora=440, sky="alba", extra={"pianta": 0.0}), "8a2": dict(ora=1020), "8b": dict(ora=1020), "8b2": dict(ora=1021), "8b3": dict(ora=1021)}
SUB = [(58.15, 60.3, "Vorrei una settimana di *ferie* ad agosto."), (60.35, 61.3, "*Ad agosto*?"), (61.3, 62.7, "Proprio quando c'è *da lavorare*?"), (63.25, 65.1, "E poi c'è il *collega modello*."),
       (65.1, 67.85, "Per lui, chi esce puntuale è un *traditore* della patria."), (68.0, 70.35, "Trentacinque anni, mai un giorno di *malattia*!"), (70.45, 72.7, "I giovani non hanno più *voglia di lavorare*.")]
TITOLI = [(60.6, 61.95, "AGOSTO?!", "gold", 2, 108), (62.85, 65.1, "07:20", "gold", 3, 104), (68.2, 70.2, "TRADITORE!", "gold", 2, 108)]
KICK_DB, KICK_CODA = -4, 5                                    # cassa continua: polso a 120 BPM
PLAN = [(57.3, 1), (58.75, 3), (60.3, 1), (62.7, 2), (66.4, 1), (67.85, 3), (71.95, 1)]
POSTER = 66.45


def camera(idd, t, q):
    if idd == "7a":
        return cam_mix(dict(SB.DIREZ, eye=[0.35, 1.75, 4.5]), SB.DIREZ, ease(q))
    if idd == "7a2":
        return cam_mix(C((0.0, 1.55, -0.95), (0.0, 1.55, 2.3), 23), C((0.0, 1.55, -0.78), (0.0, 1.56, 2.3), 23), ease(q))
    if idd == "7b":
        return cam_mix(SB.DIREZ, C((0.12, 1.6, 0.9), (0.05, 1.5, -2.3), 27), ease((t - 60.45) / 0.22))
    if idd == "7b2":                                          # anche il fondatore, dal quadro
        return cam_mix(C((0.35, 1.9, -2.35), (0.35, 1.94, -4.4), 24), C((0.35, 1.93, -2.75), (0.35, 1.98, -4.4), 27), ease((t - 61.95) / 0.3))
    if idd == "8a":
        c = SB.S["8a"]["cam"]
        return cam_mix(c, dict(c, eye=[-1.25, 1.52, 0.7]), ease(q))
    if idd == "8a2":
        return cam_mix(C((-1.2, 1.5, -0.35), (-1.72, 1.28, -3.0), 27), C((-1.25, 1.5, -0.5), (-1.72, 1.3, -3.0), 29), ease((t - 65.55) / 0.25))
    if idd == "8b":
        return cam_mix(SB.S["8b"]["cam"], C((0.5, 1.6, 4.6), (0.5, 1.4, -2.0), 24), ease(q))
    if idd == "8b2":
        return cam_mix(C((0.72, 1.6, 1.75), (0.5, 1.4, -2.0), 23), C((0.72, 1.6, 1.5), (0.52, 1.4, -2.0), 23), q)
    return cam_mix(C((0.1, 1.55, 3.5), (0.05, 1.42, -0.8), 25), C((0.08, 1.55, 3.0), (0.05, 1.44, -0.8), 25), ease(q))


def valori(idd):
    return {}


def luce(idd, t):
    return 1.0


def scena(idd, t):
    A, N = None, []
    if idd == "7a":                                           # entra a passi incerti
        u = ease((t - 57.3) / 0.7)
        A = dict(p=(-1.0 + 0.38 * u, 0.02 * abs(math.sin(math.pi * 3 * (t - 57.3))) * (u < 1), 0.6 - 0.25 * u), vista="34dietro", expr="sicuro", op={"talk": min(2, talk("7a", t))})
        N = [("capo", (0.05, 0.25, -2.2), t > 58.2, 0)]
    elif idd == "7a2":                                        # sogna: la spiaggia nella nuvoletta
        u = min((t - 58.9) / 0.2, (60.2 - t) / 0.15)
        A = dict(p=(0.32, 0, 2.3), expr="sorriso vero" if t > 59.3 else "capisci", op={"talk": min(2, talk("7a", t))}, br=(braccio(M.RIPOSO, M.Arm(48, -122, "palmo", front=True), u), M.RIPOSO))
    elif idd == "7b":
        A = dict(p=(-0.62, 0, 0.35), vista="34dietro", expr="sicuro")
        N = [("capo", (0.05, 0.25 + 0.16 * out((t - 60.42) / 0.18) + (0.01 * (int(t * 15) % 2) if talk("7b", t) else 0), -2.2), t >= 60.42, talk("7b", t))]
    elif idd == "8a":
        N = [("collega", (-1.75, 0.03 * ease((t - 63.8) / 0.3), -2.95), False, 0)]
    elif idd == "8a2":
        s = t >= 65.55
        N = [("collega", (-1.75, 0.06 + (0.07 * out((t - 65.55) / 0.2) if s else batte(t)), -2.95), s, 0)]
    elif idd == "8b":                                         # Alex esce puntuale, il collega gli urla dietro
        x = -1.05 + 2.1 * (t - 67.85) / 2.5
        A = dict(p=(x, 0, 0.8), vista="profilo", expr="sicuro", passo=(t - 67.85) % 1.0)
        N = [("collega", (-0.1, 0.02 + 0.07 * abs(math.sin(math.pi * 2 * t)), -0.95), True, talk("8b", t)), ("figlio", (1.55, 0.0, -3.05), False, 0, {"lid": 1.0})]
    elif idd == "8b2":                                        # "i giovani non hanno voglia": dietro, il figlio dorme
        N = [("collega", (0.12, 0.05 + (0.012 * (int(t * 15) % 2) if talk("8b", t) else 0), -0.95), True, talk("8b", t)), ("figlio", (1.42, 0.02 * math.sin(2 * math.pi * t / 1.5), -3.05), False, 0, {"lid": 1.0})]
    elif idd == "8b3":                                        # basta: si ferma e prende una decisione
        A = dict(p=(0.05, 0, 0.4), expr=STANCO if t < 72.3 else "determinato", br=(braccio(M.RIPOSO, M.POSES["pugni"][0], (t - 72.25) / 0.2),) * 2)
        N = [("collega", (-0.95, 0, -1.3), True, talk("8b", t))]
    return A, N


def nuvola(fr, cx, cy, u, t):
    """Pensiero di Alex: spiaggia con sole, mare che si muove, ombrellone."""
    if u <= 0:
        return
    yy, xx = np.mgrid[0:H, 0:W]
    def forma(g):
        m = np.zeros((H, W), bool)
        for dx, dy, rx, ry in ((0, 0, 62, 42), (-48, 10, 30, 27), (50, 8, 32, 28), (-24, -26, 34, 26), (28, -26, 36, 26), (0, 28, 48, 24)):
            m |= ((xx - cx - dx * u) / (rx * u + g)) ** 2 + ((yy - cy - dy * u) / (ry * u + g)) ** 2 <= 1
        return m
    fr[forma(2)] = (34, 24, 40)
    fr[forma(0)] = (255, 250, 236)
    d = forma(-6)
    x, y = xx - cx, yy - cy
    fr[d] = (110, 196, 236)
    fr[d & (x * x / 1.0 + (y + 0) ** 2 < 0)] = 0
    fr[d & ((x + 34) ** 2 + (y + 26) ** 2 < 130)] = (255, 224, 104)
    onda = np.round(2 * np.sin(x / 9 + t * 5)).astype(int)
    fr[d & (y > 2 + 0 * onda)] = (44, 122, 190)
    fr[d & (y > 7) & ((x + (y // 5) * 13 + int(t * 14)) % 26 < 8) & (y % 5 == 0)] = (184, 226, 244)
    fr[d & (y > 19 + onda)] = (250, 240, 214)
    fr[d & (y > 22 + onda)] = (238, 200, 128)
    fr[d & (np.abs(x - 24 - (y - 10) * 0.12) < 1.2) & (y > -14) & (y < 34)] = (122, 74, 40)
    cap = d & (((x - 21) / 27) ** 2 + ((y + 9) / 17) ** 2 < 1) & (y < -8)
    fr[cap] = (232, 67, 44)
    fr[cap & (((x - 21 + 27) // 11) % 2 == 0)] = (255, 246, 224)
    fr[d & (np.abs(x + 14) < 17) & (np.abs(y - 31) < 2.5)] = (58, 138, 74)


def ricercato(fr, t):
    """Manifesto (livello grafico separato): Alex "ricercato" perché esce alle 17:00."""
    u = out((t - POSTER) / 0.14)
    s = max(0, int(round(10 * (1 - min(1, (t - POSTER) / 0.12)))))
    x0, x1, y0, y1 = 42 - s, 318 + s, 92 - s, 466 + s
    fr[:] = (fr * 0.55).astype(np.uint8)
    fr[y0 + 5:y1 + 5, x0 + 5:x1 + 5] = (30, 20, 24)
    rg = np.random.default_rng(3)
    fr[y0:y1, x0:x1] = (236, 206, 146)
    n = rg.random((y1 - y0, x1 - x0))
    fr[y0:y1, x0:x1][n > 0.97] = (206, 168, 104)
    fr[y0:y0 + 3, x0:x1] = fr[y1 - 3:y1, x0:x1] = fr[y0:y1, x0:x0 + 3] = fr[y0:y1, x1 - 3:x1] = (150, 100, 52)
    for x in (x0 + 10, x1 - 13):
        fr[y0 + 9:y0 + 14, x:x + 5] = (110, 110, 120)
    q = (86, 162, 274, 366)
    fr[q[1] - 3:q[3] + 3, q[0] - 3:q[2] + 3] = (92, 54, 34)
    fr[q[1]:q[3], q[0]:q[2]] = (206, 172, 110)
    F = B.Fig(W, H, SB.PAL)
    F.rgb[:] = fr
    F.alpha[:] = False
    i = int(round(t * 30))                                    # nella foto segnaletica Alex è vivo: ringhia, poi strizza l'occhio
    AL.draw(F, 180, 480, 1.95, "davanti", expr="arrabbiato" if t < 67.1 else "occhiolino" if t < 67.55 else "sorriso vero", posa=AA.posa("davanti", i, 1.95))
    m = F.alpha.copy()
    m[:q[1]] = m[q[3]:] = False
    m[:, :q[0]] = m[:, q[2]:] = False
    c = F.rgb.astype(np.float32)
    g = c.mean(-1, keepdims=True)
    fr[m] = np.clip((0.35 * c + 0.65 * g) * np.array([1.1, 0.95, 0.74]), 0, 255).astype(np.uint8)[m]
    AF.draw(fr, 180, 116, "RICERCATO", "gold", 2, "center")
    AF.draw(fr, 180, 384, "ESCE ALLE", "cream", 1, "center")
    AF.draw(fr, 180, 408, "17:00", "gold", 2, "center")


def sopra(fr, idd, t, cam, i):
    if idd == "7a2":
        u = out((t - 58.95) / 0.22)
        if t >= 58.95:
            nuvola(fr, 252, 148, u, t)
            for r, x, y in ((7, 206, 214), (4, 194, 232)):
                yy, xx = np.mgrid[0:H, 0:W]
                d = np.hypot(xx - x, yy - y)
                fr[d <= r + 2] = (34, 24, 40)
                fr[d <= r] = (255, 250, 236)
    if idd == "7b" and t < 60.6:                              # la nuvoletta scoppia
        puff(fr, 120, 150, (t - 60.3) / 0.3)
        puff(fr, 150, 170, (t - 60.3) / 0.3)
    if idd == "7b2":                                          # occhi del ritratto che lampeggiano
        x, y, pxm = proietta(cam, (0.35, 2.0, -4.26))
        v = math.sin(math.pi * min(1, max(0, (t - 62.15) / 0.45)))
        if v > 0:
            for s in (-1, 1):
                stella(fr, x + s * 0.082 * pxm, y - 0.035 * pxm, 22 * v)
    if idd == "8a":                                           # aureola da santo del lavoro
        if t >= 63.9:
            x, y, pxm = proietta(cam, (-1.75, 0.03, -2.95))
            k = NPC_M * pxm
            yy, xx = np.mgrid[0:H, 0:W]
            cy = y - 74 * k - 10 * (1 - out((t - 63.9) / 0.3)) + round(math.sin(2 * math.pi * t))
            d = ((xx - x) / (11 * k)) ** 2 + ((yy - cy) / (3 * k)) ** 2
            d2 = ((xx - x) / (8.6 * k)) ** 2 + ((yy - cy) / (1.7 * k)) ** 2
            o = ((xx - x) / (11 * k + 2)) ** 2 + ((yy - cy) / (3 * k + 2)) ** 2
            o2 = ((xx - x) / (8.6 * k - 2)) ** 2 + ((yy - cy) / (1.7 * k - 1.5)) ** 2
            fr[(o <= 1) & (o2 > 1)] = (92, 58, 8)
            fr[(d <= 1) & (d2 > 1)] = (255, 224, 104)
        if 64.3 <= t < 64.9:
            x, y, pxm = proietta(cam, (-1.75, 0.03, -2.95))
            k = NPC_M * pxm
            stella(fr, x + 4 * k, y - 41 * k, 16 * math.sin(math.pi * (t - 64.3) / 0.6))
    if idd == "8a2" and t >= POSTER:
        ricercato(fr, t)
    if idd in ("8b", "8b2"):
        p = (1.55, 1.75, -3.05) if idd == "8b" else (1.5, 1.72, -3.05)
        x, y, _ = proietta(cam, p)
        for j in range(3):
            u = (t * 0.8 + j / 3) % 1
            if u < 0.85:
                AF.draw(fr, int(x + 22 * u + 3 * math.sin(6 * u)), int(y - 44 * u), "Z", "cream", 1, "center")


def effetti(S, X):
    f = [(57.35 + 0.25 * j, X.tonfo(30 + j, 350), 0.8) for j in range(3)]
    f += [(58.95, S.sfx("sparkle"), 0.7), (59.2, X.onda(1.1), 0.5), (60.3, S.sfx("pop"), 1.0), (60.42, S.sfx("scratch"), 0.7), (60.6, S.sfx("boom"), 0.7), (61.95, S.sfx("dundun"), 0.8), (62.85, S.sfx("pop"), 0.4),
          (63.9, S.sfx("choir"), 0.5), (64.3, S.sfx("ping"), 0.6), (65.55, S.sfx("whoosh", 4), 0.4), (POSTER, X.tonfo(9, 700), 1.6), (POSTER, S.sfx("boom"), 0.6), (68.2, S.sfx("pop"), 0.6), (72.3, S.sfx("riser"), 0.4)]
    return f + [(67.95 + 0.5 * j, X.tonfo(40 + j, 350), 0.7) for j in range(5)]
