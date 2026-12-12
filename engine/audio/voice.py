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


STYLES = {
    # nome: (velocita' = length-scale, espressivita' noise_scale, ritmo noise_w, pausa tra frasi, voce calda si/no)
    "svelta": dict(speed=0.82, noise=0.5, w=0.33, pause=0.1, warm=False),
    "calda": dict(speed=0.95, noise=0.6, w=0.6, pause=0.25, warm=True),
    "racconto": dict(speed=1.02, noise=0.667, w=0.8, pause=0.35, warm=True),
    # C piu' allegra: un po' piu' svelta, piu' espressiva, voce alzata del 5% e piu' "presente" (2-4 kHz)
    "allegra": dict(speed=0.96, noise=0.8, w=0.9, pause=0.22, warm=True, pitch=1.05, bright=True),
    # CHIARA (11/12): la "allegra" si mangiava le parole e sembrava raffreddata (filtro caldo = acuti tagliati).
    # Piu' lenta, articolazione piu' regolare, pause piu' lunghe, NESSUN filtro caldo, solo un po' di presenza.
    "chiara": dict(speed=1.12, noise=0.55, w=0.6, pause=0.45, warm=False, bright=True),
    # meno "robotica" (12/12): piu' variazione di intonazione e di ritmo (noise/w vicini ai valori naturali di Piper),
    # un filo di stanza (senza togliere gli acuti), e ogni frase con un tono appena diverso (+-1,5%)
    "umana": dict(speed=1.08, noise=0.72, w=0.85, pause=0.38, warm=False, bright=True, room=True, drift=True),
    "umana2": dict(speed=1.04, noise=0.8, w=0.95, pause=0.4, warm=False, bright=True, room=True, drift=True),
}


def room(x: np.ndarray) -> np.ndarray:
    """Un filo di stanza: eco cortissima e chiara (niente filtro sugli acuti), cosi' la voce non e' 'secca'."""
    rng = np.random.default_rng(5)
    n = int(0.18 * SR)
    ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / (0.035 * SR))
    ir[: int(0.008 * SR)] = 0
    wet = np.convolve(x, ir)[: len(x)]
    wet *= 0.07 * (np.abs(x).max() / (np.abs(wet).max() + 1e-9))
    y = x + wet
    return y / (np.abs(y).max() + 1e-9) * np.abs(x).max()


def warm(x: np.ndarray) -> np.ndarray:
    """Voce piu' calda: bassi +3 dB (sotto 250 Hz), acuti piu' morbidi (sopra 5 kHz), un filo di eco di stanza."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 + 0.41 / (1 + (f / 250) ** 4)                 # +3 dB sui bassi
    g *= 1 / np.sqrt(1 + (f / 5000) ** 4)               # acuti morbidi
    y = np.fft.irfft(X * g, n=len(x))
    rng = np.random.default_rng(11)                     # eco corta (stanza piccola, 0,25 s)
    n = int(0.25 * SR)
    ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / (0.06 * SR))
    ir[: int(0.012 * SR)] = 0
    wet = np.convolve(y, ir)[: len(y)]
    wet *= 0.10 * (np.abs(y).max() / (np.abs(wet).max() + 1e-9))
    y = y + wet
    return y / (np.abs(y).max() + 1e-9) * (np.abs(x).max())


def say(text: str, speed: float | None = None, style: str = "svelta") -> np.ndarray:
    """Frase -> numpy float mono a SR, bordi muti tagliati. style = una voce di STYLES; speed la sostituisce."""
    st = dict(STYLES[style])
    if speed is not None:
        st["speed"] = speed
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{MODEL}|{sorted(st.items())}|{text}".encode()).hexdigest()[:16]
    wav = CACHE / f"{key}.wav"
    if not wav.exists():
        onnx = ensure_model()
        subprocess.run([sys.executable, "-m", "piper", "-m", str(onnx), "--length-scale", str(st["speed"]),
                        "--noise-scale", str(st["noise"]), "--noise-w", str(st["w"]),
                        "--sentence-silence", str(st["pause"]), "-f", str(wav)],
                       input=text.encode(), check=True, capture_output=True)
    x = _read(wav)
    nz = np.nonzero(np.abs(x) > 0.015)[0]
    if len(nz):
        x = x[max(0, nz[0] - int(0.02 * SR)):nz[-1] + int(0.06 * SR)]
    if st.get("bright"):
        X = np.fft.rfft(x)
        f = np.fft.rfftfreq(len(x), 1 / SR)
        x = np.fft.irfft(X * (1 + 0.26 * np.exp(-((f - 3000) / 1200) ** 2)), n=len(x))   # +2 dB a 3 kHz
    p = st.get("pitch", 1.0)
    if st.get("drift"):                             # tono appena diverso per ogni frase (fisso: dipende dal testo)
        p *= 1 + 0.015 * (int(hashlib.sha1(text.encode()).hexdigest()[:4], 16) / 65535 * 2 - 1)
    if p != 1.0:                                    # voce piu' alta (e appena piu' svelta)
        x = np.interp(np.arange(int(len(x) / p)) * p, np.arange(len(x)), x)
    if st.get("room"):
        x = room(x)
    return warm(x) if st["warm"] else x


def track(duration: float, lines: list) -> np.ndarray:
    """lines = [(tempo, testo), (tempo, testo, speed) o (tempo, testo, speed, style)] -> traccia mono."""
    out = np.zeros(int(duration * SR))
    for item in lines:
        t, text = item[0], item[1]
        clip = say(text, *(item[2:4]))
        i0 = int(t * SR)
        n = min(len(clip), len(out) - i0)
        if n > 0:
            out[i0:i0 + n] += clip[:n]
    return out


def load_external(path, rms_db: float = -15.5, fit: float | None = None, tempo: float = 1.0) -> np.ndarray:
    """Voce registrata fuori (Gemini, ChatGPT, microfono...): qualsiasi formato -> mono a SR, bordi muti tagliati,
    volume portato a rms_db (come la voce Piper). fit = durata massima in secondi: se la frase e' piu' lunga viene
    accelerata SENZA cambiare il tono (atempo di ffmpeg, al massimo +15%)."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    peak = np.abs(x).max() if len(x) else 0
    nz = np.nonzero(np.abs(x) > max(0.01, peak * 0.03))[0]
    if len(nz):
        x = x[max(0, nz[0] - int(0.02 * SR)):nz[-1] + int(0.08 * SR)]
    k = tempo
    if fit and len(x) / SR > fit:
        k = max(k, min(1.15, len(x) / SR / fit))
    if k > 1.001:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                              "-af", f"atempo={k:.4f}", "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(),
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).astype(np.float64)
    rms = np.sqrt((x ** 2).mean()) if len(x) else 1
    return x * (10 ** (rms_db / 20) / max(rms, 1e-6))
