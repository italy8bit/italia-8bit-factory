"""FASE 3: primo movimento "fermo ma vivo" del Lupo base v2 (loop perfetto di 2 s, 60 fotogrammi).
Respiro (testa, braccia e foulard salgono di pixel interi), coda che oscilla attorno all'attaccatura,
battito di ciglia, orecchie che si muovono appena. Ogni fotogramma è RIDISEGNATO (niente bitmap spostate).
Uso: python3 -m characters.lupo_idle -> output/lupo_base/04_idle.mp4 (3 giri) + 04_idle_contact.png"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image

from characters import lupo_pose as LP
from characters.base import lupo_base_v2 as B
from engine.video import VideoWriter

N = 60                       # fotogrammi del loop (2 s a 30 fps)
W, H = 180, 320              # nativo, 6x -> 1080x1920
X, G, K = 108, 300, 1.3
ARMS = LP.arms_from(LP.POSES["braccia giu"])
P = B.palette("notte", eyes="verde")


def state(i):
    """Valori dell'animazione al fotogramma i (periodici su N)."""
    ph = 2 * math.pi * i / N
    breath = round(1 - math.cos(ph))                 # 0..2 px: inspiro a metà loop
    tail = 7 * math.sin(2 * ph)                       # 2 oscillazioni per loop
    blink = 40 <= i <= 42                             # occhi chiusi per 3 fotogrammi
    ears = 4 + (6 if 44 <= i <= 47 else 0)            # piccolo scatto delle orecchie dopo il battito
    return breath, tail, blink, ears


def frame(i):
    dy, ta, blink, ears = state(i)
    F = B.Fig(W, H, P)
    # coda ruotata attorno all'attaccatura
    pts = [(X + u * K, G + v * K) for u, v in B.TPOSE["tail"]]
    cx, cy = pts[0]
    a = math.radians(ta)
    pts = [(cx + (px - cx) * math.cos(a) - (py - cy) * math.sin(a),
            cy + (px - cx) * math.sin(a) + (py - cy) * math.cos(a)) for px, py in pts]
    B.tail(F, pts, K)
    # corpo (senza braccia né testa), poi la parte alta che "respira"
    B.body_front(F, X, G, K, dict(B.TPOSE, tail=None, arms_front=(-1, 1)), skip_head=True)
    g2 = G - dy
    for s, spec in zip((-1, 1), ARMS):
        B.draw_arm(F, X, g2, K, s, spec)
    e = dict(B.EXPR["sicuro"], ears=ears)
    if blink:
        e["eyes"] = "closed"
    B.head(F, X, g2 + B.HEAD_Y * K, K * B.HS, e)
    B.bandana_front(F, X, g2 + (B.NECK_Y + 2) * K, K)
    return F.rgb


def main():
    frames = [frame(i) for i in range(N)]
    assert np.array_equal(frame(N), frames[0]), "il loop non si chiude"
    vw = VideoWriter("output/lupo_base/04_idle.mp4", size=(W, H), scale=6)
    for _ in range(3):
        for f in frames:
            vw.write(f)
    vw.close()
    # foglio di contatto: 8 fotogrammi
    sel = [0, 8, 15, 23, 30, 41, 45, 53]
    sheet = np.concatenate([frames[j][90:, :] for j in sel], axis=1)
    Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST) \
        .save("output/lupo_base/04_idle_contact.png")
    print("  output/lupo_base/04_idle.mp4 + 04_idle_contact.png")


if __name__ == "__main__":
    main()
