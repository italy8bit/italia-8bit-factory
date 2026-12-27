"""Musica originale, effetti e voce di "The Two-Hour Rule": 30 battute da 2 s a 120 BPM. Un tema solo, La Fa# Mi Do#, vestito in modo diverso a ogni scena.
  0 twist da spiaggia, a 3,5 il disco graffia: restano le onde | 6,25 clac, tema pizzicato e furbo | 10,5 quattro colpi di ferro | 12 niente | 14,84 organo: "a-men" |
  16 tic tac e un plop per salto | 18,5 solo mare, che poi ride | 22,5 in punta di piedi | 25,1 silenzio, l'acqua scappa | 27 fischio western, cicale | 30,5 passi con gli speroni |
  31,7 clic: vento e un suono che trema | 34,5-36,5 silenzio vero | 37 tuono, pioggia, il tema triste alla fisarmonica | 38,5 colpo d'orchestra | 39,5 tic tac sempre piu' fitto, rullo, tre colpi | 44 niente |
  45 twist a tutta forza | 47,5 il nastro rallenta, resta il cuore | 49 graffio | 50,5 carillon col tema del twist | 53 il morso | 54,5 il carillon si scarica | 55,5 trombone, e la pesca va giu' | 57 il ferro di prima | 58 nastro che corre: grilli, gallo, e di nuovo il primo accordo.
Regola fissa: VOCE > MUSICA > EFFETTI. La musica scende di altri 8 dB quando qualcuno parla."""
import json, os
import numpy as np
from manifesto import suono as S
from manifesto.suono import dentro, fisa, frena, grilli, hz, orchestra, ottoni, pizz, plop, rms, scatto, schiocco, tictac
SR, B, E8, P2 = S.SR, S.BATT, S.BATT / 2, 2 * np.pi
QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F6 = ("A5", None, "F#5", "E5", "C#5", None, "E5", "F#5")      # il tema, una battuta di ottavi


# ------------------------------------------------------------------ strumenti di questo film
def twang(n, d=.6, forte=1.):
    """Chitarra da spiaggia: una corda sola pizzicata vicino al ponte, amplificatore caldo e tremolo."""
    f = hz(n); t = S.tempo(d); y = np.zeros(len(t))
    for k in range(1, 34):
        fk = f * k * np.sqrt(1 + 3e-5 * k * k)
        if fk > 7000: break
        y += np.sin(np.pi * k * .09) / k ** .9 * np.exp(-t * (1.7 + .0011 * fk + .25 * k)) * np.sin(P2 * fk * t + k * .9)
    y /= np.abs(y).max(); return np.tanh(1.7 * y) * (.84 + .16 * np.sin(P2 * 7.4 * t)) * S.busta(len(t), .0012, .045) * forte


def farfisa(note, d, forte=1.):
    """Organetto da complessino anni Sessanta: onde quasi quadre e vibrato fisso."""
    t = S.tempo(d); q = t + .0034 * np.sin(P2 * 6.1 * t) / (P2 * 6.1); y = np.zeros(len(t))
    for j, n in enumerate(note):
        for k, a in ((1, 1), (2, .42), (3, .40), (4, .22), (5, .22), (6, .10), (7, .13), (9, .08)):
            if hz(n) * k < 8500: y += a * np.sin(P2 * hz(n) * k * q + j * 1.3 + k)
    return y / (len(note) * 2.) * S.busta(len(t), .004, min(.03, d * .3)) * forte


def rullante(seme=0, forte=1.): t = S.tempo(.2); return (S.filtra(S.rumore(.2, 110 + seme), 1100, 9500, 1) * np.exp(-t * 27) * .95 + np.sin(P2 * np.cumsum(182 + 70 * np.exp(-t * 60)) / SR) * np.exp(-t * 30) * .6) * S.busta(len(t), .0006, .03) * forte
def bacchette(seme=0): t = S.tempo(.08); return (np.sin(P2 * 1480 * t) + .6 * np.sin(P2 * 2390 * t)) * np.exp(-t * 75) * S.busta(len(t), .0004, .02)


def rullo(d, da=.1, a=1., passo=.05):
    """Rullo di tamburo che cresce: colpi fitti di due mani mai uguali."""
    r = np.random.default_rng(61); o = np.zeros(int((d + .25) * SR))
    for i in range(int(d / passo)): x = rullante(i % 7, (da + (a - da) * (i * passo / d) ** 1.6) * r.uniform(.8, 1.1) * (1 if i % 2 else .86)); j = max(0, int((i * passo + r.normal(0, .0025)) * SR)); o[j:j + len(x)] += x
    return o


def timpano(n, forte=1.): t = S.tempo(1.1); f = hz(n); return (sum(a * np.sin(P2 * np.cumsum(f * m * (1 + .03 * np.exp(-t * 30))) / SR) * np.exp(-t * q) for m, a, q in ((1, 1, 4.2), (1.5, .55, 5.5), (1.99, .4, 7), (2.44, .25, 9), (3.4, .16, 14))) + S.filtra(S.rumore(1.1, 63), 200, 2600, 1) * np.exp(-t * 60) * .8) * S.busta(len(t), .0008, .2) * forte


def organo(note, d, att=.035, ril=.10):
    """Organo da chiesa: canne di sei misure, appena scordate fra loro."""
    t = S.tempo(d); o = np.zeros((len(t), 2)); r = np.random.default_rng(64)
    for n in note:
        for m, a in ((.5, .34), (1, 1), (2, .72), (3, .30), (4, .42), (6, .13), (8, .22)):
            f = hz(n) * m
            if f > 7500: continue
            for c in (0, 1): o[:, c] += a * np.sin(P2 * f * (1 + r.uniform(-.0011, .0011)) * t + r.uniform(0, 6)) + a * .16 * np.sin(P2 * f * 2.001 * t + r.uniform(0, 6))
    return o / (len(note) * 1.7) * S.busta(len(t), att, ril)[:, None]


