"""Prova animata di Santa Lucia chibi (8 s, 120 BPM): arrivo dal cielo, potere, furba, candele.

python3 -m tools.lucia_prova  ->  output/personaggi/santa_lucia_prova.mp4 (+ _contact.png, _frame.png)
Lo sprite (48x40) e' ingrandito 3x dentro la griglia nativa 270x480 (pixel interi, nearest).
"""
from __future__ import annotations

import math

import numpy as np

from characters import chibi as C
from engine.contact import contact_sheet
from engine.px import BAYER4, hx
from engine.video import FPS, NATIVE_H, NATIVE_W, VideoWriter, probe

K = 3                       # ingrandimento dello sprite
BEAT = 0.5                  # 120 BPM
DUR = 8.0
GROUND = 352                # y dei piedi (fuori dal 20% in basso)
CXS = NATIVE_W // 2

rng = np.random.default_rng(13)
STARS = [(int(rng.integers(0, NATIVE_W)), int(rng.integers(72, 300)), int(rng.integers(0, 4))) for _ in range(70)]
YY, XX = np.mgrid[0:NATIVE_H, 0:NATIVE_W]
BAY = BAYER4[YY % 4, XX % 4]


def sky():
    top, bot = hx("#0b1030"), hx("#2a3a78")
    t = np.clip(YY / 360.0, 0, 1)
    q = np.floor(t * 6 + BAY) / 6          # 6 bande con retino
    img = (top * (1 - q[..., None]) + bot * q[..., None]).astype(np.uint8)
    # neve a terra
    snow = YY >= GROUND - 6
    img[snow] = hx("#c8d4f0")
    img[snow & (YY >= GROUND + 30) & (BAY > 0.5)] = hx("#9aa8d8")
    img[YY == GROUND - 6] = hx("#ffffff")
    return img


SKY = sky()


def glow(frame, cx, cy, r, strength, color="#ffd860"):
    """Alone a gradini con retino (niente sfumature morbide)."""
    if strength <= 0:
        return
    d = np.hypot(XX - cx, (YY - cy) * 1.1) / r
    a = np.clip(1 - d, 0, 1) * strength
    lvl = np.floor(a * 3 + BAY * 0.999) / 3
    m = lvl > 0
    col = hx(color).astype(np.float32)
    frame[m] = (frame[m] * (1 - 0.45 * lvl[m, None]) + col * 0.45 * lvl[m, None]).astype(np.uint8)


def blit_sprite(frame, img, a, x0, y0):
    big = np.repeat(np.repeat(img, K, 0), K, 1)
    ba = np.repeat(np.repeat(a, K, 0), K, 1)
    h, w = ba.shape
    xs, ys = max(0, -x0), max(0, -y0)
    xe, ye = min(w, NATIVE_W - x0), min(h, NATIVE_H - y0)
    if xe <= xs or ye <= ys:
        return
    reg = frame[y0 + ys:y0 + ye, x0 + xs:x0 + xe]
    m = ba[ys:ye, xs:xe]
    reg[m] = big[ys:ye, xs:xe][m]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def frame_at(t):
    f = SKY.copy()
    for sx, sy, ph in STARS:
        if (int(t * 4) + ph) % 4:
            f[sy, sx] = hx("#ffffff") if ph else hx("#ffd860")
    seg = min(int(t // 2), 3)
    ts = t - seg * 2
    pose_name = ["arrivo", "potere", "furba", "candele"][seg]
    pose = dict(C.POSE_LUCIA[pose_name])

    # fluttuazione: 1 pixel dello sprite su e giu' a tempo (pose tenute 2 fotogrammi)
    tq = math.floor(t * FPS / 2) * 2 / FPS
    bob = -K if (tq / BEAT) % 2 < 1 else 0
    y_off = 0
    if seg == 0:                                    # arrivo: scende dal cielo in 1,5 s
        y_off = -int(round((1 - ease(ts / 1.5)) * 260 / K)) * K
    shake = 0
    if seg == 1 and 0.3 < ts < 1.2:                 # potere: "non mi sposti" (trema il mondo, non lei)
        shake = K if int(ts * 15) % 2 else -K
    blink = (int(t * FPS) % 60) in (40, 41) and pose_name != "potere"

    # candele: fiamme che tremolano (scambio dei due colori della fiamma)
    char = C.SANTA_LUCIA
    if pose_name == "candele" and int(t * 10) % 2:
        char = dict(char, pal=dict(char["pal"], f="#e8501c", F="#ffb020"))

    img, a = C.compose(char, pose, blink=blink)
    x0 = CXS - C.W * K // 2
    y0 = GROUND - 37 * K + y_off + bob
    if seg == 1 and shake:
        f = np.roll(f, shake, axis=1)

    # alone
    gs = 0.6 + 0.15 * math.sin(t * math.pi * 2 / BEAT / 2)
    if seg == 1:
        gs = 1.0 if ts > 0.3 else 0.6
    glow(f, CXS, y0 + 16 * K, 120 if seg == 1 else 85, gs)

    # ombra a terra (si stringe quando sale)
    sw = 22 if bob == 0 else 20
    if seg > 0 or ts > 1.2:
        f[GROUND + 1:GROUND + 4, CXS - sw * K // 2:CXS + sw * K // 2] = hx("#8a98c8")

    blit_sprite(f, img, a, x0, y0)

    # anelli d'urto (potere)
    if seg == 1:
        for k in range(2):
            rr = (ts - 0.3 - k * 0.35) * 220
            if 0 < rr < 200:
                d = np.hypot(XX - CXS, YY - (y0 + 16 * K))
                ring = (np.abs(d - rr) < 2) & (BAY > rr / 220)
                f[ring] = hx("#fff2a0")

    # cenere (furba): nuvola che parte dalla mano e vola verso chi guarda
    if seg == 2 and ts > 0.4:
        hxp, hyp = C.HAND["lancio"]
        hx0, hy0 = x0 + hxp * K, y0 + hyp * K + bob
        pr = np.random.default_rng(7)
        for _ in range(40):
            ang = pr.uniform(-1.4, 0.3)
            sp = pr.uniform(40, 140)
            life = ts - 0.4 - pr.uniform(0, 0.3)
            if life <= 0:
                continue
            px = int(hx0 + math.cos(ang) * sp * life * 1.6)
            py = int(hy0 + math.sin(ang) * sp * life + 60 * life * life)
            s = 2 + int(life * 6)
            col = hx("#8a8a98") if pr.random() < 0.5 else hx("#c8c8d4")
            f[max(0, py):max(0, py + s), max(0, px):max(0, px + s)] = col
    return f


def main(out="output/personaggi/santa_lucia_prova.mp4"):
    n = int(DUR * FPS)
    vw = VideoWriter(out, duration=DUR)
    keys = []
    for i in range(n):
        t = i / FPS
        fr = frame_at(t)
        vw.write(fr)
        if i % 12 == 6:
            keys.append((t, fr))
    vw.close()
    contact_sheet(keys, out.replace(".mp4", "_contact.png"), cols=5, title="Santa Lucia chibi - prova")
    from PIL import Image
    Image.fromarray(np.repeat(np.repeat(frame_at(1.8), 4, 0), 4, 1)).save(out.replace(".mp4", "_frame.png"))
    print(probe(out))


if __name__ == "__main__":
    main()
