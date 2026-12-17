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
}
TARGA_BLU = _hx("#1c4ab0")
TARGA_BIANCO = _hx("#f4f6f8")
TARGA_NERO = _hx("#14161c")
TARGA_GIALLO = _hx("#f4d23c")

# luce da alto-sinistra (il muso sta a sinistra): viene dal davanti, dall'alto e un po' dal fianco visibile
LUCE = np.array([-0.62, 0.32, 0.72])
LUCE = LUCE / np.linalg.norm(LUCE)

# ----------------------------------------------------------------------------------------------- modelli
# Sezione: (x, zb fondo, zl spigolo basso, zc cintura, zt tetto, wb, wl, wc, wt)  metri; x dal muso (0) alla coda,
# w = mezza larghezza. Tra due sezioni: facce piane.
# Decalcomanie sul fianco: poligoni in (x, z); sul frontale: poligoni in (y, z) (y = 0 al centro, + verso il fianco
# visibile).

PANDA = {
    "nome": "Fiat Panda",
    "L": 3.65,
    "sezioni": [
        # x     zb    zl    zc    zt    wb    wl    wc    wt
        (0.00, 0.26, 0.36, 0.84, 0.88, 0.72, 0.76, 0.74, 0.66),
        (0.10, 0.22, 0.34, 0.90, 0.94, 0.79, 0.81, 0.79, 0.72),
        (0.78, 0.22, 0.34, 0.96, 0.99, 0.81, 0.82, 0.80, 0.74),
        (1.50, 0.22, 0.34, 0.98, 1.54, 0.81, 0.82, 0.79, 0.62),
        (3.30, 0.22, 0.34, 0.99, 1.55, 0.81, 0.82, 0.79, 0.62),
        (3.52, 0.24, 0.36, 0.98, 1.50, 0.79, 0.81, 0.77, 0.60),
        (3.65, 0.30, 0.40, 0.94, 1.40, 0.74, 0.77, 0.73, 0.56),
    ],
    "parabrezza": (0.78, 1.50),
    "ruote": [(0.70, 0.30), (3.00, 0.30)],     # (x asse, raggio)
    "carreggiata": 0.70,
    "binari": (1.70, 3.35, 0.52),              # barre sul tetto: da x, a x, y
    "specchio": 1.02,
}


def _panda_decal(d):
    """Dettagli della Panda (terza serie, 2011, "Pandina" aggiornata 2024): forme "squircle", plastiche nere."""
    sq = _squircle
    # --- fianco
    d.lato("plastica", [(0.05, 0.20), (3.62, 0.20), (3.62, 0.44), (3.05, 0.44), (2.94, 0.40), (0.86, 0.40),
                        (0.75, 0.44), (0.05, 0.44)])                    # fascia bassa nera
    d.lato("plastica", sq(1.05, 0.58, 3.20, 0.66, 0.04))                 # modanatura di protezione sulle porte
    d.lato("vetro", [(1.06, 1.01), (1.52, 1.46), (2.12, 1.46), (2.12, 1.01)])     # finestrino anteriore
    d.lato("plastica", [(2.12, 1.01), (2.12, 1.47), (2.22, 1.47), (2.22, 1.01)])  # montante centrale nero
    d.lato("vetro", [(2.22, 1.01), (2.22, 1.46), (2.88, 1.46), (2.88, 1.01)])     # finestrino posteriore
    d.lato("vetro", sq(3.00, 1.06, 3.40, 1.44, 0.07))                    # terzo finestrino (montante in tinta)
    d.linea([(1.04, 0.46), (1.04, 0.99), (1.20, 1.18)])                  # porta anteriore
    d.linea([(2.17, 0.46), (2.17, 0.99)])
    d.linea([(2.92, 0.46), (2.92, 0.99), (2.98, 1.06)])                  # porta posteriore
    d.lato("plastica", sq(1.78, 0.86, 1.92, 0.89, 0.01))                  # maniglie
    d.lato("plastica", sq(2.70, 0.86, 2.84, 0.89, 0.01))
    # passaruota squadrati (allargati in plastica nera)
    for x0, r in PANDA["ruote"]:
        d.arco("plastica", x0, r + 0.05, r + 0.11, 0.30)
    # --- frontale
    for s in (1, -1):
        d.fronte("faro", sq(s * 0.36, 0.69, s * 0.73, 0.87, 0.06))       # fari "squircle" agli angoli
        d.fronte("cromo", sq(s * 0.42, 0.73, s * 0.52, 0.82, 0.03))
        d.fronte("fendi", sq(s * 0.52, 0.42, s * 0.62, 0.48, 0.02))      # fendinebbia nel paraurti
    d.fronte("plastica", sq(-0.30, 0.73, 0.30, 0.81, 0.03))              # griglia stretta tra i fari
    d.fronte("cromo", [(-0.27, 0.765), (0.27, 0.765), (0.27, 0.78), (-0.27, 0.78)])
    d.fronte("plastica", [(-0.74, 0.26), (0.74, 0.26), (0.74, 0.52), (0.46, 0.52), (0.40, 0.58),
                          (-0.40, 0.58), (-0.46, 0.52), (-0.74, 0.52)])  # paraurti basso nero
    d.fronte("nero", sq(-0.38, 0.30, 0.38, 0.40, 0.03))                  # presa d'aria bassa
    d.targa(0.0, 0.47)                                                  # centro della targa (y, z)


