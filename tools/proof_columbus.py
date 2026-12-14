"""PROOF di "Columbus" (90 s, verticale, inglese): tutto il video fotogramma per fotogramma, come sarà nel render finale.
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
from engine.world_video import anim_time, finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools.prova_columbus import FLOTTA, ISOLA, LT_ISOLA
from tools.storyboard_columbus import grafica
from tools.storyboard_who_is_alex import ALTEZZA_M, NPC_M, PX_K1, proietta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, DUR = 360, 640, 30, 90.0
N = int(DUR * FPS)
P = 9.0                                            # periodo delle animazioni d'ambiente: 90 / 9 = 10 giri esatti
OUT = os.path.join(ROOT, "output", "columbus")
TMP = os.path.join(OUT, "_proof")
VOCE = os.path.join(ROOT, "audio", "voice", "columbus", "voce.wav")
PEZZI = json.load(open(os.path.join(ROOT, "audio", "voice", "columbus", "pezzi.json")))["pezzi"]
PAL = B.palette("notte", eyes="verde")

PONTE = (1.3, 0.61, -0.4)
SPIAGGIA = (35.2, 0.05, 9.0)
ISOLA_V = dict(ISOLA, villaggio={"a": 0.6})
LT_HOOK = {"front": -0.5, "side": 0.3, "elev": 9}
HOOK = {"eye": [40, 1.2, 60], "target": [30, 0.0, 30], "mm": 24}     # primo e ultimo fotogramma: acqua all'alba
HOOK_ALTO = {"eye": [44, 16, 72], "target": [30, 0.0, 30], "mm": 24}


def C(eye, target, mm):
    return {"eye": list(eye), "target": list(target), "mm": mm}


def orbita(c, gradi, centro):
    """Ruota l'occhio della camera attorno al centro (asse verticale)."""
    a = math.radians(gradi)
    dx, dz = c["eye"][0] - centro[0], c["eye"][2] - centro[2]
    return C((centro[0] + dx * math.cos(a) - dz * math.sin(a), c["eye"][1], centro[2] + dx * math.sin(a) + dz * math.cos(a)),
             c["target"], c["mm"])


CU1 = C((5.2, 1.6, -4.4), (1.3, 1.7, -0.4), 32)
CU5 = C((5.6, 2.0, 2.4), (1.3, 1.75, -0.4), 36)
CU6 = C((6.0, 2.2, 4.0), (1.3, 1.6, -0.4), 30)
CU10 = C((30.5, 2.8, 8.2), (35.2, 1.55, 9.0), 34)

# Braccia (vista davanti: sinistra e destra dello schermo)
FIANCO = M.FIANCO
STOP = M.Arm(-25, -50, "palmo", front=True)
TA_DA = M.Arm(28, -20, "aperta", wrist=-40)
TA_DA_SU = M.Arm(-15, -30, "aperta", wrist=-30)

