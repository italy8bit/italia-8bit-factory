"""PROOF di "Columbus" (verticale, inglese, durata dalla voce: circa 56 s): tutto il video fotogramma per fotogramma, come sarà nel render finale.
Muto di musica (decisione di Giulio): c'è solo la voce (Alex am_michael, marinai am_onyx e am_fenrir).

    python3 -m tools.proof_columbus tutto          # palette, 4 pezzi in parallelo, audio, montaggio, foglio, QA
    python3 -m tools.proof_columbus prova 1.0 50.6 # solo alcuni istanti -> output/columbus/proof_prova.png
    python3 -m tools.proof_columbus parte 0 300    # un pezzo (PNG in output/columbus/_proof/)

Pipeline V3: mondo 3D (camera per fotogramma) -> stabilizzatore -> cielo + grade + palette FISSA per tutto il video
-> marinai (sempre dietro) e Alex 2.5D col costume approvato e la luce della scena -> sottotitoli, didascalie, firma
(livello separato) -> 3x -> MP4. Loop: l'ultimo fotogramma scende sull'acqua dove parte il primo.
Regia e scelte: docs/scripts/columbus_storyboard.md.
"""
from __future__ import annotations

import dataclasses
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image

from characters import alex_anim as AA
from characters import alex_costumi as AC
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import npc_base as NB
from characters import npc_marinai as MA
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.world_video import anim_time, finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools.prova_columbus import FLOTTA, ISOLA, LT_ISOLA
from tools.storyboard_columbus import grafica
from tools.storyboard_who_is_alex import ALTEZZA_M, NPC_M, PX_K1, proietta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 360, 640, 30
OUT = os.path.join(ROOT, "output", "columbus")
TMP = os.path.join(OUT, "_proof")
VOCE = os.path.join(ROOT, "audio", "voice", "columbus", "voce.wav")
_VOX = json.load(open(os.path.join(ROOT, "audio", "voice", "columbus", "pezzi.json")))
PEZZI = _VOX["pezzi"]
DUR = float(_VOX["durata"])                        # montaggio dinamico: la durata nasce dalla voce (Giulio, 14/12)
N = int(round(DUR * FPS))
P = DUR / max(1, round(DUR / 9))                   # periodo d'ambiente: giri interi nella durata (loop esatto)
PAL = B.palette("notte", eyes="verde")

PONTE = (1.3, 0.61, -0.4)                          # sul ponte della nao (coordinate della nave, senza sollevamento)
SPIAGGIA = (35.2, 0.05, 9.0)
ISOLA_V = dict(ISOLA, villaggio={"a": 0.6})
LT_HOOK = {"front": -0.5, "side": 0.3, "elev": 9}
GEN, PALOS = (7.31, -9.41), (-5.65, -2.2)          # Genova e Palos sulla mappa (xy() di mappa_1492.js)


def pz(sc, k=0):
    """(inizio, fine) del k-esimo pezzo di voce della scena sc."""
    p = [x for x in PEZZI if x["scena"] == sc][k]
    return p["inizio"], p["fine"]


def T0(sc):
    return 0.0 if sc == 1 else round(pz(sc)[0] - 0.3, 3)


def C(eye, target, mm):
    return {"eye": list(eye), "target": list(target), "mm": mm}


def orbita(c, gradi, centro):
    """Ruota l'occhio della camera attorno al centro (asse verticale)."""
    a = math.radians(gradi)
    dx, dz = c["eye"][0] - centro[0], c["eye"][2] - centro[2]
    return C((centro[0] + dx * math.cos(a) - dz * math.sin(a), c["eye"][1], centro[2] + dx * math.sin(a) + dz * math.cos(a)),
             c["target"], c["mm"])


def lift(s):
    """Quanto la nave sta sopra il mare (stessa formula di world/places/oceano.js)."""
    w = s["w"]
    return 0.25 + 0.8 * 0.775 * (1 + 2.2 * s.get("storm", 0)) * w.get("calm", 1)


