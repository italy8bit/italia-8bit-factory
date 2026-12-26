"""PROVA A (0 - 10,5 s): Alex alle 17:00 non lo ferma niente. Il capo ci prova, l'ufficio gli lancia di tutto, lui spegne la luce."""
import math

import numpy as np

from characters import lupo_mani as M
from characters import lupo_luce as LU
from characters import npc_azienda as NA
from characters.base import lupo_base_v2 as B
from tools import proof_azienda as PA
from tools import storyboard_azienda as SB
from tools.proof_azienda import C, H, NPC_M, STANCO, W, braccio, cam_mix, ease, out, proietta, stella, talk

INIZIO, FINE = 0.0, 10.5
BUIO = 9.0
INQ = [("a1", 0.0, 3.0), ("a2", 3.0, 5.5), ("a3", 5.5, BUIO), ("a4", BUIO, 10.5)]
MONDO = {k: dict(ora=1020) for k, _, _ in INQ}
TITOLI = [(0.1, 0.7, "17:00", "gold", 3, 104)]
SUB = []
KICK_DB, KICK_CODA = -5, 5
PLAN = [(0, 2), (3.0, 1), (5.5, 3), (BUIO, 0)]
# calmo e sicuro: palpebre basse, un sopracciglio su, mezzo sorriso
CALMO = dict(eyes="open", lid=0.4, slant=0.7, look=(0.25, 0.05), brow=(0, 1.4, 1), brow_r=4, mouth="smirk", ears=2)
COLL, FIGL, CAPO = (-1.75, 0.13, -2.95), (1.55, 0.07, -3.05), (0.95, 0.0, -1.7)
VIA = (-1.25, 1.62, 5.6, 9.0)                                  # cammina da x a x, da t a t


def passo_x(t):
    a, b, p, q = VIA
    return a + (b - a) * min(1, max(0, (t - p) / (q - p)))


def camera(idd, t, q):
    if idd == "a1":
        c = cam_mix(C((0.15, 1.62, 3.7), (0.2, 1.42, -1.8), 24), C((0.3, 1.56, 2.6), (0.36, 1.42, -1.6), 25), ease(q * 1.15))
        return c
    if idd == "a2":                                           # piano sul muso, poi un mezzo passo più vicino su "e pure io"
        c = cam_mix(C((-0.1, 1.46, 1.95), (0.0, 1.29, -0.8), 24), C((-0.06, 1.46, 1.7), (0.0, 1.31, -0.8), 25), ease(q))
        return cam_mix(c, C((0.0, 1.5, 1.02), (0.0, 1.37, -0.8), 26), ease((t - 4.45) / 0.18))
    if idd == "a3":                                           # la camera lo accompagna: la stanza scorre
        x = passo_x(t)
        return C((x * 0.62 + 0.1, 1.5, 4.7), (x * 0.72 + 0.1, 1.3, -1.0), 24.5)
    return SB.TOTALE


def valori(idd):
    return {"neon": lambda t: 0.0} if idd == "a4" else {"sirena": lambda t: 0.0}


def luce(idd, t):
    return 1.0


def aggiusta(t):
    """La zampa va al nodo del foulard, dà due strattoncini e torna giù."""
    u = min((t - 3.05) / 0.25, (4.45 - t) / 0.3)
    tira = 7 * max(0.0, math.sin(2 * math.pi * 2 * (t - 3.35))) if 3.35 < t < 4.1 else 0.0
    return braccio(M.RIPOSO, M.Arm(74 - 0.6 * tira, 122 - tira, "pugno", f1=0.85, f2=0.95), u)


def zampa_sul_foulard(fr, t, cam):
    """Il braccio alzato va ridisegnato sopra il foulard (nel disegno di Alex le braccia stanno sotto)."""
    p = (0.0, 0.0, -0.75)
    sx, sy, pxm = proietta(cam, p)
    F = B.Fig(W, H, SB.PAL)
    F.rgb[:] = fr
    F.alpha[:] = False
    M.draw_arm(F, int(round(sx)), int(round(sy)), PA.ALTEZZA_M * pxm / PA.PX_K1, 1, aggiusta(t))
    m = F.alpha & ~(PA.PROF < PA.zcam(cam, (p[0], 1.0, p[2])) - 0.22)
    fr[m] = LU.grade(F.rgb, F.alpha, "giorno")[m]


