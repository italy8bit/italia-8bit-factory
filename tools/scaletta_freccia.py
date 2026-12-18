"""Scaletta di "La freccia, questa sconosciuta" (18/12/2026, PROVA): tempi veri dalla voce approvata (B2 veloce).

    python3 -m tools.voce_la_freccia battute   -> output/la_freccia/voce/NN.wav + battute.json (una volta)
    python3 -m tools.scaletta_freccia          -> stampa la scaletta + output/la_freccia/voce_scaletta.wav

La sequenza SEQ mette in fila battute (numeri), pause (secondi) e tagli di inquadratura ("id" = taglio adesso,
("id", dt) = taglio dt secondi dopo l'inizio della prossima battuta). Il totale si porta a DURATA allungando la tenuta
finale (occhiolino), così l'ultimo fotogramma torna sulla posa del primo (loop).
"""
from __future__ import annotations

import json
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOCE = os.path.join(ROOT, "output", "la_freccia", "voce")
DURATA = 90.0
SR = 24000

# inquadrature: id -> (scena, descrizione, luogo, chi si vede)
INQ = {
    "1a": (1, "Alex mezzobusto, sbuffa", "auto", "A"),
    "1b": (1, "due in macchina", "auto", "AS"),
    "1c": (1, "Spicchio, furba", "auto", "S"),
    "1d": (1, "Alex mezzobusto", "auto", "A"),
    "2a": (2, "zampa sulla leva (approvato)", "leva", ""),
    "2b": (2, "spia verde che lampeggia, clic", "spia", ""),
    "2c": (2, "Spicchio", "auto", "S"),
    "2d": (2, "Alex: Capisci?", "auto", "A"),
    "3a": (3, "drone sulla rotonda", "rotonda", ""),
    "3b": (3, "dietro l'auto di Alex", "rotonda", ""),
    "3c": (3, "la gialla gira senza freccia", "rotonda", ""),
    "3d": (3, "Alex confuso: frecce + ?", "auto", "A"),
    "4a": (4, "due in macchina", "auto", "AS"),
    "4b": (4, "IMPACT: il SUV dal basso", "suv", ""),
    "4c": (4, "cerchio e griglia", "suv", ""),
    "4d": (4, "di lato mentre gira", "suv", ""),
    "4e": (4, "da dietro, frecce spente", "suv", ""),
    "4f": (4, "Spicchio", "auto", "S"),
    "4g": (4, "Alex: Capisci?", "auto", "A"),
    "5a": (5, "zampa con 10 euro dal finestrino", "suv", ""),
    "5b": (5, "il SUV se ne va", "suv", ""),
    "6a": (6, "due in macchina", "auto", "AS"),
    "6b": (6, "Alex: Capisci? + occhiolino -> loop", "auto", "A"),
}

SEQ = [
    "1a", 0.2, 0, 0.3, "1b", 1, 0.3, 2, 0.3, "1c", 3, 0.6, "1d", 4, 0.7,
    "2a", ("2b", 3.6), 5, 0.3, "2c", 6, 0.3, "2d", 7, 0.3, 8, 0.7,
    "3a", 1.5, 9, 0.3, "3b", 10, 0.3, 11, 0.3, "3c", 12, 1.0, "3d", 13, 0.7,
    "4a", 14, 0.3, 15, 0.8, ("4b", "suv"), ("4c", "Cerchi"), ("4d", "vetri"), ("4e", "ma gli"), 16, 0.4,
    "4f", 17, 0.5, "4g", 18, 0.3, 19, 0.7,
    "5a", 1.8, ("5b", "frecce"), 20, 0.7,
    "6a", 21, 0.3, "6b", 22, 0.3, 23, 0.3, 24,
]
CODA = 0.8          # tenuta minima dopo l'ultimo "Capisci?" (occhiolino e ritorno alla posa d'apertura)


def battute():
    return json.load(open(os.path.join(VOCE, "battute.json")))


def _offset(b, dt):
    """dt in secondi, oppure una parola del testo: stima per proporzione di caratteri (voce a ritmo costante)."""
    if isinstance(dt, (int, float)):
        return float(dt)
    k = b["testo"].index(dt)
    return b["durata"] * k / len(b["testo"])


def scaletta():
    """-> (tagli [(t, id)], voci [{i, inizio, fine, chi, testo, scena}], durata)."""
    B = battute()
    t, tagli, voci, attesa = 0.0, [], [], []
    for x in SEQ:
        if isinstance(x, str):
            tagli.append((round(t, 3), x))
        elif isinstance(x, tuple):
            attesa.append(x)
        elif isinstance(x, float):
            t += x
        else:
            b = B[x]
            for idd, dt in attesa:
                tagli.append((round(t + _offset(b, dt), 3), idd))
            attesa = []
            voci.append(dict(b, inizio=round(t, 3), fine=round(t + b["durata"], 3)))
            t += b["durata"]
    t += CODA
    return sorted(tagli), voci, round(t, 3)


def traccia(voci, durata=DURATA):
    import soundfile as sf
    out = np.zeros(int(round(durata * SR)), np.float32)
    for v in voci:
        x, sr = sf.read(os.path.join(VOCE, f"{v['i']:02d}.wav"), dtype="float32")
        assert sr == SR
        a = int(round(v["inizio"] * SR))
        out[a:a + len(x)] += x[: len(out) - a]
    return out


def main():
    tagli, voci, dur = scaletta()
    print(f"voce + azioni: {dur:.2f} s (formato {DURATA:.0f} s, tenuta finale {DURATA - dur + CODA:.2f} s)")
    fine = [t for t, _ in tagli[1:]] + [DURATA]
    for (t, idd), f in zip(tagli, fine):
        sc, desc, luogo, vis = INQ[idd]
        dentro = [v for v in voci if t - 0.01 <= v["inizio"] < f - 0.01]
        righe = " | ".join(f"{v['chi']}{v['i']}" for v in dentro)
        print(f"{t:6.2f}-{f:6.2f}  ({f - t:4.1f})  {idd:3s} {desc:38s} {righe}")
    import soundfile as sf
    path = os.path.join(ROOT, "output", "la_freccia", "voce_scaletta.wav")
    sf.write(path, traccia(voci), SR)
    print(path)


if __name__ == "__main__":
    main()
