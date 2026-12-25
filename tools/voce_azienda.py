"""Voce di "Come funziona un'azienda italiana" (90 s, italiano; idea di Andrei, 25/12/2026). PROVA.

Narratore serissimo da documentario (fuori campo), Alex dipendente, Capo, Figlio del titolare, Collega modello.
Kokoro in locale, voci mescolate (Bibbia 5.6). Modelli in /home/user/voci (vedi tools/voce_la_freccia.py).
    python3 -m tools.voce_azienda   -> audio/voice/azienda/*.wav + scaletta.json, output/azienda/voce_prova.mp4
La scaletta mette le battute sui 90 s esatti: `prima` = pausa (s) prima della battuta, dove la gag si vede e basta.
"""
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

from tools import voce_la_freccia as V

SR, DURATA = 24000, 90.0
VOX, OUT = V.ROOT / "audio/voice/azienda", V.ROOT / "output/azienda"
VOCI = {  # chi -> (nome a schermo, voci mescolate, velocità)
    "N": ("NARRATORE", {"im_nicola": 0.5, "bm_george": 0.5}, 1.27),
    "A": ("ALEX", {"im_nicola": 0.6, "am_michael": 0.4}, 1.30),
    "C": ("CAPO", {"im_nicola": 0.45, "am_onyx": 0.55}, 1.22),
    "F": ("FIGLIO", {"im_nicola": 0.5, "am_puck": 0.5}, 1.25),
    "M": ("COLLEGA", {"im_nicola": 0.4, "am_fenrir": 0.6}, 1.25),
}
SCENE = {1: "IL REATO", 2: "LA PUNTUALITÀ", 3: "LA MALATTIA", 4: "LA CARRIERA", 5: "LA FAMIGLIA", 6: "IL TRADUTTORE",
         7: "LE FERIE", 8: "IL COLLEGA MODELLO", 9: "LE DIMISSIONI", 10: "L'AZIENDA NUOVA"}
# (id, scena, chi, testo, pausa prima)
COPIONE = [
    ("1a", 1, "N", "In Italia esiste un reato che nessun codice riporta: uscire dal lavoro in orario.", 0.5),
    ("1b", 1, "C", "Dove vai? Sono ancora le cinque!", 0.6),
    ("1c", 1, "A", "Ma il turno è finito.", 0.25),
    ("2a", 2, "N", "Prima regola: la puntualità. Si arriva dieci minuti prima. Gratis.", 1.6),
    ("2b", 2, "N", "Il titolare, invece, arriva quando può.", 0.7),
    ("3a", 3, "C", "Trentanove di febbre? Ma mezza giornata riesci a venire?", 1.0),
    ("3b", 3, "N", "La salute è importante. Ma basta coprirsi bene. Il titolare ha avuto il raffreddore "
                   "nell'ottantasette, e non ha mai smesso di lavorare.", 0.35),
    ("3c", 3, "C", "Questo è lo spirito giusto!", 0.5),
    ("4a", 4, "N", "La carriera richiede pazienza. Dopo cinque anni, cento euro in più. "
                   "Dopo venti, forse, responsabile.", 0.9),
    ("4b", 4, "C", "Ragazzi, vi presento il nuovo responsabile!", 0.6),
    ("4c", 4, "F", "Piacere, sono arrivato lunedì.", 0.4),
    ("5a", 5, "C", "Ragazzi, qui siamo una famiglia!", 1.0),
    ("5b", 5, "N", "E in famiglia ci si aiuta. Soprattutto con gli straordinari non pagati.", 0.3),
    ("6a", 6, "N", "Per capire il capo, serve un traduttore.", 1.0),
    ("6b", 6, "C", "Ti devi fare le ossa.", 0.35),
    ("6c", 6, "C", "L'aumento? Vediamo più avanti.", 0.85),
    ("6d", 6, "C", "Siamo tutti sulla stessa barca.", 0.85),
    ("7a", 7, "A", "Vorrei una settimana di ferie ad agosto.", 1.3),
    ("7b", 7, "C", "Ad agosto? Proprio quando c'è da lavorare?", 0.3),
    ("8a", 8, "N", "E poi c'è il collega modello. Per lui, chi esce puntuale è un traditore della patria.", 0.9),
    ("8b", 8, "M", "Trentacinque anni, mai un giorno di malattia! I giovani non hanno più voglia di lavorare.", 0.35),
    ("9a", 9, "A", "Mi dimetto.", 1.0),
    ("9b", 9, "C", "Dopo tutto quello che abbiamo fatto per te?", 0.7),
    ("9c", 9, "A", "Vorrei solo essere pagato meglio. E avere una vita.", 0.35),
    ("10a", 10, "N", "Il lavoro nobilita l'uomo. Soprattutto quando non gli lascia il tempo di fare nient'altro.", 1.2),
    ("10b", 10, "C", "Benvenuto! Qui siamo una famiglia.", 0.9),
    ("10c", 10, "A", "Capisci?", 0.7),
]
V.PRONUNCIA.clear()
# come si detta alla voce (la scritta resta quella del copione): una virgola in più per non impastare le parole
DETTO = {"7a": "Vorrei una settimana di ferie, ad agosto.", "3a": "Trentanove di febbre? Ma mezza giornata... riesci a venire?"}


