"""Le schede dei personaggi fissi di Manifesto: come sono fatti da ogni lato, facce, bocche, gesti, vestiti, colori, voce, cosa fanno sempre e cosa mai.
Uso: python3 -m manifesto.cast [fiamma nonna ...]  ->  manifesto/png/cast_<nome>.png
Il volto sta in js/elementi/cast.js (VOLTI), i vestiti in VESTITI, le facce in js/elementi/facce.js. Per un personaggio nuovo: una voce in SCHEDE e il foglio esce da solo."""
from __future__ import annotations
import os, re, sys
import numpy as np
from . import colori
from .base import salva
from .fogli import nota, posa
from .font import scrivi
from .video import disegna, QUI
OUT = os.path.join(QUI, "png"); BLU = colori.ORA.scala[0]; L = 1520
COL = {"NAVY": colori.NAVY, "BLUE": colori.BLUE, "GREEN": colori.GREEN, "TOMATO": colori.TOMATO, "IVORY": colori.IVORY}
FACCE = ["neutra", "contenta", "ride", "complice", "scettica", "sorpresa", "scandalizzata", "arrabbiata", "furiosa", "triste", "colpevole", "spaventata", "stanca", "innamorata", "pensa", "fiera", "annoiata", "dorme"]
BOCCHE = [("M B P", [0, 0]), ("A", [.95, .1]), ("E", [.55, .65]), ("I", [.26, 1]), ("O", [.7, -.75]), ("U", [.34, -1])]
SCHEDE = {
    "fiamma": dict(
        titolo="FIAMMA", sotto="LA PROTAGONISTA: *CI GUARDA E CI RACCONTA TUTTO*",
        chi=["SUI TRENT'ANNI, ALTA 1,74 M", "SPIRITOSA, VELOCE, COMPLICE", "PARLA CON NOI, NON AL PUBBLICO", "DICE LA VERITÀ SOTTOVOCE", "E LE BUGIE A VOCE ALTA"],
        voce=["*FIAMMA* (VOCI/FIAMMA.WAV)", "CALDA, CAMBIA SEMPRE RITMO", "LEGGERO ACCENTO ITALIANO", "RECITA, NON LEGGE"],
        colori=[("TOMATO", "CAPELLI, LABBRA"), ("IVORY", "PELLE, ORECCHINI"), ("NAVY", "CIGLIA E SOPRACCIGLIA"), ("GREEN", "IL SUO VESTITO"), ("BLUE", "SOLO SE VUOL DIRE QUALCOSA")],
        gesti=[("CONFIDA", "confida", {}), ("NO, NO", "nono", dict(t=.62)), ("RACCONTA", "racconta", {}), ("SCANDALO", "scandalo", {}), ("ESASPERATA", "esaspera", {}), ("SI È FATTA UNA CERTA", "orologio", dict(t=.1)), ("SIGNORI E SIGNORE", "gala", dict(altezza=1.74, y=1.02)), ("SOLLIEVO", "sollievo", {})],
        vestiti=["verde", "cappotto", "mare", "righe", "lavoro", "festa"], nomi=["VERDE", "CAPPOTTO", "MARE", "RIGHE", "LAVORO", "FESTA"],
        sempre=["CASCHETTO ROSSO CON LA FRONTE LIBERA", "UN SOPRACCIGLIO CHE COMMENTA", "SGUARDO IN CAMERA QUANDO DICE LA VERITÀ", "UN GESTO PER OGNI BATTUTA, MAI DUE"],
        mai=["MAMMA MIA E CARICATURE", "CAPELLI DIVERSI DA UN VIDEO ALL'ALTRO", "SPIEGARE LA BATTUTA, URLARE A VUOTO", "DI PROFILO: I CAPELLI COPRONO IL VISO"]),
    "nonna": dict(
        titolo="LA NONNA", sotto="LA LEGGE DI CASA: *PARLA POCO E HA SEMPRE RAGIONE*",
        chi=["78 ANNI, ALTA 1,61 M PIÙ LO CHIGNON", "IMMOBILE, SOSPETTOSA, AFFETTUOSA", "NON SPIEGA: ORDINA", "DORME, MA SENTE TUTTO", "IL CIBO È IL SUO MODO DI VOLER BENE"],
        voce=["*NONNA* (VOCI/NONNA.WAV)", "BASSA, ROCA, LENTA", "FRASI DI DUE O TRE PAROLE", "LE PAUSE FANNO PIÙ PAURA DELLE URLA"],
        colori=[("TOMATO", "VESTITO A POIS"), ("IVORY", "CAPELLI, GREMBIULE"), ("BLUE", "OCCHIALI: LA SUA FIRMA"), ("NAVY", "SCARPE, SOPRACCIGLIA")],
        gesti=[("ALLORA?", "fianchi", {}), ("IL DITO", "nono", dict(t=.12)), ("CHE VUOI", "chevuoi", {}), ("FERMO LÌ", "stop", dict(altezza=1.78, y=.98)), ("ASPETTA IL SUO MOMENTO", "conte", {}), ("CHIAMA DAL BALCONE", "chiama", {}), ("VUOLE SAPERE", "racconta", {}), ("DORME, MA SENTE", "riposa", dict(q=dict(dorme=True, dito=1), seduta=.47, altezza=1.66, y=.9, giro=-14))],
        vestiti=["casa", "domenica", "notte"], nomi=["CASA", "DOMENICA", "NOTTE"],
        sempre=["OCCHIALI AZZURRI E CHIGNON", "MANI SUI FIANCHI PRIMA DI PARLARE", "SI MUOVE SOLO SE SERVE", "ARRIVA QUANDO NON DEVE"],
        mai=["DIVENTARE CATTIVA O RIDICOLA", "CORRERE", "FRASI LUNGHE", "CHIEDERE SCUSA"]),
}


