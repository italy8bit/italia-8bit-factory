"""KIT DI MONTAGGIO del Lupo base v2: ogni pezzo disegnato da solo, COMPLETO (anche la parte che di solito
resta nascosta), su sfondo trasparente, con il punto di rotazione (perno) segnato.
Serve per programmi esterni (Spine, DragonBones, After Effects) o come guida per un modellatore 3D.
Uso: python3 -m characters.lupo_kit
 -> output/lupo_base/03_kit_montaggio.png (foglio) + output/lupo_base/kit/*.png (pezzi, 4x) + kit/perni.json"""
from __future__ import annotations

import json
import os

import numpy as np
from PIL import Image

from characters.base import lupo_base_v2 as B
from engine.gfx import draw as D

OUT = "output/lupo_base"
K = 1.2
X, G = 80, 250                    # il lupo "virtuale" sta qui: i pezzi restano nella posizione del corpo
P = B.palette("notte", eyes="verde")


def _new():
    return B.Fig(160, 270, P)


def _noear(fn):
    """Disegna con le orecchie spente (testa senza orecchie)."""
    old = B.ear
    B.ear = lambda *a, **kw: None
    try:
        fn()
    finally:
        B.ear = old


def part_torso(F):
    m = B.oval(F, X, G - 62 * K, 19 * K, 20 * K) | B.oval(F, X, G - 46 * K, 23 * K, 17.5 * K)
    m |= B.oval(F, X, G - 75 * K, 20 * K, 8.5 * K) | B.oval(F, X, G - 34 * K, 18 * K, 7 * K)   # bacino (sotto le cosce)
    m = B._blur(B._blur(m.astype(np.float32), 3 * K), 3 * K) > 0.44
    cream = (B.oval(F, X, G - 48 * K, 16 * K, 20 * K) | B.oval(F, X, G - 70 * K, 12 * K, 7 * K)) & m
    B.layer(F, m, [(None, "fur"), (cream, "cream")], blur=8 * K)
    return (X, G - 46 * K)


def part_torso_back(F):
    m = B.oval(F, X, G - 62 * K, 19 * K, 20 * K) | B.oval(F, X, G - 46 * K, 23 * K, 17.5 * K)
    m |= B.oval(F, X, G - 75 * K, 20 * K, 8.5 * K) | B.oval(F, X, G - 34 * K, 18 * K, 7 * K)
    m = B._blur(B._blur(m.astype(np.float32), 3 * K), 3 * K) > 0.44
    B.layer(F, m, [(None, "fur")], blur=8 * K)
    return (X, G - 46 * K)


def part_head(F, expr="sicuro", back=False):
    hy = G + B.HEAD_Y * K
    _noear(lambda: B.head(F, X, hy, K * B.HS, B.EXPR[expr], back=back))
    return (X, G + (B.NECK_Y - 2) * K)                       # perno = collo


def part_ear(F, s, back=False):
    k = K * B.HS
    hy = G + B.HEAD_Y * K
    B.ear(F, X + s * 14.5 * k, hy - 13 * k, k, s, 4, back=back)
    return (X + s * 14.5 * k, hy - 13 * k)


def part_bandana(F, back=False):
    B.bandana_front(F, X, G + (B.NECK_Y + 2) * K, K, back=back)
    return (X, G + (B.NECK_Y + 2) * K)


def _arm(s=1):
    return B.arm_chain(X, G, K, s, 0, 0)


def part_upper_arm(F):
    S, E, W, _ = _arm()
    B.layer(F, B.tube(F, [S, E], [8.2 * K, 6.8 * K])[0], [(None, "fur")], blur=6 * K)
    return S


def part_forearm(F):
    S, E, W, _ = _arm()
    B.layer(F, B.tube(F, [E, W], [6.8 * K, 5.6 * K])[0], [(None, "fur")], blur=6 * K)
    return E


def part_paw(F, palm=True):
    S, E, W, hang = _arm()
    hm, lines, _ = B.hand(F, W[0], W[1], hang, K, "mitt", 1)
    mats = [(None, "fur")]
    if palm:
        mats.append((B.paw_pads(F, W, hang, K) & hm, "cream", -0.28))
    B.layer(F, hm, mats, blur=6 * K)
    if not palm:
        for ln in lines:
            B.line(F, ln, max(1, 0.9 * K), F.P["fur"][0])
    return W


def part_thigh(F):
    s = 1
    B.layer(F, B.tube(F, [(X + s * 10 * K, G - 38 * K), (X + s * 12 * K, G - 21 * K)], [10.5 * K, 9 * K])[0],
            [(None, "fur")], blur=6 * K)
    return (X + s * 10 * K, G - 38 * K)


def part_shin(F):
    s = 1
    B.layer(F, B.tube(F, [(X + s * 12 * K, G - 21 * K), (X + s * 12 * K, G - 8 * K)], [9 * K, 7.6 * K])[0],
            [(None, "fur")], blur=6 * K)
    return (X + s * 12 * K, G - 21 * K)


def part_foot(F):
    ax = X + 12 * K
    f = B.oval(F, ax + 1 * K, G - 5 * K, 11 * K, 5.8 * K) & (F.Y < G)
    B.layer(F, f, [(None, "fur")], blur=4 * K)
    for d in (-4, 0, 4):
        B.line(F, [(ax + 1 * K + d * K, G - 4.5 * K), (ax + 1 * K + d * K, G - 1.2 * K)], max(1, 0.9 * K))
    return (ax, G - 8 * K)


