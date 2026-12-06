"""px: primitive di disegno pixel art.

Idea chiave (soluzione al "fremito" dei pixel):
ogni livello NON è una bitmap ingrandita. È una funzione di disegno che viene
rieseguita a ogni fotogramma direttamente sulla griglia nativa 270x480, con la
trasformazione di camera del momento. Quindi un pixel è sempre 1 pixel nativo
(= blocco 4x4 nel video finale), non viene mai ricampionato, e durante uno
zoom i bordi delle forme scorrono in modo monotono invece di oscillare.

Coordinate: ogni livello ha le sue coordinate "mondo" (u, v), pensate in pixel
nativi a camera ferma. La Canvas converte schermo <-> mondo:
    schermo = F + s * (mondo - F - o)
con s = scala del livello, o = spostamento del livello, F = punto di fuoco.

Il dithering Bayer è ancorato al mondo (floor(u), floor(v)), così durante una
panoramica il motivo si sposta rigido insieme al livello.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

# ---------------------------------------------------------------------------
# Colori, palette, rampe
# ---------------------------------------------------------------------------

def hx(c: str) -> np.ndarray:
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)


def ramp(*colors: str) -> np.ndarray:
    """Rampa di colore dal più scuro al più chiaro, array (n, 3) uint8."""
    return np.stack([hx(c) for c in colors])


# Palette "Italia": terracotta, ocra, oro, corallo, blu mediterraneo, crema,
# teal profondo, ombre bordeaux. Le rampe condividono gli scuri (bordeaux/teal)
# così tutte le scene restano coerenti.
INK = "#2a1018"          # contorno più scuro (bordeaux quasi nero)
RAMPS: dict[str, np.ndarray] = {
    "muro":       ramp("#4a1a1c", "#7a2e24", "#a3442c", "#c25e38", "#d97a48", "#e89a62", "#f2b984"),
    "intonaco":   ramp("#5a2420", "#8a3a2a", "#b0563a", "#c96e48", "#dc8a5c", "#eaa877"),
    "legno":      ramp("#2e1414", "#4e2218", "#6e3420", "#8e4a28", "#ad6434", "#c98446", "#e0a660"),
    "crosta":     ramp("#4a1e14", "#7a3418", "#a8561e", "#c87a2c", "#e0a048", "#f0c26c", "#f8dc98"),
    "salsa":      ramp("#4a0c14", "#7a141c", "#a82020", "#cc3424", "#e2522e", "#f0784a"),
    "mozzarella": ramp("#8a6a5a", "#b8a08a", "#d8c8b0", "#ece2cc", "#f8f2e2", "#fffcf4"),
    "basilico":   ramp("#0c2a1c", "#124226", "#1c5e2c", "#2e7c30", "#4e9a34", "#7cba44", "#b0d860"),
    "rame":       ramp("#3a1010", "#6a2014", "#98381c", "#c05828", "#dc7c3a", "#f0a458", "#fcd08a"),
    "pietra":     ramp("#4a3434", "#6e5048", "#94705e", "#b8927a", "#d4b498", "#ead2b6", "#f6e8d2"),
    "ceramica":   ramp("#3a2a3a", "#6a5a6a", "#a89aa0", "#d8cec8", "#f0eadc", "#fcf8ee"),
    "maiolica":   ramp("#0c1838", "#142e60", "#1e4888", "#2a66aa", "#4a88c4", "#7aaed8", "#b4d4ea"),
    "olio":       ramp("#2a2808", "#4a4410", "#6e6418", "#988a20", "#c0aa2c", "#e0ca4c", "#f4e480"),
    "pomodoro":   ramp("#4a0c14", "#7c141c", "#b01e1e", "#d83424", "#f05a34", "#ff8a5a", "#ffc0a0"),
    "cielo":      ramp("#3a1838", "#6a2448", "#a03a50", "#d0584c", "#ec8046", "#f8a850", "#fcd27a", "#fff0b8"),
    "mare":       ramp("#0a2030", "#103a4e", "#185a6a", "#22787e", "#3a9890", "#6cbaa4"),
    "crema":      ramp("#7a5a4a", "#a8866a", "#ccaa88", "#e4c8a4", "#f2e0c0", "#fbf2dc"),
    "oro":        ramp("#4a2a08", "#7a4a0c", "#b07414", "#dca024", "#f4c63c", "#fde680", "#fff8c8"),
    "limone":     ramp("#4a3a08", "#806610", "#b89418", "#e0c020", "#f4dc3c", "#fcf07a", "#fffcc0"),
    "teal":       ramp("#06181c", "#0c2c34", "#12444c", "#1d5c63", "#2a7a7c", "#48a09a", "#80c8b8"),
    "bordeaux":   ramp("#1e0810", "#3a0c18", "#5c1f2e", "#7e2c3a", "#a04448"),
    "vetro":      ramp("#1a3030", "#2a4c48", "#3e6e64", "#5c907e", "#86b49c", "#bcdcc4"),
    "tessuto":    ramp("#4a0c14", "#7c141c", "#b01e1e", "#d83424", "#f05a34"),
    "pelle":      ramp("#4a1e1c", "#7a3a2c", "#a85a3e", "#cc7c56", "#e49e74", "#f4c09a", "#fcdcbc"),
    "acciaio":    ramp("#1e1a24", "#3a3440", "#5a5260", "#7e7684", "#a49caa", "#cac4cc", "#eceaee"),
    "brace":      ramp("#3a0c10", "#7a1414", "#b42a14", "#e05418", "#f88a28", "#fcc048", "#fff0a0", "#ffffff"),
    "impasto":    ramp("#7a5a42", "#a8825e", "#ccaa7e", "#e4c89c", "#f2dcb6", "#faecd2", "#fff8ec"),
    "frigo":      ramp("#06181c", "#0c3438", "#145250", "#22746c", "#3a9890", "#6cbcb0", "#a8e0d4", "#e4fff8"),
    "alba":       ramp("#2e2350", "#55407a", "#8a5a9a", "#c27aa8", "#ee9aa8", "#fbbfa8", "#ffdcb4", "#fff2d8"),
    "notte":      ramp("#0a0e2a", "#14204a", "#1e3266", "#2c4a86", "#4466a0", "#6a7fb4", "#c08aa0", "#f0b088"),
    "ocra":       ramp("#4a2a14", "#7a4a1e", "#a8702c", "#cc9440", "#e4b45a", "#f4d07c", "#fde6a8"),
    "rosa":       ramp("#4a1e24", "#7a3440", "#a8505a", "#cc7474", "#e49a92", "#f4bcae", "#fcdccc"),
    "persiana":   ramp("#0c2418", "#163a24", "#225430", "#2e6e3a", "#4a8a48", "#78a860"),
    "azzurro":    ramp("#0e2440", "#1a4a70", "#2a74a0", "#48a0c8", "#7cc8e0", "#bce8f4"),
    "bianco":     ramp("#4a4060", "#7a6e88", "#a89ca8", "#d0c4c0", "#ece0d6", "#fff6ec"),
    "prato":      ramp("#0e2418", "#1a3a1e", "#2a5424", "#46702a", "#6e8c30", "#a0a83c", "#d0c050"),
    "roccia":     ramp("#2a1a2a", "#4a2e3e", "#7a4652", "#a86462", "#d08a76", "#eab094", "#f8d4b4"),
    "capelli":    ramp("#120a0e", "#241216", "#3a1e1c", "#552c22", "#74402c", "#9a5a3a"),
    "grigi":      ramp("#3a3440", "#5e5664", "#8a828c", "#b4acb2", "#d8d2d4", "#f4f0ee"),
    "lino":       ramp("#6a5a5a", "#9a8a84", "#c4b6aa", "#e2d6c8", "#f4ece0", "#fffaf2"),
    "jeans":      ramp("#141c34", "#1e2c50", "#2a406e", "#3c588c", "#5a76a8", "#86a0c8"),
    "farina":     ramp("#b8a890", "#d8ccb4", "#ece4d2", "#faf6ec", "#ffffff"),
    "cipresso":   ramp("#0c1a14", "#14281c", "#1e3a24", "#2c4e2c"),
    # cielo del mattino a 5 fasce: zenit blu -> orizzonte crema dorato
    "mattino":    ramp("#2a74a0", "#48a0c8", "#7cc8e0", "#bce8f4", "#feebb9"),
    "pelo":       ramp("#2a2430", "#4a4250", "#6e6676", "#958c98", "#b8b0b8", "#d8d2d4"),
    # mascotte lupo (colori fissi della scheda: pelo #865236, luce #B38459, crema #F6D7A3, contorno #271D19)
    "lupo":       ramp("#271D19", "#5c3622", "#865236", "#9c6a44", "#B38459", "#cfa070"),
    "lupocrema":  ramp("#B38459", "#d8b484", "#F6D7A3", "#fbe6c2"),
    "smoking":    ramp("#120c0a", "#1c1512", "#2e2420", "#4a3c36", "#6a5a52"),
    "caffe":      ramp("#1a0a08", "#2e140c", "#4a2412", "#6a3a1c", "#8e5a2e", "#b4844a"),
}

# Matrice di Bayer 4x4 (soglie 0..1)
BAYER4 = (np.array([[0, 8, 2, 10],
                    [12, 4, 14, 6],
                    [3, 11, 1, 9],
                    [15, 7, 13, 5]], np.float32) + 0.5) / 16.0

LIGHT = np.array([-0.55, -0.65, 0.52])          # luce da alto-sinistra (x destra, y giù, z verso di noi)
LIGHT = LIGHT / np.linalg.norm(LIGHT)


# ---------------------------------------------------------------------------
# Canvas e regioni
# ---------------------------------------------------------------------------

@dataclass
class Region:
    """Ritaglio dello schermo con le coordinate mondo dei centri dei pixel."""
    ys: slice
    xs: slice
    U: np.ndarray
    V: np.ndarray
    dx: int = 0          # spostamento del motivo di dithering (segue le panoramiche)
    dy: int = 0

    @property
    def empty(self) -> bool:
        return self.U.size == 0


@dataclass
class Shape:
    reg: Region
    mask: np.ndarray            # bool, stessa forma di reg.U
    nx: np.ndarray | None = None  # normale (per la luce), opzionale
    ny: np.ndarray | None = None

    def where(self, m: np.ndarray) -> "Shape":
        """Stessa forma limitata alla maschera m (le normali restano)."""
        return Shape(self.reg, self.mask & m, self.nx, self.ny)

    def __and__(self, other: "Shape") -> "Shape":
        return _combine(self, other, np.logical_and)

    def __or__(self, other: "Shape") -> "Shape":
        return _combine(self, other, np.logical_or)

    def __sub__(self, other: "Shape") -> "Shape":
        return _combine(self, other, lambda a, b: a & ~b)


class Canvas:
    """Superficie RGBA a risoluzione nativa, con trasformazione mondo->schermo."""

    def __init__(self, w: int, h: int, s: float = 1.0, o=(0.0, 0.0), f=None, t: float = 0.0,
                 snapped: bool = True):
        self.w, self.h = w, h
        self.snapped = snapped                       # True = spostamento intero e scala costante
        self.s = float(s)
        self.ox, self.oy = float(o[0]), float(o[1])
        self.fx, self.fy = (w / 2, h / 2) if f is None else (float(f[0]), float(f[1]))
        self.t = t                                   # tempo animazione (secondi "di scena")
        self.rgb = np.zeros((h, w, 3), np.uint8)
        self.alpha = np.zeros((h, w), bool)
        self.clip = None          # funzione (U, V) -> maschera: limita il disegno (es. una fetta)

    # -- zoom locale -------------------------------------------------------------
    def zoom(self, k: float, px_: float, py_: float):
        """Context manager: disegna gli oggetti ingranditi di k attorno al punto mondo (px_, py_)."""
        canvas = self

        class _Z:
            def __enter__(self_):
                self_.saved = (canvas.s, canvas.ox, canvas.oy)
                s, ox, oy = self_.saved
                canvas.s = s * k
                canvas.ox = (canvas.fx + ox - (1 - k) * px_) / k - canvas.fx
                canvas.oy = (canvas.fy + oy - (1 - k) * py_) / k - canvas.fy
                return canvas

            def __exit__(self_, *a):
                canvas.s, canvas.ox, canvas.oy = self_.saved
        return _Z()

    # -- trasformazioni ----------------------------------------------------
    def to_screen(self, u, v):
        return (self.fx + self.s * (u - self.fx - self.ox),
                self.fy + self.s * (v - self.fy - self.oy))

    def to_world(self, x, y):
        return (self.fx + self.ox + (x - self.fx) / self.s,
                self.fy + self.oy + (y - self.fy) / self.s)

    def region(self, u0, v0, u1, v1) -> Region:
        """Regione dello schermo che copre il rettangolo mondo [u0,u1]x[v0,v1]."""
        x0, y0 = self.to_screen(u0, v0)
        x1, y1 = self.to_screen(u1, v1)
        xa, xb = max(0, int(math.floor(min(x0, x1))) - 1), min(self.w, int(math.ceil(max(x0, x1))) + 1)
        ya, yb = max(0, int(math.floor(min(y0, y1))) - 1), min(self.h, int(math.ceil(max(y0, y1))) + 1)
        if xb <= xa or yb <= ya:
            return Region(slice(0, 0), slice(0, 0), np.zeros((0, 0), np.float32), np.zeros((0, 0), np.float32))
        xs = np.arange(xa, xb, dtype=np.float32) + 0.5
        ys = np.arange(ya, yb, dtype=np.float32) + 0.5
        U, V = self.to_world(xs[None, :], ys[:, None])
        U = np.broadcast_to(U, (yb - ya, xb - xa)).astype(np.float32)
        V = np.broadcast_to(V, (yb - ya, xb - xa)).astype(np.float32)
        # il dithering segue il livello solo quando si muove a pixel interi (panoramiche);
        # durante dolly/zoom resta fisso sullo schermo, così non "frigge"
        dx, dy = (int(round(self.s * self.ox)), int(round(self.s * self.oy))) if self.snapped else (0, 0)
        return Region(slice(ya, yb), slice(xa, xb), U, V, dx, dy)

    def full(self) -> Region:
        u0, v0 = self.to_world(0, 0)
        u1, v1 = self.to_world(self.w, self.h)
        return self.region(u0, v0, u1, v1)

    # -- scrittura ---------------------------------------------------------
    def put(self, shape: Shape, colors: np.ndarray, mask: np.ndarray | None = None) -> None:
        """Scrive colori (H,W,3) dove la maschera è vera."""
        m = shape.mask if mask is None else mask
        if self.clip is not None:
            m = m & self.clip(shape.reg.U, shape.reg.V)
        if not m.any():
            return
        r = shape.reg
        sub = self.rgb[r.ys, r.xs]
        sub[m] = colors[m] if colors.ndim == 3 else colors
        self.alpha[r.ys, r.xs] |= m

    def fill(self, color: str | np.ndarray) -> None:
        self.rgb[:] = hx(color) if isinstance(color, str) else color
        self.alpha[:] = True


def _combine(a: Shape, b: Shape, op) -> Shape:
    # le due forme devono condividere la regione: si ricalcola b sulla regione di a
    if a.reg.ys == b.reg.ys and a.reg.xs == b.reg.xs:
        return Shape(a.reg, op(a.mask, b.mask), a.nx, a.ny)
    ra, rb = a.reg, b.reg
    mb = np.zeros_like(a.mask)
    ya0, xa0 = ra.ys.start, ra.xs.start
    ys = slice(max(ra.ys.start, rb.ys.start), min(ra.ys.stop, rb.ys.stop))
    xs = slice(max(ra.xs.start, rb.xs.start), min(ra.xs.stop, rb.xs.stop))
    if ys.stop > ys.start and xs.stop > xs.start:
        mb[ys.start - ya0:ys.stop - ya0, xs.start - xa0:xs.stop - xa0] = \
            b.mask[ys.start - rb.ys.start:ys.stop - rb.ys.start, xs.start - rb.xs.start:xs.stop - rb.xs.start]
    return Shape(ra, op(a.mask, mb), a.nx, a.ny)


# ---------------------------------------------------------------------------
# Forme (tutte in coordinate mondo del livello)
# ---------------------------------------------------------------------------

def ellipse(c: Canvas, cx, cy, rx, ry, reg: Region | None = None) -> Shape:
    r = reg or c.region(cx - rx, cy - ry, cx + rx, cy + ry)
    nx = (r.U - cx) / rx
    ny = (r.V - cy) / ry
    return Shape(r, nx * nx + ny * ny <= 1.0, nx, ny)


def rect(c: Canvas, x0, y0, x1, y1, reg: Region | None = None) -> Shape:
    r = reg or c.region(x0, y0, x1, y1)
    m = (r.U >= x0) & (r.U < x1) & (r.V >= y0) & (r.V < y1)
    nx = np.clip((r.U - (x0 + x1) / 2) / max(1e-6, (x1 - x0) / 2), -1, 1)
    ny = np.clip((r.V - (y0 + y1) / 2) / max(1e-6, (y1 - y0) / 2), -1, 1)
    return Shape(r, m, nx, ny)


def rrect(c: Canvas, x0, y0, x1, y1, rad, reg: Region | None = None) -> Shape:
    """Rettangolo con angoli arrotondati."""
    r = reg or c.region(x0, y0, x1, y1)
    cx = np.clip(r.U, x0 + rad, x1 - rad)
    cy = np.clip(r.V, y0 + rad, y1 - rad)
    m = ((r.U - cx) ** 2 + (r.V - cy) ** 2 <= rad * rad) & (r.U >= x0) & (r.U < x1) & (r.V >= y0) & (r.V < y1)
    sh = rect(c, x0, y0, x1, y1, r)
    return Shape(r, m, sh.nx, sh.ny)


def polygon(c: Canvas, pts, reg: Region | None = None) -> Shape:
    p = np.asarray(pts, np.float32)
    r = reg or c.region(p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max())
    inside = np.zeros(r.U.shape, bool)
    n = len(p)
    for i in range(n):
        x0, y0 = p[i]
        x1, y1 = p[(i + 1) % n]
        if y0 == y1:
            continue
        cond = (y0 > r.V) != (y1 > r.V)
        xint = x0 + (r.V - y0) * (x1 - x0) / (y1 - y0)
        inside ^= cond & (r.U < xint)
    return Shape(r, inside)


def line(c: Canvas, x0, y0, x1, y1, w=1.0, reg: Region | None = None) -> Shape:
    """Segmento spesso w (in unità mondo)."""
    h = w / 2 + 0.5
    r = reg or c.region(min(x0, x1) - h, min(y0, y1) - h, max(x0, x1) + h, max(y0, y1) + h)
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy or 1e-6
    tt = np.clip(((r.U - x0) * dx + (r.V - y0) * dy) / L2, 0, 1)
    d2 = (r.U - x0 - tt * dx) ** 2 + (r.V - y0 - tt * dy) ** 2
    return Shape(r, d2 <= (w / 2) ** 2 + 0.25 / max(c.s, 1e-3) ** 2)


def leaf(c: Canvas, x0, y0, length, width, angle, curl=0.0, reg: Region | None = None) -> Shape:
    """Foglia/petalo dalla base (x0,y0) lungo `angle` (radianti). curl piega la nervatura.
    Restituisce anche nx = coordinata lungo la foglia (0..1), ny = lato (-1..1)."""
    ca, sa = math.cos(angle), math.sin(angle)
    ex, ey = x0 + ca * length, y0 + sa * length
    pad = width + abs(curl) * length
    r = reg or c.region(min(x0, ex) - pad, min(y0, ey) - pad, max(x0, ex) + pad, max(y0, ey) + pad)
    du, dv = r.U - x0, r.V - y0
    a = (du * ca + dv * sa) / length                  # 0 alla base, 1 in punta
    b = -du * sa + dv * ca                            # distanza laterale
    b = b - curl * length * a * a                     # nervatura curva
    half = width * 0.5 * np.clip(np.sin(np.pi * np.clip(a, 0, 1)), 0, 1) ** 0.75 * (1 - 0.25 * a)
    m = (a >= 0) & (a <= 1) & (np.abs(b) <= half)
    side = np.where(half > 0, b / np.maximum(half, 1e-3), 0)
    return Shape(r, m, a, side)


# ---------------------------------------------------------------------------
# Rumore e luce
# ---------------------------------------------------------------------------

def _hash(ix, iy, seed=0):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = h ^ (h >> 16)
    return (h & 0xFFFF).astype(np.float32) / 65535.0


def block_noise(U, V, size=2.0, seed=0) -> np.ndarray:
    """Rumore a blocchi (pixel cluster) in coordinate mondo, valori 0..1."""
    return _hash(np.floor(U / size), np.floor(V / size), seed)


def smooth_noise(U, V, size=8.0, seed=0) -> np.ndarray:
    """Rumore morbido (value noise bilineare), 0..1. Va comunque quantizzato da paint()."""
    gx, gy = U / size, V / size
    ix, iy = np.floor(gx), np.floor(gy)
    fx, fy = gx - ix, gy - iy
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    a = _hash(ix, iy, seed)
    b = _hash(ix + 1, iy, seed)
    cc = _hash(ix, iy + 1, seed)
    d = _hash(ix + 1, iy + 1, seed)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (cc * (1 - fx) + d * fx) * fy


def dome_light(shape: Shape, ambient=0.25, power=1.0) -> np.ndarray:
    """Luce direzionale su una forma a cupola (usa nx, ny della forma)."""
    nx, ny = shape.nx, shape.ny
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    d = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
    return np.clip(ambient + (1 - ambient) * np.clip(d, 0, 1) ** power, 0, 1)


def cyl_light(shape: Shape, ambient=0.2) -> np.ndarray:
    """Luce su un cilindro verticale (usa solo nx)."""
    nx = np.clip(shape.nx, -1, 1)
    nz = np.sqrt(1 - nx * nx)
    d = nx * LIGHT[0] + nz * (LIGHT[2] + 0.3)
    return np.clip(ambient + (1 - ambient) * np.clip(d, 0, 1), 0, 1)


def edge_light(shape: Shape, base=0.5, amount=0.35) -> np.ndarray:
    """Superfici piatte: più chiaro verso l'alto-sinistra."""
    return np.clip(base - amount * 0.5 * (shape.nx * 0.8 + shape.ny), 0, 1)


