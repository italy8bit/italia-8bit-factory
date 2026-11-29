"""D1 - Venezia all'alba: il canale tra i palazzi, la nebbiolina rosa, il ponte ad arco con il
porticato, i pali a strisce. La coppia (la stessa dello scooter) in gondola, il gondoliere coi
baffi a manubrio, la maglia a righe e il cappello di paglia che rema."""
from __future__ import annotations

import math

import numpy as np

from engine.cinecam import Key, Shot
from engine.r3d import Mesh, limb, rot_x, rot_y, rot_z
from scenes.italy import people as P
from scenes.italy import world3d as Wd
from scenes.italy.trastevere3d import HER, HIM

HALF = 5.0
GONDOLIER = P.Look(skin="pelle", skin_bias=-0.06, hair_style="mossi", shirt="bianco", shirt_tex="stripes",
                   pants="bordeaux", shoes="bordeaux", mustache=True, hat="paglia", brows=1.4, nose=1.3)
COLORS = ["rosa", "ocra", "muro", "bianco", "intonaco", "rosa"]


class Venezia(Wd.Postcard):
    MOOD = "alba"
    SUN = (0.0, 10.0, -260.0)
    SEED = 33
    HAZE = ((20, 0.18), (35, 0.32), (55, 0.48), (120, 0.6))

    def build_static(self, sc, rng):
        sc.add(Mesh.quad((-HALF, 0, 30), (HALF, 0, 30), (HALF, 0, -200), (-HALF, 0, -200)), "mare", tex="water", bias=0.05)
        for side in (-1, 1):
            z = 25.0
            while z > -120:
                w = rng.uniform(6, 10)
                h = rng.uniform(10, 16)
                d = 8
                Wd.house(sc, rng, (side * (HALF + d / 2), -0.3, z - w / 2), w, h, d, COLORS[int(rng.integers(len(COLORS)))],
                         yaw=-side * math.pi / 2, flowers=0.5, balcony=0.35, roof="coppi", door=False,
                         shutters="persiana" if rng.random() < 0.6 else "maiolica", floor_h=3.4)
                # gradini sull'acqua e porta d'acqua
                sc.add(Mesh.box(0.6, 0.3, 2.0).transform(t=(side * (HALF - 0.2), 0.15, z - w / 2)), "pietra", tex="stone")
                z -= w + rng.uniform(0, 1.5)
            for k in range(7):                               # pali d'ormeggio a strisce
                zz = 18 - k * 14 + rng.uniform(-2, 2)
                xx = side * (HALF - 0.8)
                sc.add(limb((xx, -0.5, zz), (xx, 3.2, zz), 0.13, 0.13, 6), "maiolica" if k % 2 else "tessuto",
                       tex="striped_pole", bias=0.1)
                sc.add(Mesh.sphere(0.16, 6, 4).transform(t=(xx, 3.3, zz)), "oro", bias=0.2)
        # ponte ad arco con il porticato
        zb = -85.0
        seg = 14
        for k in range(seg):
            a0, a1 = math.pi * k / seg, math.pi * (k + 1) / seg
            x0, x1 = -11 * math.cos(a0), -11 * math.cos(a1)
            y0, y1 = 4.5 * math.sin(a0), 4.5 * math.sin(a1)
            sc.add(Mesh.quad((x0, y0, zb + 3), (x1, y1, zb + 3), (x1, y1 + 1.4, zb + 3), (x0, y0 + 1.4, zb + 3)), "bianco",
                   88, tex="stone", bias=0.1)
            sc.add(Mesh.box(abs(x1 - x0) + 0.1, 0.3, 6).transform(t=((x0 + x1) / 2, (y0 + y1) / 2 + 1.5, zb)), "bianco", 88,
                   tex="stone", bias=0.15)
        for k in range(6):                                   # botteghe del porticato
            x = -6 + k * 2.4
            sc.add(Mesh.box(2.0, 2.6, 5).transform(t=(x, 5.6 + 1.3, zb)), "bianco", 89, tex="plaster_old", bias=0.05)
            sc.add(Mesh.box(1.0, 1.6, 0.1).transform(t=(x, 6.6, zb + 2.55)), "bordeaux", bias=-0.1)
        sc.add(Mesh.box(15, 0.4, 5.6).transform(rot_z(0.0), (0, 8.4, zb)), "muro", tex="tile")
        for side in (-1, 1):
            sc.add(Mesh.box(4, 2.5, 6).transform(t=(side * 12, 1.25, zb)), "bianco", tex="stone")
        # lanterne e panni tra le case
        for zz in (-10.0, -40.0):
            Wd.laundry(sc, rng, (-HALF, 9.0, zz), (HALF, 8.8, zz - 1))
        # campanile in fondo nella foschia
        sc.add(Mesh.box(4, 40, 4).transform(t=(8, 20, -170)), "muro", tex="plaster_old")
        sc.add(Mesh.cylinder(3.0, 0.1, 7, 4).transform(rot_y(math.pi / 4), (8, 40, -170)), "persiana", bias=0.1)

    def dynamic(self, sc, tt):
        gz = 6.0 - 1.3 * tt
        gx = -0.8
        R = rot_y(0.12)
        tw = lambda m: m.transform(R, (gx, 0, gz))
        hull = Mesh.sphere(1.0, 12, 6).transform(s=(0.75, 0.42, 5.4), t=(0, 0.25, 0))
        sc.add(tw(hull), "bordeaux", bias=-0.1)
        sc.add(tw(Mesh.box(1.0, 0.08, 7.6).transform(t=(0, 0.6, 0))), "bordeaux", bias=0.1)
        sc.add(tw(Mesh.box(0.08, 0.9, 0.5).transform(rot_x(-0.3), (0, 1.0, -5.3))), "acciaio", bias=0.3)   # ferro di prua
        sc.add(tw(limb((0, 0.5, 5.0), (0, 1.3, 5.6), 0.06, 0.03, 4)), "bordeaux")
        sc.add(tw(Mesh.box(0.9, 0.25, 1.4).transform(t=(0, 0.65, -0.6))), "tessuto", tex="fabric", bias=0.1)
        # la coppia seduta in gondola
        heads = []
        for look, dz, dx, turn in ((HER, -0.9, 0.18, 0.45), (HIM, -0.3, -0.22, 0.3)):
            seat = P.T(R, (gx + dx, 0.85, gz + dz))
            h = P.add_rider(sc, seat, look, "passenger", tt, head_turn=turn,
                            hands=[np.array([-0.2, 0.32, 0.25]), np.array([0.22, 0.3, 0.28])])
            heads.append((h, {"smile": 1.0, "open": 0.5 if look is HER else 0.0, "look": (0.5, 0.0)}))
        # gondoliere a poppa che rema
        sw = math.sin(tt * 2.6)
        gp = R @ np.array([0.2, 0.62, 4.4]) + np.array([gx, 0, gz])
        oar_top = np.array([-0.35, 1.25, -0.2 + 0.25 * sw])
        g = P.add_walker(sc, P.T(R @ rot_y(math.pi * 0.85), gp), GONDOLIER, 0.0, stride=0,
                         hands=[oar_top + np.array([0, 0.1, 0]), oar_top + np.array([0.05, -0.25, 0.1])], head_turn=-0.6)
        oar_w = P.T(R @ rot_y(math.pi * 0.85), gp)
        sc.add(oar_w(limb(oar_top + np.array([0, 0.3, 0]), np.array([-1.1, -0.6, 0.8 + 0.4 * sw]), 0.04, 0.04, 5)), "legno",
               tex="wood")
        heads.append((g, {"smile": 0.7, "brow": 0.4, "look": (0.6, 0)}))
        # scia della gondola
        wake = None
        for k in range(12):
            p_ = R @ np.array([0.5 * ((-1) ** k), 0.03, 5.5 + k * 0.7]) + np.array([gx, 0, gz])
            w_ = Wd.gem(0.2 + 0.02 * k).transform(s=(1, 0.2, 1), t=p_)
            wake = w_ if wake is None else wake + w_
        sc.add(wake, "bianco", bias=0.2, outline=False)
        return heads

    def camera(self, shot, t, tt, dur):
        gz = 6.0 - 1.3 * tt
        if shot == "close":
            keys = [Key(0.0, (2.6, 1.9, gz - 4.5), (-0.4, 1.6, gz + 1.0), 50),
                    Key(dur, (2.4, 1.9, gz - 3.8), (-0.4, 1.6, gz + 1.2), 50)]
            return Shot(keys).at(t)
        keys = [Key(0.0, (3.4, 2.6, gz - 9.0), (-0.6, 2.4, gz - 30.0), 32),
                Key(dur, (3.0, 2.4, gz - 8.0), (-0.6, 2.4, gz - 30.0), 32)]
        cam = Shot(keys).at(t)
        # il soggetto è la gondola: la camera guarda indietro verso di lei e il ponte in fondo
        return Shot([Key(0.0, (2.8, 2.2, gz - 9.5), (-0.5, 1.5, gz + 3.0), 30),
                     Key(dur, (3.2, 2.3, gz - 9.0), (-0.5, 1.5, gz + 3.0), 30)]).at(t) if shot == "front" else cam


def build(params, camera_spec=None, fps=30):
    return Venezia(params, fps)
