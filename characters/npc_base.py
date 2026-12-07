"""NPC BASE: il modello piatto da cui nascono tutti gli NPC del mondo (oggi i 6 abitanti, domani altre epoche).

Contiene SOLO quello che è uguale per tutti:
- primitive e pittura (stesse regole di Alex Donghi: forme gonfie, Bayer 4x4, contorno scuro, luce alto-sinistra);
- PROPORZIONI per età e sesso (`ETA`): testa ovale più alta che larga, collo, busto "a uovo" (spalle larghe,
  vita stretta, fondo tondo), niente braccia e gambe; i bambini sono circa 3/4 degli adulti;
- il VOLTO vivo: occhi con palpebra (come Alex), sopracciglia, naso, bocca chiusa + 3 aperture;
- l'ANIMAZIONE: fluttuazione con ease in/out sulle battute, battito di ciglia, bocca dal volume;
- `draw_base()`: il manichino neutro (pelle + tuta grigia, niente capelli né vestiti).

Un NPC nuovo = una voce in `characters/npc.py` (NPC) + i suoi vestiti e capelli, disegnati SOPRA questa base.
Foglio del manichino: python3 -m characters.npc_base -> output/npc/02_npc_base.png
"""
from __future__ import annotations

import math

import numpy as np

from engine.px import BAYER4, hx

def _r(*c):
    return np.stack([hx(x) for x in c])


# ---------------------------------------------------------------------------
# PALETTE (rampe dal più scuro al più chiaro)
# ---------------------------------------------------------------------------
P = dict(
    ink=hx("#1a0c0a"),
    pelle=_r("#7a3e26", "#b06a44", "#d89068", "#f2b88c", "#ffdcb4"),
    pelle2=_r("#64301c", "#985636", "#c07a52", "#dfa070", "#f4c496"),      # adulti, un po' più abbronzati
    guance=hx("#e87a68"),
    tuta=_r("#4a4650", "#706a74", "#968e96", "#bab2b6", "#dcd6d4"),     # manichino della base
    grigio=_r("#4c4852", "#7c7884", "#a8a4ae", "#d2ced6", "#f2f0f4"),
    castano=_r("#24100a", "#442010", "#66341a", "#8a4c26", "#a86634"),
    ramato=_r("#341608", "#5c2a12", "#844220", "#a85e2e", "#c87c40"),
    nero=_r("#100a0a", "#1e1216", "#30201e", "#46302a", "#5e443a"),
    blu=_r("#14204a", "#1e3472", "#2c4c9c", "#4a70c4", "#78a0e4"),
    navy=_r("#0a1030", "#141e4a", "#20306a", "#32468a", "#4a62a6"),
    arancio=_r("#6a2408", "#a84410", "#e06a1c", "#f8962c", "#ffc260"),
    crema=_r("#a8947c", "#d0bea2", "#eadcc2", "#f8eedc", "#fffaf0"),
    rosso=_r("#5a0c12", "#8e161a", "#c4261f", "#e8432c", "#ff7550"),
    oliva=_r("#1e260e", "#34401a", "#4c5a26", "#687838", "#88984e"),
    marrone=_r("#3a2210", "#5e3a1a", "#7e5426", "#a07034", "#bc8c48"),
    paglia=_r("#7a6236", "#b09a60", "#d8c48c", "#eedcac", "#fff2cc"),
    oro=_r("#6a4004", "#a8700c", "#e0a81c", "#f8d040", "#fff090"),
    verde=_r("#143a1a", "#226028", "#3a8a3a", "#5cb050", "#8cd478"),
    bianco=_r("#b8b2b0", "#d8d2d0", "#eeeae6", "#faf8f4", "#ffffff"),
    scuro=_r("#0c0808", "#1c1416", "#2e2428", "#4a3e44", "#665a60"),
    occhi=_r("#1a0c08", "#2e160c", "#4a2414", "#6e3a1e", "#9a5a2e"),
    bocca=_r("#3a0a10", "#5e1420", "#8a2a34"),
    lingua=_r("#9a3444", "#d05a66", "#f08088"),
)
BG = "#f6ecd2"
LIGHT = np.array([-0.5, -0.72, 0.55])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


