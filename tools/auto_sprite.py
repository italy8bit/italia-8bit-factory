"""SPRITE DELLE AUTO (PROVA, 17/12/2026, video "Top 10 auto 2026", Bibbia v1.7).

Ogni auto è uno sprite 2D in pixel art, vista 3/4 frontale, disegnato in codice alla griglia nativa (360x640).
Per avere una prospettiva credibile la forma nasce da un piccolo modello a "sezioni" (come un modellino di cartone):
- una serie di sezioni trasversali lungo l'auto (altezza del fondo, della cintura e del tetto, larghezze) unite da
  facce piane -> carrozzeria;
- sopra, "decalcomanie" disegnate sui fianchi e sul frontale (finestrini, fari, griglia, plastiche nere, targa);
- ruote come cerchi nel piano del fianco.
Il modello si proietta con una camera fissa 3/4 e diventa pixel: ogni faccia prende la luce da alto-sinistra
(il muso è a sinistra), i toni scendono a gradini con Bayer 4x4, contorno scuro #160A08 attorno alla sagoma.
Niente marchi né scritte di modello; unica scritta: la targa italiana "8BITITALY" (Bibbia v1.7).

Uso:  python3 -m tools.auto_sprite            -> output/top10_auto/01_panda.png (foglio di prova)
      sprite("panda", colore="giallo", s=62)  -> (rgba HxWx4 uint8, piedi (x, y) nello sprite)
"""
from __future__ import annotations

import math
import os

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "top10_auto")

INK = (22, 10, 8)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 + 1 / 32


def _hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _ramp(*hs):
    return [_hx(h) for h in hs]


VERNICI = {   # carrozzeria, scuro -> chiaro
    "giallo": _ramp("#5a3a06", "#a06c0c", "#d8a218", "#f4c832", "#ffe678", "#fff6c4"),
    "rosso": _ramp("#3e0a10", "#7e161c", "#b8282a", "#e04a36", "#f88060", "#ffc0a8"),
    "blu": _ramp("#0a1838", "#16306e", "#24509e", "#3c76c8", "#6ea2e6", "#b8d6f8"),
    "bianco": _ramp("#4e525c", "#8a8e98", "#bcc0c6", "#dcdee0", "#f2f2f0", "#ffffff"),
    "verde": _ramp("#0e2a18", "#1c4a2a", "#2e6e3c", "#4a9452", "#7cbc72", "#c0e4a8"),
}
MAT = {   # materiali fissi
    "plastica": _ramp("#0a0a0e", "#16161c", "#22222a", "#32323c", "#484854"),
    "vetro": _ramp("#0c1422", "#18263e", "#26405e", "#3c6086", "#6c94b8", "#b4d4ea"),
    "faro": _ramp("#4a525e", "#8894a2", "#c4ced8", "#eaf0f6", "#ffffff"),
    "cromo": _ramp("#2e323a", "#5e646e", "#9aa0aa", "#d4d8de", "#f6f8fa"),
    "gomma": _ramp("#08080a", "#141418", "#202026", "#2c2c34"),
    "cerchio": _ramp("#2a2c32", "#4e525a", "#7c8088", "#aeb2b8", "#dadcde"),
    "nero": _ramp("#050508", "#0c0c10", "#16161c"),
    "fendi": _ramp("#6a6a60", "#b0ae9c", "#e8e4cc", "#fffbe8"),
    "tetto_nero": _ramp("#08080c", "#12121a", "#1e1e2a", "#30323f", "#4c5064"),
}
TARGA_BLU = _hx("#1c4ab0")
TARGA_BIANCO = _hx("#f4f6f8")
TARGA_NERO = _hx("#14161c")
TARGA_GIALLO = _hx("#f4d23c")

# luce da alto-sinistra (il muso sta a sinistra): viene dal davanti, dall'alto e un po' dal fianco visibile
LUCE = np.array([-0.62, 0.32, 0.72])
LUCE = LUCE / np.linalg.norm(LUCE)

from tools.auto_modelli import AUTO, CLASSIFICA, squircle as _squircle  # noqa: E402


