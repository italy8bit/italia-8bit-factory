"""Musica originale, effetti e voce di "The Italian Goodbye": 15 battute da 2 s a 120 BPM.
La musica fa la spalla comica: suona, si interrompe sulle battute, tace quando lei si confida, riparte.
  0-1,5 tarantella, si inceppa | 3-5,75 pizzicato furbo | 6 fanfara e tre rintocchi | 8-10,25 polchetta della tavola | 10,5-13 solo tic tac e plop |
  14 accordo di speranza | 15 la porta sbatte: silenzio | 17 tremolo pianissimo | 18,5 colpo d'orchestra | 20,5-23,4 serenata, grilli | 25,5-28 torna la tarantella | 28 porta, silenzio | 29,5 interruttore e levare.
Regola fissa: VOCE > MUSICA > EFFETTI. La musica scende di altri 8 dB quando qualcuno parla."""
import os, wave
import numpy as np
from manifesto import suono as S
SR, B, T3 = S.SR, S.BATT, S.BATT / 3
QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
hz = S.hz


# ------------------------------------------------------------------ strumenti di questo film
def pizz(n, d=.5, g=1.): return S.corda(hz(n), d, .72, .19, 2.6) * g


def fisa(note, d, forte=1.):
    """Organetto: ance un po' scordate tra loro, attacco morbido, mantice che respira."""
    t = S.tempo(d); y = np.zeros(len(t))
    for j, n in enumerate(note):
        for det, a in ((.9955, .8), (1., 1.), (1.0052, .8)): f = hz(n) * det; y += a * sum(np.sin(2 * np.pi * f * k * t + j * 1.7 + k) * c for k, c in ((1, 1), (2, .62), (3, .5), (4, .28), (5, .2), (6, .12), (8, .06)) if f * k < 9000)
    return y / (len(note) * 3.4) * S.busta(len(t), .012, min(.06, d * .4)) * (1 + .06 * np.sin(2 * np.pi * 5.6 * t)) * forte


def ottoni(note, d, forte=1.):
    """Ottoni di cartone: si aprono in un attimo e poi calano."""
    t = S.tempo(d); y = np.zeros(len(t))
    for j, n in enumerate(note):
        f = hz(n)
        for k in range(1, 15):
            if f * k < 10000: y += np.sin(2 * np.pi * f * k * t * (1 + .0012 * (j % 3 - 1)) + j) / k * np.clip((t * 26 - k * .09) * 1.1, 0, 1) * np.exp(-t * (.8 + .28 * k))
    return np.tanh(y / len(note) * 1.5) * S.busta(len(t), .006, .09) * forte


def orchestra(d=1.1):
    """Il colpo d'orchestra delle telenovele: accordo diminuito su cinque ottave, timpano e piatto."""
    y = ottoni("F#2 C3 F#3 A3 C4 D#4 F#4 A4 C5 D#5".split(), d, 1.2); t = S.tempo(d); y += .8 * np.sin(2 * np.pi * np.cumsum(66 + 34 * np.exp(-t * 20)) / SR) * np.exp(-t * 4.2); return (y + S.filtra(S.rumore(d, 31), 2500, 11000, 1) * np.exp(-t * 7) * .3) * S.busta(len(t), .002, .2)


def tictac(alto=True): t = S.tempo(.09); f = 2100 if alto else 1500; return (np.sin(2 * np.pi * f * t) * np.exp(-t * 95) + .6 * np.sin(2 * np.pi * f * 1.52 * t) * np.exp(-t * 130) + S.filtra(S.rumore(.09, 7), 2500, 9000, 2) * np.exp(-t * 320) * .7) * S.busta(len(t), .0006, .02)
def plop(n): t = S.tempo(.16); f = hz(n) * (.62 + .38 * np.clip(t / .035, 0, 1) ** .6); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26) * S.busta(len(t), .003, .03)
def schiocco(seme=0): t = S.tempo(.12); return (S.filtra(S.rumore(.12, 60 + seme), 1400, 3600, 2) * np.exp(-t * 70) * 1.5 + np.sin(2 * np.pi * 1750 * t) * np.exp(-t * 90) * .35) * S.busta(len(t), .0008, .02)
def scatto(seme=0): t = S.tempo(.05); return (S.filtra(S.rumore(.05, 80 + seme), 1800, 9000, 2) * np.exp(-t * 260) + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 170) * .5) * S.busta(len(t), .0004, .01)


