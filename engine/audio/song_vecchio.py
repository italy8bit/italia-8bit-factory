"""Provino musicale di "Il vecchio italiano" (15 s, 120 BPM, PROVA 27/12/2026): commedia all'italiana in codice.

La banda del paese pedina il Nonno. Strumenti "acustici" sintetizzati: contrabbasso pizzicato e mandolino a corda
pizzicata (Karplus-Strong), fisarmonica (due ance scordate con mantice), fischiettio (seno con soffio e vibrato),
grancassa e piatti da banda. La minore, originale. Il provino condensa le quattro situazioni del video:
  0-6 s   agguato in punta di piedi | 6-10 s valanga di sacchetti, banda a tutta forza | 10-11,5 s stop totale (cade
  il cappello: un "toc") | 11,5-15 s fischiettio che riporta all'inizio.
python3 -m engine.audio.song_vecchio -> output/vecchio_italiano/_musica.wav
"""
from __future__ import annotations

import numpy as np

from engine.audio import synth as S

SR, BEAT = S.SR, S.BEAT
DUR = 15.0


def corda(f, dur, brill=0.5, smorza=0.996, pizzico=0.18, seme=0):
    """Corda pizzicata (Karplus-Strong a blocchi di un periodo, con ritardo frazionario via ricampionamento)."""
    p = max(8, int(SR / f))
    rng = np.random.default_rng(seme)
    x = rng.uniform(-1, 1, p)
    for _ in range(int(round((1 - brill) * 14)) + 1):          # plettro più o meno morbido
        x = 0.5 * (x + np.roll(x, 1))
    x -= np.roll(x, int(pizzico * p))                          # punto in cui si pizzica
    x /= np.abs(x).max() + 1e-9
    giri = int(dur * SR / p) + 3
    out = np.empty((giri, p))
    for g in range(giri):
        out[g] = x
        x = smorza * (0.5 * (x + np.roll(x, 1)))
    y = out.ravel()
    vero = SR / (p + 0.5)                                      # il filtro medio aggiunge mezzo campione
    n = int(dur * SR)
    y = np.interp(np.arange(n) * f / vero, np.arange(len(y)), y)
    return y * np.minimum(1, (n - np.arange(n)) / (0.03 * SR))


def cassa_armonica(x, picchi):
    """Risonanze del legno: somma al segnale poche bande strette."""
    X = np.fft.rfft(x)
    fq = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.full(len(fq), 0.55)
    for f0, w, a in picchi:
        g += a * np.exp(-((fq - f0) / w) ** 2)
    return np.fft.irfft(X * g, n=len(x))


def basso(f, dur=0.42, seme=0):
    y = corda(f, dur, brill=0.12, smorza=0.990, pizzico=0.3, seme=seme)
    n = len(y)
    y = y + 0.5 * S.sine(np.full(n, f), n / SR)[:n] * np.exp(-np.arange(n) / SR * 7)
    dito = S.onepole(S.noise(0.02, seme), 900) * np.linspace(1, 0, int(0.02 * SR))
    y[:len(dito)] += 0.5 * dito
    return cassa_armonica(y, [(95, 40, 0.9), (210, 60, 0.5)])


