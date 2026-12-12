"""Santa Lucia: MAPPA dell'Italia a pixel (2D, disegnata in Python) e PEZZO 6 "il viaggio" (5 s, testo v6).

python3 -m tools.santa_lucia_mappa  ->  output/santa_lucia/pezzo6_viaggio.mp4 (+ _contact.png, _frame.png)
                                        output/santa_lucia/mappa_nord.png (prova della mappa del Nord per l'inizio)

La mappa e' una funzione della vista (centro lon/lat e scala in pixel per grado): si puo' zoomare (inizio del video:
le citta' del Nord dove passa Santa Lucia; qui: tutta l'Italia per il viaggio Siracusa -> Venezia).
Coste semplificate a mano (contorni approssimati, stile mappa da gioco), mare a dither con onde, Alpi a triangolini.
Pezzo 6: la nave veneziana (vela a strisce rosse e oro) prende la cassa con il corpo a Siracusa e risale l'Adriatico
fino a Venezia lasciando una scia tratteggiata; Lucia viaggia seduta sulla cassa; l'asinello la insegue A NUOTO.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from characters import chibi as C
from engine.gfx import components as G
from engine.gfx import draw as D
from tools import santa_lucia_common as S
from tools import santa_lucia_sat as SAT
from tools import santa_lucia_testo as T

W, H = S.W, S.H
# Coste a mano (12/12: piu' punti, poi smussate con Chaikin, cosi' la mappa non e' "squadrata")
COSTA_IT = [(7.53, 43.79), (7.9, 43.85), (8.13, 43.92), (8.25, 44.05), (8.4, 44.2), (8.5, 44.32), (8.75, 44.42),
            (8.93, 44.41), (9.2, 44.32), (9.4, 44.23), (9.6, 44.13), (9.85, 44.07), (10.0, 44.03), (10.2, 43.92),
            (10.27, 43.7), (10.3, 43.55), (10.45, 43.37), (10.53, 43.2), (10.55, 42.98), (10.75, 42.9), (10.95, 42.75),
            (11.1, 42.55), (11.2, 42.42), (11.45, 42.38), (11.7, 42.25), (11.85, 42.05), (12.1, 41.9), (12.25, 41.75),
            (12.45, 41.63), (12.65, 41.45), (12.9, 41.38), (13.1, 41.27), (13.4, 41.25), (13.6, 41.24), (13.75, 41.22),
            (13.9, 41.1), (14.05, 40.95), (14.2, 40.82), (14.3, 40.83), (14.45, 40.73), (14.4, 40.62), (14.55, 40.6),
            (14.75, 40.67), (14.9, 40.5), (15.0, 40.3), (14.95, 40.2), (15.2, 40.05), (15.4, 40.03), (15.65, 39.97),
            (15.8, 39.7), (16.0, 39.4), (16.1, 39.1), (16.2, 38.95), (16.1, 38.75), (15.9, 38.6), (15.85, 38.45),
            (15.65, 38.25), (15.65, 38.0), (15.8, 37.92), (16.05, 37.93), (16.2, 38.15), (16.55, 38.4), (16.55, 38.7),
            (16.9, 38.9), (17.15, 38.95), (17.15, 39.2), (17.1, 39.4), (16.8, 39.6), (16.5, 39.75), (16.6, 40.05),
            (16.75, 40.3), (16.95, 40.45), (17.25, 40.4), (17.5, 40.3), (17.85, 40.25), (18.0, 40.1), (18.35, 39.8),
            (18.5, 40.05), (18.5, 40.15), (18.3, 40.5), (18.0, 40.65), (17.5, 40.85), (17.0, 41.1), (16.55, 41.25),
            (16.0, 41.45), (15.9, 41.6), (16.15, 41.75), (16.0, 41.95), (15.4, 41.92), (15.1, 41.95), (14.75, 42.1),
            (14.45, 42.4), (14.1, 42.6), (13.9, 42.95), (13.6, 43.5), (13.4, 43.62), (13.0, 43.85), (12.6, 44.1),
            (12.35, 44.4), (12.3, 44.8), (12.5, 44.95), (12.3, 45.2), (12.4, 45.45), (12.7, 45.55), (13.1, 45.65),
            (13.5, 45.7), (13.75, 45.62)]
CONFINE = [(13.6, 46.0), (13.7, 46.5), (13.0, 46.6), (12.4, 46.7), (12.2, 47.0), (11.6, 47.0), (11.0, 46.8),
           (10.45, 46.9), (10.2, 46.6), (9.6, 46.3), (9.25, 46.5), (9.0, 46.05), (8.6, 46.1), (8.4, 46.45),
           (7.9, 45.95), (7.0, 45.9), (6.8, 45.7), (7.1, 45.25), (6.65, 45.0), (7.0, 44.7), (6.9, 44.35), (7.4, 44.1)]
ITALIA = COSTA_IT + CONFINE
SICILIA = [(12.43, 37.8), (12.6, 38.05), (12.85, 38.05), (13.1, 38.2), (13.35, 38.2), (13.55, 38.05), (13.8, 38.03),
           (14.0, 38.03), (14.4, 38.03), (14.75, 38.15), (15.1, 38.15), (15.3, 38.25), (15.65, 38.27), (15.55, 38.1),
           (15.4, 37.9), (15.25, 37.75), (15.1, 37.5), (15.1, 37.3), (15.3, 37.1), (15.2, 36.9), (15.1, 36.68),
           (14.85, 36.72), (14.5, 36.78), (14.3, 37.0), (14.0, 37.1), (13.6, 37.2), (13.2, 37.5), (12.9, 37.58),
           (12.6, 37.65)]
SARDEGNA = [(8.2, 40.9), (8.4, 40.85), (8.6, 41.0), (8.8, 40.95), (9.15, 41.25), (9.45, 41.15), (9.6, 41.0),
            (9.65, 40.75), (9.8, 40.5), (9.7, 40.1), (9.65, 39.6), (9.55, 39.15), (9.2, 39.2), (9.0, 39.0),
            (8.65, 38.9), (8.45, 39.1), (8.4, 39.4), (8.5, 39.7), (8.45, 40.0), (8.45, 40.35), (8.35, 40.55), (8.15, 40.6)]
CORSICA = [(9.35, 43.0), (9.45, 42.7), (9.55, 42.3), (9.4, 41.95), (9.25, 41.4), (8.85, 41.55), (8.65, 41.9),
           (8.6, 42.2), (8.65, 42.55), (9.0, 42.65), (9.3, 42.8)]
ELBA = [(10.1, 42.8), (10.3, 42.84), (10.45, 42.8), (10.4, 42.72), (10.2, 42.74)]
# terraferma d'Europa (Francia, Alpi, Balcani) e Africa: fanno da cornice all'Italia
EUROPA = [(2.0, 43.3), (3.0, 43.2), (4.0, 43.5), (4.8, 43.4), (5.4, 43.2), (6.0, 43.1), (6.6, 43.2), (7.0, 43.5),
          (7.3, 43.7)] + COSTA_IT + \
         [(13.6, 45.3), (13.9, 44.8), (14.3, 45.2), (14.9, 44.7), (15.3, 44.3), (15.9, 43.6), (16.5, 43.5),
          (17.2, 43.1), (17.9, 42.8), (18.5, 42.4), (19.1, 42.1), (19.4, 41.8), (19.45, 41.3), (19.4, 40.8),
          (19.3, 40.4), (19.9, 39.9), (20.2, 39.5), (20.7, 39.0), (21.1, 38.4), (21.5, 38.2), (22.5, 38.0),
          (23.5, 38.0), (23.5, 49.0), (2.0, 49.0)]
AFRICA = [(6.0, 37.0), (8.0, 36.9), (9.8, 37.3), (10.3, 36.9), (11.1, 37.05), (10.5, 36.4), (11.1, 35.2), (10.4, 34.5),
          (6.0, 34.0)]
LAGHI = [[(8.55, 45.75), (8.62, 45.95), (8.7, 46.12), (8.76, 46.08), (8.67, 45.9), (8.62, 45.74)],          # Maggiore
         [(9.25, 46.15), (9.3, 45.95), (9.15, 45.82), (9.25, 45.82), (9.33, 45.9), (9.4, 45.83), (9.38, 46.0),
          (9.33, 46.15)],                                                                                   # Como
         [(10.62, 45.45), (10.75, 45.47), (10.73, 45.65), (10.88, 45.9), (10.83, 45.9), (10.62, 45.6)]]       # Garda
PO = [(7.3, 44.75), (7.7, 45.05), (8.2, 45.1), (8.7, 45.12), (9.2, 45.15), (9.7, 45.1), (10.1, 45.03), (10.5, 44.98),
      (11.0, 45.0), (11.6, 44.95), (12.0, 44.95), (12.4, 44.95)]
APPENNINI = [(8.9, 44.55), (9.6, 44.45), (10.3, 44.3), (11.0, 44.1), (11.7, 43.8), (12.3, 43.5), (12.8, 43.1),
             (13.3, 42.6), (13.6, 42.2), (14.1, 41.9), (14.6, 41.5), (15.2, 41.0), (15.6, 40.6), (15.9, 40.1),
             (16.2, 39.5), (16.3, 39.0)]


def smooth(poly, it=2, closed=True):
    """Chaikin: smussa gli spigoli (ogni lato diventa due punti a 1/4 e 3/4)."""
    for _ in range(it):
        pts = poly + ([poly[0]] if closed else [])
        out = [] if closed else [poly[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            out += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        poly = out if closed else out + [poly[-1]]
    return poly


CITTA = {"Siracusa": (15.29, 37.07), "Palermo": (13.36, 38.12), "Venezia": (12.33, 45.44), "Roma": (12.5, 41.9),
         "Bergamo": (9.67, 45.70), "Brescia": (10.21, 45.54), "Verona": (10.99, 45.44), "Mantova": (10.79, 45.16),
         "Cremona": (10.02, 45.13), "Lodi": (9.50, 45.31), "Udine": (13.24, 46.06), "Trento": (11.12, 46.07)}
ROTTA = [(15.29, 37.07), (15.9, 37.4), (16.6, 37.9), (17.4, 38.7), (18.4, 39.5), (18.9, 40.3), (18.2, 41.5),
         (16.6, 42.4), (15.0, 43.4), (13.6, 44.3), (12.8, 45.0), (12.33, 45.44)]

MARE = [D.hx("#2a74a0"), D.hx("#48a0c8")]
TERRA_IT = [D.hx("#a0a83c"), D.hx("#d0c050")]
TERRA_EU = [D.hx("#6e8c30"), D.hx("#46702a")]
ALPI = [D.hx("#fff6ec"), D.hx("#a89ca8")]


def proj(view, lon, lat):
    """12/12 (3): mappa dal satellite (Mercatore), la stessa del video Made in Italy."""
    return SAT.proj(view, lon, lat)


def base_map(view, t=0.0, lit=()):
    """Mappa dal satellite (rilievo SRTM/NASA, confini ISTAT delle regioni), con luccichii che scorrono sul mare."""
    fr, R = SAT.sat_map(view, lit=lit)
    fr = fr.copy()
    yy, xx = np.mgrid[0:H, 0:W]
    sea = (R == 0) & (fr[..., 2] > fr[..., 1]) & (fr[..., 2] > 110)
    wave = sea & (((xx + int(t * 8)) // 3 + yy // 7 * 5) % 23 == 0) & (yy % 7 == 0)
    fr[wave] = D.hx("#bce8f4")
    return fr


def proj_old(view, lon, lat):
    """view = (lon0, lat0, pixel per grado di latitudine): equirettangolare con cos(lat) per la longitudine."""
    lon0, lat0, k = view
    return W / 2 + (lon - lon0) * k * math.cos(math.radians(lat0)), H * 0.46 - (lat - lat0) * k


_r = np.random.default_rng(5)
SPECK = np.kron(_r.random((H // 2 + 1, W // 2 + 1)) > 0.82, np.ones((2, 2), bool))[:H, :W]   # macchioline a 2 px


def base_map_old(view, t=0.0):
    """VECCHIA mappa disegnata a mano (non piu' usata). Mare a dither con onde che scorrono, terre a due toni (dither), coste a contorno scuro, Alpi a triangolini."""
    img = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(img)
    for poly, v in ((EUROPA, 1), (AFRICA, 1), (ITALIA, 2), (SICILIA, 2), (SARDEGNA, 2), (CORSICA, 1), (ELBA, 2)):
        dr.polygon([proj(view, *p) for p in smooth(poly)], fill=v)
    if view[2] >= 60:                                   # laghi del Nord (solo quando la mappa e' vicina)
        for lake in LAGHI:
            dr.polygon([proj(view, *p) for p in smooth(lake, 1)], fill=0)
    m = np.array(img)
    fr = np.zeros((H, W, 3), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    sea = m == 0
    shade = (yy / H * 0.6 + 0.2) > S.BAY
    fr[sea & shade] = MARE[0]
    fr[sea & ~shade] = MARE[1]
    wave = sea & (((xx + int(t * 8)) // 3 + yy // 7 * 5) % 23 == 0) & (yy % 7 == 0)
    fr[wave] = D.hx("#bce8f4")
    for v, pal in ((1, TERRA_EU), (2, TERRA_IT)):
        land = m == v
        hi = SPECK
        fr[land] = pal[0]
        fr[land & hi] = pal[1]
    # contorni: bordo fra terra e mare (1 px scuro) e fra Italia ed Europa (tratteggio chiaro)
    edge = np.zeros_like(sea)
    edge[1:, :] |= sea[1:, :] != sea[:-1, :]
    edge[:, 1:] |= sea[:, 1:] != sea[:, :-1]
    fr[edge] = D.INK
    border = np.zeros_like(sea)
    it = m == 2
    border[1:, :] |= (it[1:, :] != it[:-1, :]) & ~sea[1:, :] & ~sea[:-1, :]
    border[:, 1:] |= (it[:, 1:] != it[:, :-1]) & ~sea[:, 1:] & ~sea[:, :-1]
    fr[border & ((xx + yy) % 4 < 2)] = D.CREAM
    # il Po: linea azzurra (2 px quando la mappa e' vicina)
    po = [proj(view, *p) for p in smooth(PO, 2, closed=False)]
    rv = Image.new("L", (W, H), 0)
    ImageDraw.Draw(rv).line(po, fill=1, width=2 if view[2] >= 60 else 1)
    fr[(np.array(rv) > 0) & ~sea] = MARE[1]
    # Appennini: colline verdi lungo la "schiena" dell'Italia
    for i, (lon, lat) in enumerate(smooth(APPENNINI, 1, closed=False)):
        x, y = proj(view, lon, lat)
        s = max(2, int(view[2] / 16))
        for r in range(s):
            D.rect(fr, int(x - r - 1), int(y - s + r), int(x + r + 2), int(y - s + r + 1),
                   D.hx("#46702a") if r > s * 0.5 or i % 2 else D.hx("#6e8c30"))
    # Alpi: triangolini innevati lungo il confine nord
    for i in range(14):
        lon = 7.0 + i * 0.5
        lat = 46.1 + 0.35 * math.sin(i * 1.7) + (0.4 if 9 < lon < 12.5 else 0)
        x, y = proj(view, lon, lat)
        s = max(3, int(view[2] / 9))
        for r in range(s):
            D.rect(fr, int(x - r), int(y - s + r), int(x + r + 1), int(y - s + r + 1), ALPI[1] if r > s * 0.5 else ALPI[0])
    return fr


def city(fr, view, name, t, on=True, big=False):
    x, y = proj(view, *CITTA[name])
    r = 4 if big else 3
    pulse = big and int(t * 4) % 2
    D.blit(fr, D.disc_mask(r + 1 + pulse), int(x) - r - 1 - pulse, int(y) - r - 1 - pulse, D.INK)
    D.blit(fr, D.disc_mask(r + pulse), int(x) - r - pulse, int(y) - r - pulse, D.RED if on else D.CREAM)
    return x, y


def label(fr, view, name, dx=6, dy=-4, color=None):
    x, y = proj(view, *CITTA[name])
    D.text(fr, int(x + dx), int(y + dy), name.upper(), D.WHITE if color is None else color, font="sans", scale=1)


def route_point(u):
    """Punto della rotta (lon, lat) e direzione (+1 verso est) per u 0..1, a velocita' costante."""
    seg = [math.dist(a, b) for a, b in zip(ROTTA, ROTTA[1:])]
    L = sum(seg) * u
    for (a, b), d in zip(zip(ROTTA, ROTTA[1:]), seg):
        if L <= d:
            q = L / d
            return (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q), (1 if b[0] >= a[0] else -1)
        L -= d
    return ROTTA[-1], -1


def ship(fr, x, y, dirx, t):
    """Galea veneziana a pixel: scafo marrone, vela a strisce rosse e oro, bandierina, cassa d'oro a bordo."""
    x, y = int(x), int(y + 1.5 * math.sin(t * 6))
    hull = [(-13, 0), (13, 0), (9, 6), (-9, 6)]
    pts = [(x + dirx * px, y + py) for px, py in hull]
    img = Image.new("L", (W, H), 0)
    ImageDraw.Draw(img).polygon(pts, fill=1)
    m = np.array(img).astype(bool)
    fr[D.dilate(m, 1)[1:-1, 1:-1] & ~m] = D.INK
    fr[m] = D.hx("#8e4a28")
    D.rect(fr, x - 12, y, x + 13, y + 2, D.hx("#c98446"))
    D.rect(fr, x - 1, y - 18, x + 1, y, D.INK)                                   # albero
    for k in range(5):                                                         # vela a strisce
        D.rect(fr, x - 8, y - 17 + k * 3, x + 9, y - 14 + k * 3, D.RED if k % 2 else D.GOLD)
    D.line(fr, x - 8, y - 18, x + 9, y - 18, D.INK)
    D.line(fr, x - 8, y - 2, x + 9, y - 2, D.INK)
    D.rect(fr, x - 1, y - 23, x + dirx * 5, y - 20, D.RED)                     # bandierina
    D.rect(fr, x + dirx * 6 - 4, y - 6, x + dirx * 6 + 4, y, D.INK)            # cassa d'oro
    D.rect(fr, x + dirx * 6 - 3, y - 5, x + dirx * 6 + 3, y - 1, D.GOLD)


# ------------------------------------------------------------------ pezzo 6: il viaggio (Siracusa -> Venezia)
DUR = 5.0
T_OPEN, T_SAIL0, T_SAIL1 = 0.35, 0.7, 4.0
VIEW = (13.4, 42.2, 38.0)            # 12/12 (3): mappa dal satellite (Mercatore): Venezia sotto il banner
VOICE = [(0.3, T.battuta("viaggio")[1], None, T.STILE)]
CARDS = [c.strip() for c in T.battuta("viaggio")[2].split("|")]


def frames(times):
    for t in times:
        yield base_map(VIEW, t)


def overlay(fr, t, i, an):
    # apertura: la mappa si srotola dall'alto (righe a dither)
    for name in ("Palermo", "Roma"):
        city(fr, VIEW, name, t)
    sx, sy = city(fr, VIEW, "Siracusa", t, big=t < T_SAIL0)
    vx, vy = city(fr, VIEW, "Venezia", t, on=t >= T_SAIL1, big=t >= T_SAIL1)
    label(fr, VIEW, "Siracusa", 7, -2)
    label(fr, VIEW, "Venezia", -48, -12)
    u = S.ease_out(S.ramp(t, T_SAIL0, T_SAIL1)) if t >= T_SAIL0 else 0.0
    # scia tratteggiata dietro la nave
    for k in range(int(u * 120)):
        (lo, la), _ = route_point(k / 120)
        x, y = proj(VIEW, lo, la)
        if k % 3 == 0:
            D.rect(fr, int(x), int(y), int(x) + 2, int(y) + 2, D.WHITE)
    (lo, la), dirx = route_point(u)
    x, y = proj(VIEW, lo, la)
    # l'asinello insegue a nuoto (solo la testa e le orecchie, un po' indietro)
    if T_SAIL0 + 0.4 <= t:
        (alo, ala), adir = route_point(max(0.0, u - 0.09))
        ax, ay = proj(VIEW, alo, ala)
        donkey = C.compose_quad(C.ASINELLO, 0, blanket=False)
        if adir < 0:
            donkey = (donkey[0][:, ::-1], donkey[1][:, ::-1])
        S.put_sprite(fr, donkey, ax, ay + 8, clip=(0, 0, W, int(ay) + 2), k=1, still=True)
        if (i // 4) % 2:
            D.rect(fr, int(ax) - 6, int(ay) + 2, int(ax) + 7, int(ay) + 3, D.hx("#bce8f4"))
    ship(fr, x, y, dirx, t)
    # Lucia (piccola, scala 1) seduta sulla cassa
    lucia = C.compose(C.SANTA_LUCIA, dict(braccia=("su", "fianco") if (i // 9) % 2 else ("fianco", "fianco"),
                                         faccia="felice", gambe="seduta"))
    S.put_sprite(fr, lucia, x + dirx * 6, y - 4 + 16 // 2, k=1, still=True)
    if t >= T_SAIL1:
        S.rays(fr, vx, vy, S.ramp(t, T_SAIL1, T_SAIL1 + 0.6), r0=8, r1=40)
    cut = int(S.ease_out(S.ramp(t, 0.0, T_OPEN)) * H)                          # la mappa si srotola dall'alto
    fr[cut:] = D.INK
    if 0 < cut < H:
        D.rect(fr, 0, cut - 3, W, cut, D.CREAM_D)
    # grafica
    year = 304 + int((1204 - 304) * S.ease_out(S.ramp(t, 0.2, 1.2)))
    G.hud(fr, "SANTA LUCIA", D.GOLD, S.progress("viaggio", t), f"{year:4d}")
    G.banner(fr, "IL VIAGGIO|*SIRACUSA - VENEZIA*", 40, S.ramp(t, 0.3, 0.6))
    S.card(fr, CARDS[0], S.ramp(t, 0.4, 0.55) * (1 - S.ramp(t, 2.3, 2.45)))
    S.card(fr, CARDS[1], S.ramp(t, 2.45, 2.6))
    G.signature(fr)


def sheet_nord(path="output/santa_lucia/mappa_nord.png"):
    """Prova della mappa del Nord (per l'inizio del video): citta' dove passa Santa Lucia."""
    view = (11.0, 45.4, 120.0)
    fr = base_map(view)
    for n in ("Bergamo", "Brescia", "Verona", "Mantova", "Cremona", "Lodi", "Udine", "Trento"):
        city(fr, view, n, 0.0)
        label(fr, view, n)
    Image.fromarray(np.repeat(np.repeat(fr, 3, 0), 3, 1)).save(path)
    print(path)


def main(out="output/santa_lucia/pezzo6_viaggio.mp4"):
    cues = [(0.0, "whoosh"), (T_SAIL0, "swish")] + [(T_SAIL0 + k * 0.5, "tick") for k in range(7)] + \
           [(T_SAIL1, "ping"), (T_SAIL1 + 0.05, "burst")]
    S.render(out, None, DUR, overlay, cues, nostab=[(0, DUR)], frame_at=2.5,
             title="Santa Lucia - pezzo 6: il viaggio", voice=VOICE, frames=frames)
    sheet_nord()


if __name__ == "__main__":
    main()
