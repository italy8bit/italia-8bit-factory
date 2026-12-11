"""Musica di "Made in Italy, one brand per region" (30 s, 120 BPM, chiptune originale in codice).

Re maggiore, allegra. 15 battute da 2 s (4 battiti):
  0      intro (solo arpeggio + basso)                       0-2 s
  1-11   giro D - A - Bm - G con melodia (le 20 regioni)      2-24 s
  12     payoff: accordo pieno di G -> A                      24-26 s (accordo sul 25,0)
  13     open loop: D con melodia più rada                    26-28 s
  14     raccordo: A (dominante) che torna sul D dell'intro   28-30 s
Il loop è perfetto: le code che passano i 30 s si sommano all'inizio (stesso brano a giro).
Effetti: blip a ogni pop (sale di un grado per regione), whoosh, rombo chiptune (Ferrari), bicchieri (Averna).
"""
from __future__ import annotations

import numpy as np

from engine.audio import synth as S

SR, BEAT = S.SR, S.BEAT
DUR = 30.0

# accordi: (basso, note dell'accordo)
D_, A_, Bm, G_ = ("D2", ["D4", "F#4", "A4"]), ("A1", ["C#4", "E4", "A4"]), ("B1", ["B3", "D4", "F#4"]), ("G1", ["B3", "D4", "G4"])
BATTUTE = [D_] + [D_, A_, Bm, G_] * 2 + [D_, A_, Bm] + [G_, D_, A_]
# melodia (ottavi): indici nelle note dell'accordo (+3 = ottava sopra), None = pausa; due frasi che si alternano
FRASE = [[0, 1, 2, 3, None, 2, 1, 2], [3, None, 2, 1, 2, None, 4, 3]]
SCALA = ["D5", "E5", "F#5", "G5", "A5", "B5", "C#6", "D6"]


def _blip(k):
    """Blip del pop: due note quadre veloci, la seconda sale col contatore."""
    f1 = S.note(SCALA[k % 8]) * (2 if k >= 8 else 1) / 2
    f2 = f1 * 1.5
    a = S.square(f1, 0.04, 0.25) * S.env(int(0.04 * SR), 0.001, 0.03, 0.4, 0.01)
    b = S.square(f2, 0.07, 0.25) * S.env(int(0.07 * SR), 0.001, 0.05, 0.3, 0.02)
    return np.concatenate([a, b])


def _rombo():
    """Motore chiptune: quadra bassa che sale, con vibrato."""
    d = 0.6
    t = np.arange(int(d * SR)) / SR
    f = 55 + 70 * (t / d) ** 1.5 + 6 * np.sin(2 * np.pi * 28 * t)
    x = 0.6 * S.square(f, d, 0.3) + 0.4 * S.noise(d, 5) * 0.3
    return S.onepole(x, 1800) * S.env(len(x), 0.01, 0.2, 0.7, 0.15)


def _bicchieri():
    out = np.zeros(int(0.5 * SR))
    for i, (f, t0) in enumerate(((2637, 0.0), (3136, 0.11))):
        s = S.sine(np.full(int(0.35 * SR), f), 0.35) * S.env(int(0.35 * SR), 0.001, 0.3, 0.0, 0.05)
        s += 0.4 * S.sine(np.full(int(0.35 * SR), f * 2.7), 0.35) * S.env(int(0.35 * SR), 0.001, 0.15, 0.0, 0.02)
        a = int(t0 * SR)
        out[a:a + len(s)] += s
    return out


