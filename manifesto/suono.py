"""Suono di Manifesto, tutto in codice (numpy): strumenti, eco, effetti e finitura a -14 LUFS.
Il nastro e' circolare: le code oltre la fine rientrano all'inizio, cosi' il loop non si sente."""
from __future__ import annotations
import importlib, os, re, subprocess, wave
import numpy as np
SR, BATT = 48000, .5            # 120 battiti al minuto
NOTE = {n: i for i, n in enumerate(("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"))} | {"Bb": 10, "Eb": 3, "Ab": 8}


def hz(n): return 440. * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)
def tempo(d): return np.arange(int(d * SR)) / SR
def rumore(d, seme=0): return np.random.default_rng(seme).uniform(-1, 1, int(d * SR))


def filtra(x, lo=0, hi=0, ord=4):
    """Taglia sotto lo e sopra hi (Hz), morbido."""
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9; g = np.ones(len(f))
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * ord))
    if lo: g /= np.sqrt(1 + (lo / f) ** (2 * ord))
    return np.fft.irfft(X * (g[:, None] if x.ndim > 1 else g), n=len(x), axis=0)


def busta(n, a=.005, r=.05):
    e = np.ones(n); k = min(n, int(a * SR)); q = min(n, int(r * SR)); e[:k] *= np.linspace(0, 1, k); e[n - q:] *= np.linspace(1, 0, q) ** 1.5; return e


class Nastro:
    """Traccia stereo circolare."""
    def __init__(s, durata): s.n = int(round(durata * SR)); s.b = np.zeros((s.n, 2))
    def metti(s, x, t, g=1., pan=0.):
        a = (pan + 1) * np.pi / 4; y = x if x.ndim == 2 else np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.414; i = (int(round(t * SR)) + np.arange(len(y))) % s.n
        for k in range(0, len(y), s.n): s.b[i[k:k + s.n]] += y[k:k + s.n] * g
    def eco(s, tempo_, ripeti=.4, n=4, hi=3800, incrocio=True):
        """Eco a tempo che rimbalza da una cassa all'altra."""
        o = np.zeros_like(s.b); x = filtra(s.b, 250, hi, 2)
        for k in range(1, n + 1): y = np.roll(x, int(tempo_ * k * SR), 0) * ripeti ** k; o += y[:, ::-1] if incrocio and k % 2 else y
        return o
    def sala(s, coda=1.8, seme=3, hi=5200):
        """Riverbero: convoluzione circolare con un rumore che si spegne."""
        m = min(s.n, int(coda * 1.6 * SR)); t = np.arange(m) / SR; r = np.random.default_rng(seme).normal(0, 1, (m, 2)) * np.exp(-6.9 * t / coda)[:, None]; r[:int(.012 * SR)] = 0; r = filtra(r, 220, hi, 2); r /= np.sqrt((r ** 2).sum(0)); q = np.zeros((s.n, 2)); q[:m] = r
        return np.fft.irfft(np.fft.rfft(s.b, axis=0) * np.fft.rfft(q, axis=0), n=s.n, axis=0)


# ------------------------------------------------------------------ strumenti
_corde = {}
def corda(f, d=.9, brillo=1., pizzico=.13, spegne=1.):
    """Corda pizzicata: somma di armoniche che si spengono, le acute prima. Doppia corda appena scordata, come il mandolino."""
    c = (round(f, 2), d, brillo, pizzico, spegne)
    if c not in _corde:
        t = tempo(d); o = np.zeros(len(t))
        for w, det, rit in ((1., 1.0012, 0), (.85, .9986, .0035)):
            y = np.zeros(len(t))
            for k in range(1, 25):
                fk = f * det * k * np.sqrt(1 + 5e-5 * k * k)
                if fk > 11000: break
                y += np.sin(np.pi * k * pizzico) / k ** (1.05 / brillo) * np.exp(-t * spegne * (3.0 + .0016 * fk + .5 * k)) * np.sin(2 * np.pi * fk * t + k * .7)
            q = int(rit * SR); o[q:] += w * y[:len(y) - q]
        s = filtra(rumore(.012, 5), 1500, 7000) * np.linspace(1, 0, int(.012 * SR)) * .25; o[:len(s)] += s; _corde[c] = o / np.abs(o).max() * busta(len(o), .0008, .06)
    return _corde[c]


