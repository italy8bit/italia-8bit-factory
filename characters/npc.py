"""NPC DEL MONDO: 6 abitanti (bimbo, bimba, uomo, donna, nonno, nonna) in 2.5D, come Alex Donghi.

Scelte (titolare, 7/12):
- NIENTE ARTI: testa + busto "a goccia" che fluttua sopra la sua ombra. Pochi pezzi = animazione leggera.
- Volto vivo: battito di ciglia (lo fa anche Alex: stessa sequenza socchiuso, chiuso, chiuso, socchiuso)
  e bocca che parla con 3 aperture (1 piccola, 2 media, 3 grande con denti) + bocca chiusa (0).
- Stessa pittura di Alex: forme "gonfie" a peluche (luce dalla sagoma sfocata, da alto-sinistra), toni a
  gradini con dithering Bayer 4x4, contorno scuro verso lo sfondo, linea morbida dove un pezzo sta sopra
  un altro. Tutto ridisegnato sulla griglia nativa (mai bitmap ingrandite).
- Fluttuazione (non ancora renderizzata): pose chiave sulle battute (120 BPM, 1 battuta = 15 fotogrammi),
  partenza e arrivo morbidi (smoothstep, come `alex_anim._ease`), spostamenti a pixel interi, pose a due.

Uso:
    from characters import npc
    F = npc.Fig(80, 120)
    npc.draw(F, "nonna", x=40, g=112, k=1.5, vista="davanti", lid=npc.palpebra(f, "nonna"), talk=2,
             hover=npc.fluttua(f, "nonna"))
    python3 -m characters.npc        -> output/npc/01_npc_sheet.png (foglio fronte/retro + volti)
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
# PROPORZIONI per età (unità = pixel a k = 1)
# hrx/hry: raggi della testa; sw/sh: spalle; brx: pancia; h: altezza busto; alto: distanza da terra a riposo
# ---------------------------------------------------------------------------
ETA = {
    "bimbo":   dict(hrx=15.5, hry=15.0, sw=15.0, sh=7.0, brx=14.0, h=22.0, alto=5.0),
    "adulto":  dict(hrx=15.0, hry=16.0, sw=21.0, sh=8.0, brx=18.5, h=30.0, alto=6.0),
    "anziano": dict(hrx=15.5, hry=15.5, sw=20.0, sh=8.0, brx=20.5, h=28.0, alto=6.0),
}

NPC = {
    # nome: età, sesso, pelle, capelli, fase (battute) per non sbattere le palpebre / fluttuare tutti insieme
    "bimbo": dict(eta="bimbo", sesso="m", pelle="pelle", capelli="castano", fase=0.0),
    "bimba": dict(eta="bimbo", sesso="f", pelle="pelle", capelli="ramato", fase=2.5),
    "uomo":  dict(eta="adulto", sesso="m", pelle="pelle2", capelli="nero", fase=1.0),
    "donna": dict(eta="adulto", sesso="f", pelle="pelle2", capelli="nero", fase=3.5),
    "nonno": dict(eta="anziano", sesso="m", pelle="pelle", capelli="grigio", fase=5.0),
    "nonna": dict(eta="anziano", sesso="f", pelle="pelle", capelli="grigio", fase=6.5),
}
ORDINE = ("bimbo", "bimba", "uomo", "donna", "nonno", "nonna")


class C:
    """Contesto di disegno di un NPC: posizioni già scalate."""

    def __init__(self, F, nome, x, g, k, vista, hover):
        self.F, self.nome, self.x, self.k, self.vista = F, nome, x, k, vista
        self.D = NPC[nome]
        self.E = E = ETA[self.D["eta"]]
        self.base = g - (E["alto"] + hover) * k
        self.top = self.base - E["h"] * k
        self.hy = self.top - E["hry"] * 0.62 * k
        self.hrx, self.hry = E["hrx"] * k, E["hry"] * k
        self.dietro = vista == "dietro"
        self.pelle = self.D["pelle"]
        self.cap = self.D["capelli"]

    def u(self, v):
        return v * self.k

    def corpo(self):
        F, x, E, k = self.F, self.x, self.E, self.k
        return (oval(F, x, self.top + E["sh"] * k, E["sw"] * k, (E["sh"] + 1) * k) |
                oval(F, x, self.top + E["h"] * 0.56 * k, E["brx"] * k, E["h"] * 0.46 * k))

    def testa(self):
        F, x, k = self.F, self.x, self.k
        return oval(F, x, self.hy, self.hrx, self.hry) | oval(F, x, self.hy + 4 * k, self.hrx - k, self.hry - 4 * k)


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
             max(1.0, 0.8 * k), P["lingua"][0] if c.nome == "uomo" else P["bocca"][0])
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
    ey = hy + 1.5 * k
    # guance rosate (bimbi, donna, nonna)
    if c.D["eta"] == "bimbo" or c.D["sesso"] == "f":
        for s in (-1, 1):
            F.rgb[half(F, oval(F, x + s * 9.5 * k, hy + 6.5 * k, 2.2 * k, 1.2 * k))] = P["guance"]
    # naso: piccola ombra sotto e punto luce
    line(F, bez([(x - 1.4 * k, hy + 6.4 * k), (x, hy + 7.3 * k), (x + 1.4 * k, hy + 6.4 * k)], 6),
         max(1.0, 0.8 * k), P[c.pelle][1])
    dot(F, x - 0.6 * k, hy + 4.8 * k, P[c.pelle][4], 1)
    if c.nome == "nonno":
        for s in (-1, 1):                           # rughe agli occhi
            line(F, [(x + s * 3.0 * k, hy + 5.2 * k), (x + s * 7.0 * k, hy + 5.6 * k)], 1.0, P[c.pelle][1])
    if c.nome == "nonna":
        for s in (-1, 1):
            line(F, [(x + s * 8.6 * k, hy + 1.0 * k), (x + s * 9.6 * k, hy + 0.4 * k)], 1.0, P[c.pelle][1])
    my = hy + (9.6 if c.D["eta"] != "bimbo" else 9.2) * k
    if c.nome == "nonno":
        my += 1.2 * k
    bocca(F, x, my, k, talk, c)
    for s in (-1, 1):
        ex = x + s * 5.8 * k
        occhio(F, ex, ey, k, s, lid, c)
        sopracciglio(F, ex, ey, k, s, c)


# ---------------------------------------------------------------------------
# I 6 PERSONAGGI: vestiti (busto) e capelli. Ognuno restituisce le maschere per davanti e dietro.
# ---------------------------------------------------------------------------
def _righe(F, top, k, n, h=3.0):
    """Indice della riga orizzontale (0..n-1) per ogni pixel."""
    return (((F.Y - top) / (h * k)).astype(int) % n)


def _pois(F, x0, y0, k, passo=4.0, r=0.9, sfasa=True):
    gx = (F.X - x0) / (passo * k)
    gy = (F.Y - y0) / (passo * k)
    row = np.floor(gy)
    gx = gx + (0.5 * (row % 2) if sfasa else 0)
    dx = (gx - np.floor(gx) - 0.5) * passo * k
    dy = (gy - row - 0.5) * passo * k
    return dx * dx + dy * dy <= (r * k) ** 2


def _fiori(F, x0, y0, k, passo=7.0):
    """Fiorellini: centro + 4 petali in croce, foglioline verdi accanto."""
    gx = (F.X - x0) / (passo * k)
    gy = (F.Y - y0) / (passo * k)
    row = np.floor(gy)
    gx = gx + 0.5 * (row % 2)
    dx = (gx - np.floor(gx) - 0.5) * passo * k
    dy = (gy - row - 0.5) * passo * k
    r = 1.2 * k
    pet = ((np.abs(dx) <= r * 1.4) & (np.abs(dy) <= r * 0.5)) | ((np.abs(dy) <= r * 1.4) & (np.abs(dx) <= r * 0.5))
    cen = (np.abs(dx) <= 0.5) & (np.abs(dy) <= 0.5)
    leaf = (np.abs(dx - 2.4 * k) <= 0.9 * k) & (np.abs(dy - 1.6 * k) <= 0.6 * k)
    return pet & ~cen, cen, leaf


def vesti(F, c):
    """Busto dipinto con i suoi materiali e i dettagli."""
    x, k, top, E = c.x, c.k, c.top, c.E
    body = c.corpo()
    d = c.dietro
    n = c.nome
    mats = []
    if n == "bimbo":                               # maglietta a righe blu, crema, arancio, crema, rosso
        r = _righe(F, top, k, 5, 2.6)
        mats = [(None, "blu"), (r == 1, "crema"), (r == 2, "arancio"), (r == 3, "crema"), (r == 4, "rosso")]
        layer(F, body, mats, blur=5 * k)
        if not d:
            col = oval(F, x, top - 0.2 * k, 5.6 * k, 3.6 * k) & body
            layer(F, col, [(None, "blu", -0.15)], blur=2 * k)
            layer(F, oval(F, x, top - 0.8 * k, 4.4 * k, 2.6 * k) & body, [(None, c.pelle, -0.2)], blur=2 * k)
    elif n == "bimba":                             # vestitino crema a fiori rossi, spalline
        pet, cen, leaf = _fiori(F, x, top, k, 6.5)
        mats = [(None, "crema"), (leaf, "verde"), (pet, "rosso"), (cen, "oro", 0.2)]
        layer(F, body, mats, blur=5 * k)
        if not d:
            sk = oval(F, x, top + 0.5 * k, 9.5 * k, 4.6 * k) & body & (F.Y < top + 3.0 * k)
            sk &= ~(np.abs(np.abs(F.X - x) - 7.2 * k) < 1.6 * k)
            layer(F, sk, [(None, c.pelle)], blur=3 * k, bias=0.05)
        else:
            for s in (-1, 1):                      # nastri incrociati dietro
                line(F, [(x + s * 7 * k, top + 1 * k), (x - s * 4 * k, top + 9 * k)], 1.4 * k, P["rosso"][2])
    elif n == "uomo":                              # camicia-giacca oliva aperta su maglietta nera
        layer(F, body, [(None, "oliva")], blur=6 * k)
        if not d:
            tee = poly(F, [(x - 5 * k, top - 2 * k), (x + 5 * k, top - 2 * k), (x + 7 * k, c.base), (x - 7 * k, c.base)]) & body
            layer(F, tee, [(None, "nero", 0.1)], blur=3 * k)
            for s in (-1, 1):
                lap = poly(F, [(x + s * 5 * k, top - 1 * k), (x + s * 10 * k, top + 1 * k), (x + s * 6.5 * k, top + 10 * k)]) & body
                layer(F, lap, [(None, "oliva", 0.1)], blur=2 * k)
                pk = (np.abs(F.X - (x + s * 12 * k)) <= 3.5 * k) & (F.Y >= top + 9 * k) & (F.Y <= top + 15 * k) & body
                layer(F, pk, [(None, "oliva", -0.05)], blur=2 * k)
                line(F, [(x + s * 8.5 * k, top + 11 * k), (x + s * 15.5 * k, top + 11 * k)], 1.0, P["oliva"][0])
                dot(F, x + s * 12 * k, top + 12.5 * k, P["oro"][2], 1)
        else:
            layer(F, oval(F, x, top - 0.5 * k, 8 * k, 3 * k) & body, [(None, "oliva", 0.1)], blur=2 * k)
            line(F, [(x, top + 3 * k), (x, c.base - 2 * k)], 1.0, P["oliva"][1])
            line(F, [(x - 14 * k, top + 8 * k), (x + 14 * k, top + 8 * k)], 1.0, P["oliva"][1])
    elif n == "donna":                             # camicetta blu a pois bianchi con volant sulle spalle
        dots = _pois(F, x, top, k, 3.8, 0.8)
        layer(F, body, [(None, "navy"), (dots, "bianco", 0.4)], blur=6 * k)
        sk = oval(F, x, top - 1.0 * k, 13.5 * k, 5.0 * k) & body
        if not d:                                  # scollo a cuore
            sk |= poly(F, [(x - 7 * k, top), (x + 7 * k, top), (x + 2 * k, top + 6 * k), (x, top + 4.5 * k),
                           (x - 2 * k, top + 6 * k)]) & body
        layer(F, sk, [(None, c.pelle)], blur=4 * k, bias=0.05)
        if not d:
            line(F, [(x - 2.0 * k, top + 1.5 * k), (x - 0.6 * k, top + 3.5 * k)], 1.0, P[c.pelle][1])
        for s in (-1, 1):                          # volant: ovali a smerlo sopra le spalle
            vol = oval(F, x + s * 15 * k, top + 3.2 * k, 7.6 * k, 4.4 * k, ang=s * 18, zig=0.18, nz=11)
            layer(F, vol, [(None, "navy", 0.1), (_pois(F, x, top, k, 3.8, 0.8), "bianco", 0.5)], blur=3 * k)
    elif n == "nonno":                             # giacca a quadri, gilet arancio, camicia e cravatta
        q1 = (((F.X - x) / k) % 7 < 1.0) | (((F.Y - top) / k) % 7 < 1.0)
        q2 = (((F.X - x) / k + 3.5) % 7 < 1.0) | (((F.Y - top) / k + 3.5) % 7 < 1.0)
        layer(F, body, [(None, "marrone"), (q2, "oliva", 0.1), (q1, "arancio", -0.15)], blur=6 * k)
        if not d:
            vest = poly(F, [(x - 6.5 * k, top - 1 * k), (x + 6.5 * k, top - 1 * k), (x + 8 * k, c.base), (x - 8 * k, c.base)]) & body
            layer(F, vest, [(None, "arancio", -0.05)], blur=3 * k)
            shirt = poly(F, [(x - 5 * k, top - 1.5 * k), (x + 5 * k, top - 1.5 * k), (x, top + 9 * k)]) & body
            layer(F, shirt, [(None, "bianco")], blur=2 * k)
            tie = poly(F, [(x - 1.4 * k, top + 0.8 * k), (x + 1.4 * k, top + 0.8 * k), (x + 2 * k, top + 9 * k),
                           (x, top + 11 * k), (x - 2 * k, top + 9 * k)])
            layer(F, tie, [(None, "navy", 0.1), (_pois(F, x, top, k, 2.6, 0.5, False), "rosso", 0.3)], blur=1.5 * k)
            for s in (-1, 1):
                lap = poly(F, [(x + s * 5.5 * k, top - 1 * k), (x + s * 11 * k, top + 1 * k), (x + s * 8.2 * k, top + 14 * k)]) & body
                layer(F, lap, [(None, "marrone", 0.15), (q1 & lap, "arancio", -0.1)], blur=2 * k)
                dot(F, x + s * 8.6 * k, top + 20 * k, P["oro"][3], 1)
        else:
            layer(F, oval(F, x, top - 0.5 * k, 8 * k, 3 * k) & body, [(None, "marrone", 0.15)], blur=2 * k)
            line(F, [(x, top + 4 * k), (x, c.base - 1 * k)], 1.0, P["marrone"][0])
    elif n == "nonna":                             # vestito blu a fiorellini bianchi + grembiule crema
        pet, cen, leaf = _fiori(F, x, top, k, 6.0)
        layer(F, body, [(None, "blu"), (pet, "bianco", 0.3), (cen, "oro", 0.3)], blur=6 * k)
        if not d:
            layer(F, poly(F, [(x - 5 * k, top - 1.5 * k), (x + 5 * k, top - 1.5 * k), (x, top + 4 * k)]) & body,
                  [(None, c.pelle)], blur=2 * k)
            bib = (np.abs(F.X - x) <= 8.5 * k) & (F.Y >= top + 4 * k) & body
            skirt = oval(F, x, c.base - 6 * k, 15 * k, 13 * k) & body & (F.Y >= top + 13 * k)
            apron = bib | skirt
            layer(F, apron, [(None, "crema")], blur=4 * k)
            for s in (-1, 1):
                line(F, [(x + s * 8 * k, top + 4.5 * k), (x + s * 11 * k, top - 0.5 * k)], 1.4 * k, P["crema"][2])
            line(F, [(x - 14 * k, top + 13 * k), (x + 14 * k, top + 13 * k)], 1.0, P["crema"][1])
            hem = apron & (F.Y >= c.base - 3 * k) & (((F.xi // max(1, int(2 * k))) % 2) == 0)
            F.rgb[hem & ~_edge(apron)] = P["crema"][4]
        else:
            for s in (-1, 1):                      # bretelle incrociate e fiocco in vita
                line(F, [(x + s * 9 * k, top), (x - s * 6 * k, top + 13 * k)], 1.4 * k, P["crema"][2])
            line(F, [(x - 19 * k, top + 13 * k), (x + 19 * k, top + 13 * k)], 1.6 * k, P["crema"][2])
            for s in (-1, 1):
                lp = oval(F, x + s * 4 * k, top + 12.5 * k, 3.6 * k, 2.4 * k, ang=s * 12)
                layer(F, lp, [(None, "crema", 0.1)], blur=2 * k)
                tail = poly(F, [(x + s * 0.6 * k, top + 13 * k), (x + s * 3.5 * k, top + 21 * k), (x + s * 1.2 * k, top + 21 * k)])
                layer(F, tail, [(None, "crema")], blur=2 * k)
            layer(F, disc(F, x, top + 13 * k, 1.6 * k), [(None, "crema", -0.1)], blur=1 * k)


def orecchie(F, c):
    x, hy, k = c.x, c.hy, c.k
    for s in (-1, 1):
        m = oval(F, x + s * (c.hrx - 0.5 * k), hy + 3 * k, 2.6 * k, 3.6 * k)
        layer(F, m, [(None, c.pelle, -0.05)], blur=2 * k)
        if not c.dietro:
            line(F, [(x + s * (c.hrx - 0.2 * k), hy + 2 * k), (x + s * (c.hrx + 0.6 * k), hy + 4 * k)], 1.0, P[c.pelle][1])


def orecchini(F, c, cerchio=False):
    x, hy, k = c.x, c.hy, c.k
    for s in (-1, 1):
        ox, oy = x + s * (c.hrx - 0.3 * k), hy + 7.6 * k
        if cerchio:
            ring = disc(F, ox, oy + 1.4 * k, 2.2 * k) & ~disc(F, ox, oy + 1.4 * k, 1.1 * k)
            layer(F, ring, [(None, "oro", 0.15)], blur=1 * k)
        else:
            layer(F, disc(F, ox, oy, 1.5 * k), [(None, "oro", 0.2)], blur=1 * k)


def _riccioli(F, cx, cy, rx, ry, k, a0, a1, r=4.6, n=9):
    """Unione di dischi lungo un arco (chioma riccia), più l'interno."""
    m = oval(F, cx, cy, rx, ry)
    ds = []
    for a in np.linspace(math.radians(a0), math.radians(a1), n):
        px_, py_ = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        m |= disc(F, px_, py_, r * k)
        ds.append((px_, py_))
    return m, ds