# ---------------------------------------------------------------------------
# Superficie e primitive (stesse regole di characters/base/lupo_base_v2.py, ramo di Alex)
# ---------------------------------------------------------------------------
class Fig:
    def __init__(self, w, h, bg=BG):
        self.w, self.h, self.P = w, h, P
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32) + 0.5, np.arange(h, dtype=np.float32) + 0.5)
        self.X, self.Y = X, Y
        self.xi, self.yi = np.meshgrid(np.arange(w), np.arange(h))
        self.rgb = np.zeros((h, w, 3), np.uint8)
        self.rgb[:] = hx(bg)
        self.bg = hx(bg)
        self.alpha = np.zeros((h, w), bool)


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
        return r2 <= (1 + zig * (tri - 0.5)) ** 2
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


def seg(F, pts, w):
    """Linea spessa w lungo una spezzata."""
    p = np.asarray(pts, np.float32).reshape(-1, 2)
    m = np.zeros(F.X.shape, bool)
    r2 = (w / 2) ** 2
    for (x0, y0), (x1, y1) in zip(p[:-1], p[1:]):
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy or 1e-6
        t = np.clip(((F.X - x0) * dx + (F.Y - y0) * dy) / L2, 0, 1)
        m |= (F.X - x0 - t * dx) ** 2 + (F.Y - y0 - t * dy) ** 2 <= r2
    return m


def bez(pts, n=16):
    p = np.asarray(pts, np.float32)
    out = []
    for t in np.linspace(0, 1, n):
        q = p.copy()
        while len(q) > 1:
            q = q[:-1] * (1 - t) + q[1:] * t
        out.append(q[0])
    return np.array(out)


def disc(F, cx, cy, r):
    return (F.X - cx) ** 2 + (F.Y - cy) ** 2 <= r * r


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
    th = BAYER4[F.yi % 4, F.xi % 4]
    return rmp[np.clip(b + (f > th), 0, n - 1).astype(np.int64)]


def _shift_any(m):
    p = np.pad(m, 1, constant_values=False)
    return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


def _edge(mask):
    p = np.pad(mask, 1, constant_values=False)
    inner = p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return mask & ~inner


def layer(F, mask, mats, blur=6.0, bias=0.0, v=None, ink=True):
    """Dipinge un pezzo. mats = [(maschera o None, rampa, [bias]), ...] (il primo copre tutto).
    Contorno nero verso lo sfondo, linea morbida (tono scurito) dove il pezzo sta sopra un altro."""
    if not mask.any():
        return
    if v is None:
        v = inflate(mask, blur) + bias
    col = tones(F, P[mats[0][1]], v + (mats[0][2] if len(mats[0]) > 2 else 0.0))
    for item in mats[1:]:
        m, rn = item[0], item[1]
        c2 = tones(F, P[rn], v + (item[2] if len(item) > 2 else 0.0))
        col[m] = c2[m]
    edge = _edge(mask)
    border = np.zeros_like(mask)
    border[0, :] = border[-1, :] = border[:, 0] = border[:, -1] = True
    outer = edge & (_shift_any(~mask & ~F.alpha) | border)
    inner = edge & ~outer
    if ink:
        col[outer] = P["ink"]
    col[inner] = (col[inner].astype(np.float32) * 0.55).astype(np.uint8)
    F.rgb[mask] = col[mask]
    F.alpha |= mask


def flat(F, mask, color, outline=False):
    if not mask.any():
        return
    F.rgb[mask] = color
    if outline:
        F.rgb[_edge(mask)] = P["ink"]
    F.alpha |= mask


def line(F, pts, w, color=None):
    m = seg(F, pts, w)
    F.rgb[m] = P["ink"] if color is None else color
    F.alpha |= m


def dot(F, x, y, color, n=1):
    xi, yi = int(math.floor(x)), int(math.floor(y))
    F.rgb[max(0, yi):max(0, yi + n), max(0, xi):max(0, xi + n)] = color


def half(F, m, phase=0):
    """Metà dei pixel a scacchiera (retino Bayer 50%)."""
    return m & (((F.xi + F.yi + phase) % 2) == 0)



