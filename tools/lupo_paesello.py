"""IL LUPO AL PAESELLO: prova di tutto quello che sa fare il LUPO V2 (2D) dentro il paesello 3D in stile v3.

Cinque scene (34 s, 120 BPM, tagli sulle battute), ognuna in un set del paesello con la sua luce:
  1 VICOLO al tramonto   entra camminando di profilo, frena, si ferma, si GIRA verso di noi e SALUTA
  2 FACCIATA all'alba   PARLA (bocca a tempo della voce) e cambia ESPRESSIONI (sorpreso, risata, occhiolino, boss)
  3 VIGNETO di giorno    DOLLY ZOOM: il lupo resta uguale, il corridoio tra i filari si "apre" dietro di lui
  4 COLLINA di giorno    NUOVO: SALTA (carica, stacco, volo con braccia su, atterraggio con schiacciamento)
  5 VICOLO di notte      vista di 3/4 che PARLA, si gira, fa l'occhiolino e saluta (palette notte)

Come funziona: la camera 3D è decisa qui, fotogramma per fotogramma (`camFrames` del paesello); il punto dei piedi
del lupo (metri) viene proiettato con la stessa camera -> posizione sullo schermo a pixel interi e grandezza K
(pixel per metro x altezza del lupo). Il lupo si ridisegna a ogni fotogramma alla sua K (mai bitmap ingrandite),
prende la luce della scena (`lupo_luce.grade`) e un'ombra morbida sotto i piedi. Grafica v2/v3 sopra (didascalia,
sottotitoli, firma), voce segnaposto 8-bit con bocca a tempo, musica italiana chiptune.

Uso: python3 -m tools.lupo_paesello [--bg] [--only 1,3] [--stills]
  --bg      rifà gli sfondi 3D (altrimenti riusa output/tmp/lupo_paesello/<scena>.npy)
  --stills  solo un foglio di prova (output/lupo_paesello_stills.png), niente video
-> output/lupo_paesello.mp4, _contact.png, _frame0.png
"""
from __future__ import annotations

import argparse
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

from characters import lupo_luce as LU            # aggiunge anche la palette "giorno" del lupo
from characters import lupo_walk as L
from characters.base import lupo_base_v2 as B
from characters.lupo_34 import body_34
from characters.lupo_pose import POSES
from characters.lupo_scena_saluto import ARC, front, mix
from characters.lupo_turn import body_turn

LU.LUCI.setdefault("alba", dict(palette="giorno", sole=(-1, -1), mul=(1.0, 0.92, 0.9), rim=(255, 206, 170), rim_a=0.6))

FPS, OW, OH = 30, 360, 640
HM = 1.2                                   # altezza del lupo nel mondo (metri)
H1 = 160.0                                 # altezza in pixel del lupo disegnato a K = 1 (misurata)
STEP = 4 * L.A / L.N * HM / H1             # metri per fotogramma a passo pieno: il piede a terra non scivola
TMP = Path("output/tmp/lupo_paesello")

DOWN, WAVE = POSES["braccia giu"], dict(POSES["saluto"])
HOORAY = {"arm_l": -55, "forearm_l": -15, "arm_r": 55, "forearm_r": 15, "head": 0}
OPEN = {"arm_l": 35, "forearm_l": -20, "arm_r": -35, "forearm_r": 20}          # braccia aperte: "guardate!"
CROUCH = {"arm_l": 80, "forearm_l": -35, "arm_r": -80, "forearm_r": 35}        # carica del salto: braccia indietro
HIPS = POSES["testa inclinata"]                                                 # mani sui fianchi, testa inclinata


def ease(s):
    s = min(1.0, max(0.0, s))
    return s * s * (3 - 2 * s)


def lerp(a, b, u):
    return [x + (y - x) * u for x, y in zip(a, b)]


def cam_keys(keys, i):
    """keys = [(fotogramma, {eye, target, mm}), ...]: tratti con ease tra una chiave e la successiva."""
    if i <= keys[0][0]:
        return keys[0][1]
    for (f0, c0), (f1, c1) in zip(keys, keys[1:]):
        if i <= f1:
            u = ease((i - f0) / (f1 - f0))
            return {"eye": lerp(c0["eye"], c1["eye"], u), "target": lerp(c0["target"], c1["target"], u),
                    "mm": c0["mm"] + (c1["mm"] - c0["mm"]) * u}
    return keys[-1][1]


