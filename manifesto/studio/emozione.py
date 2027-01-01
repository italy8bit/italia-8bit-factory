"""emozione.py file.wav ...: che emozione si sente in una ripresa (paura, rabbia, tristezza, sorpresa, allegria, disgusto, neutra, in percentuale), quanto si muove l'intonazione e che cosa si capisce.
Serve a scegliere una voce espressiva senza poterla ascoltare. Pesi: r-f/wav2vec-english-speech-emotion-recognition da Hugging Face (licenza Apache-2.0, 1,3 GB) in VOCI_PESI/emozioni:
  hf download r-f/wav2vec-english-speech-emotion-recognition config.json preprocessor_config.json README.md pytorch_model.bin --local-dir $VOCI_PESI/emozioni
E' addestrato su attori inglesi che recitano: va bene per confrontare prove fra loro, non come giudizio assoluto."""
import json, os, sys, warnings
import numpy as np
warnings.filterwarnings("ignore")
PESI = os.environ.get("VOCI_PESI", "/home/user/voci/modelli"); NOMI = ["rabbia", "disgusto", "paura", "allegria", "neutra", "tristezza", "sorpresa"]


def apri():
    """La testa del modello ha i nomi dei pesi della sua versione originale (due strati): si ricostruisce qui, cosi' niente resta a caso."""
    import torch; from transformers import Wav2Vec2Config, Wav2Vec2Model
    torch.set_num_threads(int(os.environ.get("FILI", 4))); w = torch.load(PESI + "/emozioni/pytorch_model.bin", map_location="cpu", weights_only=True); c = Wav2Vec2Config.from_pretrained(PESI + "/emozioni"); m = Wav2Vec2Model(c).eval()
    corpo = {k[len("wav2vec2."):]: v for k, v in w.items() if k.startswith("wav2vec2.")}; corpo = {k.replace("parametrizations.weight.original0", "weight_g").replace("parametrizations.weight.original1", "weight_v") if "weight_g" in "".join(m.state_dict()) else k.replace("weight_g", "parametrizations.weight.original0").replace("weight_v", "parametrizations.weight.original1"): v for k, v in corpo.items()}
    r = m.load_state_dict(corpo, strict=False); manca = [k for k in r.missing_keys if "masked_spec" not in k]; assert not manca, manca[:4]
    return m, {k: v for k, v in w.items() if not k.startswith("wav2vec2.")}


def ascolta(p, M):
    import librosa, torch
    m, testa = M; y = librosa.effects.trim(librosa.load(p, sr=16000)[0], top_db=35)[0]; y = (y - y.mean()) / (y.std() + 1e-7)
    with torch.no_grad():
        h = m(torch.tensor(y)[None]).last_hidden_state.mean(1)
        if "classifier.dense.weight" in testa: h = torch.tanh(h @ testa["classifier.dense.weight"].T + testa["classifier.dense.bias"]); z = h @ testa["classifier.out_proj.weight"].T + testa["classifier.out_proj.bias"] if "classifier.out_proj.weight" in testa else h @ testa["classifier.output.weight"].T + testa["classifier.output.bias"]
        else: h = h @ testa["projector.weight"].T + testa["projector.bias"]; z = h @ testa["classifier.weight"].T + testa["classifier.bias"]
    return torch.softmax(z[0], -1).numpy()


if __name__ == "__main__":
    import librosa, parselmouth
    M = apri(); print("testa:", {k: tuple(v.shape) for k, v in M[1].items()}, file=sys.stderr); fuori = {}
    for p in sys.argv[1:]:
        e = ascolta(p, M); y, sr = librosa.load(p, sr=24000); S = parselmouth.Sound(y.astype(np.float64), sr); g = lambda a, b: (lambda f: f[f > 0])(S.to_pitch_ac(time_step=.01, pitch_floor=a, pitch_ceiling=b, voicing_threshold=.5).selected_array["frequency"])
        f = g(60, 700); q = np.median(f) if len(f) > 8 else 200.; f = g(max(55., q * .45), min(800., q * 2.6)); st = 12 * np.log2(f / np.median(f)) if len(f) > 8 else np.zeros(9)
        fuori[p] = dict(zip(NOMI, map(float, e))); print("%-22s %5.2f s  altezza %3.0f  inton %4.1f  escur %4.1f  | %s" % ("/".join(p.split("/")[-2:])[:-4][-22:], len(y) / sr, np.median(f) if len(f) else 0, st.std(), np.percentile(st, 97) - np.percentile(st, 3), "  ".join("%s %2.0f" % (NOMI[i], 100 * e[i]) for i in np.argsort(-e)[:4])), flush=True)
