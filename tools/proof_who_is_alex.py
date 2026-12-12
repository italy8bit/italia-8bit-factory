"""Proof di "Who is Alex Donghi?" (28 s): tutto il video, fotogramma per fotogramma, come sarà nel render finale.

    python3 -m tools.proof_who_is_alex               # tutto: palette, 3 pezzi in parallelo, montaggio, foglio, QA
    python3 -m tools.proof_who_is_alex prova 1.0 9   # solo alcuni istanti (PNG in output/who_is_alex/prova_*.png)

Decisioni di Giulio (13/12): zoom veloce 0-0,5 s e "Sooo..." appena la camera atterra, 0,3 s di pausa, poi la
battuta; tra una scena e l'altra transizione con la camera in movimento (whip-pan o carrello rapido), sempre veloce;
durata 28 s (14 battute a 120 BPM: va bene anche sotto i 30 s).

Pipeline V3: mondo 3D (camera per fotogramma) -> stabilizzatore -> cielo + grade + palette fissa (unica per i tre
ambienti) -> Alex 2.5D e NPC in codice -> scia del whip-pan -> sottotitoli e firma (livello separato) -> 3x -> MP4 col
mix VOCE > MUSICA > EFFETTI di tools/audio_who_is_alex.py.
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

from characters import alex_accessori as AC
from characters import alex_anim as AA
from characters import lupo_mani as M
from engine.gfx import sprite_etichette as SE
from engine.scene import hblur
from engine.world_video import (KEY, anim_time, finish_frame, median56, noglow_mask, put_sky, sky_backdrop,
                                style_glow, world_spec)
from tools import storyboard_who_is_alex as SB

FPS = 30
DUR = 28.0
N = int(DUR * FPS)
W, H = SB.W, SB.H
OUT = SB.OUT
TMP = os.path.join(OUT, "proof_tmp")
VOCE = os.path.join(SB.ROOT, "audio", "voice", "who_is_alex", "am_michael.wav")
MIX = os.path.join(OUT, "audio_prova.wav")
TAV = SB.TAV


# ---------------------------------------------------------------- tempi e curve
def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def ease_out(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def mossa(t, a, b, ca, cb):
    """Camera da ca a cb tra a e b (veloce, morbida ai capi)."""
    return SB.lerp_cam(ca, cb, ease((t - a) / (b - a)))


def pan(cam, ang):
    """Whip-pan: gira la camera attorno al suo asse verticale (anche quando guarda giù dall'alto)."""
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


# ---------------------------------------------------------------- il piano: luogo e camera per fotogramma
WHIP, WHIP_ANG, WHIP_BLUR = 0.2, 1.0, 30
TAGLI = {3.0: ("spiaggia", "vicolo"), 8.5: ("vicolo", "piazzetta"), 21.0: ("piazzetta", "spiaggia")}


def x_alex_vicolo(t):
    return -2.0 + 0.9 * (min(t, 7.1) - 3.0)


def x_cam_vicolo(t):
    if t < 7.1:
        return x_alex_vicolo(t) - 0.25
    d = min(t - 7.1, 0.4)                                   # quando si ferma, la camera frena in 0,4 s
    return x_alex_vicolo(7.1) - 0.25 + 0.9 * (d - d * d / 0.8)


def cam_base(t):
    if t < 3.0:                                             # 0-0,5 zoom veloce, poi fermo sul telo
        return "spiaggia", SB.lerp_cam(SB.BEACH_WIDE, SB.BEACH_CLOSE, ease_out(t / 0.5))
    if t < 8.5:
        x = x_cam_vicolo(t)
        return "vicolo", {"eye": [x, 1.6, 6.0], "target": [x, 1.45, 0.0], "mm": 25.73}
    if t < 21.0:
        if t < 11.4:
            c = SB.BAR_WIDE
        elif t < 15.25:
            c = mossa(t, 11.4, 11.7, SB.BAR_WIDE, SB.BAR_ZOOM)
        elif t < 18.2:
            c = mossa(t, 15.25, 15.55, SB.BAR_ZOOM, SB.BAR_FRONT)
        else:
            c = mossa(t, 18.2, 18.5, SB.BAR_FRONT, SB.BAR_SIDE)
        return "piazzetta", c
    if t < 26.85:
        return "spiaggia", SB.BEACH_CLOSE
    return "spiaggia", mossa(t, 26.85, 27.6, SB.BEACH_CLOSE, SB.BEACH_WIDE)   # dolly out = primo fotogramma


def piano(i):
    """(luogo, camera, scia in px, mossa veloce?) del fotogramma i."""
    t = i / FPS
    luogo, cam = cam_base(t)
    blur, ang = 0, 0.0
    for T in TAGLI:
        if T - WHIP <= t < T:                               # esce girando sempre più veloce
            u = (t - (T - WHIP)) / WHIP
            ang, blur = WHIP_ANG * u * u, WHIP_BLUR * u
        elif T <= t < T + WHIP:                             # entra dal lato opposto e frena
            u = 1 - (t - T) / WHIP
            ang, blur = -WHIP_ANG * u * u, WHIP_BLUR * u
    veloce = blur > 0 or t < 0.5 or 11.4 <= t < 11.7 or 15.25 <= t < 15.55 or 18.2 <= t < 18.5 or 26.85 <= t < 27.6
    return luogo, pan(cam, ang), int(round(blur)), veloce


# ---------------------------------------------------------------- voce: bocca e sottotitoli
def bocca(path=VOCE):
    with wave.open(path) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch).mean(1) / 32768
    hop = sr // FPS
    env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if (i + 1) * hop <= len(x) else 0.0
                    for i in range(N)])
    ref = np.percentile(env[env > 1e-4], 90)
    lv = np.where(env < 0.12 * ref, 0, np.where(env < 0.5 * ref, 1, 2))
    lv[1::2] = lv[0::2][:len(lv[1::2])]                      # ogni apertura resta 2 fotogrammi
    return lv


