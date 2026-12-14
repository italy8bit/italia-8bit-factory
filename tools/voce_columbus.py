"""Voce di "Columbus" (90 s) con Kokoro (ONNX, locale, gratuito): Alex = am_michael, marinai = am_onyx e am_fenrir.
Ogni pezzo parte al suo istante (s del video); se sfora la sua finestra viene segnalato (la velocità non si alza).
Si lancia col Python di kokoro-onnx (vedi tools/voce_who_is_alex.py per l'installazione):
  /home/user/voci/.venv/bin/python tools/voce_columbus.py   -> audio/voice/columbus/voce.wav + pezzi.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.voce_who_is_alex import MOD, SR, fx, pulisci  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ALEX, MAR1, MAR2 = "am_michael", "am_onyx", "am_fenrir"
# Montaggio dinamico (Giulio, 14/12): niente tempi morti. Ogni pezzo parte dopo il precedente con una pausa breve;
# la durata del video nasce dalla voce. (pausa prima in s, scena, testo del sottotitolo, come si dice, voce, lingua)
PEZZI = [
    (0.35, 1, "Imagine leaving everything behind…", "Imagine leaving everything behind...", ALEX, "en"),
    (0.15, 1, "to sail into an *ocean* you barely understand.", "to sail into an ocean you barely understand.", ALEX, "en"),
    (0.40, 2, "In *1492*, Christopher Columbus, born in *Genoa*,", "In fourteen ninety-two, Christopher Columbus, born in Genoa,", ALEX, "en"),
    (0.10, 2, "set sail from *Spain*, hoping to reach *Asia* by sailing west.", "set sail from Spain, hoping to reach Asia by sailing west.", ALEX, "en"),
    (0.35, 3, "Three ships.", "Three ships.", ALEX, "en"),
    (0.15, 3, "The *Santa Maria*, the *Pinta* and the *Niña*.", "The Santa Maria, the Pinta, and the Neenya.", ALEX, "en"),
    (0.35, 3, "And a boss from Genoa.", "And a boss from Genoa.", ALEX, "en"),
    (0.25, 3, "Capisci?", "Capisci?", ALEX, "it"),
    (0.40, 4, "The coast slowly disappeared.", "The coast slowly disappeared.", ALEX, "en"),
    (0.20, 4, "Ahead of them was the *Atlantic*.", "Ahead of them, was the Atlantic.", ALEX, "en"),
    (0.40, 5, "Relax, gentlemen.", "Relax, gentlemen.", ALEX, "en"),
    (0.15, 5, "I know *exactly* where we're going.", "I know exactly where we're going.", ALEX, "en"),
    (0.60, 5, "…Mostly.", "Mostly.", ALEX, "en"),
    (0.40, 6, "SAILOR: Admiral… how much longer?", "Admiral... how much longer?", MAR1, "en"),
    (0.25, 6, "Not much.", "Not much.", ALEX, "en"),
    (0.55, 6, "I hope.", "I hope.", ALEX, "en"),
    (1.30, 7, "Then, after weeks at sea…", "Then, after weeks at sea...", ALEX, "en"),
    (0.25, 7, "something *changed*.", "something changed.", ALEX, "en"),
    (0.40, 8, "SAILOR: *LAND!* LAND AHEAD!", "Land! Land ahead!", MAR2, "en"),
    (1.10, 8, "Well…", "Well...", ALEX, "en"),
    (0.15, 8, "I told you.", "I told you.", ALEX, "en"),
    (0.40, 9, "On October 12, 1492,", "On October twelfth, fourteen ninety-two,", ALEX, "en"),
    (0.10, 9, "they reached *Guanahani*,", "they reached Gwanahahnee,", ALEX, "en"),
    (0.10, 9, "home of the *Lucayan* people.", "home of the Lookayan people.", ALEX, "en"),
    (0.20, 9, "Columbus renamed it San Salvador.", "Columbus renamed it San Salvador.", ALEX, "en"),
    (0.40, 10, "One voyage would change the course of history.", "One voyage would change the course of history.", ALEX, "en"),
    (0.20, 10, "But this was only the *beginning*.", "But this was only the beginning.", ALEX, "en"),
    (0.30, 10, "Capisci?", "Capisci?", ALEX, "it"),
]
CODA = 1.6                       # dopo l'ultima parola: occhiolino (0,6 s) e ritorno sull'acqua (1 s) per il loop


def genera():
    from kokoro_onnx import Kokoro
    K = Kokoro(str(MOD / "kokoro-v1.0.onnx"), str(MOD / "voices-v1.0.bin"))
    pezzi, t = [], 0.0
    for pausa, sc, sub, detto, voce, lang in PEZZI:
        if lang == "it":
            s, _ = K.create(detto, voice=voce, speed=1.0, lang="it")
        else:
            s, _ = K.create(detto, voice=voce, speed=1.08 if voce == ALEX else 1.12, lang="en-us")
        s = pulisci(np.asarray(s, np.float32))
        if sub == "Capisci?":
            s *= 0.75
        t += pausa
        pezzi.append((t, s, sc, sub, voce))
        t += len(s) / SR
    dur = math.ceil((t + CODA) * 2) / 2                    # mezzo secondo intero
    out = np.zeros(int(dur * SR), np.float32)
    info = []
    for t0, s, sc, sub, voce in pezzi:
        i = int(t0 * SR)
        out[i:i + len(s)] += s
        info.append({"testo": sub, "voce": voce, "scena": sc, "inizio": round(t0, 3), "fine": round(t0 + len(s) / SR, 3)})
    out /= max(1e-6, np.abs(out).max()) / 0.8
    return out, info, dur


if __name__ == "__main__":
    d = ROOT / "audio" / "voice" / "columbus"
    d.mkdir(parents=True, exist_ok=True)
    s, info, dur = genera()
    raw = d / "_raw.wav"
    sf.write(raw, s, SR)
    fx(raw, d / "voce.wav")
    raw.unlink()
    (d / "pezzi.json").write_text(json.dumps({"durata": dur, "pezzi": info}, indent=1, ensure_ascii=False))
    print("durata", dur)
    print(d / "voce.wav")
