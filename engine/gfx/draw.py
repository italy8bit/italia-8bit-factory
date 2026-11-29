"""Disegno diretto sul fotogramma nativo (livello grafico: HUD, banner, effetti).

Tutto a pixel interi, colori pieni, contorni scuri: stesso linguaggio della scena.
"""
from __future__ import annotations

import math

import numpy as np

from engine.px import hx
from . import font as F

INK = hx("#2a1018")
CREAM = hx("#fbf2dc")
CREAM_D = hx("#e4c8a4")
BROWN = hx("#6e3420")
BROWN_D = hx("#4e2218")
GOLD = hx("#f4c63c")
GOLD_L = hx("#fde680")
GOLD_D = hx("#b07414")
RED = hx("#cc3424")
RED_D = hx("#7a141c")
CORAL = hx("#f05a34")
WHITE = hx("#ffffff")
TEAL = hx("#1d5c63")
PLUM = hx("#3a1838")
PLUM_D = hx("#1e0810")
LCD_ON = hx("#7cff6a")
LCD_OFF = hx("#1d3a24")
LCD_BG = hx("#0c1a10")
BLUE = hx("#2a66aa")

KEY_COLORS = {"coral": CORAL, "gold": GOLD, "red": RED, "teal": hx("#48a09a"), "blue": hx("#4a88c4")}


def _clip(frame, x, y, h, w):
    H, W = frame.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return None
    return (slice(y0, y1), slice(x0, x1), slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))


def blit(frame, mask, x, y, color) -> None:
    c = _clip(frame, int(x), int(y), *mask.shape)
    if c is None:
        return
    fy, fx, my, mx = c
    frame[fy, fx][mask[my, mx]] = color


def dilate(mask, r=1, diag=True):
    m = np.pad(mask, r)
    out = np.zeros_like(m)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if not diag and abs(dx) + abs(dy) > r:
                continue
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def rect(frame, x0, y0, x1, y1, color) -> None:
    H, W = frame.shape[:2]
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1))
    if x1 > x0 and y1 > y0:
        frame[y0:y1, x0:x1] = color


def rrect_mask(w, h, r=2):
    m = np.ones((h, w), bool)
    for y in range(r):
        for x in range(r):
            if (r - x - 0.5) ** 2 + (r - y - 0.5) ** 2 > r * r:
                m[y, x] = m[y, w - 1 - x] = m[h - 1 - y, x] = m[h - 1 - y, w - 1 - x] = False
    return m


def disc_mask(r):
    d = 2 * r + 1
    yy, xx = np.mgrid[0:d, 0:d] - r
    return xx * xx + yy * yy <= r * r + r * 0.6


def ring_mask(r, thick=1):
    d = 2 * r + 1
    yy, xx = np.mgrid[0:d, 0:d] - r
    dd = np.sqrt(xx * xx + yy * yy)
    return (dd <= r + 0.5) & (dd > r + 0.5 - thick)


def line(frame, x0, y0, x1, y1, color, dashed=0) -> None:
    """Linea Bresenham da 1 pixel (dashed=N: N pixel accesi, N spenti)."""
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err, i = dx + dy, 0
    H, W = frame.shape[:2]
    while True:
        if (not dashed or (i // dashed) % 2 == 0) and 0 <= x0 < W and 0 <= y0 < H:
            frame[y0, x0] = color
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
        i += 1


def text(frame, x, y, s, color, font="sans", scale=1, outline=INK, shadow=True, align="left",
         spacing=1, lcd_off=None) -> int:
    """Scrive testo con contorno scuro e ombra. Restituisce la larghezza."""
    on, off = F.render_mask(s, font, scale, spacing)
    w = on.shape[1]
    if align == "center":
        x = x - w // 2
    elif align == "right":
        x = x - w
    x, y = int(x), int(y)
    if outline is not None:
        o = dilate(on, scale)
        if shadow:
            blit(frame, o, x - scale, y, outline)
        blit(frame, o, x - scale, y - scale, outline)
    if lcd_off is not None:
        blit(frame, off, x, y, lcd_off)
    blit(frame, on, x, y, color)
    return w


def tokens(s: str) -> list[list[tuple[str, bool]]]:
    """Parole con segmenti colorati: '*250°C*.' -> [[('250°C', True), ('.', False)]].
    Gli asterischi segnano la parola chiave; la punteggiatura resta attaccata."""
    words, key = [], False
    cur: list[tuple[str, bool]] = []
    buf = ""
    for ch in s:
        if ch == "*":
            if buf:
                cur.append((buf, key))
                buf = ""
            key = not key
        elif ch == " ":
            if buf:
                cur.append((buf, key))
                buf = ""
            if cur:
                words.append(cur)
                cur = []
        else:
            buf += ch
    if buf:
        cur.append((buf, key))
    if cur:
        words.append(cur)
    return words


def _word_w(word, font, scale):
    return F.measure("".join(t for t, _ in word), font, scale)


def wrap_tokens(words, width, font="sans", scale=1):
    space = F.measure(" ", font, scale) + scale
    lines, cur, cw = [], [], 0
    for wd in words:
        ww = _word_w(wd, font, scale)
        if cur and cw + space + ww > width:
            lines.append(cur)
            cur, cw = [], 0
        cw = cw + (space if cur else 0) + ww
        cur.append(wd)
    if cur:
        lines.append(cur)
    return lines


def line_width(words, font="sans", scale=1) -> int:
    space = F.measure(" ", font, scale) + scale
    return sum(_word_w(w, font, scale) for w in words) + space * max(0, len(words) - 1)


def rich_line(frame, x, y, words, color, key_color, font="sans", scale=1, align="left", outline=INK,
              shadow=True) -> int:
    """Una riga di parole; i segmenti chiave in key_color."""
    w = line_width(words, font, scale)
    if align == "center":
        x -= w // 2
    space = F.measure(" ", font, scale) + scale
    cx = x
    for wd in words:
        for seg, k in wd:
            text(frame, cx, y, seg, key_color if k else color, font, scale, outline, shadow)
            cx += F.measure(seg, font, scale) + scale
        cx += space - scale
    return w


def ease_out_back(x):
    x = min(max(x, 0.0), 1.0)
    return 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3