# Ogni scena: tempi, cielo, luce di Alex, mondo, chiavi della camera (t, camera, curva), Alex, NPC, didascalia.
# curva del tratto che ARRIVA alla chiave: "io" morbida, "out" parte veloce, "in" arriva veloce.
SCENE = [
    dict(n=1, a=0, b=7, sky="alba", luce="alba_mare", w={"lightTweak": LT_HOOK},
         cam=[(0, HOOK, "io"), (1.5, C((13, 4.5, -14), (1.3, 2.0, -0.4), 28), "out"), (2.0, CU1, "io"),
              (7.0, orbita(CU1, 20, PONTE), "io")],
         alex=dict(p="ponte", vis=[(1.4, 7)], vista=[(0, "34")], expr=[(0, "sicuro"), (5.0, "capisci")])),
    dict(n=2, a=7, b=15, sky="giorno", luce=None, w={"place": "mappa_1492"}, route=(8.5, 14.5),
         cam=[(7, C((0, 60, 10), (0, 0, -4), 30), "io"), (15, C((-2, 26, 9), (-3, 0, -3), 30), "io")],
         cap=("1492 · WESTWARD EXPEDITION", 7.4, 14.6)),
    dict(n=3, a=15, b=24, sky="giorno", luce="giorno", w={"calm": 0.35, "porto": {"z": 14}, "ships": FLOTTA[:1]},
         cam=[(15, C((-10, 40, -40), (0, 2, 10), 26), "io"), (18.5, C((9.5, 3.6, -9), (1.0, 1.6, 0.5), 28), "io"),
              (24, C((4.0, 3.2, -10.5), (0.6, 1.6, 0.5), 28), "io")],
         alex=dict(p="ponte", vis=[(17.2, 24)], vista=[(0, "34")], expr=[(0, "sorriso vero"), (20.2, "sicuro"), (22.3, "capisci")]),
         npc=[("nostromo", (-2.2, 0.61, 1.4), [(15, 24)]), ("mozzo", (-0.6, 0.61, 1.9), [(15, 24)])],
         cap=("PALOS, SPAIN", 15.4, 19.6)),
    dict(n=4, a=24, b=34, sky="giorno", luce="giorno", w={"porto": {"z": 150}, "ships": FLOTTA[:1]},
         cam=[(24, C((1.6, 2.5, -6.0), (1.3, 1.7, 8.0), 28), "io"), (30, C((-1.4, 2.6, -5.4), (5.5, 1.5, 8.0), 28), "io"),
              (34, C((-2.5, 9, -9.5), (1.3, 0.6, 6), 26), "io")],
         alex=dict(p="ponte", vis=[(24, 34)], vista=[(0, "dietro")], expr=[(0, "sicuro")])),
    dict(n=5, a=34, b=45, sky="giorno", luce="giorno", w={},
         cam=[(34, C((30, 46, 60), (-18, 0, -2), 28), "io"), (36.2, C((14, 6, 10), (1.3, 1.6, -0.4), 30), "io"),
              (37.0, CU5, "io"), (45, dict(CU5, mm=40), "io")],
         alex=dict(p="ponte", vis=[(35.6, 45)], vista=[(0, "davanti")], expr=[(0, "sicuro"), (41.4, "capisci")],
                   arms=[(34, FIANCO, FIANCO), (36.4, STOP, FIANCO), (38.4, FIANCO, FIANCO), (41.9, FIANCO, TA_DA), (43.8, FIANCO, FIANCO)])),
    dict(n=6, a=45, b=55, sky="tempesta", storm=1, luce="tempesta", w={"calm": 0.6},
         cam=[(45, C((8.5, 3.0, 6.5), (1.3, 1.6, -0.4), 28), "io"), (55, C((5.4, 2.0, 3.2), (1.3, 1.65, -0.4), 32), "io")],
         alex=dict(p="ponte", vis=[(45, 55)], vista=[(0, "davanti")],
                   expr=[(0, "preoccupato"), (49.6, "sicuro"), (51.2, "capisci"), (53.2, "preoccupato")]),
         npc=[("marinaio", (-1.5, 0.61, -0.2), [(45, 55)]), ("marinaio2", (-0.6, 0.61, -3.4), [(45, 55)])]),
    dict(n=7, a=55, b=64, sky="giorno", luce="giorno",
         w={"calm": 0.4, "uccelli": {"x": 20, "y": 6, "z": 10, "r": 5, "n": 5}, "ramo": [16, 8]},
         cam=[(55, C((34, 3, 22), (20, 6, 10), 30), "io"), (57.5, C((34, 3, 22), (20, 6.8, 10), 34), "io"),
              (58.2, C((19, 2.6, 11), (16, 0, 8), 30), "io"), (60.2, C((18.4, 2.2, 10.4), (16, 0, 8), 32), "io"),
              (60.3, C((6.2, 1.4, 3.4), (1.3, 2.2, -0.4), 27), "io"), (64, C((5.6, 1.4, 3.0), (1.3, 2.2, -0.4), 29), "io")],
         alex=dict(p="ponte", vis=[(60.3, 64)], vista=[(0, "34")], expr=[(0, "sorpreso")])),
    dict(n=8, a=64, b=74, sky="notte", luce="notte_lanterna",
         w={"lanterna": [2.4, 1.4, -1.1], "island": {"x": 150, "z": -14, "r": 36, "villaggio": {"a": 3.1}}},
         cam=[(64, CU6, "io"), (66.5, CU6, "io"), (67.0, C((6.0, 3.6, 3.0), (150, 3, -14), 30), "in"),
              (68.0, C((6.0, 3.6, 3.0), (150, 3, -14), 80), "io"), (68.05, CU5, "io"), (74, dict(CU5, mm=38), "io")],
         alex=dict(p="ponte", vis=[(64, 66.6), (68.05, 74)], vista=[(0, "davanti")],
                   expr=[(0, "sorpreso"), (68.9, "sorriso vero"), (70.8, "capisci")],
                   arms=[(64, FIANCO, FIANCO), (69.2, TA_DA, FIANCO), (71.0, FIANCO, FIANCO)]),
         npc=[("marinaio2", (-1.5, 0.61, -0.2), [(64, 66.6)])]),
    dict(n=9, a=74, b=83, sky="alba", luce="alba_mare", w={"ships": [], "island": ISOLA_V, "lightTweak": LT_ISOLA},
         cam=[(74, C((66, 9, 50), (14, 1, 10), 26), "io"), (77, C((46, 1.4, 14), (30, 2.0, 9), 28), "io"),
              (83, C((44.5, 2.0, 5.0), (32, 1.9, 9), 30), "io")],
         alex=dict(p=SPIAGGIA, vis=[(76.8, 83)], vista=[(0, "34")], expr=[(0, "sicuro"), (80.4, "capisci")]),
         cap=("GUANAHANI, 12 OCTOBER 1492", 74.4, 79.4)),
    dict(n=10, a=83, b=89.2, sky="alba", luce="alba_mare", w={"ships": [], "island": ISOLA_V, "lightTweak": LT_ISOLA},
         cam=[(83, CU10, "io"), (88.7, C((29.4, 3.0, 8.0), (35.2, 1.6, 9.0), 32), "io"),
              (89.2, C((27, 9, 7.5), (35.2, 1.0, 9.0), 30), "in")],
         alex=dict(p=SPIAGGIA, vis=[(83, 89.2)], vista=[(0, "davanti")],
                   expr=[(0, "sicuro"), (85.8, "capisci"), (88.65, "occhiolino"), (89.0, "capisci")],
                   arms=[(83, FIANCO, FIANCO), (86.4, FIANCO, TA_DA_SU), (87.7, FIANCO, FIANCO)])),
    # chiusura del loop: stesso mondo del fotogramma 0, la camera scende sull'acqua dove parte il video
    dict(n=11, a=89.2, b=90, sky="alba", luce=None, w={"lightTweak": LT_HOOK},
         cam=[(89.2, HOOK_ALTO, "io"), ((N - 1) / FPS, HOOK, "in")]),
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
    keys = scena(t)["cam"]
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


def ponte(tau):
    """Piedi di Alex sul ponte della nao che dondola (stessa formula di world/lib/nave.js)."""
    a = 2 * math.pi * (tau / P)
    rx, rz, hy = 0.035 * math.sin(a), 0.02 * math.sin(2 * a + 0.7), 0.18 * math.sin(2 * a + 1.3)
    x, y, z = PONTE
    x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)        # Rz
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)        # Rx
    return (x, y + hy, z)