def musica(dur=DUR):
    """Musica a giro, lunga esattamente dur secondi (le code oltre la fine tornano all'inizio)."""
    n = int(dur * SR)
    buf = np.zeros((n + 2 * SR, 2))
    alti = np.zeros_like(buf)
    for bar, (root, tones) in enumerate(BATTUTE):
        for k in range(4):
            b = bar * 4 + k
            t0 = b * BEAT
            # basso: tonica sui battiti (niente note in levare: il controllo dei 120 BPM le scambierebbe per battiti)
            fb = S.note(root)
            for j, ff in enumerate((fb,)):
                d = BEAT / 2 * 0.6                 # staccato: tra un battito e l'altro i bassi si svuotano
                bs = 0.8 * S.triangle(ff, d) + 0.2 * S.square(ff, d, 0.5)
                S.add(buf, bs * S.env(len(bs), 0.003, 0.07, 0.15, 0.03), t0 + j * BEAT / 2, (0.32, 0.16)[j])
            if bar == 0 and k < 2:
                continue                      # intro: entra piano (primo secondo: solo basso e arpeggio)
            # batteria: cassa su ogni battito, rullante sul 2 e 4, charleston in levare
            kk = S.sine(np.linspace(130, 60, int(0.09 * SR)), 0.09)   # cassa corta: un solo colpo per battito
            S.add(buf, kk * S.env(len(kk), 0.001, 0.08, 0.0, 0.01), t0, 0.9)
            if k % 2:
                sn = S.noise(0.11, b) * S.env(int(0.11 * SR), 0.001, 0.09, 0.0, 0.01)
                S.add(buf, sn, t0, 0.17)
            hh = np.diff(S.noise(0.035, b + 500), n=3, prepend=[0, 0, 0]) / 4   # charleston senza bassi (3 derivate) * S.env(int(0.035 * SR), 0.0005, 0.03, 0.0, 0.004)
            S.add(buf, hh, t0 + BEAT / 2, 0.09, 0.3)
        # arpeggio triangolare a sedicesimi su tutta la battuta
        for s16 in range(16):
            fa = S.note(tones[s16 % 3])
            a = S.triangle(fa, BEAT / 4 * 0.85)
            S.add(buf, a * S.env(len(a), 0.002, 0.04, 0.3, 0.02), bar * 4 * BEAT + s16 * BEAT / 4, 0.08, -0.35)
        # melodia quadra (ottavi) dalle regioni in poi; payoff = accordo pieno; open loop più rado
        if 1 <= bar <= 11 or bar == 13:
            fr = FRASE[(bar // 2) % 2]
            for e in range(8):
                idx = fr[e]
                if idx is None or (bar == 13 and e % 2):
                    continue
                fm = S.note(tones[idx % 3]) * (2 if idx >= 3 else 1) * 2
                while fm > 1300:
                    fm /= 2
                d = BEAT / 2 * 0.8
                vib = fm * (1 + 0.004 * np.sin(2 * np.pi * 6 * np.arange(int(d * SR)) / SR))
                m = S.square(vib, d, 0.25)
                S.add(alti, m * S.env(len(m), 0.003, 0.05, 0.5, 0.04), bar * 4 * BEAT + e * BEAT / 2, 0.13, 0.25)
        if bar == 12:                          # accordo pieno sul 25,0 (G -> A, tenuto)
            for i, nn in enumerate(["A3", "C#4", "E4", "A4", "C#5", "E5"]):
                d = 1.4
                c = 0.5 * S.square(S.note(nn), d, 0.5) + 0.5 * S.triangle(S.note(nn), d)
                S.add(alti, c * S.env(len(c), 0.005, 0.3, 0.6, 0.4), 25.0, 0.07, (-0.3, 0.3)[i % 2] * 1.0)
    # melodia e accordo (onde quadre): via tutto sotto 250 Hz. La banda bassa resta a cassa e basso, sui battiti:
    # il controllo dei 120 BPM legge quella banda, e le note in levare lo ingannavano
    X = np.fft.rfft(alti, axis=0)
    fq = np.fft.rfftfreq(alti.shape[0], 1 / SR)
    buf += np.fft.irfft(X * (1 / np.sqrt(1 + (250 / np.maximum(fq, 1)) ** 12))[:, None], n=alti.shape[0], axis=0)
    out = buf[:n].copy()
    out[: buf.shape[0] - n] += buf[n:]            # code oltre i 30 s -> inizio (loop senza stacco)
    return out


def effetti(cues, dur=DUR):
    """cues: (tempo, tipo[, n]) -> stereo. tipi: blip (n = numero della regione), whoosh, swish, rombo, bicchieri."""
    n = int(dur * SR)
    buf = np.zeros((n + 2 * SR, 2))
    for i, c in enumerate(cues):
        t, kind = c[0], c[1]
        if kind == "blip":
            S.add(buf, _blip(c[2]), t, 0.32, 0.1 * np.sin(i))
        elif kind == "rombo":
            S.add(buf, _rombo(), t, 0.35)
        elif kind == "bicchieri":
            S.add(buf, _bicchieri(), t, 0.22, 0.2)
        else:
            S.add(buf, S.sfx(kind, i), t, 0.45)
    out = buf[:n].copy()
    out[: buf.shape[0] - n] += buf[n:]
    return out