PZ = {p["testo"]: p for p in json.load(open(os.path.join(SB.ROOT, "audio", "voice", "who_is_alex", "pezzi.json")))["pezzi"]}


def ti(testo):
    return PZ[testo]["inizio"]


SOTTOTITOLI = [                                              # (da, a, testo): '∗' = asterisco vero
    (ti("So..."), ti("who the fuck am I?"), "So..."),
    (ti("who the fuck am I?"), 2.95, "So... who the f∗∗∗ am I?"),
    (ti("My name is Alex Donghi, and..."), ti("mamma mia..."), "My name is Alex Donghi, and..."),
    (ti("mamma mia..."), ti("yes..."), "...mamma mia..."),
    (ti("yes..."), 8.45, "yes... I'm from *Italy*!"),
    (ti("Of course I love food."), ti("I love football."), "Of course I love *food*."),
    (ti("I love football."), 11.6, "I love *football*."),
    (ti("And..."), ti("the best girl in the world!"), "And... my mum..."),
    (ti("the best girl in the world!"), 15.4, "...the best girl in the world!"),
    (ti("I'm here to teach you everything about Italy."), 18.45, "I'm here to teach you *everything* about Italy."),
    (ti("Food."), ti("History."), "Food."),
    (ti("History."), ti("Culture."), "Food. History."),
    (ti("Culture."), ti("Statistics."), "Food. History. Culture."),
    (ti("Statistics."), 20.95, "Food. History. Culture. Statistics..."),
    (ti("So unless you're French,"), ti("or you put pineapple on pizza..."), "So unless you're *French*,"),
    (ti("or you put pineapple on pizza..."), ti("hit that follow button."), "or you put pineapple on pizza..."),
    (ti("hit that follow button."), ti("Capisci?"), "hit that *follow* button."),
    (ti("Capisci?"), 26.85, "Capisci?"),
]
PAROLE = [(ti(w), n) for w, n in (("Food.", "food"), ("History.", "history"), ("Culture.", "culture"),
                                  ("Statistics.", "stats"))]


