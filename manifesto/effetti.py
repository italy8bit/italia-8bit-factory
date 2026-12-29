"""Effetti, ambienti e colpi musicali per nome, tutti in codice.
  python3 -m manifesto.effetti                elenco
  python3 -m manifesto.effetti <nome> [esci.wav]
EFFETTI = rumori di un momento; COLPI = punteggiatura musicale (sta con la musica); AMBIENTI = il sottofondo di un luogo, lungo quanto serve; DEI_LUOGHI = che ambiente mette da solo ogni luogo pronto."""
from __future__ import annotations
import sys
import numpy as np
from . import strumenti as Z, suono as S
from .regie import italian_goodbye_musica as _g, piazza_musica as _p, two_hours_musica as _t
from .suono import SR, busta, filtra, rumore, tempo
P2 = 2 * np.pi; EFFETTI, COLPI, AMBIENTI = {}, {}, {}


def _e(dove, nome, per, g=1.):
    def r(f): dove[nome] = (f, g, per); return f
    return r
def somma(d, pezzi):
    """[(secondo, suono, volume)] -> un suono solo lungo d."""
    o = np.zeros(int(d * SR))
    for t, x, g in pezzi: i = int(t * SR); m = min(len(x), len(o) - i); o[i:i + m] += x[:m] * g if m > 0 else 0
    return o
def modi(d, f, P, n=0., q0=60, fa=200, fz=3000, seme=0):
    """Un oggetto colpito: le sue note (rapporto, volume, smorzamento) e il rumore del colpo."""
    t = tempo(d); return (sum(a * np.sin(P2 * f * k * t + k) * np.exp(-t * q) for k, a, q in P) + filtra(rumore(d, 610 + seme), fa, fz, 1) * np.exp(-t * q0) * n) * busta(len(t), .0007, min(.08, d * .3))


# ------------------------------------------------------------------ rumori
@_e(EFFETTI, "riavvolge", "il viaggio nel tempo: il nastro si riavvolge, il ticchettio corre e tutto si ferma di colpo; dura = secondi fino all'arrivo", 1.)
def riavvolge(dura=1.5):
    d = dura + .35; t = tempo(d); u = np.clip(t / dura, 0, 1); via = np.where(t < dura, 1., np.exp(-(t - dura) * 22)); r = rumore(d, 77)
    aria = (filtra(r, 250, 1100, 1) * (1 - u) * 1.3 + filtra(r, 1200, 6500, 1) * u ** 1.6 * .8) * (.25 + .75 * u ** 1.3) * (1 + .35 * np.sin(P2 * np.cumsum(7 + 16 * u) / SR))
    f = 1250 * (110 / 1250) ** (u ** .8) * (1 + .05 * np.sin(P2 * np.cumsum(9 + 12 * u) / SR)); nastro = (np.sin(P2 * np.cumsum(f) / SR) + .4 * np.sin(P2 * 1.5 * np.cumsum(f) / SR)) * .17 * np.sin(np.pi * np.clip(u, .02, .98)) ** .6; o = (aria * .8 + nastro) * via * busta(len(t), .05, .05)
    q, k, tic = 0., .17, []
    while q < dura - .03: tic.append((q, modi(.05, 2500 if len(tic) % 2 else 1900, ((1, 1, 95), (2.7, .4, 130)), .8, 160, 1500, 8000, len(tic) % 7), .55)); q += k; k = max(.036, k * .86)
    return o + somma(d, tic)
SUOLI = dict(legno=(130, .9, 90, 1400, 45), pietra=(210, .5, 500, 5200, 80), marmo=(260, .6, 900, 7000, 70), erba=(90, .25, 300, 2600, 34), sabbia=(85, .35, 260, 3200, 26), piastrelle=(240, .5, 700, 6000, 85))
@_e(EFFETTI, "passo", "un passo; suolo = legno pietra marmo erba sabbia piastrelle", .8)
def passo(suolo="pietra", seme=0):
    f, a, lo, hi, q = SUOLI.get(suolo, SUOLI["pietra"]); r = np.random.default_rng(620 + seme); t = tempo(.3); y = np.zeros(len(t)); f *= r.uniform(.93, 1.08)
    for t0, g in ((0, 1), (.075 + r.uniform(-.01, .01), .55)): u = np.maximum(t - t0, 0); y += np.where(t >= t0, np.sin(P2 * f * u) * np.exp(-u * 60) * a, 0) * g; y += filtra(np.where(t >= t0, rumore(.3, 621 + seme), 0) * np.exp(-u * q), lo, hi, 1) * g * 1.4
    return y * busta(len(t), .001, .05)
