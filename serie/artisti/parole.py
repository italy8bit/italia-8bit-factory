"""Tempi parola per parola della voce di un episodio (serve l'ambiente delle voci, vedi LEGGIMI.md).
  /home/user/voci/.venv/bin/python -m serie.artisti.parole leonardo  -> audio/voice/artisti/leonardo_parole.json
Il testo resta quello del copione; dal riconoscimento vocale si prendono solo gli istanti.
"""
import difflib
import json
import re
import subprocess
import sys

import numpy as np

DIR = "audio/voice/artisti/"


def main(chi):
    from faster_whisper import WhisperModel
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{DIR}{chi}_copione.wav", "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32)
    m = WhisperModel("small", compute_type="int8")
    norma = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
    out, sicure = [], 0
    pezzi = json.load(open(f"{DIR}intro_{chi}.json"))["pezzi"] + json.load(open(f"{DIR}{chi}_copione.json"))["pezzi"]
    for p in pezzi:
        a, b = p["inizio"], p["fine"]
        testo = p["testo"].replace("*", "").replace("8-bit Italy", "8BIT ITALY").split()
        i0 = max(0, a - .15)
        seg = m.transcribe(x[int(i0 * 16000):int((b + .15) * 16000)], language="en", word_timestamps=True, initial_prompt=" ".join(testo))[0]
        sent = [(norma(w.word), i0 + w.start) for s in seg for w in s.words]
        t = [None] * len(testo)
        for bl in difflib.SequenceMatcher(None, [norma(w) for w in testo], [w for w, _ in sent], autojunk=False).get_matching_blocks():
            for k in range(bl.size):
                t[bl.a + k] = min(max(a, sent[bl.b + k][1]), b)
        sicure += sum(q is not None for q in t)
        t[0] = a
        peso = np.cumsum([0] + [len(w) + 2 + 4 * (w[-1] in ".,?!:") for w in testo])      # le mancanti: in proporzione alla lunghezza
        noti = [k for k, q in enumerate(t) if q is not None]
        t = np.interp(peso[:-1], [peso[k] for k in noti] + [peso[-1]], np.maximum.accumulate([t[k] for k in noti] + [b]))
        out.append({"scena": p.get("scena", 1), "inizio": a, "fine": b, "parole": [[w, round(float(q), 2)] for w, q in zip(testo, t)]})
    json.dump(out, open(f"{DIR}{chi}_parole.json", "w"), indent=0, ensure_ascii=False)
    print("riconosciute", sicure, "su", sum(len(p["parole"]) for p in out))
    for p in out:
        print(p["scena"], " ".join(f"{w}@{q}" for w, q in p["parole"]))


if __name__ == "__main__":
    main(sys.argv[1])
