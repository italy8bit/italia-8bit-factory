"""EPISODIO INTERO: intro bloccata + scene pop-up. Ogni scena resa si riusa: si rifanno solo quelle cambiate.
  python3 -m serie.artisti.episodio scena 2 [3 ...]   -> rende le scene indicate (1 = intro) in output/artisti/_cache/sN.mkv
  python3 -m serie.artisti.episodio monta             -> output/artisti/06_leonardo_proof.mp4 + _ipad + foglio + QA
  python3 -m serie.artisti.episodio finale            -> output/artisti/leonardo_finale.mp4 + _ipad + foglio + QA
"""
import json
import subprocess
import sys

import numpy as np

from serie.artisti import palco as P
from serie.artisti import ruota as R
from serie.artisti import scena as SC
from serie.artisti import sottotitoli as T

DUR = 70


class Intro:
    n, T0, DUR, C, tab = 1, 0., 7., None, None

    def __init__(self):
        R._piazza()
        self.v = R.Intro("leonardo")
        self.v.grafica = lambda fr, t: None              # sottotitoli e firma li mette il montaggio

    def disegna(self, i):
        return self.v.disegna(i)

    @property
    def EFFETTI(self):
        out, prima = [("whoosh", 0., .6), ("riser", R.T_SCELTO - 1.1, .6), ("boom", R.T_SCELTO, .6), ("ping", R.T_SCELTO + .02, 1.), ("ping", R.T_SCELTO + .5, .5)], -1
        for q in range(int(R.T_SCELTO * 240)):
            k = int(R.posto(q / 240) + .06)
            if k != prima:
                out.append(("tick", q / 240, .55))
                prima = k
        return out


def scene():
    from serie.artisti import scena_lettera as L
    from serie.artisti import scene_leonardo_a as a
    from serie.artisti import scene_leonardo_b as b
    from serie.artisti import scene_leonardo_c as c
    return {1: Intro, 2: a.Nascita, 3: a.Bottega, 4: L.Lettera, 5: b.Cavallo, 6: b.Sfumato, 7: c.Gioconda, 8: c.Eredita, 9: c.Saluto}


def colonna(dst, musica=None):
    """Voce + musica + effetti di tutto l'episodio."""
    ss = scene()
    eff = [(e, t + s.T0, g) for s in ss.values() for e, t, g in (s if isinstance(s.EFFETTI, list) else s()).EFFETTI]
    intro = json.load(open("audio/voice/artisti/intro_leonardo.json"))["pezzi"]
    spans = [(p["inizio"], p["fine"]) for p in intro + SC.PEZZI]
    return P.audio(SC.VOCE + ".wav", 0, DUR, spans, eff, dst, melodia=False, musica=musica)


def monta(finale=False):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    ss = scene()
    from serie.artisti.musica import disco                 # la musica della serie, scelta da Giulio il 23/12
    wav = colonna(f"{SC.CACHE}/episodio.wav", disco())
    out, keys, i = f"{SC.OUT}/" + ("leonardo_finale.mp4" if finale else "06_leonardo_proof.mp4"), [], 0
    gr = T.gruppi("leonardo")
    wr = VideoWriter(out, 30, wav, DUR, size=(360, 640), scale=3)
    for n in ss:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{SC.CACHE}/s{n}.mkv", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        while len(b := p.stdout.read(360 * 640 * 3)) == 360 * 640 * 3:
            f = np.frombuffer(b, np.uint8).reshape(640, 360, 3).copy()
            T.disegna(f, gr, i / 30, 486 if n in (1, 6, 9) else 470 if n == 7 else T.Y)
            wr.write(f)
            if i % 30 == 15 or i == DUR * 30 - 1:
                keys.append((i / 30, f))
            i += 1
        p.wait()
    wr.close()
    assert i == DUR * 30, i
    contact_sheet(keys, out.replace("_proof.mp4", "_contact.png").replace("_finale.mp4", "_finale_contact.png"), cols=12, title="Italian Artists 01: Leonardo")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "scale=720:1280:flags=neighbor", "-c:v", "libx264", "-crf", "25", "-preset", "fast",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out.replace(".mp4", "_ipad.mp4")], check=True)
    subprocess.run([sys.executable, "-m", "engine.qa", out])


if __name__ == "__main__":
    if sys.argv[1] in ("monta", "finale"):
        monta(sys.argv[1] == "finale")
    else:
        for n in sys.argv[2:]:
            SC.rendi(scene()[int(n)](), processi=2)
            print("scena", n, "ok", flush=True)
