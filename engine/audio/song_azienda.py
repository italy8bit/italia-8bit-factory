"""Musica di "Come funziona un'azienda italiana" (25/12/2026, PROVA): chiptune originale a 120 BPM.

Marcetta da documentario, seria e un po' goffa: tuba "oom", accordi pizzicati in levare "pah", fagotto che inciampa
(note di volata), controcanto di clarinetto. Re minore. Giro di 8 battute (16 s). plan = [(t, livello)]:
0 = solo orologio (tic-tac), 1 = tuba e pizzicato, 2 = + fagotto, 3 = + clarinetto e piatti. Deterministica.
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
        r1, r2, acc = GIRO[bar]
        if b % 2 == 0:                                                   # tuba: fondamentale e quinta
            f, d = S.note(r1 if b % 4 == 0 else r2), 0.3
            x = 0.8 * S.triangle(f * np.linspace(1.03, 1, int(d * S.SR)), d) + 0.2 * S.square(f, d, 0.4)
            S.add(buf, x * S.env(len(x), 0.006, 0.12, 0.45, 0.07), t0, 0.5)
        for k in (0, 1) if b % 4 == 3 else (0,):                         # pizzicato in levare
            if b % 2:
                for i, n in enumerate(acc):
                    S.add(buf, _pizz(S.note(n)), t0 + k * BEAT / 2 + 0.006 * i, 0.15, -0.3 + 0.3 * i)
        if lv >= 2 and b % 4 == 0:
            for o, n, d in FAGOTTO[bar]:
                S.add(buf, _fagotto(S.note(n) * 0.94, 0.045), t0 + o * BEAT / 2 - 0.04 if t0 else 0, 0.12, 0.1)   # volata: inciampa
                S.add(buf, _fagotto(S.note(n), d * BEAT / 2 * 0.86), t0 + o * BEAT / 2, 0.3, 0.1)
        if lv >= 3 and b % 4 == 0:
            for o, n, d in CLARINETTO.get(bar, []):
                x = S.lowpass(S.square(S.note(n), d * 0.24, 0.5), 2600)
                S.add(buf, x * S.env(len(x), 0.004, 0.05, 0.5, 0.03), t0 + o * BEAT / 2, 0.13, -0.35)
        if lv >= 3 and b % 2:
            h = np.diff(S.noise(0.05, b), prepend=0) * S.env(int(0.05 * S.SR), 0.001, 0.04, 0.0, 0.005)
            S.add(buf, h, t0, 0.07, 0.3)
    return buf[:int(dur * S.SR)]