def tremolo(f, d, brillo=1., colpi=.0625, seme=0):
    """Nota lunga del mandolino: tanti colpi fitti, mai tutti uguali."""
    r = np.random.default_rng(seme + int(f)); n = max(1, int(round(d / colpi))); o = np.zeros(int((d + .35) * SR))
    for i in range(n): x = corda(f, .4, brillo * (1 if i % 2 == 0 else .92), .11 + .03 * (i % 2)); a = max(0, int((i * colpi + r.normal(0, .0016)) * SR)); g = (1. if i == 0 else .62 + .13 * r.random()) * (.8 + .2 * np.sin(np.pi * min(1, (i + 1) / n))); m = min(len(x), len(o) - a); o[a:a + m] += x[:m] * g
    return o


def basso(f, d, morso=.5):
    t = tempo(d); y = sum(np.sin(2 * np.pi * f * k * t) / k * np.exp(-t * (1.5 + k * (5 - 3.5 * morso))) for k in range(1, 14)) * .55 + np.sin(2 * np.pi * f * t) * .75; return np.tanh(y * 1.1) * busta(len(t), .004, .045)


def tappeto(note, d, hi=2200, att=.35, ril=.5):
    """Accordo largo e caldo (seghe scordate, filtrate), stereo."""
    t = tempo(d); o = np.zeros((len(t), 2))
    for j, n in enumerate(note):
        f = hz(n)
        for det, p in ((.9965, 0), (1.0, .5), (1.0037, 1)): y = sum(np.sin(2 * np.pi * f * det * k * t + j + k * 1.3 + p * 4) / k ** 1.25 for k in range(1, 11) if f * k < hi * 2); o[:, 0] += y * (1 - p); o[:, 1] += y * p
    return filtra(o, 140, hi, 1) / (len(note) * 1.8) * busta(len(t), att, ril)[:, None]


def campanella(f, d=1.1, dura=1.):
    t = tempo(d); m = np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9) * 1.6; return (np.sin(2 * np.pi * f * t + m) * np.exp(-t * 4.5 / dura) + .25 * np.sin(2 * np.pi * f * 2.003 * t) * np.exp(-t * 7 / dura)) * busta(len(t), .002, .1)


def cassa(p=1.): t = tempo(.34); f = 47 + 120 * np.exp(-t * 34); return np.tanh((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9.5) + .22 * np.exp(-t * 420) * np.sin(2 * np.pi * 1900 * t)) * 1.4 * p) * busta(len(t), .0006, .04)
def battimani(seme=0): t = tempo(.3); x = filtra(rumore(.3, 40 + seme), 900, 5200, 2); e = sum(np.where(t >= a, np.exp(-(t - a) * k), 0) for a, k in ((0, 160), (.011, 160), (.022, 24))); return x * e * .8
def piatto(seme=0, d=.07): x = filtra(rumore(d, 70 + seme), 6500, 15000, 3); return x * np.exp(-tempo(d) * 55)


def tamburello(seme=0, forte=1.):
    """Colpo di tamburello: pelle leggera e sonagli."""
    t = tempo(.22); r = np.random.default_rng(90 + seme); s = sum(np.sin(2 * np.pi * r.uniform(4800, 9800) * t + r.random() * 6) for _ in range(9)) / 9; return (s * np.exp(-t * 26) + filtra(rumore(.22, 95 + seme), 5000, 12000, 2) * np.exp(-t * 34) * .6 + .35 * np.sin(2 * np.pi * 210 * t) * np.exp(-t * 48)) * forte * busta(len(t), .0008, .03)


def pizz(n, d=.5, g=1.): return corda(hz(n), d, .72, .19, 2.6) * g


