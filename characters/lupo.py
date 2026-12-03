"""Il lupo mascotte di 8BIT ITALY, disegnato in codice parte per parte (pixel art 16-bit).

Ogni parte del corpo è una funzione separata (testa, orecchie, occhi, sopracciglia, bocca,
muso, bandana, torace, bacino, braccia, mani, gambe, piedi, coda), così le stesse parti
servono per il foglio modello, le pose, le espressioni e come guida per il modello 3D.

Unità: k = 1 vuol dire testa alta 40 px (1 "testa"), personaggio alto 3,5 teste = 140 px
dal suolo alla sommità del cranio (le orecchie sporgono sopra). Con k = 2 o 3 le stesse
forme vengono ridisegnate più grandi (più dettaglio, pixel sempre 1:1, mai ingranditi).

Luce calda da alto-sinistra, 4 toni a gradini, dithering Bayer solo nei passaggi,
contorno scuro sottile (1 px) attorno a ogni parte: le parti restano sempre leggibili.
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.px import Shape, hx, ramp

# ---------------------------------------------------------------------------
# Palette del lupo (fissa: sono gli unici colori del personaggio)
# ---------------------------------------------------------------------------
INK = hx("#170b0b")                  # contorno
BG = "#f3e8cf"                       # fondo crema piatto dei fogli
WHITE = hx("#fffaf0")

R: dict[str, np.ndarray] = {
    "pelo":       ramp("#26130f", "#3f2117", "#5b3321", "#77472d", "#94613d", "#b07d52"),
    "crema":      ramp("#9c7858", "#c4a27c", "#e0c69e", "#f1e0be", "#fdf3dc"),
    "bandana":    ramp("#4c0b13", "#821519", "#b8241f", "#de3e2b", "#f66d46"),
    "ambra":      ramp("#5c2a08", "#a0580e", "#d98c1a", "#f5ba38", "#ffe17c"),
    "naso":       ramp("#0d090d", "#201720", "#382b38", "#58485c"),
    "cuscinetto": ramp("#2c1517", "#4a2a2b", "#6c4341", "#8f6059"),
    "bocca":      ramp("#2a0710", "#4e0f1c", "#741e2a"),
    "lingua":     ramp("#7a2032", "#b23e50", "#de6672", "#f69a96"),
    "bianco":     ramp("#c9bfb4", "#ece4d8", "#fffaf0"),
    "legno":      px.RAMPS["legno"],
}

# nomi e valori esadecimali, per il foglio palette e per il 3D
PALETTE_NAMES = {
    "pelo": "pelo cioccolato", "crema": "crema", "bandana": "bandana rossa",
    "ambra": "occhi ambra", "naso": "naso e pupille", "cuscinetto": "cuscinetti",
    "bocca": "interno bocca", "lingua": "lingua", "bianco": "bianco occhi e denti",
}

# ---------------------------------------------------------------------------
# Riempimento: 4 toni a gradini, dithering solo sul bordo tra un tono e l'altro
# ---------------------------------------------------------------------------

def _bayer(reg) -> np.ndarray:
    h, w = reg.U.shape
    yy = np.arange(reg.ys.start, reg.ys.start + h) % 4
    xx = np.arange(reg.xs.start, reg.xs.start + w) % 4
    return px.BAYER4[yy[:, None], xx[None, :]]


def _colors(reg, rmp, v, band=0.34) -> np.ndarray:
    n = len(rmp)
    v = np.broadcast_to(np.asarray(v, np.float32), reg.U.shape)
    t = np.clip(v, 0, 1) * (n - 1)
    b = np.floor(t)
    f = np.clip((t - b - 0.5) / band + 0.5, 0, 1)
    idx = np.clip(b + (f > _bayer(reg)), 0, n - 1).astype(np.int64)
    return rmp[idx]


def light(sh: Shape, amb=0.28, bias=0.0) -> np.ndarray:
    if sh.nx is None:
        return np.full(sh.mask.shape, 0.6 + bias, np.float32)
    return np.clip(px.dome_light(sh, ambient=amb) + bias, 0, 1)


def fill(c, sh: Shape, rmp, v=None, subs=(), outline=True, bias=0.0) -> None:
    """Dipinge la forma con la rampa. subs = [(maschera, rampa), ...] materiali interni
    senza contorno (es. pancia crema sul torace). Contorno scuro solo all'esterno."""
    if sh.reg.empty or not sh.mask.any():
        return
    if v is None:
        v = light(sh, bias=bias)
    col = _colors(sh.reg, R[rmp] if isinstance(rmp, str) else rmp, v).copy()
    for m, r2 in subs:
        col[m] = _colors(sh.reg, R[r2] if isinstance(r2, str) else r2, v)[m]
    if outline:
        col[px.outline_mask(sh.mask)] = INK
    c.put(sh, col)


def ink(c, sh: Shape, color=None) -> None:
    """Linea piena (bocca, pieghe, dita)."""
    if sh.reg.empty or not sh.mask.any():
        return
    c.put(sh, np.broadcast_to(INK if color is None else color, sh.mask.shape + (3,)).copy())


def dot(c, x, y, color, n=1) -> None:
    """Quadratino di n x n pixel (riflessi speculari)."""
    xi, yi = int(math.floor(x)), int(math.floor(y))
    ya, yb, xa, xb = max(0, yi), min(c.h, yi + n), max(0, xi), min(c.w, xi + n)
    if ya < yb and xa < xb:
        c.rgb[ya:yb, xa:xb] = color
        c.alpha[ya:yb, xa:xb] = True


# ---------------------------------------------------------------------------
# Forme base
# ---------------------------------------------------------------------------

def _region(c, pts, pad):
    p = np.asarray(pts, np.float32).reshape(-1, 2)
    return c.region(p[:, 0].min() - pad, p[:, 1].min() - pad, p[:, 0].max() + pad, p[:, 1].max() + pad)


def oval(c, cx, cy, rx, ry, ang=0.0, reg=None) -> Shape:
    """Ellisse ruotata (gradi), con normali per la luce."""
    a = math.radians(ang)
    rr = max(rx, ry) + 1
    r = reg or c.region(cx - rr, cy - rr, cx + rr, cy + rr)
    du, dv = r.U - cx, r.V - cy
    ca, sa = math.cos(a), math.sin(a)
    lu = (du * ca + dv * sa) / rx
    lv = (-du * sa + dv * ca) / ry
    nx = lu * ca - lv * sa
    ny = lu * sa + lv * ca
    return Shape(r, lu * lu + lv * lv <= 1.0, nx, ny)


def poly(c, pts, normal=None, reg=None) -> Shape:
    """Poligono; normal = (cx, cy, rx, ry) per dargli un volume a cupola."""
    p = np.asarray(pts, np.float32)
    r = reg or _region(c, p, 1)
    sh = px.polygon(c, p, r)
    if normal is None:
        x0, y0 = p.min(0)
        x1, y1 = p.max(0)
        normal = ((x0 + x1) / 2, (y0 + y1) / 2, max(1, (x1 - x0) / 2 + 1), max(1, (y1 - y0) / 2 + 1))
    cx, cy, rx, ry = normal
    return Shape(r, sh.mask, np.clip((r.U - cx) / rx, -1, 1), np.clip((r.V - cy) / ry, -1, 1))


