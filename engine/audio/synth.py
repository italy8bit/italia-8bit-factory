"""Audio generato in codice (numpy): musica chiptune originale + effetti sonori.

- Loop a 120 BPM (1 battuta = 0,5 s = 15 fotogrammi), giro Am - F/A - C - G/B
- Basso profondo su ogni battuta (A1 55 Hz, C2 65 Hz, B1 62 Hz): triangolo + quadra filtrata
- Melodia quadra (duty 25%) tra 400 e 1100 Hz, arpeggio triangolare, batteria a rumore
- Effetti: pop, click, whoosh, ping, tick, boom, tape-stop (rallentamento), riser (accelerazione)
- Master: circa -15 dB RMS, picchi attorno a -1,5 dBFS
Tutto deterministico (seme fisso): stesso video, stesso audio.
"""
from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

SR = 48000
BPM = 120
BEAT = 60.0 / BPM


def note(n: str) -> float:
    """'A4' -> 440 Hz."""
    names = {"C": -9, "C#": -8, "D": -7, "D#": -6, "E": -5, "F": -4, "F#": -3, "G": -2, "G#": -1,
             "A": 0, "A#": 1, "Bb": 1, "B": 2}
    pitch, octave = n[:-1], int(n[-1])
    return 440.0 * 2 ** ((names[pitch] + 12 * (octave - 4)) / 12)


# ---------------------------------------------------------------------------
# Oscillatori e inviluppi
# ---------------------------------------------------------------------------

def _t(dur):
    return np.arange(int(dur * SR)) / SR


def square(f, dur, duty=0.5):
    ph = (np.cumsum(np.broadcast_to(f, _t(dur).shape)) / SR) % 1.0
    return np.where(ph < duty, 1.0, -1.0)


def triangle(f, dur):
    ph = (np.cumsum(np.broadcast_to(f, _t(dur).shape)) / SR) % 1.0
    return 4 * np.abs(ph - 0.5) - 1


def sine(f, dur):
    return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, _t(dur).shape)) / SR)


def noise(dur, seed=0):
    return np.random.default_rng(seed).uniform(-1, 1, int(dur * SR))


def env(n, a=0.002, d=0.05, s=0.6, r=0.05, hold=None):
    """ADSR su n campioni."""
    t = np.arange(n) / SR
    total = n / SR
    hold = total - r if hold is None else hold
    e = np.where(t < a, t / max(a, 1e-6), 1.0)
    e = np.where((t >= a) & (t < a + d), 1 - (1 - s) * (t - a) / max(d, 1e-6), e)
    e = np.where((t >= a + d) & (t < hold), s, e)
    e = np.where(t >= hold, s * np.clip(1 - (t - hold) / max(r, 1e-6), 0, 1), e)
    return e


def lowpass(x, cutoff):
    """Filtro passa-basso a un polo (sufficiente per il colore chiptune)."""
    a = math.exp(-2 * math.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    # vettorizzato a blocchi con lfilter manuale: per durate brevi va bene il ciclo
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def onepole(x, cutoff):
    """Passa-basso veloce (ricorsione via scipy-free: media esponenziale a blocchi)."""
    if len(x) < 20000:
        return lowpass(x, cutoff)
    k = max(1, int(SR / (2 * math.pi * cutoff)))
    c = np.cumsum(np.concatenate([np.zeros(k), x]))
    return (c[k:] - c[:-k]) / k


def add(buf, sig, t0, gain=1.0, pan=0.0):
    """Mixa un segnale mono nel buffer stereo all'istante t0 (s)."""
    i0 = int(round(t0 * SR))
    if i0 >= buf.shape[0] or len(sig) == 0:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), buf.shape[0] - i0)
    l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    buf[i0:i0 + n, 0] += sig[:n] * gain * l * 1.414
    buf[i0:i0 + n, 1] += sig[:n] * gain * r * 1.414


# ---------------------------------------------------------------------------
# Musica
# ---------------------------------------------------------------------------

CHORDS = [  # (basso, note dell'accordo per arpeggio e melodia)
    ("A1", ["A4", "C5", "E5", "A5"]),
    ("A1", ["F4", "A4", "C5", "F5"]),
    ("C2", ["G4", "C5", "E5", "G5"]),
    ("B1", ["G4", "B4", "D5", "G5"]),
]
# melodia originale: indici nelle note dell'accordo per ottavi (8 per battuta... 2 per beat), -1 = pausa
MOTIF_A = [0, -1, 2, 1, 3, -1, 2, 1]
MOTIF_B = [3, 2, -1, 1, 2, -1, 0, 2]