# ---------------------------------------------------------------------------
# paint: valore 0..1 -> tono della rampa con dithering Bayer + contorno scuro
# ---------------------------------------------------------------------------

def tone(reg: Region, rmp: np.ndarray, value, dither: bool = True) -> np.ndarray:
    n = len(rmp)
    v = np.broadcast_to(np.asarray(value, np.float32), reg.U.shape)
    t = np.clip(np.nan_to_num(v, nan=0.5), 0, 1) * (n - 1)
    base = np.floor(t)
    frac = t - base
    if dither:
        # dithering ancorato alla griglia dello schermo (+ spostamento del livello):
        # durante lo zoom il motivo resta regolare, durante le panoramiche scorre rigido
        h, w = reg.U.shape
        yy = (np.arange(reg.ys.start, reg.ys.start + h) + reg.dy) % 4
        xx = (np.arange(reg.xs.start, reg.xs.start + w) + reg.dx) % 4
        th = BAYER4[yy[:, None], xx[None, :]]
        base = base + (frac > th)
    else:
        base = np.round(t)
    idx = np.clip(base, 0, n - 1).astype(np.int64)
    return rmp[idx]


def outline_mask(mask: np.ndarray) -> np.ndarray:
    """Pixel della maschera che toccano l'esterno (4-vicini): contorno interno di 1 pixel."""
    m = np.pad(mask, 1, constant_values=False)
    inner = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
    return mask & ~inner


