"""Voce di "Columbus" v2 (dialogo di Giulio del 15/12, circa 84 s): Alex = am_michael, Spicchio = af_nicole.
Kokoro ONNX, locale e gratuito. Ogni battuta parte dopo la precedente con una pausa breve (montaggio dinamico).
  /home/user/voci/.venv/bin/python tools/voce_columbus_v2.py   -> audio/voice/columbus_v2/voce.wav + pezzi.json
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
ALEX, SPI = "am_michael", "af_nicole"
# (pausa prima in s, scena, sottotitolo, come si dice, voce, lingua)
PEZZI = [
    # 1 LOST AT SEA (riscritta da Giulio il 17/12: Alex serio e spaventato sulla tavola, Spicchio spaventata, Alex
    # che risponde tranquillo). 7° campo facoltativo: velocità della battuta (più lenta = più seria).
    (0.50, 1, "Three ships. No land. No food.", "Three ships... No land... No food...", ALEX, "en", 1.0),
    (0.30, 1, "And absolutely *no idea* where I am.", "And absolutely no idea... where I am.", ALEX, "en", 1.0),
    (0.35, 1, "SPICCHIO: How did we end up *here*?", "How did we end up here?!", SPI, "en", 1.22),
    (0.45, 1, "I'm just recreating *history*.", "I'm just recreating history.", ALEX, "en", 1.08),
    # 2 THE MAP OF EUROPE
    (1.70, 2, "Christopher Columbus was born in *Genoa*, Italy, in *1451*.",   # pausa lunga: la camera si allontana
     "Christopher Columbus was born in Genoa, Italy, in fourteen fifty-one.", ALEX, "en"),
    (0.15, 2, "But he needed a *sponsor* for his big idea.", "But he needed a sponsor for his big idea.", ALEX, "en"),
    (0.30, 2, "SPICCHIO: Let me guess. He asked the *Italians*?", "Let me guess. He asked the Italians?", SPI, "en"),
    (0.20, 2, "Nope. *Spain*!", "Nope. Spain!", ALEX, "en"),
    (0.25, 2, "SPICCHIO: *Traitor.*", "Traitor.", SPI, "en"),
    (0.35, 2, "He convinced the *Spanish Crown* to fund an expedition.",
     "He convinced the Spanish Crown to fund an expedition.", ALEX, "en"),
    (0.15, 2, "His plan? Sail *west* across the Atlantic to reach *Asia*,",
     "His plan? Sail west across the Atlantic to reach Asia,", ALEX, "en"),
    (0.05, 2, "the land of spices and riches.", "the land of spices and riches.", ALEX, "en"),
    (0.30, 2, "SPICCHIO: Basically, take a *shortcut*.", "Basically, take a shortcut.", SPI, "en"),
    (0.20, 2, "Exactly. A very, very *long* shortcut.", "Exactly. A very, very long shortcut.", ALEX, "en"),
    # 3 THE ATLANTIC CROSSING
    (0.40, 3, "On *August 3rd, 1492*, Columbus set sail with three ships:",
     "On August third, fourteen ninety-two, Columbus set sail with three ships:", ALEX, "en"),
    (0.10, 3, "the *Niña*, the *Pinta* and the *Santa María*.", "the Neenya, the Pinta, and the Santa Maria.", ALEX, "en"),
    (0.30, 3, "SPICCHIO: Three ships, endless ocean, questionable navigation.",
     "Three ships, endless ocean, questionable navigation.", SPI, "en"),
    (0.10, 3, "SPICCHIO: What could go wrong?", "What could go wrong?", SPI, "en"),
    (0.35, 3, "After weeks at sea, the crew was losing *hope*.", "After weeks at sea, the crew was losing hope.", ALEX, "en"),
    (0.15, 3, "But Columbus kept going.", "But Columbus kept going.", ALEX, "en"),
    (0.30, 3, "SPICCHIO: Either he was incredibly *brave*…", "Either he was incredibly brave...", SPI, "en"),
    (0.20, 3, "SPICCHIO: or terrible at *turning back*.", "or terrible at turning back.", SPI, "en"),
    # 4 THE ISLAND
    (0.40, 4, "Then, on *October 12th, 1492*…", "Then, on October twelfth, fourteen ninety-two...", ALEX, "en"),
    (0.25, 4, "*LAND!*", "Land!", ALEX, "en"),
    (0.30, 4, "SPICCHIO: Finally! So he reached *India*?", "Finally! So he reached India?", SPI, "en"),
    (0.20, 4, "No! He landed in the *Caribbean*,", "No! He landed in the Caribbean,", ALEX, "en"),
    (0.05, 4, "on an island in the *Bahamas*,", "on an island in the Bahamas,", ALEX, "en"),
    (0.05, 4, "now known as part of the *Lucayan* Islands.", "now known as part of the Lookayan Islands.", ALEX, "en"),
    (0.30, 4, "SPICCHIO: So he was *wrong*?", "So he was wrong?", SPI, "en"),
    (0.20, 4, "Completely. He believed he'd reached the outskirts of *Asia*.",
     "Completely. He believed he'd reached the outskirts of Asia.", ALEX, "en"),
    (0.15, 4, "He never understood that he had reached a *continent*", "He never understood that he had reached a continent", ALEX, "en"),
    (0.05, 4, "unknown to Europeans.", "unknown to Europeans.", ALEX, "en"),
    (0.30, 4, "SPICCHIO: Wrong destination. Right *history*.", "Wrong destination. Right history.", SPI, "en"),
    # 5 THE CONSEQUENCES
    (0.45, 5, "But here's the thing: America wasn't *empty*.", "But here's the thing: America wasn't empty.", ALEX, "en"),
    (0.15, 5, "Indigenous peoples had lived there for *thousands of years*.",
     "Indigenous peoples had lived there for thousands of years.", ALEX, "en"),
    (0.30, 5, "SPICCHIO: So he didn't really *discover* it?", "So he didn't really discover it?", SPI, "en"),
    (0.20, 5, "Not for the people already living there.", "Not for the people already living there.", ALEX, "en"),
    (0.15, 5, "His voyage opened the way for European *colonization*,",
     "His voyage opened the way for European colonization,", ALEX, "en"),
    (0.05, 5, "*conquest* and enormous *suffering*.", "conquest, and enormous suffering.", ALEX, "en"),
    # 6 LOOP
    (0.50, 6, "SPICCHIO: So… are we *lost*?", "So... are we lost?", SPI, "en"),
    (0.30, 6, "Capisci?", "Capisci?", ALEX, "it"),
    (0.15, 6, "*History.*", "History.", ALEX, "en"),
]
CODA = 1.0
VEL = {ALEX: 1.17, SPI: 1.19}   # parlato svelto (montaggio dinamico)
K_PAUSA = 0.6                    # pause accorciate
PAUSA_SCENA = 0.3                # pausa extra tra una scena e l'altra (Giulio, 15/12)                       # occhiolino e ritorno sulla prima inquadratura (loop)


def genera():
    from kokoro_onnx import Kokoro
    K = Kokoro(str(MOD / "kokoro-v1.0.onnx"), str(MOD / "voices-v1.0.bin"))
    pezzi, t, prima = [], 0.0, 1
    for pausa, sc, sub, detto, voce, lang, *vel in PEZZI:
        if sc != prima:
            t += PAUSA_SCENA
            prima = sc
        if lang == "it":
            s, _ = K.create(detto, voice=voce, speed=1.0, lang="it")
        else:
            s, _ = K.create(detto, voice=voce, speed=vel[0] if vel else VEL[voce], lang="en-us")
        s = pulisci(np.asarray(s, np.float32))
        if sub == "Capisci?":
            s *= 0.75
        t += pausa * K_PAUSA
        pezzi.append((t, s, sc, sub, voce))
        t += len(s) / SR
    dur = math.ceil((t + CODA) * 2) / 2
    out = np.zeros(int(dur * SR), np.float32)
    info = []
    for t0, s, sc, sub, voce in pezzi:
        i = int(t0 * SR)
        out[i:i + len(s)] += s
        info.append({"testo": sub, "voce": voce, "scena": sc, "inizio": round(t0, 3), "fine": round(t0 + len(s) / SR, 3)})
    out /= max(1e-6, np.abs(out).max()) / 0.8
    return out, info, dur


if __name__ == "__main__":
    d = ROOT / "audio" / "voice" / "columbus_v2"
    d.mkdir(parents=True, exist_ok=True)
    s, info, dur = genera()
    raw = d / "_raw.wav"
    sf.write(raw, s, SR)
    fx(raw, d / "voce.wav")
    raw.unlink()
    (d / "pezzi.json").write_text(json.dumps({"durata": dur, "pezzi": info}, indent=1, ensure_ascii=False))
    print("durata", dur)
    for sc in range(1, 7):
        p = [x for x in info if x["scena"] == sc]
        print("scena", sc, p[0]["inizio"], "-", p[-1]["fine"])
