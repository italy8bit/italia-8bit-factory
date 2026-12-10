"""MUSICA DI NATALE chiptune (PROVA, 10/12/2026) per "La guerra di Natale": melodia originale, 120 BPM, Do maggiore.

Strumenti fatti in codice con engine/audio/synth.py: melodia a onda quadra 25% con vibrato, campanelli (glockenspiel:
seno + armonica che si spegne), sonagli da slitta (rumore acuto sugli ottavi), basso "um-pa" a triangolo, cassa
morbida, accordi tenuti a triangolo. 30 battute = 60 s: A (8) + B (8) + A (8) + coda (6) che finisce sulla dominante
e torna alla battuta 1: il brano è un LOOP perfetto (le code delle note oltre i 60 s ripartono dall'inizio).
Dalla battuta 26 (52 s) la melodia scende di volume ("la musica scende" dello storyboard).
Uso: python3 -m tools.musica_natale -> output/tmp/musica_natale.wav (solo per ascoltarla).
"""
from __future__ import annotations

import numpy as np

from engine.audio import synth as S

SR, BEAT = S.SR, S.BEAT
BAR = 4 * BEAT

# accordi per battuta (basso, note dell'accordo)
C, Am, F, G, Dm, Em = ("C2", ["C4", "E4", "G4"]), ("A1", ["A3", "C4", "E4"]), ("F1", ["F3", "A3", "C4"]), \
    ("G1", ["G3", "B3", "D4"]), ("D2", ["D4", "F4", "A4"]), ("E2", ["E3", "G3", "B3"])
A_CH = [C, Am, F, G, C, Am, (Dm, G), C]
B_CH = [F, G, Em, Am, F, G, C, G]
CODA_CH = [F, G, C, Am, F, G]
ACCORDI = A_CH + B_CH + A_CH + CODA_CH                     # 30 battute

# melodia originale: (battito nella battuta, durata in battiti, nota)
A_MEL = [[(0, 1, "E5"), (1, 1, "G5"), (2, 2, "C6")],
         [(0, 1, "B5"), (1, 1, "A5"), (2, 2, "E5")],
         [(0, 1, "F5"), (1, 1, "A5"), (2, 1, "C6"), (3, 1, "A5")],
         [(0, 3, "G5"), (3, 1, "D5")],
         [(0, 1, "E5"), (1, 1, "G5"), (2, 1, "C6"), (3, 1, "E6")],
         [(0, 1, "D6"), (1, 1, "C6"), (2, 2, "A5")],
         [(0, 1, "F5"), (1, 1, "A5"), (2, 1, "G5"), (3, 1, "B5")],
         [(0, 3, "C6")]]
B_MEL = [[(0, .5, "A5"), (.5, .5, "A5"), (1, 1, "C6"), (2, 1, "A5"), (3, 1, "F5")],
         [(0, 1, "G5"), (1, 1, "B5"), (2, 2, "D6")],
         [(0, 1, "E5"), (1, 1, "G5"), (2, 1, "B5"), (3, 1, "G5")],
         [(0, 3, "C6"), (3, 1, "A5")],
         [(0, 1, "A5"), (1, 1, "C6"), (2, 1, "F6"), (3, 1, "E6")],
         [(0, 1, "D6"), (1, 1, "B5"), (2, 2, "G5")],
         [(0, .5, "E5"), (.5, .5, "G5"), (1, 1, "C6"), (2, 1, "E6"), (3, 1, "C6")],
         [(0, 4, "D6")]]
CODA_MEL = [[(0, 2, "A5"), (2, 2, "C6")], [(0, 2, "B5"), (2, 2, "D6")], [(0, 4, "C6")],
            [(0, 2, "A5"), (2, 2, "E5")], [(0, 2, "F5"), (2, 2, "A5")], [(0, 2, "G5"), (2, 2, "D5")]]
MELODIA = A_MEL + B_MEL + A_MEL + CODA_MEL


def _bell(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)
    return x * np.exp(-t * 3.2) * np.minimum(1, t / 0.002)


def _sleigh(seed):
    d = 0.09
    n = S.noise(d, seed)
    n = n - S.onepole(n, 5000)                               # solo la parte acuta: sonagli
    t = np.arange(len(n)) / SR
    return n * np.exp(-t * 45) * (1 + 0.6 * np.sin(2 * np.pi * 31 * t))


def musica(duration: float = 60.0, parte: str = "tutto") -> np.ndarray:
    """parte: "tutto", "ritmo" (basso + cassa: non si abbassa sotto la voce) o "melodia" (accordi, sonagli, melodia)."""
    tail = 3.0
    n = int((duration + tail) * SR)
    buf = np.zeros((n, 2))
    nbar = int(round(duration / BAR))
    for b in range(nbar):
        t0 = b * BAR
        ch = ACCORDI[b % len(ACCORDI)]
        halves = ch if isinstance(ch[0], tuple) else (ch, ch)
        lead_g = 0.15 if b < 26 else 0.15 * (0.55 if b < 29 else 0.45)
        rit, mel = parte in ("tutto", "ritmo"), parte in ("tutto", "melodia")
        for k in range(4):                                   # basso um-pa + cassa morbida + accordi in levare
            root, tones = halves[k // 2]
            tb = t0 + k * BEAT
            f = S.note(root) * (1.5 if k % 2 else 1.0)
            bs = 0.8 * S.triangle(f, BEAT * 0.8) + 0.2 * S.square(f, BEAT * 0.8, 0.5)
            if rit:
                S.add(buf, bs * S.env(len(bs), 0.003, 0.1, 0.5, 0.05), tb, 0.42)
            kk = S.sine(np.linspace(120, 45, int(0.14 * SR)), 0.14)          # cassa morbida su ogni battito (120 BPM)
            if rit:
                S.add(buf, kk * S.env(len(kk), 0.001, 0.12, 0.0, 0.01), tb, 0.6)
            if not mel:
                continue
            for i, nt in enumerate(tones):
                a = S.triangle(S.note(nt), BEAT * 0.4)
                S.add(buf, a * S.env(len(a), 0.004, 0.08, 0.35, 0.05), tb + BEAT / 2, 0.06, -0.3 + 0.3 * i)
        if not mel:
            continue
        for k in range(8):                                   # sonagli sugli ottavi (accento sul battito)
            S.add(buf, _sleigh(b * 8 + k), t0 + k * BEAT / 2, 0.22 if k % 2 == 0 else 0.13, 0.4)
        for bt, d, nt in MELODIA[b % len(MELODIA)]:          # melodia: quadra 25% + campanello un'ottava sopra
            f = S.note(nt)
            dd = d * BEAT * 0.9
            vib = f * (1 + 0.005 * np.sin(2 * np.pi * 5.5 * np.arange(int(dd * SR)) / SR))
            m = S.square(vib, dd, 0.25)
            S.add(buf, m * S.env(len(m), 0.004, 0.08, 0.6, 0.06), t0 + bt * BEAT, lead_g, 0.15)
            if 8 <= b < 16 or b >= 24:
                S.add(buf, _bell(f * 2, min(1.2, d * BEAT + 0.6)), t0 + bt * BEAT, 0.07, -0.2)
            else:
                S.add(buf, _bell(f, min(1.0, d * BEAT + 0.4)), t0 + bt * BEAT, 0.05, -0.2)
    m = int(duration * SR)
    out = buf[:m].copy()
    out[: n - m] += buf[m:]                                  # loop perfetto: le code tornano all'inizio
    return out


if __name__ == "__main__":
    S.write_wav("output/tmp/musica_natale.wav", musica() * 0.8)
    print("scritto output/tmp/musica_natale.wav")
