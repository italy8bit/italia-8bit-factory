"""Voce di "Top 10 auto 2026" (60 s, inglese): Alex = am_michael (approvata), Kokoro ONNX locale e gratuito.
Ogni pezzo ha un istante di partenza e una fine massima (la scena dell'auto): se sfora, si ridice più svelto.
  python3 -m tools.voce_top10_auto   -> audio/voice/top10_auto/voce.wav + pezzi.json
Modelli in /home/user/voci (kokoro-v1.0.onnx, voices-v1.0.bin dalle release di github.com/thewh1teagle/kokoro-onnx).
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
MOD = Path("/home/user/voci")
SR = 24000
DUR = 60.0
VOCE = "am_michael"
VEL = 1.10
PAUSA = 0.12                     # pausa tra due pezzi della stessa battuta (inizio None)

# (inizio s, fine massima s, sottotitolo/fumetto, come si dice, lingua)
PEZZI = [
    (0.30, 3.10, "The 10 best-selling cars of 2026 in Italy...", "The ten best-selling cars of twenty twenty-six, in Italy...", "en"),
    (None, 5.80, "the first one will *shock* you!", "the first one will shock you!", "en"),
    (6.20, 7.90, "Ten: *Toyota Yaris*.", "Ten: Toyota Yaris.", "en"),
    (None, 9.90, "Small, hybrid, sips fuel like *espresso*.", "Small, hybrid, sips fuel like espresso.", "en"),
    (10.20, 11.90, "Nine: *MG ZS*.", "Nine: M G, Z S.", "en"),
    (None, 13.90, "Chinese-owned, parked all over *Italy*.", "Chinese-owned, parked all over Italy.", "en"),
    (14.20, 15.90, "Eight: *Toyota Aygo X*.", "Eight: Toyota Aygo X.", "en"),
    (None, 17.10, "It parks where nobody should.", "It parks where nobody should.", "en"),
    (None, 17.95, "*Capisci?*", "Capisci?", "it"),
    (18.20, 19.90, "Seven: *Renault Clio*.", "Seven: Renault Clio.", "en"),
    (None, 21.90, "The *French classic* Italians keep choosing.", "The French classic Italians keep choosing.", "en"),
    (22.20, 23.90, "Six: *Toyota Yaris Cross*.", "Six: Toyota Yaris Cross.", "en"),
    (None, 25.90, "A Yaris that went to the *gym*.", "A Yaris that went to the gym.", "en"),
    (26.20, 27.90, "Five: *Citroën C3*.", "Five: Citroen C3.", "en"),
    (None, 29.90, "Comfort first. Italians love a *soft ride*.", "Comfort first. Italians love a soft ride.", "en"),
    (30.20, 31.90, "Four: *Fiat Grande Panda*.", "Four: Fiat Grande Panda.", "en"),
    (None, 33.90, "The Panda's *big sister*. Already a hit.", "The Panda's big sister. Already a hit.", "en"),
    (34.20, 35.90, "Three: *Dacia Sandero*.", "Three: Dacia Sandero.", "en"),
    (None, 38.70, "Simple, honest, king of *LPG*. No frills.", "Simple, honest, king of L P G. No frills.", "en"),
    (None, 39.55, "*Capisci?*", "Capisci?", "it"),
    (39.70, 41.40, "Two: *Jeep Avenger*.", "Two: Jeep Avenger.", "en"),    # un battito di pausa prima
    (None, 43.90, "American badge, built in Poland, loved in *Italy*.",
     "American badge, built in Poland, loved in Italy.", "en"),
    (44.40, 46.20, "One: *Fiat Panda*.", "One: Fiat Panda.", "en"),
    (46.40, 48.90, "*99,612*.", "Ninety-nine thousand, six hundred twelve.", "en"),
    (None, 50.90, "More than *double* the number two.", "More than double the number two.", "en"),
    (None, 52.70, "Every street, every parking spot.", "Every street, every parking spot.", "en"),
    (None, 54.10, "I love it. Don't tell anyone.", "I love it. Don't tell anyone.", "en"),
    (54.30, 56.60, "Next year? The Panda isn't going anywhere.", "Next year? The Panda isn't going anywhere.", "en"),
    (None, 57.90, "Who beats it?", "Who beats it?", "en"),
    (58.20, 59.20, "*Capisci?*", "Capisci?", "it"),
]


def pulisci(s, soglia=0.01):
    a = np.abs(s)
    idx = np.nonzero(a > soglia * max(1e-6, a.max()))[0]
    if not len(idx):
        return s
    return s[max(0, idx[0] - int(0.01 * SR)):idx[-1] + int(0.03 * SR)]


def fx(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af",
                    "highpass=f=80,equalizer=f=160:t=q:w=1:g=2,equalizer=f=2800:t=q:w=1.2:g=3,"
                    "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-2:LRA=7",
                    "-ar", "48000", str(dst)], check=True)


def genera():
    from kokoro_onnx import Kokoro
    K = Kokoro(str(MOD / "kokoro-v1.0.onnx"), str(MOD / "voices-v1.0.bin"))
    out = np.zeros(int(DUR * SR), np.float32)
    info = []
    fine = 0.0
    for t0, t1, sub, detto, lang in PEZZI:
        t0 = round(fine + PAUSA, 3) if t0 is None else t0
        v = 1.0 if lang == "it" else VEL
        while True:
            s, _ = K.create(detto, voice=VOCE, speed=v, lang="it" if lang == "it" else "en-us")
            s = pulisci(np.asarray(s, np.float32))
            if t0 + len(s) / SR <= t1 or v >= 1.45:
                break
            v += 0.05
        if sub == "*Capisci?*":
            s = s * 0.8
        i = int(t0 * SR)
        out[i:i + len(s)] += s[:len(out) - i]
        fine = t0 + len(s) / SR
        info.append({"testo": sub, "inizio": t0, "fine": round(t0 + len(s) / SR, 3), "max": t1, "vel": round(v, 2)})
    out /= max(1e-6, np.abs(out).max()) / 0.8
    return out, info


if __name__ == "__main__":
    d = ROOT / "audio" / "voice" / "top10_auto"
    d.mkdir(parents=True, exist_ok=True)
    s, info = genera()
    raw = d / "_raw.wav"
    sf.write(raw, s, SR)
    fx(raw, d / "voce.wav")
    raw.unlink()
    (d / "pezzi.json").write_text(json.dumps({"durata": DUR, "pezzi": info}, indent=1, ensure_ascii=False))
    for p in info:
        print(f"{p['inizio']:6.2f} {p['fine']:6.2f} (max {p['max']:5.2f}) v{p['vel']}  {p['testo']}",
              "SFORA" if p["fine"] > p["max"] else "")
