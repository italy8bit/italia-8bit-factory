"""Font bitmap originali, disegnati a mano pixel per pixel (nessun font protetto).

- SANS: 5x7 con minuscole, discendenti e lettere accentate italiane (HUD, sottotitoli, etichette)
- SERIF: serif pesante per i banner, ricavato dal SANS: aste raddoppiate (2x) e grazie da 1 pixel
- LCD: cifre a 7 segmenti con segmenti spenti visibili (contatori)

Ogni glifo è una maschera booleana; altezza riga SANS = 9 (7 + 2 di discendenti).
"""
from __future__ import annotations

import numpy as np

_SANS_RAW = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.",
    "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.####",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": "###|.#.|.#.|.#.|.#.|.#.|###",
    "J": "..###|...#.|...#.|...#.|#..#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#",
    "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.",
    "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####",
    "3": "####.|....#|....#|.###.|....#|....#|####.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
    "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": ".###.|#....|#....|####.|#...#|#...#|.###.",
    "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
    "9": ".###.|#...#|#...#|.####|....#|....#|.###.",
    "!": "#|#|#|#|#|.|#",
    "?": ".###.|#...#|....#|...#.|..#..|.....|..#..",
    ".": ".|.|.|.|.|.|#",
    ",": ".|.|.|.|.|.|#|#",
    ":": ".|.|#|.|.|#|.",
    ";": ".|.|#|.|.|#|#",
    "-": "...|...|...|###|...|...|...",
    "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
    "'": "#|#|.|.|.|.|.",
    "°": ".#.|#.#|.#.|...|...|...|...",
    "%": "##..#|##.#.|..#..|..#..|.#...|#.##.|#..##",
    "&": ".##..|#..#.|.##..|.#...|#.#.#|#..#.|.##.#",
    "/": "....#|...#.|...#.|..#..|.#...|.#...|#....",
    "(": ".#|#.|#.|#.|#.|#.|.#",
    ")": "#.|.#|.#|.#|.#|.#|#.",
    "@": ".###.|#...#|#.###|#.#.#|#.###|#....|.####",
    "#": ".#.#.|#####|.#.#.|.#.#.|.#.#.|#####|.#.#.",
    "_": ".....|.....|.....|.....|.....|.....|#####",
    " ": "..|..|..|..|..|..|..",
    # minuscole: righe 0-1 ascendenti/accenti, 2-6 corpo, 7-8 discendenti
    "a": ".....|.....|.###.|....#|.####|#...#|.####",
    "b": "#....|#....|####.|#...#|#...#|#...#|####.",
    "c": "....|....|.###|#...|#...|#...|.###",
    "d": "....#|....#|.####|#...#|#...#|#...#|.####",
    "e": ".....|.....|.###.|#...#|#####|#....|.###.",
    "f": "..##|.#..|###.|.#..|.#..|.#..|.#..",
    "g": ".....|.....|.####|#...#|#...#|#...#|.####|....#|.###.",
    "h": "#....|#....|#.##.|##..#|#...#|#...#|#...#",
    "i": "#|.|#|#|#|#|#",
    "j": "..#|...|.##|..#|..#|..#|..#|..#|##.",
    "k": "#...|#...|#..#|#.#.|##..|#.#.|#..#",
    "l": "#.|#.|#.|#.|#.|#.|.#",
    "m": ".....|.....|##.#.|#.#.#|#.#.#|#.#.#|#.#.#",
    "n": ".....|.....|#.##.|##..#|#...#|#...#|#...#",
    "o": ".....|.....|.###.|#...#|#...#|#...#|.###.",
    "p": ".....|.....|####.|#...#|#...#|#...#|####.|#....|#....",
    "q": ".....|.....|.####|#...#|#...#|#...#|.####|....#|....#",
    "r": "....|....|#.##|##..|#...|#...|#...",
    "s": ".....|.....|.####|#....|.###.|....#|####.",
    "t": ".#..|.#..|###.|.#..|.#..|.#..|..##",
    "u": ".....|.....|#...#|#...#|#...#|#..##|.##.#",
    "v": ".....|.....|#...#|#...#|#...#|.#.#.|..#..",
    "w": ".....|.....|#...#|#...#|#.#.#|#.#.#|.#.#.",
    "x": ".....|.....|#...#|.#.#.|..#..|.#.#.|#...#",
    "y": ".....|.....|#...#|#...#|#...#|#...#|.####|....#|.###.",
    "z": ".....|.....|#####|...#.|..#..|.#...|#####",
    "à": ".#...|..#..|.###.|....#|.####|#...#|.####",
    "è": ".#...|..#..|.###.|#...#|#####|#....|.###.",
    "é": "...#.|..#..|.###.|#...#|#####|#....|.###.",
    "ì": "#.|..|.#|.#|.#|.#|.#",
    "ò": ".#...|..#..|.###.|#...#|#...#|#...#|.###.",
    "ù": ".#...|..#..|#...#|#...#|#...#|#..##|.##.#",
    "È": "#....|.#...|#####|#....|####.|#....|#####",
    "í": ".#|#.|.#|.#|.#|.#|.#",
    "á": "...#.|..#..|.###.|....#|.####|#...#|.####",
    "ó": "...#.|..#..|.###.|#...#|#...#|#...#|.###.",
    "ú": "...#.|..#..|#...#|#...#|#...#|#..##|.##.#",
    "ñ": ".##.#|#.##.|.....|####.|#...#|#...#|#...#",
    "Ñ": ".##.#|#.##.|#...#|##..#|#.#.#|#..##|#...#",
    "ë": ".#.#.|.....|.###.|#...#|#####|#....|.###.",
    "Ë": ".#.#.|.....|#####|#....|####.|#....|#####",
    "·": ".|.|.|#|.|.|.",
    "…": ".....|.....|.....|.....|.....|.....|#.#.#",
}

