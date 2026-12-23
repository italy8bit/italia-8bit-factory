"""MUSICHE ORIGINALI DELLA SERIE, scritte in codice. 120 BPM, 70 s esatti, loop senza stacco (le code rientrano dall'inizio).
  python3 -m serie.artisti.musica giallo|disco|trap   -> output/artisti/07_musica_<nome>.mp4 (episodio intero con quella musica)
Le battute cominciano ai secondi dispari (1, 3, 5...): così l'artista scelto (5 s) e le scene cadono sul primo tempo.
"""
import functools
import subprocess
import sys

import numpy as np

from engine.audio.synth import SR, note

DUR, B = 70, .5                                          # durata, un battito
N = DUR * SR
# quanto suona ogni battuta (35): 0 attesa, 1 respiro, 2 giro, 3 pieno
FORZA = [0, 0, 1] + [2] * 8 + [3] * 5 + [2] * 3 + [3] * 4 + [2] * 4 + [1] * 2 + [3] * 5 + [0]
rng = np.random.default_rng(7)


# pause della musica (secondi del video), per artista
SILENZI = {"caravaggio": [(30.3, 33.0), (43.6, 47.0)], "michelangelo": [(23.0, 26.0), (43.5, 44.12)], "bernini": [(26.35, 29.2)]}         # si spegne la luce; l'omicidio e la fuga


def T(d):
    return np.arange(int(d * SR)) / SR


class Nastro:
    def __init__(self):
        self.x, self.eco = np.zeros((N, 2)), np.zeros((N, 2))

    def metti(self, s, t, g=1., pan=0., eco=0.):
        """pan -1..1; eco = quanto va nel riverbero. Quello che supera la fine rientra dall'inizio."""
        i = (int(round(t * SR)) + np.arange(len(s))) % N
        st = s[:, None] * g * np.array([np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)])
        self.x[i] += st
        if eco:
            self.eco[i] += st * eco

    def chiudi(self, coda=1.4, scuro=5000):
        t = T(coda)
        r = np.random.default_rng(3).normal(size=(len(t), 2)) * np.exp(-t * 5.5 / coda)[:, None]
        F = np.fft.rfft(r, N, axis=0)
        F *= (1 / (1 + (np.fft.rfftfreq(N, 1 / SR) / scuro) ** 4))[:, None]
        r = np.fft.irfft(np.fft.rfft(self.eco, axis=0) * F, N, axis=0)
        x = self.x + r / np.sqrt(np.mean(r ** 2) + 1e-12) * np.sqrt(np.mean(self.x ** 2)) * .28
        q = np.fft.rfftfreq(N, 1 / SR)[:, None]                 # più aria sopra i 2 kHz, meno pancia sotto i 90 Hz
        x = np.fft.irfft(np.fft.rfft(x, axis=0) * (1 + 1.1 * q ** 2 / (q ** 2 + 2000 ** 2)) * (.6 + .4 * q ** 2 / (q ** 2 + 90 ** 2)), N, axis=0)
        x /= np.sqrt(np.mean(x ** 2)) * 6
        return np.tanh(x * 1.3) / 1.3


def armoniche(f, d, amp, cala, attacco=.003):
    """Somma di armoniche: amp(k) = volume, cala(k) = quanto in fretta si spegne."""
    t = T(d)
    y = sum(amp(k) * np.exp(-t * cala(k)) * np.sin(2 * np.pi * f * k * t) for k in range(1, 40) if f * k < 10000 and amp(k) > .004)
    return y * np.minimum(1, t / attacco) * np.minimum(1, (d - t) / .02)


@functools.lru_cache(None)
def pizzicato(n):
    return armoniche(note(n), .5, lambda k: 1 / k ** 1.3, lambda k: 6 + 4 * k)


@functools.lru_cache(None)
def contrabbasso(n, d=.47):
    f = note(n)
    y = armoniche(f, d, lambda k: [0, 1, .7, .4, .22, .12, .06][k] if k < 7 else 0, lambda k: 2 + 2.2 * k, .006)
    c = rng.normal(size=int(.012 * SR)) * np.linspace(1, 0, int(.012 * SR)) * .12
    y[:len(c)] += c
    return y


@functools.lru_cache(None)
def vibrafono(n, d=1.4):
    t, f = T(d), note(n)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6) + .3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 11)
    return y * (.85 + .15 * np.sin(2 * np.pi * 5.5 * t)) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .05)


