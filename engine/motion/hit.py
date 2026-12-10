"""Il colpetto a ritmo (Hit), la variazione deterministica, il respiro e il limite di densità.

Anatomia (fotogrammi a 30 fps, valori di partenza):
  anticipo  2 f  contro-movimento (-2 % se l'ampiezza è 6 %)
  attacco   3 f  ease-out fino al massimo, che cade SUL battito
  rilascio  9-12 f molla smorzata (zeta 0,5-0,7) con piccolo rimbalzo sotto lo zero
  secondario  stessa forma, in ritardo di 2-4 f e più lunga (cappelli, stoffa, bandierine)
  squash & stretch a volume costante.
L'inviluppo vale 0 a riposo e 1 al massimo: si moltiplica per l'ampiezza.
"""
from __future__ import annotations

import math
import zlib
from dataclasses import dataclass, field

from .easing import in_out_sine, out_quart, spring_release

ANTIC_F, ATTACK_F = 2, 3
ANTIC_DEPTH = 1 / 3              # anticipo = 1/3 dell'ampiezza (es. -2 % per +6 %)

# livelli ritmici: ampiezza di scala tipica e priorità (più alto = più importante)
LEVELS = {
    "kick": {"amp": 0.045, "prio": 2},     # ogni battito: respiro a ritmo
    "snare": {"amp": 0.06, "prio": 3},     # battiti 2 e 4: etichette, parole, anelli
    "hat": {"amp": 0.02, "prio": 1},       # ottavi: scintille, bandierine che fremono
    "bar": {"amp": 0.08, "prio": 4},       # ogni battuta: accento grande
    "phrase": {"amp": 0.10, "prio": 5},    # ogni 8 battute: cambio di capitolo
}

# come reagisce ogni materiale a un colpetto (coerenza col materiale, sezione B5)
MATERIAL_RESPONSE = {
    "metallo_verniciato": "glow", "ferro_battuto": "glow", "vetro": "reflect", "stoffa": "sway",
    "legno": "tremble", "acqua": "sparkle", "vegetazione": "sway", "pelle_vestiti": "scale",
}


def envelope(frames_from_peak: float, release_f: float = 10.5, zeta: float = 0.6, antic: bool = True) -> float:
    """Forma del colpetto in funzione dei fotogrammi dal massimo (negativi = prima del battito).
    antic=False: niente contro-movimento (luci che si accendono: un lampo non "prende la rincorsa")."""
    f = frames_from_peak
    if not antic:
        if f <= -ATTACK_F or f >= release_f:
            return 0.0
        if f <= 0:
            return out_quart((f + ATTACK_F) / ATTACK_F)
        return spring_release(f / release_f, zeta)
    a0 = -(ANTIC_F + ATTACK_F)
    if f <= a0 or f >= release_f:
        return 0.0
    if f < -ATTACK_F:                                    # anticipo: scende a -ANTIC_DEPTH
        return -ANTIC_DEPTH * in_out_sine((f - a0) / ANTIC_F)
    if f <= 0:                                           # attacco ease-out fino a 1 sul battito
        return -ANTIC_DEPTH + (1 + ANTIC_DEPTH) * out_quart((f + ATTACK_F) / ATTACK_F)
    return spring_release(f / release_f, zeta)           # rilascio a molla


@dataclass(frozen=True)
class Variation:
    """Variazione deterministica per oggetto: stesso seme -> stessi movimenti."""
    amp: float = 1.0        # 0,85-1,15
    phase_f: float = 0.0    # 0-3 fotogrammi (applicato a secondario e respiro, mai al massimo principale)
    dur: float = 1.0        # 0,9-1,1
    breath_period: float = 3.0
    breath_phase: float = 0.0

    @classmethod
    def of(cls, key: str, seed: int = 8) -> "Variation":
        h = zlib.crc32(f"{seed}:{key}".encode())
        u = [((h >> s) & 0xFF) / 255.0 for s in (0, 8, 16, 24)]
        h2 = zlib.crc32(f"{key}:{seed}:b".encode())
        return cls(amp=0.85 + 0.30 * u[0], phase_f=3.0 * u[1], dur=0.9 + 0.2 * u[2],
                   breath_period=2.0 + 2.0 * u[3], breath_phase=(h2 & 0xFFFF) / 65535.0 * 2 * math.pi)


@dataclass
class Hit:
    """Un colpetto: massimo al tempo `t` (deve essere un battito), ampiezza, livello, materiale."""
    t: float
    amp: float | None = None
    level: str = "kick"
    material: str | None = None
    target: str = ""
    var: Variation = field(default_factory=Variation)
    fps: int = 30
    release_f: float = 10.5

    def __post_init__(self):
        if self.amp is None:
            self.amp = LEVELS[self.level]["amp"]

    @property
    def prio(self) -> int:
        return LEVELS[self.level]["prio"]

    @property
    def response(self) -> str:
        return MATERIAL_RESPONSE.get(self.material or "", "scale")

    def value(self, t: float) -> float:
        """Spostamento principale (es. +0,06 = +6 % di scala) al tempo t."""
        f = (t - self.t) * self.fps
        return self.amp * self.var.amp * envelope(f, self.release_f * self.var.dur, antic=self.response not in ("glow", "reflect"))

    def secondary(self, t: float, lag_f: float = 3.0) -> float:
        """Parti morbide: in ritardo di 2-4 fotogrammi (più la fase dell'oggetto), oscillano più a lungo."""
        f = (t - self.t) * self.fps - lag_f - self.var.phase_f * 0.33
        return self.amp * self.var.amp * 0.8 * envelope(f, self.release_f * self.var.dur * 1.6, zeta=0.5)

    def squash(self, t: float, dims: int = 3) -> tuple[float, float]:
        """(scala orizzontale, scala verticale) a volume costante: sx^(dims-1) * sy = 1."""
        sy = 1.0 + self.value(t)
        sx = sy ** (-1.0 / (dims - 1))
        return sx, sy


def breath(t: float, var: Variation, amp: float = 0.01) -> float:
    """Movimento di fondo lento (sine, periodo 2-4 s): fra un colpetto e l'altro nulla è immobile."""
    return amp * math.sin(2 * math.pi * t / var.breath_period + var.breath_phase)


def total(hits: list[Hit], t: float, secondary: bool = False) -> float:
    return sum((h.secondary(t) if secondary else h.value(t)) for h in hits)


def limit_density(hits: list[Hit], bar_s: float = 2.0, max_per_bar: int = 4, offset: float = 0.0,
                  subject: str | None = None) -> list[Hit]:
    """Al massimo 3-5 colpetti contemporanei per battuta (i colpi di cassa ripetuti contano come uno
    per bersaglio). Si tengono i più importanti; il soggetto ha l'ampiezza piena, lo sfondo la metà."""
    by_bar: dict[int, list[Hit]] = {}
    for h in hits:
        by_bar.setdefault(math.floor((h.t - offset) / bar_s + 1e-9), []).append(h)
    keep = []
    for _, hs in sorted(by_bar.items()):
        targets: dict[str, int] = {}
        for h in hs:
            targets[h.target] = max(targets.get(h.target, 0), h.prio + (10 if h.target == subject else 0))
        allowed = {k for k, _ in sorted(targets.items(), key=lambda kv: -kv[1])[:max_per_bar]}
        for h in hs:
            if h.target in allowed:
                if subject is not None and h.target != subject:
                    h = Hit(h.t, h.amp * 0.5, h.level, h.material, h.target, h.var, h.fps, h.release_f)
                keep.append(h)
    return keep
