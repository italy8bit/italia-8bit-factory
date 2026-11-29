"""PROTOTIPO nuovo stile: la coppia sullo scooter nei vicoli di Trastevere al tramonto.

Tutto in 3D low-poly (motore r3d) renderizzato a 270x480: vicolo con case, finestre, persiane,
balconi, panni stesi, tavolini; la coppia in piano medio, la camera li accompagna all'indietro.
Facce in pixel con espressioni (lei ride, lui sorride e guarda in camera, un occhiolino).
"""
from __future__ import annotations

import math

import numpy as np

from engine import px
from engine.r3d import Camera3D, Lights, Mesh, Scene3D, limb, rot_x, rot_y, rot_z
from scenes.italy import people as P

W, H = 270, 480
SPEED = 3.2                                  # m/s verso la camera (+z)
SKY_TOP, SKY_HOR = px.RAMPS["cielo"], None

HIM = P.Look(skin="pelle", skin_bias=-0.02, hair="capelli", hair_style="mossi", shirt="lino", pants="jeans",
             shoes="legno", beard=True, brows=1.3, nose=1.25, sunglasses_on_head=True)
HER = P.Look(skin="pelle", skin_bias=0.06, hair="capelli", hair_style="chignon_foulard", shirt="limone",
             shirt_tex="flowers", pants="limone", shoes="tessuto", earrings=True, lipstick=True, brows=1.0,
             nose=0.9, scarf="tessuto")

HOUSE_COLORS = ["ocra", "rosa", "muro", "intonaco", "ocra", "rosa"]


