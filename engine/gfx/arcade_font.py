"""Font pixel ARCADE per i titoli dei Reel (dalla scheda dell'utente): lettere molto bold, crema con bordo scuro e
ombra marcata; numeri e parole chiave con gradiente giallo-arancio a bande.

Ogni carattere è disegnato a mano su una griglia 6x7 ("#" = pieno). Il disegno viene ingrandito 2x (tratti di 2 pixel),
gli angoli esterni sono smussati di 1 pixel, poi si aggiungono bordo scuro, ombra e colore con Pillow/numpy.
Tutto in pixel nativi (1 pixel = 1 pixel del video a 270x480); il video poi ingrandisce 4x senza sfocare.

API:
  render(text, style="cream"|"gold", scale=1) -> immagine RGBA (Pillow)
  draw(frame, x, y, text, style, scale, align)  disegna su un fotogramma numpy (H, W, 3)
  sheet() -> scheda di prova (python3 -m engine.gfx.arcade_font -> output/font_arcade.png)
"""
from __future__ import annotations

import numpy as np
from PIL import Image

BLUE = [(0xb8, 0xde, 0xef), (0x7b, 0xbb, 0xdc), (0x49, 0x94, 0xc6)]   # sfondo blueprint (tavolozza)
BLUE_INK, BLUE_SHADOW = (0x20, 0x27, 0x55), (0x25, 0x49, 0x87)
INK = (39, 29, 25)            # bordo (#271D19)
SHADOW = (30, 14, 18)         # ombra
CREAM = [(255, 246, 228), (250, 236, 206), (232, 210, 172)]          # crema: luce, corpo, fondo
GOLD = [(254, 232, 120), (252, 200, 66), (246, 160, 52), (232, 110, 40)]  # gradiente giallo -> arancio

G = {}
def _g(ch, *rows):
    G[ch] = rows

