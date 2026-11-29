"""Trastevere al tramonto, versione 3D ricca (nuovo stile).

Vicolo vivo: fioriere di gerani a quasi tutte le finestre, balconi con ringhiere e vasi,
bandiera italiana che sventola, tetti a coppi con grondaie, edicola votiva, bar con tenda
a righe e gente ai tavolini, scooter parcheggiati, bici, gatto, limone in vaso, lucine
tra le case, piccioni, passanti; cielo con nuvole accese dal tramonto e rondini.
La coppia sullo scooter attraversa il vicolo verso la camera.

params.shot:
  "crane"    gru che scende dalla bandiera sui tetti fino alla strada (24 -> 35 mm)
  "closeup"  primo piano a 85 mm su di lei che ride, la bandiera dietro
  "follow"   camera che arretra davanti alla coppia (35 mm)
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.cinecam import Key, Shot
from engine.r3d import Camera3D, Lights, Mesh, Scene3D, limb, rot_x, rot_y, rot_z
from scenes.italy import people as P

W, H = 270, 480
HALF = 2.8
SPEED = 3.0
Z0 = -14.0                                   # scooter a t = 0 (verso +z)
FLAG = (HALF - 0.4, 6.9, -3.0)               # punta dell'asta della bandiera

HIM = P.Look(skin="pelle", skin_bias=-0.02, hair="capelli", hair_style="mossi", shirt="lino", pants="jeans",
             shoes="legno", beard=True, brows=1.3, nose=1.25, sunglasses_on_head=True)
HER = P.Look(skin="pelle", skin_bias=0.06, hair="capelli", hair_style="chignon_foulard", shirt="limone",
             shirt_tex="flowers", pants="limone", shoes="tessuto", earrings=True, lipstick=True, brows=1.0,
             nose=0.9, scarf="tessuto")
WALKERS = [
    (P.Look(skin="pelle", skin_bias=-0.05, hair_style="grigi_chignon", shirt="maiolica", pants="maiolica",
            shoes="legno"), "bread", -0.9, -22.0, 0.6),
    (P.Look(skin="pelle", hair_style="mossi", shirt="tessuto", pants="jeans", shoes="bianco"), None, 1.2, -30.0, -0.8),
    (P.Look(skin="pelle", skin_bias=0.05, hair_style="chignon_foulard", shirt="rosa", pants="rosa", shoes="bianco",
            scarf=None), None, -1.4, -38.0, 0.7),
]
HOUSE_COLORS = ["ocra", "rosa", "muro", "intonaco", "ocra", "rosa", "limone"]
FLOWERS = ["pomodoro", "rosa", "tessuto", "bianco", "pomodoro", "rosa"]


def gem(r):
    return Mesh.sphere(r, 4, 3)


# ---------------------------------------------------------------------------
# Elementi fissi
# ---------------------------------------------------------------------------

def flower_box(sc, x_face, side, y, zc, length, rng):
    planter = Mesh.box(0.28, 0.2, length).transform(t=(x_face - side * 0.16, y, zc))
    o = sc.add(planter, "muro", tex="terracotta", bias=-0.05)
    leaves = None
    flowers = {}
    for k in range(int(length / 0.13)):
        z = zc - length / 2 + 0.07 + k * 0.13
        lf = gem(rng.uniform(0.09, 0.13)).transform(t=(x_face - side * rng.uniform(0.1, 0.3), y + rng.uniform(0.1, 0.22), z))
        leaves = lf if leaves is None else leaves + lf
        if rng.random() < 0.75:
            col = FLOWERS[int(rng.integers(len(FLOWERS)))]
            fl = gem(rng.uniform(0.05, 0.08)).transform(t=(x_face - side * rng.uniform(0.15, 0.36),
                                                            y + rng.uniform(0.2, 0.36), z + rng.uniform(-0.05, 0.05)))
            flowers[col] = fl if col not in flowers else flowers[col] + fl
        if rng.random() < 0.3:                          # ricadenti
            hang = gem(0.07).transform(t=(x_face - side * 0.3, y - rng.uniform(0.1, 0.35), z))
            leaves = leaves + hang
    sc.add(leaves, "basilico", bias=0.05)
    for col, m in flowers.items():
        sc.add(m, col, bias=0.15, outline=False)
    return o


def build_street(seed=5):
    sc = Scene3D()
    rng = np.random.default_rng(seed)
    # selciato a riquadri (per il taglio sul piano vicino) e marciapiedi di pietra
    for z in np.arange(16, -80, -4.0):
        sc.add(Mesh.quad((-HALF, 0, z), (HALF, 0, z), (HALF, 0, z - 4), (-HALF, 0, z - 4)), "pietra", 1, tex="cobbles2",
               bias=-0.3, gain=0.85, outline=False)
    houses = []
    for side in (-1, 1):
        z = 16.0
        hi = 0
        while z > -80:
            L = rng.uniform(4.5, 7.5)
            Hh = rng.uniform(9.5, 14)
            col = HOUSE_COLORS[int(rng.integers(len(HOUSE_COLORS)))]
            x = side * (HALF + 1.5)
            xf = side * HALF
            house = sc.add(Mesh.box(3, Hh, L).transform(t=(x, Hh / 2, z - L / 2)), col, tex="plaster_old",
                           bias=rng.uniform(-0.04, 0.06))
            # zoccolo, marcapiano, cornicione
            sc.add(Mesh.box(3.06, 0.9, L).transform(t=(x, 0.45, z - L / 2)), "pietra", house, tex="stone", bias=-0.05)
            sc.add(Mesh.box(3.12, 0.14, L).transform(t=(x - side * 0.04, 3.05, z - L / 2)), col, house, bias=0.15)
            sc.add(Mesh.box(3.5, 0.28, L).transform(t=(x - side * 0.2, Hh, z - L / 2)), col, house, bias=0.18)
            # tetto a coppi: file di mezze canne di terracotta che sporgono sul vicolo
            roof = None
            for k in range(int(L / 0.24)):
                zz = z - 0.12 - k * 0.24
                cp = Mesh.cylinder(0.1, 0.1, 0.6, 4, caps=False).transform(rot_z(side * math.pi / 2 - side * 0.25),
                                                                           (xf - side * 0.15, Hh + 0.2, zz))
                roof = cp if roof is None else roof + cp
            sc.add(roof, "muro", tex="tile", bias=0.05)
            sc.add(limb((xf - side * 0.55, Hh - 0.08, z), (xf - side * 0.55, Hh - 0.08, z - L), 0.06, 0.06, 5), "rame",
                   bias=-0.05)
            sc.add(limb((xf - side * 0.1, Hh, z - 0.25), (xf - side * 0.1, 0.4, z - 0.25), 0.05, 0.05, 5), "rame", bias=-0.1)
            nwin = max(1, int(L // 1.8))
            for fl in range(1, int(Hh // 3)):
                y = fl * 3.0 + 0.45
                for k in range(nwin):
                    zc = z - (k + 0.5) * L / nwin
                    if rng.random() < 0.55:                    # vetri che riflettono il tramonto
                        win = sc.add(Mesh.box(0.12, 1.35, 0.78).transform(t=(xf, y + 0.68, zc)), "cielo", tex="glass",
                                     bias=0.05)
                    else:                                      # finestra aperta, buio dentro, tenda
                        win = sc.add(Mesh.box(0.12, 1.35, 0.78).transform(t=(xf, y + 0.68, zc)), "bordeaux", bias=-0.15)
                        if rng.random() < 0.6:
                            sc.add(Mesh.box(0.04, 1.1, 0.3).transform(t=(xf - side * 0.07, y + 0.75, zc - 0.22)),
                                   "lino", win, tex="fabric", bias=0.05)
                    sc.add(Mesh.box(0.2, 0.1, 1.0).transform(t=(xf - side * 0.04, y - 0.03, zc)), "pietra", win,
                           tex="stone", bias=0.2)
                    sc.add(Mesh.box(0.16, 0.1, 0.96).transform(t=(xf - side * 0.02, y + 1.4, zc)), "pietra", win,
                           tex="stone", bias=0.1)
                    if rng.random() < 0.85:
                        for sd in (-1, 1):
                            sh = Mesh.box(0.06, 1.38, 0.44).transform(rot_y(side * sd * 0.55),
                                                                      (xf - side * 0.13, y + 0.68, zc + sd * 0.62))
                            sc.add(sh, "persiana", tex="shutter", bias=0.08)
                    r_ = rng.random()
                    if fl <= 2 and r_ < 0.3:                   # balcone con ringhiera e vasi
                        bal = sc.add(Mesh.box(0.7, 0.1, 1.3).transform(t=(xf - side * 0.35, y - 0.06, zc)), "pietra",
                                     bias=0.1)
                        bars = Mesh.box(0.04, 0.04, 1.3).transform(t=(xf - side * 0.68, y + 0.75, zc))
                        for j in range(9):
                            bars = bars + Mesh.box(0.02, 0.8, 0.02).transform(t=(xf - side * 0.68, y + 0.38, zc - 0.62 + j * 0.155))
                        sc.add(bars, "bordeaux", bal, bias=-0.1)
                        flower_box(sc, xf - side * 0.3, side, y + 0.1, zc, 1.1, rng)
                    elif fl <= 3 and r_ < 0.85:                 # fioriera sotto la finestra
                        flower_box(sc, xf, side, y + 0.06, zc, 0.85, rng)
            # piano terra: portone ad arco con gradino; a volte vaso di limone o gatto
            zc = z - L * rng.uniform(0.3, 0.7)
            door = sc.add(Mesh.box(0.1, 2.3, 1.3).transform(t=(xf, 1.15, zc)), "legno", tex="door", bias=0.0)
            sc.add(Mesh.cylinder(0.65, 0.65, 0.1, 10).transform(rot_z(math.pi / 2), (xf + 0.05 * -side, 2.3, zc)), "legno",
                   door, bias=-0.05)
            sc.add(Mesh.box(0.45, 0.14, 1.5).transform(t=(xf - side * 0.2, 0.07, zc)), "pietra", bias=0.1)
            if rng.random() < 0.5:
                pot = sc.add(Mesh.cylinder(0.22, 0.28, 0.5, 8).transform(t=(xf - side * 0.4, 0, zc + 1.1)), "muro",
                             tex="terracotta")
                sc.add(Mesh.sphere(0.45, 7, 5).transform(t=(xf - side * 0.45, 1.05, zc + 1.1)), "basilico", bias=0.05)
                lem = None
                for j in range(7):
                    a = rng.uniform(0, 6.28)
                    p_ = (xf - side * 0.45 + math.cos(a) * 0.38, 1.05 + rng.uniform(-0.25, 0.3), zc + 1.1 + math.sin(a) * 0.38)
                    lem = gem(0.07).transform(t=p_) if lem is None else lem + gem(0.07).transform(t=p_)
                sc.add(lem, "limone", bias=0.25)
            elif rng.random() < 0.4:
                cat = Mesh.sphere(0.16, 6, 4).transform(s=(0.8, 0.7, 1.3), t=(xf - side * 0.25, 0.3, zc))
                cat = cat + Mesh.sphere(0.1, 6, 4).transform(t=(xf - side * 0.3, 0.45, zc + 0.2))
                cat = cat + limb((xf - side * 0.2, 0.25, zc - 0.2), (xf - side * 0.45, 0.2, zc - 0.45), 0.025, 0.02, 4)
                sc.add(cat, "capelli", bias=0.2)
            houses.append((side, z, L, Hh))
            z -= L
            hi += 1
    # edicola votiva sul muro sinistro
    zc = -11.0
    xf = -HALF
    nic = sc.add(Mesh.box(0.2, 1.1, 0.8).transform(t=(xf + 0.1, 3.9, zc)), "pietra", bias=0.15)
    sc.add(Mesh.box(0.06, 0.8, 0.55).transform(t=(xf + 0.2, 3.85, zc)), "maiolica", nic, bias=0.1)
    sc.add(Mesh.sphere(0.09, 6, 4).transform(t=(xf + 0.22, 4.05, zc)), "crema", nic, bias=0.2)
    sc.add(Mesh.box(0.3, 0.08, 0.9).transform(t=(xf + 0.2, 3.3, zc)), "pietra", nic, bias=0.2)
    flower_box(sc, xf + 0.15, -1, 3.38, zc, 0.8, rng)
    sc.add(Mesh.box(0.12, 0.18, 0.12).transform(t=(xf + 0.35, 3.48, zc + 0.3)), "oro", bias=0.5)
    # il bar: tenda a righe, tavolini con tovaglie a quadri
    for j in range(12):
        z0 = -14.5 - j * 0.5
        stripe = Mesh.quad((HALF, 2.75, z0), (HALF, 2.75, z0 - 0.5), (HALF - 1.4, 2.25, z0 - 0.5), (HALF - 1.4, 2.25, z0))
        sc.add(stripe, "tessuto" if j % 2 == 0 else "crema", 2000, tex="fabric", bias=0.08 if j % 2 else 0.0)
    sc.add(Mesh.box(0.04, 0.25, 6.0).transform(t=(HALF - 1.4, 2.13, -17.5)), "tessuto", 2000, bias=-0.1)
    for z in (-15.5, -17.9, -20.1):
        tb = sc.add(Mesh.cylinder(0.4, 0.4, 0.05, 10).transform(t=(1.75, 0.76, z)), "tessuto", bias=0.15)
        sc.add(Mesh.cylinder(0.41, 0.41, 0.26, 10, caps=False).transform(t=(1.75, 0.5, z)), "tessuto", tb, bias=-0.05)
        sc.add(limb((1.75, 0.81, z + 0.1), (1.75, 0.98, z + 0.1), 0.028, 0.04, 6), "salsa", bias=0.25)   # vino rosso
        sc.add(Mesh.cylinder(0.08, 0.08, 0.03, 8).transform(t=(1.6, 0.81, z - 0.12)), "crema", bias=0.3)   # tazzina
    # clienti seduti al bar
    sc.cur_dither = 0.15
    for (z, look, turn) in ((-15.5, P.Look(hair_style="grigi_chignon", shirt="lino", pants="jeans", beard=False, brows=1.4,
                                          nose=1.3), -1.3),
                            (-17.9, P.Look(hair_style="mossi", shirt="maiolica", pants="legno", beard=True, brows=1.2), -1.4)):
        seat = P.T(rot_y(-math.pi / 2 + 0.2), (2.25, 0.5, z))
        P.add_rider(sc, seat, look, "passenger", 0.0, head_turn=turn * 0.3, hands=[np.array([-0.15, 0.32, 0.38]),
                                                                                 np.array([0.12, 0.34, 0.4])])
    sc.cur_dither = 0.75
    # scooter parcheggiati e una bici
    P.add_scooter(sc, P.T(rot_y(0.35), (-1.9, 0, -8.5)), "teal")
    P.add_scooter(sc, P.T(rot_y(-0.3), (-2.0, 0, -19.0)), "pomodoro")
    bike = limb((2.3, 0.35, -7.0), (2.3, 0.95, -6.4), 0.025, 0.025, 4) + limb((2.3, 0.95, -6.4), (2.3, 0.35, -5.9), 0.025, 0.025, 4)
    bike = bike + Mesh.cylinder(0.33, 0.33, 0.04, 12).transform(rot_z(math.pi / 2), (2.32, 0.33, -7.1))
    bike = bike + Mesh.cylinder(0.33, 0.33, 0.04, 12).transform(rot_z(math.pi / 2), (2.32, 0.33, -5.8))
    sc.add(bike, "bordeaux", bias=0.05)
    sc.add(Mesh.box(0.3, 0.25, 0.35).transform(t=(2.3, 1.0, -6.0)), "ocra", bias=0.1)   # cestino con il pane
    # lucine tra le case
    for z in (1.0, -8.0, -17.0, -27.0):
        sc.add(limb((-HALF, 5.6, z), (HALF, 5.5, z - 0.4), 0.012, 0.012, 4), "bordeaux", outline=False)
        bulbs = None
        for j in range(10):
            u = j / 9
            p_ = (-HALF + 2 * HALF * u, 5.6 - 0.1 * u - math.sin(math.pi * u) * 0.35, z - 0.4 * u)
            bulbs = gem(0.06).transform(t=p_) if bulbs is None else bulbs + gem(0.06).transform(t=p_)
        sc.add(bulbs, "oro", bias=0.55, outline=False)
    # fili del bucato
    for (z, y) in ((-5.0, 7.4), (-14.0, 8.0), (-24.0, 7.6), (-36.0, 8.2)):
        sc.add(limb((-HALF, y, z), (HALF, y - 0.05, z), 0.012, 0.012, 4), "bordeaux", outline=False)
        x = -HALF + 0.25
        while x < HALF - 0.3:
            w = rng.uniform(0.3, 0.6)
            h = rng.uniform(0.4, 0.8)
            colr = ["lino", "tessuto", "azzurro", "limone", "rosa", "maiolica"][int(rng.integers(6))]
            sc.add(Mesh.box(w, h, 0.03).transform(rot_y(rng.uniform(-0.2, 0.2)), (x + w / 2, y - h / 2, z)), colr, bias=0.05)
            x += w + rng.uniform(0.05, 0.35)
    # piccioni sul cornicione
    for j in range(5):
        pz = -9.5 - j * 0.35
        pg = Mesh.sphere(0.09, 5, 3).transform(s=(0.8, 0.8, 1.3), t=(-HALF + 0.12, 3.2, pz))
        pg = pg + Mesh.sphere(0.05, 5, 3).transform(t=(-HALF + 0.12, 3.3, pz + 0.1))
        sc.add(pg, "grigi", bias=0.05)
    # in fondo: chiesa con cupola e campanile
    sc.add(Mesh.box(12, 9, 2).transform(t=(0, 4.5, -82)), "intonaco", bias=-0.1)
    sc.add(Mesh.sphere(3.4, 12, 8).transform(s=(1, 1.15, 1), t=(0, 10, -84)), "muro", bias=-0.05)
    sc.add(Mesh.cylinder(0.5, 0.3, 1.6, 8).transform(t=(0, 13.6, -84)), "intonaco")
    sc.add(Mesh.box(2, 17, 2).transform(t=(4.6, 8.5, -81)), "intonaco", bias=-0.05)
    sc.add(Mesh.cylinder(1.3, 0.05, 2.2, 4).transform(t=(4.6, 17, -81)), "muro")
    return sc.items, sc._obj


# ---------------------------------------------------------------------------
# Cielo con nuvole
# ---------------------------------------------------------------------------

CLOUDS = [  # direzione (x, y, z lontani), raggi in pixel, colore base
    ((-30, 60, -200), 70, 12, 0.55), ((40, 75, -200), 60, 10, 0.45), ((5, 42, -200), 90, 9, 0.7),
    ((-60, 40, -200), 50, 8, 0.72), ((70, 50, -200), 55, 9, 0.6), ((-10, 95, -200), 80, 12, 0.38),
    ((30, 110, -200), 60, 10, 0.32),
]


def sky_backdrop(cam: Camera3D, t: float) -> np.ndarray:
    img = np.zeros((H, W, 3), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    sx, sy, sz = cam.project(np.array([2.0, 7.0, -200.0]))         # sole basso in fondo al vicolo
    hx, hy, _ = cam.project(np.array([0.0, 0.0, -400.0]))
    horizon = hy
    v = np.clip((horizon - yy) / 380.0, 0, 1)
    val = 0.98 - 0.86 * v ** 0.8
    d = np.sqrt((xx - sx) ** 2 + ((yy - sy) * 1.3) ** 2)
    val = val + 0.22 * np.clip(1 - d / 95, 0, 1)
    rmp = px.RAMPS["cielo"]
    n = len(rmp)
    t_ = np.clip(val, 0, 1) * (n - 1)
    base = np.floor(t_)
    th = px.BAYER4[yy % 4, xx % 4]
    img[:] = rmp[np.clip(base + ((t_ - base) > th), 0, n - 1).astype(int)]
    # nuvole: banchi allungati, pancia accesa dal sole, bordo superiore più scuro
    for i, (p, rx, ry, tone) in enumerate(CLOUDS):
        cx, cy, cz = cam.project(np.array([p[0] + t * 0.8, p[1], p[2]]))
        if cz <= 0:
            continue
        scale = cam.focal() / 300.0
        for j in range(5):
            ox = (j - 2) * rx * 0.35 * scale
            oy = -abs(j - 2) * ry * 0.25 * scale
            r1, r2 = rx * 0.45 * scale, ry * (1.0 - abs(j - 2) * 0.15) * scale
            m = ((xx - cx - ox) / max(r1, 1)) ** 2 + ((yy - cy - oy) / max(r2, 1)) ** 2 <= 1
            lit = yy > cy + oy + r2 * 0.25
            top = yy < cy + oy - r2 * 0.4
            idx = np.full(m.shape, int(tone * (n - 1)))
            idx = np.where(lit, min(n - 1, idx.max() + 2), np.where(top, max(0, idx.max() - 1), idx))
            img[m] = rmp[idx[m]]
    sun = d < 12
    img[sun] = px.RAMPS["oro"][6]
    img[(d >= 12) & (d < 14)] = px.RAMPS["oro"][5]
    # rondini
    rng = np.random.default_rng(8)
    for k in range(9):
        bx = (rng.uniform(20, 250) + t * 25 * rng.uniform(0.6, 1.2)) % 290 - 10
        by = rng.uniform(40, 200) + 4 * math.sin(t * 3 + k)
        flap = int((t * 9 + k) % 2)
        for dx, dy in ((-2, -1 + flap), (-1, 0), (0, 0), (1, 0), (2, -1 + flap)):
            xi, yi = int(bx + dx), int(by + dy)
            if 0 <= xi < W and 0 <= yi < H:
                img[yi, xi] = px.RAMPS["bordeaux"][1]
    return img


# ---------------------------------------------------------------------------
# Elementi animati
# ---------------------------------------------------------------------------

def add_flag(sc, t):
    """Tricolore che sventola: griglia di quadrati con un'onda che corre lungo il telo."""
    bx, by, bz = FLAG
    pole = limb((HALF - 0.05, 6.1, bz), (bx - 0.9, 7.3, bz), 0.03, 0.03, 5)
    sc.add(pole, "acciaio", bias=0.1)
    ax, ay = bx - 0.9, 7.3
    cols, rows = 9, 4
    Wf, Hf = 1.35, 0.9
    colors = ["basilico", "bianco", "tessuto"]
    for c_ in range(cols):
        u0, u1 = c_ / cols, (c_ + 1) / cols
        def P_(u, v):
            wave = math.sin(u * 5.5 - t * 7.0) * 0.16 * u
            return (ax - u * Wf * 0.95, ay - v * Hf - u * 0.12, bz + wave)
        strip = None
        for r_ in range(rows):
            v0, v1 = r_ / rows, (r_ + 1) / rows
            q = Mesh.quad(P_(u0, v0), P_(u1, v0), P_(u1, v1), P_(u0, v1))
            strip = q if strip is None else strip + q
        sc.add(strip, colors[min(2, int(u0 * 3))], 3000, bias=0.12 if colors[min(2, int(u0 * 3))] != "bianco" else 0.0)


