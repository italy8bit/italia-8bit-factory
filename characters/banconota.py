"""BANCONOTA DA 10 EURO STILIZZATA (18/12/2026, video "La freccia", scena 5: "Ti presto dieci euro io!").

Regola: niente grafiche di terzi copiate. Si prende solo l'idea della banconota vera (rosso-arancio, carta chiara a
sinistra, grande cerchio caldo, un arco in mattoni, striscia argentata, stelline gialle): nessuna bandiera, nessuna
firma, nessuna scritta "EURO", nessun disegno BCE. Il "10" è l'unico segno (numero a blocchi disegnato qui):
con numero=False la banconota resta senza.

Disegno in pixel nativi su una griglia fissa 60x32 (la proporzione vera è circa 1,9:1), poi campionato "nearest" alla
dimensione e all'angolo voluti: niente bitmap ingrandite sfocate, i pixel restano netti.

    python3 -m characters.banconota   -> output/la_freccia/05_banconota.png (piatta, con e senza 10, nella zampa)
"""
from __future__ import annotations

import math
import os

import numpy as np
from PIL import Image


GW, GH = 60, 32


def _hx(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)


def griglia(numero: bool = True) -> np.ndarray:
    """La banconota piatta, 60x32 pixel (rgb)."""
    y, x = np.mgrid[0:GH, 0:GW]
    im = np.zeros((GH, GW, 3), np.uint8)
    im[:] = _hx("#f6e2d0")                                         # carta chiara
    # parte destra calda: arancio -> rosso
    u = np.clip((x - 14) / 40.0, 0, 1)
    caldo = (1 - u)[..., None] * _hx("#f2a477") + u[..., None] * _hx("#d8634c")
    im[x >= 14] = caldo[x >= 14].astype(np.uint8)
    # grande cerchio dorato dietro al numero
    d = np.hypot(x - 27, y - 14)
    im[(d < 13) & (x >= 14)] = _hx("#f5b46e")
    im[(d >= 12.2) & (d < 13)] = _hx("#e88a5a")
    # arco in mattoni (generico, non quello della banconota vera): anelli concentrici e apertura chiara
    ax, ay = 44, 26
    r = np.hypot(x - ax, y - ay)
    arco = (r < 8.5) & (y <= ay)
    im[arco] = _hx("#a33a30")
    im[arco & ((r.astype(int) % 3) == 0)] = _hx("#7e2826")
    th = np.arctan2(ay - y, x - ax)                                 # conci: raggi ogni 20 gradi
    im[arco & (r > 4.2) & (np.abs(((th / math.radians(20)) + 0.5) % 1 - 0.5) < 0.12)] = _hx("#7e2826")
    luce = (r < 4.2) & (y <= ay)
    im[luce] = _hx("#f8d68c")
    for px in (ax - 8, ax - 6, ax + 5, ax + 7):                     # pilastri
        im[ay:ay + 4, px:px + 2] = _hx("#8e302a")
    im[ay:ay + 4, ax - 4:ax + 5] = _hx("#f8d68c")
    im[ay + 3:ay + 5, ax - 9:ax + 10] = _hx("#7e2826")
    # striscia argentata a destra
    im[:, 53:56] = _hx("#cfccd6")
    im[(y % 4 == 0) & (x >= 53) & (x < 56)] = _hx("#a9a4b4")
    # stelline gialle
    for sx, sy in ((18, 6), (17, 22), (31, 25), (49, 6), (21, 15)):
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            im[sy + dy, sx + dx] = _hx("#f6d23c")
    # righine fini a sinistra (fondino di sicurezza, senza lettere)
    im[(x < 4) & ((y + x) % 3 == 0)] = _hx("#e3b9a4")
    if numero:
        def dieci(ox, oy, h, colore):
            """"10" a blocchi, disegnato qui (niente font col puntino nello zero)."""
            w0, t = int(h * 0.62), max(2, h // 5)
            m = np.zeros((GH, GW), bool)
            m[oy:oy + h, ox + t:ox + 2 * t] = True                                  # asta dell'1
            m[oy:oy + t, ox:ox + 2 * t] = True                                      # becco
            m[oy + h - t // 2 - 1:oy + h, ox:ox + 3 * t] = True                     # base
            zx = ox + 3 * t + max(1, t // 2)
            cxz, cyz = zx + w0 / 2 - 0.5, oy + h / 2 - 0.5
            e = ((x - cxz) / (w0 / 2)) ** 2 + ((y - cyz) / (h / 2)) ** 2
            ei = ((x - cxz) / (w0 / 2 - t)) ** 2 + ((y - cyz) / (h / 2 - t)) ** 2
            m |= (e <= 1.0) & (ei > 1.0)
            im[m] = _hx(colore)
        dieci(23, 3, 15, "#7a2420")                                                 # grande, in alto
        dieci(5, 20, 9, "#1f7a86")                                                  # piccolo, in basso a sinistra
    # bordo
    im[[0, -1], :] = _hx("#c8705a")
    im[:, [0, -1]] = _hx("#c8705a")
    return im


def _dilate(m):
    o = m.copy()
    o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
    return o


def draw(rgb, alpha, cx, cy, larg, ang=0.0, numero=True, piega=0.0, contorno=(39, 29, 25)):
    """Disegna la banconota centrata in (cx, cy), larga `larg` pixel, ruotata di `ang` gradi (+ = orario sullo
    schermo). piega (0..1) curva un po' il lato lungo (tenuta in mano). Contorno scuro di 1 pixel. -> maschera."""
    tex = griglia(numero)
    H, W = rgb.shape[:2]
    alt = larg * GH / GW
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    R = int(math.hypot(larg, alt) / 2 + alt * 0.4) + 3
    x0, x1 = max(0, int(cx - R)), min(W, int(cx + R) + 1)
    y0, y1 = max(0, int(cy - R)), min(H, int(cy + R) + 1)
    full = np.zeros((H, W), bool)
    if x0 >= x1 or y0 >= y1:
        return full
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
    du, dv = X - cx, Y - cy
    lu = du * ca + dv * sa
    lv = -du * sa + dv * ca
    lv = lv + piega * alt * 0.35 * (1 - np.clip(2 * lu / larg, -1, 1) ** 2)
    gu = (lu / larg + 0.5) * GW
    gv = (lv / alt + 0.5) * GH
    dentro = (gu >= 0) & (gu < GW) & (gv >= 0) & (gv < GH)
    bordo = _dilate(dentro) & ~dentro
    sub = rgb[y0:y1, x0:x1]
    sub[bordo] = contorno
    gi = np.clip(gu.astype(int), 0, GW - 1)
    gj = np.clip(gv.astype(int), 0, GH - 1)
    sub[dentro] = tex[gj[dentro], gi[dentro]]
    full[y0:y1, x0:x1] = dentro | bordo
    if alpha is not None:
        alpha[full] = True
    return full


def foglio(path="output/la_freccia/05_banconota.png"):
    from characters import lupo_luce as LU
    from characters import lupo_mani as M
    from characters.base import lupo_base_v2 as B
    P = B.palette("notte", eyes="verde")
    tiles = []
    # 1-2: piatta, con e senza numero
    for num in (True, False):
        t = np.zeros((200, 200, 3), np.uint8); t[:] = (226, 238, 246)
        draw(t, None, 100, 100, 180, 0, numero=num)
        tiles.append(t)
    # 3-4: nella zampa (presa), un po' piegata e inclinata, come fuori dal finestrino
    for ang, piega in ((-12, 0.12), (6, 0.2)):
        F = B.Fig(200, 200, P, bg="#e2eef6")
        k = 3.2

        def tiene(F_, x, y, k_, ang=ang, piega=piega):
            draw(F_.rgb, F_.alpha, x + 15 * k_, y - 1 * k_, 26 * k_, ang, numero=True, piega=piega)
        Wr = (62, 112)
        st = (Wr[0] - 40, Wr[1] + 60)
        am = B.tube(F, [st, Wr], [7.0 * k, 5.4 * k])[0]
        M.paint_hand(F, Wr, -30, k, 1, "presa", extra_body=am, prop=tiene)
        tiles.append(LU.grade(F.rgb, F.alpha, "giorno"))
    sh = np.concatenate([np.pad(t, ((0, 0), (0, 4), (0, 0)), constant_values=20) for t in tiles], axis=1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(sh).resize((sh.shape[1] * 3, sh.shape[0] * 3), Image.NEAREST).save(path)
    print(path)
    return path


if __name__ == "__main__":
    foglio()