_g("A", " #### ", "##  ##", "##  ##", "######", "##  ##", "##  ##", "##  ##")
_g("B", "##### ", "##  ##", "##  ##", "##### ", "##  ##", "##  ##", "##### ")
_g("C", " #### ", "##  ##", "##    ", "##    ", "##    ", "##  ##", " #### ")
_g("D", "##### ", "##  ##", "##  ##", "##  ##", "##  ##", "##  ##", "##### ")
_g("E", "######", "##    ", "##    ", "##### ", "##    ", "##    ", "######")
_g("F", "######", "##    ", "##    ", "##### ", "##    ", "##    ", "##    ")
_g("G", " #### ", "##  ##", "##    ", "## ###", "##  ##", "##  ##", " #####")
_g("H", "##  ##", "##  ##", "##  ##", "######", "##  ##", "##  ##", "##  ##")
_g("I", "######", "  ##  ", "  ##  ", "  ##  ", "  ##  ", "  ##  ", "######")
_g("J", "  ####", "    ##", "    ##", "    ##", "##  ##", "##  ##", " #### ")
_g("K", "##  ##", "## ## ", "####  ", "###   ", "####  ", "## ## ", "##  ##")
_g("L", "##    ", "##    ", "##    ", "##    ", "##    ", "##    ", "######")
_g("M", "##   ##", "### ###", "#######", "## # ##", "##   ##", "##   ##", "##   ##")
_g("N", "##  ##", "### ##", "######", "## ###", "##  ##", "##  ##", "##  ##")
_g("O", " #### ", "##  ##", "##  ##", "##  ##", "##  ##", "##  ##", " #### ")
_g("P", "##### ", "##  ##", "##  ##", "##### ", "##    ", "##    ", "##    ")
_g("Q", " #### ", "##  ##", "##  ##", "##  ##", "## ###", " #####", "    ##")
_g("R", "##### ", "##  ##", "##  ##", "##### ", "####  ", "## ## ", "##  ##")
_g("S", " #### ", "##  ##", "##    ", " #### ", "    ##", "##  ##", " #### ")
_g("T", "######", "  ##  ", "  ##  ", "  ##  ", "  ##  ", "  ##  ", "  ##  ")
_g("U", "##  ##", "##  ##", "##  ##", "##  ##", "##  ##", "##  ##", " #### ")
_g("V", "##  ##", "##  ##", "##  ##", "##  ##", "##  ##", " #### ", "  ##  ")
_g("W", "##   ##", "##   ##", "##   ##", "## # ##", "#######", "### ###", "##   ##")
_g("X", "##  ##", "##  ##", " #### ", "  ##  ", " #### ", "##  ##", "##  ##")
_g("Y", "##  ##", "##  ##", "##  ##", " #### ", "  ##  ", "  ##  ", "  ##  ")
_g("Z", "######", "    ##", "   ## ", "  ##  ", " ##   ", "##    ", "######")
_g("0", " #### ", "##  ##", "## ###", "######", "### ##", "##  ##", " #### ")
_g("1", "  ##  ", " ###  ", "####  ", "  ##  ", "  ##  ", "  ##  ", "######")
_g("2", " #### ", "##  ##", "    ##", "   ## ", "  ##  ", " ##   ", "######")
_g("3", " #### ", "##  ##", "    ##", "  ### ", "    ##", "##  ##", " #### ")
_g("4", "   ## ", "  ### ", " ## ##", "##  ##", "######", "    ##", "    ##")
_g("5", "######", "##    ", "##### ", "    ##", "    ##", "##  ##", " #### ")
_g("6", " #### ", "##    ", "##    ", "##### ", "##  ##", "##  ##", " #### ")
_g("7", "######", "    ##", "   ## ", "  ##  ", "  ##  ", "  ##  ", "  ##  ")
_g("8", " #### ", "##  ##", "##  ##", " #### ", "##  ##", "##  ##", " #### ")
_g("9", " #### ", "##  ##", "##  ##", " #####", "    ##", "    ##", " #### ")
_g("!", "##", "##", "##", "##", "##", "  ", "##")
_g("?", " #### ", "##  ##", "    ##", "   ## ", "  ##  ", "      ", "  ##  ")
_g("/", "    ##", "    ##", "   ## ", "  ##  ", " ##   ", "##    ", "##    ")
_g(".", "  ", "  ", "  ", "  ", "  ", "  ", "##")
_g(",", "  ", "  ", "  ", "  ", "  ", "##", "##", " #", " #")   # virgola con la codina sotto la riga (Giulio, 17/12)
_g(":", "  ", "##", "##", "  ", "##", "##", "  ")
_g(";", "  ", "##", "##", "  ", "##", "##", " #")
_g("'", "##", "##", " #", "  ", "  ", "  ", "  ")
_g('"', "## ##", "## ##", " #  #", "     ", "     ", "     ", "     ")
_g("-", "    ", "    ", "    ", "####", "    ", "    ", "    ")
_g("_", "      ", "      ", "      ", "      ", "      ", "      ", "######")
_g("(", "  ##", " ## ", "##  ", "##  ", "##  ", " ## ", "  ##")
_g(")", "##  ", " ## ", "  ##", "  ##", "  ##", " ## ", "##  ")
_g("[", "####", "##  ", "##  ", "##  ", "##  ", "##  ", "####")
_g("]", "####", "  ##", "  ##", "  ##", "  ##", "  ##", "####")
_g("{", "  ###", " ##  ", " ##  ", "##   ", " ##  ", " ##  ", "  ###")
_g("}", "###  ", "  ## ", "  ## ", "   ##", "  ## ", "  ## ", "###  ")
_g("@", " #### ", "##  ##", "## ###", "## ###", "## ## ", "##    ", " #####")
_g("#", " ## ## ", "#######", " ## ## ", " ## ## ", "#######", " ## ## ", "       ")
_g("%", "##   ##", "##  ## ", "   ##  ", "  ##   ", " ##    ", "##  ## ", "#   ## ")
_g("&", " ###  ", "## ## ", " ###  ", "###  #", "## ###", "##  ##", " #### ")
_g("+", "      ", "  ##  ", "  ##  ", "######", "  ##  ", "  ##  ", "      ")
_g("=", "     ", "     ", "#####", "     ", "#####", "     ", "     ")
_g("°", "### ", "# # ", "### ", "    ", "    ", "    ", "    ")
_g("·", "  ", "  ", "  ", "##", "  ", "  ", "  ")
_g("…", "        ", "        ", "        ", "        ", "        ", "        ", "## ## ##")
_g("Ñ", " ## ## ", "## ##  ", "##  ##", "### ##", "######", "## ###", "##  ##")
_g("Ë", "##  ##", "      ", "######", "##    ", "##### ", "##    ", "######")
_g(" ", "   ", "   ", "   ", "   ", "   ", "   ", "   ")
ACCENT = {"À": "A", "È": "E", "É": "E", "Ì": "I", "Ò": "O", "Ù": "U"}
CELL = 2                       # ogni casella del disegno = 2x2 pixel (tratti di 2 px)


