"""Voci del copione finale di "Come funziona un'azienda italiana" (Andrei, 26/12/2026) -> audio/voice/azienda/finale/*.wav
I tempi li dà la lista delle inquadrature in tools/azienda_finale.py (che scrive anche scaletta.json)."""
from pathlib import Path

import numpy as np
import soundfile as sf

from tools import voce_azienda as VA

DIR = Path("audio/voice/azienda/finale")
TESTI = {                                                     # id: (chi, testo, come si detta se diverso)
    "1a": ("N", "In Italia c'è un reato gravissimo: uscire dal lavoro in orario.", None),
    "1b": ("C", "Dove vai? Fai mezza giornata?", None),
    "1c": ("A", "Il turno è finito. E pure io.", "Il turno è finito... E pure io."),
    "2a": ("N", "Prima regola: la puntualità. Si arriva dieci minuti prima. Gratis.", None),
    "2b": ("N", "Il titolare, invece, arriva quando vuole. Per dare l'esempio.", None),
    "3a": ("C", "Trentanove di febbre? Va bene, dai. Oggi esci alle cinque.", None),
    "3b": ("N", "La salute è importante. Quella del fatturato.", None),
    "3b2": ("N", "Il titolare ha avuto il raffreddore nell'ottantasette. Ne parla ancora.", None),
    "3c": ("C", "Bravo! Però starnutisci in pausa.", "Bravo! Però... starnutisci, in pausa."),
    "4a": ("N", "La carriera richiede pazienza. Dopo cinque anni, cento euro in più. Dopo venti, forse, responsabile.", None),
    "4b": ("C", "Ragazzi, vi presento il nuovo responsabile!", None),
    "4c": ("F", "Piacere! Papà dice che sono portato.", None),
    "4d": ("C", "Si è fatto da solo!", None),
    "5a": ("C", "Ragazzi, qui siamo una famiglia!", None),
    "5b": ("N", "E in famiglia, si sa, non ci si fa pagare.", None),
    "6a": ("N", "Per capire il capo, serve un traduttore.", None),
    "6b": ("C", "Ti devi fare le ossa.", None),
    "6c": ("C", "L'aumento? Vediamo più avanti.", None),
    "7a": ("A", "Vorrei una settimana di ferie ad agosto.", None),
    "y1": ("C", "Ad agosto? Ma c'è crisi! Dobbiamo fare tutti dei sacrifici.", None),
    "y3": ("A", "Capo, ma lo yacht?", "Capo... ma lo yacht?"),
    "y4": ("C", "È aziendale.", None),
    "y5": ("A", "E io?", None),
    "y6": ("C", "Pure tu.", "Pure... tu."),
    "y7": ("N", "Siamo tutti sulla stessa barca. Cambia solo chi rema.", None),
    "8a": ("N", "Poi c'è il collega modello. Non va mai a casa.", None),
    "8b": ("M", "Già te ne vai? Voi giovani non avete voglia di lavorare!", None),
    "8c": ("A", "Tu lavori qui da trent'anni. Cosa ti hanno dato?", None),
    "8d": ("M", "Una penna!", None),
    "9a": ("A", "Mi dimetto.", None),
    "9b": ("C", "Dopo tutto quello che ti ho dato?", None),
    "9c": ("A", "Un panettone. Scaduto.", "Un panettone... Scaduto."),
    "10a": ("N", "Finalmente è libero.", None),
    "10a2": ("N", "Poi guarda il conto in banca. E trova subito un'azienda diversa.", None),
    "10b": ("C", "Benvenuto! Qui siamo una famiglia.", None),
    "f1": ("N", "In Italia, non pagare gli straordinari è normale.", None),
    "f2": ("N", "Uscire in orario, invece, è reato.", None),
    "10c": ("A", "Capisci?", None),
}


def scrivi(i, c, testo, detto, dove=DIR):
    w = VA.dici(detto or testo, VA.VOCI[c])
    sf.write(dove / f"{i}.wav", w * (0.085 / max(1e-6, float(np.sqrt(np.mean(w ** 2))))), VA.SR)
    print(f"{i:5} {c} {len(w) / VA.SR:.2f}  {testo}")


def main():
    DIR.mkdir(parents=True, exist_ok=True)
    for i, v in TESTI.items():
        scrivi(i, *v)


if __name__ == "__main__":
    main()