# ---------------------------------------------------------------------------
# PROPORZIONI (unità = pixel a k = 1). Riferimento: corpo umano stilizzato, testa grande ma ovale.
# hrx/hry testa, collo, sw/sh spalle, vita (fondo dell'uovo), h busto, alto = distanza da terra a riposo,
# volto: occhi (distanza dal centro), oy (altezza occhi), naso, bocca, guance (rispetto al centro della testa).
# Adulto: testa 30 + collo 4 + busto 31 = circa 65 px; bambino circa 46 px (circa 0,7); anziano un po' più basso e tondo.
# ---------------------------------------------------------------------------
ETA = {
    "bimbo":   dict(hrx=12.5, hry=12.5, collo=2.0, sw=10.5, sh=5.0, vita=(8.0, 8.2), h=19.0, alto=4.0,
                    occhi=4.6, oy=2.0, naso=5.4, bocca=8.2, guance=7.4),
    "adulto":  dict(hrx=13.0, hry=15.0, collo=4.0, sw=(16.0, 14.0), sh=6.0, vita=(12.5, 11.2), h=31.0, alto=5.0,
                    occhi=5.0, oy=1.5, naso=5.8, bocca=9.4, guance=8.2),
    "anziano": dict(hrx=13.5, hry=14.5, collo=3.0, sw=(15.5, 14.5), sh=6.0, vita=(13.0, 12.0), h=28.0, alto=5.0,
                    occhi=5.0, oy=1.5, naso=5.8, bocca=9.4, guance=8.4),
}
# misure su cui sono disegnati i vestiti di characters/npc.py (spalle, busto): i vestiti si adattano in scala
VESTI_REF = {"bimbo": (15.0, 22.0), "adulto": (21.0, 30.0), "anziano": (20.0, 28.0)}


def _sx(v, sesso):
    return v if not isinstance(v, tuple) else v[0 if sesso == "m" else 1]


def uovo(F, x, top, h, sw, vita):
    """Busto a uovo (ovale verticale, più largo alle spalle e più stretto in basso): curva dell'uovo
    (u^2)(1 + e v) + v^2 <= 1, con e scelto perché in basso la larghezza tenda alla vita."""
    cy = top + h / 2
    v = (F.Y - cy) / (h / 2)
    e = max(0.0, (sw / vita) ** 2 - 1)
    u = (F.X - x) / sw
    return u * u * (1 + e * np.clip(v, -0.6, 1)) + v * v <= 1.0


class C:
    """Contesto di disegno: posizioni già scalate. d = dati del personaggio (eta, sesso, pelle, capelli, ...)."""

    def __init__(self, F, d, x, g, k, vista, hover, nome="base"):
        self.F, self.nome, self.x, self.k, self.vista = F, nome, x, k, vista
        self.D = d
        E = {n: _sx(v, d["sesso"]) for n, v in ETA[d["eta"]].items()}
        self.E = E
        self.base = g - (E["alto"] + hover) * k
        self.top = self.base - E["h"] * k
        self.hrx, self.hry = E["hrx"] * k, E["hry"] * k
        self.hy = self.top - (E["collo"] + E["hry"] * 0.9) * k
        self.dietro = vista == "dietro"
        self.pelle = d.get("pelle", "pelle")
        self.cap = d.get("capelli", "castano")
        rw, rh = VESTI_REF[d["eta"]]
        self.ux = k * E["sw"] / rw          # scala orizzontale e verticale dei vestiti
        self.uy = k * E["h"] / rh

    def u(self, v):
        return v * self.k

    def corpo(self):
        F, x, E, k = self.F, self.x, self.E, self.k
        return uovo(F, x, self.top, E["h"] * k, E["sw"] * k, E["vita"] * k)

    def collo(self):
        F, x, k = self.F, self.x, self.k
        w = max(self.hrx * 0.4, 3.5 * k)
        return (np.abs(F.X - x) <= w) & (F.Y >= self.hy + self.hry * 0.6) & (F.Y <= self.top + 2 * k)

    def testa(self):
        F, x, k = self.F, self.x, self.k
        return oval(F, x, self.hy, self.hrx, self.hry) | oval(F, x, self.hy + 3.5 * k, self.hrx - 0.8 * k, self.hry - 3.5 * k)