def sottotitolo(t):
    for a, b, s in SOTTOTITOLI:
        if a <= t < b:
            return s
    return None


# ---------------------------------------------------------------- gesti (braccia a chiavi, pose tenute 2 fotogrammi)
def mix(a, b, u):
    if u >= 1 or a is b:
        return b
    if a.hand != b.hand or a.front != b.front:
        return a if u < 0.5 else b
    L = lambda p, q: p + (q - p) * u                         # noqa: E731
    return dataclasses.replace(b, a1=L(a.a1, b.a1), a2=L(a.a2, b.a2), wrist=L(a.wrist, b.wrist),
                               roll=L(a.roll, b.roll), f1=L(a.f1, b.f1), f2=L(a.f2, b.f2))


def traccia(keys, t, dur=0.14):
    prev, cur, tk = keys[0][1], keys[0][1], keys[0][0]
    for k, (tt, arm) in enumerate(keys):
        if tt <= t:
            prev, cur, tk = (keys[k - 1][1] if k else arm), arm, tt
    return mix(prev, cur, ease((t - tk) / dur))


def con_presa(arm, pr):
    return dataclasses.replace(arm, prop=pr) if arm.hand == "presa" else arm


FIANCO, RIPOSO = M.FIANCO, M.RIPOSO
CALICE = M.Arm(78, 95, "presa", f2=0.8)
SORSO = M.Arm(40, 150, "presa", f2=0.8)
TA_DA = M.Arm(28, -20, "aperta", wrist=-40)
STOP = M.Arm(-25, -50, "palmo", front=True)
INDICA = M.Arm(-4, -4, "indica")
FOULARD = M.Arm(-8, -128, "pugno", front=True)
FOULARD2 = M.Arm(-2, -136, "pugno", front=True)
PUGNO_SU = M.Arm(-35, -20, "pugno")
TA_DA_SU = M.Arm(-15, -30, "aperta", wrist=-30)          # al bar: sopra il tavolo, si vede anche nel totale
CUORE = M.Arm(40, -150, "palmo", front=True)

# spiaggia: braccio sinistro libero, il destro tiene lo spritz
SX_SPIAGGIA = [(0.0, FIANCO), (ti("who the fuck am I?") + 0.25, TA_DA), (2.75, FIANCO),
               (21.0, FIANCO), (ti("So unless you're French,") + 0.5, TA_DA),
               (ti("or you put pineapple on pizza...") + 0.55, STOP), (ti("hit that follow button."), INDICA),
               (ti("Capisci?") - 0.05, FIANCO)]
DX_SPIAGGIA = [(0.0, CALICE), (27.0, SORSO), (27.5, CALICE)]
# bar (vista davanti): sinistra e destra dello schermo
SX_BAR = [(8.5, RIPOSO), (ti("Of course I love food.") + 0.2, TA_DA_SU), (9.9, RIPOSO), (ti("And..."), FIANCO),
          (ti("the best girl in the world!") + 0.3, TA_DA_SU), (15.2, FIANCO),
          (16.75, TA_DA_SU), (17.4, FIANCO)]
DX_BAR = [(8.5, RIPOSO), (ti("Of course I love food.") + 0.2, TA_DA_SU), (9.9, RIPOSO),
          (ti("I love football.") + 0.25, PUGNO_SU), (11.3, RIPOSO), (ti("my mum..."), CUORE),
          (ti("the best girl in the world!") + 0.3, TA_DA_SU), (15.2, RIPOSO), (15.6, FOULARD), (15.75, FOULARD2),
          (15.9, FOULARD), (16.05, FOULARD2), (16.2, FOULARD), (16.75, TA_DA_SU), (17.4, INDICA), (18.15, RIPOSO)]
