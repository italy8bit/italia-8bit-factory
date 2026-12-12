"""Musica di "Who is Alex Donghi?" (30 s, 120 BPM, chiptune originale in codice). PROVA 12/12/2026.

Sol maggiore, estate e un po' di spavalderia da boss. 15 battute da 2 s (4 battiti), un accordo per battuta:
  0-1    hook in spiaggia (0-4 s): basso e arpeggio, la batteria entra al battito 2 (dopo lo zoom)
  2-4    il vicolo (4-10 s): groove pieno con la melodia (Alex cammina a tempo)
  5-6    il bar (10-14 s): melodia
  7-8    "my mum" (14-18 s): dolce, senza rullante, melodia in triangolo più morbida
  8,75   accento sul 17,5 ("I'm here to teach you...")
  9-11   missione (18-24 s): pieno
  12-13  invito (24-28 s): più rado
  14     raccordo (28-30 s): Re (dominante) che torna sul Sol dell'inizio
Il loop è perfetto: le code oltre i 30 s si sommano all'inizio. Il mare (onda ogni 6 s) gira a ciclo chiuso.
Effetti: whoosh (zoom), passi, brindisi, blip delle etichette (salgono di grado), whip-pan, sorso.
"""
from __future__ import annotations

import numpy as np

from engine.audio import synth as S

SR, BEAT = S.SR, S.BEAT
DUR = 30.0

G_, Em, C_, D_, Am = (("G1", ["G4", "B4", "D5"]), ("E2", ["E4", "G4", "B4"]), ("C2", ["E4", "G4", "C5"]),
                      ("D2", ["F#4", "A4", "D5"]), ("A1", ["E4", "A4", "C5"]))
BATTUTE = [G_, Em, G_, Em, C_, D_, G_, C_, G_, Am, D_, G_, Em, C_, D_]
DOLCI = {7, 8}                       # "my mum"
RADE = {12, 13}                      # invito, più leggero
# melodia (ottavi): indici nelle note dell'accordo (+3 = ottava sopra), None = pausa: due frasi "spavalde"
FRASE = [[0, None, 2, 3, None, 2, 1, None], [3, 4, None, 2, 1, None, 0, 2]]
SCALA = ["G5", "A5", "B5", "D6"]


def _blip(k):
    f1 = S.note(SCALA[k % 4])
    a = S.square(f1, 0.05, 0.25) * S.env(int(0.05 * SR), 0.001, 0.04, 0.4, 0.01)
    b = S.square(f1 * 1.5, 0.08, 0.25) * S.env(int(0.08 * SR), 0.001, 0.06, 0.3, 0.02)
    return np.concatenate([a, b])


def _bicchieri():
    out = np.zeros(int(0.5 * SR))
    for f, t0 in ((2637, 0.0), (3136, 0.09)):
        s = S.sine(np.full(int(0.35 * SR), f), 0.35) * S.env(int(0.35 * SR), 0.001, 0.3, 0.0, 0.05)
        s += 0.4 * S.sine(np.full(int(0.35 * SR), f * 2.7), 0.35) * S.env(int(0.35 * SR), 0.001, 0.15, 0.0, 0.02)
        a = int(t0 * SR)
        out[a:a + len(s)] += s
    return out


def _passo(i):
    """Un passo morbido sul selciato (tonfo + grana)."""
    d = 0.09
    s = S.sine(np.linspace(180, 70, int(d * SR)), d) * 0.7 + S.noise(d, 40 + i) * 0.25
    return S.onepole(s, 1400) * S.env(int(d * SR), 0.001, 0.07, 0.0, 0.01)


def mare(dur=DUR, periodo=6.0):
    """Mare: rumore filtrato che sale e si ritira con l'onda (periodo 6 s: 5 onde in 30 s, ciclo chiuso)."""
    n = int(dur * SR)
    rng = np.random.default_rng(12)
    x = rng.standard_normal((n, 2))
    X = np.fft.rfft(x, axis=0)
    fq = np.fft.rfftfreq(n, 1 / SR)
    X *= (1 / np.sqrt(1 + (fq / 900) ** 4) * np.minimum(1, fq / 120))[:, None]
    x = np.fft.irfft(X, n=n, axis=0)                      # filtrato in frequenza = periodico su 30 s
    t = np.arange(n) / SR
    onda = 0.35 + 0.65 * (0.5 - 0.5 * np.cos(2 * np.pi * t / periodo)) ** 2
    return x * onda[:, None] / np.abs(x).max()