def music(duration: float, seed: int = 8) -> np.ndarray:
    n = int(duration * SR) + SR
    buf = np.zeros((n, 2))
    beats = int(math.ceil(duration / BEAT)) + 1
    for b in range(beats):
        t0 = b * BEAT
        bar = b // 4
        root, tones = CHORDS[bar % 4]
        # basso su ogni battuta (triangolo + un po' di quadra, con "pump")
        f = note(root)
        dur = BEAT * 0.92
        bs = 0.75 * triangle(f, dur) + 0.25 * square(f, dur, 0.5)
        add(buf, bs * env(len(bs), 0.003, 0.12, 0.55, 0.05), t0, 0.55)
        # v4: cassa e sub-basso su OGNI battito (42-65 Hz, coda breve), rullante a rumore sui 2 e 4,
        # charleston in levare
        k = sine(np.linspace(140, 42, int(0.16 * SR)), 0.16)
        add(buf, k * env(len(k), 0.001, 0.14, 0.0, 0.01), t0, 0.7 if b % 2 == 0 else 0.6)
        if b % 2 == 1:
            sn = noise(0.12, b) * env(int(0.12 * SR), 0.001, 0.1, 0.0, 0.01)
            add(buf, sn, t0, 0.18)
        hh = np.diff(noise(0.04, b + 999), prepend=0) * env(int(0.04 * SR), 0.0005, 0.03, 0.0, 0.005)
        add(buf, hh, t0 + BEAT / 2, 0.10, 0.3)
        # arpeggio triangolare (sedicesimi) un'ottava sotto la melodia
        for k in range(4):
            fa = note(tones[(k + b) % 4]) / 2
            if fa < 200:
                fa *= 2
            a = triangle(fa, BEAT / 4 * 0.9)
            add(buf, a * env(len(a), 0.002, 0.04, 0.3, 0.02), t0 + k * BEAT / 4, 0.10, -0.35)
        # melodia quadra (ottavi), motivo A per 2 battute poi B
        motif = MOTIF_A if (bar // 2) % 2 == 0 else MOTIF_B
        for k in range(2):
            idx = motif[(b % 4) * 2 + k]
            if idx < 0:
                continue
            fm = note(tones[idx])
            while fm < 400:
                fm *= 2
            while fm > 1100:
                fm /= 2
            vib = fm * (1 + 0.004 * np.sin(2 * np.pi * 6 * _t(BEAT / 2 * 0.85)))
            m = square(vib, BEAT / 2 * 0.85, 0.25)
            add(buf, m * env(len(m), 0.003, 0.06, 0.55, 0.04), t0 + k * BEAT / 2, 0.16, 0.25)
    return buf[: int(duration * SR)]


# ---------------------------------------------------------------------------
# Musica "italiana": tarantella chiptune a sezioni (mandolino a tremolo, fisarmonica, basso alternato)
# ---------------------------------------------------------------------------
# Progressioni (una battuta = 4 battiti, 2 s): minore napoletano con la sesta napoletana e la dominante.
IT_SECTIONS = {
    "A": [("A2", "E2", ["A4", "C5", "E5"]), ("D2", "A2", ["D5", "F5", "A5"]), ("E2", "B1", ["E4", "G#4", "B4", "D5"]), ("A2", "E2", ["A4", "C5", "E5"])],
    "B": [("F2", "C3", ["F4", "A4", "C5"]), ("C2", "G2", ["E4", "G4", "C5"]), ("Bb1", "F2", ["D4", "F4", "Bb4"]), ("E2", "B1", ["E4", "G#4", "B4", "D5"])],
    "C": [("A2", "E2", ["A4", "C#5", "E5"]), ("D2", "A2", ["D5", "F#5", "A5"]), ("E2", "B1", ["E5", "G#5", "B5"]), ("A2", "E2", ["A4", "C#5", "E5"])],
    "D": [("D2", "A2", ["D5", "F5", "A5"]), ("A2", "E2", ["C5", "E5", "A5"]), ("E2", "B1", ["B4", "D5", "G#5"]), ("A2", "E2", ["A4", "C5", "E5"])],
}
# melodia: gradi (indici nelle note dell'accordo, +3 = ottava sopra) per ottavi; None = pausa. Diversa per sezione.
IT_MELODY = {
    "A": [0, 1, 2, None, 2, 1, 0, 1], "B": [2, None, 1, 2, 3, 2, 1, None],
    "C": [3, 2, 1, 2, 0, None, 1, 2], "D": [2, 2, 3, None, 1, 0, None, 1],
}


def _mandolin(f, dur, gain=1.0):
    """Nota di mandolino: quadra sottile ripetuta a tremolo (circa 12 colpi al secondo), con piccolo vibrato."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    fr = f * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t))
    x = square(fr, dur, 0.18)
    trem = 0.55 + 0.45 * (np.sin(2 * np.pi * 12 * t) > -0.2)
    return onepole(x * trem, 3800) * env(n, 0.004, dur * 0.7, 0.6, 0.03) * gain


def _accordion(freqs, dur):
    """Fisarmonica: due quadre leggermente stonate per nota (battimento), attacco morbido."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum(square(np.full(n, f), dur, 0.4) + square(np.full(n, f * 1.004), dur, 0.4) for f in freqs)
    x = onepole(x / (2 * len(freqs)), 1800)
    return x * env(n, 0.04, dur * 0.5, 0.75, 0.06) * (1 + 0.08 * np.sin(2 * np.pi * 4 * t))


def music_italian(duration: float, plan=None) -> np.ndarray:
    """plan: lista di (secondo d'inizio, sezione 'A'|'B'|'C'|'D'|'stop'). Ogni sezione dura finché inizia la successiva.
    'stop' = solo un pedale leggero (pause comiche lunghe). Senza plan: A A B B C C D D a giro."""
    n = int(duration * SR) + SR
    buf = np.zeros((n, 2))
    if not plan:
        plan = [(i * 8 * BEAT, "AABBCCDD"[i % 8]) for i in range(int(duration / (8 * BEAT)) + 2)]
    beats = int(math.ceil(duration / BEAT)) + 1
    for b in range(beats):
        t0 = b * BEAT
        sec = [p for p in plan if p[0] <= t0 + 1e-6]
        name = sec[-1][1] if sec else plan[0][1]
        if name == "stop":
            continue
        prog = IT_SECTIONS[name]
        bar = b // 4
        root, fifth, tones = prog[bar % 4]
        k = b % 4
        # basso alternato tonica-quinta (sui battiti), con "oom" corto
        fb = note(root if k % 2 == 0 else fifth)
        d = BEAT * 0.45
        bs = 0.8 * triangle(fb, d) + 0.2 * square(fb, d, 0.5)
        add(buf, bs * env(len(bs), 0.003, 0.15, 0.3, 0.04), t0, 0.5)
        # cassa leggera sull'1 e sul 3, tamburello (rumore acuto) sugli ottavi in levare
        if k % 2 == 0:
            kk = sine(np.linspace(130, 45, int(0.14 * SR)), 0.14)
            add(buf, kk * env(len(kk), 0.001, 0.12, 0.0, 0.01), t0, 0.55)
        tb = noise(0.05, b + 77); tb = tb - onepole(tb, 5000)
        add(buf, tb * env(len(tb), 0.001, 0.045, 0.0, 0.005), t0 + BEAT / 2, 0.09, 0.4)
        # fisarmonica sui levare ("pa" del oom-pa), accordo a 3 voci un'ottava sotto
        acc = _accordion([note(x) / 2 for x in tones[:3]], BEAT * 0.38)
        add(buf, acc, t0 + BEAT / 2, 0.16, -0.3)
        # mandolino: melodia a ottavi con tremolo
        mel = IT_MELODY[name]
        for j in range(2):
            idx = mel[(k * 2 + j) % 8]
            if idx is None:
                continue
            f = note(tones[idx % len(tones)]) * (2 if idx >= 3 else 1)
            while f > 1250:
                f /= 2
            while f < 420:
                f *= 2
            m = _mandolin(f, BEAT / 2 * 0.95)
            add(buf, m, t0 + j * BEAT / 2, 0.13, 0.3)
    return buf[: int(duration * SR)]


# ---------------------------------------------------------------------------
# Effetti sonori
# ---------------------------------------------------------------------------

def sfx(kind: str, seed: int = 0) -> np.ndarray:
    if kind == "pop":
        d = 0.14
        s = square(np.linspace(900, 260, int(d * SR)), d, 0.5) * 0.6 + sine(np.linspace(1200, 300, int(d * SR)), d)
        return s * env(len(s), 0.001, 0.12, 0.0, 0.01) * 0.6
    if kind == "click":
        d = 0.05
        s = square(np.full(int(d * SR), 2400.0), d, 0.3) + noise(d, seed) * 0.4
        return s * env(len(s), 0.0005, 0.04, 0.0, 0.005) * 0.5
    if kind == "tick":
        d = 0.03
        s = square(np.full(int(d * SR), 1800.0), d, 0.5)
        return s * env(len(s), 0.0005, 0.025, 0.0, 0.003) * 0.35
    if kind == "ping":
        d = 0.35
        s = sine(np.full(int(d * SR), 1760.0), d) + 0.5 * sine(np.full(int(d * SR), 2637.0), d)
        return s * env(len(s), 0.001, 0.3, 0.0, 0.02) * 0.3
    if kind == "whoosh":
        d = 0.42
        n = noise(d, seed + 5)
        n = n - onepole(n, 900)                           # passa-alto: soffio
        e = np.sin(np.linspace(0, np.pi, len(n))) ** 1.5
        return n * e * 0.9
    if kind == "boom":
        d = 0.4
        s = sine(np.linspace(90, 35, int(d * SR)), d) + 0.3 * onepole(noise(d, seed), 400)
        return s * env(len(s), 0.002, 0.35, 0.0, 0.03) * 0.8
    if kind == "riser":
        d = BEAT
        n = noise(d, seed + 9)
        n = n - onepole(n, 600)
        sw = square(np.linspace(300, 900, int(d * SR)), d, 0.5) * 0.15
        e = np.linspace(0, 1, len(n)) ** 2
        return (n * 0.6 + sw) * e * 0.7
    if kind == "swish":
        d = 0.22
        n = noise(d, seed + 3)
        n = n - onepole(n, 1500)
        return n * np.sin(np.linspace(0, np.pi, len(n))) * 0.45
    if kind == "water":                                   # acqua versata: gorgoglio filtrato
        d = 1.1
        n = noise(d, seed + 21)
        n = onepole(n, 2200) - onepole(n, 300)
        bub = np.zeros_like(n)
        rng = np.random.default_rng(seed + 4)
        for k in range(26):
            t0 = rng.uniform(0, d - 0.06)
            b = sine(np.linspace(500 + rng.uniform(0, 500), 1400 + rng.uniform(0, 600), int(0.04 * SR)), 0.04)
            i0 = int(t0 * SR)
            bub[i0:i0 + len(b)] += b * env(len(b), 0.002, 0.035, 0.0, 0.003) * 0.35
        e = np.minimum(1, np.linspace(0, 8, len(n))) * np.minimum(1, np.linspace(6, 0, len(n)))
        return (n * 1.6 + bub) * e * 0.5
    if kind == "spoon":                                   # cucchiaino nel barattolo/filtro: fruscio + tic metallico
        d = 0.18
        n = noise(d, seed + 30)
        n = n - onepole(n, 1800)
        tic = sine(np.full(int(0.05 * SR), 3200.0), 0.05) * env(int(0.05 * SR), 0.0005, 0.04, 0.0, 0.005)
        out = n * env(len(n), 0.005, 0.15, 0.0, 0.02) * 0.35
        out[:len(tic)] += tic * 0.3
        return out
    if kind == "clink":                                   # tintinnio sulla tazzina
        d = 0.5
        s = sum(sine(np.full(int(d * SR), f), d) * a for f, a in ((2950, 1.0), (4430, 0.5), (6120, 0.25)))
        return s * env(len(s), 0.0005, 0.45, 0.0, 0.02) * 0.22
    if kind == "flame":                                   # accensione del gas: scatto + soffio
        d = 0.7
        n = noise(d, seed + 40)
        n = onepole(n, 900)
        click = square(np.full(int(0.03 * SR), 1500.0), 0.03) * env(int(0.03 * SR), 0.0005, 0.025, 0.0, 0.003)
        e = np.minimum(1, np.linspace(0, 6, len(n))) * np.linspace(1, 0.3, len(n))
        out = n * e * 1.4
        out[:len(click)] += click * 0.4
        return out
    if kind == "gurgle":                                  # borbottio della moka: bolle che salgono
        d = 1.4
        out = np.zeros(int(d * SR))
        rng = np.random.default_rng(seed + 50)
        for k in range(22):
            t0 = rng.uniform(0, d - 0.12)
            ln = rng.uniform(0.05, 0.11)
            f0 = rng.uniform(140, 260)
            b = sine(np.linspace(f0, f0 * 2.6, int(ln * SR)), ln)
            i0 = int(t0 * SR)
            out[i0:i0 + len(b)] += b * env(len(b), 0.004, ln * 0.8, 0.0, 0.01) * 0.5
        hiss = onepole(noise(d, seed + 51), 3000) - onepole(noise(d, seed + 51), 800)
        return (out + hiss * 0.25 * np.linspace(0.3, 1, len(out))) * 0.7
    if kind == "sip":                                     # sorso: risucchio che sale
        d = 0.45
        n = noise(d, seed + 60)
        n = onepole(n, 1400) - onepole(n, 400)
        e = np.sin(np.linspace(0, np.pi, len(n))) ** 2
        return n * e * 1.2
    if kind == "pour":                                    # caffè versato nella tazzina
        d = 0.6
        n = noise(d, seed + 70)
        n = onepole(n, 1500) - onepole(n, 250)
        e = np.minimum(1, np.linspace(0, 10, len(n))) * np.minimum(1, np.linspace(5, 0, len(n)))
        return n * e * 0.9
    if kind == "steps":                                   # passi in soggettiva: 8 tonfi morbidi su sandali
        d = 4.0
        out = np.zeros(int(d * SR))
        for k in range(8):
            ln = 0.09
            th = onepole(noise(ln, seed + 80 + k), 500) * 2 + sine(np.linspace(90, 60, int(ln * SR)), ln) * 0.6
            th = th * env(len(th), 0.002, ln * 0.8, 0.0, 0.01)
            i0 = int(k * BEAT * SR)
            out[i0:i0 + len(th)] += th * (0.8 if k % 2 else 1.0)
        return out * 0.5
    if kind == "crowd":                                   # folla dell'arena: boato che cresce e cala
        d = 2.4
        n = noise(d, seed + 90)
        n = onepole(n, 1400) - onepole(n, 250)
        vox = np.zeros_like(n)
        rng = np.random.default_rng(seed + 91)
        for k in range(14):
            f0 = rng.uniform(180, 420)
            ln = rng.uniform(0.4, 1.0)
            t0 = rng.uniform(0, d - ln)
            v = square(np.linspace(f0, f0 * rng.uniform(1.1, 1.5), int(ln * SR)), ln, 0.4)
            v = onepole(v, 900) * env(len(v), 0.05, ln * 0.6, 0.3, 0.1)
            i0 = int(t0 * SR)
            vox[i0:i0 + len(v)] += v * 0.08
        e = np.sin(np.linspace(0, np.pi, len(n))) ** 0.7
        return (n * 1.6 + vox) * e
    if kind == "clang":                                   # spade e scudi
        d = 0.35
        s = sum(sine(np.full(int(d * SR), f), d) * a for f, a in ((1870, 1.0), (2630, 0.6), (3920, 0.4), (5210, 0.2)))
        s = s + noise(d, seed + 95) * 0.3
        return s * env(len(s), 0.0005, 0.3, 0.0, 0.02) * 0.35
    if kind == "splash":                                  # tuffo in piscina
        d = 0.8
        n = noise(d, seed + 99)
        n = n - onepole(n, 700)
        e = np.exp(-np.linspace(0, 6, len(n)))
        drop = sine(np.linspace(900, 300, int(0.12 * SR)), 0.12) * env(int(0.12 * SR), 0.001, 0.1, 0.0, 0.01)
        out = n * e * 1.1
        out[:len(drop)] += drop * 0.5
        return out
    if kind == "sparkle":                                 # scintilla sul dente: due toni brillanti (1,8 e 2,7 kHz)
        d = 0.45
        s = sine(np.full(int(d * SR), 1800.0), d) + 0.8 * sine(np.full(int(d * SR), 2700.0), d)
        s[int(0.07 * SR):] += 0.5 * sine(np.full(len(s) - int(0.07 * SR), 2700.0), d - 0.07)
        return s * env(len(s), 0.001, 0.4, 0.0, 0.02) * 0.28
    if kind == "ambience":                                # fruscio leggero del vicolo (5 s)
        d = 5.0
        n = noise(d, seed + 120)
        n = onepole(n, 1200) - onepole(n, 200)
        e = np.minimum(1, np.minimum(np.linspace(0, 10, len(n)), np.linspace(10, 0, len(n))))
        return n * e * 0.35
    if kind == "badum":                                   # ba-dum-tss dopo la battuta
        out = np.zeros(int(0.9 * SR))
        for k, f in enumerate((180, 140)):
            d = 0.12
            x = sine(np.linspace(f * 1.6, f, int(d * SR)), d) + 0.4 * onepole(noise(d, seed + k), 2500)
            add1 = x * env(len(x), 0.001, 0.1, 0.0, 0.01)
            i0 = int(k * 0.16 * SR); out[i0:i0 + len(add1)] += add1 * 0.7
        cym = noise(0.5, seed + 9); cym = cym - onepole(cym, 6000)
        i0 = int(0.32 * SR); out[i0:i0 + len(cym)] += cym * env(len(cym), 0.001, 0.45, 0.0, 0.03) * 0.5
        return out
    if kind == "scratch":                                 # disco graffiato (la musica si ferma di colpo)
        d = 0.35
        f = 300 + 900 * np.abs(np.sin(np.linspace(0, 3 * np.pi, int(d * SR))))
        x = square(f, d, 0.3) * 0.4 + (noise(d, seed + 3) - onepole(noise(d, seed + 3), 1500)) * 0.6
        return x * env(len(x), 0.002, 0.3, 0.0, 0.03) * 0.8
    if kind == "sadviolin":                               # violino triste chiptune (tre note che scendono)
        out = np.zeros(int(1.5 * SR))
        for k, n in enumerate(("E5", "D5", "B4")):
            d = 0.48
            fr = np.full(int(d * SR), note(n)) * (1 + 0.012 * np.sin(np.linspace(0, 40, int(d * SR))))
            x = onepole(square(fr, d, 0.25), 2500) * env(int(d * SR), 0.05, 0.35, 0.6, 0.08)
            i0 = int(k * 0.5 * SR); out[i0:i0 + len(x)] += x * 0.35
        return out
    if kind == "dundun":                                  # dun-dun-DUUUN
        out = np.zeros(int(1.6 * SR))
        for k, (n, d) in enumerate((("A2", 0.25), ("A2", 0.25), ("D#3", 0.9))):
            x = square(np.full(int(d * SR), note(n)), d, 0.5) * 0.5 + triangle(np.full(int(d * SR), note(n) / 2), d)
            x = onepole(x, 1200) * env(len(x), 0.005, d * 0.8, 0.4, 0.05)
            i0 = int((0, 0.3, 0.6)[k] * SR); out[i0:i0 + len(x)] += x * 0.6
        return out
    if kind == "horn":                                    # clacson chiptune (parcheggio)
        d = 0.5
        x = square(np.full(int(d * SR), 392.0), d, 0.5) + square(np.full(int(d * SR), 494.0), d, 0.5)
        x = x * env(len(x), 0.005, 0.1, 0.8, 0.05); x[int(0.22 * SR):int(0.28 * SR)] = 0
        return onepole(x, 3000) * 0.3
    if kind == "choir":                                   # coro "aaah" (la moka come una reliquia)
        d = 1.2
        x = sum(onepole(square(np.full(int(d * SR), note(n)) * (1 + 0.004 * np.sin(np.linspace(0, 30, int(d * SR)) + i)), d, 0.5), 1400)
                for i, n in enumerate(("C5", "E5", "G5", "C6")))
        return x * env(len(x), 0.25, 0.6, 0.6, 0.3) * 0.12
    return np.zeros(1)


CUE_SOUNDS = {
    "banner": [("swish", 0.0), ("pop", 0.25)],
    "badge": [("pop", 0.0), ("ping", 0.08)],
    "callout": [("click", 0.0), ("tick", 0.25)],
    "pop": [("pop", 0.0), ("ping", 0.06)],
    "rings": [("ping", 0.0)],
    "shock": [("boom", 0.0)],
    "burst": [("ping", 0.0)],
    "counter": [("tick", 0.0)],
    "gauge": [("click", 0.0)],
    "whoosh": [("whoosh", -0.05)],
    "speedup": [("riser", -BEAT), ("ping", 0.0)],
    "tick": [("tick", 0.0)],
    "ping": [("ping", 0.0)],
    "click": [("click", 0.0)],
    "water": [("water", 0.0)],
    "spoon": [("spoon", 0.0)],
    "clink": [("clink", 0.0), ("clink", 0.18)],
    "flame": [("click", 0.0), ("flame", 0.04)],
    "gurgle": [("gurgle", 0.0)],
    "sip": [("sip", 0.0)],
    "pour": [("pour", 0.0)],
    "label": [("pop", 0.0), ("ping", 0.06)],
    "swish": [("swish", 0.0)],
    "steps": [("steps", 0.0)],
    "sparkle": [("sparkle", 0.0)],
    "badum": [("badum", 0.0)],
    "scratch": [("scratch", 0.0)],
    "sadviolin": [("sadviolin", 0.0)],
    "dundun": [("dundun", 0.0)],
    "horn": [("horn", 0.0)],
    "choir": [("choir", 0.0)],
    "ambience": [("ambience", 0.0)],
    "crowd": [("crowd", 0.0)],
    "clang": [("clang", 0.0)],
    "splash": [("splash", 0.0)],
    "title": [("swish", -0.05), ("pop", 0.1), ("pop", 0.27), ("pop", 0.45), ("ping", 0.5)],
    "tapestop": [("whoosh", 0.0)],
}


def tape_stop(buf: np.ndarray, t: float, dur: float = 0.6) -> None:
    """Il nastro rallenta fino a fermarsi: velocità 1 -> 0 in `dur` secondi, tono che scende."""
    i0 = int(t * SR)
    n = int(dur * SR)
    if i0 + n >= buf.shape[0]:
        return
    rate = np.linspace(1.0, 0.0, n) ** 1.3
    pos = i0 + np.cumsum(rate)
    for ch in range(2):
        src = buf[:, ch].copy()
        buf[i0:i0 + n, ch] = np.interp(pos, np.arange(len(src)), src) * np.linspace(1, 0.2, n)


# ---------------------------------------------------------------------------
# Mix finale
# ---------------------------------------------------------------------------

def duck_env(duration: float, spans, depth: float = 0.35, fade: float = 0.08) -> np.ndarray:
    """Guadagno della musica: scende a `depth` durante gli intervalli (la voce), con rampe di `fade` s."""
    n = int(duration * SR)
    g = np.ones(n)
    t = np.arange(n) / SR
    for sp in spans:                                     # (inizio, fine) oppure (inizio, fine, profondità)
        a, b = sp[0], sp[1]
        dp = sp[2] if len(sp) > 2 else depth
        k = np.clip(np.minimum((t - (a - fade)) / fade, ((b + fade) - t) / fade), 0, 1)
        g = np.minimum(g, 1 - (1 - dp) * k)
    return g


MIX = {"music": 0.85, "fx": 0.9, "voice": 1.1, "duck": 0.35, "style": "classic", "plan": None}


def mix(duration: float, cues: list, rms_db: float = -15.0, peak_db: float = -3.2,
        voice: np.ndarray | None = None, duck=None) -> np.ndarray:
    """cues: lista di (tempo, tipo). voice: stereo (opzionale). duck: intervalli in cui la musica scende.
    Livelli e stile della musica da MIX (impostati dal video). Restituisce stereo float -1..1."""
    mus = music_italian(duration, MIX["plan"]) if MIX["style"] == "italian" else music(duration)
    if duck:
        # le battute vicine (pausa < duck_merge s) diventano un solo tratto: la musica non "pompa" tra una frase e l'altra
        spans = sorted([tuple(x) for x in duck if len(x) == 2])
        merged = []
        for a0, b0 in spans:
            if merged and a0 - merged[-1][1] < MIX.get("duck_merge", 0.0):
                merged[-1] = (merged[-1][0], max(merged[-1][1], b0))
            else:
                merged.append((a0, b0))
        merged += [tuple(x) for x in duck if len(x) > 2]                    # stop della musica: restano come sono
        mus *= duck_env(duration, merged, MIX["duck"], MIX.get("duck_fade", 0.08))[: mus.shape[0], None]
    if MIX.get("kick"):                                   # cassa a ogni battito fuori dal ducking (il ritmo resta)
        stops = [x for x in duck if len(x) > 2]
        kb = np.zeros_like(mus)
        for b in range(int(duration / BEAT) + 1):
            tb = b * BEAT
            if any(a0 <= tb <= b1 for a0, b1, *_ in stops):
                continue
            k = sine(np.linspace(120, 42, int(0.16 * SR)), 0.16)
            add(kb, k * env(len(k), 0.001, 0.14, 0.0, 0.01), tb, MIX["kick"])
        mus = mus + kb
    slow_spans = []
    for t, kind in cues:
        if kind == "tapestop":
            slow_spans.append(t)
    for t in slow_spans:
        tape_stop(mus, t)
    fx = np.zeros_like(mus)
    for i, (t, kind) in enumerate(cues):
        for name, dt in CUE_SOUNDS.get(kind, []):
            add(fx, sfx(name, i), t + dt, MIX["fx"], 0.15 * math.sin(i))
    out = mus * MIX["music"] + fx
    if voice is not None:
        vv = np.zeros_like(out)
        m = min(len(vv), len(voice))
        vv[:m] = voice[:m]
        out = out + vv * MIX["voice"]
    out = band_limit(out, 11000)            # spigoli delle onde quadre: evita picchi dopo l'AAC
    # porta l'RMS al livello richiesto, poi limitatore morbido per i picchi
    rms = np.sqrt(np.mean(out ** 2)) + 1e-9
    out *= 10 ** (rms_db / 20) / rms
    peak = 10 ** (peak_db / 20)
    for _ in range(3):
        over = np.abs(out) > peak * 0.7
        if not over.any():
            break
        knee = peak * 0.7
        mag = np.abs(out)
        comp = np.where(mag > knee, knee + (peak - knee) * np.tanh((mag - knee) / (peak - knee)), mag)
        out = np.sign(out) * comp
        rms = np.sqrt(np.mean(out ** 2))
        out *= min(10 ** (rms_db / 20) / rms, peak / (np.abs(out).max() + 1e-9))
    # micro-dissolvenze (20 ms): un attacco al campione 0 fa "sparare" l'AAC
    nf = int(0.02 * SR)
    ramp = np.linspace(0, 1, nf)[:, None]
    out[:nf] *= ramp
    out[-nf:] *= ramp[::-1]
    return np.clip(out, -1, 1)


def band_limit(x: np.ndarray, cutoff: float) -> np.ndarray:
    """Passa-basso morbido nel dominio delle frequenze (su tutto il brano)."""
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(x.shape[0], 1 / SR)
    g = 1 / np.sqrt(1 + (f / cutoff) ** 8)
    return np.fft.irfft(X * g[:, None], n=x.shape[0], axis=0)


def aac_peak(wav: Path) -> float:
    """Picco (dBFS) dopo codifica AAC 192k e decodifica: quello che sentirà davvero chi guarda."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        m4a = Path(td) / "a.m4a"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        str(m4a)], check=True)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(m4a), "-f", "f32le", "-ac", "2", "-ar", "48000", "-"],
                             capture_output=True, check=True).stdout
    d = np.frombuffer(raw, np.float32)
    return 20 * math.log10(np.abs(d).max() + 1e-12)


def mix_safe(duration: float, cues: list, path: Path, rms_db: float = -15.0, target_peak: float = -1.5,
             voice=None, duck=None):
    """Mix + verifica del picco dopo l'AAC; se serve, abbassa il limitatore e rifà (max 4 volte)."""
    peak_db = -3.2
    for _ in range(4):
        data = mix(duration, cues, rms_db, peak_db, voice, duck)
        write_wav(path, data)
        p = aac_peak(path)
        if p <= target_peak:
            break
        peak_db -= (p - target_peak) + 0.3
    return data, p


def click_track(duration: float, bpm: float, offset: float = 0.0) -> np.ndarray:
    """Clic su ogni battuta (più acuto ogni 4): serve solo a controllare il montaggio."""
    buf = np.zeros((int(duration * SR), 2))
    beat = 60.0 / bpm
    k = 0
    while offset + k * beat < duration:
        f = 1760.0 if k % 4 == 0 else 1100.0
        s = sine(np.full(int(0.04 * SR), f), 0.04) * env(int(0.04 * SR), 0.001, 0.035, 0.0, 0.004)
        add(buf, s, offset + k * beat, 0.5)
        k += 1
    return np.clip(buf, -1, 1)


def write_wav(path: str | Path, data: np.ndarray) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(data, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


def levels(data: np.ndarray) -> tuple[float, float]:
    rms = 20 * math.log10(np.sqrt(np.mean(data ** 2)) + 1e-12)
    peak = 20 * math.log10(np.abs(data).max() + 1e-12)
    return rms, peak


# ---------------------------------------------------------------------------
# Voce: segnaposto "8-bit" a sillabe (stessa mappa di lettere della bocca del lupo) o file vero
# ---------------------------------------------------------------------------

def _viseme(ch: str) -> str:
    c = ch.lower()
    if c in "aà": return "A"
    if c in "eièéy": return "E"
    if c in "oò": return "O"
    if c in "uùwq": return "U"
    if c in "mbp": return "M"
    if c in "fv": return "F"
    if c.isalpha(): return "C"
    return "rest"


VOWEL_F = {"A": 1.0, "E": 1.12, "O": 0.92, "U": 0.84}


def chip_voice(lines: list, duration: float, base: float = 150.0) -> np.ndarray:
    """Voce segnaposto in stile videogioco: ogni vocale è un "bip" a onda quadra filtrata (tono medio-basso,
    sale sui punti esclamativi e scende alla fine della frase), consonanti = brevi soffi. Tempi identici
    al lip sync del lupo (ogni carattere occupa lo stesso tempo della battuta)."""
    buf = np.zeros((int(duration * SR), 2))
    for ln in lines:
        text, t0, t1 = ln["text"], float(ln["t0"]), float(ln["t1"])
        n = len(text)
        step = (t1 - t0) / max(n, 1)
        excl = text.strip().endswith("!")
        for i, ch in enumerate(text):
            v = _viseme(ch)
            t = t0 + i * step
            pos = i / max(n - 1, 1)
            f = base * (1.25 if excl else 1.0) * (1.08 - 0.22 * pos ** 2)
            if v in VOWEL_F:
                d = step * 1.6
                k = int(d * SR)
                fr = np.full(k, f * VOWEL_F[v]) * (1 + 0.04 * np.sin(np.linspace(0, 9, k)))
                sig = square(fr, d, 0.35) * 0.6 + triangle(fr * 2, d) * 0.3
                sig = onepole(sig, 1800 if v in "AE" else 1100)
                add(buf, sig * env(k, 0.006, d * 0.5, 0.5, 0.02), t, 0.55)
            elif v == "M":
                d = step * 1.3
                k = int(d * SR)
                sig = onepole(square(np.full(k, f * 0.9), d, 0.5), 500)
                add(buf, sig * env(k, 0.005, d * 0.6, 0.3, 0.02), t, 0.5)
            elif v in ("C", "F"):
                d = step * 0.7
                nz = noise(d, i + 7)
                nz = nz - onepole(nz, 2500 if v == "F" else 1500)
                add(buf, nz * env(len(nz), 0.002, d * 0.6, 0.0, 0.01), t, 0.18)
    return np.clip(buf, -1, 1)


def load_wav(path, duration: float) -> np.ndarray:
    """Legge un file audio qualsiasi (via ffmpeg) come stereo 48 kHz float, lungo `duration`."""
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    d = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    out = np.zeros((int(duration * SR), 2))
    m = min(len(out), len(d))
    out[:m] = d[:m]
    return out
