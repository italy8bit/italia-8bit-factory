"""Musica per umore. Si scrive solo il nome: ogni umore ha i suoi strumenti, il suo passo e la sua armonia, e veste il TEMA del film a modo suo (lo stesso motivo puo' essere furbo, triste o eroico).
  python3 -m manifesto.umori                     l'elenco
  python3 -m manifesto.umori furbo [tema] [tono] [secondi] [esci.wav]     un assaggio
Tutto a 120 battiti (una battuta = 2 s). Un tema e' una riga di gradi della scala, un ottavo per segno: 1-7 le note, 8 e 9 quelle sopra, 5, = sotto, - tiene la nota, . pausa, | battuta.
Il tema tace da solo mentre qualcuno parla (ci pensa il banco in partitura.py): sotto la voce resta il letto."""
from __future__ import annotations
import re, sys
import numpy as np
from . import strumenti as Z, suono as S
from .strumenti import SR, nome
B, E8, S16, T3 = .5, .25, .125, 1 / 6
UMORI = {}      # nome -> (funzione, scala, quanto dura un accordo, passo del tema, volume, a che cosa serve)
TEMI = dict(mare="8 . 6 5 3 . 5 6 | 8 . 6 4 5 7 8 . | 8 . 6 5 3 . 2 3 | 5 4 3 2 1 - . .", casa="5 - 3 4 5 - 8 - | 7 6 5 6 5 - . . | 4 - 2 3 4 - 6 - | 5 4 3 2 1 - . .", roma="1 - - 5 - - 4 3 | 2 - - 5, - - . . | 1 - - 5 - - 6 7 | 8 - 7 5 5 - . .",
            segreto="1 . 2 . 3 - 2 1 | 7, - . . 5, - . . | 1 . 2 . 3 - 5 4 | 3 - 2 - 1 - . .", viaggio="1 2 3 5 - - 3 - | 6 - 5 3 2 - . . | 1 2 3 5 - - 8 - | 7 - 5 - 6 - 5 -", amore="3 - - 4 5 - 3 - | 2 - - 3 4 - . . | 3 - - 4 5 - 8 - | 7 - 6 5 5 - . .")
SCALE = dict(maggiore=(0, 2, 4, 5, 7, 9, 11), minore=(0, 2, 3, 5, 7, 8, 10), dorico=(0, 2, 3, 5, 7, 9, 10), frigio=(0, 1, 3, 5, 7, 8, 10), lidio=(0, 2, 4, 6, 7, 9, 11))
COSTO = dict(maggiore=(0, .5, .9, .25, .2, .35, 1.4), minore=(0, 1.2, .5, .25, .15, .3, .5), dorico=(0, .8, .5, .2, .6, 1.2, .3), frigio=(0, .2, .5, .4, 1.3, .5, .4), lidio=(0, .2, .7, 1.3, .4, .5, .8))


def leggi_tema(t):
    """-> [(ottavo, durata in ottavi, grado, alterazione)], lunghezza"""
    L = []; k = 0
    for w in (TEMI.get(t, t)).replace("|", " ").split():
        if w == "-" and L and L[-1][0] + L[-1][1] == k: L[-1][1] += 1
        elif w not in ".-": m = re.match(r"([#b]?)(\d+)([',]*)$", w); L.append([k, 1, int(m[2]) + 7 * (m[3].count("'") - m[3].count(",")), {"#": 1, "b": -1, "": 0}[m[1]]])
        k += 1
    return L, k


def altezza(g, scala): o, i = divmod(g - 1, 7); return 12 * o + SCALE[scala][i]


def armonia(mel, n, passo, scala):
    """Sceglie da sola gli accordi che stanno meglio sotto il tema (n caselle lunghe "passo" secondi). mel = [(secondo, durata, semitoni)]. Torna [(semitono della fondamentale, note)]."""
    s = SCALE[scala]; A = []
    for i in range(7): v = [s[i], s[(i + 2) % 7], s[(i + 4) % 7]]; v[1:] = [x + 1 if scala == "minore" and i == 4 and x == s[6] else x for x in v[1:]]; A.append((s[i], tuple(x % 12 for x in v)))
    def sta(i, k):
        c = 0.
        for t, d, m in mel:
            q = max(0, min(t + d, (k + 1) * passo) - max(t, k * passo)) / passo
            if q > 0 and m % 12 not in A[i][1]: c += q * (1.6 if (m - 1) % 12 in A[i][1] else .9)
        return c * 1.6 + COSTO[scala][i]
    salto = lambda i, j: .35 if i == j else -.2 if (j - i) % 7 == 3 else 0.
    C = [[sta(i, 0) + (0 if i == 0 else 1.) for i in range(7)]]; via = []
    for k in range(1, n):
        r = [min((C[-1][i] + salto(i, j), i) for i in range(7)) for j in range(7)]; via.append([x[1] for x in r]); C.append([r[j][0] + sta(j, k) for j in range(7)])
    j = int(np.argmin(C[-1])); P = [j]
    for v in reversed(via): j = v[j]; P.append(j)
    return [A[i] for i in P[::-1]]


