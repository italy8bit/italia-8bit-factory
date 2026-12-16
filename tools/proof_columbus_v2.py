"""PROOF di "Columbus" v2 (dialogo di Giulio del 15/12, Alex + Spicchio, inglese, 97 s) - PROVA.
Storyboard approvato: docs/scripts/columbus_v2_storyboard.md. Niente musica (decisione di Giulio): voce + effetti
(whoosh a ogni whip-pan, pop a ogni scritta grande), come nel foglio "montaggio dinamico".

    python3 -m tools.proof_columbus_v2 tutto          # palette, 4 pezzi in parallelo, audio, montaggio, foglio, QA
    python3 -m tools.proof_columbus_v2 prova 1.0 50.6 # solo alcuni istanti -> output/columbus/proof_v2_prova.png
    python3 -m tools.proof_columbus_v2 parte 0 300    # un pezzo (PNG in output/columbus/_proof_v2/)

Pipeline V3: mondo 3D (camera per fotogramma, whip-pan tra luoghi) -> stabilizzatore -> cielo + grade + palette
FISSA -> marinai (dietro), Alex 2.5D (costume approvato, luce della scena, profondità), Spicchio (sempre dietro Alex,
vola) -> scia del whip-pan -> scritte grandi a tempo, nomi sulla mappa, sottotitoli, firma (livello separato) -> 3x.
Loop: l'ultimo fotogramma torna alla camera dall'alto del primo, con il sole fissato uguale (sunFwd).
"""
from __future__ import annotations

import json
import math
import os
import re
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
from characters import spicchio as SP
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.scene import hblur
from engine.world_video import anim_time, finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools.proof_columbus import _davanti, braccia, profondita, zcam
from tools.prova_columbus import ISOLA, LT_ISOLA
from engine.gfx import cerchio_parlante as CER
from tools.storyboard_columbus import grafica
from tools.storyboard_who_is_alex import ALTEZZA_M, NPC_M, PX_K1, proietta

TESORO = bool(os.environ.get("COLUMBUS_PERGAMENA"))         # PROVA 17/12: tutto in stile "carta del tesoro" del 1400
if TESORO:
    from engine.gfx import tesoro_font as AF                 # titoli e scritte pop col font TESORO

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 360, 640, 30
OUT = os.path.join(ROOT, "output", "columbus")
TMP = os.path.join(OUT, "_proof_v2_pergamena" if os.environ.get("COLUMBUS_PERGAMENA") else "_proof_v2")
VOCE = os.path.join(ROOT, "audio", "voice", "columbus_v2", "voce.wav")
_VOX = json.load(open(os.path.join(ROOT, "audio", "voice", "columbus_v2", "pezzi.json")))
V = _VOX["pezzi"]
DUR = float(_VOX["durata"])
N = int(round(DUR * FPS))
P = DUR / max(1, round(DUR / 9))                   # periodo d'ambiente: giri interi nella durata (loop esatto)
PAL = B.palette("notte", eyes="verde")
ALEX, SPI = "am_michael", "af_nicole"
KX = math.cos(math.radians(35))


def xy(lon, lat):
    return lon * KX, -(lat - 35)


def C(eye, target, mm):
    return {"eye": list(eye), "target": list(target), "mm": mm}


def a(i):
    return V[i]["inizio"]


def b(i):
    return V[i]["fine"]


def parola(i, w):
    """Istante (stimato) in cui si dice la parola w nella battuta i: proporzione dei caratteri."""
    t = re.sub(r"^SPICCHIO: ", "", V[i]["testo"]).replace("*", "")
    k = t.lower().find(w.lower())
    return a(i) + (b(i) - a(i)) * max(0, k) / max(1, len(t))


# ---------------------------------------------------------------- luoghi, punti, camere fisse
GEN, PALOS, BAH = xy(8.93, 44.41), xy(-6.9, 37.2), xy(-74.5, 24.1)
SPIAGGIA = (35.2, 0.05, 9.0)
ISOLA_V = dict(ISOLA, villaggio={"a": 0.6})
LT_HOOK = {"front": -0.5, "side": 0.3, "elev": 9}
CALMA_HOOK = 0.7
TAVOLA = {"x": 0.1, "z": 0.95, "ry": 0.08}
LONTANE = [{"tipo": "nao", "x": -30, "z": -95, "ry": 0.3}, {"tipo": "caravella", "x": 8, "z": -120, "ry": -0.2},
           {"tipo": "caravella", "x": 34, "z": -100, "ry": 0.15}]
NAVI = [{"tipo": "nao", "x": 0, "z": 0, "ry": 0}, {"tipo": "caravella", "x": -26, "z": -22, "ry": 0.05, "phase": 0.33},
        {"tipo": "caravella", "x": -40, "z": 12, "ry": -0.04, "phase": 0.66}]
PONTE = (1.3, 0.61, -0.4)
SPI_MARE = (-1.7, 0.0, -2.6)                       # Spicchio vola dietro Alex, sopra l'acqua

ALTO = C((3.0, 13.0, 12.0), (0.0, 0.2, 0.0), 22)   # primo e ultimo fotogramma: dall'alto sul naufrago
HOOK = C((1.0, 1.7, 5.4), (0.2, 0.55, 0.0), 28)
CU_ACQUA = C((0.45, 1.45, 3.0), (0.0, 0.85, 0.0), 34)
SU_SPI = C((-0.4, 1.7, 2.2), (-1.7, 1.25, -2.6), 30)
SOLE_HOOK = [ALTO["target"][0] - ALTO["eye"][0], ALTO["target"][2] - ALTO["eye"][2]]
CU_PONTE = C((5.6, 2.3, 2.4), (1.3, 1.95, -0.4), 34)
TEMP = C((6.4, 3.1, 4.2), (1.3, 2.3, -0.4), 30)
CU_SPIAGGIA = C((30.5, 2.8, 8.2), (35.2, 1.55, 9.0), 34)
VIA_HOOK = C((0.6, 3.4, 6.4), (0.0, 1.6, -60.0), 26)   # la camera lascia i due e guarda l'orizzonte
MAPPA_PAYOFF = C((-60, 58, 26), (-55, 0, 2), 30)

FIANCO = M.FIANCO
STOP = M.Arm(-25, -50, "palmo", front=True)
TA_DA = M.Arm(28, -20, "aperta", wrist=-40)
TA_DA_SU = M.Arm(-15, -30, "aperta", wrist=-30)


def T(i):
    """Inizio di una scena: 0,3 s prima della sua prima battuta."""
    return round(a(i) - 0.3, 3)


SUFF = parola(38, "suffering") - 0.35
CONQ = parola(38, "conquest") - 0.1