def project(p, cam):
    """Punto del mondo -> (x, y) sullo schermo 360x640 e pixel per metro a quella distanza (come aim() di three.js)."""
    eye, tgt = np.array(cam["eye"], float), np.array(cam["target"], float)
    f = tgt - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0.0, 1.0, 0.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    v = np.asarray(p, float) - eye
    d, t = v @ f, 12.0 / cam["mm"]
    return OW / 2 + (v @ r) / d / t * OH / 2, OH / 2 - (v @ u) / d / t * OH / 2, OH / 2 / (d * t)


# ---------------------------------------------------------------------------------------------------------------
# voce: battute (secondi locali della scena) -> bocca per fotogramma dalla lettera che si sta "dicendo"
# ---------------------------------------------------------------------------------------------------------------
def mouth_at(lines, t):
    from engine.audio.synth import _viseme
    for ln in lines:
        if ln["t0"] <= t < ln["t1"]:
            n = len(ln["text"])
            ch = ln["text"][min(n - 1, int((t - ln["t0"]) / (ln["t1"] - ln["t0"]) * n))]
            v = _viseme(ch)
            return "laugh" if v in ("A", "E") else "o" if v in ("O", "U") else "smirk" if v == "M" else \
                "o" if v in ("C", "F") else "smile"
    return None


def talk_level(m):
    return {"smirk": 0, "smile": 0, "o": 1, "laugh": 2}.get(m, 0)


def breath_px(i, period=60):
    return int(round(1 - math.cos(2 * math.pi * i / period))) // 2


def expr(name, **kw):
    e = dict(B.EXPR[name]); e.update(kw)
    return e


# ---------------------------------------------------------------------------------------------------------------
# SCENE. Ogni scena: set, cielo, durata, camera (chiavi), luce del lupo, didascalia, battute e wolf(i) ->
#   dict(pos=[x, y, z] piedi nel mondo, draw=f(F, X, G, k), lift=metri da terra, squash=schiacciamento, flip, label)
# ---------------------------------------------------------------------------------------------------------------
def scene_vicolo():
    N = 240
    WALK, SLOW, HOLD, TURN, RAISE = 104, 30, 10, 10, 8
    T_SLOW, T_HOLD = WALK, WALK + SLOW
    T_TURN = T_HOLD + HOLD
    T_RAISE = T_TURN + TURN
    T_WAVE = T_RAISE + RAISE
    T_LOWER = T_WAVE + 44
    Z, X0 = 2.0, -1.6
    amp = [1.0 if i < T_SLOW else 1 - ease((i - T_SLOW) / SLOW) if i < T_HOLD else 0.0 for i in range(N)]
    xs = [X0]
    for i in range(N - 1):
        xs.append(xs[-1] + STEP * amp[i])
    lines = [{"text": "Ué. Welcome!", "t0": (T_WAVE + 6) / FPS, "t1": (T_WAVE + 34) / FPS}]

    def cam(i):
        u = ease(i / 150)
        ex = -0.55 + (xs[-1] + 0.15 + 0.55) * u
        ez = Z + 4.4 - 0.5 * ease(i / (N - 1))
        return {"eye": [ex, 1.0, ez], "target": [ex + 0.15, 1.75, Z - 20], "mm": 24}

    def wolf(i):
        t = i / FPS
        if i < T_TURN:
            j = min(i, T_HOLD)
            br = breath_px(i - T_HOLD) if i >= T_HOLD else 0
            draw = lambda F, X, G, k: walk(F, X, G, k, j, amp[i], br, "sicuro")
            return dict(pos=[xs[i], 0.0, Z], draw=draw)
        if i < T_RAISE:
            u = (i - T_TURN + 1) / TURN
            th = round(90 * (1 - ease(u)) / 5) * 5
            ln = 3.5 * math.sin(math.pi * min(1, u * 2)) if u < 0.5 else 0.0
            lf = 3.5 * math.sin(math.pi * (u * 2 - 1)) if u >= 0.5 else 0.0
            return dict(pos=[xs[i], 0.0, Z], draw=lambda F, X, G, k: body_turn(F, X, G, k, th, lift_near=ln, lift_far=lf))
        e = expr("sicuro", mouth="smile")
        m = mouth_at(lines, t)
        if m:
            e["mouth"] = m
        if (i - T_RAISE) % 70 in (50, 51, 52):
            e["eyes"] = "closed"
        if i < T_WAVE:
            u = ease((i - T_RAISE + 1) / RAISE)
            pose = mix(DOWN, ARC, u * 2) if u < 0.5 else mix(ARC, WAVE, u * 2 - 1)
        elif i < T_LOWER:
            pose = dict(WAVE, forearm_r=WAVE["forearm_r"] + 22 * math.sin(2 * math.pi * (i - T_WAVE) / 14))
        else:
            pose = mix(WAVE, DOWN, ease((i - T_LOWER + 1) / 8))
        br = breath_px(i - T_RAISE)
        return dict(pos=[xs[i], 0.0, Z], draw=lambda F, X, G, k: front(F, X, G, k, pose, e, dy=br))

    cues = [(0.0, "whoosh"), (T_TURN / FPS, "swish"), (T_RAISE / FPS, "pop")]
    return dict(name="vicolo", set="vicolo", sky="tramonto", light="tramonto", N=N, cam=cam, wolf=wolf, lines=lines,
                caption="CAMMINA, FRENA, SI GIRA, SALUTA", cues=cues)


