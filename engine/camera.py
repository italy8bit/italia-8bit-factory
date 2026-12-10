"""Camera 3D a livelli, descritta come dati.

Stato della camera (unità = pixel nativi del piano medio):
  pan_x, pan_y   rotazione: sposta TUTTI i livelli allo stesso modo (whip-pan, tilt)
  truck_x/_y     traslazione: sposta i livelli in proporzione alla vicinanza (parallasse)
  orbit          traslazione laterale + rotazione che tiene fermo il soggetto
  dolly          avanzamento verso la scena: i livelli vicini si ingrandiscono di più

Le mosse sono additive: ogni mossa ha inizio, durata, valori da/a ed easing, e
dopo la fine mantiene il valore di arrivo. Esempio JSON:
  {"focus": [135, 318], "subject_z": 10,
   "moves": [{"type": "dolly", "start": 0, "dur": 2.6, "to": 0.8, "ease": "inOutSine"},
             {"type": "orbit", "start": 0, "dur": 2.6, "from": -6, "to": 6},
             {"type": "whip",  "start": 2.6, "dur": 0.4, "to": 300}],
   "speed": [{"t": 0, "speed": 1}]}
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

Z_REF = 10.0   # profondità del piano medio (parallasse 1, scala 1)

# ---------------------------------------------------------------------------
# Easing
# ---------------------------------------------------------------------------
EASE = {
    # LINEARE ESPLICITO (v4): vietato nelle mosse dei video (il test tests/v4 lo controlla nei JSON);
    # resta solo per prove tecniche e compatibilità.
    "linear": lambda x: x,
    "inSine": lambda x: 1 - math.cos(x * math.pi / 2),
    "outSine": lambda x: math.sin(x * math.pi / 2),
    "inOutSine": lambda x: -(math.cos(math.pi * x) - 1) / 2,
    "inQuad": lambda x: x * x,
    "outQuad": lambda x: 1 - (1 - x) ** 2,
    "inOutQuad": lambda x: 2 * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 2 / 2,
    "inOutCubic": lambda x: 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2,
    "outCubic": lambda x: 1 - (1 - x) ** 3,
    "inCubic": lambda x: x ** 3,
    "outBack": lambda x: 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2,
}

# mossa -> campo dello stato che modifica, easing predefinito
MOVE_FIELDS = {
    "dolly": ("dolly", "inOutSine"),
    "pullback": ("dolly", "inOutSine"),     # dolly con valore negativo
    "tilt": ("pan_y", "inOutSine"),
    "pan": ("pan_x", "inOutSine"),
    "truck": ("truck_x", "inOutSine"),
    "pedestal": ("truck_y", "inOutSine"),
    "orbit": ("orbit", "inOutSine"),
    "whip": ("pan_x", "inOutCubic"),
}
FIELDS = ("pan_x", "pan_y", "truck_x", "truck_y", "orbit", "dolly")


@dataclass
class Move:
    field: str
    start: float
    dur: float
    v0: float
    v1: float
    ease: str
    kind: str = ""

    def value(self, t: float) -> float:
        if t <= self.start:
            return self.v0
        if t >= self.start + self.dur or self.dur <= 0:
            return self.v1
        x = (t - self.start) / self.dur
        return self.v0 + (self.v1 - self.v0) * EASE[self.ease](x)


@dataclass
class LayerView:
    """Trasformazione di un livello: schermo = F + s * (mondo - F - o)."""
    s: float
    ox: float
    oy: float
    fx: float
    fy: float
    snapped: bool = True


@dataclass
class Camera:
    moves: list[Move] = field(default_factory=list)
    focus: tuple[float, float] = (135.0, 240.0)
    subject_z: float = Z_REF
    speed_keys: list[tuple[float, float]] = field(default_factory=lambda: [(0.0, 1.0)])
    fps: int = 30

    @classmethod
    def from_spec(cls, spec: dict | None, fps: int = 30) -> "Camera":
        spec = spec or {}
        moves = []
        for m in spec.get("moves", []):
            fld, ease = MOVE_FIELDS[m["type"]]
            moves.append(Move(fld, float(m.get("start", 0)), float(m.get("dur", 1)),
                              float(m.get("from", 0)), float(m["to"]), m.get("ease", ease), m["type"]))
        speed = [(float(k["t"]), float(k["speed"])) for k in spec.get("speed", [{"t": 0, "speed": 1}])]
        return cls(moves, tuple(spec.get("focus", (135, 240))), float(spec.get("subject_z", Z_REF)),
                   sorted(speed), fps)

    # -- stato -------------------------------------------------------------
    def state(self, t: float) -> dict:
        st = dict.fromkeys(FIELDS, 0.0)
        for m in self.moves:
            st[m.field] += m.value(t)
        return st

    def view(self, t: float, z: float) -> LayerView:
        """Trasformazione per un livello a profondità z (Z_REF = piano medio)."""
        st = self.state(t)
        par = Z_REF / z                                   # fattore di parallasse
        s = z / max(z - st["dolly"] * Z_REF / 10.0, 0.05 * z)
        orb_comp = Z_REF / self.subject_z                 # l'orbita tiene fermo il soggetto
        ox = st["pan_x"] + (st["truck_x"] + st["orbit"]) * par - st["orbit"] * orb_comp
        oy = st["pan_y"] + st["truck_y"] * par
        # aggancio alla griglia: se la scala non sta cambiando, spostamenti a pixel interi
        prev = self.state(t - 1.0 / self.fps)
        snapped = abs(prev["dolly"] - st["dolly"]) < 1e-9
        if snapped:
            # spostamento intero IN PIXEL DI SCHERMO: il livello scorre rigido
            ox, oy = round(s * ox) / s, round(s * oy) / s
        return LayerView(s, ox, oy, self.focus[0], self.focus[1], snapped)

    def is_fast(self, t: float, limit: float = 2.0) -> bool:
        """True durante mosse veloci (whip-pan): lì lo stabilizzatore non interviene."""
        a, b, n = self.state(t), self.state(t - 1.0 / self.fps), self.state(t + 1.0 / self.fps)
        return any(abs(a[k] - b[k]) > limit or abs(n[k] - a[k]) > limit for k in ("pan_x", "pan_y", "truck_x", "truck_y", "orbit"))

    def screen_velocity_x(self, t: float) -> float:
        """Velocità orizzontale della panoramica in pixel/fotogramma (per il motion blur)."""
        dt = 1.0 / self.fps
        a = self.state(t)["pan_x"]
        back = a - self.state(t - dt)["pan_x"]
        fwd = self.state(t + dt)["pan_x"] - a          # il primo fotogramma di un whip è già "mosso"
        return back if abs(back) >= abs(fwd) else fwd

    # -- time ramping --------------------------------------------------------
    def tau(self, t: float) -> float:
        """Tempo di animazione: integrale della velocità (1 = tempo reale, 1/64 = 64x più lento)."""
        acc = 0.0
        keys = self.speed_keys
        for i, (k_t, k_s) in enumerate(keys):
            end = keys[i + 1][0] if i + 1 < len(keys) else math.inf
            if t <= k_t:
                break
            acc += (min(t, end) - k_t) * k_s
        return acc

    def speed(self, t: float) -> float:
        cur = self.speed_keys[0][1]
        for k_t, k_s in self.speed_keys:
            if t >= k_t:
                cur = k_s
        return cur
