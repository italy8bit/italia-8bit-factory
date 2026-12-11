"""Voce inglese di "5 pastas, 5 pairings" con Kokoro (ONNX, gratuito, locale), voce af_heart come Made in Italy.

Va lanciato col Python dove è installato kokoro-onnx (fuori dal progetto):
  /home/user/voci/.venv/bin/python tools/voce_pasta.py [voce] [cartella]
  -> audio/voice/5_pastas_af_heart/<id>.wav + lines.json
Modello: /home/user/voci/kokoro-v1.0.onnx e voices-v1.0.bin (release di kokoro-onnx su GitHub).

Pronuncia dei nomi italiani (tabella del prompt video, sezione 6): le parole tra {graffe} non passano dal
fonemizzatore inglese, che le storpia ("Penne" -> "pen", "Fusilli" -> "fiusilli"), ma sono scritte in fonemi a mano.
La parolaccia non si registra: la battuta del ketchup è in due pezzi ("..., not" + "ketchup.") e in mezzo va il bip
chiptune (tools/video_pasta.py).
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
MOD = Path("/home/user/voci")
SR = 24000

IPA = {  # PEN-neh, far-FAL-leh, spa-GET-tee, kon-KEE-lyeh, foo-ZEE-lee, kar-bo-NAH-rah, bo-lo-NYAY-zeh, chow
    "Penne": "pˈɛneɪ", "Farfalle": "fɑːɹfˈɑːleɪ", "Spaghetti": "spɑːɡˈɛti", "Conchiglie": "kɑːŋkˈiːljeɪ",
    "Fusilli": "fuːzˈiːli", "Carbonara": "kˌɑːɹboʊnˈɑːɹə", "Bolognese": "bˌoʊloʊnjˈeɪzeɪ", "Ciao": "tʃˈaʊ",
}

# id, testo del sottotitolo, testo detto ({Parola} = pronuncia italiana)
BATTUTE = [
    ("h1", "Five pastas.", "Five pastas."),
    ("h2", "Five perfect partners.", "Five perfect partners."),
    ("h3", "Stop mixing them up.", "Stop mixing them up."),
    ("pe_a", "Penne. Ten to twelve minutes.", "{Penne}. Ten to twelve minutes."),
    ("pe_c", "Oil and Parmesan.", "Oil and Parmesan."),
    ("pe_d1", "Fridge empty? Dinner solved.", "Fridge empty? Dinner solved."),
    ("pe_d2", "And somehow it still wins.", "And somehow, it still wins."),
    ("fa_a", "Farfalle. Eleven to thirteen minutes.", "{Farfalle}. Eleven to thirteen minutes."),
    ("fa_c", "Pesto.", "Pesto."),
    ("fa_d1", "Looks like a bow tie,", "Looks like a bow tie,"),
    ("fa_d2", "tastes like a green hug.", "tastes like a green hug."),
    ("sp_a", "Spaghetti. Nine to twelve minutes.", "{Spaghetti}. Nine to twelve minutes."),
    ("sp_c", "Carbonara.", "{Carbonara}."),
    ("sp_d1", "And please, no cream.", "And please, no cream."),
    ("sp_d2", "We need to talk about the cream.", "We need to talk about the cream."),
    ("co_a", "Conchiglie. Eleven to thirteen minutes.", "{Conchiglie}. Eleven to thirteen minutes."),
    ("co_c", "Bolognese.", "{Bolognese}."),
    ("co_d1", "Every shell is a tiny bowl.", "Every shell is a tiny bowl."),
    ("co_d2", "Still bringing the bread, though.", "Still bringing the bread, though."),
    ("fu_a", "Fusilli. Nine to eleven minutes.", "{Fusilli}. Nine to eleven minutes."),
    ("fu_c", "Tomato and basil.", "Tomato and basil."),
    ("fu_d1", "I said tomato, not", "I said tomato, not"),
    ("fu_d2", "ketchup.", "ketchup."),
    ("c1", "What's your favorite pasta?", "What's your favorite pasta?"),
    ("c2", "Let me know in the comments.", "Let me know in the comments."),
    ("c3", "Ciao!", "{Ciao}!"),
]
VELOCITA = {"af_heart": 1.0}
PIU_VELOCE = {"fu_d1": 0.95, "fu_d2": 0.92}       # battuta del ketchup: asciutta, un filo più lenta


def tts():
    from kokoro_onnx import Kokoro
    return Kokoro(str(MOD / "kokoro-v1.0.onnx"), str(MOD / "voices-v1.0.bin"))


def fonemi(k, detto):
    """Testo -> fonemi: le {Parole} italiane dalla tabella, il resto dal fonemizzatore inglese di Kokoro."""
    out = []
    for parte in re.split(r"(\{[A-Za-z]+\})", detto):
        if not parte.strip():
            continue
        if parte.startswith("{"):
            out.append(IPA[parte[1:-1]])
        else:
            p = parte.strip()
            if re.fullmatch(r"[.,!?]+", p):           # punteggiatura subito dopo la parola italiana
                out[-1] += p
            else:
                lead = re.match(r"^[.,!?]+", p)
                if lead:
                    out[-1] += lead.group(0)
                    p = p[lead.end():].strip()
                out.append(k.tokenizer.phonemize(p, "en-us"))
    return " ".join(out)


def trim(x, thr=0.008):
    i = np.nonzero(np.abs(x) > thr)[0]
    return x[max(0, i[0] - 100): i[-1] + 400] if len(i) else x


def tutte(voce="af_heart", d=None):
    k = tts()
    d = Path(d or ROOT / "audio" / "voice" / f"5_pastas_{voce}")
    d.mkdir(parents=True, exist_ok=True)
    meta = []
    for lid, mostrato, detto in BATTUTE:
        ph = fonemi(k, detto)
        a, sr = k.create(ph, voice=voce, speed=VELOCITA.get(voce, 1.0) * PIU_VELOCE.get(lid, 1.0), lang="en-us",
                         is_phonemes=True)
        assert sr == SR
        x = trim(np.asarray(a, np.float32))
        sf.write(d / f"{lid}.wav", x, SR)
        meta.append({"id": lid, "text": mostrato, "dur": round(len(x) / SR, 3), "phonemes": ph})
        print(f"{lid:6s} {len(x) / SR:.2f}s  {mostrato}   [{ph}]")
    (d / "lines.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    tutte(*(sys.argv[1:3]))
