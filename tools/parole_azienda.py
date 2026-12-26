"""Tempi parola per parola delle voci di "Come funziona un'azienda italiana", per i sottotitoli grandi.
  python3 -m tools.parole_azienda [cartella di faster_whisper] [cartella del modello]  -> audio/voice/azienda/parole.json
Il testo resta quello della scaletta: dal riconoscimento vocale si prendono solo gli istanti.
"""
import difflib
import json
import re
import subprocess
import sys

import numpy as np

DIR = "audio/voice/azienda/"
NUMERI = {"trentanove": "39", "cinque": "5", "cento": "100", "venti": "20", "trentacinque": "35", "dieci": "10"}


def main(modello=None):
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4, download_root=modello)
    def norma(w):
        w = re.sub(r"[^a-z0-9àèéìòù]", "", w.lower())
        return NUMERI.get(w, w)
    out, sicure, tot = [], 0, 0
    for r in json.load(open(DIR + "scaletta.json"))["righe"]:
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{DIR}{r['id']}.wav", "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
        testo, a, b = r["testo"].split(), r["inizio"], r["fine"]
        seg = m.transcribe(np.pad(x, 4000), language="it", word_timestamps=True, initial_prompt=r["testo"])[0]
        sent = [(norma(w.word), a + w.start - .25) for s in seg for w in s.words]
        t = [None] * len(testo)
        for bl in difflib.SequenceMatcher(None, [norma(w) for w in testo], [w for w, _ in sent], autojunk=False).get_matching_blocks():
            for k in range(bl.size):
                t[bl.a + k] = min(max(a, sent[bl.b + k][1]), b)
        sicure, tot, t[0] = sicure + sum(q is not None for q in t), tot + len(t), a
        peso = np.cumsum([0] + [len(w) + 2 + 4 * (w[-1] in ".,?!:") for w in testo])          # le mancanti: in proporzione alla lunghezza
        noti = [k for k, q in enumerate(t) if q is not None]
        t = np.interp(peso[:-1], [peso[k] for k in noti] + [peso[-1]], np.maximum.accumulate([t[k] for k in noti] + [b]))
        out.append({"id": r["id"], "inizio": a, "fine": b, "parole": [[w, round(float(q), 2)] for w, q in zip(testo, t)]})
        print(r["id"], " ".join(f"{w}@{q:.2f}" for w, q in zip(testo, t)), flush=True)
    json.dump(out, open(DIR + "parole.json", "w"), indent=0, ensure_ascii=False)
    print("riconosciute", sicure, "su", tot)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.path.insert(0, sys.argv[1])
    if len(sys.argv) > 3:                                     # altra cartella di voci (es. audio/voice/azienda/prove/)
        DIR = sys.argv[3]
    main(sys.argv[2] if len(sys.argv) > 2 else None)
