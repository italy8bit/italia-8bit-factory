"""PROVA C (22 - 32 s): "Ragazzi, c'è crisi." Il capo è sullo yacht, e lo yacht lo tira Alex col gommoncino."""
import math

import numpy as np

from characters import alex_ufficio as AU
from characters import lupo_mani as M
from characters import npc_azienda as NA
from characters.base import lupo_base_v2 as B
from tools import proof_azienda as PA
from tools.azienda.parte3 import display
from tools.proof_azienda import C, H, NPC_M, STANCO, W, cam_mix, ease, goccia, out, proietta, talk

INIZIO, FINE = 22.0, 32.0
INQ = [("c1", 22.0, 24.25), ("c2", 24.25, 27.0), ("c3", 27.0, 32.0)]
SOLE = {"front": 0.9, "side": -0.6, "elev": 50, "hemi_i": 1.9}
MONDO = {k: dict(luogo="yacht", ora=700, sole=SOLE, extra={"calm": 0.3, "sunFwd": [0, -1], "seaCenter": [0, 40], "uccelli": {"x": -3, "y": 9.5, "z": -8, "r": 7, "n": 4}}) for k, _, _ in INQ}
TITOLI = []
SUB = []
KICK_DB, KICK_CODA = -5, 5
PLAN = [(22.0, 1), (25.0, 6), (27.0, 3)]
PONTE, LETTO = 1.7, (0.0, 2.02, 3.0)
CAPPELLO = 25.6                                               # il cappello da capitano gli cade in testa su "barca"
REMATA = 1.0                                                  # una palata per lato ogni secondo (2 battiti)
STOP = 30.6                                                   # Alex smette di remare e ci guarda


def barca(t):
    return [0.05 * math.sin(2 * math.pi * t / 4), 0.012 * math.sin(2 * math.pi * t / 4 + 1), 3.0 * ease((t - STOP - 0.1) / 1.8)]     # lui si ferma, lo yacht no


def fase(t):
    return (min(t, STOP) - 27.0) / REMATA


def gommone(t):
    f = fase(t)
    spinta = 0.3 * max(0.0, math.sin(2 * math.pi * 2 * f)) if t < STOP else 0.0
    return [0.07 * math.sin(2 * math.pi * f) * (t < STOP), 0.03 + 0.05 * math.sin(2 * math.pi * t / 2), 13.4 + spinta, 0.05 * math.sin(2 * math.pi * 2 * f + 1) * (t < STOP), 0.12 * math.sin(2 * math.pi * f) * (t < STOP)]


def tesa(t):
    return 0.55 + 0.45 * max(0.0, math.sin(2 * math.pi * 2 * fase(t))) if t < STOP else max(0.1, 0.6 - 1.6 * (t - STOP))


def valori(idd):
    return {"barca": barca, "gommone": gommone, "tesa": tesa}


def luce(idd, t):
    return 1.0


def camera(idd, t, q):
    y = LETTO[1] + 1.02
    vicino = C((0.0, y + 0.02, 5.3), (0.06, y - 0.2, 3.0), 26)
    if idd == "c1":                                           # sembra il suo ufficio: legno, quadro, poltrona
        return cam_mix(vicino, C((0.0, y, 4.9), (0.04, y - 0.17, 3.0), 26), ease(q))
    if idd == "c2":                                           # si allarga: ponte, ombrellone, aperitivo, mare
        a, b = C((0.0, y, 4.9), (0.04, y - 0.17, 3.0), 26), C((0.35, 4.3, 11.8), (0.05, 2.9, 2.2), 25)
        c = cam_mix(a, b, ease((t - 25.05) / 0.55))
        return cam_mix(c, C((0.7, 4.5, 12.6), (0.05, 2.9, 2.2), 25), ease((t - 25.6) / 1.4))
    a, b = C((1.7, 3.9, 20.4), (-0.1, 1.36, 6.0), 25), C((1.05, 3.4, 19.2), (-0.15, 1.18, 6.0), 25)
    return cam_mix(a, b, ease(q))


def scena(idd, t):
    y, _, z = barca(t)
    if idd in ("c1", "c2"):
        tk = talk("p6", t) or talk("p7", t)
        rel = t >= 26.6
        return None, [("capo", (LETTO[0], LETTO[1] + y, LETTO[2]), not rel, tk, {"lid": 0.35 if rel else 0.0})]
    return None, [("capo_mare", (LETTO[0], LETTO[1] + y, LETTO[2] + z), False, 0, {"lid": 0.6 if int(t * 1.5) % 3 else 0.2})]


def dietro(fr, idd, t, cam):
    pass


def pagaia(t):
    """(angolo del manico in gradi, quanto è immersa la pala): destra e sinistra si alternano."""
    if t >= STOP:
        return 0.0 + 4 * math.sin(2 * math.pi * t / 2), 0.0
    f = 2 * math.pi * fase(t)
    return 27 * math.sin(f), abs(math.sin(f))


