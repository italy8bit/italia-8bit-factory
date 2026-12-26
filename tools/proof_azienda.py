"""PROVA ANIMATA di "Come funziona un'azienda italiana" (25/12/2026), in 5 parti che poi si uniscono (metodo di Andrei).

    python3 -m tools.proof_azienda palette          # 56 colori fissi per TUTTO il video (campioni di tutte le scene)
    python3 -m tools.proof_azienda prova 0.5 3.4    # solo alcuni istanti -> output/azienda/_prova.png
    python3 -m tools.proof_azienda tutto 1          # parte 1: 4 processi, audio, montaggio, foglio, QA
    python3 -m tools.proof_azienda audio 1 | monta 1
    python3 -m tools.proof_azienda unisci           # le 5 parti in un video solo -> output/azienda/06_prova_intera.mp4 (QA col loop)

Parte 1 (0 - 16,4 s): il reato, "Ma il turno è finito", la puntualità, il titolare arriva quando può.
Le parti 2, 3, 4 stanno ognuna nel suo file (`tools/azienda/parte2.py`...): si corregge e si rifà una parte sola.
Le inquadrature stanno in INQ (tempi assoluti del video da 90 s); scena(idd, t) dice chi c'è, dove e cosa fa.
"""
from __future__ import annotations

import functools
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image

from characters import alex_anim as AA
from characters import alex_ufficio as AU
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import npc as PAESE
from characters import npc_azienda as NA
from characters import npc_base as NB
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.world_video import finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools import storyboard_azienda as SB
from tools.proof_columbus import profondita, zcam
from engine.gfx import hud_v2 as HV
from tools.storyboard_who_is_alex import ALTEZZA_M, NPC_M, PX_K1, proietta, walk_opz

W, H, FPS, P = 360, 640, 30, 8.0
OUT, TMP = "output/azienda", "output/azienda/_proof"
PULITI = "output/azienda/_puliti"                           # fotogrammi senza titoli, sottotitoli e firma: le scritte si mettono al montaggio
VOX = "audio/voice/azienda"                                    # cartella delle voci (le prove ne usano un'altra)
RIQUADRO = False                                              # True = sottotitoli piccoli nel riquadro blu
PAROLE, SUB_Y = "audio/voice/azienda/parole.json", 500
C, STANCO = SB.C, SB.STANCO
DECISO = "determinato"
VOCI = json.load(open(SB.SCAL))["righe"]
V = {r["id"]: r for r in VOCI}
PARTI = {1: (0.0, 16.4), 2: (16.4, 41.0), 3: (41.0, 57.3), 4: (57.3, 72.7), 5: (72.7, 90.0)}
# (id, inizio, fine): tagli sui battiti dove si può (120 BPM)
INQ = [("1a", 0.0, 2.0), ("1a2", 2.0, 3.2), ("1a3", 3.2, 5.0), ("1b", 5.0, 7.14), ("1c", 7.14, 9.0),
       ("2a", 9.0, 11.25), ("2a2", 11.25, 12.95), ("2a3", 12.95, 14.0), ("2b", 14.0, 16.4)]
MONDO = {"1a": {}, "1a2": {}, "1a3": {}, "1b": {}, "1c": {}, "2a": dict(sky="alba", luce="alba_mare", ora=470), "2a2": dict(sky="alba", luce="alba_mare", ora=470),
         "2a3": dict(sky="alba", luce="alba_mare", ora=470), "2b": dict(ora=640, auto={"x": -2.1, "z": -10.5, "ry": -1.0})}


# ---------------------------------------------------------------- curve
def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def out(u):                                                   # arriva veloce e supera di poco (rimbalzo)
    u = min(1.0, max(0.0, u))
    return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2


def mix(a, b, u):
    return [x + (y - x) * u for x, y in zip(a, b)]


def cam_mix(a, b, u):
    return {"eye": mix(a["eye"], b["eye"], u), "target": mix(a["target"], b["target"], u), "mm": a["mm"] + (b["mm"] - a["mm"]) * u}


def braccio(a, b, u):
    u = ease(u)
    if u in (0.0, 1.0):
        return b if u else a
    return M.Arm(a.a1 + (b.a1 - a.a1) * u, a.a2 + (b.a2 - a.a2) * u, a.hand if u < 0.5 else b.hand, wrist=a.wrist + (b.wrist - a.wrist) * u,
                 roll=a.roll + (b.roll - a.roll) * u, front=(a if u < 0.5 else b).front)


def parte(n):
    import importlib
    return importlib.import_module(f"tools.azienda.parte{n}")


def modulo(idd):
    """Il file della parte che contiene l'inquadratura (None = parte 1, qui dentro)."""
    return None if idd in MONDO else next(parte(n) for n in PARTI if n > 1 and idd in parte(n).MONDO)


def tutte():
    return INQ + [s for n in PARTI if n > 1 for s in parte(n).INQ]


def inq(t):
    return next((s for s in tutte() if s[1] - 1e-6 <= t < s[2] - 1e-6), tutte()[-1])


# ---------------------------------------------------------------- camere (per fotogramma)
CLOSE_COLL = C((-1.2, 1.5, -0.35), (-1.72, 1.28, -3.0), 27)
CIAO = C((0.0, 1.62, 4.05), (0.02, 1.46, -2.0), 22)
TIMBRA_PP = C((2.02, 1.52, -0.9), (2.86, 1.4, -1.32), 27)
FACCIA = C((1.6, 1.62, 2.15), (1.88, 1.5, -1.1), 25)