def sbatte(d=.9, forte=1.):
    """Porta di legno che sbatte: aria, colpo, legno che risuona, serratura."""
    t = S.tempo(d); y = np.tanh(1.7 * np.sin(2 * np.pi * np.cumsum(52 + 75 * np.exp(-t * 32)) / SR) * np.exp(-t * 11)); y += S.filtra(S.rumore(d, 11), 90, 1500, 1) * np.exp(-t * 34) * 1.5
    y += sum(a * np.sin(2 * np.pi * f * t + f) * np.exp(-t * q) for f, a, q in ((172, .5, 20), (311, .34, 26), (468, .2, 34), (747, .12, 46))); k = int(.055 * SR); c = scatto(3) * .5; y[k:k + len(c)] += c; return y * S.busta(len(t), .0008, .1) * forte


def persiana(seme=0): t = S.tempo(.16); return (S.filtra(S.rumore(.16, 20 + seme), 500, 3800, 2) * np.exp(-t * 75) * 1.3 + sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * 48) for f, a in ((410 + 23 * seme, .5), (760 + 31 * seme, .3)))) * S.busta(len(t), .0006, .03)


def mazzo_chiavi(d=.6, colpi=9, seme=0, cade=False):
    """Chiavi che tintinnano; cade = una manciata tutta insieme e il rimbalzo."""
    r = np.random.default_rng(500 + seme); y = np.zeros(int((d + .4) * SR)); quando = np.sort(r.uniform(0, d, colpi)) if not cade else np.concatenate([[0, .012, .021], .13 + np.array([0, .014]), [.21]])
    for i, q in enumerate(quando): t = S.tempo(.32); f0 = r.uniform(3300, 5200); x = sum(a * np.sin(2 * np.pi * f0 * m * t + i) * np.exp(-t * z) for m, a, z in ((1, 1, 22), (1.41, .7, 30), (1.93, .5, 38), (2.37, .3, 48))) * S.busta(len(t), .0006, .05) * r.uniform(.5, 1) * (1 if not cade or i < 3 else .5); j = int(q * SR); y[j:j + len(x)] += x
    return y * .45


def grilli(d, seme=0):
    """Notte d'estate: due grilli che si rispondono."""
    r = np.random.default_rng(700 + seme); y = np.zeros((int(d * SR), 2))
    for f, giro, sf, pan in ((4350, .5, .06, .25), (4790, .75, .31, .8)):
        a = sf
        while a < d - .15:
            for k in range(3): t = S.tempo(.028); x = np.sin(2 * np.pi * f * t) * np.sin(np.pi * t / .028) ** 1.5; i = int((a + k * .043) * SR); y[i:i + len(x), 0] += x * (1 - pan); y[i:i + len(x), 1] += x * pan
            a += giro + r.uniform(-.012, .012)
    return y


def voce_ospite(nome, da=0., a=None):
    """Un "Ciao!" di chi sta attorno (voci inventate, manifesto/voci/ospiti)."""
    y = leggi(os.path.join(QUI, "voci", "ospiti", nome + ".wav"))[int(da * SR):None if a is None else int(a * SR)].copy(); k = int(.03 * SR); y[-k:] *= np.linspace(1, 0, k); return y