class Parte:
    """Un pezzo di musica con due piste: il letto (accompagna, resta sotto la voce) e il tema (canta quando nessuno parla)."""
    def __init__(s, umore, d, tema="mare", tono="A", forza=1., seme=0):
        f, s.scala, s.pa, s.pt, s.vol, _ = UMORI[umore]; s.d, s.g, s.r, s.n = d, 1., np.random.default_rng(seme + 7), int((d + 3.5) * SR); s.letto, s.canto = np.zeros((s.n, 2)), np.zeros((s.n, 2)); t0 = S.NOTE[tono]; s.t0 = t0 + (12 if t0 < 5 else 0)      # la tonica fra Fa e Mi
        L, n = leggi_tema(tema); u = E8 * s.pt; s.giro = n * u; giri = int(np.ceil(d / s.giro)) + 1; una = [(k * u, q * u, altezza(g, s.scala) + a) for k, q, g, a in L]; s.mel = [(t + i * s.giro, q, m, i) for i in range(giri) for t, q, m in una if t + i * s.giro < d - .05]
        acc = armonia(una, max(1, round(s.giro / s.pa)), s.pa, s.scala); s.acc = [acc[k % len(acc)] for k in range(int(np.ceil(d / s.pa)))]; s.prima = None; s.forza = forza; f(s)
    def nota(s, m, centro=60): return s.t0 + m + 12 * round((centro - s.t0 - m) / 12)      # la nota piu' vicina al centro
    def alto(s, m, ott=5): return s.t0 + m + 12 * (ott + 0)
    def suona(s, x, t, g=1., pan=0., canta=False, mano=.005):
        """mano = quanto sbaglia il tempo una persona vera (secondi)."""
        if t >= s.d - .02: return
        i = max(0, int((t + s.r.normal(0, mano) * (t > .02)) * SR)); x = x if x.ndim == 2 else np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414; b = s.canto if canta else s.letto; m = min(len(x), s.n - i); b[i:i + m] += x[:m] * g * s.g * s.r.uniform(.92, 1.06)
    def voci(s, note, centro=60, n=3):
        """L'accordo vicino a quello di prima: le mani si spostano poco."""
        K = [sorted(s.nota(p, centro + c) for p in note) for c in (-5, -2, 1, 4)]; q = min(K, key=lambda v: sum(abs(a - b) for a, b in zip(v, s.prima or [centro - 4, centro, centro + 4])) + .4 * abs(np.mean(v) - centro)); s.prima = q; return q[:n]
    def battiti(s, passo=B):
        """(numero, secondo, accordo in corso) per ogni passo."""
        for i in range(int(np.ceil((s.d - .02) / passo))): t = i * passo; k = min(int(t / s.pa + 1e-6), len(s.acc) - 1); yield i, t, s.acc[k]
    def frase(s, ott, da=0., a=1e9, corta=1.): return [(t, q * corta, s.alto(m, ott), 1.) for t, q, m, _g in s.mel if da <= t < a]
    def canta(s, L, g=.5, pan=0., **k):
        """Una voce sola che lega il tema, a frasi."""
        F = []
        for x in L:
            if F and x[0] - (F[-1][-1][0] + F[-1][-1][1]) < .6: F[-1].append(x)
            else: F.append([x])
        for f in F: t = f[0][0]; D = min(f[-1][0] + f[-1][1], s.d) - t; f = [(a - t, b, min(c, s.d - a), e) for a, c, b, e in f if s.d - a > .06]; f and s.suona(Z.linea(f, **k), t, g, pan, True, .008)


def umore(scala, accordo=2., passo=1, vol=0., per=""):
    def r(f): UMORI[f.__name__] = (f, scala, accordo, passo, vol, per); return f
    return r


def lilt(t): b = np.floor(t / B + 1e-6) * B; u = t - b; return b + (u * 4 / 3 if u <= E8 + 1e-6 else u)      # dagli ottavi pari al passo lungo-corto


# ------------------------------------------------------------------ sketch
@umore("minore", 1., per="sketch: chi trama, chi entra di nascosto, il piano che andra' male")
def furbo(q):
    for i, t, (f, a) in q.battiti():
        q.suona(Z.contrabbasso(q.nota(f if i % 2 == 0 else a[2], 38), .34), t, .75, -.1)
        if i % 2: [q.suona(Z.pizzicato(m, .3), t, .30, .3) for m in q.voci(a, 62)]; q.suona(S.schiocco(i), t, .34, .4)
    for t, d, m, g in q.mel:
        if g % 2: q.suona(Z.pizzicato(q.alto(m, 5), .4), t, .6, .2, True); q.suona(Z.xilofono(q.alto(m, 6), .25), t, .16, .4, True)
    q.canta([(t, min(d, .19), m, 1) for (t, d, m, _), x in zip(q.frase(3), q.mel) if x[3] % 2 == 0], .62, .1, timbro="fagotto", att=.012, ril=.05, scivola=.02)


