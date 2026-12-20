"""PROOF di "La freccia, questa sconosciuta" (18/12/2026, PROVA). Storyboard approvato: output/la_freccia/storyboard.png.

    python3 -m tools.proof_la_freccia tutto          # palette, 4 pezzi in parallelo, audio, montaggio, foglio, QA
    python3 -m tools.proof_la_freccia prova 1.0 57.5 # solo alcuni istanti -> output/la_freccia/proof_prova.png
    python3 -m tools.proof_la_freccia parte 0 300    # un pezzo (PNG in output/la_freccia/_proof/)
    python3 -m tools.proof_la_freccia monta          # audio + montaggio + QA dai PNG

Tempi e inquadrature: tools/scaletta_freccia.py (voce B2 veloce, 90 s). Mondo 3D: world/places/auto.js (abitacolo),
world/places/rotonda.js (rotonda, gialla, SUV). Alex 2.5D alla guida (zampe sopra il volante, gesti liberi), Spicchio
sul sedile accanto, cerchio parlante quando chi parla non si vede, IMPACT "SUV" (4b), frecce + "?" (3d), zampa coi
10 euro (5a). Musica chiptune 120 BPM (engine/audio/song_la_freccia.py) + clic della freccia + colpo dell'IMPACT.
Loop: l'ultima inquadratura è la stessa camera della prima, Alex torna alla posa d'apertura.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import textwrap

import numpy as np
from PIL import Image

from characters import alex as AL
from characters import alex_anim as AA
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import npc_base as NB
from characters import spicchio as SP
from characters.base import lupo_base_v2 as B
from engine.gfx import cerchio_parlante as CER
from engine.world_video import finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools import prova_freccia as PF
from tools import scaletta_freccia as SC
from tools import storyboard_la_freccia as SB
from tools.proof_columbus import profondita, zcam
from tools.storyboard_columbus import grafica
from tools.storyboard_who_is_alex import ALTEZZA_M, PX_K1, proietta

ROOT = PF.ROOT
OUT = PF.OUT
TMP = os.path.join(OUT, "_proof")
W, H, FPS = 360, 640, 30
DUR = SC.DURATA
N = int(round(DUR * FPS))
P = 9.0                                   # periodo d'ambiente: 10 giri in 90 s (loop esatto)
TAGLI, VOCI, _ = SC.scaletta()
FINE = [t for t, _ in TAGLI[1:]] + [DUR]
SHOTS = [(t0, t1, idd) for (t0, idd), t1 in zip(TAGLI, FINE)]
VOCE = os.path.join(OUT, "voce_scaletta.wav")
TENUTA_LEVA = 1.6                          # 2a: la zampa resta sul volante, poi i 5 cm (clip approvata spostata)

# ---------------------------------------------------------------- espressioni e gesti per battuta
ALEX_EXPR = {0: "ma che fai", 2: "sicuro", 4: "capisci", 5: "sicuro", 7: "ma che fai", 8: "capisci", 9: "sicuro",
             11: "ma che fai", 13: "ma che fai", 14: "sicuro", 16: "sicuro", 18: "ma che fai", 19: "capisci",
             20: "ma che fai", 22: "sorriso vero", 23: "ma che fai", 24: "capisci"}
SPI_EXPR = {1: "sorpresa", 3: "furba", 6: "furba", 10: "furba", 12: "furba", 15: "sorpresa", 17: "furba", 21: "furba"}
TIENE = PF.TIENE
GESTI = {                                  # braccio destro di Alex (a destra sullo schermo) durante la battuta
    "aperta": M.Arm(60, -110, "aperta", front=True),      # all'altezza del petto, davanti al corpo (foglio gesti)
    "indica": M.Arm(70, -130, "indica", front=True),
    "palmo": M.Arm(45, -100, "palmo", front=True),
}
# (battuta, da, a in frazione della battuta, gesto)
GESTO = [(0, 0.3, 0.95, "aperta"), (2, 0.15, 0.6, "indica"), (7, 0.1, 0.9, "aperta"), (8, 0.0, 1.0, "indica"),
         (13, 0.05, 0.95, "aperta"), (14, 0.2, 0.9, "indica"), (16, 0.0, 0.12, "palmo"), (18, 0.1, 0.9, "aperta"),
         (19, 0.0, 1.0, "indica"), (22, 0.1, 0.9, "palmo"), (23, 0.1, 0.9, "aperta"), (24, 0.0, 1.0, "indica")]
OCCHIOLINO = (VOCI[-1]["fine"] + 0.05, VOCI[-1]["fine"] + 0.6)


def shot(t):
    for s in SHOTS:
        if s[0] - 1e-6 <= t < s[1]:
            return s
    return SHOTS[-1]


def _mix_arm(a, b, u):
    if u <= 0:
        return a
    if u >= 1:
        return b
    return M.Arm(a.a1 + (b.a1 - a.a1) * u, a.a2 + (b.a2 - a.a2) * u, a.hand if u < 0.5 else b.hand,
                 wrist=a.wrist + (b.wrist - a.wrist) * u, front=b.front if u >= 0.5 else a.front)


def braccio_destro(t):
    for k, a, b, g in GESTO:
        v = VOCI[[x["i"] for x in VOCI].index(k)]
        t0, t1 = v["inizio"] + a * v["durata"], v["inizio"] + b * v["durata"]
        if t0 - 0.2 <= t < t1 + 0.2:
            u = min((t - (t0 - 0.2)) / 0.2, ((t1 + 0.2) - t) / 0.2)
            return _mix_arm(TIENE, GESTI[g], SC_ease(u))
    return TIENE


def SC_ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def voce_a(t, margine=0.0):
    return next((v for v in VOCI if v["inizio"] - margine <= t < v["fine"] + margine), None)


def espressioni(t):
    """(Alex, Spicchio) all'istante t: l'ultima battuta di ciascuno decide; prima di parlare, posa d'apertura."""
    if OCCHIOLINO[0] <= t < OCCHIOLINO[1]:
        return "occhiolino", "furba"
    if t >= OCCHIOLINO[1] or t < VOCI[0]["inizio"]:
        return "sicuro", "neutro"
    ae, se = "sicuro", "neutro"
    for v in VOCI:
        if v["inizio"] > t:
            break
        if v["chi"] == "A":
            ae = ALEX_EXPR.get(v["i"], ae)
            if t > v["fine"] + 1.2:
                ae = "sicuro"
        else:
            se = SPI_EXPR.get(v["i"], se)
            if t > v["fine"] + 1.5:
                se = "neutro"
    return ae, se