# Ogni scena: tempi, luogo e mondo, cielo, luce di Alex, camera (t, camera, curva del tratto che ARRIVA alla chiave),
# Alex, Spicchio, NPC, scritte grandi, nomi sulla mappa, didascalia, entrata ("whip" | "taglio").
SCENE = [
    dict(n=1, a=0.0, b=T(4), sky="alba", luce="alba_mare", entra="taglio",
         w={"ships": LONTANE, "tavola": TAVOLA, "calm": CALMA_HOOK, "lightTweak": LT_HOOK, "sunFwd": SOLE_HOOK},
         # 17/12 (Giulio): Alex serio e spaventato, Spicchio spaventata, Alex tranquillo; poi la camera lascia i due e
         # va verso l'orizzonte (le tre navi lontane), e da lì il whip sulla mappa.
         cam=[(0, ALTO, "io"), (0.5, HOOK, "io"), (parola(1, "no idea"), dict(HOOK, mm=30), "io"),
              (parola(1, "no idea") + 0.25, dict(HOOK, mm=34), "out"),
              (a(2) - 0.05, dict(HOOK, mm=34), "io"), (a(2) + 0.25, SU_SPI, "io"),
              (a(3) - 0.05, SU_SPI, "io"), (a(3) + 0.2, CU_ACQUA, "out"), (b(3) + 0.1, dict(CU_ACQUA, mm=36), "io"),
              (T(4), VIA_HOOK, "io")],
         alex=dict(p="acqua", vista=[(0, "davanti")],
                   expr=[(0, "preoccupato"), (a(3) - 0.05, "sicuro")],
                   arms=[(0, FIANCO, FIANCO)]),
         spi=dict(p=SPI_MARE, volo=0.8, vista="34", expr=[(0, "furba"), (a(2) - 0.1, "sorpresa"), (b(2) + 0.3, "furba")],
                  pose=[(0, "fianchi"), (a(2) - 0.1, "aperte"), (b(2) + 0.3, "fianchi")])),
    dict(n=2, a=T(4), b=T(10), sky="giorno", luce=None, entra="whip",
         w={"place": "mappa_1492", "nasa": True, "fleetAt": 0.0, "route": 0.0},
         cam=[(T(4), C((0, 72, 14), (0, 0, -6), 30), "io"), (T(4) + 0.6, C((GEN[0], 15, GEN[1] + 4.2), (GEN[0], 0, GEN[1]), 30), "io"),
              (a(5), C((GEN[0] - 0.4, 13, GEN[1] + 3.8), (GEN[0], 0, GEN[1]), 30), "io"),
              (a(5) + 0.3, C((GEN[0] - 0.4, 18, GEN[1] + 5), (GEN[0], 0, GEN[1]), 30), "out"),
              (a(6) - 0.05, C((GEN[0] - 0.4, 19, GEN[1] + 5.2), (GEN[0], 0, GEN[1]), 30), "io"),
              (a(6) + 0.3, C((GEN[0] - 1, 26, GEN[1] + 7), (GEN[0] - 1, 0, GEN[1] + 1), 30), "out"),
              (a(7) - 0.05, C((GEN[0] - 1.2, 27, GEN[1] + 7.2), (GEN[0] - 1.2, 0, GEN[1] + 1), 30), "io"),
              (a(7) + 0.3, C((-3, 30, 2), (-2, 0, -6), 30), "io"), (a(9), C((-3, 28, 1.6), (-2.5, 0, -6), 30), "io"),
              (a(9) + 0.3, C((-3, 22, 0.2), (-3, 0, -5.4), 30), "out"), (T(10), C((-3, 21, 0.0), (-3, 0, -5.4), 30), "io")],
         pins={"genova": T(4) + 0.6}, spagna=(parola(7, "spain"), parola(7, "spain") + 0.3),
         etichette=[("GENOA", (GEN[0], 1.4, GEN[1]), T(4) + 0.65)]),
    dict(n=3, a=T(10), b=T(14), sky="giorno", luce=None, entra="whip",
         w={"place": "mappa_1492"},
         cam=[(T(10), C((-52, 95, 36), (-48, 0, 2), 30), "io"), (b(11), C((-56, 88, 33), (-52, 0, 2), 30), "io"),
              (b(11) + 0.3, C((-70, 40, 30), (-70, 0, 14), 30), "out"), (a(13) - 0.05, C((-70, 38, 29), (-70, 0, 14), 30), "io"),
              (a(13) + 0.3, C((-38, 135, 48), (-34, 0, 4), 30), "out"), (T(14), C((-38, 140, 50), (-34, 0, 4), 30), "io")],
         route=(a(10) + 0.2, b(11)),
         etichette=[("ASIA?", (xy(-74.5, 24.1)[0], 1.4, xy(-74.5, 24.1)[1]), parola(10, "asia"))]),
    dict(n=4, a=T(14), b=T(15) + 0.15, sky="giorno", luce="giorno", entra="whip", nave=True,
         w={"calm": 0.35, "porto": {"z": 14}, "ships": NAVI[:1]},
         cam=[(T(14), C((-10, 30, -30), (0, 2, 8), 26), "io"), (T(14) + 0.5, C((9.0, 3.6, -8), (1.0, 1.7, 0.3), 28), "out"),
              (a(14) + 2.0, C((8.0, 3.3, -9.6), (0.6, 1.7, 0.3), 28), "io"), (T(15) + 0.15, C((7.0, 3.1, -7.0), (1.0, 1.8, 0.0), 30), "io")],
         alex=dict(p="ponte", vista=[(0, "34")], expr=[(0, "sorriso vero")]),
         npc=[("nostromo", (-2.2, 0.61, 1.4)), ("mozzo", (-0.6, 0.61, 1.9))],
         cap=("PALOS, SPAIN", T(14) + 0.1, b(14))),
    dict(n=5, a=T(15) + 0.15, b=T(16), sky="giorno", luce=None, entra="whip", w={"ships": NAVI},
         # 17/12 (Giulio): camera continua, grandangolo; ogni nave intera quando la nomina (Niña, Pinta, Santa María)
         cam=[(T(15) + 0.15, C((-30, 5.5, 44), (-40, 4.0, 12), 18), "io"), (parola(15, "niña") + 0.3, C((-29, 5.5, 42), (-40, 4.0, 12), 18), "io"),
              (parola(15, "pinta") + 0.1, C((-17, 5.5, 10), (-26, 4.0, -22), 18), "io"),
              (parola(15, "santa") + 0.1, C((10, 6.0, 34), (2.5, 4.5, 0), 18), "io"), (T(16), C((11, 6.0, 33), (2.5, 4.5, 0), 19), "io")]),
    dict(n=6, a=T(16), b=T(18), sky="tempesta", luce="tempesta", storm=1, entra="whip", nave=True,
         w={"calm": 0.6, "ships": NAVI},
         cam=[(T(16), C((40, 14, 30), (0, 3, 0), 26), "io"), (b(16) - 0.6, C((36, 12, 27), (0, 3, 0), 28), "io"),   # nave al centro
              (a(17) - 0.05, C((10, 4.4, 7.4), (1.3, 2.3, -0.4), 28), "out"), (a(17) + 0.25, TEMP, "out"), (T(18), dict(TEMP, mm=33), "io")],
         alex=dict(p="ponte", vista=[(0, "davanti")], expr=[(0, "preoccupato")])),
    dict(n=7, a=T(18), b=T(20), sky="notte", luce="notte_lanterna", entra="whip", nave=True,
         w={"lanterna": [2.4, 1.4, -1.1]},
         cam=[(T(18), C((6.2, 2.6, 4.2), (0.2, 1.8, -0.8), 26), "io"), (parola(18, "hope") + 0.25, C((5.2, 2.4, 3.6), (0.2, 1.7, -0.8), 30), "out"),
              (a(19) - 0.05, C((5.0, 2.4, 3.4), (0.2, 1.7, -0.8), 30), "io"), (a(19) + 0.25, CU_PONTE, "out"), (T(20), dict(CU_PONTE, mm=37), "io")],
         alex=dict(p="ponte", vis=[(a(19) + 0.05, 999)], vista=[(0, "davanti")], expr=[(0, "determinato")]),
         npc=[("marinaio", (-0.4, 0.61, -1.4)), ("marinaio2", (1.6, 0.61, -2.4)), ("nostromo", (0.4, 0.61, 0.3))],
         npc_fino=a(19) + 0.05),
    dict(n=8, a=T(20), b=T(22), sky="giorno", luce="giorno", entra="whip", nave=True, w={},
         cam=[(T(20), C((5.6, 2.3, 2.4), (1.3, 1.95, -0.4), 28), "io"), (parola(20, "brave") + 0.25, C((5.6, 2.3, 2.4), (1.3, 1.95, -0.4), 32), "out"),
              (parola(21, "turning") - 0.05, C((5.6, 2.3, 2.4), (1.3, 1.95, -0.4), 32), "io"),
              (parola(21, "turning") + 0.25, C((5.6, 2.3, 2.4), (1.3, 1.95, -0.4), 38), "out"), (T(22), C((5.6, 2.3, 2.4), (1.3, 1.95, -0.4), 39), "io")],
         alex=dict(p="ponte", vista=[(0, "34")], expr=[(0, "determinato"), (a(21), "capisci")])),
    dict(n=9, a=T(22), b=T(25), sky="alba", luce="alba_mare", entra="whip", nave=True,
         w={"island": {"x": 150, "z": -14, "r": 36, "villaggio": {"a": 3.1}}, "lightTweak": LT_ISOLA},
         cam=[(T(22), C((6.0, 3.6, 3.0), (150, 3, -14), 30), "io"), (a(23) - 0.05, C((6.0, 3.6, 3.0), (150, 3, -14), 34), "io"),
              (a(23) + 0.25, C((6.0, 3.6, 3.0), (150, 3, -14), 75), "out"), (a(24) - 0.05, C((6.0, 3.6, 3.0), (150, 3, -14), 78), "io"),
              (a(24) + 0.25, CU_PONTE, "out"), (T(25), dict(CU_PONTE, mm=36), "io")],
         alex=dict(p="ponte", vis=[(a(24) + 0.1, 999)], vista=[(0, "davanti")], expr=[(0, "sorriso vero")])),
    dict(n=10, a=T(25), b=T(29), sky="giorno", luce=None, entra="whip",
         w={"place": "mappa_1492", "nasa": True, "route": 1.0, "fleetAt": 0.97},
         cam=[(T(25), C((-40, 80, 30), (-38, 0, 6), 30), "io"), (parola(25, "caribbean") + 0.2, C((BAH[0] + 4, 34, BAH[1] + 9), (BAH[0] + 4, 0, BAH[1]), 30), "out"),
              (parola(26, "bahamas") - 0.05, C((BAH[0] + 3, 30, BAH[1] + 8), (BAH[0] + 3, 0, BAH[1]), 30), "io"),
              (parola(26, "bahamas") + 0.25, C((BAH[0] + 2, 22, BAH[1] + 6), (BAH[0] + 2, 0, BAH[1]), 30), "out"),
              (T(29), C((BAH[0] + 2, 19, BAH[1] + 5.4), (BAH[0] + 2, 0, BAH[1]), 30), "io")],
         pins={"palos": 0, "arrivo": parola(26, "bahamas")},
         etichette=[("BAHAMAS", (BAH[0], 1.4, BAH[1]), parola(26, "bahamas") + 0.05)]),
    dict(n=11, a=T(29), b=a(30) - 0.05, sky="giorno", luce=None, entra="whip",
         w={"place": "mappa_1492", "route": 1.0, "fleetAt": 0.97},
         cam=[(T(29), dict(MAPPA_PAYOFF, mm=28), "io"), (a(30) - 0.05, dict(MAPPA_PAYOFF, mm=31), "io")],
         etichette=[("ASIA", (xy(-74.5, 24.1)[0], 1.4, xy(-74.5, 24.1)[1]), parola(29, "asia"))]),
    dict(n=12, a=a(30) - 0.05, b=T(33), sky="giorno", luce=None, entra="taglio",
         w={"place": "mappa_1492", "nasa": True, "route": 1.0, "fleetAt": 0.97},
         cam=[(a(30) - 0.05, dict(MAPPA_PAYOFF, mm=31), "io"), (b(31), dict(MAPPA_PAYOFF, mm=34), "io"),
              (T(33), dict(MAPPA_PAYOFF, mm=30), "io")],
         pins={"arrivo": 0},
         etichette=[("AMERICA", (xy(-90, 35)[0], 1.4, xy(-90, 35)[1]), parola(30, "continent"))]),
    dict(n=13, a=T(33), b=T(37), sky="alba", luce="alba_mare", entra="whip",
         w={"ships": [], "island": ISOLA_V, "lightTweak": LT_ISOLA},
         cam=[(T(33), C((66, 9, 50), (14, 1, 10), 26), "io"), (a(34), C((60, 7, 42), (15, 1, 10), 26), "io"),
              (a(35) - 0.05, C((58, 6, 38), (16, 1.2, 10), 28), "io"), (a(35) + 0.25, CU_SPIAGGIA, "out"),
              (T(37), dict(CU_SPIAGGIA, mm=37), "io")],
         alex=dict(p=SPIAGGIA, vis=[(a(35) + 0.05, 999)], vista=[(0, "davanti")], expr=[(0, "sicuro")])),
    dict(n=14, a=T(37), b=SUFF, sky="giorno", luce=None, entra="whip",
         w={"place": "mappa_1492", "nasa": True, "route": 1.0, "fleetAt": 0.97},
         cam=[(T(37), C((-36, 96, 20), (-36, 0, 7), 30), "io"), (CONQ - 0.05, C((-36, 92, 19), (-36, 0, 7), 30), "io"),
              (CONQ + 0.25, C((-62, 80, 22), (-62, 0, 12), 30), "out"), (SUFF, C((-62, 76, 21), (-62, 0, 12), 30), "io")],
         colonie=(a(37), CONQ), conquista=(CONQ, SUFF - 0.1)),
    dict(n=15, a=SUFF, b=T(39), sky="tramonto", luce=None, entra="whip",
         w={"ships": [], "island": dict(ISOLA_V, villaggio={"a": 0.6, "vuoto": True}), "lightTweak": LT_ISOLA},
         cam=[(SUFF, C((58, 6, 34), (16, 1, 10), 28), "io"), (T(39), C((55, 5.6, 32), (16, 1, 10), 29), "io")]),
    dict(n=16, a=T(39), b=DUR, sky="alba", luce="alba_mare", entra="whip",
         w={"ships": LONTANE, "tavola": TAVOLA, "calm": CALMA_HOOK, "lightTweak": LT_HOOK, "sunFwd": SOLE_HOOK},
         cam=[(T(39), SU_SPI, "io"), (a(40) - 0.05, dict(SU_SPI, mm=32), "io"), (a(40) + 0.2, CU_ACQUA, "out"),
              (DUR - 0.8, dict(CU_ACQUA, mm=36), "io"), ((N - 1) / FPS, ALTO, "in")],
         alex=dict(p="acqua", vista=[(0, "davanti")],
                   expr=[(0, "preoccupato"), (a(40), "capisci"), (b(41) + 0.05, "occhiolino"), (b(41) + 0.6, "capisci")]),
         spi=dict(p=SPI_MARE, volo=0.8, vista="34", expr=[(0, "furba")], pose=[(0, "fianchi")])),
]