def scena(idd, t):
    A, N = None, []
    if idd == "a1":                                           # in piedi, giacca... foulard a posto: se ne va. Il capo gli piomba addosso
        x = 2.6 - 1.65 * out((t - 0.35) / 0.3)
        e = "sorriso vero" if t < 0.62 else dict(CALMO, look=(0.7, 0)) if t < 2.7 else CALMO
        A = dict(p=(-0.05, 0.0, -0.75), expr=e, br=None)
        N = [("collega", COLL, True, 0), ("figlio", FIGL, True, 0), ("capo", (x, 0.02 * abs(math.sin(9 * t)) * bool(talk("p1", t)), -1.7), True, talk("p1", t))]
    elif idd == "a2":                                         # si sistema il foulard: due colpetti, senza fretta
        e = dict(CALMO, eyes="closed") if t < 3.35 else CALMO if t < 5.0 else "occhiolino"
        A = dict(p=(0.0, 0.0, -0.75), expr=e, br=(M.RIPOSO, aggiusta(t)), op={"talk": min(2, talk("p2", t))})
        N = [("capo", CAPO, True, 0), ("collega", COLL, True, 0)]
    elif idd == "a3":
        x = passo_x(t)
        A = dict(p=(x, 0, 0.8), vista="profilo", expr="sicuro", passo=(t - 5.6) * 0.95 % 1.0)
        s = lambda f, v=9: 0.09 * abs(math.sin(v * t + f))    # saltano dalla rabbia e lanciano
        N = [("collega", (COLL[0] + 0.3, s(0), COLL[2]), True, 1 + int(t * 9) % 3), ("figlio", (FIGL[0], s(1), FIGL[2]), True, int(t * 7) % 3),
             ("capo", (-0.1, s(2, 11), -1.1), True, 1 + int(t * 11) % 3)]
    elif idd == "a4":
        N = [("collega", COLL, True, 0), ("figlio", FIGL, True, 0), ("capo", (0.1, 0, -0.9), True, 0)]
    return A, N


# ---------------------------------------------------------------- roba che vola (disegnata a pixel sulla griglia nativa)
FORME = {                                                     # rettangoli (cx, cy, mezza larghezza, mezza altezza, colore), in unità di k
    "foglio": [(0, 0, 7.5, 10, (120, 96, 72)), (0, 0, 6.6, 9.1, (255, 250, 236)), (0, -4, 4.6, .6, (150, 160, 180)), (0, -1, 4.6, .6, (150, 160, 180)), (-1, 2, 3.6, .6, (150, 160, 180))],
    "cartellina": [(0, 0, 13, 9.5, (70, 40, 14)), (0, 0, 12, 8.5, (236, 176, 52)), (-6, -9.4, 5, 1.6, (236, 176, 52)), (0, 5, 12, .7, (190, 126, 30))],
    "raccoglitore": [(0, 0, 9, 12, (40, 16, 20)), (0, 0, 8, 11, (196, 58, 40)), (0, -4, 4, 3.4, (250, 240, 214)), (0, 5, 2, 2, (120, 26, 22))],
    "telefono": [(0, 0, 12, 3, (40, 14, 18)), (0, 0, 11, 2.1, (210, 52, 40)), (-9, 3, 4.2, 4, (40, 14, 18)), (9, 3, 4.2, 4, (40, 14, 18)), (-9, 3, 3.3, 3.1, (232, 82, 58)), (9, 3, 3.3, 3.1, (232, 82, 58))],
    "tazza": [(0, 0, 5.6, 6.2, (30, 24, 44)), (7, 0, 3, 3.6, (30, 24, 44)), (0, 0, 4.7, 5.3, (70, 130, 206)), (0, -4.4, 4.7, 1, (92, 52, 28)), (7, 0, 1.3, 1.8, (200, 180, 150))],
    "spillatrice": [(0, 0, 10, 4, (30, 18, 24)), (0, -1, 9, 2.2, (90, 190, 110)), (0, 2.2, 9, .9, (190, 196, 204))],
    "pianta": [(0, 7, 6.2, 6, (50, 22, 14)), (0, 7, 5.3, 5.1, (200, 100, 62)), (0, 2.4, 6.2, 1.5, (226, 126, 80)), (-4, -4, 4, 5, (62, 130, 54)), (4, -5, 4, 5.4, (92, 166, 66)), (0, -9, 3.6, 5, (48, 108, 48))],
}
# (cosa, istante in cui gli passa accanto, da dove arriva (gradi), lato e distanza dello scarto, davanti ad Alex?, giri)
TIRI = [("foglio", 6.05, 200, 62, False, 1.2), ("cartellina", 6.35, 165, -70, True, -1), ("telefono", 6.75, 188, 78, False, 1.6), ("foglio", 6.95, 150, -58, False, -1.4),
        ("tazza", 7.15, 20, -76, False, 1.3), ("raccoglitore", 7.4, 172, 84, False, -1.1), ("foglio", 7.6, 15, 60, True, 1.5), ("spillatrice", 7.8, 195, -84, True, 2),
        ("pianta", 8.05, 205, 88, False, 0.7), ("foglio", 8.2, 30, -56, False, -1.2), ("foglio", 8.35, 205, 74, False, 1), ("cartellina", 8.55, 172, 70, False, 1.2), ("foglio", 8.7, 140, -62, True, -1.6)]


