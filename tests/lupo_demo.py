"""Demo 5 s: il LUPO (sprite pixel art 2D) dentro il Colosseo 3D al tramonto.

Idea: personaggio 2D nitido + mondo 3D low poly. La camera segue il lupo in carrellata laterale
(la velocità del terreno sotto i piedi è calcolata dalla prospettiva, così i piedi non "pattinano"),
il lupo si ferma, saltella girandosi verso di noi, saluta e parla (fumetto + "voce" chiptune).

Uso: python3 -m tests.lupo_demo
Escono: output/lupo_demo.mp4, _contact.png, _frame0.png, output/lupo_scheda.png
"""
from __future__ import annotations

import math
import time
from pathlib import Path

import numpy as np
from PIL import Image

from engine import wolf
from engine.audio import synth
from engine.contact import contact_sheet
from engine.gfx import draw as D
from engine.gfx import font as F
from engine.video import VideoWriter, probe
from engine.web3d import frames, stabilized

W, H, FPS, DUR = 360, 640, 30, 5.0
OUT = Path("output")

# --- camera (carrellata) -------------------------------------------------------
MM = 28.0
FPX = (H / 2) * MM / 18.0                    # focale in pixel (fov verticale = 2 atan(18/mm))
EYE_Y, CAM_Z, PITCH = 0.9, 135.0, math.radians(12.0)
DIST = 6.5                                   # distanza del lupo dalla camera (m)
V, T_DEC, T_STOP = 0.9, 1.8, 2.4             # velocità (m/s), inizio frenata, arresto
X0 = -3.0
SX = 176                                     # x del lupo sullo schermo (centro)
K = 1.7                                      # grandezza del lupo (ridisegnato, non ingrandito)


def cam_x(t):
    if t < T_DEC:
        return X0 + V * t
    tau = min(t, T_STOP) - T_DEC
    dd = T_STOP - T_DEC
    return X0 + V * T_DEC + V * (tau - tau * tau / (2 * dd))


def ground_y(d):
    """Riga dello schermo del punto a terra a distanza d davanti alla camera."""
    zc = -EYE_Y * math.sin(PITCH) + d * math.cos(PITCH)
    yc = -EYE_Y * math.cos(PITCH) - d * math.sin(PITCH)
    return H / 2 - FPX * yc / zc, zc


GY, ZC = ground_y(DIST)
GY = int(round(GY))
PX_PER_M = FPX / ZC                          # scorrimento del terreno sotto i piedi
D_TOTAL = (cam_x(T_STOP) - X0) * PX_PER_M
HALF = D_TOTAL / round(D_TOTAL / (19.0 * K))  # mezzo passo (px schermo): l'arresto cade a piedi divaricati

# --- parlato ----------------------------------------------------------------------
SYL = [(2.95, 0.14), (3.12, 0.22), (3.55, 0.13), (3.70, 0.15), (3.90, 0.10), (4.04, 0.13), (4.20, 0.26)]
WORDS2 = [("Welcome", 3.55), ("to", 3.90), ("*Rome!*", 4.04)]


def mouth(t):
    v = 0.0
    for t0, d in SYL:
        if t0 <= t < t0 + d:
            v = max(v, math.sin(math.pi * (t - t0) / d) ** 0.7)
    return v


