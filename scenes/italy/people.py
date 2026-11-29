"""Personaggi e mezzi low-poly per "How Italy must feel like" (motore r3d).

Stile: proporzioni da cartone (testa grande, collo lungo, braccia a cilindro, mani a pallina),
volumi a facce piatte, facce disegnate in pixel con espressioni. Fattezze italiane, personaggi
originali: ognuno ha una sagoma riconoscibile.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from engine import px
from engine.r3d import Camera3D, Mesh, Scene3D, limb, norm, rot_x, rot_y, rot_z


def T(R, t):
    """Trasformazione composta: restituisce funzione che porta punti/mesh locali nel mondo."""
    R = np.asarray(R, float)
    t = np.asarray(t, float)

    def f(x):
        if isinstance(x, Mesh):
            return x.transform(R, t)
        return np.asarray(x, float) @ R.T + t
    return f


# ---------------------------------------------------------------------------
# Personaggi
# ---------------------------------------------------------------------------

@dataclass
class Look:
    skin: str = "pelle"
    skin_bias: float = 0.0
    hair: str = "capelli"
    hair_style: str = "mossi"          # mossi | chignon_foulard | corti | grigi_chignon
    shirt: str = "lino"
    shirt_tex: str | None = None
    pants: str = "jeans"
    shoes: str = "legno"
    beard: bool = False
    earrings: bool = False
    lipstick: bool = False
    brows: float = 1.0                 # spessore sopracciglia
    nose: float = 1.0                  # naso "importante"
    scarf: str | None = None
    sunglasses_on_head: bool = False


@dataclass
class Head:
    center: np.ndarray
    R: np.ndarray
    r: float
    look: Look


def add_head(sc: Scene3D, to_world, center, R_head, look: Look, t=0.0) -> Head:
    """Testa sfaccettata + orecchie + capelli. Restituisce i dati per disegnare la faccia."""
    obj = sc.new_obj()
    r = 0.15
    R_head = np.asarray(R_head) * 1.18                 # testa grande da cartone
    Rw = to_world.__closure__[0].cell_contents if False else None
    hw = lambda m: to_world(m.transform(R_head, center))
    head = Mesh.sphere(r, 9, 7).transform(s=(0.92, 1.08, 0.95))
    jaw = Mesh.sphere(r * 0.8, 8, 5).transform(s=(0.9, 0.7, 0.85), t=(0, -0.07, 0.02))
    sc.add(hw(head + jaw), look.skin, obj, bias=look.skin_bias)
    for sd in (-1, 1):
        ear = Mesh.sphere(0.035, 6, 4).transform(s=(0.6, 1.0, 0.8), t=(sd * 0.135, -0.005, -0.005))
        sc.add(hw(ear), look.skin, obj, bias=look.skin_bias - 0.05)
    nose = Mesh.sphere(0.03 * look.nose, 6, 4).transform(s=(0.8, 1.2, 1.1), t=(0, -0.015, 0.142))
    sc.add(hw(nose), look.skin, obj, bias=look.skin_bias + 0.03)
    hobj = sc.new_obj()
    rng = np.random.default_rng(hash(look.hair_style) % 1000)
    if look.hair_style == "mossi":
        # ciocche mosse nere: calotta + ciuffo in avanti + basette
        cap = Mesh.sphere(r * 1.04, 9, 6).transform(s=(0.97, 0.62, 1.0), t=(0, 0.075, -0.02))
        sc.add(hw(cap), look.hair, hobj)
        for k in range(14):
            a = rng.uniform(0, 2 * math.pi)
            el = rng.uniform(0.1, 0.9)
            p = np.array([math.cos(a) * math.sin(el) * 0.14, 0.06 + math.cos(el) * 0.1, math.sin(a) * math.sin(el) * 0.14])
            if p[2] > 0.08 and p[1] < 0.1:
                continue
            sc.add(hw(Mesh.sphere(0.045, 6, 4).transform(t=p)), look.hair, hobj, bias=0.03 * (k % 3))
        quiff = Mesh.sphere(0.07, 7, 5).transform(s=(1.3, 0.7, 0.9), t=(0.03, 0.16, 0.08))
        sc.add(hw(quiff), look.hair, hobj, bias=0.06)
        for sd in (-1, 1):
            sb = Mesh.box(0.02, 0.07, 0.05).transform(t=(sd * 0.132, 0.0, 0.03))
            sc.add(hw(sb), look.hair, hobj)
        if look.sunglasses_on_head:
            gl = Mesh.box(0.2, 0.035, 0.04).transform(t=(0, 0.15, 0.1)) + \
                Mesh.box(0.08, 0.04, 0.02).transform(t=(-0.05, 0.13, 0.13)) + \
                Mesh.box(0.08, 0.04, 0.02).transform(t=(0.05, 0.13, 0.13))
            sc.add(hw(gl), "bordeaux", sc.new_obj(), bias=-0.1)
    elif look.hair_style == "chignon_foulard":
        cap = Mesh.sphere(r * 1.05, 9, 6).transform(s=(1.0, 0.7, 1.02), t=(0, 0.06, -0.025))
        sc.add(hw(cap), look.hair, hobj)
        bun = Mesh.sphere(0.07, 7, 5).transform(t=(0, 0.07, -0.16))
        sc.add(hw(bun), look.hair, hobj, bias=0.05)
        for sd in (-1, 1):                              # ciocche ai lati
            lk = Mesh.sphere(0.045, 6, 4).transform(s=(0.6, 1.6, 0.8), t=(sd * 0.13, -0.04, 0.03))
            sc.add(hw(lk), look.hair, hobj)
        if look.scarf:                                  # fascia del foulard + code al vento
            band = Mesh.cylinder(0.158, 0.155, 0.045, 10, caps=False).transform(rot_x(-0.35), (0, 0.075, -0.01))
            sobj = sc.new_obj()
            sc.add(hw(band), look.scarf, sobj, bias=0.05)
            for k in range(2):
                wave = math.sin(t * 14 + k * 1.3) * 0.04
                tail = Mesh.box(0.05, 0.012, 0.22).transform(rot_x(0.25 + wave * 3) @ rot_y(0.3 * (k - 0.5)),
                                                             (0.03 * (k - 0.5) * 2, 0.06 + wave, -0.24 - 0.04 * k))
                sc.add(hw(tail), look.scarf, sobj, bias=-0.05 * k)
    elif look.hair_style == "grigi_chignon":
        cap = Mesh.sphere(r * 1.05, 9, 6).transform(s=(1.0, 0.7, 1.02), t=(0, 0.06, -0.025))
        sc.add(hw(cap), "grigi", hobj, bias=0.1)
        bun = Mesh.sphere(0.07, 7, 5).transform(t=(0, 0.17, -0.06))
        sc.add(hw(bun), "grigi", hobj, bias=0.15)
    if look.beard:
        stub = Mesh.sphere(r * 0.84, 8, 5).transform(s=(0.95, 0.72, 0.9), t=(0, -0.075, 0.018))
        sc.add(hw(stub), look.skin, obj, bias=look.skin_bias - 0.14, outline=False)
    if look.earrings:
        for sd in (-1, 1):
            ring = Mesh.sphere(0.018, 6, 4).transform(t=(sd * 0.14, -0.055, 0.0))
            sc.add(hw(ring), "oro", sc.new_obj(), bias=0.15)
    cw = to_world(np.asarray(center, float))
    Rw = _world_R(to_world) @ R_head
    return Head(cw, Rw / 1.18, r * 1.18, look)


def _world_R(to_world):
    o = to_world(np.zeros(3))
    return np.stack([to_world(np.array([1.0, 0, 0])) - o, to_world(np.array([0, 1.0, 0])) - o,
                     to_world(np.array([0, 0, 1.0])) - o], 1)


def add_rider(sc: Scene3D, to_world, look: Look, pose: str = "driver", t: float = 0.0, head_turn=0.0,
              head_tilt=0.0, hands=None) -> Head:
    """Persona seduta sullo scooter. Origine: punto del sedile; guarda verso +z."""
    o_shirt = sc.new_obj()
    lean = 0.12 if pose == "driver" else 0.05
    Rt = rot_x(lean)
    tw = lambda m: to_world(m.transform(Rt))
    # bacino e busto (tronco di cono a 6 facce, spalle larghe)
    hips = Mesh.box(0.34, 0.14, 0.26).transform(t=(0, 0.06, 0))
    sc.add(to_world(hips), look.pants, sc.new_obj())
    torso = Mesh.cylinder(0.16, 0.2, 0.5, 6).transform(s=(1.0, 1.0, 0.72), t=(0, 0.1, 0))
    sc.add(tw(torso), look.shirt, o_shirt, tex=look.shirt_tex)
    collar = Mesh.cylinder(0.11, 0.08, 0.05, 6).transform(t=(0, 0.6, 0.01))
    sc.add(tw(collar), look.shirt, o_shirt, bias=0.08)
    neck = limb((0, 0.6, 0.0), (0, 0.76, 0.01), 0.052, 0.048, 6)
    sc.add(tw(neck), look.skin, sc.new_obj(), bias=look.skin_bias - 0.08)
    Rh = rot_y(head_turn) @ rot_x(head_tilt)
    hc = Rt @ np.array([0, 0.9, 0.02])
    head = add_head(sc, to_world, hc, Rt @ Rh, look, t)
    # braccia
    shoulder = [Rt @ np.array([sd * 0.22, 0.55, 0.0]) for sd in (-1, 1)]
    if hands is None:
        hands = [np.array([-0.3, 0.42, 0.5]), np.array([0.3, 0.42, 0.5])]
    o_arm = sc.new_obj()
    for k, sd in enumerate((-1, 1)):
        sh, hd = shoulder[k], hands[k]
        elbow = (sh + hd) / 2 + np.array([sd * 0.08, -0.1, -0.02])
        sc.add(to_world(Mesh.sphere(0.075, 7, 5).transform(t=sh)), look.shirt, o_shirt, tex=look.shirt_tex)
        sc.add(to_world(limb(sh, elbow, 0.062, 0.055, 6)), look.shirt, o_shirt, tex=look.shirt_tex, bias=-0.03)
        sc.add(to_world(limb(elbow, hd, 0.045, 0.04, 6)), look.skin, o_arm, bias=look.skin_bias)
        sc.add(to_world(Mesh.sphere(0.055, 7, 5).transform(t=hd)), look.skin, o_arm, bias=look.skin_bias + 0.05)
    if look.pants == look.shirt:                       # vestito: gonna sopra le cosce
        skirt = Mesh.cylinder(0.2, 0.27, 0.36, 8).transform(rot_x(math.pi / 2 - 0.15), (0, 0.1, -0.02))
        sc.add(to_world(skirt), look.shirt, o_shirt, tex=look.shirt_tex, bias=-0.04)
    # gambe sedute
    o_leg = sc.new_obj()
    for sd in (-1, 1):
        hip = np.array([sd * 0.1, 0.05, 0.02])
        knee = np.array([sd * 0.17, 0.1, 0.4]) if pose == "driver" else np.array([sd * 0.2, 0.02, 0.3])
        foot = np.array([sd * 0.16, -0.36, 0.44]) if pose == "driver" else np.array([sd * 0.24, -0.32, 0.12])
        sc.add(to_world(limb(hip, knee, 0.08, 0.065, 6)), look.pants if look.pants != look.shirt else look.skin, o_leg,
               bias=0 if look.pants != look.shirt else look.skin_bias)
        sc.add(to_world(limb(knee, foot, 0.06, 0.05, 6)), look.pants if pose == "driver" else look.skin, o_leg,
               bias=-0.04 if pose == "driver" else look.skin_bias)
        sc.add(to_world(Mesh.box(0.09, 0.07, 0.2).transform(t=foot + np.array([0, -0.02, 0.05]))), look.shoes,
               sc.new_obj())
    return head


# ---------------------------------------------------------------------------
# Faccia in pixel (decalcomania proiettata sulla testa)
# ---------------------------------------------------------------------------

INK = px.hx("#2a1018")
WHITE = px.hx("#fffaf2")


def _put(img, x, y, col):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]:
        img[y, x] = col


def _blob(img, cx, cy, rx, ry, col, mask_fn=None):
    for yy in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
        for xx in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
            if ((xx + 0.5 - cx) / max(rx, 0.5)) ** 2 + ((yy + 0.5 - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                if mask_fn is None or mask_fn(xx, yy):
                    _put(img, xx, yy, col)


def draw_face(img, sc: Scene3D, cam: Camera3D, head: Head, expr: dict) -> None:
    """Occhi grandi col bianco, sopracciglia folte, bocca. expr: smile, open, blink, brow, look (dx,dy)."""
    e, r_, u_, f_ = cam.basis()
    to_cam = norm(e - head.center)
    fwd = head.R @ np.array([0, 0, 1.0])
    facing = float(fwd @ to_cam)
    if facing < 0.15:
        return
    def P(lp):
        w = head.center + head.R @ np.asarray(lp, float)
        x, y, z = cam.project(w)
        return x, y, z
    cx, cy, cz = P((0, 0, 0))
    scale = cam.focal() * head.r / cz                  # raggio della testa in pixel
    s = scale / 14.0                                    # 1.0 = testa da 14 px di raggio
    look = expr.get("look", (0.0, 0.0))
    skin_dark = px.RAMPS[head.look.skin][1]
    lip = px.hx("#b03a3a") if head.look.lipstick else px.RAMPS[head.look.skin][2]
    hair_col = px.RAMPS[head.look.hair if head.look.hair_style != "grigi_chignon" else "grigi"][1]
    blink = expr.get("blink", 0.0)
    for sd in (-1, 1):
        ex, ey, _ = P((sd * 0.055, 0.012, 0.135))
        w_ = 3.2 * s * (0.6 + 0.4 * facing)
        h_ = 2.6 * s * (1 - blink)
        if h_ >= 0.8:
            _blob(img, ex, ey, w_, h_, WHITE)
            _blob(img, ex + look[0] * s + 0.3 * sd, ey + look[1] * s + 0.3, 1.5 * s, 2.0 * s * (1 - blink), px.hx("#3a1e14"))
            _blob(img, ex + look[0] * s + 0.3 * sd, ey + look[1] * s + 0.5, 0.8 * s, 1.1 * s, INK)
            _put(img, ex + look[0] * s - 0.6 + 0.3 * sd, ey + look[1] * s - 0.6, WHITE)
            for k in range(-int(w_), int(w_) + 1):                   # palpebra superiore scura
                _put(img, ex + k, ey - h_ + 0.3, INK)
        else:
            for k in range(-int(w_), int(w_) + 1):
                _put(img, ex + k, ey + 0.5, INK)
        # sopracciglio folto, inclinato secondo l'espressione
        bx, by, _ = P((sd * 0.058, 0.058, 0.13))
        brow = expr.get("brow", 0.0)
        bw = 3.8 * s
        th = max(1, int(round(1.6 * s * head.look.brows)))
        for k in range(-int(bw), int(bw) + 1):
            tilt = (k * sd) * 0.18 * brow
            for j in range(th):
                _put(img, bx + k, by - j + tilt - brow * 1.2, hair_col)
    # naso: ombra laterale + narici
    nx, ny, _ = P((0, -0.03, 0.15))
    _put(img, nx - 1, ny + 1, skin_dark)
    _put(img, nx + 1, ny + 1, skin_dark)
    # bocca
    mx, my, _ = P((0, -0.085, 0.13))
    mw = 3.5 * s
    smile = expr.get("smile", 0.5)
    opened = expr.get("open", 0.0)
    if opened > 0.2:
        _blob(img, mx, my + 0.5, mw * 0.9, 1.4 * s * opened + 1, px.hx("#5c1f2e"))
        for k in range(-int(mw * 0.6), int(mw * 0.6) + 1):
            _put(img, mx + k, my - 0.6 * s * opened, WHITE)
    for k in range(-int(mw), int(mw) + 1):
        curve = -smile * (k / max(mw, 1)) ** 2 * 1.6 * s
        _put(img, mx + k, my + curve + (0 if opened <= 0.2 else -1.4 * s * opened), lip if head.look.lipstick else INK)
    if head.look.lipstick:
        for k in range(-int(mw * 0.7), int(mw * 0.7) + 1):
            _put(img, mx + k, my + 1, lip)
    # guance rosate quando sorride
    if smile > 0.6:
        for sd in (-1, 1):
            gx, gy, _ = P((sd * 0.085, -0.04, 0.12))
            _put(img, gx, gy, px.RAMPS["rosa"][3])
            _put(img, gx + 1, gy, px.RAMPS["rosa"][3])


# ---------------------------------------------------------------------------
# Scooter anni '60 (originale, senza marchi)
# ---------------------------------------------------------------------------

def add_scooter(sc: Scene3D, to_world, color="azzurro", t=0.0) -> dict:
    o = sc.new_obj()
    wr = 0.2
    for z in (-0.55, 0.62):
        wheel = Mesh.cylinder(wr, wr, 0.11, 12).transform(rot_z(math.pi / 2), (0.055, wr, z))
        sc.add(to_world(wheel), "bordeaux", sc.new_obj(), bias=-0.15)
        hub = Mesh.cylinder(0.08, 0.08, 0.125, 8).transform(rot_z(math.pi / 2), (0.062, wr, z))
        sc.add(to_world(hub), "acciaio", sc.new_obj(), bias=0.1)
    cowl = Mesh.sphere(0.36, 10, 7).transform(s=(0.82, 0.62, 1.35), t=(0, 0.43, -0.38))
    sc.add(to_world(cowl), color, o, bias=0.05)
    floor = Mesh.box(0.34, 0.08, 0.62).transform(t=(0, 0.26, 0.15))
    sc.add(to_world(floor), color, o, bias=-0.05)
    mat = Mesh.box(0.3, 0.02, 0.55).transform(t=(0, 0.305, 0.15))
    sc.add(to_world(mat), "acciaio", sc.new_obj(), bias=-0.2, outline=False)
    shield = Mesh.box(0.44, 0.66, 0.06).transform(rot_x(-0.22), (0, 0.6, 0.46))
    sc.add(to_world(shield), color, o, bias=0.1)
    fender = Mesh.sphere(0.24, 9, 6).transform(s=(0.62, 0.55, 1.1), t=(0, 0.33, 0.62))
    sc.add(to_world(fender), color, o, bias=0.08)
    col = limb((0, 0.4, 0.58), (0, 1.02, 0.5), 0.045, 0.045, 6)
    sc.add(to_world(col), color, o)
    head_box = Mesh.box(0.2, 0.12, 0.14).transform(t=(0, 1.04, 0.5))
    sc.add(to_world(head_box), color, o, bias=0.12)
    bar = limb((-0.34, 1.03, 0.46), (0.34, 1.03, 0.46), 0.022, 0.022, 6)
    sc.add(to_world(bar), "acciaio", sc.new_obj(), bias=0.1)
    for sd in (-1, 1):
        grip = limb((sd * 0.26, 1.03, 0.46), (sd * 0.36, 1.03, 0.46), 0.03, 0.03, 6)
        sc.add(to_world(grip), "bordeaux", sc.new_obj())
    lamp = Mesh.sphere(0.065, 8, 5).transform(s=(1, 1, 0.6), t=(0, 1.05, 0.58))
    sc.add(to_world(lamp), "oro", sc.new_obj(), bias=0.45)
    seat = Mesh.box(0.3, 0.1, 0.66).transform(t=(0, 0.79, -0.36))
    sc.add(to_world(seat), "legno", sc.new_obj(), bias=-0.15)
    rack = Mesh.box(0.26, 0.03, 0.2).transform(t=(0, 0.66, -0.88))
    sc.add(to_world(rack), "acciaio", sc.new_obj())
    for sd in (-1, 1):
        mirror = limb((sd * 0.2, 1.05, 0.46), (sd * 0.27, 1.22, 0.44), 0.012, 0.012, 4)
        sc.add(to_world(mirror), "acciaio", sc.new_obj())
        sc.add(to_world(Mesh.sphere(0.04, 6, 4).transform(s=(1, 1, 0.4), t=(sd * 0.27, 1.25, 0.44))), "acciaio",
               sc.new_obj(), bias=0.2)
    return {"seat_front": np.array([0, 0.84, -0.18]), "seat_back": np.array([0, 0.86, -0.6]),
            "grips": [np.array([-0.31, 1.03, 0.46]), np.array([0.31, 1.03, 0.46])]}
