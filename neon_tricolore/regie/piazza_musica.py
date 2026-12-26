"""Musica originale di "In piazza": una tarantella di 12 battute da 2 s a 120 BPM (ogni battito in tre), un pezzo diverso per ogni movimento di camera.
Mandolino solo con la luna -> tarantella in La minore dietro allo scooter -> tutto fermo per il fischietto -> si risale -> nota tenuta per la vertigine -> La MAGGIORE quando si vola."""
import numpy as np
from neon_tricolore import suono as S
B, SR = S.BATT, S.SR
# un accordo al secondo: (note del tappeto, basso)
ACC = ["A3 C4 E4|A1", "G#3 B3 E4|E1", "A3 C4 E4|A1", "A3 C4 E4|A1", "A3 D4 F4|D2", "G#3 B3 E4|E1", None, "A3 C4 E4|A1", "A3 C4 F4|F1", "B3 D4 G4|G1", "A3 C4 E4|A1", "A3 D4 F4|D2", "B3 D4 G4|G1", "G3 C4 E4|C2", "A3 D4 F4|D2", "G#3 B3 E4|E1",
       "A3 E4 A4|A1", "Bb3 D4 F4|Bb1", "G#3 D4 E4|E1", "A3 C#4 E4|A1", "A3 D4 F#4|D2", "G#3 B3 E4|E1", "A3 C#4 E4|A1", "A3 D4 F4|D2"]
# melodia: sei note al secondo (tre per battito), '.' = pausa
CANTO = {1: "E5 G#5 B5 D6 C6 B5", 2: "E5 A5 E5 C5 E5 C5", 3: "A4 B4 C5 D5 C5 B4", 4: "F5 A5 F5 D5 F5 D5", 5: "E5 D5 C5 B4 G#4 B4", 7: "A5 . G#5 A5 . .", 8: "C5 F5 A5 C6 A5 F5", 9: "D5 G5 B5 D6 B5 G5", 10: "E5 A5 E5 C5 E5 C5", 11: "D5 F5 D5 A4 D5 F5", 12: "G5 B5 G5 D5 G5 D5",
         13: "E5 G5 E5 C5 E5 G5", 14: "F5 A5 F5 D5 F5 A5", 15: "G#5 B5 G#5 E5 D5 B4", 19: "A5 C#6 E6 C#6 A5 C#6", 20: "D6 A5 F#5 A5 D6 F#6", 21: "E6 B5 G#5 B5 E6 D6", 22: "C#6 A5 E5 A5 . .", 23: "F5 . D5 E5 G#5 B5"}
PIENO = {19, 20, 21, 22}; BANDA = {2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 14, 15} | PIENO


def motorino():
    """Motore a due tempi che passa vicino, accompagna e si ferma."""
    d = 4.0; t = S.tempo(d); giri = np.interp(t, [0, .7, 1.2, 2.9, 3.5, 4.0], [62, 78, 88, 92, 48, 34]); fase = np.cumsum(giri) / SR; scoppio = np.exp(-((fase % 1) * 7)); x = np.sin(2 * np.pi * np.cumsum(giri * 2) / SR) * .5 + S.filtra(S.rumore(d, 77), 120, 1500, 2) * 1.6
    return np.tanh(x * scoppio * 2.2) * np.interp(t, [0, .5, .85, 1.3, 2.9, 3.55, 4.0], [0, .35, 1, .5, .42, .25, 0])


def fischietto(d=.38): t = S.tempo(d); return (np.sin(2 * np.pi * 2720 * t + 2.2 * np.sin(2 * np.pi * 34 * t)) + .6 * np.sin(2 * np.pi * 2840 * t)) * (.75 + .25 * np.sin(2 * np.pi * 34 * t)) * S.busta(len(t), .008, .05) * .5


def campana(f=392., d=3.2): t = S.tempo(d); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * q) for k, a, q in ((.5, .5, .9), (1, .8, 1.2), (1.19, .6, 1.6), (1.5, .35, 2.2), (2, .55, 2.0), (2.51, .3, 3.2), (2.66, .25, 3.6), (4.1, .16, 6.))) * .32


def fischio_su(d=.55): t = S.tempo(d); u = t / d; f = 480 * 2 ** (1.7 * u ** .8); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** .7 * .5


def mare(d=6.0): t = S.tempo(d); return S.filtra(S.rumore(d, 88), 180, 1500, 1) * (.45 + .4 * np.sin(2 * np.pi * t / 3.0 - 1.2)) * S.busta(len(t), .9, 1.2)


