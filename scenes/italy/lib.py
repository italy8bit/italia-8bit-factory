"""Libreria per le cartoline "How Italy must feel like".

Cieli (alba, tramonto, ora blu), sole, nuvole, mare con riflessi, colline, vicoli in
prospettiva vera (raycast per pixel), persone, scooter anni '60, utilitaria, barche,
gondola, uccelli. Tutto in coordinate del livello (pixel nativi a camera ferma).
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.camera import Camera
from engine.px import BAYER4, RAMPS, Shape
from engine.scene import Layer, LayeredScene

W, H = 270, 480

MOODS = {
    # rampa del cielo, valore in alto e all'orizzonte, rampa del mare, "grade" della scena
    "tramonto": dict(sky="cielo", top=0.12, hor=0.98, sea="mare", grade=((1.0, 0.97, 0.94), (6, 0, 0))),
    "alba":     dict(sky="alba", top=0.1, hor=0.95, sea="mare", grade=((0.98, 0.96, 1.0), (8, 2, 8))),
    "ora_blu":  dict(sky="notte", top=0.08, hor=0.92, sea="notte", grade=((0.92, 0.94, 1.04), (0, 0, 6))),
}


# ---------------------------------------------------------------------------
# Scena: costruttore comune
# ---------------------------------------------------------------------------

def scene(layers: list[Layer], params: dict, camera_spec: dict | None, default_camera: dict, fps: int,
          mood: str) -> LayeredScene:
    cam = Camera.from_spec(camera_spec or default_camera, fps)
    if params.get("static"):
        layers = [l for l in layers if l.static]
    sc = LayeredScene(layers, cam, duration=params.get("duration"), tau_end=params.get("tau_end"))
    sc.grade = MOODS[mood]["grade"]
    return sc


def rect_shape(c, x0, y0, x1, y1) -> Shape:
    r = c.region(x0, y0, x1, y1)
    return Shape(r, (r.U >= x0) & (r.U < x1) & (r.V >= y0) & (r.V < y1))


def dither_mask(reg, alpha) -> np.ndarray:
    """Trasparenza resa con dithering ordinato (ancorato allo schermo)."""
    h, w = reg.U.shape
    yy = np.arange(reg.ys.start, reg.ys.start + h) % 4
    xx = np.arange(reg.xs.start, reg.xs.start + w) % 4
    return alpha > BAYER4[yy[:, None], xx[None, :]]


# ---------------------------------------------------------------------------
# Cielo, sole, nuvole, mare
# ---------------------------------------------------------------------------

def sky(c, mood, horizon, sun=None, x0=-200, x1=470, y0=-200) -> None:
    m = MOODS[mood]
    s = rect_shape(c, x0, y0, x1, horizon + 2)
    r = s.reg
    v = np.clip((horizon - r.V) / max(horizon - 20, 1), 0, 1)
    val = m["hor"] - (m["hor"] - m["top"]) * v ** 0.85
    if sun is not None:
        d = np.sqrt((r.U - sun[0]) ** 2 + ((r.V - sun[1]) * 1.4) ** 2)
        val = val + 0.2 * np.clip(1 - d / 80, 0, 1)
    px.paint(c, s, m["sky"], val, outline=False)
    if mood == "ora_blu":                                   # prime stelle
        rng = np.random.default_rng(3)
        pts = np.stack([rng.uniform(x0, x1, 40), rng.uniform(y0 + 200, horizon - 90, 40)], 1)
        px.dots(c, pts, "notte", rng.uniform(0.6, 1.0, 40))


def sun_disc(c, x, y, r, mood="tramonto") -> None:
    sh = px.ellipse(c, x, y, r, r)
    rmp = "oro" if mood != "alba" else "alba"
    px.paint(c, sh, rmp, 0.82 + 0.18 * px.dome_light(sh, 0.6), outline=False)


def clouds(c, mood, specs) -> None:
    """specs: (cx, cy, rx, ry, valore). Nuvole basse illuminate dal basso."""
    rmp = MOODS[mood]["sky"]
    for (cx, cy, rx, ry, tv) in specs:
        cl = px.ellipse(c, cx, cy, rx, ry)
        lit = cl.ny > 0.2
        px.paint(c, cl, rmp, tv + 0.18 * lit - 0.05 * (cl.ny < -0.4), outline=False)


def sea(c, mood, y0, y1=700, sun_x=None, t=0.0, x0=-200, x1=470) -> None:
    m = MOODS[mood]
    s = rect_shape(c, x0, y0, x1, y1)
    r = s.reg
    depth = (r.V - y0) / max(y1 - y0, 1)
    wave = np.sin(r.U * 0.18 + r.V * 0.9 + t * 2.0) * np.sin(r.V * 0.35 - t * 1.3)
    val = 0.55 - 0.35 * np.clip(depth, 0, 1) + 0.08 * (wave > 0.6)
    px.paint(c, s, m["sea"], val, outline=False)
    if sun_x is not None:
        width = 3 + (r.V - y0) * 0.12
        glit = (np.abs(r.U - sun_x) < width) & (np.sin(r.U * 0.9 + r.V * 2.1 + t * 3) > 0.75) & \
            (px.block_noise(r.U, r.V, 2, 7) > 0.35)
        px.paint(c, s.where(glit), "oro" if mood != "ora_blu" else "notte", 0.88, outline=False)


def ridge(c, pts, rmp, base_val=0.4, noise=0.15, y_bottom=900, seed=1, rim=None) -> Shape:
    """Profilo di colline/montagne: pts = [(x, y), ...] da sinistra a destra."""
    poly = [(pts[0][0], y_bottom)] + list(pts) + [(pts[-1][0], y_bottom)]
    sh = px.polygon(c, poly)
    r = sh.reg
    val = base_val + noise * (px.block_noise(r.U, r.V, 2, seed) - 0.5)
    px.paint(c, sh, rmp, val, outline=False)
    if rim is not None:                                      # bordo illuminato
        edge = px.outline_mask(sh.mask)
        top = edge & ~np.roll(sh.mask, 1, axis=0)
        px.paint(c, Shape(r, top), rim[0], rim[1], outline=False)
    return sh


def birds(c, t, n=6, x0=40, y0=120, seed=2, spread=120) -> None:
    rng = np.random.default_rng(seed)
    for k in range(n):
        x = x0 + rng.uniform(0, spread) + t * rng.uniform(10, 22)
        y = y0 + rng.uniform(-20, 20) + 3 * math.sin(t * 3 + k)
        flap = int((t * 8 + k) % 2)
        for dx, dy in ((-2, -1 + flap), (-1, 0), (0, 0), (1, 0), (2, -1 + flap)):
            px.dots(c, [(x + dx, y + dy)], "bordeaux", 0.15)


# ---------------------------------------------------------------------------
# Persone, scooter, auto, barche
# ---------------------------------------------------------------------------

SKINS = ["pelle"]
OUTFITS = [("tessuto", "maiolica"), ("crema", "legno"), ("limone", "maiolica"), ("bianco", "teal"),
           ("rosa", "bianco"), ("azzurro", "ocra"), ("persiana", "crema")]


def person(c, x, y, h, outfit=0, phase=0.0, facing=1, back=False, hair="legno", dress=False) -> None:
    """Figura pixel art: piedi in (x, y), altezza h. phase anima la camminata (0 = ferma)."""
    shirt, pants = OUTFITS[outfit % len(OUTFITS)]
    hr = h * 0.09
    sw = math.sin(phase * 2 * math.pi)
    leg_h = h * 0.45
    hip_y = y - leg_h
    for side in (-1, 1):
        fx = x + side * h * 0.07 + sw * side * h * 0.09
        lg = px.line(c, x + side * h * 0.05, hip_y, fx, y - 0.5, max(1.2, h * 0.1))
        px.paint(c, lg, pants if not dress else "pelle", 0.35 + 0.15 * (side < 0), outline=False)
    torso = px.rrect(c, x - h * 0.12, y - h * 0.82, x + h * 0.12, hip_y + (h * 0.18 if dress else 1), max(1, h * 0.05))
    px.paint(c, torso, shirt, 0.45 + 0.3 * np.clip(-torso.nx * facing, 0, 1), outline=True)
    for side in (-1, 1):
        ax = x + side * h * 0.14
        hand = (ax + side * h * 0.02 - sw * side * h * 0.06, y - h * 0.5)
        arm = px.line(c, ax, y - h * 0.78, hand[0], hand[1], max(1.0, h * 0.07))
        px.paint(c, arm, shirt, 0.35, outline=False)
    head = px.ellipse(c, x, y - h * 0.9, hr, hr * 1.1)
    px.paint(c, head, "pelle" if not back else hair, 0.4 + 0.4 * px.dome_light(head, 0.3), outline=True)
    if not back:
        hp = px.ellipse(c, x - facing * hr * 0.3, y - h * 0.94, hr * 0.95, hr * 0.7)
        px.paint(c, hp, hair, 0.3, outline=False)


def scooter(c, x, y, s=1.0, color="azzurro", riders=2, t=0.0, facing=1) -> None:
    """Scooter originale in stile anni '60 (nessun marchio): ruote in (x±), suolo a y."""
    f = facing
    wr = 4.2 * s
    for wx in (x - 11 * s * f, x + 12 * s * f):
        wh = px.ellipse(c, wx, y - wr, wr, wr)
        px.paint(c, wh, "bordeaux", 0.1 + 0.25 * (wh.ny < -0.3), outline=True)
        px.paint(c, px.ellipse(c, wx, y - wr, wr * 0.4, wr * 0.4), "acciaio", 0.7, outline=False)
    body = px.ellipse(c, x - 8 * s * f, y - 9 * s, 10 * s, 6.5 * s)
    px.paint(c, body, color, 0.3 + 0.6 * px.dome_light(body, 0.2), outline=True)
    floor = px.rect(c, min(x - 2 * s * f, x + 9 * s * f), y - 7 * s, max(x - 2 * s * f, x + 9 * s * f), y - 4.5 * s)
    px.paint(c, floor, color, 0.25, outline=True)
    shield = px.polygon(c, [(x + 8 * s * f, y - 5 * s), (x + 12 * s * f, y - 5 * s), (x + 11 * s * f, y - 19 * s),
                            (x + 7 * s * f, y - 19 * s)])
    px.paint(c, shield, color, 0.55, outline=True)
    fender = px.ellipse(c, x + 12 * s * f, y - wr - 1, wr + 1.5, wr * 0.7) & px.rect(
        c, x + 12 * s * f - 7 * s, y - wr * 2 - 2, x + 12 * s * f + 7 * s, y - wr)
    px.paint(c, fender, color, 0.45, outline=True)
    bar = px.line(c, x + 7 * s * f, y - 20 * s, x + 13 * s * f, y - 21 * s, 1.5 * s)
    px.paint(c, bar, "acciaio", 0.6, outline=False)
    lamp = px.ellipse(c, x + 12.5 * s * f, y - 18 * s, 1.8 * s, 1.8 * s)
    px.paint(c, lamp, "oro", 0.95, outline=True)
    seat = px.rrect(c, min(x - 15 * s * f, x - 1 * s * f), y - 16.5 * s, max(x - 15 * s * f, x - 1 * s * f), y - 14 * s, 1)
    px.paint(c, seat, "legno", 0.25, outline=True)
    bob = 0.6 * math.sin(t * 20)
    if riders >= 1:
        _rider(c, x - 4 * s * f, y - 15 * s + bob, s, f, "tessuto", "maiolica", "legno", reach=x + 9 * s * f)
    if riders >= 2:
        _rider(c, x - 12 * s * f, y - 15 * s + bob, s * 0.92, f, "limone", "crema", "bordeaux", scarf=True, t=t)


