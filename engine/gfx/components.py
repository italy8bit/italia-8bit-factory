"""Componenti grafici: HUD, banner, badge, callout, parole-effetto, tachimetro,
anelli, onda d'urto, scintille, ellissi tratteggiate, firma, sottotitoli.

Ogni componente riceve `p` = avanzamento dell'animazione (0 = appena entrato) e
`out` = avanzamento dell'uscita (0 = presente, 1 = sparito) dove serve.
"""
from __future__ import annotations

import math

import numpy as np

from . import draw as D
from . import font as F

W, H = 270, 480
SAFE_TOP, SAFE_BOTTOM = 72, 384


# ---------------------------------------------------------------------------
# HUD in alto
# ---------------------------------------------------------------------------

def hud(frame, label: str, label_color, progress: float, counter: str, blink: bool = False) -> None:
    x0, y0, x1, y1 = 6, 6, W - 6, 26
    panel = D.rrect_mask(x1 - x0, y1 - y0, 3)
    D.blit(frame, D.dilate(panel, 1), x0 - 1, y0 - 1, D.INK)
    D.blit(frame, panel, x0, y0, D.PLUM)
    D.rect(frame, x0 + 2, y0 + 1, x1 - 2, y0 + 2, D.hx("#6a2448"))           # luce in alto
    # etichetta di stato
    if not blink:
        D.text(frame, x0 + 6, y0 + 6, label, label_color, "sans", shadow=False)
    # barra a segmenti (avanzamento del video)
    lw = 108
    bx, by, n = x0 + lw, y0 + 7, 10
    for i in range(n):
        sx = bx + i * 6
        on = (i + 0.5) / n <= progress
        D.rect(frame, sx - 1, by - 1, sx + 5, by + 7, D.INK)
        D.rect(frame, sx, by, sx + 4, by + 6, D.GOLD if on else D.hx("#5c1f2e"))
        if on:
            D.rect(frame, sx, by, sx + 4, by + 1, D.GOLD_L)
    # contatore LCD verde
    cw = F.measure(counter, "lcd") + 6
    cx1 = x1 - 5
    D.rect(frame, cx1 - cw - 1, y0 + 3, cx1 + 1, y1 - 3, D.INK)
    D.rect(frame, cx1 - cw, y0 + 4, cx1, y1 - 4, D.LCD_BG)
    D.text(frame, cx1 - 3, y0 + 6, counter, D.LCD_ON, "lcd", outline=None, align="right", lcd_off=D.LCD_OFF)


def speed_label(speed: float) -> tuple[str, np.ndarray]:
    if abs(speed - 1) < 1e-6:
        return "REAL SPEED", D.WHITE
    if speed < 1:
        return f"{int(round(1 / speed))}x SLOWER", D.hx("#80c8ff")
    return f"x{int(round(speed))} FASTER!", D.GOLD


# ---------------------------------------------------------------------------
# Banner titolo
# ---------------------------------------------------------------------------

def banner(frame, text: str, y: int, p: float, out: float = 0.0, key_color=None, shift: int = 0) -> None:
    """Carta crema, bordo marrone e oro, lati a righe rosse e bianche. Riga separata da '|'."""
    key_color = D.CORAL if key_color is None else key_color
    lines = [D.tokens(l) for l in text.split("|")]
    widths = [D.line_width(t, "serif") for t in lines]
    tw = max(widths)
    bw = min(W - 8 - 2 * shift, tw + 34)
    bh = len(lines) * (F.SERIF_H + 4) + 8
    # entrata: scende dall'alto con rimbalzo; uscita: risale
    off = int(round((1 - D.ease_out_back(p)) * -(bh + y + 4) + D.ease_out(out) * -(bh + y + 4)))
    x0 = (W - bw) // 2 + shift
    yy = y + off
    # ombra, bordo scuro, bordo marrone, filo d'oro, carta
    D.rect(frame, x0 + 2, yy + 3, x0 + bw + 2, yy + bh + 3, D.PLUM_D)
    D.rect(frame, x0 - 1, yy - 1, x0 + bw + 1, yy + bh + 1, D.INK)
    D.rect(frame, x0, yy, x0 + bw, yy + bh, D.BROWN)
    D.rect(frame, x0 + 2, yy + 2, x0 + bw - 2, yy + bh - 2, D.GOLD)
    D.rect(frame, x0 + 3, yy + 3, x0 + bw - 3, yy + bh - 3, D.CREAM)
    D.rect(frame, x0 + 3, yy + bh - 5, x0 + bw - 3, yy + bh - 3, D.CREAM_D)     # ombra della carta
    # lati a righe rosse e bianche (tende)
    for side in (0, 1):
        sx = x0 + 3 if side == 0 else x0 + bw - 12
        for k in range(9):
            col = D.RED if k % 2 == 0 else D.CREAM
            D.rect(frame, sx + k, yy + 3, sx + k + 1, yy + bh - 3, col)
        D.rect(frame, sx + (9 if side == 0 else -1), yy + 3, sx + (10 if side == 0 else 0), yy + bh - 3, D.BROWN)
    for i, toks in enumerate(lines):
        ty = yy + 6 + i * (F.SERIF_H + 4)
        D.rich_line(frame, W // 2 + shift, ty, toks, D.BROWN_D, key_color, "serif", align="center",
                    outline=D.CREAM_D, shadow=False)


