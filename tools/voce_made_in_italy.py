"""Voce inglese di "Made in Italy" con Kokoro (ONNX, gratuito, locale).

Va lanciato col Python dove è installato kokoro-onnx (fuori dal progetto):
  /home/user/voci/.venv/bin/python tools/voce_made_in_italy.py campioni      -> output/made_in_italy/voce_<voce>.wav
  /home/user/voci/.venv/bin/python tools/voce_made_in_italy.py <voce> <dir>  -> una battuta per file + lines.json
Modello: /home/user/voci/kokoro-v1.0.onnx e voices-v1.0.bin (release di kokoro-onnx su GitHub).
La pronuncia dei nomi italiani è scritta "all'inglese" (tabella del prompt video, sezione 6).
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
MOD = Path("/home/user/voci")
SR = 24000

# testo mostrato -> testo detto (pronuncia)
BATTUTE = [
    ("intro", "Made in Italy.", "Made in Italy."),
    ("intro2", "One brand per region.", "One brand per region."),
    ("b01", "Grivel.", "Gree-vell."),
    ("b02", "Ferrero. Yes, the Nutella guys.", "Ferrero. Yes, the Nutella guys."),
    ("b03", "Armani.", "Armani."),
    ("b04", "Loacker.", "Lo-ahker."),
    ("b05", "Benetton.", "Benetton."),
    ("b06", "illy.", "Illy."),
    ("b07", "Costa.", "Costa."),
    ("b08", "Ferrari. Everybody, stand up.", "Ferrari. Everybody, stand up."),
    ("b09", "Gucci.", "Gucci."),
    ("b10", "Perugina.", "Peru-jeena."),
    ("b11", "Tod's.", "Tod's."),
    ("b12", "Eni.", "Eh-nee."),
    ("b13", "De Cecco.", "Deh Checko."),
    ("b14", "La Molisana.", "La Moleezahna."),
    ("b15", "MSC.", "M. S. C."),
    ("b16", "Natuzzi.", "Nah-tootsy."),
    ("b17", "Amaro Lucano.", "Amaro Loo-kahno."),
    ("b18", "Amaro del Capo.", "Amaro del Kahpo."),
    ("b19", "Averna. Third amaro. Dinner never ends.", "Ah-vairna. Third amaro. Dinner never ends."),
    ("b20", "Ichnusa.", "Eek-noosa."),
    ("out1", "How many did you know?", "How many did you know?"),
    ("out2", "Comment your score out of twenty.", "Comment your score out of twenty."),
]
CAMPIONI = {"af_heart": 1.05, "am_michael": 1.05}
# battute più veloci perché stiano nella loro finestra (Ferrero e Amaro del Capo: 1 s; Averna: 2 s prima di Ichnusa)
VELOCITA = {"b02": 1.12, "b18": 1.12, "b19": 1.3}


def tts():
    from kokoro_onnx import Kokoro
    return Kokoro(str(MOD / "kokoro-v1.0.onnx"), str(MOD / "voices-v1.0.bin"))


def trim(x, thr=0.008):
    i = np.nonzero(np.abs(x) > thr)[0]
    return x[max(0, i[0] - 100): i[-1] + 400] if len(i) else x


def battuta(k, voce, testo, speed):
    a, sr = k.create(testo, voice=voce, speed=speed, lang="en-us")
    assert sr == SR
    return trim(np.asarray(a, np.float32))


def campioni():
    k = tts()
    out = ROOT / "output" / "made_in_italy"
    out.mkdir(parents=True, exist_ok=True)
    for voce, sp in CAMPIONI.items():
        parti = []
        for _, _, detto in BATTUTE:
            parti += [battuta(k, voce, detto, sp), np.zeros(int(0.35 * SR), np.float32)]
        x = np.concatenate(parti)
        sf.write(out / f"voce_{voce}.wav", x, SR)
        print(voce, f"{len(x) / SR:.1f} s")


def tutte(voce, d):
    k = tts()
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    meta = []
    for lid, mostrato, detto in BATTUTE:
        x = battuta(k, voce, detto, CAMPIONI.get(voce, 1.05) * VELOCITA.get(lid, 1.0))
        sf.write(d / f"{lid}.wav", x, SR)
        meta.append({"id": lid, "text": mostrato, "dur": round(len(x) / SR, 3)})
        print(lid, f"{len(x) / SR:.2f}s", mostrato)
    (d / "lines.json").write_text(json.dumps(meta, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "campioni":
        campioni()
    else:
        tutte(sys.argv[1], sys.argv[2])