def musica(dur=DUR):
    n = int(dur * SR)
    buf = np.zeros((n + 2 * SR, 2))
    alti = np.zeros_like(buf)
    for bar, (root, tones) in enumerate(BATTUTE):
        dolce, rada = bar in DOLCI, bar in RADE
        for k in range(4):
            b = bar * 4 + k
            t0 = b * BEAT
            fb = S.note(root) * (1.5 if k == 2 and not dolce else 1)     # basso: tonica, quinta sul terzo battito
            d = BEAT / 2 * (0.9 if dolce else 0.6)
            bs = 0.8 * S.triangle(fb, d) + 0.2 * S.square(fb, d, 0.5)
            S.add(buf, bs * S.env(len(bs), 0.003, 0.07, 0.25 if dolce else 0.15, 0.03), t0, 0.32)
            if bar == 0 and k < 2:
                continue                                  # 0-1 s: lo zoom, solo basso e arpeggio
            kk = S.sine(np.linspace(130, 60, int(0.09 * SR)), 0.09)
            S.add(buf, kk * S.env(len(kk), 0.001, 0.08, 0.0, 0.01), t0, 0.55 if dolce else 0.9)
            if k % 2 and not dolce:
                sn = S.noise(0.11, b) * S.env(int(0.11 * SR), 0.001, 0.09, 0.0, 0.01)
                S.add(buf, sn, t0, 0.13 if rada else 0.17)
            hh = np.diff(S.noise(0.035, b + 500), n=3, prepend=[0, 0, 0]) / 4
            S.add(buf, hh, t0 + BEAT / 2, 0.05 if dolce else 0.09, 0.3)
        passi = 8 if dolce else 16                        # arpeggio: sedicesimi (ottavi nella parte dolce)
        for s in range(passi):
            fa = S.note(tones[s % 3])
            a = S.triangle(fa, 4 * BEAT / passi * 0.85)
            S.add(buf, a * S.env(len(a), 0.002, 0.04, 0.35, 0.02), bar * 4 * BEAT + s * 4 * BEAT / passi, 0.08, -0.35)
        if bar >= 2 and bar != 14:                        # melodia dal vicolo in poi
            fr = FRASE[bar % 2]
            for e in range(8):
                idx = fr[e]
                if idx is None or (rada and e % 2):
                    continue
                fm = S.note(tones[idx % 3]) * (2 if idx >= 3 else 1) * 2
                while fm > 1300:
                    fm /= 2
                d = BEAT / 2 * (0.95 if dolce else 0.8)
                vib = fm * (1 + 0.005 * np.sin(2 * np.pi * 6 * np.arange(int(d * SR)) / SR))
                m = S.triangle(vib, d) if dolce else S.square(vib, d, 0.25)
                S.add(alti, m * S.env(len(m), 0.004, 0.06, 0.55, 0.05), bar * 4 * BEAT + e * BEAT / 2,
                      0.2 if dolce else 0.12, 0.25)
    for i, nn in enumerate(["G3", "B3", "D4", "G4", "B4", "D5"]):  # accento sul 17,5
        c = 0.5 * S.square(S.note(nn), 0.9, 0.5) + 0.5 * S.triangle(S.note(nn), 0.9)
        S.add(alti, c * S.env(len(c), 0.004, 0.25, 0.5, 0.3), 17.5, 0.06, (-0.3, 0.3)[i % 2])
    X = np.fft.rfft(alti, axis=0)                         # gli alti senza bassi: la banda bassa resta ai battiti
    fq = np.fft.rfftfreq(alti.shape[0], 1 / SR)
    buf += np.fft.irfft(X * (1 / np.sqrt(1 + (250 / np.maximum(fq, 1)) ** 12))[:, None], n=alti.shape[0], axis=0)
    out = buf[:n].copy()
    out[: buf.shape[0] - n] += buf[n:]
    return out


def effetti(cues, dur=DUR):
    """cues: (tempo, tipo[, n]) -> stereo. tipi: blip (n), bicchieri, passo (n), sorso, e quelli di synth.sfx."""
    n = int(dur * SR)
    buf = np.zeros((n + 2 * SR, 2))
    for i, c in enumerate(cues):
        t, kind = c[0], c[1]
        if kind == "blip":
            S.add(buf, _blip(c[2]), t, 0.32, 0.1 * np.sin(i))
        elif kind == "bicchieri":
            S.add(buf, _bicchieri(), t, 0.22, 0.2)
        elif kind == "passo":
            S.add(buf, _passo(c[2]), t, 0.5, (-0.15, 0.15)[c[2] % 2])
        elif kind == "sorso":
            S.add(buf, S.sfx("sip", i), t, 0.4)
        else:
            S.add(buf, S.sfx(kind, i), t, 0.45)
    out = buf[:n].copy()
    out[: buf.shape[0] - n] += buf[n:]
    return out


CUES = ([(0.5, "whoosh"), (23.0, "whoosh"), (12.9, "bicchieri"), (29.0, "sorso")]
        + [(5.0 + 0.5 * i, "passo", i) for i in range(11)]
        + [(t, "blip", k) for k, t in enumerate((20.5, 21.15, 21.86, 22.54))])