def scene_facciata():
    N = 240
    P = [-1.25, 0.05, 1.2]
    lines = [{"text": "This is my paesello.", "t0": 0.6, "t1": 2.3}]
    # (da, a, espressione, posa, etichetta)
    acts = [(0, 18, "sicuro", DOWN, ""), (18, 76, "sicuro", DOWN, "PARLA"), (76, 106, "sorpreso", DOWN, "SORPRESO"),
            (106, 140, "risata", DOWN, "RISATA"), (140, 172, "occhiolino", DOWN, "OCCHIOLINO"),
            (172, 206, "sicuro", HIPS, "BOSS"), (206, 240, "arrabbiato", HIPS, "ARRABBIATO")]

    def cam(i):
        u = ease(i / (N - 1))
        return {"eye": [-0.55 + 0.1 * u, 0.9, 5.6 - 0.7 * u], "target": [-0.6, 1.6, 0.0], "mm": 20}

    def wolf(i):
        t = i / FPS
        a = next(x for x in acts if x[0] <= i < x[1])
        a0 = acts[acts.index(a) - 1] if acts.index(a) else a
        e = expr(a[2])
        pose = dict(a[3])
        if a[3] is not a0[3]:                                  # passaggio dolce di posa (6 fotogrammi)
            pose = mix(a0[3], a[3], ease((i - a[0] + 1) / 6))
        m = mouth_at(lines, t)
        if m:
            e["mouth"] = m
            pose["head"] = pose.get("head", 0) + 3 * math.sin(2 * math.pi * i / 40)
        if a[2] == "risata":
            pose["head"] = pose.get("head", 0) + 5 * math.sin(2 * math.pi * (i - a[0]) / 12)
        if a[2] == "sicuro" and a[3] is DOWN and i < 18 and i in (8, 9, 10):
            e["eyes"] = "closed"
        br = breath_px(i)
        return dict(pos=P, draw=lambda F, X, G, k: front(F, X, G, k, pose, e, dy=br), label=a[4])

    cues = [(0.0, "whoosh"), (76 / FPS, "pop"), (106 / FPS, "tick"), (140 / FPS, "sparkle"), (172 / FPS, "click"),
            (206 / FPS, "dundun")]
    return dict(name="facciata", set="facciata", sky="alba", light="alba", N=N, cam=cam, wolf=wolf,
                lines=lines, caption="PARLA + ESPRESSIONI", cues=cues)


