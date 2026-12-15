"""Musica ed effetti di "The history of pizza" (96 s, 120 BPM, chiptune originale in codice). PROVA 14/12/2026.

La minore con sapore napoletano (mandolino a tremolo, basso saltellante). 48 battute da 2 s, un accordo per battuta;
ogni sezione segue un luogo (tempi dalle voci, tools/voce_storia_pizza.py):
  pizzeria (0-6,7)  leggera | Gaeta 997 (6,7-17)  misteriosa, senza rullante | vicolo (17-24)  piena col mandolino
  Plebiscito 1889 (24-38,5)  piena; lo "scratch" a 30,5 ferma il nastro e la musica riparte | basso (38,5-46,6) rada
  Canada e plastico (46,6-76,6)  piena | chiusura in pizzeria (76,6-90)  dolce, poi Mi -> La dell'inizio (loop).
Il loop è perfetto: le code oltre la fine si sommano all'inizio.
"""
from __future__ import annotations

import numpy as np

from engine.audio import synth as S

SR, BEAT = S.SR, S.BEAT
DUR = 96.0

Am, Dm, E7, F_, G_, C_ = (("A1", ["A4", "C5", "E5"]), ("D2", ["D4", "F4", "A4"]), ("E2", ["E4", "G#4", "B4"]),
                          ("F1", ["F4", "A4", "C5"]), ("G1", ["G4", "B4", "D5"]), ("C2", ["E4", "G4", "C5"]))
GIRO = [Am, Am, Dm, E7, Am, F_, E7, Am, C_, G_, Am, E7, F_, G_, C_, E7]     # giro da 16, ripetuto
BATTUTE = [GIRO[i % 16] for i in range(47)] + [E7]                          # l'ultima torna sul La dell'inizio


def sezione(bar):
    """Testo v3 (15/12): pizzeria leggera, Gaeta misteriosa, Napoli-1889-Canada piena, chiusura dolce."""
    t = bar * 2.0
    if t < 8.0:
        return "leggera"
    if t < 24.0:
        return "dolce"
    if t >= 82.0:
        return "dolce"
    return "piena"


FRASE = [[0, None, 1, 2, None, 1, 0, None], [2, 3, None, 1, 0, None, 1, 2]]


def musica(dur=DUR, scratch=30.5):
    n = int(dur * SR)
    buf = np.zeros((n + 2 * SR, 2))
    alti = np.zeros_like(buf)
    for bar, (root, tones) in enumerate(BATTUTE):
        sz = sezione(bar)
        dolce, rada, leggera = sz == "dolce", sz == "rada", sz == "leggera"
        for k in range(4):
            b = bar * 4 + k
            t0 = b * BEAT
            fb = S.note(root) * (1.5 if k % 2 else 1)                 # basso saltellante: tonica, quinta
            d = BEAT / 2 * (0.9 if dolce else 0.55)
            bs = 0.8 * S.triangle(fb, d) + 0.2 * S.square(fb, d, 0.5)
            S.add(buf, bs * S.env(len(bs), 0.003, 0.07, 0.2, 0.03), t0, 0.3)
            if not dolce:
                kk = S.sine(np.linspace(130, 60, int(0.09 * SR)), 0.09)
                S.add(buf, kk * S.env(len(kk), 0.001, 0.08, 0.0, 0.01), t0, 0.6 if leggera else 0.85)
            if k % 2 and not dolce and not leggera:
                sn = S.noise(0.11, b) * S.env(int(0.11 * SR), 0.001, 0.09, 0.0, 0.01)
                S.add(buf, sn, t0, 0.12 if rada else 0.16)
            hh = np.diff(S.noise(0.035, b + 500), n=3, prepend=[0, 0, 0]) / 4
            S.add(buf, hh, t0 + BEAT / 2, 0.05 if dolce else 0.08, 0.3)
        passi = 8 if dolce else 16                                    # arpeggio
        for s in range(passi):
            fa = S.note(tones[s % 3])
            a = S.triangle(fa, 4 * BEAT / passi * 0.85)
            S.add(buf, a * S.env(len(a), 0.002, 0.04, 0.35, 0.02), bar * 4 * BEAT + s * 4 * BEAT / passi, 0.07, -0.35)
        if sz in ("piena", "dolce") and bar < 44:                     # melodia: mandolino (piena) o triangolo (dolce)
            fr = FRASE[bar % 2]
            for e in range(8):
                idx = fr[e]
                if idx is None:
                    continue
                fm = S.note(tones[idx % 3]) * 2
                while fm > 1300:
                    fm /= 2
                d = BEAT / 2 * 0.9
                m = S.triangle(fm, d) * S.env(int(d * SR), 0.004, 0.06, 0.55, 0.05) if dolce else S._mandolin(fm, d)
                S.add(alti, m, bar * 4 * BEAT + e * BEAT / 2, 0.16 if dolce else 0.13, 0.25)
    X = np.fft.rfft(alti, axis=0)
    fq = np.fft.rfftfreq(alti.shape[0], 1 / SR)
    buf += np.fft.irfft(X * (1 / np.sqrt(1 + (250 / np.maximum(fq, 1)) ** 12))[:, None], n=alti.shape[0], axis=0)
    if scratch is not None:                                           # "Except...": il nastro si ferma, poi riparte
        S.tape_stop(buf, scratch, 0.3)
        i0, i1 = int((scratch + 0.3) * SR), int((scratch + 0.75) * SR)
        buf[i0:i1] = 0
        r = int(0.08 * SR)
        buf[i1:i1 + r] *= np.linspace(0, 1, r)[:, None]
    out = buf[:n].copy()
    out[: buf.shape[0] - n] += buf[n:]
    return out