# bar (vista 3/4): zampa su a ogni parola
SU_34, META_34 = M.Arm(-30, -48, "palmo", roll=45), M.Arm(0, -40, "palmo", roll=45)
VICINO_34 = [(18.2, M.NEAR_RIPOSO)] + sum(([(tw, SU_34), (tw + 0.32, META_34)] for tw, _ in PAROLE), [])


# ---------------------------------------------------------------- personaggi per luogo
NPC_SPIAGGIA = [("bimbo", (-4.6, 0, -7.0), 0.5, 0.0), ("donna", (3.9, 0, -7.6), 0.4, 1.3), ("bimba", (1.2, 0, -8.2), 0.3, 2.1),
                ("nonna", (-6.0, 0, -4.6), 0.35, 0.7), ("uomo", (5.3, 0, -1.4), 0.5, 2.9), ("nonno", (-2.6, 0, 3.2), 0.2, 4.0),
                ("bimba", (-6.4, 0, 1.2), 0.45, 5.1), ("donna", (2.8, 0, 6.0), 0.4, 3.3), ("uomo", (-4.4, 0, 8.2), 0.5, 1.9),
                ("bimbo", (6.2, 0, 9.6), 0.45, 0.4)]   # (nome, piedi, ampiezza del passeggio in m, fase): ciclo di 28 s


def spiaggia(fr, t, f, cam, talk):
    ax, ay, apxm = SB.proietta(cam, (0.0, 0.03, 0.95))
    for nome, p, amp, ph in sorted(NPC_SPIAGGIA, key=lambda q: q[1][2]):
        q = (p[0] + amp * math.sin(2 * math.pi * t / DUR + ph), p[1], p[2])
        sx, sy, pxm = SB.proietta(cam, q)
        if pxm <= 0 or pxm > apxm * 0.9 or not (-60 < sx < W + 60 and -60 < sy < H + 120):
            continue
        fr = SB.npc(fr, nome, q, cam, f=f)
    if t < 21:
        occ = ease((t - 0.62) / 0.35)                       # durante il "Sooo..." abbassa gli occhiali
        expr = "sicuro" if t < 0.6 else "capisci"
    else:
        occ = 1.0 - ease((t - 26.85) / 0.3)                 # dopo "Capisci?" li rialza e beve
        expr = "occhiolino" if 26.2 <= t < 26.8 else "capisci" if t < 26.8 else "sicuro"
    pr = AC.Presa(0.85)
    op = {"braccio sinistro": traccia(SX_SPIAGGIA, t), "braccio destro": con_presa(traccia(DX_SPIAGGIA, t), pr),
          "talk": int(talk)}
    fr, _ = SB.alex(fr, (0.0, 0.03, 0.95), cam, "davanti", expr, occ, opz=op, calice=pr, ombra=False, f=f)
    return fr


NPC_VICOLO = [("nonna", (-1.6, 0, -1.3)), ("uomo", (0.6, 0, -1.2)), ("bimba", (1.9, 0, -0.8)), ("nonno", (3.6, 0, -1.4))]


def vicolo(fr, t, f, cam, talk):
    for nome, p in NPC_VICOLO:
        fr = SB.npc(fr, nome, p, cam, f=f)
    x = x_alex_vicolo(t)
    if t < 7.1:                                             # cammina a tempo: un passo per battito
        posa, op = SB.walk_opz(((t - 3.0) / 1.0) % 1.0, 1.4)
        op["talk"] = int(talk)
        fr, _ = SB.alex(fr, (x, 0, 0), cam, "profilo", "sorriso vero", "giu", posa=posa, opz=op, f=f)
    elif t < 7.17:                                          # si gira verso di noi
        fr, _ = SB.alex(fr, (x, 0, 0), cam, "34", "sorriso vero", "giu", opz={"talk": int(talk)}, f=f)
    else:                                                   # "I'm from Italy!": petto in fuori, zampe sui fianchi
        op = {"braccio sinistro": FIANCO, "braccio destro": FIANCO, "talk": int(talk)}
        fr, _ = SB.alex(fr, (x, 0, 0), cam, "davanti", "sicuro", "giu", opz=op, f=f)
    return fr