def scene_dolly():
    N = 180
    P = np.array([-1.0, 0.0, 6.0])                # piedi del lupo nel corridoio tra due filari
    PPM = 168.0                                   # pixel per metro sul piano del lupo: costante = dolly zoom
    YT, AIM = 0.62, 0.3                           # centro del lupo; camera alzata di AIM e dritta (lupo sotto il centro)
    U = np.array([0.0, 0.0, 1.0])
    lines = [{"text": "Guarda qua.", "t0": 1.4, "t1": 2.4}]

    def cam(i):
        d = 13.0 + (5.2 - 13.0) * ease(i / (N - 1))
        T = np.array([P[0], P[1] + YT + AIM, P[2]])
        return {"eye": (T + U * d).tolist(), "target": (T - U * 40).tolist(), "mm": PPM * 12 * d / 320.0}

    def wolf(i):
        t = i / FPS
        e = expr("sicuro", mouth="smile")
        if i < 30:
            pose = dict(DOWN)
        elif i < 42:
            pose = mix(DOWN, OPEN, ease((i - 29) / 12))
        else:
            pose = dict(OPEN)
        if i >= 110:
            e = expr("risata")
            pose["head"] = 4 * math.sin(2 * math.pi * (i - 110) / 14)
        elif i >= 30:
            e = expr("sorpreso") if i < 42 else expr("sicuro", mouth="smile")
        m = mouth_at(lines, t)
        if m:
            e["mouth"] = m
        br = breath_px(i)
        return dict(pos=P.tolist(), draw=lambda F, X, G, k: front(F, X, G, k, pose, e, dy=br))

    cues = [(0.0, "whoosh"), (0.2, "riser"), (110 / FPS, "sparkle")]
    return dict(name="dolly", set="vigneto", sky="giorno", light="giorno", N=N, cam=cam, wolf=wolf, lines=lines,
                caption="DOLLY ZOOM NEL VIGNETO", cues=cues, k_fixed=PPM * HM / H1)


def scene_salto():
    N = 180
    P = [2.4, 0.165, 14.0]                        # sulla strada che sale al paese (altezza del colle in quel punto)
    # salti: (inizio carica, stacco, atterraggio, fine, altezza in metri, braccia in volo)
    JUMPS = [(22, 32, 52, 60, 0.35, OPEN), (84, 94, 120, 130, 0.62, HOORAY)]
    lines = [{"text": "Not bad, eh?", "t0": 4.6, "t1": 5.6}]

    def cam(i):
        u = ease(i / (N - 1))
        return {"eye": [P[0] + 0.7 - 0.5 * u, P[1] + 0.5, P[2] + 4.4 - 0.4 * u], "target": [2.0, 13.0, -60], "mm": 18}

    def wolf(i):
        t = i / FPS
        e = expr("sicuro", mouth="smile")
        pose, lift, sq = dict(DOWN), 0.0, 0.0
        for c0, up, land, end, hmax, arms in JUMPS:
            if c0 <= i < up:                                       # carica: si abbassa, braccia indietro
                u = ease((i - c0 + 1) / (up - c0))
                pose, sq, e = mix(DOWN, CROUCH, u), 0.09 * u, expr("determinato")
            elif up <= i < land:                                   # volo: parabola, allungato allo stacco
                u = (i - up) / (land - up)
                lift = 4 * hmax * u * (1 - u)
                pose = mix(CROUCH, arms, ease(u * 3))
                sq = -0.07 * (1 - ease(u * 2.5)) + (-0.03 * ease((u - 0.75) * 4) if u > 0.75 else 0)
                e = expr("risata")
            elif land <= i < end:                                  # atterraggio: schiacciato e torna su
                u = (i - land) / (end - land)
                pose = mix(arms, DOWN, ease(u * 1.5))
                sq = 0.11 * (1 - ease(u))
                e = expr("risata")
        if i >= 130:
            e = expr("occhiolino") if i >= 168 else expr("sicuro", mouth="smile")
        m = mouth_at(lines, t)
        if m:
            e["mouth"] = m
        br = breath_px(i) if lift == 0 and sq == 0 else 0
        return dict(pos=P, draw=lambda F, X, G, k: front(F, X, G, k, pose, e, dy=br), lift=lift, squash=sq)

    cues = [(0.0, "whoosh")] + [(j[1] / FPS, "pop") for j in JUMPS] + [(j[2] / FPS, "click") for j in JUMPS] + \
           [(168 / FPS, "sparkle")]
    return dict(name="salto", set="collina", sky="giorno", light="giorno", N=N, cam=cam, wolf=wolf, lines=lines,
                caption="NUOVO: SALTA!", cues=cues)


