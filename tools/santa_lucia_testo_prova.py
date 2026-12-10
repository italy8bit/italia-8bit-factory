"""Ascolto del testo completo (v4) con la voce scelta e la musica sotto, come nel video da 60 s.

python3 -m tools.santa_lucia_testo_prova [stile] -> output/santa_lucia/testo_v4_<stile>.m4a
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from engine.audio import synth
from engine.audio import voice as V
from engine.audio.synth import SR
from tools import santa_lucia_testo as T


def main(style: str = T.STILE):
    out = Path("output/santa_lucia")
    out.mkdir(parents=True, exist_ok=True)
    lines, cues, t = [], [], 0.4
    for i, b in enumerate(T.BATTUTE):
        if i:
            cues.append((t - 0.25, "whoosh"))               # cambio di luogo
        lines.append((t, b[1], None, style))
        t += len(V.say(b[1], style=style)) / SR + 0.55
    dur = t + 0.6
    wav = out / f"testo_v4_{style}.wav"
    synth.mix_safe(dur, cues, wav, voice=V.track(dur, lines))
    m4a = wav.with_suffix(".m4a")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(m4a)], check=True)
    wav.unlink()
    print(m4a, f"{dur:.1f} s, {T.parole()} parole")


if __name__ == "__main__":
    main(*sys.argv[1:2])
