"""r3d: mini motore 3D low-poly per la pixel art (numpy, nessuna dipendenza).

Look "3D a facce piatte": ogni triangolo ha un solo tono (luce calda principale + riempimento
freddo + controluce), i colori vengono dalle rampe della palette (px.RAMPS), il contorno scuro
è automatico sulle sagome. Il rendering avviene direttamente alla risoluzione nativa 270x480:
i pixel restano nitidi e la profondità è vera (z-buffer), quindi camera e oggetti si muovono
con parallasse reale.

Uso:
    sc = Scene3D()
    sc.add(Mesh.box(...).transform(...), "muro", obj="casa1", tex="plaster")
    img, alpha, depth = sc.render(Camera3D(eye, target, fov), lights)
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from engine import px

W, H = 270, 480


# ---------------------------------------------------------------------------
# Matematica
# ---------------------------------------------------------------------------

def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def norm(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


# ---------------------------------------------------------------------------
# Mesh
# ---------------------------------------------------------------------------

@dataclass
class Mesh:
    v: np.ndarray                       # (N, 3)
    f: np.ndarray                       # (M, 3) indici

    def copy(self):
        return Mesh(self.v.copy(), self.f.copy())

    def transform(self, R=None, t=(0, 0, 0), s=1.0):
        v = self.v * np.asarray(s, float)
        if R is not None:
            v = v @ np.asarray(R).T
        return Mesh(v + np.asarray(t, float), self.f)

    def __add__(self, other: "Mesh"):
        return Mesh(np.vstack([self.v, other.v]), np.vstack([self.f, other.f + len(self.v)]))

    # -- primitive ---------------------------------------------------------
    @staticmethod
    def box(sx=1.0, sy=1.0, sz=1.0):
        x, y, z = sx / 2, sy / 2, sz / 2
        v = np.array([[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z],
                      [-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]], float)
        f = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1],
                      [3, 2, 6], [3, 6, 7], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2]])
        return Mesh(v, f)

    @staticmethod
    def cylinder(r0=0.5, r1=0.5, h=1.0, seg=8, caps=True):
        """Asse Y, base a y=0 (raggio r0), cima a y=h (raggio r1)."""
        a = np.arange(seg) * 2 * math.pi / seg
        bot = np.stack([np.cos(a) * r0, np.zeros(seg), np.sin(a) * r0], 1)
        top = np.stack([np.cos(a) * r1, np.full(seg, h), np.sin(a) * r1], 1)
        v = np.vstack([bot, top, [[0, 0, 0], [0, h, 0]]])
        f = []
        for i in range(seg):
            j = (i + 1) % seg
            f += [[i, j, seg + j], [i, seg + j, seg + i]]
            if caps:
                f += [[2 * seg, j, i], [2 * seg + 1, seg + i, seg + j]]
        return Mesh(v, np.array(f))

    @staticmethod
    def sphere(r=0.5, seg=8, rings=6):
        v = [[0, r, 0]]
        for k in range(1, rings):
            phi = math.pi * k / rings
            for i in range(seg):
                th = 2 * math.pi * i / seg
                v.append([r * math.sin(phi) * math.cos(th), r * math.cos(phi), r * math.sin(phi) * math.sin(th)])
        v.append([0, -r, 0])
        v = np.array(v)
        f = []
        for i in range(seg):
            f.append([0, 1 + (i + 1) % seg, 1 + i])
        for k in range(rings - 2):
            for i in range(seg):
                a, b = 1 + k * seg + i, 1 + k * seg + (i + 1) % seg
                c, d = a + seg, b + seg
                f += [[a, b, d], [a, d, c]]
        last = len(v) - 1
        base = 1 + (rings - 2) * seg
        for i in range(seg):
            f.append([last, base + i, base + (i + 1) % seg])
        return Mesh(v, np.array(f))

    @staticmethod
    def quad(p0, p1, p2, p3):
        return Mesh(np.array([p0, p1, p2, p3], float), np.array([[0, 1, 2], [0, 2, 3]]))


def limb(a, b, r0, r1=None, seg=7):
    """Cilindro da punto a a punto b (braccia, gambe, colli, manubri)."""
    r1 = r0 if r1 is None else r1
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d)
    m = Mesh.cylinder(r0, r1, L, seg)
    y = d / (L + 1e-12)
    x = norm(np.cross(y, [0, 0, 1] if abs(y[2]) < 0.9 else [1, 0, 0]))
    z = np.cross(x, y)
    R = np.stack([x, y, z], 1)
    return m.transform(R, a)


# ---------------------------------------------------------------------------
# Camera e luci
# ---------------------------------------------------------------------------

@dataclass
class Camera3D:
    eye: tuple
    target: tuple
    fov: float = 40.0                  # gradi, verticale
    up: tuple = (0, 1, 0)

    @classmethod
    def lens(cls, eye, target, mm: float, roll: float = 0.0):
        """Obiettivo in millimetri (pieno formato, inquadratura verticale: lato lungo 36 mm).
        24 mm grandangolo, 35 mm racconto, 50 mm normale, 85 mm ritratto."""
        fov = math.degrees(2 * math.atan(18.0 / mm))
        up = (math.sin(roll), math.cos(roll), 0.0)
        return cls(tuple(eye), tuple(target), fov, up)

    def basis(self):
        e = np.asarray(self.eye, float)
        fwd = norm(np.asarray(self.target, float) - e)
        right = norm(np.cross(fwd, self.up))
        up = np.cross(right, fwd)
        return e, right, up, fwd

    def focal(self):
        return (H / 2) / math.tan(math.radians(self.fov) / 2)

    def project(self, p):
        e, r, u, f = self.basis()
        d = np.asarray(p, float) - e
        x, y, z = d @ r, d @ u, d @ f
        fl = self.focal()
        z = np.maximum(z, 1e-4)
        return W / 2 + fl * x / z, H / 2 - fl * y / z, z


@dataclass
class Lights:
    key: tuple = (-0.5, 0.6, 0.6)       # luce calda principale (direzione verso la luce)
    key_w: float = 0.75
    fill: tuple = (0.6, 0.3, -0.2)
    fill_w: float = 0.18
    rim: tuple = (0.0, 0.3, -1.0)       # controluce (il sole dietro)
    rim_w: float = 0.35
    ambient: float = 0.22


# ---------------------------------------------------------------------------
# Scena e rasterizzatore
# ---------------------------------------------------------------------------

@dataclass
class Item:
    mesh: Mesh
    ramp: str
    obj: int
    tex: str | None = None
    bias: float = 0.0
    outline: bool = True
    gain: float = 1.0


class Scene3D:
    def __init__(self):
        self.items: list[Item] = []
        self._obj = 0
        self.textures = dict(TEXTURES)

    def new_obj(self) -> int:
        self._obj += 1
        return self._obj

    def add(self, mesh: Mesh, ramp: str, obj: int | None = None, tex: str | None = None, bias: float = 0.0,
            outline: bool = True, gain: float = 1.0) -> int:
        obj = self.new_obj() if obj is None else obj
        self.items.append(Item(mesh, ramp, obj, tex, bias, outline, gain))
        return obj

    def render(self, cam: Camera3D, lights: Lights = Lights(), bg=None):
        e, r, u, f = cam.basis()
        fl = cam.focal()
        zbuf = np.full((H, W), np.inf)
        fid = np.full((H, W), -1, np.int64)            # indice globale del triangolo
        posb = np.zeros((H, W, 3))
        tris_item, tris_n = [], []
        base = 0
        ys, xs = np.mgrid[0:H, 0:W]
        xs = xs + 0.5
        ys = ys + 0.5
        tanv = (H / 2) / fl
        tanh_ = (W / 2) / fl
        for it_i, it in enumerate(self.items):
            v = it.mesh.v
            tris_item += [it_i] * len(it.mesh.f)
            # scarto veloce: sfera che contiene l'oggetto fuori dall'inquadratura
            c0 = v.mean(0)
            rad = np.sqrt(((v - c0) ** 2).sum(1).max())
            dc = c0 - e
            ccx, ccy, ccz = dc @ r, dc @ u, dc @ f
            if ccz + rad < NEAR or abs(ccx) - rad > (ccz + rad) * tanh_ * 1.05 or \
                    abs(ccy) - rad > (ccz + rad) * tanv * 1.05:
                tris_n.append(np.zeros((len(it.mesh.f), 3)))
                base += len(it.mesh.f)
                continue
            d = v - e
            cx, cy, cz = d @ r, d @ u, d @ f
            sx = W / 2 + fl * cx / np.maximum(cz, 1e-4)
            sy = H / 2 - fl * cy / np.maximum(cz, 1e-4)
            F = it.mesh.f
            p0, p1, p2 = v[F[:, 0]], v[F[:, 1]], v[F[:, 2]]
            n = norm(np.cross(p1 - p0, p2 - p0))
            cen = (p0 + p1 + p2) / 3
            flip = ((e - cen) * n).sum(1) < 0
            n[flip] *= -1                                   # normale verso la camera
            tris_n.append(n)
            camv = np.stack([cx, cy, cz], 1)
            for k, tri in enumerate(F):
                zs = cz[tri]
                if (zs < NEAR).all():
                    continue
                if (zs >= NEAR).all():
                    polys = [(camv[tri], v[tri])]
                else:
                    polys = _clip_near(camv[tri], v[tri])
                for cv, wv in polys:
                    _raster(cv, wv, fl, zbuf, fid, posb, xs, ys, base + k)
            base += len(F)
        self.zbuf, self.fid = zbuf, fid
        tri_item = np.array(tris_item, np.int64)
        tri_n = np.vstack(tris_n) if tris_n else np.zeros((0, 3))
        img = np.zeros((H, W, 3), np.uint8) if bg is None else bg.copy()
        alpha = fid >= 0
        if not alpha.any():
            return img, alpha, zbuf
        ii = np.where(alpha, tri_item[np.maximum(fid, 0)], -1)
        nn = tri_n[np.maximum(fid, 0)]
        L1, L2, L3 = norm(lights.key), norm(lights.fill), norm(lights.rim)
        lam = lights.ambient + lights.key_w * np.clip(nn @ L1, 0, 1) + lights.fill_w * np.clip(nn @ L2, 0, 1)
        view = norm(e - posb)
        rim = lights.rim_w * np.clip(nn @ L3, 0, 1) * (1 - np.clip((nn * view).sum(-1), 0, 1)) ** 1.5
        val = lam + rim
        objb = np.full((H, W), -1, np.int64)
        for it_i, it in enumerate(self.items):
            m = ii == it_i
            if not m.any():
                continue
            objb[m] = it.obj
            v_ = val[m] * it.gain + it.bias
            if it.tex:
                v_ = v_ + self.textures[it.tex](posb[m], nn[m])
            rmp = px.RAMPS[it.ramp]
            n_ = len(rmp)
            idx = np.clip(np.round(np.clip(v_, 0, 1) * (n_ - 1)), 0, n_ - 1).astype(int)
            img[m] = rmp[idx]
        # contorno: pixel della sagoma più vicina dove cambia l'oggetto
        outl = np.zeros((H, W), bool)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            nb_obj = np.roll(np.roll(objb, dy, 0), dx, 1)
            nb_z = np.roll(np.roll(zbuf, dy, 0), dx, 1)
            outl |= alpha & (nb_obj != objb) & ((nb_z > zbuf * 1.03) | (nb_obj < 0))
        no_out = np.zeros((H, W), bool)
        for it_i, it in enumerate(self.items):
            if not it.outline:
                no_out |= ii == it_i
        outl &= ~no_out
        ink = px.hx(px.INK).astype(np.float32)
        img[outl] = (img[outl].astype(np.float32) * 0.35 + ink * 0.65).astype(np.uint8)
        self.objb = objb
        return img, alpha, zbuf

    def visible(self, p, cam: Camera3D, tol=0.06) -> bool:
        x, y, z = cam.project(p)
        xi, yi = int(x), int(y)
        if not (0 <= xi < W and 0 <= yi < H):
            return False
        return z <= self.zbuf[yi, xi] * (1 + tol) + tol


NEAR = 0.08


def _clip_near(cv, wv):
    """Taglia un triangolo sul piano z = NEAR (spazio camera). Restituisce 1-2 triangoli."""
    pts = []
    for i in range(3):
        a, b = i, (i + 1) % 3
        za, zb = cv[a, 2], cv[b, 2]
        if za >= NEAR:
            pts.append((cv[a], wv[a]))
        if (za >= NEAR) != (zb >= NEAR):
            tt = (NEAR - za) / (zb - za)
            pts.append((cv[a] + (cv[b] - cv[a]) * tt, wv[a] + (wv[b] - wv[a]) * tt))
    out = []
    for i in range(1, len(pts) - 1):
        out.append((np.stack([pts[0][0], pts[i][0], pts[i + 1][0]]), np.stack([pts[0][1], pts[i][1], pts[i + 1][1]])))
    return out


def _raster(cv, wv, fl, zbuf, fid, posb, xs, ys, tid):
    cz = cv[:, 2]
    sx = W / 2 + fl * cv[:, 0] / cz
    sy = H / 2 - fl * cv[:, 1] / cz
    xa, ya, xb, yb, xc, yc = sx[0], sy[0], sx[1], sy[1], sx[2], sy[2]
    x0, x1 = int(max(0, math.floor(min(xa, xb, xc)))), int(min(W, math.ceil(max(xa, xb, xc))))
    y0, y1 = int(max(0, math.floor(min(ya, yb, yc)))), int(min(H, math.ceil(max(ya, yb, yc))))
    if x1 <= x0 or y1 <= y0:
        return
    area = (xb - xa) * (yc - ya) - (xc - xa) * (yb - ya)
    if abs(area) < 1e-6:
        return
    X, Y = xs[y0:y1, x0:x1], ys[y0:y1, x0:x1]
    w0 = ((xb - X) * (yc - Y) - (xc - X) * (yb - Y)) / area
    w1 = ((xc - X) * (ya - Y) - (xa - X) * (yc - Y)) / area
    w2 = 1 - w0 - w1
    inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
    if not inside.any():
        return
    iz = w0 / cz[0] + w1 / cz[1] + w2 / cz[2]          # interpolazione prospetticamente corretta
    z = 1 / np.maximum(iz, 1e-9)
    zb = zbuf[y0:y1, x0:x1]
    win = inside & (z < zb)
    if not win.any():
        return
    zb[win] = z[win]
    fid[y0:y1, x0:x1][win] = tid
    pw = (w0[..., None] / cz[0] * wv[0] + w1[..., None] / cz[1] * wv[1] + w2[..., None] / cz[2] * wv[2]) * z[..., None]
    posb[y0:y1, x0:x1][win] = pw[win]


# ---------------------------------------------------------------------------
# Texture procedurali (valore aggiunto al tono, in coordinate mondo)
# ---------------------------------------------------------------------------

def _hash3(a, b, seed=0):
    return px._hash(np.floor(a).astype(np.int64), np.floor(b).astype(np.int64), seed)


def tex_plaster(p, n):
    u = p[:, 0] + p[:, 2]
    patch = _hash3(u * 0.6, p[:, 1] * 0.6, 3)
    grain = _hash3(u * 10, p[:, 1] * 10, 4)
    return 0.035 * (patch - 0.5) - 0.05 * (grain > 0.93) + 0.03 * (grain < 0.04)


def tex_cobbles(p, n):
    row = np.floor(p[:, 2] / 0.28)
    col = np.floor((p[:, 0] + (row % 2) * 0.14) / 0.28)
    gu = ((p[:, 0] + (row % 2) * 0.14) / 0.28) % 1
    gv = (p[:, 2] / 0.28) % 1
    gap = (gu < 0.12) | (gv < 0.12)
    return np.where(gap, -0.22, 0.1 * (_hash3(col, row, 7) - 0.5))


def tex_wood(p, n):
    return 0.06 * np.sin(p[:, 0] * 18 + p[:, 2] * 18 + 3 * _hash3(p[:, 1] * 2, p[:, 0], 2))


def tex_brick(p, n):
    row = np.floor(p[:, 1] / 0.12)
    u = p[:, 0] + p[:, 2]
    col = np.floor((u + (row % 2) * 0.12) / 0.24)
    mortar = ((p[:, 1] / 0.12) % 1 < 0.15) | (((u + (row % 2) * 0.12) / 0.24) % 1 < 0.08)
    return np.where(mortar, 0.18, 0.08 * (_hash3(col, row, 5) - 0.5))


def tex_flowers(p, n):
    """Stoffa con fiorellini (vestito con i limoni)."""
    u = p[:, 0] * 14 + p[:, 2] * 14
    v = p[:, 1] * 14
    cell = (np.floor(u) + np.floor(v)) % 3 == 0
    spot = ((u % 1 - 0.5) ** 2 + (v % 1 - 0.5) ** 2) < 0.06
    return np.where(cell & spot, 0.45, 0.0)


TEXTURES = {"plaster": tex_plaster, "cobbles": tex_cobbles, "wood": tex_wood, "brick": tex_brick,
            "flowers": tex_flowers}