# ---------------------------------------------------------------------------
# VOLTO
# ---------------------------------------------------------------------------
def occhio(F, ex, ey, k, s, lid, c):
    """s = -1 sinistra, +1 destra. lid 0 aperto .. 1 chiuso (come Alex)."""
    if lid >= 1.0:
        line(F, bez([(ex - 2.6 * k, ey), (ex, ey + 1.8 * k), (ex + 2.6 * k, ey)], 10), max(1.0, 0.9 * k))
        return
    lid = max(lid, 0.18 if c.D["eta"] == "anziano" else 0.0)
    rx, ry = 2.5 * k, 3.0 * k
    m = oval(F, ex, ey, rx, ry)
    top = ey - ry + lid * 2 * ry
    vis = m & (F.Y >= top)
    iris = oval(F, ex + s * 0.15 * k, ey + 0.3 * k, 2.0 * k, 2.8 * k) & vis
    F.rgb[vis] = P["bianco"][3]
    t = np.clip((F.Y - (ey - 2.5 * k)) / (5.6 * k), 0, 1)
    ic = P["occhi"][np.clip((1 + t * 3.4).astype(int), 0, 4)]
    F.rgb[iris] = ic[iris]
    pup = oval(F, ex + s * 0.15 * k, ey + 0.5 * k, 1.1 * k, 1.5 * k) & vis
    F.rgb[pup] = P["occhi"][0]
    F.alpha |= vis
    F.rgb[_edge(vis)] = P["ink"]
    topedge = vis & ~np.roll(vis, 1, axis=0)
    F.rgb[(topedge | np.roll(topedge, 1, axis=0)) & vis] = P["ink"]
    if c.D["sesso"] == "f":                       # ciglio esterno
        line(F, [(ex + s * 2.0 * k, ey - 2.2 * k + lid * 4 * k), (ex + s * 3.3 * k, ey - 3.1 * k + lid * 4 * k)],
             max(1.0, 0.8 * k))
    if lid < 0.5:                                 # punto luce fisso (come Alex v4)
        n = max(1, int(round(1.1 * k)))
        dot(F, ex - 1.2 * k, ey - 1.6 * k + lid * 3 * k, P["bianco"][4], n)
        dot(F, ex + 0.8 * k, ey + 1.2 * k, P["bianco"][3], 1)


def sopracciglio(F, ex, ey, k, s, c):
    col = P[c.cap][1] if c.cap != "grigio" else P["grigio"][1]
    w = 1.6 * k if c.D["eta"] == "anziano" else 1.2 * k
    lift = 0.5 if c.D["sesso"] == "f" else 0.0
    pts = bez([(ex - s * 2.6 * k, ey - 4.2 * k - lift * k), (ex + s * 0.4 * k, ey - 5.4 * k - lift * k),
               (ex + s * 3.2 * k, ey - 4.4 * k - lift * k)], 8)
    flat(F, seg(F, pts, w), col)


def bocca(F, mx, my, k, talk, c):
    """0 chiusa (sorriso), 1 piccola, 2 media, 3 grande con i denti."""
    if talk == 0:
        w = 3.6 if c.D["eta"] == "bimbo" else 3.0
        line(F, bez([(mx - w * k, my - 0.8 * k), (mx, my + 1.6 * k), (mx + w * k, my - 0.8 * k)], 10),
             max(1.0, 0.8 * k), P[c.D.get("labbra", "bocca")][0])
        return
    rx, ry = [(1.6, 1.3), (2.6, 2.1), (3.6, 3.0)][talk - 1]
    cy = my + (ry - 1.0) * k
    m = oval(F, mx, cy, rx * k, ry * k)
    if talk == 3:
        m &= F.Y >= my - 0.8 * k                  # labbro di sopra dritto: bocca a "D"
    F.rgb[m] = P["bocca"][1]
    F.rgb[m & (F.Y < cy - ry * 0.2 * k)] = P["bocca"][0]
    tg = oval(F, mx, cy + ry * 0.75 * k, rx * 0.7 * k, ry * 0.5 * k) & m
    F.rgb[tg] = P["lingua"][1]
    if talk >= 2:
        ytop = np.where(m.any(axis=1))[0]
        if len(ytop):
            y0 = ytop[0]
            teeth = m & (F.yi <= y0 + (1 if talk == 3 else 0)) & (np.abs(F.X - mx) < rx * 0.75 * k)
            F.rgb[teeth] = P["bianco"][4]
    F.rgb[_edge(m)] = P["ink"]
    F.alpha |= m


