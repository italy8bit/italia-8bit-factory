"""B1 - Positano al tramonto (apertura e chiusura del video, il loop).

Dal terrazzo sotto il pergolato di limoni: una ragazza col cappello di paglia guarda il
paese a cascata sulla scogliera, la chiesa con la cupola di maiolica, la spiaggia con gli
ombrelloni arancioni, una barca che entra nella baia lasciando la scia.
"""
from __future__ import annotations

import math

import numpy as np

from engine.cinecam import Key, Shot
from engine.r3d import Mesh, limb, rot_x, rot_y, rot_z
from scenes.italy import people as P
from scenes.italy import world3d as Wd

COLORS = ["rosa", "ocra", "bianco", "limone", "muro", "intonaco", "bianco", "rosa", "crema"]
GIRL = P.Look(skin="pelle", skin_bias=0.04, hair_style="chignon_foulard", shirt="bianco", pants="bianco",
              shoes="legno", earrings=True, lipstick=True, hat="sole")


def slope_y(x, z):
    """Quota della scogliera del paese (sale verso il fondo e verso destra)."""
    return np.clip((-z - 30) * 0.55 + (x - 2) * 0.35, -2, 60) + 2.0 * np.sin(x * 0.3) * np.clip((-z - 30) / 10, 0, 1)


def dome(sc, pos, r):
    """Cupola di maiolica: spicchi alternati giallo oro e verde."""
    seg = 12
    for k in range(seg):
        a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        v = [np.add(pos, (0, r * 1.15, 0))]
        rings = 4
        for j in range(1, rings + 1):
            ph = math.pi / 2 * j / rings
            for a in (a0, a1):
                v.append(np.add(pos, (r * math.sin(ph) * math.cos(a), r * 1.15 * math.cos(ph), r * math.sin(ph) * math.sin(a))))
        v = np.array(v)
        f = [[0, 1, 2]]
        for j in range(rings - 1):
            a_, b_ = 1 + 2 * j, 2 + 2 * j
            f += [[a_, b_, b_ + 2], [a_, b_ + 2, a_ + 2]]
        sc.add(Mesh(v, np.array(f)), "oro" if k % 2 == 0 else "persiana", 77, bias=0.1 if k % 2 == 0 else 0.15)