def leggi(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768


def frena(x, t0, d=.4):
    """Il disco che si inceppa: dal secondo t0 il nastro rallenta fino a fermarsi, il suono scivola giu'."""
    n = len(x); y = x.copy(); i0, k = int(t0 * SR), int(d * SR); u = np.arange(k) / k; pos = i0 + k * (u - u * u / 2) / 1.; j = pos.astype(int); q = (pos - j)[:, None]; y[i0:i0 + k] = (x[j] * (1 - q) + x[j + 1] * q) * (1 - u[:, None] ** 3); return y


# ------------------------------------------------------------------ partitura
def tarantella(m, bt, t0, giri, forte=1., cresce=0., levare=False):
    """giri: [(basso, accordo, [tre note o None])], uno per battito. Um-pa-pa di organetto, mandolino, tamburello."""
    for i, (b, acc, mel) in enumerate(giri):
        t = t0 + i * B; g = forte * (1 + cresce * i / max(1, len(giri) - 1)); solo = levare and i == 0
        if solo: g *= .62
        else:
            m.metti(S.basso(hz(b), .24, .5), t, .62 * g); bt.metti(S.cassa(), t, .6 * g)
            for k in (1, 2): m.metti(fisa(acc.split(), T3 * .72), t + k * T3, .5 * g, -.25)
        for k, n in enumerate(mel):
            if n: L = 2 if k == 0 and mel[1] is None else 1; m.metti(S.corda(hz(n), .7, 1.05), t + k * T3, .52 * g, .22); m.metti(S.corda(hz(n) * 2, .5, .9), t + k * T3, .16 * g, .4); m.metti(fisa([n], T3 * L * .86), t + k * T3, .24 * g, -.1)
        for k in range(3): bt.metti(S.tamburello(i * 3 + k), t + k * T3, (.30 if k == 0 else .15) * g, .35)
        if i % 2: bt.metti(S.battimani(i), t, .34 * g)


def piste(f):
    D = f["durata"]; N = lambda: S.Nastro(D); festa, bfesta, piz, pad, hit, bat, amb, fx = (N() for _ in range(8))
    # 29,5 -> 1,5  tarantella in La minore (il levare parte con l'interruttore: il giro e' continuo)
    tarantella(festa, bfesta, 29.5, [("E2", "G#3 B3 D4", ["E5", "F5", "G#5"]), ("A2", "A3 C4 E4", ["A5", None, "C6"]), ("E2", "G#3 B3 E4", ["B5", None, "G#5"]), ("D2", "A3 D4 F4", ["A5", "G5", "F5"]), ("E2", "G#3 B3 D4", ["E5", None, "E5"])], levare=True)
    # 3 - 5,75  pizzicato furbo, schiocchi di dita
    for t, n in ((3.0, "A2"), (3.5, "E3"), (3.75, "D#3"), (4.0, "D3"), (4.5, "C3"), (4.75, "B2"), (5.0, "A2"), (5.25, "C3"), (5.5, "E3")): piz.metti(pizz(n), t, .95, -.12); piz.metti(S.basso(hz(n), .16, .2), t, .30)
    for t in (3.5, 4.5, 5.5): bat.metti(schiocco(int(t)), t, .30, .35)
    for t, n in ((3.25, "C5"), (4.25, "A4"), (5.25, "E5")): piz.metti(pizz(n, .35), t, .34, .4)
    # 5,5 - 6  rullo, poi la fanfara e i tre piani che si accendono
    for i in range(10): bat.metti(S.tamburello(200 + i), 5.5 + i * .05, .07 + .028 * i, .1)
    hit.metti(S.rincorsa(.5), 5.5, .34); hit.metti(ottoni("A2 E3 A3 C#4 E4 A4".split(), .62), 6.0, .95); hit.metti(ottoni("C#5 E5 A5".split(), .5), 6.0, .34); bat.metti(S.cassa(1.2), 6.0, .8); hit.metti(S.onda_piatto(1.6), 6.0, .30); hit.metti(ottoni("A3 C#4 E4".split(), .2), 6.375, .42)
    for i, (t, n) in enumerate(((6.75, "A5"), (7.0, "C#6"), (7.25, "E6"))): hit.metti(S.campanella(hz(n), 1.3, 1.3), t, .40, (-.3, 0, .3)[i]); hit.metti(ottoni([("A3", "C#4", "E4")[i]], .2), t, .30); bat.metti(S.cassa(.8), t, .3)
    hit.metti(S.luccichio("E5 A5 B5 C#6 E6 A6".split(), .07, .5), 7.4, .15); fx.metti(S.soffio(.75, 300, 4200, 1), 7.25, .55)
    # 8 - 10,25  polchetta della tavola in Re
    for i, (b, acc) in enumerate((("D2", "F#3 A3 D4"), ("A2", "G3 A3 C#4"), ("D2", "F#3 A3 D4"), ("G2", "G3 B3 D4"), ("A2", "G3 A3 C#4"))):
        t = 8 + i * B; piz.metti(S.basso(hz(b), .2, .45), t, .5); piz.metti(fisa(acc.split(), .15), t + .25, .52, -.25); bat.metti(S.cassa(.8), t, .42); bat.metti(S.tamburello(i), t + .25, .22, .35)
    for t, n, d in ((8.0, "F#5", .25), (8.25, "A5", .25), (8.5, "G5", .25), (8.75, "E5", .25), (9.0, "F#5", .25), (9.25, "D5", .25), (9.5, "B4", .25), (9.75, "C#5", .25), (10.0, "E5", .4)): piz.metti(S.corda(hz(n), .6, 1.), t, .46, .22); piz.metti(fisa([n], d * .7), t, .16, -.1)
    # 10,5 - 13  nessuno si muove: tic tac, un plop e un tintinnio per piatto
    for i in range(11): fx.metti(tictac(i % 2 == 0), 10.5 + i * .25, .50 if i % 2 == 0 else .30, .45)
    for i, (t, n) in enumerate(zip((10.75, 11.625, 11.75, 12.75, 12.875, 13.0), ("D5", "E5", "F#5", "A5", "B5", "D6"))): fx.metti(plop(n), t, .72, (i % 3 - 1) * .3); fx.metti(S.ceramica(.5), t + .05, .24, (i % 3 - 1) * .3)
    # 13,1 - 15  atto secondo: accordo di speranza, chiavi
    hit.metti(ottoni("D3 A3 D4".split(), .22), 13.25, .5); hit.metti(ottoni("D3 A3 D4".split(), .22), 13.5, .4); hit.metti(S.rincorsa(.5), 13.5, .2)
    pad.metti(S.tappeto("G3 D4 A4 B4 F#5".split(), 1.05, 3600, .05, .06), 14.0, .85); piz.metti(S.basso(hz("G2"), .9, .3), 14.0, .6); bat.metti(S.cassa(), 14.0, .55); fx.metti(S.soffio(.5, 500, 3000, 5), 13.9, .3)
    for i, n in enumerate("G4 B4 D5 F#5 A5 B5 D6 F#6".split()): hit.metti(S.campanella(hz(n), .9, .9), 14 + i * .125, .20 + .012 * i, -.4 + i * .11)
    fx.metti(mazzo_chiavi(.5, 11, 1), 14.35, .95, -.35)
    # 15  sbatte la porta. Poi passi di contrabbasso
    fx.metti(sbatte(.9), 15.02, 1.0); bat.metti(S.cassa(1.2), 15.0, .5)
    for t, n in ((15.5, "E3"), (16.0, "D#3"), (16.5, "D3"), (16.875, "C#3")): piz.metti(pizz(n), t, .85, -.1); piz.metti(S.basso(hz(n) / 2, .2, .3), t, .4)
    # 17 - 18,2  il sussurro
    pad.metti(S.tremolo(hz("B4"), 1.25, .55, .0625, 1), 17.0, .15, -.4); pad.metti(S.tremolo(hz("C5"), 1.25, .55, .0625, 2), 17.0, .13, .4); [bat.metti(S.cassa(.6), t, .20) for t in (17.0, 17.5, 18.0)]
    # 18,5  "NO!"
    hit.metti(orchestra(.9), 18.5, 1.25); fx.metti(mazzo_chiavi(.3, 6, 3, cade=True), 18.9, .80, -.3)
    # 19 - 20  il pettegolezzo: pizzicato veloce, sedie
    for i, n in enumerate("E3 G3 B3 E4 D4 B3 G3 F#3".split()): piz.metti(pizz(n), 19.0 + i * .125, .62, -.15 + .3 * (i % 2));
    for t in (19.0, 19.5): piz.metti(S.basso(hz("E2"), .2, .4), t, .5); bat.metti(S.cassa(.8), t, .42)
    bat.metti(schiocco(1), 19.25, .3, .3); bat.metti(schiocco(2), 19.75, .3, .3); fx.metti(persiana(5), 19.33, .70, .2); fx.metti(persiana(7), 19.38, .60, -.2)
    # 20 - 23,4  si vola fuori: serenata e grilli
    fx.metti(S.soffio(.8, 280, 3600, 2), 19.95, .6); hit.metti(ottoni("D3 F#3 A3".split(), .22), 20.25, .4); hit.metti(ottoni("D3 F#3 A3".split(), .22), 20.5, .32)
    for t, a, b, d in ((21.0, "D3 A3 D4 F#4", "D2", 1.0), (22.0, "D3 G3 B3 E4", "G2", .5), (22.5, "C#3 G3 A3 E4", "A2", .85)): pad.metti(S.tappeto(a.split(), d + .3, 1800, .12, .35), t, .62); piz.metti(S.basso(hz(b), d * .9, .15), t, .5); bat.metti(S.cassa(.7), t, .34)
    for t, n, d in ((20.75, "A4", .25), (21.0, "F#5", .75), (21.75, "E5", .25), (22.0, "D5", .5), (22.5, "C#5", .25), (22.75, "E5", .6)): pad.metti(S.tremolo(hz(n), d, .85, .0625, int(t)), t, .34, .3)
    amb.metti(grilli(7.45), 20.5, .20); fx.metti(S.soffio(.6, 350, 3000, 3), 22.95, .5)
    # 24,5  la luce sulla porta; 25,25 il contrabbasso commenta
    fx.metti(scatto(1), 24.5, 1.5, .3); hit.metti(S.campanella(hz("E6"), 1.2, 1.2), 24.52, .20, .3); piz.metti(pizz("A2", .6), 25.25, .95); piz.metti(S.basso(hz("A2"), .2, .3), 25.25, .34)
    # 25,5 - 28  ciao ciao ciao: torna la tarantella in Do, una persiana per ogni finestra
    tarantella(piz, bat, 25.5, [("C2", "G3 C4 E4", ["E5", None, "G5"]), ("F2", "A3 C4 F4", ["A5", None, "C6"]), ("G2", "G3 B3 D4", ["B5", "A5", "G5"]), ("C2", "G3 C4 E4", ["C6", "D6", "E6"]), ("G2", "G3 B3 F4", ["F6", "E6", "D6"])], .72, .5)
    for i, t in enumerate((25.5, 25.79, 26.51, 26.97, 27.22)): fx.metti(persiana(i), t + .06, 1.15, (-.5, 0, .5, -.55, .55)[i]); hit.metti(S.campanella(hz(("C5", "E5", "G5", "C6", "E6")[i]), .8, .8), t + .02, .20, (-.5, 0, .5, -.55, .55)[i])
    # 28  la porta di casa; 29,5 l'interruttore
    fx.metti(sbatte(.8, 1.3), 28.0, 1.0); bat.metti(S.cassa(1.2), 28.0, .5); fx.metti(scatto(2), 29.46, 1.6); fx.metti(scatto(5), 29.5, 2.6)
    festa.b = frena(festa.b, 1.5, .3) * (1 - _dentro(D, [(1.9, 29.4)]))[:, None]; bfesta.b = frena(bfesta.b, 1.5, .3) * (1 - _dentro(D, [(1.9, 29.4)]))[:, None]
    return dict(festa=festa, bfesta=bfesta, piz=piz, pad=pad, hit=hit, bat=bat, amb=amb, fx=fx)


def _dentro(D, tratti, sale=.01, scende=.01):
    """1 dentro i tratti [(da, a)], 0 fuori, con salita e discesa in secondi."""
    t = np.arange(int(round(D * SR))) / SR; o = np.zeros(len(t))
    for a, b in tratti:
        for g in (-D, 0, D): o = np.maximum(o, np.clip(np.minimum((t + g - a + sale) / sale, (b + scende - t - g) / scende), 0, 1))
    return o


# ------------------------------------------------------------------ voce
#        stanza  eco    lontano  pan   guadagno: come suona ogni battuta
PRESA = {"01": (.16, 0, 0, 0, 0), "02": (0, 0, 0, 0, 1.0), "03": (.03, 0, 0, 0, .5), "04": (.20, 0, 0, 0, 0), "05": (.20, 0, 0, 0, 0), "06": (.10, 0, 0, 0, 0), "07": (0, 0, 0, 0, 1.5), "08": (.20, 0, 0, 0, 0), "10": (.08, 0, 0, .06, 0),
         "11": (0, 0, 0, -.28, 1.0), "12": (.14, 0, 0, .05, 0), "13": (.20, 0, 0, 0, 0), "14": (.10, .34, 1, .10, .5), "15": (.03, 0, 0, 0, .5), "17": (.12, .10, 0, 0, 0), "18": (.02, 0, 0, 0, 1.0)}


def comprimi(y, soglia=-22., rapporto=2.6, att=.006, ril=.12):
    """Compressore dolce: avvicina i sussurri alle urla senza schiacciare la recitazione."""
    n = int(.002 * SR); k = len(y) // n + 1; p = np.pad(y, (0, k * n - len(y))).reshape(k, n); d = 20 * np.log10(np.sqrt((p ** 2).mean(1)) + 1e-6); e = np.zeros(k); x = -90.
    ca, cr = np.exp(-.002 / att), np.exp(-.002 / ril)
    for i, v in enumerate(d): c = ca if v > x else cr; x = c * x + (1 - c) * v; e[i] = x
    g = -np.maximum(0, e - soglia) * (1 - 1 / rapporto); return y * 10 ** (np.interp(np.arange(len(y)), np.arange(k) * n + n / 2, g) / 20)


def dolci_esse(y, tetto=-10.):
    """De-esser: sopra i 4,5 kHz niente supera le vocali meno 10 dB, cosi' le S non tagliano. Le vocali non si toccano."""
    alta = S.filtra(y, 4500, 0, 2); n = int(.001 * SR); k = len(y) // n + 1; liv = lambda x: 10 * np.log10((np.pad(x, (0, k * n - len(x))).reshape(k, n) ** 2).mean(1) + 1e-10)
    v = liv(S.filtra(y, 150, 4000, 2)); v = 10 * np.log10(np.convolve(10 ** (v / 10), np.ones(10) / 10, "same")); rif = np.percentile(v[v > v.max() - 40], 85); e = np.convolve(10 ** (liv(alta) / 10), np.ones(5) / 5, "same"); e = 10 * np.log10(e + 1e-10); g = -np.maximum(0, e - rif - tetto) * .85
    h = np.hanning(17); g = np.convolve(np.minimum(np.minimum(g, np.roll(g, 3)), np.roll(g, -3)), h / h.sum(), "same"); return y - alta + alta * 10 ** (np.interp(np.arange(len(y)), np.arange(k) * n + n / 2, g) / 20)


def presenza(y, basso=0.):
    """Un filo d'aria sulle consonanti e, per le confidenze, piu' corpo in basso (microfono vicino)."""
    X = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR) + 1e-9; g = 1 / np.sqrt(1 + (85 / f) ** 6) * (1 + .32 * np.exp(-(np.log2(f / 4200) / .8) ** 2)) * (1 + basso * np.exp(-(np.log2(f / 190) / .7) ** 2)) * (1 - .18 * np.exp(-(np.log2(f / 420) / .5) ** 2)); return np.fft.irfft(X * g, n=len(y))


