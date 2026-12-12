"""Santa Lucia: VOCE "B vivace" per tutte le battute (Chatterbox multilingue, licenza MIT, gira in locale sulla CPU).

Il timbro e' copiato dal video Gemini del proprietario (`audio/voce_esterna/santa_lucia/_riferimento.wav`).
Va eseguito con il Python dove sono installati chatterbox-tts e faster-whisper (non fa parte del motore):
    <venv>/bin/python -m tools.santa_lucia_voce_b [nome ...]
-> audio/voce_esterna/santa_lucia/<nome>.wav. Ogni frase viene trascritta di nuovo con Whisper: se le parole non
tornano (o la frase e' troppo lunga) riprova con un altro seme e tiene la migliore.
"""
from __future__ import annotations

import difflib
import re
import sys
from pathlib import Path

from tools import santa_lucia_testo as T

OUT = Path("audio/voce_esterna/santa_lucia")
REF = OUT / "_riferimento.wav"
PARAMS = dict(exaggeration=0.75, cfg_weight=0.35, temperature=0.8)     # "B vivace", scelta il 12/12
SEEDS = [7, 11, 23, 42, 77]
MAXLEN = {"borgo": 8.2, "siracusa": 7.0, "poveri": 5.4, "leggende": 6.0, "occhi": 4.0, "sole": 5.4,
          "cuccia": 7.5, "viaggio": 4.9, "venezia": 4.3, "finale": 11.0, "cta": 3.5}
NUM = {"trecentoquattro": "304", "tredici": "13", "mille": "1000", "dodici": "12"}


def words(s):
    s = s.lower().replace("'", " ").replace("’", " ")
    for k, v in NUM.items():
        s = s.replace(k, v)
    s = s.replace("à", "a").replace("è", "e").replace("é", "e").replace("ì", "i").replace("ò", "o").replace("ù", "u")
    return re.findall(r"[a-z0-9]+", s)


def main(names=None):
    import torch
    import torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    from faster_whisper import WhisperModel
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    for name, text, _ in T.BATTUTE:
        if names and name not in names:
            continue
        best = None
        for seed in SEEDS:
            torch.manual_seed(seed)
            w = m.generate(text, language_id="it", audio_prompt_path=str(REF), **PARAMS)
            tmp = OUT / f"_{name}_{seed}.wav"
            ta.save(str(tmp), w, m.sr)
            segs, _ = wm.transcribe(str(tmp), language="it")
            heard = " ".join(s.text for s in segs)
            score = difflib.SequenceMatcher(None, words(text), words(heard)).ratio()
            dur = w.shape[-1] / m.sr
            fits = dur <= MAXLEN.get(name, 9) * 1.15
            print(f"{name} seme {seed}: {dur:.2f} s, parole {score:.2f} | {heard.strip()}", flush=True)
            key = (score >= 0.93 and fits, score, -dur)
            if best is None or key > best[0]:
                best = (key, tmp)
            if score >= 0.97 and fits:
                break
        best[1].replace(OUT / f"{name}.wav")
        for p in OUT.glob(f"_{name}_*.wav"):
            p.unlink()
        print(f"==> {name}: tenuta (parole {best[0][1]:.2f})", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