def part_tail(F):
    tp = [(X + u * K, G + v * K) for u, v in B.TPOSE["tail"]]
    B.tail(F, tp, K)
    return tp[0]                                            # attaccatura (dentro il bacino)


PARTS = [  # (file, etichetta, funzione)
    ("testa", "TESTA", lambda F: part_head(F)),
    ("testa_dietro", "TESTA DIETRO", lambda F: part_head(F, back=True)),
    ("orecchio_dx", "ORECCHIO DX", lambda F: part_ear(F, -1)),
    ("orecchio_sx", "ORECCHIO SX", lambda F: part_ear(F, 1)),
    ("orecchio_dietro", "ORECCHIO RETRO", lambda F: part_ear(F, 1, back=True)),
    ("foulard", "FOULARD", lambda F: part_bandana(F)),
    ("nodo_foulard", "NODO DIETRO", lambda F: part_bandana(F, back=True)),
    ("busto", "BUSTO E PANCIA", part_torso),
    ("busto_dietro", "BUSTO DIETRO", part_torso_back),
    ("braccio", "BRACCIO", part_upper_arm),
    ("avambraccio", "AVAMBRACCIO", part_forearm),
    ("zampa_palmo", "ZAMPA PALMO", lambda F: part_paw(F, True)),
    ("zampa_dorso", "ZAMPA DORSO", lambda F: part_paw(F, False)),
    ("coscia", "COSCIA", part_thigh),
    ("stinco", "STINCO", part_shin),
    ("piede", "PIEDE", part_foot),
    ("coda", "CODA", part_tail),
]
FACES = ["sicuro", "risata", "occhiolino", "sorpreso", "arrabbiato", "preoccupato"]


def render(fn):
    """Disegna un pezzo da solo: ritaglio RGBA + perno relativo al ritaglio."""
    F = _new()
    pv = fn(F)
    ys, xs = np.nonzero(F.alpha)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    rgba[..., :3] = F.rgb[y0:y1, x0:x1]
    rgba[..., 3] = F.alpha[y0:y1, x0:x1] * 255
    return rgba, (round(float(pv[0] - x0), 1), round(float(pv[1] - y0), 1))


def _tw(lab):
    return D.text(np.zeros((12, 400, 3), np.uint8), 0, 0, lab, (0, 0, 0), outline=None, shadow=False)


def _w(it):
    return max(it[2].shape[1], _tw(it[1]) + 2)


def main():
    os.makedirs(f"{OUT}/kit", exist_ok=True)
    items = [(f, lab, *render(fn)) for f, lab, fn in PARTS]
    items += [(f"faccia_{e}", e.upper(), *render(lambda F, e=e: part_head(F, e))) for e in FACES]
    pivots = {}
    for f, lab, rgba, pv in items:
        Image.fromarray(rgba, "RGBA").resize((rgba.shape[1] * 4, rgba.shape[0] * 4), Image.NEAREST) \
            .save(f"{OUT}/kit/{f}.png")
        pivots[f] = {"perno_px": [pv[0] * 4, pv[1] * 4], "dimensione_px": [int(rgba.shape[1]) * 4, int(rgba.shape[0]) * 4]}
    with open(f"{OUT}/kit/perni.json", "w") as fh:
        json.dump(pivots, fh, indent=1)
    # foglio: righe di pezzi, etichetta sotto, perno = crocetta rossa
    W, pad = 480, 8
    rows, row, wsum = [], [], pad
    for it in items:
        w = _w(it) + pad
        if row and (wsum + w > W or it[0] == "busto" or it[0] == "braccio" or it[0] == "faccia_sicuro"):
            rows.append(row)
            row, wsum = [], pad
        row.append(it)
        wsum += w
    rows.append(row)
    H = 26 + sum(max(i[2].shape[0] for i in r) + 18 for r in rows)
    rgb = np.zeros((H, W, 3), np.uint8)
    rgb[:] = B.hx(B.BG)
    D.text(rgb, 6, 4, "LUPO BASE v2 - KIT DI MONTAGGIO", (40, 32, 28), font="serif", outline=None, shadow=False)
    D.text(rgb, 474, 8, "CROCE ROSSA: PERNO", (150, 40, 30), outline=None, shadow=False, align="right")
    y = 26
    for r in rows:
        rh = max(i[2].shape[0] for i in r)
        x = pad
        for f, lab, rgba, pv in r:
            w = _w((f, lab, rgba, pv))
            ox, oy = x + (w - rgba.shape[1]) // 2, y + rh - rgba.shape[0]
            a = rgba[..., 3] > 0
            reg = rgb[oy:oy + rgba.shape[0], ox:ox + rgba.shape[1]]
            reg[a] = rgba[..., :3][a]
            px, py = int(ox + pv[0]), int(oy + pv[1])
            for d in range(-2, 3):
                for qx, qy in ((px + d, py), (px, py + d)):
                    if 0 <= qx < W and 0 <= qy < H:
                        rgb[qy, qx] = (220, 40, 30)
            tw = _tw(lab)
            D.text(rgb, x + w // 2 - tw // 2, y + rh + 4, lab, (60, 50, 44), outline=None, shadow=False)
            x += w + pad
        y += rh + 18
    path = f"{OUT}/03_kit_montaggio.png"
    Image.fromarray(rgb).resize((W * 4, H * 4), Image.NEAREST).save(path)
    print(" ", path, f"+ {len(items)} pezzi in {OUT}/kit/")


if __name__ == "__main__":
    main()