def recitata(f):
    """Le battute al loro posto. Torna (voce asciutta, voce con la sua stanza) e i tratti in cui qualcuno parla."""
    D = f["durata"]; V = f["_voce"]; asc, stanza, eco = S.Nastro(D), S.Nastro(D), S.Nastro(D); tratti = []
    for n, b in V["battute"].items():
        y = leggi(os.path.join(QUI, "voci", "italian_goodbye", n + ".wav")); st, ec, lon, pan, g = PRESA[n]; y = dolci_esse(comprimi(presenza(y, .5 if n in ("02", "07", "18") else 0)));
        if lon: y = S.filtra(y, 240, 6500, 1)
        k = 10 ** (g / 20); asc.metti(y, b["da"], k, pan); stanza.metti(y, b["da"], k * st, pan); eco.metti(y, b["da"], k * ec, pan); W = b["parole"]; ini = W[0]["da"]
        for w, dopo in zip(W, W[1:] + [None]):
            if dopo is None or dopo["da"] - w["a"] > .3: tratti.append((ini - .06, w["a"] + .02)); ini = dopo and dopo["da"]
    r = stanza.sala(.9, 21, 5200) * 1.0 + eco.eco(.25, .5, 3, 3000) + eco.sala(1.9, 22, 3600) * .8; return asc.b, r, tratti