SEDUTE = [("donna", (TAV[0] - 1.25, -0.2, TAV[1] - 0.55)), ("nonno", (TAV[0] + 1.25, -0.2, TAV[1] - 0.55)),
          ("uomo", (TAV[0] + 0.62, -0.2, TAV[1] - 1.15))]


def bar(fr, t, f, cam, talk, bg, masks):
    for nome, p in sorted(SEDUTE, key=lambda q: -np.linalg.norm(np.array(cam["eye"]) - q[1])):
        fr = SB.npc(fr, nome, p, cam, f=f)
    fr[masks["sedie"]] = bg[masks["sedie"]]
    if t < 18.35:
        vista = "davanti"
        expr = "sorriso vero" if t < 15.5 else "capisci"
        op = {"braccio sinistro": traccia(SX_BAR, t), "braccio destro": traccia(DX_BAR, t), "talk": int(talk)}
    else:
        vista, expr = "34", "capisci"
        op = {"braccio vicino": traccia(VICINO_34, t), "talk": int(talk)}
    fr, _ = SB.alex(fr, (TAV[0], 0.15, TAV[1] - 0.72), cam, vista, expr, "giu", opz=op, ombra=False, abbassa=0.06,
                    taglio=(TAV[0], 0.15 + 0.76 - 0.6, TAV[1] + 0.455), f=f)
    fr[masks["tavolo"]] = bg[masks["tavolo"]]
    return fr


def etichette(fr, t):
    if not (18.4 <= t < 21.0):
        return
    for (tw, nome), (x, y) in zip(PAROLE, ((66, 150), (W - 66, 150), (66, 468), (W - 66, 468))):
        if t >= tw:
            u = ease_out((t - tw) / 0.15)
            SE.draw(fr, x, y, nome, 1.35 * (0.55 + 0.45 * u) + 0.12 * math.sin(math.pi * u))


# ---------------------------------------------------------------- mondo 3D
def spec_of(luogo):
    w3 = {"place": luogo, "loop_period": 7, "camFrames": [piano(i)[1] for i in range(N)]}
    if luogo == "piazzetta":
        w3["tavolo"] = {"x": TAV[0], "z": TAV[1]}
    return {"name": f"wia_{luogo}", "style": "v3", "lang": "en", "bpm": 120, "hud": False, "audio": False,
            "sky": "giorno", "world3d": w3, "scenes": [{"name": "s", "duration": DUR, "subtitle": [], "events": []}]}


def palette():
    """Palette v3 fissa per tutto il video: un fotogramma ogni secondo da ognuno dei tre ambienti."""
    from engine.web3d import frames
    imgs = []
    for luogo in ("spiaggia", "vicolo", "piazzetta"):
        spec = spec_of(luogo)
        ws, bd = world_spec(spec), sky_backdrop(spec)
        idx = [i for i in range(0, N, 15) if piano(i)[0] == luogo and piano(i)[2] == 0]
        probe = dict(spec, _palette_probe=True)
        for i, raw in zip(idx, frames(ws, [(i / FPS, anim_time(spec, i / FPS)) for i in idx])):
            imgs.append(style_glow(put_sky(raw, bd, i / FPS), probe, noglow_mask(raw, spec)))
    pal = median56(np.concatenate(imgs, axis=0))
    os.makedirs(TMP, exist_ok=True)
    json.dump(pal, open(os.path.join(TMP, "palette.json"), "w"))
    return pal


def carica_palette():
    return json.load(open(os.path.join(TMP, "palette.json")))


def disegna(i, raw_finito, talk, masks=None):
    t = i / FPS
    luogo, cam, blur, _ = piano(i)
    fr = raw_finito.copy()
    if luogo == "spiaggia":
        fr = spiaggia(fr, t, i, cam, talk)
    elif luogo == "vicolo":
        fr = vicolo(fr, t, i, cam, talk)
    else:
        fr = bar(fr, t, i, cam, talk, raw_finito, masks)
    etichette(fr, t)
    if blur:
        fr = hblur(fr, blur)
    SB.sottotitolo(fr, sottotitolo(t))
    SB.firma(fr)
    return fr