def scene_notte():
    N = 180
    P = [0.25, 0.0, 2.0]
    TALK_END, TURN, RAISE = 84, 10, 8
    T_RAISE = TALK_END + TURN
    T_WAVE = T_RAISE + RAISE
    T_LOWER = T_WAVE + 46
    lines = [{"text": "See you in piazza.", "t0": 0.35, "t1": 1.7}, {"text": "Capisci?", "t0": 2.0, "t1": 2.6}]
    NEAR, FAR = (75, -10, "mitt"), (75, -10, "mitt")

    def cam(i):
        u = ease(i / (N - 1))
        return {"eye": [0.45, 1.0, 5.6 + 1.2 * u], "target": [0.6, 2.1 + 0.4 * u, -20], "mm": 24}

    def wolf(i):
        t = i / FPS
        if i < TALK_END:
            m = mouth_at(lines, t)
            e = expr("sicuro", mouth="smirk")
            if 66 <= i < 72:
                e["eyes"] = "closed"
            br = breath_px(i)
            return dict(pos=P, draw=lambda F, X, G, k: body_34(F, X, G, k, (NEAR, FAR), e, talk_level(m), yo=br))
        if i < T_RAISE:
            th = round(45 * (1 - ease((i - TALK_END + 1) / TURN)) / 5) * 5
            return dict(pos=P, draw=lambda F, X, G, k: body_turn(F, X, G, k, th))
        e = expr("occhiolino") if T_WAVE + 8 <= i < T_WAVE + 30 else expr("sicuro", mouth="smile")
        if i < T_WAVE:
            u = ease((i - T_RAISE + 1) / RAISE)
            pose = mix(DOWN, ARC, u * 2) if u < 0.5 else mix(ARC, WAVE, u * 2 - 1)
        elif i < T_LOWER:
            pose = dict(WAVE, forearm_r=WAVE["forearm_r"] + 22 * math.sin(2 * math.pi * (i - T_WAVE) / 14))
        else:
            pose = mix(WAVE, DOWN, ease((i - T_LOWER + 1) / 8))
            e = expr("risata")
        br = breath_px(i - T_RAISE)
        return dict(pos=P, draw=lambda F, X, G, k: front(F, X, G, k, pose, e, dy=br))

    cues = [(0.0, "whoosh"), (TALK_END / FPS, "swish"), ((T_WAVE + 8) / FPS, "sparkle")]
    return dict(name="notte", set="vicolo", sky="notte", light="notte", N=N, cam=cam, wolf=wolf, lines=lines,
                caption="VISTA 3/4 + LUCE DI NOTTE", cues=cues)


SCENES = [scene_vicolo, scene_facciata, scene_dolly, scene_salto, scene_notte]


def walk(F, X, G, k, i, amp, breath, ex):
    L.X, L.G, L.K = X, G, k
    L.frame(i, amp=amp, breath=breath, expr=ex, F=F, ground=False)


# ---------------------------------------------------------------------------------------------------------------
# sfondo 3D (una scena): render stile v3 con la camera di ogni fotogramma -> output/tmp/lupo_paesello/<nome>.npy
# ---------------------------------------------------------------------------------------------------------------
def scene_spec(sc):
    return {"name": f"lp_{sc['name']}", "style": "v3", "sky": sc["sky"], "lang": "en", "bpm": 120, "hud": False,
            "audio": False, "world3d": {"place": "paesello", "set": sc["set"], "loop_period": 8},
            "scenes": [{"name": sc["name"], "duration": sc["N"] / FPS}]}


def render_bg(idx, times=None):
    from engine import world_video as WV
    from engine.stabilize import Deflicker
    from engine.web3d import frames
    sc = SCENES[idx]()
    spec = scene_spec(sc)
    ws = WV.world_spec(spec)
    ws["camFrames"] = [sc["cam"](i) for i in range(sc["N"])]
    bd = WV.sky_backdrop(spec)
    idxs = list(range(sc["N"])) if times is None else times
    t0 = time.time()
    raw = list(frames(ws, [(i / FPS, i / FPS) for i in idxs]))
    if times is None:                                         # stabilizzatore anti-formicolio (camera lenta)
        st, out = Deflicker(), []
        for fr in raw:
            r = st.push(fr, None, True)
            if r is not None:
                out.append(r)
        out.append(st.flush())
        raw = out
    res = np.stack([WV.finish_frame(fr, spec, bd, i / FPS) for fr, i in zip(raw, idxs)])
    if times is None:
        TMP.mkdir(parents=True, exist_ok=True)
        np.save(TMP / f"{sc['name']}.npy", res)
    print(f"  sfondo {sc['name']}: {len(idxs)} fotogrammi in {time.time() - t0:.0f} s", flush=True)
    return res