# ---------------------------------------------------------------- testi: sottotitoli e fumetti a pezzi
def pezzi(v):
    """Battute lunghe in pezzi di frase (proposta 2 approvata): [(t0, t1, testo)] a tempo per caratteri."""
    frasi = [f.strip() for f in re.findall(r"[^.!?…]+(?:\.\.\.|[.!?…])*", v["testo"]) if f.strip()]
    blocchi, cur = [], ""
    for f in frasi:
        if cur and len(cur) + len(f) > 70:
            blocchi.append(cur)
            cur = f
        else:
            cur = (cur + " " + f).strip()
    blocchi.append(cur)
    tot = sum(len(b) for b in blocchi)
    out, t = [], v["inizio"]
    for b in blocchi:
        d = v["durata"] * len(b) / tot
        out.append((t, t + d, b))
        t += d
    return out


def testo_a(t):
    """(voce, testo) da leggere a t: dal pezzo attivo fino a 0,5 s dopo la fine (mai sopra la battuta dopo)."""
    for k, v in enumerate(VOCI):
        fine = min(v["fine"] + 0.5, VOCI[k + 1]["inizio"] - 0.05) if k + 1 < len(VOCI) else v["fine"] + 0.5
        if v["inizio"] - 0.1 <= t < fine:
            ps = pezzi(v)
            for j, (a, b, tx) in enumerate(ps):
                if t < (ps[j + 1][0] if j + 1 < len(ps) else fine):
                    return v, SB.scritta(tx)
    return None, ""


# ---------------------------------------------------------------- bocche dalla voce
_LV = None


def bocche():
    global _LV
    if _LV is None:
        import soundfile as sf
        x, sr = sf.read(VOCE, dtype="float32")
        hop = sr // FPS
        env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if (i + 1) * hop <= len(x) else 0.0
                        for i in range(N)])
        ref = np.percentile(env[env > 1e-4], 90)
        lv = np.where(env < 0.12 * ref, 0, np.where(env < 0.5 * ref, 1, 2))
        lv[1::2] = lv[0::2][:len(lv[1::2])]
        _LV = lv
    return _LV


def talk(i, chi):
    t = i / FPS
    v = voce_a(t)
    return int(bocche()[min(i, N - 1)]) if v and v["chi"] == chi else 0


# ---------------------------------------------------------------- camere e mondo per inquadratura
def _lerp(a, b, u):
    return [x + (y - x) * u for x, y in zip(a, b)]


