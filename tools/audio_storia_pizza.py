"""AUDIO di "The history of pizza" (90 s): voci (Alex + Spicchio) + musica chiptune + effetti. PROVA 14/12/2026.

Gerarchia fissa (Bibbia 5.5): VOCE > MUSICA > EFFETTI, come "Who is Alex Donghi?": musica circa 17 dB sotto la voce
mentre parla, effetti ancora più sotto. -14 LUFS, picco <= -1,8 dBTP dopo l'AAC.
Gli effetti stanno sui tempi del montaggio (tools/proof_storia_pizza.py): whoosh sui whip-pan, pop sulle scritte,
boom sullo shock e sull'IMPACT, blip sulle 12 pizze, fischio del parcheggiatore, scratch, sfrigolio, click delle luci.

Uso: python3 -m tools.audio_storia_pizza  -> output/storia_pizza/audio_prova.wav e .m4a
(le voci vanno generate prima: tools/voce_storia_pizza.py -> audio/voice/storia_pizza/voce.wav + pezzi.json)
"""
from __future__ import annotations

import json
import os
import subprocess

import numpy as np

from engine.audio import song_storia_pizza as SONG
from engine.audio import synth as S
from tools import proof_storia_pizza as PS
from tools.audio_who_is_alex import LIV, _hp
from tools.video_made_in_italy import limita, misura

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = 90.0
T, E = PS.T, PS.E


def cues():
    c = [(0.0, "whoosh"), (PS.SHOTS[-1][0], "whoosh")]
    c += [(t - 0.2, "whoosh") for t in PS.TAGLI_WHIP]
    c += [(a, "pop") for a, _, _, _, _ in PS.SCRITTE]
    c += [(0.62, "pop"), (E("hook") + 0.12, "boom"), (PS.T_IMP[0], "boom")]
    c += [(PS.parola_t("rent", "twelve") + 0.05 * k, "blip", k) for k in range(12)]
    c += [(E("marg") + 0.15, "fischio"), (T("except") - 0.15, "scratch")]
    c += [(PS.SHOTS[15][0] + 0.1, "sfrigolio", 3.0), (T("eat") - 0.1, "sfrigolio", 1.9)]
    c += [(PS.SHOTS[8][0] + 0.1, "onde")]
    c += [(T("closed") + 0.05 + 0.06 * k, "click") for k in range(29)]
    c += [(T("unesco") - 0.3, "fuoco", 2.4)]
    c += [(T("pine") - 0.15, "pop"), (T("andme") - 0.3, "riser")]
    return c


def audio(path):
    d = os.path.join(ROOT, "audio", "voice", "storia_pizza")
    info = json.load(open(os.path.join(d, "pezzi.json")))
    voce = S.load_wav(os.path.join(d, "voce.wav"), DUR)[: int(DUR * S.SR)]
    spans = [(p["inizio"], p["fine"]) for p in info["pezzi"] if p["chi"] != "-"]
    sr = S.SR
    parla = np.zeros(len(voce), bool)
    for t0, t1 in spans:
        parla[int(t0 * sr):int(t1 * sr)] = True

    def rms(x, m):
        return float(np.sqrt(np.mean(x[m] ** 2)) + 1e-12)

    voce = _hp(voce, 300)
    rv = rms(voce, parla)
    mus = SONG.musica(DUR, scratch=T("except") - 0.15)
    fx = SONG.effetti(cues(), DUR)
    sotto = S.duck_env(DUR, spans, 10 ** ((LIV["musica_sotto"] - LIV["musica"]) / 20), 0.08)[:, None]
    mus = mus * (10 ** (LIV["musica"] / 20) * rv / rms(mus, ~parla))
    basso = mus - _hp(mus, 150, 8)
    sotto_b = S.duck_env(DUR, spans, 10 ** (-8 / 20), 0.08)[:, None]
    mus = (mus - basso) * sotto + basso * sotto_b
    attivo = np.abs(fx).max(1) > 1e-3
    fxd = S.duck_env(DUR, spans, 10 ** (LIV["effetti_sotto_voce"] / 20), 0.05)[:, None]
    fx = fx * (10 ** (LIV["effetti"] / 20) * rv / rms(fx, attivo)) * fxd
    for nome, x in (("voce", voce), ("musica", mus), ("effetti", fx)):
        print(f"  {nome:8s} sotto la voce {20 * np.log10(rms(x, parla) / rv):6.1f} dB   "
              f"senza voce {20 * np.log10(rms(x, ~parla) / rv):6.1f} dB")
    gain, tetto = 1.0, -3.0
    for _ in range(8):
        out = (mus + fx + voce) * gain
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
    p = os.path.join(ROOT, "output", "storia_pizza", "audio_prova.wav")
    audio(p)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-c:a", "aac", "-b:a", "192k", p.replace(".wav", ".m4a")],
                   check=True)
    print(p.replace(".wav", ".m4a"))
