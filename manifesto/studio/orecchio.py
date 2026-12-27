"""orecchio.py file.wav ...: quanto e' viva una voce. Intonazione (semitoni), volume, ritmo, pause, naturalezza stimata (UTMOS), parole capite (Whisper)."""
import sys, json, os, warnings, numpy as np, torch, librosa, parselmouth
warnings.filterwarnings("ignore"); torch.set_num_threads(4); import os; M = os.environ.get("VOCI_PESI", "/home/user/voci/modelli")
_u = None; _w = {}
def utmos(y16):
    global _u
    if _u is None: _u = torch.jit.load(M + "/utmos/utmos_cpu.jit", map_location="cpu").eval()
    with torch.no_grad(): return float(_u(torch.tensor(np.clip(y16, -1, 1) * 32767)[None].float()))      # vuole campioni a 16 bit: con -1..1 torna sempre 3,42
def parole(p, prompt=None, lingua="en"):
    k = "whisper_small" if lingua == "en" else "whisper_multi"      # il primo capisce solo l'inglese, ma meglio
    if k not in _w:
        from faster_whisper import WhisperModel
        _w[k] = WhisperModel(M + "/" + k, device="cpu", compute_type="int8", cpu_threads=4)
    s, _ = _w[k].transcribe(librosa.load(p, sr=16000)[0], language=lingua, word_timestamps=True, beam_size=5, condition_on_previous_text=False, initial_prompt=prompt)
    return [(w.word.strip(), round(w.start, 2), round(w.end, 2), round(w.probability, 2)) for x in s for w in x.words]
def misura(p):
    y, sr = librosa.load(p, sr=24000); i = np.nonzero(np.abs(y) > .01 * np.abs(y).max())[0]; y = y[i[0]:i[-1]]; d = len(y) / sr
    S = parselmouth.Sound(y.astype(np.float64), sr); g = S.to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=700, very_accurate=False, voicing_threshold=.5).selected_array["frequency"]; g = g[g > 0]      # due passate: prima si cerca la voce (uomo, donna, bambino), poi si misura solo attorno a lei
    q = np.percentile(g, [25, 75]) if len(g) > 8 else [150, 250]; f = S.to_pitch_ac(time_step=.01, pitch_floor=max(50, q[0] * .62), pitch_ceiling=min(900, q[1] * 2.3), very_accurate=False, voicing_threshold=.5).selected_array["frequency"]
    v = f[f > 0] if (f > 0).sum() > 8 else np.array([1., 1.]); med = np.median(v); st = 12 * np.log2(v / med); st = st[np.abs(st) < 16]      # sussurro: niente altezza
    e = librosa.feature.rms(y=y, frame_length=960, hop_length=240)[0]; db = 20 * np.log10(e + 1e-6); voce = db > db.max() - 32; mu = db[voce]
    pause = []; n = 0
    for a in voce:
        if a:
            if n >= 15: pause.append(n / 100)
            n = 0
        else: n += 1
    salti = np.abs(np.diff(st)); return dict(durata=round(d, 2), altezza=round(float(med)), intonazione=round(float(st.std()), 2), escursione=round(float(np.percentile(st, 97) - np.percentile(st, 3)), 1), volume=round(float(mu.std()), 1), pause=[round(x, 2) for x in pause], utmos=round(utmos(librosa.resample(y, orig_sr=sr, target_sr=16000)), 2))
if __name__ == "__main__":
    for p in sys.argv[1:]:
        r = misura(p); w = parole(p); print(os.path.basename(p), json.dumps(r)); print("    ", " ".join(x[0] for x in w), flush=True)
