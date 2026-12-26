"""Voci delle SCENE DI PROVA per "Come funziona un'azienda italiana" (proposte del 26/12/2026, chieste da Andrei). PROVA.

Non tocca il video: file e tempi stanno a parte in audio/voice/azienda/prove/.
    python3 -m tools.voce_prove   -> audio/voice/azienda/prove/*.wav + scaletta.json
"""
import json

import numpy as np
import soundfile as sf

from tools import voce_azienda as VA

DIR = VA.VOX / "prove"
# id: (chi, testo, inizio in secondi nella linea del tempo delle prove, come si detta se diverso)
BATTUTE = {
    "p1": ("C", "Dove vai? Fai mezza giornata?", 0.7, None),
    "p2": ("A", "Il turno è finito. E pure io.", 3.55, "Il turno è finito... E pure io."),
    "p3": ("F", "Piacere! Papà dice che sono portato.", 11.45, None),
    "p4": ("C", "Si è fatto da solo. Come me.", 14.2, "Si è fatto da solo... Come me!"),
    "p5": ("C", "Grazie, papà.", 19.0, None),
    "p6": ("C", "Ragazzi, c'è crisi.", 22.5, None),
    "p7": ("C", "Siamo tutti sulla stessa barca.", 24.4, None),
}


def main():
    DIR.mkdir(parents=True, exist_ok=True)
    righe = []
    for i, (c, testo, t, detto) in BATTUTE.items():
        w = VA.dici(detto or testo, VA.VOCI[c])
        sf.write(DIR / f"{i}.wav", w * (0.085 / max(1e-6, float(np.sqrt(np.mean(w ** 2))))), VA.SR)
        righe.append(dict(id=i, chi=c, testo=testo, inizio=t, fine=round(t + len(w) / VA.SR, 3)))
        print(i, t, righe[-1]["fine"], f"({len(w) / VA.SR:.2f} s)", testo)
    json.dump(dict(righe=righe), open(DIR / "scaletta.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