def piste(f):
    D = f["durata"]; bas, voce, bat, arp, pad, fx = (S.Nastro(D) for _ in range(6)); T3 = B / 3; colpi = []
    for s in range(24):
        if ACC[s] is None: continue
        note, b0 = ACC[s].split("|"); note = note.split(); r = S.hz(b0) * (2 if S.hz(b0) < 43 else 1); banda, pieno, teso = s in BANDA, s in PIENO, s in (16, 17, 18)
        pad.metti(S.tappeto(note, 1.45, 2700 if pieno else 2200 if teso else 1500, .3 if teso else .1, .45), s, .62 if teso else .4 if pieno else .34 if banda else .26)
        if teso:                                                    # vertigine: basso tenuto che trema, niente batteria
            bas.metti(S.basso(r, 1.02, .2 + .12 * (s - 16)), s, .5)
            for k in range(6): arp.metti(S.campanella(S.hz(note[k % 3]) * (2 + (s - 16)), .5, .4), s + k * T3, .07 + .02 * (s - 16), .5 * (-1) ** k)
        if banda or s in (1, 23):
            for k in range(2): bas.metti(S.basso(r * (1 if k == 0 else 1.5), B * .52, .75 if pieno else .55), s + k * B, .66)
            for k in range(6):                                       # um-pa-pa: gli accordi rispondono al basso
                if k % 3: [arp.metti(S.corda(S.hz(n) * 2, .3, .8, spegne=2.4), s + k * T3, .085 if pieno else .07, .4 if k % 2 else -.4) for n in note]
        if banda:
            for k in range(2): colpi.append(s + k * B); bat.metti(S.cassa(), s + k * B, .74)
            bat.metti(S.battimani(s), s + B, .36)
            for k in range(6): bat.metti(S.tamburello(s * 6 + k), s + k * T3, .30 * (1, .34, .72)[k % 3] * (1.15 if pieno else 1), .35)
            if pieno or s in (8, 9): [bat.metti(S.piatto(s * 6 + k), s + k * T3, .11, -.3) for k in (0, 2, 3, 5)]
        for k, n in enumerate(CANTO.get(s, "").split()):
            if n == ".": continue
            v = 1.1 if pieno else .8 if s in (1, 23) else .95; voce.metti(S.corda(S.hz(n), .7, 1.05), s + k * T3, .50 * v * (1.12 if k % 3 == 0 else .9), .12)
            if pieno: voce.metti(S.corda(S.hz(n) / 2, .7, .9), s + k * T3, .28, -.35)
    voce.metti(S.tremolo(S.hz("A5"), .95, .85, seme=1), 0, .34, .1)                                            # la luna
    for n, a, d in (("A4", 16, 1.0), ("Bb4", 17, 1.0), ("B4", 18, .5), ("G#5", 18.5, .5)): voce.metti(S.tremolo(S.hz(n), d, .9, seme=int(a)), a, .3 + .1 * (a - 16), .1); voce.metti(S.tremolo(S.hz(n) * 2, d, .8, seme=int(a) + 30), a, .08 + .06 * (a - 16), -.3)
    t = np.arange(bas.n) / SR; resp = np.ones(bas.n)
    for c in colpi: q = (t - c) % D; resp *= 1 - .42 * np.exp(-q * 13) * (q < 1)
    bas.b *= resp[:, None] ** .6; pad.b *= resp[:, None]
    m = lambda x, a, g, p=0.: fx.metti(x, a, g, p)
    m(S.soffio(1.0, 1800, 300, 1), .05, .3); m(S.ceramica(.5), 1.0, .25, -.2); m(S.battimani(99), 1.0, .3); bat.metti(S.cassa(), 1.0, .6); bat.metti(S.cassa(), 1.5, .5)
    m(motorino(), 2.2, .36, .1); m(S.soffio(1.0, 260, 1900, 2), 2.45, .4, -.4); m(fischietto(.36), 6.0, .30, .35); m(fischietto(.14), 6.42, .24, .35); m(S.soffio(.55, 400, 6500, 3), 6.5, .8); m(S.colpo(.6), 7.0, .75); m(S.onda_piatto(1.0), 7.0, .4)
    m(S.soffio(2.5, 220, 1700, 4), 8.0, .3); [m(S.campanella(S.hz(n), .9, .9), 12.0 + i * .018, .16, p) for i, (n, p) in enumerate((("E7", -.5), ("A6", .5), ("C7", -.2), ("B6", .3)))]; m(S.ceramica(.7), 12.0, .22)
    m(S.soffio(1.5, 200, 2200, 5), 13.2, .55); m(mare(6.4), 14.2, .16); m(S.rincorsa(2.6), 16.4, .34); m(S.colpo(), 19.0, .85); m(S.onda_piatto(), 19.0, .5); m(S.soffio(3.2, 240, 2300, 6), 19.9, .42)
    m(campana(), 21.0, .34, .3); m(campana(349.2), 21.5, .26, .3); m(campana(), 22.0, .26, .2); m(campana(349.2), 22.5, .2, .1); m(fischio_su(), 22.97, .22, -.1); m(S.soffio(1.0, 300, 3200, 7), 23.0, .4)
    return dict(bas=bas, voce=voce, bat=bat, arp=arp, pad=pad, fx=fx)


def suona(f):
    p = piste(f); v, a, x = p["voce"], p["arp"], p["fx"]; t = np.arange(v.n) / SR; aria = np.interp(t, [0, .9, 1.1, 15.6, 16.1, 18.9, 19.1, 23, 24], [.5, .5, .16, .16, .55, .55, .24, .24, .5])[:, None]
    stretto = np.interp(t, [0, 13.55, 13.8, 14.45, 14.75, 24], [0, 0, 1, 1, 0, 0])[:, None]                       # nel sottoportico la musica si chiude, sul mare si riapre
    m = p["bas"].b + p["pad"].b + p["bat"].b + v.b * (1 - aria * .3) + a.b; m = m * (1 - stretto) + S.filtra(m, 0, 900, 2) * stretto * 1.25
    e = x.b + x.sala(1.5, 6) * .22; return m + v.eco(B * 2 / 3, .30, 3) * .42 + v.sala(2.2, 3) * aria * 1.3 + a.sala(1.6, 4) * .25 + p["pad"].sala(1.6, 5) * .12 + p["bat"].sala(.8, 8) * .06 + e * .8
