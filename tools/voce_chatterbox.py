"""Provini Chatterbox (Resemble AI, codice MIT) per "La freccia": voce sintetica con enfasi e voce di Giulio trasformata.
Gira in un ambiente a parte con torch CPU (/home/user/venv_tts, `pip install chatterbox-tts`): il motore non ne dipende.
  /home/user/venv_tts/bin/python tools/voce_chatterbox.py tts  <ref.wav> <enfasi> <cfg> <uscita_dir> <indici...>
  /home/user/venv_tts/bin/python tools/voce_chatterbox.py vc   <sorgente.wav> <ref_timbro.wav> <uscita.wav>
Il testo delle battute viene da tools/voce_la_freccia.py (COPIONE), letto senza importare il resto del progetto.
"""
import ast
import sys
from pathlib import Path

import torch
import torchaudio as ta

ROOT = Path(__file__).resolve().parents[1]
torch.manual_seed(2026)


def copione():
    src = (ROOT / "tools" / "voce_la_freccia.py").read_text()
    nodo = next(n for n in ast.parse(src).body if isinstance(n, ast.Assign) and n.targets[0].id == "COPIONE")
    return ast.literal_eval(nodo.value)


def tts(ref, enfasi, cfg, out, indici):
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    C = copione()
    for i in indici:
        torch.manual_seed(int(__import__("os").environ.get("SEME", 2026)) + i)
        w = m.generate(C[i][2], language_id="it", audio_prompt_path=ref, exaggeration=enfasi, cfg_weight=cfg)
        ta.save(str(out / f"{i:02d}.wav"), w, m.sr)
        print("ok", i, C[i][2][:40], flush=True)


def vc(sorgente, ref, uscita):
    from chatterbox.vc import ChatterboxVC
    m = ChatterboxVC.from_pretrained(device="cpu")
    w = m.generate(sorgente, target_voice_path=ref)
    ta.save(uscita, w, m.sr)
    print("ok vc", uscita)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "tts":
        tts(a[1], float(a[2]), float(a[3]), a[4], [int(x) for x in a[5:]])
    else:
        vc(a[1], a[2], a[3])
