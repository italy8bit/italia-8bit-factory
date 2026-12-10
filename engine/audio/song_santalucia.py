"""Brano originale "santalucia60" (seme 1312): chiptune NATALIZIA da 60 s per il video di Santa Lucia.

120 BPM, sol maggiore, 30 battute da 2 s. Melodia ORIGINALE (non e' una canzone esistente): motivo di "carillon"
che scende e risale. Strumenti: campanelle da slitta (rumore acuto in sedicesimi), glockenspiel (sinusoidi con
armonica a 2,76x e coda lunga), melodia a onda quadra stretta, accordi a pad morbido, basso a triangolo, cassa leggera.
Buffer circolare: la fine (re7, dominante) risolve sull'inizio (sol): il video va in loop senza stacchi.

Sezioni (battute: secondi), allineate ai pezzi del video:
  1-4    0-8   borgo di notte: solo carillon e campanelle, piano (intro)
  5-10   8-20  Siracusa: entra il basso e la melodia A
  11-16 20-32  leggenda e occhi: melodia B, piu' ritmo
  17-19 32-38  sole: discesa (la melodia scende con il sole), poi pausa di notte
  20-23 38-46  Palermo: melodia A piena, festa (campanelle in sedicesimi, cassa)
  24-27 46-54  viaggio e Venezia: melodia B un'ottava sopra
  28-30 54-60  finale: carillon dell'inizio, ponte re7 che torna al sol
"""
from __future__ import annotations

import math

import numpy as np

from .song_pizza30 import Loop
from .synth import SR, note, square, triangle, sine, noise, env, onepole

BPM = 120
BEAT = 60.0 / BPM
BAR = 4 * BEAT
BARS = 30
DUR = BARS * BAR
SEED = 1312

CH = {"G": ["G", "B", "D"], "C": ["C", "E", "G"], "D7": ["D", "F#", "A", "C"], "Em": ["E", "G", "B"],
      "Am": ["A", "C", "E"], "D": ["D", "F#", "A"], "Bm": ["B", "D", "F#"]}
ROOT = {"G": "G1", "C": "C2", "D7": "D2", "Em": "E2", "Am": "A1", "D": "D2", "Bm": "B1"}
PROG = ("G C D7 G " "G C D7 G Em C " "D7 G Em Am D7 G " "C D7 G " "G C D7 G " "Em C D7 G " "G C D7").split()
assert len(PROG) == BARS, len(PROG)

# melodia ORIGINALE in ottavi ("~" tieni, "-" pausa); A = carillon che scende, B = frase che sale
A = ["B5 ~ A5 G5 D5 ~ G5 A5", "B5 ~ C6 B5 A5 ~ G5 -", "A5 ~ F#5 A5 D6 ~ C6 A5", "B5 ~ ~ ~ G5 - - -"]
B = ["E5 G5 B5 ~ A5 G5 E5 -", "E5 G5 C6 ~ B5 A5 G5 -", "F#5 A5 D6 ~ C6 A5 F#5 A5", "G5 ~ B5 ~ D6 ~ - -"]
DOWN = ["D6 C6 B5 A5 G5 F#5 E5 D5", "C5 ~ B4 ~ A4 ~ G4 ~", "- - - - - - - -"]
REST = ["- - - - - - - -"]
MELODY = REST * 4 + A + B[:2] + B + A[2:] + DOWN + A + B + A[:2] + ["A5 ~ ~ ~ D5 ~ ~ ~"]
assert len(MELODY) == BARS, len(MELODY)
OCTAVE_UP = set(range(23, 27))          # viaggio/Venezia: melodia un'ottava sopra
CHIME_BARS = set(range(0, 4)) | {18} | set(range(27, 30))     # 18 = la notte del sole: stelle


def _notes(lines):
    out = []
    for b, line in enumerate(lines):
        st = line.split()
        for i, s in enumerate(st):
            if s in "~-":
                continue
            d = 1
            while i + d < len(st) and st[i + d] == "~":
                d += 1
            out.append((b, b * BAR + i * BEAT / 2, d * BEAT / 2, note(s)))
    return out


def glock(f, d):
    n = int(d * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)
    return s * np.exp(-t * 3.2) * np.minimum(1, t / 0.002)


