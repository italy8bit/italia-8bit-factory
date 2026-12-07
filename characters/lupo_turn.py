"""GIRO del Lupo base v2: un solo angolo th (0 = davanti, 90 = profilo, muso a destra) guida TUTTE le parti.
Ogni parte ha due posizioni misurate sui disegni approvati: a = x davanti, b = x di profilo. In mezzo la posizione
è quella di un punto che ruota davvero: x = a*cos(th) + b*sin(th); profondità = b*cos(th) - a*sin(th)
(negativa = dietro: parte più scura, disegnata prima o nascosta). Così orecchie, occhi, ciuffo, naso, braccia,
gambe, foulard e pancia si muovono insieme, senza salti. Agli estremi si usano i disegni originali identici:
th = 0 -> lupo davanti con le braccia giù (lupo_pose), th = 90 -> lupo fermo di profilo (lupo_walk, passo 0).
Uso: python3 -m characters.lupo_turn -> output/lupo_base/09_giro.png"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image

from characters import lupo_walk as Lw
from characters.base import lupo_base_v2 as B
from characters import lupo_34 as L34
from characters.lupo_34 import squash
from characters.lupo_pose import arms_from, draw_front, POSES


def _cs(th):
    r = math.radians(th)
    return math.cos(r), math.sin(r), th / 90.0


def px(a, b, th):
    c, s, _ = _cs(th)
    return a * c + b * s


def depth(a, b, th):
    c, s, _ = _cs(th)
    return b * c - a * s


def lerp(p, q, t):
    return p + (q - p) * t


def key3(th, v0, v45, v90):
    """Valore all'angolo th da TRE disegni approvati: davanti (0), 3/4 (45, characters/lupo_34.py), profilo (90).
    Curva morbida senza rimbalzi (Hermite monotona): a 0, 45 e 90 dà esattamente i valori dei disegni."""
    m1, m2 = (v45 - v0) / 45.0, (v90 - v45) / 45.0      # pendenze medie dei due tratti
    dm = 0.0 if m1 * m2 <= 0 else 2 * m1 * m2 / (m1 + m2)  # a 45 gradi: media armonica (niente rimbalzi)
    if th <= 45:
        p0, p1, d0, d1, u = v0, v45, m1, dm, th / 45.0
    else:
        p0, p1, d0, d1, u = v45, v90, dm, m2, (th - 45) / 45.0
    u2, u3 = u * u, u * u * u
    return ((2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * 45 * d0 +
            (-2 * u3 + 3 * u2) * p1 + (u3 - u2) * 45 * d1)


def head_turn(F, x, y, k, e, th):
    """Testa a qualunque angolo 0 < th < 90. k già moltiplicato per HS.
    Occhi, orecchie, muso e naso passano per la testa di 3/4 approvata (lupo_34) a 45 gradi: key3."""
    c, s, t = _cs(th)
    ea = e.get("ears", 4)
    # orecchie: davanti a = -14.5 / +14.5, profilo b = -5 / 3, a 45 gradi come la testa di 3/4 (verso la nuca)
    fx_ = x + key3(th, 14.5, L34.EAR_FAR["dx"], 3) * k
    with squash(F, fx_, key3(th, 1.0, L34.EAR_FAR["sq"], 0.7)):
        B.ear(F, fx_, y + key3(th, -13, L34.EAR_FAR["dy"], -14) * k, k, 1, key3(th, ea, ea + L34.EAR_FAR["tilt"], 10),
              back=th >= 34, dim=key3(th, 0.0, -0.16, -0.15))
    nx_ = x + key3(th, -14.5, L34.EAR_NEAR["dx"], -5) * k
    ny_ = y + key3(th, -13, L34.EAR_NEAR["dy"], -14) * k
    if t < 0.62:
        u = min(1.0, th / 45.0)
        with squash(F, nx_, lerp(1.0, L34.EAR_NEAR["sq"], u)):
            B.ear(F, nx_, ny_, k, -1, ea + L34.EAR_NEAR["tilt"] * u)
    else:                                  # l'orecchio vicino gira davvero: scambio di disegno (come il profilo)
        with squash(F, nx_, lerp(L34.EAR_NEAR["sq"], 1.0, (t - 0.62) / 0.38)):
            B.ear(F, nx_, ny_, k, 1, lerp(-20, -6, (t - 0.62) / 0.38))
    rx = lerp(25, 22, t)
    sk = B.oval(F, x, y, rx * k, 21 * k)
    # basette lato vicino: dalle guance (davanti) alla nuca (profilo); lato lontano: si accorciano dietro il muso
    an = [lerp(a0, a1, t) for a0, a1 in zip((184, 164, 144), (172, 150, 128))]
    ln = [lerp(l0, l1, t) * k for l0, l1 in zip((7.5, 9, 7.5), (6.5, 8, 6))]
    ch = B.spikes(F, x, y, rx * k, 21 * k, an, ln, hw=lerp(10, 11, t), curl=lerp(18, -16, t), mirror=False)   # lato sinistro dello schermo: curva specchiata
    cheek = B.spikes(F, x, y, rx * k, 21 * k, [118, 138], [6.5 * k * t, 7.5 * k * t], hw=10, curl=18, mirror=False) \
        if t > 0.3 else np.zeros_like(sk)
    lf = max(0.0, 1 - t * 1.6)
    chf = B.spikes(F, x, y, rx * k, 21 * k, [-4 + 30 * t, 16 + 30 * t, 36 + 30 * t], [7.5 * k * lf, 9 * k * lf, 7.5 * k * lf],
                   hw=10, curl=-18, mirror=False) if lf > 0.05 else np.zeros_like(sk)
    top = B.spikes(F, x, y, rx * k, 21 * k, [lerp(-108, -116, t), lerp(-90, -98, t), lerp(-72, -80, t)],
                   [4.5 * k, 6.5 * k, 4.5 * k], hw=10, curl=lerp(-6, -10, t), mirror=False)
    tuft = top & ~B.oval(F, x, y + 1 * k, (rx - 1) * k, 18.5 * k)
    mz = x + key3(th, 0, 19, 20) * k                     # muso: a 45 gradi lungo come nella testa di 3/4
    muz = B.oval(F, mz, y + key3(th, 6, 5.5, 6) * k, key3(th, 14, 14, 15) * k, 8.5 * k, ang=key3(th, 0, -6, -8))
    full = B.oval(F, x + px(0, -3, th) * k, y + 4 * k, lerp(27, 21, t) * k, 17 * k)
    hm = sk | ch | cheek | chf | top | muz | full
    cream = (B.oval(F, x + px(0, 8, th) * k, y + lerp(9, 10, t) * k, lerp(21.5, 17, t) * k, lerp(13, 9, t) * k) |
             B.oval(F, x + px(-14, -2, th) * k, y + 7 * k, lerp(11.5, 6, t) * k, 9 * k) |
             (B.oval(F, x + px(14, 6, th) * k, y + 7 * k, 11.5 * k * c, 9 * k) if c > 0.2 else np.zeros_like(sk)) |
             (ch & (F.Y > y + 2 * k) & (t < 0.5)) | (chf & (F.Y > y + 2 * k)) | cheek |
             (muz & (F.Y > y + 4 * k - (F.X - x) * 0.12 * t)))
    # dorso del naso (pelo) dalla fronte alla punta del muso
    xn = x + key3(th, 0, 31, 34) * k
    bw = lerp(5, 2, t)
    cream &= ~B.poly(F, [(x + px(-bw, 9, th) * k, y - 9 * k), (x + px(bw, 9, th) * k, y - 9 * k),
                         (xn + 3.2 * c * k, y + lerp(1, 0, t) * k), (xn - 3.2 * c * k - 4 * s * k, y + lerp(1, 3, t) * k)])
    B.layer(F, hm, [(None, "fur"), (cream & hm, "cream"), (tuft, "cream", -0.3)], blur=9 * k)
    # naso
    ny = y + key3(th, 5.4, 2.5, 1.5) * k
    nm = B.oval(F, xn, ny, key3(th, 5.4, 5.0, 4.4) * k, 3.8 * k)
    if t < 0.7:
        nm |= B.poly(F, [(xn - 4.6 * k * c, ny - 1.2 * k), (xn + 4.6 * k * c, ny - 1.2 * k), (xn - 1.5 * s * k, ny + 4.2 * k * c)])
    B.layer(F, nm, [(None, "dark")], v=np.clip(0.9 - (F.Y - (ny - 3.2 * k)) / (8 * k), 0, 1), fur=False)
    B.dot(F, xn - lerp(2.6, 1.5, t) * k, ny - 2.2 * k, F.P["white"][2], max(1, int(round(1.5 * k))))
    # bocca (sorrisetto): parte da sotto il naso, il lato vicino si allunga (a 45 gradi come la testa di 3/4),
    # quello lontano si accorcia e sparisce dietro il muso
    w = max(1.2, 1.5 * k)
    my = ny + lerp(4, 5, t) * k
    if th < 40:
        B.line(F, [(xn - 0.5 * s * k, ny + 3.5 * k), (xn - 1 * s * k, my)], w)
    B.line(F, B.bez([(xn - 1 * s * k, my), (xn - key3(th, 5, 11, 10) * k, my + 3.2 * k), (xn - key3(th, 8, 23, 20) * k, my - 2 * k)]), w)
    lf2 = max(0.0, 1 - th / 30.0)
    if lf2 > 0.15:
        B.line(F, B.bez([(xn - 1 * s * k, my), (xn + 5.5 * lf2 * k, my + 3 * k), (xn + 10.5 * lf2 * k, my - 4 * k)]), w)
    # occhi: destro (vicino) a = -10.5, b = 13; sinistro (lontano) a = 10.5, b = 13, si stringe e sparisce dietro il muso;
    # a 45 gradi posizione e scorcio della testa di 3/4 (tutti e due verso il muso, il lontano più stretto)
    br = e.get("brow", (0, 0, 0))
    e2 = dict(e, look=(key3(th, e.get("look", (0, 0))[0], 0.55, 0.6), e.get("look", (0, 0))[1]))
    ey = y + key3(th, -2.5, -3.0, -4) * k
    exl = x + key3(th, 10.5, L34.EYE_FAR["dx"], 13) * k
    sl = key3(th, 1.0, L34.EYE_FAR["sq"], -0.6)
    if sl > 0.33:                          # più stretto di così è solo una fessura: sparisce dietro il muso
        keep_rgb, keep_a = F.rgb.copy(), F.alpha.copy()
        with squash(F, exl, sl):
            B.eye(F, exl, ey, k, 1, e.get("eyes", "open") if isinstance(e.get("eyes", "open"), str) else e["eyes"][1], e2)
            B.brow(F, exl, ey, k, 1, br[0] + e.get("brow_r", 0), br[1], br[2])
        out = ~hm                          # il sopracciglio lontano gira dietro la fronte: niente fuori dalla testa
        F.rgb[out], F.alpha[out] = keep_rgb[out], keep_a[out]
    exr = x + key3(th, -10.5, L34.EYE_NEAR["dx"], 13) * k
    with squash(F, exr, key3(th, 1.0, L34.EYE_NEAR["sq"], 0.7)):
        B.eye(F, exr, ey, k, -1, e.get("eyes", "open") if isinstance(e.get("eyes", "open"), str) else e["eyes"][0], e2)
        B.brow(F, exr, ey, k, -1, br[0], br[1], br[2])


def body_turn(F, x, g, k, th, expr="sicuro", lift_near=0.0, lift_far=0.0):
    """Lupo intero fermo (braccia giù) all'angolo th. Agli estremi i disegni originali.
    lift_near / lift_far = di quanto si alza il piede (unità del disegno): passetto durante il giro."""
    e = B.EXPR[expr] if isinstance(expr, str) else expr
    if th <= 0:
        draw_front(F, x, g, k, POSES["braccia giu"], expr=expr)
        return
    if th >= 90:
        Lw.X, Lw.G, Lw.K = x, g, k
        Lw.frame(0, amp=0.0, expr=expr, F=F, ground=False)
        return
    c, s, t = _cs(th)
    X = lambda a, b: x + px(a, b, th) * k
    # coda (quasi uguale nelle due viste)
    tf = [(-8, -36), (-44, -22), (-60, -58), (-34, -80)]
    ts = [(-10, -38), (-42, -26), (-56, -58), (-32, -80)]
    B.tail(F, [(x + lerp(u0, u1, t) * k, g + lerp(v0, v1, t) * k) for (u0, v0), (u1, v1) in zip(tf, ts)], k)
    # braccia: spec della vista davanti (braccia giù) -> verticali con l'avambraccio in avanti (profilo)
    (ar, al) = arms_from(POSES["braccia giu"])
    ua, fa = B.UA, B.FA
    B.UA, B.FA = lerp(ua, ua * 0.85, t), lerp(fa, fa * 0.8, t)
    spec_far = (lerp(al[0], 90, t), lerp(al[1], -18, t), "mitt")
    spec_near = (lerp(ar[0], 90, t), lerp(ar[1], 18, t), "mitt")
    sh_far, sh_near = X(17, -1), X(-17, 2)
    if t > 0:
        B.draw_arm(F, sh_far - 17 * k, g, k, 1, spec_far, dim=-0.16 * t)
    # gamba lontana (sinistra) dietro, più scura
    lx = X(12, 4)
    lf_, ln_ = lift_far * k, lift_near * k
    far = B.tube(F, [(X(10, 3), g - 35 * k), (X(12, 5), g - 21 * k - lf_ * 0.5), (lx, g - 9 * k - lf_)], [10.5 * k, 9.5 * k, 8.4 * k])[0]
    far |= B.oval(F, lx + lerp(1, 7, t) * k, g - 5.5 * k - lf_, lerp(11, 13, t) * k, 6 * k) & (F.Y < g)
    B.layer(F, far, [(None, "fur")], blur=6 * k, bias=-0.14 * t)
    # corpo: busto + pancia + gamba vicina (destra)
    m = B.oval(F, X(0, 0), g - 62 * k, lerp(19, 15, t) * k, 20 * k) | B.oval(F, X(0, 4), g - 46 * k, lerp(23, 17.5, t) * k, lerp(17.5, 16.5, t) * k)
    m |= B.oval(F, X(0, 1), g - 75 * k, lerp(20, 13, t) * k, lerp(8.5, 9, t) * k)
    nx = X(-12, -1)
    m |= B.tube(F, [(X(-10, -2), g - 35 * k), (X(-12, 0), g - 21 * k - ln_ * 0.5), (nx, g - 9 * k - ln_)], [lerp(10.5, 12, t) * k, lerp(9, 10.5, t) * k, lerp(7.6, 9.5, t) * k])[0]
    m |= B.oval(F, nx + lerp(-1, 8, t) * k, g - 5.6 * k - ln_, lerp(11, 14, t) * k, lerp(5.8, 6.6, t) * k) & (F.Y < g)
    m = (B._blur(B._blur(m.astype(np.float32), 3 * k), 3 * k) > 0.44) & (F.Y < g)
    cream = (B.oval(F, X(0, 15.5), g - 48 * k, lerp(16, 9.5, t) * k, 20 * k) |
             (B.oval(F, X(0, 8), g - 70 * k, lerp(12, 6, t) * k, 7 * k) if t < 0.8 else np.zeros_like(m))) & m
    B.layer(F, m, [(None, "fur"), (cream, "cream")], blur=8 * k)
    for d in (-4, 0, 4):
        dx = nx + lerp(0, 8, t) * k + (d * lerp(1, 0.9, t) + lerp(0, 9, t)) * k
        B.line(F, [(dx, g - 4.5 * k - ln_), (dx, g - 1.2 * k - ln_)], max(1, 0.9 * k))
    # nodo del foulard dietro la nuca: compare quando la nuca si vede
    yb = g + (B.NECK_Y + 2) * k
    if t > 0.55:
        B.bandana_knot(F, X(0, -13), yb - 1 * k, k * 0.85)
    head_turn(F, X(0, 1), g + B.HEAD_Y * k, k * B.HS, e, th)
    # foulard: fascia + triangolo con la punta che va verso il petto di profilo
    band = B.poly(F, [(X(-17, -12), yb - lerp(4, 5, t) * k), (X(0, 13), yb - lerp(1.5, 3, t) * k), (X(17, 16), yb - lerp(4, -1, t) * k),
                      (X(16, 15), yb + lerp(2.5, 6, t) * k), (X(0, 10), yb + lerp(5, 7, t) * k), (X(-16, -12), yb + lerp(2.5, 1, t) * k)])
    tip = (X(0, 18), yb + lerp(19, 17, t) * k)
    band |= B.poly(F, np.vstack([B.bez([(X(-15, 8), yb), (lerp(X(-8, 12), tip[0], 0.4), yb + 10 * k), tip], 8),
                                 B.bez([tip, (lerp(X(8, 16), tip[0], 0.4), yb + 10 * k), (X(15, 16), yb)], 8)]))
    B.layer(F, band, [(None, "red")], blur=4 * k, fur=False)
    B.draw_arm(F, sh_near + 17 * k, g, k, -1, spec_near)
    B.UA, B.FA = ua, fa


ANGLES = (90, 75, 60, 45, 30, 15, 0)


def main():
    P = B.palette("notte", eyes="verde")
    F = B.Fig(700, 200, P)
    for i, th in enumerate(ANGLES):
        body_turn(F, 55 + i * 98, 190, 0.95, th)
    from engine.gfx import draw as D
    for i, th in enumerate(ANGLES):
        D.text(F.rgb, 55 + i * 98, 4, f"{th}", (60, 50, 44), outline=None, shadow=False, align="center")
    path = "output/lupo_base/09_giro.png"
    Image.fromarray(F.rgb).resize((700 * 3, 200 * 3), Image.NEAREST).save(path)
    print(" ", path)


if __name__ == "__main__":
    main()
