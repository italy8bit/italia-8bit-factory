"""Voce del lupo con Google Cloud Text-to-Speech (servizio esterno opzionale, master v6 sezione 4E).

La chiave NON sta nel codice: è un segreto di rete dell'ambiente (intestazione X-Goog-Api-Key per
texttospeech.googleapis.com) che il proxy aggiunge da solo alle richieste.

Idea dell'accento: una voce ITALIANA legge il testo inglese -> inglese con accento italiano naturale; le esclamazioni
italiane (scritte tra *asterischi* nel copione) sono lette dalla stessa voce, quindi suonano italiane vere.

- voices(lang)                         elenco delle voci disponibili
- say(text, voice, rate, pitch)        una battuta -> audio float stereo 48 kHz (con cache in audio/tts_cache/)
- line_ssml(text)                      converte il testo del copione in SSML: (pausa) -> <break>, MAIUSCOLE -> enfasi
- voice_track(lines, total, ...)       monta tutte le battute ai loro tempi -> traccia della voce + durate reali

Uso rapido: python3 -m engine.tts voci        -> output/voce_provini.wav (stessa battuta con ogni voce maschile)
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np

API = "https://texttospeech.googleapis.com/v1"
SR = 48000
CACHE = Path("audio/tts_cache")


def _post(path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method="POST" if body is not None else "GET",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")[:400]
        raise RuntimeError(f"Google TTS ha risposto {e.code}: {msg}") from None


def voices(lang: str = "it-IT") -> list[dict]:
    return _post(f"/voices?languageCode={lang}").get("voices", [])


def line_ssml(text: str, pause: float = 0.5) -> str:
    """(pausa) -> pausa di mezza battuta, (pausa lunga) -> una battuta, ... -> piccola pausa,
    PAROLE IN MAIUSCOLO -> enfasi forte, *italiano* -> stessa voce, un filo più lenta e più alta (esclamazione)."""
    t = text.replace("&", "and")
    t = re.sub(r"\(pausa lunga\)", f'<break time="{int(pause * 2000)}ms"/>', t)
    t = re.sub(r"\(pausa\)", f'<break time="{int(pause * 1000)}ms"/>', t)
    t = re.sub(r"\[[^\]]*\]", "", t)                                     # azioni del copione: non si leggono
    t = re.sub(r"\.\.\.", '<break time="350ms"/>', t)
    t = re.sub(r"\*([^*]+)\*", r'<prosody rate="92%" pitch="+2st">\1</prosody>', t)
    t = re.sub(r"\b([A-Z]{2,}[A-Z!']*)\b", lambda m: f'<emphasis level="strong">{m.group(1).capitalize()}</emphasis>', t)
    return f"<speak>{t.strip()}</speak>"


def say(text: str, voice: str = "it-IT-Wavenet-D", rate: float = 1.0, pitch: float = -2.0, ssml: bool = True) -> np.ndarray:
    """Sintetizza una battuta; restituisce stereo float -1..1 a 48 kHz. Le battute già fatte si leggono dalla cache."""
    lang = "-".join(voice.split("-")[:2])
    inp = {"ssml": line_ssml(text)} if ssml else {"text": text}
    body = {"input": inp, "voice": {"languageCode": lang, "name": voice},
            "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": SR, "speakingRate": rate, "pitch": pitch}}
    key = hashlib.sha1(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]
    CACHE.mkdir(parents=True, exist_ok=True)
    wav = CACHE / f"{key}.wav"
    if not wav.exists():
        import base64
        audio = base64.b64decode(_post("/text:synthesize", body)["audioContent"])
        wav.write_bytes(audio)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def trim(x: np.ndarray, thr: float = 0.01) -> np.ndarray:
    """Toglie il silenzio iniziale e finale (così la battuta parte davvero al suo tempo)."""
    a = np.abs(x).max(axis=1)
    idx = np.nonzero(a > thr)[0]
    return x[max(0, idx[0] - 240): idx[-1] + 2400] if len(idx) else x


def voice_track(lines: list[dict], total: float, voice: str, rate: float = 1.0, pitch: float = -2.0):
    """lines: [{t0, text, (rate)}] -> (traccia stereo lunga `total`, [{t0, t1, text}] con le durate VERE della voce).
    Le durate vere servono al lip sync: la bocca del lupo si muove esattamente quanto parla."""
    buf = np.zeros((int(total * SR), 2))
    timed = []
    for ln in lines:
        x = trim(say(ln["text"], voice, ln.get("rate", rate), ln.get("pitch", pitch)))
        i0 = int(ln["t0"] * SR)
        n = min(len(x), len(buf) - i0)
        if n <= 0:
            continue
        buf[i0:i0 + n] += x[:n]
        timed.append({"t0": ln["t0"], "t1": ln["t0"] + n / SR, "text": re.sub(r"\[[^\]]*\]|\*|\(pausa( lunga)?\)", "", ln["text"]).strip()})
    return np.clip(buf, -1, 1), timed


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "voci":
        from engine.audio.synth import write_wav
        vs = [v for v in voices("it-IT") if v.get("ssmlGender") == "MALE"]
        print("voci maschili it-IT:", ", ".join(v["name"] for v in vs))
        line = "STOP! Put down the capsule. (pausa) Slowly. *Mamma mia!*"
        parts, names = [], []
        for v in vs:
            try:
                x = trim(say(line, v["name"]))
            except RuntimeError as e:                      # alcune voci (es. Chirp) non accettano SSML
                try:
                    x = trim(say(line.replace("(pausa)", "...").replace("*", ""), v["name"], ssml=False))
                except RuntimeError:
                    print("  salto", v["name"], str(e)[:80]); continue
            parts += [x, np.zeros((int(0.8 * SR), 2))]
            names.append(v["name"])
        write_wav("output/voce_provini.wav", np.concatenate(parts) * 0.9)
        Path("output/voce_provini.txt").write_text("\n".join(f"{i + 1}. {n}" for i, n in enumerate(names)) + "\n")
        print("ordine dei provini:", ", ".join(f"{i + 1}={n}" for i, n in enumerate(names)))