@_e(EFFETTI, "porta_apre", "cigolio e maniglia")
def porta_apre():
    d = 1.1; t = tempo(d); u = t / d; f = 210 + 160 * np.sin(np.pi * u) ** 2 + 30 * np.sin(P2 * 3.1 * t); g = np.exp(-((np.cumsum(f) / SR) % 1) * 5); y = filtra(g - .3, 400, 3800, 2) * np.sin(np.pi * u) ** .8 * (.6 + .4 * np.sin(P2 * 7 * t)) * .7; return somma(d, [(0, S.scatto(3), .8), (.08, y, 1.)])
_e(EFFETTI, "porta_sbatte", "la porta sbattuta")(lambda: _g.sbatte())
_e(EFFETTI, "porta_chiude", "la porta chiusa piano", .5)(lambda: _g.sbatte(.7, .5))
@_e(EFFETTI, "bussa", "tre colpi alla porta")
def bussa(n=3): return somma(.2 * n + .3, [(i * .19, modi(.22, 165, ((1, 1, 32), (2.3, .5, 45), (3.9, .25, 60)), 1.2, 70, 150, 1800, i), 1. - .1 * (i == 1)) for i in range(n)])
_e(EFFETTI, "chiavi", "un mazzo di chiavi", .7)(lambda: _g.mazzo_chiavi()); _e(EFFETTI, "persiana", "una persiana che si apre")(lambda: _g.persiana()); _e(EFFETTI, "interruttore", "clic della luce", .9)(lambda: S.scatto(3))
@_e(EFFETTI, "campanello", "din don")
def campanello(): return somma(1.6, [(0, S.campanella(659, 1.2, 2), .6), (.38, S.campanella(523, 1.2, 2), .6)])
@_e(EFFETTI, "telefono", "telefono di casa, vecchio stile")
def telefono(): t = tempo(1.4); r = (np.sin(P2 * 1020 * t) + np.sin(P2 * 1290 * t) + .4 * np.sin(P2 * 2700 * t)) * (np.sin(P2 * 22 * t) > 0) * .3; return r * ((t < .55) | ((t > .75) & (t < 1.3))) * busta(len(t), .002, .1)
@_e(EFFETTI, "campana", "un rintocco di campanile", .9)
def campana(): return _p.campana(330., 3.4)
_e(EFFETTI, "tuono", "lo schianto e il brontolio", 1.2)(lambda: _t.tuono()); _e(EFFETTI, "soffio", "passaggio veloce di camera", .7)(lambda: S.soffio(.4, 600, 3400)); _e(EFFETTI, "moneta", "moneta sul bancone", .8)(lambda: S.moneta())
_e(EFFETTI, "tazzina", "tazzina sul piattino", .7)(lambda: S.ceramica()); _e(EFFETTI, "caffe", "il caffe' che scende")(lambda: S.caffe_che_scende()); _e(EFFETTI, "sorso", "un sorso", .8)(lambda: S.sorso()); _e(EFFETTI, "morso", "un morso croccante")(lambda: _t.morso()); _e(EFFETTI, "gulp", "deglutisce", .6)(lambda: _t.gulp())
@_e(EFFETTI, "cincin", "due bicchieri", .6)
def cincin(): return modi(1.2, 1980, ((1, 1, 5), (1.51, .6, 6), (2.76, .5, 9), (4.1, .25, 14)), .3, 200, 2000, 9000)
@_e(EFFETTI, "piatto_rotto", "stoviglie a terra")
def piatto_rotto(): r = np.random.default_rng(63); return somma(1.1, [(0, modi(.3, 900, ((1, .6, 40), (2.3, .5, 55)), 2., 40, 800, 9000), 1.)] + [(r.uniform(.02, .7) ** 1.4, modi(.18, r.uniform(1600, 5200), ((1, 1, 40), (1.6, .6, 55)), .4, 150, 2000, 9000, i), r.uniform(.15, .5)) for i in range(16)])
@_e(EFFETTI, "sedia", "sedia che striscia", .7)
def sedia(): d = .5; t = tempo(d); f = 150 + 70 * t / d + 12 * np.sin(P2 * 11 * t); return filtra(np.exp(-((np.cumsum(f) / SR) % 1) * 4) + rumore(d, 64) * .5, 250, 3200, 1) * np.sin(np.pi * t / d) ** .6 * .7
@_e(EFFETTI, "carta", "una lettera, una mappa, un giornale", .7)
def carta(): d = .7; n = int(d * SR); r = np.random.default_rng(65); e = np.interp(np.arange(n), np.linspace(0, n, 22), r.uniform(0, 1, 22) ** 2); return filtra(rumore(d, 66), 1500, 9000, 1) * e * busta(n, .02, .1)
@_e(EFFETTI, "penna", "penna d'oca che scrive", .5)
def penna(): d = 1.2; t = tempo(d); r = np.random.default_rng(67); e = np.interp(t, np.arange(0, d + .06, .06), r.uniform(0, 1, len(np.arange(0, d + .06, .06)))); return filtra(rumore(d, 68), 2200, 7000, 1) * e ** 2 * busta(len(t), .02, .1)
@_e(EFFETTI, "macchina_scrivere", "una riga battuta a macchina", .7)
def macchina(): r = np.random.default_rng(69); T = np.cumsum(r.uniform(.07, .15, 11)); return somma(1.9, [(x, modi(.09, 1150, ((1, .5, 90), (2.4, .4, 120)), 1.6, 150, 900, 7000, i), r.uniform(.6, 1)) for i, x in enumerate(T)] + [(T[-1] + .12, S.campanella(2093, .4), .5)])
@_e(EFFETTI, "spada", "la spada che esce dal fodero")
def spada(): d = 1.3; t = tempo(d); u = np.clip(t / .35, 0, 1); return filtra(rumore(d, 70), 2500, 9000, 1) * np.sin(np.pi * u) * .8 + sum(a * np.sin(P2 * f * t) for f, a in ((2140, .3), (3410, .25), (5230, .2))) * np.exp(-np.maximum(t - .3, 0) * 4.5) * (t > .28) * busta(len(t), .001, .3)
@_e(EFFETTI, "spade", "due lame che si scontrano")
def spade(): return modi(.9, 1730, ((1, .7, 7), (1.47, .6, 8), (2.09, .5, 10), (2.93, .4, 14), (4.2, .3, 20)), 1.1, 120, 2000, 10000)
@_e(EFFETTI, "zoccoli", "un cavallo al trotto, due secondi")
def zoccoli(): return somma(2.1, [(k * .25 + j * .045, modi(.12, 480 + 90 * ((k + j) % 2), ((1, 1, 60), (2.2, .4, 90)), .8, 120, 400, 3500, k), .8 - .3 * j) for k in range(8) for j in (0, 1)])
@_e(EFFETTI, "corno", "il corno delle legioni")
def corno(): return Z.linea([(0, 50, .45), (.45, 57, 1.5)], 2.3, "cornoForte", vib=6, scivola=.09, att=.07, ril=.25) * .8
@_e(EFFETTI, "cannone", "un colpo di cannone", 1.2)
def cannone(): d = 2.4; t = tempo(d); return np.tanh((np.sin(P2 * np.cumsum(34 + 80 * np.exp(-t * 14)) / SR) * np.exp(-t * 3) * 1.4 + filtra(rumore(d, 71), 60, 900, 1) * np.exp(-t * 3.4) * 2.2 + filtra(rumore(d, 72), 800, 6000, 1) * np.exp(-t * 30)) * 1.2) * busta(len(t), .001, .5)
_e(EFFETTI, "clacson", "clacson di utilitaria", .8)(lambda: Z.insieme([65, 69], .42, "sordina", .01, .04, 2, 3, 0).mean(1)); _e(EFFETTI, "motorino", "un motorino che passa (4 s)")(lambda: _p.motorino()); _e(EFFETTI, "fischietto", "il vigile", .8)(lambda: _p.fischietto())
@_e(EFFETTI, "treno_fischio", "il fischio del treno")
def treno_fischio(): t = tempo(1.6); return (Z.insieme([67, 70, 74], 1.6, "oboe", .08, .4, 2, 5, 0).mean(1) + filtra(rumore(1.6, 73), 2000, 7000, 1) * .1 * np.exp(-((t - .8) / .6) ** 2))
_e(EFFETTI, "schiocco", "dita che schioccano", .8)(lambda: S.schiocco()); _e(EFFETTI, "mani", "un battito di mani")(lambda: S.battimani()); _e(EFFETTI, "plop", "compare qualcosa", .9)(lambda: S.plop("A4")); _e(EFFETTI, "gallo", "chicchirichi'", .8)(lambda: _t.gallo()); _e(EFFETTI, "piccione", "un piccione che commenta", .9)(lambda: _t.piccione()); _e(EFFETTI, "gabbiano", "un gabbiano", .7)(lambda: _t.gabbiano()); _e(EFFETTI, "cuore", "due battiti di cuore")(lambda: _t.cuore())
@_e(EFFETTI, "mosca", "una mosca che gira", .5)
def mosca(): d = 2.; t = tempo(d); f = 190 + 35 * np.sin(P2 * .9 * t) + 15 * np.sin(P2 * 2.3 * t); w = P2 * np.cumsum(f) / SR; y = sum(np.sin(k * w) / k ** .7 for k in range(1, 14)) * (.35 + .65 * np.sin(P2 * .55 * t) ** 2) * .3; p = .5 + .45 * np.sin(P2 * .55 * t); return np.stack([y * np.sqrt(1 - p), y * np.sqrt(p)], 1) * busta(len(t), .1, .2)[:, None]
@_e(EFFETTI, "applauso", "il pubblico applaude (3 s)")
def applauso(d=3.): r = np.random.default_rng(74); n = int(d * SR); o = np.zeros((n, 2)); C = [S.battimani(i) for i in range(9)]; [o.__setitem__((slice(i, i + m), c), o[i:i + m, c] + C[j][:m] * g) for i, j, g, c in ((int(max(0, min(d - .05, r.beta(1.3, 1.7) * d)) * SR), r.integers(9), r.uniform(.1, .45), r.integers(2)) for _ in range(int(130 * d))) for m in (min(len(C[j]), n - i),)]; return o


