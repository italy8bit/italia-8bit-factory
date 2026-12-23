"""Una scena sola, finita con voce, sottotitoli, musica ed effetti, per farla vedere a Giulio.
  python3 -m serie.artisti.clip caravaggio scene_caravaggio_a.Chiaroscuro 09_caravaggio_chiaroscuro   -> output/artisti/<nome>.mp4 + _contact.png
"""
import importlib
import json
import subprocess
import sys

import numpy as np

from engine.contact import contact_sheet
from engine.video import VideoWriter
from serie.artisti import palco as P
from serie.artisti import scena as SC
from serie.artisti import sottotitoli as T
from serie.artisti.ascolto import SILENZI
from serie.artisti.musica import disco


def main(chi, scena, nome, y=508):
    mod, cl = scena.split(".")
    s = getattr(importlib.import_module("serie.artisti." + mod), cl)()
    SC.rendi(s)
    d, t0 = f"audio/voice/artisti/{chi}_copione", s.T0
    pezzi = [(p["inizio"] - t0, p["fine"] - t0) for p in json.load(open(d + ".json"))["pezzi"] if t0 <= p["inizio"] < t0 + s.DUR]
    wav = P.audio(d + ".wav", t0, s.DUR, pezzi, s.EFFETTI, f"{SC.CACHE}/clip.wav", melodia=False, musica=np.roll(disco(), -int(t0 * 48000), 0),
                  silenzi=[(a - t0, b - t0) for a, b in SILENZI.get(chi, ())])
    out, gr, keys = f"{SC.OUT}/{nome}.mp4", T.gruppi(chi), []
    wr = VideoWriter(out, 30, wav, s.DUR, size=(360, 640), scale=3)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{SC.CACHE}/s{s.n}.mkv", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    i = 0
    while len(b := p.stdout.read(360 * 640 * 3)) == 360 * 640 * 3:
        f = T.disegna(np.frombuffer(b, np.uint8).reshape(640, 360, 3).copy(), gr, t0 + i / 30, y)
        wr.write(f)
        if i % 15 == 7:
            keys.append((i / 30, f))
        i += 1
    p.wait()
    wr.close()
    contact_sheet(keys, f"{SC.OUT}/{nome}_contact.png", cols=9, title=nome)
    subprocess.run([sys.executable, "-m", "engine.qa", out, "--no-loop"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