HOOK = C((2.5, 11.0, 11.0), (1.3, 1.6, -0.4), 22)  # primo e ultimo fotogramma: dall'alto sulla nave (foglio montaggio dinamico)
# sole fisso per prima e ultima scena (loop): stessa direzione di riferimento della camera iniziale
SOLE_HOOK = [HOOK["target"][0] - HOOK["eye"][0], HOOK["target"][2] - HOOK["eye"][2]]
MEDIO1 = C((5.4, 3.0, 1.4), (1.3, 1.9, -0.4), 30)
CU5 = C((5.6, 2.3, 2.4), (1.3, 1.95, -0.4), 34)
CU6 = C((6.0, 2.5, 4.0), (1.3, 1.8, -0.4), 30)
CU10 = C((30.5, 2.8, 8.2), (35.2, 1.55, 9.0), 34)

# Braccia (vista davanti: sinistra e destra dello schermo)
FIANCO = M.FIANCO
STOP = M.Arm(-25, -50, "palmo", front=True)
TA_DA = M.Arm(28, -20, "aperta", wrist=-40)
TA_DA_SU = M.Arm(-15, -30, "aperta", wrist=-30)

# Ogni scena: tempi (dalla voce), cielo, luce di Alex, mondo, camera (t, camera, curva del tratto che ARRIVA alla
# chiave: "io" morbida, "out" parte veloce, "in" arriva veloce), Alex, NPC, didascalia. nave=True: camera e piedi
# salgono con la nave. Regola: niente tempi morti, una mossa di camera nuova ogni 1-2 s.
a2, b2 = pz(2, 0), pz(2, 1)
a3 = [pz(3, k) for k in range(4)]
a8 = [pz(8, k) for k in range(3)]
SCENE = [
    dict(n=1, a=0, b=T0(2), sky="alba", luce="alba_mare", w={"lightTweak": LT_HOOK, "sunFwd": SOLE_HOOK}, nave=True,
         cam=[(0, HOOK, "io"), (0.5, MEDIO1, "io"), (pz(1, 1)[0], dict(MEDIO1, mm=33), "io"),
              (pz(1, 1)[0] + 0.7, orbita(dict(MEDIO1, mm=36), 16, PONTE), "io"), (T0(2), orbita(dict(MEDIO1, mm=38), 20, PONTE), "io")],
         alex=dict(p="ponte", vis=[(0.3, 99)], vista=[(0, "34")], expr=[(0, "sicuro"), (pz(1, 1)[0] + 0.8, "capisci")])),
    dict(n=2, a=T0(2), b=T0(3), sky="giorno", luce=None, w={"place": "mappa_1492", "nasa": True},
         cam=[(T0(2), C((0, 72, 14), (0, 0, -6), 30), "io"), (T0(2) + 0.6, C((1, 60, 10), (1, 0, -6), 30), "io"),
              (a2[1] - 1.0, C((GEN[0], 15, GEN[1] + 4.2), (GEN[0], 0, GEN[1]), 30), "io"),
              (b2[0] + 0.2, C((GEN[0] - 0.4, 13, GEN[1] + 3.8), (GEN[0], 0, GEN[1]), 30), "io"),
              (b2[0] + 1.1, C((PALOS[0], 14, PALOS[1] + 4.0), (PALOS[0], 0, PALOS[1]), 30), "io"),
              (b2[0] + 2.0, C((PALOS[0] - 1, 15, PALOS[1] + 4.2), (PALOS[0] - 1, 0, PALOS[1]), 30), "io"),
              (T0(3), C((-17, 34, 8), (-19, 0, -2), 30), "io")],
         pins={"genova": a2[1] - 1.0, "palos": b2[0] + 1.1}, route=(b2[0] + 1.4, T0(3)),
         etichette=[("GENOA", (GEN[0], 1.4, GEN[1]), a2[1] - 0.9), ("PALOS", (PALOS[0], 1.4, PALOS[1]), b2[0] + 1.2)],
         cap=("1492 · WESTWARD EXPEDITION", T0(2) + 0.1, a2[1] - 1.0)),
    dict(n=3, a=T0(3), b=T0(4), sky="giorno", luce="giorno", w={"calm": 0.35, "porto": {"z": 14}, "ships": FLOTTA[:1]}, nave=True,
         cam=[(T0(3), C((-10, 30, -30), (0, 2, 8), 26), "io"), (T0(3) + 0.9, C((9.0, 3.6, -8), (1.0, 1.7, 0.3), 28), "out"),
              (a3[1][0] + 0.6, C((8.0, 3.3, -9.6), (0.6, 1.7, 0.3), 28), "io"),
              (a3[2][0], C((7.6, 3.2, -7.0), (1.0, 1.7, 0.3), 29), "io"), (a3[2][0] + 0.45, C((5.0, 2.4, -3.8), (1.3, 1.9, -0.4), 32), "io"),
              (T0(4), C((4.6, 2.4, -3.4), (1.3, 1.9, -0.4), 34), "io")],
         alex=dict(p="ponte", vis=[(T0(3) + 0.5, 99)], vista=[(0, "34")],
                   expr=[(0, "sorriso vero"), (a3[2][0], "sicuro"), (a3[3][0] - 0.1, "capisci")]),
         npc=[("nostromo", (-2.2, 0.61, 1.4)), ("mozzo", (-0.6, 0.61, 1.9))],
         cap=("PALOS, SPAIN", T0(3) + 0.1, a3[1][1])),
    dict(n=4, a=T0(4), b=T0(5), sky="giorno", luce="giorno", w={"porto": {"z": 150}, "ships": FLOTTA[:1]}, nave=True,
         cam=[(T0(4), C((1.6, 2.6, -5.6), (1.3, 1.8, 8.0), 28), "io"), (pz(4, 1)[0] - 0.2, C((-1.2, 2.8, -5.4), (4.5, 1.6, 8.0), 28), "io"),
              (T0(5), C((-2.5, 9, -9.5), (1.3, 0.6, 6), 26), "io")],
         alex=dict(p="ponte", vis=[(0, 99)], vista=[(0, "dietro")], expr=[(0, "sicuro")])),
    dict(n=5, a=T0(5), b=T0(6), sky="giorno", luce="giorno", w={}, nave=True,
         cam=[(T0(5), C((30, 40, 52), (-10, 0, -2), 28), "io"), (T0(5) + 0.9, C((14, 6, 10), (1.3, 1.7, -0.4), 30), "in"),
              (T0(5) + 1.3, CU5, "out"), (pz(5, 2)[0] - 0.1, dict(CU5, mm=36), "io"), (pz(5, 2)[0] + 0.2, dict(CU5, mm=46), "out"),
              (T0(6), dict(CU5, mm=47), "io")],
         alex=dict(p="ponte", vis=[(T0(5) + 0.7, 99)], vista=[(0, "davanti")], expr=[(0, "sicuro"), (pz(5, 2)[0] - 0.3, "capisci")],
                   arms=[(0, FIANCO, FIANCO), (pz(5)[0], STOP, FIANCO), (pz(5, 1)[0] + 0.3, FIANCO, FIANCO),
                         (pz(5, 2)[0], FIANCO, TA_DA), (T0(6) - 0.2, FIANCO, FIANCO)])),
    dict(n=6, a=T0(6), b=T0(7), sky="tempesta", storm=1, luce="tempesta", w={"calm": 0.6}, nave=True,
         cam=[(T0(6), C((8.5, 3.0, 6.5), (1.3, 1.6, -0.4), 28), "io"), (T0(6) + 0.8, CU6, "out"),
              (pz(6, 2)[0] - 0.1, dict(CU6, mm=32), "io"), (pz(6, 2)[0] + 0.25, dict(CU6, mm=40), "out"), (T0(7), dict(CU6, mm=41), "io")],
         alex=dict(p="ponte", vis=[(0, 99)], vista=[(0, "davanti")],
                   expr=[(0, "preoccupato"), (pz(6, 1)[0] - 0.1, "sicuro"), (pz(6, 2)[0] - 0.2, "capisci")]),
         npc=[("marinaio", (-1.5, 0.61, -0.2)), ("marinaio2", (-0.6, 0.61, -3.4))]),
    dict(n=7, a=T0(7), b=T0(8), sky="giorno", luce="giorno", nave=True,
         w={"calm": 0.4, "uccelli": {"x": 20, "y": 6, "z": 10, "r": 5, "n": 5}, "ramo": [16, 8]},
         cam=[(T0(7), C((34, 3, 22), (20, 5.4, 10), 30), "io"), (T0(7) + 1.0, C((33, 3, 21), (20, 6.6, 10), 33), "io"),
              (T0(7) + 1.05, C((19, 2.6, 11), (16, 0, 8), 30), "io"), (pz(7, 1)[0] - 0.05, C((18.2, 2.1, 10.2), (16, 0, 8), 33), "io"),
              (pz(7, 1)[0], C((6.2, 1.4, 3.4), (1.3, 2.2, -0.4), 27), "io"), (T0(8), C((5.4, 1.4, 2.9), (1.3, 2.2, -0.4), 30), "io")],
         alex=dict(p="ponte", vis=[(pz(7, 1)[0], 99)], vista=[(0, "34")], expr=[(0, "sorpreso")])),
    dict(n=8, a=T0(8), b=T0(9), sky="notte", luce="notte_lanterna", nave=True,
         w={"lanterna": [2.4, 1.4, -1.1], "island": {"x": 150, "z": -14, "r": 36, "villaggio": {"a": 3.1}}},
         cam=[(T0(8), dict(CU6, mm=28), "io"), (a8[0][1], dict(CU6, mm=31), "io"),
              (a8[0][1] + 0.3, C((6.0, 3.6, 3.0), (150, 3, -14), 30), "in"), (a8[1][0] - 0.1, C((6.0, 3.6, 3.0), (150, 3, -14), 80), "out"),
              (a8[1][0] - 0.05, CU5, "io"), (a8[2][0], dict(CU5, mm=36), "io"), (T0(9), dict(CU5, mm=40), "out")],
         alex=dict(p="ponte", vis=[(0, a8[0][1] + 0.1), (a8[1][0] - 0.05, 99)], vista=[(0, "davanti")],
                   expr=[(0, "sorpreso"), (a8[1][0] + 0.3, "sorriso vero"), (a8[2][1], "capisci")],
                   arms=[(0, FIANCO, FIANCO), (a8[2][0], TA_DA, FIANCO), (T0(9) - 0.2, FIANCO, FIANCO)]),
         npc=[("marinaio2", (-1.5, 0.61, -0.2))]),
    dict(n=9, a=T0(9), b=T0(10), sky="alba", luce="alba_mare", w={"ships": [], "island": ISOLA_V, "lightTweak": LT_ISOLA},
         cam=[(T0(9), C((66, 9, 50), (14, 1, 10), 26), "io"), (T0(9) + 1.8, C((54, 5, 32), (16, 1.5, 10), 26), "io"),
              (pz(9, 1)[0] + 0.3, C((46, 1.4, 14), (30, 2.0, 9), 28), "out"), (pz(9, 3)[0], C((45, 1.8, 8), (31, 1.9, 9), 30), "io"),
              (T0(10), C((44, 2.0, 4.5), (32, 1.9, 9), 31), "io")],
         alex=dict(p=SPIAGGIA, vis=[(pz(9, 1)[0] + 0.2, 99)], vista=[(0, "34")], expr=[(0, "sicuro"), (pz(9, 3)[0], "capisci")]),
         cap=("GUANAHANI, 12 OCTOBER 1492", T0(9) + 0.1, pz(9, 2)[1])),
    dict(n=10, a=T0(10), b=DUR - 1.0, sky="alba", luce="alba_mare", w={"ships": [], "island": ISOLA_V, "lightTweak": LT_ISOLA},
         cam=[(T0(10), dict(CU10, mm=30), "io"), (pz(10, 1)[0], dict(CU10, mm=33), "io"), (pz(10, 1)[0] + 0.5, dict(CU10, mm=38), "out"),
              (DUR - 1.0, orbita(dict(CU10, mm=40), -10, SPIAGGIA), "io")],
         alex=dict(p=SPIAGGIA, vis=[(0, 99)], vista=[(0, "davanti")],
                   expr=[(0, "sicuro"), (pz(10, 1)[0], "capisci"), (pz(10, 2)[1] + 0.05, "occhiolino"), (DUR - 1.3, "capisci")],
                   arms=[(0, FIANCO, FIANCO), (pz(10, 1)[0] + 0.4, FIANCO, TA_DA_SU), (pz(10, 2)[0], FIANCO, FIANCO)])),
    # chiusura del loop: stesso mondo del fotogramma 0, la camera scende sull'acqua dove parte il video
    dict(n=11, a=DUR - 1.0, b=DUR, sky="alba", luce="alba_mare", w={"lightTweak": LT_HOOK, "sunFwd": SOLE_HOOK}, nave=True,
         cam=[(DUR - 1.0, C((16, 9, 12), (3.0, 2.0, -0.2), 26), "io"), ((N - 1) / FPS, HOOK, "in")]),
]


