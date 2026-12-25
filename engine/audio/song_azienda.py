"""Musica di "Come funziona un'azienda italiana" (25/12/2026, PROVA): chiptune originale a 120 BPM.

Marcetta da documentario, seria e un po' goffa: tuba "oom", accordi pizzicati in levare "pah", fagotto che inciampa
(note di volata), controcanto di clarinetto. Re minore. Giro di 8 battute (16 s). plan = [(t, livello)]:
0 = solo orologio (tic-tac), 1 = tuba e pizzicato, 2 = + fagotto, 3 = + clarinetto e piatti. Deterministica.
Momenti speciali: 4 = 1987 (grammofono gracchiante), 5 = notte in ufficio (orologio, tuba lenta, clarinetto solo),
6 = libertà (stessa marcetta ma in Re maggiore, con flauto e battimani). Dal secondo 41 il fagotto cambia melodia.
"""
from __future__ import annotations

import numpy as np

from engine.audio import synth as S

BEAT = 0.5
GIRO = [("D2", "A1", ("D4", "F4", "A4")), ("D2", "A1", ("D4", "F4", "A4")), ("G1", "D2", ("D4", "G4", "Bb4")), ("A1", "E2", ("C#4", "E4", "G4")),
        ("D2", "A1", ("D4", "F4", "A4")), ("Bb1", "F2", ("D4", "F4", "Bb4")), ("G1", "A1", ("D4", "E4", "G4")), ("A1", "D2", ("C#4", "E4", "A4"))]
# fagotto: per battuta, [(ottavo, nota, durata in ottavi)]
FAGOTTO = [[(0, "D3", 1), (2, "F3", 1), (4, "A3", 1.5), (6, "G#3", .5), (7, "A3", 1)], [(0, "F3", 1), (2, "D3", 1), (4, "D3", 2)],
           [(0, "G3", 1), (2, "Bb3", 1), (4, "D4", 1.5), (6, "C#4", .5), (7, "D4", 1)], [(0, "C#4", 1), (2, "A3", 1), (4, "E3", 2)],
           [(0, "D3", 1), (1, "E3", 1), (2, "F3", 1), (4, "A3", 1), (6, "D4", 1)], [(0, "Bb3", 1.5), (3, "A3", 1), (4, "F3", 2)],
           [(0, "G3", 1), (2, "E3", 1), (3, "F3", 1), (4, "G3", 1), (6, "Bb3", 1)], [(0, "A3", 1), (2, "C#3", 1), (4, "D3", 2)]]
CLARINETTO = {1: [(5, "A4", .5), (6, "D5", .5), (7, "F5", .5)], 3: [(5, "G4", .5), (6, "Bb4", .5), (7, "C#5", .5)], 5: [(6, "F5", .5), (7, "D5", .5)], 7: [(5, "A4", .5), (6, "C#5", .5), (7, "D5", .5)]}

# seconda melodia del fagotto (metà video): stesse armonie, giro più insistente
FAGOTTO_B = [[(0, "A3", .5), (1, "A3", .5), (2, "F3", 1), (4, "D3", 1), (5, "F3", 1), (6, "A3", 1)], [(0, "D4", 1.5), (3, "C#4", .5), (4, "A3", 2)],
             [(0, "Bb3", .5), (1, "Bb3", .5), (2, "G3", 1), (4, "D3", 1), (5, "G3", 1), (6, "Bb3", 1)], [(0, "A3", 1), (2, "G3", 1), (4, "E3", 1), (6, "C#3", 1)],
             [(0, "D3", 1), (2, "A3", 1), (4, "D4", 1.5), (6, "A3", 1)], [(0, "F3", 1), (1, "G3", 1), (2, "A3", 1), (4, "Bb3", 2)],
             [(0, "Bb3", 1), (2, "A3", 1), (4, "G3", 1), (6, "E3", 1)], [(0, "C#3", 1), (1, "E3", 1), (2, "A3", 1), (4, "D3", 2)]]
NOTTE = [[(0, "D5", 3), (4, "A4", 3)], [(0, "F4", 6)], [(0, "G4", 3), (4, "Bb4", 3)], [(0, "A4", 6)], [(0, "F4", 3), (4, "D4", 3)], [(0, "D5", 6)], [(0, "Bb4", 3), (4, "G4", 3)], [(0, "A4", 6)]]
GIRO_DO = [("D2", "A2", ("D4", "F#4", "A4")), ("G2", "D2", ("D4", "G4", "B4")), ("A1", "E2", ("C#4", "E4", "A4")), ("D2", "A1", ("D4", "F#4", "A4"))]
FLAUTO = [[(0, "D5", 1), (1, "F#5", 1), (2, "A5", 1.5), (4, "F#5", 1), (5, "A5", 1), (6, "D6", 1.5)], [(0, "B5", 1.5), (2, "G5", 1), (3, "B5", 1), (4, "A5", 1.5), (6, "G5", 1)],
          [(0, "E5", 1), (1, "G5", 1), (2, "A5", 1.5), (4, "C#6", 1), (5, "A5", 1), (6, "E5", 1)], [(0, "F#5", 1), (1, "A5", 1), (2, "D6", 3)]]


def _flauto(f, d):
    n = int(d * S.SR)
    t = np.arange(n) / S.SR
    x = 0.85 * S.triangle(f * (1 + 0.006 * np.sin(2 * np.pi * 5 * t) * np.clip(t * 6, 0, 1)), d)[:n] + 0.15 * S.sine(f * 2, d)[:n]
    return x * S.env(n, 0.012, 0.08, 0.7, 0.04)


