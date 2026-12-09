"""Brano originale "pizza30" (identificativo composizione: pizza30 / seme 3001).

Chiptune strumentale a 120 BPM, re maggiore, 15 battute da 2 s = 30,0 s esatti, scritto per il loop:
ogni nota che sfora la fine ricomincia dall'inizio (buffer circolare), e l'ultima battuta (La7, dominante)
risolve sulla prima (Re, tonica). Strumenti: basso a triangolo, "mandolino" a tremolo (quadra stretta),
accordi a "fisarmonica" (due quadre leggermente scordate), batteria a rumore. Nessuna voce.

Struttura (battuta: secondi):
  1-2   0-4   gancio del titolo (motivo A pieno)
  3-5   4-10  ingredienti: pulsazione leggera (niente rullante, basso pizzicato)
  6-8  10-16  impasto e salsa: frase che sale (motivo B, ottava per ottava)
  9-11 16-22  forno: crescendo, charleston in sedicesimi, rullata e scala finale
  12   22-24  culmine (piatto) sulla guarnizione
  13-14 24-28 cadenza: Sol-La -> Re
  15   28-30  ponte La7 che riporta al gancio
Effetti di cucina sintetizzati e bassi di volume (cadute, spirale della salsa, sfrigolio, grana, scintille).
"""
from __future__ import annotations

import math

import numpy as np

from .synth import SR, note, square, triangle, sine, noise, env, onepole, band_limit, write_wav, aac_peak

BPM = 120
BEAT = 60.0 / BPM
BAR = 4 * BEAT
DUR = 30.0
SEED = 3001

CHORDS = ["D", "A7", "D", "G", "A", "Bm", "G", "A", "G", "A", "Bm", "D", "G A", "D", "A7"]
TONES = {"D": ["D", "F#", "A"], "A7": ["A", "C#", "E", "G"], "G": ["G", "B", "D"], "A": ["A", "C#", "E"],
         "Bm": ["B", "D", "F#"]}
ROOT = {"D": "D2", "A7": "A1", "G": "G1", "A": "A1", "Bm": "B1"}
FIFTH = {"D": "A2", "A7": "E2", "G": "D2", "A": "E2", "Bm": "F#2"}
# melodia in ottavi (8 per battuta); "~" = tieni, "-" = pausa
MELODY = [
    "A4 D5 F#5 A5 G5 F#5 E5 D5",
    "E5 ~ C#5 E5 A5 ~ G5 E5",
    "F#5 ~ ~ - D5 E5 F#5 A5",
    "B5 ~ A5 G5 F#5 ~ D5 -",
    "E5 F#5 G5 E5 C#5 ~ A4 -",
    "D5 ~ F#5 ~ B5 ~ A5 F#5",
    "G5 ~ B5 ~ D6 ~ C#6 B5",
    "A5 ~ C#6 ~ E6 ~ D6 C#6",
    "B5 ~ ~ A5 G5 ~ ~ F#5",
    "A5 ~ ~ G5 E5 ~ ~ C#5",
    "F#5 G5 A5 B5 C#6 D6 E6 F#6",
    "D6 ~ A5 ~ F#5 A5 D6 ~",
    "B5 ~ G5 ~ C#6 ~ E5 ~",
    "D6 ~ ~ ~ A5 ~ F#5 ~",
    "E5 ~ G5 ~ C#5 ~ E5 -",
]


def _n(name: str, octave: int) -> float:
    return note(f"{name}{octave}")


class Loop:
    """Buffer circolare: quello che sfora la fine rientra dall'inizio (loop senza stacchi)."""

    def __init__(self, dur: float):
        self.n = int(round(dur * SR))
        self.buf = np.zeros((self.n, 2))

    def add(self, sig, t0, gain=1.0, pan=0.0):
        s = np.asarray(sig) * gain
        i0 = int(round(t0 * SR)) % self.n
        l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
        idx = (i0 + np.arange(len(s))) % self.n
        np.add.at(self.buf[:, 0], idx, s * l * math.sqrt(2))
        np.add.at(self.buf[:, 1], idx, s * r * math.sqrt(2))


def _melody_notes():
    out = []                                   # (t, durata, Hz)
    for b, line in enumerate(MELODY):
        steps = line.split()
        for i, s in enumerate(steps):
            if s in "~-":
                continue
            d = 1
            while i + d < len(steps) and steps[i + d] == "~":
                d += 1
            out.append((b * BAR + i * BEAT / 2, d * BEAT / 2, note(s)))
    return out


