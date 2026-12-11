"""Foglio di prova della mappa per "Made in Italy" (PROVA, da far vedere a Giulio).

Due pannelli a risoluzione nativa 360x640 (ingranditi 2x nel foglio):
  A) l'Italia "dal satellite" disegnata in codice: rilievo e fondali (Terrain Tiles su AWS, dati SRTM/ETOPO di
     pubblico dominio) -> colori per quota + ombreggiatura da nord-ovest -> palette fissa + dithering Bayer;
  B) la stessa mappa divisa nelle 20 regioni (confini ISTAT 2026, CC BY, via openpolis/geojson-italy), confini crema
     da 1 px e numero d'ordine del video.

Uso: python3 -m tools.italia_mappa_sheet  ->  output/made_in_italy/mappa_sheet.png
"""
from __future__ import annotations

import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw

from engine.gfx import font

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO = os.path.join(ROOT, "assets", "geo", "italia")
Z, TX0, TY0 = 7, 65, 43           # mosaico di tile terrarium z7, x 65-71, y 43-51
NW, NH = 360, 640                 # griglia nativa verticale

# ordine del video (nord -> sud) e marchio, con il nome ISTAT della regione
ORDINE = [
    ("Valle d'Aosta/Vallée d'Aoste", "Valle d'Aosta", "Grivel"),
    ("Piemonte", "Piemonte", "Ferrero"),
    ("Lombardia", "Lombardia", "Armani"),
    ("Trentino-Alto Adige/Südtirol", "Trentino-Alto Adige", "Loacker"),
    ("Veneto", "Veneto", "Benetton"),
    ("Friuli-Venezia Giulia", "Friuli-Venezia Giulia", "illy"),
    ("Liguria", "Liguria", "Costa"),
    ("Emilia-Romagna", "Emilia-Romagna", "Ferrari"),
    ("Toscana", "Toscana", "Gucci"),
    ("Umbria", "Umbria", "Perugina"),
    ("Marche", "Marche", "Tod's"),
    ("Lazio", "Lazio", "Eni"),
    ("Abruzzo", "Abruzzo", "De Cecco"),
    ("Molise", "Molise", "La Molisana"),
    ("Campania", "Campania", "MSC"),
    ("Puglia", "Puglia", "Natuzzi"),
    ("Basilicata", "Basilicata", "Amaro Lucano"),
    ("Calabria", "Calabria", "Amaro del Capo"),
    ("Sicilia", "Sicilia", "Averna"),
    ("Sardegna", "Sardegna", "Ichnusa"),
]

# palette fissa "estate mediterranea" della mappa
MARE = [(-4000, (18, 58, 120)), (-1500, (22, 84, 150)), (-400, (30, 112, 176)), (-120, (40, 146, 196)),
        (-30, (62, 182, 206)), (0, (110, 214, 214))]
TERRA = [(0, (118, 160, 64)), (120, (138, 164, 66)), (450, (150, 150, 70)), (900, (96, 128, 58)),
         (1500, (72, 104, 52)), (2000, (130, 112, 84)), (2500, (156, 146, 134)), (2900, (238, 236, 230))]
CREMA = (250, 236, 206)