def _cam_mossa(c0, c1, u):
    return {"eye": _lerp(c0["eye"], c1["eye"], u), "target": _lerp(c0["target"], c1["target"], u),
            "mm": c0["mm"] + (c1["mm"] - c0["mm"]) * u}


def _orbita(cam, gradi):
    e, tg = np.array(cam["eye"], float), np.array(cam["target"], float)
    a = math.radians(gradi)
    d = e - tg
    x, z = d[0] * math.cos(a) - d[2] * math.sin(a), d[0] * math.sin(a) + d[2] * math.cos(a)
    return {"eye": [tg[0] + x, e[1], tg[2] + z], "target": list(tg), "mm": cam["mm"]}


def camera(idd, u, d):
    """Camera dell'inquadratura idd a u secondi dall'inizio (d = durata)."""
    luogo, cam, opt, _, _ = SB.SHOT[idd]
    q = SC_ease(u / d)
    if idd == "3a":
        return _orbita(dict(cam, eye=[cam["eye"][0], 24 - 2 * q, cam["eye"][2]]), 12 * q)        # gira verso il viale libero (a -12 entrava un tetto)
    if idd == "3b":
        return _cam_mossa(cam, dict(cam, eye=[cam["eye"][0], cam["eye"][1], cam["eye"][2] - 1.2]), q)
    if idd in ("4c", "5b"):
        return _cam_mossa(cam, dict(cam, mm=cam["mm"] + 3), q)
    if idd == "2a":
        return PF.CAM_LEVA
    if idd == "2b":
        return PF.CAM_SPIA
    if luogo == "auto":
        return dinamica(idd, SHOT_T[idd][0] + u, cam)
    return cam


# ---------------------------------------------------------------- camere vive in macchina (Giulio, 20/12)
SHOT_T = {idd: (a, b) for a, b, idd in SHOTS}
DUE_SHOT = {"1b", "4a", "6a"}                      # inquadrature a due: la camera va su chi parla
PUNCH = {8, 19, 24}                                # "Capisci?": zoom secco di mezzo secondo
DERIVA_E, DERIVA_T = 0.018, 0.012                  # camera a mano: pochi cm, lentissima (periodo 90 s, loop esatto)


def _deriva(t):
    w = 2 * math.pi / DUR
    e = [DERIVA_E * math.sin(7 * w * t + 0.4), 0.6 * DERIVA_E * math.sin(11 * w * t + 1.3), 0.0]
    g = [DERIVA_T * math.sin(5 * w * t + 2.1), 0.7 * DERIVA_T * math.sin(9 * w * t + 0.2), 0.0]
    return e, g


def _fuoco(chi, cam):
    """Inquadratura stretta su chi parla, ricavata dalla camera a due: centro sul personaggio, ottica più lunga."""
    x = PF.ALEX[0] if chi == "A" else PF.SPICCHIO[0]
    y = 1.38 if chi == "A" else 1.3
    return {"eye": [cam["eye"][0] + 0.28 * x, cam["eye"][1], cam["eye"][2] + 0.25],
            "target": [0.9 * x, y, cam["target"][2]], "mm": cam["mm"] + 13}


def dinamica(idd, t, cam):
    """Camera dell'abitacolo all'istante t: piccolo avvicinamento lento lungo l'inquadratura, deriva a mano, zoom su
    chi parla nelle inquadrature a due, zoom secco sui "Capisci?". All'inizio del video e alla fine (dopo
    l'occhiolino) è la camera base: il loop resta perfetto."""
    s0, s1 = SHOT_T[idd]
    q = SC_ease((t - s0) / max(0.1, s1 - s0))
    c = {"eye": list(cam["eye"]), "target": list(cam["target"]), "mm": cam["mm"]}
    if idd in DUE_SHOT:
        w, prima = 0.0, None
        for v in VOCI:
            if s0 - 0.01 <= v["inizio"] < s1 and v["inizio"] - 0.15 <= t:
                prima = v
        if prima is not None:
            # entra in 0,45 s dall'inizio della battuta; la battuta prima (se c'era) lascia il posto
            w = SC_ease((t - prima["inizio"] + 0.15) / 0.45)
            dopo = _fuoco(prima["chi"], cam)
            prec = [v for v in VOCI if s0 - 0.01 <= v["inizio"] < prima["inizio"]]
            da = _fuoco(prec[-1]["chi"], cam) if prec else c
            c = _cam_mossa(da, dopo, w)
    else:
        c["mm"] += 3.0 * q                                     # avvicinamento lento lungo tutta l'inquadratura
    for v in VOCI:
        if v["i"] in PUNCH and s0 - 0.01 <= v["inizio"] < s1 and t >= v["inizio"] - 0.05:
            c["mm"] += 5.0 * SC_ease((t - v["inizio"] + 0.05) / 0.25)
    e, g = _deriva(t)
    c["eye"] = [a + b for a, b in zip(c["eye"], e)]
    c["target"] = [a + b for a, b in zip(c["target"], g)]
    if idd == "6b":                                           # dopo l'occhiolino torna alla camera base (= primo fotogramma)
        r = SC_ease((t - OCCHIOLINO[1]) / max(0.1, DUR - 0.15 - OCCHIOLINO[1]))
        e0, g0 = _deriva(t)
        base = {"eye": [a + b for a, b in zip(cam["eye"], e0)], "target": [a + b for a, b in zip(cam["target"], g0)],
                "mm": cam["mm"]}
        c = _cam_mossa(c, base, r)
    return c