def _rider(c, x, y, s, f, shirt, pants, hair, reach=None, scarf=False, t=0.0):
    thigh = px.line(c, x, y, x + 7 * s * f, y + 1, 3 * s)
    px.paint(c, thigh, pants, 0.4, outline=True)
    shin = px.line(c, x + 7 * s * f, y + 1, x + 7 * s * f, y + 8 * s, 2.4 * s)
    px.paint(c, shin, pants, 0.3, outline=True)
    torso = px.rrect(c, x - 3 * s, y - 13 * s, x + 3 * s, y + 1, 2)
    px.paint(c, torso, shirt, 0.4 + 0.4 * np.clip(-torso.nx * f, 0, 1), outline=True)
    if reach is not None:
        arm = px.line(c, x + 1 * s * f, y - 10 * s, reach, y - 7 * s, 1.8 * s)
        px.paint(c, arm, "pelle", 0.5, outline=False)
    else:
        arm = px.line(c, x + 1 * s * f, y - 10 * s, x + 7 * s * f, y - 5 * s, 1.8 * s)
        px.paint(c, arm, "pelle", 0.5, outline=False)
    head = px.ellipse(c, x + 0.5 * s * f, y - 16.5 * s, 3 * s, 3.3 * s)
    px.paint(c, head, "pelle", 0.4 + 0.4 * px.dome_light(head, 0.3), outline=True)
    hp = px.ellipse(c, x - 0.5 * s * f, y - 17.5 * s, 3.1 * s, 2.3 * s)
    px.paint(c, hp, hair, 0.3, outline=False)
    if scarf:                                                 # foulard che sventola
        for k in range(3):
            fx = x - (3 + k * 3) * s * f
            fy = y - 15 * s + math.sin(t * 14 + k) * 1.2
            px.dots(c, [(fx, fy)], "tessuto", 0.6, size=1.6)