def ospiti(D):
    """La famiglia e i vicini: tutti dicono solo "Ciao!"."""
    m = S.Nastro(D)
    for nome, t, g, pan in (("nonnina", 29.56, .8, -.55), ("zio", 29.62, .9, .6), ("cugina", 29.74, .7, .3), ("nonno", 29.86, .8, -.3), ("ragazzo", .12, .55, .5), ("zio", .62, .5, .6), ("nonnina", 1.0, .5, -.55),
                            ("zio", 26.06, .75, -.5), ("nonno", 26.28, .6, .1), ("ragazzo", 26.75, .6, .5), ("cugina", 27.2, .6, .55), ("nonnina", 27.45, .6, -.5)):
        m.metti(voce_ospite(nome), t, g, pan)
    x = m.b + m.sala(.8, 23, 5000) * .35; x[:] = frena(x, 1.5, .3); x *= (1 - _dentro(D, [(1.9, 25.9)]) * 1.0)[:, None]; return x * (1 - _dentro(D, [(28.0, 29.5)]))[:, None]


# ------------------------------------------------------------------ banco
def rms(x, dove=None):
    """Volume in dB di quello che si sente, solo dove serve."""
    y = S.filtra(x, 180, 9000, 1); y = y if dove is None else y[dove]; return 10 * np.log10((y ** 2).mean() * 2 + 1e-12)