def _ombre_ricci(F, ds, k, r):
    """Mezzaluna scura in basso a destra di ogni riccio: si legge il ricciolo."""
    out = np.zeros(F.X.shape, bool)
    for (a, b) in ds:
        out |= disc(F, a, b, r * k) & ~disc(F, a - 1.2 * k, b - 1.2 * k, r * k)
    return out


def capelli(F, c, fase):
    """fase = "dietro" (sotto la testa) oppure "davanti" (sopra la faccia)."""
    x, hy, k, d = c.x, c.hy, c.k, c.dietro
    hrx, hry = c.hrx, c.hry
    n, cap = c.nome, c.cap
    head = c.testa()
    if n == "bimbo":
        if fase == "dietro":
            return
        zig = hy - 7.5 * k + 2.6 * k * np.abs(((F.X - x) / (5 * k)) % 1.0 - 0.5) * 2
        if d:
            zig = hy + 9 * k + 2.4 * k * np.abs(((F.X - x) / (4 * k)) % 1.0 - 0.5) * 2
        m = (oval(F, x, hy - 2.5 * k, hrx + 1.4 * k, hry + 0.5 * k) & (F.Y < zig)) | \
            (oval(F, x, hy - 4 * k, hrx + 2.0 * k, hry - 3 * k, zig=0.35, nz=13, phase=0.3) & (F.Y < hy + (8 if d else -2) * k))
        for ax, ay, w in ((-5, -19, 4), (1, -21, 4.5), (7, -18.5, 4), (-11, -14, 3.5), (12, -13, 3.5)):
            m |= poly(F, [(x + (ax - w) * k, hy - 12 * k), (x + ax * k, hy + ay * k), (x + (ax + w) * k, hy - 11 * k)])
        layer(F, m, [(None, cap)], blur=4 * k)
    elif n == "bimba":
        if fase == "dietro":                       # codini ai lati
            for s in (-1, 1):
                pt = oval(F, x + s * (hrx + 3.5 * k), hy + 5 * k, 6 * k, 10 * k, ang=-s * 12, zig=0.3, nz=10)
                layer(F, pt, [(None, cap)], blur=3 * k)
            return
        if d:
            m = oval(F, x, hy - 1 * k, hrx + 1.2 * k, hry + 0.5 * k) & (F.Y < hy + 10 * k)
            layer(F, m, [(None, cap)], blur=4 * k)
            line(F, [(x, hy - hry), (x, hy + 2 * k)], 1.0, P[cap][1])
        else:
            m = oval(F, x, hy - 2 * k, hrx + 1.2 * k, hry) & ((F.Y < hy - 7 * k) | (np.abs(F.X - x) > hrx - 2.6 * k))
            m &= F.Y < hy + 6 * k
            m |= oval(F, x - 4 * k, hy - 8.5 * k, 6.5 * k, 2.8 * k, ang=12) | oval(F, x + 5 * k, hy - 8.5 * k, 6 * k, 2.6 * k, ang=-14)
            layer(F, m, [(None, cap)], blur=4 * k)
            line(F, [(x + 1 * k, hy - hry - 0.5 * k), (x + 0.5 * k, hy - 9 * k)], 1.0, P[cap][1])
        for s in (-1, 1):                          # fiocchi rossi
            bx, by = x + s * (hrx - 0.5 * k), hy - 9 * k
            bow = poly(F, [(bx, by), (bx - 4 * k, by - 3 * k), (bx - 4 * k, by + 3 * k)]) | \
                poly(F, [(bx, by), (bx + 4 * k, by - 3 * k), (bx + 4 * k, by + 3 * k)])
            layer(F, bow, [(None, "rosso")], blur=2 * k)
            layer(F, disc(F, bx, by, 1.3 * k), [(None, "rosso", -0.15)], blur=1 * k)
    elif n == "uomo":
        if fase == "dietro":
            m, ds = _riccioli(F, x, hy - 3 * k, hrx + 0.5 * k, hry - 2 * k, k, -200, 20, 4.6, 11)
            m &= F.Y < hy + (12 if d else 5) * k
            layer(F, m, [(None, cap), (_ombre_ricci(F, ds, k, 4.6) & m, cap, -0.25)], blur=4 * k)
            return
        if d:
            m, ds = _riccioli(F, x, hy, hrx - 1 * k, hry - 4 * k, k, -190, 10, 4.2, 12)
            m &= F.Y < hy + 11 * k
            layer(F, m, [(None, cap), (_ombre_ricci(F, ds, k, 4.2) & m, cap, -0.25)], blur=4 * k)
            return
        # ciuffo riccio sulla fronte
        ds = [(x + a * k, hy + b * k) for a, b in ((-9, -9), (-4, -11), (1, -11.5), (6, -10.5), (10.5, -8))]
        m = oval(F, x, hy - 9.5 * k, hrx, 5 * k)
        for a, b in ds:
            m |= disc(F, a, b, 3.6 * k)
        layer(F, m, [(None, cap), (_ombre_ricci(F, ds, k, 3.6) & m, cap, -0.25)], blur=3 * k)
    elif n == "donna":
        if fase == "dietro":
            # chignon basso dietro a destra
            layer(F, oval(F, x + 12 * k, hy + 3 * k, 7 * k, 6.5 * k, zig=0.12, nz=8), [(None, cap)], blur=3 * k)
            return
        if d:
            m = oval(F, x, hy - 1 * k, hrx + 1.2 * k, hry + 0.5 * k) & (F.Y < hy + 10 * k)
            layer(F, m, [(None, cap)], blur=4 * k)
            for i in range(3):                     # ciocche raccolte verso il chignon
                line(F, bez([(x - 9 * k + i * 4 * k, hy - 11 * k), (x - 4 * k + i * 4 * k, hy - 2 * k),
                             (x + 8 * k, hy + 3 * k)], 8), 1.0, P[cap][1])
            layer(F, oval(F, x + 6 * k, hy + 6 * k, 7 * k, 6.5 * k, zig=0.12, nz=8), [(None, cap)], blur=3 * k)
            line(F, bez([(x + 2 * k, hy + 5 * k), (x + 6 * k, hy + 2 * k), (x + 10 * k, hy + 6 * k)], 8), 1.0, P[cap][1])
            return
        side = (F.Y < hy - 7 * k) | ((np.abs(F.X - x) > hrx - 2.8 * k) & (F.Y < hy + 4 * k))
        m = oval(F, x, hy - 2 * k, hrx + 1.4 * k, hry + 0.5 * k) & side
        m |= oval(F, x - 5.5 * k, hy - 9.5 * k, 8 * k, 3.4 * k, ang=22) | oval(F, x + 6 * k, hy - 10 * k, 7 * k, 2.6 * k, ang=-10)
        layer(F, m, [(None, cap)], blur=4 * k)
        line(F, [(x - 2 * k, hy - hry - 0.5 * k), (x - 3 * k, hy - 11 * k)], 1.0, P[cap][1])
        # ricciolo libero sulla tempia sinistra
        ric = seg(F, bez([(x - hrx + 1 * k, hy - 2 * k), (x - hrx - 2.5 * k, hy + 4 * k), (x - hrx + 1 * k, hy + 8 * k),
                          (x - hrx - 2 * k, hy + 12 * k)], 12), 1.8 * k)
        layer(F, ric, [(None, cap, 0.1)], blur=1 * k)
    elif n == "nonno":
        if fase == "dietro":
            return
        # capelli grigi ai lati / sulla nuca
        if d:
            zz = hy + 6 * k + 2.2 * k * np.abs(((F.X - x) / (3 * k)) % 1.0 - 0.5) * 2
            m = oval(F, x, hy + 1 * k, hrx + 0.8 * k, hry - 1 * k) & (F.Y > hy - 5 * k) & (F.Y < zz)
            wave = (((F.X - x) / k) % 3 < 1.0) & m
            layer(F, m, [(None, "grigio", -0.2), (wave, "grigio", -0.4)], blur=3 * k)
        else:
            for s in (-1, 1):
                t = oval(F, x + s * (hrx - 1.5 * k), hy - 1.5 * k, 3.4 * k, 5 * k, zig=0.35, nz=7)
                layer(F, t, [(None, "grigio")], blur=2 * k)
            # baffi grigi grandi
            for s in (-1, 1):
                b = oval(F, x + s * 3.0 * k, hy + 8.2 * k, 4.2 * k, 2.2 * k, ang=-s * 14)
                layer(F, b, [(None, "grigio", 0.05)], blur=2 * k)
        # cappello di paglia con nastro nero
        cr = poly(F, [(x - 12 * k, hy - 7 * k), (x - 10 * k, hy - 19 * k), (x - 3 * k, hy - 22 * k),
                      (x + 4 * k, hy - 22 * k), (x + 10 * k, hy - 19 * k), (x + 12 * k, hy - 7 * k)])
        brim = oval(F, x, hy - 7.5 * k, hrx + 9 * k, 4.2 * k)
        layer(F, brim, [(None, "paglia", -0.05)], blur=3 * k)
        band = cr & (F.Y > hy - 13 * k) & (F.Y < hy - 8.5 * k)
        layer(F, cr, [(None, "paglia"), (band, "scuro", 0.1)], blur=4 * k)
        line(F, [(x - 2 * k, hy - 21.5 * k), (x + 1 * k, hy - 18 * k)], 1.0, P["paglia"][1])
    elif n == "nonna":
        if fase == "dietro":
            return
        top_bun = oval(F, x, hy - hry - 2.5 * k, 8.5 * k, 6 * k, zig=0.12, nz=10)
        if d:
            m = oval(F, x, hy - 1 * k, hrx + 1.2 * k, hry + 0.5 * k) & (F.Y < hy + 9 * k)
        else:
            m = oval(F, x, hy - 2 * k, hrx + 1.4 * k, hry + 0.5 * k) & ((F.Y < hy - 6.5 * k) | (np.abs(F.X - x) > hrx - 2.6 * k))
            m &= F.Y < hy + 4 * k
            m |= oval(F, x - 5 * k, hy - 9 * k, 7.5 * k, 3.2 * k, ang=14) | oval(F, x + 5 * k, hy - 9 * k, 7.5 * k, 3.2 * k, ang=-14)
        wave = (((F.X - x) / k + 1.5 * np.sin((F.Y - hy) / (2 * k))) % 4 < 1.0) & m
        layer(F, m, [(None, "grigio"), (wave, "grigio", -0.18)], blur=4 * k)
        layer(F, top_bun, [(None, "grigio", 0.05)], blur=3 * k)
        line(F, bez([(x - 5 * k, hy - hry - 2 * k), (x, hy - hry - 6 * k), (x + 5 * k, hy - hry - 2.5 * k)], 8), 1.0,
             P["grigio"][1])
        line(F, bez([(x - 3 * k, hy - hry), (x + 1 * k, hy - hry - 3.5 * k), (x + 4 * k, hy - hry - 0.5 * k)], 8), 1.0,
             P["grigio"][1])


