"""Musica di "La freccia, questa sconosciuta" (18/12/2026): chiptune originale a 120 BPM.

Giro di 5 battute (10 s): La minore - Fa - Do - Sol - Mi7, così 90 s = 9 giri esatti e la musica chiude il loop.
Basso a ottave che "rimbalza" come un lampeggio, charleston a ogni ottavo (il tic-tac della freccia), rullante sui 2 e 4,
melodia quadra un po' nervosa (Alex), risposta in triangolo (Spicchio). Livelli: plan = [(t, livello 0-2)].
Deterministica: tutto in codice con le primitive di engine/audio/synth.py.
"""
from __future__ import annotations

import numpy as np

from engine.audio import synth as S

BEAT = 0.5
GIRO = [("A1", ["A4", "C5", "E5"]), ("F1", ["F4", "A4", "C5"]), ("C2", ["E4", "G4", "C5"]),
        ("G1", ["D4", "G4", "B4"]), ("E1", ["E4", "G#4", "B4", "D5"])]
# melodia: indice nella triade per ottavo (8 per battuta), None = pausa; due frasi che si alternano a ogni giro
FRASE = [[0, None, 1, 2, None, 2, 1, None], [2, 1, None, 0, 1, None, 2, 3]]


def _note(n):
    return S.note(n)


def musica(dur, plan=((0, 1),)):
    sr = S.SR
    buf = np.zeros((int(dur * sr) + sr, 2))
    n_beat = int(round(dur / BEAT))

    def livello(t):
        lv = plan[0][1]
        for t0, v in plan:
            if t >= t0:
                lv = v
        return lv

    for b in range(n_beat):
        t0 = b * BEAT
        bar = b // 4
        root, tones = GIRO[bar % 5]
        lv = livello(t0)
        # basso: fondamentale sul battere, ottava in levare (rimbalzo)
        f = _note(root)
        for k, ff in enumerate((f, f * 2)):
            d = BEAT / 2 * 0.85
            bs = 0.7 * S.triangle(ff, d) + 0.3 * S.square(ff, d, 0.5)
            S.add(buf, bs * S.env(len(bs), 0.006 if k else 0.002, 0.08, 0.5, 0.03), t0 + k * BEAT / 2, 0.2 if k else 0.45)
        # cassa su ogni battito, rullante a rumore sui 2 e 4
        kk = S.sine(np.linspace(130, 45, int(0.15 * sr)), 0.15)
        S.add(buf, kk * S.env(len(kk), 0.001, 0.13, 0.0, 0.01), t0, 0.6)
        if b % 2 == 1 and lv >= 1:
            sn = S.noise(0.1, b)
            sn = (sn - S.onepole(sn, 400)) * S.env(int(0.1 * sr), 0.001, 0.08, 0.0, 0.01)   # niente bassi: il polso resta la cassa
            S.add(buf, sn, t0, 0.16)
        # charleston a ogni ottavo: il tic-tac della freccia
        for k in range(2):
            hh = np.diff(S.noise(0.03, b * 2 + k + 500), prepend=0) * S.env(int(0.03 * sr), 0.0005, 0.02, 0.0, 0.004)
            S.add(buf, hh, t0 + k * BEAT / 2, 0.06 if k else 0.03, 0.3 if k else -0.3)
        if lv == 0:
            continue
        # melodia quadra (ottavi)
        frase = FRASE[(bar // 5) % 2]
        for k in range(2):
            idx = frase[(b % 4) * 2 + k]
            if idx is None:
                continue
            fm = _note(tones[idx % len(tones)])
            while fm < 420:
                fm *= 2
            while fm > 1000:
                fm /= 2
            d = BEAT / 2 * 0.8
            m = S.square(fm * (1 + 0.003 * np.sin(2 * np.pi * 6 * np.arange(int(d * sr)) / sr)), d, 0.25)
            S.add(buf, m * S.env(len(m), 0.002, 0.05, 0.5, 0.03), t0 + k * BEAT / 2, 0.12 if lv == 1 else 0.16, 0.2)
        # risposta in triangolo nell'ultima battuta del giro (Spicchio): arpeggio che sale
        if bar % 5 == 4 and lv == 2:
            for k in range(4):
                fa = _note(tones[k % len(tones)])
                a = S.triangle(fa, BEAT / 4 * 0.9)
                S.add(buf, a * S.env(len(a), 0.002, 0.04, 0.3, 0.02), t0 + k * BEAT / 4, 0.1, -0.35)
    return buf[: int(dur * sr)]


if __name__ == "__main__":
    import os
    x = musica(20.0, [(0, 1), (10, 2)])
    os.makedirs("output/la_freccia", exist_ok=True)
    S.write_wav("output/la_freccia/musica_prova.wav", x / np.abs(x).max() * 0.8)
    print("output/la_freccia/musica_prova.wav")