def fisa(note, d, forte=1.):
    """Organetto: ance un po' scordate tra loro, attacco morbido, mantice che respira."""
    t = tempo(d); y = np.zeros(len(t))
    for j, n in enumerate(note):
        for det, a in ((.9955, .8), (1., 1.), (1.0052, .8)): f = hz(n) * det; y += a * sum(np.sin(2 * np.pi * f * k * t + j * 1.7 + k) * c for k, c in ((1, 1), (2, .62), (3, .5), (4, .28), (5, .2), (6, .12), (8, .06)) if f * k < 9000)
    return y / (len(note) * 3.4) * busta(len(t), .012, min(.06, d * .4)) * (1 + .06 * np.sin(2 * np.pi * 5.6 * t)) * forte


def ottoni(note, d, forte=1.):
    """Ottoni di cartone: si aprono in un attimo e poi calano."""
    t = tempo(d); y = np.zeros(len(t))
    for j, n in enumerate(note):
        f = hz(n)
        for k in range(1, 15):
            if f * k < 10000: y += np.sin(2 * np.pi * f * k * t * (1 + .0012 * (j % 3 - 1)) + j) / k * np.clip((t * 26 - k * .09) * 1.1, 0, 1) * np.exp(-t * (.8 + .28 * k))
    return np.tanh(y / len(note) * 1.5) * busta(len(t), .006, .09) * forte


def orchestra(d=1.1):
    """Il colpo d'orchestra delle telenovele: accordo diminuito su cinque ottave, timpano e piatto."""
    y = ottoni("F#2 C3 F#3 A3 C4 D#4 F#4 A4 C5 D#5".split(), d, 1.2); t = tempo(d); y += .8 * np.sin(2 * np.pi * np.cumsum(66 + 34 * np.exp(-t * 20)) / SR) * np.exp(-t * 4.2); return (y + filtra(rumore(d, 31), 2500, 11000, 1) * np.exp(-t * 7) * .3) * busta(len(t), .002, .2)


# ------------------------------------------------------------------ effetti
def soffio(d=1., da=400, a=3500, seme=0):
    """Passaggio di camera: aria che sale e scende di colore, da sinistra a destra."""
    n = int(d * SR); u = np.linspace(0, 1, n); x = rumore(d, 200 + seme); o = np.zeros(n); bande = np.geomspace(da, a, 7)
    for i, f in enumerate(bande): o += filtra(x, f * .75, f * 1.35, 2) * np.exp(-((u - .5) * 2 - (i / 6 * 1.4 - .7)) ** 2 * 5)
    o *= np.sin(np.pi * u) ** 1.6; return np.stack([o * np.sqrt(1 - .75 * u), o * np.sqrt(.25 + .75 * u)], 1)


def caffe_che_scende(d=1.9):
    """Due fili di caffe': fruscio basso e una risonanza che sale mentre la tazzina si riempie."""
    n = int(d * SR); t = tempo(d); u = t / d; x = rumore(d, 300); r = np.random.default_rng(301); o = filtra(x, 500, 2600, 1) * .16; f = 420 + 620 * u ** 1.3; o += filtra(rumore(d, 302), 0, 30, 1) * 9 * np.sin(2 * np.pi * np.cumsum(f) / SR) * .5
    for _ in range(46): a = r.uniform(0, d - .06); L = r.uniform(.012, .035); q = tempo(L); f0 = (520 + 700 * a / d) * r.uniform(.8, 1.5); i = int(a * SR); o[i:i + len(q)] += np.sin(2 * np.pi * f0 * (1 + 6 * q) * q) * np.sin(np.pi * q / L) * r.uniform(.1, .3)
    return o * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .12)


def moneta(f=3100, seme=0):
    t = tempo(.9); o = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * q) for k, a, q in ((1, 1, 7), (1.63, .7, 9), (2.41, .45, 13), (3.37, .25, 18)))
    for i in range(9): a = .13 + .42 * (1 - .74 ** i); j = int(a * SR); q = tempo(.05); o[j:j + len(q)] += .3 * .86 ** i * np.sin(2 * np.pi * f * 1.2 * q) * np.exp(-q * 90)
    return o * busta(len(t), .0008, .1) * .5