def barba(F, c):
    """Uomo: barba corta piena sul mento, rada (retino 50%) sulle guance, baffi sottili."""
    x, hy, k = c.x, c.hy, c.k
    head = c.testa()
    full = head & (F.Y > hy + 10.5 * k) | (head & (F.Y > hy + 7 * k) & (np.abs(F.X - x) > c.hrx - 3.5 * k))
    rada = head & (F.Y > hy + 6.5 * k) & ~full
    must = oval(F, x, hy + 8.4 * k, 4.4 * k, 1.1 * k)
    v = inflate(head, 6 * k) - 0.05
    col = tones(F, P[c.cap], v)
    for m in (full, half(F, rada), must):
        F.rgb[m] = col[m]
    F.rgb[(full | must) & _edge(head)] = P["ink"]


def ombra(F, x, g, k, hover, eta):
    """Ombra a terra: si stringe quando l'NPC sale."""
    w = (ETA[eta]["brx"] + 1 - hover * 0.6) * k
    m = oval(F, x, g, w, 2.4 * k)
    sh = (F.rgb.astype(np.float32) * 0.82).astype(np.uint8)
    F.rgb[m] = sh[m]


# ---------------------------------------------------------------------------
# DISEGNO COMPLETO
# ---------------------------------------------------------------------------
def draw(F, nome, x, g, k=1.0, vista="davanti", lid=0.0, talk=0, hover=0.0):
    """Disegna l'NPC `nome` centrato in x, ombra a terra in g. vista: "davanti" | "dietro".
    lid: palpebra 0..1 (1 = chiusa); talk: 0 chiusa, 1-3 aperture; hover: pixel sopra la quota di riposo."""
    c = C(F, nome, x, g, k, vista, hover)
    ombra(F, x, g, k, hover, c.D["eta"])
    vesti(F, c)
    if c.dietro:
        if nome in ("bimba",):
            capelli(F, c, "dietro")
        orecchie(F, c)
        layer(F, c.testa(), [(None, c.pelle)], blur=6 * k)
        capelli(F, c, "davanti")
        if nome == "donna":
            orecchini(F, c, cerchio=True)
        return c
    capelli(F, c, "dietro")
    orecchie(F, c)
    layer(F, c.testa(), [(None, c.pelle)], blur=6 * k)
    if nome == "uomo":
        barba(F, c)
    volto(F, c, lid, talk)
    capelli(F, c, "davanti")
    if nome == "donna":
        orecchini(F, c, cerchio=True)
    if nome in ("nonna", "bimba"):
        orecchini(F, c)
    return c