# percorsi delle auto (metri lungo il percorso di rotonda.js) da-a nell'inquadratura
# SUV più veloce (Giulio, 20/12): circa 2-3 volte la velocità del primo proof
CORSA = {"3a": ("giallaS", 30, 44), "3b": ("giallaS", 34, 40), "3c": ("giallaS", 42, 48), "4b": ("suvS", 1, 13),
         "4c": ("suvS", 11.5, 14), "4d": ("suvS", 41, 52), "4e": ("suvS", 30, 50), "5a": ("suvS", 43.5, 44.5),
         "5b": ("suvS", 50, 82)}


def _leva_corsa(t):
    """2a-2b: la leva va giù coi 5 cm della zampa e resta giù; altrove ferma."""
    s0, s1, idd = shot(t)
    if idd == "2a":
        return PF._corsa(t - s0 - TENUTA_LEVA)
    return 1.0 if idd == "2b" else 0.0


def _freccia(t):
    s0, _, idd = shot(t)
    if idd == "2a":
        return "sx" if t - s0 - TENUTA_LEVA >= 1.5 - 1e-6 else None
    return "sx" if idd == "2b" else None


def spec_of(s0, s1, idd):
    luogo = SB.SHOT[idd][0]
    d = s1 - s0
    cams = [camera(idd, max(0.0, min(d, i / FPS - s0)), d) for i in range(N)]
    if luogo in ("auto", "clip"):
        w3 = {"place": "auto", "loop_period": P, "camFrames": cams,
              "levaFrames": [_leva_corsa(i / FPS) for i in range(N)],
              "frecciaFrames": [_freccia(i / FPS) for i in range(N)]}
    else:
        w3 = {"place": "rotonda", "loop_period": P, "camFrames": cams, "verdeFreccia": "dx"}
        w3.update({k: v for k, v in SB.SHOT[idd][2].items() if k not in ("giallaS", "suvS")})
        if idd in CORSA:
            chiave, a, b = CORSA[idd]
            w3[chiave.replace("S", "Frames")] = [a + (b - a) * max(0.0, min(1.0, (i / FPS - s0) / d)) for i in range(N)]
    return {"name": "la_freccia", "style": "v3", "lang": "it", "bpm": 120, "hud": False, "audio": False,
            "sky": "giorno", "world3d": w3, "scenes": [{"name": "s", "duration": DUR, "subtitle": [], "events": []}]}


_SPEC = {}


def spec_cache(s):
    if s[2] not in _SPEC:
        _SPEC[s[2]] = spec_of(*s)
    return _SPEC[s[2]]


def tau(t):
    return t % P