def add_pigeons(sc, t):
    for j in range(4):
        q = (t * 0.7 + j * 0.25) % 1.0
        p_ = (-1.5 + j * 0.8 + q * 2, 3.5 + q * 4 + math.sin(t * 6 + j) * 0.1, -10 + q * 3)
        flap = math.sin(t * 25 + j) * 0.5
        body = Mesh.sphere(0.09, 5, 3).transform(s=(0.8, 0.7, 1.3), t=p_)
        wings = Mesh.box(0.5, 0.02, 0.15).transform(rot_z(flap), p_)
        sc.add(body + wings, "grigi", bias=0.1)


def scooter_base(t):
    zpos = Z0 + SPEED * t
    return np.array([0.15 * math.sin(t * 1.3), 0.0, zpos]), 0.06 * math.sin(t * 1.3)


def shot_camera(shot: str, t: float, dur: float, t0: float = 0.0) -> Camera3D:
    b, _ = scooter_base(t + t0)
    if shot == "crane":
        b0, _ = scooter_base(0)
        b1, _ = scooter_base(dur)
        keys = [Key(0.0, (1.6, 8.6, b1[2] + 6.0), (FLAG[0] - 1.0, 6.6, FLAG[2] - 3.0), 24),
                Key(dur * 0.5, (1.4, 4.2, b1[2] + 5.0), (0.3, 2.6, b0[2] + 4), 28),
                Key(dur, (1.0, 1.4, b1[2] + 3.3), (0.1, 1.75, b1[2] - 0.8), 35)]
        return Shot(keys).at(t)
    if shot == "closeup":
        keys = [Key(0.0, (1.9, 1.95, 4.2), (0.2, 1.88, -0.6), 85),
                Key(dur, (1.55, 1.9, 3.7), (0.2, 1.86, -0.6), 85)]
        return Shot(keys).at(t, offset=b)
    keys = [Key(0.0, (1.15, 1.35, 3.2), (0.05, 1.85, -1.0), 35), Key(dur, (0.75, 1.35, 3.0), (0.05, 1.85, -1.0), 35)]
    return Shot(keys).at(t, offset=b)