# ------------------------------------------------------------------ gente: sillabe vere, parole nessuna
VOCALI = ((700, 1150), (420, 800), (500, 1750), (320, 2200), (350, 700))
def borbotto(d, quanti=14, seme=0, su=0.):
    """Mormorio: tante persone che dicono sillabe a caso, ognuna con la sua nota."""
    r = np.random.default_rng(640 + seme); n = int(d * SR); o = np.zeros((n, 2))
    for q in range(quanti):
        f0 = r.uniform(95, 150) if q % 2 else r.uniform(170, 260); p = r.uniform(.1, .9); t = r.uniform(-.3, .8)
        while t < d - .12:
            if r.random() < .22: t += r.uniform(.2, 1.1); continue
            L = r.uniform(.10, .24); u = tempo(L); a, b = VOCALI[r.integers(5)]; w = P2 * np.cumsum(f0 * (1 + .12 * r.uniform(-1, 1) - .1 * u / L + su * t / d)) / SR; k = np.arange(1, 15)[:, None]; F = f0 * k; y = (np.sin(k * w) * (np.exp(-((F - a) / 140) ** 2) + .5 * np.exp(-((F - b) / 190) ** 2) + .02)).sum(0) * np.sin(np.pi * u / L) ** .7; i = max(0, int(t * SR)); m = min(len(y), n - i); g = r.uniform(.5, 1); o[i:i + m, 0] += y[:m] * g * (1 - p); o[i:i + m, 1] += y[:m] * g * p; t += L * r.uniform(.8, 1.2)
    return filtra(o, 150, 3200, 1) / np.sqrt(quanti)
