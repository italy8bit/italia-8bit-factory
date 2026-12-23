"""Voce del narratore dell'intro (Kokoro, inglese). Un nome = un pezzo: cambia solo l'artista scelto.

  /home/user/voci/.venv/bin/python -m serie.artisti.voce leonardo [voce]   -> audio/voice/artisti/intro_<artista>.wav + .json
  /home/user/voci/.venv/bin/python -m serie.artisti.voce tutti
  /home/user/voci/.venv/bin/python -m serie.artisti.voce provini            -> audio/voice/artisti/provino_<voce>.wav
Modelli in /home/user/voci (release model-files-v1.0 di github.com/thewh1teagle/kokoro-onnx).
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

MOD, SR = Path("/home/user/voci"), 24000
OUT = Path("audio/voice/artisti")
ARTISTI = json.load(open("serie/artisti/artisti.json"))
VOCE = "af_heart"                                    # voce C, scelta da Giulio il 23/12/2026
PROVINI = ("bm_george", "am_fenrir", "af_heart")
T_OGGI, T_SCELTO, DUR = 2.75, 5.0, 7.0


def pezzi(scelto):
    """(inizio, fine massima, sottotitolo, detto, in fonemi italiani?). Il nome si dice SEMPRE in italiano (Giulio, 23/12)."""
    a = ARTISTI[scelto]
    return [(0.15, 2.6, "Every Italian artist explained in *1 minute*...", "Every Italian artist, explained in one minute.", False),
            (T_OGGI, 4.4, "Today, we're talking about...", "Today, we're talking about...", False),
            (T_SCELTO, 6.7, f"*{a['voce']}!*", a["fonemi"] + "!", True)]


def genera(K, scelto, voce, dst):
    out, info = np.zeros(int(DUR * SR), np.float32), []
    for t0, t1, sub, detto, ita in pezzi(scelto):
        v = 0.95 if ita else 1.05
        while True:
            s, _ = K.create(detto, voice=voce, speed=v, lang="it" if ita else "en-gb" if voce[0] == "b" else "en-us", is_phonemes=ita)
            i = np.nonzero(np.abs(s) > 0.003 * np.abs(s).max())[0]          # soglia bassa: M e L iniziali sono deboli
            s = s[max(0, i[0] - 700):i[-1] + 700]
            if t0 + len(s) / SR <= t1 or v >= 1.6:
                break
            v += 0.05
        a = int(t0 * SR)
        out[a:a + len(s)] += s[:len(out) - a]
        info.append({"testo": sub, "inizio": t0, "fine": round(t0 + len(s) / SR, 3), "vel": round(v, 2), "sfora": t0 + len(s) / SR > t1 + .02})
    raw = dst.with_suffix(".raw.wav")
    sf.write(raw, out / np.abs(out).max() * 0.8, SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", "highpass=f=80,equalizer=f=2800:t=q:w=1.2:g=3,"
                    "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-2:LRA=7", "-ar", "48000", str(dst)], check=True)
    raw.unlink()
    dst.with_suffix(".json").write_text(json.dumps({"artista": scelto, "voce": voce, "durata": DUR, "pezzi": info}, indent=1, ensure_ascii=False))
    print(dst, [(p["inizio"], p["fine"], p["vel"], "SFORA" if p["sfora"] else "") for p in info])


if __name__ == "__main__":
    from kokoro_onnx import Kokoro
    K = Kokoro(str(MOD / "kokoro-v1.0.onnx"), str(MOD / "voices-v1.0.bin"))
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "provini":
        for v in PROVINI:
            genera(K, "leonardo", v, OUT / f"provino_{v}.wav")
    elif sys.argv[1] == "tutti":
        for a in ARTISTI:
            genera(K, a, VOCE, OUT / f"intro_{a}.wav")
    else:
        genera(K, sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else VOCE, OUT / f"intro_{sys.argv[1]}.wav")
