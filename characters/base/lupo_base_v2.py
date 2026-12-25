# LUPO BASE v2 (UFFICIALE, approvato dal titolare): ricostruzione in codice di reference/lupo_base/lupo_base_v2_riferimento.jpg.
# NON MODIFICARE: è il riferimento. Copia di characters/lupo3.py.
"""Lupo mascotte v2: più tondo, più espressivo, corpo unico.

Riferimento d'aspetto: reference/lupo/lupo_master_tpose.png e lupo_hero.png (branch del progetto lupo).
Tutto disegnato in codice su griglia nativa (pixel 1:1, mai bitmap ingrandite).

Differenze dalla v1 (characters/lupo.py):
- il corpo (busto, pancia, gambe, piedi) è UNA sola sagoma con un solo contorno esterno;
  le braccia si attaccano alla spalla senza linea (giunzione) e dove passano davanti al corpo
  hanno una linea morbida (marrone scuro), non nera: sembra un corpo unico, non pezzi montati;
- luce "gonfia": la normale viene dalla sagoma sfocata, così le forme sono tonde come un peluche;
- testa grande (circa 1/3 dell'altezza) e soffice, ciuffi a punta su guance, fronte e nuca;
- maschera crema sul muso e sulle guance, sopracciglia nere spesse, occhi grandi con palpebra;
- piedi grandi con dita crema, coda grande a "C" con punta crema a zig-zag.
"""
from __future__ import annotations

import math

import numpy as np

from engine import px

hx = px.hx


def _r(*c):
    return np.stack([hx(x) for x in c])


# ---------------------------------------------------------------------------
# Palette: il pelo e la crema cambiano, il resto (bandana rossa, occhi ambra) resta il marchio
# ---------------------------------------------------------------------------
COMMON = dict(
    red=_r("#5a0c12", "#8e161a", "#c4261f", "#e8432c", "#ff7550"),
    amber=_r("#6a2c06", "#a85a0c", "#e08c16", "#f8b830", "#ffe07a"),
    verde=_r("#1a4a30", "#2c7a44", "#48ac5c", "#84d67c", "#c6f2a8"),     # occhi verde chiaro
    dark=_r("#0c0808", "#1c1416", "#2e2428", "#4a3e44"),
    white=_r("#d8cfc4", "#f1ebe0", "#fffcf4"),
    mouth=_r("#2a0608", "#55101a", "#7e1e28"),
    tongue=_r("#8a2436", "#c84456", "#ec6e74", "#ff9e98"),
    ink=hx("#160a08"),
)
PALETTES = {
    "cioccolato": dict(fur=_r("#341609", "#55270f", "#773a1a", "#985226", "#b86d35"),
                       cream=_r("#b8834c", "#dcae72", "#f0cf98", "#fae6bf", "#fff6e0")),
    "castagna": dict(fur=_r("#3e1408", "#6a2410", "#963818", "#bc5422", "#dc7834"),
                     cream=_r("#c08a52", "#e2b478", "#f4d49e", "#fce8c4", "#fff8e6")),
    "grigio lupo": dict(fur=_r("#1e2030", "#363a4c", "#545a6e", "#787e92", "#9ea4b6"),
                        cream=_r("#9a9088", "#c2b8ac", "#ddd4c6", "#efe8dc", "#fffaf0")),
    "carbone": dict(fur=_r("#0e0c14", "#1c1a26", "#2e2a3c", "#433e56", "#5c5672"),
                    cream=_r("#a8865e", "#cca878", "#e4c898", "#f4e0bc", "#fff2dc")),
    "sabbia": dict(fur=_r("#4a2c10", "#7a4c1c", "#a2702c", "#c4923e", "#deb458"),
                   cream=_r("#c49a66", "#e4c08c", "#f4dcb0", "#fcecd0", "#fffaee")),
    "notte": dict(fur=_r("#10142c", "#1e2648", "#2e3a6a", "#44548e", "#6072b0"),
                  cream=_r("#9a8a86", "#c4b2a4", "#e0d0be", "#f0e6d6", "#fff8ec")),
}
BG = "#f6ecd2"


def palette(name="cioccolato", eyes="amber") -> dict:
    """eyes = nome della rampa dell'iride ("amber" o "verde")."""
    p = dict(COMMON)
    p.update(PALETTES[name])
    p["iris"] = COMMON[eyes]
    return p


LIGHT = np.array([-0.5, -0.72, 0.55])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


# ---------------------------------------------------------------------------
# Superficie di disegno
# ---------------------------------------------------------------------------
class Fig:
    def __init__(self, w, h, P, bg=BG):
        self.w, self.h, self.P = w, h, P
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32) + 0.5, np.arange(h, dtype=np.float32) + 0.5)
        self.X, self.Y = X, Y
        self.xi, self.yi = np.meshgrid(np.arange(w), np.arange(h))
        self.rgb = np.zeros((h, w, 3), np.uint8)
        self.rgb[:] = hx(bg)
        self.alpha = np.zeros((h, w), bool)


# --- maschere -------------------------------------------------------------------
def oval(F, cx, cy, rx, ry, ang=0.0, zig=0.0, nz=9, phase=0.0):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    du, dv = F.X - cx, F.Y - cy
    lu = (du * ca + dv * sa) / rx
    lv = (-du * sa + dv * ca) / ry
    r2 = lu * lu + lv * lv
    if zig:
        th = np.arctan2(lv, lu) / (2 * np.pi) * nz + phase
        tri = np.abs((th % 1.0) - 0.5) * 2
        lim = (1 + zig * (tri - 0.5)) ** 2
        return r2 <= lim
    return r2 <= 1.0


def poly(F, pts):
    p = np.asarray(pts, np.float32)
    inside = np.zeros(F.X.shape, bool)
    for i in range(len(p)):
        x0, y0 = p[i]
        x1, y1 = p[(i + 1) % len(p)]
        if y0 == y1:
            continue
        cond = (y0 > F.Y) != (y1 > F.Y)
        xint = x0 + (F.Y - y0) * (x1 - x0) / (y1 - y0)
        inside ^= cond & (F.X < xint)
    return inside