def luccichio(note, passo=.0625, dura=1.): o = np.zeros(int((len(note) * passo + 1.2) * SR)); [o.__setitem__(slice(int(i * passo * SR), int(i * passo * SR) + len(c)), o[int(i * passo * SR):int(i * passo * SR) + len(c)] + c * (.6 + .4 * (i + 1) / len(note))) for i, c in enumerate(campanella(hz(n), 1.1, dura) for n in note)]; return o
def ceramica(forte=1.): t = tempo(.32); return (sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * q) for f, a, q in ((1720, 1, 38), (2870, .8, 46), (4390, .5, 60), (6100, .25, 80))) * .5 + np.sin(2 * np.pi * 155 * t) * np.exp(-t * 42) * .7) * forte * busta(len(t), .0006, .05)
def sorso(d=.55): n = int(d * SR); u = np.linspace(0, 1, n); x = rumore(d, 400); return (filtra(x, 700, 1500, 2) * (1 - u) + filtra(x, 1500, 3400, 2) * u) * np.sin(np.pi * u) ** 1.5 * (.7 + .3 * np.sin(2 * np.pi * 27 * np.arange(n) / SR)) * 1.6
def rincorsa(d=1.): n = int(d * SR); u = np.linspace(0, 1, n); return (filtra(rumore(d, 500), 900, 9000, 1) * u ** 2.6 * .7 + np.sin(2 * np.pi * np.cumsum(220 * 2 ** (2 * u ** 1.5)) / SR) * u ** 3 * .22) * busta(n, .01, .012)
def colpo(d=1.6): t = tempo(d); return np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t * 12)) / SR) * np.exp(-t * 3.2) * .9 * busta(len(t), .002, .2)
def onde(d, seme=0):
    """Mare calmo, stereo: tre file di onde che arrivano, si rompono e si ritirano. Periodico su d: il loop non si sente."""
    n = int(round(d * SR)); u = np.arange(n) / n; r = np.random.default_rng(800 + seme); o = np.zeros((n, 2)); giri = max(1, round(d / 7.5))
    for i, (g, pan) in enumerate(((giri, .3), (max(1, giri - 1), .7), (giri + 2, .5))):
        p = (g * u + i * .37) % 1; e = np.where(p < .34, (p / .34) ** 2 * (3 - 2 * p / .34), np.clip(1 - (p - .34) / .66, 0, 1) ** 1.7); x = r.uniform(-1, 1, (n, 2)); y = filtra(x, 90, 620, 1) * (.25 + .75 * e)[:, None] * 1.3 + filtra(x, 700, 5200, 1) * (e ** 3)[:, None]
        o += y * np.array([1.4 - pan, .4 + pan]) * (1, .8, .55)[i]
    return o / 2
def onda_piatto(d=2.2): x = filtra(rumore(d, 600), 3500, 14000, 1); return x * np.exp(-tempo(d) * 2.6) * .5 * busta(len(x), .001, .3)


def tictac(alto=True): t = tempo(.09); f = 2100 if alto else 1500; return (np.sin(2 * np.pi * f * t) * np.exp(-t * 95) + .6 * np.sin(2 * np.pi * f * 1.52 * t) * np.exp(-t * 130) + filtra(rumore(.09, 7), 2500, 9000, 2) * np.exp(-t * 320) * .7) * busta(len(t), .0006, .02)
def plop(n): t = tempo(.16); f = hz(n) * (.62 + .38 * np.clip(t / .035, 0, 1) ** .6); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26) * busta(len(t), .003, .03)
def schiocco(seme=0): t = tempo(.12); return (filtra(rumore(.12, 60 + seme), 1400, 3600, 2) * np.exp(-t * 70) * 1.5 + np.sin(2 * np.pi * 1750 * t) * np.exp(-t * 90) * .35) * busta(len(t), .0008, .02)
def scatto(seme=0): t = tempo(.05); return (filtra(rumore(.05, 80 + seme), 1800, 9000, 2) * np.exp(-t * 260) + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 170) * .5) * busta(len(t), .0004, .01)


def grilli(d, seme=0):
    """Notte d'estate: due grilli che si rispondono."""
    r = np.random.default_rng(700 + seme); y = np.zeros((int(d * SR), 2))
    for f, giro, sf, pan in ((4350, .5, .06, .25), (4790, .75, .31, .8)):
        a = sf
        while a < d - .15:
            for k in range(3): t = tempo(.028); x = np.sin(2 * np.pi * f * t) * np.sin(np.pi * t / .028) ** 1.5; i = int((a + k * .043) * SR); y[i:i + len(x), 0] += x * (1 - pan); y[i:i + len(x), 1] += x * pan
            a += giro + r.uniform(-.012, .012)
    return y


