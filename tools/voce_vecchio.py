"""Provini voce di "Il vecchio italiano" (PROVA 27/12/2026): 2 voci per il Nonno, 2 per l'Uomo, più Alex sottovoce.

Kokoro ONNX locale (modelli in /home/user/voci, vedi tools/voce_la_freccia.py). Il Nonno nasce da un mix di voci,
abbassato di tono con rubberband di ffmpeg e più lento degli altri.
  python3 -m tools.voce_vecchio            -> output/vecchio_italiano/provini_voci.mp4
  python3 -m tools.voce_vecchio controlla  -> trascrizione automatica dei provini + durate di tutto il copione
"""
import json
import subprocess
import sys

import numpy as np
import soundfile as sf

from tools import voce_la_freccia as V

V.OUT = V.ROOT / "output" / "vecchio_italiano"
WAV = V.OUT / "_voci"
SR = V.SR
# nome -> (descrizione, mix, velocità, semitoni, formanti seguono il tono?)
VOCI = {
    "NONNO 1": ("roca e bonaria", {"im_nicola": 0.55, "em_santa": 0.45}, 1.08, -1.5),
    "NONNO 2": ("bassa e brontolona", {"im_nicola": 0.6, "bm_george": 0.4}, 1.04, -3.5),
    "UOMO 1": ("giovane e lagnoso", {"im_nicola": 0.5, "am_puck": 0.5}, 1.18, 2.0),
    "UOMO 2": ("adulto e stanco", {"im_nicola": 0.5, "pm_alex": 0.5}, 1.12, 0.0),
    "ALEX": ("la sua voce, sottovoce", {"im_nicola": 0.6, "am_michael": 0.4}, 1.20, 0.0),
}
NONNO = ["Una volta sì che si stava bene!", "Alla tua età io lavoravo!", "Sono distrutto.",
         "Non sono un medico, ma... latte e miele.", "Non si sa mai!", "Benvenuto."]
UOMO = ["Ho la febbre.", "E la macchina non parte."]
ALEX = ["Il vecchio italiano. Non sa niente... ma te lo spiega."]
# copione intero: (scena, chi, testo, pronuncia)
COPIONE = [
    (1, "A", ALEX[0]), (2, "A", "Vive nel presente. Contro la sua volontà."), (2, "N", NONNO[0]),
    (2, "A", "Avevano il bagno in cortile."), (3, "N", NONNO[1]), (3, "A", "Infatti è in pensione da trent'anni."),
    (3, "N", NONNO[2]), (4, "N", "Di Internet non mi fido!"),
    (4, "A", "Poi legge che domani spengono il sole... e avvisa trentasette gruppi."), (4, "N", "Pronto? Pronto?!"),
    (4, "A", "Quello è il telecomando."), (5, "U", UOMO[0]), (5, "N", NONNO[3]), (5, "U", UOMO[1]),
    (5, "N", "Latte e miele."), (6, "N", NONNO[4]), (6, "A", "Ha il caricabatterie del novantotto. Il telefono, no."),
    (7, "A", "Per fortuna io sono diverso. Io sono moderno."), (7, "A", "Sempre con quel telefono!"),
    (7, "A", "Ai miei tempi!"), (7, "N", NONNO[5]), (7, "A", "Capisci?")]
DURATE = {1: 4, 2: 8, 3: 10, 4: 10, 5: 8, 6: 8, 7: 12}


def dici(nome, testo):
    _, mix, vel, semi = VOCI[nome]
    s, _ = V.kokoro().create(testo, voice=V.stile(mix), speed=vel, lang="it")
    s = V.pulisci(np.asarray(s, np.float32))
    if semi:
        WAV.mkdir(parents=True, exist_ok=True)
        a, b = WAV / "_a.wav", WAV / "_b.wav"
        sf.write(a, s, SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(a), "-af",
                        f"rubberband=pitch={2 ** (semi / 12):.5f}", "-ar", str(SR), str(b)], check=True)
        s = V.pulisci(sf.read(b, dtype="float32")[0])
    return s / max(1e-6, np.abs(s).max()) * 0.8


def provini():
    seg = []
    for nome, v in VOCI.items():
        frasi = NONNO if "NONNO" in nome else UOMO if "UOMO" in nome else ALEX
        a = np.concatenate([np.concatenate([dici(nome, t), V.zitto(0.45)]) for t in frasi])
        WAV.mkdir(parents=True, exist_ok=True)
        sf.write(WAV / f"{nome.replace(' ', '_')}.wav", a, SR)
        col = V.ARANCIO if "NONNO" in nome else V.ROSSO if "UOMO" in nome else V.BLU
        seg.append((np.concatenate([V.zitto(0.8), a]), [(nome, col), (v[0], V.BIANCO)]))
    return V.mp4(seg, "provini_voci")


def controlla():
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    for nome in VOCI:
        x = sf.read(WAV / f"{nome.replace(' ', '_')}.wav", dtype="float32")[0]
        x = np.interp(np.arange(0, len(x), SR / 16000), np.arange(len(x)), x).astype(np.float32)     # 16 kHz
        s, _ = m.transcribe(x, language="it")
        print(f"{nome}: {' '.join(x.text.strip() for x in s)}")
    for nn, nu in (("NONNO 1", "UOMO 1"), ("NONNO 2", "UOMO 2")):
        tot = {k: 0.0 for k in DURATE}
        for sc, chi, t in COPIONE:
            tot[sc] += len(dici({"A": "ALEX", "N": nn, "U": nu}[chi], t)) / SR
        print(nn, "+", nu, {k: f"{v:.1f}/{DURATE[k]}" for k, v in tot.items()}, f"totale {sum(tot.values()):.1f} s")


SCELTE = {"A": "ALEX", "N": "NONNO 1", "U": "UOMO 2"}          # approvate da Giulio il 27/12/2026


def registra():
    """Tutto il copione con le voci scelte: audio/voice/vecchio_italiano/NN.wav + durate.json."""
    out = V.ROOT / "audio" / "voice" / "vecchio_italiano"
    out.mkdir(parents=True, exist_ok=True)
    righe = []
    for i, (sc, chi, t) in enumerate(COPIONE):
        a = dici(SCELTE[chi], t)
        sf.write(out / f"{i:02d}.wav", a, SR)
        righe.append({"n": i, "scena": sc, "chi": chi, "testo": t, "durata": round(len(a) / SR, 2)})
    (out / "durate.json").write_text(json.dumps(righe, ensure_ascii=False, indent=1))
    for r in righe:
        print(r["n"], r["scena"], r["chi"], r["durata"], r["testo"])


if __name__ == "__main__":
    if "registra" in sys.argv:
        registra()
        sys.exit()
    controlla() if "controlla" in sys.argv else print(provini())