def scena(t):
    for s in SCENE:
        if s["a"] <= t < s["b"]:
            return s
    return SCENE[-1]


def _curva(u, c):
    u = min(1.0, max(0.0, u))
    if c == "out":
        return 1 - (1 - u) ** 2
    if c == "in":
        return u * u
    return u * u * (3 - 2 * u)


def camera(t):
    s = scena(t)
    c = _camera(s, t)
    if s.get("nave"):
        L = lift(s)
        c = {"eye": [c["eye"][0], c["eye"][1] + L, c["eye"][2]], "target": [c["target"][0], c["target"][1] + L, c["target"][2]], "mm": c["mm"]}
    return c


def _camera(s, t):
    keys = s["cam"]
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, ca, _), (tb, cb, cv) in zip(keys, keys[1:]):
        if t <= tb:
            u = _curva((t - ta) / max(1e-6, tb - ta), cv)
            L = lambda a, b: [x + (y - x) * u for x, y in zip(a, b)]  # noqa: E731
            return {"eye": L(ca["eye"], cb["eye"]), "target": L(ca["target"], cb["target"]), "mm": ca["mm"] + (cb["mm"] - ca["mm"]) * u}
    return keys[-1][1]


def chiave(keys, t):
    v = keys[0][1]
    for tt, x in keys:
        if tt <= t:
            v = x
    return v