def camera(idd, t):
    a, b = next((x[1], x[2]) for x in tutte() if x[0] == idd)
    q = (t - a) / (b - a)
    if modulo(idd):
        return modulo(idd).camera(idd, t, q)
    if idd == "1a":                                           # primo fotogramma = TOTALE (loop), poi si avvicina piano
        return cam_mix(SB.TOTALE, C((0.05, 1.74, 4.05), (0.14, 1.46, -2.0), 22), ease(q))
    if idd == "1a2":
        return cam_mix(CLOSE_COLL, dict(CLOSE_COLL, mm=31), ease((t - 2.55) / 0.2))
    if idd == "1a3":
        return cam_mix(CIAO, C((0.02, 1.58, 3.7), (0.04, 1.47, -2.0), 22), q)
    if idd == "1b":                                           # zoom secco su "le cinque!"
        c = cam_mix(SB.MEDIO, C((0.28, 1.55, 2.5), (0.34, 1.4, -1.5), 24.5), q)
        return cam_mix(c, C((0.42, 1.55, 2.0), (0.52, 1.44, -1.6), 26), ease((t - 6.1) / 0.2))
    if idd == "1c":
        c = SB.S["1c"]["cam"]
        return cam_mix(c, dict(c, eye=[0.05, 1.85, 4.05]), ease(q))
    if idd == "2a":
        return cam_mix(C((0.25, 1.62, 2.7), (1.45, 1.34, -1.5), 22), SB.TIMBRA, ease(q * 1.1))
    if idd == "2a2":
        return cam_mix(TIMBRA_PP, C((2.1, 1.49, -0.94), (2.87, 1.39, -1.31), 28), ease(q))
    if idd == "2a3":
        return cam_mix(FACCIA, C((1.62, 1.62, 1.85), (1.86, 1.5, -1.1), 25), ease(q))
    return cam_mix(C((-0.72, 1.72, 0.15), (-1.45, 1.52, -4.4), 21), C((-0.68, 1.7, -0.05), (-1.28, 1.5, -4.4), 21), ease(q))


# ---------------------------------------------------------------- mondo per fotogramma
def neon(t):
    """2a: ufficio al buio, i neon sfarfallano e si accendono quando Alex entra."""
    if not 9.0 <= t < 10.2:
        return 1.0
    for a, b, v in ((9.0, 9.5, 0.0), (9.5, 9.6, 0.7), (9.6, 9.8, 0.1), (9.8, 9.9, 0.85), (9.9, 10.0, 0.3)):
        if a <= t < b:
            return v
    return 1.0


def sirena(t):
    """Allarme su "uscire dal lavoro in orario": un lampo morbido al secondo (niente lampeggi veloci)."""
    return max(0.0, math.sin(2 * math.pi * (t - 3.25))) ** 0.7 if 3.25 <= t < 5.0 else 0.0


def ora(t):
    if t < 9.0:                                               # la lancetta scatta sulle 17:00 a 0,5 s, col rimbalzo
        return 1019 + (0 if t < 0.44 else out((t - 0.44) / 0.14))
    return 470 if t < 14 else 640


def card(t):
    if not 11.25 <= t < 12.95:
        return None
    return ease((t - 11.5) / 0.5) * 0.84 if t < 12.35 else 0.84 - 0.5 * ease((t - 12.45) / 0.3)


def auto(t):
    u = min(1.0, max(0.0, (t - 13.9) / 1.15))
    d = 8.0 * (1 - u) ** 2
    becc = -0.035 * math.sin(max(0.0, t - 14.95) * 11) * math.exp(-max(0.0, t - 14.95) * 5) if t > 14.95 else 0.02 * u
    return [-2.1 - 0.84 * d, -10.5 + 0.54 * d, -1.0, becc]


