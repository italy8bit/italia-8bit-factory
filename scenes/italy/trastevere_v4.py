"""Trastevere v4: lo stesso vicolo dello scooter, guidato dal direttore di camera e dai colpetti a ritmo.

- camera: `engine.motion.director.Director` (mossa principale per battuta, secondaria, colpo sul battito forte,
  deriva sine), definita nel JSON in `params.camera3d`;
- colpetti: dalla STESSA lista di eventi del livello grafico (`events`), più un sottofondo a ritmo
  (scooter sulla cassa, bandiera e bandierine sugli ottavi, piccioni sulla battuta);
- le etichette e le parole effetto si agganciano ai punti 3D con `project(t, at)`.
"""
from __future__ import annotations

import math

import numpy as np

from engine.motion.beat import BeatClock
from engine.motion.director import Director, directional_blur
from engine.motion.easing import smootherstep
from engine.motion.events import scene_hits
from engine.motion.hit import Variation, breath, total
from engine.r3d import Camera3D, Lights, Mesh, Scene3D, limb, rot_y, rot_z
from scenes.italy import people as P
from scenes.italy import trastevere3d as T

TARGETS = {
    "scooter": {"levels": ["kick"], "material": "metallo_verniciato"},
    "flag": {"levels": ["hat"], "material": "stoffa"},
    "riders": {"levels": ["snare"], "material": "pelle_vestiti"},
    "pigeons": {"levels": ["bar"], "material": "vegetazione"},
    "lights": {"levels": ["kick"], "amp": 0.06, "material": "vetro"},   # finestre e lampade pulsano sulla cassa
}


def add_flag(sc, t, kick):
    """Tricolore: l'onda si gonfia sugli ottavi (secondario in ritardo) e respira tra un colpo e l'altro."""
    bx, by, bz = T.FLAG
    sc.add(limb((T.HALF - 0.05, 6.1, bz), (bx - 0.9, 7.3, bz), 0.03, 0.03, 5), "acciaio", bias=0.1)
    ax, ay = bx - 0.9, 7.3
    cols, rows, Wf, Hf = 9, 4, 1.35, 0.9
    colors = ["basilico", "bianco", "tessuto"]
    gain = 1.0 + 6.0 * kick
    for c_ in range(cols):
        u0, u1 = c_ / cols, (c_ + 1) / cols

        def P_(u, v):
            wave = math.sin(u * 5.5 - t * 7.0) * 0.16 * u * gain
            return (ax - u * Wf * 0.95, ay - v * Hf - u * 0.12, bz + wave)
        strip = None
        for r_ in range(rows):
            v0, v1 = r_ / rows, (r_ + 1) / rows
            q = Mesh.quad(P_(u0, v0), P_(u1, v0), P_(u1, v1), P_(u0, v1))
            strip = q if strip is None else strip + q
        col = colors[min(2, int(u0 * 3))]
        sc.add(strip, col, 3000, bias=0.12 if col != "bianco" else 0.0)


def add_pigeons(sc, t, lift):
    """Piccioni: ali a 2-3 battiti al secondo con fasi sfalsate; sulla battuta spiccano il volo più in alto."""
    for j in range(6):
        v = Variation.of(f"pigeon{j}")
        q = (t * 0.45 + j * 0.17) % 1.0
        p_ = (-1.8 + j * 0.65 + q * 2, 4.2 + q * 3.5 + lift * 8 + math.sin(t * 3 + j) * 0.1, -9 + q * 3 - j * 0.7)
        flap = math.sin(2 * math.pi * (2.2 + 0.6 * v.amp) * t + v.breath_phase) * 0.6
        body = Mesh.sphere(0.09, 5, 3).transform(s=(0.8, 0.7, 1.3), t=p_)
        wings = Mesh.box(0.5, 0.02, 0.15).transform(rot_z(flap), p_)
        sc.add(body + wings, "grigi", bias=0.1)