def small_car(c, x, y, s=1.0, color="limone", facing=1) -> None:
    """Utilitaria tondeggiante anni '60 (originale, senza marchi)."""
    f = facing
    body = px.ellipse(c, x, y - 7 * s, 15 * s, 6 * s) & px.rect(c, x - 16 * s, y - 13 * s, x + 16 * s, y - 2 * s)
    px.paint(c, body, color, 0.35 + 0.55 * px.dome_light(body, 0.2), outline=True)
    roof = px.ellipse(c, x - 2 * s * f, y - 12 * s, 9 * s, 6 * s) & px.rect(c, x - 12 * s, y - 19 * s, x + 12 * s, y - 11 * s)
    px.paint(c, roof, color, 0.45 + 0.4 * px.dome_light(roof, 0.2), outline=True)
    win = px.ellipse(c, x - 2 * s * f, y - 12 * s, 7 * s, 4.5 * s) & px.rect(c, x - 10 * s, y - 17 * s, x + 10 * s, y - 12 * s)
    px.paint(c, win, "vetro", 0.6 + 0.3 * (win.nx * f < 0), outline=False)
    px.paint(c, px.rect(c, x - 2.5 * s * f - 0.5, y - 17 * s, x - 2.5 * s * f + 0.5, y - 12 * s), color, 0.4, outline=False)
    for wx in (x - 9 * s, x + 9 * s):
        wh = px.ellipse(c, wx, y - 3 * s, 3.4 * s, 3.4 * s)
        px.paint(c, wh, "bordeaux", 0.1, outline=True)
        px.paint(c, px.ellipse(c, wx, y - 3 * s, 1.4 * s, 1.4 * s), "acciaio", 0.7, outline=False)
    px.paint(c, px.ellipse(c, x + 14 * s * f, y - 7 * s, 1.5 * s, 1.5 * s), "oro", 0.9, outline=True)


