"""Santa Lucia: prova animata di Venezia con lo switch 2D -> 3D (6 s, 30 fps).

python3 -m tools.santa_lucia_venezia_anim  ->  output/santa_lucia/prova_venezia.mp4 (+ _contact.png, _frame.png)

Regia (reference/switch_2d_3d.md):
  0,00-3,00  vista "2D": camera di lato sul canale (focale lunga) che segue Lucia; lei cammina di profilo.
             Cartello 9. La gondola col gondoliere scivola sul canale.
  3,00-3,35  INNESCO: si ferma, si gira verso di noi (profilo -> davanti).
  3,35-3,70  SWITCH (0,35 s): la camera gira attorno a lei (pitch 3 -> 14, yaw 0 -> -30, mm 90 -> 36).
             Il cartello 9 si sfalda a dither, il contatore corre da 1204 a 1861.
  3,70-6,00  TENUTA EROE: deriva lenta dell'orbita, braccio alzato verso la stazione, scintille, cartello 10.
Lucia: sprite chibi 2x (circa il 17% della larghezza) disegnato sopra il mondo 3D nel punto anchors()["piedi"].
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image

from characters import chibi as C
from engine import web3d
from engine.audio import synth
from engine.contact import contact_sheet
from engine.gfx import components as G
from engine.gfx import draw as D
from engine.px import BAYER4
from engine.video import VideoWriter, probe

W, H, K, FPS, DUR = 360, 640, 2, 30, 6.0
T_STOP, T_TURN, T_SW0, T_SW1 = 3.0, 3.15, 3.35, 3.70
X0, X1 = -24.0, -12.0
CAM_2D = dict(dist=75, pitch=3, yaw=0, mm=90)
SPEC = {
    "place": "venezia", "width": W, "height": H,
    "camera": [
        dict(t=0.0, target=[X0 + 4, 8.5, 0], **CAM_2D),
        dict(t=1.5, target=[(X0 + X1) / 2 + 4, 8.5, 0], **CAM_2D),
        dict(t=T_STOP, target=[X1 + 2.5, 8.5, 0], **CAM_2D),
        dict(t=T_SW0, target=[X1 + 2.5, 8.5, 0], **CAM_2D),
        dict(t=T_SW1, target=[X1, 6.5, 0], dist=30, pitch=14, yaw=-30, mm=36),
        dict(t=DUR, target=[X1, 6.5, 0], dist=30, pitch=11, yaw=-21, mm=36),
    ],
    "lucia": [{"t": 0.0, "x": X0}, {"t": T_STOP, "x": X1}],
}
FEET_ROW = 37
CARD9 = "...finisce a Costantinopoli, e nel 1204 i *Veneziani* lo *rubano*."
CARD10 = "Per questo la stazione di Venezia si chiama *Santa Lucia*."
BAY = None


def bayer(h, w):
    yy, xx = np.mgrid[0:h, 0:w]
    return BAYER4[yy % 4, xx % 4]


def lucia_sprite(t, i):
    if t < T_STOP:
        step = (i // 4) % 4                        # ogni posa della camminata tenuta 4 fotogrammi
        return C.compose_side(C.SANTA_LUCIA, step=step)
    if t < T_TURN:
        return C.compose_side(C.SANTA_LUCIA, step=1, bob=False)
    if t < T_SW0:
        return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "fianco"), faccia="calma"))
    blink = 4.6 <= t < 4.67
    return C.compose(C.SANTA_LUCIA, dict(braccia=("fianco", "lancio"), faccia="calma"), blink=blink)


def put_sprite(fr, img, a, fx, fy):
    big = np.repeat(np.repeat(img, K, 0), K, 1)
    ba = np.repeat(np.repeat(a, K, 0), K, 1)
    x0, y0 = int(round(fx)) - C.W * K // 2, int(round(fy)) - FEET_ROW * K
    reg = fr[y0:y0 + ba.shape[0], x0:x0 + ba.shape[1]]
    m = ba[:reg.shape[0], :reg.shape[1]]
    reg[m] = big[:reg.shape[0], :reg.shape[1]][m]
    return x0, y0


def card(f, s, vis, y=522):
    """Cartello di testo (fino a 3 righe a 2x). vis 0..1: comparsa/uscita a dither Bayer."""
    if vis <= 0:
        return
    layer = f.copy()
    words = D.tokens(s)
    lines = D.wrap_tokens(words, W - 40, "sans", 2)
    lh = 20
    bw = max(D.line_width(l, "sans", 2) for l in lines) + 16
    bh = len(lines) * lh + 8
    x0 = (W - bw) // 2
    D.rect(layer, x0 + 2, y + 3, x0 + bw + 2, y + bh + 3, D.PLUM_D)
    D.rect(layer, x0 - 1, y - 1, x0 + bw + 1, y + bh + 1, D.INK)
    D.rect(layer, x0, y, x0 + bw, y + bh, D.PLUM)
    D.rect(layer, x0 + 1, y + 1, x0 + bw - 1, y + 2, D.hx("#6a2448"))
    for i, ln in enumerate(lines):
        lw = D.line_width(ln, "sans", 2)
        D.rich_line(layer, W // 2 - lw // 2, y + 6 + i * lh, ln, D.CREAM, D.GOLD, "sans", 2, shadow=False)
    m = BAY < vis
    f[m] = layer[m]


def sparkles(fr, t, cx, cy, t0=T_SW1, t1=5.8, spread=60):
    if not t0 <= t < t1:
        return
    rng = np.random.default_rng(7)
    n = 14
    ang = rng.uniform(0, 2 * math.pi, n)
    rad = rng.uniform(0.5, 1.0, n) * spread
    born = rng.uniform(0, 0.85, n) * (t1 - t0)
    for k in range(n):
        age = t - t0 - born[k]
        if not 0 <= age < 0.32:
            continue
        size = [1, 2, 3, 2, 1][min(4, int(age / 0.065))]
        x = int(cx + math.cos(ang[k]) * rad[k])
        y = int(cy + math.sin(ang[k]) * rad[k] * 0.8)
        col = D.WHITE if k % 3 else D.GOLD_L
        for d in range(-size, size + 1):
            D.rect(fr, x + d, y, x + d + 1, y + 1, col)
            D.rect(fr, x, y + d, x + 1, y + d + 1, col)


def year(t):
    if t < T_SW0:
        return "1204"
    u = min(1.0, (t - T_SW0) / (T_SW1 - T_SW0))
    return f"{int(round(1204 + (1861 - 1204) * u)):04d}"


def ramp(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def overlay(fr, t, i, feet):
    img, a = lucia_sprite(t, i)
    x0, y0 = put_sprite(fr, img, a, *feet)
    sparkles(fr, t, feet[0], feet[1] - 40)
    G.W, G.H = W, H
    G.hud(fr, "SANTA LUCIA", D.GOLD, 0.6 + 0.1 * t / DUR, year(t))
    G.banner(fr, "VENEZIA", 40, 1.0)
    card(fr, CARD9, ramp(t, 0.0, 0.2) * (1 - ramp(t, T_SW0, T_SW0 + 0.2)))
    card(fr, CARD10, ramp(t, T_SW1 - 0.05, T_SW1 + 0.15))
    G.signature(fr)
    G.W, G.H = 270, 480


def main(out="output/santa_lucia/prova_venezia.mp4"):
    global BAY
    BAY = bayer(H, W)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    n = int(DUR * FPS)
    times = [i / FPS for i in range(n)]
    anch = web3d.anchors(SPEC, times)
    wav = Path(out).with_suffix(".wav")
    cues = [(T_TURN, "pop"), (T_SW0 - 0.02, "whoosh"), (T_SW1, "burst"), (4.3, "burst"), (5.0, "burst")]
    synth.mix_safe(DUR, cues, wav)
    vw = VideoWriter(out, FPS, wav, DUR, size=(W, H), scale=3)
    keys = []
    # stabilizzatore (A->B->A) solo dove la camera è lenta: non durante lo switch
    from engine.stabilize import Deflicker
    st = Deflicker()
    outs = []

    def emit(fr):
        i = len(outs)
        outs.append(1)
        fr = fr.copy()
        t = times[i]
        overlay(fr, t, i, anch[i]["piedi"][:2])
        vw.write(fr)
        if i % 9 == 0:
            keys.append((t, fr))
        if i == int(4.5 * FPS):
            Image.fromarray(np.repeat(np.repeat(fr, 3, 0), 3, 1)).save(out.replace(".mp4", "_frame.png"))

    for i, fr in enumerate(web3d.frames(SPEC, times)):
        t = times[i]
        o = st.push(fr, None, not (T_SW0 - 0.05 <= t <= T_SW1 + 0.1))
        if o is not None:
            emit(o)
    emit(st.flush())
    print("pixel stabilizzati:", st.fixed)
    vw.close()
    wav.unlink(missing_ok=True)
    contact_sheet(keys, out.replace(".mp4", "_contact.png"), cols=5, title="Santa Lucia - Venezia, switch 2D->3D")
    print(probe(out))


if __name__ == "__main__":
    main()