def visibile(vis, t):
    return any(a <= t < b for a, b in vis)


def ponte(tau, s):
    """Piedi di Alex sul ponte della nao che dondola (stessa formula di world/lib/nave.js)."""
    a = 2 * math.pi * (tau / P)
    rx, rz, hy = 0.035 * math.sin(a), 0.02 * math.sin(2 * a + 0.7), 0.18 * math.sin(2 * a + 1.3)
    x, y, z = PONTE
    x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)        # Rz
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)        # Rx
    return (x, y + hy + lift(s), z)


def lampo(t):
    ph = (t % P) - 0.62 * P
    return 0 <= ph < 2 / 30 or 3 / 30 <= ph < 4 / 30


# ---------------------------------------------------------------- spec del mondo per scena
def spec_of(s):
    w3 = dict({"place": "oceano", "loop_period": P, "ships": FLOTTA, "storm": s.get("storm", 0)}, **s["w"])
    if "lanterna" in w3:
        x, y, z = w3["lanterna"]
        w3["lanterna"] = [x, y + lift(s), z]
    if "pins" in s:
        w3["pinFrames"] = {k: int(v * FPS) for k, v in s["pins"].items()}
    w3["camFrames"] = [camera(i / FPS) if s["a"] <= i / FPS < s["b"] else s["cam"][0][1] for i in range(N)]
    if "route" in s:
        r0, r1 = s["route"]
        w3["routeFrames"] = [round(min(1.0, max(0.02, (i / FPS - r0) / (r1 - r0))), 4) for i in range(N)]
    return {"name": f"columbus_{s['n']}", "style": "v3", "lang": "en", "bpm": 120, "hud": False, "audio": False,
            "sky": s["sky"], "world3d": w3, "scenes": [{"name": "s", "duration": DUR, "subtitle": [], "events": []}]}