# ---------------------------------------------------------------------------
# Badge capitolo
# ---------------------------------------------------------------------------

def badge(frame, cx: int, cy: int, number: str, p: float) -> None:
    r = int(round(13 * D.ease_out_back(p)))
    if r < 2:
        return
    D.blit(frame, D.disc_mask(r + 2), cx - r - 2, cy - r - 2 + 2, D.PLUM_D)
    D.blit(frame, D.disc_mask(r + 2), cx - r - 2, cy - r - 2, D.INK)
    D.blit(frame, D.disc_mask(r + 1), cx - r - 1, cy - r - 1, D.GOLD)
    D.blit(frame, D.ring_mask(r + 1), cx - r - 1, cy - r - 1, D.GOLD_D)
    D.blit(frame, D.disc_mask(r - 2), cx - r + 2, cy - r + 2, D.RED)
    hl = D.disc_mask(r - 2) & ~np.roll(np.roll(D.disc_mask(r - 2), 2, 0), 2, 1)
    D.blit(frame, hl, cx - r + 2, cy - r + 2, D.CORAL)
    if r >= 9:
        D.text(frame, cx, cy - 6, number, D.CREAM, "serif", align="center")


# ---------------------------------------------------------------------------
# Callout (etichetta con linguetta e linea guida)
# ---------------------------------------------------------------------------

