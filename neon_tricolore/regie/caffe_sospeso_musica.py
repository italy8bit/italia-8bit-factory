"""Musica originale del "Caffe' sospeso": 15 battute da 2 s a 120 BPM, ogni stacco cade sul primo battito.
La minore curioso (bar) -> mandolino solo nel vicolo -> silenzio del sorso -> LA MAGGIORE quando si sale sui tetti -> si torna al minore: il giro si chiude."""
import numpy as np
from neon_tricolore import suono as S
B = S.BATT
# per battuta: [(battito, accordo del tappeto, basso)]
ARMONIA = [
 [(0, "A3 C4 E4", "A1")], [(0, "A3 C4 E4", "A1"), (2, "G#3 B3 E4", "G#1")], [(0, "A3 C4 F4", "F1"), (2, "B3 D4 G4", "G1")], [(0, "A3 D4 F4", "D2")], [(0, "G#3 D4 E4", "E1")],
 [(0, "A3 C4 E4", "A1")], [(0, "A3 D4 F4", "D2")], [(0, "Bb3 D4 F4", "Bb1"), (2, "G#3 D4 E4", "E1")], [(0, "A3 C4 E4", "A1"), (2, "A3 C4 F4", "F1")], [(0, "B3 D4 G4", "G1"), (2, "G#3 B3 E4", "E1")],
 [(0, "A3 B3 E4", "E1"), (2, "G#3 B3 D4", "E1")], [(0, "A3 C#4 E4", "A1")], [(0, "A3 D4 F#4", "D2"), (2, "G#3 B3 E4", "E1")], [(0, "A3 C#4 E4", "A1"), (2, "A3 C#4 F#4", "F#1")], [(0, "A3 D4 F4", "D2"), (2, "G#3 D4 E4", "E1")]]
# melodia del mandolino: (battito, nota, durata in battiti, 'p' pizzico | 't' tremolo)
CANTO = {
 0: [(0, "A4", 1, "p"), (3, "C5", .5, "p"), (3.5, "D5", .5, "p")],
 1: [(0, "E5", .5, "p"), (.5, "D#5", .5, "p"), (1, "E5", .5, "p"), (1.5, "C5", .5, "p"), (2, "B4", .5, "p"), (2.5, "C5", .5, "p"), (3, "D5", .5, "p"), (3.5, "B4", .5, "p")],
 2: [(0, "C5", 1, "t"), (1, "F5", .5, "p"), (1.5, "A5", .5, "p"), (2, "G5", 1, "t"), (3, "B5", .5, "p"), (3.5, "D6", .5, "p")],
 3: [(0, "D5", .25, "p"), (.5, "F5", .25, "p"), (1, "A5", .25, "p"), (1.5, "F5", .25, "p"), (2, "G#4", .25, "p"), (2.75, "G#4", .25, "p")],
 4: [(0, "E5", .5, "p"), (.5, "F5", .5, "p"), (1, "G#5", .5, "p"), (1.5, "B5", .5, "p"), (2, "D6", 1, "t"), (3, "C6", .5, "p"), (3.5, "B5", .5, "p")],
 5: [(1, "A4", .5, "t"), (1.5, "C5", .5, "t"), (2, "E5", 1, "t"), (3, "A5", 1, "t")], 6: [(0, "F5", 1.5, "t"), (1.5, "E5", .5, "t"), (2, "D5", 1, "t"), (3, "E5", .5, "t"), (3.5, "F5", .5, "t")], 7: [(0, "Bb5", 1.5, "t"), (1.5, "A5", .5, "t"), (2, "G#5", 1.6, "t")],
 8: [(0, "A4", .5, "p"), (1, "C5", .5, "p"), (1.5, "E5", .5, "p"), (2, "A4", .5, "p"), (3, "C5", .5, "p"), (3.5, "F5", .5, "p")], 9: [(2, "E5", 1.8, "t")], 10: [(3, "E5", .25, "p"), (3.25, "F#5", .25, "p"), (3.5, "G#5", .25, "p"), (3.75, "B5", .25, "p")],
 11: [(0, "C#6", 1, "t"), (1, "B5", .5, "t"), (1.5, "A5", .5, "t"), (2, "E5", 1, "t"), (3, "A5", .5, "t"), (3.5, "B5", .5, "t")], 12: [(0, "D6", 1, "t"), (1, "C#6", .5, "t"), (1.5, "B5", .5, "t"), (2, "G#5", 1, "t"), (3, "B5", 1, "t")],
 13: [(0, "A5", 1.5, "t"), (1.5, "C#6", .5, "t"), (2, "F#5", 1, "t"), (3, "A5", 1, "t")], 14: [(0, "F5", 1, "t"), (1, "D5", 1, "t"), (2, "E5", 1.5, "t"), (3.5, "G#5", .5, "p")]}