AUTO = {"panda": (PANDA, _panda_decal)}


def _squircle(x0, z0, x1, z1, r, n=4):
    """Rettangolo con angoli arrotondati (lista di punti)."""
    if x0 > x1:
        x0, x1 = x1, x0
    r = min(r, (x1 - x0) / 2, (z1 - z0) / 2)
    pts = []
    for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


# ----------------------------------------------------------------------------------------------- proiezione
class Camera:
    def __init__(self, s=62.0, yaw=38.0, elev=11.0, dist=9.0):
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
def sprite(nome="panda", colore="giallo", s=62.0, yaw=38.0, elev=11.0, ombra=True, blocco=0.0):
    """Disegna l'auto. Ritorna (rgba, (x, y) del punto a terra sotto il centro dell'auto).
    blocco > 0: disegna sotto l'auto anche un parallelepipedo di prova alto `blocco` metri (stessa camera)."""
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
            if k in (3, 4) and auto["parabrezza"][0] <= (a[0] + b[0]) / 2 <= auto["parabrezza"][1]:
                mat = "vetro"
            if k == 8:
                mat = "nero"
            polys.append((mat, q, None))
    polys.append(("carro", _anello(S[0])[::-1], None))
    polys.append(("carro", _anello(S[-1]), None))

    # ruote: prima quelle del lato nascosto (si vedono sotto il paraurti), poi il resto
    d = _Decal(auto)
    decal(d)

    W0, H0 = int(L * s * 1.25 + 40), int((2.3 + blocco) * s + 40)
    ox, oy = W0 // 2, int(H0 * 0.72)
    mat_buf = np.full((H0, W0), -1, np.int32)
    val_buf = np.zeros((H0, W0), np.float32)
    names = []

    def paint(mat, pts3, normale, valore=None, liscio=False):
        P, z = cam.p(np.array(pts3), centro)
        P = P + (ox, oy)
        n = np.array(normale, float) if normale is not None else _normale(pts3)
        if n @ cam.v > 0.02 and normale is None:
            return
        v = valore if valore is not None else 0.30 + 0.70 * max(0.0, float(n @ LUCE))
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
        bx0, bx1, bw = -0.35, L + 0.35, 1.15
        c = [(bx0, -bw, 0), (bx1, -bw, 0), (bx1, bw, 0), (bx0, bw, 0)]
        b_ = [(x, y, -blocco) for x, y, _ in c]
        for f in ([c[0], c[1], c[2], c[3]], [c[0], c[3], b_[3], b_[0]], [c[3], c[2], b_[2], b_[3]],
                  [c[1], c[0], b_[0], b_[1]], [c[2], c[1], b_[1], b_[2]]):
            n = _normale(f)
            if n @ cam.v < 0:
                paint("blocco", f, n)
    tr = auto["carreggiata"]
    for x0, r in auto["ruote"]:
        _ruota(paint, x0, r, -tr)
    order = sorted(polys, key=lambda t: -float(np.mean(cam.p(np.array(t[1]), centro)[1])))
    for mat, q, nrm in order:
        paint(mat, q, nrm, liscio=(mat == "carro"))
    for mat, pts, n in d.items:
        nn = np.array(n, float)
        paint(mat, pts, n, valore=0.30 + 0.70 * max(0.0, float(nn @ LUCE)))
    for x0, r in auto["ruote"]:
        _ruota(paint, x0, r, tr + 0.08)
    if auto.get("specchio"):
        xs = auto["specchio"]
        y0 = d._hw(xs, 1.0)
        paint("plastica", [(xs, y0, 0.98), (xs + 0.16, y0, 0.98), (xs + 0.16, y0 + 0.17, 1.04), (xs + 0.02, y0 + 0.17, 1.10),
                           (xs, y0, 1.10)], (0, 1, 0))
        paint("plastica", [(xs - 0.02, y0, 0.98), (xs - 0.02, y0 + 0.17, 1.02), (xs - 0.02, y0 + 0.17, 1.10),
                           (xs - 0.02, y0, 1.10)], (-1, 0, 0))

    # colori
    rampe = dict(MAT)
    rampe["carro"] = VERNICI[colore]
    rampe["blocco"] = _ramp("#6e4e26", "#a07a44", "#c8a064", "#e2c088", "#f4dcac")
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
        x0, x1, yb = auto["binari"]
        zt = max(s_[4] for s_ in S) + 0.05
        for yy_ in (yb, -yb):
            pts = [(x0, yy_, zt - 0.04), (x0 + 0.1, yy_, zt), (x1 - 0.1, yy_, zt), (x1, yy_, zt - 0.04)]
            P, _ = cam.p(np.array(pts), centro)
            P = np.round(P + (ox, oy) - 0.5).astype(int)
            for (a0, b0), (a1, b1) in zip(P, P[1:]):
                for (x, y) in _bres(a0, b0, a1, b1):
                    for dy in (0, 1):
                        if 0 <= y + dy < H and 0 <= x < W:
                            rgb[y + dy, x] = MAT["plastica"][2 if dy == 0 else 1]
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
    L, w = auto["L"], 0.86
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