def outline_sides(mask: np.ndarray):
    """Contorno separato: lato in ombra (basso/destra) e lato in luce (alto/sinistra)."""
    m = np.pad(mask, 1, constant_values=False)
    up, down = ~m[:-2, 1:-1], ~m[2:, 1:-1]
    left, right = ~m[1:-1, :-2], ~m[1:-1, 2:]
    edge = mask & (up | down | left | right)
    lit = edge & (up | left) & ~(down | right)
    return edge & ~lit, lit


def paint(c: Canvas, shape: Shape, rmp, value=0.5, outline: bool | str = True,
          dither: bool = True, outline_color: str | None = None) -> None:
    """Riempie la forma con la rampa: value (scalare o array 0..1) diventa tono con
    dithering Bayer. outline=True: contorno scuro; 'sel': contorno selettivo
    (più chiaro sul lato illuminato); False: niente contorno."""
    if shape.reg.empty or not shape.mask.any():
        return
    rmp = RAMPS[rmp] if isinstance(rmp, str) else rmp
    col = tone(shape.reg, rmp, value, dither)
    if outline:
        dark = hx(outline_color) if outline_color else _darker(rmp[0])
        shade, lit = outline_sides(shape.mask)
        col = col.copy()
        col[shade] = dark
        col[lit] = rmp[min(1, len(rmp) - 1)] if outline == "sel" else dark
    c.put(shape, col)