# ---------------------------------------------------------------- personaggi in macchina
def personaggi(fr, cam, depth, i):
    t = i / FPS
    ae, se = espressioni(t)
    # Spicchio: dietro Alex, fluttua 1 px su e giù a ritmo
    sx, sy, pxm = proietta(cam, PF.SPICCHIO)
    k = SP.METRI * pxm / SP.H_TOT
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    bob = 1 if (i // 15) % 2 else 0
    ts = talk(i, "S")
    SP.draw(F, int(round(sx)), int(round(sy)) - bob, k, expr="parla" if ts and se == "neutro" else se, pose="riposo",
            vista="34specchio", ombra=False, talk=ts or None)
    m = np.any(F.rgb != fr, axis=-1)
    fr = PF._davanti(F.rgb.copy(), fr, m, depth, zcam(cam, (PF.SPICCHIO[0], 1.2, PF.SPICCHIO[2])))
    # Alex alla guida
    sx, sy, pxm = proietta(cam, PF.ALEX)
    k = ALTEZZA_M * pxm / PX_K1
    prima = fr.copy()
    F = B.Fig(W, H, PF.PAL)
    F.rgb[:] = fr
    F.alpha[:] = False
    op = {"braccio sinistro": TIENE, "braccio destro": braccio_destro(t), "talk": talk(i, "A")}
    posa = AA.posa("davanti", round(i * 2640 / N), k)          # 22 giri esatti del respiro in 90 s (loop)
    AL.draw(F, int(round(sx)), int(round(sy)), k, "davanti", posa=posa, expr=ae, opzioni=op, solo=PF.SENZA_CODA)
    FB = B.Fig(W, H, PF.PAL)
    FB.alpha[:] = False
    AL.draw(FB, int(round(sx)), int(round(sy)), k, "davanti", posa=posa, expr=ae, opzioni=op, solo=PF.BRACCIA)
    out = LU.grade(F.rgb, F.alpha, "giorno")
    soglia = np.where(FB.alpha, zcam(cam, PF.VOLANTE) - 0.15, zcam(cam, (PF.ALEX[0], 1.3, PF.ALEX[2])) - 0.1)
    cov = F.alpha & (depth < soglia)
    out[cov] = prima[cov]
    return out


def zampa_10(fr, u):
    """5a: la zampa col 10 euro entra dal basso (0,6 s) e poi lo sventola."""
    F = B.Fig(W, H, PF.PAL)
    F.rgb[:] = fr
    F.alpha[:] = False
    k = 5.6
    e = SC_ease(u / 0.6)
    sv = 8 * math.sin(2 * math.pi * 1.0 * max(0.0, u - 0.6)) if u > 0.6 else 0.0

    def tiene(F_, x, y, k_):
        SB.BN.draw(F_.rgb, F_.alpha, x + 15 * k_, y - 1 * k_, 26 * k_, -10 + sv, numero=True, piega=0.15)
    Wr = (128 + sv * 0.6, 400 + (1 - e) * 320)
    am = B.tube(F, [(-30, 600 + (1 - e) * 320), Wr], [7.0 * k, 5.4 * k])[0]
    M.paint_hand(F, Wr, -25 + sv, k, 1, "presa", extra_body=am, prop=tiene)
    return LU.grade(F.rgb, F.alpha, "giorno")


def punto_di_domanda(fr, cam, u):
    if u < 0.25:
        return fr
    return SB.punto_di_domanda(fr, cam)


# ---------------------------------------------------------------- un fotogramma
def disegna(i, fin, depth=None, suv_m=None):
    t = i / FPS
    s0, s1, idd = shot(t)
    u = t - s0
    luogo = SB.SHOT[idd][0]
    cam = camera(idd, u, s1 - s0)
    fr = fin
    if luogo == "auto":
        fr = personaggi(fr, cam, depth, i)
    elif idd == "2a":
        fr = PF._alex_leva(fr, depth, i, max(0.0, u - TENUTA_LEVA))
    if idd == "4b" and suv_m is not None:
        fr = SB.impact(fr, suv_m)
    if idd == "5a":
        fr = zampa_10(fr, u)
    if idd == "3d":
        fr = punto_di_domanda(fr, cam, u)
    v, testo = testo_a(t)
    if v is None:
        grafica(fr, "", None)
        return fr
    vis = SC.INQ[idd][3]
    # chi parla si vede nell'inquadratura subito dopo (taglio entro 0,3 s): niente cerchio di pochi fotogrammi
    # (Giulio, 20/12: a 5,9 s il cerchio di Spicchio lampeggiava prima del taglio su di lui)
    # in generale: la battuta che parte sul taglio non si anticipa nell'inquadratura prima
    poi = next((x for x in SHOTS if x[0] > s0), None)
    if poi is not None and t < v["inizio"] and poi[0] <= v["inizio"] + 0.02:
        grafica(fr, "", None)
        return fr
    if v["chi"] in vis or idd == "4b":             # dentro l'IMPACT sottotitolo, non il cerchio
        grafica(fr, testo, None)
    else:
        chi = "alex" if v["chi"] == "A" else "spicchio"
        e = ALEX_EXPR.get(v["i"]) if chi == "alex" else SPI_EXPR.get(v["i"], "furba")
        pop = i - max(int(round((v["inizio"] - 0.1) * FPS)), int(round(s0 * FPS)))
        tk = talk(i, v["chi"])
        CER.cerchio(fr, chi, i, testo, talk=tk + (1 if chi == "spicchio" and tk else 0), expr=e, pop=pop,
                    posto=("alto", "destra") if idd == "5a" else ("basso", "sinistra"))
        grafica(fr, "", None)
    return fr


# ---------------------------------------------------------------- palette, render, audio, montaggio
def palette():
    from engine.web3d import frames
    imgs = []
    for s in SHOTS:
        spec = spec_cache(s)
        ws, bd = world_spec(spec), sky_backdrop(spec)
        idx = sorted({int(s[0] * FPS) + 2, int((s[0] + s[1]) / 2 * FPS)})
        probe = dict(spec, _palette_probe=True)
        for i, raw in zip(idx, frames(ws, [(i / FPS, tau(i / FPS)) for i in idx])):
            imgs.append(style_glow(put_sky(raw, bd, i / FPS), probe, noglow_mask(raw, spec)))
        print("  palette:", s[2], flush=True)
    pal = median56(np.concatenate(imgs, axis=0))
    os.makedirs(TMP, exist_ok=True)
    json.dump(pal, open(os.path.join(TMP, "palette.json"), "w"))
    return pal


def _profondita_fissa(ws, s):
    from engine.web3d import frames
    t = (s[0] + s[1]) / 2
    return profondita(next(iter(frames(dict(ws, depthPass=True, soloDavanti=True), [(t, tau(t))]))))


def rendi(idx, salva):
    from engine.stabilize import Deflicker
    from engine.web3d import frames
    pal = json.load(open(os.path.join(TMP, "palette.json")))
    idx = list(idx)
    for s in SHOTS:
        run = [i for i in idx if s[0] - 1e-6 <= i / FPS < s[1]]
        if not run:
            continue
        spec = dict(spec_cache(s), _palette_v3=pal)
        ws, bd = world_spec(spec), sky_backdrop(spec)
        times = [(i / FPS, tau(i / FPS)) for i in run]
        luogo = SB.SHOT[s[2]][0]
        depth = _profondita_fissa(ws, s) if luogo == "clip" else None
        depths = [profondita(r) for r in frames(dict(ws, depthPass=True, soloDavanti=True), times)] \
            if luogo == "auto" else [depth] * len(run)
        masks = [profondita(r) < 290 for r in frames(dict(ws, depthPass=True, soloDavanti="suv"), times)] \
            if s[2] == "4b" else [None] * len(run)
        stab, k = Deflicker(), 0

        def emit(raw):
            nonlocal k
            if raw is None:
                return
            i = run[k]
            salva(i, disegna(i, finish_frame(raw, spec, bd, i / FPS), depths[k], masks[k]))
            k += 1

        d = s[1] - s[0]
        for raw, i in zip(frames(ws, times), run):
            ca, cb = camera(s[2], i / FPS - s[0], d), camera(s[2], (i + 1) / FPS - s[0], d)
            lento = np.linalg.norm(np.subtract(ca["eye"], cb["eye"])) < 0.06 and abs(ca["mm"] - cb["mm"]) < 0.2 \
                and np.linalg.norm(np.subtract(ca["target"], cb["target"])) < 0.15
            emit(stab.push(raw, None, bool(lento)))
        emit(stab.flush())
        print(f"  {s[2]} fatto ({run[0]}-{run[-1]})", flush=True)


def salva_png(i, img):
    Image.fromarray(img).save(os.path.join(TMP, f"{i:04d}.png"))


HP_VOCE, KICK_DB = 220, -6      # la voce lascia i bassi alla cassa: il QA legge 120 BPM anche col parlato fitto


def passa_alto(x, fc, sr, ordine=8):
    """Passa-alto alla Butterworth (solo modulo, fase zero) fatto con la FFT: taglio netto sotto fc."""
    m = 1 << max(1, (len(x) - 1).bit_length())
    f = np.fft.rfftfreq(m, 1 / sr)
    g = 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * ordine))
    return np.fft.irfft(np.fft.rfft(x, m) * g, m)[:len(x)]