def lancia(fr, t, cam, davanti):
    """Traiettorie dritte verso Alex che gli girano attorno da sole: vicino a lui rallentano, poi scappano via. Lui non guarda nemmeno."""
    sx, sy, pxm = proietta(cam, (passo_x(t), 0, 0.8))
    k = PA.ALTEZZA_M * pxm / PA.PX_K1
    cx, cy = sx, sy - 74 * k                                   # centro di Alex (petto)
    yy, xx = np.mgrid[0:H, 0:W]
    for nome, t0, ang, scarto, dav, giri in TIRI:
        u = (t - t0) / 0.75
        if dav != davanti or abs(u) >= 1:
            continue
        s = math.copysign(abs(u) ** 1.7, u)                    # lento quando gli è accanto
        a = math.radians(ang)
        dx, dy = -math.cos(a), math.sin(a)                     # direzione di volo
        L = 330
        b = scarto * k * math.exp(-(s / 0.42) ** 2) + (scarto * 0.25 * k)
        x, y = cx + dx * s * L - dy * b, cy + dy * s * L + dx * b * (1 if dx > 0 else -1) * -1
        r = 2 * math.pi * giri * s * 0.6
        ca, sa = math.cos(r), math.sin(r)
        X, Y = ((xx - x) * ca + (yy - y) * sa) / k, (-(xx - x) * sa + (yy - y) * ca) / k
        for px, py, w, h, col in FORME[nome]:
            fr[(np.abs(X - px) <= w) & (np.abs(Y - py) <= h)] = col


def dietro(fr, idd, t, cam):
    if idd == "a3":
        lancia(fr, t, cam, False)


def occhi_buio(fr, cam, chi, p, t, chiuso, guarda):
    """Al buio restano solo gli occhi bianchi."""
    sx, sy, pxm = proietta(cam, p)
    k = NPC_M * pxm
    c = NA.C(PA.NB.Fig(W, H), NA.NPC[chi], int(round(sx)), int(round(sy)), k, "davanti", 0, chi)
    yy, xx = np.mgrid[0:H, 0:W]
    y = c.hy + c.E["oy"] * k
    for s in (-1, 1):
        x = c.x + s * c.E["occhi"] * k
        if chiuso:
            fr[(np.abs(xx - x) < 3.6 * k) & (np.abs(yy - y) < 0.8)] = (120, 124, 150)
            continue
        fr[((xx - x) / (3.9 * k)) ** 2 + ((yy - y) / (3.9 * k)) ** 2 <= 1] = (250, 246, 232)
        fr[((xx - x - guarda * 1.6 * k) / (1.7 * k)) ** 2 + ((yy - y) / (1.9 * k)) ** 2 <= 1] = (24, 18, 34)


def sopra(fr, idd, t, cam, i):
    if idd == "a1" and 0.62 <= t < 0.95:                      # il capo "!": si è accorto
        x, y, pxm = proietta(cam, (0.95, 1.85, -1.7))
        PA.AF.draw(fr, int(x), int(y - 20 - 8 * out((t - 0.62) / 0.15)), "!", "gold", 3, "center")
    if idd == "a2" and 3.12 <= t < 4.38:
        zampa_sul_foulard(fr, t, cam)
    if idd == "a2" and 5.0 <= t < 5.4:                        # scintilla sul sorriso
        x, y, pxm = proietta(cam, (0.17, 1.38, -0.75))
        stella(fr, x, y, 20 * math.sin(math.pi * (t - 5.0) / 0.4))
    if idd == "a3":
        lancia(fr, t, cam, True)
    if idd == "a4":                                           # click: buio. Occhi increduli che battono, uno alla volta
        fr[:] = (fr.astype(np.float32) * np.array([0.13, 0.15, 0.25]) + np.array([4, 5, 14])).astype(np.uint8)
        g = 0 if t < 9.7 else 0.9 if t < 10.1 else -0.9
        for chi, p, b in (("collega", COLL, 9.55), ("figlio", FIGL, 9.8), ("capo", (0.1, 0, -0.9), 9.35)):
            occhi_buio(fr, cam, chi, p, t, b <= t < b + 0.12 or (chi == "capo" and 10.2 <= t < 10.3), g if chi == "capo" else (-0.6 if chi == "figlio" else 0.6))


def effetti(S, X):
    fx = [(0.05, X.campanella(), 0.9), (0.35, S.sfx("whoosh", 5), 0.8), (0.62, S.sfx("boom"), 0.6), (3.05, S.sfx("swish"), 0.5), (3.4, S.sfx("click"), 0.4), (3.8, S.sfx("click"), 0.4),
          (4.45, S.sfx("whoosh", 7), 0.3), (5.0, S.sfx("sparkle"), 0.8), (BUIO, S.sfx("click"), 1.4), (BUIO, X.tonfo(3, 900, 0.18), 0.9), (9.35, S.sfx("pop"), 0.25), (9.55, S.sfx("pop"), 0.2), (9.8, S.sfx("pop"), 0.2)]
    fx += [(t0 - 0.35, S.sfx("whoosh", 10 + j), 0.55) for j, (_, t0, *_x) in enumerate(TIRI[::2])]
    fx += [(t0 + 0.72, X.tonfo(40 + j, 700, 0.22), 0.8) for j, (n, t0, *_x) in enumerate(TIRI) if n not in ("foglio", "cartellina") and t0 < 8.2]
    fx += [(7.15 + 0.75, S.sfx("clang"), 0.5)] + [(5.6 + k * 0.5 / 0.95 + 0.2, X.tonfo(20 + k, 350, 0.12), 0.9) for k in range(6)]
    return fx
