"""VERSIONE CORTA, 94 s (Andrei, 26/12/2026): "taglia solo le scene che funzionano poco", meno cambi di inquadratura, meno noia.
"Può venire anche più lungo di 90 secondi": 4 s in più di respiro dopo le battute.

Parte da tools/azienda/finale.py (106 s). Tolti: 1987, stipendi anno per anno (ora una battuta sola), alba e notte del collega, cartellino in primo
piano, uscita dal capo, conto in banca. Le inquadrature vicine diventano una sola, con la camera che si muove.
Modi: "riusa" = fotogrammi del primo video da 90 s; "106" = fotogrammi della versione da 106 s; "nuova" = si ridisegna.
"""
import math

import numpy as np

from characters import lupo_mani as M
from tools import proof_azienda as PA
from tools import storyboard_azienda as SB
from tools.azienda import finale as F
from tools.azienda import parte2 as P2
from tools.azienda import parte3 as P3
from tools.azienda import parte4 as P4
from tools.azienda import prova_c as Y
from tools.azienda.finale import FACCE, POSTER, manifesto  # noqa: F401  (li usa il motore)
from tools.azienda.parte3 import display
from tools.proof_azienda import C, DECISO, STANCO, batte, braccio, cam_mix, ease, fogli_volanti, moneta, out, proietta, puff, stella, talk

VOX, TMP, DST = "audio/voice/azienda/v90", "output/azienda/_v90", "output/azienda/10_versione_90.mp4"
TESTI = {"4a": ("N", "Dopo vent'anni, cento euro in più. E forse diventi responsabile.", None),
         "10a": ("N", "Finalmente è libero. E trova subito un'azienda diversa.", None)}

TAGLI = [
    ("1a", 1, "1a", 0, 60, "riusa"), ("1a3", 1, "1a3", 96, 150, "riusa"), ("1b", 1, "1b", 150, 214, "106"), ("1c", 1, "1c", 214, 270, "106"),
    ("2a", 1, "2a", 270, 420, "nuova"), ("2b", 1, "2b", 420, 525, "106"),
    ("3a", 2, "3a", 492, 612, "nuova"), ("3b", 2, "3b", 612, 789, "nuova"),
    ("4a", 2, "4a3", 1038, 1163, "nuova"), ("4b", 2, "4b", 1098, 1181, "riusa"), ("4c", 2, "4c", 1181, 1295, "nuova"),
    ("5a", 3, "5a", 1236, 1305, "riusa"), ("5b2", 3, "5b2", 1355, 1425, "riusa"),
    ("6a", 3, "6a", 1425, 1518, "riusa"), ("6b", 3, "6b", 1518, 1655, "nuova"),
    ("7a2", 4, "7a2", 1740, 1809, "nuova"), ("y1", "y", "c1", 660, 720, "106"), ("y2", "y", "c2", 720, 790, "106"), ("yd", "y", "c3", 790, 1063, "nuova"),
    ("8b", 4, "8b", 2036, 2134, "nuova"), ("8c", 4, "8c", 2160, 2315, "nuova"),
    ("9a", 5, "9a", 2181, 2238, "riusa"), ("9b", 5, "9b", 2238, 2316, "nuova"), ("9c", 5, "9c", 2312, 2372, "106"),
    ("10a", 5, "10a", 2406, 2481, "riusa"), ("10b", 5, "10b", 2529, 2649, "nuova"),
    ("f1", 5, "f1", 3000, 3090, "106"), ("f2", 1, "1a3", 96, 171, "106"), ("10c", 5, "10c", 2637, 2700, "riusa"),
]
VOCI = {"1a": ("1a", 0.3), "1b": ("1b", 5.2), "1c": ("1c", 7.22), "2a": ("2a", 9.72), "2b": ("2b", 14.12), "3a": ("3a", 17.12), "3b": ("3b", 20.55), "3c": ("3b", 23.74),
        "4a": ("4a", 34.85), "4b": ("4b", 36.98), "4c": ("4c", 39.5), "4d": ("4c", 41.4), "5a": ("5a", 41.8), "5b": ("5b2", 45.27), "6a": ("6a", 48.32), "6b": ("6b", 50.79), "6c": ("6b", 52.81),
        "7a": ("7a2", 58.1), "y1": ("y1", 22.1), "y3": ("yd", 26.55), "y4": ("yd", 27.85), "y5": ("yd", 29.05), "y6": ("yd", 29.85), "y7": ("yd", 31.1),
        "8b": ("8b", 67.97), "8c": ("8c", 72.1), "8d": ("8c", 75.03), "9a": ("9a", 73.45), "9b": ("9b", 74.76), "9c": ("9c", 77.25),
        "10a": ("10a", 80.5), "10b": ("10b", 86.1), "f1": ("f1", 100.2), "f2": ("f2", 3.35), "10c": ("10c", 88.38)}


