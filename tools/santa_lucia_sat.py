"""Mappa dell'Italia "dal satellite" per il video Santa Lucia (la stessa del video Made in Italy).

Rilievo e fondali: Terrain Tiles (dati SRTM della NASA / ETOPO, pubblico dominio) in assets/geo/italia,
colori per quota + ombra da nord-ovest + palette fissa con dithering Bayer (fisso sullo schermo).
Confini delle regioni: ISTAT 2026 (CC BY). Funzioni pure della vista: si puo' zoomare fotogramma per fotogramma.

vista = (lon, lat, pixel per grado di longitudine diviso cos(lat))  -> stessa convenzione della vecchia mappa:
il punto (lon, lat) va a (W/2, 0,46 H).
"""
from __future__ import annotations

import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw

W, H = 360, 640
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO = os.path.join(ROOT, "assets", "geo", "italia")
Z, TX0, TY0 = 7, 65, 43
PAD = 900                              # margine (pixel del mosaico) per le viste larghe
PX_DEG = 256 * 2 ** Z / 360            # pixel del mosaico per grado di longitudine

MARE = [(-4000, (18, 58, 120)), (-1500, (22, 84, 150)), (-400, (30, 112, 176)), (-120, (40, 146, 196)),
        (-30, (62, 182, 206)), (0, (110, 214, 214))]
TERRA = [(0, (118, 160, 64)), (120, (138, 164, 66)), (450, (150, 150, 70)), (900, (96, 128, 58)),
         (1500, (72, 104, 52)), (2000, (130, 112, 84)), (2500, (156, 146, 134)), (2900, (238, 236, 230))]
CREMA = (250, 236, 206)
BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16 - 0.5
DITHER = np.tile(BAYER4, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None] * 14


def merc(lon, lat):
    x = (lon + 180) / 360 * 2 ** Z
    r = math.radians(lat)
    y = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** Z
    return (x - TX0) * 256 + PAD, (y - TY0) * 256 + PAD


def frame_of(view):
    """vista -> (x0, y0, ppn): angolo in alto a sinistra nel mosaico e pixel del mosaico per pixel nativo."""
    lon0, lat0, k = view
    ppn = PX_DEG / (k * math.cos(math.radians(lat0)))
    mx, my = merc(lon0, lat0)
    return mx - W / 2 * ppn, my - H * 0.46 * ppn, ppn


def proj(view, lon, lat):
    x0, y0, ppn = frame_of(view)
    mx, my = merc(lon, lat)
    return (mx - x0) / ppn, (my - y0) / ppn


def _ramp(v, stops):
    xs = np.array([s[0] for s in stops], np.float32)
    cs = np.array([s[1] for s in stops], np.float32)
    return np.stack([np.interp(v, xs, cs[:, c]) for c in range(3)], -1).astype(np.float32)


def _colors(E, land_everywhere=False):
    gy, gx = np.gradient(E)
    shade = np.clip(1.0 + (-gx * 0.7 - gy * 0.7) * 0.012, 0.55, 1.35)
    land = (E > 0) | land_everywhere
    col = np.where(land[..., None], _ramp(E, TERRA), _ramp(E, MARE))
    # Santa Lucia e' d'inverno: neve sulle cime piu' in basso (sopra 1600 m) e pianura meno gialla
    snow = np.clip((E - 1600) / 700, 0, 1)[..., None] * land[..., None]
    col = col * (1 - snow) + np.array((240, 242, 246), np.float32) * snow
    col = np.where(land[..., None], col * shade[..., None], col)
    return np.clip(col, 0, 255).astype(np.float32)


_D = {}


def _data():
    if not _D:
        E = np.asarray(Image.open(os.path.join(GEO, "rilievo_z7_65-71_43-51.png"))).astype(np.float32) - 11000
        E = np.pad(E, PAD, mode="constant", constant_values=-2500)   # fuori dal mosaico: mare aperto
        _D["E"] = E
        _D["col"] = _colors(E)
        _D["col_land"] = _colors(np.maximum(E, 3), land_everywhere=True)
        _D["gj"] = json.load(open(os.path.join(GEO, "regioni_istat_2026.geojson")))
        _D["names"] = [f["properties"]["reg_name"] for f in _D["gj"]["features"]]
    return _D


