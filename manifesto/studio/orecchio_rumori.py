"""L'orecchio per i rumori: ascolta i suoni fatti in codice (effetti.py, rumori.py) e dice che cosa sembrano, in ordine, secondo una rete che conosce 527 suoni (AudioSet).
Serve a chi non puo' ascoltare: se "gatto" non viene riconosciuto come gatto, si ritocca. Pesi: MIT/ast-finetuned-audioset-10-10-0.4593 da Hugging Face (346 MB) in VOCI_PESI/orecchio; ambiente dello studio voci.
Uso: python orecchio_rumori.py file.wav ... [--quanti 5]"""
import os, sys, warnings
import numpy as np, soundfile as sf
warnings.filterwarnings("ignore")
PESI = os.environ.get("VOCI_PESI", "/home/user/voci/modelli") + "/orecchio"


def apri():
    import torch; from transformers import ASTFeatureExtractor, ASTForAudioClassification
    torch.set_num_threads(4); return ASTFeatureExtractor.from_pretrained(PESI), ASTForAudioClassification.from_pretrained(PESI).eval()


def ascolta(file, E, M, quanti=5):
    import torch, librosa
    y, sr = sf.read(file); y = y.mean(1) if y.ndim > 1 else y; y = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000)
    if len(y) < 16000 * 3: y = np.tile(np.concatenate([y, np.zeros(4000, np.float32)]), int(np.ceil(48000 / (len(y) + 4000))))      # i suoni corti si sentono piu' volte
    with torch.no_grad(): p = torch.sigmoid(M(**E(y, sampling_rate=16000, return_tensors="pt")).logits[0]).numpy()
    i = np.argsort(-p)[:quanti]; return [(M.config.id2label[int(k)], float(p[k])) for k in i]


if __name__ == "__main__":
    q = int(sys.argv[sys.argv.index("--quanti") + 1]) if "--quanti" in sys.argv else 5; L = [a for a in sys.argv[1:] if a.endswith(".wav")]; E, M = apri()
    for f in L: print(f"{os.path.basename(f)[:-4]:22s}", "  ".join(f"{n} {100 * p:.0f}" for n, p in ascolta(f, E, M, q)), flush=True)