# ---------------------------------------------------------------------------------------------------------------
# lupo sulla scena
# ---------------------------------------------------------------------------------------------------------------
def squash_rows(rgb, a, G, s):
    """Schiacciamento (s > 0) o allungamento (s < 0) verticale a righe intere, piedi fermi sulla riga G."""
    if abs(s) < 0.005:
        return rgb, a
    H = a.shape[0]
    src = np.round(G - (G - np.arange(H)) / (1 - s)).astype(int)
    ok = (src >= 0) & (src < H)
    r2, a2 = np.zeros_like(rgb), np.zeros_like(a)
    r2[ok], a2[ok] = rgb[src[ok]], a[src[ok]]
    return r2, a2


def put_wolf(out, sc, i, pal):
    w = sc["wolf"](i)
    cam = sc["cam"](i)
    fx, fy, ppm = project(w["pos"], cam)
    k = sc.get("k_fixed") or round(ppm * HM / H1 * 50) / 50
    lift = w.get("lift", 0.0)
    if lift:
        fy = project(np.add(w["pos"], [0, lift, 0]), cam)[1]
    gx, gy = int(round(fx)), int(round(project(w["pos"], cam)[1]))
    fx, fy = int(round(fx)), int(round(fy))
    # ombra fredda sotto i piedi (più piccola e chiara se è in aria)
    hl = min(1.0, lift / 0.7)
    rx, ry = 27 * k * (1 - 0.45 * hl), 4.2 * k * (1 - 0.3 * hl)
    yy, xx = np.mgrid[max(0, gy - 8):min(OH, gy + 8), max(0, gx - 45):min(OW, gx + 45)]
    sh = ((xx + 0.5 - gx) / rx) ** 2 + ((yy + 0.5 - gy) / ry) ** 2 < 1
    reg = out[max(0, gy - 8):min(OH, gy + 8), max(0, gx - 45):min(OW, gx + 45)]
    dark = np.array([0.55, 0.6, 0.75]) if sc["light"] != "notte" else np.array([0.62, 0.62, 0.72])
    reg[sh] = (reg[sh] * (dark + (1 - dark) * 0.5 * hl)).astype(np.uint8)
    # lupo sulla sua tela
    Wc, Hc = int(160 * k) + 40, int(190 * k) + 30
    X, G = Wc // 2, Hc - 10
    F = B.Fig(Wc, Hc, pal)
    w["draw"](F, X, G, k)
    rgb, a = F.rgb, F.alpha
    if w.get("squash"):
        rgb, a = squash_rows(rgb, a, G, w["squash"])
    rgb = LU.grade(rgb, a, sc["light"])
    ys, xs = np.nonzero(a)
    tx, ty = xs + fx - X, ys + fy - G
    ok = (tx >= 0) & (tx < OW) & (ty >= 0) & (ty < OH)
    out[ty[ok], tx[ok]] = rgb[ys[ok], xs[ok]]
    return w