def alto_accento() -> int:                             # pixel aggiunti sopra una parola accentata
    return 2 * CELL + 2 if CELL > 2 else 4


def glyph_mask(ch: str) -> np.ndarray:
    ch = ch.upper()
    rows = G.get(ACCENT.get(ch, ch), G["?"])
    w = max(len(r) for r in rows)
    m = np.array([[c == "#" for c in r.ljust(w)] for r in rows], bool)
    m = np.repeat(np.repeat(m, CELL, 0), CELL, 1)
    # smussa gli angoli esterni di 1 pixel: un pixel pieno con due lati vuoti adiacenti (sopra+sinistra, ecc.)
    p = np.pad(m, 1)
    up, dn, lf, rt = ~p[:-2, 1:-1], ~p[2:, 1:-1], ~p[1:-1, :-2], ~p[1:-1, 2:]
    corner = m & ((up & lf) | (up & rt) | (dn & lf) | (dn & rt))
    m = m & ~corner
    if ch in ACCENT:                                   # accento grave/acuto sopra la lettera
        acc = np.zeros((4, m.shape[1]), bool); c = m.shape[1] // 2
        acc[0, c - 1:c + 1] = True; acc[1, c:c + 2] = True
        if CELL > 2:                                   # lettere grandi (sottotitoli): accento in proporzione, due gradini
            q = CELL
            acc = np.zeros((alto_accento(), m.shape[1]), bool)
            acc[:q, c - q - 1:c + 1] = acc[q - 1:2 * q - 1, c - 1:c + q + 1] = True
        m = np.vstack([acc, m])
    return m


def _dilate(m: np.ndarray, r: int) -> np.ndarray:
    out = m.copy()
    for _ in range(r):
        g = out.copy()
        g[1:] |= out[:-1]; g[:-1] |= out[1:]; g[:, 1:] |= out[:, :-1]; g[:, :-1] |= out[:, 1:]
        g[1:, 1:] |= out[:-1, :-1]; g[1:, :-1] |= out[:-1, 1:]; g[:-1, 1:] |= out[1:, :-1]; g[:-1, :-1] |= out[1:, 1:]
        out = g
    return out


DISCENDE = {",": 2}           # righe (celle) sotto la linea di base


def text_mask(text: str, spacing: int = 2) -> np.ndarray:
    gl = [glyph_mask(c) for c in text]
    sotto = [DISCENDE.get(c, 0) * CELL for c in text]
    d = max(sotto)
    h = max(g.shape[0] - q for g, q in zip(gl, sotto)) + d
    w = sum(g.shape[1] for g in gl) + spacing * (len(gl) - 1)
    m = np.zeros((h, w), bool); x = 0
    for g, q in zip(gl, sotto):
        b = h - d + q
        m[b - g.shape[0]:b, x:x + g.shape[1]] = g; x += g.shape[1] + spacing
    return m