def bells(seed, d=0.06):
    n = noise(d, seed)
    n = n - onepole(n, 6500)
    return n * env(len(n), 0.0008, d * 0.8, 0.0, 0.005)


def section(bar):
    return ("intro" if bar < 4 else "sira" if bar < 10 else "legg" if bar < 16 else "sole" if bar < 19
            else "festa" if bar < 23 else "viaggio" if bar < 27 else "finale")


def music(seed: int = SEED) -> Loop:
    L = Loop(DUR)
    for bar, ch in enumerate(PROG):
        sec = section(bar)
        t_bar = bar * BAR
        night = sec in ("intro", "finale") or bar == 18
        for beat in range(4):
            t0 = t_bar + beat * BEAT
            # basso (non nell'intro e nella notte del sole)
            if not night:
                f = note(ROOT[ch]) * (1.5 if beat % 2 else 1)
                d = BEAT * (0.5 if sec in ("sira", "viaggio") else 0.85)
                bs = triangle(f, d)
                L.add(bs * env(len(bs), 0.003, 0.1, 0.6, 0.04), t0, 0.5)
            # cassa leggera e rullante "a spazzola"
            if sec in ("legg", "festa", "viaggio") and beat % 2 == 0:
                k = sine(np.linspace(140, 45, int(0.14 * SR)), 0.14)
                L.add(k * env(len(k), 0.001, 0.12, 0.0, 0.01), t0, 0.55)
            if sec in ("festa",) and beat % 2 == 1:
                sn = noise(0.1, bar * 7 + beat) * env(int(0.1 * SR), 0.001, 0.08, 0.0, 0.01)
                L.add(sn - onepole(sn, 900), t0, 0.16)
            # campanelle da slitta: ottavi, sedicesimi nella festa, solo sui levare nell'intro
            sub = 4 if sec == "festa" else 2
            for h in range(sub):
                if sec in ("intro", "finale") and h == 0:
                    continue
                if bar == 18:
                    continue
                L.add(bells(bar * 97 + beat * 11 + h), t0 + h * BEAT / sub, 0.09 if sub == 2 else 0.07, 0.35)
            # pad morbido (accordo tenuto sui tempi 1 e 3)
            if beat % 2 == 0 and bar != 18:
                for q, nm in enumerate(CH[ch][:3]):
                    fa = note(f"{nm}4")
                    dd = BEAT * 1.9
                    p = 0.5 * square(fa, dd, 0.5) + 0.5 * square(fa * 1.003, dd, 0.5)
                    p = onepole(p, 1600)
                    L.add(p * env(len(p), 0.08, 0.3, 0.6, 0.3), t0, 0.03, -0.4 + 0.4 * q)
        # carillon (arpeggio di glockenspiel) nell'intro e nel finale
        if bar in CHIME_BARS:
            arp = CH[ch] + [CH[ch][0]]
            for i in range(8):
                nm = arp[i % len(arp)]
                L.add(glock(note(f"{nm}{6 if i % 4 == 3 else 5}"), 1.2), t_bar + i * BEAT / 2, 0.13, 0.2 * math.sin(i))
    # melodia: quadra stretta + raddoppio di glockenspiel sulle note lunghe
    for bar, t0, d, f in _notes(MELODY):
        if bar in OCTAVE_UP:
            f *= 2 if f < 1000 else 1
        vib = f * (1 + 0.004 * np.sin(2 * np.pi * 5 * np.arange(int(d * 0.9 * SR)) / SR))
        m = square(vib, d * 0.9, 0.25) * 0.7 + square(vib, d * 0.9, 0.5) * 0.3
        m = onepole(m, 5000)
        L.add(m * env(len(m), 0.003, 0.05, 0.6, 0.04), t0, 0.12, 0.1)
        if d >= BEAT:
            L.add(glock(f, 1.0), t0, 0.06, -0.2)
    return L


def track(duration: float) -> np.ndarray:
    """Musica stereo lunga `duration` (il brano gira in loop se il video e' piu' lungo di 60 s)."""
    buf = music().buf
    n = int(round(duration * SR))
    reps = int(math.ceil(n / len(buf)))
    return np.tile(buf, (reps, 1))[:n] * 0.9