def music(seed: int = SEED) -> Loop:
    L = Loop(DUR)
    rng = np.random.default_rng(seed)
    for bar, ch in enumerate(CHORDS):
        t_bar = bar * BAR
        halves = ch.split()
        section = ("hook" if bar < 2 else "light" if bar < 5 else "rise" if bar < 8 else "oven" if bar < 11
                   else "peak" if bar == 11 else "cad" if bar < 14 else "link")
        for beat in range(4):
            c = halves[min(len(halves) - 1, beat // 2)]
            t0 = t_bar + beat * BEAT
            # basso: fondamentale sui tempi 1-3, quinta sui 2-4 (pizzicato nella parte leggera)
            f = note(ROOT[c] if beat % 2 == 0 else FIFTH[c])
            d = BEAT * (0.45 if section == "light" else 0.9)
            bs = 0.8 * triangle(f, d) + 0.2 * square(f, d, 0.5)
            L.add(bs * env(len(bs), 0.003, 0.1, 0.6, 0.04), t0, 0.5)
            # batteria
            if section != "link" or beat < 2:
                if beat % 2 == 0:
                    k = sine(np.linspace(150, 45, int(0.15 * SR)), 0.15)
                    L.add(k * env(len(k), 0.001, 0.13, 0.0, 0.01), t0, 0.65 if section != "light" else 0.45)
                elif section not in ("light",):
                    sn = noise(0.12, bar * 7 + beat) * env(int(0.12 * SR), 0.001, 0.1, 0.0, 0.01)
                    L.add(sn - onepole(sn, 700), t0, 0.22)
            sub = 4 if section in ("oven", "peak") else 2
            for h in range(sub):
                if sub == 2 and h == 0:
                    continue
                hh = noise(0.03, bar * 31 + beat * 5 + h)
                hh = (hh - onepole(hh, 5000)) * env(len(hh), 0.0005, 0.025, 0.0, 0.004)
                L.add(hh, t0 + h * BEAT / sub, 0.10 if sub == 2 else 0.07, 0.3)
            # "fisarmonica": accordo sul levare (due quadre scordate), più presente dal forno in poi
            if section != "light" or beat % 2 == 1:
                for k, nm in enumerate(TONES[c][:3]):
                    fa = _n(nm, 4)
                    dd = BEAT * 0.4
                    a = 0.5 * square(fa, dd, 0.5) + 0.5 * square(fa * 1.004, dd, 0.5)
                    L.add(a * env(len(a), 0.01, 0.08, 0.5, 0.05), t0 + BEAT / 2, 0.028, -0.4 + 0.4 * k)
        # rullata e scala che sale alla fine del forno (battuta 11)
        if section == "oven" and bar == 10:
            for k in range(16):
                sn = noise(0.05, 900 + k) * env(int(0.05 * SR), 0.001, 0.04, 0.0, 0.005)
                L.add(sn - onepole(sn, 900), t_bar + BAR / 2 + k * BAR / 32, 0.08 + 0.14 * k / 15)
        if section == "peak":                       # piatto all'inizio del culmine
            cr = noise(1.2, 77)
            cr = (cr - onepole(cr, 3000)) * env(len(cr), 0.001, 1.1, 0.0, 0.05)
            L.add(cr, t_bar, 0.18)
    # melodia: "mandolino" (tremolo in trentaduesimi sulle note lunghe) + eco morbida
    for t0, d, f in _melody_notes():
        trem = d >= BEAT
        n_rep = max(1, int(d / (BEAT / 8))) if trem else 1
        step = d / n_rep
        for r in range(n_rep):
            dd = step * (0.85 if trem else 0.9)
            vib = f * (1 + 0.003 * np.sin(2 * np.pi * 5.5 * np.arange(int(dd * SR)) / SR))
            m = square(vib, dd, 0.125) * 0.6 + square(vib, dd, 0.5) * 0.4
            g = 0.13 * (0.8 if r % 2 else 1.0)
            L.add(m * env(len(m), 0.002, 0.03, 0.6, 0.02), t0 + r * step, g, 0.15)
        e = triangle(f / 2, d * 0.9)
        L.add(e * env(len(e), 0.004, 0.08, 0.5, 0.05), t0 + BEAT * 0.75, 0.05, -0.3)
    _ = rng
    return L


# ------------------------------------------------------------------ effetti di cucina (sintetizzati)
def plop(d=0.16, f0=520, f1=140):
    s = sine(np.linspace(f0, f1, int(d * SR)), d)
    return s * env(len(s), 0.001, d * 0.8, 0.0, 0.01)


def swish(d=0.5, seed=1):
    n = noise(d, seed)
    n = n - onepole(n, 1800)
    return n * np.sin(np.linspace(0, np.pi, len(n))) ** 2


def sizzle(d, seed=5):
    n = noise(d, seed)
    n = n - onepole(n, 4000)
    crack = (np.random.default_rng(seed).random(len(n)) > 0.9993).astype(float)
    crack = np.convolve(crack, np.exp(-np.arange(200) / 30.0), mode="same")
    return (n * 0.5 + crack * 0.8) * np.minimum(1, np.linspace(0, 3, len(n))) * np.minimum(1, np.linspace(3, 0, len(n)))


def chime(f=1760.0, d=0.5):
    s = sine(np.full(int(d * SR), f), d) + 0.4 * sine(np.full(int(d * SR), f * 1.5), d)
    return s * env(len(s), 0.001, d * 0.9, 0.0, 0.02)


def kitchen_fx(L: Loop, anim: dict, switches: list, title_t: float, title_slam: float) -> None:
    L.add(swish(0.25, 2), title_t, 0.25)                                       # le prime righe cadono
    L.add(plop(0.3, 160, 50), title_slam, 0.5)                                 # PIZZA si schianta (sulla battuta)
    L.add(chime(1318.5, 0.6), title_slam + 0.05, 0.10, 0.4)
    for k, tl in (anim.get("drop") or {}).items():
        L.add(plop(), tl, 0.32, -0.3 if k in ("sauce", "basil") else 0.3)
    c0, c1 = anim.get("clear", [10.25, 10.95])
    L.add(swish(c1 - c0 + 0.2, 3), c0 - 0.1, 0.25)
    f0, f1 = anim.get("flatten", [11.0, 11.9])
    L.add(swish(f1 - f0, 4), f0, 0.2)
    L.add(plop(0.22, 240, 80), f1 - 0.1, 0.3)
    s0, s1 = anim.get("spoon_in", [12.0, 12.5])
    L.add(plop(0.18, 380, 120), s1, 0.32)
    p0, p1 = anim.get("spread", [12.5, 13.6])
    L.add(swish(p1 - p0, 6), p0, 0.22)
    m0, m1 = anim.get("mozz_drop", [15.0, 15.85])
    for k in range(10):
        L.add(plop(0.1, 700 - 30 * k, 250), m0 + 0.3 + (m1 - m0 - 0.3) * k / 9, 0.16, 0.2 * math.sin(k))
    o0, o1 = anim.get("to_oven", [17.0, 18.3])
    L.add(swish(o1 - o0 + 0.4, 8) * 0.8, o0, 0.3)
    c0, c1 = anim.get("cook", [18.2, 21.6])
    L.add(sizzle(c1 - c0 + 0.8), c0 - 0.2, 0.06)
    b0, b1, b2 = anim.get("bloom", [21.9, 22.5, 23.1])
    L.add(chime(2093.0, 0.9), b1 - 0.1, 0.08)
    g0, g1 = anim.get("grana_fall", [23.0, 23.9])
    for k in range(18):
        tk = noise(0.012, 300 + k) * env(int(0.012 * SR), 0.0005, 0.01, 0.0, 0.002)
        L.add(tk - onepole(tk, 3000), g0 + (g1 - g0) * k / 18, 0.12, math.sin(k))
    l0, l1 = anim.get("basil_fall", [23.85, 24.6])
    L.add(swish(l1 - l0, 9) * 0.6, l0, 0.18)
    for sw in switches:                                                       # scintille dello switch
        t_in = sw["in"][1] if isinstance(sw.get("in"), list) else None
        if t_in:
            L.add(chime(1975.5, 0.35), t_in, 0.07, 0.5)
    pf0, pf1 = anim.get("flour_puff", [27.55, 29.2])
    L.add(swish(0.6, 12), pf0, 0.22)


def render(video: dict, path) -> tuple[np.ndarray, float, float, float]:
    """Musica + effetti, livello -15 dB RMS, picco dopo AAC <= -1,5 dBFS. Restituisce (dati, rms, picco, picco AAC)."""
    L = music(video.get("music", {}).get("seed", SEED))
    mus = L.buf.copy()
    F = Loop(DUR)
    T = video.get("graphics", {}).get("title") or {}
    title_t = T.get("t0", 1.0)
    title_slam = title_t + T.get("delays", [0, 0, 0.35])[2]
    kitchen_fx(F, video.get("anim", {}), video.get("switches", []), title_t, title_slam)
    out = mus * 0.9 + F.buf
    out = band_limit(out, 11000)
    rms_target = 10 ** (-15 / 20)
    peak_db = -3.0
    for _ in range(5):
        y = out * rms_target / (np.sqrt(np.mean(out ** 2)) + 1e-9)
        pk = 10 ** (peak_db / 20)
        knee = pk * 0.6
        mag = np.abs(y)
        y = np.sign(y) * np.where(mag > knee, knee + (pk - knee) * np.tanh((mag - knee) / (pk - knee)), mag)
        write_wav(path, y)
        p_aac = aac_peak(path)
        if p_aac <= -1.5:
            break
        peak_db -= (p_aac + 1.5) + 0.3
    rms = 20 * math.log10(np.sqrt(np.mean(y ** 2)))
    peak = 20 * math.log10(np.abs(y).max())
    return y, rms, peak, p_aac
