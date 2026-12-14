"""Voce di "Columbus" (90 s) con Kokoro (ONNX, locale, gratuito): Alex = am_michael, marinai = am_onyx e am_fenrir.
Ogni pezzo parte al suo istante (s del video); se sfora la sua finestra viene segnalato (la velocità non si alza).
Si lancia col Python di kokoro-onnx (vedi tools/voce_who_is_alex.py per l'installazione):
  /home/user/voci/.venv/bin/python tools/voce_columbus.py   -> audio/voice/columbus/voce.wav + pezzi.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.voce_who_is_alex import MOD, SR, fx, pulisci  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DUR = 90.0
ALEX, MAR1, MAR2 = "am_michael", "am_onyx", "am_fenrir"
# (inizio, fine massima, testo del sottotitolo, come si dice, voce, lingua)
PEZZI = [
    (0.50, 3.40, "Imagine leaving everything behind…", "Imagine leaving everything behind...", ALEX, "en"),
    (3.60, 6.80, "to sail into an *ocean* you barely understand.", "to sail into an ocean you barely understand.", ALEX, "en"),
    (7.30, 10.60, "In *1492*, Christopher Columbus, born in *Genoa*,", "In fourteen ninety-two, Christopher Columbus, born in Genoa,", ALEX, "en"),
    (10.70, 14.80, "set sail from Spain, hoping to reach *Asia* by sailing west.", "set sail from Spain, hoping to reach Asia by sailing west.", ALEX, "en"),
    (15.30, 16.60, "Three ships.", "Three ships.", ALEX, "en"),
    (16.80, 19.80, "The *Santa Maria*, the *Pinta* and the *Niña*.", "The Santa Maria, the Pinta, and the Neenya.", ALEX, "en"),
    (20.30, 22.10, "And a boss from Genoa.", "And a boss from Genoa.", ALEX, "en"),
    (22.40, 23.70, "Capisci?", "Capisci?", ALEX, "it"),
    (24.60, 27.20, "The coast slowly disappeared.", "The coast slowly disappeared.", ALEX, "en"),
    (27.60, 30.80, "Ahead of them was the *Atlantic*.", "Ahead of them, was the Atlantic.", ALEX, "en"),
    (36.40, 38.20, "Relax, gentlemen.", "Relax, gentlemen.", ALEX, "en"),
    (38.40, 41.20, "I know *exactly* where we're going.", "I know exactly where we're going.", ALEX, "en"),
    (42.00, 43.60, "…Mostly.", "Mostly.", ALEX, "en"),
    (46.40, 49.20, "SAILOR: Admiral… how much longer?", "Admiral... how much longer?", MAR1, "en"),
    (49.70, 50.80, "Not much.", "Not much.", ALEX, "en"),
    (51.60, 52.70, "I hope.", "I hope.", ALEX, "en"),
    (56.40, 59.30, "Then, after weeks at sea…", "Then, after weeks at sea...", ALEX, "en"),
    (59.80, 61.80, "something *changed*.", "something changed.", ALEX, "en"),
    (64.40, 66.40, "SAILOR: *LAND!* LAND AHEAD!", "Land! Land ahead!", MAR2, "en"),
    (68.00, 69.00, "Well…", "Well...", ALEX, "en"),
    (69.30, 70.60, "I told you.", "I told you.", ALEX, "en"),
    (74.40, 76.70, "On October 12, 1492,", "On October twelfth, fourteen ninety-two,", ALEX, "en"),
    (76.80, 78.60, "they reached *Guanahani*,", "they reached Gwanahahnee,", ALEX, "en"),
    (78.70, 80.40, "home of the *Lucayan* people.", "home of the Lookayan people.", ALEX, "en"),
    (80.50, 83.00, "Columbus renamed it San Salvador.", "Columbus renamed it San Salvador.", ALEX, "en"),
    (83.20, 85.80, "One voyage would change the course of history.", "One voyage would change the course of history.", ALEX, "en"),
    (85.90, 87.80, "But this was only the *beginning*.", "But this was only the beginning.", ALEX, "en"),
    (87.90, 89.00, "Capisci?", "Capisci?", ALEX, "it"),
]


def genera():
    from kokoro_onnx import Kokoro
    K = Kokoro(str(MOD / "kokoro-v1.0.onnx"), str(MOD / "voices-v1.0.bin"))
    out = np.zeros(int(DUR * SR), np.float32)
    info, fine = [], 0.0
    for t0, t1, sub, detto, voce, lang in PEZZI:
        if lang == "it":
            s, _ = K.create(detto, voice=voce, speed=1.0, lang="it")
        else:
            s, _ = K.create(detto, voice=voce, speed=1.05 if voce == ALEX else 1.1, lang="en-us")
        s = pulisci(np.asarray(s, np.float32))
        if sub == "Capisci?":
            s *= 0.75
        start = max(t0, fine + 0.04)
        d = len(s) / SR
        info.append({"testo": sub, "voce": voce, "inizio": round(start, 3), "fine": round(start + d, 3),
                     "finestra": [t0, t1], "sfora_s": round(max(0.0, start + d - t1), 3)})
        i = int(start * SR)
        out[i:i + len(s)] += s[:len(out) - i]
        fine = start + d
    out /= max(1e-6, np.abs(out).max()) / 0.8
    return out, info


if __name__ == "__main__":
    d = ROOT / "audio" / "voice" / "columbus"
    d.mkdir(parents=True, exist_ok=True)
    s, info = genera()
    raw = d / "_raw.wav"
    sf.write(raw, s, SR)
    fx(raw, d / "voce.wav")
    raw.unlink()
    (d / "pezzi.json").write_text(json.dumps({"pezzi": info}, indent=1, ensure_ascii=False))
    for p in info:
        if p["sfora_s"] > 0:
            print("SFORA", p["sfora_s"], p["testo"])
    print(d / "voce.wav")
