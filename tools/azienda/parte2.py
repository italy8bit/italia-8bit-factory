"""PARTE 2 (16,4 - 41,0 s): la malattia e la carriera. Un file per parte: si corregge senza toccare le altre."""
import math

import numpy as np

from characters import lupo_mani as M
from characters import npc_base as NB
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from tools import storyboard_azienda as SB
from tools.proof_azienda import (C, H, NPC_M, STANCO, W, batte, braccio, cam_mix, ease, fogli_volanti, goccia, moneta, out, proietta, puff, stella, talk)

INIZIO, FINE = 16.4, 41.0
INQ = [("3a", 16.4, 18.28), ("3a2", 18.28, 20.4), ("3b", 20.4, 23.6), ("3b2", 23.6, 28.1), ("3c", 28.1, 30.2), ("4a1", 30.2, 32.6), ("4a2", 32.6, 34.6),
       ("4a3", 34.6, 36.6), ("4b", 36.6, 39.35), ("4c", 39.35, 41.0)]
_SAL = dict(luogo="interni", extra={"room": "salotto"}, sky="alba", luce="alba_mare")
MONDO = {"3a": _SAL, "3a2": _SAL, "3b": dict(ora=480), "3b2": dict(extra={"direzione": True}), "3c": dict(ora=485),
         "4a1": dict(ora=540, extra={"pianta": 0.0, "carte": 0.0}), "4a2": dict(ora=780, extra={"pianta": 0.45, "carte": 0.5}),
         "4a3": dict(ora=1110, sky="tramonto", luce="tramonto", extra={"pianta": 1.0, "carte": 1.0}), "4b": dict(ora=550, extra={"pianta": 1.0, "carte": 0.3}),
         "4c": dict(ora=550, extra={"pianta": 1.0, "carte": 0.3})}
SUB = [(20.45, 22.05, "La *salute* è importante."), (22.05, 23.6, "Ma basta *coprirsi bene*."), (23.6, 26.4, "Il titolare ha avuto il *raffreddore* nell'ottantasette,"),
       (26.4, 28.1, "e non ha *mai smesso* di lavorare."), (28.35, 30.2, "Questo è lo *spirito giusto*!"), (30.75, 32.6, "La *carriera* richiede pazienza."),
       (32.6, 34.6, "Dopo cinque anni, *cento euro* in più."), (34.6, 36.6, "Dopo venti, forse, *responsabile*."), (36.85, 39.35, "Ragazzi, vi presento il nuovo *responsabile*!"),
       (39.45, 41.0, "Piacere, sono arrivato *lunedì*.")]
TITOLI = [(20.6, 23.6, "39 GRADI", "gold", 2, 108), (23.85, 28.1, "1987", "cream", 3, 104), (28.8, 30.2, "SPIRITO", "cream", 2, 104), (28.95, 30.2, "GIUSTO!", "gold", 2, 138),
          (30.3, 32.6, "ANNO 1", "cream", 2, 104), (30.5, 32.6, "1.400 EURO", "gold", 2, 138), (32.7, 34.6, "ANNO 5", "cream", 2, 104), (33.4, 34.6, "1.500 EURO", "gold", 2, 138),
          (34.7, 36.6, "ANNO 20", "cream", 2, 104), (35.0, 36.6, "1.800 EURO", "gold", 2, 138), (39.5, 41.0, "IL FIGLIO", "gold", 2, 104), (39.65, 41.0, "DEL CAPO", "cream", 2, 138)]
KICK_DB, KICK_CODA = -4, 5                                    # cassa continua: polso a 120 BPM
PLAN = [(16.4, 1), (20.4, 2), (23.6, 4), (28.1, 3), (30.2, 2), (34.6, 1), (38.35, 3)]
STARNUTO = dict(eyes="closed", brow=(3, 2.0, 0), mouth="shout", ears=40)
TREMA = (0, 0.006, 0, -0.006)


def cellulare(F, x, y, k):
    m = (np.abs(F.X - x - 1 * k) <= 5.5 * k) & (np.abs(F.Y - y + 7 * k) <= 11 * k)
    F.rgb[m] = (30, 32, 44)
    F.alpha[m] = True
    F.rgb[(np.abs(F.X - x - 1 * k) <= 4 * k) & (np.abs(F.Y - y + 7.5 * k) <= 8.5 * k)] = (124, 196, 216)