# ---------------- 2a: entra, timbra e arriva la monetina, tutto in una ripresa
def cam_2a(idd, t):
    c = cam_mix(C((0.25, 1.62, 2.7), (1.45, 1.34, -1.5), 22), SB.TIMBRA, ease((t - 9.0) / 2.1))
    return cam_mix(c, C((1.62, 1.62, 1.85), (1.86, 1.5, -1.1), 25), ease((t - 11.6) / 1.2))


def s_2a(t):
    if t < 10.9:
        return dict(p=(1.78 * min(1.0, (t - 9.0) / 1.9), 0, -1.02), vista="profilo", expr=STANCO, cose=set(), passo=(t - 9.0) % 1.0), []
    if t < 12.5:
        return dict(p=(1.78 - 0.06 * ease((t - 10.9) / 1.5), 0, -1.02), vista="34", expr=STANCO, cose=set()), []
    u = min((t - 12.8) / 0.15, 1)
    return dict(p=(1.72, 0, -1.02), expr="capisci" if t < 12.95 else "sorriso vero" if t < 13.12 else STANCO, cose={"cartellino"},
                br=(M.RIPOSO, braccio(M.RIPOSO, PA.PORGE, u) if t < 13.55 else braccio(PA.PORGE, M.RIPOSO, (t - 13.6) / 0.3))), []


def dopo_2a(fr, t, cam):
    x, y, _ = proietta(cam, (2.27, 1.28, -1.0))
    if 12.95 <= t < 13.12:
        moneta(fr, x, y - 14 * out((t - 12.95) / 0.14), 17, 0.9 - (t - 12.95) * 8)
    elif 13.12 <= t < 13.4:
        puff(fr, x, y - 14, (t - 13.12) / 0.28)


# ---------------- 3a: la telefonata, la camera si avvicina piano
def cam_3a(idd, t, q):
    return cam_mix(C((0.0, 1.5, 2.4), (0.0, 1.12, -3.0), 25), C((0.12, 1.42, 0.8), (0.1, 1.34, -2.4), 25), ease((t - 17.0) / 3.0))


# ---------------- 3b: fatturato, starnuto e capo nella stessa ripresa (dopo 23,4 il tempo è quello di 3c, spostato di SALTO)
CAMBIO, SALTO = 23.4, 4.7


def cam_3b(idd, t, q):
    c = cam_mix(SB.MEDIO, C((0.15, 1.55, 2.4), (0.16, 1.38, -1.5), 24), ease((t - 20.4) / 3.0))
    return cam_mix(c, C((0.36, 1.55, 2.4), (0.4, 1.4, -1.5), 24), ease((t - 23.45) / 0.6))