@umore("minore", 1., per="festa, tavolate, caos allegro")
def tarantella(q):
    for i, t, (f, a) in q.battiti():
        q.suona(S.basso(Z.fr(q.nota(f if i % 2 == 0 else a[2], 41)), .24, .5), t, .6); q.suona(S.cassa(), t, .42); v = [nome(m) for m in q.voci(a, 60)]
        for k in (1, 2): q.suona(S.fisa(v, T3 * .7), t + k * T3, .42, -.25)
        for k in range(3): q.suona(S.tamburello(i * 3 + k), t + k * T3, (.32, .13, .19)[k], .35)
        if i % 2: q.suona(S.battimani(i), t, .28, -.1)
    for t, d, m, g in q.mel:
        t, d = lilt(t), max(.14, d * .8); q.suona(S.corda(Z.fr(q.alto(m, 5)), .7, 1.05), t, .55, .2, True); q.suona(S.fisa([nome(q.alto(m, 5))], d), t, .22, -.1, True)
        if d > .35: q.suona(S.corda(Z.fr(q.alto(m, 5)), .5, 1.), t + 2 * T3, .34, .2, True)


@umore("maggiore", 1., per="inseguimenti, corse, tutto che va storto insieme")
def fuga(q):
    for i, t, (f, a) in q.battiti(E8):
        q.suona(S.basso(Z.fr(q.nota(f if i % 4 == 0 else a[2], 41)), .16, .8) if i % 2 == 0 else sum(Z.pizzicato(m, .16) for m in q.voci(a, 64)) / 2, t, .55, -.15); q.suona(Z.rullante(i, 1.), t, .30 if i % 2 else .10, .1); q.suona(Z.rullante(i + 3, 1.), t + S16, .09, .1)
        q.suona(Z.legnetto(1. if i % 2 else .8), t, .16, .45)
    for t, d, m, g in q.mel:
        q.suona(Z.xilofono(q.alto(m, 5 + g % 2), .3), t, .55, .15, True); q.suona(Z.insieme([q.alto(m, 5)], max(.11, d * .5), "violino", .006, .05, 3), t, .28, 0, True); q.suona(Z.xilofono(q.alto(m, 5 + g % 2), .2), t + S16, .28, .15, True)


@umore("minore", 2., 2, -1., per="sfida, sguardi, mezzogiorno di fuoco (anche per litigare sul conto)")
def duello(q):
    for i, t, (f, a) in q.battiti():
        if i % 4 == 0: q.suona(Z.twang(nome(q.nota(f, 43)), 1.7), t, .95, -.3); q.suona(Z.twang(nome(q.nota(f, 55)), 1.2), t + S16, .5, -.2)
        if i % 4 == 2: q.suona(Z.twang(nome(q.nota(a[2], 47)), .5), t + E8, .40, -.3); q.suona(Z.twang(nome(q.nota(a[1], 50)), .5), t + 1.5 * E8, .34, -.3)
        if i % 8 == 0: q.suona(S.campanella(Z.fr(q.nota(a[2], 74)), 2.4, 2.4), t, .16, .4); q.suona(Z.tamburo(58., 1.1), t, .45); q.suona(Z.insieme(q.voci(a, 57), min(4.2, q.d - t + .1), "coroU", .5, .7, 4, 10, 22), t, .16)
        q.suona(Z.sonagli(1., i), t, .10 if i % 2 else .16, .3)
    q.canta(q.frase(5), .34, .1, timbro="fischio", vib=30, scivola=.08, aria=.18, att=.05)


@umore("maggiore", 2., per="anni Sessanta, vacanze, gente che si sente bella")
def dolcevita(q):
    for i, t, (f, a) in q.battiti():
        q.suona(Z.contrabbasso(q.nota((f, a[1], a[2], (f + 9) % 12)[i % 4], 40), .45), t, .72); q.suona(Z.spazzola(.24, 1., i % 5), t, .5, .25)
        if i % 2: q.suona(S.piatto(i), t, .22, -.3); q.suona(S.piatto(i, .05), t + 2 * T3, .14, -.3)
        if i % 4 == 0: [q.suona(Z.vibrafono(m, 1.8), t + .01 * k, .22, -.35) for k, m in enumerate(q.voci(a, 65) + [q.nota((f + 9) % 12, 70)])]
        if i % 4 == 2: [q.suona(Z.farfisa([nome(m)], .11), t + 2 * T3, .24, .35) for m in q.voci(a, 64)]
    q.canta([(lilt(t), d * .9, m, 1) for t, d, m, _ in q.frase(4)], .40, .1, timbro="sordina", vib=20, scivola=.05, aria=.12, att=.03)


