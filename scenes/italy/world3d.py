"""Mondo 3D condiviso per "How Italy must feel like" (stile pixel art a facce piatte).

Cieli (alba, tramonto, ora blu) con nuvole, sole, rondini; prospettiva aerea a gradini;
mare e acqua animati; terreni a griglia; case con facciata completa (finestre, scuri,
fioriere, balconi, portone, coppi); alberi italiani; barche; luci per mood.
"""
from __future__ import annotations

import math

import numpy as np

from engine import px, r3d
from engine.r3d import Camera3D, Lights, Mesh, Scene3D, limb, rot_x, rot_y, rot_z

W, H = 270, 480
FLOWERS = ["pomodoro", "rosa", "tessuto", "bianco", "pomodoro", "rosa"]

MOODS = {
    "tramonto": dict(sky="cielo", top=0.12, hor=0.98, haze=("cielo", 6), sun_col=("oro", 6),
                     lights=Lights(key=(-0.45, 0.45, 0.75), key_w=0.55, fill=(0.7, 0.2, 0.3), fill_w=0.14,
                                   rim=(0.1, 0.25, -1.0), rim_w=1.0, ambient=0.28)),
    "alba": dict(sky="alba", top=0.1, hor=0.95, haze=("alba", 6), sun_col=("alba", 7),
                 lights=Lights(key=(-0.5, 0.4, 0.7), key_w=0.5, fill=(0.6, 0.3, 0.3), fill_w=0.2,
                               rim=(0.2, 0.2, -1.0), rim_w=0.8, ambient=0.32)),
    "ora_blu": dict(sky="notte", top=0.06, hor=0.9, haze=("notte", 4), sun_col=None,
                    lights=Lights(key=(-0.3, 0.6, 0.6), key_w=0.35, fill=(0.6, 0.3, 0.3), fill_w=0.15,
                                  rim=(0.1, 0.3, -1.0), rim_w=0.5, ambient=0.3)),
}


def gem(r):
    return Mesh.sphere(r, 4, 3)


# ---------------------------------------------------------------------------
# Cielo e atmosfera
# ---------------------------------------------------------------------------