def frena(x, t0, d=.4):
    """Il disco che si inceppa: dal secondo t0 il nastro rallenta fino a fermarsi, il suono scivola giu'."""
    n = len(x); y = x.copy(); i0, k = int(t0 * SR), int(d * SR); u = np.arange(k) / k; pos = i0 + k * (u - u * u / 2) / 1.; j = pos.astype(int); q = (pos - j)[:, None]; y[i0:i0 + k] = (x[j] * (1 - q) + x[j + 1] * q) * (1 - u[:, None] ** 3); return y


# ------------------------------------------------------------------ voce
QUI = os.path.dirname(os.path.abspath(__file__))


def leggi(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768


def comprimi(y, soglia=-22., rapporto=2.6, att=.006, ril=.12):
    """Compressore dolce: avvicina i sussurri alle urla senza schiacciare la recitazione."""
    n = int(.002 * SR); k = len(y) // n + 1; p = np.pad(y, (0, k * n - len(y))).reshape(k, n); d = 20 * np.log10(np.sqrt((p ** 2).mean(1)) + 1e-6); e = np.zeros(k); x = -90.
    ca, cr = np.exp(-.002 / att), np.exp(-.002 / ril)
    for i, v in enumerate(d): c = ca if v > x else cr; x = c * x + (1 - c) * v; e[i] = x
    g = -np.maximum(0, e - soglia) * (1 - 1 / rapporto); return y * 10 ** (np.interp(np.arange(len(y)), np.arange(k) * n + n / 2, g) / 20)


def dolci_esse(y, tetto=-10.):
    """De-esser: sopra i 4,5 kHz niente supera le vocali meno 10 dB, cosi' le S non tagliano. Le vocali non si toccano."""
    alta = filtra(y, 4500, 0, 2); n = int(.001 * SR); k = len(y) // n + 1; liv = lambda x: 10 * np.log10((np.pad(x, (0, k * n - len(x))).reshape(k, n) ** 2).mean(1) + 1e-10)
    v = liv(filtra(y, 150, 4000, 2)); v = 10 * np.log10(np.convolve(10 ** (v / 10), np.ones(10) / 10, "same")); rif = np.percentile(v[v > v.max() - 40], 85); e = np.convolve(10 ** (liv(alta) / 10), np.ones(5) / 5, "same"); e = 10 * np.log10(e + 1e-10); g = -np.maximum(0, e - rif - tetto) * .85
    h = np.hanning(17); g = np.convolve(np.minimum(np.minimum(g, np.roll(g, 3)), np.roll(g, -3)), h / h.sum(), "same"); return y - alta + alta * 10 ** (np.interp(np.arange(len(y)), np.arange(k) * n + n / 2, g) / 20)


def presenza(y, basso=0.):
    """Un filo d'aria sulle consonanti e, per le confidenze, piu' corpo in basso (microfono vicino)."""
    X = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR) + 1e-9; g = 1 / np.sqrt(1 + (85 / f) ** 6) * (1 + .32 * np.exp(-(np.log2(f / 4200) / .8) ** 2)) * (1 + basso * np.exp(-(np.log2(f / 190) / .7) ** 2)) * (1 - .18 * np.exp(-(np.log2(f / 420) / .5) ** 2)); return np.fft.irfft(X * g, n=len(y))