@umore("maggiore", 2., vol=1., per="spiaggia, energia, sigla allegra")
def twist(q):
    for i, t, (f, a) in q.battiti():
        for k in (0, 1): q.suona(S.basso(Z.fr(q.nota((f, a[1], a[2], (f + 9) % 12)[i % 4], 43)), .22, .7), t + k * E8, .55 - .16 * k)
        v = q.voci(a, 63); q.suona(Z.farfisa([nome(m) for m in v], .10), t + E8, .42, -.35); q.suona(S.cassa(), t, .55 if i % 2 == 0 else 0); [q.suona(S.piatto(i * 2 + k, .06), t + k * E8, .17, -.3) for k in (0, 1)]
        if i % 2: q.suona(Z.rullante(i), t, .5, .05); q.suona(S.battimani(i), t, .32, -.1)
        if i % 4 == 1: q.suona(Z.rullante(i + 3), t + E8, .38, .05)
    for t, d, m, g in q.mel: q.suona(Z.twang(nome(q.alto(m, 5)), d + .2), t, 1.0, .12, True); g % 2 and q.suona(Z.farfisa([nome(q.alto(m, 5))], d * .8), t, .3, .3, True)


# ------------------------------------------------------------------ storia
@umore("frigio", 4., 2, per="Roma antica: legioni, Senato, trionfi, presagi")
def roma(q):
    for i, t, (f, a) in q.battiti(E8):
        k = i % 8; g = (1, 0, 0, .62, 0, 0, .8, .25)[k]
        if g: q.suona(Z.tamburo(60. if k in (0, 6) else 74., 1., 1.), t, .62 * g, -.1)
        if k % 2: q.suona(Z.sonagli(1., i % 7), t, .16, .4)
        if i % 16 == 0: L = min(4.3, q.d - t + .1); q.suona(Z.insieme([q.nota(0, 38), q.nota(7, 45)], L, "corno", .25, .5, 3), t, .55); q.suona(Z.insieme([q.nota(f, 50), q.nota(a[2], 57)], L, "corno", .5, .6, 3, apre=("cornoForte", 0., .7)), t, .32, .2)
    L = q.frase(5); q.canta(L, .34, .15, timbro="aulos", vib=20, scivola=.035, aria=.1); q.canta([(t, d, q.t0 + 60 + (7 if (m - q.t0) % 12 in (1, 5, 8) else 0), .5) for t, d, m, _ in L], .16, -.2, timbro="aulos", vib=8)


@umore("dorico", 2., per="Medioevo e Rinascimento: botteghe, corti, piazze")
def rinascimento(q):
    for i, t, (f, a) in q.battiti():
        v = q.voci(a, 60); A = [q.nota(f, 45)] + v
        for k, m in enumerate(((0, 1, 2), (3, 2, 1), (0, 2, 3), (2, 1, 2))[i % 4]): q.suona(Z.liuto(A[m % len(A)], 1.0), t + k * T3, .46 if k == 0 else .30, -.25)
        if i % 2 == 0: q.suona(Z.tamburo(88., .5, .8), t, .34, .2)
        else: q.suona(Z.tamburo(130., .3, .8), t, .20, .2); q.suona(S.tamburello(i), t + 2 * T3, .16, .35)
        if i % 8 == 0: q.suona(Z.insieme([q.nota(0, 50), q.nota(7, 57)], min(4.2, q.d - t + .1), "violoncello", .4, .5, 2, 5, 6), t, .20)
    q.canta([(lilt(t), d * .9, m, 1) for t, d, m, _ in q.frase(5)], .50, .1, timbro="flauto", vib=12, scivola=.02, aria=.4, att=.03)


@umore("maggiore", 1., per="Settecento, Venezia, palazzi, parrucche e intrighi")
def settecento(q):
    for i, t, (f, a) in q.battiti():
        v = q.voci(a, 67); q.suona(Z.insieme([q.nota(f, 43)], .3, "violoncello", .01, .1, 3), t, .42, .15)
        for k, m in enumerate((v[0], v[2], v[1], v[2])): q.suona(Z.cembalo(m, .5), t + k * S16, .30, -.3)
        for k in (0, 1): q.suona(Z.insieme(v, .15, "archi", .008, .08, 3), t + k * E8, .30 if k == 0 else .20, .2)
    L = q.frase(5)
    for t, d, m, _ in L:
        q.suona(Z.cembalo(m, .7), t, .5, -.2, True)
        if d > .4: q.suona(Z.cembalo(m + 2, .2), t + S16, .3, -.2, True); q.suona(Z.cembalo(m, .5), t + 2 * S16, .34, -.2, True)
    q.canta(L, .36, .2, timbro="violino", vib=14, att=.02, aria=.1)


