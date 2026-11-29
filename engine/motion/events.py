"""Una sola lista di eventi per colpetti, grafica e audio (sincronizzati per costruzione).

Gli eventi sono quelli già usati dal livello grafico (`events` della scena nel JSON, tempi in battiti).
Un evento può avere anche:
  "hit": "<bersaglio>"   l'oggetto della scena che reagisce (es. "scooter", "flag")
  "level": "snare"       livello ritmico del colpetto (kick, snare, hat, bar, phrase)
  "material": "stoffa"   materiale dell'oggetto (determina il tipo di reazione)
Gli stessi eventi producono i suoni (Overlay.cues) e la grafica (Overlay.draw).
"""
from __future__ import annotations

from .beat import BeatClock
from .hit import Hit, Variation, limit_density


def hits_from_events(events: list[dict], clock: BeatClock, seed: int = 8) -> list[Hit]:
    out = []
    for ev in events:
        if "hit" not in ev:
            continue
        tgt = ev["hit"]
        out.append(Hit(clock.beat_time(ev.get("beat", 0)), ev.get("amp"), ev.get("level", "snare"),
                       ev.get("material"), tgt, Variation.of(tgt, seed), clock.fps))
    return out


def groove(duration: float, clock: BeatClock, targets: dict[str, dict], seed: int = 8) -> list[Hit]:
    """Colpetti di sottofondo a ritmo per gli oggetti della scena.

    targets = {"scooter": {"levels": ["kick"], "material": "metallo_verniciato"},
               "flag": {"levels": ["hat"], "material": "stoffa"}, ...}
    kick = ogni battito, snare = battiti 2 e 4, hat = ottavi, bar = primo battito di ogni battuta."""
    hits = []
    n_beats = int(duration / clock.beat_s) + 2
    for name, cfg in targets.items():
        var = Variation.of(name, seed)
        for lvl in cfg.get("levels", ["kick"]):
            if lvl == "hat":
                times = [clock.eighth_time(k) for k in range(n_beats * 2)]
            elif lvl == "snare":
                times = [clock.beat_time(k) for k in range(n_beats) if k % 4 in (1, 3)]
            elif lvl == "bar":
                times = [clock.beat_time(k) for k in range(0, n_beats, 4)]
            else:
                times = [clock.beat_time(k) for k in range(n_beats)]
            hits += [Hit(t, cfg.get("amp"), lvl, cfg.get("material"), name, var, clock.fps) for t in times]
    return hits


def scene_hits(duration: float, clock: BeatClock, targets: dict, events: list[dict], subject: str | None = None,
               max_per_bar: int = 4, seed: int = 8) -> dict[str, list[Hit]]:
    """Tutti i colpetti della scena (sottofondo + eventi), filtrati per densità, raggruppati per bersaglio."""
    hits = limit_density(groove(duration, clock, targets, seed) + hits_from_events(events, clock, seed),
                         clock.bar_s, max_per_bar, clock.offset, subject)
    by: dict[str, list[Hit]] = {}
    for h in hits:
        by.setdefault(h.target, []).append(h)
    return by