# ---------------------------------------------------------------- voce: bocche e sottotitoli
def bocche():
    with wave.open(VOCE) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch).mean(1) / 32768
    hop = sr // FPS
    env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if (i + 1) * hop <= len(x) else 0.0 for i in range(N)])
    ref = np.percentile(env[env > 1e-4], 90)
    lv = np.where(env < 0.12 * ref, 0, np.where(env < 0.5 * ref, 1, 2))
    lv[1::2] = lv[0::2][:len(lv[1::2])]                      # ogni apertura resta 2 fotogrammi
    chi = {}
    for p in PEZZI:
        for i in range(int(p["inizio"] * FPS), min(N, int(p["fine"] * FPS) + 1)):
            chi[i] = p["voce"]
    return lv, chi


def sottotitolo(t):
    for k, p in enumerate(PEZZI):
        fine = min(p["fine"] + 0.8, PEZZI[k + 1]["inizio"] - 0.05) if k + 1 < len(PEZZI) else p["fine"] + 0.8
        if p["inizio"] - 0.1 <= t < fine:
            return p["testo"]
    return ""


# ---------------------------------------------------------------- personaggi e grafica
def ombra(fr, x, sy, k):
    yy, xx = np.ogrid[:H, :W]
    m = ((xx - x) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
    fr[m] = (fr[m].astype(np.float32) * 0.62).astype(np.uint8)


def _mix(a, b, u):
    if u >= 1 or a is b:
        return b
    if a.hand != b.hand or a.front != b.front:
        return a if u < 0.5 else b
    L = lambda p, q: p + (q - p) * u                         # noqa: E731
    return dataclasses.replace(b, a1=L(a.a1, b.a1), a2=L(a.a2, b.a2), wrist=L(a.wrist, b.wrist),
                               roll=L(a.roll, b.roll), f1=L(a.f1, b.f1), f2=L(a.f2, b.f2))


def braccia(keys, t, dur=0.18):
    out = []
    for j in (1, 2):
        prev, cur, tk = keys[0][j], keys[0][j], keys[0][0]
        for n, kk in enumerate(keys):
            if kk[0] <= t:
                prev, cur, tk = (keys[n - 1][j] if n else kk[j]), kk[j], kk[0]
        u = min(1.0, max(0.0, (t - tk) / dur))
        out.append(_mix(prev, cur, u * u * (3 - 2 * u)))
    return out


def profondita(raw):
    """Profondità del mondo 3D (m dalla camera) alla risoluzione nativa 360x640: il più vicino dei pixel coperti."""
    d = (raw[..., 0].astype(np.float32) * 256 + raw[..., 1]) / 65535 * 300
    h, w = d.shape
    ys = (np.arange(H) * h / H).astype(int)
    xs = (np.arange(W) * w / W).astype(int)
    y2, x2 = np.minimum(ys + 1, h - 1), np.minimum(xs + 1, w - 1)
    return np.minimum.reduce([d[ys][:, xs], d[y2][:, xs], d[ys][:, x2], d[y2][:, x2]])


def zcam(cam, p):
    e = np.array(cam["eye"], float)
    fw = np.array(cam["target"], float) - e
    return float((np.asarray(p, float) - e) @ (fw / np.linalg.norm(fw)))


def _davanti(out, prima, m, depth, z):
    """Regola della profondità (Bibbia 2.12): dove il mondo è più vicino del personaggio, torna il mondo."""
    if depth is None:
        return out
    cov = m & (depth < z - 0.35)
    out[cov] = prima[cov]
    return out


def disegna(i, fin, lv, chi, depth=None):
    t = i / FPS
    s = scena(t)
    cam = camera(t)
    fr = fin.copy()
    tau = anim_time(spec_of_cache(s), t)
    yy, xx = np.ogrid[:H, :W]
    for nome, p in s.get("npc", []):                         # NPC sempre dietro Alex: prima loro
        q = (p[0], ponte(tau, s)[1] - PONTE[1] + p[1], p[2])
        sx, sy, pxm = proietta(cam, q)
        if not (-60 < sx < W + 60):
            continue
        k = NPC_M * pxm
        F = NB.Fig(W, H)
        F.rgb[:] = fr
        voce = {"marinaio": "am_onyx", "marinaio2": "am_fenrir"}.get(nome)
        talk = int(lv[i]) + 1 if lv[i] and chi.get(i) == voce else 0
        MA.draw(F, nome, int(round(sx)), int(round(sy)), k, "davanti", MA.palpebra(i, nome), min(3, talk),
                round(MA.fluttua(i, nome) * k / 2.0) / k)
        m = np.any(F.rgb != fr, axis=-1)
        fr = _davanti(F.rgb.copy(), fr, m, depth, zcam(cam, q))
    al = s.get("alex")
    if al and visibile(al["vis"], t):
        p = ponte(tau, s) if al["p"] == "ponte" else al["p"]
        sx, sy, pxm = proietta(cam, p)
        k = ALTEZZA_M * pxm / PX_K1
        x, g = int(round(sx)), int(round(sy))
        if -80 < x < W + 80 and 0 < g < H + 400:              # fuori quadro: niente Alex
            vista, expr = chiave(al["vista"], t), chiave(al["expr"], t)
            op = {"talk": int(lv[i])} if lv[i] and chi.get(i) == "am_michael" else {}
            if "arms" in al and vista == "davanti":
                op["braccio sinistro"], op["braccio destro"] = braccia(al["arms"], t)
            prima = fr.copy()
            ombra(fr, x, sy, k)
            F = B.Fig(W, H, PAL)
            F.rgb[:] = fr
            F.alpha[:] = False
            AC.draw(F, x, g, k, vista, expr=expr, posa=AA.posa(vista, i, k), opzioni=op or None)
            luce = "lampo" if s["luce"] == "tempesta" and lampo(t) else s["luce"]
            sh = ((xx - x) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
            fr = _davanti(LU.grade(F.rgb, F.alpha, luce), prima, F.alpha | sh, depth, zcam(cam, p))
    for testo, q, t0 in s.get("etichette", []):              # nomi sulla mappa (livello grafico): sopra lo spillo
        if t >= t0:
            ex, ey, _ = proietta(cam, q)
            im = np.asarray(AF.render(testo, "cream", 1).convert("RGBA"))
            hop = 3 if t - t0 < 2 / FPS else 0
            x0, y0 = int(ex - im.shape[1] / 2), int(ey - im.shape[0] - 6 - hop)
            if 0 <= x0 and x0 + im.shape[1] <= W and 0 <= y0 and y0 + im.shape[0] <= H:
                a = im[..., 3:] / 255.0
                reg = fr[y0:y0 + im.shape[0], x0:x0 + im.shape[1]]
                reg[:] = (reg * (1 - a) + im[..., :3] * a).astype(np.uint8)
    cap = s.get("cap")
    grafica(fr, sottotitolo(t), cap[0] if cap and cap[1] <= t < cap[2] else None)
    return fr


_SPEC = {}


def spec_of_cache(s):
    if s["n"] not in _SPEC:
        _SPEC[s["n"]] = spec_of(s)
    return _SPEC[s["n"]]


# ---------------------------------------------------------------- palette, render, montaggio
def palette():
    from engine.web3d import frames
    imgs = []
    for s in SCENE:
        spec = spec_of_cache(s)
        ws, bd = world_spec(spec), sky_backdrop(spec)
        idx = list(range(int(s["a"] * FPS), int(s["b"] * FPS), 45)) or [int(s["a"] * FPS)]
        probe = dict(spec, _palette_probe=True)
        for i, raw in zip(idx, frames(ws, [(i / FPS, anim_time(spec, i / FPS)) for i in idx])):
            imgs.append(style_glow(put_sky(raw, bd, i / FPS), probe, noglow_mask(raw, spec)))
        print("  palette: scena", s["n"], flush=True)
    pal = median56(np.concatenate(imgs, axis=0))
    os.makedirs(TMP, exist_ok=True)
    json.dump(pal, open(os.path.join(TMP, "palette.json"), "w"))
    return pal


def corse(idx):
    out = []
    for i in idx:
        if out and out[-1][-1] == i - 1 and scena(out[-1][-1] / FPS) is scena(i / FPS):
            out[-1].append(i)
        else:
            out.append([i])
    return out


def con_alex(s):
    return bool(s.get("alex") or s.get("npc"))


def rendi(idx, salva):
    from engine.stabilize import Deflicker
    from engine.web3d import frames
    pal = json.load(open(os.path.join(TMP, "palette.json")))
    lv, chi = bocche()
    for run in corse(idx):
        s = scena(run[0] / FPS)
        spec = dict(spec_of_cache(s), _palette_v3=pal)
        ws, bd = world_spec(spec), sky_backdrop(spec)
        times = [(i / FPS, anim_time(spec, i / FPS)) for i in run]
        depths = [profondita(r) for r in frames(dict(ws, depthPass=True), times)] if con_alex(s) else [None] * len(run)
        stab, k = Deflicker(), 0

        def emit(raw):
            nonlocal k
            if raw is None:
                return
            i = run[k]
            salva(i, disegna(i, finish_frame(raw, spec, bd, i / FPS), lv, chi, depths[k]))
            k += 1

        for raw, i in zip(frames(ws, times), run):
            a, b = camera(i / FPS), camera((i + 1) / FPS)
            lento = np.linalg.norm(np.subtract(a["eye"], b["eye"])) < 0.06 and abs(a["mm"] - b["mm"]) < 0.2 \
                and np.linalg.norm(np.subtract(a["target"], b["target"])) < 0.15
            emit(stab.push(raw, None, bool(lento)))
        emit(stab.flush())


def salva_png(i, img):
    Image.fromarray(img).save(os.path.join(TMP, f"{i:04d}.png"))
    if i % 60 == 0:
        print(f"  fotogramma {i}", flush=True)


def audio():
    """Solo voce (niente musica per ora): durata esatta, micro-dissolvenze di 20 ms, -14 LUFS, picco sotto -1,5 dBTP."""
    out = os.path.join(TMP, "audio.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VOCE, "-af",
                    f"apad,atrim=0:{DUR},afade=t=in:d=0.02,afade=t=out:st={DUR - 0.02}:d=0.02,"
                    "loudnorm=I=-13.4:TP=-2.2:LRA=9,volume=1.6dB", "-ar", "48000", "-ac", "2", out], check=True)
    return out


def monta(nome="proof_columbus"):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    out = os.path.join(OUT, f"{nome}.mp4")
    wr = VideoWriter(out, FPS, audio(), DUR, size=(W, H), scale=3)
    keys = []
    for i in range(N):
        img = np.asarray(Image.open(os.path.join(TMP, f"{i:04d}.png")).convert("RGB"))
        wr.write(img)
        if i % 15 == 0 or i == N - 1:
            keys.append((i / FPS, img))
    wr.close()
    contact_sheet(keys, os.path.join(OUT, f"{nome}_contact.png"), cols=12,
                  title=f"Columbus - proof ({DUR:.0f} s, un fotogramma ogni 0,5 s)")
    print("  scritto", out)
    return out


def prova(tempi):
    """Alcuni istanti, senza stabilizzatore: un foglio PNG per controllare in fretta."""
    from engine.web3d import frames
    if not os.path.exists(os.path.join(TMP, "palette.json")):
        palette()
    pal = json.load(open(os.path.join(TMP, "palette.json")))
    lv, chi = bocche()
    tiles = []
    for t in tempi:
        i = int(round(t * FPS))
        s = scena(i / FPS)
        spec = dict(spec_of_cache(s), _palette_v3=pal)
        tt = [(i / FPS, anim_time(spec, i / FPS))]
        raw = next(iter(frames(world_spec(spec), tt)))
        dp = profondita(next(iter(frames(dict(world_spec(spec), depthPass=True), tt)))) if con_alex(s) else None
        tiles.append(disegna(i, finish_frame(raw, spec, sky_backdrop(spec), i / FPS), lv, chi, dp))
    sh = np.concatenate([np.pad(x, ((0, 0), (0, 6), (0, 0))) for x in tiles], axis=1)
    Image.fromarray(sh).save(os.path.join(OUT, "proof_prova.png"))
    print(os.path.join(OUT, "proof_prova.png"))


def main(argv):
    os.makedirs(TMP, exist_ok=True)
    cmd = argv[0] if argv else "tutto"
    if cmd == "palette":
        palette()
    elif cmd == "prova":
        prova([float(x) for x in argv[1:]])
    elif cmd == "parte":
        rendi(range(int(argv[1]), int(argv[2])), salva_png)
    elif cmd == "monta":
        out = monta()
        subprocess.run([sys.executable, "-m", "engine.qa", out], cwd=ROOT)
    elif cmd == "tutto":
        palette()
        parti = 4
        cuts = [round(N * j / parti) for j in range(parti + 1)]
        procs = [subprocess.Popen([sys.executable, "-m", "tools.proof_columbus", "parte", str(a), str(b)], cwd=ROOT,
                                  stdout=open(os.path.join(TMP, f"log_{a}.txt"), "w"), stderr=subprocess.STDOUT)
                 for a, b in zip(cuts, cuts[1:])]
        for p in procs:
            p.wait()
        out = monta()
        subprocess.run([sys.executable, "-m", "engine.qa", out], cwd=ROOT)


if __name__ == "__main__":
    main(sys.argv[1:])
