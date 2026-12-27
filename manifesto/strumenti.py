"""L'orchestra di Manifesto, tutta in codice (numpy). Le note si scrivono col numero MIDI (60 = Do centrale) o col nome ("C4").
Chi tiene le note lunghe (archi, fiati, coro) legge una tavola d'onda; chi le pizzica o le batte somma le armoniche e resta in memoria, cosi' una nota si calcola una volta sola.
Gli strumenti gia' scritti per i film (mandolino, organetto, organetto anni Sessanta, chitarra da spiaggia, organo, fischio, trombone, carillon...) si usano da qui con lo stesso nome."""
from __future__ import annotations
from functools import lru_cache
import numpy as np
from . import suono as S
from .suono import SR, basso, battimani, busta, campanella, cassa, corda, filtra, fisa, ottoni, orchestra, piatto, rumore, tamburello, tempo, tremolo
from .regie.two_hours_musica import bacchette, carillon, farfisa, fischio, graffio, leggi_a, organo, rullante, rullo, theremin, timpano, trombone, twang
P2, N = 2 * np.pi, 4096
NOMI = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")


def midi(n): return n if not isinstance(n, str) else S.NOTE[n[:-1]] + 12 * (int(n[-1]) + 1)
def nome(m): m = int(round(midi(m))); return NOMI[m % 12] + str(m // 12 - 1)
def fr(m): return 440. * 2 ** ((midi(m) - 69) / 12)


# ------------------------------------------------------------------ timbri: quanto suona l'armonica k, che sta alla frequenza f
def _p(f, *P): return sum(g * np.exp(-(np.log2(f / c) / w) ** 2) for c, g, w in P)
TIMBRI = {
    "archi": lambda f, k: k ** -1.05 * (1 + _p(f, (280, .5, .25), (470, .5, .3), (1100, .35, .4), (2700, .8, .45))) / (1 + (f / 4600) ** 4),
    "archiScuri": lambda f, k: k ** -1.3 * (1 + _p(f, (240, .6, .3), (500, .5, .3))) / (1 + (f / 1500) ** 3),
    "archiAlti": lambda f, k: k ** -1.25 * (1 + _p(f, (2900, .5, .4))) / (1 + (f / 6500) ** 4),
    "violino": lambda f, k: k ** -.9 * (.7 + _p(f, (290, .7, .22), (480, .9, .25), (900, .5, .3), (2600, 1.1, .4))) / (1 + (f / 5600) ** 4),
    "violoncello": lambda f, k: k ** -.85 * (.6 + _p(f, (110, .5, .3), (220, .9, .28), (430, .8, .3), (1500, .6, .4))) / (1 + (f / 3400) ** 3),
    "clarinetto": lambda f, k: np.where(k % 2 == 1, k ** -.95, .11 * k ** -.5) / (1 + (f / 2500) ** 3),
    "fagotto": lambda f, k: k ** -.45 * (.22 + _p(f, (470, 1.6, .42), (1150, .5, .35))) / (1 + (f / 2500) ** 3),
    "oboe": lambda f, k: k ** -.45 * (.22 + _p(f, (1050, 1.2, .5), (2900, .7, .35))) / (1 + (f / 4500) ** 4),
    "aulos": lambda f, k: k ** -.3 * (.16 + _p(f, (760, 1.1, .45), (2000, 1.2, .38))) / (1 + (f / 4000) ** 4),
    "flauto": lambda f, k: np.select([k == 1, k == 2, k == 3, k == 4], [1., .30, .13, .05], .02 / k),
    "fischio": lambda f, k: np.select([k == 1, k == 2, k == 3], [1., .06, .015], 0.),
    "corno": lambda f, k: k ** -.75 * (.6 + _p(f, (340, .8, .5))) / (1 + (f / 820) ** 2.4),
    "cornoForte": lambda f, k: k ** -.6 * (.6 + _p(f, (500, .7, .6), (1300, .4, .5))) / (1 + (f / 2100) ** 2.4),
    "tromba": lambda f, k: k ** -.5 * (.45 + _p(f, (1250, .9, .6), (2500, .5, .5))) / (1 + (f / 4800) ** 3),
    "sordina": lambda f, k: k ** -.25 * (.12 + _p(f, (1450, 1.4, .33), (3000, .9, .3))) / (1 + (f / 6000) ** 4),
    "tuba": lambda f, k: k ** -.8 / (1 + (f / 420) ** 2.2),
    "coroA": lambda f, k: k ** -1.05 * (.05 + _p(f, (690, 1., .17), (1120, .55, .13), (2700, .22, .1), (3300, .12, .1))) / (1 + (f / 4500) ** 4),
    "coroO": lambda f, k: k ** -1.05 * (.05 + _p(f, (420, 1., .2), (780, .5, .15), (2550, .08, .1))) / (1 + (f / 3600) ** 4),
    "coroU": lambda f, k: k ** -1.15 * (.05 + _p(f, (340, 1., .24), (640, .28, .16))) / (1 + (f / 2200) ** 4),
    "quadra": lambda f, k: np.abs(np.sin(np.pi * k * .5)) / k,
    "impulso": lambda f, k: np.abs(np.sin(np.pi * k * .25)) / k,
    "triangolo": lambda f, k: np.where(k % 2 == 1, 1. / k ** 2, 0.),
}


@lru_cache(4096)
def onda(timbro, f, seme=0):
    """Un giro d'onda (4096 punti) senza armoniche oltre i 13 kHz."""
    K = max(1, int(13000 / f)); k = np.arange(1, K + 1); X = np.zeros(N // 2 + 1, complex); X[1:K + 1] = TIMBRI[timbro](k * f, k) * np.exp(1j * np.random.default_rng(seme).uniform(0, P2, K)); x = np.fft.irfft(X, N); return x / np.sqrt((x ** 2).mean()) * .33


def gira(tab, fase): x = (fase % 1) * N; i = x.astype(int) % N; q = x - np.floor(x); return tab[i] * (1 - q) + tab[(i + 1) % N] * q


# ------------------------------------------------------------------ tenuti
def insieme(note, d, timbro="archi", att=.12, ril=.25, voci=4, scorda=6., vib=9., forte=1., seme=0, trema=0., apre=None):
    """Una sezione d'orchestra o un coro: ogni nota la tengono piu' voci appena scordate, ognuna col suo vibrato e il suo posto. trema = arco che trema (0..1). apre = (timbro chiaro, da, a): il suono si apre dal primo valore al secondo. Stereo."""
    t = tempo(d); o = np.zeros((len(t), 2)); r = np.random.default_rng(900 + seme); note = [midi(n) for n in note]; w = None if apre is None else np.linspace(apre[1], apre[2], len(t))
    for n in note:
        f = fr(n); tab = onda(timbro, round(f, 2), seme % 3); tab2 = None if apre is None else onda(apre[0], round(f, 2), seme % 3 + 3)
        for v in range(voci):
            q, pr = r.uniform(4.6, 6.0), vib * r.uniform(.7, 1.2) * np.log(2) / 1200; fase = f * 2 ** (r.normal(0, scorda) / 1200) * (t - pr / (P2 * q) * np.cos(P2 * q * t + r.uniform(0, 6))) + r.random(); x = gira(tab, fase)
            if w is not None: x = x * (1 - w) + gira(tab2, fase) * w
            x = x * (1 + .13 * np.sin(P2 * r.uniform(.25, .8) * t + r.uniform(0, 6)))
            if trema: x = x * (1 - trema + trema * np.abs(np.sin(P2 * r.uniform(6.2, 7.4) * t + r.uniform(0, 3))) ** .7 * 1.3)
            p = (v + r.uniform(.2, .8)) / voci; o[:, 0] += x * np.sqrt(1 - p); o[:, 1] += x * np.sqrt(p)
    return o * 1.35 / np.sqrt(len(note) * voci) * busta(len(t), min(att, d * .5), min(ril, d * .5))[:, None] * forte


def linea(L, D=None, timbro="violino", vib=16., scivola=.05, aria=0., att=.05, ril=.08, seme=0):
    """Una voce sola che canta e lega le note: L = [(secondo, nota, durata[, forza])]. Il vibrato arriva dopo, come fa chi suona davvero; aria = soffio o arco che si sente. Mono."""
    L = [(s, midi(n), d, g[0] if g else 1.) for s, n, d, *g in L]; D = D or L[-1][0] + L[-1][2] + ril + .05; n = int(D * SR); t = np.arange(n) / SR; r = np.random.default_rng(950 + seme); lf = np.full(n, np.log2(fr(L[0][1]))); a, v = np.zeros(n), np.zeros(n); prima = -9.
    for s, q, d, g in L:
        i, j = int(s * SR), min(n, int((s + d) * SR)); lf[i:] = np.log2(fr(q)); m = j - i
        if m < 8: continue
        k, z = min(int(att * SR), m // 2), min(int(ril * SR), n - j); lega = s - prima < .035; e = np.full(m, float(g)); e[:k] *= np.linspace(.62 if lega else 0., 1, k) ** (.7 if lega else 1.); e *= 1 - .22 * np.clip((np.arange(m) / SR - .15) / 1.2, 0, 1); a[i:j] = np.maximum(a[i:j], e)
        if z > 0: a[j:j + z] = np.maximum(a[j:j + z], e[-1] * np.linspace(1, 0, z) ** 1.6)
        v[i:j] = np.clip((t[i:j] - s - .16) / .35, 0, 1) * (d > .24); prima = s + d
    m = max(4, int(scivola * SR)); h = np.hanning(m + 2)[1:-1]; h /= h.sum(); lf = np.convolve(np.pad(lf, m, mode="edge"), h, "same")[m:-m]; h = np.hanning(int(.012 * SR)); h /= h.sum(); a = np.convolve(a, h, "same")
    q = 5.1 + .5 * r.random(); fase = np.cumsum(2 ** (lf + vib / 1200 * v * np.sin(P2 * q * t + .4 * np.sin(P2 * .7 * t)))) / SR; y = np.zeros(n); k = int(.02 * SR)
    for c, (s, m_, d, _g) in enumerate(L):
        i, j = max(0, int(s * SR) - k), min(n, int((L[c + 1][0] if c + 1 < len(L) else D) * SR) + k); u = np.ones(j - i)
        if c: u[:2 * k] = np.linspace(0, 1, 2 * k)[:len(u)]
        if c + 1 < len(L): u[-2 * k:] = np.minimum(u[-2 * k:], np.linspace(1, 0, 2 * k)[-len(u):])
        y[i:j] += gira(onda(timbro, round(fr(m_), 2), seme), fase[i:j]) * u
    y *= a
    if aria: x = filtra(rumore(D, 960 + seme)[:n], 1500, 6500, 1); y += x * a ** 1.5 * aria * .5
    return y * 1.5


# ------------------------------------------------------------------ pizzicati e battuti
CORPI = {"chitarra": ((105, .8, .3), (215, .7, .3), (430, .4, .4)), "liuto": ((185, .6, .3), (520, .6, .4), (1300, .3, .4)), "arpa": ((160, .3, .6),), "contrabbasso": ((85, 1.0, .45), (190, .6, .4)), "viola": ((230, .7, .3), (480, .5, .3))}


@lru_cache(4096)
def pizzica(m, d=1., brillo=1., punto=.2, spegne=1., corpo="chitarra"):
    """Una corda sola su una cassa di legno. punto = dove si pizzica (vicino al ponte suona aspra), spegne = quanto in fretta muore."""
    f = fr(m); t = tempo(d); y = np.zeros(len(t))
    for k in range(1, 40):
        fk = f * k * np.sqrt(1 + 4e-5 * k * k)
        if fk > 9500: break
        y += abs(np.sin(np.pi * k * punto)) / k ** (1.15 / brillo) * (1 + _p(fk, *CORPI[corpo])) * np.exp(-t * spegne * (1.5 + .0010 * fk + .20 * k)) * np.sin(P2 * fk * t + k * 1.1)
    y /= np.abs(y).max(); c = filtra(rumore(.014, 21), 700, 5200, 1) * np.linspace(1, 0, int(.014 * SR)) ** 2 * .34 * brillo; y[:len(c)] += c[:len(y)]; return y * busta(len(y), .0009, min(.08, d * .3))


def chitarra(m, d=1.4, forte=1.): return pizzica(midi(m), d, .82, .22, .85, "chitarra") * forte
def liuto(m, d=1.2, forte=1.): m = midi(m); a = pizzica(m, d, .95, .16, 1.15, "liuto"); b = np.roll(pizzica(m, d, .9, .19, 1.2, "liuto"), int(.004 * SR)); b[:int(.004 * SR)] = 0; return (a * .62 + b * .5) * forte
def arpa(m, d=1.8, forte=1.): return pizzica(midi(m), d, .60, .36, .75, "arpa") * forte
def pizzicato(m, d=.5, forte=1.): return pizzica(midi(m), d, .66, .30, 4.2, "viola") * forte


@lru_cache(512)
def contrabbasso(m, d=.6, forte=1.):
    """Contrabbasso pizzicato: il dito, il legno, la nota che resta sotto."""
    m = midi(m); t = tempo(d); f = fr(m); y = pizzica(m, d, .52, .30, 1.0, "contrabbasso") * .8 + np.sin(P2 * f * t) * np.exp(-t * 2.6) * .55 + np.sin(P2 * np.cumsum(f * (1 + .8 * np.exp(-t * 90))) / SR) * np.exp(-t * 40) * .35; return np.tanh(y * 1.15) * busta(len(t), .002, min(.07, d * .3)) * forte


@lru_cache(2048)
def cembalo(m, d=.8, forte=1.):
    """Clavicembalo: il plettro strappa due corde, una un'ottava sopra."""
    m = midi(m); y = pizzica(m, d, 1.5, .11, 1.5, "liuto") * .7 + pizzica(m + 12, d, 1.4, .13, 1.9, "liuto") * .42; return y * busta(len(y), .0006, min(.05, d * .3)) * forte


@lru_cache(2048)
def piano(m, d=1.6, forza=.7):
    """Pianoforte: due corde per tasto, il martello, la nota che prima cade in fretta e poi resta."""
    m = midi(m); f = fr(m); t = tempo(d); y = np.zeros(len(t)); B = 7e-5 * 2 ** ((m - 60) / 9); alto = 900 + 4600 * forza ** 1.3
    for det in (1.00025, .99975):
        for k in range(1, 26):
            fk = f * det * k * np.sqrt(1 + B * k * k)
            if fk > 9500: break
            a = (abs(np.sin(np.pi * k / 7.6)) + .12) / k ** .85 / (1 + (fk / alto) ** 2); q = .42 * 2 ** ((m - 60) / 17) + .0005 * fk; y += a * (.70 * np.exp(-t * q * 4.2) + .30 * np.exp(-t * q)) * np.sin(P2 * fk * t + k * .8)
    y /= np.abs(y).max(); c = filtra(rumore(.05, 22), 180, 2200, 1) * np.exp(-tempo(.05) * 95) * .22 * (.4 + forza); y[:len(c)] += c[:len(y)]; return y * busta(len(y), .0012, min(.14, d * .35)) * forza ** .6


def _batti(m, d, P, click=.3): t = tempo(d); f = fr(m); y = sum(a * np.sin(P2 * f * k * t) * np.exp(-t * q) for k, a, q in P if f * k < 14000); c = filtra(rumore(.01, 23), 1800, 8000, 1) * np.linspace(1, 0, int(.01 * SR)) * click; y[:len(c)] += c; return y * busta(len(t), .0008, min(.1, d * .3))
def xilofono(m, d=.35, forte=1.): return _batti(midi(m), d, ((1, 1, 17), (3, .45, 30), (6.1, .16, 60)), .5) * forte
def marimba(m, d=.7, forte=1.): return _batti(midi(m), d, ((1, 1, 7.5), (3.93, .22, 24), (9.6, .06, 60)), .18) * forte
def celesta(m, d=1.5, forte=1.): return _batti(midi(m), d, ((1, 1, 3.6), (2.003, .10, 6), (4.02, .16, 13), (6.3, .05, 30)), .10) * .9 * forte
def vibrafono(m, d=2., forte=1.): t = tempo(d); return _batti(midi(m), d, ((1, 1, 1.5), (3.98, .20, 7), (10.1, .05, 25)), .08) * (.80 + .20 * np.sin(P2 * 4.6 * t)) * forte
def triangolo(d=1.4, forte=1.): t = tempo(d); return sum(a * np.sin(P2 * f * t + f) * np.exp(-t * q) for f, a, q in ((3140, .5, 4), (5230, 1, 3), (7420, .7, 4), (9960, .5, 6))) * .5 * busta(len(t), .0006, .3) * forte


# ------------------------------------------------------------------ pelli, legni, metalli
@lru_cache(64)
def tamburo(altezza=62., d=1.0, duro=1.):
    """Tamburo grande a mano o a mazza: la pelle che scende di nota e il colpo d'aria."""
    t = tempo(d); f = altezza * (1 + .55 * np.exp(-t * 34)); w = P2 * np.cumsum(f) / SR; y = sum(a * np.sin(k * w + k) * np.exp(-t * q) for k, a, q in ((1, 1, 6.5), (1.59, .5, 10), (2.14, .32, 13), (2.65, .2, 17), (3.6, .12, 24))); y += filtra(rumore(d, 24), 120, 1900, 1) * np.exp(-t * 48) * .9 * duro; return np.tanh(y * 1.25) * busta(len(t), .0008, .2)


def grancassa(forte=1.): return tamburo(46., 1.3, .5) * forte
def piatti(d=1.8, forte=1.): t = tempo(d); r = np.random.default_rng(25); x = filtra(rumore(d, 26), 2600, 13000, 1) * (np.exp(-t * 3.1) + .5 * np.exp(-t * 30)); return (x + .12 * sum(np.sin(P2 * r.uniform(2600, 9000) * t + r.random() * 6) for _ in range(14)) / 3 * np.exp(-t * 4)) * .62 * busta(len(t), .001, .4) * forte
def soffio_piatto(d=2., forte=1.): n = int(d * SR); u = np.linspace(0, 1, n); return filtra(rumore(d, 27)[:n], 2600, 12000, 1) * u ** 2.6 * .55 * busta(n, .01, .03) * forte
def spazzola(d=.25, forte=1., seme=0): n = int(d * SR); u = np.linspace(0, 1, n); return filtra(rumore(d, 28 + seme)[:n], 1700, 7500, 1) * np.sin(np.pi * u) ** 1.3 * .42 * forte
def legnetto(alto=1., forte=1.): t = tempo(.12); f = 880 * alto; return (np.sin(P2 * f * t) * np.exp(-t * 55) + .6 * np.sin(P2 * f * 1.52 * t) * np.exp(-t * 80) + filtra(rumore(.12, 29), 1500, 6000, 1) * np.exp(-t * 300) * .5) * busta(len(t), .0005, .03) * forte
def nacchere(seme=0, forte=1.): t = tempo(.1); g = lambda a, f: np.where(t >= a, (np.sin(P2 * f * (t - a)) + .5 * np.sin(P2 * f * 1.7 * (t - a))) * np.exp(-np.maximum(t - a, 0) * 120), 0); return (g(0, 1450 + 60 * (seme % 3)) + .8 * g(.013, 1620)) * busta(len(t), .0005, .02) * forte
def sonagli(forte=1., seme=0): t = tempo(.4); r = np.random.default_rng(30 + seme); return sum(np.sin(P2 * r.uniform(3800, 9000) * t + r.random() * 6) * np.exp(-t * r.uniform(9, 20)) for _ in range(12)) / 9 * busta(len(t), .002, .1) * forte


# ------------------------------------------------------------------ otto bit
def bit(m, d=.12, timbro="impulso", vib=0., forte=1.): t = tempo(d); f = fr(m); return gira(onda(timbro, round(f, 2), 0), f * (t - vib * .004 / (P2 * 6) * np.cos(P2 * 6 * t))) * busta(len(t), .002, min(.03, d * .3)) * 1.2 * forte
def bit_rumore(d=.06, passo=6, seme=0, forte=1.): n = int(d * SR); x = np.repeat(np.random.default_rng(31 + seme).choice([-1., 1.], n // passo + 1), passo)[:n]; return x * np.exp(-tempo(d)[:n] / d * 4.5) * .5 * forte


@lru_cache(4)
def cuore_(): from .regie.two_hours_musica import cuore; return cuore()
