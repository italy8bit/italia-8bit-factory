"""Santa Lucia: pezzi comuni a tutte le scene (il video si fa A PEZZI, poi si uniscono).

Ogni scena e' un file tools/santa_lucia_<luogo>.py con la sua durata; qui ci sono:
- sprite chibi a 2x (circa il 17% della larghezza) disegnati sopra il mondo 3D nei punti anchors();
- cartello di testo a 2x (y 522) con comparsa e uscita a dither Bayer;
- stelline attorno a Lucia per tutta la scena (piu' fitte nella tenuta eroe);
- neve che cade, sbuffi di particelle, punto di domanda, "z" del sonno;
- render(): mondo 3D -> stabilizzatore (spento nello switch) -> grafica -> MP4 + foglio di contatto.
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
from engine.px import BAYER4, hx
from engine.stabilize import Deflicker
from engine.video import VideoWriter, probe

W, H, K, FPS = 360, 640, 2, 30
FEET_ROW = 37
_yy, _xx = np.mgrid[0:H, 0:W]
BAY = BAYER4[_yy % 4, _xx % 4]


def ramp(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def ease_out(u):
    return 1 - (1 - u) ** 3


def scale_sprite(img, k):
    """Ingrandimento nearest: k intero (2 = Lucia) o 1,5 (comparse: piu' piccole di Lucia)."""
    h, w = img.shape[:2]
    ry = (np.arange(int(round(h * k))) / k).astype(int)
    rx = (np.arange(int(round(w * k))) / k).astype(int)
    return img[ry][:, rx]


# MONTAGGIO del video da 60 s (testo v6): pezzo -> durata. L'inizio di ogni pezzo nel video intero viene da qui.
PIECES = [("venezia", 4.5), ("borgo", 8.0), ("siracusa", 13.3), ("leggende", 10.7), ("sole", 5.5),
          ("palermo", 8.0), ("viaggio", 5.0), ("finale", 14.4)]       # 12/12 sera: Venezia all'inizio
TOTAL = sum(d for _, d in PIECES)


def start(name):
    out = 0.0
    for n, d in PIECES:
        if n == name:
            return out
        out += d
    raise KeyError(name)


def progress(name, t):
    return (start(name) + t) / TOTAL


NOW = [0.0]          # tempo del fotogramma in corso (lo aggiorna render): serve al "respiro" delle comparse


def alive(fx, k):
    """Comparse VIVE: ogni comparsa (scala diversa da Lucia) respira/dondola di 1 px, ognuna col suo ritmo."""
    if k == K:
        return 0
    ph = (int(fx) * 37 % 100) / 100
    return 1 if math.sin(2 * math.pi * (NOW[0] / 0.9 + ph)) > 0.2 else 0


def put_sprite(fr, sprite, fx, fy, clip=None, dy=0, k=K, still=False):
    """Sprite (rgb, alpha) a scala k (2 = Lucia) con i piedi (riga FEET_ROW) nel punto (fx, fy).
    clip = (x0, y0, x1, y1): disegna solo dentro il rettangolo (es. il bambino dentro la finestra)."""
    img, a = sprite
    if not still:
        dy += alive(fx, k)
    big, ba = scale_sprite(img, k), scale_sprite(a, k)
    x0, y0 = int(round(fx)) - ba.shape[1] // 2, int(round(fy)) - int(round(FEET_ROW * k)) + dy
    cx0, cy0, cx1, cy1 = clip if clip else (0, 0, W, H)
    cx0, cy0, cx1, cy1 = max(cx0, 0), max(cy0, 0), min(cx1, W), min(cy1, H)
    sx0, sy0 = max(x0, cx0), max(y0, cy0)
    sx1, sy1 = min(x0 + ba.shape[1], cx1), min(y0 + ba.shape[0], cy1)
    if sx1 <= sx0 or sy1 <= sy0:
        return x0, y0
    m = ba[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0]
    reg = fr[sy0:sy1, sx0:sx1]
    reg[m] = big[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0][m]
    return x0, y0


# Stili del cartello di testo (12/12 sera: prove "natalizie"). CARD_STYLE sceglie quello usato nel video.
CARD_STYLES = {
    "prugna":   dict(box="#4a1838", rim="#6a2448", shadow="#2a0c20", txt="#fff6e0", key="#ffd23c"),           # quello di prima
    "rosso":    dict(box="#b8202c", rim="#e04848", shadow="#5a0c14", txt="#fff6ec", key="#ffd23c", border="#ffd23c",
                     snow=True),                                                                             # rosso Natale + neve
    "abete":    dict(box="#1e5a32", rim="#2f7a44", shadow="#0c2a16", txt="#fff6ec", key="#ff5a5a", border="#ffd23c",
                     holly=True),                                                                            # verde abete + agrifoglio
    "zucchero": dict(box="#fff6ec", rim="#ffffff", shadow="#7a1420", txt="#8a1020", key="#1e7a3a", border="candy",
                     outline="#fff6ec"),                                                                     # bastoncino di zucchero
    "notte":    dict(box="#1a2a6a", rim="#2a44a0", shadow="#0a1030", txt="#ffffff", key=["#ff4a4a", "#4ad86a", "#ffd23c"],
                     border="#ffd23c", lights=True),                                                         # blu notte + lucine colorate
}
_NOTTE = CARD_STYLES["notte"]
CARD_STYLES.update({                                        # 12/12 sera: varianti della 5 (piu' grandi, neve, lucine)
    "5A_grande":  dict(_NOTTE, pad=4, lh=2, lights="top"),
    "5B_neve":    dict(_NOTTE, pad=4, lh=2, snow=True, lights="bottom"),
    "5C_lucine":  dict(_NOTTE, pad=5, lh=2, lights="all"),
    "5D_festa":   dict(_NOTTE, pad=5, lh=2, snow="frame", snow_h=5, lights="sag", flakes=True, bulb=1, step=14),
    "5E_grande_festa": dict(_NOTTE, pad=7, lh=3, snow="frame", snow_h=6, lights="all", flakes=True, bulb=1, step=15),
})
CARD_STYLE = ["5B_neve"]                                  # scelto il 12/12 sera


def _box(layer, x0, y, bw, bh, st):
    """Riquadro del cartello (ombra, contorno, bordo, fondo) nello stile st."""
    hx_ = D.hx
    D.rect(layer, x0 + 2, y + 3, x0 + bw + 2, y + bh + 3, hx_(st["shadow"]))
    D.rect(layer, x0 - 1, y - 1, x0 + bw + 1, y + bh + 1, D.INK)
    bd = st.get("border")
    if bd == "candy":                                       # bordo a strisce bianche e rosse
        for k in range(-bh, bw + bh, 6):
            for d in range(3):
                for yy in (y, y + 1, y + bh - 2, y + bh - 1):
                    xx = x0 + k + d + (yy - y)
                    if x0 <= xx < x0 + bw:
                        D.rect(layer, xx, yy, xx + 1, yy + 1, hx_("#d0202c"))
        D.rect(layer, x0, y + 2, x0 + bw, y + bh - 2, hx_(st["box"]))
        for xx in (x0, x0 + 1, x0 + bw - 2, x0 + bw - 1):
            for yy in range(y, y + bh):
                if ((yy - y) // 3) % 2 == 0:
                    D.rect(layer, xx, yy, xx + 1, yy + 1, hx_("#d0202c"))
                else:
                    D.rect(layer, xx, yy, xx + 1, yy + 1, hx_("#ffffff"))
    elif bd:
        D.rect(layer, x0, y, x0 + bw, y + bh, hx_(bd))
        D.rect(layer, x0 + 2, y + 2, x0 + bw - 2, y + bh - 2, hx_(st["box"]))
        D.rect(layer, x0 + 2, y + 2, x0 + bw - 2, y + 3, hx_(st["rim"]))
    else:
        D.rect(layer, x0, y, x0 + bw, y + bh, hx_(st["box"]))
        D.rect(layer, x0 + 1, y + 1, x0 + bw - 1, y + 2, hx_(st["rim"]))


def _deco(layer, x0, y, bw, bh, st):
    """Decorazioni natalizie del riquadro: neve, agrifoglio, fiocchi, lucine."""
    hx_ = D.hx
    if st.get("snow") == "frame":                           # cumuli di neve sotto, agli angoli in basso
        for xx in range(x0 - 3, x0 + bw + 3):
            h = 2 + int(1.5 * (1 + math.sin(xx * 0.31 + 1) * math.sin(xx * 0.13)))
            if xx < x0 + 14 or xx > x0 + bw - 14:
                h += 2
            D.rect(layer, xx, y + bh + 1 - h, xx + 1, y + bh + 2, hx_("#ffffff"))
            D.rect(layer, xx, y + bh - h, xx + 1, y + bh + 1 - h, D.INK)
            D.rect(layer, xx, y + bh + 2, xx + 1, y + bh + 3, D.INK)
    if st.get("snow"):                                      # neve che cola dal bordo di sopra
        for xx in range(x0 - 1, x0 + bw + 1):
            h = st.get("snow_h", 4) + int(2.5 * (1 + math.sin(xx * 0.45) * math.sin(xx * 0.17)))
            D.rect(layer, xx, y - 5, xx + 1, y - 5 + h, hx_("#ffffff"))
            D.rect(layer, xx, y - 6, xx + 1, y - 5, D.INK)
            D.rect(layer, xx, y - 5 + h, xx + 1, y - 4 + h, hx_("#b8d4ec"))
    if st.get("holly"):                                     # agrifoglio sugli angoli
        for cx, cy in ((x0 + 1, y + 1), (x0 + bw - 1, y + 1)):
            for dx, dy in ((-9, -3), (2, -3)):
                D.rect(layer, cx + dx - 1, cy + dy - 1, cx + dx + 8, cy + dy + 4, D.INK)
                D.rect(layer, cx + dx, cy + dy, cx + dx + 7, cy + dy + 3, hx_("#3aa050"))
                D.rect(layer, cx + dx + 1, cy + dy + 1, cx + dx + 6, cy + dy + 2, hx_("#1e6a32"))
            for dx in (-3, 1):
                D.rect(layer, cx + dx - 1, cy - 7, cx + dx + 4, cy - 2, D.INK)
                D.rect(layer, cx + dx, cy - 6, cx + dx + 3, cy - 3, hx_("#e02020"))
                D.rect(layer, cx + dx, cy - 6, cx + dx + 1, cy - 5, hx_("#ffb0b0"))
    if st.get("flakes"):                                    # fiocchi di neve agli angoli
        for k, (cx, cy) in enumerate(((x0 - 9, y + bh // 2), (x0 + bw + 8, y + bh // 2))):
            tw = (int(NOW[0] * 3) + k) % 2
            r = 5
            for pass_ in (0, 1):
                for d in range(-r, r + 1):
                    a = abs(d)
                    for px, py in ((cx + d, cy), (cx, cy + d)) + (((cx + d, cy + d), (cx + d, cy - d)) if a < r - 1 else ()):
                        if pass_ == 0:
                            D.rect(layer, px - 1, py - 1, px + 2, py + 2, D.INK)
                        else:
                            D.rect(layer, px, py, px + 1, py + 1, hx_("#ffffff") if (tw or a < 3) else hx_("#b8d4ec"))
    lights = st.get("lights")
    if lights:                                              # lucine di Natale su un filo verde
        cols = ["#ff4a4a", "#4ad86a", "#ffd23c", "#4ac8ff", "#ff8ad8"]
        if lights is True:
            lights = "top"
        pts, wire = [], []
        if lights in ("top", "all", "sag"):
            ys = y - 2
            for xx in range(x0 - 2, x0 + bw + 2):
                yy = ys + (int(round(6 * math.sin(math.pi * ((xx - x0 + 2) % 40) / 40))) - 4 if lights == "sag" else 0)
                wire.append((xx, yy))
            pts += [(xx, yy) for xx, yy in wire[6:-3:st.get("step", 12)]]
        if lights in ("all", "bottom"):
            row = [(xx, y + bh + 1) for xx in range(x0 - 2, x0 + bw + 2)]
            wire += row
            pts += row[6:-3:st.get("step", 12)]
        if lights == "all":
            for xx in (x0 - 2, x0 + bw + 1):
                col = [(xx, yy) for yy in range(y - 2, y + bh + 2)]
                wire += col
                pts += col[8:-5:st.get("step", 12)]
        for xx, yy in wire:
            D.rect(layer, xx, yy, xx + 1, yy + 1, hx_("#1e4a22"))
        for k, (xx, yy) in enumerate(pts):
            on = (int(NOW[0] * 4) + k) % 5 != 0
            b = st.get("bulb", 0)                           # lampadine piu' grandi (b = 1)
            D.rect(layer, xx - 2 - b, yy - 1, xx + 3 + b, yy + 6 + 2 * b, D.INK)
            D.rect(layer, xx - 1 - b, yy, xx + 2 + b, yy + 5 + 2 * b, hx_(cols[k % 5]) if on else hx_("#5a5a6a"))
            D.rect(layer, xx - 1 - b, yy, xx - b + b, yy + 1 + b, hx_("#ffffff"))
            D.rect(layer, xx - 1, yy - 1, xx + 2, yy, hx_("#8a8a8a"))
            if on and b:                                    # alone di luce attorno
                for gx, gy in ((xx - 4 - b, yy + 3), (xx + 5 + b, yy + 3), (xx, yy + 9 + 2 * b)):
                    D.rect(layer, gx, gy, gx + 1, gy + 1, hx_(cols[k % 5]))


BANNER_STYLE = dict(pad=6, snow=True, snow_h=5, lights="bottom", bulb=1, step=14)   # titoli in alto (12/12, Giulio)


def banner(f, text, y=40, p=1.0, out=0.0, style=None):
    """TITOLO in alto nello stesso stile dei sottotitoli (blu, bordo d'oro, neve, lucine) ma piu' importante:
    riquadro piu' largo, prima riga GRANDE (sans 3x, bianca), seconda riga in serif oro. Entra dall'alto con
    un rimbalzo (p 0..1), esce risalendo (out 0..1). Righe separate da '|', parole chiave tra *asterischi*."""
    if p <= 0:
        return
    st = dict(CARD_STYLES[style or CARD_STYLE[0]], **BANNER_STYLE)
    hx_ = D.hx
    parts = text.split("|")
    big, small = D.tokens(parts[0].replace("*", "")), D.tokens(parts[1]) if len(parts) > 1 else None
    pad = st["pad"]
    w1 = D.line_width(big, "sans", 3)
    w2 = D.line_width(small, "serif") if small else 0
    bw = min(W - 20, max(w1, w2, 200) + 28 + 2 * pad)
    bh = 21 + (18 if small else 0) + 8 + 2 * pad
    x0 = (W - bw) // 2
    off = int(round((1 - D.ease_out_back(p)) * -(bh + y + 12) + D.ease_out(out) * -(bh + y + 12)))
    yy = y + off
    _box(f, x0, yy, bw, bh, st)
    ty = yy + 4 + pad
    D.rich_line(f, W // 2, ty, big, hx_(st["txt"]), hx_(st["txt"]), "sans", 3, align="center", shadow=False)
    if small:
        D.rich_line(f, W // 2, ty + 25, small, hx_("#ffd23c"), hx_("#ffd23c"), "serif", align="center",
                    shadow=False)
    _deco(f, x0, yy, bw, bh, st)


def card(f, s, vis, y=522, style=None):
    """Cartello di testo (fino a 3 righe a 2x). vis 0..1: comparsa/uscita a dither Bayer."""
    if vis <= 0:
        return
    st = CARD_STYLES[style or CARD_STYLE[0]]
    hx_ = D.hx
    layer = f.copy()
    toks = D.tokens(s)
    pad = st.get("pad", 0)                                  # riquadro piu' grande (margine in piu')
    lines = D.wrap_tokens(toks, W - 40 - 2 * pad, "sans", 2)
    lh = 20 + st.get("lh", 0)
    bw = max(D.line_width(l, "sans", 2) for l in lines) + 16 + 2 * pad
    bh = len(lines) * lh + 8 + 2 * pad
    y = y - pad - (len(lines) - 1) * st.get("lh", 0)        # resta appoggiato in basso come prima
    x0 = (W - bw) // 2
    ty = y + 6 + pad
    _box(layer, x0, y, bw, bh, st)
    outline = hx_(st["outline"]) if st.get("outline") else D.INK
    key = st["key"]
    kn = 0
    for i, ln in enumerate(lines):
        lw = D.line_width(ln, "sans", 2)
        if isinstance(key, list):                           # parole chiave a colori alterni (rosso, verde, oro)
            cx = W // 2 - lw // 2
            space = D.F.measure(" ", "sans", 2) + 2
            for wd in ln:
                for seg, k in wd:
                    col = hx_(key[kn % len(key)]) if k else hx_(st["txt"])
                    D.text(layer, cx, ty + i * lh, seg, col, "sans", 2, outline, False)
                    cx += D.F.measure(seg, "sans", 2) + 2
                if any(k for _, k in wd):
                    kn += 1
                cx += space - 2
        else:
            D.rich_line(layer, W // 2 - lw // 2, ty + i * lh, ln, hx_(st["txt"]), hx_(key), "sans", 2,
                        outline=outline, shadow=False)
    _deco(layer, x0, y, bw, bh, st)
    m = BAY < vis
    f[m] = layer[m]


def _star(fr, x, y, size, col):
    for d in range(-size, size + 1):
        D.rect(fr, x + d, y, x + d + 1, y + 1, col)
        D.rect(fr, x, y + d, x + 1, y + d + 1, col)


def sparkles(fr, t, cx, cy, rate=5.0, spread=46, seed=7, life=0.32):
    """Stelline a croce attorno a (cx, cy) per tutta la scena: ne nasce una ogni 1/rate secondi
    (posizione decisa dal numero della stellina: sempre uguale a ogni render)."""
    dt = 1.0 / rate
    j0, j1 = int(math.floor((t - life) / dt)) - 1, int(math.floor(t / dt)) + 1
    for j in range(j0, j1 + 1):
        r = np.random.default_rng(abs(j) * 7919 + seed + (0 if j >= 0 else 104729))
        born = j * dt + r.uniform(0, dt)
        age = t - born
        if not 0 <= age < life:
            continue
        ang, rad = r.uniform(0, 2 * math.pi), r.uniform(0.45, 1.0) * spread
        size = [1, 2, 3, 2, 1][min(4, int(age / life * 5))]
        col = D.GOLD_L if r.uniform() < 0.35 else D.WHITE
        _star(fr, int(cx + math.cos(ang) * rad), int(cy + math.sin(ang) * rad * 0.85), size, col)


def snow(fr, t, n=70, seed=3, wind=6.0):
    """Neve che cade (davanti a tutto, tranne la grafica). Fiocchi da 1 px (lontani) e 2 px (vicini)."""
    r = np.random.default_rng(seed)
    x0, y0 = r.uniform(0, W, n), r.uniform(0, H, n)
    v = r.uniform(18, 46, n)
    near = r.uniform(0, 1, n) < 0.3
    ph = r.uniform(0, 2 * math.pi, n)
    col = hx("#fff6ec")
    for k in range(n):
        sp = v[k] * (1.6 if near[k] else 1.0)
        y = (y0[k] + sp * t) % (H + 8) - 4
        x = (x0[k] + wind * t + 4 * math.sin(t * 1.7 + ph[k])) % W
        s = 2 if near[k] else 1
        D.rect(fr, int(x), int(y), int(x) + s, int(y) + s, col)


def puff(fr, t, t0, cx, cy, n=14, seed=5, spread=30, dur=0.4, cols=("#fff6ec", "#d1c9cb"), up=0.5):
    """Sbuffo di particelle che si allarga e svanisce (neve all'atterraggio, cenere sulla finestra)."""
    u = (t - t0) / dur
    if not 0 <= u < 1:
        return
    r = np.random.default_rng(seed)
    for k in range(n):
        a = r.uniform(math.pi * (1 + up * 0.0), math.pi * 2) if up else r.uniform(0, 2 * math.pi)
        d = r.uniform(0.4, 1.0) * spread * ease_out(u)
        s = 3 if u < 0.35 else (2 if u < 0.7 else 1)
        if r.uniform() < u * 0.8:
            continue
        x, y = int(cx + math.cos(a) * d), int(cy + math.sin(a) * d * 0.6)
        D.rect(fr, x, y, x + s, y + s, hx(cols[k % len(cols)]))


def glyph(fr, ch, cx, cy, color, scale=2):
    """Un segno grafico (?, !, z) con contorno scuro: livello grafico, non testo di scena."""
    D.text(fr, cx, cy, ch, color, font="serif", scale=scale, align="center")


def render(out, spec, dur, overlay, cues, nostab=(), frame_at=None, title="", contact_every=9, voice=None,
           frames=None):
    """Mondo 3D (spec) -> stabilizzatore (spento negli intervalli nostab) -> overlay(fr, t, i, anchors) -> MP4."""
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    n = int(round(dur * FPS))
    times = [i / FPS for i in range(n)]
    anch = web3d.anchors(spec, times) if spec else [{} for _ in times]     # spec None = pezzo solo 2D (mappa)
    wav = Path(out).with_suffix(".wav")
    import json                                  # per il montaggio: durata, effetti e voce del pezzo
    Path(out.replace(".mp4", "_audio.json")).write_text(json.dumps(
        {"dur": dur, "cues": [list(c) for c in cues], "voice": [list(v) for v in (voice or [])]}, ensure_ascii=False))
    vt = None
    if voice:                                   # voce narrante (Piper, locale): [(tempo, testo), ...]
        from engine.audio import voice as V
        vt = V.track(dur, voice)
    synth.mix_safe(dur, cues, wav, voice=vt)
    vw = VideoWriter(out, FPS, wav, dur, size=(W, H), scale=3)
    keys, done = [], []
    st = Deflicker()

    def emit(fr):
        i = len(done)
        done.append(1)
        fr = fr.copy()
        t = times[i]
        G.W, G.H = W, H
        NOW[0] = t
        try:
            overlay(fr, t, i, anch[i])
        finally:
            G.W, G.H = 270, 480
        vw.write(fr)
        if i % contact_every == 0:
            keys.append((t, fr))
        if frame_at is not None and i == int(frame_at * FPS):
            Image.fromarray(np.repeat(np.repeat(fr, 3, 0), 3, 1)).save(out.replace(".mp4", "_frame.png"))

    src = frames(times) if frames else web3d.frames(spec, times)   # frames: sorgente propria (es. passate fuse)
    for i, fr in enumerate(src):
        t = times[i]
        allow = not any(a <= t <= b for a, b in nostab)
        o = st.push(fr, None, allow)
        if o is not None:
            emit(o)
    emit(st.flush())
    print("pixel stabilizzati:", st.fixed)
    vw.close()
    wav.unlink(missing_ok=True)
    contact_sheet(keys, out.replace(".mp4", "_contact.png"), cols=5, title=title)
    print(probe(out))


def rewind(fr, u, seed=4):
    """Effetto REWIND da videocassetta (u 0..1): righe strappate, linee scure, icona << che lampeggia."""
    if not 0 <= u < 1:
        return
    amp = int(14 * (1 - u) ** 1.5) + 1
    r = np.random.default_rng(seed + int(u * 30))
    band = r.integers(0, H, 6)
    src = fr.copy()
    for y in range(0, H, 2):
        s = int(r.integers(-amp, amp + 1)) if any(abs(y - b) < 18 for b in band) else 0
        fr[y] = np.roll(src[y], s, axis=0)
    fr[1::3] = (fr[1::3] * 0.7).astype(np.uint8)
    if int(u * 8) % 2 == 0:                                 # icona << (due triangoli), niente testo
        cx, cy = W // 2, 150
        for k, ox in enumerate((-16, 4)):
            for i in range(14):
                D.rect(fr, cx + ox + i, cy - i // 2 - 1, cx + ox + i + 1, cy + i // 2 + 2, D.INK)
                D.rect(fr, cx + ox + i + 1, cy - i // 2, cx + ox + i + 2, cy + i // 2 + 1, D.WHITE)


def coin(fr, x, y):
    D.rect(fr, int(x) - 2, int(y) - 2, int(x) + 3, int(y) + 3, D.INK)
    D.rect(fr, int(x) - 1, int(y) - 1, int(x) + 2, int(y) + 2, D.GOLD)
    D.rect(fr, int(x) - 1, int(y) - 1, int(x), int(y), D.GOLD_L)


def rays(fr, cx, cy, u, n=12, r0=20, r1=70):
    """Raggi di luce dorati che si allargano (u 0..1) + lampo a dither su tutto lo schermo."""
    if not 0 < u < 1:                       # 12/12: con 0 <= u il velo del lampo restava acceso PRIMA dei raggi
        return
    flash = (1 - u) * 0.45
    m = BAY < flash
    fr[m] = (fr[m] * 0.4 + np.array([255, 246, 210]) * 0.6).astype(np.uint8)
    rr = r0 + (r1 - r0) * ease_out(u)
    for k in range(n):
        a = k * 2 * math.pi / n + 0.1
        D.line(fr, cx + math.cos(a) * rr * 0.55, cy + math.sin(a) * rr * 0.55,
               cx + math.cos(a) * rr, cy + math.sin(a) * rr, D.GOLD_L if k % 2 else D.WHITE)


def stills(path, shots, cols=4, label=""):
    """Solo fotogrammi (niente video): shots = [(titolo, fr 360x640)] -> un foglio PNG per il proprietario."""
    keys = [(t, f) for t, f in shots]
    from engine.contact import contact_sheet as _cs
    _cs(keys, path, cols=cols, title=label)
    print(path)


def still_frames(spec, times, overlay, frames=None):
    """Fotogrammi singoli di un pezzo ai tempi dati (mondo 3D + grafica), senza fare il video."""
    anch = web3d.anchors(spec, times) if spec else [{} for _ in times]
    src = frames(times) if frames else web3d.frames(spec, times)
    out = []
    for t, a, fr in zip(times, anch, src):
        fr = fr.copy()
        G.W, G.H = W, H
        NOW[0] = t
        try:
            overlay(fr, t, int(round(t * FPS)), a)
        finally:
            G.W, G.H = 270, 480
        out.append((t, fr))
    return out
