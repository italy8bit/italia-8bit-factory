"""Il LUPO, mascotte di 8BIT ITALY: sprite pixel art disegnato in codice (niente immagini esterne).

Il lupo è un personaggio 2D (sprite) che vive dentro i luoghi 3D: si disegna a ogni fotogramma
sulla griglia nativa, con una posa descritta da pochi numeri, e poi si incolla sopra il fotogramma 3D.
Così resta pixel art "vera" (1 pixel sprite = 1 pixel schermo, niente ricampionamenti).

Pose: draw(view, pose) con view = "side" (di profilo, guarda a destra) oppure "front" (di fronte).
pose (tutti opzionali):
    feet      (fa, fb)  spostamento orizzontale dei piedi (px) e sollevamento (la, lb)  [side]
    lift      (la, lb)
    bob       spostamento verticale del corpo (px, negativo = su)
    crouch    piegamento (px): corpo e testa scendono
    arms      (a, b) angoli delle braccia in radianti (0 = giù)
    wave      0..1 alza il braccio destro e lo fa oscillare con wave_ph               [front]
    mouth     0..1 bocca aperta (parlato)
    blink     0..1 palpebre (1 = chiuse); wink = solo l'occhio sinistro
    tail      angolo extra della coda (scodinzolo)
    brows     inclinazione delle sopracciglia (+ felice/sorpreso, - deciso)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from engine import px
from engine.px import Canvas, ellipse, polygon, line, leaf, paint, dome_light, ramp

W, H = 96, 120          # tela dello sprite
CX, BASE = 48, 114      # centro e linea dei piedi

FUR = ramp("#241c2c", "#3e3448", "#5e5466", "#827a8c", "#aaa2b0", "#d2ccd4")
FUR_D = ramp("#1a1420", "#2c2434", "#443a4e", "#5e5466", "#7a7284", "#968ea0")   # parti lontane
CREAM = px.RAMPS["crema"]
EAR_IN = px.RAMPS["rosa"]
IRIS = px.RAMPS["oro"]
GREEN, WHITE, RED = px.RAMPS["persiana"], px.RAMPS["lino"], px.RAMPS["tessuto"]
INK = "#120a0e"
DITHER = False          # personaggio a tinte piatte (cel shading): più leggibile del dithering

ROOT = Path(__file__).resolve().parent.parent
_PAL = None


def palette() -> np.ndarray:
    """La palette fissa a 64 colori del mondo 3D: lo sprite la usa uguale, così è coerente."""
    global _PAL
    if _PAL is None:
        _PAL = np.array([px.hx(c) for c in json.loads((ROOT / "world" / "palette.json").read_text())], np.int32)
    return _PAL


def snap(rgb: np.ndarray) -> np.ndarray:
    """Porta ogni pixel al colore più vicino della palette a 64 colori."""
    P = palette()
    flat = rgb.reshape(-1, 3).astype(np.int32)
    d = ((flat[:, None, :] - P[None]) ** 2).sum(-1)
    return P[np.argmin(d, 1)].astype(np.uint8).reshape(rgb.shape)


def _fur(c, sh, far=False, amb=0.3, lift=0.0):
    paint(c, sh, FUR_D if far else FUR, 0.12 + 0.8 * dome_light(sh, amb) + lift, outline_color=INK, dither=DITHER)


def _tail(c, x0, y0, ang, far=False):
    sh = leaf(c, x0, y0, 34, 17, ang, curl=-0.18)
    _fur(c, sh, far)
    tip = sh.where(sh.nx > 0.72)
    paint(c, tip, CREAM, 0.55 + 0.3 * (tip.ny < 0), outline=False, dither=DITHER)


def _scarf(c, pts):
    """Fazzoletto tricolore al collo (verde, bianco, rosso)."""
    sh = polygon(c, pts)
    xs = [p[0] for p in pts]
    a, b = min(xs), max(xs)
    t1, t2 = a + (b - a) / 3, a + 2 * (b - a) / 3
    for rmp, m in ((GREEN, sh.reg.U < t1), (WHITE, (sh.reg.U >= t1) & (sh.reg.U < t2)), (RED, sh.reg.U >= t2)):
        paint(c, sh.where(m), rmp, 0.62 - 0.25 * (sh.reg.V > pts[0][1] + 7), outline=False, dither=DITHER)
    ol = px.outline_mask(sh.mask)
    c.put(sh, np.broadcast_to(px.hx(INK), sh.mask.shape + (3,)), ol)


def _eye(c, x, y, look=0.0, blink=0.0, brow=0.0, side=1):
    """Occhio da cartone: sclera chiara, iride ambra, pupilla, luce; palpebra per il battito."""
    if blink > 0.75:
        paint(c, line(c, x - 3, y + 1, x + 3, y + 1, 1.6), ramp(INK, INK), 0, outline=False)
    else:
        paint(c, ellipse(c, x, y, 3.6, 4.6), ramp("#c4b6aa", "#fffaf2"), 0.9, outline_color=INK)
        paint(c, ellipse(c, x + 0.8 + look, y + 0.6, 2.4, 3.4), IRIS, 0.55, outline=False)
        paint(c, ellipse(c, x + 1.0 + look, y + 1.0, 1.2, 2.0), ramp(INK, INK), 0, outline=False)
        c.put(ellipse(c, x - 0.4 + look, y - 1.6, 0.7, 0.7), px.hx("#ffffff"))
        if blink > 0.2:                                       # palpebra a metà
            e = ellipse(c, x, y, 3.6, 4.6)
            lid = e.where(e.reg.V < y - 4.6 + 9.2 * blink)
            paint(c, lid, FUR, 0.6, outline=False)
    by = y - 6.5
    paint(c, line(c, x - 3 * side, by + brow * side * 0 + brow, x + 3 * side, by - brow, 1.6), ramp(INK, INK), 0,
          outline=False)


def _mouth(c, x, y, open_):
    if open_ < 0.15:
        k = px.hx(INK)
        for (u, v) in [(x, y - 2), (x, y - 1), (x - 1, y), (x - 2, y), (x - 3, y - 1), (x + 1, y), (x + 2, y), (x + 3, y - 1)]:
            c.put(ellipse(c, u + 0.5, v + 0.5, 0.5, 0.5), k)
        return
    h = 1.5 + 4.0 * open_
    m = ellipse(c, x + 0.5, y + h / 2, 4.5, h)
    paint(c, m, ramp("#3e171e", "#6e201c"), 0.3, outline_color=INK)
    t = ellipse(c, x + 0.5, y + h * 1.1, 3.0, h * 0.45)
    paint(c, t & ellipse(c, x + 0.5, y + h / 2, 3.5, h - 1), EAR_IN, 0.55, outline=False, dither=DITHER)


def draw_front(c: Canvas, p: dict, ox=0, oy=0):
    cr = p.get("crouch", 0.0)
    b = p.get("bob", 0.0) + cr
    X = lambda x: x + ox
    Y = lambda y, k=1.0: y + oy + b * k
    # coda dietro (scodinzola)
    _tail(c, X(58), Y(94), -0.95 + p.get("tail", 0.0), far=True)
    # gambe e piedi
    for sd in (-1, 1):
        sh = limb(c, X(CX + sd * 7), Y(92), X(CX + sd * 8), oy + 108, 9)
        _fur(c, sh, amb=0.35)
        paint(c, ellipse(c, X(CX + sd * 9), oy + 110, 7, 4), FUR, 0.55, outline_color=INK)
        paint(c, ellipse(c, X(CX + sd * 9), oy + 111, 4, 1.6), CREAM, 0.4, outline=False)
    # braccio sinistro (a destra dello schermo è il destro del lupo... qui: lato schermo)
    arms = p.get("arms", (0.15, -0.15))
    sx, sy = X(CX - 12), Y(73)
    a = arms[0]
    ex, ey = sx - math.sin(a) * 18, sy + math.cos(a) * 18
    _fur(c, limb(c, sx, sy, ex, ey, 7.5), amb=0.35)
    paint(c, ellipse(c, ex, ey + 1, 4.5, 4.5), FUR, 0.6, outline_color=INK)
    # corpo e pancia
    body = ellipse(c, X(CX), Y(82), 14.5, 15.5)
    _fur(c, body)
    paint(c, ellipse(c, X(CX), Y(87), 8.5, 10.5), CREAM, 0.7, outline=False, dither=DITHER)
    # braccio destro: lungo il fianco oppure saluto
    w = p.get("wave", 0.0)
    sx, sy = X(CX + 12), Y(73)
    if w > 0:
        ang = math.pi * (0.25 + 0.68 * w) + 0.3 * w * math.sin(p.get("wave_ph", 0.0) * 2 * math.pi)
    else:
        ang = -arms[1]
    ex, ey = sx + math.sin(ang) * 18, sy + math.cos(ang) * 18
    _fur(c, limb(c, sx, sy, ex, ey, 7.5), amb=0.4)
    paw = ellipse(c, ex, ey, 5, 5)
    paint(c, paw, FUR, 0.15 + 0.8 * dome_light(paw, 0.35), outline_color=INK, dither=DITHER)
    if w > 0.5:                                                    # cuscinetti del palmo
        paint(c, ellipse(c, ex, ey + 0.5, 2.2, 1.8), EAR_IN, 0.5, outline=False, dither=DITHER)
    # fazzoletto tricolore
    _scarf(c, [(X(34), Y(66, 0.9)), (X(62), Y(66, 0.9)), (X(48), Y(81, 0.9))])
    # testa
    hb = 0.8
    hx_, hy_ = X(CX), Y(50, hb)
    for sd in (-1, 1):                                             # orecchie
        tri = [(hx_ + sd * 18, hy_ - 9), (hx_ + sd * 21, hy_ - 33 + p.get("ear", 0) * (sd > 0)), (hx_ + sd * 6, hy_ - 15)]
        _fur(c, _withn(c, tri), amb=0.35)
        inner = [(hx_ + sd * 16, hy_ - 11), (hx_ + sd * 18.5, hy_ - 27 + p.get("ear", 0) * (sd > 0)), (hx_ + sd * 9, hy_ - 15)]
        paint(c, polygon(c, inner), EAR_IN, 0.45, outline=False, dither=DITHER)
    for sd in (-1, 1):                                             # ciuffi delle guance
        tuft = [(hx_ + sd * 17, hy_ + 1), (hx_ + sd * 26, hy_ + 7), (hx_ + sd * 19, hy_ + 8),
                (hx_ + sd * 24, hy_ + 14), (hx_ + sd * 14, hy_ + 13)]
        _fur(c, _withn(c, tuft), amb=0.4)
    head = ellipse(c, hx_, hy_, 21, 17.5)
    _fur(c, head, lift=0.03)
    # maschera chiara del muso e delle guance
    face = ellipse(c, hx_, hy_ + 9, 15, 8.5)
    face = face & head
    paint(c, face, CREAM, 0.55 + 0.25 * (face.ny < 0), outline=False, dither=DITHER)
    # macchia scura sulla fronte (tipica del lupo)
    paint(c, polygon(c, [(hx_ - 5, hy_ - 17), (hx_ + 5, hy_ - 17), (hx_, hy_ - 7)]), FUR, 0.2, outline=False)
    blink, wink = p.get("blink", 0.0), p.get("wink", 0.0)
    br = p.get("brows", 0.0)
    _eye(c, hx_ - 8, hy_ - 1, p.get("look", 0.0), max(blink, wink), br, side=1)
    _eye(c, hx_ + 8, hy_ - 1, p.get("look", 0.0), blink, br, side=-1)
    # naso e bocca
    paint(c, ellipse(c, hx_ + 0.5, hy_ + 6.5, 4.2, 2.6), ramp(INK, "#3e171e", "#564a68"), 0.35, outline_color=INK)
    c.put(ellipse(c, hx_ - 1, hy_ + 5.5, 0.8, 0.6), px.hx("#aba1ac"))
    _mouth(c, int(hx_), int(hy_ + 11), p.get("mouth", 0.0))


def draw_side(c: Canvas, p: dict, ox=0, oy=0):
    cr = p.get("crouch", 0.0)
    b = p.get("bob", 0.0) + cr
    X = lambda x: x + ox
    Y = lambda y, k=1.0: y + oy + b * k
    fa, fb = p.get("feet", (0.0, 0.0))
    la, lb = p.get("lift", (0.0, 0.0))
    arms = p.get("arms", (0.0, 0.0))
    hipx, hipy = X(CX - 2), Y(93)
    # gamba e braccio lontani (più scuri)
    _fur(c, limb(c, hipx + 2, hipy, X(CX + fb), oy + 108 - lb, 8.5), far=True)
    paint(c, ellipse(c, X(CX + fb + 3), oy + 110 - lb, 7.5, 3.8), FUR_D, 0.5, outline_color=INK)
    sx, sy = X(CX + 1), Y(73)
    _fur(c, limb(c, sx, sy, sx + math.sin(arms[1]) * 17, sy + math.cos(arms[1]) * 17, 7), far=True)
    # coda
    _tail(c, X(CX - 12), Y(90), math.pi + 0.55 + p.get("tail", 0.0))
    # corpo
    body = ellipse(c, X(CX - 2), Y(82), 13.5, 15.5)
    _fur(c, body)
    paint(c, ellipse(c, X(CX + 4), Y(87), 7, 10.5), CREAM, 0.7, outline=False, dither=DITHER)
    # gamba vicina
    _fur(c, limb(c, hipx, hipy, X(CX + fa), oy + 108 - la, 9), amb=0.35)
    paint(c, ellipse(c, X(CX + fa + 3), oy + 110 - la, 7.5, 4), FUR, 0.6, outline_color=INK)
    paint(c, ellipse(c, X(CX + fa + 3), oy + 111 - la, 5, 1.6), CREAM, 0.4, outline=False)
    # fazzoletto (di lato)
    _scarf(c, [(X(40), Y(65, 0.9)), (X(60), Y(65, 0.9)), (X(57), Y(79, 0.9))])
    # testa di profilo
    hx_, hy_ = X(CX - 2), Y(49, 0.8)
    back_ear = [(hx_ - 12, hy_ - 9), (hx_ - 13, hy_ - 32), (hx_ - 1, hy_ - 15)]
    _fur(c, _withn(c, back_ear), far=True)
    tuft = [(hx_ - 15, hy_ + 2), (hx_ - 25, hy_ + 7), (hx_ - 18, hy_ + 9), (hx_ - 22, hy_ + 15), (hx_ - 10, hy_ + 13)]
    _fur(c, _withn(c, tuft), amb=0.4)
    head = ellipse(c, hx_, hy_, 19, 17)
    _fur(c, head, lift=0.03)
    snout = ellipse(c, hx_ + 18, hy_ + 7, 12, 7)
    paint(c, snout, CREAM, 0.25 + 0.7 * dome_light(snout, 0.35), outline_color=INK, dither=DITHER)
    jaw = ellipse(c, hx_ + 9, hy_ + 9, 10, 7)
    paint(c, jaw, CREAM, 0.6, outline=False)
    ear = [(hx_ - 4, hy_ - 10), (hx_ - 3, hy_ - 34), (hx_ + 9, hy_ - 13)]
    _fur(c, _withn(c, ear), amb=0.35)
    paint(c, polygon(c, [(hx_ - 2, hy_ - 12), (hx_ - 2, hy_ - 28), (hx_ + 6, hy_ - 14)]), EAR_IN, 0.45, outline=False, dither=DITHER)
    paint(c, polygon(c, [(hx_ - 2, hy_ - 17), (hx_ + 7, hy_ - 16), (hx_ + 2, hy_ - 7)]), FUR, 0.2, outline=False)
    _eye(c, hx_ + 8, hy_ - 2, 0.6, p.get("blink", 0.0), p.get("brows", 0.0), side=1)
    paint(c, ellipse(c, hx_ + 29, hy_ + 3.5, 3.4, 2.8), ramp(INK, "#3e171e", "#564a68"), 0.35, outline_color=INK)
    c.put(ellipse(c, hx_ + 28.5, hy_ + 2.5, 0.7, 0.6), px.hx("#aba1ac"))
    k = px.hx(INK)
    for u in range(int(hx_ + 16), int(hx_ + 27)):                 # bocca: linea sorridente
        v = hy_ + 11 - (1 if u > hx_ + 24 or u < hx_ + 18 else 0)
        c.put(ellipse(c, u + 0.5, v + 0.5, 0.5, 0.5), k)
    # braccio vicino
    sx, sy = X(CX - 3), Y(73)
    ex, ey = sx + math.sin(arms[0]) * 17, sy + math.cos(arms[0]) * 17
    _fur(c, limb(c, sx, sy, ex, ey, 7.5), amb=0.4)
    paw = ellipse(c, ex, ey, 4.5, 4.5)
    paint(c, paw, FUR, 0.15 + 0.8 * dome_light(paw, 0.35), outline_color=INK, dither=DITHER)


def limb(c, x0, y0, x1, y1, w):
    """Arto a capsula con normali (per la luce): come px.line ma "tondo"."""
    sh = line(c, x0, y0, x1, y1, w)
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy or 1e-6
    t = np.clip(((sh.reg.U - x0) * dx + (sh.reg.V - y0) * dy) / L2, 0, 1)
    nx = (sh.reg.U - x0 - t * dx) / (w / 2)
    ny = (sh.reg.V - y0 - t * dy) / (w / 2)
    return px.Shape(sh.reg, sh.mask, np.clip(nx, -1, 1) * 0.9, np.clip(ny, -1, 1) * 0.9)


def _tri_normals(c, pts):
    sh = polygon(c, pts)
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    rx = max(abs(p[0] - cx) for p in pts) or 1
    ry = max(abs(p[1] - cy) for p in pts) or 1
    return np.clip((sh.reg.U - cx) / rx, -1, 1), np.clip((sh.reg.V - cy) / ry, -1, 1)


def _withn(c, pts):
    sh = polygon(c, pts)
    nx, ny = _tri_normals(c, pts)
    return px.Shape(sh.reg, sh.mask, nx * 0.8, ny * 0.8)


def sprite(view: str, pose: dict, k: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Disegna il lupo e restituisce (rgb HxWx3, alpha HxW) già nella palette a 64 colori.
    k = grandezza: le forme vengono RIDISEGNATE più grandi (non ingrandite), i contorni restano di 1 pixel.
    Sullo schermo il centro dei piedi sta in (CX*k, BASE*k)."""
    c = Canvas(int(math.ceil(W * k)), int(math.ceil(H * k)), s=k, f=(0, 0))
    oy = -pose.get("hop", 0.0)
    (draw_side if view == "side" else draw_front)(c, pose, 0, oy)
    return snap(c.rgb), c.alpha.copy()