def tube(F, pts, rads, fluff=0.0, nfl=6, phase=0.0):
    """Tubo a raggio variabile. Restituisce (maschera, s lungo il tubo 0..1, lato -1..1)."""
    p = np.asarray(pts, np.float32).reshape(-1, 2)
    rd = np.asarray(rads, np.float32).reshape(-1)
    best = np.full(F.X.shape, -1e9, np.float32)
    s = np.zeros(F.X.shape, np.float32)
    side = np.zeros(F.X.shape, np.float32)
    n = len(p) - 1
    for i in range(n):
        (x0, y0), (x1, y1) = p[i], p[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1e-3
        t = np.clip(((F.X - x0) * dx + (F.Y - y0) * dy) / (L * L), 0, 1)
        ox, oy = F.X - (x0 + t * dx), F.Y - (y0 + t * dy)
        rr = rd[i] + (rd[i + 1] - rd[i]) * t
        if fluff:
            q = np.arctan2(oy, ox) / (2 * np.pi) * nfl + (i + t) * 1.3 + phase
            rr = rr * (1 + fluff * (np.abs((q % 1.0) - 0.5) * 2 - 0.35))
        dist = np.sqrt(ox * ox + oy * oy)
        score = 1 - dist / np.maximum(rr, 1e-3)
        up = score > best
        best = np.where(up, score, best)
        s = np.where(up, (i + t) / n, s)
        side = np.where(up, (-ox * dy + oy * dx) / L / np.maximum(rr, 1e-3), side)
    return best >= 0, s, side


def seg(F, pts, w):
    """Linea spessa w lungo una spezzata."""
    m = np.zeros(F.X.shape, bool)
    p = np.asarray(pts, np.float32)
    for i in range(len(p) - 1):
        (x0, y0), (x1, y1) = p[i], p[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy or 1e-6
        t = np.clip(((F.X - x0) * dx + (F.Y - y0) * dy) / L2, 0, 1)
        d2 = (F.X - x0 - t * dx) ** 2 + (F.Y - y0 - t * dy) ** 2
        m |= d2 <= (w / 2) ** 2 + 0.2
    return m


def bez(pts, n=20):
    p = np.asarray(pts, np.float32)
    t = np.linspace(0, 1, n)[:, None]
    if len(p) == 2:
        return p[0] * (1 - t) + p[1] * t
    if len(p) == 3:
        return (1 - t) ** 2 * p[0] + 2 * (1 - t) * t * p[1] + t * t * p[2]
    return (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3]


def spikes(F, cx, cy, rx, ry, angles, lengths, hw=10.0, curl=0.0, mirror=True):
    """Ciuffi a foglia (lati gonfi, punta netta) attorno a un'ellisse: angoli in gradi
    (0 = destra, 90 = giù). curl piega la punta verso il basso; con mirror=True la piega è
    speculare a sinistra e a destra (testa simmetrica)."""
    m = np.zeros(F.X.shape, bool)
    for a, L in zip(angles, lengths):
        c = curl
        if mirror:
            ca = math.cos(math.radians(a))
            c = 0.0 if abs(ca) < 0.08 else (curl if ca > 0 else -curl)
        b0 = math.radians(a - hw)
        b1 = math.radians(a + hw)
        p0 = np.array([cx + rx * 0.94 * math.cos(b0), cy + ry * 0.94 * math.sin(b0)])
        p1 = np.array([cx + rx * 0.94 * math.cos(b1), cy + ry * 0.94 * math.sin(b1)])
        t = math.radians(a + c)
        tip = np.array([cx + (rx + L) * math.cos(t), cy + (ry + L) * math.sin(t)])
        mid = (p0 + p1) / 2
        # lati leggermente gonfi: punto di controllo spostato verso l'esterno
        bulge = 0.22 * L
        n0 = np.array([math.cos(b0), math.sin(b0)])
        n1 = np.array([math.cos(b1), math.sin(b1)])
        c0 = (p0 + tip) / 2 + n0 * bulge * 0.45 + (p0 - mid) * 0.5
        c1 = (p1 + tip) / 2 + n1 * bulge * 0.45 + (p1 - mid) * 0.5
        # punta smussata: due punti vicini alla punta uniti da un piccolo arco
        ax_ = (tip - mid) / (np.linalg.norm(tip - mid) + 1e-6)
        pp = np.array([-ax_[1], ax_[0]])
        w = 0.11 * L
        ta, tb = tip - ax_ * w + pp * w, tip - ax_ * w - pp * w
        if np.dot(ta - tb, p0 - p1) < 0:
            ta, tb = tb, ta
        pts = np.vstack([bez([p0, c0, ta], 8), bez([ta, tip, tb], 5), bez([tb, c1, p1], 8)])
        m |= poly(F, pts)
    return m


def disc(F, cx, cy, r):
    return (F.X - cx) ** 2 + (F.Y - cy) ** 2 <= r * r


# --- luce e colore -----------------------------------------------------------------
def _blur(a, r):
    r = max(1, int(round(r)))
    k = 2 * r + 1
    p = np.pad(a, r, mode="edge")
    c = np.cumsum(np.pad(p, ((0, 0), (1, 0))), axis=1)
    a = (c[:, k:] - c[:, :-k]) / k
    c = np.cumsum(np.pad(a, ((1, 0), (0, 0))), axis=0)
    return (c[k:, :] - c[:-k, :]) / k


def inflate(mask, blur):
    """Valore di luce 0..1 da una sagoma 'gonfiata' (peluche)."""
    h = _blur(_blur(mask.astype(np.float32), blur), blur)
    gy, gx = np.gradient(h)
    K = 2.4 * blur
    nx, ny = -gx * K, -gy * K
    n2 = nx * nx + ny * ny
    sc = np.where(n2 > 0.9, np.sqrt(0.9 / np.maximum(n2, 1e-6)), 1.0)
    nx, ny = nx * sc, ny * sc
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    d = np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1)
    v = 0.22 + 0.78 * d
    return v * (0.78 + 0.22 * np.clip(h * 1.6, 0, 1))


def tones(F, rmp, v, band=0.3):
    n = len(rmp)
    t = np.clip(v, 0, 1) * (n - 1)
    b = np.floor(t)
    f = np.clip((t - b - 0.5) / band + 0.5, 0, 1)
    th = px.BAYER4[F.yi % 4, F.xi % 4]
    return rmp[np.clip(b + (f > th), 0, n - 1).astype(np.int64)]


def _shift_any(m):
    p = np.pad(m, 1, constant_values=False)
    return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


def _edge(mask):
    p = np.pad(mask, 1, constant_values=False)
    inner = p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return mask & ~inner


def layer(F, mask, mats, blur=6.0, joins=(), bias=0.0, fur=True, v=None, ink=True):
    """Dipinge una parte. mats = [(maschera o None, nome rampa), ...] (la prima copre tutto).
    Contorno: nero verso lo sfondo, marrone scuro (morbido) dove la parte sta davanti al corpo,
    nessuna linea nelle giunzioni (dischi in joins): così il corpo resta unico."""
    if not mask.any():
        return
    if v is None:
        v = inflate(mask, blur) + bias
    v = np.asarray(v, np.float32)
    if fur:
        h = ((F.xi * 7 + F.yi * 13) * 2654435761 % 1000) / 1000.0
        strokes = (((F.xi + (F.yi // 3) * 2) % 7) == 0) & (h > 0.35)
        v = v - 0.06 * strokes
    col = tones(F, F.P[mats[0][1]], v)
    for item in mats[1:]:
        m, rn = item[0], item[1]
        c2 = tones(F, F.P[rn], v + (item[2] if len(item) > 2 else 0.0))
        col[m] = c2[m]
    edge = _edge(mask)
    bgn = _shift_any(~mask & ~F.alpha)
    # il bordo della tela conta come sfondo
    border = np.zeros_like(mask)
    border[0, :] = border[-1, :] = border[:, 0] = border[:, -1] = True
    outer = edge & (bgn | border)
    inner = edge & ~outer & _shift_any(~mask & F.alpha)
    jm = np.zeros_like(mask)
    for (jx, jy, jr) in joins:
        jm |= disc(F, jx, jy, jr)
    if ink:
        col[outer & ~jm] = F.P["ink"]
    col[inner & ~jm] = (col[inner & ~jm].astype(np.float32) * 0.5).astype(np.uint8)
    F.rgb[mask] = col[mask]
    F.alpha |= mask


def flat(F, mask, color, outline=True):
    if not mask.any():
        return
    F.rgb[mask] = color
    if outline:
        F.rgb[_edge(mask)] = F.P["ink"]
    F.alpha |= mask


def line(F, pts, w, color=None):
    m = seg(F, pts, w)
    F.rgb[m] = F.P["ink"] if color is None else color
    F.alpha |= m


def dot(F, x, y, color, n=1):
    xi, yi = int(math.floor(x)), int(math.floor(y))
    F.rgb[max(0, yi):max(0, yi + n), max(0, xi):max(0, xi + n)] = color


def rotp(pts, ang, cx, cy, k, s=1):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (s * x * ca - y * sa * s) * k, cy + (s * x * sa * s + y * ca) * k) for x, y in pts]


# ---------------------------------------------------------------------------
# ESPRESSIONI (dati)
# ---------------------------------------------------------------------------
# eyes: open | wide | happy | closed | (sx, dx); lid: palpebra 0..1; slant: >0 grinta, <0 tristezza
# look: (dx, dy); brow: (alzata, inclinazione >0 = V arrabbiata, <0 = preoccupata, arco)
# brow_r: alzata extra del sopracciglio destro; mouth: smirk | smile | laugh | shout | o | oh | frown |
# grumpy | wavy | grin; ears: gradi verso l'esterno (0 dritte, 30 di lato, 75 basse)
EXPR = {
    "sicuro":      dict(eyes="open", lid=0.22, slant=0.6, look=(0.15, 0), brow=(0, 1.6, 1), brow_r=2, mouth="smirk", ears=4),
    "risata":      dict(eyes="happy", brow=(3, -1.0, 2), mouth="laugh", ears=-6),
    "arrabbiato":  dict(eyes="open", lid=0.3, slant=1.6, look=(0, 0.1), brow=(-2, 3.4, 0), mouth="shout", ears=28),
    "imbronciato": dict(eyes="open", lid=0.42, slant=1.2, look=(-0.6, 0.2), brow=(-1, 2.6, 0), mouth="grumpy", ears=22),
    "sorpreso":    dict(eyes="wide", brow=(6, -1.2, 3), mouth="o", ears=-10),
    "occhiolino":  dict(eyes=("closed", "open"), lid=0.1, brow=(0, 1.0, 1), brow_r=3, mouth="smile", ears=4),
    "spaventato":  dict(eyes="wide", look=(0, -0.2), brow=(7, -2.6, 2), mouth="oh", ears=60),
    "preoccupato": dict(eyes="open", lid=0.2, slant=-1.4, look=(0.4, 0.5), brow=(2, -2.4, 0), mouth="wavy", ears=70),
    "determinato": dict(eyes="open", lid=0.36, slant=1.4, brow=(-2, 3.0, 0), mouth="grin", ears=24),
}


# ---------------------------------------------------------------------------
# TESTA
# ---------------------------------------------------------------------------
def ear(F, x, y, k, s, ang, back=False, dim=0.0):
    """Orecchio grande a punta (s = -1 sinistra, +1 destra), perno alla base."""
    out = [(-9, 4), (-2, -14), (4, -27), (7, -24), (10, -10), (10, 6)]
    inn = [(-4, 1), (2, -18), (4, -20), (6, -10), (6, 3)]
    a = s * ang
    om = poly(F, rotp(out, a, x, y, k, s))
    mats = [(None, "fur")]
    if not back:
        im = poly(F, rotp(inn, a, x, y, k, s)) & om
        mats.append((im, "cream"))
    layer(F, om, mats, blur=3 * k, bias=dim, fur=False)


def apertura(ang, s):
    """Angolo da dare a ear() per l'orecchio di fronte o da dietro. ear() specchia già la forma: con lo stesso angolo la
    sinistra (s = -1) girava verso l'interno e la base si staccava dalla testa (Andrei, 25/12/2026). Oltre i 4 gradi
    della faccia normale, che resta identica al disegno approvato, si apre verso l'esterno come la destra."""
    return ang if s > 0 or ang <= 4 else 8 - ang


def eye(F, ex, ey, k, s, mode, e):
    P = F.P
    lid = e.get("lid", 0.0)
    slant = e.get("slant", 0.0)
    lx, ly = e.get("look", (0, 0))
    if mode in ("happy", "closed"):
        if mode == "happy":
            pts = bez([(ex - 6 * k, ey + 2 * k), (ex, ey - 6 * k), (ex + 6 * k, ey + 2 * k)])
        else:
            pts = bez([(ex - 6 * k, ey - 0.5 * k), (ex, ey + 3.5 * k), (ex + 6 * k, ey - 0.5 * k)])
        line(F, pts, 2.0 * k)
        return
    rx, ry = 6.8 * k, 8.2 * k
    irx, iry, prx, pry = 4.8 * k, 6.0 * k, 2.6 * k, 3.6 * k
    if mode == "wide":
        rx, ry = 7.0 * k, 8.6 * k
        irx, iry, prx, pry = 3.2 * k, 4.0 * k, 1.5 * k, 2.1 * k
    sc = oval(F, ex, ey, rx, ry, ang=-s * 6)
    top = ey - ry + lid * 2 * ry
    lidline = top + slant * (-s) * (F.X - ex) * 0.42 * (1 if lid > 0 else 0)
    vis = sc & (F.Y >= lidline)
    ix = ex + lx * 1.9 * k - s * 0.6 * k
    iy = ey + ly * 2.0 * k + 0.8 * k
    iris = oval(F, ix, iy, irx, iry) & vis
    pup = oval(F, ix + lx * 0.4 * k, iy + 0.4 * k, prx, pry) & vis
    F.rgb[vis] = P["white"][2]
    # ombra della palpebra sul bianco
    F.rgb[vis & (F.Y < lidline + 1.6 * k)] = P["white"][1]
    # iride ambra: più scura in alto
    t = np.clip((F.Y - (iy - iry)) / (2 * iry), 0, 1)
    ic = P.get("iris", P["amber"])[np.clip((t * 4.2).astype(int), 0, 4)]
    F.rgb[iris] = ic[iris]
    F.rgb[pup] = P["dark"][0]
    F.alpha |= vis
    edge = _edge(vis)
    F.rgb[edge] = P["ink"]
    # palpebra superiore spessa + ciglio esterno
    topedge = vis & ~np.roll(vis, 1, axis=0)
    thick = topedge | np.roll(topedge, 1, axis=0)
    if k > 1.3:
        thick |= np.roll(topedge, 2, axis=0)
    F.rgb[thick & vis] = P["ink"]
    # riflessi
    if (iris & oval(F, ix - 1.8 * k, iy - 2.4 * k, 1.2 * k, 1.2 * k)).any():
        dot(F, ix - 2.4 * k, iy - 3.0 * k, P["white"][2], max(1, int(round(1.8 * k))))
        dot(F, ix + 1.4 * k, iy + 1.6 * k, P["white"][2], max(1, int(round(0.9 * k))))


def brow(F, ex, ey, k, s, raise_, tilt, arch):
    yi = ey - 10.5 * k - raise_ * k + tilt * 0.8 * k
    yo = ey - 12 * k - raise_ * k - tilt * 0.3 * k
    ym = (yi + yo) / 2 - (2.0 + arch * 0.8) * k
    pts = bez([(ex - s * 5.0 * k, yi), (ex + s * 1.0 * k, ym), (ex + s * 7.0 * k, yo)], 14)
    m, sv, _ = tube(F, pts, np.linspace(2.0, 0.8, len(pts)) * k)
    flat(F, m, F.P["dark"][1])


def mouth(F, mx, my, k, kind):
    """my = punto sotto il naso."""
    P = F.P
    w = max(1.2, 1.5 * k)
    line(F, [(mx, my), (mx, my + 2.6 * k)], w)
    y0 = my + 2.6 * k
    if kind in ("smile", "smirk", "grin"):
        rl = 10 if kind != "smirk" else 8
        rr = 10.5
        dl = 0 if kind != "smirk" else 2.0
        left = bez([(mx, y0), (mx - 5 * k, y0 + 3.2 * k), (mx - rl * k, y0 - 3.0 * k + dl * k)])
        right = bez([(mx, y0), (mx + 5.5 * k, y0 + 3.2 * k), (mx + rr * k, y0 - 4.2 * k)])
        if kind == "grin":       # denti stretti in un sorriso tirato
            m = poly(F, np.vstack([bez([(mx - 11 * k, y0 - 1.5 * k), (mx, y0 + 2.5 * k), (mx + 11 * k, y0 - 1.5 * k)]),
                                   bez([(mx + 11 * k, y0 - 1.5 * k), (mx, y0 + 9 * k), (mx - 11 * k, y0 - 1.5 * k)])]))
            t = max(1, int(round(0.8 * k)))
            bordo = m.copy()                 # contorno scuro tutto intorno
            for _ in range(t):
                b = bordo.copy()
                b[1:] |= bordo[:-1]; b[:-1] |= bordo[1:]; b[:, 1:] |= bordo[:, :-1]; b[:, :-1] |= bordo[:, 1:]
                bordo = b
            flat(F, bordo, P["ink"])
            flat(F, m, P["white"][2])
            for dx in (-6, -2, 2, 6):        # fessure tra i denti: solo dentro la bocca, mai sul mento
                flat(F, m & (np.abs(F.X - (mx + dx * k)) <= t / 2), P["ink"])
            return
        line(F, left, w)
        line(F, right, w)
        # angoli all'insù (fossette)
        line(F, [tuple(right[-1]), (mx + (rr + 1.2) * k, y0 - 2.6 * k)], w * 0.8)
        if kind == "smile":
            line(F, [tuple(left[-1]), (mx - (rl + 1.2) * k, y0 - 1.6 * k)], w * 0.8)
        return
    if kind in ("laugh", "shout"):
        if kind == "laugh":
            top = bez([(mx - 12 * k, y0 - 3 * k), (mx - 5 * k, y0 + 1.8 * k), (mx, y0), (mx + 5 * k, y0 + 1.8 * k),
                       (mx + 12 * k, y0 - 3 * k)][::2])
            topf = np.vstack([bez([(mx - 12 * k, y0 - 3 * k), (mx - 5 * k, y0 + 2 * k), (mx, y0)]),
                              bez([(mx, y0), (mx + 5 * k, y0 + 2 * k), (mx + 12 * k, y0 - 3 * k)])])
            bot = bez([(mx + 12 * k, y0 - 3 * k), (mx + 9 * k, y0 + 17 * k), (mx - 9 * k, y0 + 17 * k), (mx - 12 * k, y0 - 3 * k)])
            _ = top
        else:
            topf = bez([(mx - 10 * k, y0 + 1 * k), (mx, y0 - 1 * k), (mx + 10 * k, y0 + 1 * k)])
            bot = bez([(mx + 10 * k, y0 + 1 * k), (mx + 8 * k, y0 + 15 * k), (mx - 8 * k, y0 + 15 * k), (mx - 10 * k, y0 + 1 * k)])
        m = poly(F, np.vstack([topf, bot]))
        F.rgb[m] = P["mouth"][1]
        F.rgb[m & (F.Y < y0 + 5 * k)] = P["mouth"][0]
        tg = oval(F, mx, y0 + (13 if kind == "laugh" else 12) * k, 7 * k, 4.5 * k) & m
        F.rgb[tg] = P["tongue"][2]
        F.rgb[tg & (F.Y < y0 + 11 * k)] = P["tongue"][1]
        F.alpha |= m
        for sd in (-1, 1):          # canini
            fx = mx + sd * (7.5 if kind == "laugh" else 6.5) * k
            fy = y0 + (0.5 if kind == "laugh" else 0.2) * k
            flat(F, poly(F, [(fx - 2.2 * k, fy - 0.5 * k), (fx + 2.2 * k, fy - 0.5 * k), (fx, fy + 4.4 * k)]) & m,
                 P["white"][2], outline=False)
            if kind == "shout":
                fy2 = y0 + 14 * k
                flat(F, poly(F, [(fx - 2 * k, fy2), (fx + 2 * k, fy2), (fx, fy2 - 4 * k)]) & m, P["white"][2], outline=False)
        F.rgb[_edge(m)] = P["ink"]
        return
    if kind in ("o", "oh"):
        rx, ry = (3.8, 4.6) if kind == "o" else (6.5, 8.0)
        m = oval(F, mx, y0 + (ry + 1) * k, rx * k, ry * k)
        F.rgb[m] = P["mouth"][1]
        tg = oval(F, mx, y0 + (2 * ry + 0.5) * k, rx * 0.8 * k, ry * 0.45 * k) & m
        F.rgb[tg] = P["tongue"][2]
        F.rgb[_edge(m)] = P["ink"]
        F.alpha |= m
        return
    if kind == "frown":
        line(F, bez([(mx - 9 * k, y0 + 6 * k), (mx, y0 - 0.5 * k), (mx + 9 * k, y0 + 6 * k)]), w)
    elif kind == "grumpy":
        line(F, bez([(mx - 8 * k, y0 + 5 * k), (mx - 3 * k, y0 + 2.5 * k), (mx + 4 * k, y0 + 2.5 * k), (mx + 8 * k, y0 + 4.5 * k)]), w)
    elif kind == "wavy":
        pts = [(mx - 9 * k + i * 3 * k, y0 + 4 * k + (1.6 if i % 2 else -0.6) * k) for i in range(7)]
        line(F, pts, w)


def head(F, x, y, k, e=None, back=False):
    """Testa vista davanti o da dietro. (x, y) = centro del cranio."""
    e = e or EXPR["sicuro"]
    ea = e.get("ears", 4)
    for s in (-1, 1):
        ear(F, x + s * 14.5 * k, y - 13 * k, k, s, apertura(ea, s), back=back)
    sk = oval(F, x, y, 25 * k, 21 * k)
    # basette: 3 ciuffi per lato, uguali e speculari, che scendono verso il basso (la prima, all'altezza degli
    # occhi, resta del colore del pelo; le altre sono crema). Testa liscia in alto: niente ciuffo.
    ang = [-4, 16, 36]                              # basette: punte che salgono verso l'alto (come la v1)
    ln = [7.5 * k, 9 * k, 7.5 * k]
    ch = spikes(F, x, y, 25 * k, 21 * k, ang + [180 - a for a in ang], ln + ln, hw=10, curl=-18)
    chin = np.zeros_like(sk)                       # mento tondo e liscio
    top = spikes(F, x, y, 25 * k, 21 * k, [-108, -90, -72], [4.5 * k, 6.5 * k, 4.5 * k], hw=10, curl=-6)
    tuft = top & ~oval(F, x, y + 1 * k, 24 * k, 18.5 * k)    # ciuffo in testa, crema con ombra
    hm = sk | ch | top | oval(F, x, y + 4 * k, 27 * k, 17 * k)   # guance piene e larghe
    if back:
        layer(F, hm, [(None, "fur"), (tuft, "cream", -0.3)], blur=9 * k)
        return
    cream = (oval(F, x, y + 9 * k, 21.5 * k, 13 * k) |
             oval(F, x - 14 * k, y + 7 * k, 11.5 * k, 9 * k) | oval(F, x + 14 * k, y + 7 * k, 11.5 * k, 9 * k) |
             (ch & (F.Y > y + 2 * k)) | chin)
    cream &= ~poly(F, [(x - 5 * k, y - 9 * k), (x + 5 * k, y - 9 * k), (x + 3.2 * k, y + 1 * k), (x - 3.2 * k, y + 1 * k)])
    layer(F, hm, [(None, "fur"), (cream & hm, "cream"), (tuft, "cream", -0.3)], blur=9 * k)
    # naso
    nm = oval(F, x, y + 5.4 * k, 5.4 * k, 3.8 * k) | poly(F, [(x - 4.6 * k, y + 4.2 * k), (x + 4.6 * k, y + 4.2 * k), (x, y + 9.6 * k)])
    v = np.clip(0.9 - (F.Y - (y + 2.2 * k)) / (8 * k), 0, 1)
    layer(F, nm, [(None, "dark")], v=v, fur=False)
    dot(F, x - 2.6 * k, y + 3.2 * k, F.P["white"][2], max(1, int(round(1.6 * k))))
    dot(F, x - 2.6 * k + max(1, int(round(1.6 * k))), y + 3.2 * k, F.P["white"][1], max(1, int(round(1.0 * k))))
    mouth(F, x, y + 9.4 * k, k, e.get("mouth", "smirk"))
    modes = e.get("eyes", "open")
    modes = (modes, modes) if isinstance(modes, str) else modes
    br = e.get("brow", (0, 0, 0))
    for i, s in enumerate((-1, 1)):
        ex, ey = x + s * 10.5 * k, y - 2.5 * k
        eye(F, ex, ey, k, s, modes[i], e)
        brow(F, ex, ey, k, s, br[0] + (e.get("brow_r", 0) if s > 0 else 0), br[1], br[2])


def head_side(F, x, y, k, e=None):
    """Testa di profilo (muso a destra)."""
    e = e or EXPR["sicuro"]
    far = poly(F, rotp([(-8, 4), (-1, -14), (4, -27), (7, -24), (9, -10), (9, 6)], 10, x + 3 * k, y - 15 * k, k))
    layer(F, far, [(None, "fur")], blur=3 * k, bias=-0.15, fur=False)
    ear(F, x - 5 * k, y - 14 * k, k, 1, -6)
    sk = oval(F, x, y, 22 * k, 21 * k)
    back = spikes(F, x, y, 22 * k, 21 * k, [128, 150, 172], [6 * k, 8 * k, 6.5 * k], hw=11, curl=-16, mirror=False)
    cheek = spikes(F, x, y, 22 * k, 21 * k, [118, 138], [6.5 * k, 7.5 * k], hw=10, curl=18, mirror=False)
    top = spikes(F, x, y, 22 * k, 21 * k, [-116, -98, -80], [4.5 * k, 6.5 * k, 4.5 * k], hw=10, curl=-10, mirror=False)
    tuft = top & ~oval(F, x, y + 1 * k, 21 * k, 18.5 * k)
    muz = oval(F, x + 20 * k, y + 6 * k, 15 * k, 8.5 * k, ang=-8)
    hm = sk | back | cheek | top | muz
    cream = (oval(F, x + 8 * k, y + 10 * k, 17 * k, 9 * k) | (muz & (F.Y > y + 4 * k - (F.X - x) * 0.12)) | cheek)
    layer(F, hm, [(None, "fur"), (cream & hm, "cream"), (tuft, "cream", -0.3)], blur=9 * k)
    nm = oval(F, x + 34 * k, y + 1.5 * k, 4.4 * k, 3.8 * k)
    layer(F, nm, [(None, "dark")], v=np.clip(0.9 - (F.Y - (y - 2 * k)) / (8 * k), 0, 1), fur=False)
    dot(F, x + 32.5 * k, y - 0.6 * k, F.P["white"][2], max(1, int(round(1.4 * k))))
    w = max(1.2, 1.5 * k)
    mk = e.get("mouth", "smirk")
    if mk in ("laugh", "shout", "oh"):
        m = poly(F, [(x + 31 * k, y + 6 * k), (x + 13 * k, y + 8 * k), (x + 22 * k, y + 16 * k)])
        flat(F, m, F.P["mouth"][1])
    else:
        line(F, bez([(x + 32 * k, y + 6.5 * k), (x + 22 * k, y + 11 * k), (x + 12 * k, y + 6 * k)]), w)
        line(F, [(x + 12 * k, y + 6 * k), (x + 10.5 * k, y + 3.6 * k)], w * 0.8)
    ex, ey = x + 13 * k, y - 4 * k
    sc = oval(F, ex, ey, 4.6 * k, 7.6 * k)
    lid = e.get("lid", 0.0)
    vis = sc & (F.Y >= ey - 7.6 * k + lid * 15 * k)
    F.rgb[vis] = F.P["white"][2]
    ir = oval(F, ex + 1.6 * k, ey + 0.8 * k, 3.2 * k, 5.4 * k) & vis
    t = np.clip((F.Y - (ey - 5 * k)) / (11 * k), 0, 1)
    F.rgb[ir] = F.P.get("iris", F.P["amber"])[np.clip((t * 4.2).astype(int), 0, 4)][ir]
    F.rgb[oval(F, ex + 2.4 * k, ey + 1 * k, 1.6 * k, 3.2 * k) & vis] = F.P["dark"][0]
    F.rgb[_edge(vis)] = F.P["ink"]
    te = vis & ~np.roll(vis, 1, axis=0)
    F.rgb[te | (np.roll(te, 1, axis=0) & vis)] = F.P["ink"]
    dot(F, ex + 0.6 * k, ey - 2.4 * k, F.P["white"][2], max(1, int(round(1.4 * k))))
    br = e.get("brow", (0, 0, 0))
    pts = bez([(ex + 5 * k, ey - 9.5 * k - br[0] * k + br[1] * k), (ex, ey - 14 * k - br[0] * k), (ex - 7 * k, ey - 12 * k - br[0] * k)])
    m, _, _ = tube(F, pts, np.linspace(2.0, 0.8, len(pts)) * k)
    flat(F, m, F.P["dark"][1])


# ---------------------------------------------------------------------------
# MANI, CODA, BANDANA
# ---------------------------------------------------------------------------
def hand(F, wx, wy, ang, k, kind, s=1):
    """Maschera della mano (grande, tonda) dal polso verso ang (gradi) + linee delle dita.
    Il pollice sta sul lato alto per un braccio orizzontale."""
    a = math.radians(ang)
    A = np.array([math.cos(a), math.sin(a)])
    B = np.array([-math.sin(a), math.cos(a)])
    if A[0] < 0:
        B = -B

    def P(u, v):
        return tuple(np.array([wx, wy]) + (u * A + v * B) * k)

    lines = []
    toes = np.zeros(F.X.shape, bool)
    if kind == "mitt":      # zampetta: guantone tondo, punta color crema con 3 dita (come i piedi), pollicino
        U = ((F.X - wx) * A[0] + (F.Y - wy) * A[1]) / k
        m = oval(F, *P(10.0, 0.0), 11.0 * k, 8.8 * k, ang=ang)
        for v_ in (-4.6, 0.0, 4.6):          # punta appena smerlata: 3 dita tonde
            m |= oval(F, *P(17.0, v_), 3.6 * k, 3.4 * k, ang=ang)
        m |= oval(F, *P(6.0, -8.4), 3.8 * k, 3.4 * k, ang=ang - 25)
        toes = m & (U > 14.0)
        lines = [[P(14.6, -2.3), P(20.2, -2.3)], [P(14.6, 2.3), P(20.2, 2.3)]]
    elif kind in ("fist", "point", "thumb"):
        m = oval(F, *P(7.5, 0), 9.0 * k, 8.8 * k, ang=ang)
        for v_ in (-4.8, 0, 4.8):
            toes |= oval(F, *P(13.2, v_), 3.6 * k, 3.2 * k, ang=ang)
        m |= toes
        toes = toes & ~oval(F, *P(7.0, 0), 7.4 * k, 9.0 * k, ang=ang)
        lines = [[P(11.4, -2.4), P(15.6, -2.4)], [P(11.4, 2.4), P(15.6, 2.4)]]
        if kind == "point":
            toes[:] = False
            m |= tube(F, [P(9, -3), P(21, -4)], [2.9 * k, 2.6 * k])[0]
            lines = [[P(10.5, 1.4), P(13.8, 1.4)]]
        if kind == "thumb":
            c = P(7, 0)
            m |= tube(F, [(c[0], c[1] - 4 * k), (c[0], c[1] - 18 * k)], [3.6 * k, 3.3 * k])[0]
    elif kind == "open":
        m = oval(F, *P(6.5, 0), 7.6 * k, 7.0 * k, ang=ang)
        for v_, sp in ((-3.6, -18), (0, 0), (3.6, 18)):
            t = math.radians(sp)
            m |= tube(F, [P(10, v_), P(10 + 7 * math.cos(t), v_ + 7 * math.sin(t))], [2.6 * k, 2.4 * k])[0]
        m |= tube(F, [P(4, -5), P(6, -12)], [2.6 * k, 2.4 * k])[0]
    else:
        raise ValueError(kind)
    return m, lines, toes


def tail(F, pts, k, dim=0.0, fur_only=False):
    path = bez(pts, 24)
    t = np.linspace(0, 1, len(path))
    rads = (3.5 + 13 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.75) ** 0.8) * k
    rads[-1] = 1.5 * k
    m, s, side = tube(F, path, rads)
    # punta allungata e appuntita + due ciuffi grandi ai lati della punta
    d = path[-1] - path[-4]
    d = d / (np.linalg.norm(d) + 1e-6)
    nrm = np.array([d[1], -d[0]])
    j = int(0.86 * (len(path) - 1))
    pj, rj = path[j], rads[j]
    end = path[-1] + d * 7 * k
    extra = poly(F, [tuple(pj + nrm * rj * 0.9), tuple(end), tuple(pj - nrm * rj * 0.9)])
    newm = extra & ~m
    m = m | extra
    s = np.where(newm, 1.0, s)
    zz = np.abs(((side + 1) * 2.2) % 1.0 - 0.5) * 2          # bordo crema a zig-zag (5 punte)
    tip = m & (s > 0.62 + 0.09 * zz)
    layer(F, m, [(None, "fur")] + ([] if fur_only else [(tip, "cream")]), blur=6 * k, bias=dim)


def bandana_front(F, x, y, k, back=False):
    """Foulard rosso a triangolo: fascia sul collo, punta sul petto, nodo sul lato sinistro del lupo
    (nodo dietro la nuca). y = altezza della fascia."""
    band = poly(F, [(x - 17 * k, y - 4 * k), (x, y - 1.5 * k), (x + 17 * k, y - 4 * k), (x + 16 * k, y + 2.5 * k),
                    (x, y + 5 * k), (x - 16 * k, y + 2.5 * k)])
    if not back:   # triangolo sul petto con i bordi appena curvi
        band |= poly(F, np.vstack([bez([(x - 15 * k, y), (x - 8 * k, y + 10 * k), (x, y + 19 * k)], 8),
                                   bez([(x, y + 19 * k), (x + 8 * k, y + 10 * k), (x + 15 * k, y)], 8)]))
    layer(F, band, [(None, "red")], blur=4 * k, fur=False)
    if not back:   # piega centrale del triangolo
        line(F, [(x - 9 * k, y + 4.5 * k), (x, y + 13 * k)], max(1, 0.8 * k), F.P["red"][1])
        return
    bandana_knot(F, x, y, k)


def bandana_knot(F, x, y, k):
    """Nodo del foulard dietro la nuca, con due codine che scendono."""
    for dx, L in ((-5, 11), (5, 9)):
        t = poly(F, np.vstack([bez([(x - 2 * k, y), (x + (dx * 0.6 - 1) * k, y + L * 0.5 * k), (x + (dx - 2.5) * k, y + L * k)], 6),
                               bez([(x + (dx + 2.5) * k, y + (L - 1) * k), (x + (dx * 0.6 + 1) * k, y + L * 0.5 * k), (x + 2 * k, y)], 6)]))
        layer(F, t, [(None, "red")], blur=2 * k, fur=False, bias=-0.05 if dx > 0 else 0.0)
    for s in (-1, 1):
        layer(F, oval(F, x + s * 4.5 * k, y - 0.5 * k, 3.2 * k, 2.4 * k, ang=s * 15), [(None, "red")], blur=2 * k, fur=False)
    layer(F, oval(F, x, y, 3.2 * k, 3.0 * k), [(None, "red")], blur=2 * k, fur=False, bias=0.1)


# ---------------------------------------------------------------------------
# CORPO INTERO
# ---------------------------------------------------------------------------
SH = (17, -71)                  # spalla
UA, FA = 17, 15                 # braccia allungate (saluto sopra la testa)
HS = 1.3                        # testa grande da mascotte (scala rispetto al corpo)
HEAD_Y = -108                   # centro del cranio
NECK_Y = -80                    # collo (bandana)                 # braccio, avambraccio
TPOSE = dict(arms=((0, 0, "mitt"), (0, 0, "mitt")), spread=0, expr="sicuro",
             tail=[(-8, -36), (-44, -22), (-60, -58), (-34, -80)])
APOSE = dict(TPOSE, arms=((58, 8, "mitt"), (58, 8, "mitt")))


def arm_chain(x, g, k, s, a1, a2):
    sx, sy = x + s * SH[0] * k, g + SH[1] * k
    t1, t2 = math.radians(a1), math.radians(a1 + a2)
    ex, ey = sx + s * math.cos(t1) * UA * k, sy + math.sin(t1) * UA * k
    wx, wy = ex + s * math.cos(t2) * FA * k, ey + math.sin(t2) * FA * k
    return (sx, sy), (ex, ey), (wx, wy), math.degrees(math.atan2(math.sin(t2), s * math.cos(t2)))


def paw_pads(F, W, ang, k):
    """Cuscinetti del palmo (vista davanti): uno grande al centro e 4 piccoli ad arco verso la punta."""
    a = math.radians(ang)
    A = np.array([math.cos(a), math.sin(a)])
    Bv = np.array([-math.sin(a), math.cos(a)])

    def P(u, v):
        return tuple(np.array(W) + (u * A + v * Bv) * k)
    pads = oval(F, *P(9.5, 0), 4.2 * k, 3.6 * k, ang=ang + 90)
    for u, v in ((14.5, -5.2), (16.8, -1.8), (16.8, 1.8), (14.5, 5.2)):
        pads |= oval(F, *P(u, v), 1.7 * k, 1.5 * k)
    return pads


def draw_arm(F, x, g, k, s, spec, dim=0.0, pads=True):
    a1, a2, kind = spec
    S, E, W, hang = arm_chain(x, g, k, s, a1, a2)
    if kind == "point_view":       # dito puntato verso chi guarda: pugno grande + punta del dito
        am = tube(F, [S, E, W], [8.2 * k, 7.0 * k, 6.4 * k])[0]
        am |= oval(F, W[0], W[1], 9.2 * k, 8.8 * k)
        layer(F, am, [(None, "fur")], blur=6 * k, joins=[(S[0], S[1], 9 * k)], bias=dim)
        for dy in (-1, 3):
            line(F, [(W[0] - 7 * k, W[1] + dy * k), (W[0] - 3 * k, W[1] + (dy + 0.5) * k)], max(1, 0.9 * k),
                 F.P["fur"][0])
        tip = oval(F, W[0] + 1 * k, W[1] - 2.5 * k, 4.6 * k, 4.4 * k)
        layer(F, tip, [(None, "fur")], blur=3 * k, bias=0.12, fur=False)
        return
    am = tube(F, [S, E, W], [8.2 * k, 6.8 * k, 5.6 * k])[0]
    hm, lines, toes = hand(F, W[0], W[1], hang, k, kind, s)
    if kind == "mitt":      # zampetta tutta del colore del pelo
        if math.sin(math.radians(hang)) > 0.6:     # zampa abbassata: si vede il dorso, non il palmo
            pads = False
        mats = [(None, "fur")]
        if pads:
            mats.append((paw_pads(F, W, hang, k) & hm, "cream", -0.28))
        layer(F, am | hm, mats, blur=6 * k, joins=[(S[0], S[1], 9 * k)], bias=dim)
        if not pads:
            for ln in lines:
                line(F, ln, max(1, 0.9 * k), F.P["fur"][0])
        return
    layer(F, am | hm, [(None, "fur"), (toes, "cream")], blur=6 * k, joins=[(S[0], S[1], 9 * k)], bias=dim)
    for ln in lines:
        line(F, ln, max(1, 0.9 * k), F.P["fur"][0])


def body_front(F, x, g, k=1.0, pose=None, back=False, skip_head=False):
    """Lupo intero davanti (o da dietro). (x, g) = centro sul suolo."""
    p = dict(TPOSE)
    p.update(pose or {})
    e = EXPR[p["expr"]] if isinstance(p["expr"], str) else p["expr"]
    sp = p.get("spread", 0)
    tp = [(x + (-u if back else u) * k, g + v * k) for u, v in (p["tail"] or [])]
    if not back and p["tail"]:
        tail(F, tp, k)
    # corpo unico: busto a pera + pancia + gambe + piedi
    m = oval(F, x, g - 62 * k, 19 * k, 20 * k) | oval(F, x, g - 46 * k, 23 * k, 17.5 * k)   # pancia tonda
    m |= oval(F, x, g - 75 * k, 20 * k, 8.5 * k)
    feet = np.zeros_like(m)
    for s in (-1, 1):
        ax = x + s * (12 + sp) * k
        m |= tube(F, [(x + s * 10 * k, g - 36 * k), (x + s * (12 + sp * 0.5) * k, g - 21 * k), (ax, g - 9 * k)],
                  [10.5 * k, 9 * k, 7.6 * k])[0]
        f = oval(F, ax + s * 1 * k, g - 5 * k, 11 * k, 5.8 * k) & (F.Y < g)
        feet |= f
    m |= feet
    m = (_blur(_blur(m.astype(np.float32), 3 * k), 3 * k) > 0.44) & (F.Y < g)
    m &= ~poly(F, [(x - 5 * k, g + 1), (x - 1 * k, g - 27 * k), (x + 1 * k, g - 27 * k), (x + 5 * k, g + 1)])
    if back:
        cream = np.zeros_like(m)
    else:
        belly = oval(F, x, g - 48 * k, 16 * k, 20 * k) | oval(F, x, g - 70 * k, 12 * k, 7 * k)
        cream = belly & m
    layer(F, m, [(None, "fur"), (cream, "cream")], blur=8 * k)
    if not back:
        for s in (-1, 1):
            ax = x + s * (12 + sp) * k + s * 1 * k
            for d in (-4, 0, 4):        # unghie: tre tacche scure dal bordo in basso
                line(F, [(ax + d * k, g - 4.5 * k), (ax + d * k, g - 1.2 * k)], max(1, 0.9 * k))
    # braccia (giunzione alla spalla senza linea); quelle in "arms_front" vanno sopra la testa
    front = p.get("arms_front", ())
    for s, spec in zip((-1, 1), p["arms"]):
        if s not in front:
            draw_arm(F, x, g, k, s, spec, pads=not back)
    if skip_head:
        return
    if back:
        if p["tail"]:
            tail(F, tp, k)
        head(F, x, g + HEAD_Y * k, k * HS, e, back=True)
        bandana_front(F, x, g + (NECK_Y + 2) * k, k, back=True)
    else:
        head(F, x, g + HEAD_Y * k, k * HS, e)
        bandana_front(F, x, g + (NECK_Y + 2) * k, k)
        for s, spec in zip((-1, 1), p["arms"]):
            if s in front:
                draw_arm(F, x, g, k, s, spec)


def body_side(F, x, g, k=1.0, expr="sicuro"):
    """Profilo in T-pose (muso a destra): il braccio vicino punta in avanti."""
    e = EXPR[expr] if isinstance(expr, str) else expr
    tail(F, [(x - 10 * k, g - 38 * k), (x - 42 * k, g - 26 * k), (x - 56 * k, g - 58 * k), (x - 32 * k, g - 80 * k)], k)
    # gamba lontana
    far = tube(F, [(x + 3 * k, g - 34 * k), (x + 5 * k, g - 20 * k), (x + 4 * k, g - 9 * k)], [11.5 * k, 10 * k, 9 * k])[0]
    far |= oval(F, x + 11 * k, g - 5.6 * k, 13 * k, 6.4 * k) & (F.Y < g)
    layer(F, far, [(None, "fur")], blur=6 * k, bias=-0.14)
    m = oval(F, x, g - 62 * k, 15 * k, 20 * k) | oval(F, x + 4 * k, g - 46 * k, 17.5 * k, 16.5 * k)
    m |= oval(F, x + 1 * k, g - 75 * k, 13 * k, 9 * k)
    m |= tube(F, [(x - 2 * k, g - 34 * k), (x + 1 * k, g - 20 * k), (x, g - 9 * k)], [13 * k, 11 * k, 9.5 * k])[0]
    foot = oval(F, x + 8 * k, g - 5.6 * k, 14 * k, 6.6 * k) & (F.Y < g)
    m |= foot
    m = (_blur(_blur(m.astype(np.float32), 3 * k), 3 * k) > 0.44) & (F.Y < g)
    belly = oval(F, x + 15.5 * k, g - 48 * k, 9.5 * k, 20 * k)
    cream = belly & m
    layer(F, m, [(None, "fur"), (cream, "cream")], blur=8 * k)
    for d in (13, 17, 20.5):
        line(F, [(x + d * k, g - 5 * k), (x + d * k, g - 1.2 * k)], max(1, 0.9 * k))
    head_side(F, x + 1 * k, g + HEAD_Y * k, k * HS, e)
    yb = g + (NECK_Y + 2) * k
    band = poly(F, [(x - 12 * k, yb - 5 * k), (x + 13 * k, yb - 3 * k), (x + 16 * k, yb + 1 * k),
                    (x + 15 * k, yb + 6 * k), (x + 18 * k, yb + 17 * k), (x + 10 * k, yb + 7 * k), (x - 12 * k, yb + 1 * k)])
    layer(F, band, [(None, "red")], blur=4 * k, fur=False)
    bandana_knot(F, x - 13 * k, yb - 1 * k, k * 0.85)
    # braccio vicino: di scorcio verso chi guarda, la zampetta si vede davanti al petto
    S = (x + 2 * k, g - 73 * k)
    W = (x + 10 * k, g - 66 * k)
    am = tube(F, [S, W], [8 * k, 6.5 * k])[0]
    pw = oval(F, x + 12 * k, g - 62 * k, 7 * k, 6.6 * k)
    layer(F, am | pw, [(None, "fur")], blur=5 * k, joins=[(S[0], S[1], 7 * k)], bias=0.06)
    for dx in (-2.4, 2.4):          # dita
        line(F, [(x + (12 + dx) * k, g - 59 * k), (x + (12 + dx) * k, g - 56 * k)], max(1, 0.9 * k), F.P["fur"][0])


def bust(F, x, hy, k, expr, gesture="none"):
    """Mezzo busto per il foglio espressioni: hy = centro della testa."""
    g = hy - HEAD_Y * k
    gest = {
        "none": ((76, 4, "mitt"), (76, 4, "mitt")),
        "belly": ((64, 74, "fist"), (64, 74, "fist")),
        "point": ((76, 4, "mitt"), (70, -122, "point_view")),
        "thumb": ((76, 4, "mitt"), (66, -150, "thumb")),
        "open": ((30, -118, "open"), (30, -118, "open")),
        "fists": ((62, -128, "fist"), (62, -128, "fist")),
        "cross": None,
    }[gesture]
    pose = dict(TPOSE, expr=expr, tail=None, arms=gest if gest else ((76, 4, "mitt"), (76, 4, "mitt")),
                arms_front=(-1, 1) if gesture in ("point", "thumb", "open", "fists") else ())
    if gesture == "cross":
        body_front(F, x, g, k, dict(pose, arms=((90, 0, "mitt"), (90, 0, "mitt"))), skip_head=True)
        for s in (1, -1):        # braccia incrociate sul petto
            S = (x + s * SH[0] * k, g + SH[1] * k)
            E = (x + s * 26 * k, g - 56 * k)
            W = (x - s * 14 * k, g - 60 * k)
            am = tube(F, [S, E, W], [8.2 * k, 7.6 * k, 7 * k])[0] | oval(F, x - s * 19 * k, g - 60 * k, 7 * k, 6.6 * k)
            layer(F, am, [(None, "fur")], blur=6 * k, joins=[(S[0], S[1], 9 * k)], bias=0.04 if s < 0 else -0.04)
        head(F, x, g + HEAD_Y * k, k * HS, EXPR[expr])
        bandana_front(F, x, g + (NECK_Y + 2) * k, k)
        return
    body_front(F, x, g, k, pose)