def spec_parte(idd):
    """Mondo 3D di un'inquadratura delle parti 2-5."""
    mo = modulo(idd)
    m = mo.MONDO[idd]
    a, b = next((x[1], x[2]) for x in mo.INQ if x[0] == idd)
    T = [min(max(i / FPS, a), b) for i in range(int(b * FPS) + 3)]
    fr = {k: [f(t) for t in T] for k, f in mo.valori(idd).items()}
    cam, o = camera(idd, a), int(m.get("ora", 1020))
    w3 = {"place": m.get("luogo", "ufficio"), "loop_period": P, "ritratto": NA.ritratto(), "cam": cam, "shots": [cam], "raggi": {"notte": 0, "alba": 0.8}.get(m.get("sky"), 1.0),
          "raggiCol": "#ffb878" if m.get("sky") in ("alba", "tramonto") else "#ffe8a8", "ora": [o // 60, o % 60], "fr": fr, "camFrames": [camera(idd, t) for t in T], **m.get("extra", {})}
    if m.get("auto"):
        w3["auto"] = m["auto"]
    spec = {"name": "azienda", "style": "v3", "lang": "it", "bpm": 120, "hud": False, "audio": False, "sky": m.get("sky", "giorno"), "world3d": w3,
            "scenes": [{"name": "s", "duration": 90.0, "subtitle": [], "events": []}]}
    ws = world_spec(spec)
    if m.get("sole"):                                         # sole dalla parte della camera: facciate in luce, non in ombra
        ws["light"] = dict(ws["light"], **m["sole"])
    v = [mo.luce(idd, t) for t in T]
    if min(v) < 1:
        L, i0 = ws["light"], int(a * FPS)
        ws["light"] = {"timeline": [[i / FPS, {k: x * v[i] if k in ("hemi_i", "fill", "sun_i") else x for k, x in L.items()}] for i in range(i0, len(T))]}
    return spec, ws, sky_backdrop(spec)


def spec_di(idd):
    m = MONDO[idd]
    n = int(PARTI[1][1] * FPS) + 2
    T = [i / FPS for i in range(n)]
    fr = {"ora": [ora(t) for t in T], "neon": [neon(t) for t in T], "sirena": [sirena(t) for t in T], "card": [card(t) for t in T],
          "verde": [int(12.2 <= t < 14) for t in T], "colpo": [math.exp(-(t - 12.1) * 14) if t >= 12.1 else 0 for t in T], "auto": [auto(t) for t in T]}
    cam = camera(idd, next(x[1] for x in INQ if x[0] == idd))
    w3 = {"place": "ufficio", "loop_period": P, "ritratto": NA.ritratto(), "cam": cam, "shots": [cam], "raggi": 0.8 if m.get("sky") == "alba" else 1.0,
          "raggiCol": "#ffb878" if m.get("sky") == "alba" else "#ffe8a8", "ora": [int(m.get("ora", 1020)) // 60, int(m.get("ora", 1020)) % 60], "fr": fr,
          "camFrames": [camera(idd, min(max(t, next(x[1] for x in INQ if x[0] == idd)), next(x[2] for x in INQ if x[0] == idd))) for t in T]}
    if m.get("auto"):
        w3["auto"] = m["auto"]
    return {"name": "azienda", "style": "v3", "lang": "it", "bpm": 120, "hud": False, "audio": False, "sky": m.get("sky", "giorno"), "world3d": w3,
            "scenes": [{"name": "s", "duration": 90.0, "subtitle": [], "events": []}]}


def mondo(idd):
    if modulo(idd):
        return spec_parte(idd)
    spec = spec_di(idd)
    ws = world_spec(spec)
    if idd == "1a3":                                          # sotto la sirena la stanza si scurisce: il rosso si vede
        L = ws["light"]
        ws["light"] = {"timeline": [[i / FPS, {k: (x * (1 - 0.62 * min(1, max(0, (i / FPS - 3.22) / 0.12))) if k in ("hemi_i", "fill", "sun_i") else x) for k, x in L.items()}] for i in range(95, 102)]}
    if idd == "2a":                                           # la luce della stanza segue i neon
        L = ws["light"]
        buio = dict(L, hemi_i=L["hemi_i"] * 0.25, fill=L.get("fill", 0) * 0.2, sun_i=max(1.6, L["sun_i"] * 0.55))
        def a(v):
            return {k: (buio[k] + (L[k] - buio[k]) * v if k in ("hemi_i", "fill", "sun_i") else L[k]) for k in L}
        ws["light"] = {"timeline": [[i / FPS, a(neon(i / FPS))] for i in range(269, 312)]}
    return spec, ws, sky_backdrop(spec)


# ---------------------------------------------------------------- bocche dalla voce
_LV = {}


def talk(idd, t):
    import soundfile as sf
    v = V[idd]
    if not v["inizio"] <= t < v["fine"]:
        return 0
    if idd not in _LV:
        x, sr = sf.read(f"{VOX}/{idd}.wav", dtype="float32")
        h = sr // 15                                          # la bocca cambia ogni 2 fotogrammi
        e = np.array([np.sqrt(np.mean(x[k * h:(k + 1) * h] ** 2)) for k in range(max(1, len(x) // h))])
        r = np.percentile(e, 90)
        _LV[idd] = np.where(e < 0.12 * r, 0, np.where(e < 0.45 * r, 1, np.where(e < 0.95 * r, 2, 3)))
    return int(_LV[idd][min(len(_LV[idd]) - 1, int((t - v["inizio"]) * 15))])


# ---------------------------------------------------------------- chi c'è e cosa fa
R, FI = M.RIPOSO, M.FIANCO
SU = M.Arm(-22, -58, "pugno", front=True)
CIAO_A, CIAO_B = M.Arm(-25, -34, "palmo", front=True), M.Arm(-25, -66, "palmo", front=True)
PORGE = M.Arm(52, -118, "aperta", front=True)
TA = M.POSES["ta-da"][0]


def batte(t, fase=0.0):                                       # scrive al computer: piccoli scatti
    return 0.012 * (int((t + fase) * 7.5) % 2)


def scena(idd, t):
    """-> (alex, npc): alex = dict(p, vista, expr, cose, br, op, posa); npc = [(nome, p, severo, talk, lid)]"""
    if modulo(idd):
        return modulo(idd).scena(idd, t)
    A, N, cart = None, [], {"cartellino"}
    coll, figl = (-1.75, 0.06, -2.95), (1.55, 0.0, -3.05)
    if idd == "1a":
        e = "sicuro" if t < 0.5 else "sorpreso" if t < 0.95 else "sorriso vero"
        y = -0.1 + 0.05 * math.sin(math.pi * min(1, max(0, (t - 0.5) / 0.3)))         # sobbalza alla campanella
        u = min(max(0, (t - 1.15) / 0.22), max(0, (2.3 - t) / 0.25))                  # si stiracchia
        A = dict(p=(0, y + (batte(t) if t < 0.5 else 0), -0.75), expr=e, br=(braccio(R, SU, u), braccio(R, SU, u)))
        N = [("collega", (coll[0], coll[1] + batte(t), coll[2]), False, 0), ("figlio", (figl[0], figl[1] + batte(t, .1), figl[2]), False, 0)]
    elif idd == "1a2":                                                                 # il collega smette di scrivere e fulmina Alex
        s = t >= 2.55
        N = [("collega", (coll[0], coll[1] + (0.07 * out((t - 2.55) / 0.2) if s else batte(t)), coll[2]), s, 0)]
    elif idd == "1a3":                                                                 # si alza e saluta: parte l'allarme
        su = out((t - 3.25) / 0.3)
        w = 0.5 + 0.5 * math.sin(2 * math.pi * 2 * (t - 3.5))
        A = dict(p=(0.02, -0.1 + 0.12 * su, -0.75), expr="sorriso vero", br=(braccio(R, braccio(CIAO_A, CIAO_B, w), (t - 3.4) / 0.2) if t < 4.7 else braccio(CIAO_B, R, (t - 4.7) / 0.25), R))
        N = [("collega", (coll[0], coll[1] + 0.07, coll[2]), True, 0), ("figlio", (figl[0], figl[1] + 0.07, figl[2]), True, 0)]
    elif idd == "1b":                                                                  # il capo gli scivola alle spalle
        x = 2.5 - 1.5 * out((t - 5.02) / 0.32)
        A = dict(p=(0.05 - 0.05 * ease((t - 5.3) / 0.2), 0.0, -0.75), expr="sorriso vero" if t < 5.3 else "spaventato" if t < 5.75 else "preoccupato", br=None)
        N = [("collega", (coll[0], coll[1] + 0.07, coll[2]), True, 0), ("capo", (x, 0, -1.7), True, talk("1b", t))]
    elif idd == "1c":
        u = min((t - 7.25) / 0.18, (8.75 - t) / 0.2)
        A = dict(p=(0.0, 0, -0.75), expr="ma che fai" if t < 8.6 else STANCO, br=(braccio(R, TA, u), braccio(R, TA, u)), op={"talk": min(2, talk("1c", t))})
        N = [("collega", (coll[0], coll[1] + 0.07, coll[2]), True, 0), ("figlio", (figl[0], figl[1] + 0.07, figl[2]), True, 0), ("capo", (1.0, 0, -1.8), True, 0)]
    elif idd == "2a":                                                                  # entra camminando, mezzo addormentato
        x = 0.0 + 1.78 * min(1.0, (t - 9.0) / 1.9)
        if t < 10.9:
            A = dict(p=(x, 0, -1.02), vista="profilo", expr=STANCO, cose=set(), passo=(t - 9.0) * 1.0 % 1.0)
        else:
            A = dict(p=(x, 0, -1.02), vista="34", expr=STANCO, cose=set())
    elif idd == "2a3":                                                                 # la monetina... e puff
        u = min((t - 12.97) / 0.12, 1)
        A = dict(p=(1.72, 0, -1.02), expr="sorriso vero" if t < 13.12 else STANCO, cose=cart, br=(R, braccio(R, PORGE, u) if t < 13.55 else braccio(PORGE, R, (t - 13.6) / 0.3)))
    elif idd == "2b":                                                                  # il titolare, con tutta calma
        x = 0.7 - 1.45 * ease((t - 14.95) / 0.75)
        if t >= 14.9:
            N = [("capo", (x, 0, -2.75), False, 0)]
    return A, N


def giro(idd, t):
    mo = modulo(idd)
    return mo.giro(idd, t) if hasattr(mo, "giro") else t


def personaggi(fr, depth, idd, t, cam):
    mo = modulo(idd)
    luce, i = (mo or sys.modules[__name__]).MONDO[idd].get("luce", "giorno"), int(round(giro(idd, t) * FPS))
    A, N = scena(idd, t)
    v, sir = (mo.luce(idd, t) if mo else neon(t)), sirena(t)
    chi = [(n[1][2], "npc", n) for n in N] + ([(A["p"][2], "alex", A)] if A else [])
    for _, tipo, d in sorted(chi, key=lambda c: c[0]):
        p = d[1] if tipo == "npc" else d["p"]
        sx, sy, pxm = proietta(cam, p)
        prima = fr.copy()
        if tipo == "npc":
            k = NPC_M * pxm
            F = NB.Fig(W, H)
            F.rgb[:] = fr
            a = (int(round(sx)), int(round(sy)), k, "davanti", (d[4] if len(d) > 4 else {}).get("lid", NA.palpebra(i, d[0])), d[3], round(NA.fluttua(i, d[0]) * k / 2.0) / k)
            if d[0] in NA.NPC:
                NA.draw(F, d[0], *a, d[2])
            else:                                             # gli abitanti del paese (Bibbia: NPC approvati)
                PAESE.draw(F, d[0], *a)
            o, m = F.rgb.copy(), np.any(F.rgb != fr, axis=-1)
        else:
            k = ALTEZZA_M * pxm / PX_K1
            vista = d.get("vista", "davanti")
            if p[1] >= 0:                                     # ombra a terra
                yy, xx = np.ogrid[:H, :W]
                om = (((xx - sx) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1) & (depth > zcam(cam, p) - 0.6)
                fr[om] = (fr[om] * 0.62).astype(np.uint8)
            F = B.Fig(W, H, SB.PAL)
            F.rgb[:] = fr
            F.alpha[:] = False
            e = d["expr"]
            lid = AA.palpebra(i)
            if lid and e not in ("sorriso vero", "occhiolino", "spaventato", "sorpreso"):       # ciglia vive
                e = dict(e) if isinstance(e, dict) else dict(B.EXPR[e]) if e in B.EXPR else e
                if isinstance(e, dict):
                    e.update({"eyes": "closed"} if lid >= 1 else {"lid": max(e.get("lid", 0.0), lid)})
            posa, op = AA.posa(vista, i, k), dict(d.get("op", {}))
            if "passo" in d:
                posa, op = walk_opz(d["passo"], k)
            AU.draw(F, int(round(sx)), int(round(sy)), k, vista, d.get("cose", {"cartellino"}), d.get("br"), opzioni=op, posa=posa, expr=e)
            o, m = LU.grade(F.rgb, F.alpha, luce), F.alpha
        if v < 1 or sir > 0:                                  # buio dei neon e rosso della sirena anche sui personaggi
            f = o[m].astype(np.float32) * (0.42 + 0.58 * v) * (0.8 if idd == "1a3" and t >= 3.3 else 1)
            o = o.copy()
            o[m] = np.clip(f * (1 - 0.16 * sir) + np.array([255, 60, 30]) * 0.16 * sir, 0, 255).astype(np.uint8)
        cov = m & (depth < zcam(cam, (p[0], 1.0, p[2])) - 0.22)          # regola della profondità (Bibbia 2.12)
        o[cov] = prima[cov]
        fr = o
    return fr


# ---------------------------------------------------------------- effetti a pixel (livello separato o davanti alla scena)
ORO = ((122, 74, 8), (232, 168, 28), (255, 224, 104))


def moneta(fr, x, y, r, giro):
    yy, xx = np.mgrid[0:H, 0:W]
    rx = max(1.5, r * abs(math.cos(giro)))
    d = lambda g: ((xx - x) / (rx + g)) ** 2 + ((yy - y) / (r + g)) ** 2 <= 1
    fr[d(2)] = (40, 22, 10)
    fr[d(0)] = ORO[0]
    fr[d(-1.5) if rx > 3 else d(0)] = ORO[1]
    fr[d(0) & (xx < x - rx * 0.35) & (yy < y)] = ORO[2]


def puff(fr, x, y, u):
    for a in range(8):
        r, s = 6 + 26 * ease(u), max(1, int(round(4 * (1 - u))))
        cx, cy = int(x + r * math.cos(a * math.pi / 4)), int(y + r * math.sin(a * math.pi / 4))
        fr[cy - s:cy + s, cx - s:cx + s] = ORO[2] if a % 2 else (255, 246, 224)


def goccia(fr, x, y):
    for r, w in enumerate((1, 1, 1, 2, 2, 3, 4, 4, 4, 3)):
        fr[int(y) + r, int(x) - w:int(x) + w] = (214, 240, 252) if r < 5 else (110, 176, 224)


def zampa_card(fr, cam, c, t):
    """2a2: la zampa di Alex tiene il cartellino vero (3D) per l'angolo alto e lo infila nella timbratrice."""
    sx, sy, pxm = proietta(cam, (2.825, 1.42 - 0.26 * c + 0.235, -1.3))
    F = B.Fig(W, H, SB.PAL)
    F.rgb[:] = fr
    F.alpha[:] = False
    k = pxm * 0.0098
    x, y = sx - 13 * k, sy + 4 * k
    if t > 12.72:
        y -= 0
    am = B.tube(F, [(x - 190, y + 330), (x, y)], [8.5 * k, 6.0 * k])[0]
    M.paint_hand(F, (x, y), -52, k, 1, "presa", extra_body=am)
    return LU.grade(F.rgb, F.alpha, "alba_mare")


def stella(fr, x, y, r):
    """Luccichio a quattro punte."""
    if r < 1:
        return
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(np.abs(xx - x)) + np.sqrt(np.abs(yy - y))
    fr[d < math.sqrt(r) + 0.35] = (255, 224, 104)
    fr[d < math.sqrt(r)] = (255, 253, 240)


def fogli_volanti(fr, x, y, u, n):
    """Fogli che volano via (lo starnuto): partono da (x, y), salgono, girano e cadono."""
    if u < 0:
        return
    rg = np.random.default_rng(12)
    yy, xx = np.mgrid[0:H, 0:W]
    for _ in range(n):
        vx, vy, g, w = rg.choice((-1, 1)) * rg.uniform(110, 330), rg.uniform(-480, -230), rg.uniform(0, 6.28), rg.uniform(4, 9)
        cx, cy = x + vx * u + 10 * math.sin(3 * u + g), y + vy * u + 230 * u * u
        a, h = g + w * u * 0.5, 11 * abs(math.cos(g + w * u)) + 1.5
        dx, dy = (xx - cx) * math.cos(a) + (yy - cy) * math.sin(a), -(xx - cx) * math.sin(a) + (yy - cy) * math.cos(a)
        fr[(np.abs(dx) < 10) & (np.abs(dy) < h + 1.5)] = (120, 96, 72)
        fr[(np.abs(dx) < 8.5) & (np.abs(dy) < h)] = (255, 250, 236)


def grafica(fr, sub):
    """Sottotitolo nel riquadro blu notte (Bibbia 5.4) a y circa 550, firma sotto."""
    import textwrap
    if sub:
        s = sub.replace("*", "\x01")
        righe = textwrap.wrap(s, 50 if len(s) <= 50 else max(30, len(s) // 2 + 6))      # due righe pari, mai una parola sola a capo
        righe = [r.replace("\x01", "*") for r in righe]
        for j, r in enumerate(righe):                         # parola chiave spezzata a capo: chiudi e riapri
            if r.count("*") % 2:
                righe[j] += "*"
                if j + 1 < len(righe):
                    righe[j + 1] = "*" + righe[j + 1]
        w, y0 = max(HV.measure(r) for r in righe), 550 - (len(righe) - 1) * 6
        HV.box(fr, (W - w) // 2 - 8, y0 - 5, (W + w) // 2 + 8, y0 + 12 * len(righe) + 1)
        for j, r in enumerate(righe):
            HV.text(fr, r, (W - HV.measure(r)) // 2, y0 + 12 * j)
    HV.text(fr, "@8bititaly", 12, 622)


def titolo(fr, t, a, b, testo, stile, sc, y, da=-1):
    """Entra dall'alto col rimbalzo in 5 fotogrammi, esce salendo."""
    if not a <= t < b:
        return
    dy = da * 36 * (1 - out((t - a) / 0.17)) + da * (30 * ease((t - b + 0.1) / 0.1) if t > b - 0.1 else 0)
    AF.draw(fr, 180, int(round(y + dy)), testo, stile, sc, "center")


SUB = [(0.38, 3.2, "In Italia esiste un *reato* che nessun codice riporta:"), (3.2, 5.0, "uscire dal lavoro *in orario*."),
       (5.2, 7.14, "Dove vai? Sono ancora *le cinque*!"), (7.25, 8.95, "Ma il turno *è finito*."),
       (9.65, 11.25, "Prima regola: la *puntualità*."), (11.25, 12.95, "Si arriva *dieci minuti prima*."), (12.95, 13.95, "*Gratis*."),
       (14.05, 16.4, "Il titolare, invece, arriva *quando può*.")]


def disegna(i, fin, depth):
    t = i / FPS
    idd, a, _ = inq(t)
    cam = camera(idd, t)
    mo = modulo(idd)
    if mo:
        fr = personaggi(fin.copy(), depth, idd, getattr(mo, "tempo", lambda _, x: x)(idd, t), cam)
        mo.sopra(fr, idd, t, cam, i)
        return fr
    fr = personaggi(fin.copy(), depth, idd, t, cam)
    if idd == "1a2" and t >= 2.55:
        x, y, pxm = proietta(cam, (-1.75, 1.92, -2.95))
        AF.draw(fr, int(x), int(y - 30 - 10 * out((t - 2.55) / 0.15)), "!", "gold", 3, "center")
    if idd == "1b" and 5.45 <= t < 7.1:
        x, y, pxm = proietta(cam, (0.27, 1.62, -0.75))
        goccia(fr, x, y + ((t - 5.45) * 1.2 % 1) * 40)
    if idd == "2a2":
        fr = zampa_card(fr, cam, card(t), t)
        if 12.1 <= t < 12.35:                                 # scintille del timbro
            x, y, _ = proietta(cam, (2.8, 1.3, -1.3))
            puff(fr, x, y - 16, (t - 12.1) / 0.25)
    if idd == "2a3":
        x, y, _ = proietta(cam, (2.27, 1.28, -1.0))
        if t < 13.12:
            moneta(fr, x, y - 14 * out((t - 12.95) / 0.14), 17, 0.9 - (t - 12.95) * 8)
        elif t < 13.4:
            puff(fr, x, y - 14, (t - 13.12) / 0.28)
    return fr


TITOLI = [(0.5, 2.0, "17:00", "gold", 3, 104), (7.45, 9.0, "COME FUNZIONA", "cream", 1, 104), (7.7, 9.0, "UN'AZIENDA", "gold", 2, 122), (7.95, 9.0, "ITALIANA", "gold", 2, 156),
          (9.5, 11.25, "07:50", "gold", 3, 104), (13.05, 14.0, "GRATIS", "cream", 3, 104), (14.2, 16.4, "10:40", "gold", 3, 104)]

DOPPIONI = {"GRATIS", "SPIRITO", "GIUSTO!", "TRADUTTORE", "AGOSTO?!", "MI DIMETTO"}      # coi sottotitoli grandi la stessa parola si leggerebbe due volte


@functools.lru_cache(1)
def _gruppi():
    from serie.artisti import sottotitoli as T
    gr = T.gruppi(None, PAROLE, ".?!:")
    tagli = [p for _, p, _ in tutte()]
    for g in gr:                                              # la coda di una frase non deve restare sulla scena dopo
        ultima = g[2][-1][-1][1]
        fin = [c for c in tagli if ultima + 0.3 < c < g[1] and g[1] - c <= 0.45]
        if fin:
            g[1] = fin[0] + 0.04                              # disegna() anticipa di 0,04 s
    return gr


def testi(fr, t):
    """Livello delle scritte, sopra il fotogramma pulito: titoli, sottotitoli grandi come nella serie degli artisti, firma."""
    from serie.artisti import sottotitoli as T
    for a, b, *x in TITOLI:
        if RIQUADRO or x[0] not in DOPPIONI:
            titolo(fr, t, a, b, *x)
    for n in (2, 3, 4, 5):
        for a, b, *x in parte(n).TITOLI:                      # la seconda riga entra dal basso: non copre la prima
            if RIQUADRO or x[0] not in DOPPIONI:
                titolo(fr, t, a, b, *x, da=1 if x[3] == 138 else -1)
    if RIQUADRO:                                              # stile normale (Bibbia 5.4)
        grafica(fr, next((x for n in (1, 2, 3, 4, 5) for a, b, x in (SUB if n == 1 else parte(n).SUB) if a <= t < b), ""))
    else:
        T.disegna(fr, _gruppi(), t, SUB_Y, pieno=True)
    return fr


def pronto(i):
    return testi(np.array(Image.open(f"{PULITI}/{i:04d}.png").convert("RGB")), i / FPS)


# ---------------------------------------------------------------- palette fissa del video, render
def _campioni(job):
    from engine.web3d import frames
    tipo, x = job
    if tipo == "sb":                                          # scene delle altre parti: dal mondo dello storyboard
        q = SB.S[x]
        w3 = {"place": q.get("luogo", "ufficio"), "loop_period": 8, "ritratto": NA.ritratto(), **q.get("extra", {}), "cam": q["cam"], "shots": [q["cam"]], "camShots": [q["cam"]]}
        spec = {"name": "azienda", "style": "v3", "lang": "it", "bpm": 120, "hud": False, "audio": False, "sky": q.get("sky", "giorno"), "world3d": w3,
                "scenes": [{"name": "s", "duration": 1.0, "subtitle": [], "events": []}]}
        ws, bd, tt = world_spec(spec), sky_backdrop(spec), [0.25]
    else:
        spec, ws, bd = mondo(x)
        a, b = next((s[1], s[2]) for s in INQ if s[0] == x)
        tt = [a + 0.1, (a + b) / 2, b - 0.1]
    pr = dict(spec, _palette_probe=True)
    return [style_glow(put_sky(r, bd, t), pr, noglow_mask(r, spec)) for r, t in zip(frames(ws, [(t, t % P) for t in tt]), tt)]


def palette():
    from concurrent.futures import ProcessPoolExecutor
    jobs = [("sb", k) for k in ("3a", "3b", "4a3", "5b", "6b", "6d", "7b", "10a")] + [("inq", s[0]) for s in INQ]
    with ProcessPoolExecutor(4) as ex:
        im = [x for r in ex.map(_campioni, jobs) for x in r]
    os.makedirs(TMP, exist_ok=True)
    json.dump(median56(np.concatenate(im, 0)), open("audio/voice/azienda/palette56.json", "w"))
    print("palette da", len(im), "fotogrammi")


def _pal():
    return json.load(open("audio/voice/azienda/palette56.json"))


def rendi(p, q, passo=1):
    from engine.stabilize import Deflicker
    from engine.web3d import frames
    os.makedirs(PULITI, exist_ok=True)
    for idd, a, b in tutte():
        run = [i for i in range(p, q, passo) if a - 1e-6 <= i / FPS < b - 1e-6]
        if not run:
            continue
        spec, ws, bd = mondo(idd)
        spec["_palette_v3"] = _pal()
        tt = [(i / FPS, giro(idd, i / FPS) % P) for i in run]
        dep = [profondita(r) for r in frames(dict(ws, depthPass=True), tt)]
        stab, k = Deflicker(), 0

        def emit(raw):
            nonlocal k
            if raw is not None:
                i = run[k]
                Image.fromarray(disegna(i, finish_frame(raw, spec, bd, i / FPS), dep[k])).save(f"{PULITI}/{i:04d}.png")
                k += 1
        for raw, i in zip(frames(ws, tt), run):
            c0, c1 = camera(idd, i / FPS), camera(idd, (i + 1) / FPS)
            emit(stab.push(raw, None, bool(passo == 1 and np.linalg.norm(np.subtract(c0["eye"], c1["eye"])) < 0.05 and abs(c0["mm"] - c1["mm"]) < 0.2)))
        emit(stab.flush())
        print(idd, "fatto", flush=True)


def prova(tempi):
    from concurrent.futures import ProcessPoolExecutor
    ii = [int(round(float(t) * FPS)) for t in tempi]
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(rendi, ii, [i + 1 for i in ii]))
    im = Image.fromarray(np.concatenate([np.pad(pronto(i), ((0, 0), (0, 6), (0, 0))) for i in ii], 1))
    im.save(f"{OUT}/_prova.png")


# ---------------------------------------------------------------- audio
def campanella():
    from engine.audio import synth as S
    d = 0.9
    return sum(S.sine(f, d) * g for f, g in ((1318, 0.6), (2637, 0.3), (3520, 0.15))) * np.exp(-np.arange(int(d * S.SR)) / S.SR * 5)


def allarme(d):
    from engine.audio import synth as S
    n = int(d * S.SR)
    f = np.where((np.arange(n) / S.SR * 2).astype(int) % 2 == 0, 740.0, 555.0)
    return S.lowpass(S.square(f, d, 0.4)[:n], 2200) * S.env(n, 0.03, 0.1, 0.9, 0.2)


def motore(d):
    from engine.audio import synth as S
    n = int(d * S.SR)
    x = S.square(np.linspace(95, 42, n), d, 0.35)[:n] + 0.5 * S.noise(d, 4)[:n]
    return S.lowpass(x, 420) * np.minimum(1, np.arange(n) / S.SR * 3) * np.linspace(1, 0.15, n)


def tonfo(seme, taglio=500, d=0.2):
    from engine.audio import synth as S
    return S.lowpass(S.noise(d, seme), taglio) * np.exp(-np.arange(int(d * S.SR)) / S.SR * 14)


def starnuto():
    from engine.audio import synth as S
    n = int(0.35 * S.SR)
    x = S.noise(0.35, 5)[:n] - 0.6 * S.lowpass(S.noise(0.35, 5)[:n], 700)
    return x * np.minimum(1, np.arange(n) / S.SR * 60) * np.exp(-np.arange(n) / S.SR * 13)


def onda(d):
    from engine.audio import synth as S
    n = int(d * S.SR)
    return S.lowpass(S.noise(d, 6)[:n], 1500) * np.sin(np.pi * np.arange(n) / n) ** 2


def effetti(S):
    """(istante, suono, guadagno) della parte 1."""
    n = lambda d, s, c: S.lowpass(S.noise(d, s), c) * np.exp(-np.arange(int(d * S.SR)) / S.SR * 14)
    fx = [(0.5, campanella(), 1.0), (0.5, S.sfx("click"), 0.7), (1.15, S.sfx("whoosh", 2), 0.35), (2.55, S.sfx("dundun"), 0.5), (3.25, allarme(1.7), 0.35), (3.25, S.sfx("pop"), 0.5),
          (5.02, S.sfx("whoosh", 5), 0.8), (5.32, S.sfx("boom"), 0.6), (6.1, S.sfx("whoosh", 7), 0.4), (7.45, S.sfx("pop"), 0.6), (7.7, S.sfx("pop"), 0.6), (7.95, S.sfx("boom"), 0.7),
          (9.5, S.sfx("tick"), 1.0), (9.8, S.sfx("tick"), 1.0), (10.0, S.sfx("click"), 0.8), (11.5, S.sfx("swish"), 0.5), (12.1, n(0.25, 3, 900), 1.6), (12.1, S.sfx("click"), 1.0), (12.2, S.sfx("ping"), 0.6),
          (12.95, S.sfx("ping"), 0.8), (13.12, S.sfx("pop"), 0.9), (13.95, motore(1.25), 0.9), (15.1, n(0.2, 8, 500), 1.6), (14.2, S.sfx("pop"), 0.5)]
    return fx + [(9.0 + 0.5 * k + 0.2, n(0.12, 20 + k, 350), 0.9) for k in range(4)]                    # passi


KICK_INTERO = -13                                            # nel video intero la cassa sta sotto la musica
KICK_DB = -6                                                 # le parti possono avere il loro (KICK_DB nel file della parte)
PLAN = [(0, 0), (0.5, 2), (2.5, 1), (5.0, 1), (7.5, 3), (9.0, 1), (11.0, 2), (14.0, 3)]


def audio(parte_n, intero=False):
    """VOCE > MUSICA > EFFETTI (Bibbia 5.5), costruito sul tempo assoluto del video e poi tagliato sulla parte."""
    import soundfile as sf
    from engine.audio import song_azienda as SONG
    from engine.audio import synth as S
    from tools.proof_la_freccia import passa_alto
    a, b = (0.0 if intero else PARTI[parte_n][0]), PARTI[parte_n][1]
    sr, n = S.SR, int(b * S.SR)
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-12)
    voce = np.zeros(n)
    for r in VOCI:
        if r["inizio"] >= b:
            continue
        x, vsr = sf.read(f"{VOX}/{r['id']}.wav", dtype="float64")
        x = np.interp(np.arange(int(len(x) * sr / vsr)) / sr, np.arange(len(x)) / vsr, x)
        j = int(r["inizio"] * sr)
        x = passa_alto(x, 200, sr, 8)[:n - j]
        x *= 0.072 / rms(x) * (0.9 if r["id"] == "10c" else 1)      # tutti allo stesso volume, dopo il taglio dei bassi
        voce[j:j + len(x)] += x
    spans = [(r["inizio"], r["fine"]) for r in VOCI if r["inizio"] < b]
    par = np.zeros(n, bool)
    for x, y in spans:
        par[int(x * sr):int(y * sr)] = True
    rv = rms(voce[par])
    mus = SONG.musica(b, PLAN + [x for k in range(2, parte_n + 1) for x in parte(k).PLAN])[:n]
    fx = np.zeros((n + sr * 3, 2))
    for t, s, g in effetti(S) + [x for k in range(2, parte_n + 1) for x in parte(k).effetti(S, sys.modules[__name__])]:
        S.add(fx, s / max(1e-9, np.abs(s).max()), t, g)
    fx = np.stack([passa_alto(c, 180, sr, 4) for c in fx[:n].T], 1)
    att = np.abs(fx).max(1) > 1e-3
    dm, df = (S.duck_env(b, spans, 10 ** (-x / 20), 0.12)[:n, None] for x in (8, 9))
    m = voce[:, None] + mus * (10 ** (-9 / 20) * rv / rms(mus)) * dm + fx * (10 ** (-10 / 20) * rv / rms(fx[att])) * df
    tk = np.arange(int((0.35 if parte_n == 1 else 0.48) * sr)) / sr                       # cassa morbida su ogni battito: tiene il polso a 120 BPM (come La freccia)
    kk = np.sin(2 * np.pi * np.cumsum(50 * (1 + 1.5 * np.exp(-tk * 30))) / sr) * np.exp(-tk * (getattr(parte(parte_n), 'KICK_CODA', 9) if parte_n > 1 else 9))
    kick = np.zeros((n + sr, 2))
    for q in range(int(b / 0.5) + 1):
        S.add(kick, kk, q * 0.5, 1.0)
    pausa = getattr(parte(parte_n), "KICK_PAUSA", None) if parte_n > 1 else None
    rk = rms(kick[:n])
    if pausa:                                                 # la battuta che ferma la musica: resta solo l'orologio
        kick *= S.duck_env(len(kick) / sr, [pausa], 0.12, 0.03)[:len(kick), None]
    kdb = KICK_INTERO if intero else getattr(parte(parte_n), 'KICK_DB', KICK_DB) if parte_n > 1 else KICK_DB
    m = m + kick[:n] * rms(m) * 10 ** (kdb / 20) / rk
    m = m[int(a * sr):]
    os.makedirs(TMP, exist_ok=True)
    S.write_wav(f"{TMP}/raw{'_intero' if intero else parte_n}.wav", m / np.abs(m).max() * 0.9)
    dst = f"{TMP}/audio{'_intero' if intero else parte_n}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/raw{'_intero' if intero else parte_n}.wav", "-af", f"afade=t=in:d=0.02,afade=t=out:st={b - a - 0.02}:d=0.02,"
                    "alimiter=limit=0.5:attack=1:release=50,loudnorm=I=-14:TP=-2.5:LRA=11", "-ar", "48000", "-ac", "2", dst], check=True)
    return dst


def monta(parte_n, intero=False):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    a, b = (0.0 if intero else PARTI[parte_n][0]), PARTI[parte_n][1]
    dst = f"{OUT}/06_prova_intera.mp4" if intero else f"{OUT}/05_prova_parte{parte_n}.mp4"
    wr = VideoWriter(dst, FPS, audio(parte_n, intero), b - a, size=(W, H), scale=3)
    keys = []
    for i in range(round(a * FPS), round(b * FPS)):
        im = pronto(i)
        wr.write(im)
        if i % 15 == 0:
            keys.append((i / FPS, im))
    wr.close()
    contact_sheet(keys, dst.replace(".mp4", "_foglio.png"), cols=18 if intero else 11, title=f"Azienda italiana, parte {parte_n}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst, "-vf", "scale=720:1280:flags=neighbor", "-c:v", "libx264", "-crf", "24" if intero else "23", *(["-maxrate", "3500k", "-bufsize", "7000k"] if intero else []), "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy",
                    "-movflags", "+faststart", dst.replace(".mp4", "_ipad.mp4")], check=True)      # copia leggera da guardare
    subprocess.run([sys.executable, "-m", "engine.qa", dst] + ([] if intero else ["--no-loop"]))


def main(a):
    cmd = a[0] if a else ""
    if cmd == "palette":
        palette()
    elif cmd == "prova":
        prova(a[1:])
    elif cmd == "pezzo":
        rendi(int(a[1]), int(a[2]))
    elif cmd == "audio":
        print(audio(int(a[1])))
    elif cmd == "monta":
        monta(int(a[1]))
    elif cmd == "unisci":                                     # le 5 parti in un video solo di 90 s, audio mixato da capo
        monta(5, intero=True)
    elif cmd == "puliti":                                     # fotogrammi senza scritte da x a y secondi: 4 processi divisi sui tagli
        x, y = float(a[1]), float(a[2])
        tagli = sorted({round(v * FPS) for _, p, q in tutte() for v in (p, q) if x <= v <= y} | {round(x * FPS), round(y * FPS)})
        c = [min(tagli, key=lambda v: abs(v - (x + (y - x) * j / 4) * FPS)) for j in range(5)]
        pr = [subprocess.Popen([sys.executable, "-m", "tools.proof_azienda", "pezzo", str(p), str(q)], stdout=open(f"{TMP}/log{p}.txt", "w"), stderr=subprocess.STDOUT) for p, q in zip(c, c[1:])]
        assert not any([p.wait() for p in pr]), "un pezzo si è fermato: vedi output/azienda/_proof/log*.txt"
    elif cmd == "tutto":
        x, y = (round(v * FPS) for v in PARTI[int(a[1])])
        c = [round(x + (y - x) * j / 4) for j in range(5)]
        pr = [subprocess.Popen([sys.executable, "-m", "tools.proof_azienda", "pezzo", str(p), str(q)], stdout=open(f"{TMP}/log{p}.txt", "w"), stderr=subprocess.STDOUT) for p, q in zip(c, c[1:])]
        assert not any([p.wait() for p in pr]), "un pezzo si è fermato: vedi output/azienda/_proof/log*.txt"
        monta(int(a[1]))


if __name__ == "__main__":
    main(sys.argv[1:])