@_e(EFFETTI, "ooh", "il pubblico fa oooh", 1.1)
def ooh(): d = 1.5; r = np.random.default_rng(75); t = tempo(d); return sum(Z.gira(Z.onda("coroO", round(f, 1), i % 3), np.cumsum(f * (1 + .22 * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2)) / SR) * np.clip((t - r.uniform(0, .12)) / .15, 0, 1) for i, f in enumerate(r.uniform(120, 330, 14))) / 4 * busta(len(t), .05, .6)
@_e(EFFETTI, "risate", "il pubblico ride (2 s)")
def risate(d=2.2):
    r = np.random.default_rng(76); n = int(d * SR); o = np.zeros((n, 2))
    for q in range(16):
        f0, t, p, v = r.uniform(130, 330), r.uniform(0, .5), r.uniform(.1, .9), r.uniform(4.4, 6.2)
        for h in range(int(r.integers(4, 9))): L = .5 / v; u = tempo(L); y = Z.gira(Z.onda("coroA", round(f0 * (1.15 - .05 * h), 1), q % 3), f0 * (1.15 - .05 * h) * u) * np.sin(np.pi * u / L) * .88 ** h + filtra(rumore(L, q * 9 + h), 900, 3200, 1) * np.sin(np.pi * u / L) * .10; i = int((t + h / v) * SR); m = min(len(y), n - i); o[i:i + max(m, 0)] += y[:max(m, 0), None] * np.array([1 - p, p]) * .5
    return o * busta(n, .01, .4)[:, None]


