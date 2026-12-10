"""VOCE DI ALEX per "La guerra di Natale" (PROVA, 10/12/2026): clona il timbro del campione
audio/voice/alex/prova_voce.wav (scelta di Giulio: "usa il campione di prova, vediamo cosa esce") con
Chatterbox multilingue in italiano, una battuta per file. Gira FUORI dal motore, nell'ambiente /home/user/voci/.cb
(vedi docs/NOTE_TECNICHE.md, sezione voce). Uso:
  /home/user/voci/.cb/bin/python tools/voce_dolci.py [id,id] -> audio/voice/pandoro_panettone/<id>.wav (24 kHz)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "audio/voice/pandoro_panettone"
REF = ROOT / "audio/voice/alex/prova_voce.wav"
BATTUTE = json.loads((OUT / "script.json").read_text())


def main(only=None):
    import torch
    import torchaudio
    import perth
    perth.PerthImplicitWatermarker = perth.DummyWatermarker   # filigrana "perth" assente: si usa quella vuota
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    _load = torch.load                                   # i pesi sono salvati per CUDA: qui si gira su CPU
    torch.load = lambda *a, **k: _load(*a, **dict(k, map_location="cpu"))
    torch.manual_seed(0)
    m = ChatterboxMultilingualTTS.from_pretrained(torch.device("cpu"))
    for b in BATTUTE:
        if only and b["id"] not in only:
            continue
        torch.manual_seed(b.get("seed", 0))
        wav = m.generate(b["testo"], language_id="it", audio_prompt_path=str(REF),
                         exaggeration=b.get("exag", 0.6), cfg_weight=b.get("cfg", 0.5), temperature=0.7)
        torchaudio.save(str(OUT / f"{b['id']}.wav"), wav, m.sr)
        print(b["id"], round(wav.shape[-1] / m.sr, 2), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1].split(",") if len(sys.argv) > 1 else None)