def build_street(seed=3):
    """Elementi fissi del vicolo (lista di Item da riusare a ogni fotogramma)."""
    sc = Scene3D()
    rng = np.random.default_rng(seed)
    half = 2.6
    # selciato
    sc.add(Mesh.quad((-half, 0, 12), (half, 0, 12), (half, 0, -70), (-half, 0, -70)), "pietra", tex="cobbles", bias=-0.3,
           gain=0.85)
    sc.add(Mesh.quad((-half - 0.6, 0.01, 12), (-half, 0.01, 12), (-half, 0.01, -70), (-half - 0.6, 0.01, -70)),
           "pietra", bias=0.15)
    for side in (-1, 1):
        z = 12.0
        while z > -70:
            L = rng.uniform(4.5, 8)
            Hh = rng.uniform(9, 14)
            col = HOUSE_COLORS[int(rng.integers(len(HOUSE_COLORS)))]
            x = side * (half + 1.5)
            house = sc.add(Mesh.box(3, Hh, L).transform(t=(x, Hh / 2, z - L / 2)), col, tex="plaster",
                           bias=rng.uniform(-0.05, 0.08))
            # cornicione
            sc.add(Mesh.box(3.3, 0.3, L).transform(t=(x - side * 0.15, Hh, z - L / 2)), col, house, bias=0.15)
            xf = side * half                                     # facciata sul vicolo
            nwin = max(1, int(L // 1.9))
            for fl in range(1, int(Hh // 3)):
                y = fl * 3.0 + 0.4
                for k in range(nwin):
                    zc = z - (k + 0.5) * L / nwin
                    win = sc.add(Mesh.box(0.12, 1.3, 0.75).transform(t=(xf, y + 0.65, zc)), "bordeaux", bias=-0.1)
                    sc.add(Mesh.box(0.16, 0.12, 0.95).transform(t=(xf - side * 0.03, y - 0.02, zc)), "pietra", win,
                           bias=0.2)
                    if rng.random() < 0.85:                        # persiane verdi aperte
                        for sd in (-1, 1):
                            sh = Mesh.box(0.06, 1.35, 0.42).transform(rot_y(side * sd * 0.5),
                                                                      (xf - side * 0.12, y + 0.66, zc + sd * 0.6))
                            sc.add(sh, "persiana", bias=0.05)
                    if fl == 1 and rng.random() < 0.35:            # balconcino con ringhiera e gerani
                        bal = sc.add(Mesh.box(0.55, 0.08, 1.1).transform(t=(xf - side * 0.28, y - 0.05, zc)), "pietra")
                        sc.add(Mesh.box(0.04, 0.5, 1.1).transform(t=(xf - side * 0.54, y + 0.22, zc)), "bordeaux", bal,
                               bias=-0.1)
                        for j in range(3):
                            sc.add(Mesh.sphere(0.12, 6, 4).transform(t=(xf - side * 0.4, y + 0.55, zc - 0.35 + j * 0.35)),
                                   "pomodoro", bias=0.1)
            # piano terra: portone ad arco
            if rng.random() < 0.7:
                zc = z - L * rng.uniform(0.3, 0.7)
                sc.add(Mesh.box(0.1, 2.3, 1.3).transform(t=(xf, 1.15, zc)), "legno", tex="wood", bias=-0.1)
                sc.add(Mesh.cylinder(0.65, 0.65, 0.1, 10).transform(rot_z(math.pi / 2), (xf + 0.05 * -side, 2.3, zc)),
                       "legno", bias=-0.05)
            z -= L
    # tavolini del bar con tovaglie a quadri (lato destro)
    for z in (4.0, -2.0, -9.0):
        tb = sc.add(Mesh.cylinder(0.42, 0.42, 0.06, 10).transform(t=(1.75, 0.75, z)), "tessuto", bias=0.15)
        sc.add(Mesh.cylinder(0.43, 0.43, 0.28, 10, caps=False).transform(t=(1.75, 0.48, z)), "tessuto", tb, bias=-0.05)
        sc.add(limb((1.75, 0, z), (1.75, 0.5, z), 0.03, 0.03, 5), "bordeaux")
        for sd in (-1, 1):
            ch = sc.add(Mesh.box(0.38, 0.06, 0.38).transform(t=(1.75, 0.45, z + sd * 0.62)), "legno")
            sc.add(Mesh.box(0.38, 0.5, 0.05).transform(t=(1.75, 0.72, z + sd * 0.8)), "legno", ch)
        sc.add(limb((1.65, 0.81, z), (1.65, 0.96, z), 0.03, 0.04, 6), "oro", bias=0.2)   # calice di vino
    # edera e lampione a muro
    for k in range(40):
        p = (-half + 0.08, rng.uniform(1.5, 6.5), rng.uniform(-4, 6))
        sc.add(Mesh.sphere(rng.uniform(0.18, 0.32), 6, 4).transform(t=p), "basilico", bias=rng.uniform(-0.1, 0.15))
    for z in (2.0, -14.0):
        arm = sc.add(limb((-half, 5.4, z), (-half + 0.7, 5.5, z), 0.03, 0.03, 5), "bordeaux")
        sc.add(Mesh.box(0.3, 0.42, 0.3).transform(t=(-half + 0.75, 5.15, z)), "oro", arm, bias=0.35)
    # fili del bucato con panni colorati
    for (z, y) in ((-3.0, 6.5), (-11.0, 7.2), (-20.0, 6.8), (-31.0, 7.4)):
        sc.add(limb((-half, y, z), (half, y - 0.05, z), 0.012, 0.012, 4), "bordeaux", outline=False)
        x = -half + 0.25
        while x < half - 0.3:
            w = rng.uniform(0.3, 0.6)
            h = rng.uniform(0.4, 0.8)
            colr = ["lino", "tessuto", "azzurro", "limone", "rosa", "maiolica"][int(rng.integers(6))]
            sc.add(Mesh.box(w, h, 0.03).transform(rot_y(rng.uniform(-0.2, 0.2)), (x + w / 2, y - h / 2, z)), colr,
                   bias=0.05)
            x += w + rng.uniform(0.05, 0.35)
    # in fondo al vicolo: chiesa con cupola e campanile in controluce
    sc.add(Mesh.box(10, 9, 2).transform(t=(0, 4.5, -72)), "muro", bias=-0.15)
    sc.add(Mesh.sphere(3.2, 10, 7).transform(s=(1, 1.1, 1), t=(0, 10, -74)), "muro", bias=-0.1)
    sc.add(Mesh.box(1.8, 15, 1.8).transform(t=(4.2, 7.5, -71)), "intonaco", bias=-0.1)
    return sc.items, sc._obj


def sky_backdrop(cam: Camera3D, sun_world=(0.6, 3.5, -90)) -> np.ndarray:
    """Cielo al tramonto con dithering ordinato e il sole basso in fondo al vicolo."""
    img = np.zeros((H, W, 3), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    sx, sy, _ = cam.project(np.array(sun_world))
    horizon = sy + 20
    v = np.clip((horizon - yy) / 320.0, 0, 1)
    val = 0.98 - 0.86 * v ** 0.8
    d = np.sqrt((xx - sx) ** 2 + ((yy - sy) * 1.3) ** 2)
    val = val + 0.22 * np.clip(1 - d / 90, 0, 1)
    rmp = px.RAMPS["cielo"]
    n = len(rmp)
    t_ = np.clip(val, 0, 1) * (n - 1)
    base = np.floor(t_)
    th = px.BAYER4[yy % 4, xx % 4]
    idx = np.clip(base + ((t_ - base) > th), 0, n - 1).astype(int)
    img[:] = rmp[idx]
    sun = d < 13
    img[sun] = px.RAMPS["oro"][6]
    img[(d >= 13) & (d < 15)] = px.RAMPS["oro"][5]
    return img


class ProtoScooter:
    def __init__(self, params, fps=30):
        self.items, self.nobj = build_street()
        self.fps = fps

    def frame(self, t: float, tau=None) -> np.ndarray:
        zpos = -6.0 + SPEED * t                         # posizione dello scooter
        sc = Scene3D()
        sc.items = list(self.items)
        sc._obj = self.nobj
        # leggera curva e inclinazione
        yaw = 0.06 * math.sin(t * 1.4)
        Rs = rot_y(yaw) @ rot_z(0.03 * math.sin(t * 1.4))
        base = np.array([0.15 * math.sin(t * 1.4), 0.0, zpos])
        to_s = P.T(Rs, base)
        seat = P.add_scooter(sc, to_s, "azzurro", t)
        bob = 0.012 * math.sin(t * 17)
        drv = P.T(Rs, base + Rs @ (seat["seat_front"] + np.array([0, bob, 0])))
        hands = [g - seat["seat_front"] for g in seat["grips"]]
        him = P.add_rider(sc, drv, HIM, "driver", t, head_turn=0.3 + 0.08 * math.sin(t * 0.9), head_tilt=-0.05,
                          hands=hands)
        pas = P.T(Rs @ rot_z(-0.12), base + Rs @ (seat["seat_back"] + np.array([0.14, 0.05 + bob * 1.2, 0])))
        her_hands = [np.array([-0.2, 0.28, 0.4]), np.array([0.22, 0.3, 0.42])]   # sui fianchi di lui
        her = P.add_rider(sc, pas, HER, "passenger", t, head_turn=0.55 + 0.12 * math.sin(t * 1.1), head_tilt=0.05,
                          hands=her_hands)
        # camera che arretra con loro, leggermente di lato e un po' più bassa delle teste
        orbit = 1.15 - 0.4 * t / 2.0
        target = base + np.array([0.05, 1.85, -1.0])
        eye = base + np.array([orbit, 1.35, 3.2])
        cam = Camera3D(tuple(eye), tuple(target), fov=50)
        lights = Lights(key=(-0.45, 0.45, 0.75), key_w=0.55, fill=(0.7, 0.2, 0.3), fill_w=0.14,
                        rim=(0.1, 0.25, -1.0), rim_w=0.9, ambient=0.28)
        bg = sky_backdrop(cam)
        img, alpha, z = sc.render(cam, lights, bg)
        img = haze(img, alpha, z)
        P.draw_face(img, sc, cam, him, {"smile": 0.8, "brow": 0.3, "look": (0.4, 0.2),
                                        "blink": 1.0 if 1.25 < t < 1.38 else 0.0})
        P.draw_face(img, sc, cam, her, {"smile": 1.0, "open": 0.8 if (t % 1.2) > 0.4 else 0.3, "brow": 0.5,
                                        "look": (0.5, -0.2)})
        return img


def haze(img, alpha, z):
    """Prospettiva aerea a gradini: oltre 14 m i colori si scaldano verso il cielo (piani di profondità)."""
    out = img.copy()
    tint = px.RAMPS["cielo"][6].astype(np.float32)
    for z0, a in ((14, 0.18), (26, 0.32), (45, 0.48)):
        m = alpha & (z > z0)
        out[m] = (img[m].astype(np.float32) * (1 - a) + tint * a).astype(np.uint8)
    return out


def build(params, camera_spec=None, fps=30):
    return ProtoScooter(params, fps)
