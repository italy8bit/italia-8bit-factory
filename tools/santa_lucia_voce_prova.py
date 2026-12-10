"""Prova della voce narrante (solo audio): le prime due battute del video da 60 s in 3 stili, con la musica sotto.

python3 -m tools.santa_lucia_voce_prova -> output/santa_lucia/voce_A_svelta.m4a, voce_B_calda.m4a, voce_C_racconto.m4a
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from engine.audio import synth
from engine.audio import voice as V
from engine.audio.synth import SR
from tools import santa_lucia_testo as T


def main():
    out = Path("output/santa_lucia")
    out.mkdir(parents=True, exist_ok=True)
    lines = [T.BATTUTE[0][1], T.BATTUTE[1][1]]
    for tag, st in (("A", "svelta"), ("B", "calda"), ("C", "racconto")):
        clips = [V.say(l, style=st) for l in lines]
        t1 = 0.4 + len(clips[0]) / SR + 0.6
        dur = t1 + len(clips[1]) / SR + 0.8
        track = V.track(dur, [(0.4, lines[0], None, st), (t1, lines[1], None, st)])
        wav = out / f"voce_{tag}_{st}.wav"
        synth.mix_safe(dur, [(t1 - 0.3, "whoosh")], wav, voice=track)
        m4a = wav.with_suffix(".m4a")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", str(m4a)], check=True)
        wav.unlink()
        print(m4a, f"{dur:.1f} s")


if __name__ == "__main__":
    main()
