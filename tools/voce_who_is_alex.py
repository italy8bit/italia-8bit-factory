"""Voce di Alex per "Who is Alex Donghi?" con Kokoro (ONNX, gratuito, locale, licenza Apache 2.0).

Ogni pezzo di battuta si genera da solo e si mette al suo istante (in secondi del video): così le pause e il ritmo
li decide il montaggio, non la sintesi. La velocità NON si alza per far stare una battuta: se un pezzo sfora la sua
finestra, lo script lo segnala (regola del prompt video).

Va lanciato col Python dove è installato kokoro-onnx (fuori dal progetto, si rifà con:
  python3 -m venv /home/user/voci/.venv && /home/user/voci/.venv/bin/pip install kokoro-onnx soundfile
  + kokoro-v1.0.onnx e voices-v1.0.bin dalla release "model-files-v1.0" di thewh1teagle/kokoro-onnx su GitHub):
  /home/user/voci/.venv/bin/python tools/voce_who_is_alex.py campioni   -> output/who_is_alex/voce_<voce>.m4a + .wav
  /home/user/voci/.venv/bin/python tools/voce_who_is_alex.py <voce>     -> audio/voice/who_is_alex/<voce>.wav + pezzi.json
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
GAP = 0.04                       # pausa minima tra due pezzi (s)
DUR = 28.0                       # 14 battute a 120 BPM (Giulio, 13/12: va bene anche meno di 30 s)

# (istante di partenza in s, fine massima in s, testo detto, lingua) - lingua "it" = pronuncia italiana vera
PEZZI = [                        # 13/12 (Giulio): video da 28 s; "Sooo..." appena la camera atterra (0,5 s),
    (0.50, 1.70, "So...", "en", 0.62),          # detto lento (velocità 0,65: è la sua "o" lunga, non un'accelerata),
    (None, 3.00, "who the fuck am I?", "en"),   # poi 0,3 s di pausa (None = subito dopo la pausa) e la battuta
    (3.25, 5.20, "My name is Alex Donghi, and...", "en"),
    (5.30, 6.50, "mamma mia...", "it"),
    (6.60, 7.10, "yes...", "en"),
    (7.15, 8.40, "I'm from Italy!", "en"),
    (8.75, 10.10, "Of course I love food.", "en"),
    (10.15, 11.45, "I love football.", "en"),
    (11.75, 12.30, "And...", "en"),
    (12.35, 13.30, "my mum...", "en"),
    (13.40, 15.40, "the woman of my life!", "en"),       # Giulio, 13/12 (era "the best girl in the world!")
    (15.60, 18.45, "I'm here to teach you everything about Italy.", "en"),
    (18.50, 19.15, "Food.", "en"),
    (19.15, 19.80, "History.", "en"),
    (19.80, 20.45, "Culture.", "en"),
    (20.45, 21.25, "Statistics.", "en"),
    (21.30, 22.60, "So unless you're French,", "en"),
    (22.65, 24.00, "or you put pineapple on pizza...", "en"),
    (24.05, 25.15, "hit that follow button.", "en"),
    (25.30, 26.80, "Capisci?", "it"),
]
PAUSA_SO = 0.30                  # dopo "Sooo..." (Giulio, 13/12)
# voce -> (velocità, come si scrive "Donghi" perché lo dica all'italiana)
VOCI = {"im_nicola": (1.0, "Donghi"), "am_puck": (1.05, "Dong-ghee"), "am_michael": (1.05, "Dong-ghee")}


def pulisci(s, soglia=0.01):
    """Toglie il silenzio prima e dopo (Kokoro ne aggiunge un po')."""
    a = np.abs(s)
    idx = np.nonzero(a > soglia * max(1e-6, a.max()))[0]
    if not len(idx):
        return s
    return s[max(0, idx[0] - int(0.01 * SR)):idx[-1] + int(0.03 * SR)]


def genera(voce):
    from kokoro_onnx import Kokoro
    K = Kokoro(str(MOD / "kokoro-v1.0.onnx"), str(MOD / "voices-v1.0.bin"))
    vel, donghi = VOCI[voce]
    out = np.zeros(int(DUR * SR), np.float32)
    info, fine = [], 0.0
    for t0, t1, testo, lang, *vv in PEZZI:
        lento = vv[0] if vv else 1.0
        detto = testo.replace("Donghi", donghi)
        if lang == "it":
            s, _ = K.create(detto, voice="im_nicola" if voce == "im_nicola" else voce, speed=vel * 0.95, lang="it")
        else:
            s, _ = K.create(detto, voice=voce, speed=vel * lento, lang="en-us")
        s = pulisci(np.asarray(s, np.float32))
        if testo == "Capisci?":
            s *= 0.75                                    # "Capisci?" basso
        start = fine + PAUSA_SO if t0 is None else max(t0, fine + GAP)
        t0 = start if t0 is None else t0
        d = len(s) / SR
        sfora = start + d - t1
        info.append({"testo": testo, "inizio": round(start, 3), "fine": round(start + d, 3), "finestra": [t0, t1],
                     "sfora_s": round(max(0.0, sfora), 3)})
        i = int(start * SR)
        out[i:i + len(s)] += s[:len(out) - i]
        fine = start + d
    out /= max(1e-6, np.abs(out).max()) / 0.8
    return out, info


def fx(src, dst):
    """Voce pulita e incisa: taglio dei bassi, petto, presenza, compressione, -16 LUFS."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af",
                    "highpass=f=80,equalizer=f=160:t=q:w=1:g=2,equalizer=f=2800:t=q:w=1.2:g=3,"
                    "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-2:LRA=7",
                    "-ar", "48000", str(dst)], check=True)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "campioni":
        d = ROOT / "output" / "who_is_alex"
        d.mkdir(parents=True, exist_ok=True)
        rapporto = {}
        for v in VOCI:
            s, info = genera(v)
            raw = d / f"_voce_{v}_raw.wav"
            sf.write(raw, s, SR)
            fx(raw, d / f"voce_{v}.wav")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(d / f"voce_{v}.wav"), "-c:a", "aac",
                            "-b:a", "160k", str(d / f"voce_{v}.m4a")], check=True)
            raw.unlink()
            rapporto[v] = [x for x in info if x["sfora_s"] > 0]
            print(v, "sfora:", rapporto[v] or "niente")
        (d / "voce_tempi.json").write_text(json.dumps(rapporto, indent=1, ensure_ascii=False))
    else:
        v = sys.argv[1]
        d = ROOT / "audio" / "voice" / "who_is_alex"
        d.mkdir(parents=True, exist_ok=True)
        s, info = genera(v)
        raw = d / f"_{v}_raw.wav"
        sf.write(raw, s, SR)
        fx(raw, d / f"{v}.wav")
        raw.unlink()
        (d / "pezzi.json").write_text(json.dumps({"voce": v, "pezzi": info}, indent=1, ensure_ascii=False))
        print(d / f"{v}.wav")


if __name__ == "__main__":
    main()