def _ramp(v, stops):
    xs = np.array([s[0] for s in stops], np.float32)
    cs = np.array([s[1] for s in stops], np.float32)
    out = np.zeros(v.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(v, xs, cs[:, c])
    return out


def merc(lon, lat):
    """lon/lat -> pixel del mosaico z7."""
    x = (lon + 180) / 360 * 2 ** Z
    r = math.radians(lat)
    y = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** Z
    return (x - TX0) * 256, (y - TY0) * 256


def elevazione():
    a = np.asarray(Image.open(os.path.join(GEO, "rilievo_z7_65-71_43-51.png"))).astype(np.float32)
    return a - 11000


def vista_intera():
    """Rettangolo 9:16 del mosaico: l'Italia larga quanto il fotogramma (margine 6 px), centrata a y 304
    (a metà tra le due safe area)."""
    xa, _ = merc(6.55, 42)
    xb, _ = merc(18.6, 42)
    ppn = (xb - xa) / (NW - 12)
    _, top = merc(12, 47.1)
    _, bot = merc(12, 36.6)
    x0 = xa - 6 * ppn
    y0 = (top + bot) / 2 - 304 * ppn
    return x0, y0, ppn


def colori_satellite(E, terra_ovunque=False):
    gy, gx = np.gradient(E)
    # luce da nord-ovest, in alto a sinistra
    shade = np.clip(1.0 + (-gx * 0.7 - gy * 0.7) * 0.012, 0.55, 1.35)
    land = (E > 0) | terra_ovunque
    col = np.where(land[..., None], _ramp(E, TERRA), _ramp(E, MARE))
    # a sud la pianura diventa più ocra (estate secca)
    H = E.shape[0]
    sud = np.clip((np.arange(H)[:, None] / H - 0.45) / 0.4, 0, 1)
    ocra = np.array((196, 164, 88), np.float32)
    w = (sud * np.clip(1 - E / 700, 0, 1) * 0.55)[..., None] * land[..., None]
    col = col * (1 - w) + ocra * w
    col = np.where(land[..., None], col * shade[..., None], col)
    return np.clip(col, 0, 255), land


BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16 - 0.5


def pixel_art(rgb, ncol=56):
    """Palette fissa (median cut) + dithering ordinato fisso sullo schermo."""
    h, w, _ = rgb.shape
    img = Image.fromarray(rgb.astype(np.uint8))
    pal = img.quantize(ncol, method=Image.Quantize.MEDIANCUT).getpalette()[: ncol * 3]
    P = np.array(pal, np.float32).reshape(-1, 3)
    d = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None] * 14
    x = rgb + d
    idx = ((x[:, :, None, :] - P[None, None]) ** 2).sum(-1).argmin(-1)
    return P[idx].astype(np.uint8)


def ricampiona(img, x0, y0, ppn):
    """Ritaglia il mosaico e lo porta alla griglia nativa (media per area)."""
    box = (x0, y0, x0 + NW * ppn, y0 + NH * ppn)
    if img.ndim == 2:
        im = Image.fromarray(img.astype(np.float32), "F")
        return np.asarray(im.resize((NW, NH), Image.BOX, box=box))
    ch = [np.asarray(Image.fromarray(img[..., c].astype(np.float32), "F").resize((NW, NH), Image.BOX, box=box))
          for c in range(3)]
    return np.stack(ch, -1)


_GJ = None


