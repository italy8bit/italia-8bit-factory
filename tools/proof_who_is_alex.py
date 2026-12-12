"""Proof di "Who is Alex Donghi?": un pezzo del video, fotogramma per fotogramma, come sarà nel render completo.

    python3 -m tools.proof_who_is_alex            # scena 1 (0-5 s): spiaggia, zoom, occhiali giù, "who the f*** am I?"

Pipeline V3: mondo 3D (spiaggia, camera per fotogramma) -> stabilizzatore -> cielo + grade + palette fissa ->
Alex 2.5D e NPC disegnati in codice -> sottotitoli e firma (livello separato) -> 3x -> MP4 con il mix VOCE > MUSICA >
EFFETTI di tools/audio_who_is_alex.py (tagliato sullo stesso tratto).
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import wave

import numpy as np

from characters import alex_accessori as AC
from characters import lupo_mani as M
from engine.contact import contact_sheet
from engine.stabilize import Deflicker
from engine.video import VideoWriter
from engine.web3d import frames
from engine.world_video import anim_time, finish_frame, sky_backdrop, video_palette, world_spec
from tools import storyboard_who_is_alex as SB

FPS = 30
W, H = SB.W, SB.H
OUT = SB.OUT
VOCE = os.path.join(SB.ROOT, "audio", "voice", "who_is_alex", "am_michael.wav")
MIX = os.path.join(OUT, "audio_prova.wav")


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)              # smootherstep: parte e arriva morbido


def bocca(path, n0, n):
    """Apertura della bocca per fotogramma (0 chiusa, 1 mezza, 2 aperta) dal volume della voce vera."""
    with wave.open(path) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch).mean(1) / 32768
    hop = sr // FPS
    env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if (i + 1) * hop <= len(x) else 0.0
                    for i in range(n0, n0 + n)])
    ref = np.percentile(env[env > 1e-4], 90) if (env > 1e-4).any() else 1.0
    lv = np.where(env < 0.12 * ref, 0, np.where(env < 0.5 * ref, 1, 2))
    lv[1::2] = lv[0::2][:len(lv[1::2])]                      # ogni apertura resta 2 fotogrammi (come le pose)
    return lv


# ---------------------------------------------------------------- scena 1: 0-5 s
NPC_SPIAGGIA = [("bimbo", (-4.6, 0, -7.0), 0.25), ("donna", (3.9, 0, -7.6), -0.2), ("bimba", (1.2, 0, -8.2), 0.0),
                ("nonna", (-6.0, 0, -4.6), 0.15), ("uomo", (5.3, 0, -1.4), -0.3), ("nonno", (-2.6, 0, 3.2), 0.0),
                ("bimba", (-6.4, 0, 1.2), 0.2), ("donna", (2.8, 0, 6.0), -0.15), ("uomo", (-4.4, 0, 8.2), 0.3),
                ("bimbo", (6.2, 0, 9.6), -0.25)]                 # (nome, piedi in m, passeggio lento in m/s lungo x)


def cam_scena1(t):
    """0-0,5 ferma dall'alto; 0,5-2,0 zoom veloce sul telo (whoosh a 0,5); poi ferma sul primo piano."""
    return SB.lerp_cam(SB.BEACH_WIDE, SB.BEACH_CLOSE, ease((t - 0.5) / 1.5))


def scena1(t, f, talk):
    """Livello personaggi + grafica sopra lo sfondo finito (360x640)."""
    def disegna(fr):
        cam = cam_scena1(t)
        ax, ay, apxm = SB.proietta(cam, (0.0, 0.03, 0.95))
        for nome, p, v in sorted(NPC_SPIAGGIA, key=lambda q: q[1][2]):
            q = (p[0] + v * t, p[1], p[2])
            sx, sy, pxm = SB.proietta(cam, q)
            if pxm <= 0 or pxm > apxm * 0.9 or not (-60 < sx < W + 60 and -60 < sy < H + 120):
                continue                                       # fuori campo, o più grande di Alex: non si disegna
            fr = SB.npc(fr, nome, q, cam, f=f)
        occ = ease((t - 2.5) / 0.4)                           # 2,5 s: abbassa gli occhiali e ci guarda da sopra
        expr = "sicuro" if t < 2.45 else "capisci"
        pr = AC.Presa(1.0)
        op = {"braccio sinistro": M.FIANCO, "braccio destro": M.Arm(78, 95, "presa", f2=0.8, prop=pr), "talk": int(talk)}
        fr, _ = SB.alex(fr, (0.0, 0.03, 0.95), cam, "davanti", expr, occ, opz=op, calice=pr, ombra=False, f=f)
        if t >= 3.0:                                        # niente sottotitolo nei primi 3 s (decisione 5)
            SB.sottotitolo(fr, "So... who the f∗∗∗ am I?")
        SB.firma(fr)
        return fr
    return disegna


SCENE = {"scena1": (0.0, 5.0, cam_scena1, scena1)}


def proof(nome="scena1"):
    t0, t1, camf, scena = SCENE[nome]
    n0, n = int(round(t0 * FPS)), int(round((t1 - t0) * FPS))
    spec = SB.spec_of("spiaggia")
    spec["world3d"]["camFrames"] = [camf(i / FPS) for i in range(n0 + n)]
    ws = world_spec(spec)
    bd = sky_backdrop(spec)
    pal = video_palette(dict(spec, scenes=[{"name": "s", "duration": t1, "subtitle": [], "events": []}]), ws, bd, n0 + n)
    if pal:
        spec = dict(spec, _palette_v3=pal)
        print(f"  palette fissa: {len(pal)} colori")
    talk = bocca(VOCE, n0, n)
    # audio: lo stesso mix del video intero, tagliato sul tratto (micro-dissolvenze di 20 ms)
    wav = os.path.join(OUT, f"proof_{nome}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(t1 - t0), "-i", MIX, "-af",
                    f"afade=t=in:d=0.02,afade=t=out:st={t1 - t0 - 0.02}:d=0.02", "-ar", "48000", wav], check=True)
    out = os.path.join(OUT, f"proof_{nome}.mp4")
    wr = VideoWriter(out, FPS, wav, n / FPS, size=(W, H), scale=3)
    stab, keys, i = Deflicker(), [], 0
    times = [((n0 + j) / FPS, anim_time(spec, (n0 + j) / FPS)) for j in range(n)]

    def emit(raw):
        nonlocal i
        if raw is None:
            return
        t = (n0 + i) / FPS
        fr = finish_frame(raw, spec, bd, t)
        fr = scena(t, n0 + i, talk[i])(fr.copy())
        wr.write(fr)
        if i % 15 == 0 or i == n - 1:
            keys.append((t, fr))
        i += 1
        print(f"\r  fotogramma {i}/{n}", end="", flush=True)

    for raw in frames(ws, times):
        emit(stab.push(raw, None, True))
    emit(stab.flush())
    wr.close()
    print()
    contact_sheet(keys, os.path.join(OUT, f"proof_{nome}_contact.png"), cols=4,
                  title=f"Who is Alex Donghi? - proof {nome} ({t0:.1f}-{t1:.1f} s)")
    print("  scritto", out)
    return out


if __name__ == "__main__":
    proof(sys.argv[1] if len(sys.argv) > 1 else "scena1")