# ---------------------------------------------------------------------------
# ANIMAZIONE (solo dati e funzioni: il video verrà dopo)
# ---------------------------------------------------------------------------
FPS, BPM = 30, 120
FPB = FPS * 60 // BPM            # 15 fotogrammi per battuta
LOOP_FLUTTUA = 4                 # battute (2 s)
# pose chiave (battuta, pixel verso l'alto): sale di 3 px in 2 battute, scende in 2. Ease in/out tra le chiavi.
FLUTTUA = ((0, 0.0), (2, 3.0))
LOOP_CIGLIA = 8                  # battute (4 s): un battito per giro, sfasato per NPC con NPC[nome]["fase"]
CIGLIA_LID = (0.55, 1.0, 1.0, 0.55)   # come Alex: socchiuso, chiuso, chiuso, socchiuso (2 fotogrammi l'uno)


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
    b = (f - f % 2) / FPB + NPC[nome]["fase"]
    return round(chiave(FLUTTUA, b, LOOP_FLUTTUA) * k) / k


def palpebra(f, nome):
    """0 aperto, 0..1 socchiuso, 1 chiuso. I nonni a volte sbattono due volte di fila."""
    f -= f % 2
    loop = LOOP_CIGLIA * FPB
    i = int((f - round(NPC[nome]["fase"] * FPB)) % loop)
    starts = (0, 10) if NPC[nome]["eta"] == "anziano" else (0,)
    for s0 in starts:
        j = i - s0
        if 0 <= j < 2 * len(CIGLIA_LID):
            return CIGLIA_LID[j // 2]
    return 0.0


def bocca_da_volume(v, soglie=(0.06, 0.18, 0.35)):
    """Apertura 0..3 dal volume della voce (0..1), come la bocca di Alex a tempo col volume."""
    return int(sum(v >= s for s in soglie))


# ---------------------------------------------------------------------------
# FOGLIO
# ---------------------------------------------------------------------------
TITOLI = {"bimbo": "BIMBO", "bimba": "BIMBA", "uomo": "UOMO", "donna": "DONNA", "nonno": "NONNO", "nonna": "NONNA"}


def figura(nome, vista="davanti", k=1.5, lid=0.0, talk=0, hover=0.0, w=84, h=124):
    F = Fig(w, h)
    draw(F, nome, w / 2, h - 8, k, vista, lid, talk, hover)
    return F.rgb


def volto_crop(nome, k=1.5, lid=0.0, talk=0, w=56, h=52):
    F = Fig(84, 124)
    c = draw(F, nome, 42, 116, k, "davanti", lid, talk)
    cy = int(round(c.hy + 1 * k))
    y0 = max(0, cy - h // 2)
    return F.rgb[y0:y0 + h, 42 - w // 2:42 + w // 2]


def sheet(path="output/npc/01_npc_sheet.png", S=3):
    from pathlib import Path
    from PIL import Image
    from engine.gfx import draw as D
    k = 1.5
    CW, CH = 84, 124
    pad = 6
    # parte alta: 2 righe x 3 personaggi, ognuno davanti + dietro
    W = 3 * (2 * CW + pad) + pad
    blocks = []
    for r in range(2):
        row = np.zeros((CH + 14, W, 3), np.uint8)
        row[:] = hx(BG)
        for i in range(3):
            nome = ORDINE[r * 3 + i]
            x0 = pad + i * (2 * CW + pad)
            row[14:, x0:x0 + CW] = figura(nome, "davanti", k)
            row[14:, x0 + CW:x0 + 2 * CW] = figura(nome, "dietro", k)
        blocks.append(row)
    # parte bassa: volti vivi (bocca 0-3 e palpebre)
    FW, FH = 56, 52
    cols = [("CHIUSA", 0, 0.0), ("1", 1, 0.0), ("2", 2, 0.0), ("3", 3, 0.0), ("SOCCH.", 0, 0.55), ("CHIUSI", 0, 1.0)]
    faces = []
    half_w = (W - 3 * pad) // 2
    fw = half_w // len(cols)
    for r in range(3):
        row = np.zeros((FH + 4, W, 3), np.uint8)
        row[:] = hx(BG)
        for j in range(2):
            nome = ORDINE[r * 2 + j]
            x0 = pad + j * (half_w + pad)
            for ci, (_, t, l) in enumerate(cols):
                cr = volto_crop(nome, k, l, t, fw - 2, FH)
                row[2:2 + cr.shape[0], x0 + ci * fw + 1:x0 + ci * fw + 1 + cr.shape[1]] = cr
        faces.append(row)
    sep = np.zeros((34, W, 3), np.uint8)
    sep[:] = hx(BG)
    top = np.zeros((20, W, 3), np.uint8)
    top[:] = hx(BG)
    img = np.concatenate([top] + blocks + [sep] + faces + [np.full((6, W, 3), hx(BG), np.uint8)], axis=0)
    big = np.array(Image.fromarray(img).resize((img.shape[1] * S, img.shape[0] * S), Image.NEAREST))
    brown, cream = hx("#4a2414"), hx("#fbf2dc")
    D.text(big, big.shape[1] // 2, 14, "NPC DEL MONDO - DAVANTI E DIETRO", cream, scale=4, align="center", outline=brown)
    y = 20
    for r in range(2):
        for i in range(3):
            nome = ORDINE[r * 3 + i]
            x0 = (pad + i * (2 * CW + pad)) * S
            D.text(big, x0 + CW * S, (y + 2) * S, TITOLI[nome], cream, scale=3, align="center", outline=brown)
        y += CH + 14
    D.text(big, big.shape[1] // 2, (y + 6) * S, "VOLTI VIVI: BOCCA 0-1-2-3, PALPEBRE", cream, scale=3, align="center",
           outline=brown)
    y += 22
    for j in range(2):
        x0 = pad + j * (half_w + pad)
        for ci, (lab, _, _) in enumerate(cols):
            D.text(big, (x0 + ci * fw + fw // 2) * S, (y + 1) * S, lab, cream, scale=2, align="center", outline=brown)
    y += 12
    for r in range(3):
        for j in range(2):
            nome = ORDINE[r * 2 + j]
            x0 = pad + j * (half_w + pad)
            D.text(big, x0 * S + 4, (y + 2) * S + 2, TITOLI[nome], cream, scale=2, outline=brown)
        y += FH + 4
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(big).save(path)
    print(" ", path, big.shape[1], "x", big.shape[0])
    return path


if __name__ == "__main__":
    sheet()