class Positano(Wd.Postcard):
    MOOD = "tramonto"
    SUN = (-120.0, 14.0, -260.0)
    SEED = 21
    HAZE = ((70, 0.1), (130, 0.2), (240, 0.35))

    def build_static(self, sc, rng):
        sc.add(Mesh.quad((-400, 0, 40), (400, 0, 40), (400, 0, -700), (-400, 0, -700)), "mare", tex="water", bias=-0.05)
        # scogliera e montagne
        rock = Wd.grid_mesh(-20, 80, -150, -25, 26, 30, lambda X, Z: slope_y(X, Z) - 1.5)
        sc.add(rock, "roccia", tex="rock", bias=-0.05)
        mount = Wd.grid_mesh(-40, 140, -320, -140, 20, 14,
                             lambda X, Z: 55 + 35 * np.sin(X * 0.03) + 20 * np.cos(Z * 0.04) + 0.3 * (X - 40))
        sc.add(mount, "roccia", tex="rock", bias=-0.1)
        for k in range(60):
            x, z = rng.uniform(-30, 130), rng.uniform(-300, -150)
            y = 55 + 35 * math.sin(x * 0.03) + 20 * math.cos(z * 0.04) + 0.3 * (x - 40)
            sc.add(Wd.gem(rng.uniform(3, 6)).transform(s=(1, 0.5, 1), t=(x, y, z)), "prato", tex="grass", bias=-0.05)
        # macchia mediterranea sparsa sulla scogliera
        for k in range(70):
            x, z = rng.uniform(-15, 75), rng.uniform(-140, -28)
            y = float(slope_y(np.array(x), np.array(z)))
            sc.add(Wd.gem(rng.uniform(0.8, 1.8)).transform(s=(1, 0.6, 1), t=(x, y, z)), "prato", tex="grass", bias=0.05)
        # il paese a cascata: file di case sui terrazzamenti
        for row in range(16):
            z = -34 - row * 5.5
            x = -12 + (row % 2) * 2.0
            while x < 40 - row * 0.4:
                w, h, d = rng.uniform(3, 5.5), rng.uniform(3.5, 7), rng.uniform(4, 6)
                y = float(slope_y(np.array(x), np.array(z)))
                if rng.random() < 0.18:
                    x += w + rng.uniform(1, 4)
                    continue
                Wd.house(sc, rng, (x, y - 0.5, z), w, h, d, COLORS[int(rng.integers(len(COLORS)))], yaw=rng.uniform(-0.15, 0.15),
                         flowers=0.35, balcony=0.15, roof="flat" if rng.random() < 0.7 else "coppi", door=False,
                         floor_h=2.6, shutters="persiana" if rng.random() < 0.7 else "maiolica")
                x += w + rng.uniform(0.2, 1.4)
            if row % 3 == 1:                                  # bouganville a cascata
                for k in range(6):
                    xx = rng.uniform(-10, 35)
                    sc.add(Wd.gem(rng.uniform(0.6, 1.1)).transform(t=(xx, float(slope_y(np.array(xx), np.array(z))) + 2, z + 3)),
                           "rosa", bias=0.15)
        # chiesa con la cupola di maiolica
        cx, cz = 4.0, -40.0
        cy = float(slope_y(np.array(cx), np.array(cz)))
        sc.add(Mesh.box(7, 6, 9).transform(t=(cx, cy + 3, cz)), "bianco", tex="plaster_old", bias=0.05)
        sc.add(Mesh.cylinder(2.6, 2.6, 2.2, 12).transform(t=(cx, cy + 6, cz)), "bianco", tex="plaster_old", bias=0.1)
        dome(sc, (cx, cy + 8.2, cz), 2.7)
        sc.add(Mesh.cylinder(0.5, 0.3, 1.2, 8).transform(t=(cx, cy + 11.2, cz)), "bianco", bias=0.1)
        sc.add(Mesh.box(2, 11, 2).transform(t=(cx + 6, cy + 5.5, cz - 2)), "bianco", tex="plaster_old", bias=0.05)
        # spiaggia di ciottoli con gli ombrelloni arancioni
        beach = Wd.grid_mesh(-14, 30, -33, -24, 10, 3, lambda X, Z: 0.15 + (-Z - 24) * 0.12)
        sc.add(beach, "pietra", tex="stone", bias=0.1)
        for r_ in range(2):
            for k in range(9):
                x, z = -10 + k * 4.2 + r_ * 2, -27.5 - r_ * 2.8
                sc.add(limb((x, 0.3, z), (x, 2.2, z), 0.05, 0.05, 4), "legno")
                sc.add(Mesh.cylinder(1.1, 0.05, 0.5, 8).transform(t=(x, 2.0, z)), "pomodoro", tex="fabric", bias=0.1)
                sc.add(Mesh.box(0.7, 0.12, 1.8).transform(t=(x + 0.9, 0.35, z + 0.6)), "crema", bias=0.05)
        # barche ormeggiate
        for (x, z, yaw, col) in ((-18, -40, 0.4, "bianco"), (-24, -48, 0.9, "maiolica"), (22, -22, -0.3, "bianco")):
            Wd.boat(sc, (x, 0, z), yaw, col, "tessuto" if col == "bianco" else "bianco")
        # terrazzo in primo piano: pavimento di maiolica, ringhiera bianca, pergolato con limoni
        sc.add(Mesh.box(10, 0.3, 6).transform(t=(-2, 7.0, 9)), "maiolica", tex="majolica", bias=0.0)
        sc.add(Mesh.box(10, 0.15, 0.25).transform(t=(-2, 8.1, 6.1)), "bianco", bias=0.15)
        for k in range(11):
            sc.add(Mesh.box(0.14, 1.0, 0.14).transform(t=(-7 + k, 7.6, 6.1)), "bianco", bias=0.05)
        for x in (-6.5, -1.0):
            sc.add(limb((x, 7.1, 6.4), (x, 10.6, 6.4), 0.12, 0.12, 6), "bianco", bias=0.05)
        sc.add(limb((-7.5, 10.6, 6.4), (2.0, 10.6, 6.4), 0.1, 0.1, 6), "legno", tex="wood")
        for k in range(6):
            sc.add(limb((-7 + k * 1.6, 10.7, 6.4), (-7 + k * 1.6, 10.7, 12), 0.07, 0.07, 5), "legno", tex="wood")
        leaves, lemons = None, None
        for k in range(150):
            p_ = (rng.uniform(-8, 2), rng.uniform(10.4, 10.9), rng.uniform(5.8, 8.2))
            lf = Wd.gem(rng.uniform(0.05, 0.09)).transform(rot_y(rng.uniform(0, 3)), t=p_, s=(1, 0.5, 1.8))
            leaves = lf if leaves is None else leaves + lf
        for k in range(16):
            p_ = (rng.uniform(-7.5, 1.5), rng.uniform(9.8, 10.2), rng.uniform(5.8, 8))
            lm = Mesh.sphere(0.12, 6, 4).transform(s=(0.85, 1.1, 0.85), t=p_)
            lemons = lm if lemons is None else lemons + lm
        sc.add(leaves, "basilico", tex="grass", bias=0.05)
        sc.add(lemons, "limone", bias=0.2)
        for k in range(3):                                   # vasi di gerani sul terrazzo
            Wd.flower_box(sc, rng, -6 + k * 3.5, 7.25, 6.6, 1.2)

    def dynamic(self, sc, tt):
        # barca che entra nella baia con la scia
        bx, bz = -30 + 4.0 * tt, -70 + 2.5 * tt
        Wd.boat(sc, (bx, 0, bz), 2.1, "bianco", "maiolica", 1.3)
        wake = None
        for k in range(14):
            for sd in (-1, 1):
                p_ = (bx - 1.6 * k * 0.85 + sd * 0.25 * k, 0.05, bz - 1.0 * k * 0.55)
                g = Wd.gem(0.35 + 0.03 * k).transform(s=(1, 0.2, 1), t=p_)
                wake = g if wake is None else wake + g
        sc.add(wake, "bianco", bias=0.25, outline=False)
        head = P.add_walker(sc, P.T(rot_y(math.pi + 0.4), (-4.6, 7.15, 7.2)), GIRL, 0.0,
                            hands=[np.array([-0.25, 1.0, 0.35]), np.array([0.3, 1.05, 0.38])], head_turn=0.5, stride=0)
        return [(head, {"smile": 0.9, "look": (0.6, 0.0)})]

    def camera(self, shot, t, tt, dur):
        # mira sul paese, dolly lento in avanti dal fondo del terrazzo
        keys = [Key(-1.2, (-5.6, 9.9, 12.6), (-4.0, 9.0, -45.0), 30),
                Key(0.0, (-5.2, 9.8, 12.0), (-3.6, 8.8, -45.0), 30),
                Key(1.2, (-4.8, 9.7, 11.4), (-3.2, 8.6, -45.0), 31)]
        return Shot(keys, "linear").at(tt)

    def post(self, img, cam, tt, alpha, z):
        Wd.sun_glitter(img, cam, self.SUN, None, self.MOOD, tt, width=14)


def build(params, camera_spec=None, fps=30):
    return Positano(params, fps)