# scritte grandi: (testo, battuta, parola, stile). Oro = parola chiave, crema = nome.
PAROLE = [("NO IDEA", 1, "no idea", "gold"), ("HISTORY", 3, "history", "gold"),
          ("CHRISTOPHER\nCOLUMBUS", 4, "christopher", "cream"), ("1451", 4, "1451", "gold"), ("SPONSOR", 5, "sponsor", "gold"),
          ("ITALIANS?", 6, "italians", "gold"), ("SPAIN!", 7, "spain", "gold"), ("TRAITOR", 8, "traitor", "gold"),
          ("SPANISH CROWN", 9, "spanish", "gold"), ("WEST", 10, "west", "gold"), ("ASIA", 10, "asia", "gold"),
          ("SHORTCUT", 12, "shortcut", "gold"), ("LONG", 13, "long", "gold"), ("AUGUST 3, 1492", 14, "august", "gold"),
          ("NIÑA", 15, "niña", "cream"), ("PINTA", 15, "pinta", "cream"), ("SANTA MARÍA", 15, "santa", "cream"),
          ("WRONG?", 17, "wrong", "gold"), ("HOPE", 18, "hope", "gold"), ("BRAVE", 20, "brave", "gold"),
          ("TURNING BACK", 21, "turning", "gold"), ("OCTOBER 12, 1492", 22, "october", "gold"), ("LAND!", 23, "land", "gold"),
          ("INDIA?", 24, "india", "gold"), ("CARIBBEAN", 25, "caribbean", "gold"), ("BAHAMAS", 26, "bahamas", "gold"),
          ("LUCAYAN", 27, "lucayan", "cream"), ("WRONG?", 28, "wrong", "gold"), ("ASIA", 29, "asia", "gold"),
          ("CONTINENT", 30, "continent", "gold"), ("HISTORY", 32, "history", "gold"), ("NOT EMPTY", 33, "empty", "gold"),
          ("THOUSANDS OF YEARS", 34, "thousands", "gold"), ("DISCOVER?", 35, "discover", "gold"),
          ("COLONIZATION", 37, "colonization", "gold"), ("CONQUEST", 38, "conquest", "gold"),
          ("SUFFERING", 38, "suffering", "cream"), ("LOST?", 39, "lost", "gold")]