def tube(c, pts, rads, fluff=0.0, nfl=7, phase=0.0, reg=None) -> Shape:
    """Tubo morbido lungo una spezzata con raggio variabile (arti, coda).
    fluff > 0 aggiunge ciuffi a punta sul bordo. Restituisce anche .s (0..1 lungo il tubo)."""
    p = np.asarray(pts, np.float32).reshape(-1, 2)
    rd = np.asarray(rads, np.float32).reshape(-1)
    if len(p) == 1:
        p = np.vstack([p, p + 1e-3])
        rd = np.array([rd[0], rd[0]], np.float32)
    rmax = float(rd.max()) * (1 + fluff) + 2
    r = reg or _region(c, p, rmax)
    U, V = r.U, r.V
    best = np.full(U.shape, -1e9, np.float32)
    nx = np.zeros(U.shape, np.float32)
    ny = np.zeros(U.shape, np.float32)
    s = np.zeros(U.shape, np.float32)
    n = len(p) - 1
    for i in range(n):
        (x0, y0), (x1, y1) = p[i], p[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy or 1e-6
        t = np.clip(((U - x0) * dx + (V - y0) * dy) / L2, 0, 1)
        ox, oy = U - (x0 + t * dx), V - (y0 + t * dy)
        rr = rd[i] + (rd[i + 1] - rd[i]) * t
        if fluff:
            ang = np.arctan2(oy, ox)
            q = ang * nfl / (2 * np.pi) + (i + t) * 1.7 + phase
            tri = np.abs((q % 1.0) - 0.5) * 2          # 0..1 a dente di sega simmetrico
            rr = rr * (1 + fluff * (tri - 0.35))
        dist = np.sqrt(ox * ox + oy * oy)
        score = 1 - dist / np.maximum(rr, 1e-3)
        up = score > best
        best = np.where(up, score, best)
        nx = np.where(up, ox / np.maximum(rr, 1e-3), nx)
        ny = np.where(up, oy / np.maximum(rr, 1e-3), ny)
        s = np.where(up, (i + t) / n, s)
    sh = Shape(r, best >= 0, np.clip(nx, -1, 1), np.clip(ny, -1, 1))
    sh.s = s
    return sh


def bez(pts, n=24):
    """Curva di Bézier (3 o 4 punti di controllo) campionata in n punti."""
    p = np.asarray(pts, np.float32)
    t = np.linspace(0, 1, n)[:, None]
    if len(p) == 3:
        return (1 - t) ** 2 * p[0] + 2 * (1 - t) * t * p[1] + t * t * p[2]
    return ((1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3])


def stroke(c, pts, w=1.0, color=None) -> None:
    """Linea d'inchiostro lungo una spezzata."""
    p = np.asarray(pts, np.float32)
    for i in range(len(p) - 1):
        ink(c, px.line(c, p[i][0], p[i][1], p[i + 1][0], p[i + 1][1], w), color)


def union(c, shapes, normal) -> Shape:
    """Unione di più forme in un'unica sagoma (un solo contorno) con volume a cupola."""
    xs0 = min(s.reg.xs.start for s in shapes if not s.reg.empty)
    xs1 = max(s.reg.xs.stop for s in shapes if not s.reg.empty)
    ys0 = min(s.reg.ys.start for s in shapes if not s.reg.empty)
    ys1 = max(s.reg.ys.stop for s in shapes if not s.reg.empty)
    xs = np.arange(xs0, xs1, dtype=np.float32) + 0.5
    ys = np.arange(ys0, ys1, dtype=np.float32) + 0.5
    U, V = c.to_world(xs[None, :], ys[:, None])
    U = np.broadcast_to(U, (len(ys), len(xs))).astype(np.float32)
    V = np.broadcast_to(V, (len(ys), len(xs))).astype(np.float32)
    reg = px.Region(slice(ys0, ys1), slice(xs0, xs1), U, V)
    m = np.zeros(U.shape, bool)
    for s in shapes:
        if s.reg.empty:
            continue
        m[s.reg.ys.start - ys0:s.reg.ys.stop - ys0, s.reg.xs.start - xs0:s.reg.xs.stop - xs0] |= s.mask
    cx, cy, rx, ry = normal
    return Shape(reg, m, np.clip((U - cx) / rx, -1, 1), np.clip((V - cy) / ry, -1, 1))


def within(sh: Shape, other: Shape) -> np.ndarray:
    """Maschera (nella regione di sh) dei pixel di sh che cadono anche in other."""
    return (sh & other).mask


def rot(pts, ang, pivot=(0, 0)):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for x, y in pts:
        x, y = x - pivot[0], y - pivot[1]
        out.append((pivot[0] + x * ca - y * sa, pivot[1] + x * sa + y * ca))
    return out


# ---------------------------------------------------------------------------
# Espressioni (dati): occhi, palpebre, sopracciglia, bocca, orecchie
# ---------------------------------------------------------------------------
# eyes: open | half | wide | happy | closed | squint (una per lato: tupla (sx, dx))
# lid: palpebra superiore che scende (0..1), lid_tilt: >0 = palpebra inclinata verso il naso (grinta)
# look: (dx, dy) direzione dello sguardo -1..1
# brow: (alzata sx, alzata dx) in px a k=1; brow_tilt: >0 = estremità interne giù (arrabbiato),
#       <0 = interne su (preoccupato)
# mouth: smirk | smile | grin | open | o | flat | frown | teeth | tongue | smirk_l
# ears: (rotazione sx, rotazione dx) in gradi verso l'esterno: 0 dritte, 35 di lato, 70 basse indietro
EXPR: dict[str, dict] = {
    "neutra":      dict(eyes="open", lid=0.18, look=(0, 0), brow=(0, 2), brow_tilt=0.5, mouth="smirk", ears=(6, 6)),
    "felice":      dict(eyes="open", lid=0.0, look=(0, 0), brow=(2, 2), brow_tilt=-0.8, mouth="smile", ears=(10, 10)),
    "entusiasta":  dict(eyes="happy", lid=0.0, look=(0, 0), brow=(4, 4), brow_tilt=-1.0, mouth="grin", ears=(-4, -4)),
    "sorpresa":    dict(eyes="wide", lid=0.0, look=(0, 0), brow=(6, 6), brow_tilt=-1.2, mouth="o", ears=(-8, -8)),
    "curiosa":     dict(eyes="open", lid=0.05, look=(0.7, -0.4), brow=(-1, 5), brow_tilt=0.0, mouth="smirk_l", ears=(4, 38)),
    "determinata": dict(eyes="open", lid=0.38, lid_tilt=1.0, look=(0, 0.1), brow=(-2, -2), brow_tilt=2.2, mouth="teeth", ears=(30, 30)),
    "prepotente":  dict(eyes="open", lid=0.45, look=(-0.5, 0), brow=(-1, 4), brow_tilt=1.4, mouth="smirk", ears=(4, 4)),
    "triste":      dict(eyes="open", lid=0.3, lid_tilt=-1.0, look=(0, 0.6), brow=(1, 1), brow_tilt=-2.0, mouth="frown", ears=(70, 70)),
    "ammiccante":  dict(eyes=("closed", "open"), lid=0.1, look=(0, 0), brow=(-1, 3), brow_tilt=0.3, mouth="tongue", ears=(6, 6)),
}


def expr(name="neutra", **kw) -> dict:
    e = dict(EXPR[name])
    e.update(kw)
    return e


# ---------------------------------------------------------------------------
# TESTA
# ---------------------------------------------------------------------------

def ear_front(c, pvx, pvy, k, side, ang, back=False, bias=0.0) -> None:
    """Orecchio a punta visto davanti (o da dietro). Perno alla base: ruota verso l'esterno."""
    a = side * ang
    outer = [(-side * 7, 4), (side * 8, 5), (side * 5.5, -21)]
    inner = [(-side * 2.5, 3), (side * 5, 3.5), (side * 4.2, -14)]
    o = [(pvx + x * k, pvy + y * k) for x, y in rot(outer, a)]
    sh = poly(c, o, normal=(pvx + side * 2 * k, pvy - 6 * k, 9 * k, 14 * k))
    subs = []
    if not back:
        i = [(pvx + x * k, pvy + y * k) for x, y in rot(inner, a)]
        subs = [(within(sh, poly(c, i)), "crema")]
    fill(c, sh, "pelo", subs=subs, bias=bias)


def _sphere_x(x, rad, base, turn):
    """Posizione orizzontale e compressione di un dettaglio sul cranio che ruota (vista 3/4)."""
    phi = math.asin(max(-1, min(1, base))) + turn
    return x + rad * math.sin(phi), max(0.35, math.cos(phi))


def eye_front(c, ex, ey, k, side, mode, e, wsc=1.0) -> None:
    lookx, looky = e.get("look", (0, 0))
    lid = e.get("lid", 0.0)
    tilt = e.get("lid_tilt", 0.0)
    if mode in ("happy", "closed"):
        if mode == "happy":           # ^ ^ : occhi che sorridono
            pts = bez([(ex - 4.2 * k * wsc, ey + 1.5 * k), (ex, ey - 4.5 * k), (ex + 4.2 * k * wsc, ey + 1.5 * k)], 12)
        else:                         # chiuso rilassato (arco verso il basso)
            pts = bez([(ex - 4.2 * k * wsc, ey), (ex, ey + 2.6 * k), (ex + 4.2 * k * wsc, ey)], 12)
        stroke(c, pts, max(1.0, 1.4 * k))
        return
    rx, ry = 5.2 * k * wsc, 6.6 * k
    irx, iry, prx, pry = 3.9 * k * wsc, 5.0 * k, 1.9 * k * wsc, 3.0 * k
    if mode == "wide":
        rx, ry = 5.8 * k * wsc, 7.6 * k
        irx, iry, prx, pry = 2.9 * k * wsc, 3.6 * k, 1.2 * k * wsc, 1.8 * k
    sc = oval(c, ex, ey, rx, ry)
    top = ey - ry
    lidv = top + (lid + (0.42 if mode == "squint" else 0)) * 2 * ry
    # palpebra inclinata: tilt > 0 abbassa il lato verso il naso (grinta), < 0 il lato esterno (tristezza)
    U, V = sc.reg.U, sc.reg.V
    lid_line = lidv + tilt * (-side) * (U - ex) * 0.45 * (1 if lid > 0 else 0)
    vis = sc.mask & (V >= lid_line)
    if mode == "squint":
        vis &= V <= ey + ry * 0.55
    sc = Shape(sc.reg, vis, sc.nx, sc.ny)
    if not vis.any():
        return
    ix = ex + lookx * 1.5 * k - side * 0.5 * k
    iy = ey + looky * 1.6 * k + 0.6 * k
    iris = oval(c, ix, iy, irx, iry, reg=sc.reg)
    pup = oval(c, ix + lookx * 0.4 * k, iy + 0.3 * k, prx, pry, reg=sc.reg)
    # sclera bianca piatta, iride ambra con luce dall'alto (più scura in cima: ombra della palpebra)
    col_v = np.clip(0.95 - 0.55 * np.clip(-(V - iy) / (iry + 1e-3), 0, 1), 0, 1)
    subs = [(vis & iris.mask, "ambra"), (vis & pup.mask, "naso")]
    fill(c, sc, "bianco", v=np.where(iris.mask, col_v, 0.95), subs=subs)
    # linea della palpebra più spessa (ciglia)
    if lid > 0 or mode == "squint":
        edge = vis & ~np.roll(vis, 1, axis=0)
        ink(c, Shape(sc.reg, edge))
    # riflessi speculari
    hx_, hy_ = ix - 1.6 * k, iy - 2.4 * k
    if np.any(vis & oval(c, hx_, hy_, 1, 1, reg=sc.reg).mask):
        dot(c, hx_ - 0.5, hy_ - 0.5, WHITE, max(1, int(round(1.6 * k))))
        dot(c, ix + 1.2 * k, iy + 1.4 * k, WHITE, max(1, int(round(0.7 * k))))


def brow_front(c, ex, ey, k, side, raise_, tilt, wsc=1.0) -> None:
    """Sopracciglio a ciuffo scuro e spesso: estremità interna larga, punta esterna a ciuffo."""
    by = ey - 9.2 * k - raise_ * k
    yi = by + tilt * k          # estremità interna
    yo = by - tilt * 0.5 * k    # estremità esterna
    s = side
    pts = [(ex - s * 5.0 * k * wsc, yi + 1.6 * k), (ex - s * 5.2 * k * wsc, yi - 1.6 * k),
           (ex + s * 2.0 * k * wsc, (yi + yo) / 2 - 1.8 * k), (ex + s * 7.6 * k * wsc, yo - 2.8 * k),
           (ex + s * 4.6 * k * wsc, yo + 0.4 * k), (ex + s * 1.0 * k * wsc, (yi + yo) / 2 + 1.4 * k)]
    fill(c, poly(c, pts), "pelo", v=0.12)


def mouth_front(c, mx, my, k, kind) -> None:
    """Bocca sul muso (my = centro della linea della bocca)."""
    w = max(1.0, 1.1 * k)
    stroke(c, [(mx, my - 2.6 * k), (mx, my)], w)                    # filtro naso-bocca
    if kind == "smirk":
        stroke(c, bez([(mx - 5 * k, my + 1.2 * k), (mx + 1 * k, my + 2.0 * k), (mx + 5.5 * k, my - 1.2 * k)], 14), w)
        stroke(c, [(mx + 5.5 * k, my - 1.2 * k), (mx + 6.4 * k, my - 0.2 * k)], w)          # fossetta
    elif kind == "smirk_l":
        stroke(c, bez([(mx + 5 * k, my + 1.2 * k), (mx - 1 * k, my + 2.0 * k), (mx - 5.5 * k, my - 1.2 * k)], 14), w)
        stroke(c, [(mx - 5.5 * k, my - 1.2 * k), (mx - 6.4 * k, my - 0.2 * k)], w)
    elif kind in ("smile", "tongue"):
        if kind == "tongue":
            t = oval(c, mx + 2.2 * k, my + 3.4 * k, 2.6 * k, 3.0 * k)
            fill(c, t, "lingua")
            stroke(c, [(mx + 2.2 * k, my + 1.5 * k), (mx + 2.2 * k, my + 4.5 * k)], max(1, 0.6 * k),
                   R["lingua"][0])
        for s in (-1, 1):
            stroke(c, bez([(mx, my), (mx + s * 3.4 * k, my + 2.8 * k), (mx + s * 6.6 * k, my - 1.0 * k)], 14), w)
    elif kind == "flat":
        stroke(c, [(mx - 4.5 * k, my + 0.8 * k), (mx + 4.5 * k, my + 0.8 * k)], w)
    elif kind == "frown":
        for s in (-1, 1):
            stroke(c, bez([(mx, my), (mx + s * 3 * k, my + 1.0 * k), (mx + s * 5.6 * k, my + 3.4 * k)], 12), w)
    elif kind in ("grin", "o", "open"):
        if kind == "grin":
            top = bez([(mx - 7 * k, my - 1.5 * k), (mx, my + 0.6 * k), (mx + 7 * k, my - 1.5 * k)], 12)
            bot = bez([(mx + 7 * k, my - 1.5 * k), (mx + 4 * k, my + 7.5 * k), (mx - 4 * k, my + 7.5 * k),
                       (mx - 7 * k, my - 1.5 * k)], 16)
            m = poly(c, np.vstack([top, bot]))
            tg = oval(c, mx, my + 5.6 * k, 4.2 * k, 2.6 * k, reg=m.reg)
            fill(c, m, "bocca", v=0.4, subs=[(m.mask & tg.mask, "lingua")])
            for s in (-1, 1):       # due canini
                fang = poly(c, [(mx + s * 5.6 * k, my - 0.9 * k), (mx + s * 3.6 * k, my - 0.2 * k),
                                (mx + s * 4.8 * k, my + 2.2 * k)])
                fill(c, fang, "bianco", v=1.0, outline=False)
        else:
            rr = 1.0 if kind == "o" else 1.4
            m = oval(c, mx, my + 2.8 * k, 2.8 * k * rr, 3.4 * k * rr)
            tg = oval(c, mx, my + 2.8 * k + 2.6 * k * rr, 2.4 * k * rr, 1.6 * k * rr, reg=m.reg)
            fill(c, m, "bocca", v=0.4, subs=[(m.mask & tg.mask, "lingua")])
    elif kind == "teeth":
        m = poly(c, [(mx - 6 * k, my - 0.4 * k), (mx + 6 * k, my - 0.4 * k), (mx + 5 * k, my + 3.6 * k),
                     (mx - 5 * k, my + 3.6 * k)])
        fill(c, m, "bianco", v=0.9)
        stroke(c, [(mx - 5.4 * k, my + 1.6 * k), (mx + 5.4 * k, my + 1.6 * k)], max(1, 0.6 * k))
        for dx in (-2.6, 0, 2.6):
            stroke(c, [(mx + dx * k, my - 0.4 * k), (mx + dx * k, my + 3.6 * k)], max(1, 0.6 * k))


def head_front(c, x, y, k=1.0, e=None, turn=0.0, back=False) -> None:
    """Testa vista davanti (turn 0), di tre quarti (turn fino a 0,6) o da dietro (back=True).
    (x, y) = centro del cranio."""
    e = e or EXPR["neutra"]
    earsL, earsR = e.get("ears", (6, 6))
    # orecchie (dietro al cranio)
    for side, ea in ((-1, earsL), (1, earsR)):
        exx, _ = _sphere_x(x, 21 * k, side * 0.55, turn if not back else -turn)
        ear_front(c, exx, y - 13.5 * k, k, side, ea, back=back,
                  bias=-0.12 if (turn and side == -np.sign(turn)) else 0)
    # cranio + ciuffi delle guance in un'unica sagoma
    skull = oval(c, x, y, 21 * k, 19.5 * k)
    tufts = []
    for s in (-1, 1):
        tufts.append(poly(c, [(x + s * 14 * k, y + 1 * k), (x + s * 26 * k, y + 5 * k), (x + s * 20 * k, y + 8.5 * k),
                              (x + s * 25 * k, y + 13 * k), (x + s * 16 * k, y + 14 * k), (x + s * 18 * k, y + 18 * k),
                              (x + s * 8 * k, y + 17 * k)]))
    if back:   # nuca: ciuffi verso il basso
        tufts.append(poly(c, [(x - 9 * k, y + 15 * k), (x - 5 * k, y + 23 * k), (x - 1 * k, y + 17 * k),
                              (x + 3 * k, y + 23 * k), (x + 6 * k, y + 17 * k), (x + 10 * k, y + 21 * k),
                              (x + 11 * k, y + 14 * k)]))
    head = union(c, [skull] + tufts, (x - 2 * k, y - 2 * k, 24 * k, 21 * k))
    subs = []
    if not back:
        mxc, _ = _sphere_x(x, 24 * k, 0, turn)
        cheek = oval(c, mxc, y + 13 * k, 18 * k, 8.5 * k)
        subs = [(within(head, cheek), "crema")]
    fill(c, head, "pelo", subs=subs)
    if back:
        return
    # muso
    mx, msc = _sphere_x(x, 26 * k, 0, turn * 1.15)
    muz = oval(c, mx, y + 10.5 * k, 11 * k * (0.75 + 0.25 * msc), 7.6 * k)
    fill(c, muz, "crema")
    # bocca, naso
    mouth_front(c, mx, y + 12.6 * k, k, e.get("mouth", "smirk"))
    nose = oval(c, mx, y + 5.8 * k, 5 * k, 3.3 * k)
    fill(c, nose, "naso", bias=0.1)
    dot(c, mx - 2.2 * k, y + 4.0 * k, WHITE, max(1, int(round(1.2 * k))))
    # occhi e sopracciglia
    modes = e.get("eyes", "open")
    modes = (modes, modes) if isinstance(modes, str) else modes
    brows = e.get("brow", (0, 0))
    for i, side in enumerate((-1, 1)):
        ex, sc = _sphere_x(x, 22 * k, side * 0.41, turn)
        ey = y - 3.2 * k
        eye_front(c, ex, ey, k, side, modes[i], e, wsc=sc)
        brow_front(c, ex, ey, k, side, brows[i], e.get("brow_tilt", 0.0), wsc=sc)
    # riflesso sul cranio (luce alto-sinistra)
    dot(c, x - 13 * k, y - 12 * k, R["pelo"][-1], max(1, int(round(1.5 * k))))


def head_side(c, x, y, k=1.0, e=None) -> None:
    """Testa di profilo, muso verso destra. (x, y) = centro del cranio."""
    e = e or EXPR["neutra"]
    # orecchio lontano (più scuro) e vicino
    far = [(x + (3 + dx) * k, y + dy * k) for dx, dy in rot([(-6, 3), (5, 3), (-1, -20)], 4)]
    fill(c, poly(c, [(px_ + 4 * k, py_ - 15 * k) for px_, py_ in far]), "pelo", bias=-0.18)
    near = [(x + (dx - 3) * k, y + (dy - 14) * k) for dx, dy in rot([(-7, 4), (6, 3), (-3, -21)], -4)]
    ear = poly(c, near)
    inner = [(x + (dx - 3) * k, y + (dy - 14) * k) for dx, dy in rot([(1, 2), (5, 2), (-1.6, -15)], -4)]
    fill(c, ear, "pelo", subs=[(within(ear, poly(c, inner)), "crema")])
    skull = oval(c, x, y, 19 * k, 19.5 * k)
    tuft = poly(c, [(x - 8 * k, y + 8 * k), (x - 22 * k, y + 11 * k), (x - 16 * k, y + 14 * k),
                    (x - 21 * k, y + 19 * k), (x - 10 * k, y + 18 * k), (x - 6 * k, y + 22 * k), (x + 4 * k, y + 16 * k)])
    muz = oval(c, x + 16 * k, y + 9 * k, 12.5 * k, 7.4 * k, ang=-6)
    head = union(c, [skull, tuft, muz], (x + 2 * k, y - 2 * k, 26 * k, 22 * k))
    cheek = oval(c, x + 9 * k, y + 14 * k, 17 * k, 7 * k)
    low = Shape(head.reg, head.reg.V > y + 9.2 * k - (head.reg.U - x) * 0.05)
    fill(c, head, "pelo", subs=[(within(head, cheek) | (head.mask & low.mask & within(head, muz)), "crema")])
    # naso sulla punta
    nose = oval(c, x + 27.2 * k, y + 5.2 * k, 3.6 * k, 3.0 * k)
    fill(c, nose, "naso", bias=0.1)
    dot(c, x + 26 * k, y + 3.6 * k, WHITE, max(1, int(round(k))))
    # bocca: linea lungo il muso con angolo all'insù (sorrisetto)
    w = max(1.0, 1.1 * k)
    stroke(c, bez([(x + 26 * k, y + 10.4 * k), (x + 19 * k, y + 13 * k), (x + 11 * k, y + 11.4 * k)], 14), w)
    stroke(c, [(x + 11 * k, y + 11.4 * k), (x + 10 * k, y + 10 * k)], w)
    # occhio di profilo
    ex, ey = x + 9.5 * k, y - 3.2 * k
    sc = oval(c, ex, ey, 3.4 * k, 6.4 * k)
    lid = e.get("lid", 0.0)
    vis = sc.mask & (sc.reg.V >= ey - 6.4 * k + lid * 12.8 * k)
    iris = oval(c, ex + 1.4 * k, ey + 0.6 * k, 2.4 * k, 4.8 * k, reg=sc.reg)
    pup = oval(c, ex + 2.0 * k, ey + 0.8 * k, 1.2 * k, 2.8 * k, reg=sc.reg)
    sh = Shape(sc.reg, vis, sc.nx, sc.ny)
    fill(c, sh, "bianco", v=0.95, subs=[(vis & iris.mask, "ambra"), (vis & pup.mask, "naso")])
    dot(c, ex + 0.4 * k, ey - 1.6 * k, WHITE, max(1, int(round(1.2 * k))))
    # sopracciglio
    by = ey - 9 * k - e.get("brow", (0, 0))[1] * k
    fill(c, poly(c, [(ex + 3.6 * k, by + 1.4 * k), (ex + 3.4 * k, by - 1.8 * k), (ex - 2 * k, by - 2.6 * k),
                     (ex - 7 * k, by - 4.8 * k), (ex - 4 * k, by + 0.4 * k), (ex - 0.5 * k, by + 1.4 * k)]), "pelo", v=0.12)
    dot(c, x - 11 * k, y - 12 * k, R["pelo"][-1], max(1, int(round(1.5 * k))))


# ---------------------------------------------------------------------------
# MANI (3 dita + pollice) e PIEDI
# ---------------------------------------------------------------------------
HAND_POSES = ("aperta", "rilassata", "pugno", "presa", "indica", "pollice", "artigli")


def hand(c, wx, wy, ang, k=1.0, pose="rilassata", mirror=False, view="dorso", bias=0.0) -> None:
    """Mano dal polso (wx, wy) verso l'angolo ang (gradi, 0 = destra, y verso il basso).
    view: 'dorso' (dorso, pelo) o 'palmo' (palmo crema con cuscinetti).
    Il pollice sta sul lato -b (in alto per un braccio orizzontale a destra)."""
    a = math.radians(ang)
    A = np.array([math.cos(a), math.sin(a)])
    B = np.array([-math.sin(a), math.cos(a)]) * (-1 if mirror else 1)
    W = np.array([wx, wy])

    def P(u, v):
        return tuple(W + (u * A + v * B) * k)

    def finger(u0, v0, spread, L, curl=0.0, r=1.95):
        d = math.radians(spread)
        pts = [P(u0, v0)]
        u, v = u0, v0
        seg = L / 2
        for j in range(2):
            u += seg * math.cos(d)
            v += seg * math.sin(d)
            pts.append(P(u, v))
            d += math.radians(curl)
        return tube(c, pts, [r * k, r * 0.95 * k, r * 0.9 * k])

    palm_ramp = "crema" if view == "palmo" else "pelo"
    fist = pose in ("pugno", "presa", "indica", "pollice")
    pc = P(4.8, 0)
    palm = oval(c, pc[0], pc[1], (5.0 if fist else 5.6) * k, (5.2 if fist else 4.9) * k, ang=ang)
    thumb_front = view == "dorso"
    fingers = []
    thumb = None
    if pose == "aperta":
        fingers = [finger(8.2, v, s, 6.6) for v, s in ((-2.9, -20), (0, 0), (2.9, 20))]
        thumb = finger(3.6, -4.2, -62, 5.4)
    elif pose == "artigli":
        fingers = [finger(8.2, v, s, 6.4, curl=35) for v, s in ((-3.2, -32), (0, 0), (3.2, 32))]
        thumb = finger(3.6, -4.2, -75, 5.4, curl=25)
    elif pose == "rilassata":
        fingers = [finger(8.0, v, s, 5.0, curl=38) for v, s in ((-2.8, -6), (0, 2), (2.8, 10))]
        thumb = finger(3.8, -4.0, -40, 4.6, curl=20)
    elif pose == "indica":
        fingers = [finger(8.0, -2.6, -4, 8.4)]
        thumb = finger(3.4, -4.4, -10, 4.4, curl=40)
    elif pose == "pollice":
        thumb = tube(c, [P(4.0, -4.4), P(4.0, -8.4), P(3.6, -11.2)], [2.1 * k, 2.0 * k, 1.9 * k])
        thumb_front = True
    elif pose in ("pugno", "presa"):
        thumb = tube(c, [P(3.0, -4.4), P(6.4, -2.6), P(8.2, -0.4)], [2.0 * k, 1.95 * k, 1.85 * k])
    if pose == "presa":     # bastone stretto nel pugno
        rod = tube(c, [P(5.6, -13), P(5.6, 13)], [1.9 * k, 1.9 * k])
        fill(c, rod, "legno", bias=bias)
    if thumb is not None and not thumb_front:
        fill(c, thumb, palm_ramp, bias=bias - 0.1)
    subs = []
    if view == "palmo" and not fist:
        pad = oval(c, *P(5.0, 0.3), 3.2 * k, 3.0 * k, ang=ang, reg=palm.reg)
        subs = [(palm.mask & pad.mask, "cuscinetto")]
    fill(c, palm, palm_ramp, subs=subs, bias=bias)
    if fist:   # nocche: tre dita piegate, una sagoma con le pieghe
        kn = [oval(c, *P(9.0, v), 2.5 * k, 2.3 * k, ang=ang) for v in ((-2.8, 0, 2.8) if pose != "indica" else (0, 2.8))]
        knu = union(c, kn, (*P(8.0, 0), 4 * k, 5 * k))
        fill(c, knu, palm_ramp, bias=bias)
        for v in ((-1.4, 1.4) if pose != "indica" else (1.4,)):
            stroke(c, [P(7.4, v), P(10.6, v)], max(1, 0.8 * k))
    for f in fingers:
        fsubs = []
        if view == "palmo":
            tipm = f.mask & (f.s > 0.62)
            fsubs = [(tipm, "cuscinetto")]
        fill(c, f, palm_ramp if view == "dorso" else "crema", subs=fsubs, bias=bias)
    if thumb is not None and thumb_front:
        fill(c, thumb, palm_ramp, bias=bias)


def foot_front(c, ax, gy, k, side, back=False, bias=0.0) -> None:
    """Piede grande visto davanti (o da dietro: tallone)."""
    f = oval(c, ax + side * 1.2 * k, gy - 4.8 * k, (9.0 if not back else 8.0) * k, 5.6 * k)
    f = Shape(f.reg, f.mask & (f.reg.V < gy), f.nx, f.ny)
    fill(c, f, "pelo", bias=bias)
    if not back:
        for dx in (-3.2, 3.2):
            stroke(c, [(ax + side * 1.2 * k + dx * k, gy - 9.4 * k), (ax + side * 1.2 * k + dx * k, gy - 6.0 * k)],
                   max(1, 0.8 * k))


def foot_side(c, ax, ay, k, ang=0.0, ground=None, bias=0.0) -> None:
    """Piede di profilo (punta a destra). (ax, ay) = caviglia. ang ruota il piede (punta giù > 0)."""
    cx, cy = rot([(5.2 * k, 3.6 * k)], ang)[0]
    f = oval(c, ax + cx, ay + cy, 11.6 * k, 5.4 * k, ang=ang)
    if ground is not None:
        f = Shape(f.reg, f.mask & (f.reg.V < ground), f.nx, f.ny)
    fill(c, f, "pelo", bias=bias)
    for dx in (9.0, 12.6):
        p0 = rot([(dx * k, -0.2 * k)], ang)[0]
        p1 = rot([(dx * k + 0.4 * k, 3.0 * k)], ang)[0]
        stroke(c, [(ax + p0[0], ay + p0[1] + 0.8 * k), (ax + p1[0], ay + p1[1] + 0.8 * k)], max(1, 0.8 * k))


def foot_sole(c, cx, cy, k) -> None:
    """Pianta del piede: cuscinetto centrale e tre dita (vista da sotto)."""
    f = oval(c, cx, cy, 8.4 * k, 11.6 * k)
    fill(c, f, "pelo")
    main = poly(c, [(cx - 5 * k, cy + 1 * k), (cx, cy - 1.6 * k), (cx + 5 * k, cy + 1 * k), (cx + 4 * k, cy + 6 * k),
                    (cx, cy + 7.6 * k), (cx - 4 * k, cy + 6 * k)], normal=(cx, cy + 3 * k, 6 * k, 6 * k))
    fill(c, main, "cuscinetto", bias=0.15)
    for dx, dy in ((-4.4, -5.6), (0, -7.6), (4.4, -5.6)):
        fill(c, oval(c, cx + dx * k, cy + dy * k, 2.2 * k, 2.6 * k), "cuscinetto", bias=0.15)


# ---------------------------------------------------------------------------
# CODA
# ---------------------------------------------------------------------------
# punti di controllo per vista (relativi alla radice della coda, k = 1)
TAIL = {
    "riposo":   [(0, 0), (-13, 6), (-17, 24), (-12, 36)],
    "felice":   [(0, 0), (-12, -2), (-20, -18), (-14, -34)],
    "allerta":  [(0, 0), (-12, -2), (-26, -2), (-38, 0)],
    "paura":    [(0, 0), (-6, 14), (2, 26), (14, 24)],
    "curiosa":  [(0, 0), (-18, -2), (-12, -26), (-26, -32)],
}


def tail(c, rx, ry, k=1.0, kind="riposo", mirror=False, bias=0.0, segments=False) -> Shape:
    """Coda grande e soffice: radice sottile, gonfia a metà, punta crema.
    mirror ribalta la curva (per la vista frontale/posteriore). segments=True mostra
    i 4 anelli di ossa (per il rig)."""
    cp = TAIL[kind] if isinstance(kind, str) else kind
    pts = [(rx + (-x if mirror else x) * k, ry + y * k) for x, y in cp]
    path = bez(pts, 16)
    s = np.linspace(0, 1, len(path))
    rads = (3.6 + 6.4 * np.sin(np.pi * np.clip(s, 0, 1) ** 0.75) ** 0.8) * k
    rads[-1] = 3.0 * k
    sh = tube(c, path, rads, fluff=0.16, nfl=5)
    tip = sh.mask & (sh.s > 0.78)
    fill(c, sh, "pelo", subs=[(tip, "crema")], bias=bias)
    if segments:
        for q in (0.25, 0.5, 0.75):
            i = int(q * (len(path) - 1))
            stroke(c, [tuple(path[i]), tuple(path[i])], 1)
    return sh


# ---------------------------------------------------------------------------
# CORPO INTERO: scheletro, pose
# ---------------------------------------------------------------------------
# misure a k = 1 (px), y verso l'alto negativo rispetto al suolo
SK = dict(
    head=(0, -120), neck=(0, -99), shoulder=(17, -89), hip=(9.5, -56), tail_root=(0, -58),
    upper_arm=15, forearm=13, thigh=25, shin=22,
)
ARM_R = (7.4, 6.0, 5.0)        # raggi spalla, gomito, polso
LEG_R = (10.4, 7.2, 5.6)        # raggi anca, ginocchio, caviglia
HK = 1.35                      # mani grandi da cartoon (scala rispetto a k)
FK = 1.2                       # piedi grandi

T_POSE = dict(arm_l=(0, 0), arm_r=(0, 0), leg_l=(4, 0), leg_r=(4, 0), hand_l="rilassata", hand_r="rilassata",
              view_l="dorso", view_r="dorso", tail="riposo", expr="neutra", turn=0.0)


def pose(**kw) -> dict:
    p = dict(T_POSE)
    p.update(kw)
    return p


def _arm_chain(sx, sy, side, a1, a2, k):
    """Spalla -> gomito -> polso. a1 = angolo del braccio (0 orizzontale verso l'esterno,
    >0 verso il basso), a2 = piega del gomito (si somma). Lato -1 = specchiato."""
    t1, t2 = math.radians(a1), math.radians(a1 + a2)
    ex = sx + side * math.cos(t1) * SK["upper_arm"] * k
    ey = sy + math.sin(t1) * SK["upper_arm"] * k
    wx = ex + side * math.cos(t2) * SK["forearm"] * k
    wy = ey + math.sin(t2) * SK["forearm"] * k
    hand_ang = math.degrees(math.atan2(math.sin(t2), side * math.cos(t2)))
    return (ex, ey), (wx, wy), hand_ang


def _leg_chain(hx_, hy, side, a1, a2, k):
    """Anca -> ginocchio -> caviglia (vista frontale): a1 apertura verso l'esterno dalla verticale."""
    t1, t2 = math.radians(a1), math.radians(a1 + a2)
    kx = hx_ + side * math.sin(t1) * SK["thigh"] * k
    ky = hy + math.cos(t1) * SK["thigh"] * k
    ax = kx + side * math.sin(t2) * SK["shin"] * k
    ay = ky + math.cos(t2) * SK["shin"] * k
    return (kx, ky), (ax, ay)


def joints_front(x, g, k=1.0, p=None) -> dict:
    """Posizioni delle articolazioni nella vista frontale (per marcatori e guide del rig)."""
    p = p or T_POSE
    J = {}
    J["testa"] = (x, g + SK["head"][1] * k)
    J["collo"] = (x, g + SK["neck"][1] * k)
    J["radice coda"] = (x, g + SK["tail_root"][1] * k)
    J["bacino"] = (x, g - 60 * k)
    for side, an, lg in ((-1, "arm_l", "leg_l"), (1, "arm_r", "leg_r")):
        sx, sy = x + side * SK["shoulder"][0] * k, g + SK["shoulder"][1] * k
        el, wr, _ = _arm_chain(sx, sy, side, *p[an], k)
        hx_, hy = x + side * SK["hip"][0] * k, g + SK["hip"][1] * k
        kn, an_ = _leg_chain(hx_, hy, side, *p[lg], k)
        n = "sx" if side < 0 else "dx"
        J[f"spalla {n}"], J[f"gomito {n}"], J[f"polso {n}"] = (sx, sy), el, wr
        J[f"anca {n}"], J[f"ginocchio {n}"], J[f"caviglia {n}"] = (hx_, hy), kn, an_
    return J


def body_front(c, x, g, k=1.0, p=None, back=False, explode=0.0) -> None:
    """Personaggio intero visto davanti (o da dietro). (x, g) = centro sul suolo.
    explode > 0 separa le parti (vista esplosa per il rig)."""
    p = p or T_POSE
    e = EXPR[p["expr"]] if isinstance(p["expr"], str) else p["expr"]
    X = explode * k

    def o(dx, dy):
        return dx * X, dy * X

    # coda dietro (davanti) o sopra (dietro)
    def draw_tail():
        ox, oy = o(14 if not back else 0, 8)
        if back:
            tail(c, x + ox, g - 58 * k + oy, k, p.get("tail_back", [(0, 0), (6, 10), (9, 30), (5, 44)]))
        else:
            tail(c, x + 6 * k + ox, g - 56 * k + oy, k, p.get("tail_front", [(0, 0), (16, 6), (23, 22), (22, 40)]))
    if not back:
        draw_tail()
    # gambe
    for side, lg in ((-1, "leg_l"), (1, "leg_r")):
        hx_, hy = x + side * SK["hip"][0] * k, g + SK["hip"][1] * k
        kn, an = _leg_chain(hx_, hy, side, *p[lg], k)
        if explode:
            d1, d2, d3 = o(side * 3, 6), o(side * 5, 12), o(side * 7, 18)
            fill(c, tube(c, [(hx_ + d1[0], hy + d1[1]), (kn[0] + d1[0], kn[1] + d1[1])], [LEG_R[0] * k, LEG_R[1] * k]), "pelo")
            fill(c, tube(c, [(kn[0] + d2[0], kn[1] + d2[1]), (an[0] + d2[0], an[1] + d2[1])], [LEG_R[1] * k, LEG_R[2] * k]), "pelo")
            foot_front(c, an[0] + d3[0], g + d3[1], k * FK, side, back=back)
        else:
            fill(c, tube(c, [(hx_, hy), kn, an], [r * k for r in LEG_R]), "pelo")
            foot_front(c, an[0], g, k * FK, side, back=back)
    # bacino
    ox, oy = o(0, 5)
    pel = oval(c, x + ox, g - 60 * k + oy, 18 * k, 10.5 * k)
    fill(c, pel, "pelo")
    # torace con pancia crema
    ox, oy = o(0, -2)
    tor = union(c, [oval(c, x + ox, g - 79 * k + oy, 19 * k, 19.5 * k),
                    oval(c, x + ox, g - 90 * k + oy, 20.5 * k, 9 * k)], (x + ox, g - 82 * k + oy, 21 * k, 21 * k))
    subs = []
    if not back:
        belly = oval(c, x + ox, g - 76 * k + oy, 12 * k, 16 * k)
        fluff = poly(c, [(x + ox - 10 * k, g - 95 * k + oy), (x + ox + 10 * k, g - 95 * k + oy),
                         (x + ox + 7 * k, g - 86 * k + oy), (x + ox + 4 * k, g - 89 * k + oy), (x + ox, g - 84 * k + oy),
                         (x + ox - 4 * k, g - 89 * k + oy), (x + ox - 7 * k, g - 86 * k + oy)])
        subs = [(within(tor, belly) | within(tor, fluff), "crema")]
    fill(c, tor, "pelo", subs=subs)
    # bandana (fascia)
    ox, oy = o(0, -6)
    band = [(x - 13 * k, g - 102 * k), (x, g - 100 * k), (x + 13 * k, g - 102 * k), (x + 14 * k, g - 97 * k),
            (x, g - (93.5 if not back else 95.5) * k), (x - 14 * k, g - 97 * k)]
    fill(c, poly(c, [(bx + ox, by + oy) for bx, by in band]), "bandana")
    # braccia
    hand_draw = []
    for side, an, hn, vn in ((-1, "arm_l", "hand_l", "view_l"), (1, "arm_r", "hand_r", "view_r")):
        sx, sy = x + side * SK["shoulder"][0] * k, g + SK["shoulder"][1] * k
        el, wr, hang = _arm_chain(sx, sy, side, *p[an], k)
        if explode:
            d1, d2, d3 = o(side * 6, 0), o(side * 12, 0), o(side * 18, 0)
            fill(c, tube(c, [(sx + d1[0], sy), (el[0] + d1[0], el[1])], [ARM_R[0] * k, ARM_R[1] * k]), "pelo")
            fill(c, tube(c, [(el[0] + d2[0], el[1]), (wr[0] + d2[0], wr[1])], [ARM_R[1] * k, ARM_R[2] * k]), "pelo")
            hand_draw.append((wr[0] + d3[0], wr[1], hang, side, hn, vn))
        else:
            arm = tube(c, [(sx, sy), el, wr], [r * k for r in ARM_R])
            fill(c, arm, "pelo")
            hand_draw.append((wr[0], wr[1], hang, side, hn, vn))
    for wx, wy, hang, side, hn, vn in hand_draw:
        hand(c, wx, wy, hang, k * HK, p[hn], mirror=side < 0, view=p[vn])
    # testa
    ox, oy = o(0, -14)
    if back:
        head_front(c, x + ox, g - 120 * k + oy, k, e, back=True)
        draw_tail()
    else:
        head_front(c, x + ox, g - 120 * k + oy, k, e, turn=p.get("turn", 0.0))
        # nodo e lembi della bandana sotto il mento
        ox, oy = o(0, -6)
        for s in (-1, 1):
            flap = poly(c, [(x + ox + s * 0.5 * k, g - 95 * k + oy), (x + ox + s * 6.5 * k, g - 88.5 * k + oy),
                            (x + ox + s * 4.2 * k, g - 86.5 * k + oy), (x + ox + s * 2.5 * k, g - 89.5 * k + oy),
                            (x + ox + s * 1.2 * k, g - 87.5 * k + oy)])
            fill(c, flap, "bandana", bias=-0.08 if s > 0 else 0)
        fill(c, oval(c, x + ox, g - 95.2 * k + oy, 3.6 * k, 2.8 * k), "bandana", bias=0.1)


# --- vista laterale -------------------------------------------------------------
SIDE_TPOSE = dict(tpose=True, near_arm=(0, 0), far_arm=(0, 0), near_leg=(0, 0, 0), far_leg=(0, 0, 0),
                  hand_near="rilassata", hand_far="rilassata", tail="riposo", expr="neutra", bob=0.0)


def side_pose(**kw) -> dict:
    p = dict(SIDE_TPOSE)
    p.update(kw)
    return p


def _side_leg(hx_, hy, a1, a2, k):
    """a1: coscia avanti (>0) dalla verticale; a2: piega del ginocchio (>0 lo stinco va indietro)."""
    t1 = math.radians(a1)
    t2 = math.radians(a1 - a2)
    kx, ky = hx_ + math.sin(t1) * SK["thigh"] * k, hy + math.cos(t1) * SK["thigh"] * k
    ax, ay = kx + math.sin(t2) * SK["shin"] * k, ky + math.cos(t2) * SK["shin"] * k
    return (kx, ky), (ax, ay)


def _side_arm(sx, sy, a1, a2, k):
    """a1: braccio avanti (>0) dalla verticale; a2: piega del gomito in avanti (>0)."""
    t1, t2 = math.radians(a1), math.radians(a1 + a2)
    ex, ey = sx + math.sin(t1) * SK["upper_arm"] * k, sy + math.cos(t1) * SK["upper_arm"] * k
    wx, wy = ex + math.sin(t2) * SK["forearm"] * k, ey + math.cos(t2) * SK["forearm"] * k
    return (ex, ey), (wx, wy), math.degrees(math.atan2(math.cos(t2), math.sin(t2)))


def joints_side(x, g, k=1.0, p=None) -> dict:
    p = p or SIDE_TPOSE
    b = p.get("bob", 0) * k
    J = {"testa": (x + 2 * k, g - 120 * k + b), "collo": (x + 1 * k, g - 99 * k + b),
         "spalla": (x + 1 * k, g - 90 * k + b), "anca": (x - 1 * k, g - 56 * k + b),
         "radice coda": (x - 12 * k, g - 58 * k + b)}
    kn, an = _side_leg(x - 1 * k, g - 56 * k + b, p["near_leg"][0], p["near_leg"][1], k)
    J["ginocchio"], J["caviglia"] = kn, an
    if not p.get("tpose"):
        el, wr, _ = _side_arm(x + 1 * k, g - 90 * k + b, *p["near_arm"], k)
        J["gomito"], J["polso"] = el, wr
    return J


def body_side(c, x, g, k=1.0, p=None) -> None:
    """Personaggio di profilo (guarda a destra). (x, g) = centro sul suolo."""
    p = p or SIDE_TPOSE
    e = EXPR[p["expr"]] if isinstance(p["expr"], str) else p["expr"]
    b = p.get("bob", 0) * k
    if p.get("auto_ground"):     # il piede più basso tocca il suolo
        low = max(_side_leg(x, g - 56 * k, l[0], l[1], k)[1][1] for l in (p["near_leg"], p["far_leg"]))
        b = (g - 9 * k) - low
    sx, sy = x + 1 * k, g - 90 * k + b
    hx_, hy = x - 1 * k, g - 56 * k + b

    def leg(prm, bias):
        a1, a2, fa = prm
        kn, an = _side_leg(hx_ + (4 * k if bias else 0), hy, a1, a2, k)
        ground = g if an[1] > g - 11 * k else None
        foot_side(c, an[0], an[1], k * FK, ang=fa, ground=ground, bias=bias)
        fill(c, tube(c, [(hx_ + (4 * k if bias else 0), hy), kn, an], [r * k for r in LEG_R]), "pelo", bias=bias)

    def arm(prm, hpose, bias):
        el, wr, hang = _side_arm(sx, sy, *prm, k)
        fill(c, tube(c, [(sx, sy), el, wr], [r * k for r in ARM_R]), "pelo", bias=bias)
        hand(c, wr[0], wr[1], hang, k * HK, hpose, mirror=False, view="dorso", bias=bias)

    if not p.get("tpose"):
        arm(p["far_arm"], p["hand_far"], -0.2)
    leg(p["far_leg"], -0.2)
    tail(c, x - 12 * k, g - 58 * k + b, k, p["tail"])
    fill(c, oval(c, x - 1 * k, g - 60 * k + b, 13.5 * k, 10.5 * k), "pelo")
    leg(p["near_leg"], 0.0)
    tor = union(c, [oval(c, x + 1 * k, g - 79 * k + b, 14 * k, 19.5 * k),
                    oval(c, x + 4 * k, g - 86 * k + b, 12.5 * k, 12 * k)], (x + 1 * k, g - 82 * k + b, 15 * k, 20 * k))
    belly = oval(c, x + 10 * k, g - 78 * k + b, 8 * k, 16 * k)
    fill(c, tor, "pelo", subs=[(within(tor, belly), "crema")])
    band = poly(c, [(x - 9 * k, g - 102 * k + b), (x + 11 * k, g - 99.5 * k + b), (x + 13 * k, g - 94.5 * k + b),
                    (x - 9 * k, g - 97 * k + b)])
    fill(c, band, "bandana")
    head_side(c, x + 2 * k, g - 120 * k + b, k, e)
    for fl, bs in (([(x + 11 * k, g - 95 * k + b), (x + 9 * k, g - 87 * k + b), (x + 12 * k, g - 88.5 * k + b),
                     (x + 13.5 * k, g - 86 * k + b), (x + 14.5 * k, g - 94 * k + b)], -0.08),):
        fill(c, poly(c, fl), "bandana", bias=bs)
    fill(c, oval(c, x + 13 * k, g - 96 * k + b, 3 * k, 2.6 * k), "bandana", bias=0.1)
    if p.get("tpose"):
        # braccio vicino puntato verso di noi (T-pose vista di lato): spalla e mano di scorcio
        fill(c, oval(c, sx, sy + 1 * k, 7.2 * k, 7.2 * k), "pelo")
        fill(c, oval(c, sx, sy + 1 * k, 4.6 * k, 4.6 * k), "pelo", bias=0.05)
        h = oval(c, sx, sy + 1.5 * k, 5.6 * k, 3.6 * k)
        fill(c, h, "pelo", bias=0.1)
        for dx in (-2.8, 0, 2.8):
            fill(c, oval(c, sx + dx * k, sy + 4.8 * k, 1.9 * k, 1.9 * k), "pelo", bias=0.05)
    else:
        arm(p["near_arm"], p["hand_near"], 0.0)
