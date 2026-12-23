"""File da ASCOLTARE prima di disegnare: intro vera + voce + sottotitoli grandi + musica, su fondo semplice.
  python3 -m serie.artisti.ascolto caravaggio  -> output/artisti/08_caravaggio_ascolto.mp4
"""
import json
import sys

import numpy as np

from engine.video import VideoWriter
from serie.artisti import episodio as E
from serie.artisti import palco as P
from serie.artisti import ruota as R
from serie.artisti import sottotitoli as T
from serie.artisti.musica import disco

SILENZI = {"caravaggio": [(30.3, 33.0), (43.6, 47.0)]}         # si spegne la luce; l'omicidio e la fuga


def main(chi):
    d = "audio/voice/artisti/"
    pezzi = json.load(open(f"{d}intro_{chi}.json"))["pezzi"] + json.load(open(f"{d}{chi}_copione.json"))["pezzi"]
    wav = P.audio(f"{d}{chi}_copione.wav", 0, 70, [(p["inizio"], p["fine"]) for p in pezzi], E.Intro().EFFETTI, f"{E.SC.CACHE}/ascolto.wav",
                  melodia=False, musica=disco(), silenzi=SILENZI.get(chi, ()))
    gr, v = T.gruppi(chi), R.Intro(chi)
    v.grafica = lambda fr, t: None
    print(" | ".join("/".join(" ".join(w for w, _ in q) for q in r) for _, _, r in gr))
    y, x = np.mgrid[:640, :360]
    luce = np.clip(1.1 - np.hypot((x - 180) / 210, (y - 330) / 260), 0, 1) ** 1.3 + R._B * .06
    fondo = (np.array((20, 10, 16)) + np.floor(luce * 9)[..., None] / 9 * np.array((120, 70, 34))).astype(np.uint8)
    wr = VideoWriter(f"output/artisti/08_{chi}_ascolto.mp4", 30, wav, 70, size=(360, 640), scale=2)
    for i in range(2100):
        wr.write(T.disegna(v.disegna(i) if i < 210 else fondo.copy(), gr, i / 30, 486 if i < 210 else 330))
    wr.close()


if __name__ == "__main__":
    main(sys.argv[1])