def regioni_raster(x0, y0, ppn, w=NW, h=NH, ss=4):
    global _GJ
    if _GJ is None:
        _GJ = json.load(open(os.path.join(GEO, "regioni_istat_2026.geojson")))
    gj = _GJ
    ids = Image.new("I", (w * ss, h * ss), 0)       # ss x per bordi più precisi, poi si riduce
    dr = ImageDraw.Draw(ids)
    nomi = [o[0] for o in ORDINE]
    for f in gj["features"]:
        n = f["properties"]["reg_name"]
        k = nomi.index(n) + 1
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            for ri, ring in enumerate(poly):
                pts = []
                for lon, lat in ring:
                    mx, my = merc(lon, lat)
                    pts.append(((mx - x0) / ppn * ss, (my - y0) / ppn * ss))
                if len(pts) > 2:
                    dr.polygon(pts, fill=k if ri == 0 else 0)
    a = np.asarray(ids, np.int32).reshape(h, ss, w, ss)
    # moda semplice: valore del sotto-pixel centrale
    return a[:, ss // 2, :, ss // 2]


def centroidi(R):
    out = {}
    for k in range(1, 21):
        ys, xs = np.nonzero(R == k)
        if len(xs):
            out[k] = (int(xs.mean()), int(ys.mean()))
    return out


def bordi(R):
    b = np.zeros(R.shape, bool)
    b[:, 1:] |= R[:, 1:] != R[:, :-1]
    b[1:, :] |= R[1:, :] != R[:-1, :]
    return b & ((R > 0) | np.roll(R > 0, 1, 0) | np.roll(R > 0, 1, 1))


def testo(img, x, y, s, col=(236, 244, 248), scale=1, center=False):
    m = font.render_mask(s, "sans", scale)[0]
    h, w = m.shape
    if center:
        x -= w // 2
        y -= h // 2
    H, W, _ = img.shape
    for dy, dx, c in ((1, 1, (8, 14, 26)), (0, 0, col)):
        ys, xs = np.nonzero(m)
        yy, xx = ys + y + dy, xs + x + dx
        ok = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
        img[yy[ok], xx[ok]] = c


TINTE = [(232, 92, 72), (244, 170, 60), (110, 200, 224), (240, 210, 90), (200, 110, 160), (120, 200, 120),
         (90, 150, 230), (250, 140, 110), (180, 220, 90), (230, 120, 200)]


def main(path=os.path.join(ROOT, "output", "made_in_italy", "mappa_sheet.png")):
    E = elevazione()
    col, _ = colori_satellite(E)
    x0, y0, ppn = vista_intera()
    R = regioni_raster(x0, y0, ppn)
    rgb = ricampiona(col, x0, y0, ppn)
    # dentro i confini ISTAT è sempre terra, anche sotto quota 0 (laguna, delta del Po, bonifiche):
    # la costa italiana segue i confini delle regioni
    col_terra, _ = colori_satellite(np.maximum(E, 3), terra_ovunque=True)
    rgb_terra = ricampiona(col_terra, x0, y0, ppn)
    rgb[R > 0] = rgb_terra[R > 0]
    terra = (ricampiona(E, x0, y0, ppn) > 0) | (R > 0)
    estero = terra & (R == 0)
    grigio = rgb.mean(-1, keepdims=True)
    rgb[estero] = (rgb * 0.45 + grigio * 0.55)[estero] * 0.62 + np.array((20, 30, 40), np.float32) * 0.38
    A = pixel_art(rgb)
    B = A.astype(np.float32).copy()
    for k in range(1, 21):
        t = np.array(TINTE[(k - 1) % len(TINTE)], np.float32)
        m = R == k
        B[m] = B[m] * 0.45 + t * 0.55
    B = B.astype(np.uint8)
    B[bordi(R)] = CREMA
    A_b = A.copy()
    A_b[bordi(R)] = CREMA
    for k, (cx, cy) in centroidi(R).items():
        testo(B, cx, cy, str(k), center=True)

    k2 = 2
    pa = np.kron(A, np.ones((k2, k2, 1), np.uint8))
    pb = np.kron(B, np.ones((k2, k2, 1), np.uint8))
    gap, top, leg = 24, 56, 440
    Wt = pa.shape[1] * 2 + gap * 3 + leg
    Ht = pa.shape[0] + top + gap
    sheet = np.full((Ht, Wt, 3), (16, 26, 46), np.uint8)
    sheet[top:top + pa.shape[0], gap:gap + pa.shape[1]] = pa
    xb = gap * 2 + pa.shape[1]
    sheet[top:top + pb.shape[0], xb:xb + pb.shape[1]] = pb
    testo(sheet, gap, 14, "A  ITALIA DAL SATELLITE (IN CODICE)", scale=2)
    testo(sheet, xb, 14, "B  LE 20 REGIONI", scale=2)
    xl = xb + pb.shape[1] + gap
    testo(sheet, xl, top, "ORDINE DEL VIDEO", (244, 170, 60), scale=2)
    for i, (_, nome, marca) in enumerate(ORDINE):
        y = top + 34 + i * 30
        t = TINTE[i % len(TINTE)]
        sheet[y:y + 14, xl:xl + 14] = t
        testo(sheet, xl + 22, y, f"{i + 1}. {nome}", scale=2)
        testo(sheet, xl + 250, y, marca, (244, 170, 60), scale=2)
    testo(sheet, xl, Ht - 60, "NATIVO 360X640, QUI 2X", (160, 180, 200), scale=1)
    testo(sheet, xl, Ht - 44, "RILIEVO: SRTM/ETOPO (PUBBLICO DOMINIO)", (160, 180, 200), scale=1)
    testo(sheet, xl, Ht - 30, "CONFINI: ISTAT 2026 (CC BY)", (160, 180, 200), scale=1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(sheet).save(path)
    Image.fromarray(np.kron(A_b, np.ones((3, 3, 1), np.uint8))).save(path.replace(".png", "_A_1080.png"))
    print(path)
    return path


if __name__ == "__main__":
    main()