def volto(F, c, lid, talk):
    x, hy, k = c.x, c.hy, c.k
    ey = hy + c.E["oy"] * k
    # guance rosate (bimbi, donna, nonna)
    if c.D.get("guance", c.D["eta"] == "bimbo" or c.D["sesso"] == "f"):
        for s in (-1, 1):
            F.rgb[half(F, oval(F, x + s * c.E["guance"] * k, hy + (c.E["naso"] + 0.8) * k, 2.0 * k, 1.1 * k))] = P["guance"]
    # naso: piccola ombra sotto e punto luce
    ny = hy + c.E["naso"] * k
    line(F, bez([(x - 1.4 * k, ny), (x, ny + 0.9 * k), (x + 1.4 * k, ny)], 6), max(1.0, 0.8 * k), P[c.pelle][1])
    dot(F, x - 0.6 * k, ny - 1.6 * k, P[c.pelle][4], 1)
    E = c.E
    if c.D.get("rughe") == "guance":
        for s in (-1, 1):                           # rughe sulle guance
            line(F, [(x + s * 2.8 * k, hy + E["naso"] * k - 0.6 * k), (x + s * 6.0 * k, hy + E["naso"] * k)], 1.0, P[c.pelle][1])
    if c.D.get("rughe") == "occhi":
        for s in (-1, 1):                           # zampe di gallina
            line(F, [(x + s * (E["occhi"] + 2.8) * k, ey - 0.5 * k), (x + s * (E["occhi"] + 3.8) * k, ey - 1.1 * k)], 1.0, P[c.pelle][1])
    my = hy + (E["bocca"] + c.D.get("bocca_giu", 0.0)) * k
    bocca(F, x, my, k, talk, c)
    for s in (-1, 1):
        ex = x + s * E["occhi"] * k
        occhio(F, ex, ey, k, s, lid, c)
        sopracciglio(F, ex, ey, k, s, c)



def ombra(F, x, g, k, hover, c):
    """Ombra a terra: si stringe quando l'NPC sale."""
    w = (c.E["vita"] + 1 - hover * 0.6) * k
    m = oval(F, x, g, w, 2.2 * k)
    sh = (F.rgb.astype(np.float32) * 0.82).astype(np.uint8)
    F.rgb[m] = sh[m]


def orecchie(F, c):
    x, hy, k = c.x, c.hy, c.k
    for s in (-1, 1):
        m = oval(F, x + s * (c.hrx - 0.3 * k), hy + 2.5 * k, 2.4 * k, 3.4 * k)
        layer(F, m, [(None, c.pelle, -0.05)], blur=2 * k)
        if not c.dietro:
            line(F, [(x + s * (c.hrx), hy + 1.5 * k), (x + s * (c.hrx + 0.8 * k), hy + 3.5 * k)], 1.0, P[c.pelle][1])


def collo_e_testa(F, c, vesti=None):
    """Ordine fisso: collo, vestiti (sopra il collo: colletti), orecchie, testa."""
    k = c.k
    layer(F, c.collo(), [(None, c.pelle, -0.25)], blur=2 * k)
    if vesti:
        vesti()
    orecchie(F, c)
    layer(F, c.testa(), [(None, c.pelle)], blur=6 * k)


# ---------------------------------------------------------------------------
# ANIMAZIONE (solo dati e funzioni: il video verrà dopo)
# ---------------------------------------------------------------------------
FPS, BPM = 30, 120
FPB = FPS * 60 // BPM            # 15 fotogrammi per battuta
LOOP_FLUTTUA = 2                 # battute (1 s): velocità x2 approvata dal titolare (7/12)
# pose chiave (battuta, pixel verso l'alto): sale di 3 px in 2 battute, scende in 2. Ease in/out tra le chiavi.
FLUTTUA = ((0, 0.0), (1, 3.0))
LOOP_CIGLIA = 8                  # battute (4 s): un battito per giro, sfasato per NPC con _fase(nome)
CIGLIA_LID = (0.55, 1.0, 1.0, 0.55)   # come Alex: socchiuso, chiuso, chiuso, socchiuso (2 fotogrammi l'uno)


FASI = {}                        # fase (battute) per nome: la registra characters/npc.py
ETA_DI = {}


def _fase(nome):
    return FASI.get(nome, 0.0)


def _eta(nome):
    return ETA_DI.get(nome, "adulto")


def _ease(u):
    return u * u * (3 - 2 * u)                       # partenza e arrivo morbidi (come alex_anim)


def chiave(keys, b, loop):
    keys = sorted(keys)
    b = b % loop
    for i, (b0, v0) in enumerate(keys):
        b1, v1 = keys[(i + 1) % len(keys)]
        span = (b1 - b0) % loop or loop
        if 0 <= (b - b0) % loop < span:
            return v0 + (v1 - v0) * _ease(((b - b0) % loop) / span)
    return keys[0][1]


