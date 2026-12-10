"""Direttore di camera cinematografico (v4), indipendente dal motore 3D.

Produce uno stato di camera (occhio, punto guardato, campo visivo verticale in gradi, rollio) per ogni
istante, da una lista di mosse a tempo di musica:
  - una mossa principale per battuta (2 s), ognuna parte dove è finita la precedente (mondo continuo);
  - mosse secondarie sovrapposte (piccoli spostamenti additivi con ease in/out sine);
  - colpo di camera sui battiti forti (+1,5° di campo visivo che rientra in 10-12 fotogrammi), max 1 per battuta;
  - deriva lenta (sine) quando nessuna mossa è attiva: la camera non si ferma mai;
  - tagli netti ammessi solo su una battuta e al massimo 1 ogni 5 s (controllo in `validate`).
Ease in e ease out sempre: le curve arrivano da engine.motion.easing (la lineare è vietata).

Mosse (campo "type"):
  dolly, push_in, pull_back, crane, tracking, pan, tilt   da uno stato A a uno stato B (posizioni e mira)
  orbit       giro attorno a un perno: angolo, raggio e altezza interpolati (non in linea retta)
  whip        whip-pan di 0,3-0,5 s: la mira ruota di `angle` gradi, con sfocatura nella direzione del moto
  dive        tuffo attraverso un oggetto: l'occhio accelera verso `through` (ease-in), lo attraversa e
              rallenta (ease-out) fino allo stato B dall'altra parte; il campo si stringe e si riapre
  cut         taglio netto (solo su battuta)
Ogni posizione può essere relativa al soggetto in movimento ("rel": true) tramite `subject(t)`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable

import numpy as np

from .beat import BeatClock
from .easing import ease, in_cubic, in_out_sine, out_cubic, smootherstep
from .hit import envelope

PATH_MOVES = {"dolly", "push_in", "pull_back", "crane", "tracking", "pan", "tilt", "hold"}


@dataclass
class CamState:
    eye: np.ndarray
    target: np.ndarray
    fov: float = 45.0           # gradi, verticale
    roll: float = 0.0           # radianti

    def copy(self) -> "CamState":
        return CamState(np.array(self.eye, float), np.array(self.target, float), float(self.fov), float(self.roll))


def mm_to_fov(mm: float) -> float:
    return math.degrees(2 * math.atan(18.0 / mm))


def _state(d: dict | None, prev: CamState | None) -> CamState:
    if d is None:
        return prev.copy()
    fov = d.get("fov", mm_to_fov(d["mm"]) if "mm" in d else (prev.fov if prev else 45.0))
    return CamState(np.array(d.get("eye", prev.eye if prev else (0, 0, 0)), float),
                    np.array(d.get("target", prev.target if prev else (0, 0, -1)), float),
                    float(fov), float(d.get("roll", prev.roll if prev else 0.0)))


def _rot_y(v: np.ndarray, ang: float) -> np.ndarray:
    c, s = math.cos(ang), math.sin(ang)
    return np.array([c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2]])


@dataclass
class Move:
    kind: str
    start: float                 # secondi
    dur: float
    a: CamState
    b: CamState
    ease: str = "smootherstep"
    rel: bool = False
    params: dict = field(default_factory=dict)

    def at(self, t: float) -> tuple[CamState, float]:
        """Stato della mossa al tempo t e progresso 0..1 (non ancora passato per l'easing)."""
        x = 0.0 if self.dur <= 0 else min(max((t - self.start) / self.dur, 0.0), 1.0)
        a, b = self.a, self.b
        if self.kind == "orbit":
            k = ease(self.ease, x)
            piv = np.array(self.params["pivot"], float)
            va, vb = a.eye - piv, b.eye - piv
            ang_a, ang_b = math.atan2(va[0], va[2]), math.atan2(vb[0], vb[2])
            ang_b = ang_a + ((ang_b - ang_a + math.pi) % (2 * math.pi) - math.pi) + 2 * math.pi * self.params.get("turns", 0)
            ra, rb = math.hypot(va[0], va[2]), math.hypot(vb[0], vb[2])
            ang, r = ang_a + (ang_b - ang_a) * k, ra + (rb - ra) * k
            eye = piv + np.array([r * math.sin(ang), va[1] + (vb[1] - va[1]) * k, r * math.cos(ang)])
            tgt = a.target + (b.target - a.target) * k
            return CamState(eye, tgt, a.fov + (b.fov - a.fov) * k, a.roll + (b.roll - a.roll) * k), x
        if self.kind == "whip":
            k = ease(self.ease or "inOutCubic", x)
            ang = math.radians(self.params.get("angle", 70.0)) * k
            d = _rot_y(a.target - a.eye, ang)
            eye = a.eye + (b.eye - a.eye) * k
            return CamState(eye, eye + d, a.fov + (b.fov - a.fov) * k, a.roll), x
        if self.kind == "dive":
            thr = np.array(self.params["through"], float)
            split = self.params.get("split", 0.55)          # frazione del tempo per arrivare all'oggetto
            if x < split:
                k = in_cubic(x / split)                      # accelera verso l'oggetto
                eye = a.eye + (thr - a.eye) * k
                tgt = a.target + (thr + (thr - a.eye) * 0.5 - a.target) * smootherstep(x / split)
                fov = a.fov - self.params.get("narrow", 10.0) * k
            else:
                k = out_cubic((x - split) / (1 - split))     # esce dall'altra parte e rallenta
                tgt0 = thr + (thr - a.eye) * 0.5
                eye = thr + (b.eye - thr) * k
                tgt = tgt0 + (b.target - tgt0) * smootherstep((x - split) / (1 - split))
                fov = (a.fov - self.params.get("narrow", 10.0)) * (1 - k) + b.fov * k
            return CamState(eye, tgt, fov, a.roll + (b.roll - a.roll) * smootherstep(x)), x
        if self.kind == "cut":
            return (b if x > 0 or t >= self.start else a).copy(), x
        k = ease(self.ease, x)                               # mosse a percorso A -> B
        if "via" in self.params:                             # punto di passaggio (curva di Bezier quadratica)
            v = np.array(self.params["via"], float)
            eye = (1 - k) ** 2 * a.eye + 2 * (1 - k) * k * v + k * k * b.eye
        else:
            eye = a.eye + (b.eye - a.eye) * k
        fov = math.exp(math.log(a.fov) + (math.log(b.fov) - math.log(a.fov)) * k)
        return CamState(eye, a.target + (b.target - a.target) * k, fov, a.roll + (b.roll - a.roll) * k), x


@dataclass
class Secondary:
    """Mossa secondaria additiva: offset di occhio/mira/rollio che entra e torna con ease sine."""
    start: float
    dur: float
    eye: tuple = (0.0, 0.0, 0.0)
    target: tuple = (0.0, 0.0, 0.0)
    roll: float = 0.0
    hold: bool = False           # True: resta sul valore d'arrivo invece di tornare a zero

    def k(self, t: float) -> float:
        x = min(max((t - self.start) / self.dur, 0.0), 1.0)
        return in_out_sine(x) if self.hold else math.sin(math.pi * x) ** 2


class Director:
    def __init__(self, spec: dict, clock: BeatClock | None = None,
                 subject: Callable[[float], np.ndarray] | None = None):
        self.clock = clock or BeatClock(spec.get("bpm", 120), spec.get("fps", 30))
        self.subject = subject or (lambda t: np.zeros(3))
        self.punch_deg = float(spec.get("punch_deg", 1.5))
        self.punch_release_f = float(spec.get("punch_release_f", 11))
        self.drift = spec.get("drift", {"eye": 0.06, "target": 0.04, "roll": 0.004})
        self.moves: list[Move] = []
        self.secondary: list[Secondary] = []
        prev = _state(spec["start"], None)
        self.start_rel = bool(spec["start"].get("rel", False))
        prev_rel = self.start_rel
        t = 0.0
        for m in spec.get("moves", []):
            start = self._time(m, "start", t)
            dur = self._time(m, "dur", None) if ("dur" in m or "beats" in m) else self.clock.bar_s
            rel = bool(m.get("rel", False))
            if rel != prev_rel:          # passaggio assoluto <-> relativo al soggetto: niente salti
                s0 = self.subject(start)
                sign = -1 if rel else 1
                prev = CamState(prev.eye + sign * s0, prev.target + sign * s0, prev.fov, prev.roll)
            prev_rel = rel
            b = _state(m.get("to"), prev)
            mv = Move(m["type"], start, dur, prev.copy(), b, m.get("ease", "smootherstep"), bool(m.get("rel", False)),
                      {k: v for k, v in m.items() if k not in ("type", "start", "dur", "to", "ease", "rel", "beats", "at_beat")})
            self.moves.append(mv)
            prev, t = b, start + dur
        for s in spec.get("secondary", []):
            self.secondary.append(Secondary(self._time(s, "start", 0), self._time(s, "dur", None),
                                            tuple(s.get("eye", (0, 0, 0))), tuple(s.get("target", (0, 0, 0))),
                                            float(s.get("roll", 0.0)), bool(s.get("hold", False))))
        # colpi di camera: per default sul primo battito di ogni battuta (max 1 per battuta)
        punches = spec.get("punch_beats")
        if punches is None:
            punches = [4 * k for k in range(int(spec.get("duration", 0) / self.clock.bar_s) + 2)]
        self.punch_times = sorted({self.clock.beat_time(b) for b in punches})
        self.end_state = prev

    def _time(self, m: dict, key: str, default):
        """I tempi si possono dare in secondi ("start", "dur") o in battiti ("at_beat", "beats")."""
        if key == "start" and "at_beat" in m:
            return self.clock.beat_time(m["at_beat"])
        if key == "dur" and "beats" in m:
            return m["beats"] * self.clock.beat_s
        return float(m.get(key, default))

    # -- stato -----------------------------------------------------------------------
    def base(self, t: float) -> CamState:
        """Stato senza colpi né deriva: la mossa in corso, o l'ultima finita."""
        cur, rel = None, self.start_rel
        for mv in self.moves:
            if t >= mv.start or cur is None:
                cur = mv
        if cur is None:
            return CamState(np.zeros(3), np.array([0, 0, -1.0]))
        st, _ = cur.at(t)
        if cur.rel:
            s = self.subject(t)
            st.eye, st.target = st.eye + s, st.target + s
        return st

    def active(self, t: float) -> bool:
        return any(mv.start <= t < mv.start + mv.dur and mv.kind != "hold" for mv in self.moves)

    def punch(self, t: float) -> float:
        """Impulso di campo visivo (gradi) del colpo di camera."""
        return sum(self.punch_deg * max(0.0, envelope((t - pt) * self.clock.fps, self.punch_release_f))
                   for pt in self.punch_times if -0.3 < t - pt < 0.6)

    def state(self, t: float) -> CamState:
        st = self.base(t)
        for s in self.secondary:
            k = s.k(t)
            st.eye = st.eye + np.array(s.eye) * k
            st.target = st.target + np.array(s.target) * k
            st.roll += s.roll * k
        # deriva sine sempre attiva (periodi diversi e incommensurabili: niente ripetizioni percepibili)
        d = self.drift
        st.eye = st.eye + d["eye"] * np.array([math.sin(t * 2 * math.pi / 3.7), 0.6 * math.sin(t * 2 * math.pi / 2.9 + 1.1),
                                               0.5 * math.sin(t * 2 * math.pi / 4.3 + 2.0)])
        st.target = st.target + d["target"] * np.array([math.sin(t * 2 * math.pi / 3.1 + 0.5),
                                                        math.sin(t * 2 * math.pi / 3.9 + 2.2), 0.0])
        st.roll += d["roll"] * math.sin(t * 2 * math.pi / 4.1)
        # colpo di camera: il campo si STRINGE (spinta in avanti percepita) e rientra
        st.fov = st.fov - self.punch(t)
        return st

    # -- utilità per il render -----------------------------------------------------------
    def whip_blur(self, t: float, width: int, height: int) -> tuple[float, float]:
        """Velocità della mira sullo schermo (pixel per fotogramma, x e y) durante un whip-pan, altrimenti (0,0).
        Serve per sfocare SOLO nella direzione del movimento."""
        for mv in self.moves:
            if mv.kind == "whip" and mv.start - 0.05 <= t <= mv.start + mv.dur + 0.05:
                dt = 1.0 / self.clock.fps
                a, b = self.state(t - dt / 2), self.state(t + dt / 2)
                fa, fb = a.target - a.eye, b.target - b.eye
                yaw = math.atan2(fb[0], -fb[2]) - math.atan2(fa[0], -fa[2])
                pitch = math.atan2(fb[1], math.hypot(fb[0], fb[2])) - math.atan2(fa[1], math.hypot(fa[0], fa[2]))
                focal = height / 2 / math.tan(math.radians(b.fov) / 2)
                return -yaw * focal, pitch * focal
        return 0.0, 0.0

    def cut_times(self) -> list[float]:
        return [mv.start for mv in self.moves if mv.kind == "cut"]

    def validate(self, duration: float) -> list[str]:
        """Regole v4 della camera. Restituisce l'elenco dei problemi (vuoto = tutto ok)."""
        bad = []
        for c in self.cut_times():
            if abs(self.clock.beats(c) / 4 - round(self.clock.beats(c) / 4)) * self.clock.bar_frames > 1:
                bad.append(f"taglio a {c:.2f}s non è su una battuta")
        if len(self.cut_times()) > int(duration // 5):
            bad.append(f"{len(self.cut_times())} tagli in {duration:.1f}s (massimo 1 ogni 5 s)")
        for mv in self.moves:
            if mv.ease == "linear":
                bad.append(f"mossa {mv.kind} a {mv.start:.2f}s è lineare")
            if mv.kind == "whip" and not 0.3 - 1e-6 <= mv.dur <= 0.5 + 1e-6:
                bad.append(f"whip-pan a {mv.start:.2f}s dura {mv.dur:.2f}s (0,3-0,5 s)")
        starts = sorted(mv.start for mv in self.moves if mv.kind not in ("whip", "cut"))
        for a, b in zip(starts, starts[1:]):
            if b - a > self.clock.bar_s * 1.5 + 1e-6:
                bad.append(f"nessuna mossa nuova tra {a:.1f}s e {b:.1f}s (serve una mossa ogni battuta)")
        if len(self.punch_times) != len({self.clock.bar_index(p) for p in self.punch_times}):
            bad.append("più di un colpo di camera nella stessa battuta")
        return bad


def directional_blur(img: np.ndarray, vx: float, vy: float, max_taps: int = 9) -> np.ndarray:
    """Sfocatura SOLO nella direzione del movimento (whip-pan): media di copie spostate lungo (vx, vy)."""
    n = int(min(max_taps, max(abs(vx), abs(vy))))
    if n < 2:
        return img
    acc = np.zeros(img.shape, np.float32)
    for i in range(n):
        f = i / (n - 1) - 0.5
        acc += np.roll(img, (int(round(f * vy)), int(round(f * vx))), axis=(0, 1))
    return (acc / n).astype(np.uint8)