TEL = M.Arm(-8, -72, "presa", f2=0.9, front=True, prop=cellulare)


def camera(idd, t, q):
    if idd == "3a":
        return cam_mix(C((0.0, 1.5, 2.5), (0.0, 1.12, -3.0), 25), C((0.0, 1.5, 2.1), (0.0, 1.14, -3.0), 25), ease(q))
    if idd == "3a2":
        return cam_mix(C((0.12, 1.42, 1.0), (0.1, 1.34, -2.4), 25), C((0.12, 1.42, 0.8), (0.1, 1.34, -2.4), 25), q)
    if idd == "3b":
        return cam_mix(SB.MEDIO, C((0.15, 1.55, 2.4), (0.16, 1.38, -1.5), 24), ease(q))
    if idd == "3b2":
        return cam_mix(C((0.0, 1.55, 0.55), (0.0, 1.34, -2.0), 27), C((0.0, 1.5, 0.1), (0.0, 1.36, -2.0), 28), ease((t - 26.3) / 1.4))
    if idd == "3c":
        return cam_mix(C((0.2, 1.55, 2.6), (0.2, 1.38, -1.5), 24), C((0.35, 1.55, 2.4), (0.38, 1.4, -1.5), 24), ease(q))
    if idd in ("4a1", "4a2", "4a3"):                          # la stessa inquadratura per vent'anni
        return SB.TOTALE
    if idd == "4b":
        c = SB.S["4b"]["cam"]
        return cam_mix(dict(c, eye=[0.3, 1.65, 4.0], target=[0.35, 1.4, -2.0]), c, ease((t - 36.7) / 0.8))
    return cam_mix(C((0.98, 1.52, 0.75), (0.86, 1.33, -1.6), 26), C((0.98, 1.52, 0.55), (0.88, 1.33, -1.6), 26), ease(q))


def valori(idd):
    """Animazioni del mondo 3D: funzioni del tempo."""
    v = {}
    if idd in ("4a2", "4a3"):                                 # gli anni volano: lancette, pianta che spunta
        a, m = (32.6, 780) if idd == "4a2" else (34.6, 1110)
        v["ora"] = lambda t: m - 1440 * (1 - ease((t - a) / 0.75))
        v["crescita"] = lambda t: 0.45 + 0.55 * out((t - a - 0.1) / 0.45)
    if idd == "3b2":
        v["neon"] = lambda t: 0.75
    return v


def luce(idd, t):
    """Un giorno che passa in mezzo secondo all'inizio di ogni salto d'anni."""
    a = {"4a2": 32.6, "4a3": 34.6}.get(idd)
    return 1 - 0.55 * math.sin(math.pi * min(1, (t - a) / 0.5)) if a else 1.0