def sky(cam: Camera3D, t: float, mood="tramonto", sun=(0.0, 6.0, -200.0), clouds=None, birds=8, seed=1) -> np.ndarray:
    m = MOODS[mood]
    img = np.zeros((H, W, 3), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    sx, sy, _ = cam.project(np.array(sun))
    _, hy, _ = cam.project(np.array([cam.eye[0], 0.0, cam.eye[2] - 2000.0]))
    v = np.clip((hy - yy) / 380.0, 0, 1)
    val = m["hor"] - (m["hor"] - m["top"]) * v ** 0.8
    d = np.sqrt((xx - sx) ** 2 + ((yy - sy) * 1.3) ** 2)
    val = val + 0.22 * np.clip(1 - d / 95, 0, 1) * (mood != "ora_blu")
    rmp = px.RAMPS[m["sky"]]
    n = len(rmp)
    t_ = np.clip(val, 0, 1) * (n - 1)
    base = np.floor(t_)
    th = px.BAYER4[yy % 4, xx % 4]
    img[:] = rmp[np.clip(base + ((t_ - base) > th), 0, n - 1).astype(int)]
    if mood == "ora_blu":
        rng = np.random.default_rng(seed)
        for k in range(50):
            x, y = int(rng.uniform(0, W)), int(rng.uniform(0, hy - 60))
            if 0 <= y < H and rng.random() < 0.8:
                img[y, x] = rmp[-1] if k % 5 else px.RAMPS["oro"][5]
    rng = np.random.default_rng(seed + 3)
    clouds = clouds if clouds is not None else [
        ((rng.uniform(-80, 80), rng.uniform(40, 120), -220), rng.uniform(50, 95), rng.uniform(8, 13), rng.uniform(0.3, 0.72))
        for _ in range(7)]
    for (p, rx, ry, tone) in clouds:
        cx, cy, cz = cam.project(np.array([p[0] + t * 0.8, p[1], p[2]]))
        if cz <= 0:
            continue
        scale = cam.focal() / 300.0
        for j in range(5):
            ox = (j - 2) * rx * 0.35 * scale
            oy = -abs(j - 2) * ry * 0.25 * scale
            r1, r2 = rx * 0.45 * scale, ry * (1.0 - abs(j - 2) * 0.15) * scale
            msk = ((xx - cx - ox) / max(r1, 1)) ** 2 + ((yy - cy - oy) / max(r2, 1)) ** 2 <= 1
            lit = yy > cy + oy + r2 * 0.25
            top = yy < cy + oy - r2 * 0.4
            base_i = int(tone * (n - 1))
            idx = np.where(lit, min(n - 1, base_i + 2), np.where(top, max(0, base_i - 1), base_i))
            img[msk] = rmp[idx[msk]]
    if m["sun_col"] is not None:
        r_, k_ = m["sun_col"]
        img[d < 12] = px.RAMPS[r_][k_]
        img[(d >= 12) & (d < 14)] = px.RAMPS[r_][max(0, k_ - 1)]
    for k in range(birds):
        bx = (rng.uniform(20, 250) + t * 25 * rng.uniform(0.6, 1.2)) % 290 - 10
        by = rng.uniform(40, 200) + 4 * math.sin(t * 3 + k)
        flap = int((t * 9 + k) % 2)
        for dx, dy in ((-2, -1 + flap), (-1, 0), (0, 0), (1, 0), (2, -1 + flap)):
            xi, yi = int(bx + dx), int(by + dy)
            if 0 <= xi < W and 0 <= yi < H:
                img[yi, xi] = px.RAMPS["bordeaux"][1]
    return img


def haze(img, alpha, z, mood="tramonto", steps=((16, 0.16), (28, 0.3), (48, 0.46), (120, 0.6))):
    out = img.copy()
    r_, k_ = MOODS[mood]["haze"]
    tint = px.RAMPS[r_][k_].astype(np.float32)
    for z0, a in steps:
        m = alpha & (z > z0)
        out[m] = (img[m].astype(np.float32) * (1 - a) + tint * a).astype(np.uint8)
    return out


def render(sc: Scene3D, cam: Camera3D, t: float, mood="tramonto", sun=(0.0, 6.0, -200.0), clouds=None,
           haze_steps=None, birds=8):
    r3d.TIME = t
    bg = sky(cam, t, mood, sun, clouds, birds)
    img, alpha, z = sc.render(cam, MOODS[mood]["lights"], bg)
    return haze(img, alpha, z, mood, haze_steps or ((16, 0.16), (28, 0.3), (48, 0.46), (120, 0.6))), alpha, z


# ---------------------------------------------------------------------------
# Superfici
# ---------------------------------------------------------------------------

def grid_mesh(x0, x1, z0, z1, nx, nz, hfun):
    xs = np.linspace(x0, x1, nx + 1)
    zs = np.linspace(z0, z1, nz + 1)
    X, Z = np.meshgrid(xs, zs)
    Y = hfun(X, Z)
    v = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    f = []
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            b, c, d = a + 1, a + nx + 1, a + nx + 2
            f += [[a, b, d], [a, d, c]]
    return Mesh(v, np.array(f))


def tex_water(p, n):
    t = r3d.TIME
    w1 = np.sin(p[:, 0] * 2.1 + p[:, 2] * 3.3 + t * 2.0)
    w2 = np.sin(p[:, 0] * -1.3 + p[:, 2] * 5.1 - t * 1.6)
    crest = (w1 + w2) > 1.35
    trough = (w1 + w2) < -1.4
    return 0.16 * crest - 0.1 * trough


def tex_grass(p, n):
    h = r3d._hash3(p[:, 0] * 6, p[:, 2] * 6, 41)
    return 0.08 * (h - 0.5) + 0.1 * (h > 0.94) - 0.08 * (px.smooth_noise(p[:, 0] * 3, p[:, 2] * 3, 4, 2) > 0.7)


def tex_fields(p, n):
    """Campi della Val d'Orcia: fasce di grano e terra arata, filari."""
    band = np.floor((p[:, 0] * 0.08 + p[:, 2] * 0.05 + px.smooth_noise(p[:, 0], p[:, 2], 30, 4) * 2))
    kind = r3d._hash3(band, band * 0, 44)
    rows = (np.sin(p[:, 0] * 2.5 + p[:, 2] * 0.8) > 0.6) & (kind > 0.6)
    return 0.12 * (kind - 0.5) - 0.08 * rows + 0.04 * (r3d._hash3(p[:, 0] * 8, p[:, 2] * 8, 3) - 0.5)


def tex_rock(p, n):
    u = p[:, 0] + p[:, 2]
    strata = np.sin(p[:, 1] * 6 + px.smooth_noise(u * 2, p[:, 1] * 2, 3, 5) * 3) > 0.75
    return -0.12 * strata + 0.07 * (r3d._hash3(u * 10, p[:, 1] * 10, 8) - 0.5)


def tex_majolica(p, n):
    """Piastrelle di maiolica sul pavimento: quadri da 25 cm con fiore centrale e bordi."""
    u, v = (p[:, 0] / 0.25) % 1, (p[:, 2] / 0.25) % 1
    grout = (u < 0.06) | (v < 0.06)
    flower = ((u - 0.5) ** 2 + (v - 0.5) ** 2) < 0.06
    corner = np.minimum.reduce([(u) ** 2 + (v) ** 2, (1 - u) ** 2 + (v) ** 2, (u) ** 2 + (1 - v) ** 2, (1 - u) ** 2 + (1 - v) ** 2]) < 0.08
    return np.where(grout, 0.35, np.where(flower, -0.35, np.where(corner, -0.2, 0.3)))


def tex_stripes(p, n):
    """Maglia a righe orizzontali (gondoliere)."""
    return np.where((p[:, 1] / 0.07) % 1 < 0.5, -0.5, 0.25)


def tex_striped_pole(p, n):
    return np.where((p[:, 1] / 0.35) % 1 < 0.5, -0.45, 0.3)


r3d.TEXTURES.update({"stripes": tex_stripes, "striped_pole": tex_striped_pole, "majolica": tex_majolica, "water": tex_water, "grass": tex_grass, "fields": tex_fields, "rock": tex_rock})


def sun_glitter(img, cam: Camera3D, sun, horizon_y=None, mood="tramonto", t=0.0, width=10):
    """Scia di luce del sole sull'acqua (pixel brillanti a scacchi lungo una colonna)."""
    sx, sy, _ = cam.project(np.array(sun))
    if horizon_y is None:
        horizon_y = sy + 10
    r_, k_ = MOODS[mood]["sun_col"] or ("notte", 6)
    col = px.RAMPS[r_][k_]
    rng = np.random.default_rng(int(t * 12))
    for y in range(int(max(0, horizon_y)), H):
        w = width * 0.3 + (y - horizon_y) * 0.18
        for _ in range(3):
            x = int(sx + rng.normal(0, w * 0.45))
            if 0 <= x < W and rng.random() < 0.55:
                img[y, x] = col


# ---------------------------------------------------------------------------
# Case
# ---------------------------------------------------------------------------

def flower_box(sc, rng, x0, y, z, length, along="x"):
    """Fioriera di terracotta piena di gerani, posata in (x0, y, z), lunga lungo l'asse along."""
    if along == "x":
        planter = Mesh.box(length, 0.2, 0.28).transform(t=(x0, y, z))
    else:
        planter = Mesh.box(0.28, 0.2, length).transform(t=(x0, y, z))
    sc.add(planter, "muro", tex="terracotta", bias=-0.05)
    leaves, flowers = None, {}
    for k in range(max(2, int(length / 0.13))):
        s_ = -length / 2 + 0.07 + k * 0.13
        off = (s_, 0, 0) if along == "x" else (0, 0, s_)
        lf = gem(rng.uniform(0.09, 0.13)).transform(t=(x0 + off[0], y + rng.uniform(0.1, 0.22), z + off[2] + rng.uniform(0, 0.1)))
        leaves = lf if leaves is None else leaves + lf
        if rng.random() < 0.75:
            col = FLOWERS[int(rng.integers(len(FLOWERS)))]
            fl = gem(rng.uniform(0.05, 0.08)).transform(t=(x0 + off[0], y + rng.uniform(0.2, 0.36), z + off[2] + rng.uniform(0.05, 0.15)))
            flowers[col] = fl if col not in flowers else flowers[col] + fl
    sc.add(leaves, "basilico", bias=0.05)
    for col, m in flowers.items():
        sc.add(m, col, bias=0.15, outline=False)


def house(sc: Scene3D, rng, pos, w, h, d, color, yaw=0.0, windows=True, shutters="persiana", flowers=0.6,
          lit=0.0, roof="coppi", door=True, balcony=0.25, floor_h=3.0):
    """Casa con la facciata verso +z locale; pos = centro della base; yaw ruota attorno a Y."""
    R = rot_y(yaw)
    P = np.asarray(pos, float)
    tw = lambda m: m.transform(R, P)
    body = sc.add(tw(Mesh.box(w, h, d).transform(t=(0, h / 2, 0))), color, tex="plaster_old", bias=rng.uniform(-0.04, 0.06))
    sc.add(tw(Mesh.box(w + 0.04, 0.8, d + 0.04).transform(t=(0, 0.4, 0))), "pietra", body, tex="stone", bias=-0.05)
    sc.add(tw(Mesh.box(w + 0.3, 0.25, d + 0.3).transform(t=(0, h, 0))), color, body, bias=0.18)
    if roof == "coppi":
        r = None
        for k in range(int(w / 0.24)):
            x = -w / 2 + 0.12 + k * 0.24
            cp = Mesh.cylinder(0.1, 0.1, 0.5, 4, caps=False).transform(rot_x(math.pi / 2 + 0.25), (x, h + 0.18, d / 2 + 0.25))
            r = cp if r is None else r + cp
        if r is not None:
            sc.add(tw(r), "muro", tex="tile", bias=0.05)
        sc.add(tw(Mesh.box(w + 0.1, 0.5, d * 0.9).transform(rot_x(0.0), (0, h + 0.3, -0.05))), "muro", tex="tile", bias=-0.05)
    elif roof == "flat":
        sc.add(tw(Mesh.box(w + 0.1, 0.4, d + 0.1).transform(t=(0, h + 0.2, 0))), color, body, bias=0.1)
    zf = d / 2
    if windows:
        nwin = max(1, int(w // 1.7))
        for fl in range(1, max(2, int(h // floor_h))):
            y = fl * floor_h + 0.4
            if y + 1.4 > h:
                break
            for k in range(nwin):
                x = -w / 2 + (k + 0.5) * w / nwin
                if rng.random() < (lit if lit > 0 else 0):
                    win = sc.add(tw(Mesh.box(0.75, 1.3, 0.12).transform(t=(x, y + 0.66, zf))), "oro", bias=0.4, outline=False)
                elif rng.random() < 0.55:
                    win = sc.add(tw(Mesh.box(0.75, 1.3, 0.12).transform(t=(x, y + 0.66, zf))), "cielo", tex="glass", bias=0.05)
                else:
                    win = sc.add(tw(Mesh.box(0.75, 1.3, 0.12).transform(t=(x, y + 0.66, zf))), "bordeaux", bias=-0.15)
                sc.add(tw(Mesh.box(0.98, 0.1, 0.2).transform(t=(x, y - 0.03, zf + 0.04))), "pietra", win, tex="stone", bias=0.2)
                if shutters and rng.random() < 0.85:
                    for sd in (-1, 1):
                        sh = Mesh.box(0.42, 1.34, 0.06).transform(rot_y(sd * 0.55), (x + sd * 0.6, y + 0.66, zf + 0.12))
                        sc.add(tw(sh), shutters, tex="shutter", bias=0.08)
                r_ = rng.random()
                if r_ < balcony and fl <= 2:
                    bal = sc.add(tw(Mesh.box(1.3, 0.1, 0.7).transform(t=(x, y - 0.06, zf + 0.35))), "pietra", bias=0.1)
                    bars = Mesh.box(1.3, 0.04, 0.04).transform(t=(x, y + 0.75, zf + 0.68))
                    for j in range(9):
                        bars = bars + Mesh.box(0.02, 0.8, 0.02).transform(t=(x - 0.62 + j * 0.155, y + 0.38, zf + 0.68))
                    sc.add(tw(bars), "bordeaux", bal, bias=-0.1)
                    if rng.random() < flowers:
                        _flower_box_local(sc, rng, tw, x, y + 0.1, zf + 0.3, 1.1)
                elif r_ < balcony + flowers * 0.7:
                    _flower_box_local(sc, rng, tw, x, y + 0.06, zf + 0.16, 0.85)
    if door:
        x = rng.uniform(-w / 4, w / 4)
        dr = sc.add(tw(Mesh.box(1.2, 2.2, 0.1).transform(t=(x, 1.1, zf))), "legno", tex="door")
        sc.add(tw(Mesh.cylinder(0.6, 0.6, 0.1, 10).transform(rot_x(math.pi / 2), (x, 2.2, zf - 0.05))), "legno", dr, bias=-0.05)
        sc.add(tw(Mesh.box(1.4, 0.14, 0.45).transform(t=(x, 0.07, zf + 0.2))), "pietra", tex="stone", bias=0.1)
    return body


def _flower_box_local(sc, rng, tw, x, y, z, length):
    planter = Mesh.box(length, 0.2, 0.28).transform(t=(x, y, z))
    sc.add(tw(planter), "muro", tex="terracotta", bias=-0.05)
    leaves, flowers = None, {}
    for k in range(int(length / 0.13)):
        xx = x - length / 2 + 0.07 + k * 0.13
        lf = gem(rng.uniform(0.09, 0.13)).transform(t=(xx, y + rng.uniform(0.1, 0.22), z + rng.uniform(0.0, 0.12)))
        leaves = lf if leaves is None else leaves + lf
        if rng.random() < 0.75:
            col = FLOWERS[int(rng.integers(len(FLOWERS)))]
            fl = gem(rng.uniform(0.05, 0.08)).transform(t=(xx, y + rng.uniform(0.2, 0.36), z + rng.uniform(0.05, 0.18)))
            flowers[col] = fl if col not in flowers else flowers[col] + fl
        if rng.random() < 0.3:
            leaves = leaves + gem(0.07).transform(t=(xx, y - rng.uniform(0.1, 0.35), z + 0.16))
    sc.add(tw(leaves), "basilico", bias=0.05)
    for col, m in flowers.items():
        sc.add(tw(m), col, bias=0.15, outline=False)


# ---------------------------------------------------------------------------
# Alberi, barche, oggetti
# ---------------------------------------------------------------------------

def cypress(sc, pos, h=6.0, r=0.6):
    m = Mesh.cylinder(r, 0.05, h, 7).transform(t=(0, h * 0.12, 0)) + Mesh.sphere(r, 7, 5).transform(s=(1, 1.5, 1), t=(0, h * 0.15, 0))
    sc.add(m.transform(t=pos), "cipresso", bias=0.12, dither=0.9)


def umbrella_pine(sc, pos, h=7.0, r=3.0):
    sc.add(limb(np.add(pos, (0, 0, 0)), np.add(pos, (0.4, h, 0)), 0.25, 0.18, 6), "legno", bias=-0.05)
    crown = Mesh.sphere(r, 10, 5).transform(s=(1, 0.35, 1), t=np.add(pos, (0.4, h + 0.3, 0)))
    sc.add(crown, "prato", tex="grass", bias=0.0)


def olive(sc, rng, pos, s=1.0):
    p = np.asarray(pos, float)
    sc.add(limb(p, p + (0.2 * s, 1.4 * s, 0.1 * s), 0.22 * s, 0.14 * s, 6) + limb(p + (0.2 * s, 1.2 * s, 0), p + (-0.5 * s, 1.9 * s, 0.2 * s), 0.1 * s, 0.07 * s, 5),
           "legno", bias=-0.1)
    crown = None
    for k in range(6):
        c = Mesh.sphere(0.7 * s * rng.uniform(0.7, 1.1), 6, 4).transform(t=p + (rng.uniform(-0.8, 0.8) * s, 2.0 * s + rng.uniform(-0.3, 0.4) * s, rng.uniform(-0.6, 0.6) * s))
        crown = c if crown is None else crown + c
    sc.add(crown, "prato", tex="grass", bias=0.12)


def boat(sc, pos, yaw=0.0, color="bianco", trim="maiolica", s=1.0):
    R = rot_y(yaw)
    tw = lambda m: m.transform(R, pos)
    hull = Mesh.sphere(1.0, 10, 6).transform(s=(0.9 * s, 0.45 * s, 2.6 * s), t=(0, 0.15 * s, 0))
    o = sc.add(tw(hull), color, bias=0.05)
    sc.add(tw(Mesh.box(1.5 * s, 0.12 * s, 4.4 * s).transform(t=(0, 0.35 * s, 0))), trim, o, bias=0.0)
    sc.add(tw(Mesh.box(1.3 * s, 0.05 * s, 4.0 * s).transform(t=(0, 0.42 * s, 0))), "legno", tex="wood", bias=0.1)
    return o


def lights_string(sc, a, b, n=10, sag=0.35):
    a, b = np.asarray(a, float), np.asarray(b, float)
    sc.add(limb(a, b, 0.012, 0.012, 4), "bordeaux", outline=False)
    bulbs = None
    for j in range(n):
        u = j / (n - 1)
        p_ = a + (b - a) * u - np.array([0, math.sin(math.pi * u) * sag, 0])
        bulbs = gem(0.06).transform(t=p_) if bulbs is None else bulbs + gem(0.06).transform(t=p_)
    sc.add(bulbs, "oro", bias=0.55, outline=False)


def laundry(sc, rng, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    sc.add(limb(a, b, 0.012, 0.012, 4), "bordeaux", outline=False)
    L = np.linalg.norm(b - a)
    d = (b - a) / L
    s_ = 0.25
    while s_ < L - 0.3:
        w, h = rng.uniform(0.3, 0.6), rng.uniform(0.4, 0.8)
        c = a + d * (s_ + w / 2)
        colr = ["lino", "tessuto", "azzurro", "limone", "rosa", "maiolica"][int(rng.integers(6))]
        yaw = math.atan2(d[0], d[2]) + math.pi / 2
        sc.add(Mesh.box(w, h, 0.03).transform(rot_y(yaw + rng.uniform(-0.2, 0.2)), (c[0], c[1] - h / 2, c[2])), colr,
               tex="fabric", bias=0.05)
        s_ += w + rng.uniform(0.05, 0.35)


# ---------------------------------------------------------------------------
# Scena "cartolina": base comune
# ---------------------------------------------------------------------------

class Postcard:
    """Base per le scene: elementi fissi costruiti una volta, elementi animati a ogni fotogramma.
    Le sottoclassi definiscono: MOOD, SUN, build_static(sc, rng), dynamic(sc, tt) -> [(head, expr)],
    camera(shot, t, tt, dur) -> Camera3D, e opzionalmente post(img, cam, tt)."""
    MOOD = "tramonto"
    SUN = (0.0, 6.0, -200.0)
    CLOUDS = None
    SEED = 1

    def __init__(self, params, fps=30):
        from scenes.italy import people as P   # noqa: F401
        sc = Scene3D()
        self.build_static(sc, np.random.default_rng(self.SEED))
        self.items, self.nobj = sc.items, sc._obj
        self.shot = params.get("shot", "main")
        self.t0 = float(params.get("t0", 0.0))
        self.dur = float(params.get("duration", 1.0))
        self.fps = fps

    def frame(self, t, tau=None):
        from scenes.italy import people as P
        tt = t + self.t0
        sc = Scene3D()
        sc.items = list(self.items)
        sc._obj = self.nobj + 5000
        sc.cur_dither = 0.15
        faces = self.dynamic(sc, tt) or []
        sc.cur_dither = 0.75
        cam = self.camera(self.shot, t, tt, self.dur)
        img, alpha, z = render(sc, cam, tt, self.MOOD, self.SUN, self.CLOUDS, getattr(self, "HAZE", None))
        self.post(img, cam, tt, alpha, z)
        for head, expr in faces:
            P.draw_face(img, sc, cam, head, expr)
        return img

    def post(self, img, cam, tt, alpha, z):
        pass