# ------------------------------------------------------------------ colpi musicali
_e(COLPI, "orchestra", "colpo da telenovela", 1.3)(lambda: S.orchestra()); _e(COLPI, "trombone", "ua ua ua uaaa: e' andata male", .9)(lambda: _t.trombone([(0, "E4", .3), (.33, "D#4", .3), (.66, "D4", .3), (1., "C#4", .9)], 2.0)); _e(COLPI, "idea", "ding, un'idea", .6)(lambda: S.luccichio(["E5", "A5"], .09, .9)); _e(COLPI, "luccichio", "brilla qualcosa", .5)(lambda: S.luccichio(["A5", "C#6", "E6", "A6"], .07, .7)); _e(COLPI, "colpo", "botta cupa sotto un titolo", 1.)(lambda: S.colpo())
@_e(COLPI, "sbadabum", "ba-dum-tss dopo la battuta")
def sbadabum(): return somma(1.7, [(0, Z.tamburo(120., .3), .7), (.14, Z.tamburo(95., .3), .8), (.38, Z.tamburo(58., .5), .8), (.38, Z.piatti(1.2), .6)])
@_e(COLPI, "tada", "eccolo!")
def tada(): return somma(1.6, [(0, S.ottoni("A3 C#4 E4 A4".split(), .14), .8), (.17, S.ottoni("A3 C#4 E4 A4 C#5".split(), 1.1), 1.), (.17, Z.timpano("A2"), .7), (.17, Z.piatti(1.3), .4)])
@_e(COLPI, "rullo", "rullo di tamburo: 2 s, finisce col colpo", .9)
def rullo(): return somma(2.6, [(0, Z.rullo(2., .06, .8), .7), (2., Z.grancassa(), .9), (2., Z.piatti(.6), .5)])
@_e(COLPI, "sale", "suono che sale prima di uno stacco (1,5 s)", .8)
def sale(): return S.rincorsa(1.5)
@_e(COLPI, "sospesa", "accordo che resta in aria", .8)
def sospesa(): return Z.insieme([57, 60, 63, 66, 74], 2.4, "archiAlti", .05, 1.6, 4, 8, 8, trema=.6)
@_e(COLPI, "respiro", "accordo caldo che si chiude", .8)
def respiro(): return Z.insieme([45, 57, 61, 64, 69], 2.6, "archi", .3, 1.6, 4)


# ------------------------------------------------------------------ ambienti: funzione(durata) -> stereo
def _largo(d, lo, hi, seme=0): r = np.random.default_rng(650 + seme); n = int(d * SR); return filtra(r.normal(0, .3, (n, 2)), lo, hi, 1)
def _sparsi(d, ogni, suoni, seme=0, g=(.4, 1.)):
    r = np.random.default_rng(660 + seme); n = int(d * SR); o = np.zeros((n, 2)); t = r.uniform(0, ogni)
    while t < d - .05:
        x = suoni[r.integers(len(suoni))]; x = x if x.ndim == 2 else np.stack([x, x], 1); i = int(t * SR); m = min(len(x), n - i); p = r.uniform(.15, .85); o[i:i + m] += x[:m] * r.uniform(*g) * np.array([1 - p, p]) * 1.4; t += r.exponential(ogni) + .15
    return o
