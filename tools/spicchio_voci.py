"""Campioni di voce per Spicchio (video "The history of pizza"): Kokoro, gratuito e locale.

  /home/user/voci/.venv/bin/python tools/spicchio_voci.py   -> output/spicchio/voce_<id>.m4a
Ogni campione dice le 4 battute di Spicchio del copione, con 0,6 s di pausa tra una e l'altra.
"""
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 24000
BATTUTE = [
    "So... Italians love pineapple on pizza too, right?",
    "I was worth a rent?!",
    "Wait... tomato is a foreigner?",
    "Fake news, in eighteen eighty-nine!",
    "So... pineapple?",
]
VOCI = [("af_bella", 1.0), ("af_heart", 1.0), ("af_nicole", 1.0)]


def main(out="output/spicchio"):
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="a")
    Path(out).mkdir(parents=True, exist_ok=True)
    for voce, vel in VOCI:
        buf = []
        for t in BATTUTE:
            for _, _, a in pipe(t, voice=voce, speed=vel):
                buf.append(np.asarray(a, np.float32))
            buf.append(np.zeros(int(0.6 * SR), np.float32))
        x = np.concatenate(buf)
        x = x / max(1e-6, np.abs(x).max()) * 0.8
        wav = Path(out) / f"voce_{voce}.wav"
        sf.write(wav, x, SR)
        m4a = wav.with_suffix(".m4a")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5",
                        "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(m4a)], check=True)
        wav.unlink()
        print(" ", m4a, f"{len(x) / SR:.1f} s")


if __name__ == "__main__":
    main()