def curva_note(L, D, scivola=.05):
    """Altezza e volume di una voce sola che lega le note. L = [(secondo, nota, durata)]"""
    n = int(D * SR); f = np.full(n, np.log2(hz(L[0][1]))); a = np.zeros(n)
    for s, q, d in L: i, j = int(s * SR), min(n, int((s + d) * SR)); f[i:] = np.log2(hz(q)); k = min(int(.045 * SR), (j - i) // 3); e = np.ones(j - i); e[:k] = np.linspace(.25, 1, k); e[-k:] = np.linspace(1, .25, k); a[i:j] = np.maximum(a[i:j], e)
    m = int(scivola * SR); h = np.hanning(m + 2)[1:-1]; h /= h.sum(); liscia = lambda x: np.convolve(np.pad(x, m, mode="edge"), h, "same")[m:-m]; return 2 ** liscia(f), liscia(a)


def fischio(L, D, seme=0):
    """Qualcuno fischia: quasi solo una nota pura, il vibrato arriva tardi, attorno c'e' il soffio."""
    f, a = curva_note(L, D, .06); t = S.tempo(D)[:len(f)]; v = np.zeros(len(t))
    for s, _q, d in L: v = np.where((t >= s) & (t < s + d), np.clip((t - s - .22) / .3, 0, 1), v)
    w = P2 * np.cumsum(f * (1 + .011 * v * np.sin(P2 * 5.4 * t))) / SR; s = S.filtra(S.rumore(D, 320 + seme)[:len(f)], 0, 160, 1); return (np.sin(w) + .10 * np.sin(2 * w) + s / np.abs(s).max() * np.sin(w + 1) * .55) * a


def trombone(L, D):
    """Trombone con la sordina: scivola da una nota all'altra e fa ua ua."""
    f, a = curva_note(L, D, .07); t = S.tempo(D)[:len(f)]; q = np.zeros(len(t))
    for s, _n, d in L: u = np.clip((t - s) / min(d, .3), 0, 1); q = np.where((t >= s) & (t < s + d), np.sin(np.pi * u ** .7), q)
    fc = 520 + 1500 * S.filtra(q, 0, 14, 1); f = f * (1 + .006 * np.sin(P2 * 5.2 * t) * np.clip((t - L[-1][0] - .15) / .3, 0, 1)); w = P2 * np.cumsum(f) / SR
    return sum(np.sin(k * w + k * .4) / k ** .55 / np.sqrt(1 + (k * f / fc) ** 5) for k in range(1, 22)) * a / 2.6


def theremin(n0, n1, d, vib=.022):
    """Il suono che trema delle storie di paura."""
    t = S.tempo(d); u = np.clip(t / d, 0, 1); f = hz(n0) * (hz(n1) / hz(n0)) ** (u * u * (3 - 2 * u)); w = P2 * np.cumsum(f * (1 + vib * np.sin(P2 * 6.3 * t) * np.clip(t / .25, .3, 1))) / SR; return (np.sin(w) + .22 * np.sin(2 * w) + .07 * np.sin(3 * w)) * S.busta(len(t), .14, .22)


def carillon(n, d=1.7, forte=1.): t = S.tempo(d); f = hz(n); return (np.sin(P2 * f * t) * np.exp(-t * 3.4) + .16 * np.sin(P2 * f * 2.003 * t) * np.exp(-t * 6) + .20 * np.sin(P2 * f * 6.27 * t) * np.exp(-t * 34) * (f * 6.27 < 15000) + S.filtra(S.rumore(d, 65), 3000, 9000, 1) * np.exp(-t * 500) * .3) * S.busta(len(t), .0008, .15) * forte


# ------------------------------------------------------------------ rumori di questo film
def ferro(i=0, forte=1.):
    """Un palo di ferro che si pianta: ogni palo ha la sua nota, l'ultimo e' il piu' grave."""
    t = S.tempo(1.5); f = 214 * (1, 1.07, .95, .82)[i]; y = sum(a * (np.sin(P2 * f * m * t + i) + .7 * np.sin(P2 * f * m * 1.004 * t)) * np.exp(-t * q) for m, a, q in ((1, .8, 5), (2.756, 1, 6.5), (5.404, .75, 9), (8.933, .45, 14), (13.34, .25, 22)))
    return (y * .42 + np.sin(P2 * np.cumsum(58 + 60 * np.exp(-t * 40)) / SR) * np.exp(-t * 16) * 1.1 + S.filtra(S.rumore(1.5, 66 + i), 1200, 9000, 1) * np.exp(-t * 90) * .9) * S.busta(len(t), .0005, .3) * forte


def clac():
    """L'ombrellone che si apre: scatto della molla e tela che si tende."""
    t = S.tempo(.45); u = t / .034; return (sum(a * np.sin(P2 * f * t) * np.exp(-t * q) for f, a, q in ((1180, .7, 60), (2070, .6, 75), (3310, .4, 95))) + S.filtra(S.rumore(.45, 70), 2200, 9000, 1) * np.exp(-t * 170) * 1.1 + S.filtra(S.rumore(.45, 71), 110, 1100, 1) * u * np.exp(1 - u) * 1.9 + np.sin(P2 * np.cumsum(150 + 26 * np.sin(P2 * 27 * t)) / SR) * np.exp(-t * 15) * .30) * S.busta(len(t), .0006, .08)


def scossa_ombra(): t = S.tempo(.22); return (np.sin(P2 * 640 * t) * np.exp(-t * 48) + .7 * np.sin(P2 * 985 * t) * np.exp(-t * 60) + np.sin(P2 * np.cumsum(90 + 60 * np.exp(-t * 50)) / SR) * np.exp(-t * 26) + S.filtra(S.rumore(.22, 72), 1500, 6000, 1) * np.exp(-t * 180) * .5) * S.busta(len(t), .0005, .04)


def risata(d=.95, giri=4):
    """Il mare che ride: ah ah ah fatto di schiuma, cioe' solo fruscio con dentro una vocale, e qualche bolla."""
    n = int(d * SR); t = S.tempo(d)[:n]; r = np.random.default_rng(73); x = r.uniform(-1, 1, n); voc = S.filtra(x, 520, 900, 2) * 2.2 + S.filtra(x, 1050, 1500, 2) * 1.5 + S.filtra(x, 3000, 8000, 1) * .35; p = (t * giri) % 1
    y = voc * np.minimum(1, p / .10) * np.exp(-p * 3.6) * (1 - .45 * t / d)
    for _ in range(22): a = r.uniform(0, d - .06); L = r.uniform(.015, .04); q = S.tempo(L); f0 = r.uniform(420, 1300); i = int(a * SR); y[i:i + len(q)] += np.sin(P2 * f0 * (1 + 5 * q) * q) * np.sin(np.pi * q / L) * r.uniform(.05, .22)
    return y * S.busta(n, .01, .12)


def risucchio(d=.5):
    """L'acqua che scappa tutta insieme: un sorso al contrario, che si chiude di colpo."""
    n = int(d * SR); u = np.linspace(0, 1, n); t = u * d; x = S.rumore(d, 74)[:n]; o = np.zeros(n)
    for i, f in enumerate(np.geomspace(320, 2600, 7)): o += S.filtra(x, f * .8, f * 1.25, 2) * np.exp(-((u - i / 6) * 3.2) ** 2)
    return (o * 2.2 * u ** .7 + np.sin(P2 * np.cumsum(240 + 700 * u ** 2) / SR) * np.sin(P2 * 21 * t) * .30 * u) * np.minimum(1, (1 - u) / .06) * np.minimum(1, u / .03)


def cicale(d, seme=0):
    """Mezzogiorno: tre cicale lontane, ognuna col suo raspo."""
    n = int(d * SR); t = S.tempo(d)[:n]; o = np.zeros((n, 2)); r = np.random.default_rng(75 + seme)
    for f, giro, lento, pan in ((5200, 88, .9, .2), (6100, 103, .63, .75), (4600, 71, .41, .5)): x = S.filtra(r.uniform(-1, 1, n), f * .86, f * 1.16, 2) * (.25 + .75 * np.clip(np.sin(P2 * giro * t), 0, 1)) * (.55 + .45 * np.sin(P2 * lento * t + f)); o[:, 0] += x * (1 - pan); o[:, 1] += x * pan
    return o * np.minimum(1, t / .3)[:, None] * np.minimum(1, (d - t) / .5)[:, None]


def passo(seme=0):
    """Un passo lento nella sabbia, tallone e punta, e lo sperone che tintinna: e' la Nonna, ma sembra lo sceriffo."""
    t = S.tempo(.55); r = np.random.default_rng(76 + seme); e = np.exp(-((t - .03) / .022) ** 2) + .75 * np.exp(-((t - .13) / .035) ** 2); y = S.filtra(S.rumore(.55, 77 + seme), 260, 3200, 1) * e * 1.5 + np.sin(P2 * 84 * t) * np.exp(-t * 26) * .8
    for i, a in enumerate((.05, .085, .125, .19)): q = t - a; f = r.uniform(3700, 5600); y += np.where(q > 0, (np.sin(P2 * f * q) + .6 * np.sin(P2 * f * 1.47 * q)) * np.exp(-np.maximum(q, 0) * 17), 0) * (.30, .22, .26, .14)[i]
    return y * S.busta(len(t), .001, .1)


def vento(d, seme=0):
    """Vento di notte: aria che fischia piano e cambia nota."""
    n = int(d * SR); t = S.tempo(d)[:n]; r = np.random.default_rng(78 + seme); o = np.zeros((n, 2)); B_ = np.geomspace(210, 1050, 9)
    for c in (0, 1):
        x = r.uniform(-1, 1, n); u = .5 + .36 * np.sin(P2 * .21 * t + c * .7) + .14 * np.sin(P2 * .53 * t + 1 + c)
        for i, f in enumerate(B_): o[:, c] += S.filtra(x, f * .93, f * 1.08, 3) * np.exp(-((u - i / 8) * 5.5) ** 2) * (1.5 - .06 * i)
        o[:, c] += S.filtra(x, 90, 420, 1) * .22
    return o * (.72 + .28 * np.sin(P2 * .33 * t))[:, None]


def tuono(d=2.6):
    """Lo schianto, poi il brontolio che rotola via."""
    n = int(d * SR); t = S.tempo(d)[:n]; r = np.random.default_rng(79); x = r.uniform(-1, 1, n); e = sum(np.where(t >= a, np.exp(-(t - a) * q), 0) * g for a, q, g in ((0, 34, 1), (.035, 26, .8), (.085, 18, .7), (.16, 11, .5))); rot = np.interp(t, np.linspace(0, d, 26), r.uniform(.35, 1, 26))
    return (S.filtra(x, 380, 7500, 1) * e * 1.1 + S.filtra(r.uniform(-1, 1, n), 34, 150, 1) * np.exp(-t * 1.5) * rot * 4.2 * np.minimum(1, t / .03) + S.filtra(r.uniform(-1, 1, n), 130, 520, 1) * np.exp(-t * 2.4) * rot * 1.1) * S.busta(n, .001, .6)


def pioggia(d, seme=0):
    n = int(d * SR); r = np.random.default_rng(80 + seme); o = np.stack([S.filtra(r.uniform(-1, 1, n), 700, 7500, 1) for _ in (0, 1)], 1) * .55
    for _ in range(int(70 * d)): L = r.uniform(.006, .02); q = S.tempo(L); i = int(r.uniform(0, d - .03) * SR); x = np.sin(P2 * r.uniform(1400, 4200) * q) * np.exp(-q * 260) * r.uniform(.1, .5); c = r.integers(0, 2); o[i:i + len(q), c] += x
    return o


def piccione(d=.5): t = S.tempo(d); u = t / d; f = 385 + 60 * np.sin(np.pi * u) - 40 * u; w = P2 * np.cumsum(f) / SR; return (np.sin(w) + .16 * np.sin(2 * w)) * (.55 + .45 * np.sin(P2 * 27 * t)) * np.sin(np.pi * np.clip(u, 0, 1)) ** .6 * (1 - .75 * np.exp(-((u - .34) / .05) ** 2))
def cuore(): t = S.tempo(.55); g = lambda a, k: np.where(t >= a, sum(c * np.sin(P2 * m * (62 * (t - a) + .32 * (1 - np.exp(-np.maximum(t - a, 0) * 40)))) * np.exp(-np.maximum(t - a, 0) * q) for m, c, q in ((1, 1, 16), (2, .9, 19), (3, .9, 22), (5, .55, 28), (7, .28, 36))), 0) * k; y = g(0, 1.) + g(.17, .72); return np.tanh(1.5 * y) * S.busta(len(t), .003, .1)      # le note alte servono a sentirlo anche dal telefono


def morso():
    """Il morso: la buccia che cede, la polpa, il succo."""
    r = np.random.default_rng(81); d = .55; t = S.tempo(d); y = np.zeros(len(t))
    for a, g in ((0, 1.), (.018, .55), (.041, .8), (.062, .4), (.088, .6), (.118, .35), (.142, .28)): i = int(a * SR); m = len(t) - i; q = t[:m]; y[i:] += S.filtra(r.uniform(-1, 1, m), 900, 6500, 1) * np.exp(-q * 210) * g * 1.3 + S.filtra(r.uniform(-1, 1, m), 250, 900, 1) * np.exp(-q * 70) * g
    u = np.clip((t - .13) / .3, 0, 1); s = S.filtra(S.rumore(d, 82), 500, 2600, 1) * np.sin(np.pi * u) ** 1.4 * (.6 + .4 * np.sin(P2 * 24 * t)) * .8 + np.sin(P2 * np.cumsum(520 + 900 * u) / SR) * np.sin(np.pi * u) ** 2 * .22 * (.5 + .5 * np.sin(P2 * 31 * t)); return (y + s) * S.busta(len(t), .0008, .08)


def mastica(seme=0): t = S.tempo(.2); x = S.rumore(.2, 83 + seme); return (S.filtra(x, 260, 1300, 1) * np.exp(-((t - .045) / .026) ** 2) * 1.3 + S.filtra(x, 900, 3200, 1) * np.exp(-((t - .10) / .02) ** 2) * .55) * S.busta(len(t), .004, .05)


def gulp(): t = S.tempo(.2); u = t / .2; return np.sin(P2 * np.cumsum(330 - 190 * u ** .6 + 60 * np.exp(-((u - .75) / .12) ** 2)) / SR) * np.sin(np.pi * u) ** .8 * (1 + .5 * np.sin(P2 * 46 * t))


def gabbiano(d=.55):
    """Un gabbiano lontano che commenta il silenzio."""
    t = S.tempo(d); u = t / d; f = 980 + 620 * np.exp(-((u - .28) / .16) ** 2) - 260 * u; w = P2 * np.cumsum(f * (1 + .02 * np.sin(P2 * 19 * t))) / SR; return (np.sin(w) + .5 * np.sin(2 * w) + .3 * np.sin(3 * w) + .15 * np.sin(4 * w)) * np.sin(np.pi * u) ** .7 * .6


def gallo():
    """Chicchirichi' di fretta, dentro il nastro che corre."""
    d = .62; t = S.tempo(d); K = [(0, .0), (.02, 1), (.07, .9), (.085, .05), (.10, 1), (.15, .9), (.165, .1), (.18, 1), (.235, .9), (.25, .1), (.27, 1), (.45, .95), (.62, 0)]; a = np.interp(t, *zip(*K)); f = np.interp(t, [0, .08, .10, .16, .18, .25, .27, .36, .62], [760, 820, 930, 960, 1040, 1010, 1130, 1210, 760]); w = P2 * np.cumsum(f * (1 + .012 * np.sin(P2 * 31 * t))) / SR
    return sum(np.sin(k * w) * c for k, c in ((1, .7), (2, 1), (3, .55), (4, .3), (5, .15))) * a / 2.2


# ------------------------------------------------------------------ il disco e il nastro
def leggi_a(x, pos):
    """Legge il suono nei punti pos (secondi, giro continuo): se si corre toglie prima gli acuti, come una testina vera."""
    n = len(x); i = (pos * SR) % n; v = np.abs(np.gradient(np.unwrap(pos * P2 / (n / SR)) * (n / SR) / P2) * SR); o = np.zeros((len(pos), 2)); L = (1, 2, 4, 8, 16); j = np.clip(np.ceil(np.log2(np.maximum(v, 1e-6))).astype(int), 0, 4)
    for k, z in enumerate(L):
        m = j == k
        if m.any(): y = x if z == 1 else S.filtra(x, 0, SR / 2 / z * .85, 4); a = i[m].astype(int); q = (i[m] - a)[:, None]; o[m] = y[a % n] * (1 - q) + y[(a + 1) % n] * q
    return o


def graffio(x, t0, d=.30, forte=1.):
    """La mano tira indietro il disco: dal secondo t0 il suono torna su se stesso due volte e si ferma. Il volume segue la velocita', come una puntina."""
    k = int(d * SR); u = np.linspace(0, 1, k); p = np.interp(u, [0, .10, .42, .50, .74, .84, 1], [0, .018, -.21, -.215, -.06, -.055, -.10]); h = np.hanning(int(.02 * SR)); h /= h.sum(); p = np.convolve(np.pad(p, len(h), mode="edge"), h, "same")[len(h):-len(h)]
    v = np.abs(np.gradient(p) * SR); y = leggi_a(x, t0 + p) * np.minimum(1.25, v)[:, None] + S.filtra(S.rumore(d, 84)[:k], 900, 7000, 1)[:, None] * np.minimum(1, v / 3)[:, None] * .10; return y * S.busta(k, .004, .02)[:, None] * forte


# ------------------------------------------------------------------ partitura
def twist(m, bt, t0, battiti, accordi, tema, forte=1., banda=False):
    """accordi: un nome per battito (A, D, E); tema: due ottavi per battito. Basso che cammina, rullante doppio sul due, chitarra e organetto insieme."""
    AC = {"A": ("A2 C#3 E3 F#3".split(), "A3 C#4 E4"), "D": ("D3 F#3 A3 B3".split(), "A3 D4 F#4"), "E": ("E3 G#3 B3 D4".split(), "G#3 B3 D4")}
    for i in range(battiti):
        t = t0 + i * B; b, acc = AC[accordi[i]]; k = i % 4; acc = acc.split(); g = forte
        m.metti(S.basso(hz(b[k]), .23, .7), t, .60 * g); m.metti(S.basso(hz(b[k]), .20, .5), t + E8, .42 * g)
        m.metti(farfisa(acc, .10), t + E8, .42 * g, -.35); m.metti(sum(twang(n, .16) for n in acc) / 3, t + E8, .55 * g, -.45)
        for q in (0, 1):
            n = tema[2 * i + q] if 2 * i + q < len(tema) else None
            if n:
                L = E8 * (2 if q == 0 and 2 * i + 1 < len(tema) and tema[2 * i + 1] is None else 1); m.metti(twang(n, L + .25), t + q * E8, .80 * g, .12); m.metti(farfisa([n], L * .86), t + q * E8, .30 * g, .30)
                if banda: m.metti(ottoni([n[:-1] + str(int(n[-1]) - 1)], L * .9), t + q * E8, .30 * g, -.15); m.metti(farfisa([n[:-1] + str(int(n[-1]) + 1)], L * .7), t + q * E8, .10 * g, .5)
        if k in (0, 2): bt.metti(S.cassa(1.05), t, .72 * g)
        if k == 2: bt.metti(S.cassa(.8), t + E8, .40 * g)
        if k in (1, 3): bt.metti(rullante(i), t, .52 * g, .05); bt.metti(S.battimani(i), t, .40 * g, -.1)
        if k == 1: bt.metti(rullante(i + 3), t + E8, .40 * g, .05)
        for q in range(4): bt.metti(S.tamburello(i * 4 + q), t + q * E8 / 2, (.26, .09, .20, .11)[q] * g, .4)
        for q in (0, 1): bt.metti(S.piatto(i * 2 + q, .06), t + q * E8, (.16, .22)[q] * g, -.3)


def piste(f):
    D = f["durata"]; W = f["_voce"]["battute"]; N = lambda: S.Nastro(D); festa, bfesta, piz, pad, hit, bat, amb, fx, mare = (N() for _ in range(9))
    dico = lambda n, w: next(p["da"] for p in W[n]["parole"] if p["p"].lower().strip(".,!?").startswith(w)); due, TAC = dico("05", "two"), [i * E8 for i in range(4)]
    # 0 - 3,5  il twist; sull'"EAT?" la mano sul disco
    G1, H1 = N(), N(); twist(G1, H1, 0, 8, "AAAADDEE", F6 + ("A5", None, "F#5", "D5", "E5", "G#5", "A5", None)); G1.metti(S.onda_piatto(1.6), 0, .34)
    disco = (G1.b + G1.sala(.9, 31, 4200) * .20) + (H1.b + H1.sala(.6, 32, 5000) * .10); fermo = dentro(D, [(0, 3.5)], .002, .002)[:, None]; festa.b += disco * fermo; festa.metti(graffio(disco, 3.5, .34, 1.75), 3.5); fx.metti(gabbiano(.6), 4.02, .30, -.55)
    # 6 - 10  frustata, ombrellone, il tema pizzicato
    fx.metti(S.soffio(.42, 500, 4500, 41), 5.90, .75); fx.metti(clac(), 6.25, 1.05, -.1); piz.metti(S.basso(hz("E2"), .3, .2), 6.27, .35)
    for t, n in ((6.5, "A3"), (7.0, "F3"), (7.25, "E3"), (7.5, "C3"), (8.0, "E3"), (8.25, "F3"), (8.5, "F#3"), (9.0, "G3"), (9.25, "F#3"), (9.5, "F3"), (9.75, "E3")): piz.metti(pizz(n, .55), t, .92, -.12); piz.metti(S.basso(hz(n) / 2, .16, .3), t, .30)
    for t, n in ((6.75, "E5"), (7.75, "A4"), (8.75, "D#5"), (9.5, "B4"), (9.625, "C5"), (9.75, "G#4")): piz.metti(pizz(n, .35), t, .34, .4)
    for t in (7.0, 8.0, 9.0): bat.metti(schiocco(int(t)), t, .34, .35)
    piz.metti(pizz("E2", .7), 10.0, .95); piz.metti(S.basso(hz("E2"), .4, .3), 10.0, .40); fx.metti(S.soffio(.45, 900, 300, 42), 9.72, .5)
    # 10,5  i quattro pali
    for i in range(4): hit.metti(ferro(i), due + TAC[i], (.80, .84, .90, 1.10)[i], (-.5, -.17, .17, .5)[i]); fx.metti(S.soffio(.16, 2500, 700, 43 + i), due + TAC[i] - .12, .35)
    # 14,84  organo: a-men. Lo scatto sul viso di 13,75 e' solo aria
    fx.metti(S.soffio(.22, 700, 2600, 47), 13.66, .45); na = dico("06", "nonna"); fx.metti(S.soffio(.5, 260, 2400, 48), 14.38, .5)
    pad.metti(organo("D2 D3 A3 D4 F#4 A4".split(), 15.5 - na + .02, .05, .05), na, 1.0); pad.metti(organo("A2 E3 A3 C#4 E4 A4".split(), .62, .03, .16), 15.5, 1.05); hit.metti(S.campanella(hz("A4"), 1.8, 1.6), 15.5, .16, .3); fx.metti(clac() * .6, na - .04, .7, .1)
    # 16 - 18,5  l'orologio solare
    for i in range(10): fx.metti(tictac(i % 2 == 0), 16 + i * E8, 1.0 if i % 2 == 0 else .62, .45)
    for i, n in enumerate(("D5", "E5", "F#5", "A5")): t = 16.5 + i * B; hit.metti(scossa_ombra(), t, .55, -.2); fx.metti(plop(n), t + .30, 1.0, (-.4, -.3, -.15, 0)[i]); fx.metti(S.soffio(.2, 500, 1800, 51 + i), t + .07, .30)
    piz.metti(pizz("A2", .6), 16.0, .70); piz.metti(pizz("E2", .7), 17.0, .75); piz.metti(pizz("A2", .6), 18.0, .70)
    # 18,5 - 22,5  solo mare; l'acqua si avvicina, poi ride
    fx.metti(onda_vicina(1.5), dico("08", "right") - .35, 1.9); rid = dico("08", "laughing"); fx.metti(plop("A3") + 0, rid - .69, 1.1, 0); fx.metti(risata(.98), rid, 4.4)
    # 22,5 - 25  in punta di piedi, un gradino alla volta
    for i, n in enumerate(("E3", "F#3", "G#3", "A3", "B3")): piz.metti(pizz(n, .4), 22.5 + i * B, .85, -.15); piz.metti(pizz(n[:-1] + str(int(n[-1]) + 1), .3), 22.75 + i * B, .40, .25)
    fx.metti(S.soffio(.20, 1200, 3800, 55), W["10"]["parole"][0]["da"] - .12, .5, -.4); fx.metti(risucchio(.52), W["10"]["parole"][0]["da"] - .01, 1.5); fx.metti(S.soffio(.34, 500, 3000, 56), dico("10", "are") - .16, .5)
    # 27 - 31,5  mezzogiorno di fuoco
    pad.metti(fischio([(0, "A5", .36), (.375, "F5", .11), (.5, "E5", .95), (1.5, "C5", .22), (1.75, "E5", .22), (2.0, "A4", 1.15)], 3.4), 27.0, .62, .1); amb.metti(cicale(4.5), 27.0, 1.0)
    for t, n, d in ((27.0, "A2", 1.3), (28.5, "E2", 1.1), (30.25, "A2", 1.2)): piz.metti(twang(n, d), t, .85, -.3)
    piz.metti(twang("C3", .9), 30.75, .6, -.3); piz.metti(twang("B2", .9), 31.0, .6, -.3)
    for i, t in enumerate((30.5, 31.0, 31.4)): fx.metti(passo(i), t, (.8, 1.0, 1.15)[i], (.3, .15, 0)[i])
    # 31,7 - 36,5  la notte finta: clic, vento, il suono che trema. Poi silenzio vero
    c0 = W["12"]["da"] - .12; fx.metti(scatto(3), c0, 3.0, -.2); amb.metti(vento(3.0) * np.minimum(1, S.tempo(3.0) / .4)[:, None] * np.minimum(1, (3.0 - S.tempo(3.0)) / .5)[:, None], c0, 2.0); pad.metti(theremin("E5", "D#5", 1.7), 32.0, .34, .2); pad.metti(theremin("A4", "G#4", 1.1), 33.35, .30, -.2); hit.metti(S.colpo(1.4), 33.0, .5)
    # 36,94 - 38,56  Milano: tuono, pioggia, il tema in minore
    mi = dico("14", "milan") - .06; q = 38.56 - mi; hit.metti(tuono(2.2), mi, 1.4); amb.metti(pioggia(q + .02) * S.busta(int((q + .02) * SR), .02, .03)[:, None], mi, .95)
    for t, n, d in ((37.25, "A4", .5), (37.75, "F4", .25), (38.0, "E4", .25), (38.25, "C4", .30)): pad.metti(fisa([n], d * .96), t, .62, .1)
    for t, a, d in ((37.25, "A2 E3 A3 C4", .72), (38.0, "D3 F3 A3", .54)): pad.metti(fisa(a.split(), d), t, .55, -.1)
    fx.metti(piccione(.46), 37.98, .60, .15)
    # 38,56  la faccia di Fiamma; 39,22 torna il sole
    hit.metti(orchestra(.75), mi + 1.62, 1.65); fx.metti(scatto(4), 39.22, 1.6, -.2)
    # 39,5 - 44  il tempo stringe
    for i in range(int((41.5 - 39.5) / E8)): fx.metti(tictac(i % 2 == 0), 39.5 + i * E8, 1.05 + .04 * i, .3)
    for i in range(int((44 - 41.5) / (E8 / 2))): fx.metti(tictac(i % 2 == 0), 41.5 + i * E8 / 2, 1.0 + .03 * i, (.3, -.3)[i % 2])
    bat.metti(rullo(3.45, .04, .62), 40.5, .60); tre = [dico("15", w) for w in ("three", "two", "one")]
    for i, (t, n) in enumerate(zip((41.5, 42.5, 43.5), ("A2", "B2", "D3"))): hit.metti(timpano(n), t, (.85, .95, 1.1)[i]); hit.metti(ottoni([n, n[:-1] + str(int(n[-1]) + 1)], .28), t, (.24, .32, .42)[i]); fx.metti(S.soffio(.2, 600, 3000, 57 + i), t - .13, .4)
    # 44,5 - 49  libera: rullata, twist con la banda; al rallentatore il nastro si allunga e resta il cuore
    G2, H2 = N(), N(); twist(G2, H2, 45.0, 6, "AAAADD", F6 + ("A5", None, "F#5", "D5"), 1.12, True); G2.metti(S.onda_piatto(2.2), 45.0, .55); G2.metti(ottoni("A3 C#4 E4 A4".split(), .5), 45.0, .55); G2.metti(S.onda_piatto(1.4), 47.0, .3)
    for i, n in enumerate(("E4", "G#4", "B4", "D5")): G2.metti(twang(n, .3), 44.5 + i * E8 / 2, .55 + .08 * i, .1); H2.metti(rullante(20 + i), 44.5 + i * E8 / 2, .30 + .09 * i); H2.metti(S.tamburello(300 + i), 44.5 + i * E8 / 2, .2, .4)
    banda = (G2.b + G2.sala(1.0, 33, 4400) * .20) + (H2.b + H2.sala(.7, 34, 5000) * .12); u = np.arange(int(1.5 * SR)) / SR; vel = .30 + .70 * np.exp(-u * 4.2); lento = leggi_a(banda, 47.5 + np.cumsum(vel) / SR) * (1 - .55 * u / 1.5)[:, None]
    festa.b += banda * dentro(D, [(44.4, 47.5)], .002, .002)[:, None]; festa.metti(lento, 47.5); [hit.metti(cuore(), t, g) for t, g in ((47.75, 1.0), (48.25, 1.1), (48.75, 1.0))]; fx.metti(S.soffio(.35, 700, 3800, 61), 46.12, .5)
    for i, t in enumerate((46.42, 46.72, 47.02, 47.30)): fx.metti(S.soffio(.18, 900, 3600, 62 + i), t, .45)
    festa.metti(graffio(banda, 46.6, .26, 1.0), 49.0)
    # 49,5 - 54,5  la pesca: brillio sul sorriso, carillon col tema del twist, il morso
    fx.metti(S.soffio(.3, 600, 3200, 66), 50.02, .4); hit.metti(S.luccichio("A5 C#6 E6 A6".split(), .07, .6), 50.20, .22, -.2); C1 = N()
    for t, n in ((50.5, "A5"), (51.5, "F#5"), (52.0, "E5"), (52.5, "C#5"), (53.5, "E5"), (53.75, "F#5"), (54.0, "A5"), (54.5, "F#5"), (54.75, "E5"), (55.0, "C#5")): C1.metti(carillon(n), t, .60, .1)
    for t, n in zip(np.arange(50.5, 55.3, .25), "A4 E5 C#5 E5 A4 E5 C#5 E5 A4 D5 - - F#4 D5 A4 D5 E4 D5 B4 E5".split()):
        if n != "-": C1.metti(carillon(n, 1.2), t, .24, -.25)
    pad.b += scarica(C1.b + C1.sala(1.3, 35, 6000) * .25, 54.5, .95); fx.metti(morso(), 53.03, 2.5); [fx.metti(mastica(i), 53.40 + i / 3, 1.25 - .15 * i, -.1) for i in range(3)]; fx.metti(gulp(), 55.82, .42, -.1)
    # 55,6  il trombone; 57 lo stesso ferro della scena 2
    hit.metti(trombone([(0, "E4", .24), (.25, "D#4", .24), (.5, "D4", .22), (.75, "C#4", .50)], 1.35), 55.5, .85, -.1); piz.metti(S.basso(hz("A2"), .3, .3), 56.25, .5)
    n20 = dico("20", "two"); [hit.metti(ferro(i), n20 + TAC[i], (.62, .66, .72, 1.05)[i], (-.5, -.17, .17, .5)[i]) for i in range(4)]; fx.metti(S.soffio(.25, 600, 2600, 67), 56.65, .4)
    # 58 - 60  il nastro corre fino a domattina: parte, vola, rallenta e cade giusto sul primo accordo
    u = np.arange(int(2 * SR)) / SR; vel = 1 + 8.5 * np.sin(np.pi * np.clip(u / 2, 0, 1)) ** 1.5; p = np.cumsum(vel) / SR; giro = N(); giro.b[:] = 0; k = int(4 * SR); due_b = np.tile(disco[:k] * dentro(D, [(0, 3.98)], .001, .02)[:k, None], (D // 4, 1)); vola = leggi_a(due_b, p - p[-1])
    fx.metti(vola * (np.minimum(1, u / .08) * (.85 - .35 * np.sin(np.pi * u / 2)))[:, None], 58.0, 1.0); fx.metti(grilli(.75) * np.sin(np.pi * np.linspace(0, 1, int(.75 * SR)))[:, None], 58.68, 1.0); fx.metti(gallo(), 59.30, .75, .25)
    for i in range(28): fx.metti(tictac(i % 2 == 0), 58.05 + 1.85 * (i / 28) ** .9, .20, (.4, -.4)[i % 2])
    # il mare: sempre sotto; davanti quando la musica tace, zitto nel silenzio di Carla e a Milano
    vol = np.interp(np.arange(int(D * SR)) / SR, *zip(*[(0, .35), (3.45, .35), (3.7, 1.), (5.9, 1.), (6.3, .5), (11.8, .5), (12.2, 1.), (14.5, .9), (14.9, .3), (15.9, .3), (16.2, .45), (18.4, .45), (18.6, 1.25), (22.4, 1.25), (22.6, .5), (25.0, .5), (25.1, .25), (26.5, .25), (27.0, .4), (31.5, .4), (31.8, .18), (34.3, .10), (34.6, 0.), (39.1, 0.), (39.4, .34), (43.9, .3), (44.1, .15), (44.5, .15), (45.0, .35), (47.4, .35), (47.8, .7), (48.9, .7), (49.1, .9), (50.4, .9), (50.8, .45), (54.4, .45), (54.8, .8), (57.9, .7), (58.2, .3), (59.8, .3), (60, .35)])); mare.b += S.onde(D) * vol[:, None]
    return dict(festa=festa, bfesta=bfesta, piz=piz, pad=pad, hit=hit, bat=bat, amb=amb, fx=fx, mare=mare)


def onda_vicina(d=1.5):
    """L'acqua che si avvicina da sola: un'onda che cresce e si ferma a un passo."""
    n = int(d * SR); u = np.linspace(0, 1, n); r = np.random.default_rng(85); x = r.uniform(-1, 1, (n, 2)); e = np.where(u < .5, (u / .5) ** 2, np.exp(-(u - .5) * 5)); return (S.filtra(x, 140, 900, 1) * e[:, None] + S.filtra(x, 900, 6000, 1) * (e ** 2.2)[:, None] * .8) * np.minimum(1, (1 - u) / .15)[:, None]


def scarica(x, t0, d):
    """Il carillon finisce la carica: dal secondo t0 rallenta, si scorda e si ferma."""
    i0, k = int(t0 * SR), int(d * SR); u = np.arange(k) / k; y = x.copy(); y[i0:] = 0; y[i0:i0 + k] = leggi_a(x, t0 + d * (u - .5 * u * u)) * (1 - u[:, None] ** 4); return y


# ------------------------------------------------------------------ banco
def recitata(f): return S.recitata(f, "two_hours", json.load(open(os.path.join(QUI, "regie", "two_hours_copione.json"), encoding="utf8"))["presa"])


FORTE = [(3.46, 3.86), (10.46, 11.9), (14.80, 15.3), (36.92, 37.3), (41.46, 41.7), (42.46, 42.7), (43.46, 43.7), (44.95, 45.35), (56.96, 57.95)]      # colpi che fanno parte della battuta: li' la musica scende di meno


def banco(f):
    """Le piste gia' pesate: voce, musica, effetti, mare. Musica 9 dB sotto la voce (17 quando si parla), effetti sotto la musica."""
    D = f["durata"]; p = piste(f); asc, stz, tratti = recitata(f); parla = dentro(D, tratti, .09, .22); a = dentro(D, tratti, .001, .001) > .5
    mus = p["festa"].b + p["bfesta"].b + p["piz"].b + p["pad"].b + p["hit"].b + p["bat"].b; mus = mus + p["hit"].sala(1.6, 4) * .22 + p["pad"].sala(2.6, 5) * .30 + p["piz"].sala(.8, 6) * .12 + p["pad"].eco(.375, .32, 3) * .15
    x = p["fx"].b + p["fx"].sala(1.1, 7) * .14; q = p["amb"].b; m = p["mare"].b; aria = S.filtra(np.random.default_rng(9).normal(0, 1, asc.shape), 120, 1400, 1)      # l'aria: il silenzio non e' mai zero
    zitto = dentro(D, [(34.75, 36.4), (44.08, 44.44)], .25, .03); mus *= (1 - zitto)[:, None]
    voce = asc + stz; lv = rms(asc, a); aria *= 10 ** ((lv - 52 - rms(aria)) / 20); suona = np.abs(S.filtra(mus, 180, 9000, 1)).max(1); w = int(.1 * SR); att = np.convolve(suona, np.ones(w) / w, "same") > .02
    gm = 10 ** ((lv - 9 - rms(mus, att)) / 20); ge = gm * .85; gq = 10 ** ((lv - 21 - rms(m, np.abs(m).max(1) > .01)) / 20)
    forte = dentro(D, FORTE, .01, .12); giu = 10 ** (-(8 - 4.5 * forte) * parla / 20)[:, None]; giuE = 10 ** (-(9 - 5 * forte) * parla / 20)[:, None]
    return dict(voce=voce, musica=mus * gm * giu, effetti=(x * ge) * giuE + q * gm * giu + aria, mare=m * gq * 10 ** (-3 * parla / 20)[:, None]), a, lv


def suona(f):
    P, a, lv = banco(f); q = {k: rms(v, a) for k, v in P.items()}; print("mentre si parla: " + ", ".join(f"{k} {v - lv:+.1f} dB" for k, v in q.items())); return sum(P.values())