_e(AMBIENTI, "mare", "onde calme")(lambda d: S.onde(d)); _e(AMBIENTI, "grilli", "notte d'estate")(lambda d: S.grilli(d)); _e(AMBIENTI, "cicale", "mezzogiorno")(lambda d: _t.cicale(d)); _e(AMBIENTI, "vento", "vento che fischia")(lambda d: _t.vento(d)); _e(AMBIENTI, "pioggia", "pioggia")(lambda d: _t.pioggia(d)); _e(AMBIENTI, "folla", "mormorio di gente", 1.)(lambda d: borbotto(d, 16)); _e(AMBIENTI, "sala_piena", "pubblico che aspetta", .8)(lambda d: borbotto(d, 24, 3))
_e(AMBIENTI, "bar", "voci, tazzine, cucchiaini")(lambda d: borbotto(d, 9, 1) + _sparsi(d, 1.3, [S.ceramica(.5), S.ceramica(.3), cincin()[:SR // 3] * .3], 1) * .8); _e(AMBIENTI, "mercato", "voci e piccioni")(lambda d: borbotto(d, 20, 2) + _sparsi(d, 3., [_t.piccione()], 2) * .4); _e(AMBIENTI, "aria", "stanza vuota", .35)(lambda d: _largo(d, 90, 900))
def _cinguetta(k): t = tempo(.16); return np.sin(P2 * np.cumsum(3300 + 260 * k + (900 - 300 * (k % 3)) * np.sin(P2 * (9 + 3 * (k % 4)) * t)) / SR) * np.sin(np.pi * t / .16) ** 1.2 * .4
_e(AMBIENTI, "uccellini", "campagna al mattino", .7)(lambda d: _sparsi(d, .35, [somma(.6, [(i * .17, _cinguetta(k + i), 1.) for i in range(1 + k % 3)]) for k in range(6)], 3, (.15, 1.)) + _largo(d, 200, 1500, 1) * .06)
_e(AMBIENTI, "fuoco", "fuoco che scoppietta", .8)(lambda d: _largo(d, 60, 420, 2) * .5 + _sparsi(d, .16, [filtra(rumore(.03, 80 + i), 900, 7000, 1) * np.exp(-tempo(.03) * (120 + 60 * i)) for i in range(6)], 4, (.1, 1.)) * 1.6)
_e(AMBIENTI, "treno", "ruote sui binari")(lambda d: _largo(d, 50, 500, 3) * .8 + sum(np.stack([y, y], 1) for y in [somma(d, [(t + j, modi(.14, 120, ((1, 1, 40), (3.1, .3, 60)), 1.4, 60, 200, 2400, k % 5), .8 - .25 * (j > 0)) for k, t in enumerate(np.arange(0, d - .3, 1.)) for j in (0, .14)])]))
def _motore(d, g=46.): t = tempo(d); w = np.cumsum(g * (1 + .03 * np.sin(P2 * .4 * t) + .01 * np.sin(P2 * 5 * t))) / SR; y = filtra(sum(np.sin(P2 * k * w + k) / k ** .8 for k in range(1, 16)), 40, 700, 1) * .35 + filtra(rumore(d, 81), 80, 900, 1) * .25; return np.stack([y, y], 1)
_e(AMBIENTI, "motore", "dentro un'utilitaria", .7)(lambda d: _motore(d)); _e(AMBIENTI, "piroscafo", "motori e mare", .8)(lambda d: _motore(d, 28.) + S.onde(d))
_e(AMBIENTI, "nave", "legno che scricchiola e mare")(lambda d: S.onde(d) + _sparsi(d, 2.4, [filtra(porta_apre()[int(.1 * SR):], 100, 900, 1) * .5], 5) * .7); _e(AMBIENTI, "canale", "acqua contro la barca", .8)(lambda d: S.onde(d, 4) * .5 + _sparsi(d, .5, [S.plop(n) * .5 for n in ("A3", "C4", "E3", "G3")], 6, (.1, .7)))
_e(AMBIENTI, "ufficio", "neon, tasti, ventola", .7)(lambda d: _largo(d, 110, 400, 4) * .4 + np.sin(P2 * 100 * tempo(d))[:, None] * .05 + _sparsi(d, .45, [S.scatto(i) * .5 for i in range(4)], 7, (.1, .6))); _e(AMBIENTI, "cucina", "pentola che bolle", .8)(lambda d: _largo(d, 150, 900, 5) * .3 + _sparsi(d, .1, [S.plop(n)[:SR // 12] for n in ("D3", "F3", "A3", "C4")], 8, (.05, .35)) + _sparsi(d, 3.5, [S.ceramica(.4)], 9) * .5)
_e(AMBIENTI, "citta", "traffico lontano", .7)(lambda d: _largo(d, 60, 420, 6) * (1 + .3 * np.sin(P2 * .13 * tempo(d)))[:, None] + _sparsi(d, 6., [filtra(EFFETTI["clacson"][0](), 0, 900, 1) * .35], 10)); _e(AMBIENTI, "camino", "camino e orologio", .8)(lambda d: AMBIENTI["fuoco"][0](d) * .8 + _sparsi(d, 1e9, [np.zeros(9)]) + np.stack([somma(d, [(t, S.tictac(i % 2 == 0), .35) for i, t in enumerate(np.arange(0, d - .1, 1.))])] * 2, 1))
_e(AMBIENTI, "tv", "televisione nell'altra stanza", .7)(lambda d: filtra(borbotto(d, 2, 5), 350, 2200, 2) * 1.2)
DEI_LUOGHI = dict(accampamento=("fuoco", "grilli"), auto="motore", bar="bar", borgo=dict(notte="fuoco", torce="fuoco", _="folla"), bottega="fuoco", campagna=dict(notte="grilli", mezzogiorno="cicale", pomeriggio="cicale", _="uccellini"), cucina="cucina", foro=dict(notte="fuoco", _="folla"), mercato="mercato", montagna=dict(notte="vento", _="uccellini"), nave="nave", nero="aria", piazza=dict(notte="grilli", _="mercato"), sala="aria", salotto="camino", senato=dict(giorno="folla", _="aria"), soggiorno=dict(tv="tv", _="aria"), spiaggia="mare", strada="citta", teatro=dict(piena="sala_piena", _="aria"), treno="treno", ufficio="ufficio", venezia="canale", via50="folla", vicolo=dict(notte="grilli", _="uccellini"), louvre=dict(giorno="folla", _="aria"), scala="aria", mansarda="aria", tribunale="folla")
SUOLO = dict(accampamento="erba", bar="piastrelle", borgo="pietra", bottega="legno", campagna="erba", cucina="piastrelle", foro="marmo", mercato="pietra", montagna="erba", nave="legno", piazza="pietra", sala="piastrelle", salotto="legno", senato="marmo", soggiorno="legno", spiaggia="sabbia", strada="pietra", teatro="legno", ufficio="piastrelle", venezia="pietra", via50="pietra", vicolo="pietra", nero="legno", treno="legno")
def ambiente_di(luogo, luce=None): q = DEI_LUOGHI.get(luogo, "aria"); q = q.get(luce, q["_"]) if isinstance(q, dict) else q; return [q] if isinstance(q, str) else list(q)


from . import rumori      # noqa: E402  i suoni dei luoghi nuovi (animali, mezzi, attrezzi, ambienti): si aggiungono da soli agli elenchi qui sopra
if __name__ == "__main__":
    from . import effetti as _io; EFFETTI, COLPI, AMBIENTI = _io.EFFETTI, _io.COLPI, _io.AMBIENTI
    if len(sys.argv) < 2:
        for T, d in (("EFFETTI", EFFETTI), ("COLPI MUSICALI", COLPI), ("AMBIENTI", AMBIENTI)): print("\n" + T); [print(f"  {n:18s} {v[2]}") for n, v in d.items()]
    else: n = sys.argv[1]; x = AMBIENTI[n][0](6.) if n in AMBIENTI else (EFFETTI | COLPI)[n][0](); x = x if x.ndim == 2 else np.stack([x, x], 1); S.finisci(np.concatenate([x, np.zeros((SR // 2, 2))]), sys.argv[2] if len(sys.argv) > 2 else f"/tmp/{n}.wav", -18.)