def composite(frame: np.ndarray, rgb: np.ndarray, alpha: np.ndarray, x: int, y: int,
              rim: tuple | None = (0xf8, 0xa8, 0x50)) -> None:
    """Incolla lo sprite (angolo in alto a sinistra in x, y). rim: luce del sole radente da sinistra."""
    h, w = alpha.shape
    fh, fw = frame.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(fw, x + w), min(fh, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    a = alpha[y0 - y:y1 - y, x0 - x:x1 - x]
    col = rgb[y0 - y:y1 - y, x0 - x:x1 - x].copy()
    if rim is not None:
        # controluce: il primo pixel dentro il contorno, sul lato sinistro (verso il sole), si scalda
        pad = np.pad(alpha, ((0, 0), (2, 0)), constant_values=False)
        rimm = alpha & pad[:, 1:-1] & ~pad[:, :-2]
        dark = rgb.sum(-1) < 140                                   # non sugli occhi e sul naso
        rimm &= ~dark
        rimm = rimm[y0 - y:y1 - y, x0 - x:x1 - x]
        col[rimm] = snap(np.array([[rim]], np.uint8))[0, 0]
    frame[y0:y1, x0:x1][a] = col[a]


def shadow(frame: np.ndarray, cx: int, cy: int, rx: int, ry: int, k: float = 0.55) -> None:
    """Ombra a terra dithered (scacchiera sul bordo), riportata nella palette."""
    fh, fw = frame.shape[:2]
    ys, xs = np.mgrid[0:fh, 0:fw]
    d = ((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2
    core = d <= 0.6
    edge = (d > 0.6) & (d <= 1.0) & (((xs + ys) % 2) == 0)
    m = core | edge
    if m.any():
        frame[m] = snap((frame[m].astype(np.float32) * k + np.array([58, 24, 56]) * (1 - k) * 0.5).astype(np.uint8)[None])[0]