def audio():
    """VOCE > MUSICA > EFFETTI (Bibbia 5.5): musica 17 dB sotto la voce mentre si parla; clic della freccia a ogni
    accensione e spegnimento (120 al minuto), colpo all'IMPACT, soffio ai cambi dentro/fuori. -14 LUFS, <= -1,5 dBTP."""
    import soundfile as sf
    from engine.audio import song_la_freccia as SONG
    from engine.audio import synth as S
    sr = S.SR
    v, vsr = sf.read(VOCE, dtype="float64")
    voce = np.interp(np.arange(int(DUR * sr)) / sr, np.arange(len(v)) / vsr, v)
    voce = passa_alto(voce, HP_VOCE, sr)                       # pulizia: la voce lascia la banda bassa alla cassa (QA 120 BPM)
    voce = np.stack([voce, voce], 1)
    spans = [(x["inizio"], x["fine"]) for x in VOCI]
    parla = np.zeros(len(voce), bool)
    for a, b in spans:
        parla[int(a * sr):int(b * sr)] = True
    rv = float(np.sqrt(np.mean(voce[parla] ** 2)) + 1e-12)
    tsh = {idd: (a, b) for a, b, idd in SHOTS}
    plan = [(0, 1), (tsh["3a"][0], 2), (tsh["3d"][0], 1), (tsh["4b"][0], 2), (tsh["4f"][0], 1), (tsh["6a"][0], 1)]
    mus = SONG.musica(DUR, plan)[: len(voce)]
    rm = float(np.sqrt(np.mean(mus ** 2)) + 1e-12)
    mud = S.duck_env(DUR, spans, 10 ** (-6 / 20), 0.12)[:, None][: len(voce)]
    # effetti
    fx = np.zeros_like(voce)
    clic = PF._clic(sr)
    for i in range(N):
        t = i / FPS
        f0, f1 = _freccia(t), _freccia((i - 1) / FPS) if i else None
        if f0 and (int(t * 2) != int((t - 1 / FPS) * 2) or not f1):
            S.add(fx, clic, t, 0.9)
    a4b = tsh["4b"][0]
    S.add(fx, S.sfx("boom"), a4b, 0.9)
    S.add(fx, S.sfx("whoosh", 3), a4b - 0.3, 0.6)
    luoghi = [SB.SHOT[idd][0] in ("auto", "clip") for _, _, idd in SHOTS]
    for (a, _, _), l0, l1 in zip(SHOTS[1:], luoghi, luoghi[1:]):
        if l0 != l1:
            S.add(fx, S.sfx("whoosh", int(a * 10)), a - 0.25, 0.5)
    S.add(fx, S.sfx("pop"), tsh["3d"][0] + 0.25, 0.5)
    # effetti senza bassi sotto i 200 Hz: il colpo dell'IMPACT non deve coprire il polso a 120 BPM (QA)
    from engine.audio.song_columbus import lowpass as _lp
    fx = np.stack([c - _lp(c, 200, 2) for c in fx.T], 1)
    att = np.abs(fx).max(1) > 1e-4
    rf = float(np.sqrt(np.mean(fx[att] ** 2)) + 1e-12)
    fxd = S.duck_env(DUR, spans, 10 ** (-6 / 20), 0.05)[:, None][: len(voce)]
    mix = voce + mus * (10 ** (-11 / 20) * rv / rm) * mud + fx * (10 ** (-12 / 20) * rv / rf) * fxd
    # cassa sub (50 Hz) morbida su ogni battito, sotto la voce: il QA legge il polso a 120 BPM dai colpi bassi
    # (come in Columbus v2; senza, il charleston a ogni ottavo fa leggere 240)
    tk = np.arange(int(0.35 * sr)) / sr
    kk = np.sin(2 * np.pi * np.cumsum(50 * (1 + 1.5 * np.exp(-tk * 30))) / sr) * np.exp(-tk * 9)
    kick = np.zeros(len(mix))
    for b in range(int(DUR / 0.5)):
        j = int(b * 0.5 * sr)
        e = min(len(mix), j + len(kk))
        kick[j:e] += kk[:e - j]
    mix = mix + (kick * float(np.sqrt(np.mean(mix ** 2))) * 10 ** (KICK_DB / 20) / float(np.sqrt(np.mean(kick ** 2))))[:, None]
    raw = os.path.join(TMP, "audio_raw.wav")
    S.write_wav(raw, mix / max(1e-9, np.abs(mix).max()) * 0.9)
    out = os.path.join(TMP, "audio.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    f"apad,atrim=0:{DUR},afade=t=in:d=0.02,afade=t=out:st={DUR - 0.02}:d=0.02,"
                    "lowpass=f=11000,alimiter=limit=0.45:attack=1:release=40,loudnorm=I=-14:TP=-3:LRA=11",
                    "-ar", "48000", "-ac", "2", out], check=True)
    return out