@functools.lru_cache(None)
def cembalo(n, d=.9):
    f = note(n)
    y = armoniche(f, d, lambda k: 1 / k ** .75, lambda k: 3.2 + .45 * k, .001) + .5 * armoniche(f * 2.003, d, lambda k: 1 / k ** .9, lambda k: 4 + .6 * k, .001)
    return y * .6


@functools.lru_cache(None)
def flauto(n, d):
    t, f = T(d), note(n)
    ph = 2 * np.pi * np.cumsum(f * (1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .35))) / SR
    y = np.sin(ph) + .22 * np.sin(2 * ph) + .1 * np.sin(3 * ph)
    s = np.convolve(rng.normal(size=len(t)), np.ones(9) / 9, "same") * .06
    return (y + s) * np.minimum(1, t / .035) * np.minimum(1, (d - t) / .07)


@functools.lru_cache(None)
def sega(n, d, cala=0., scuro=1.1, att=.005, vie=3):
    """Dente di sega largo (più oscillatori leggermente stonati); cala > 0 = si chiude come un filtro."""
    out = 0
    for q in range(vie):
        out = out + armoniche(note(n) * (1 + .0035 * (q - (vie - 1) / 2)), d, lambda k: 1 / k ** scuro, lambda k: cala * k, att)
    return out / vie


@functools.lru_cache(None)
def coro(n, d):
    f, t = note(n), T(d)
    y = 0
    for q in (-.004, 0, .005):
        for k in range(1, 26):
            fk = f * k
            if fk < 5000:
                g = np.exp(-((fk - 700) / 260) ** 2) + .6 * np.exp(-((fk - 1150) / 260) ** 2) + .18 * np.exp(-((fk - 2700) / 500) ** 2) + .25 / k
                y = y + g * np.sin(2 * np.pi * fk * (1 + q) * t + k * 1.7 + q * 900 + .1 * np.sin(2 * np.pi * 4.6 * t))
    return y / 6 * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .3)


# ---- percussioni ----
@functools.lru_cache(None)
def cassa(corpo=9., f0=50.):
    t = T(.36)
    return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 2.6 * np.exp(-t * 38))) / SR) * np.exp(-t * corpo) + np.exp(-t * 500) * .25


def _passa_alto(x, f):
    X = np.fft.rfft(x)
    q = np.fft.rfftfreq(len(x), 1 / SR) / f
    return np.fft.irfft(X * q ** 4 / (1 + q ** 4), len(x))


@functools.lru_cache(None)
def piatto(d=.05, f=6500, cala=70.):
    t = T(d)
    return _passa_alto(rng.normal(size=len(t)), f) * np.exp(-t * cala) * np.minimum(1, (d - t) / .005)


@functools.lru_cache(None)
def rullante():
    t = T(.24)
    return _passa_alto(rng.normal(size=len(t)), 1200) * np.exp(-t * 19) * .7 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26) * .8


@functools.lru_cache(None)
def mani(schiocco=False):
    t = T(.2)
    e = np.exp(-t * (45 if schiocco else 24)) + sum(.7 * np.exp(-np.abs(t - q) * 260) for q in (.010, .021)) * (not schiocco)
    y = _passa_alto(rng.normal(size=len(t)), 1700 if schiocco else 1000) * e * .6
    return y + (np.sin(2 * np.pi * 1500 * t) * np.exp(-t * 60) * .5 if schiocco else 0)


@functools.lru_cache(None)
def basso808(n, d):
    t, f = T(d), note(n)
    return np.tanh(3.2 * np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t * 45))) / SR) * np.exp(-t * 1.5)) * np.minimum(1, (d - t) / .04)


def battute():
    for k, f in enumerate(FORZA):
        yield k, 1 + 2 * k, f