def ramp01(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def pose(t):
    """(vista, posa) del lupo al tempo t."""
    if t < T_STOP:
        s = (cam_x(t) - X0) * PX_PER_M / HALF
        i, u = int(s), s - int(s)
        h = HALF / K                                     # in unità dello sprite
        front = h / 2 - u * h
        back = -h / 2 + u * h
        lift = 5 * math.sin(math.pi * u)
        fa, la, fb, lb = (front, 0.0, back, lift) if i % 2 == 0 else (back, lift, front, 0.0)
        k = 0.5 / (h / 2)
        return "side", {"feet": (fa, fb), "lift": (la, lb), "bob": -1.5 * math.sin(math.pi * u),
                        "arms": (-k * fa, -k * fb), "tail": 0.15 * math.sin(math.pi * s)}
    spread = {"feet": (HALF / K / 2, -HALF / K / 2)}
    if t < 2.55:                                         # anticipo: si accuccia
        return "side", dict(spread, crouch=3 * ramp01(t, T_STOP, 2.55))
    if t < 2.80:                                         # salto e giravolta
        u = (t - 2.55) / 0.25
        hop = 11 * 4 * u * (1 - u)
        if u < 0.45:
            return "side", dict(spread, hop=hop, crouch=-1, arms=(0.6, -0.6))
        return "front", {"hop": hop, "crouch": -1, "arms": (0.5, -0.5), "tail": 0.4}
    p = {"crouch": 3 * (1 - ramp01(t, 2.80, 2.95)), "mouth": mouth(t), "tail": 0.35 * math.sin(t * 2 * math.pi * 2)}
    if t >= 3.0:
        p["wave"] = ramp01(t, 3.0, 3.15)
        p["wave_ph"] = (t - 3.0) * 2.2
    if 3.0 <= t < 3.12:
        p["ear"] = 3
    if 3.35 <= t < 3.45:
        p["blink"] = 1.0
    if t >= 4.55:
        p["wink"] = 1.0 if t < 4.85 else 0.0
        p["brows"] = 1.0
    if 2.9 <= t < 4.5:
        p["brows"] = 0.6
    return "front", p


# --- grafica ------------------------------------------------------------------------
def title(fr, t):
    p = ramp01(t, 0.25, 0.55)
    if p <= 0:
        return
    off = int((1 - D.ease_out(p)) * -200)
    x, y = 14 + off, 40
    D.rect(fr, x - 1, y - 1, x + 129, y + 37, D.INK)
    D.rect(fr, x, y, x + 128, y + 36, D.PLUM)
    D.rect(fr, x, y, x + 3, y + 36, D.GOLD)
    D.text(fr, x + 11, y + 5, "COLOSSEUM", D.GOLD, "sans", 2)
    D.text(fr, x + 11, y + 25, "Roma, Italia", D.CREAM, "sans", shadow=False)


def bubble(fr, t, top):
    if t < 2.92:
        return
    bw, bh = 196, 50
    x0, y0 = SX - bw // 2 + 6, top - bh - 12
    pop = min(1.0, (t - 2.92) / 0.12)
    if pop < 1:                                            # entra "a molla": bordo più piccolo
        k = D.ease_out_back(pop)
        bw2, bh2 = int(bw * k), int(bh * k)
        x0 += (bw - bw2) // 2
        y0 += (bh - bh2) // 2
        bw, bh = max(bw2, 4), max(bh2, 4)
    m = D.rrect_mask(bw, bh, 6)
    D.blit(fr, D.dilate(m, 1), x0 - 1, y0 - 1, D.INK)
    D.blit(fr, m, x0, y0, D.CREAM)
    # codina verso la bocca
    tx = SX - 4
    for k in range(10):
        D.rect(fr, tx - 5 + k // 2 - 1, y0 + bh - 1 + k, tx + 1 - k // 2 + 1, y0 + bh + k, D.INK)
        D.rect(fr, tx - 5 + k // 2, y0 + bh - 1 + k, tx + 1 - k // 2, y0 + bh + k - (1 if k == 9 else 0), D.CREAM)
    if pop < 1:
        return
    n1 = 3 if t < 3.12 else 5                               # "CIA" poi "CIAO!"
    D.text(fr, x0 + bw // 2, y0 + 5, "CIAO!"[:n1], D.RED, "sans", 2, align="center", outline=None, shadow=False)
    words = [w for w, t0 in WORDS2 if t >= t0]
    if words:
        full = D.tokens(" ".join(w for w, _ in WORDS2))
        shown = D.tokens(" ".join(words))
        lw = D.line_width(full, "sans", 2)
        D.rich_line(fr, x0 + bw // 2 - lw // 2, y0 + 27, shown, D.BROWN_D, D.RED, "sans", 2, outline=None, shadow=False)


# --- audio --------------------------------------------------------------------------
def cues():
    cs = [(0.25, "whoosh")]
    s_prev = 0
    for i in range(int(T_STOP * FPS) + 1):
        t = i / FPS
        s = int((cam_x(t) - X0) * PX_PER_M / HALF)
        if s != s_prev:
            cs.append((t, "step"))
            s_prev = s
    cs += [(2.55, "hop"), (2.80, "step"), (2.92, "bubble")]
    cs += [(t0, "voice") for t0, _ in SYL]
    cs += [(4.55, "pop")]
    return cs


def model_sheet(path):
    poses = [("side", {"feet": (HALF / K / 2, -HALF / K / 2)}), ("side", {"lift": (0, 5), "bob": -1.5, "arms": (0.4, -0.4)}),
             ("front", {}), ("front", {"mouth": 1.0, "brows": 1}), ("front", {"wave": 1, "wave_ph": 0.25, "mouth": 0.5}),
             ("front", {"wink": 1, "brows": 1, "wave": 1, "wave_ph": 0.75})]
    bg = np.array([0xf2, 0xe0, 0xc0], np.uint8)
    tiles = []
    for v, p in poses:
        rgb, a = wolf.sprite(v, p, 2)
        tile = np.empty_like(rgb)
        tile[:] = bg
        tile[a] = rgb[a]
        tiles.append(np.pad(tile, ((4, 4), (4, 4), (0, 0)), constant_values=0xf2))
    img = np.concatenate(tiles, 1)
    Image.fromarray(img).resize((img.shape[1] * 3, img.shape[0] * 3), Image.NEAREST).save(path)


def main():
    OUT.mkdir(exist_ok=True)
    model_sheet(OUT / "lupo_scheda.png")
    n = int(DUR * FPS)
    times = [i / FPS for i in range(n)]
    keys = []
    for t in times:
        x = cam_x(t)
        keys.append({"t": t, "eye": [x, EYE_Y, CAM_Z],
                     "target": [x, EYE_Y + 100 * math.tan(PITCH), CAM_Z - 100], "mm": MM})
    spec = {"place": "colosseo", "camera": keys, "hand": 0.0, "camLinear": True, "width": W, "height": H}
    wav = OUT / "lupo_demo.wav"
    _, peak = synth.mix_safe(DUR, cues(), wav)
    t0 = time.time()
    out = VideoWriter(OUT / "lupo_demo.mp4", FPS, wav, DUR, size=(W, H), scale=3)
    sheet = []
    for i, bg in enumerate(stabilized(frames(spec, times))):
        t = i / FPS
        fr = bg.copy()
        view, p = pose(t)
        rgb, a = wolf.sprite(view, p, K)
        hop = p.get("hop", 0.0)
        wolf.shadow(fr, SX + 8, GY - 1, int((22 - hop * 0.6) * K), 6)
        x, y = SX - int(round(wolf.CX * K)), GY - int(round(wolf.BASE * K))
        wolf.composite(fr, rgb, a, x, y)
        title(fr, t)
        bubble(fr, t, y + int(20 * K))
        D.text(fr, 8, H - 20, "@8bititaly", D.CREAM, "sans")
        out.write(fr)
        if i == 0:
            Image.fromarray(fr).resize((W * 3, H * 3), Image.NEAREST).save(OUT / "lupo_demo_frame0.png")
        if i % 15 == 0 or i == n - 1:
            sheet.append((t, fr))
    out.close()
    wav.unlink(missing_ok=True)
    contact_sheet(sheet, OUT / "lupo_demo_contact.png", cols=6, title="lupo_demo")
    info = probe(OUT / "lupo_demo.mp4")
    print(f"terreno y={GY}, {PX_PER_M:.1f} px/m, mezzo passo {HALF:.1f} px, picco audio {peak:.1f} dBFS")
    print(f"lupo_demo: {time.time() - t0:.1f}s di calcolo, {info}")


if __name__ == "__main__":
    main()
