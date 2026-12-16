"""Musica di "Columbus" (PROPOSTE, 17/12/2026): drammatica, l'avventura di salpare verso mari ignoti.

Giulio: niente chiptune "macchinoso" che su un video lungo dà fastidio; archi, tamburi, percussioni e synth.
Tutto sintetizzato qui in numpy (nessun campione, nessuna libreria nuova), 120 BPM (regola della Bibbia), re minore.
Strumenti:
  archi   : 7 seghe leggermente stonate tra loro (sintesi additiva, senza aliasing), attacco lento, vibrato
  celli   : arco staccato basso (l'ostinato da film d'avventura)
  tremolo : archi in tremolo (tensione)
  taiko   : tamburo grande: sinusoide che scende di tono + colpo di rumore, tanto riverbero
  rullante: rullo di tamburo militare (rumore filtrato), per i crescendo
  shaker  : percussione leggera
  pad     : synth caldo (seghe filtrate), sub basso
  arpa_syn: arpeggio di synth morbido (onda triangolare filtrata, a volume basso: "un'ombra" di 8-bit)
Tre proposte, 16 battute = 32 s ciascuna:
  A "SALPARE"      epica: ostinato dei celli, archi lunghi, taiko, crescendo col rullante
  B "MARI IGNOTI"  scura e misteriosa: bordone, battito di tamburo, tremolo, synth che pulsa piano
  C "ROTTA A OVEST" avventura più leggera: ritmo in terzine "da marinai", archi pizzicati, arpeggio di synth

Uso: python3 -m engine.audio.song_columbus  ->  output/columbus/musica/proposta_{A,B,C}.wav (+ .mp4 per l'iPad)
"""
from __future__ import annotations

import os
import subprocess

import numpy as np

SR = 48000
BPM = 120
BEAT = 60 / BPM                     # 0,5 s
BAR = 4 * BEAT                      # 2 s
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "output", "columbus", "musica")

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def hz(n):
    nome, ott = n[:-1], int(n[-1])
    return 440.0 * 2 ** ((NOTE[nome] + 12 * (ott + 1) - 69) / 12)


def _t(d):
    return np.arange(int(d * SR)) / SR


def adsr(n, a, d, s, r):
    e = np.full(n, s, np.float32)
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = min(na, n)
    e[:na] = np.linspace(0, 1, na, endpoint=False)
    nd = min(nd, n - na)
    e[na:na + nd] = np.linspace(1, s, nd, endpoint=False)
    nr = min(nr, n)
    e[n - nr:] *= np.linspace(1, 0, nr)
    return e


def lowpass(x, fc, poli=2):
    """Passa-basso come `poli` filtri a un polo (stessa pendenza), fatto in frequenza con la FFT (fase zero)."""
    n = len(x)
    m = 1 << max(1, (n - 1).bit_length())
    f = np.fft.rfftfreq(m, 1 / SR)
    X = np.fft.rfft(x, m) * (1 + (f / fc) ** 2) ** (-poli / 2)
    return np.fft.irfft(X, m)[:n]


def sega(f, d, harm_max=9000.0, detune=0.0, vib=0.0, seed=0):
    """Dente di sega additivo (niente aliasing) con vibrato leggero."""
    t = _t(d)
    rng = np.random.default_rng(seed)
    ph0 = rng.random() * 2 * np.pi
    fv = f * (1 + detune) * (1 + vib * np.sin(2 * np.pi * 5.2 * t + ph0))
    fase = 2 * np.pi * np.cumsum(fv) / SR + ph0
    out = np.zeros_like(t)
    for k in range(1, int(harm_max / f) + 1):
        out += np.sin(k * fase) / k * (1.0 if k < 12 else 0.6)
    return out * 0.55