def _ruota(paint, x0, r, y):
    """Gomma, cerchio a 5 razze stilizzato, mozzo. Nel piano del fianco a y."""
    circ = lambda rr, n=28: [(x0 + rr * math.cos(2 * math.pi * i / n), y, r + rr * math.sin(2 * math.pi * i / n))
                             for i in range(n)]
    paint("gomma", circ(r), (0, 1, 0), valore=0.45)
    paint("cerchio", circ(r * 0.66), (0, 1, 0), valore=0.55)
    paint("gomma", circ(r * 0.56), (0, 1, 0), valore=0.2)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        w = 0.16
        pts = [(x0 + r * 0.12 * math.cos(a + s_), y, r + r * 0.12 * math.sin(a + s_)) for s_ in (-0.9, 0.9)]
        pts += [(x0 + r * 0.58 * math.cos(a + s_), y, r + r * 0.58 * math.sin(a + s_)) for s_ in (w, -w)]
        paint("cerchio", [pts[0], pts[1], pts[2], pts[3]], (0, 1, 0), valore=0.75)
    paint("cerchio", circ(r * 0.16, 12), (0, 1, 0), valore=0.95)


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


def foglio():
    os.makedirs(OUT, exist_ok=True)
    W, H = 1080, 1500
    sheet = Image.new("RGB", (W, H), (24, 30, 46))
    from engine.gfx import font as F

    def scritta(x, y, t, sc=3, col=(236, 244, 248)):
        m = F.render_mask(t, "sans", sc)[0]
        sheet.paste(Image.new("RGB", (m.shape[1], m.shape[0]), col), (x, y), Image.fromarray((m * 255).astype(np.uint8)))

    # 1) in scena: cielo, blocco e Panda gialla, nativo 360x400 -> x3
    sc = Image.new("RGB", (360, 300), (0, 0, 0))
    a = np.zeros((300, 360, 3), np.uint8)
    for y in range(300):
        t = y / 299
        a[y] = (np.array([46, 110, 196]) * (1 - t) + np.array([150, 200, 236]) * t).astype(np.uint8)
    a[230:] = (206, 210, 220)
    sc = Image.fromarray(a)
    spr, foot = sprite("panda", "giallo", blocco=3.0)
    sp = Image.fromarray(spr)
    sc.paste(sp, (180 - foot[0], 150 - foot[1]), sp)
    sheet.paste(sc.resize((1080, 900), Image.NEAREST), (0, 0))
    scritta(24, 24, "PANDA (PANDINA)  -  SPRITE 3/4  -  PROVA", 3)
    scritta(24, 870, "IN SCENA SUL BLOCCO, NATIVO X3", 2)

    # 2) colori, nativo x2 (due righe)
    sheet = _allunga(sheet, 1900)
    dr = ImageDraw.Draw(sheet)
    for i, col in enumerate(("rosso", "blu", "bianco", "verde")):
        spr, _ = sprite("panda", col, ombra=False)
        im = Image.fromarray(spr).resize((spr.shape[1] * 2, spr.shape[0] * 2), Image.NEAREST)
        sheet.paste(im, (40 + (i % 2) * 520, 930 + (i // 2) * 300), im)
    scritta(24, 1530, "ALTRI COLORI (X2)", 2)
    # 3) targa x8
    T = targa_img()
    ti = Image.fromarray(T).resize((T.shape[1] * 8, T.shape[0] * 8), Image.NEAREST)
    sheet.paste(ti, (24, 1600), ti)
    scritta(24 + ti.width + 24, 1630, "TARGA 8BITITALY (X8)", 2)
    p = os.path.join(OUT, "01_panda.png")
    sheet.save(p)
    return p


if __name__ == "__main__":
    print(foglio())
