"""AUDIO di "Who is Alex Donghi?" (28 s): voce di Alex + musica chiptune + effetti + mare. PROVA 12/12/2026.

Gerarchia fissa (Bibbia 5.5): VOCE > MUSICA > EFFETTI, misurata sulle tracce separate come in Made in Italy:
musica circa 17 dB sotto la voce mentre parla (9 dB senza voce), effetti ancora più sotto. Il mare sta con gli effetti,
solo in spiaggia (0-3 s e 21,4-28 s), e all'inizio e alla fine ha lo stesso livello (loop). -14 LUFS, picco <= -1,8 dBTP dopo l'AAC.

Uso: python3 -m tools.audio_who_is_alex [voce]  -> output/who_is_alex/audio_prova.wav e .m4a
(la voce va generata prima: tools/voce_who_is_alex.py <voce> -> audio/voice/who_is_alex/<voce>.wav + pezzi.json)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import numpy as np

from engine.audio import song_who_is_alex as SONG
from engine.audio import synth as S
from tools.video_made_in_italy import limita, misura

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = 28.0
LIV = {"musica": -9.0, "musica_sotto": -18.5, "effetti": -14.0, "effetti_sotto_voce": -6.0, "mare": -19.0}


def _hp(x, fc, ordine=16):
    X = np.fft.rfft(x, axis=0)
    fq = np.fft.rfftfreq(x.shape[0], 1 / S.SR)
    return np.fft.irfft(X * (1 / np.sqrt(1 + (fc / np.maximum(fq, 1)) ** ordine))[:, None], n=x.shape[0], axis=0)


def audio(path, voce_nome="am_michael"):
    d = os.path.join(ROOT, "audio", "voice", "who_is_alex")
    info = json.load(open(os.path.join(d, "pezzi.json")))
    voce = S.load_wav(os.path.join(d, f"{voce_nome}.wav"), DUR)[: int(DUR * S.SR)]
    spans = [(p["inizio"], p["fine"]) for p in info["pezzi"]]
    sr = S.SR
    parla = np.zeros(len(voce), bool)
    for t0, t1 in spans:
        parla[int(t0 * sr):int(t1 * sr)] = True

    def rms(x, m):
        return float(np.sqrt(np.mean(x[m] ** 2)) + 1e-12)

    voce = _hp(voce, 300)                                  # la banda della cassa resta alla musica (120 BPM)
    rv = rms(voce, parla)
    mus = SONG.musica(DUR)
    fx = SONG.effetti(SONG.CUES, DUR)
    sotto = S.duck_env(DUR, spans, 10 ** ((LIV["musica_sotto"] - LIV["musica"]) / 20), 0.08)[:, None]
    mus = mus * (10 ** (LIV["musica"] / 20) * rv / rms(mus, ~parla))
    basso = mus - _hp(mus, 150, 8)
    sotto_b = S.duck_env(DUR, spans, 10 ** (-8 / 20), 0.08)[:, None]      # cassa e basso scendono meno (120 BPM)
    mus = (mus - basso) * sotto + basso * sotto_b
    attivo = np.abs(fx).max(1) > 1e-3
    fxd = S.duck_env(DUR, spans, 10 ** (LIV["effetti_sotto_voce"] / 20), 0.05)[:, None]
    fx = fx * (10 ** (LIV["effetti"] / 20) * rv / rms(fx, attivo)) * fxd
    # mare: solo in spiaggia (0-3 s e 21,4-28 s, dissolvenze di 0,3 s), sotto la voce come gli effetti
    t = np.arange(len(voce)) / sr
    spiaggia = np.clip(np.minimum((3.15 - t) / 0.3, 1), 0, 1) + np.clip((t - 21.25) / 0.3, 0, 1)
    m = SONG.mare(DUR)
    m = m * (10 ** (LIV["mare"] / 20) * rv / rms(m, np.ones(len(m), bool))) * np.clip(spiaggia, 0, 1)[:, None] * fxd
    for nome, x in (("voce", voce), ("musica", mus), ("effetti", fx), ("mare", m)):
        print(f"  {nome:8s} sotto la voce {20 * np.log10(rms(x, parla) / rv):6.1f} dB   "
              f"senza voce {20 * np.log10(rms(x, ~parla) / rv):6.1f} dB")
    gain, tetto = 1.0, -3.0
    for _ in range(8):
        out = (mus + fx + m + voce) * gain
        out = S.band_limit(limita(out, 10 ** (tetto / 20)), 11000)
        nf = int(0.02 * sr)
        ramp = np.linspace(0, 1, nf)[:, None]
        out[:nf] *= ramp
        out[-nf:] *= ramp[::-1]
        S.write_wav(path, out)
        lu = misura(path)
        if abs(lu["lufs"] + 14) < 0.4 and lu["true_peak_dbtp"] <= -1.8:
            break
        if lu["true_peak_dbtp"] > -1.8:
            tetto -= lu["true_peak_dbtp"] + 1.8 + 0.2
        gain *= 10 ** ((-14 - lu["lufs"]) / 20)
    print("audio:", lu)
    return path


if __name__ == "__main__":
    v = sys.argv[1] if len(sys.argv) > 1 else "am_michael"
    p = os.path.join(ROOT, "output", "who_is_alex", "audio_prova.wav")
    audio(p, v)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-c:a", "aac", "-b:a", "192k", p.replace(".wav", ".m4a")],
                   check=True)
    print(p.replace(".wav", ".m4a"))