# ----------------------------------------------------------------------------------------------- proiezione
class Camera:
    def __init__(self, s=62.0, yaw=30.0, elev=8.0, dist=6.0):
        a, e = math.radians(yaw), math.radians(elev)
        # la camera sta davanti (x negativo), dal lato visibile (y positivo), in alto
        c = np.array([-math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
        self.v = -c                                        # direzione di vista
        self.r = np.array([math.sin(a), math.cos(a), 0.0])  # destra sullo schermo (muso a sinistra)
        self.u = np.cross(self.v, self.r)
        self.u = self.u / np.linalg.norm(self.u)
        self.s, self.dist = s, dist

    def p(self, P, centro):
        q = np.asarray(P, float) - centro
        k = self.dist / (self.dist + q @ self.v)
        return np.stack([q @ self.r * k * self.s, -(q @ self.u) * k * self.s], -1), q @ self.v


class _Decal:
    """Raccoglie i dettagli (poligoni 3D) di un'auto."""

    def __init__(self, auto):
        self.a, self.items, self.linee, self.targa_pos = auto, [], [], None

    def _hw(self, x, z):
        """Mezza larghezza della carrozzeria in (x, z): interpolazione delle sezioni."""
        S = self.a["sezioni"]
        xs = [s[0] for s in S]
        x = min(max(x, xs[0]), xs[-1])
        i = max(0, min(len(S) - 2, int(np.searchsorted(xs, x, side="right")) - 1))
        t = (x - S[i][0]) / max(1e-6, S[i + 1][0] - S[i][0])
        s = [S[i][k] * (1 - t) + S[i + 1][k] * t for k in range(9)]
        zb, zl, zc, zt, wb, wl, wc, wt = s[1:]
        prof = [(zb, wb), (zl, wl), (zc, wc), (zt, wt)]
        if z <= zb:
            return wb
        for (za, wa), (zz, wz) in zip(prof, prof[1:]):
            if z <= zz:
                return wa + (wz - wa) * (z - za) / max(1e-6, zz - za)
        return wt

    def prof(self, x):
        """(zb, zl, zc, zt) della carrozzeria in x."""
        S = self.a["sezioni"]
        xs = [s[0] for s in S]
        x = min(max(x, xs[0]), xs[-1])
        i = max(0, min(len(S) - 2, int(np.searchsorted(xs, x, side="right")) - 1))
        t = (x - S[i][0]) / max(1e-6, S[i + 1][0] - S[i][0])
        return tuple(S[i][k] * (1 - t) + S[i + 1][k] * t for k in (1, 2, 3, 4))

    def arco_quadro(self, mat, x0, r0, r1, zc):
        """Passaruota squadrato (trapezio), come Avenger e Grande Panda."""
        o = [(x0 + r1 + 0.04, zc - 0.10), (x0 + r1 - 0.02, zc + r1 * 0.80), (x0 - r1 + 0.02, zc + r1 * 0.80),
             (x0 - r1 - 0.04, zc - 0.10)]
        i = [(x0 - r0, zc - 0.10), (x0 - r0 + 0.04, zc + r0 * 0.75), (x0 + r0 - 0.04, zc + r0 * 0.75), (x0 + r0, zc - 0.10)]
        self.lato(mat, o + i, off=0.012)

    def lato(self, mat, pts, off=0.006):
        self.items.append((mat, [(x, self._hw(x, z) + off, z) for x, z in _dens(pts)], (0, 1, 0)))

    def fronte(self, mat, pts, off=0.006):
        S = self.a["sezioni"]
        out = []
        for y, z in _dens(pts):
            x = -off if z <= S[0][4] else S[0][0] + (S[1][0] - S[0][0]) * (z - S[0][4]) / (S[1][4] - S[0][4]) - off
            out.append((x, y, z))
        self.items.append((mat, out, (-1, 0, 0)))

    def arco(self, mat, x0, r0, r1, zc):
        pts = [(x0 + r1 * math.cos(math.radians(a)), zc + r1 * math.sin(math.radians(a))) for a in range(0, 181, 10)]
        pts += [(x0 + r0 * math.cos(math.radians(a)), zc + r0 * math.sin(math.radians(a))) for a in range(180, -1, -10)]
        self.lato(mat, pts, off=0.012)

    def linea(self, pts):
        self.linee.append([(x, self._hw(x, z) + 0.008, z) for x, z in _dens(pts)])

    def targa(self, y, z):
        self.targa_pos = (y, z)


def _dens(pts, passo=0.03):
    """Infittisce i lati dei poligoni, così seguono la carrozzeria curva."""
    out = []
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(math.hypot(c - a, d - b) / passo))
        out += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
    return out


# ----------------------------------------------------------------------------------------------- targa
_TG = {   # font della targa, 3x6 (I largo 1): lettere strette e alte come sulle targhe italiane
    "8": [".#.", "#.#", ".#.", "#.#", "#.#", ".#."],
    "B": ["##.", "#.#", "##.", "#.#", "#.#", "##."],
    "I": ["#", "#", "#", "#", "#", "#"],
    "T": ["###", ".#.", ".#.", ".#.", ".#.", ".#."],
    "A": [".#.", "#.#", "#.#", "###", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "#..", "###"],
    "Y": ["#.#", "#.#", ".#.", ".#.", ".#.", ".#."],
}


def targa_img(testo="8BIT ITALY", con_gruppi=False):
    """Targa italiana in pixel: bande blu ai lati (stelline gialle a sinistra, cerchio giallo a destra), centro
    bianco, scritta nera. Uno spazio nel testo = 2 px di stacco (8BIT ITALY si legge meglio)."""
    cols, spans = [], []
    for ch in testo:
        if ch == " ":
            cols += [None]
            continue
        g = _TG[ch]
        spans.append((len(cols), len(cols) + len(g[0])))
        cols += [[r[i] == "#" for r in g] for i in range(len(g[0]))] + [None]
    w_txt = len(cols) - 1
    W, H = w_txt + 4 + 4 + 2, 10
    im = np.zeros((H, W, 4), np.uint8)
    im[:, :] = (*TARGA_NERO, 255)                       # bordo
    im[1:H - 1, 1:W - 1] = (*TARGA_BIANCO, 255)
    im[1:H - 1, 1:4] = (*TARGA_BLU, 255)                # banda sinistra
    im[1:H - 1, W - 4:W - 1] = (*TARGA_BLU, 255)        # banda destra
    im[2, 2] = (*TARGA_GIALLO, 255)                     # stelle UE
    im[H - 3, 2] = (*TARGA_BIANCO, 255)                 # "I"
    im[2:4, W - 3] = (*TARGA_GIALLO, 255)               # cerchio dell'anno
    x = 5
    for c in cols:
        if c is not None:
            for yy, on in enumerate(c):
                if on:
                    im[2 + yy, x] = (*TARGA_NERO, 255)
        x += 1
    gruppo = np.arange(W, dtype=float)       # colonna -> centro del pezzo a cui appartiene (lettere intere)
    for a, b in spans:
        gruppo[5 + a:5 + b] = 5 + (a + b - 1) / 2
    return (im, gruppo) if con_gruppi else im


# ----------------------------------------------------------------------------------------------- render
BLOCCHI = {   # rampe scuro -> chiaro dei blocchi
    "cartone": _ramp("#6e4e26", "#a07a44", "#c8a064", "#e2c088", "#f4dcac"),
    "verde": _ramp("#003a1c", "#00602e", "#008c42", "#20aa58", "#58c47e"),
    "bianco": _ramp("#8a8c94", "#b4b6bc", "#d6d8dc", "#eeeff0", "#fbfbf8"),
    "rosso": _ramp("#5a0c14", "#8c1822", "#c42a36", "#de4a50", "#f07c78"),
}


def sprite(nome="panda", colore="giallo", s=56.0, yaw=30.0, elev=8.0, ombra=True, blocco=0.0, blocco_col="cartone", blocco_lato=None):
    """Disegna l'auto. Ritorna (rgba, (x, y) del punto a terra sotto il centro dell'auto).
    blocco > 0: disegna sotto l'auto anche un blocco a base quadrata alto `blocco` metri (stessa camera),
    colore `blocco_col`: cartone, verde, bianco, rosso (tricolore, Giulio 17/12)."""
    auto, decal = AUTO[nome]
    cam = Camera(s, yaw, elev)
    L = auto["L"]
    centro = np.array([L / 2, 0.0, 0.0])
    S = auto["sezioni"]

    polys = []   # (profondità, materiale, punti 3D, normale)
    for a, b in zip(S, S[1:]):
        ra, rb = _anello(a), _anello(b)
        for k in range(len(ra)):
            q = [ra[k], ra[(k + 1) % len(ra)], rb[(k + 1) % len(ra)], rb[k]]
            mat = "carro"
            xm = (a[0] + b[0]) / 2
            if k in (3, 4):
                if auto["parabrezza"][0] <= xm <= auto["parabrezza"][1]:
                    mat = "vetro"
                elif xm > auto["parabrezza"][1] and auto.get("tetto") == "nero":
                    mat = "tetto_nero"
            if k in (2, 5) and xm > auto["parabrezza"][0] and auto.get("montanti") == "nero":
                mat = "tetto_nero"
            if k == 8:
                mat = "nero"
            polys.append((mat, q, None))
    polys.append(("carro", _anello(S[0])[::-1], None))
    polys.append(("carro", _anello(S[-1]), None))

    # ruote: prima quelle del lato nascosto (si vedono sotto il paraurti), poi il resto
    d = _Decal(auto)
    decal(d)

    W0 = int(L * s * 1.25 + 60)
    oy = int(2.3 * s) + 30                      # terra dell'auto: sopra c'è l'auto, sotto l'eventuale blocco
    H0 = oy + int(blocco * s * 1.15) + int(1.6 * s) + 30
    ox = W0 // 2
    mat_buf = np.full((H0, W0), -1, np.int32)
    val_buf = np.zeros((H0, W0), np.float32)
    names = []

    def paint(mat, pts3, normale, valore=None, liscio=False, camera=None):
        P, z = (camera or cam).p(np.array(pts3), centro)
        P = P + (ox, oy)
        n = np.array(normale, float) if normale is not None else _normale(pts3)
        if n @ cam.v > 0.02 and normale is None:
            return
        v = valore if valore is not None else 0.30 + 0.70 * max(0.0, float(n @ LUCE))
        if mat == "vetro":   # vetri scuri come nelle foto, il riflesso lo fa la banda diagonale
            v = 0.18 + 0.30 * max(0.0, float(n @ LUCE))
        im = Image.new("L", (W0, H0), 0)
        ImageDraw.Draw(im).polygon([tuple(p) for p in np.round(P - 0.5).astype(int).tolist()], fill=255)
        m = np.asarray(im) > 0
        if mat not in names:
            names.append(mat)
        mat_buf[m] = names.index(mat) * 1000 + len(names_ids)
        names_ids.append(mat)
        if liscio:   # piccolo gradiente verticale (vernice lucida)
            yy = np.nonzero(m)[0]
            if len(yy):
                t = (yy - yy.min()) / max(1, yy.max() - yy.min())
                val_buf[m] = v + 0.10 - 0.20 * t
                return
        val_buf[m] = v

    names_ids = []
    if blocco > 0:   # parallelepipedo: solo le facce verso la camera
        lato = blocco_lato or (L + 0.7)          # lato fisso: tutti i blocchi uguali (Giulio 17/12)
        bx0, bx1 = L / 2 - lato / 2, L / 2 + lato / 2
        bw = (bx1 - bx0) / 2                     # base quadrata (Giulio 17/12: cubi, non rettangoli)
        c = [(bx0, -bw, 0), (bx1, -bw, 0), (bx1, bw, 0), (bx0, bw, 0)]
        b_ = [(x, y, -blocco) for x, y, _ in c]
        for f in ([c[0], c[1], c[2], c[3]], [c[0], c[3], b_[3], b_[0]], [c[3], c[2], b_[2], b_[3]],
                  [c[1], c[0], b_[0], b_[1]], [c[2], c[1], b_[1], b_[2]]):
            n = _normale(f)
            if n @ cam.v < 0:   # il blocco senza fuga verso il basso (spigoli verticali dritti, come una colonna)
                paint("blocco", f, n, camera=Camera(s, yaw, elev, dist=1e4))
    tr = auto["carreggiata"]
    for x0, r in auto["ruote"]:
        _ruota(paint, x0, r, -tr, auto)
    order = sorted(polys, key=lambda t: -float(np.mean(cam.p(np.array(t[1]), centro)[1])))
    for mat, q, nrm in order:
        paint(mat, q, nrm, liscio=(mat == "carro"))
    for mat, pts, n in d.items:
        nn = np.array(n, float)
        paint(mat, pts, n, valore=0.30 + 0.70 * max(0.0, float(nn @ LUCE)))
    for x0, r in auto["ruote"]:
        _ruota(paint, x0, r, tr + 0.08, auto)
    if auto.get("specchio"):   # specchietto alla base del montante A
        xs = auto["xa"] + 0.24
        zc = d.prof(xs)[2]
        y0 = d._hw(xs, zc + 0.02)
        m = "carro" if auto["specchio"] == "tinta" else "tetto_nero"
        paint(m, [(xs, y0, zc - 0.01), (xs + 0.16, y0, zc - 0.01), (xs + 0.16, y0 + 0.18, zc + 0.04),
                  (xs + 0.02, y0 + 0.18, zc + 0.11), (xs, y0, zc + 0.12)], (0, 1, 0))
        paint(m, [(xs - 0.02, y0, zc - 0.01), (xs - 0.02, y0 + 0.18, zc + 0.03), (xs - 0.02, y0 + 0.18, zc + 0.11),
                  (xs - 0.02, y0, zc + 0.12)], (-1, 0, 0))

    # colori
    rampe = dict(MAT)
    rampe["carro"] = VERNICI[colore]
    rampe["blocco"] = BLOCCHI[blocco_col]
    H, W = mat_buf.shape
    rgb = np.zeros((H, W, 3), np.uint8)
    by = BAYER[np.arange(H)[:, None] % 4, np.arange(W)[None, :] % 4]
    ids = mat_buf.copy()
    for mi, mname in enumerate(names):
        m = (ids >= 0) & (ids // 1000 == mi)
        if not m.any():
            continue
        R = rampe[mname]
        t = np.clip(val_buf, 0, 1) * (len(R) - 1) + (by - 0.5) * 0.7
        k = np.clip(np.floor(t + 0.5), 0, len(R) - 1).astype(int)
        lut = np.array(R, np.uint8)
        rgb[m] = lut[k[m]]
        if mname == "vetro":   # riflesso diagonale sui vetri
            yy, xx = np.nonzero(m)
            band = ((xx - yy * 0.9) % 34) < 5
            rgb[yy[band], xx[band]] = lut[min(len(R) - 1, 4)]

    # linee morbide tra pezzi di materiale diverso (un tono più scuro)
    mat_only = np.where(ids >= 0, ids // 1000, -1)
    edge = np.zeros_like(mat_only, bool)
    edge[1:, :] |= (mat_only[1:, :] != mat_only[:-1, :]) & (mat_only[:-1, :] >= 0) & (mat_only[1:, :] >= 0)
    edge[:, 1:] |= (mat_only[:, 1:] != mat_only[:, :-1]) & (mat_only[:, :-1] >= 0) & (mat_only[:, 1:] >= 0)
    rgb[edge] = (rgb[edge].astype(int) * 0.72).astype(np.uint8)

    # linee delle porte
    for pts in d.linee:
        P, _ = cam.p(np.array(pts), centro)
        P = np.round(P + (ox, oy) - 0.5).astype(int)
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            for (x, y) in _bres(x0, y0, x1, y1):
                if 0 <= y < H and 0 <= x < W and mat_only[y, x] >= 0:
                    rgb[y, x] = (rgb[y, x].astype(int) * 0.80).astype(np.uint8)

    alpha = (mat_only >= 0)

    # binari sul tetto (barre nere con due piedini)
    if auto.get("binari"):
        x0, x1 = auto["xb"] + 0.20, auto["xc"] + 0.05
        yb = auto["sezioni"][3][8] * 0.85
        zt = auto["H"] + 0.06
        rr = MAT["plastica"] if auto["binari"] == "nero" else MAT["cromo"]
        for yy_ in (yb, -yb):
            pts = [(x0, yy_, zt - 0.04), (x0 + 0.1, yy_, zt), (x1 - 0.1, yy_, zt), (x1, yy_, zt - 0.04)]
            P, _ = cam.p(np.array(pts), centro)
            P = np.round(P + (ox, oy) - 0.5).astype(int)
            for (a0, b0), (a1, b1) in zip(P, P[1:]):
                for (x, y) in _bres(a0, b0, a1, b1):
                    for dy in (0, 1):
                        if 0 <= y + dy < H and 0 <= x < W:
                            rgb[y + dy, x] = rr[3 if dy == 0 else 1]
                            alpha[y + dy, x] = True

    # targa (frontale): incollata in piano, con la stessa inclinazione del muso
    if d.targa_pos:
        ty, tz = d.targa_pos
        T, gruppo = targa_img(con_gruppi=True)
        P, _ = cam.p(np.array([(-0.01, ty, tz), (-0.01, ty - 0.3, tz)]), centro)   # direzione orizzontale del muso
        P = P + (ox, oy)
        slope = (P[1, 1] - P[0, 1]) / (P[1, 0] - P[0, 0])
        cx, cy = int(round(P[0, 0])), int(round(P[0, 1]))
        th, tw = T.shape[:2]
        for xx in range(tw):
            dy = int(round(slope * (gruppo[xx] - tw / 2)))   # ogni lettera scende intera
            for yy in range(th):
                X, Y = cx - tw // 2 + xx, cy - th // 2 + yy + dy
                if 0 <= X < W and 0 <= Y < H:
                    rgb[Y, X] = T[yy, xx, :3]
                    alpha[Y, X] = True

    # contorno scuro attorno alla sagoma
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = rgb
    out[..., 3] = alpha * 255
    a = alpha
    ring = np.zeros_like(a)
    ring[1:, :] |= a[:-1, :]
    ring[:-1, :] |= a[1:, :]
    ring[:, 1:] |= a[:, :-1]
    ring[:, :-1] |= a[:, 1:]
    ring &= ~a
    out[ring] = (*INK, 255)

    # punto a terra
    g, _ = cam.p(np.array([(L / 2, 0.0, 0.0)]), centro)
    foot = (int(round(g[0, 0] + ox)), int(round(g[0, 1] + oy)))
    if ombra:
        libero = (out[..., 3] == 0)
        if blocco > 0 and "blocco" in names:
            libero |= (mat_only == names.index("blocco"))
        out = _ombra(out, cam, centro, auto, ox, oy, libero)
    ys, xs = np.nonzero(out[..., 3])
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return out[y0:y1, x0:x1], (foot[0] - x0, foot[1] - y0)


def _ombra(out, cam, centro, auto, ox, oy, libero):
    """Ombra a pixel sotto l'auto (dither 50%), dietro a tutto."""
    L, w = auto["L"], auto["W"] + 0.04
    pts = [(-0.05, -w, 0), (L + 0.05, -w, 0), (L + 0.05, w + 0.12, 0), (-0.05, w + 0.12, 0)]
    P, _ = cam.p(np.array(pts), centro)
    im = Image.new("L", out.shape[1::-1], 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in (P + (ox, oy)).tolist()], fill=255)
    m = (np.asarray(im) > 0) & libero
    H, W = m.shape
    chk = ((np.arange(H)[:, None] + np.arange(W)[None, :]) % 2) == 0
    sotto = out[..., :3].astype(int)
    scuro = np.where(out[..., 3:4] > 0, sotto * 0.55, (40, 30, 34)).astype(np.uint8)
    out[m & chk, :3] = scuro[m & chk]
    out[m & chk, 3] = 255
    return out


def _anello(s):
    x, zb, zl, zc, zt, wb, wl, wc, wt = s
    crown = 0.025
    pts = [(x, wb * 0.94, zb), (x, wl, zl), (x, wc, zc), (x, wt, zt), (x, 0.0, zt + crown),
           (x, -wt, zt), (x, -wc, zc), (x, -wl, zl), (x, -wb * 0.94, zb)]
    return pts


def _normale(pts):
    P = np.array(pts, float)
    n = np.zeros(3)
    for i in range(len(P)):   # Newell
        a, b = P[i], P[(i + 1) % len(P)]
        n += np.array([(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])])
    nn = np.linalg.norm(n)
    return n / nn if nn else np.array([0, 0, 1.0])


def _ruota(paint, x0, r, y, auto=None):
    """Gomma + cerchio nel piano del fianco a y. Stili: 'lega' (argento a razze), 'scuro' (bicolore: razze lucide
    su fondo scuro, come i cerchi diamantati), 'coperchio' (disco piatto con 4 grandi aperture, Grande Panda)."""
    stile = (auto or {}).get("cerchio", "lega")
    n_r = (auto or {}).get("raggi", 5)
    circ = lambda rr, n=28: [(x0 + rr * math.cos(2 * math.pi * i / n), y, r + rr * math.sin(2 * math.pi * i / n))
                             for i in range(n)]
    paint("gomma", circ(r), (0, 1, 0), valore=0.45)
    rim = 0.70
    if stile == "coperchio":
        paint("cerchio", circ(r * rim), (0, 1, 0), valore=0.62)
        for k in range(4):
            a = math.pi / 2 * k + math.pi / 4
            c = (x0 + r * 0.40 * math.cos(a), r + r * 0.40 * math.sin(a))
            paint("gomma", [(c[0] + r * 0.17 * math.cos(2 * math.pi * i / 10), y, c[1] + r * 0.17 * math.sin(2 * math.pi * i / 10))
                            for i in range(10)], (0, 1, 0), valore=0.25)
        paint("cerchio", circ(r * 0.14, 12), (0, 1, 0), valore=0.95)
        return
    fondo = 0.55 if stile == "lega" else 0.15
    paint("cerchio", circ(r * rim), (0, 1, 0), valore=fondo)
    paint("gomma", circ(r * (rim - 0.10)), (0, 1, 0), valore=0.2)
    w = 0.30 / max(1, n_r / 5)
    for k in range(n_r):
        a = 2 * math.pi * k / n_r + 0.3
        pts = [(x0 + r * 0.12 * math.cos(a + s_), y, r + r * 0.12 * math.sin(a + s_)) for s_ in (-0.7, 0.7)]
        pts += [(x0 + r * (rim - 0.04) * math.cos(a + s_), y, r + r * (rim - 0.04) * math.sin(a + s_)) for s_ in (w / 2, -w / 2)]
        paint("cerchio", [pts[0], pts[1], pts[2], pts[3]], (0, 1, 0), valore=0.80 if stile == "lega" else 0.70)
    paint("cerchio", circ(r * 0.15, 12), (0, 1, 0), valore=0.95 if stile == "lega" else 0.35)


def _bres(x0, y0, x1, y1):
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


# ----------------------------------------------------------------------------------------------- foglio
def _blocco(img, cx, top, w, h, d):
    """Parallelepipedo di prova (come nel video): faccia davanti chiara, lato in ombra, top."""
    dr = ImageDraw.Draw(img)
    top_c, front_c, side_c = (236, 206, 150), (214, 178, 118), (160, 126, 80)
    x0, x1 = cx - w // 2, cx + w // 2
    dr.polygon([(x0, top), (x1, top), (x1 + d, top - d // 2), (x0 + d, top - d // 2)], fill=top_c, outline=INK)
    dr.polygon([(x1, top), (x1 + d, top - d // 2), (x1 + d, top + h - d // 2), (x1, top + h)], fill=side_c, outline=INK)
    dr.rectangle([x0, top, x1, top + h], fill=front_c, outline=INK)


def _allunga(im, h):
    out = Image.new("RGB", (im.width, h), (24, 30, 46))
    out.paste(im, (0, 0))
    return out


COLORI = ("rosso", "giallo", "blu", "bianco", "verde")


def colori_casuali(seme=2026):
    """Un colore per auto, a caso ma ripetibile (seme fisso): ogni colore due volte, mai uguale alla vicina."""
    import random
    rnd = random.Random(seme)
    while True:
        c = list(COLORI) * 2
        rnd.shuffle(c)
        if all(a != b for a, b in zip(c, c[1:])):
            col = {k: c[i] for i, (_, k, _, _) in enumerate(CLASSIFICA)}
            col["yaris"], col["c3"] = col["c3"], col["yaris"]   # scambio voluto da Giulio (17/12): Yaris sul blocco verde
            return col


def etichetta(a, gap=2):
    """Nome sopra l'auto (livello grafico): MARCA sopra, MODELLO sotto, centrati, font ARCADE (Giulio, 17/12)."""
    from engine.gfx import arcade_font as AF
    marca, modello = AF.render(a["marca"], "cream"), AF.render(a["modello"], "cream")
    W = max(marca.width, modello.width)
    im = Image.new("RGBA", (W, marca.height + gap + modello.height), (0, 0, 0, 0))
    im.paste(marca, ((W - marca.width) // 2, 0), marca)
    im.paste(modello, ((W - modello.width) // 2, marca.height + gap), modello)
    return im


def foglio(path=None):
    """Foglio unico: le 10 auto (nativo x2) con marca e modello sopra (font ARCADE, centrati, non coprono l'auto)."""
    from engine.gfx import arcade_font as AF
    os.makedirs(OUT, exist_ok=True)
    col = colori_casuali()
    CW, CH, K = 300, 220, 2
    sheet = Image.new("RGB", (CW * 2 * K, CH * 5 * K + 60), (24, 30, 46))
    for i, (pos, key, a, _) in enumerate(sorted(CLASSIFICA, key=lambda t: -t[0])):
        cx, cy = (i % 2) * CW, (i // 2) * CH
        cell = Image.new("RGB", (CW, CH), (0, 0, 0))
        g = np.zeros((CH, CW, 3), np.uint8)
        for y in range(CH):
            t = y / (CH - 1)
            g[y] = (np.array([52, 112, 192]) * (1 - t) + np.array([156, 204, 236]) * t).astype(np.uint8)
        g[CH - 40:] = (214, 216, 222)
        cell = Image.fromarray(g)
        spr, foot = sprite(key, col[key])
        sp = Image.fromarray(spr)
        x0 = (CW - spr.shape[1]) // 2
        y0 = CH - 20 - spr.shape[0] + (spr.shape[0] - foot[1]) - 6
        cell.paste(sp, (x0, y0), sp)
        et = etichetta(a)
        cell.paste(et, ((CW - et.width) // 2, max(2, y0 - et.height - 2)), et)
        sheet.paste(cell.resize((CW * K, CH * K), Image.NEAREST), (cx * K, cy * K))
    from engine.gfx import font as F
    m = F.render_mask("TOP 10 AUTO 2026 - SPRITE 3/4 - APPROVATE 17/12 - COLORI A CASO (SEME 2026)", "sans", 2)[0]
    sheet.paste(Image.new("RGB", (m.shape[1], m.shape[0]), (236, 244, 248)), (20, CH * 5 * K + 20),
                Image.fromarray((m * 255).astype(np.uint8)))
    p = path or os.path.join(OUT, "02_dieci_auto.png")
    sheet.save(p)
    return p


if __name__ == "__main__":
    print(foglio())