def fluttua(f, nome, k=1.0):
    """Altezza (pixel di schermo interi) al fotogramma f. Pose a due: cambia ogni 2 fotogrammi."""
    b = (f - f % 2) / FPB + _fase(nome)
    return round(chiave(FLUTTUA, b, LOOP_FLUTTUA) * k) / k


def palpebra(f, nome):
    """0 aperto, 0..1 socchiuso, 1 chiuso. I nonni a volte sbattono due volte di fila."""
    f -= f % 2
    loop = LOOP_CIGLIA * FPB
    i = int((f - round(_fase(nome) * FPB)) % loop)
    starts = (0, 10) if _eta(nome) == "anziano" else (0,)
    for s0 in starts:
        j = i - s0
        if 0 <= j < 2 * len(CIGLIA_LID):
            return CIGLIA_LID[j // 2]
    return 0.0


def bocca_da_volume(v, soglie=(0.06, 0.18, 0.35)):
    """Apertura 0..3 dal volume della voce (0..1), come la bocca di Alex a tempo col volume."""
    return int(sum(v >= s for s in soglie))


# ---------------------------------------------------------------------------
# MANICHINO (la base piatta)
# ---------------------------------------------------------------------------
BASI = [("bimbo", "m"), ("bimbo", "f"), ("adulto", "m"), ("adulto", "f"), ("anziano", "m"), ("anziano", "f")]
NOMI_BASE = {("bimbo", "m"): "BIMBO", ("bimbo", "f"): "BIMBA", ("adulto", "m"): "UOMO", ("adulto", "f"): "DONNA",
             ("anziano", "m"): "ANZIANO", ("anziano", "f"): "ANZIANA"}


def draw_base(F, eta, sesso, x, g, k=1.0, vista="davanti", lid=0.0, talk=0, hover=0.0, pelle="pelle"):
    d = dict(eta=eta, sesso=sesso, pelle=pelle, capelli="grigio", guance=False)
    c = C(F, d, x, g, k, vista, hover)
    ombra(F, x, g, k, hover, c)
    collo_e_testa(F, c, lambda: layer(F, c.corpo(), [(None, "tuta")], blur=5 * k))
    if not c.dietro:
        volto(F, c, lid, talk)
    return c


def sheet(path="output/npc/02_npc_base.png", S=3, k=1.5):
    """Manichini fronte e retro con le linee guida delle proporzioni (in teste di altezza)."""
    from pathlib import Path
    from PIL import Image
    from engine.gfx import draw as D
    CW, CH, pad = 64, 120, 4
    W = len(BASI) * (2 * CW + pad) + pad
    img = np.zeros((CH + 30, W, 3), np.uint8)
    img[:] = hx(BG)
    g = CH + 18
    guide = hx("#d8c8a8")
    for gy in range(0, 140, 10):                      # righello: una tacca ogni 10 px a k=1
        img[int(g - gy * k), :] = guide if gy % 30 else hx("#c0a880")
    cs = []
    for i, (eta, sesso) in enumerate(BASI):
        x0 = pad + i * (2 * CW + pad)
        for j, v in enumerate(("davanti", "dietro")):
            F = Fig(CW, CH + 30)
            F.rgb[:] = img[:, x0 + j * CW:x0 + (j + 1) * CW]
            c = draw_base(F, eta, sesso, CW / 2, g, k, v)
            img[:, x0 + j * CW:x0 + (j + 1) * CW] = F.rgb
            cs.append(c)
    big = np.array(Image.fromarray(img).resize((img.shape[1] * S, img.shape[0] * S), Image.NEAREST))
    br, cr = hx("#4a2414"), hx("#fbf2dc")
    D.text(big, big.shape[1] // 2, 8, "NPC BASE - MANICHINO (RIGHE OGNI 10 PX, k=1)", cr, scale=3, align="center", outline=br)
    for i, b in enumerate(BASI):
        x0 = pad + i * (2 * CW + pad)
        D.text(big, (x0 + CW) * S, (CH + 22) * S, NOMI_BASE[b], cr, scale=2, align="center", outline=br)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(big).save(path)
    print(" ", path, big.shape[1], "x", big.shape[0])
    return path


if __name__ == "__main__":
    sheet()