def callout(frame, text: str, box_x: int, box_y: int, tx: int, ty: int, p: float,
            tab_color=None, out: float = 0.0) -> None:
    if p <= 0 or out >= 1:
        return
    tab_color = D.GOLD if tab_color is None else tab_color
    tw = F.measure(text, "sans")
    bw, bh = tw + 14, 15
    # linea guida che si allunga, poi la scatola che si apre
    lp = min(1.0, p * 2)
    lx = box_x + (bw // 2 if tx > box_x + bw else (0 if tx < box_x else bw // 2))
    ly = box_y + (bh if ty > box_y + bh else 0)
    ex, ey = lx + (tx - lx) * lp, ly + (ty - ly) * lp
    D.line(frame, lx, ly + 1, ex, ey + 1, D.INK)
    D.line(frame, lx, ly, ex, ey, D.CREAM)
    if lp >= 1:
        D.rect(frame, tx - 2, ty - 2, tx + 3, ty + 3, D.INK)
        D.rect(frame, tx - 1, ty - 1, tx + 2, ty + 2, tab_color)
    bp = D.ease_out_back(max(0.0, p * 2 - 0.6))
    if bp <= 0.05:
        return
    cw = max(4, int(bw * min(bp, 1.15)))
    x0 = box_x + (bw - cw) // 2
    D.rect(frame, x0 + 1, box_y + 2, x0 + cw + 2, box_y + bh + 2, D.PLUM_D)
    D.rect(frame, x0 - 1, box_y - 1, x0 + cw + 1, box_y + bh + 1, D.INK)
    D.rect(frame, x0, box_y, x0 + cw, box_y + bh, D.CREAM)
    D.rect(frame, x0, box_y + bh - 2, x0 + cw, box_y + bh, D.CREAM_D)
    D.rect(frame, x0, box_y, x0 + 5, box_y + bh, tab_color)
    D.rect(frame, x0 + 5, box_y, x0 + 6, box_y + bh, D.INK)
    if bp >= 0.85:
        D.text(frame, x0 + 9, box_y + 4, text, D.BROWN_D, "sans", outline=None)


# ---------------------------------------------------------------------------
# Effetti
# ---------------------------------------------------------------------------

def effect_word(frame, word: str, cx: int, cy: int, p: float, color=None) -> None:
    """POP!, CLICK!, x2: appare grande (3x) e si assesta a 2x, con raggi attorno."""
    if p <= 0 or p >= 1:
        return
    color = D.GOLD if color is None else color
    scale = 3 if p < 0.12 else 2
    shake = (1 if int(p * 30) % 2 else -1) if p < 0.25 else 0
    # raggi
    n, r0 = 10, 18 + int(p * 30)
    for k in range(n):
        a = k * 2 * math.pi / n + 0.2
        D.line(frame, cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 0.8,
               cx + math.cos(a) * (r0 + 8), cy + math.sin(a) * (r0 + 8) * 0.8, D.CREAM if k % 2 else D.GOLD_L)
    on, _ = F.render_mask(word, "serif", 1)
    on = np.repeat(np.repeat(on, scale // 1, 0), scale // 1, 1) if scale > 1 else on
    h, w = on.shape
    x, y = cx - w // 2 + shake, cy - h // 2
    D.blit(frame, D.dilate(on, 2), x - 2, y - 2 + 2, D.PLUM_D)
    D.blit(frame, D.dilate(on, 2), x - 2, y - 2, D.INK)
    D.blit(frame, D.dilate(on, 1), x - 1, y - 1, D.WHITE)
    D.blit(frame, on, x, y, color)
    lower = on.copy()
    lower[: h * 2 // 3] = False
    D.blit(frame, lower, x, y, D.CORAL if color is D.GOLD else D.GOLD_D)


def rings(frame, cx, cy, p, n=3, color=None, max_r=46, squash=0.8) -> None:
    """Anelli concentrici che si espandono (calore, impatto)."""
    color = D.GOLD if color is None else color
    for k in range(n):
        q = p * 1.4 - k * 0.18
        if 0 < q < 1:
            r = int(6 + q * max_r)
            _ellipse_outline(frame, cx, cy, r, r * squash, D.CORAL if k % 2 else color, dashed=0)


def shockwave(frame, cx, cy, p, max_r=70) -> None:
    """Cerchio d'urto bianco che si allarga e si assottiglia."""
    if not 0 < p < 1:
        return
    r = int(4 + D.ease_out(p) * max_r)
    thick = 3 if p < 0.4 else (2 if p < 0.7 else 1)
    for t in range(thick):
        _ellipse_outline(frame, cx, cy, r - t, (r - t) * 0.85, D.WHITE)


def burst(frame, cx, cy, p, n=14, seed=1, spread=50) -> None:
    """Particelle e scintille che esplodono dal punto."""
    if not 0 < p < 1:
        return
    rng = np.random.default_rng(seed)
    ang = rng.uniform(0, 2 * math.pi, n)
    sp = rng.uniform(0.5, 1.0, n) * spread
    for a, s_ in zip(ang, sp):
        d = D.ease_out(p) * s_
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * 0.85 + p * p * 12
        if p < 0.6:
            for dd in (-1, 0, 1):
                _px(frame, x + dd, y, D.GOLD_L)
                _px(frame, x, y + dd, D.GOLD_L)
            _px(frame, x, y, D.WHITE)
        else:
            _px(frame, x, y, D.GOLD)


def dashed_ellipse(frame, cx, cy, rx, ry, phase, color=None) -> None:
    color = D.CREAM if color is None else color
    n = max(24, int((rx + ry) * 1.6))
    for i in range(n):
        if (i + int(phase * 8)) % 6 < 3:
            a = i * 2 * math.pi / n
            _px(frame, cx + math.cos(a) * rx, cy + math.sin(a) * ry + 1, D.INK)
            _px(frame, cx + math.cos(a) * rx, cy + math.sin(a) * ry, color)


def speedometer(frame, cx, cy, value: float, label: str, p: float = 1.0, r: int = 26) -> None:
    """Tachimetro a lancetta (value 0..1) con numero LCD sotto."""
    if p <= 0:
        return
    rr = max(4, int(r * D.ease_out_back(p)))
    D.blit(frame, D.disc_mask(rr + 2), cx - rr - 2, cy - rr - 2, D.INK)
    D.blit(frame, D.disc_mask(rr + 1), cx - rr - 1, cy - rr - 1, D.GOLD_D)
    D.blit(frame, D.disc_mask(rr - 1), cx - rr + 1, cy - rr + 1, D.CREAM)
    # settore rosso alle alte temperature
    a0, a1 = math.pi * 0.75, math.pi * 2.25
    for k in range(13):
        a = a0 + (a1 - a0) * k / 12
        hot = k >= 9
        D.line(frame, cx + math.cos(a) * (rr - 3), cy + math.sin(a) * (rr - 3),
               cx + math.cos(a) * (rr - (7 if k % 3 == 0 else 5)), cy + math.sin(a) * (rr - (7 if k % 3 == 0 else 5)),
               D.RED if hot else D.BROWN_D)
    a = a0 + (a1 - a0) * min(max(value, 0), 1)
    D.line(frame, cx + 1, cy + 1, cx + math.cos(a) * (rr - 6) + 1, cy + math.sin(a) * (rr - 6) + 1, D.INK)
    D.line(frame, cx, cy, cx + math.cos(a) * (rr - 6), cy + math.sin(a) * (rr - 6), D.RED)
    D.blit(frame, D.disc_mask(2), cx - 2, cy - 2, D.INK)
    D.blit(frame, D.disc_mask(1), cx - 1, cy - 1, D.GOLD)
    lw = F.measure(label, "lcd") + 8
    D.rect(frame, cx - lw // 2 - 1, cy + rr + 2, cx + lw // 2 + 1, cy + rr + 16, D.INK)
    D.rect(frame, cx - lw // 2, cy + rr + 3, cx + lw // 2, cy + rr + 15, D.LCD_BG)
    D.text(frame, cx, cy + rr + 5, label, D.LCD_ON, "lcd", outline=None, align="center", lcd_off=D.LCD_OFF)


def lcd_counter(frame, x, y, value: str, p: float = 1.0, unit: str = "") -> None:
    """Contatore LCD grande (2x) con unità in sans."""
    if p <= 0:
        return
    on, off = F.render_mask(value, "lcd", 2)
    uw = F.measure(unit, "sans") + 4 if unit else 0
    w, h = on.shape[1] + 10 + uw, on.shape[0] + 8
    x0 = int(x - w // 2)
    D.rect(frame, x0 - 1, y - 1, x0 + w + 1, y + h + 1, D.INK)
    D.rect(frame, x0, y, x0 + w, y + h, D.LCD_BG)
    D.rect(frame, x0, y, x0 + w, y + 1, D.hx("#2a4c30"))
    D.blit(frame, off, x0 + 5, y + 4, D.LCD_OFF)
    D.blit(frame, on, x0 + 5, y + 4, D.LCD_ON)
    if unit:
        D.text(frame, x0 + 5 + on.shape[1] + 4, y + h - 13, unit, D.LCD_ON, "sans", outline=None)


def _px(frame, x, y, color):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        frame[y, x] = color


def _ellipse_outline(frame, cx, cy, rx, ry, color, dashed=0):
    n = max(16, int((rx + ry) * 3))
    for i in range(n):
        if dashed and (i // dashed) % 2:
            continue
        a = i * 2 * math.pi / n
        _px(frame, cx + math.cos(a) * rx, cy + math.sin(a) * ry, color)


# ---------------------------------------------------------------------------
# Firma e sottotitoli
# ---------------------------------------------------------------------------

def signature(frame, handle: str = "@8bititaly") -> None:
    D.text(frame, 7, H - 15, handle, D.CREAM, "sans")


def subtitle(frame, s: str, p: float = 1.0, key_color=None, y: int = 398, scale: int = 2) -> None:
    """Sottotitolo nella zona bassa libera (y 384-460), font a 2x per la lettura su telefono.
    La parola chiave va tra asterischi. Le parole compaiono una alla volta."""
    if p <= 0:
        return
    key_color = D.GOLD if key_color is None else key_color
    words = D.tokens(s)
    lines = D.wrap_tokens(words, W - 28, "sans", scale)
    if len(lines) == 2:                        # righe bilanciate: la più stretta larghezza con 2 righe
        width = W - 28
        while width > 40 and len(D.wrap_tokens(words, width - 4, "sans", scale)) == 2:
            width -= 4
        lines = D.wrap_tokens(words, width, "sans", scale)
    if len(lines) > 2 and scale > 1:
        return subtitle(frame, s, p, key_color, y, 1)
    total = sum(len(l) for l in lines)
    shown = max(1, int(math.ceil(total * min(1.0, p * 3))))
    lh = 9 * scale + 2
    bw = max(D.line_width(l, "sans", scale) for l in lines) + 12
    bh = len(lines) * lh + 4
    x0 = (W - bw) // 2
    D.rect(frame, x0 - 1, y - 1, x0 + bw + 1, y + bh + 1, D.INK)
    D.rect(frame, x0, y, x0 + bw, y + bh, D.PLUM_D)
    D.rect(frame, x0 + 1, y + 1, x0 + bw - 1, y + 2, D.PLUM)
    k = 0
    for i, ln in enumerate(lines):
        vis = ln[:max(0, shown - k)]
        k += len(ln)
        if not vis:
            continue
        lw = D.line_width(ln, "sans", scale)
        D.rich_line(frame, W // 2 - lw // 2, y + 4 + i * lh, vis, D.CREAM, key_color, "sans", scale,
                    shadow=False)


# ---------------------------------------------------------------------------
# Titolo grande pop-up (prima scena)
# ---------------------------------------------------------------------------

def title_card(frame, text: str, y: int, p: float, out: float = 0.0, key_color=None) -> None:
    """Titolo in caratteri pixel pesanti, una riga dopo l'altra ('|' va a capo, *parola* in oro).
    Ogni riga entra con un pop (ease-out-back, ingrandimento nearest) ed esce verso l'alto.
    La riga più corta viene scritta più grande: il blocco resta largo quanto lo schermo."""
    if p <= 0 or out >= 1:
        return
    key_color = D.GOLD if key_color is None else key_color
    rows = text.split("|")
    yy = y
    for i, row in enumerate(rows):
        toks = D.tokens(row)
        plain = " ".join("".join(seg for seg, _ in w) for w in toks)
        key = any(k for w in toks for _, k in w)
        on, _ = F.render_mask(plain, "serif", 1)
        scale = max(1, min(3, (W - 24) // max(on.shape[1], 1)))
        on = np.repeat(np.repeat(on, scale, 0), scale, 1)
        h, w = on.shape
        q = (p - i * 0.35) / 0.9                          # ingresso a cascata (in battute)
        if q > 0:
            k = D.ease_out_back(min(1.0, q)) * (1 - D.ease_out(min(1.0, out)))
            if k > 0.05:
                hh, ww = max(1, int(round(h * k))), max(1, int(round(w * k)))
                iy = (np.arange(hh) * h / hh).astype(int)
                ix = (np.arange(ww) * w / ww).astype(int)
                m = on[iy][:, ix]
                x0, y0 = W // 2 - ww // 2, yy + h // 2 - hh // 2 - int(30 * D.ease_out(min(1.0, out)))
                t3 = max(1, scale // 2 + 1)
                D.blit(frame, D.dilate(m, t3 + 1), x0 - t3 - 1, y0 - t3 + 2, D.PLUM_D)     # ombra
                D.blit(frame, D.dilate(m, t3 + 1), x0 - t3 - 1, y0 - t3 - 1, D.INK)       # contorno spesso
                D.blit(frame, D.dilate(m, 1), x0 - 1, y0 - 1, D.WHITE)                    # filo bianco
                col = key_color if key else D.CREAM
                D.blit(frame, m, x0, y0, col)
                lower = m.copy()
                lower[: hh * 3 // 5] = False                                            # banda in basso più scura
                D.blit(frame, lower, x0, y0, D.CORAL if key else D.CREAM_D)
        yy += h + 8