def archi(f, d, a=0.35, r=0.7, brill=3200, n=5, seed=0):
    x = sum(sega(f, d + r, 6000, detune=(j - n // 2) * 0.0035, vib=0.0035, seed=seed + j) for j in range(n)) / n
    x = lowpass(x, brill)
    return x * adsr(len(x), a, 0.3, 0.85, r)


def cello_stacc(f, d=0.22, seed=0):
    x = sum(sega(f, d + 0.15, 3000, detune=(j - 1) * 0.004, vib=0.0, seed=seed + j) for j in range(3)) / 3
    x = lowpass(x, 1500)
    return x * adsr(len(x), 0.012, 0.1, 0.5, 0.15)


def tremolo(f, d, seed=0):
    x = archi(f, d, a=0.2, r=0.4, brill=2600, n=3, seed=seed)
    t = _t(len(x) / SR)
    return x * (0.65 + 0.35 * np.sign(np.sin(2 * np.pi * 12 * t)))


def pizz(f, seed=0):
    t = _t(0.5)
    x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in range(1, 8))
    return lowpass(x * np.exp(-t * 9), 2500, 1)


def taiko(gain=1.0, f0=70.0, seed=0):
    t = _t(1.2)
    f = f0 * (1 + 1.2 * np.exp(-t * 18))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    rng = np.random.default_rng(seed)
    hit = lowpass(rng.standard_normal(len(t)).astype(np.float64), 900) * np.exp(-t * 30)
    return (body * 0.9 + hit * 0.35) * gain


def tom(f0=110.0, seed=0):
    t = _t(0.6)
    f = f0 * (1 + 0.6 * np.exp(-t * 25))
    rng = np.random.default_rng(seed)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + \
        lowpass(rng.standard_normal(len(t)), 1800) * np.exp(-t * 40) * 0.25


def rullante(seed=0, d=0.18):
    t = _t(d)
    rng = np.random.default_rng(seed)
    n = rng.standard_normal(len(t))
    n = n - lowpass(n, 700)                       # passa-alto: niente rimbombo
    return (lowpass(n, 6000, 1) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 22)


def shaker(seed=0):
    t = _t(0.09)
    rng = np.random.default_rng(seed)
    n = rng.standard_normal(len(t))
    n = n - lowpass(n, 4000)
    return n * np.sin(np.pi * t / t[-1]) ** 2 * 0.5


def pad(freqs, d, fc=1400, seed=0):
    x = sum(sega(f, d + 1.0, 5000, detune=s, seed=seed + i) for i, f in enumerate(freqs) for s in (-0.006, 0.006))
    x = lowpass(x / (2 * len(freqs)), fc)
    return x * adsr(len(x), 0.8, 0.5, 0.8, 1.0)


def arpa_syn(f, d=0.24, seed=0):
    t = _t(d + 0.2)
    tri = 2 * np.abs(2 * ((f * t) % 1) - 1) - 1
    return lowpass(tri, 2200, 1) * adsr(len(t), 0.005, 0.12, 0.3, 0.2)


def sub(f, d):
    t = _t(d)
    return np.sin(2 * np.pi * f * t) * adsr(len(t), 0.05, 0.1, 0.9, 0.2)


def riverbero(x, dur=2.4, mix=0.28, seed=3, scuro=3500):
    """Riverbero a convoluzione con una coda di rumore che si spegne (sala grande), via FFT."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    ir = rng.standard_normal(len(t)) * np.exp(-t * 6.9 / dur)
    ir = lowpass(ir, scuro, 1)
    ir[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
    n = len(x) + len(ir)
    m = 1 << (n - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:len(x)]
    wet *= np.sqrt(np.mean(x ** 2) + 1e-12) / (np.sqrt(np.mean(wet ** 2)) + 1e-12)
    return x * (1 - mix) + wet * mix


class Mix:
    def __init__(self, dur):
        self.L = np.zeros(int(dur * SR) + SR * 3)
        self.R = np.zeros_like(self.L)
        self.dur = dur

    def add(self, sig, t0, g=1.0, pan=0.0):
        i = int(t0 * SR)
        if i >= len(self.L):
            return
        s = sig[: len(self.L) - i] * g
        self.L[i:i + len(s)] += s * np.sqrt((1 - pan) / 2)
        self.R[i:i + len(s)] += s * np.sqrt((1 + pan) / 2)

    def fine(self, rev=0.28, revdur=2.4):
        L, R = riverbero(self.L, revdur, rev, 3), riverbero(self.R, revdur, rev, 4)
        # equalizzazione finale: bassi sotto i 120 Hz -7 dB (tamburi e sub non coprono gli archi, e sulle casse
        # piccole si sente la musica), medi degli archi +3 dB, acuti oltre 8 kHz smussati (niente fruscio)
        L, R = (lowpass(x - 0.55 * lowpass(x, 120, 2), 8000, 1) + 0.4 * (lowpass(x, 2500, 1) - lowpass(x, 400, 1))
                for x in (L, R))
        n = int(self.dur * SR)
        st = np.stack([L[:n], R[:n]], 1)
        f = int(0.02 * SR)                         # micro-dissolvenze
        st[:f] *= np.linspace(0, 1, f)[:, None]
        st[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))[:, None] ** 1.5
        st /= np.abs(st).max() / 0.85
        return st.astype(np.float32)


# accordi (re minore): i - VI - III - VII  e  i - VI - iv - V
GIRO_A = [["D3", "A3", "D4", "F4"], ["Bb2", "F3", "Bb3", "D4"], ["F2", "C3", "F3", "A3"], ["C3", "G3", "C4", "E4"]]
GIRO_B = [["D3", "A3", "D4", "F4"], ["Bb2", "F3", "Bb3", "D4"], ["G2", "D3", "G3", "Bb3"], ["A2", "E3", "A3", "C#4"]]


def proposta_A():
    """SALPARE: epica. Ostinato dei celli (da-da-DUM), archi lunghi, taiko su 1 e 3, crescendo col rullante."""
    m = Mix(32.0)
    for bar in range(16):
        t0 = bar * BAR
        ch = GIRO_A[bar % 4] if bar < 8 else GIRO_B[bar % 4]
        rad = hz(ch[0]) / 2 if hz(ch[0]) > 80 else hz(ch[0])
        sez = 0 if bar < 4 else 1 if bar < 8 else 2
        # ostinato dei celli: 8 crome con accento (sempre, dal primo istante)
        for k in range(8):
            acc = 1.0 if k in (0, 3, 6) else 0.6
            m.add(cello_stacc(rad * 2, seed=bar * 8 + k), t0 + k * BEAT / 2, 0.30 * acc, -0.2)
        if sez >= 1:
            for j, n in enumerate(ch[1:]):
                m.add(archi(hz(n), BAR, seed=bar * 10 + j), t0, 0.16, (-0.5, 0.0, 0.5)[j])
        if sez == 2:                               # melodia degli archi acuti
            mel = [["D5", "E5", "F5", "A5"], ["F5", "E5", "D5", "C5"], ["A4", "C5", "F5", "E5"], ["E5", "D5", "C#5", "E5"]][bar % 4]
            for k, n in enumerate(mel):
                m.add(archi(hz(n), BEAT * 0.95, a=0.12, r=0.4, brill=3600, seed=bar * 20 + k), t0 + k * BEAT, 0.12, 0.25)
        m.add(sub(rad, BAR), t0, 0.22)
        if bar >= 2:
            m.add(taiko(seed=bar), t0, 0.55, 0.0)
            m.add(taiko(f0=82, seed=bar + 50), t0 + 2 * BEAT, 0.42 if sez < 2 else 0.55, 0.0)
        if sez == 2:
            m.add(tom(120, bar), t0 + 1.5 * BEAT, 0.25, -0.3)
            m.add(tom(95, bar + 9), t0 + 3.5 * BEAT, 0.25, 0.3)
        if bar >= 4:
            for k in range(8):
                m.add(shaker(bar * 8 + k), t0 + k * BEAT / 2 + 0.02, 0.10 if k % 2 else 0.06, 0.4)
        if bar == 7:                               # rullo di rullante in crescendo verso la sezione piena
            for k in range(16):
                m.add(rullante(k), t0 + k * BEAT / 4, 0.08 + 0.22 * k / 15, 0.1)
    return m.fine(0.28)


def proposta_B():
    """MARI IGNOTI: scura. Bordone basso, battito (doppio colpo), tremolo degli archi, synth che pulsa piano."""
    m = Mix(32.0)
    for bar in range(16):
        t0 = bar * BAR
        ch = [["D3", "A3", "D4"], ["D3", "A3", "D4"], ["Bb2", "F3", "D4"], ["C3", "G3", "E4"]][bar % 4] if bar < 8 else \
            [["D3", "A3", "F4"], ["Bb2", "F3", "D4"], ["G2", "D3", "Bb3"], ["A2", "E3", "C#4"]][bar % 4]
        m.add(archi(hz("D2"), BAR, a=0.8, r=1.0, brill=900, n=5, seed=bar), t0, 0.22, 0.0)   # bordone
        m.add(pad([hz(n) for n in ch], BAR, fc=900 if bar < 8 else 1600, seed=bar * 3), t0, 0.22)
        # battito: doppio colpo (cuore) su 1, e un colpo leggero su 3
        m.add(taiko(0.9, 60, bar), t0, 0.5)
        m.add(taiko(0.6, 62, bar + 30), t0 + 0.32, 0.35)
        m.add(tom(90, bar), t0 + 2 * BEAT, 0.18 if bar < 8 else 0.3)
        # synth che pulsa (crome, filtro chiuso): l'ombra dell'8-bit, a volume basso
        for k in range(8):
            n = ch[k % len(ch)]
            m.add(arpa_syn(hz(n) * 2, 0.18, seed=k), t0 + k * BEAT / 2, 0.06 if bar < 8 else 0.09, 0.35 if k % 2 else -0.35)
        if bar >= 8:                               # tremolo degli archi: tensione che sale
            for j, n in enumerate(ch[1:]):
                m.add(tremolo(hz(n) * 2, BAR, seed=bar * 7 + j), t0, 0.10, (-0.4, 0.4)[j])
            for k in range(4):
                m.add(shaker(bar * 4 + k), t0 + k * BEAT + BEAT / 2, 0.08, 0.5)
        if bar == 15:
            for k in range(8):
                m.add(rullante(k + 40), t0 + 2 * BEAT + k * BEAT / 4, 0.05 + 0.2 * k / 7, 0.0)
    return m.fine(0.34, 3.0)


def proposta_C():
    """ROTTA A OVEST: avventura più leggera. Terzine da marinai (tamburi), archi pizzicati, arpeggio di synth leggero,
    archi lunghi che entrano a metà."""
    m = Mix(32.0)
    giro = [["D3", "A3", "D4", "F4"], ["C3", "G3", "C4", "E4"], ["Bb2", "F3", "Bb3", "D4"], ["A2", "E3", "A3", "C#4"]]
    for bar in range(16):
        t0 = bar * BAR
        ch = giro[bar % 4]
        # pizzicato: arpeggio in terzine (dà il dondolio della nave)
        seq = [ch[1], ch[2], ch[3], ch[2]] * 3
        for k in range(12):
            m.add(pizz(hz(seq[k]), k), t0 + k * BAR / 12, 0.16 if k % 3 == 0 else 0.10, -0.3 if k % 2 else 0.3)
        m.add(sub(hz(ch[0]) / 2, BAR), t0, 0.2)
        # tamburi in terzine: colpo grave su 1 e 3, tom sulle terzine
        m.add(taiko(0.8, 75, bar), t0, 0.45)
        m.add(taiko(0.6, 85, bar + 40), t0 + 2 * BEAT, 0.35)
        for k in (2, 5, 8, 11):
            m.add(tom(140, bar * 12 + k), t0 + k * BAR / 12, 0.12)
        for k in range(12):
            m.add(shaker(bar * 12 + k), t0 + k * BAR / 12, 0.07 if k % 3 else 0.10, 0.5)
        if bar >= 4:                               # arpeggio di synth leggero (onda triangolare filtrata)
            for k in range(8):
                m.add(arpa_syn(hz(ch[(k % 3) + 1]) * 2, 0.2, k), t0 + k * BEAT / 2, 0.05, 0.4)
        if bar >= 8:                               # archi lunghi e melodia
            for j, n in enumerate(ch[1:]):
                m.add(archi(hz(n), BAR, seed=bar * 9 + j), t0, 0.13, (-0.5, 0.0, 0.5)[j])
            mel = [["A4", "D5", "F5"], ["G4", "C5", "E5"], ["F4", "Bb4", "D5"], ["E4", "A4", "C#5"]][bar % 4]
            for k, n in enumerate(mel):
                m.add(archi(hz(n) * 2, BAR / 3 * 0.95, a=0.08, r=0.3, brill=3800, n=3, seed=bar * 30 + k),
                      t0 + k * BAR / 3, 0.09, 0.2)
        if bar == 7:
            for k in range(12):
                m.add(rullante(k + 80), t0 + k * BAR / 12, 0.06 + 0.18 * k / 11, 0.0)
    return m.fine(0.24)


def musica_C(dur, livelli):
    """"ROTTA A OVEST" (scelta da Giulio il 17/12) per tutto il video. livelli: [(t, 0|1|2), ...] in ordine di tempo:
    0 = pizzicato + tamburi leggeri, 1 = + arpeggio di synth, 2 = + archi lunghi e melodia. Un rullo di rullante
    annuncia ogni salita di livello. Gli archi stanno nei medi bassi e la musica ha un incavo tra 1,5 e 4 kHz: la
    voce resta sempre davanti (VOCE > MUSICA > EFFETTI)."""
    def liv(t):
        v = livelli[0][1]
        for t0, l in livelli:
            if t >= t0:
                v = l
        return v
    m = Mix(dur)
    giro = [["D3", "A3", "D4", "F4"], ["C3", "G3", "C4", "E4"], ["Bb2", "F3", "Bb3", "D4"], ["A2", "E3", "A3", "C#4"]]
    nb = int(np.ceil(dur / BAR))
    for bar in range(nb):
        t0 = bar * BAR
        L = liv(t0 + 0.01)
        Lnext = liv(t0 + BAR + 0.01)
        ch = giro[bar % 4]
        seq = [ch[1], ch[2], ch[3], ch[2]] * 3
        for k in range(12):
            m.add(pizz(hz(seq[k]), bar * 12 + k), t0 + k * BAR / 12, 0.16 if k % 3 == 0 else 0.10, -0.3 if k % 2 else 0.3)
        m.add(sub(hz(ch[0]) / 2, BAR), t0, 0.2)
        for q in (0, 1, 2, 3):             # un colpo basso su ogni battito: il polso a 120 BPM si sente sotto la voce
            m.add(taiko(0.6, 85, bar * 3 + q + 40), t0 + q * BEAT, 0.45 if L else 0.32)
        for k in (3, 9):                # tom sui battiti 2 e 4: i colpi bassi cadono a 120 BPM esatti
            m.add(tom(140, bar * 12 + k), t0 + k * BAR / 12, 0.12 if L else 0.07)
        for k in range(12):
            m.add(shaker(bar * 12 + k), t0 + k * BAR / 12, 0.07 if k % 3 else 0.10, 0.5)
        if L >= 1:
            for k in range(8):
                m.add(arpa_syn(hz(ch[(k % 3) + 1]) * 2, 0.2, bar * 8 + k), t0 + k * BEAT / 2, 0.05, 0.4)
        if L >= 2:
            for j, n in enumerate(ch[1:]):
                m.add(archi(hz(n), BAR, seed=bar * 9 + j), t0, 0.13, (-0.5, 0.0, 0.5)[j])
            mel = [["A4", "D5", "F5"], ["G4", "C5", "E5"], ["F4", "Bb4", "D5"], ["E4", "A4", "C#5"]][bar % 4]
            for k, n in enumerate(mel):
                m.add(archi(hz(n) * 2, BAR / 3 * 0.95, a=0.08, r=0.3, brill=3800, n=3, seed=bar * 30 + k),
                      t0 + k * BAR / 3, 0.09, 0.2)
        if Lnext > L:
            for k in range(12):
                m.add(rullante(bar * 12 + k + 80), t0 + k * BAR / 12, 0.06 + 0.18 * k / 11, 0.0)
    st = m.fine(0.24)
    for c in range(2):                                    # incavo 1,5-4 kHz: spazio per la voce
        x = st[:, c].astype(np.float64)
        st[:, c] = (x - 0.45 * (lowpass(x, 4000, 2) - lowpass(x, 1500, 2))).astype(np.float32)
    return st


def salva(nome, st):
    import wave
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(OUT, f"proposta_{nome}.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
    return wav


def mp4(nome, titolo, wav):
    """Un MP4 da ascoltare sull'iPad: cartellino fermo col nome della proposta + la musica."""
    from PIL import Image
    from engine.gfx import tesoro_font as TF
    im = Image.new("RGB", (540, 960), (52, 36, 24))
    for k, (t, st, sc) in enumerate(((f"PROPOSTA {nome}", "gold", 3), (titolo, "cream", 2))):
        r = TF.render(t, st, sc)
        im.paste(r, ((540 - r.width) // 2, 380 + k * 90), r)
    png = os.path.join(OUT, f"_card_{nome}.png")
    im.save(png)
    out = os.path.join(OUT, f"proposta_{nome}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-i", wav, "-shortest", "-c:v", "libx264",
                    "-tune", "stillimage", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af",
                    "loudnorm=I=-16:TP=-2", "-movflags", "+faststart", out], check=True)
    os.remove(png)
    return out


if __name__ == "__main__":
    for nome, titolo, fn in (("A", "SALPARE", proposta_A), ("B", "MARI IGNOTI", proposta_B), ("C", "ROTTA A OVEST", proposta_C)):
        w = salva(nome, fn())
        print(mp4(nome, titolo, w))