SCRITTE = sorted((parola(i, w), txt, st) for txt, i, w, st in PAROLE)
WHIP, WHIP_ANG, WHIP_BLUR = 0.2, 1.0, 30


# ---------------------------------------------------------------- tempo -> scena, camera, whip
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


def _camera(s, t):
    keys = s["cam"]
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, ca, _), (tb, cb, cv) in zip(keys, keys[1:]):
        if t <= tb:
            u = _curva((t - ta) / max(1e-6, tb - ta), cv)
            L = lambda p, q: [x + (y - x) * u for x, y in zip(p, q)]  # noqa: E731
            return {"eye": L(ca["eye"], cb["eye"]), "target": L(ca["target"], cb["target"]), "mm": ca["mm"] + (cb["mm"] - ca["mm"]) * u}
    return keys[-1][1]


def lift(s):
    return 0.25 + 0.8 * 0.775 * (1 + 2.2 * s.get("storm", 0)) * s["w"].get("calm", 1)


def pan(cam, ang):
    """Whip-pan: gira la camera attorno al suo asse verticale."""
    if not ang:
        return cam
    e = np.array(cam["eye"], float)
    d = np.array(cam["target"], float) - e
    fw = d / np.linalg.norm(d)
    rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt)
    up = np.cross(rt, fw)
    c, s = math.cos(ang), math.sin(ang)
    d2 = d * c + np.cross(up, d) * s + up * (up @ d) * (1 - c)
    return dict(cam, target=list(e + d2))


def whip(t):
    """(angolo, scia in px) del whip-pan tra due luoghi: 0,2 s in uscita (sempre più veloce) + 0,2 s in entrata."""
    for k, s in enumerate(SCENE[1:], 1):
        if s["entra"] != "whip":
            continue
        T0 = s["a"]
        if T0 - WHIP <= t < T0:
            u = (t - (T0 - WHIP)) / WHIP
            return WHIP_ANG * u * u, WHIP_BLUR * u
        if T0 <= t < T0 + WHIP:
            u = 1 - (t - T0) / WHIP
            return -WHIP_ANG * u * u, WHIP_BLUR * u
    return 0.0, 0.0