def _darker(col: np.ndarray) -> np.ndarray:
    ink = hx(INK).astype(np.float32)
    return (col.astype(np.float32) * 0.45 + ink * 0.55).astype(np.uint8)


def dots(c: Canvas, pts, rmp, value=1.0, size=1.0) -> None:
    """Punti singoli (scintille, farina): pts = array (N,2) mondo. size in unità mondo."""
    rmp = RAMPS[rmp] if isinstance(rmp, str) else rmp
    pts = np.asarray(pts, np.float32).reshape(-1, 2)
    vals = np.broadcast_to(np.asarray(value, np.float32), (len(pts),))
    n = len(rmp)
    for (u, v), val in zip(pts, vals):
        x, y = c.to_screen(u, v)
        r = max(0, int(round(size * c.s / 2 - 0.5)))
        xi, yi = int(math.floor(x)), int(math.floor(y))
        ya, yb, xa, xb = max(0, yi - r), min(c.h, yi + r + 1), max(0, xi - r), min(c.w, xi + r + 1)
        if ya < yb and xa < xb:
            c.rgb[ya:yb, xa:xb] = rmp[int(np.clip(round(val * (n - 1)), 0, n - 1))]
            c.alpha[ya:yb, xa:xb] = True


def sparkle(c: Canvas, u, v, size=3, rmp="oro", phase=0.0) -> None:
    """Scintilla a 4 punte (croce) che pulsa con phase 0..1."""
    rmp = RAMPS[rmp] if isinstance(rmp, str) else rmp
    k = int(round(size * (0.5 + 0.5 * math.sin(phase * 2 * math.pi))))
    if k <= 0:
        return
    x, y = c.to_screen(u, v)
    xi, yi = int(math.floor(x)), int(math.floor(y))
    for d in range(-k, k + 1):
        tone_i = len(rmp) - 1 - min(len(rmp) - 1, abs(d))
        for (px_, py_) in ((xi + d, yi), (xi, yi + d)):
            if 0 <= px_ < c.w and 0 <= py_ < c.h:
                c.rgb[py_, px_] = rmp[tone_i]
                c.alpha[py_, px_] = True