@umore("maggiore", 2., vol=1., per="Risorgimento, banda di paese, parate, orgoglio (vero o esagerato)")
def marcia(q):
    for i, t, (f, a) in q.battiti():
        q.suona(Z.insieme([q.nota(f if i % 2 == 0 else a[2], 38)], .24, "tuba", .012, .06, 2), t, .72); q.suona(Z.grancassa() if i % 2 == 0 else S.piatto(i, .09), t, .42 if i % 2 == 0 else .3)
        q.suona(S.ottoni([nome(m) for m in q.voci(a, 60)], .12), t + E8, .34, .3)
        for k, g in enumerate((.60, 0, .34, .34) if i % 2 == 0 else (.60, .26, .42, .26)): g and q.suona(Z.rullante(i * 4 + k), t + k * S16, g, .1)
        if i % 4 == 0: q.suona(Z.piatti(1.2), t, .34)
    for t, d, m, g in q.mel: L = max(.13, min(d * .86, q.d - t)); q.suona(Z.insieme([q.alto(m, 5)], L, "cornoForte", .018, .05, 4, 7, 10, apre=("tromba", .75, .5)), t, .62, 0, True); q.suona(Z.insieme([q.alto(m, 4)], L, "cornoForte", .018, .05, 3, 7, 8), t, .40, 0, True)
    q.canta(q.frase(5), .22, .25, timbro="clarinetto", vib=8, att=.015); q.canta([x for x, y in zip(q.frase(6), q.mel) if y[3] % 2], .20, .4, timbro="flauto", vib=10, att=.015, aria=.2)