def camera(t):
    s = scena(t)
    c = _camera(s, t)
    if s.get("nave"):
        L = lift(s)
        c = {"eye": [c["eye"][0], c["eye"][1] + L, c["eye"][2]], "target": [c["target"][0], c["target"][1] + L, c["target"][2]], "mm": c["mm"]}
    return pan(c, whip(t)[0])


def chiave(keys, t):
    v = keys[0][1]
    for tt, x in keys:
        if tt <= t:
            v = x
    return v


def visibile(vis, t):
    return any(p <= t < q for p, q in vis)


WAVES = [[0.2, 23, 0.34, 1], [1.1, 13, 0.2, 2], [-0.7, 9, 0.12, 2], [2.4, 6.5, 0.07, 3], [-1.9, 4.1, 0.045, 4]]


def onda(x, z, tau, s):
    """Altezza del mare (stessa formula di world/places/oceano.js)."""
    A = (1 + 2.2 * s.get("storm", 0)) * s["w"].get("calm", 1)
    h = 0.0
    for d, lg, am, n in WAVES:
        h += am * A * math.sin(2 * math.pi / lg * (math.cos(d) * x + math.sin(d) * z) - 2 * math.pi * n / P * tau)
    return h


def ponte(tau, s, p=PONTE):
    """Piedi sul ponte della nao che dondola (stessa formula di world/lib/nave.js)."""
    q = 2 * math.pi * (tau / P)
    rx, rz, hy = 0.035 * math.sin(q), 0.02 * math.sin(2 * q + 0.7), 0.18 * math.sin(2 * q + 1.3)
    x, y, z = p
    x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
    return (x, y + hy + lift(s), z)


def lampo(t):
    ph = (t % P) - 0.62 * P
    return 0 <= ph < 2 / 30 or 3 / 30 <= ph < 4 / 30


# ---------------------------------------------------------------- spec del mondo per scena
def _fr(r0, r1, v0=0.0, v1=1.0):
    return [round(v0 + (v1 - v0) * min(1.0, max(0.0, (i / FPS - r0) / max(1e-6, r1 - r0))), 4) for i in range(N)]


def spec_of(s):
    w3 = dict({"place": "oceano", "loop_period": P, "ships": NAVI, "storm": s.get("storm", 0)}, **s["w"])
    if "lanterna" in w3:
        x, y, z = w3["lanterna"]
        w3["lanterna"] = [x, y + lift(s), z]
    if w3.get("place") == "mappa_1492" and os.environ.get("COLUMBUS_PERGAMENA"):   # PROVA 16/12: mappa in stile carta del 1492
        w3["pergamena"] = True
    if "pins" in s:
        w3["pinFrames"] = {k: int(v * FPS) for k, v in s["pins"].items()}
    w3["camFrames"] = [camera(i / FPS) if s["a"] <= i / FPS < s["b"] else s["cam"][0][1] for i in range(N)]
    if "route" in s:
        w3["routeFrames"] = _fr(*s["route"], 0.02, 1.0)
        w3.setdefault("fleetAt", None)
        if w3["fleetAt"] is None:
            del w3["fleetAt"]
    if "spagna" in s:
        w3["spagnaFrames"] = _fr(*s["spagna"])
    if "colonie" in s:
        w3["colonieFrames"] = _fr(*s["colonie"])
    if "conquista" in s:
        w3["conquistaFrames"] = _fr(*s["conquista"])
        w3["colonie"] = 1.0
    sp = {"name": f"columbus_v2_{s['n']}", "style": "v3", "lang": "en", "bpm": 120, "hud": False, "audio": False,
          "sky": s["sky"], "world3d": w3, "scenes": [{"name": "s", "duration": DUR, "subtitle": [], "events": []}]}
    if w3.get("pergamena"):
        sp["palette"] = "base"                                  # niente grade "estate": i toni restano da carta antica
    return sp


_SPEC = {}


def spec_of_cache(s):
    if s["n"] not in _SPEC:
        _SPEC[s["n"]] = spec_of(s)
    return _SPEC[s["n"]]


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
    for p in V:
        for i in range(int(p["inizio"] * FPS), min(N, int(p["fine"] * FPS) + 1)):
            chi[i] = p["voce"]
    return lv, chi


def sottotitolo(t):
    for k, p in enumerate(V):
        fine = min(p["fine"] + 0.8, V[k + 1]["inizio"] - 0.05) if k + 1 < len(V) else p["fine"] + 0.8
        if p["inizio"] - 0.1 <= t < fine:
            return p["testo"].replace("SPICCHIO: ", "")
    return ""


def battuta(t):
    """Indice della battuta che si legge all'istante t (stessa finestra del sottotitolo), o None."""
    for k, p in enumerate(V):
        fine = min(p["fine"] + 0.8, V[k + 1]["inizio"] - 0.05) if k + 1 < len(V) else p["fine"] + 0.8
        if p["inizio"] - 0.1 <= t < fine:
            return k
    return None


# faccia nel cerchio per battuta (chi parla e non si vede: Alex bordo blu, Spicchio bordo rosso)
FACCE = {4: "sicuro", 5: "sicuro", 7: "sorriso vero", 9: "sicuro", 10: "capisci", 11: "sicuro", 13: "capisci", 14: "sorriso vero",
         15: "sicuro", 18: "preoccupato", 22: "sorpreso", 23: "sorriso vero", 25: "sicuro", 26: "sicuro", 27: "sicuro",
         29: "capisci", 30: "sicuro", 31: "sicuro", 33: "determinato", 34: "determinato", 36: "preoccupato",
         37: "preoccupato", 38: "preoccupato",
         6: "furba", 8: "offesa", 12: "furba", 16: "furba", 17: "ride", 20: "furba", 21: "furba", 24: "sorpresa",
         28: "sorpresa", 32: "furba", 35: "sorpresa"}


