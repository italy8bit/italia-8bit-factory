"""Orologio del ritmo: 120 BPM a 30 fps -> 1 battito = 15 fotogrammi, 1 battuta = 60 fotogrammi (2 s)."""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class BeatClock:
    bpm: float = 120.0
    fps: int = 30
    offset: float = 0.0                 # secondi del primo battito
    beats_per_bar: int = 4

    @property
    def beat_s(self) -> float:
        return 60.0 / self.bpm

    @property
    def bar_s(self) -> float:
        return self.beat_s * self.beats_per_bar

    @property
    def beat_frames(self) -> float:
        return self.beat_s * self.fps          # 15 a 120 BPM / 30 fps

    @property
    def bar_frames(self) -> float:
        return self.bar_s * self.fps           # 60

    # -- posizione nel tempo -----------------------------------------------------
    def beats(self, t: float) -> float:
        """Battiti trascorsi (con la frazione)."""
        return (t - self.offset) / self.beat_s

    def phase(self, t: float) -> float:
        """Fase nel battito, 0 = sul battito, 0.5 = a metà (in levare)."""
        return self.beats(t) % 1.0

    def beat_index(self, t: float) -> int:
        return math.floor(self.beats(t) + 1e-9)

    def bar_index(self, t: float) -> int:
        return math.floor(self.beats(t) / self.beats_per_bar + 1e-9)

    def beat_in_bar(self, t: float) -> int:
        """1..4 (1 = battito forte)."""
        return self.beat_index(t) % self.beats_per_bar + 1

    def eighth_index(self, t: float) -> int:
        return math.floor(self.beats(t) * 2 + 1e-9)

    # -- tempi dei battiti ---------------------------------------------------------
    def beat_time(self, n: float) -> float:
        return self.offset + n * self.beat_s

    def bar_time(self, n: float) -> float:
        return self.offset + n * self.bar_s

    def eighth_time(self, n: int) -> float:
        return self.offset + n * self.beat_s / 2

    def next_beat(self, t: float, sub: int = 1) -> float:
        """Prossimo battito (o suddivisione: sub=2 ottavi) dopo t, incluso t se cade esattamente sopra."""
        k = math.ceil((t - self.offset) / (self.beat_s / sub) - 1e-9)
        return self.offset + k * self.beat_s / sub

    def frame_of(self, t: float) -> int:
        return int(round(t * self.fps))

    def snap(self, t: float, sub: int = 1) -> float:
        """Tempo agganciato al battito (o suddivisione) più vicino."""
        step = self.beat_s / sub
        return self.offset + round((t - self.offset) / step) * step

    def on_beat(self, frame: int, tol: int = 1) -> bool:
        b = (frame / self.fps - self.offset) / self.beat_s
        return abs(b - round(b)) * self.beat_frames <= tol