def dici(testo, voce):
    """Come V.dici, con cache su disco: si rifanno solo le battute cambiate."""
    f = Path("/home/user/voci/cache") / (hashlib.md5(repr((testo, voce)).encode()).hexdigest() + ".npy")
    if not f.exists():
        f.parent.mkdir(exist_ok=True)
        np.save(f, V.dici(testo, voce))
    return np.load(f)


def rifai(spostate):
    """Rifà solo alcune battute senza muovere le altre: {id: inizio in secondi}. La scaletta approvata resta ferma."""
    s = json.load(open(VOX / "scaletta.json"))
    for r in s["righe"]:
        if r["id"] in spostate:
            w = dici(DETTO.get(r["id"], r["testo"]), VOCI[r["chi"]])
            sf.write(VOX / f"{r['id']}.wav", w * (0.085 / max(1e-6, float(np.sqrt(np.mean(w ** 2))))) * (0.95 if r["testo"] == "Capisci?" else 1), SR)
            r["inizio"], r["fine"] = round(spostate[r["id"]], 3), round(spostate[r["id"]] + len(w) / SR, 3)
            print(r["id"], r["inizio"], r["fine"])
    json.dump(s, open(VOX / "scaletta.json", "w"), ensure_ascii=False, indent=1)


def main():
    VOX.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    wav = {i: dici(DETTO.get(i, t), VOCI[c]) for i, _, c, t, _ in COPIONE}
    voce = sum(len(w) for w in wav.values()) / SR
    pause = sum(r[4] for r in COPIONE)
    coda = 1.0                                            # occhiolino e raccordo del loop
    f = (DURATA - coda - voce) / pause                    # le pause si adattano: somma = 90 s esatti
    print(f"voce {voce:.1f} s, parole {sum(len(r[3].split()) for r in COPIONE)}, fattore pause {f:.2f}")
    t, righe, mix = 0.0, [], np.zeros(int(DURATA * SR) + SR, np.float32)
    for i, sc, c, testo, p in COPIONE:
        t0 = t
        t += p * f
        w = wav[i]
        w = w * (0.085 / max(1e-6, float(np.sqrt(np.mean(w ** 2))))) * (0.8 if testo == "Capisci?" else 1)
        sf.write(VOX / f"{i}.wav", w, SR)
        mix[int(t * SR):int(t * SR) + len(w)] += w
        righe.append(dict(id=i, scena=sc, chi=c, testo=testo, da=round(t0, 3), inizio=round(t, 3),
                          fine=round(t + len(w) / SR, 3)))
        t += len(w) / SR
    json.dump(dict(durata=DURATA, righe=righe), open(VOX / "scaletta.json", "w"), ensure_ascii=False, indent=1)
    sf.write(OUT / "_voce.wav", np.clip(mix[:int(DURATA * SR)], -1, 1), SR)
    for r in righe:
        print(f"{r['inizio']:6.2f}-{r['fine']:6.2f} {r['id']:4s}{r['chi']} {r['testo'][:70]}")


if __name__ == "__main__":
    main()