class TrastevereV4:
    def __init__(self, params, fps=30):
        self.items, self.nobj = T.build_street()
        self.fps = fps
        self.dur = float(params.get("duration", 5.0))
        self.t0 = float(params.get("t0", 0.0))
        self.sspeed = float(params.get("scooter_speed", 1.0))   # frazione della velocità originale
        self.clock = BeatClock(float(params.get("bpm", 120)), fps)
        cam = dict(params["camera3d"], duration=self.dur, bpm=self.clock.bpm, fps=fps)
        self.director = Director(cam, self.clock, subject=lambda t: self.base(t)[0])
        problems = self.director.validate(self.dur)
        if problems:
            raise ValueError("camera non conforme alle regole v4: " + "; ".join(problems))
        self.hits = scene_hits(self.dur, self.clock, TARGETS, params.get("events", []), subject="scooter",
                                max_per_bar=5)
        self.var = {k: Variation.of(k) for k in TARGETS}
        # time ramping: [{"t": 0, "speed": 1}, {"t": 2, "speed": 0.25}, ...]; ogni cambio di velocità
        # passa con smootherstep in `ramp_s` secondi (niente scatti), tau = integrale della velocità
        keys = sorted((float(k["t"]), float(k["speed"])) for k in params.get("speed", [{"t": 0, "speed": 1}]))
        ramp = float(params.get("ramp_s", 0.4))
        grid = np.arange(0, self.dur + 1.0, 1 / 600)
        sp = np.full(grid.shape, keys[0][1])
        for (_, s0), (t1, s1) in zip(keys, keys[1:]):
            k = np.array([smootherstep((x - t1 + ramp / 2) / ramp) for x in grid])
            sp = np.where(grid >= t1 - ramp / 2, s0 + (s1 - s0) * k, sp)
        self._grid = grid
        self._tau = np.concatenate([[0], np.cumsum((sp[1:] + sp[:-1]) / 2 * np.diff(grid))])

    def tau(self, t):
        return float(np.interp(t, self._grid, self._tau))

    def base(self, t):
        """Posizione dello scooter (più lento se scooter_speed < 1) e imbardata."""
        b, yaw = T.scooter_base((self.tau(t) + self.t0) * self.sspeed)
        return b, yaw

    # -- colpetti -------------------------------------------------------------------
    def h(self, name, t, secondary=False):
        return total(self.hits.get(name, []), t, secondary)

    def cam3d(self, t) -> Camera3D:
        st = self.director.state(t)
        up = (math.sin(st.roll), math.cos(st.roll), 0.0)
        return Camera3D(tuple(st.eye), tuple(st.target), st.fov, up)

    # -- punti 3D per il livello grafico ---------------------------------------------------
    def anchor(self, name, t):
        base, _ = self.base(t)
        return {"scooter": base + np.array([0.0, 0.7, 0.0]), "riders": base + np.array([0.1, 1.95, -0.1]),
                "flag": np.array([T.FLAG[0] - 1.4, 6.9, T.FLAG[2]])}[name]

    def project(self, t, at):
        p = self.anchor(at, t) if isinstance(at, str) else np.asarray(at, float)
        x, y, _ = self.cam3d(t).project(p)
        return int(round(x)), int(round(y))

    def stable(self, t):
        """Stabilizzatore anti-formicolio attivo tranne durante i whip-pan (lì i salti sono movimento vero)."""
        return self.director.whip_blur(t, 270, 480) == (0.0, 0.0)

    # -- fotogramma -------------------------------------------------------------------------
    def frame(self, t: float, tau=None) -> np.ndarray:
        tt = self.tau(t) + self.t0          # tempo dell'animazione (rallentatore)
        sc = Scene3D()
        sc.items = list(self.items)
        sc._obj = self.nobj + 5000
        base, yaw = self.base(t)
        # scooter: saltello sulla cassa (+ respiro), sospensione che segue in ritardo
        hop = self.h("scooter", t)
        base = base + np.array([0.0, 0.9 * max(hop, -0.01) + breath(t, self.var["scooter"], 0.01), 0.0])
        sc.cur_dither = 0.15
        Rs = rot_y(yaw) @ rot_z(0.03 * math.sin(tt * 1.3) + 0.6 * self.h("scooter", t, True))
        seat = P.add_scooter(sc, P.T(Rs, base), "azzurro", tt)
        bob = 0.012 * math.sin(tt * 17) + 0.5 * self.h("riders", t, True)
        drv = P.T(Rs, base + Rs @ (seat["seat_front"] + np.array([0, bob, 0])))
        hands = [g - seat["seat_front"] for g in seat["grips"]]
        rid = self.h("riders", t)
        him = P.add_rider(sc, drv, T.HIM, "driver", tt, head_turn=0.3 + 0.08 * math.sin(tt * 0.9) + 2 * rid,
                          head_tilt=-0.05, hands=hands)
        pas = P.T(Rs @ rot_z(-0.12), base + Rs @ (seat["seat_back"] + np.array([0.14, 0.05 + bob * 1.2, 0])))
        her = P.add_rider(sc, pas, T.HER, "passenger", tt, head_turn=0.55 + 0.12 * math.sin(tt * 1.1) - 3 * rid,
                          head_tilt=0.05 + 2 * self.h("riders", t, True),
                          hands=[np.array([-0.2, 0.28 + 4 * max(rid, 0), 0.4]), np.array([0.22, 0.3, 0.42])])
        heads = []
        for (look, carry, x, z, dirz) in T.WALKERS:
            zz = z + 1.1 * tt * dirz
            R = rot_y(0 if dirz > 0 else math.pi)
            heads.append(P.add_walker(sc, P.T(R, (x, 0, zz)), look, tt * 0.9, carry))
        sc.cur_dither = 0.75
        add_flag(sc, tt, self.h("flag", t, True))
        add_pigeons(sc, tt, max(0.0, self.h("pigeons", t, True)))
        cam = self.cam3d(t)
        lights = Lights(key=(-0.45, 0.45, 0.75), key_w=0.55 * (1 + 7 * self.h("lights", t)), fill=(0.7, 0.2, 0.3), fill_w=0.14,
                        rim=(0.1, 0.25, -1.0), rim_w=1.0 + 4 * self.h("lights", t), ambient=0.28)
        img, alpha, z = sc.render(cam, lights, T.sky_backdrop(cam, tt))
        img = T.haze(img, alpha, z)
        P.draw_face(img, sc, cam, him, {"smile": 0.8, "brow": 0.3, "look": (0.4, 0.2),
                                        "blink": 1.0 if 1.25 < tt % 3 < 1.38 else 0.0})
        P.draw_face(img, sc, cam, her, {"smile": 1.0, "open": 0.8 if (tt % 1.0) > 0.35 else 0.3,
                                        "brow": 0.5 + 6 * max(rid, 0), "look": (0.5, -0.2)})
        for hd in heads:
            P.draw_face(img, sc, cam, hd, {"smile": 0.6})
        vx, vy = self.director.whip_blur(t, img.shape[1], img.shape[0])
        return directional_blur(img, vx, vy)


def build(params, camera_spec=None, fps=30):
    return TrastevereV4(params, fps)