def boat(c, x, y, s=1.0, color="bianco", trim="maiolica", t=0.0, wake=True, mood="tramonto") -> None:
    """Gozzo di legno visto di lato, prua verso destra; y = linea di galleggiamento."""
    if wake:
        for k in range(10):
            wx = x - 18 * s - k * 5 * s
            spread = 1 + k * 0.6
            for sd in (-1, 1):
                px.dots(c, [(wx, y + 1 + sd * spread * 0.4 + 0.5 * math.sin(t * 6 + k))], "bianco", 0.9 - k * 0.07)
    hull = px.polygon(c, [(x - 16 * s, y - 5 * s), (x + 18 * s, y - 6 * s), (x + 14 * s, y + 1), (x - 13 * s, y + 1)])
    px.paint(c, hull, color, 0.5 + 0.35 * (hull.reg.V < y - 3 * s), outline=True)
    band = px.rect(c, x - 15 * s, y - 3.2 * s, x + 16 * s, y - 2 * s)
    px.paint(c, band.where(hull.mask[...] if False else band.mask), trim, 0.5, outline=False)
    px.dots(c, [(x - 2 * s, y - 8 * s)], "pelle", 0.5, size=2 * s)
    px.dots(c, [(x - 2 * s, y - 10 * s)], "legno", 0.3, size=2 * s)


# ---------------------------------------------------------------------------
# Vicolo in prospettiva (raycast per pixel)
# ---------------------------------------------------------------------------