def mandolino(f, dur, tremolo=False, seme=0):
    n = int(dur * SR)
    out = np.zeros(n + SR // 4)
    colpi = np.arange(0, dur - 0.02, 1 / 12) if tremolo else [0.0]     # 12 plettrate al secondo
    for i, t in enumerate(colpi):
        d = 0.16 if tremolo else dur
        for j, c in enumerate((0.9985, 1.0015)):                       # corde doppie, appena scordate
            y = corda(f * c, d, brill=0.85, smorza=0.994, pizzico=0.12, seme=seme + 31 * i + j)
            a = int((t + 0.004 * j) * SR)
            out[a:a + len(y)] += y[:len(out) - a] * (0.75 if i % 2 else 1.0) * 0.5
    return cassa_armonica(out[:n], [(420, 120, 0.7), (1100, 300, 0.5), (2600, 700, 0.35)])


def fisarmonica(note, dur, forza=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in note:
        for c, a in ((1.0, 1.0), (1.006, 0.8), (0.5, 0.35)):           # ance: unisono "tremolo" e ottava sotto
            fc = f * c
            for h in range(1, 13):
                if fc * h > 9000:
                    break
                out += a * (1 / h ** 1.05) * (1.25 if h % 2 else 0.8) * np.sin(2 * np.pi * fc * h * t + h * 0.7)
    mantice = np.minimum(1, t / 0.035) * np.minimum(1, (dur - t) / 0.05) * (0.85 + 0.15 * np.sin(2 * np.pi * 1.6 * t))
    out = cassa_armonica(out, [(700, 300, 0.4), (1700, 500, 0.35)])
    return out / (np.abs(out).max() + 1e-9) * mantice * forza


def fischio(seq, seme=5):
    """Fischiettio legato: seq = [(battito, durata in battiti, nota o None)]. Scivola tra le note e respira."""
    fine = max(b + d for b, d, _ in seq) * BEAT + 0.1
    n = int(fine * SR)
    f, a = np.zeros(n), np.zeros(n)
    prec = None
    for b, d, nt in seq:
        i0, i1 = int(b * BEAT * SR), int((b + d) * BEAT * SR)
        if nt is None:
            prec = None
            continue
        fr = S.note(nt)
        u = np.arange(i1 - i0) / SR
        da = prec or fr * 0.94
        f[i0:i1] = fr + (da - fr) * np.exp(-u / 0.022)
        f[i0:i1] *= 1 + 0.007 * np.sin(2 * np.pi * 5.6 * u) * np.clip((u - 0.12) / 0.15, 0, 1)
        a[i0:i1] = np.minimum(1, u / 0.03) * np.minimum(1, (u[-1] - u + 0.004) / 0.05) * (1 - 0.25 * u / max(u[-1], 0.01))
        prec = fr
    f[f == 0] = 1000
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.04 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    soffio = np.diff(S.noise(n / SR + 0.01, seme)[:n], prepend=0)
    return (y + 0.10 * soffio) * a


def grancassa(forza=1.0):
    d = 0.32
    n = int(d * SR)
    return (S.sine(np.linspace(105, 52, n), d) + 0.25 * S.onepole(S.noise(d, 3), 500)) * np.exp(-np.arange(n) / SR * 13) * forza


def piatti(seme=0, dur=0.5):
    x = np.diff(S.noise(dur, seme), n=2, prepend=[0, 0]) / 3
    return x * np.exp(-np.arange(len(x)) / SR * (7 / dur) * 0.6) * np.minimum(1, np.arange(len(x)) / (0.002 * SR))


def spazzola(seme):
    x = np.diff(S.noise(0.06, seme), prepend=0)
    return x * np.exp(-np.arange(len(x)) / SR * 55)


def stanza(b):
    """Riverbero corto da piazzetta: riflessioni sparse e coda di rumore (convoluzione)."""
    rng = np.random.default_rng(9)
    n = int(0.55 * SR)
    t = np.arange(n) / SR
    out = np.zeros_like(b)
    N = len(b) + n
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-t * 11) * 0.02
        for d, a in ((0.011, .30), (0.019, .22), (0.031, .17), (0.047, .11)):
            ir[int((d + 0.002 * ch) * SR)] += a
        w = np.fft.irfft(np.fft.rfft(b[:, ch], N) * np.fft.rfft(ir, N), N)[:len(b)]
        out[:, ch] = w
    return b + 0.55 * S.band_limit(out, 5000)


def _rng_t(i):
    return 0.006 * np.sin(i * 7.3)                              # suonatori veri: qualche millisecondo di umanità


def provino():
    b = np.zeros((int(DUR * SR) + SR, 2))
    A = lambda s, bt, g, p=0.0: S.add(b, s, bt * BEAT + max(0, _rng_t(bt * 3.1)), g, p)
    # --- 1. agguato (battiti 0-12): basso in punta di piedi, mandolino che risponde, fisarmonica che spia
    passi = ["A1", "E2", "A1", "G#1", "A1", "C2", "D2", "D#2", "E2", "B1", "G#1", "E1"]
    for i, nt in enumerate(passi):
        A(basso(S.note(nt) * 1.0, 0.40, i), i, 0.95, -0.1)
        A(spazzola(i), i + 0.5, 0.16, 0.3)
    risp = [(1.5, "A4"), (1.75, "C5"), (2.5, "B4"), (3.5, "A4"), (5.5, "D5"), (5.75, "F5"), (6.5, "E5"), (7.5, "D5"),
            (9.5, "G#4"), (9.75, "B4"), (10.5, "D5"), (10.75, "C5"), (11.0, "B4")]
    for i, (bt, nt) in enumerate(risp):
        A(mandolino(S.note(nt), 0.30, seme=i), bt, 0.5, 0.35)
    for bt, ac in ((3, ("A3", "C4", "E4")), (7, ("D4", "F4", "A4"))):
        A(fisarmonica([S.note(x) for x in ac], 0.14), bt, 0.20, -0.35)
        A(fisarmonica([S.note(x) for x in ac], 0.14), bt + 0.5, 0.15, -0.35)
    A(fisarmonica([S.note(x) for x in ("E4", "G#4", "D5")], 1 * BEAT * 0.95) * np.linspace(0.2, 1, int(BEAT * 0.95 * SR)), 11, 0.26, -0.35)
    # --- 2. valanga (battiti 12-20): tarantella di banda, basso e accordi in levare, melodia col tremolo
    giro = [("A1", "E2", ("A3", "C4", "E4")), ("D2", "A1", ("A3", "D4", "F4")), ("E2", "B1", ("G#3", "D4", "E4")), ("A1", "E2", ("A3", "C4", "E4"))]
    for m, (r1, r2, ac) in enumerate(giro):
        for j, r in enumerate((r1, r2)):
            bt = 12 + m * 2 + j
            A(basso(S.note(r), 0.42, 50 + bt), bt, 1.05, -0.1)
            A(grancassa(), bt, 0.55)
            A(fisarmonica([S.note(x) for x in ac], 0.17), bt + 0.5, 0.33, -0.35)
            A(spazzola(80 + bt), bt + 0.5, 0.35, 0.3)
    A(piatti(1, 0.9), 12, 0.42); A(piatti(2), 16, 0.28)
    mel = [(12, .5, "E5"), (12.5, .25, "D#5"), (12.75, .25, "E5"), (13, .5, "A5"), (13.5, .5, "E5"),
           (14, .5, "F5"), (14.5, .25, "E5"), (14.75, .25, "D5"), (15, 1, "A5"),
           (16, .5, "G#5"), (16.5, .25, "F5"), (16.75, .25, "E5"), (17, .5, "D5"), (17.5, .5, "B4"),
           (18, .5, "C5"), (18.5, .5, "E5"), (19, .5, "A5")]
    for i, (bt, d, nt) in enumerate(mel):
        A(mandolino(S.note(nt), d * BEAT, tremolo=d >= .5, seme=200 + i), bt, 0.62, 0.35)
        A(fisarmonica([S.note(nt)], d * BEAT * 0.95), bt, 0.20, -0.3)
    b = stanza(b)
    # --- 3. stop totale al battito 19,5; cade il cappello ("toc" a 10,75 s)
    i0 = int(19.5 * BEAT * SR)
    f = int(0.05 * SR)
    b[i0:i0 + f] *= np.linspace(1, 0, f)[:, None]
    b[i0 + f:] = 0
    c = np.zeros_like(b)
    toc = S.sine(np.linspace(420, 260, int(0.07 * SR)), 0.07) * np.exp(-np.arange(int(0.07 * SR)) / SR * 60)
    S.add(c, toc, 21.5 * BEAT, 0.5)
    # --- 4. fischiettio (battiti 23-30) sul basso che riparte piano; l'ultima nota (mi) chiama il la dell'inizio
    seq = [(0, .5, "E5"), (.5, .5, "A5"), (1, .5, "B5"), (1.5, .5, "C6"), (2, 1, "B5"), (3, .5, "A5"), (3.5, .5, "F5"),
           (4, 1, "E5"), (5, .5, "G#5"), (5.5, .5, "B5"), (6, .9, "E5")]
    S.add(c, fischio(seq), 23 * BEAT, 0.26, 0.1)
    for i, nt in enumerate(["A1", "E2", "D2", "A1", "E2", "B1"]):
        S.add(c, basso(S.note(nt), 0.40, 90 + i), (24 + i) * BEAT, 0.7, -0.1)
    b = (b + stanza(c))[:int(DUR * SR)]
    b = S.band_limit(b, 14000)
    b /= np.abs(b).max()
    b = np.tanh(1.5 * b) / np.tanh(1.5) * 0.7
    fd = int(0.02 * SR)
    b[:fd] *= np.linspace(0, 1, fd)[:, None]; b[-fd:] *= np.linspace(1, 0, fd)[:, None]
    return b


# ---------------------------------------------------------------- musica del video, a parti
PASSI = ["A1", "E2", "A1", "G#1", "A1", "C2", "D2", "D#2", "E2", "B1", "G#1", "E1"]
RISPOSTE = [(1.5, "A4"), (1.75, "C5"), (2.5, "B4"), (3.5, "A4"), (5.5, "D5"), (5.75, "F5"), (6.5, "E5"), (7.5, "D5"),
            (9.5, "G#4"), (9.75, "B4"), (10.5, "D5"), (10.75, "C5"), (11.0, "B4")]


def _mano(b):
    return lambda s, bt, g, p=0.0: S.add(b, s, max(0.0, bt * BEAT + _rng_t(bt * 3.1)), g, p)


def _accordo(ac, dur):
    return fisarmonica([S.note(x) for x in ac], dur)


def agguato(A, b0, n, spia=True):
    """Il tema approvato in punta di piedi, n battiti da b0."""
    for i in range(n):
        A(basso(S.note(PASSI[i % 12]), 0.40, i), b0 + i, 0.95, -0.1)
        A(spazzola(i), b0 + i + 0.5, 0.16, 0.3)
    for i, (bt, nt) in enumerate(RISPOSTE):
        if bt < n:
            A(mandolino(S.note(nt), 0.30, seme=i), b0 + bt, 0.5, 0.35)
    if spia:
        for bt, ac in ((3, ("A3", "C4", "E4")), (7, ("D4", "F4", "A4"))):
            if bt < n:
                A(_accordo(ac, 0.14), b0 + bt, 0.20, -0.35)
                A(_accordo(ac, 0.14), b0 + bt + 0.5, 0.15, -0.35)


def rifinisci(b, dur):
    b = S.band_limit(b[:int(dur * SR)], 14000)
    b = b / np.abs(b).max()
    return np.tanh(1.5 * b) / np.tanh(1.5) * 0.7


def parte1(dur=22.0, coda=0.0):
    """0-22 s: agguato, soggiorno, pausa comica, passo di paese, le ore al bar, crollo."""
    b = np.zeros((int(dur * SR) + SR, 2))
    A = _mano(b)
    agguato(A, 0, 8, spia=False)                             # 0-4 cantiere
    agguato(A, 8, 11)                                        # 4-9,5 soggiorno
    for bt, nt in ((19, "E1"), (21, "E1"), (23, "E1")):      # 9,5-12 "il bagno in cortile": resta solo il contrabbasso
        A(basso(S.note(nt), 0.42, int(bt)), bt, 0.95, -0.1)
    A(mandolino(S.note("E5"), 0.3, seme=77), 23.5, 0.45, 0.35)
    giro = [("D2", "A1", ("A3", "D4", "F4")), ("A1", "E2", ("A3", "C4", "E4")), ("E2", "B1", ("G#3", "D4", "E4")),
            ("A1", "E2", ("A3", "C4", "E4")), ("D2", "A1", ("A3", "D4", "F4")), ("E2", None, ("G#3", "D4", "E4"))]
    for m, (r1, r2, ac) in enumerate(giro):                  # 12-17,5 passo di paese
        for j, r in enumerate((r1, r2)):
            if r:
                bt = 24 + 2 * m + j
                A(basso(S.note(r), 0.42, 50 + bt), bt, 1.0, -0.1)
                A(_accordo(ac, 0.13), bt + 0.5, 0.22, -0.35)
                A(spazzola(80 + bt), bt + 0.5, 0.25, 0.3)
    mel = [(24, .5, "D5"), (24.5, .5, "F5"), (25, .75, "A5"), (26, .5, "E5"), (26.5, .5, "C5"), (27, .75, "A4"),
           (28.5, .25, "B4"), (28.75, .25, "C5"), (29, .5, "D5"), (29.5, .5, "B4"), (30, .5, "C5"), (30.5, .5, "E5"),
           (31, .75, "A5"), (32, .5, "F5"), (32.5, .5, "E5"), (33, .5, "D5"), (33.5, .5, "C5"), (34, .75, "B4")]
    for i, (bt, d, nt) in enumerate(mel):
        A(mandolino(S.note(nt), d * BEAT, seme=200 + i), bt, 0.5, 0.35)
    su = [("A3", "C4", "E4"), ("B3", "D4", "F4"), ("C4", "E4", "A4"), ("D4", "F4", "B4")]       # 17,5-19,5: le ore passano
    for i, ac in enumerate(su):
        bt = 35 + i
        A(basso(S.note(("A1", "B1", "C2", "D2")[i]), 0.42, 300 + i), bt, 1.0, -0.1)
        A(_accordo(ac, 0.2), bt, 0.30 + 0.04 * i, -0.35)
        for q in range(4):
            A(mandolino(S.note(ac[(q + i) % 3]) * 2, 0.12, seme=320 + 4 * i + q), bt + q / 4, 0.34, 0.35)
    giu = [(39, 1.0, ("G#3", "D4", "E4"), "E2"), (40, 1.0, ("G3", "C4", "E4"), "C2"), (41, 1.0, ("F3", "A3", "D4"), "D2"),
           (42, 1.0, ("E3", "A3", "C4"), "A1"), (43, 0.6, ("E3", "G#3", "B3"), "E1")]            # 19,5-22: si sgonfia
    for i, (bt, d, ac, r) in enumerate(giu):
        A(_accordo(ac, d * BEAT * 0.97), bt, 0.27 - 0.03 * i, -0.3)
        A(basso(S.note(r), 0.45, 340 + i), bt, 0.95, -0.1)
    A(mandolino(S.note("G#4"), 0.2, seme=401), 43.5, 0.4, 0.35)
    A(mandolino(S.note("B4"), 0.2, seme=402), 43.75, 0.45, 0.35)
    return rifinisci(stanza(b), dur + coda)


def parte2(dur=18.0, coda=0.0):
    """22-40 s: sospetto, le 37 bustine, il telecomando, il consulto medico (corale solenne). Battiti da 0."""
    b = np.zeros((int(dur * SR) + SR, 2))
    A = _mano(b)
    for i, nt in enumerate(("A1", "A#1", "A1", "G#1", "A1")):                     # 22-24,5 sospetto: semitoni
        A(basso(S.note(nt), 0.40, 500 + i), i, 0.95, -0.1)
        A(spazzola(500 + i), i + 0.5, 0.18, 0.3)
    for i, (bt, nt) in enumerate(((0.5, "E5"), (0.75, "F5"), (2.5, "E5"), (2.75, "D#5"), (4.0, "E5"), (4.5, "G#5"))):
        A(mandolino(S.note(nt), 0.2, seme=510 + i), bt, 0.42, 0.35)
    for i in range(9):                                                            # 24,5-29 la notizia corre: tutto sale
        r = ("A1", "A1", "C2", "D2", "D#2", "E2", "F2", "G2", "G#2")[i]
        A(basso(S.note(r), 0.40, 530 + i), 5 + i, 0.35 if i == 0 else 1.0, -0.1)   # piano: attacca "Poi legge"
        A(spazzola(530 + i), 5.5 + i, 0.2 + 0.03 * i, 0.3)
        if i >= 3:
            n = S.note(("A4", "B4", "C5", "D5", "E5", "F5")[i - 3])
            A(mandolino(n, 0.48, tremolo=True, seme=540 + i), 5 + i, 0.22 + 0.05 * (i - 3), 0.35)
            A(_accordo((("A3", "C4", "E4"), ("B3", "D4", "F4"), ("C4", "E4", "A4"), ("D4", "F4", "A4"), ("D4", "F4", "B4"),
                        ("E4", "G#4", "D5"))[i - 3], 0.2), 5.5 + i, 0.18 + 0.03 * i, -0.35)
    for i in range(3):                                                            # 29-30,5 "Pronto?": squillo di mandolino
        A(basso(S.note("A1"), 0.40, 560 + i), 14 + i, 0.95, -0.1)
        for q in range(4):
            A(mandolino(S.note("A5" if q % 2 else "E5"), 0.1, seme=570 + 4 * i + q), 14 + i + q / 8, 0.28, 0.35)
    for bt, nt in ((17, "E1"), (18, "E1"), (19, "D#1"), (20, "E1")):               # 30,5-32,5 gelo
        A(basso(S.note(nt), 0.42, int(600 + bt)), bt, 0.95, -0.1)
    for bt, nt in ((21, "A1"), (22, "C2"), (23, "B1"), (29, "A1"), (30, "C2"), (31, "D2"), (32, "D#2")):   # l'Uomo
        A(basso(S.note(nt), 0.42, int(620 + bt)), bt, 0.9, -0.1)
        A(spazzola(620 + bt), bt + 0.5, 0.14, 0.3)
    amen = [(24, 2, ("A3", "D4", "F4"), "D2"), (26, 1.5, ("G#3", "D4", "E4"), "E2"), (27.5, 1.5, ("A3", "C#4", "E4"), "A1"),
            (33, 1.5, ("A3", "D4", "F4"), "D2"), (34.5, 1.5, ("A3", "C#4", "E4"), "A1")]   # il Nonno: accordi da chiesa
    for bt, d, ac, r in amen:
        A(_accordo(ac, d * BEAT * 0.98), bt, 0.34, -0.2)
        A(_accordo([x[:-1] + str(int(x[-1]) - 1) for x in ac[:1]], d * BEAT * 0.98), bt, 0.16, 0.2)
    for bt, r in ((24, "D2"), (25, "D2"), (26, "E2"), (27, "E2"), (28, "A1"), (33, "D2"), (34, "D2"), (35, "A1")):
        A(basso(S.note(r), 0.45, int(650 + bt)), bt, 0.95, -0.1)
    return rifinisci(stanza(b), dur + coda)


def parte3(dur=20.0, coda=0.0):
    """40-60 s: rullo, valanga (tarantella), passo da gradasso, IMPACT, stop totale, fischiettio che torna all'inizio."""
    b = np.zeros((int(dur * SR) + SR, 2))
    A = _mano(b)
    for q in range(24):                                                           # 40-41,5 rullo che cresce
        A(spazzola(700 + q), q / 8, 0.12 + 0.03 * q, 0.2)
    for i in range(3):
        A(grancassa(), i, 0.3 + 0.12 * i)
        A(mandolino(S.note(("E4", "G#4", "B4")[i]), 0.48, tremolo=True, seme=730 + i), i, 0.25 + 0.1 * i, 0.35)
    giro = [("A1", "E2", ("A3", "C4", "E4")), ("D2", "A1", ("A3", "D4", "F4")), ("E2", "B1", ("G#3", "D4", "E4")), ("A1", "E2", ("A3", "C4", "E4"))]
    for j in range(13):                                                           # 41,5-48 la banda
        r1, r2, ac = giro[(j // 2) % 4]
        forte = 1.0 if j < 7 else 0.62
        A(basso(S.note(r2 if j % 2 else r1), 0.42, 750 + j), 3 + j, 1.05, -0.1)
        A(grancassa(), 3 + j, 0.55 * forte)
        A(_accordo(ac, 0.17), 3.5 + j, 0.33 * forte, -0.35)
        A(spazzola(780 + j), 3.5 + j, 0.35 * forte, 0.3)
    A(piatti(1, 0.9), 3, 0.42); A(piatti(2), 7, 0.28)
    mel = [(0, .5, "E5"), (.5, .25, "D#5"), (.75, .25, "E5"), (1, .5, "A5"), (1.5, .5, "E5"), (2, .5, "F5"), (2.5, .25, "E5"), (2.75, .25, "D5"),
           (3, 1, "A5"), (4, .5, "G#5"), (4.5, .25, "F5"), (4.75, .25, "E5"), (5, .5, "D5"), (5.5, .5, "B4"), (6, .5, "C5"), (6.5, .5, "E5"),
           (7, 1, "A4"), (9, .5, "D5"), (9.5, .5, "F5"), (11, .5, "E5"), (11.5, .5, "B4"), (12, .5, "C5"), (12.5, .5, "A4")]
    for i, (bt, d, nt) in enumerate(mel):
        A(mandolino(S.note(nt), d * BEAT, tremolo=d >= .5 and bt < 7, seme=800 + i), 3 + bt, 0.62 if bt < 7 else 0.42, 0.35)
        if bt < 7:
            A(fisarmonica([S.note(nt)], d * BEAT * 0.95), 3 + bt, 0.20, -0.3)
    for j, r in enumerate(("A1", "C#2", "E2", "A1", "D2", "E2", "A1", "E2", "F2", "G2", "G#2")):     # 48-53,5 gradasso, in maggiore
        A(basso(S.note(r), 0.42, 830 + j), 16 + j, 1.0, -0.1)
        A(spazzola(830 + j), 16.5 + j, 0.24, 0.3)
        if j < 7:
            A(_accordo(("A3", "C#4", "E4") if j % 3 != 1 else ("B3", "D4", "E4"), 0.14), 16.5 + j, 0.24, -0.35)
        else:
            A(mandolino(S.note(("E5", "F5", "G5", "G#5")[j - 7]), 0.48, tremolo=True, seme=850 + j), 16 + j, 0.3 + 0.08 * (j - 7), 0.35)
            A(grancassa(), 16 + j, 0.3 + 0.08 * (j - 7))
    for i, (bt, d, nt) in enumerate(((16.5, .5, "C#5"), (17, .75, "E5"), (18.5, .5, "C#5"), (19, .75, "A4"), (20.5, .5, "D5"), (21, .75, "F#5"), (22, .75, "E5"))):
        A(mandolino(S.note(nt), d * BEAT, seme=860 + i), bt, 0.42, 0.35)
    for bt in (26.25, 27.0):                                                      # "AI MIEI" ... "TEMPI!"
        A(_accordo(("A3", "C4", "E4", "A4"), 0.34), bt, 0.55, 0.0)
        A(grancassa(), bt, 0.8); A(piatti(int(bt), 0.6), bt, 0.5)
        A(basso(S.note("A1"), 0.42, int(880 + bt)), bt, 1.05, 0.0)
    b = stanza(b)
    i0, f = int(28.4 * BEAT * SR), int(0.05 * SR)                                 # 54,2 s: stop totale
    b[i0:i0 + f] *= np.linspace(1, 0, f)[:, None]
    b[i0 + f:] = 0
    c = np.zeros_like(b)
    seq = [(0, .5, "E5"), (.5, .5, "A5"), (1, .5, "C6"), (1.5, .5, "B5"), (2, .85, "E5")]
    S.add(c, fischio(seq), 37.25 * BEAT, 0.26, 0.1)                               # 58,6-60: fischia solo dopo "Capisci?"
    for i, nt in enumerate(("E2", "B1")):
        S.add(c, basso(S.note(nt), 0.40, 890 + i), (38 + i) * BEAT, 0.7, -0.1)
    return rifinisci(b + stanza(c), dur + coda)


if __name__ == "__main__":
    print(S.write_wav("output/vecchio_italiano/_musica.wav", provino()))