def altezza_vera(n): return dict(fiamma=1.0, nonna=.93)[n] * 1.735


def scheda(n):
    S = SCHEDE[n]; altro = "nonna" if n == "fiamma" else "fiamma"; ok = set(re.findall(r"(\w+): \{ di: '\w+', ok: true", open(os.path.join(QUI, "js", "elementi", "cast.js"), encoding="utf8").read()))
    G = [("DAVANTI", 0), ("TRE QUARTI", -38), ("DI LATO", -90), ("TRE QUARTI DIETRO", -142), ("DIETRO", 180)]; nv = len(S["vestiti"]); wv = 152
    lavori = ([("figura", 214, 400, dict(chi=n, giro=g)) for _e, g in G] + [("viso", 160, 160, dict(chi=n, faccia=f, altezza=.86, y=1.445)) for f in FACCE] + [("figura", 180, 236, dict(chi=n, gesto=g, altezza=1.36, y=1.12) | o) for _e, g, o in S["gesti"]]
              + [("viso", 104, 104, dict(chi=n, bocca=b, altezza=.44, y=1.36)) for _e, b in BOCCHE] + [("figura", wv, 270, dict(chi=n, vestito=v, giro=-16, altezza=2.06, y=.95)) for v in S["vestiti"]] + [("fila", 300, 270, dict(gente=[dict(chi="fiamma"), dict(chi="nonna", gesto="fianchi")], altezza=2.06, y=.95, passo=.92))])
    R = iter([F[0][..., :3] for F, _x in disegna([dict(file="cast", nome=a, w=w, h=h, tempi=[o.pop("t", .3)], opz=o) for a, w, h, o in lavori], processi=4)])
    I = np.zeros((1744, L, 3), np.uint8); I[:] = BLU[1]; x = 16 + scrivi(I, S["titolo"], 16, 16, 44, 2, 3, glow=12); nota(I, "SCHEDA PERSONAGGIO", x + 22, 20, 2, h=13); nota(I, S["sotto"], x + 22, 42, 2, 3, h=13)
    sezione = lambda t, y, x=16: nota(I, t, x, y, 3, h=13)
    # com'e' fatta, da ogni lato
    y = 84
    for i, (e, _g) in enumerate(G): posa(I, next(R), 16 + i * 222, y); nota(I, e, 16 + i * 222 + 107, y + 406, a="c", h=11)
    X = 1150; sezione("CHI È", y, X)
    for i, r in enumerate(S["chi"]): nota(I, r, X, y + 24 + i * 19, 2, 3, h=11)
    sezione("VOCE", y + 136, X)
    for i, r in enumerate(S["voce"]): nota(I, r, X, y + 160 + i * 19, 2, 3, h=11)
    sezione("COLORI", y + 252, X)
    for i, (c, t) in enumerate(S["colori"]): q = y + 276 + i * 28; I[q:q + 20, X:X + 34] = BLU[5]; I[q + 1:q + 19, X + 1:X + 33] = [int(COL[c][k:k + 2], 16) for k in (0, 2, 4)]; nota(I, c, X + 44, q + 5, 3, h=11); nota(I, t, X + 118, q + 5, 2, h=11)
    # facce
    y = 520; sezione("LE FACCE", y); nota(I, 'NELLA REGIA SI CHIAMANO COSÌ: "FACCIA": "SCETTICA"', L - 16, y + 2, 2, a="d", h=10)
    for i, f in enumerate(FACCE): a, b = 16 + i % 9 * 166, y + 24 + i // 9 * 184; posa(I, next(R), a, b); nota(I, f.upper(), a + 80, b + 164, a="c", h=11)
    # gesti
    y = 922; sezione("I SUOI GESTI", y)
    for i, (e, *_r) in enumerate(S["gesti"]): a = 16 + i * 187; posa(I, next(R), a, y + 24); nota(I, e, a + 90, y + 264, a="c", h=10)
    # bocche, sempre e mai
    y = 1220; sezione("LA BOCCA CHE PARLA", y)
    for i, (e, _b) in enumerate(BOCCHE): posa(I, next(R), 16 + i * 110, y + 24); nota(I, e, 16 + i * 110 + 52, y + 132, a="c", h=11)
    for X, t, c, righe in ((720, "SEMPRE", 1, S["sempre"]), (1130, "MAI", 3, S["mai"])):
        sezione(t, y, X)
        for i, r in enumerate(righe): q = y + 28 + i * 28; I[q:q + 11, X:X + 11] = colori.ORA.scala[c][3]; nota(I, r, X + 20, q, 2, h=11)
    # vestiti e altezze
    y = 1396; sezione("I VESTITI", y); nota(I, "APPROVATO = GIÀ VISTO NEI FILM. *PROPOSTA* = DECIDE GIULIO", 130, y + 2, 2, 3, h=10)
    for i, (v, e) in enumerate(zip(S["vestiti"], S["nomi"])): a = 16 + i * (wv + 8); posa(I, next(R), a, y + 24); nota(I, e, a + wv // 2, y + 300, 2, a="c", h=12); nota(I, "APPROVATO" if v in ok else "*PROPOSTA*", a + wv // 2, y + 318, 2, 3, "c", h=9)
    posa(I, next(R), L - 316, y + 24); sezione("FIAMMA E LA NONNA", y, L - 316)
    for m in (0, .5, 1, 1.5):      # le tacche dei metri accanto alle due figure
        q = y + 24 + round(135 - (m - .95) * 270 / 2.06) - (2 if m == 0 else 0); I[q:q + 1, L - 316:L - 306] = BLU[6]; nota(I, f"{m:g}".replace(".", ",") + " M", L - 322, q - 4, 2, a="d", h=9)
    if nv < 6:      # le tavole che restano libere servono alle note di scena
        X = 16 + nv * (wv + 8) + 24; sezione("IN SCENA", y + 40, X)
        for i, r in enumerate(S.get("scena", [])): nota(I, r, X, y + 70 + i * 22, 2, 3, h=11)
    return salva(I, f"{OUT}/cast_{n}.png", 2)


SCHEDE["nonna"]["scena"] = ["*DA SOLA* SI INQUADRA DAL BASSO: È UN MONUMENTO", "CON FIAMMA STA SEMPRE UN PASSO DIETRO", "PRIMA SI SENTE, POI SI VEDE", "LA LUCE SUGLI OCCHIALI = HA CAPITO TUTTO", "QUANDO DORME, IL DITO RISPONDE DA SOLO", "UNA SUA PAROLA CHIUDE LA SCENA"]

if __name__ == "__main__":
    for n in sys.argv[1:] or SCHEDE: print(scheda(n))