def recitata(f, film, presa=None):
    """Le battute del film al loro posto. presa = {battuta: (stanza, eco, lontano, pan, guadagno, vicino)}: come suona ognuna. Torna (voce asciutta, voce con la sua stanza) e i tratti in cui qualcuno parla."""
    D = f["durata"]; V = f["_voce"]; asc, stanza, eco = Nastro(D), Nastro(D), Nastro(D); tratti = []
    for n, b in V["battute"].items():
        y = leggi(os.path.join(QUI, "voci", film, n + ".wav")); st, ec, lon, pan, g, vic = tuple((presa or {}).get(n, ())) + (0,) * (6 - len((presa or {}).get(n, ()))); y = dolci_esse(comprimi(presenza(y, .5 * vic)));
        if lon: y = filtra(y, 240, 6500, 1)
        k = 10 ** (g / 20); asc.metti(y, b["da"], k, pan); stanza.metti(y, b["da"], k * st, pan); eco.metti(y, b["da"], k * ec, pan); W = b["parole"]; ini = W[0]["da"]
        for w, dopo in zip(W, W[1:] + [None]):
            if dopo is None or dopo["da"] - w["a"] > .3: tratti.append((ini - .06, w["a"] + .02)); ini = dopo and dopo["da"]
    r = stanza.sala(.9, 21, 5200) * 1.0 + eco.eco(.25, .5, 3, 3000) + eco.sala(1.9, 22, 3600) * .8; return asc.b, r, tratti


def dentro(D, tratti, sale=.01, scende=.01):
    """1 dentro i tratti [(da, a)], 0 fuori, con salita e discesa in secondi."""
    t = np.arange(int(round(D * SR))) / SR; o = np.zeros(len(t))
    for a, b in tratti:
        for g in (-D, 0, D): o = np.maximum(o, np.clip(np.minimum((t + g - a + sale) / sale, (b + scende - t - g) / scende), 0, 1))
    return o


def rms(x, dove=None):
    """Volume in dB di quello che si sente, solo dove serve."""
    y = filtra(x, 180, 9000, 1); y = y if dove is None else y[dove]; return 10 * np.log10((y ** 2).mean() * 2 + 1e-12)


# ------------------------------------------------------------------ finitura
def limita(x, tetto=.79):
    """Limitatore che guarda avanti 4 ms: tiene i picchi sotto il tetto senza gracchiare."""
    k = 48; n = len(x) // k; p = np.abs(x[:n * k]).reshape(n, k, 2).max((1, 2)); g = np.minimum(1, tetto / np.maximum(p, 1e-9)); q = np.pad(g, 6, mode="wrap"); g = np.min(np.stack([q[i:i + n] for i in range(13)]), 0); w = np.hanning(15)[1:-1]; w /= w.sum(); g = np.convolve(np.pad(g, 6, mode="wrap"), w, "valid"); return x * np.interp(np.arange(len(x)), np.arange(n) * k + k / 2, g)[:, None]


def scrivi(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def misura(path):
    """(LUFS integrati, picco reale dBTP) misurati da ffmpeg."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; r = r[r.rindex("Summary"):]; return float(re.search(r"I:\s+(-?[\d.]+) LUFS", r)[1]), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", r)[1])


def finisci(x, path, lufs=-14.):
    """Livello finale: -14 LUFS, picco reale sotto -1,5 dBTP anche dopo l'AAC, micro-dissolvenze di 20 ms ai bordi."""
    x = filtra(x, 28, 16000, 2); g = .5 / np.abs(x).max(); tetto = .76; k = int(.02 * SR); r = np.linspace(0, 1, k)[:, None]
    for _ in range(6):
        y = limita(x * g, tetto); y[:k] *= r; y[-k:] *= r[::-1]; scrivi(path, y); L, _p = misura(path); m4a = path[:-4] + "_prova.m4a"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-c:a", "aac", "-b:a", "256k", m4a], check=True); La, P = misura(m4a); os.remove(m4a)
        if abs(La - lufs) < .25 and P <= -1.6: break
        g *= 10 ** ((lufs - La) / 20); tetto *= 10 ** (min(0, -1.7 - P) / 20)
    print(f"audio: {La:.1f} LUFS, picco reale {P:.1f} dBTP"); return path


def colonna(f, path):
    """Colonna sonora del film: la partitura sta in regie/<nome>_musica.py (funzione suona(f) -> stereo); se non c'e', la fa partitura.py dalla voce "suono" della regia."""
    nome = f.get("musica") or os.path.basename(path)[:-4]
    if not os.path.exists(os.path.join(QUI, "regie", nome + "_musica.py")): from .partitura import suona; return finisci(suona(f, nome), path)      # niente partitura scritta a mano: la voce "suono" della regia
    m = importlib.import_module("manifesto.regie." + nome + "_musica"); return finisci(m.suona(f), path)
