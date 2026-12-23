"""EPISODIO INTERO: intro bloccata + scene pop-up. Ogni scena resa si riusa: si rifanno solo quelle cambiate.
Alla fine si può aggiungere l'artista: ... monta caravaggio, scena 3 4 caravaggio (senza = leonardo). Nuovo artista: una voce in ARTISTI.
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
from serie.artisti.musica import SILENZI

DUR = 70


class Intro:
    n, T0, DUR, C, tab, CHI = 1, 0., 7., None, None, "leonardo"

    def __init__(self):
        R._piazza()
        self.v = R.Intro(self.CHI)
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


class IntroCaravaggio(Intro):
    n, CHI = "caravaggio1", "caravaggio"


class IntroMichelangelo(Intro):
    n, CHI = "michelangelo1", "michelangelo"


class IntroBernini(Intro):
    n, CHI = "bernini1", "bernini"


# numero e titolo, silenzi della musica, altezza dei sottotitoli per scena (le altre T.Y)
ARTISTI = {"leonardo": dict(n=1, proof="06_leonardo", silenzi=(), y={1: 486, 6: 486, 7: 470, 9: 486}),
           "caravaggio": dict(n=2, proof="10_caravaggio", silenzi=SILENZI["caravaggio"], y={1: 486, 5: 508, 7: 508, 9: 486, **{k: 500 for k in (2, 3, 4, 6, 8)}}),
           "michelangelo": dict(n=3, proof="12_michelangelo", silenzi=SILENZI["michelangelo"], y={1: 486, 9: 486, **{k: 508 for k in range(2, 9)}}),
           "bernini": dict(n=4, proof="14_bernini", silenzi=SILENZI["bernini"], y={1: 486, 9: 486, **{k: 508 for k in range(2, 9)}})}


def scene(chi="leonardo"):
    if chi == "caravaggio":
        from serie.artisti import scene_caravaggio_a as a
        from serie.artisti import scene_caravaggio_b as b
        from serie.artisti import scene_caravaggio_c as c
        return {1: IntroCaravaggio, 2: b.Nascita, 3: b.Guai, 4: b.Vere, 5: a.Chiaroscuro, 6: c.Fuga, 7: c.Vocazione, 8: c.Ultimi, 9: c.Saluto}
    if chi == "michelangelo":
        from serie.artisti import scene_michelangelo_a as a
        from serie.artisti import scene_michelangelo_b as b
        from serie.artisti import scene_michelangelo_c as c
        return {1: IntroMichelangelo, 2: b.Nascita, 3: b.Medici, 4: b.Pieta, 5: a.David, 6: c.Sistina, 7: c.Adamo, 8: c.Ultimi, 9: c.Saluto}
    if chi == "bernini":
        from serie.artisti import scene_bernini_a as a
        from serie.artisti import scene_bernini_b as b
        from serie.artisti import scene_bernini_c as c
        return {1: IntroBernini, 2: b.Nascita, 3: b.Fionda, 4: a.Dafne, 5: b.Campanile, 6: c.Fontana, 7: c.Roma, 8: c.Ultimi, 9: c.Saluto}
    from serie.artisti import scena_lettera as L
    from serie.artisti import scene_leonardo_a as a
    from serie.artisti import scene_leonardo_b as b
    from serie.artisti import scene_leonardo_c as c
    return {1: Intro, 2: a.Nascita, 3: a.Bottega, 4: L.Lettera, 5: b.Cavallo, 6: b.Sfumato, 7: c.Gioconda, 8: c.Eredita, 9: c.Saluto}


def colonna(dst, musica=None, chi="leonardo"):
    """Voce + musica + effetti di tutto l'episodio."""
    ss = scene(chi)
    eff = [(e, t + s.T0, g) for s in ss.values() for e, t, g in (s if isinstance(s.EFFETTI, list) else s()).EFFETTI]
    d = f"audio/voice/artisti/{chi}_copione"
    pz = json.load(open(d + ".json"))["pezzi"]
    if pz[0]["inizio"] > 5:                              # l'intro sta in un file a parte
        pz = json.load(open(f"audio/voice/artisti/intro_{chi}.json"))["pezzi"] + pz
    spans = [(p["inizio"], p["fine"]) for p in pz]
    return P.audio(d + ".wav", 0, DUR, spans, eff, dst, melodia=False, musica=musica, silenzi=ARTISTI[chi]["silenzi"])


def monta(finale=False, chi="leonardo"):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    ss, A = scene(chi), ARTISTI[chi]
    from serie.artisti.musica import disco                 # la musica della serie, scelta da Giulio il 23/12
    wav = colonna(f"{SC.CACHE}/episodio.wav", disco(), chi)
    out, keys, i = f"{SC.OUT}/" + (f"{chi}_finale.mp4" if finale else A["proof"] + "_proof.mp4"), [], 0
    gr = T.gruppi(chi)
    wr = VideoWriter(out, 30, wav, DUR, size=(360, 640), scale=3)
    for n in ss:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{SC.CACHE}/s{ss[n].n}.mkv", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        while len(b := p.stdout.read(360 * 640 * 3)) == 360 * 640 * 3:
            f = np.frombuffer(b, np.uint8).reshape(640, 360, 3).copy()
            T.disegna(f, gr, i / 30, A["y"].get(n, T.Y))
            wr.write(f)
            if i % 30 == 15 or i == DUR * 30 - 1:
                keys.append((i / 30, f))
            i += 1
        p.wait()
    wr.close()
    assert i == DUR * 30, i
    contact_sheet(keys, out.replace("_proof.mp4", "_contact.png").replace("_finale.mp4", "_finale_contact.png"), cols=12, title=f"Italian Artists {A['n']:02d}: {chi}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "scale=720:1280:flags=neighbor", "-c:v", "libx264", "-crf", "25", "-preset", "fast",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out.replace(".mp4", "_ipad.mp4")], check=True)
    subprocess.run([sys.executable, "-m", "engine.qa", out])


if __name__ == "__main__":
    chi = sys.argv.pop() if sys.argv[-1] in ARTISTI else "leonardo"
    if sys.argv[1] in ("monta", "finale"):
        monta(sys.argv[1] == "finale", chi)
    else:
        for n in sys.argv[2:]:
            SC.rendi(scene(chi)[int(n)](), processi=4)
            print("scena", n, "ok", flush=True)