def scena(idd, t):
    A, N, i = None, [], int(round(t * 30))
    tr = TREMA[(i // 2) % 4]
    if idd in ("3a", "3a2"):
        e = "preoccupato" if t < 19.3 else "spaventato" if t < 19.75 else STANCO
        A = dict(p=(tr, -0.3, -2.35), expr=e, cose={"febbre", "coperta"}, br=(M.RIPOSO, TEL))
    elif idd == "3b":                                         # il plaid gli piomba addosso su "coprirsi bene"
        cop = t >= 22.75
        dy = -0.05 * math.sin(math.pi * min(1, (t - 22.75) / 0.2)) if cop else 0
        A = dict(p=(tr * (0.5 if cop else 1.4), -0.1 + dy, -0.75), expr="preoccupato" if t < 22.75 else "sorpreso" if t < 23.0 else STANCO, cose={"febbre", "coperta"} if cop else {"febbre", "cartellino"})
    elif idd == "3b2":
        s = 0.16 * math.sin(math.pi * min(1, max(0, (t - 25.45) / 0.28)))                 # starnuto eroico
        su = 0.08 * out((t - 26.6) / 0.25)
        N = [("capo", (0.0, 0.2 - s + su, -2.2 + s), t >= 26.6, 3 if 25.5 < t < 25.68 else 0, {"lid": 1.0} if 25.3 < t < 25.75 else {})]
    elif idd == "3c":
        s = 28.2 <= t < 28.45
        A = dict(p=(tr * 0.5, -0.1 - (0.09 * math.sin(math.pi * (t - 28.2) / 0.25) if s else 0), -0.75), expr="spaventato" if t < 28.2 else STARNUTO if s else STANCO, cose={"febbre", "coperta"})
        N = [("capo", (2.4 - 1.4 * out((t - 28.3) / 0.3), 0.05 * abs(math.sin(math.pi * 2 * t)) if t > 28.7 else 0, -1.7), False, talk("3c", t))]
    elif idd == "4a1":
        A = dict(p=(0, -0.1 + batte(t), -0.75), expr="sorriso vero" if t < 31.4 else "sicuro")
    elif idd == "4a2":
        A = dict(p=(0, -0.1 + batte(t), -0.75), expr="sicuro" if t < 33.4 else "sorpreso" if t < 33.75 else "ma che fai")
    elif idd == "4a3":
        A = dict(p=(0, -0.13 + batte(t) * 0.6, -0.75), expr=STANCO if t < 35.75 else "sorpreso")
    elif idd == "4b":                                         # Alex crede che tocchi a lui...
        u = min((t - 37.85) / 0.18, (38.7 - t) / 0.12)
        e = "sorpreso" if t < 37.6 else "sorriso vero" if t < 38.6 else "ma che fai"
        A = dict(p=(-0.12, -0.1 + 0.1 * out((t - 37.7) / 0.25), -0.75), expr=e, br=(braccio(M.RIPOSO, M.FIANCO, u), braccio(M.RIPOSO, M.FIANCO, u)))
        N = [("capo", (2.9 - 1.28 * out((t - 36.62) / 0.35), 0, -1.6), False, talk("4b", t))]
        if t >= 38.35:
            N.append(("figlio", (2.9 - 1.95 * out((t - 38.35) / 0.35), 0, -1.45), False, 0))
    elif idd == "4c":
        A = dict(p=(0.0, 0.0, -0.75), expr="ma che fai" if t < 40.5 else STANCO)
        N = [("figlio", (0.95, 0.03 * out((t - 39.4) / 0.2), -1.5), False, talk("4c", t)), ("capo", (1.55, 0, -1.9), False, 0)]
    return A, N


def pellicola(fr, i):
    """Film del 1987: seppia, graffi, granelli, bordi scuri che respirano."""
    g = fr.astype(np.float32).mean(-1, keepdims=True)
    fr = (0.2 * fr + 0.8 * g) * np.array([1.12, 0.94, 0.7]) + 8
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - 180) / 235, (yy - 320) / 400)
    fr *= np.where(r > 1.02, 0.35, np.where(r + 0.05 * ((xx + yy) % 2) > 0.92, 0.68, 1.0))[..., None]
    rg = np.random.default_rng(i // 3)
    for _ in range(2):
        x = int(rg.integers(10, 350))
        fr[int(rg.integers(0, 200)):int(rg.integers(300, 640)), x] = (226, 206, 160)
    for _ in range(12):
        x, y = int(rg.integers(4, 354)), int(rg.integers(4, 634))
        fr[y:y + 2, x:x + int(rg.integers(1, 4))] = (40, 26, 16) if rg.random() < .6 else (240, 224, 184)
    return np.clip(fr, 0, 255).astype(np.uint8)


def ragnatela(fr, cam):
    x0, y0, _ = proietta(cam, (-0.8, 1.13, 0.0))
    x1, y1, _ = proietta(cam, (-0.33, 1.45, -0.6))
    P0 = (x0, y0)
    raggi = [(x1, y1), (x1 - 4, y1 + 16), (x0 + 12, y1 - 6)]
    F = B.Fig(W, H, SB.PAL)
    m = np.zeros((H, W), bool)
    for p in raggi:
        m |= B.tube(F, [P0, p], [0.5, 0.5])[0]
    for u in (0.35, 0.6, 0.85):
        pt = [(P0[0] + (p[0] - P0[0]) * u, P0[1] + (p[1] - P0[1]) * u) for p in (raggi[2], raggi[0], raggi[1])]
        m |= B.tube(F, pt, [0.5] * 3)[0]
    fr[m] = (244, 238, 226)


def sopra(fr, idd, t, cam, i):
    if idd in ("3a", "3a2"):
        tx = "*Trentanove* di febbre?" if t < 18.28 else "Ma *mezza giornata* riesci a venire?"
        if t >= 17.0:
            SB.cerchio_capo(fr, tx, posto=("alto", "destra"), talk=talk("3a", t))
        else:                                                 # il telefono squilla
            x, y, _ = proietta(cam, (0.42, 1.0, -2.3))
            if int(t * 6) % 2:
                for s in (-1, 1):
                    fr[int(y) - 26:int(y) - 12, int(x) + s * 16:int(x) + s * 16 + 2] = (255, 246, 224)
    if idd == "3b":
        if 22.55 <= t < 22.75:                                # il plaid che cade
            F = B.Fig(W, H, SB.PAL)
            x, y, pxm = proietta(cam, (0, 1.35, -0.75))
            y -= (1 - (t - 22.55) / 0.2) * 300
            m = (np.abs(F.X - x) < 0.36 * pxm + 6 * np.sin(F.Y / 9)) & (np.abs(F.Y - y) < 0.24 * pxm)
            fr[m] = (204, 74, 48)
            fr[m & (((F.X - x) % 22 < 4) | ((F.Y - y) % 22 < 4))] = (246, 226, 180)
        if 22.75 <= t < 23.0:
            x, y, _ = proietta(cam, (0, 1.0, -0.75))
            for s in (-1, 1):
                puff(fr, x + s * 95, y, (t - 22.75) / 0.25)
    if idd == "3b2":
        sx, sy, pxm = proietta(cam, scena(idd, t)[1][0][1])
        k = NPC_M * pxm
        m = NB.oval(NB.Fig(W, H), sx, sy - 45.5 * k, 2.6 * k, 2.0 * k)
        rosso = fr[m].astype(np.float32) * 0.35 + np.array([226, 60, 44]) * 0.65
        fr[:] = pellicola(fr, i)
        fr[m] = rosso.astype(np.uint8)
        if 24.0 < t < 25.4:                                   # goccia al naso
            goccia(fr, sx, sy - 43 * k + 10 * ease((t - 24.0) / 1.2))
        if 25.5 <= t < 25.85:
            puff(fr, sx, sy - 38 * k + 26, (t - 25.5) / 0.35)
    if idd == "3c":
        x, y, _ = proietta(cam, (0.45, 1.05, 0.1))
        fogli_volanti(fr, x, y, t - 28.28, 12)
    if idd == "4a2" and 33.1 <= t < 33.75:                    # cento euro: una monetina
        x, y, _ = proietta(cam, (0.12, 0.8, 0.15))
        u = (t - 33.1) / 0.3
        h = 190 * (1 - u * u) if u < 1 else 14 * abs(math.sin(math.pi * (t - 33.4) / 0.35 * 1.0))
        moneta(fr, x, y - 9 - h, 8, (t - 33.1) * 11)
    if idd == "4a3":
        ragnatela(fr, cam)
    if idd == "4c" and 40.15 <= t < 40.65:                    # luccichio sugli occhiali da sole
        sx, sy, pxm = proietta(cam, (0.95, 0.03, -1.5))
        stella(fr, sx + 6 * NPC_M * pxm, sy - 64 * NPC_M * pxm, 20 * math.sin(math.pi * (t - 40.15) / 0.5))


def effetti(S, X):
    f = [(16.45 + 0.09 * j, S.sfx("ping"), 0.35) for j in range(5)] + [(17.0, S.sfx("click"), 0.8), (18.28, S.sfx("click"), 0.3), (19.3, S.sfx("pop"), 0.4)]
    f += [(22.55, S.sfx("whoosh", 4), 0.7), (22.75, X.tonfo(3), 1.3), (23.6, S.sfx("click"), 0.8), (25.5, X.starnuto(), 1.0), (26.6, S.sfx("horn"), 0.25), (28.2, X.starnuto(), 1.2),
          (28.3, S.sfx("whoosh", 6), 0.6), (28.85, S.sfx("pop"), 0.6), (30.3, S.sfx("pop"), 0.5), (32.6, S.sfx("whoosh", 8), 0.6), (33.4, S.sfx("ping"), 1.0), (33.7, S.sfx("clink"), 0.6),
          (34.6, S.sfx("whoosh", 9), 0.6), (35.0, S.sfx("pop"), 0.4), (35.75, S.sfx("ping"), 0.6), (36.62, S.sfx("whoosh", 3), 0.5), (37.85, S.sfx("sparkle"), 0.5),
          (38.35, S.sfx("whoosh", 5), 0.8), (38.65, S.sfx("boom"), 0.6), (40.15, S.sfx("sparkle"), 0.9)]
    return f