def monta(nome="proof_la_freccia"):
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
                  title=f"La freccia - proof ({DUR:.0f} s, un fotogramma ogni 0,5 s)")
    print("  scritto", out)
    return out


def prova(tempi):
    from engine.web3d import frames
    if not os.path.exists(os.path.join(TMP, "palette.json")):
        palette()
    pal = json.load(open(os.path.join(TMP, "palette.json")))
    tiles = []
    for t in tempi:
        i = int(round(t * FPS))
        s = shot(i / FPS)
        spec = dict(spec_cache(s), _palette_v3=pal)
        ws = world_spec(spec)
        tt = [(i / FPS, tau(i / FPS))]
        raw = next(iter(frames(ws, tt)))
        luogo = SB.SHOT[s[2]][0]
        dp = _profondita_fissa(ws, s) if luogo == "clip" else \
            profondita(next(iter(frames(dict(ws, depthPass=True, soloDavanti=True), tt)))) if luogo == "auto" else None
        m = profondita(next(iter(frames(dict(ws, depthPass=True, soloDavanti="suv"), tt)))) < 290 if s[2] == "4b" else None
        tiles.append(disegna(i, finish_frame(raw, spec, sky_backdrop(spec), i / FPS), dp, m))
    sh = np.concatenate([np.pad(x, ((0, 0), (0, 6), (0, 0))) for x in tiles], axis=1)
    path = os.path.join(OUT, "proof_prova.png")
    Image.fromarray(sh).save(path)
    print(path)


