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
from tools import santa_lucia_testo as T

W, H = S.W, S.H
ITALIA = [(7.5, 43.8), (8.2, 43.9), (8.8, 44.4), (9.5, 44.1), (10.0, 44.0), (10.3, 43.6), (10.5, 43.0), (11.0, 42.6),
          (11.6, 42.3), (12.3, 41.7), (13.0, 41.2), (13.8, 41.2), (14.1, 40.8), (14.5, 40.6), (15.0, 40.2),
          (15.6, 40.0), (15.8, 39.5), (16.1, 38.9), (15.7, 38.3), (15.6, 38.0), (16.0, 37.9), (16.6, 38.4),
          (17.1, 38.9), (17.2, 39.4), (16.5, 39.7), (16.9, 40.4), (17.5, 40.3), (18.0, 40.1), (18.5, 40.1),
          (18.4, 40.3), (17.9, 40.7), (17.0, 41.1), (16.0, 41.4), (15.9, 41.9), (15.1, 41.9), (14.2, 42.4),
          (13.6, 43.1), (13.5, 43.6), (12.6, 44.1), (12.3, 44.6), (12.4, 45.3), (13.1, 45.7), (13.7, 45.7),
          (13.6, 46.5), (12.4, 47.0), (11.2, 47.0), (10.5, 46.8), (9.5, 46.4), (8.5, 46.3), (7.0, 45.9),
          (6.7, 45.1), (7.0, 44.2)]
SICILIA = [(12.4, 37.8), (13.3, 38.2), (14.0, 38.0), (15.1, 38.2), (15.6, 38.3), (15.2, 37.5), (15.1, 37.1),
           (15.1, 36.7), (14.5, 36.8), (13.2, 37.5), (12.5, 37.6)]
SARDEGNA = [(8.4, 41.0), (9.2, 41.2), (9.8, 40.9), (9.7, 40.0), (9.6, 39.2), (9.0, 39.0), (8.5, 38.9), (8.4, 39.5),
            (8.5, 40.3), (8.2, 40.6)]
CORSICA = [(9.4, 43.0), (9.5, 42.0), (9.2, 41.4), (8.6, 41.9), (8.7, 42.6)]
# terraferma d'Europa (Francia, Alpi, Balcani): fa da cornice all'Italia
EUROPA = [(2.0, 43.2), (5.0, 43.3), (6.5, 43.1), (7.5, 43.8)] + ITALIA[1:42] + \
         [(14.5, 45.3), (15.2, 44.2), (16.0, 43.5), (17.5, 43.0), (18.5, 42.4), (19.4, 41.8), (19.5, 40.5), (20.0, 39.6),
          (21.0, 38.5), (23.0, 38.0), (23.0, 49.0), (2.0, 49.0)]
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
    """view = (lon0, lat0, pixel per grado di latitudine): equirettangolare con cos(lat) per la longitudine."""
    lon0, lat0, k = view
    return W / 2 + (lon - lon0) * k * math.cos(math.radians(lat0)), H * 0.46 - (lat - lat0) * k


_r = np.random.default_rng(5)
SPECK = np.kron(_r.random((H // 2 + 1, W // 2 + 1)) > 0.82, np.ones((2, 2), bool))[:H, :W]   # macchioline a 2 px


def base_map(view, t=0.0):
    """Mare a dither con onde che scorrono, terre a due toni (dither), coste a contorno scuro, Alpi a triangolini."""
    img = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(img)
    for poly, v in ((EUROPA, 1), (ITALIA, 2), (SICILIA, 2), (SARDEGNA, 2), (CORSICA, 1)):
        dr.polygon([proj(view, *p) for p in poly], fill=v)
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
VIEW = (13.6, 41.6, 44.0)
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