SANS_H = 9          # altezza riga (7 + 2 discendenti)
SANS_CAP = 7


def _parse(raw: str, h: int) -> np.ndarray:
    rows = raw.split("|")
    w = max(len(r) for r in rows)
    m = np.zeros((h, w), bool)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            m[y, x] = ch == "#"
    return m


SANS: dict[str, np.ndarray] = {k: _parse(v, SANS_H) for k, v in _SANS_RAW.items()}


def _serifize(g: np.ndarray) -> np.ndarray:
    """Serif pesante: glifo 7 righe ingrandito 2x + grazie orizzontali di 1 pixel
    alle estremità delle aste verticali."""
    g = g[:SANS_CAP]
    # grassetto solo sulle aste verticali (pixel con un vicino sopra o sotto): 3 pixel;
    # diagonali e traverse restano a 2 pixel, così M, N, Z restano leggibili
    pad = np.pad(g, ((1, 1), (0, 0)))
    vert = g & (pad[:-2] | pad[2:])
    big = np.repeat(np.repeat(g, 2, 0), 2, 1)
    bv = np.repeat(np.repeat(vert, 2, 0), 2, 1)
    big = np.pad(big, ((0, 0), (0, 1)))
    big[:, 1:] |= np.pad(bv, ((0, 0), (0, 1)))[:, :-1]
    h, w = big.shape
    out = np.zeros((h, w + 2), bool)
    out[:, 1:-1] = big
    res = out.copy()
    for x in range(1, w + 1):
        col = out[:, x]
        for y in range(h):
            if not col[y]:
                continue
            top_end = (y == 0 or not col[y - 1]) and y + 2 < h and col[y + 1] and col[y + 2]
            bot_end = (y == h - 1 or not col[y + 1]) and y >= 2 and col[y - 1] and col[y - 2]
            if top_end or bot_end:
                # le grazie solo sui bordi esterni dell'asta (2 pixel di spessore)
                if not out[y, x - 1]:
                    res[y, x - 1] = True
                if not out[y, x + 1]:
                    res[y, x + 1] = True
    return res