class Corridor:
    """Vicolo/canale tra due file di case, visto dal centro.

    vx, vy: punto di fuga sullo schermo; S: scala; half: metà larghezza della strada;
    eye: altezza degli occhi (il suolo è a Y = +eye); depth: lunghezza del vicolo.
    Le case: lista per lato di (lunghezza, altezza, rampa, valore base).
    """

    def __init__(self, vx, vy, S, half, eye, depth, left, right, floor="cobbles", seed=1,
                 lit_windows=False, sun_side=None, shutters="persiana", balconies=True):
        self.vx, self.vy, self.S, self.half, self.eye, self.depth = vx, vy, S, half, eye, depth
        self.left, self.right = left, right
        self.floor, self.seed, self.lit, self.sun_side = floor, seed, lit_windows, sun_side
        self.shutters, self.balconies = shutters, balconies

    def _houses(self, d, side):
        """Per ogni profondità d restituisce (indice casa, inizio casa, altezza, rampa idx)."""
        houses = self.left if side < 0 else self.right
        edges = np.cumsum([0] + [h[0] for h in houses])
        idx = np.clip(np.searchsorted(edges, d, side="right") - 1, 0, len(houses) - 1)
        hgt = np.array([h[1] for h in houses])[idx]
        start = edges[idx]
        return idx, start, hgt

    def draw(self, c, x0=-60, x1=330, y0=-100, y1=560) -> np.ndarray:
        r = c.region(x0, y0, x1, y1)
        dx, dy = r.U - self.vx, r.V - self.vy
        out_mask = np.zeros(r.U.shape, bool)
        # muri laterali
        for side in (-1, 1):
            lat = side * self.half
            k = np.where(np.abs(dx) > 1e-3, dx / (lat * self.S), -1)
            valid = (k > 0) & (k <= 8)
            d = np.where(valid, 1 / np.maximum(k, 1e-6) - 1, 0) * 10.0
            Y = np.where(valid, dy / (np.maximum(k, 1e-6) * self.S), 0)
            idx, start, hgt = self._houses(d, side)
            on = valid & (d >= -8.5) & (d < self.depth) & (Y <= self.eye) & (Y >= -hgt)
            self._paint_wall(c, r, on, d, Y, idx, start, hgt, side)
            out_mask |= on
        # pavimento / acqua
        kf = dy / (self.eye * self.S)
        validf = kf > 0
        df = np.where(validf, 1 / np.maximum(kf, 1e-6) - 1, 0) * 10.0
        X = np.where(validf, dx / (np.maximum(kf, 1e-6) * self.S), 0)
        onf = validf & (np.abs(X) <= self.half) & (df >= -8.5) & (df < self.depth) & ~out_mask
        if self.floor == "water":
            self._paint_water(c, r, onf, df, X)
        else:
            self._paint_cobbles(c, r, onf, df, X)
        return out_mask | onf

    def _paint_wall(self, c, r, on, d, Y, idx, start, hgt, side):
        if not on.any():
            return
        houses = self.left if side < 0 else self.right
        u = d - start                                     # posizione lungo la facciata
        floor_h = 3.2
        fl = np.floor((self.eye - Y) / floor_h)           # piano (0 = terra)
        fy = ((self.eye - Y) / floor_h) % 1
        win_u = (u % 4.0)
        is_win = (win_u > 1.2) & (win_u < 2.6) & (fy > 0.25) & (fy < 0.85) & (fl >= 1) & (Y > -hgt + 1.0)
        shut = ((win_u > 0.6) & (win_u <= 1.2) | (win_u >= 2.6) & (win_u < 3.2)) & (fy > 0.25) & (fy < 0.85) & (fl >= 1) \
            & (Y > -hgt + 1.0)
        door = (fl == 0) & (win_u > 1.0) & (win_u < 2.8) & (fy > 0.15) & ((np.floor(u / 4.0) + idx) % 3 == 0)
        balcony = self.balconies & (fl >= 1) & (np.abs(fy - 0.22) < 0.05) & (win_u > 0.6) & (win_u < 3.2) & \
            ((np.floor(u / 4.0) + fl + idx) % 2 == 0)
        cornice = Y < -hgt + 0.5
        house_edge = (u < 0.15)
        # luce: le case alte prendono il sole radente in cima; ombra in basso
        lit_top = np.clip((-Y - (hgt - 7)) / 6, 0, 1)
        fog = np.clip(d / self.depth, 0, 1)
        base = np.zeros(r.U.shape, np.float32)
        tone_by_house = np.array([h[3] for h in houses])[idx]
        base = tone_by_house - 0.12 * (side > 0) + 0.25 * lit_top * (1 if self.sun_side in (None, side) else 0.4) \
            + 0.18 * fog + 0.05 * (px.block_noise(r.U, r.V, 2, self.seed + side) - 0.5)
        base = np.where(cornice, base - 0.15, base)
        base = np.where(house_edge, base - 0.2, base)
        ramps = sorted({h[2] for h in houses})
        for rmp in ramps:
            sel = np.array([h[2] == rmp for h in houses])[idx] & on & ~is_win & ~shut & ~door
            px.paint(c, Shape(r, sel), rmp, base, outline=False)
        win_lit = is_win & (px.block_noise(np.floor(u / 4.0) + idx * 7, fl, 1, self.seed) > (0.45 if self.lit else 0.97))
        px.paint(c, Shape(r, on & is_win & ~win_lit), "bordeaux", 0.12 + 0.1 * fog, outline=False)
        px.paint(c, Shape(r, on & win_lit), "oro", 0.7 + 0.2 * (fy < 0.5), outline=False)
        px.paint(c, Shape(r, on & shut), self.shutters, 0.35 + 0.3 * fog + 0.15 * ((win_u * 4) % 1 < 0.5), outline=False)
        px.paint(c, Shape(r, on & door), "legno", 0.15 + 0.1 * fog, outline=False)
        px.paint(c, Shape(r, on & balcony), "bordeaux", 0.2, outline=False)

    def _paint_cobbles(self, c, r, on, d, X):
        if not on.any():
            return
        row = np.floor(d / 0.9)
        col = np.floor((X + (row % 2) * 0.45) / 0.9)
        gap = ((d / 0.9) % 1 < 0.15) | (((X + (row % 2) * 0.45) / 0.9) % 1 < 0.15)
        fog = np.clip(d / self.depth, 0, 1)
        val = 0.3 + 0.12 * (px.block_noise(col, row, 1, self.seed) - 0.5) + 0.3 * fog
        val = np.where(gap & (d < self.depth * 0.5), val - 0.15, val)
        px.paint(c, Shape(r, on), "pietra", val, outline=False)

    def _paint_water(self, c, r, on, d, X):
        if not on.any():
            return
        fog = np.clip(d / self.depth, 0, 1)
        rip = np.sin(d * 9.0 + np.sin(X * 1.3) * 1.5 + c.t * 2.5)
        val = 0.4 + 0.3 * fog + 0.08 * (rip > 0.7)
        px.paint(c, Shape(r, on), "mare", val, outline=False)
        band = on & (np.abs(X) < self.half * 0.12 * (1 - fog) + 0.25) & (rip > 0.55)
        px.paint(c, Shape(r, band), "alba", 0.85, outline=False)

    def to_screen(self, X, Y, d):
        """Punto 3D del vicolo -> coordinate del livello."""
        k = 1 / (1 + d / 10.0)
        return self.vx + X * k * self.S, self.vy + Y * k * self.S

    def laundry(self, c, d, Y, t=0.0, seed=0, colors=("crema", "tessuto", "azzurro", "limone", "rosa")):
        """Filo da bucato da un muro all'altro a profondità d, altezza Y (negativa = in alto)."""
        xa, ya = self.to_screen(-self.half, Y, d)
        xb, yb = self.to_screen(self.half, Y, d)
        n = 14
        pts = [(xa + (xb - xa) * i / n, ya + (yb - ya) * i / n + math.sin(math.pi * i / n) * (xb - xa) * 0.06)
               for i in range(n + 1)]
        for a, b in zip(pts, pts[1:]):
            px.paint(c, px.line(c, a[0], a[1], b[0], b[1], 1), "bordeaux", 0.15, outline=False)
        rng = np.random.default_rng(seed)
        k = 1 / (1 + d / 10.0)
        for i in range(1, n, 1):
            if rng.random() < 0.45:
                continue
            x, y = pts[i]
            w = (0.7 + rng.random() * 0.8) * k * self.S
            hh = (0.8 + rng.random() * 1.0) * k * self.S
            sway = math.sin(t * 3 + i) * 0.6
            cloth = px.polygon(c, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + sway, y + hh), (x - w / 2 + sway, y + hh)])
            px.paint(c, cloth, colors[int(rng.integers(len(colors)))], 0.5 + 0.3 * rng.random(), outline=True)