# ---------------------------------------------------------------- effetti in più
def _blip(k):
    sc = ["A5", "B5", "C6", "D6", "E6", "F6", "G#6", "A6"]
    f1 = S.note(sc[k % 8]) * (2 if k >= 8 else 1)
    a = S.square(f1, 0.06, 0.25) * S.env(int(0.06 * SR), 0.001, 0.05, 0.4, 0.01)
    return a


def fischio():
    """Fischio del parcheggiatore: due note acute col trillo (fi-fiiii)."""
    out = np.zeros(int(0.9 * SR))
    for t0, f0, f1, d in ((0.0, 2100, 2500, 0.16), (0.24, 2000, 2700, 0.55)):
        n = int(d * SR)
        t = np.arange(n) / SR
        f = np.linspace(f0, f1, n) * (1 + 0.02 * np.sin(2 * np.pi * 28 * t))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.15 * S.noise(d, 7)[:n]
        s *= S.env(n, 0.01, d * 0.6, 0.7, 0.05)
        out[int(t0 * SR):int(t0 * SR) + n] += s
    return out * 0.5


def sfrigolio(d=2.0, seed=3):
    """Olio che frigge: rumore alto con scoppiettii."""
    n = int(d * SR)
    x = S.noise(d, seed)[:n]
    x = x - S.onepole(x, 3000)
    rng = np.random.default_rng(seed)
    for _ in range(int(d * 40)):
        i = rng.integers(0, n - 200)
        x[i:i + 200] += rng.uniform(0.5, 1.5) * np.exp(-np.arange(200) / 30) * rng.choice([-1, 1])
    e = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.15 * SR))
    return x * e * 0.35


def fuoco(d=2.0, seed=5):
    """Il forno: soffio basso e crepitii di legna."""
    n = int(d * SR)
    x = S.onepole(S.noise(d, seed)[:n], 500) * 2.5
    rng = np.random.default_rng(seed)
    for _ in range(int(d * 12)):
        i = rng.integers(0, n - 300)
        x[i:i + 300] += rng.uniform(0.3, 1.0) * np.exp(-np.arange(300) / 50) * rng.choice([-1, 1])
    e = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.2 * SR))
    return x * e * 0.4


def onde(d=1.6, seed=9):
    n = int(d * SR)
    x = S.onepole(S.noise(d, seed)[:n], 900)
    t = np.arange(n) / SR
    return x * (0.5 - 0.5 * np.cos(2 * np.pi * t / d)) * 1.2


def effetti(cues, dur=DUR):
    """cues: (tempo, tipo[, n]) -> stereo. Tipi in più: blip (n), fischio, sfrigolio (durata), fuoco (durata), onde."""
    n = int(dur * SR)
    buf = np.zeros((n + 3 * SR, 2))
    for i, c in enumerate(cues):
        t, kind = c[0], c[1]
        if kind == "blip":
            S.add(buf, _blip(c[2]), t, 0.3, 0.12 * np.sin(i))
        elif kind == "fischio":
            S.add(buf, fischio(), t, 0.45, 0.2)
        elif kind == "sfrigolio":
            S.add(buf, sfrigolio(c[2], i), t, 0.4)
        elif kind == "fuoco":
            S.add(buf, fuoco(c[2], i), t, 0.5)
        elif kind == "onde":
            S.add(buf, onde(), t, 0.5)
        elif kind == "click":
            S.add(buf, S.sfx("click", i), t, 0.22, 0.3 * np.sin(i))
        else:
            S.add(buf, S.sfx(kind, i), t, 0.45)
    out = buf[:n].copy()
    out[: buf.shape[0] - n] += buf[n:]
    return out