def anteprima(*tt):
    """Rende solo gli intervalli [a, b] (in parallelo) e li monta con l'audio del proof: output/la_freccia/anteprima.mp4."""
    tt = [float(x) for x in tt]
    idx = [i for a, b in zip(tt[::2], tt[1::2]) for i in range(int(round(a * FPS)), min(N, int(round(b * FPS))))]
    q = [idx[j::4] for j in range(4)]
    blocchi = [idx[round(len(idx) * j / 4):round(len(idx) * (j + 1) / 4)] for j in range(4)]
    procs = [subprocess.Popen([sys.executable, "-m", "tools.proof_la_freccia", "parte", str(b[0]), str(b[-1] + 1)],
                              cwd=ROOT, stdout=open(os.path.join(TMP, f"log_a{j}.txt"), "w"), stderr=subprocess.STDOUT)
             for j, b in enumerate(blocchi) if b and b[-1] - b[0] + 1 == len(b)]
    for j, b in enumerate(blocchi):                       # un blocco a cavallo di due intervalli: i suoi pezzi uno per uno
        if b and b[-1] - b[0] + 1 != len(b):
            for a, c in zip(tt[::2], tt[1::2]):
                r = [i for i in b if a * FPS - 0.5 <= i < c * FPS]
                if r:
                    procs.append(subprocess.Popen([sys.executable, "-m", "tools.proof_la_freccia", "parte", str(r[0]),
                                                   str(r[-1] + 1)], cwd=ROOT, stdout=open(os.path.join(
                                                       TMP, f"log_a{j}_{r[0]}.txt"), "w"), stderr=subprocess.STDOUT))
    for pr in procs:
        pr.wait()
    del q
    lista = os.path.join(TMP, "anteprima.txt")
    with open(lista, "w") as f:
        for i in idx:
            f.write(f"file '{i:04d}.png'\nduration {1 / FPS:.6f}\n")
    aud = os.path.join(TMP, "audio.wav")
    filt = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{k}];" for k, (a, b) in enumerate(zip(tt[::2], tt[1::2])))
    filt += "".join(f"[a{k}]" for k in range(len(tt) // 2)) + f"concat=n={len(tt) // 2}:v=0:a=1[a]"
    out = os.path.join(OUT, "anteprima.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-i", aud,
                    "-filter_complex", filt.replace("[0:a]", "[1:a]"), "-map", "0:v", "-map", "[a]",
                    "-vf", "scale=1080:1920:flags=neighbor", "-r", "30", "-c:v", "libx264", "-crf", "24",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-shortest", "-movflags", "+faststart", out],
                   check=True)
    print(out)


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
    elif cmd == "anteprima":                              # pezzi scelti (camere vive + SUV veloce), poi un MP4 solo
        anteprima(*(argv[1:] or ["0", "18.52", "49.83", "64.67", "79.2", "90"]))
    elif cmd == "tutto":
        if not os.path.exists(os.path.join(TMP, "palette.json")):
            palette()
        parti = 4
        cuts = [round(N * j / parti) for j in range(parti + 1)]
        procs = [subprocess.Popen([sys.executable, "-m", "tools.proof_la_freccia", "parte", str(p), str(q)], cwd=ROOT,
                                  stdout=open(os.path.join(TMP, f"log_{p}.txt"), "w"), stderr=subprocess.STDOUT)
                 for p, q in zip(cuts, cuts[1:])]
        for pr in procs:
            pr.wait()
        out = monta(os.environ.get("FRECCIA_NOME", "proof_la_freccia"))
        subprocess.run([sys.executable, "-m", "engine.qa", out], cwd=ROOT)


if __name__ == "__main__":
    main(sys.argv[1:])