def lampo(t):
    ph = (t % P) - 0.62 * P
    return 0 <= ph < 2 / 30 or 3 / 30 <= ph < 4 / 30


# ---------------------------------------------------------------- spec del mondo per scena
def spec_of(s):
    w3 = dict({"place": "oceano", "loop_period": P, "ships": FLOTTA, "storm": s.get("storm", 0)}, **s["w"])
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


def disegna(i, fin, lv, chi):
    t = i / FPS
    s = scena(t)
    cam = camera(t)
    fr = fin.copy()
    tau = anim_time(spec_of_cache(s), t)
    for nome, p, vis in s.get("npc", []):                    # NPC sempre dietro Alex: prima loro
        if not visibile(vis, t):
            continue
        q = (p[0], ponte(tau)[1] - PONTE[1] + p[1], p[2])
        sx, sy, pxm = proietta(cam, q)
        k = NPC_M * pxm
        F = NB.Fig(W, H)
        F.rgb[:] = fr
        voce = {"marinaio": "am_onyx", "marinaio2": "am_fenrir"}.get(nome)
        talk = int(lv[i]) + 1 if lv[i] and chi.get(i) == voce else 0
        MA.draw(F, nome, int(round(sx)), int(round(sy)), k, "davanti", MA.palpebra(i, nome), min(3, talk),
                round(MA.fluttua(i, nome) * k / 2.0) / k)
        fr = F.rgb.copy()
    al = s.get("alex")
    if al and visibile(al["vis"], t):
        p = ponte(tau) if al["p"] == "ponte" else al["p"]
        sx, sy, pxm = proietta(cam, p)
        k = ALTEZZA_M * pxm / PX_K1
        x, g = int(round(sx)), int(round(sy))
        if not (-80 < x < W + 80 and 0 < g < H + 400):         # fuori quadro: niente Alex
            al = None
    if al and visibile(al["vis"], t):
        vista, expr = chiave(al["vista"], t), chiave(al["expr"], t)
        op = {"talk": int(lv[i])} if lv[i] and chi.get(i) == "am_michael" else {}
        if "arms" in al and vista == "davanti":
            op["braccio sinistro"], op["braccio destro"] = braccia(al["arms"], t)
        ombra(fr, x, sy, k)
        F = B.Fig(W, H, PAL)
        F.rgb[:] = fr
        F.alpha[:] = False
        AC.draw(F, x, g, k, vista, expr=expr, posa=AA.posa(vista, i, k), opzioni=op or None)
        luce = "lampo" if s["luce"] == "tempesta" and lampo(t) else s["luce"]
        fr = LU.grade(F.rgb, F.alpha, luce)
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
        stab, k = Deflicker(), 0

        def emit(raw):
            nonlocal k
            if raw is None:
                return
            i = run[k]
            salva(i, disegna(i, finish_frame(raw, spec, bd, i / FPS), lv, chi))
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
    """Solo voce (niente musica per ora): 90 s esatti, micro-dissolvenze di 20 ms, -14 LUFS, picco sotto -1,5 dBTP."""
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
                  title="Columbus - proof (90 s, un fotogramma ogni 0,5 s)")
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
        raw = next(iter(frames(world_spec(spec), [(i / FPS, anim_time(spec, i / FPS))])))
        tiles.append(disegna(i, finish_frame(raw, spec, sky_backdrop(spec), i / FPS), lv, chi))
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