def s_3b(t):
    if t < CAMBIO:
        return F.s_3b(t)
    u = t + SALTO
    tr, s = P2.TREMA[(int(round(t * 30)) // 2) % 4], 28.2 <= u < 28.45
    A = dict(p=(tr * 0.5, -0.1 - (0.09 * math.sin(math.pi * (u - 28.2) / 0.25) if s else 0), -0.75), expr="spaventato" if u < 28.2 else P2.STARNUTO if s else STANCO, cose={"febbre", "coperta"})
    return A, [("capo", (2.4 - 1.4 * out((u - 28.3) / 0.3), 0.04 * abs(math.sin(9 * t)) * bool(talk("3c", t)), -1.7), False, talk("3c", t))]


def sopra_3b(fr, idd, t, cam, i):
    F.sopra_3b(fr, idd, t, cam, i)
    x, y, _ = proietta(cam, (0.45, 1.05, 0.1))
    fogli_volanti(fr, x, y, t + SALTO - 28.28, 12)


# ---------------- 4a: vent'anni in una battuta
EURO, SPERA = 35.95, 37.2                                     # "cento euro in più", "responsabile": rimessi sulle parole


def s_4a(t):
    e = STANCO if t < EURO else "sorpreso" if t < EURO + 0.6 else "ma che fai" if t < EURO + 1.0 else STANCO if t < SPERA else "sorriso vero"
    return dict(p=(0, -0.13 + batte(t) * 0.6 * (t < SPERA) + 0.05 * out((t - SPERA) / 0.2), -0.75), expr=e), []


def cam_4a(idd, t, q):
    return cam_mix(SB.TOTALE, C((0.02, 1.62, 3.5), (0.05, 1.4, -2.0), 22), ease(q))


def sopra_4a(fr, idd, t, cam, i):
    P2.ragnatela(fr, cam)
    if EURO <= t < EURO + 0.65:
        x, y, _ = proietta(cam, (0.12, 0.8, 0.15))
        u = (t - EURO) / 0.3
        h = 190 * (1 - u * u) if u < 1 else 14 * abs(math.sin(math.pi * (t - EURO - 0.3) / 0.35))
        moneta(fr, x, y - 9 - h, 8, (t - EURO) * 11)


# ---------------- 4c: il figlio, poi la camera scivola sul papà
PAPA = 41.2


def cam_4c(idd, t, q):
    a = cam_mix(C((0.98, 1.52, 0.75), (0.86, 1.33, -1.6), 26), C((0.98, 1.52, 0.6), (0.88, 1.33, -1.6), 26), ease((t - 39.35) / 1.8))
    return cam_mix(a, C((1.33, 1.5, 1.15), (1.41, 1.41, -1.6), 25.5), ease((t - PAPA) / 0.4))


def s_4c(t):
    u, f, c = ease((t - PAPA) / 0.4), talk("4c", t), talk("4d", t)
    A = dict(p=(0.0, 0.0, -0.75), expr="ma che fai" if t < 40.5 else STANCO)
    return A, [("figlio", (0.95, 0.03 + (0.02 * abs(math.sin(9 * t)) if f else 0) + 0.05 * abs(math.sin(math.pi * 2 * t)) * (t > 42.4), -1.5), False, f),
               ("capo", (1.55 + 0.17 * u, 0.02 * abs(math.sin(9 * t)) * bool(c), -1.9 + 0.28 * u), False, c, {"lid": 0.3})]


# ---------------- 6b: due traduzioni, una ripresa sola
def cam_6b(idd, t, q):
    c = cam_mix(SB.CAPO_PP, dict(SB.CAPO_PP, eye=[0.0, 1.55, 0.15]), ease((t - 50.6) / 2.0))
    return cam_mix(c, SB.S["6c"]["cam"], ease((t - 52.55) / 0.9))


def s_6b(t):
    A, N = P3.scena("6b" if t < 52.6 else "6c", t)
    return A, N


def sopra_6b(fr, idd, t, cam, i):
    P3.sopra(fr, "6b" if t < 52.6 else "6c", t, cam, i)


# ---------------- lo yacht: il botta e risposta senza stacchi, Alex davanti e il capo dietro
STOP, MOSTRA = 34.15, 32.85                                   # smette di remare; il traduttore su "Cambia solo chi rema"


def cam_yd(idd, t, q):
    a, b = C((2.3, 5.2, 36.0), (0.1, 2.15, 6.0), 92), C((2.0, 5.0, 35.0), (0.1, 2.2, 6.0), 92)
    c = cam_mix(a, b, ease((t - 26.33) / 4.5))
    return cam_mix(c, C((1.9, 5.0, 35.0), (0.05, 2.45, 6.0), 76), ease((t - 30.95) / 1.6))


def s_yd(t):
    y, _, z = Y.barca(t)
    tk = talk("y4", t) or talk("y6", t)
    return None, [("capo_mare", (Y.LETTO[0], Y.LETTO[1] + y, Y.LETTO[2] + z), False, tk, {"lid": 0.3 if tk else 0.55 if t > 31 else 0.2})]


def sopra_yd(fr, idd, t, cam, i):
    if t < 28.95:
        e = dict(look=(0.75, -0.45), brow=(1, -2.4, 0), slant=-1.2, brow_r=5, lid=0.3, ears=40)
    elif t < 29.9:
        e = dict(look=(0.7, -0.4), brow=(2, -2.8, 0), slant=-1.6, lid=0.1, ears=70)
    else:
        e = {}
    Y.alex_rema(fr, PA.PROF, t, cam, i, e, min(1, talk("y3", t) or talk("y5", t)))
    if 30.6 <= t < 30.95:
        x, y, _ = proietta(cam, (0.0, Y.LETTO[1] + 1.52, 3.0))
        stella(fr, x, y, 18 * math.sin(math.pi * (t - 30.6) / 0.35))
    if t >= MOSTRA:
        display(fr, t, MOSTRA, "= IO GUIDO", "TU REMI")


# ---------------- il collega: gli parla dietro, poi la penna, con Alex che guarda
def s_8b(t):
    return (dict(p=(-1.0 + 0.27 * (t - 67.87), 0, 0.8), vista="profilo", expr="sicuro" if t < 70.3 else "ma che fai", passo=(t - 67.87) * 0.5 % 1.0),
            [("collega", (0.78, 0.02 + 0.03 * abs(math.sin(9 * t)) * bool(talk("8b", t)), -0.95), True, talk("8b", t)), ("figlio", (1.62, 0.0, -3.05), False, 0, {"lid": 1.0})])


def cam_8b(idd, t, q):
    c = SB.S["8b"]["cam"]
    return cam_mix(c, dict(c, eye=[c["eye"][0] + 0.1, c["eye"][1], c["eye"][2] - 0.7]), ease(q))


APPARE, ROTTA = 74.95, 76.1                                   # prima un attimo di silenzio, poi la penna


def s_8c(t):
    if t < 74.7:
        e = dict(FACCE["sicuro"], look=(-0.8, -0.1), lid=0.1) if t < 73.45 else dict(FACCE["sicuro"], look=(-0.6, 0.0))
    else:
        e = dict(FACCE["ma che fai"], look=(-0.8, -0.3)) if APPARE < t < 75.55 else dict(FACCE["sicuro"], look=(-0.8, -0.3), lid=0.3) if t < ROTTA + 0.5 else dict(STANCO, look=(0, 0), brow_r=6) if t < 76.8 else DECISO
    u = min((t - 73.0) / 0.2, (74.8 - t) / 0.15)
    su = 0.09 * out((t - APPARE) / 0.18) * (t < ROTTA + 0.3)
    return (dict(p=(0.4, 0, 0.62), expr=e, op={"talk": min(2, talk("8c", t))}, br=(braccio(M.RIPOSO, M.FIANCO, u), M.RIPOSO)),
            [("collega", (-0.6, su + 0.02 * math.sin(2 * math.pi * t), 0.42), t < 73.45 or t >= ROTTA + 0.35, talk("8d", t) or (1 if ROTTA <= t < ROTTA + 0.35 else 0), {"lid": 0.0})])


def cam_8c(idd, t, q):
    a = cam_mix(C((0.0, 1.55, 4.1), (-0.02, 1.38, -0.8), 25), C((0.02, 1.55, 3.85), (0.0, 1.4, -0.8), 25), ease((t - 72.0) / 2.4))
    return cam_mix(a, C((-0.08, 1.6, 3.6), (-0.12, 1.5, -0.8), 25), ease((t - 74.8) / 0.5))


def sopra_8(fr, idd, t, cam, i):
    if idd == "8b":
        P4.sopra(fr, "8b", t, cam, i)
    if idd == "8c" and t >= APPARE:
        x, y, _ = proietta(cam, (-0.56, 2.12, 0.42))
        y += 60 * (1 - out((t - APPARE) / 0.2))
        u = max(0.0, t - ROTTA)
        F.penna(fr, x + (math.sin(60 * t) * 1.5 if ROTTA - 0.18 < t < ROTTA else 0), y, 1.5, u)
        if 75.2 <= t < 75.75:
            stella(fr, x + 10, y - 32, 22 * math.sin(math.pi * (t - 75.2) / 0.55))
        if 0 < u < 0.25:
            puff(fr, x, y, u / 0.25)


NUOVE = {"2a": dict(scena=s_2a, camera1=cam_2a, dopo=dopo_2a), "3a": dict(scena=F.s_3a, camera=cam_3a), "3b": dict(scena=s_3b, camera=cam_3b, valori=F.valori_3b, sopra=sopra_3b),
         "4a": dict(scena=s_4a, camera=cam_4a, sopra=sopra_4a), "4c": dict(scena=s_4c, camera=cam_4c), "6b": dict(scena=s_6b, camera=cam_6b, sopra=sopra_6b), "7a2": {},
         "yd": dict(scena=s_yd, camera=cam_yd, sopra=sopra_yd, mondo=Y.MONDO["c1"]), "9b": F.NUOVE["9b"], "10b": F.NUOVE["10b"], "8b": dict(scena=s_8b, camera=cam_8b, sopra=sopra_8), "8c": dict(scena=s_8c, camera=cam_8c, sopra=sopra_8, mondo=dict(ora=1021))}
TITOLI = {"3b": F.TITOLI["3b"], "4a": [(34.85, 38.75, "20 ANNI", "cream", 2, 104), (EURO, 38.75, "+100 EURO", "gold", 2, 138)], "4c": [(39.5, PAPA + 0.1, "IL FIGLIO", "gold", 2, 104), (39.65, PAPA + 0.1, "DEL CAPO", "cream", 2, 138)],
          "5b2": [(45.3, 47.5, "+ 4 ORE", "cream", 2, 104), (46.15, 47.5, "0 EURO", "gold", 2, 138)], "8b": [], "8c": [], "9a": [], "10a": [], "10b": [], "f1": F.TITOLI["f1"], "f2": [], "y1": [], "y2": [], "yd": []}
SUB_Y = {"yd": 415}                                          # sullo scafo, tra il capo e Alex


def effetti(S, X):
    sf, v = S.sfx, F.effetti(S, X)
    fermo = STOP
    return {**{k: v[k] for k in ("1a", "1a3", "2b", "y1", "y2", "9b", "9c", "f1", "f2")}, "3a": [e for e in v["3a"] if e[0] > 16.7] + [(18.45, sf("sparkle"), 0.4), (19.42, sf("dundun"), 0.4)],
            "2a": [(9.5, sf("tick"), 1.0), (9.8, sf("tick"), 1.0), (10.0, sf("click"), 0.8), (11.5, sf("swish"), 0.5), (12.1, X.tonfo(3, 900, 0.25), 1.6), (12.2, sf("ping"), 0.6), (12.95, sf("ping"), 0.8), (13.12, sf("pop"), 0.9)]
            + [(9.2 + 0.5 * k, X.tonfo(20 + k, 350, 0.12), 0.9) for k in range(4)],
            "3b": v["3b"] + [(28.2 - SALTO, X.starnuto(), 1.2), (28.3 - SALTO, sf("whoosh", 6), 0.6)], "4a": [(34.6, sf("whoosh", 9), 0.6), (EURO, sf("ping"), 1.0), (EURO + 0.3, sf("clink"), 0.6), (SPERA, sf("sparkle"), 0.5)],
            "4c": [(40.15, sf("sparkle"), 0.8), (PAPA, sf("whoosh", 6), 0.5), (42.45, sf("ping"), 0.5)], "7a2": [(58.95, sf("sparkle"), 0.7), (59.2, X.onda(1.0), 0.5)],
            "6b": [(54.4, sf("whoosh", 6), 0.6)] + [e for a, *_ in (P3.VERITA["6b"], P3.VERITA["6c"]) for e in ((a - 0.4, sf("riser"), 0.35), (a, sf("ping"), 1.0), (a + 0.12, sf("ping"), 0.8))],
            "yd": [(26.4 + 1.8 * j, X.onda(1.9), 0.3) for j in range(4)] + [(26.62 + 0.5 * j, sf("splash", j), 0.45) for j in range(15)] + [(27.8, sf("clink"), 0.5), (30.6, sf("sparkle"), 0.8), (MOSTRA, sf("swish"), 0.6),
                   (MOSTRA + 0.3, sf("ping"), 0.6), (fermo, sf("tapestop"), 0.5), (fermo + 0.35, sf("horn"), 0.5)],
            "8b": [(67.95 + 1.0 * j, X.tonfo(40 + j, 350), 0.7) for j in range(3)], "8c": [(72.02, sf("scratch"), 0.6), (APPARE, sf("pop"), 0.6), (75.1, sf("choir"), 0.6), (75.2, sf("sparkle"), 0.8), (ROTTA, sf("click"), 1.3),
                   (ROTTA + 0.45, sf("clink"), 0.7), (ROTTA + 0.1, sf("sadviolin"), 0.35)]}


PLAN = [("1a", 0), ("1a3", 1), ("1c", 3), ("2a", 1), ("2b", 3), ("3a", 1), ("3b", 2), ("4a", 1), ("4b", 2), ("4c", 3), ("5b2", 5), ("6a", 2), ("7a2", 3), ("y1", 1), ("y2", 6), ("yd", 2), ("8b", 1), ("8c", 3), ("9a", 0), ("10a", 6), ("10b", 2),
        ("f1", 5), ("f2", 1), ("10c", 0)]