# ---- 1. IL GIALLO: contrabbasso che cammina, vibrafono, schiocchi di dita ----
def giallo():
    m, sw = Nastro(), lambda b: (int(b) + (.0 if b % 1 < .3 else .667)) * B    # ottavi "zoppi" dello swing
    CAMMINA = ["D2 F2 A2 C3", "D3 C3 A2 F2", "G2 Bb2 D3 E3", "A2 G2 E2 C#2", "Bb2 D3 F3 D3", "F2 A2 C3 A2", "E2 G2 Bb2 D3", "A2 C#3 E3 C#3"]
    ACC = ["F4 A4 C5", "F4 A4 C5", "F4 Bb4 D5", "G4 C#5 E5", "F4 A4 D5", "E4 A4 C5", "G4 Bb4 D5", "G4 C#5 F5"]
    MEL = ["0:A4 1:D5 1.5:E5 2:F5 3.5:C#5", "0:D5 2.5:A4 3:G#4 3.5:A4", "0:Bb4 1:D5 1.5:F5 2:G5 3.5:F#5", "0:E5 1:C#5 2:A4",
           "0:F5 .5:F5 2:D5", "0:C5 2:A4 3:C5", "0:Bb4 1:G4 1.5:Bb4 2:D5", "0:C#5 .5:E5 1.5:G5 2:A5"]
    for k, t, f in battute():
        g = (k - 3) % 8 if f else 7
        for b in range(4):
            if f != 1 or b == 0:
                m.metti(contrabbasso(CAMMINA[g].split()[b]), t + b * B, .95)
            if b % 2:
                m.metti(mani(True), t + b * B, .5 if f else .35, .25, .6)
            m.metti(cassa(12.), t + b * B, .34 if f > 1 else .22)
            if f > 1:
                m.metti(piatto(.16, 5200, 24.), t + b * B, .16, -.35, .2)
                if b % 2:
                    m.metti(piatto(.12, 5200, 32.), t + sw(b + .5), .12, -.35, .2)
        if f:
            for b in ((0,) if f == 1 else (.5, 2.5) if k % 2 else (1.5,)):
                for q, n in enumerate(ACC[g].split()):
                    m.metti(vibrafono(n), t + sw(b), .19, .3 - .3 * q, .8)
        if f > 1:
            for e in MEL[g].split():
                b, n = e.split(":")
                m.metti(pizzicato(n), t + sw(float(b)), .5, -.15, .5)
                if f == 3:                                 # nel pieno il vibrafono raddoppia all'ottava sopra
                    m.metti(vibrafono(n[:-1] + str(int(n[-1]) + 1), .7), t + sw(float(b)), .16, .4, .8)
        if f == 0 and k < 2:
            for b, n in enumerate("A4 Bb4 B4 C5 C#5 D5 D#5 E5".split()[4 * k:4 * k + 4]):
                m.metti(pizzicato(n), t + b * B, .38, .2, .5)
    return m.chiudi(1.1)


# ---- 2. ITALO DISCO: cassa dritta, basso a ottave, archi e campanelle ----
def disco():
    m = Nastro()
    BASSO = ["E2", "C2", "A2", "B2"]
    ACC = ["E4 G4 B4 F#5", "E4 G4 B4 D5", "E4 G4 A4 C5", "F#4 A4 B4 D5"]
    MEL = ["0:B5:.75 .75:G5:.75 1.5:F#5:.5 2:E5:1.5", "0:D5:.5 .5:E5:.5 1:G5:1 2:E5:1.5", "0:C5:.75 .75:E5:.75 1.5:A5:.5 2:G5:1 3:E5:.5", "0:F#5:1.5 2:D5:.5 2.5:E5:.5 3:F#5:.9"]
    for k, t, f in battute():
        g = (k - 3) % 4
        su = lambda n, q: n[:-1] + str(int(n[-1]) + q)
        for b in range(4):
            if f != 1 or b == 0:
                m.metti(cassa(), t + b * B, .95 if f > 1 else .6)
            if f > 1:
                m.metti(piatto(.13, 6000, 22.), t + b * B + .25, .27, .2)
                if b % 2:
                    m.metti(mani(), t + b * B, .5, -.1, .6)
            if f > 1 or f == 0:
                for q in range(4):
                    if f > 1 or q % 2 == 0:
                        m.metti(piatto(), t + b * B + q * .125, .1, -.3)
            if f != 1:
                for q in range(2):                             # il basso rimbalza: nota, ottava
                    m.metti(sega(su(BASSO[g], q), .23, 1.6 if f else 3., .9, .004, 1), t + b * B + q * .25, .62 if f else .4)
        if f == 1:
            m.metti(sega(BASSO[g], 2.02, .12, 1.1), t, .5)
        if k == 2:                                             # rullata che porta al giro
            for q in range(8):
                m.metti(rullante(), t + 1 + q * .125, .12 + .04 * q, 0, .4)
        for q, n in enumerate(ACC[g].split()):                 # archi larghi
            m.metti(sega(n, 2., .0, 1.7, .12), t, .1 if f > 1 else .13, -.7 + .45 * q, .7)
        if f != 1:                                             # arpeggio a sedicesimi
            aa = ACC[g].split()
            for q in range(16):
                m.metti(sega(su(aa[(q * 3) % 4], 1 if q % 8 > 4 else 0), .12, 1.4, 1.2, .003, 2), t + q * .125, .1 if f < 3 else .13, .6 * np.sin(q * .8), .5)
        if f == 3 or f == 2 and k % 8 in (5, 6):
            for e in MEL[g].split():
                b, n, d = e.split(":")
                m.metti(vibrafono(n, 1.), t + float(b) * B, .3, .1, .9)
                m.metti(sega(n, float(d) * B, .12, 1.4, .02), t + float(b) * B, .2, .1, .8)
    x, tt = m.chiudi(1.6, 6000), np.arange(N) / SR             # i bassi si scostano un attimo prima di ogni colpo di cassa
    from engine.audio.song_columbus import lowpass
    lo, f = np.stack([lowpass(c, 240, 2) for c in x.T], 1), tt % B
    return x - lo * (1 - np.where(f > B - .12, np.clip((B - .09 - f) / .03, 0, 1), np.clip(f / .004, 0, 1)))[:, None]