def corse(idx):
    """Gruppi di fotogrammi consecutivi nello stesso luogo."""
    out = []
    for i in idx:
        if out and out[-1][-1] == i - 1 and piano(out[-1][-1])[0] == piano(i)[0]:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def rendi(idx, salva):
    """Fotogrammi idx: mondo 3D -> stabilizzatore -> finitura -> personaggi e grafica -> salva(i, img)."""
    from engine.stabilize import Deflicker
    from engine.web3d import frames
    pal = carica_palette()
    talk = bocca()
    for run in corse(idx):
        luogo = piano(run[0])[0]
        spec = dict(spec_of(luogo), _palette_v3=pal)
        ws, bd = world_spec(spec), sky_backdrop(spec)
        times = [(i / FPS, anim_time(spec, i / FPS)) for i in run]
        masks = {}
        if luogo == "piazzetta":
            for tag in ("tavolo", "sedie"):
                masks[tag] = [np.asarray(Image.fromarray((~(r == KEY).all(-1)).astype(np.uint8) * 255)
                                         .resize((W, H), Image.NEAREST)) > 127
                              for r in frames(dict(ws, soloDavanti=tag), times)]
        stab, k = Deflicker(), 0

        def emit(raw):
            nonlocal k
            if raw is None:
                return
            i = run[k]
            fin = finish_frame(raw, spec, bd, i / FPS)
            salva(i, disegna(i, fin, talk[i], {t: m[k] for t, m in masks.items()} if masks else None))
            k += 1

        for raw, i in zip(frames(ws, times), run):
            emit(stab.push(raw, None, not piano(i)[3]))
        emit(stab.flush())


def salva_png(i, img):
    Image.fromarray(img).save(os.path.join(TMP, f"{i:04d}.png"))
    if i % 30 == 0:
        print(f"  fotogramma {i}", flush=True)


def monta():
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    out = os.path.join(OUT, "proof_who_is_alex.mp4")
    wav = os.path.join(TMP, "audio.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MIX, "-ar", "48000", wav], check=True)
    wr = VideoWriter(out, FPS, wav, DUR, size=(W, H), scale=3)
    keys = []
    for i in range(N):
        img = np.asarray(Image.open(os.path.join(TMP, f"{i:04d}.png")).convert("RGB"))
        wr.write(img)
        if i % 15 == 0 or i == N - 1:
            keys.append((i / FPS, img))
    wr.close()
    contact_sheet(keys, os.path.join(OUT, "proof_who_is_alex_contact.png"), cols=8,
                  title="Who is Alex Donghi? - proof (28 s, un fotogramma ogni 0,5 s)")
    print("  scritto", out)
    return out


def main(argv):
    os.makedirs(TMP, exist_ok=True)
    if argv and argv[0] == "palette":
        palette()
    elif argv and argv[0] == "parte":
        a, b = int(argv[1]), int(argv[2])
        rendi(range(a, b), salva_png)
    elif argv and argv[0] == "monta":
        monta()
    elif argv and argv[0] == "prova":
        if not os.path.exists(os.path.join(TMP, "palette.json")):
            palette()
        idx = [int(round(float(x) * FPS)) for x in argv[1:]]
        rendi(idx, lambda i, img: Image.fromarray(img).resize((W * 2, H * 2), Image.NEAREST)
              .save(os.path.join(OUT, f"prova_{i / FPS:05.2f}.png")))
    else:
        palette()
        parti = [(0, 300), (300, 560), (560, N)]
        ps = [subprocess.Popen([sys.executable, "-m", "tools.proof_who_is_alex", "parte", str(a), str(b)]) for a, b in parti]
        if any(p.wait() for p in ps):
            raise SystemExit("un pezzo del render non è andato")
        monta()


if __name__ == "__main__":
    main(sys.argv[1:])