def render(text: str, style: str = "cream", scale: int = 1, outline: int = 2, shadow: int = 2) -> Image.Image:
    """Testo -> RGBA. style: 'cream' (titoli), 'gold' (numeri e parole chiave, gradiente a bande),
    'blue' (in tono sullo sfondo blueprint: azzurri chiari, contorno blu notte)."""
    m = text_mask(text)
    if scale > 1:
        m = np.repeat(np.repeat(m, scale, 0), scale, 1)
    o = outline * scale if scale > 1 else outline
    pad = o + shadow * max(1, scale) + 1
    M = np.pad(m, pad)
    edge = _dilate(M, o)
    sh = np.zeros_like(edge); s = shadow * max(1, scale)
    sh[s:, :] = edge[:-s, :]                                       # ombra marcata verso il basso
    H, W = M.shape
    img = np.zeros((H, W, 4), np.uint8)
    ink, shd = (BLUE_INK, BLUE_SHADOW) if style == "blue" else (INK, SHADOW)
    img[sh] = (*shd, 255)
    img[edge] = (*ink, 255)
    rows = np.nonzero(M.any(1))[0]; top, bot = rows.min(), rows.max()
    yy = (np.arange(H)[:, None] - top) / max(1, bot - top)          # 0 in alto .. 1 in basso, per le bande
    if style == "gold":
        band = np.clip((yy * len(GOLD)).astype(int), 0, len(GOLD) - 1)
        col = np.array(GOLD, np.uint8)[np.broadcast_to(band, (H, W))]
    else:
        band = np.where(yy < 0.18, 0, np.where(yy < 0.72, 1, 2))
        col = np.array(BLUE if style == "blue" else CREAM, np.uint8)[np.broadcast_to(band, (H, W))]
    img[M, :3] = col[M]; img[M, 3] = 255
    return Image.fromarray(img, "RGBA")


def draw(frame: np.ndarray, x: int, y: int, text: str, style: str = "cream", scale: int = 1, align: str = "left") -> int:
    im = np.asarray(render(text, style, scale))
    h, w = im.shape[:2]
    if align == "center":
        x -= w // 2
    elif align == "right":
        x -= w
    H, W = frame.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return w
    sub = im[y0 - y:y1 - y, x0 - x:x1 - x]
    a = sub[..., 3] > 0
    frame[y0:y1, x0:x1][a] = sub[..., :3][a]
    return w


def sheet(path: str = "output/font_arcade.png", k: int = 4) -> str:
    rows = [("ABCDEFGHIJKLM", "cream"), ("NOPQRSTUVWXYZ", "cream"), ("0123456789", "gold"),
            ("!?.,:;'\"-_()[]{}@#%&+=", "cream")]
    parts = [render(t, s) for t, s in rows]
    title = [render("HOW", "cream"), render("ITALIANS", "cream"), render("DRINK", "cream"), render("COFFEE", "gold")]
    W = max(max(p.width for p in parts), 270) + 16
    H = sum(p.height + 6 for p in parts) + 24 + 150
    bg = Image.new("RGBA", (W, H), (251, 242, 220, 255))
    y = 8
    for p in parts:
        bg.alpha_composite(p, ((W - p.width) // 2, y)); y += p.height + 6
    # esempio di titolo su fondo cielo/tetti come nella scheda
    ex = Image.new("RGBA", (W - 16, 140), (124, 200, 224, 255))
    ex_np = np.array(ex)
    for i, c in enumerate([(124, 200, 224), (188, 232, 244), (254, 235, 185), (236, 160, 110), (196, 88, 56)]):
        ex_np[i * 28:(i + 1) * 28, :, :3] = c
    ex = Image.fromarray(ex_np)
    ty = 6
    for t in title:
        ex.alpha_composite(t, ((ex.width - t.width) // 2, ty)); ty += t.height - 1
    bg.alpha_composite(ex, (8, y + 8))
    big = bg.resize((bg.width * k, bg.height * k), Image.NEAREST)
    big.convert("RGB").save(path)
    return path


if __name__ == "__main__":
    print(sheet())