class Trastevere3D:
    def __init__(self, params, fps=30):
        self.items, self.nobj = build_street()
        self.shot = params.get("shot", "crane")
        self.t0 = float(params.get("t0", 0.0))          # dove si trova lo scooter all'inizio dell'inquadratura
        self.dur = float(params.get("duration", 3.0))

    def frame(self, t: float, tau=None) -> np.ndarray:
        tt = t + self.t0
        sc = Scene3D()
        sc.items = list(self.items)
        sc._obj = self.nobj + 5000
        base, yaw = scooter_base(tt)
        sc.cur_dither = 0.15                    # personaggi e scooter: colori puliti
        Rs = rot_y(yaw) @ rot_z(0.03 * math.sin(tt * 1.3))
        seat = P.add_scooter(sc, P.T(Rs, base), "azzurro", tt)
        bob = 0.012 * math.sin(tt * 17)
        drv = P.T(Rs, base + Rs @ (seat["seat_front"] + np.array([0, bob, 0])))
        hands = [g - seat["seat_front"] for g in seat["grips"]]
        him = P.add_rider(sc, drv, HIM, "driver", tt, head_turn=0.3 + 0.08 * math.sin(tt * 0.9), head_tilt=-0.05,
                          hands=hands)
        pas = P.T(Rs @ rot_z(-0.12), base + Rs @ (seat["seat_back"] + np.array([0.14, 0.05 + bob * 1.2, 0])))
        her = P.add_rider(sc, pas, HER, "passenger", tt, head_turn=0.55 + 0.12 * math.sin(tt * 1.1), head_tilt=0.05,
                          hands=[np.array([-0.2, 0.28, 0.4]), np.array([0.22, 0.3, 0.42])])
        heads = []
        for (look, carry, x, z, dirz) in WALKERS:
            zz = z + 1.1 * tt * dirz
            R = rot_y(0 if dirz > 0 else math.pi)
            heads.append(P.add_walker(sc, P.T(R, (x, 0, zz)), look, tt * 0.9, carry))
        sc.cur_dither = 0.75
        add_flag(sc, tt)
        add_pigeons(sc, tt)
        cam = shot_camera(self.shot, t, self.dur, self.t0)
        lights = Lights(key=(-0.45, 0.45, 0.75), key_w=0.55, fill=(0.7, 0.2, 0.3), fill_w=0.14,
                        rim=(0.1, 0.25, -1.0), rim_w=1.0, ambient=0.28)
        img, alpha, z = sc.render(cam, lights, sky_backdrop(cam, tt))
        img = haze(img, alpha, z)
        P.draw_face(img, sc, cam, him, {"smile": 0.8, "brow": 0.3, "look": (0.4, 0.2),
                                        "blink": 1.0 if 1.25 < tt % 3 < 1.38 else 0.0})
        P.draw_face(img, sc, cam, her, {"smile": 1.0, "open": 0.8 if (tt % 1.2) > 0.4 else 0.3, "brow": 0.5,
                                        "look": (0.5, -0.2)})
        for h in heads:
            P.draw_face(img, sc, cam, h, {"smile": 0.6})
        return img


def haze(img, alpha, z):
    out = img.copy()
    tint = px.RAMPS["cielo"][6].astype(np.float32)
    for z0, a in ((16, 0.16), (28, 0.3), (48, 0.46)):
        m = alpha & (z > z0)
        out[m] = (img[m].astype(np.float32) * (1 - a) + tint * a).astype(np.uint8)
    return out


def build(params, camera_spec=None, fps=30):
    return Trastevere3D(params, fps)