def banco(f):
    """Le piste gia' pesate: voce, musica, effetti. Musica 9 dB sotto la voce (17 quando si parla), effetti sotto la musica."""
    D = f["durata"]; p = piste(f); asc, stz, tratti = recitata(f); parla = _dentro(D, tratti, .09, .22); a = _dentro(D, tratti, .001, .001) > .5
    mus = p["festa"].b + p["bfesta"].b + p["piz"].b + p["pad"].b + p["hit"].b + p["bat"].b; mus = mus + p["hit"].sala(1.5, 4) * .22 + p["pad"].sala(2.0, 5) * .35 + p["piz"].sala(.7, 6) * .10 + p["pad"].eco(.375, .35, 3) * .25
    x = p["fx"].b + p["fx"].sala(1.1, 7) * .16; o = ospiti(D); q = p["amb"].b; aria = S.filtra(np.random.default_rng(9).normal(0, 1, asc.shape), 120, 1400, 1)      # l'aria della stanza: il silenzio non e' mai zero
    silenzio = _dentro(D, [(1.95, 2.95), (28.35, 29.44)], .12, .02); mus *= (1 - silenzio)[:, None]
    voce = asc + stz; lv = rms(asc, a); aria *= 10 ** ((lv - 50 - rms(aria)) / 20); suona = np.abs(S.filtra(mus, 180, 9000, 1)).max(1); w = int(.1 * SR); att = np.convolve(suona, np.ones(w) / w, "same") > .02
    gm = 10 ** ((lv - 9 - rms(mus, att)) / 20); ge = gm * .95; go = 10 ** ((lv - 12 - rms(o, np.abs(o).max(1) > .02)) / 20)
    forte = _dentro(D, [(14.96, 15.4), (18.46, 18.95)], .01, .1)      # la porta sul "NOW" e l'orchestra sul "NO!" sono parte della battuta: li' la musica scende di meno
    giu = 10 ** (-(8 - 5 * forte) * parla / 20)[:, None]; giuE = 10 ** (-(9 - 6 * forte) * parla / 20)[:, None]
    return dict(voce=voce, musica=mus * gm * giu, effetti=(x * ge) * giuE + q * gm * giu + aria, ospiti=o * go * 10 ** (-4 * parla / 20)[:, None]), a, lv


def suona(f):
    P, a, lv = banco(f); q = {k: rms(v, a) for k, v in P.items()}; print("mentre si parla: " + ", ".join(f"{k} {v - lv:+.1f} dB" for k, v in q.items())); return sum(P.values())