# ---------------------------------------------------------------- personaggi e grafica
def ombra(fr, x, sy, k):
    yy, xx = np.ogrid[:H, :W]
    m = ((xx - x) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
    fr[m] = (fr[m].astype(np.float32) * 0.62).astype(np.uint8)


def incolla(fr, im, x, y):
    h, w = im.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = im[y0 - y:y1 - y, x0 - x:x1 - x]
    al = sub[..., 3:] / 255.0
    reg = fr[y0:y1, x0:x1]
    reg[:] = (reg * (1 - al) + sub[..., :3] * al).astype(np.uint8)


_AF = {}


def scritta(fr, t, s):
    """Scritta grande (1 parola chiave per volta, a tempo con la voce, pop di 2 fotogrammi) sopra la testa di Alex."""
    cur = None
    for t0, txt, st in SCRITTE:
        if t0 <= t < t0 + 1.4 and s["a"] <= t0 < s["b"]:
            cur = (t0, txt, st)
    if not cur:
        return
    t0, txt, st = cur
    righe = txt.split("\n")                                   # "\n": scritta su più righe (es. CHRISTOPHER / COLUMBUS)
    sc = 2 if max(len(r) for r in righe) <= 11 else 1
    if (txt, st, sc) not in _AF:
        ims = [np.asarray(AF.render(r, st, sc).convert("RGBA")) for r in righe]
        w = max(x.shape[1] for x in ims)
        im = np.zeros((sum(x.shape[0] for x in ims) + 2 * (len(ims) - 1), w, 4), np.uint8)
        y = 0
        for x in ims:
            im[y:y + x.shape[0], (w - x.shape[1]) // 2:(w - x.shape[1]) // 2 + x.shape[1]] = x
            y += x.shape[0] + 2
        _AF[(txt, st, sc)] = im
    im = _AF[(txt, st, sc)]
    hop = 4 if t - t0 < 1 / FPS else 2 if t - t0 < 2 / FPS else 0
    incolla(fr, im, (W - im.shape[1]) // 2, 118 - hop)


def spicchio3d(fr, sp, s, cam, t, i, tau, lv, chi, depth):
    if "vis" in sp and not visibile(sp["vis"], t):
        return fr
    p = sp["p"]
    y = ponte(tau, s, p)[1] if s.get("nave") else (p[1] if p[1] > 0.02 else onda(p[0], p[2], tau, s))
    q = (p[0], y, p[2])
    sx, sy, pxm = proietta(cam, q)
    if not (-80 < sx < W + 80) or pxm <= 0:
        return fr
    k = SP.METRI * pxm / SP.H_TOT
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    x, g = int(round(sx)), int(round(sy))
    sh = NB.oval(F, x, g, 9.0 * k, 2.0 * k)
    F.rgb[sh] = (F.rgb[sh].astype(np.float32) * 0.8).astype(np.uint8)
    bob = (1.5 if (i // 15) % 2 else -1.5)                      # fluttua: su in un battito, giù in un battito
    talk = int(lv[i]) + 1 if lv[i] and chi.get(i) == SPI else None
    SP.draw(F, x, int(round(g - sp["volo"] * pxm + bob)), k, expr=chiave(sp["expr"], t), pose=chiave(sp["pose"], t),
            vista=sp["vista"], ombra=False, talk=talk)
    m = np.any(F.rgb != fr, axis=-1)
    return _davanti(F.rgb.copy(), fr, m, depth, zcam(cam, q))


def spicchio2d(fr, s, t, i, lv, chi):
    for t0, t1, x, g, k, vista, expr, posa in s.get("spi2d", []):
        if t0 <= t < t1:
            u = (t - t0) * FPS
            kk = k * (1.18 if u < 1 else 1.08 if u < 2 else 1.0)  # pop d'entrata
            bob = 1.5 if (i // 15) % 2 else -1.5
            talk = int(lv[i]) + 1 if lv[i] and chi.get(i) == SPI else None
            F = NB.Fig(W, H)
            F.rgb[:] = fr
            SP.draw(F, x, int(round(g + bob)), kk, expr=expr, pose=posa, vista=vista, talk=talk)
            fr = F.rgb.copy()
    return fr


def alex_geo(s, cam, tau, t):
    """Dove sta Alex sullo schermo all'istante t: (p, sx, sy, k, x, g) o None se non c'è."""
    al = s.get("alex")
    if not (al and visibile(al.get("vis", [(0, 999)]), t)):
        return None
    if al["p"] == "ponte":
        p = ponte(tau, s)
    elif al["p"] == "acqua":
        p = (0.0, onda(0.0, 0.0, tau, s) - 0.85, 0.0)      # in acqua fino al petto, sale e scende con l'onda
    else:
        p = al["p"]
    sx, sy, pxm = proietta(cam, p)
    k = ALTEZZA_M * pxm / PX_K1
    x, g = int(round(sx)), int(round(sy))
    if -80 < x < W + 80 and 0 < g < H + 600:
        return p, sx, sy, k, x, g
    return None


_SAGOME = {}


def sagoma(k):
    """Maschera di Alex e Spicchio su tutta la battuta k (un campione ogni 4 fotogrammi, +4 px di margine):
    il cerchio col fumetto va dove questa maschera è vuota."""
    if k in _SAGOME:
        return _SAGOME[k]
    fine = min(V[k]["fine"] + 0.8, V[k + 1]["inizio"] - 0.05) if k + 1 < len(V) else V[k]["fine"] + 0.8
    m = np.zeros((H, W), bool)
    for i in range(int((V[k]["inizio"] - 0.1) * FPS), int(fine * FPS) + 1, 4):
        t = i / FPS
        s = scena(t)
        cam = camera(t)
        tau = anim_time(spec_of_cache(s), t)
        geo = alex_geo(s, cam, tau, t)
        if geo:
            p, sx, sy, kk, x, g = geo
            F = B.Fig(W, H, PAL)
            F.alpha[:] = False
            try:
                AC.draw(F, x, g, kk, chiave(s["alex"]["vista"], t), expr="sicuro", posa=AA.posa(chiave(s["alex"]["vista"], t), i, kk))
                m |= F.alpha
            except ValueError:
                pass
        if s.get("spi"):
            vuoto = np.zeros((H, W, 3), np.uint8)
            out = spicchio3d(vuoto.copy(), s["spi"], s, cam, t, i, tau, np.zeros(N, int), {}, None)
            m |= np.any(out != vuoto, axis=-1)
    d = m.copy()
    for dy in (-4, 0, 4):
        for dx in (-4, 0, 4):
            d |= np.roll(np.roll(m, dy, 0), dx, 1)
    _SAGOME[k] = d
    return d


_BORDO = {}


def bordo_carta(fr):
    """Margini della carta del tesoro (solo sulle mappe, stile TESORO): bordo strappato scuro e bruciatura che sfuma
    verso l'interno a scalini (dithering fisso sullo schermo, 8-bit). I colori nuovi vanno sulla palette del video."""
    if not _BORDO:
        yy, xx = np.mgrid[:H, :W]
        e = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)).astype(np.float32)
        lato = np.minimum(xx, W - 1 - xx) < np.minimum(yy, H - 1 - yy)
        per = np.where(lato, yy + (xx > W / 2) * 1000, xx + 2000 + (yy > H / 2) * 1000).astype(np.float32)
        n = 2.2 * np.sin(per * 0.09) + 1.4 * np.sin(per * 0.31 + 1.3) + 1.0 * np.sin(per * 0.83 + 0.5)
        linea = 6 + n                                             # dove la carta è strappata
        strappo = e < linea
        burn = np.clip(1 - (e - linea) / 26.0, 0, 1) ** 1.4
        bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
        liv = np.clip((burn * 3 + bayer[yy % 4, xx % 4]).astype(int), 0, 3)
        pal = np.array([[int(c[k:k + 2], 16) for k in (1, 3, 5)] if isinstance(c, str) else c
                        for c in json.load(open(os.path.join(TMP, "palette.json")))], np.float32)
        _BORDO.update(strappo=strappo, liv=liv, pal=pal)
    strappo, liv, pal = _BORDO["strappo"], _BORDO["liv"], _BORDO["pal"]
    tocca = strappo | (liv > 0)
    f = np.array([1.0, 0.84, 0.68, 0.5], np.float32)[liv[tocca]][:, None] * np.array((1.0, 0.9, 0.76), np.float32)
    px = fr[tocca].astype(np.float32) * f
    px[strappo[tocca]] = (52, 30, 18)
    d = ((px[:, None, :] - pal[None, :, :]) ** 2).sum(-1)
    fr[tocca] = pal[d.argmin(1)].astype(np.uint8)
    return fr


def disegna(i, fin, lv, chi, depth=None):
    t = i / FPS
    s = scena(t)
    cam = camera(t)
    fr = fin.copy()
    tau = anim_time(spec_of_cache(s), t)
    yy, xx = np.ogrid[:H, :W]
    for nome, p in s.get("npc", []):                          # NPC sempre dietro Alex: prima loro
        if "npc_fino" in s and t >= s["npc_fino"]:
            break
        q = ponte(tau, s, p)
        sx, sy, pxm = proietta(cam, q)
        if not (-60 < sx < W + 60):
            continue
        k = NPC_M * pxm
        F = NB.Fig(W, H)
        F.rgb[:] = fr
        MA.draw(F, nome, int(round(sx)), int(round(sy)), k, "davanti", MA.palpebra(i, nome), 0,
                round(MA.fluttua(i, nome) * k / 2.0) / k)
        m = np.any(F.rgb != fr, axis=-1)
        fr = _davanti(F.rgb.copy(), fr, m, depth, zcam(cam, q))
    if s.get("spi"):                                          # Spicchio dietro Alex: prima di lui
        fr = spicchio3d(fr, s["spi"], s, cam, t, i, tau, lv, chi, depth)
    alex_si_vede, alex_x = False, None
    spi_si_vede = False
    if s.get("spi") and visibile(s["spi"].get("vis", [(0, 999)]), t):
        spi_si_vede = -20 < proietta(cam, s["spi"]["p"])[0] < W + 20
    al = s.get("alex")
    geo = alex_geo(s, cam, tau, t)
    if geo:
        p, sx, sy, k, x, g = geo
        if True:
            alex_si_vede, alex_x = -10 < x < W + 10, x
            vista, expr = chiave(al["vista"], t), chiave(al["expr"], t)
            op = {"talk": int(lv[i])} if lv[i] and chi.get(i) == ALEX else {}
            if "arms" in al and vista == "davanti":
                op["braccio sinistro"], op["braccio destro"] = braccia(al["arms"], t)
            prima = fr.copy()
            acqua = al["p"] == "acqua"
            if not acqua:
                ombra(fr, x, sy, k)
            F = B.Fig(W, H, PAL)
            F.rgb[:] = fr
            F.alpha[:] = False
            try:
                AC.draw(F, x, g, k, vista, expr=expr, posa=AA.posa(vista, i, k), opzioni=op or None)
            except ValueError:                                # corpo tutto fuori quadro (costume senza pixel)
                F.alpha[:] = False
                F.rgb[:] = prima
            luce = "lampo" if s["luce"] == "tempesta" and lampo(t) else s["luce"]
            if acqua:
                z = zcam(cam, (p[0], p[1] + 0.85, p[2]))
                fr = _davanti(LU.grade(F.rgb, F.alpha, luce), prima, F.alpha, depth, z)
            else:
                sh = ((xx - x) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
                fr = _davanti(LU.grade(F.rgb, F.alpha, luce), prima, F.alpha | sh, depth, zcam(cam, p))
    fr = spicchio2d(fr, s, t, i, lv, chi)
    blur = int(round(whip(t)[1]))
    if blur:
        fr = hblur(fr, blur)
    if TESORO and s["w"].get("place") == "mappa_1492":
        fr = bordo_carta(fr)
    for testo, q, t0 in s.get("etichette", []):              # nomi sulla mappa (livello grafico): sopra lo spillo
        if t >= t0:
            ex, ey, _ = proietta(cam, q)
            im = np.asarray(AF.render(testo, "cream", 1).convert("RGBA"))
            hop = 3 if t - t0 < 2 / FPS else 0
            incolla(fr, im, int(ex - im.shape[1] / 2), int(ey - im.shape[0] - 6 - hop))
    sub = sottotitolo(t)
    k = battuta(t)
    posto = None
    if k is not None:                                         # chi parla non si vede: cerchio + fumetto, niente sottotitoli
        voce = V[k]["voce"]
        nascosto = (voce == ALEX and not alex_si_vede) or (voce == SPI and not spi_si_vede)
        if nascosto and s["n"] != 1:                          # scena 1: mai il cerchio (Giulio, 16/12), solo sottotitoli
            posto = CER.scegli(sub, sagoma(k))                # zona safe che non tocca mai Alex/Spicchio
    cap = s.get("cap")
    cap = cap[0] if cap and cap[1] <= t < cap[2] else None
    if posto and posto[0] == "alto":                          # il cerchio vince sul titoletto
        cap = None
    else:
        scritta(fr, t, s)
    if posto:
        talk = int(lv[i]) + (1 if voce == SPI else 0) if lv[i] and chi.get(i) == voce else 0
        CER.cerchio(fr, "spicchio" if voce == SPI else "alex", i, sub, talk=talk,
                    expr=FACCE.get(k), pop=i - int(round((V[k]["inizio"] - 0.1) * FPS)), posto=posto)
        sub = ""
    grafica(fr, sub, cap)
    return fr


# ---------------------------------------------------------------- palette, render, audio, montaggio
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


def con_profondita(s):
    return bool(s.get("alex") or s.get("npc") or s.get("spi"))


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
        depths = [profondita(r) for r in frames(dict(ws, depthPass=True), times)] if con_profondita(s) else [None] * len(run)
        stab, k = Deflicker(), 0

        def emit(raw):
            nonlocal k
            if raw is None:
                return
            i = run[k]
            salva(i, disegna(i, finish_frame(raw, spec, bd, i / FPS), lv, chi, depths[k]))
            k += 1

        for raw, i in zip(frames(ws, times), run):
            ca, cb = camera(i / FPS), camera((i + 1) / FPS)
            lento = np.linalg.norm(np.subtract(ca["eye"], cb["eye"])) < 0.06 and abs(ca["mm"] - cb["mm"]) < 0.2 \
                and np.linalg.norm(np.subtract(ca["target"], cb["target"])) < 0.15
            emit(stab.push(raw, None, bool(lento)))
        emit(stab.flush())


def salva_png(i, img):
    Image.fromarray(img).save(os.path.join(TMP, f"{i:04d}.png"))
    if i % 60 == 0:
        print(f"  fotogramma {i}", flush=True)


def audio():
    """Voce + musica "ROTTA A OVEST" + effetti (whoosh a ogni whip-pan, pop a ogni scritta grande): VOCE > MUSICA > EFFETTI.
    Durata esatta, micro-dissolvenze di 20 ms, -14 LUFS, picco sotto -1,5 dBTP."""
    from engine.audio import song_who_is_alex as SONG
    from engine.audio import synth as S
    sr = S.SR
    voce = S.load_wav(VOCE, DUR)[: int(DUR * sr)]
    # taglio dei bassi della voce sotto i 120 Hz (pulizia standard): lascia il polso dei tamburi a 120 BPM leggibile
    from engine.audio.song_columbus import lowpass as _lp
    voce = voce - _lp(voce.astype(np.float64), 120, 2) if voce.ndim == 1 else np.stack([c - _lp(c.astype(np.float64), 120, 2) for c in voce.T], 1)
    cues = [(s["a"] - WHIP, "whoosh") for s in SCENE[1:] if s["entra"] == "whip"] + [(DUR - 0.8, "whoosh")]
    cues += [(t0, "pop") for t0, _, _ in SCRITTE]
    fx = SONG.effetti(sorted(cues), DUR)[: len(voce)]
    spans = [(p["inizio"], p["fine"]) for p in V]
    parla = np.zeros(len(voce), bool)
    for t0, t1 in spans:
        parla[int(t0 * sr):int(t1 * sr)] = True
    rv = float(np.sqrt(np.mean(voce[parla] ** 2)) + 1e-12)
    att = np.abs(fx).max(1) > 1e-3
    rf = float(np.sqrt(np.mean(fx[att] ** 2)) + 1e-12)
    fxd = S.duck_env(DUR, spans, 10 ** (-6 / 20), 0.05)[:, None][: len(voce)]
    # musica "ROTTA A OVEST" (Giulio, 17/12). Gerarchia fissa VOCE > MUSICA > EFFETTI: mentre parla la voce,
    # musica 17 dB sotto e effetti 20 dB sotto; nelle pause musica -11 dB, effetti -14 dB.
    from engine.audio import song_columbus as MUS
    tsc = {sc["n"]: sc["a"] for sc in SCENE}
    livelli = [(0, 0), (tsc[2], 1), (tsc[4], 2), (tsc[10], 1), (tsc[13], 2), (tsc[14], 1), (tsc[16], 0)]
    mus = MUS.musica_C(DUR, livelli)[: len(voce)].astype(np.float64)
    if mus.shape[0] < len(voce):
        mus = np.pad(mus, ((0, len(voce) - mus.shape[0]), (0, 0)))
    rm = float(np.sqrt(np.mean(mus ** 2)) + 1e-12)
    mud = S.duck_env(DUR, spans, 10 ** (-6 / 20), 0.12)[:, None][: len(voce)]
    mix = voce + mus * (10 ** (-11 / 20) * rv / rm) * mud + fx * (10 ** (-14 / 20) * rv / rf) * fxd
    # cassa sub (50 Hz) morbida su ogni battito, sotto le frequenze della voce: tiene il polso a 120 BPM anche
    # mentre si parla (il QA lo legge dai colpi bassi, che altrimenti la voce copre)
    tk = np.arange(int(0.35 * sr)) / sr
    k = np.sin(2 * np.pi * np.cumsum(50 * (1 + 1.5 * np.exp(-tk * 30))) / sr) * np.exp(-tk * 9)
    kick = np.zeros(len(mix))
    for b in range(int(DUR / 0.5)):
        i = int(b * 0.5 * sr)
        e = min(len(mix), i + len(k))
        kick[i:e] += k[:e - i]
    mix = mix + (kick * float(np.sqrt(np.mean(mix ** 2))) * 10 ** (-16 / 20) / float(np.sqrt(np.mean(kick ** 2))))[:, None]
    raw = os.path.join(TMP, "audio_raw.wav")
    S.write_wav(raw, mix)
    out = os.path.join(TMP, "audio.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    f"apad,atrim=0:{DUR},afade=t=in:d=0.02,afade=t=out:st={DUR - 0.02}:d=0.02,"
                    "lowpass=f=11000,alimiter=limit=0.45:attack=1:release=40,loudnorm=I=-14:TP=-3:LRA=11", "-ar", "48000", "-ac", "2", out], check=True)
    return out


def monta(nome="proof_columbus_v2"):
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
                  title=f"Columbus v2 - proof ({DUR:.0f} s, un fotogramma ogni 0,5 s)")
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
        dp = profondita(next(iter(frames(dict(world_spec(spec), depthPass=True), tt)))) if con_profondita(s) else None
        tiles.append(disegna(i, finish_frame(raw, spec, sky_backdrop(spec), i / FPS), lv, chi, dp))
    sh = np.concatenate([np.pad(x, ((0, 0), (0, 6), (0, 0))) for x in tiles], axis=1)
    Image.fromarray(sh).save(os.path.join(OUT, "proof_v2_prova.png"))
    print(os.path.join(OUT, "proof_v2_prova.png"))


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
        procs = [subprocess.Popen([sys.executable, "-m", "tools.proof_columbus_v2", "parte", str(p), str(q)], cwd=ROOT,
                                  stdout=open(os.path.join(TMP, f"log_{p}.txt"), "w"), stderr=subprocess.STDOUT)
                 for p, q in zip(cuts, cuts[1:])]
        for pr in procs:
            pr.wait()
        out = monta()
        subprocess.run([sys.executable, "-m", "engine.qa", out], cwd=ROOT)


if __name__ == "__main__":
    main(sys.argv[1:])