# ---- 3. RINASCIMENTO TRAP: clavicembalo e flauto sopra un basso 808 ----
def trap():
    m = Nastro()
    ACC = ["G4 Bb4 D5 G5", "G4 Bb4 D#5 G5", "G4 C5 D#5 G5", "F#4 A4 D5 F#5"]
    B8 = ["G1", "D#1", "C2", "D2"]
    GIRO = [0, 2, 1, 3, 2, 1, 2, 0]
    MEL = ["0:D5:1.5 1.5:C5:.5 2:Bb4:1 3:A4:1", "0:G4:1.5 1.5:Bb4:.5 2:D#5:2", "0:D5:.75 .75:C5:.75 1.5:D5:.5 2:D#5:1 3:C5:1", "0:D5:2 2:F#4:.5 2.5:A4:.5 3:D5:1"]
    for k, t, f in battute():
        g = (k - 3) % 4
        acc = ACC[g].split()
        for q in range(8):
            if f != 1 or q < 1:
                m.metti(cembalo(acc[GIRO[q]]), t + q * .25, .3 if q % 4 else .38, .35 * (-1) ** q, .5)
        if f == 1:
            for q, n in enumerate(acc):
                m.metti(cembalo(n, 1.8), t + q * .03, .32, -.4 + .25 * q, .7)
            m.metti(basso808(B8[g], 1.9), t, .4)
        if f in (1, 3):
            for q, n in enumerate(acc[:3]):
                m.metti(coro(n, 2.2), t, .2, -.6 + .6 * q, .9)
        if f > 1:
            for b, d in ((0, 1.2), (2.5, .7)) if k % 2 else ((0, .7), (1.5, .45), (2.75, .6)):
                m.metti(basso808(B8[g], d), t + b * B, .42)
                m.metti(cassa(14.), t + b * B, .6)
            m.metti(rullante(), t + 2 * B, .62, 0, .5)
            m.metti(mani(), t + 2 * B, .35, 0, .6)
            for q in range(8):
                m.metti(piatto(), t + q * .25, .24 if q % 2 == 0 else .15, .25)
            for q in range(6 if k % 2 else 3):                 # rullata dei piatti
                m.metti(piatto(.03, 7500, 110.), t + (3.25 if k % 2 else 1.5) * B + q * (.0625 if k % 2 else .0833), .1 + .015 * q, -.3)
            if f == 3 or k % 8 in (5, 6):
                for e in MEL[g].split():
                    b, n, d = e.split(":")
                    m.metti(flauto(n[:-1] + str(int(n[-1]) + 1), float(d) * B), t + float(b) * B, .19, -.1, .9)
        elif f == 0:
            for b in range(4):
                m.metti(mani(True), t + b * B, .28, -.2, .5)
                m.metti(cassa(12.), t + b * B, .4)
    return m.chiudi(1.8, 5500)


MUSICHE = dict(giallo=giallo, disco=disco, trap=trap)


def main(nome):
    from serie.artisti import episodio as E
    x = MUSICHE[nome]()
    src, out, wav = f"{E.SC.OUT}/06_leonardo_proof_ipad.mp4", f"{E.SC.OUT}/07_musica_{nome}.mp4", f"{E.SC.CACHE}/musica_{nome}.wav"
    from engine.audio.synth import write_wav
    write_wav(wav.replace(".wav", "_sola.wav"), x / np.abs(x).max() * .7)
    E.colonna(wav, x)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR),
                    "-movflags", "+faststart", out], check=True)
    print(nome, "giunta del loop", round(float(np.abs(x[0] - x[-1]).max()), 4), "picco", round(float(np.abs(x).max()), 2))


if __name__ == "__main__":
    main(sys.argv[1])
