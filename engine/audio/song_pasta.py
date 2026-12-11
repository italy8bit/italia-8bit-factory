"""Musica di "5 pastas, 5 pairings" (60 s, 120 BPM, chiptune originale in codice). Stato: PROVA.

Stesso stile di Made in Italy (basso a triangolo sui battiti, cassa su ogni battito, rullante sul 2 e 4, arpeggio
triangolare a sedicesimi, melodia quadra a ottavi), ma in Do maggiore con un giro suo: C - G - Am - F.
30 battute da 2 s (4 battiti):
  0-1    intro (arpeggio + basso, poi la batteria)            0-4 s     (le paste che girano)
  2-25   giro con melodia (2 frasi che si alternano)          4-52 s    (le 5 paste)
  26     stop: solo basso e cassa (la battuta del ketchup)     52-54 s
  27     payoff: "tutta la musica sale", accordo pieno         54-56 s
  28-29  chiusura come l'intro; la 29 è Sol (dominante)        56-60 s   e torna sul Do della battuta 0
Loop perfetto: le code che passano i 60 s si sommano all'inizio.
"""
from __future__ import annotations

import numpy as np

from engine.audio import synth as S

SR, BEAT = S.SR, S.BEAT
DUR = 60.0

C_, G_, Am, F_ = ("C2", ["C4", "E4", "G4"]), ("G1", ["B3", "D4", "G4"]), ("A1", ["A3", "C4", "E4"]), ("F1", ["A3", "C4", "F4"])
GIRO = [C_, G_, Am, F_]
BATTUTE = [GIRO[b % 4] for b in range(30)]          # la 29 è G_ (29 % 4 = 1): dominante che torna sul Do
FRASE = [[0, 2, 1, 2, 3, None, 2, 1], [3, 2, 4, None, 3, 2, 1, None]]
STOP, PAYOFF = 26, 27


def musica(dur=DUR):
    n = int(dur * SR)
    buf = np.zeros((n + 2 * SR, 2))
    alti = np.zeros_like(buf)
    for bar, (root, tones) in enumerate(BATTUTE):
        for k in range(4):
            b = bar * 4 + k
            t0 = b * BEAT
            fb = S.note(root)
            d = BEAT / 2 * 0.6
            bs = 0.8 * S.triangle(fb, d) + 0.2 * S.square(fb, d, 0.5)
            S.add(buf, bs * S.env(len(bs), 0.003, 0.07, 0.15, 0.03), t0, 0.32)
            if bar == 0 and k < 2:
                continue
            kk = S.sine(np.linspace(130, 60, int(0.09 * SR)), 0.09)
            S.add(buf, kk * S.env(len(kk), 0.001, 0.08, 0.0, 0.01), t0, 0.9)
            if bar == STOP:
                continue                                  # stop: niente rullante né charleston
            if k % 2:
                sn = S.noise(0.11, b) * S.env(int(0.11 * SR), 0.001, 0.09, 0.0, 0.01)
                S.add(buf, sn, t0, 0.17 if bar != PAYOFF else 0.24)
            hh = np.diff(S.noise(0.035, b + 500), n=3, prepend=[0, 0, 0]) / 4
            S.add(buf, hh, t0 + BEAT / 2, 0.09, 0.3)
        if bar != STOP:
            for s16 in range(16):
                fa = S.note(tones[s16 % 3]) * (2 if bar == PAYOFF else 1)
                a = S.triangle(fa, BEAT / 4 * 0.85)
                S.add(buf, a * S.env(len(a), 0.002, 0.04, 0.3, 0.02), bar * 4 * BEAT + s16 * BEAT / 4, 0.08, -0.35)
        if 2 <= bar <= 25 or bar == PAYOFF:
            fr = FRASE[(bar // 2) % 2]
            for e in range(8):
                idx = fr[e]
                if idx is None:
                    continue
                fm = S.note(tones[idx % 3]) * (2 if idx >= 3 else 1) * 2 * (2 if bar == PAYOFF else 1)
                while fm > 1600:
                    fm /= 2
                d = BEAT / 2 * 0.8
                vib = fm * (1 + 0.004 * np.sin(2 * np.pi * 6 * np.arange(int(d * SR)) / SR))
                m = S.square(vib, d, 0.25)
                S.add(alti, m * S.env(len(m), 0.003, 0.05, 0.5, 0.04), bar * 4 * BEAT + e * BEAT / 2, 0.13, 0.25)
        if bar == PAYOFF:                                  # accordo pieno di Do sul 54,0: la musica sale
            for i, nn in enumerate(["C4", "E4", "G4", "C5", "E5", "G5"]):
                dd = 1.6
                c = 0.5 * S.square(S.note(nn), dd, 0.5) + 0.5 * S.triangle(S.note(nn), dd)
                S.add(alti, c * S.env(len(c), 0.005, 0.3, 0.6, 0.4), bar * 4 * BEAT, 0.07, (-0.3, 0.3)[i % 2])
    X = np.fft.rfft(alti, axis=0)
    fq = np.fft.rfftfreq(alti.shape[0], 1 / SR)
    buf += np.fft.irfft(X * (1 / np.sqrt(1 + (250 / np.maximum(fq, 1)) ** 12))[:, None], n=alti.shape[0], axis=0)
    out = buf[:n].copy()
    out[: buf.shape[0] - n] += buf[n:]
    return out


def bip(dur):
    """Bip chiptune della parolaccia: quadra a 1 kHz, attacco e coda brevissimi."""
    x = 0.7 * S.square(np.full(int(dur * SR), 1000.0), dur, 0.5) + 0.3 * S.square(np.full(int(dur * SR), 2000.0), dur, 0.5)
    return x * S.env(len(x), 0.004, 0.01, 0.9, 0.02)


def effetti(cues, dur=DUR):
    """cues: (tempo, tipo). Tipi: quelli di synth.sfx (swish, pop, ping, whoosh, clink, pour, gurgle, tick...)."""
    n = int(dur * SR)
    buf = np.zeros((n + 2 * SR, 2))
    for i, (t, kind) in enumerate(cues):
        S.add(buf, S.sfx(kind, i), t, 0.45, 0.15 * np.sin(i))
    out = buf[:n].copy()
    out[: buf.shape[0] - n] += buf[n:]
    return out