def _grammofono(x, a, b):
    """1987: banda stretta, velocità che ondeggia, fruscio e scoppiettii."""
    i, j = int(a * S.SR), min(len(x), int(b * S.SR))
    n = j - i
    k = np.arange(n)
    w = np.clip(k + 38 * np.sin(2 * np.pi * 0.9 * k / S.SR), 0, n - 1)
    rg = np.random.default_rng(1987)
    s = np.interp(w, k, x[i:j].mean(1))
    s = S.lowpass(s, 2600)
    s = 1.9 * (s - S.lowpass(s, 380))
    fru = S.lowpass(rg.normal(0, 0.012, n), 5000)
    fru[rg.integers(0, n, max(1, int((b - a) * 9)))] += rg.uniform(-0.5, 0.5, max(1, int((b - a) * 9)))
    x[i:j] = (s + S.lowpass(fru, 6000))[:, None]


def _pizz(f, d=0.22):
    x = 0.75 * S.triangle(f, d) + 0.25 * S.square(f, d, 0.25)
    return x * np.exp(-np.arange(len(x)) / S.SR * 17) * S.env(len(x), 0.002, 0.2, 0.0, 0.01)


def _fagotto(f, d):
    n = int(d * S.SR)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * np.arange(n) / S.SR)
    x = 0.6 * S.square(f * vib, d, 0.18)[:n] + 0.4 * S.triangle(f * vib, d)[:n]
    return S.lowpass(x, 1700) * S.env(n, 0.012, 0.09, 0.62, 0.05)


def musica(dur, plan=((0, 2),)):
    buf = np.zeros((int(dur * S.SR) + S.SR, 2))
    for b in range(int(round(dur / BEAT))):
        t0, bar = b * BEAT, (b // 4) % 8
        lv = [v for t, v in plan if t <= t0 + 1e-6][-1]
        S.add(buf, S.sfx("tick"), t0, 0.5 if lv == 0 else 0.12, 0.25 if b % 2 else -0.25)
        if lv == 0:
            continue
        if lv == 5:                                                      # notte: restano l'orologio, una tuba stanca e il clarinetto
            S.add(buf, S.sfx("tick"), t0, 0.35, 0.25 if b % 2 else -0.25)
            if b % 4 == 0:
                f = S.note(GIRO[bar][0])
                S.add(buf, S.triangle(f, 1.2) * S.env(int(1.2 * S.SR), 0.02, 0.4, 0.4, 0.4), t0, 0.4)
                for o, n, d in NOTTE[bar]:
                    x = S.lowpass(S.square(S.note(n), d * 0.25, 0.5), 1500)
                    S.add(buf, x * S.env(len(x), 0.05, 0.1, 0.7, 0.12), t0 + o * BEAT / 2, 0.16, -0.2)
            continue
        r1, r2, acc = GIRO[bar] if lv != 6 else GIRO_DO[bar % 4]
        if lv == 6:
            h = np.diff(S.noise(0.07, b), prepend=0) * S.env(int(0.07 * S.SR), 0.001, 0.05, 0.0, 0.01)
            if b % 2:
                S.add(buf, h, t0, 0.13, 0.2)                             # battimani
            if b % 4 == 0:
                for o, n, d in FLAUTO[bar % 4]:
                    S.add(buf, _flauto(S.note(n), d * BEAT / 2 * 0.92), t0 + o * BEAT / 2, 0.26, -0.15)
        if b % 2 == 0:                                                   # tuba: fondamentale e quinta
            f, d = S.note(r1 if b % 4 == 0 else r2), 0.3
            x = 0.8 * S.triangle(f * np.linspace(1.03, 1, int(d * S.SR)), d) + 0.2 * S.square(f, d, 0.4)
            S.add(buf, x * S.env(len(x), 0.006, 0.12, 0.45, 0.07), t0, 0.5)
        for k in (0, 1) if b % 4 == 3 else (0,):                         # pizzicato in levare
            if b % 2:
                for i, n in enumerate(acc):
                    S.add(buf, _pizz(S.note(n)), t0 + k * BEAT / 2 + 0.006 * i, 0.15, -0.3 + 0.3 * i)
        if lv in (2, 3, 4) and b % 4 == 0:
            for o, n, d in (FAGOTTO_B if 41 <= t0 < 85 else FAGOTTO)[bar]:
                S.add(buf, _fagotto(S.note(n) * 0.94, 0.045), t0 + o * BEAT / 2 - 0.04 if t0 else 0, 0.12, 0.1)   # volata: inciampa
                S.add(buf, _fagotto(S.note(n), d * BEAT / 2 * 0.86), t0 + o * BEAT / 2, 0.3, 0.1)
        if lv in (3, 4) and b % 4 == 0:
            for o, n, d in CLARINETTO.get(bar, []):
                x = S.lowpass(S.square(S.note(n), d * 0.24, 0.5), 2600)
                S.add(buf, x * S.env(len(x), 0.004, 0.05, 0.5, 0.03), t0 + o * BEAT / 2, 0.13, -0.35)
        if lv == 3 and b % 2:
            h = np.diff(S.noise(0.05, b), prepend=0) * S.env(int(0.05 * S.SR), 0.001, 0.04, 0.0, 0.005)
            S.add(buf, h, t0, 0.07, 0.3)
    fine = [t for t, _ in plan[1:]] + [dur]
    for (t, v), e in zip(plan, fine):
        if v == 4 and t < dur:
            _grammofono(buf, t, min(e, dur))
    return buf[:int(dur * S.SR)]