@umore("minore", 2., 2, 2., per="battaglie, grandi imprese, il momento in cui cambia tutto")
def epico(q):
    for i, t, (f, a) in q.battiti(E8):
        k = i % 8; q.g = .62 + .38 * min(1., t / max(6., q.d * .7)); v = [q.nota(f, 50), q.nota(a[2], 57), q.nota(f, 62)]
        for z in (0, 1): q.suona(Z.insieme(v, .12, "archi", .006, .06, 3), t + z * S16, (.42 if (k * 2 + z) in (0, 3, 6, 8, 11, 14) else .24), (-.2, .2)[z])
        if k in (0, 3, 6): q.suona(Z.tamburo(48., 1.2), t, (.85, .5, .62)[k // 3], 0); 
        if k == 0: L = min(2.25, q.d - t + .1); q.suona(Z.timpano(nome(q.nota(f, 43))), t, .5); q.suona(Z.insieme([q.nota(f, 38), q.nota(f, 50)] + q.voci(a, 57), L, "cornoForte", .10, .3, 2, apre=("tromba", 0., .45)), t, .50); q.suona(Z.insieme(q.voci(a, 66), L, "coroA", .22, .4, 5, 11, 24), t, .42)
        if i % 32 == 0: q.suona(Z.piatti(2.2), t, .55)
    q.g = 1.; L = q.frase(4); [q.suona(Z.insieme([m, m + 12], min(d + .1, q.d - t + .1), "cornoForte", .05, .12, 3, apre=("tromba", .1, .6)), t, .62, 0, True) for t, d, m, _ in L if q.d - t > .1]


@umore("minore", 4., 2, -1., per="addii, tradimenti, la fine di qualcuno o di qualcosa")
def tragico(q):
    for i, t, (f, a) in q.battiti(4.):
        L = min(4.7, q.d - t + .1); q.suona(Z.insieme([q.nota(f, 38), q.nota(f, 50)], L, "archiScuri", .8, .8, 4), t, .42); q.suona(Z.insieme(q.voci(a, 62), L, "archi", .9, .9, 5), t, .44); q.suona(Z.insieme(q.voci(a, 62), L, "coroO", 1.2, 1., 5, 11, 24), t, .15)
        q.suona(Z.timpano(nome(q.nota(f, 41))) * .7, t, .42); q.suona(Z.timpano(nome(q.nota(f, 41))) * .5, t + 3.5, .3)
    q.canta(q.frase(4), .80, .1, timbro="violoncello", vib=26, scivola=.09, aria=.12, att=.10)


# ------------------------------------------------------------------ narrazione
@umore("dorico", 2., per="narrazione neutra e curiosa: il letto giusto per spiegare")
def racconto(q):
    for i, t, (f, a) in q.battiti(E8):
        A = [q.nota(f, 53)] + q.voci(a, 62); k = i % 8; q.suona(Z.marimba(A[(0, 2, 3, 1, 2, 3, 1, 2)[k] % len(A)], .5), t, .42 if k in (0, 3, 6) else .26, -.25)
        if k == 0: L = min(2.3, q.d - t + .1); q.suona(Z.contrabbasso(q.nota(f, 40), 1.4), t, .62); q.suona(Z.insieme(q.voci(a, 60), L, "archi", .5, .5, 3), t, .20)
        if k in (4, 7): q.suona(Z.pizzicato(q.nota(a[2], 50), .3), t, .34, .25)
    for t, d, m, g in q.mel: q.suona(Z.celesta(q.alto(m, 5), 1.2), t, .34, .25, True); g % 2 and q.suona(Z.pizzicato(q.alto(m, 5), .4), t, .4, 0, True)


@umore("frigio", 4., 2, -3., per="misteri, segreti, stanze buie, 'nessuno sapeva che...'")
def mistero(q):
    for i, t, (f, a) in q.battiti(4.):
        L = min(4.8, q.d - t + .1); q.suona(Z.insieme([q.nota(0, 33), q.nota(0, 45)], L, "archiScuri", 1., 1., 4), t, .55); q.suona(Z.insieme([q.nota(a[1], 76), q.nota(a[2], 80)], L, "archiAlti", 1.4, 1.2, 4, 8, 6, trema=.7), t, .15)
        for k, m in enumerate((f, a[2], a[1], f)): q.suona(Z.arpa(q.nota(m, 57 + 4 * k), 1.8), t + 1.5 + k * E8, .28, -.3 + .2 * k)
        q.suona(Z.contrabbasso(q.nota(f, 38), 1.2), t + 3., .40)
    for t, d, m, _ in q.mel: q.suona(Z.celesta(q.alto(m, 6), 2.), t, .42, .25, True); q.suona(Z.celesta(q.alto(m, 6), 1.5), t + .75, .15, -.4, True)


@umore("minore", 4., 2, -1., per="attese, bugie che stanno per crollare, il conto alla rovescia")
def tensione(q):
    for i, t, (f, a) in q.battiti(E8):
        k = i % 8; u = min(1., t / max(4., q.d)); q.suona(Z.insieme([q.nota(0 if (i // 8) % 4 < 3 else 1, 38), q.nota(0 if (i // 8) % 4 < 3 else 1, 50)], .15, "archiScuri", .006, .07, 3, apre=("archi", u, u)), t, (.46 if k in (0, 3, 6) else .26) * (.7 + .4 * u))
        q.suona(S.tictac(i % 2 == 0), t, .62 + .25 * u, .25)
        if k == 0: q.suona(Z.cuore_(), t, .5)
        if i % 16 == 0: q.suona(Z.insieme([q.nota(0, 74), q.nota(1, 75), q.nota(6, 79)], min(4.2, q.d - t + .1), "archiAlti", 1.6, .4, 3, 9, 6, trema=.8), t, .22 + .16 * u)
    q.canta(q.frase(3), .34, -.15, timbro="clarinetto", vib=8, scivola=.05, aria=.1, att=.08)


@umore("minore", 2., 2, per="ricordi, partenze, la pioggia, chi resta a casa")
def malinconia(q):
    for i, t, (f, a) in q.battiti(1.):
        v = q.voci(a, 60); q.suona(Z.chitarra(q.nota(f if i % 2 == 0 else a[2], 43), 1.3), t, .55, -.2)
        for k in (1, 2): [q.suona(Z.chitarra(m, .6), t + k / 3 + .009 * j, .24, -.2) for j, m in enumerate(v)]
        if i % 2 == 0: q.suona(Z.insieme(v, min(2.3, q.d - t + .1), "archi", .5, .6, 3), t, .16, 0)
    for t, d, m, g in q.mel:
        n = [nome(q.alto(m, 5))] + ([nome(q.alto(m, 4))] if g % 2 else []); q.suona(S.fisa(n, min(d * .97, q.d - t)), t, .52, .1, True)


@umore("maggiore", 2., 2, -1., per="affetto, nonne, bambini, il finale che commuove")
def tenerezza(q):
    for i, t, (f, a) in q.battiti(E8):
        A = [q.nota(f, 48)] + q.voci(a, 60); k = i % 8; q.suona(Z.piano(A[(0, 1, 2, 3, 2, 3, 2, 1)[k] % len(A)], 1.5, .45), t, .50 if k == 0 else .34, -.2)
        if k == 0: q.suona(Z.insieme(q.voci(a, 62), min(2.4, q.d - t + .1), "archi", .6, .7, 4), t, .24)
    for t, d, m, g in q.mel: q.suona(Z.carillon(nome(q.alto(m, 6)), 1.8) if g % 2 == 0 else Z.piano(q.alto(m, 5), 1.6, .6), t, .46, .2, True)


@umore("maggiore", 2., 2, per="corteggiamenti, tramonti, balconi, Napoli")
def serenata(q):
    for i, t, (f, a) in q.battiti(1.):
        v = q.voci(a, 59); q.suona(Z.chitarra(q.nota(f if i % 2 == 0 else a[2], 43), 1.2), t, .6, -.25)
        for k in (1, 2): [q.suona(Z.chitarra(m, .5), t + k / 3 + .011 * j, .27, -.25) for j, m in enumerate(v)]
    for t, d, m, g in q.mel:
        s = SCALE[q.scala]; sotto = max([x + 12 * o for x in s for o in (-2, -1, 0, 1) if x + 12 * o <= m - 3]); d = min(d, q.d - t)
        for n, vv, p in ((m, .52, .15), (sotto, .30, .35)): q.suona(S.tremolo(Z.fr(q.alto(n, 5)), d, 1., S16 / 2, i + int(t * 7)) if d > .3 else S.corda(Z.fr(q.alto(n, 5)), .5), t, vv, p, True)


@umore("lidio", 2., 2, per="scoperte, invenzioni, panorami, 'guarda che roba'")
def meraviglia(q):
    for i, t, (f, a) in q.battiti(2.):
        A = sorted(q.nota(m, 55) + 12 * o for m in a for o in (0, 1, 2)); L = min(2.5, q.d - t + .1)
        for k in range(16): q.suona(Z.arpa(A[min(k, 15 - k) % len(A)], 1.4), t + k * S16, .28, -.4 + .05 * k)
        q.suona(Z.insieme([q.nota(f, 41)] + q.voci(a, 64), L, "archi", .5, .6, 4, apre=("archiAlti", 0., .6)), t, .42); q.suona(Z.celesta(q.nota(a[2], 86), 1.6), t + 1.5, .16, .4)
        if i % 4 == 3: q.suona(Z.soffio_piatto(2.), t, .30)
        if i % 4 == 0: q.suona(Z.triangolo(1.4), t, .10, .4)
    q.canta(q.frase(4), .52, 0, timbro="corno", vib=10, scivola=.06, att=.07)


@umore("minore", 2., 2, -1., per="notte in citta', commissari, segreti al bar")
def noir(q):
    for i, t, (f, a) in q.battiti():
        q.suona(Z.contrabbasso(q.nota((f, a[1], a[2], (f + 10) % 12)[i % 4], 38), .5), t, .72); q.suona(Z.spazzola(.3, 1., i % 5), t, .42, .25)
        if i % 2: q.suona(S.piatto(i), t, .15, -.3); q.suona(S.piatto(i, .05), t + 2 * T3, .10, -.3)
        if i % 8 in (1, 5): [q.suona(Z.vibrafono(m, 2.2), t + 2 * T3 + .012 * k, .20, -.35) for k, m in enumerate(q.voci(a, 63) + [q.nota((f + 10) % 12, 69)])]
    q.canta([(lilt(t) + .02, d, m, 1) for t, d, m, _ in q.frase(4)], .46, .12, timbro="sordina", vib=24, scivola=.08, aria=.2, att=.06)


@umore("maggiore", 2., vol=2., per="vittorie, gran finale, il piatto che arriva in tavola")
def trionfo(q):
    for i, t, (f, a) in q.battiti():
        for k in range(4): q.suona(Z.insieme([q.nota(f, 62), q.nota(a[1], 66), q.nota(a[2], 69)], .12, "archi", .006, .05, 3), t + k * S16, .26 if k else .36, .2); q.suona(Z.rullante(i * 4 + k), t + k * S16, (.42, .12, .24, .16)[k], .1)
        if i % 2 == 0: q.suona(Z.timpano(nome(q.nota(f if i % 4 == 0 else a[2], 43))), t, .62)
        if i % 4 == 0: L = min(2.2, q.d - t + .1); q.suona(S.ottoni([nome(m) for m in [q.nota(f, 43)] + q.voci(a, 60)], L), t, .55); q.suona(Z.insieme(q.voci(a, 66), L, "coroA", .12, .4, 5, 11, 24), t, .40)
        if i % 8 == 0: q.suona(Z.piatti(2.2), t, .55)
    for t, d, m, _ in q.mel: q.suona(S.ottoni([nome(q.alto(m, 5)), nome(q.alto(m, 4))], max(.14, d * .95)), t, .75, 0, True)


@umore("minore", 1., per="sigle, elenchi, numeri, futuro: la voce 8 bit di casa")
def ottobit(q):
    for i, t, (f, a) in q.battiti(S16):
        A = q.voci(a, 64); q.suona(Z.bit(A[i % 3] + (12 if i % 4 == 3 else 0), .10, "impulso"), t, .22, -.3, mano=0)
        if i % 2 == 0: q.suona(Z.bit(q.nota(f, 45) + (12 if i % 4 == 2 else 0), .2, "triangolo"), t, .55, mano=0)
        if i % 4 == 0: q.suona(S.cassa() if i % 8 == 0 else Z.bit_rumore(.12, 4, i), t, .45 if i % 8 == 0 else .34, mano=0)
        q.suona(Z.bit_rumore(.03, 2, i), t, .10, .3, mano=0)
    for t, d, m, _ in q.mel: q.suona(Z.bit(q.alto(m, 5), max(.1, d * .85), "quadra", 1.), t, .42, .15, True, 0)


# ------------------------------------------------------------------ un pezzo finito
SALA = dict(roma=(2.4, .28), tragico=(2.8, .30), epico=(2., .22), mistero=(3., .38), meraviglia=(2.4, .30), trionfo=(2., .20), tenerezza=(1.8, .24), duello=(2.4, .30), noir=(1.6, .18), settecento=(1.4, .18), marcia=(1., .10), ottobit=(.5, .05), twist=(.9, .12), fuga=(.7, .10), tensione=(1.6, .16))


def riverbero(x, coda, seme=3, hi=5200):
    m = int(coda * 1.4 * SR); t = np.arange(m) / SR; r = np.random.default_rng(seme).normal(0, 1, (m, 2)) * np.exp(-6.9 * t / coda)[:, None]; r[:int(.012 * SR)] = 0; r = S.filtra(r, 220, hi, 2); r /= np.sqrt((r ** 2).sum(0)); n = 2 ** int(np.ceil(np.log2(len(x) + m))); return np.fft.irfft(np.fft.rfft(x, n, axis=0) * np.fft.rfft(r, n, axis=0), n, axis=0)[:len(x)]


def suona(umore, d, tema="mare", tono="A", forza=1., seme=0, entra="subito", esce="coda"):
    """-> (letto, tema) stereo, lunghi d + 3,5 s di coda, gia' allo stesso volume per tutti gli umori.
    entra: subito | sfuma | piano (il tema arriva dopo due battute). esce: coda (ultimo accordo che risuona) | taglio (si ferma di colpo, resta l'eco) | sfuma | sospesa (la domanda resta aperta) | giro (nessuna chiusura: il pezzo continua nel successivo o ricomincia)."""
    q = Parte(umore, d, tema, tono, forza, seme); t = np.arange(q.n) / SR; e = np.ones(q.n); c = np.ones(q.n)
    if entra == "sfuma": e *= np.clip(t / min(2., d / 3), 0, 1) ** 1.5
    if entra == "piano": c *= np.clip((t - min(4., d / 2) + .1) / .1, 0, 1)
    if esce == "sfuma": e *= np.clip((d - t) / min(2.5, d / 2), 0, 1) ** 1.3
    if esce == "taglio": e *= np.clip((d - t) / .03, 0, 1)
    letto, canto = q.letto * e[:, None], q.canto * (e * c)[:, None]
    if esce in ("coda", "sospesa"):      # le note lunghe si fermano, l'ultimo accordo e' una chiusa vera: la tonica, oppure la quinta che aspetta risposta
        z = np.clip((d + .05 - t) / .12, 0, 1)[:, None]; letto, canto = letto * z, canto * z; s = SCALE[q.scala]; g = 0 if esce == "coda" else 4; A = [s[g], s[(g + 2) % 7] + (1 if g and q.scala == "minore" else 0), s[(g + 4) % 7]]; q.letto[:] = 0; q.d += 9; T = min(d, q.n / SR - 2.4)
        corto = umore in ("furbo", "tarantella", "fuga", "marcia", "twist", "ottobit", "settecento")
        if umore == "ottobit": [q.suona(Z.bit(q.nota(m, 64), .3), T, .4, mano=0) for m in A]
        else:
            q.suona(Z.contrabbasso(q.nota(A[0], 38), .5 if corto else 2.), T, .9); v = [q.nota(m, 62) for m in A]
            if umore in ("epico", "trionfo", "marcia", "roma"): q.suona(S.ottoni([nome(m) for m in [q.nota(A[0], 43)] + v], .5 if corto else 1.7), T, .9); q.suona(Z.timpano(nome(q.nota(A[0], 43))), T, .8); q.suona(Z.piatti(2.), T, .5)
            elif corto: [q.suona(Z.pizzicato(m, .5), T, .55) for m in v]; q.suona(S.fisa([nome(m) for m in v], .16), T, .4) if umore == "tarantella" else None
            elif umore in ("dolcevita", "noir"): [q.suona(Z.vibrafono(m, 2.3), T, .3) for m in v]
            elif umore in ("malinconia", "serenata", "duello"): [q.suona(Z.chitarra(m, 2.2), T + .03 * k, .45) for k, m in enumerate(v)]
            else: q.suona(Z.insieme(v, 2.2, "archi", .04, 1.6, 4), T, .4); [q.suona(Z.piano(m, 2.2, .5), T + .012 * k, .4) for k, m in enumerate(v)]
        letto = letto + q.letto
    X = np.fft.rfft(letto, axis=0); f = np.fft.rfftfreq(len(letto), 1 / SR); letto = np.fft.irfft(X * (1 - .42 / (1 + (f / 130) ** 4))[:, None], n=len(letto), axis=0)      # i bassi un passo indietro: dal telefono non si sentono e rubano posto agli altri
    coda, quanta = SALA.get(umore, (1.2, .14)); letto, canto = letto + riverbero(letto, coda) * quanta, canto + riverbero(canto, coda, 5) * quanta * 1.2
    w = int(.1 * SR); m = (letto + canto)[:int(d * SR)]; p = S.filtra(m, 180, 9000, 1); a = np.convolve((p ** 2).mean(1), np.ones(w) / w, "same"); a = a[a > a.max() / 300]; k = 10 ** ((-20 + UMORI[umore][4] - 10 * np.log10(a.mean() + 1e-12)) / 20) * forza; return letto * k, canto * k


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        for n, u in UMORI.items(): print(f"{n:13s} {u[5]}")
        print("\ntemi pronti: " + ", ".join(TEMI))
    else: d = float(a[3]) if len(a) > 3 else 8.; l, c = suona(a[0], d, a[1] if len(a) > 1 else "mare", a[2] if len(a) > 2 else "A"); S.finisci(l + c, a[4] if len(a) > 4 else f"/tmp/{a[0]}.wav", -16.)