SANS["="] = np.array([[0] * 5, [0] * 5, [1] * 5, [0] * 5, [1] * 5] + [[0] * 5] * 4, bool)   # segno uguale (LUX = LIGHT)
# asterisco vero (es. "f***" nei sottotitoli, 12/12/2026). Nei testi dell'HUD "*parola*" resta il colore accento:
# per far vedere l'asterisco come carattere si scrive "∗" (U+2217), che si disegna con questo stesso glifo.
SANS["*"] = SANS["∗"] = _parse("..#..|#.#.#|.###.|#.#.#|..#..|.....|.....", SANS_H)

SERIF: dict[str, np.ndarray] = {}
for _k, _g in SANS.items():
    if _k.isupper() or _k.isdigit() or _k in "!?.,:-+='°%&/@# È":
        SERIF[_k] = _serifize(_g)
SERIF[" "] = np.zeros((14, 5), bool)
SERIF_H = 14

# ---------------------------------------------------------------------------
# LCD a 7 segmenti (5x9), con segmenti spenti
# ---------------------------------------------------------------------------
_SEG = {
    "a": [(0, x) for x in (1, 2, 3)], "d": [(8, x) for x in (1, 2, 3)], "g": [(4, x) for x in (1, 2, 3)],
    "f": [(y, 0) for y in (1, 2, 3)], "b": [(y, 4) for y in (1, 2, 3)],
    "e": [(y, 0) for y in (5, 6, 7)], "c": [(y, 4) for y in (5, 6, 7)],
}
_DIGITS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
           "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", " ": "", "C": "afed",
           "E": "afged", "o": "gcde", "°": "abgf"}
LCD_H = 9


def _lcd(segs: str):
    on = np.zeros((9, 5), bool)
    off = np.zeros((9, 5), bool)
    for s, px in _SEG.items():
        for (y, x) in px:
            (on if s in segs else off)[y, x] = True
    return on, off


LCD = {k: _lcd(v) for k, v in _DIGITS.items()}
LCD[":"] = (np.array([[0], [0], [1], [0], [0], [0], [1], [0], [0]], bool), np.zeros((9, 1), bool))
LCD["."] = (np.array([[0]] * 8 + [[1]], bool), np.zeros((9, 1), bool))


# ---------------------------------------------------------------------------
# Impaginazione
# ---------------------------------------------------------------------------

def glyphs(font: dict, h: int, text: str):
    for ch in text:
        g = font.get(ch)
        if g is None:
            g = font.get(ch.upper()) if font is not SANS else font.get(ch.upper(), font["?"])
        if g is None:
            g = font["?"]
        yield ch, g


def measure(text: str, font: str = "sans", scale: int = 1, spacing: int = 1) -> int:
    f, h = FONTS[font]
    if font == "lcd":
        return sum(f.get(ch, f[" "])[0].shape[1] + spacing for ch in text) * scale - spacing * scale
    w = sum(g.shape[1] + spacing for _, g in glyphs(f, h, text))
    return max(0, w - spacing) * scale


FONTS = {"sans": (SANS, SANS_H), "serif": (SERIF, SERIF_H), "lcd": (LCD, LCD_H)}


def render_mask(text: str, font: str = "sans", scale: int = 1, spacing: int = 1):
    """Restituisce (maschera accesa, maschera spenta) della stringa. La spenta serve solo all'LCD."""
    f, h = FONTS[font]
    w = measure(text, font, 1, spacing)
    on = np.zeros((h, max(w, 1)), bool)
    off = np.zeros_like(on)
    x = 0
    for ch in text:
        if font == "lcd":
            a, b = f.get(ch, f[" "])
        else:
            _, a = next(glyphs(f, h, ch))
            b = None
        on[:a.shape[0], x:x + a.shape[1]] |= a
        if b is not None:
            off[:b.shape[0], x:x + b.shape[1]] |= b
        x += a.shape[1] + spacing
    if scale > 1:
        on = np.repeat(np.repeat(on, scale, 0), scale, 1)
        off = np.repeat(np.repeat(off, scale, 0), scale, 1)
    return on, off
