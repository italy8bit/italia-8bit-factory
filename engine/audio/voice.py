"""Voce narrante femminile in italiano, GRATUITA e LOCALE: Piper TTS (pip install piper-tts, licenza MIT).

Voce: it_IT "paola" (medium, 22 kHz). Il modello (circa 63 MB) si scarica la prima volta in audio/voices/
(cartella ignorata da git). Nessuna API a pagamento, nessun servizio esterno durante il render.

    from engine.audio import voice
    clip = voice.say("Ciao!", speed=0.85)      # numpy float mono a synth.SR, silenzi ai bordi tagliati
Le frasi gia' sintetizzate restano in output/tmp/voce/ (stesso testo = stesso file, render veloce).
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
import urllib.request
import wave
from pathlib import Path

import numpy as np

from engine.audio.synth import SR

ROOT = Path(__file__).resolve().parents[2]
VOICES = ROOT / "audio" / "voices"
CACHE = ROOT / "output" / "tmp" / "voce"
MODEL = "it_IT-paola-medium"
URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/it/it_IT/paola/medium/"


def ensure_model() -> Path:
    VOICES.mkdir(parents=True, exist_ok=True)
    onnx = VOICES / f"{MODEL}.onnx"
    for name in (f"{MODEL}.onnx", f"{MODEL}.onnx.json"):
        dst = VOICES / name
        if not dst.exists():
            print("scarico la voce", name)
            urllib.request.urlretrieve(URL + name, dst)
    return onnx


def _read(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    n = int(len(x) * SR / sr)
    return np.interp(np.arange(n) * sr / SR, np.arange(len(x)), x)


def say(text: str, speed: float = 0.85) -> np.ndarray:
    """speed = length-scale di Piper (minore = piu' veloce). Restituisce mono float a SR, bordi muti tagliati."""
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{MODEL}|{speed}|{text}".encode()).hexdigest()[:16]
    wav = CACHE / f"{key}.wav"
    if not wav.exists():
        onnx = ensure_model()
        subprocess.run([sys.executable, "-m", "piper", "-m", str(onnx), "--length-scale", str(speed), "-f", str(wav)],
                       input=text.encode(), check=True, capture_output=True)
    x = _read(wav)
    nz = np.nonzero(np.abs(x) > 0.015)[0]
    if len(nz):
        x = x[max(0, nz[0] - int(0.02 * SR)):nz[-1] + int(0.06 * SR)]
    return x


def track(duration: float, lines: list) -> np.ndarray:
    """lines = [(tempo, testo) o (tempo, testo, speed)] -> traccia mono lunga `duration` secondi."""
    out = np.zeros(int(duration * SR))
    for item in lines:
        t, text = item[0], item[1]
        clip = say(text, *(item[2:3]))
        i0 = int(t * SR)
        n = min(len(clip), len(out) - i0)
        if n > 0:
            out[i0:i0 + n] += clip[:n]
    return out