def alex_rema(fr, depth, t, cam, i, espr=None, parla=0):
    """Alex nel gommone, di fronte: la pagaia passa dentro i pugni, il bordo di gomma gli copre le gambe (profondità)."""
    g = gommone(t)
    p = (g[0], g[1] - 0.42, g[2])
    sx, sy, pxm = proietta(cam, p)
    k = PA.ALTEZZA_M * pxm / PA.PX_K1
    x, y = int(round(sx)), int(round(sy))
    ang, giu = pagaia(t)
    a = math.radians(ang)
    s = 1 if ang > 0 else -1
    alza = 13 * math.sin(a)
    sin_, des = M.Arm(66 - alza * 1.1, 104 - alza * 1.4, "pugno", front=True), M.Arm(66 + alza * 1.1, 104 + alza * 1.4, "pugno", front=True)
    F = B.Fig(W, H, PA.SB.PAL)
    F.rgb[:] = fr
    F.alpha[:] = False
    fatica = dict(STANCO, mouth="wavy" if t < STOP else "grumpy", look=(0, 0.3) if t < STOP else (0, 0), brow_r=0 if t < STOP else 6)
    fatica.update(espr or {})
    lid = PA.AA.palpebra(i)
    if lid:
        fatica.update({"eyes": "closed"} if lid >= 1 else {"lid": max(fatica["lid"], lid)})
    AU.draw(F, x, y, k, "davanti", {"cartellino"}, (sin_, des), posa=PA.AA.posa("davanti", i, k), expr=fatica, opzioni={"talk": parla})
    o, m = PA.LU.grade(F.rgb, F.alpha, "giorno").copy(), F.alpha.copy()
    # polsi -> asse del manico
    wl, wr = M.chain(x, y, k, -1, sin_)[2], M.chain(x, y, k, 1, des)[2]
    yy, xx = np.mgrid[0:H, 0:W]
    dx, dy = wr[0] - wl[0], wr[1] - wl[1]
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    cx, cy = (wl[0] + wr[0]) / 2, (wl[1] + wr[1]) / 2 + 1 * k
    U, V = (xx - cx) * dx + (yy - cy) * dy, -(xx - cx) * dy + (yy - cy) * dx
    pugni = np.zeros((H, W), bool)
    for q in (wl, wr):
        pugni |= (xx - q[0]) ** 2 + (yy - q[1]) ** 2 < (6.6 * k) ** 2
    pugni &= m
    R = 47 * k
    for bordo, cm, cp in ((1.3, (48, 26, 14), (60, 18, 14)), (0, (206, 150, 84), (240, 196, 60))):
        man = (np.abs(U) < R) & (np.abs(V) <= 1.5 * k + bordo) & ~pugni
        o[man], m = cm, m | man
        pala = ((np.abs(U) - R - 7 * k) / (9.5 * k + bordo)) ** 2 + (V / (5 * k + bordo)) ** 2 <= 1
        o[pala], m = cp, m | pala
    cov = m & (depth < PA.zcam(cam, (p[0], 1.0, p[2])) - 0.3)
    o[cov] = fr[cov]
    fr[m] = o[m]
    # schizzi: dove la pala entra in acqua
    if giu > 0.6:
        px, py = cx + s * dx * (R + 12 * k), cy + s * dy * (R + 12 * k)
        rg = np.random.default_rng(int(fase(t) * 2) % 9973)
        u = (giu - 0.6) / 0.4
        for _ in range(14):
            q, z = rg.uniform(-1, 1), rg.uniform(0.3, 1)
            X, Y, r = int(px + q * 26 * k * u), int(py + 6 * k - z * 26 * k * math.sin(math.pi * min(1, u * z + 0.2))), int(rg.integers(1, 4))
            if 0 <= X < W - r and 0 <= Y < H - r:
                fr[Y:Y + r, X:X + r] = (236, 248, 252)
    if t > 27.6:                                              # suda
        q = (t * 1.1) % 1
        goccia(fr, x + 25 * k, y - 128 * k + 40 * k * q)


def sopra(fr, idd, t, cam, i):
    if idd == "c2" and t >= CAPPELLO - 0.3:                   # il cappello cade e rimbalza
        p = (LETTO[0], LETTO[1] + barca(t)[0], LETTO[2])
        sx, sy, pxm = proietta(cam, p)
        k = NPC_M * pxm
        F = PA.NB.Fig(W, H)
        F.rgb[:] = fr
        hov = round(NA.fluttua(i, "capo") * k / 2.0) / k
        c = NA.C(F, NA.NPC["capo"], int(round(sx)), int(round(sy)), k, "davanti", hov, "capo")
        u = (t - CAPPELLO + 0.3) / 0.3
        dy = -110 * (1 - min(1, u) ** 2) - (9 * abs(math.sin(math.pi * (u - 1) * 1.6)) * math.exp(-(u - 1) * 2) if u > 1 else 0)
        NA.cappello(F, c.x, c.hy + dy, k, c.hrx)
        fr[:] = F.rgb
    if idd == "c3":
        alex_rema(fr, PA.PROF, t, cam, i)
        if t >= 28.0:
            display(fr, t, 28.0, "= IO GUIDO", "TU REMI")


def effetti(S, X):
    fx = [(22.0, S.sfx("dundun"), 0.6), (25.05, S.sfx("whoosh", 5), 0.8), (CAPPELLO, S.sfx("pop"), 1.0), (25.7, S.sfx("sparkle"), 0.5), (26.7, S.sfx("clink"), 0.7), (28.0, S.sfx("swish"), 0.6), (28.4, S.sfx("ping"), 0.6),
          (28.7, S.sfx("ping"), 0.5), (STOP, S.sfx("tapestop"), 0.5), (31.0, S.sfx("horn"), 0.5)]
    fx += [(27.12 + 0.5 * j, S.sfx("splash", j), 0.5) for j in range(7)] + [(25.4 + 1.7 * j, X.onda(1.9), 0.3) for j in range(4)]
    return fx