def _resample(img, x0, y0, ppn):
    box = (x0, y0, x0 + W * ppn, y0 + H * ppn)
    if img.ndim == 2:
        return np.asarray(Image.fromarray(img, "F").resize((W, H), Image.BOX, box=box))
    return np.stack([np.asarray(Image.fromarray(np.ascontiguousarray(img[..., c]), "F").resize((W, H), Image.BOX, box=box))
                     for c in range(3)], -1)


def regions(view, ss=3):
    """Raster delle regioni: 0 = non Italia, k = indice+1 nella lista REGIONI (ordine del geojson)."""
    d = _data()
    x0, y0, ppn = frame_of(view)
    ids = Image.new("I", (W * ss, H * ss), 0)
    dr = ImageDraw.Draw(ids)
    for k, f in enumerate(d["gj"]["features"]):
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            for ri, ring in enumerate(poly):
                pts = []
                for lon, lat in ring[::2] if len(ring) > 400 else ring:
                    mx, my = merc(lon, lat)
                    pts.append(((mx - x0) / ppn * ss, (my - y0) / ppn * ss))
                if len(pts) > 2:
                    dr.polygon(pts, fill=k + 1 if ri == 0 else 0)
    a = np.asarray(ids, np.int32).reshape(H, ss, W, ss)
    return a[:, ss // 2, :, ss // 2]


def region_index(name):
    names = _data()["names"]
    for i, n in enumerate(names):
        if n.startswith(name):
            return i + 1
    raise KeyError(name)


_PAL = []


def palette():
    if not _PAL:                         # palette fissa: calcolata una volta sull'Italia intera (niente sfarfallio)
        rgb = raw((12.4, 41.8, 30.0))[0]
        img = Image.fromarray(rgb.astype(np.uint8))
        pal = img.quantize(56, method=Image.Quantize.MEDIANCUT).getpalette()[: 56 * 3]
        P = np.array(pal, np.float32).reshape(-1, 3)
        extra = np.array([CREMA, (240, 242, 246), (255, 214, 90), (255, 190, 60)], np.float32)
        _PAL.append(np.concatenate([P, extra]))
    return _PAL[0]


def raw(view):
    d = _data()
    x0, y0, ppn = frame_of(view)
    R = regions(view)
    rgb = _resample(d["col"], x0, y0, ppn)
    land_rgb = _resample(d["col_land"], x0, y0, ppn)
    rgb[R > 0] = land_rgb[R > 0]
    land = (_resample(d["E"], x0, y0, ppn) > 0) | (R > 0)
    abroad = land & (R == 0)
    grey = rgb.mean(-1, keepdims=True)
    rgb[abroad] = (rgb * 0.45 + grey * 0.55)[abroad] * 0.62 + np.array((20, 30, 40), np.float32) * 0.38
    return rgb, R


def pixelize(rgb):
    P = palette()
    x = rgb + DITHER
    idx = ((x[:, :, None, :] - P[None, None]) ** 2).sum(-1).argmin(-1)
    return P[idx].astype(np.uint8)


def borders(R):
    b = np.zeros(R.shape, bool)
    b[:, 1:] |= R[:, 1:] != R[:, :-1]
    b[1:, :] |= R[1:, :] != R[:-1, :]
    return b & ((R > 0) | np.roll(R > 0, 1, 0) | np.roll(R > 0, 1, 1))


_CACHE = {}


def sat_map(view, lit=(), tint=(255, 200, 70), lit_amount=0.45, region_lines=True):
    """Fotogramma della mappa (360x640 uint8) e raster delle regioni. lit = regioni accese (tinta dorata)."""
    key = (round(view[0], 4), round(view[1], 4), round(view[2], 3))
    if key not in _CACHE:
        if len(_CACHE) > 400:
            _CACHE.clear()
        _CACHE[key] = raw(view)
    rgb, R = _CACHE[key]
    out = pixelize(rgb)
    for k, amt in lit:                   # tinta dorata DOPO la palette: colore pieno e uniforme
        m = R == k
        out[m] = (out[m] * (1 - amt) + np.array(tint, np.float32) * amt).astype(np.uint8)
    if region_lines:
        out[borders(R)] = CREMA
    return out, R