def graphics(img, sc, i, w):
    """Didascalia che si scrive (in alto), etichetta dell'azione, sottotitolo della voce, firma."""
    from engine.gfx import hud_v2 as HUD
    H, W = img.shape[:2]
    t = i / FPS
    cap = sc["caption"]
    n = int(len(cap) * min(1, t / max(0.6, len(cap) * 0.04)))
    bw = min(W - 20, max(140, HUD.measure(cap) + 22))
    HUD.box(img, 10, 76, 10 + bw, 92)
    img[80:88, 14:17] = HUD.LINE
    HUD.text(img, cap[:n] + ("_" if int(t * 4) % 2 and n < len(cap) else ""), 20, 80)
    lab = w.get("label")
    if lab:
        lw = HUD.measure(lab)
        HUD.box(img, 10, 96, 10 + lw + 16, 110, border=HUD.ACC)
        HUD.text(img, lab, 18, 99, HUD.ACC)
    for j, ln in enumerate(sc["lines"]):
        nxt = sc["lines"][j + 1]["t0"] - 0.05 if j + 1 < len(sc["lines"]) else 1e9
        if ln["t0"] - 0.1 <= t < min(ln["t1"] + 0.5, nxt):
            tw = HUD.measure(ln["text"])
            y0 = int(H * 0.86)
            HUD.box(img, (W - tw) // 2 - 8, y0 - 4, (W + tw) // 2 + 8, y0 + 13)
            HUD.text(img, ln["text"], (W - tw) // 2, y0)
    HUD.text(img, "@8bititaly", 12, H - 18, HUD.TXT)


def palette_for(sc):
    return B.palette(LU.LUCI[sc["light"]]["palette"], eyes="verde")


# ---------------------------------------------------------------------------------------------------------------
def stills(only):
    """Foglio di prova veloce: 4 istanti per scena (sfondo 3D vero + lupo + grafica)."""
    rows = []
    for idx in only:
        sc = SCENES[idx]()
        ts = [0, sc["N"] // 3, 2 * sc["N"] // 3, sc["N"] - 1]
        bg = render_bg(idx, ts)
        pal = palette_for(sc)
        row = []
        for fr, i in zip(bg, ts):
            out = fr.copy()
            w = put_wolf(out, sc, i, pal)
            graphics(out, sc, i, w)
            row.append(out)
        rows.append(np.concatenate(row, axis=1))
    sheet = np.concatenate(rows, axis=0)
    Image.fromarray(sheet).save("output/lupo_paesello_stills.png")
    print("  output/lupo_paesello_stills.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bg", action="store_true")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    only = [int(x) - 1 for x in a.only.split(",") if x] or list(range(len(SCENES)))
    if a.stills:
        stills(only)
        return
    todo = [i for i in range(len(SCENES)) if a.bg and i in only or not (TMP / f"{SCENES[i]()['name']}.npy").exists()]
    if todo:
        with ProcessPoolExecutor(max_workers=3) as ex:
            list(ex.map(render_bg, todo))
    compose()


def compose():
    from engine.audio import synth
    from engine.contact import contact_sheet
    from engine.video import VideoWriter, probe
    from render import upscale_png
    scs = [f() for f in SCENES]
    total = sum(s["N"] for s in scs) / FPS
    # audio: musica italiana chiptune + effetti + voce 8-bit segnaposto (stessi tempi della bocca)
    cues, voice_lines, t0 = [], [], 0.0
    for s in scs:
        cues += [(t0 + c, kind) for c, kind in s["cues"]]
        voice_lines += [dict(ln, t0=t0 + ln["t0"], t1=t0 + ln["t1"]) for ln in s["lines"]]
        t0 += s["N"] / FPS
    synth.MIX.update({"style": "italian"})
    voice = synth.chip_voice(voice_lines, total, base=120.0)
    TMP.mkdir(parents=True, exist_ok=True)
    wav = TMP / "lupo_paesello.wav"
    data, aac_peak = synth.mix_safe(total, cues, wav, voice=voice,
                                    duck=[(ln["t0"] - 0.08, ln["t1"] + 0.12) for ln in voice_lines])
    rms, peak = synth.levels(data)
    print(f"  audio: {len(cues)} effetti, {len(voice_lines)} battute, RMS {rms:.1f} dB, picco AAC {aac_peak:.1f} dBFS")
    out = Path("output/lupo_paesello.mp4")
    vw = VideoWriter(out, FPS, wav, total, size=(OW, OH), scale=3)
    keys, n, t_start = [], 0, time.time()
    for s in scs:
        bg = np.load(TMP / f"{s['name']}.npy")
        pal = palette_for(s)
        for i in range(s["N"]):
            fr = bg[i].copy()
            w = put_wolf(fr, s, i, pal)
            graphics(fr, s, i, w)
            vw.write(fr)
            if n == 0:
                Image.fromarray(fr).resize((1080, 1920), Image.NEAREST).save("output/lupo_paesello_frame0.png")
            if n % 30 == 15:
                keys.append((n / FPS, fr))
            n += 1
        print(f"  scena {s['name']}: ok ({time.time() - t_start:.0f} s)", flush=True)
    vw.close()
    contact_sheet(keys, "output/lupo_paesello_contact.png", cols=8, title=f"lupo_paesello ({total:.1f}s)")
    info = probe(out)
    print(f"  {out}: {info}")


if __name__ == "__main__":
    main()