# batteria: cassa sui battiti, battimani, tamburello (forza)
CASSA = {0: (0, 2), 1: (0, 1, 2, 3), 2: (0, 1, 2, 3), 3: (0, 1), 4: (0, 1, 2, 3), 8: (0, 2), 9: (0, 1, 2), 11: (0, 1, 2, 3), 12: (0, 1, 2, 3), 13: (0, 1, 2, 3), 14: (0, 1)}
MANI = {1: (1, 3), 2: (1, 3), 4: (1, 3), 11: (1, 3), 12: (1, 3), 13: (1, 3)}
TAMB = {1: .5, 2: .7, 4: .7, 8: .35, 9: .45, 11: 1, 12: 1, 13: 1, 14: .4}
BASSO = {0: .8, 1: 1, 2: 1, 3: .9, 4: 1, 5: .55, 6: .5, 7: .5, 8: .7, 9: .8, 10: .5, 11: 1.1, 12: 1.1, 13: 1.1, 14: .8}


def piste(f):
    D = f["durata"]; mus, voce, bat, arp, pad, fx = (S.Nastro(D) for _ in range(6)); t0 = lambda b, k=0: b * 4 * B + k * B; colpi = [t0(b, k) for b, l in CASSA.items() for k in l]
    acc = lambda b, k: [a for a in ARMONIA[b] if a[0] <= k + 1e-9][-1]
    for b in range(15):
        solo = b in (5, 6, 7); pieno = b in (11, 12, 13)
        for i, (k, note, _r) in enumerate(ARMONIA[b]): fine = ARMONIA[b][i + 1][0] if i + 1 < len(ARMONIA[b]) else 4; pad.metti(S.tappeto(note.split(), (fine - k) * B + .45, 2600 if pieno else 1500 if solo else 1900, .5 if solo else .12, .5), t0(b, k), .56 if pieno else .30 if solo else .36)
        for k8 in range(8):                                             # basso in ottavi, con il salto d'ottava
            k = k8 / 2; r = S.hz(acc(b, k)[2]) * (2 if S.hz(acc(b, k)[2]) < 43 else 1); g = BASSO[b]
            if solo or b == 10:
                if k in (0, 2): mus.metti(S.basso(r, B * 1.9, .15), t0(b, k), .5 * g)
            elif not (b == 3 and k >= 2) and not (b == 9 and k > 2) and not (b == 14 and k > 3): mus.metti(S.basso(r * (2 if k8 % 4 == 3 else 1), B * .46, .75 if pieno else .5), t0(b, k), .62 * g * (1 if k8 % 2 == 0 else .72))
        for k16 in range(16):                                           # arpeggio di campanelle in sedicesimi
            k = k16 / 4; n = acc(b, k)[1].split(); q = [n[0], n[1], n[2], n[1]][k16 % 4]; o = (2 if k16 % 8 < 4 else 4)
            if b in (0, 1, 2, 4, 8, 11, 12, 13) and not (b == 0 and k16 < 4): arp.metti(S.campanella(S.hz(q) * o / (1 if pieno else 1), .5, .5), t0(b, k), (.24 if pieno else .19) * (1 if k16 % 4 == 0 else .7), .55 * np.sin(k16 * 1.3))
        for k, n, d, m in CANTO.get(b, []):
            v = {5: .5, 6: .8, 7: .95, 3: .8, 8: .6, 9: .55, 14: .75, 0: .75}.get(b, 1.1 if pieno else .85); voce.metti(S.tremolo(S.hz(n), d * B, .9 if solo else 1.0, seme=b) if m == "t" else S.corda(S.hz(n), .9, 1.0), t0(b, k), .50 * v, .25 if solo else .12)
            if pieno: voce.metti(S.tremolo(S.hz(n) / 2, d * B, .8, seme=b + 50) if m == "t" else S.corda(S.hz(n) / 2, .8, .9), t0(b, k), .24, -.35)   # seconda voce un'ottava sotto
        for k in CASSA.get(b, ()): bat.metti(S.cassa(), t0(b, k), .5 if b in (8, 0) else .78)
        for k in MANI.get(b, ()): bat.metti(S.battimani(b * 4 + k), t0(b, k), .42)
        if b in TAMB and TAMB[b]:
            for k16 in range(16 if not (b == 9 or b == 14) else 8): bat.metti(S.tamburello(b * 16 + k16), t0(b, k16 / 4), .2 * TAMB[b] * (1 if k16 % 8 in (0, 3, 6) else .42), .35)
        if b in (0, 1, 2, 4, 11, 12, 13):
            for k8 in range(8): bat.metti(S.piatto(b * 8 + k8), t0(b, k8 / 2), .16 if k8 % 2 else .08, -.3)
    # la cassa fa respirare basso e tappeto
    t = np.arange(mus.n) / S.SR; resp = np.ones(mus.n)
    for c in colpi: q = (t - c) % D; resp *= 1 - .5 * np.exp(-q * 11) * (q < 1)
    mus.b *= resp[:, None] ** .7; pad.b *= resp[:, None]
    # effetti, uno per ogni cosa che si vede
    m = lambda x, a, g, p=0.: fx.metti(x, a, g, p)
    m(S.caffe_che_scende(1.95), .05, .50); m(S.moneta(2637, 1), 3.0, .30, .3); m(S.moneta(3322, 2), 3.5, .30, -.1); m(S.luccichio("A5 C6 F6 A6 C7 G6 B6 D7 G7".split(), .125, .8), 4.0, .17, .2)
    m(S.soffio(2.6, 300, 2600, 1), 6.6, .55); m(S.campanella(S.hz("E7"), .8, .6), 8.5, .14, -.3); m(S.soffio(2.2, 260, 2200, 2), 10.2, .38); m(S.luccichio(["E6", "B6"], .125, 1.2), 14.75, .12, .5)
    m(S.luccichio("D7 B6 G6 D6 B5 G5 E5 B4".split(), .125, .8), 18.0, .17, -.2); m(S.campanella(S.hz("E6"), 1.6, 1.6) + .7 * S.campanella(S.hz("B6"), 1.6, 1.4), 19.0, .25); m(S.ceramica(.8), 19.0, .28); m(S.sorso(), 20.52, .5); m(S.rincorsa(1.0), 21.0, .5)
    m(S.colpo(), 22.0, .8); m(S.onda_piatto(), 22.0, .5); m(S.soffio(2.8, 240, 2400, 3), 22.6, .5); m(S.colpo(.7), 24.0, .55); m(S.colpo(.7), 24.5, .6); m(S.onda_piatto(1.2), 24.5, .28); m(S.soffio(1.5, 300, 3800, 4), 26.7, .6); m(S.ceramica(1.), 29.0, .55); m(S.ceramica(.5), 29.09, .3)
    return dict(mus=mus, voce=voce, bat=bat, arp=arp, pad=pad, fx=fx)


def suona(f):
    p = piste(f); v, a, x = p["voce"], p["arp"], p["fx"]; vicolo = np.interp(np.arange(v.n) / S.SR, [0, 9.8, 11, 15.4, 16.2, 21.9, 22.1, 28, 30], [.16, .16, .5, .42, .2, .2, .24, .24, .16])[:, None]
    m = p["mus"].b + p["pad"].b + p["bat"].b + v.b * (1 - vicolo * .35) + a.b + v.eco(.375, .34, 3) * .55 + a.eco(.375, .42, 4) * .7 + v.sala(2.4, 3) * vicolo * 1.5 + a.sala(1.8, 4) * .25 + p["pad"].sala(1.6, 5) * .15
    e = x.b + x.sala(1.6, 6) * .22 + x.eco(.25, .25, 2) * .2; return m + e * .8
