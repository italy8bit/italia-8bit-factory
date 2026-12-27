# v.py <lavori.json>: VoxCPM2. Ogni lavoro: file, testo, regia (nota dell'attrice), rif (voce da tenere), seme, passi, cfg
import sys, time, json, os, torch, soundfile as sf, numpy as np
import warnings, logging; warnings.filterwarnings("ignore")
torch.set_num_threads(int(os.environ.get("FILI", 4)))
from voxcpm import VoxCPM
t0 = time.time(); m = VoxCPM.from_pretrained(os.environ.get("VOCI_PESI", "/home/user/voci/modelli") + "/voxcpm2", load_denoiser=False, optimize=False, device="cpu"); sr = m.tts_model.sample_rate
print("caricato %.1fs, %d Hz" % (time.time() - t0, sr), flush=True)
for j in json.load(open(sys.argv[1])):
    if os.path.exists(j["file"]): continue
    torch.manual_seed(j.get("seme", 1)); np.random.seed(j.get("seme", 1)); t0 = time.time()
    testo = ("(%s)" % j["regia"] if j.get("regia") else "") + j["testo"]; k = {}
    if j.get("rif"): k["reference_wav_path"] = j["rif"]
    if j.get("segue"): k["prompt_wav_path"], k["prompt_text"] = j["segue"]
    w = m.generate(text=testo, cfg_value=j.get("cfg", 2.0), inference_timesteps=j.get("passi", 10), retry_badcase=False, max_len=j.get("max", 400), **k)
    os.makedirs(os.path.dirname(j["file"]), exist_ok=True); sf.write(j["file"], w, sr); d = len(w) / sr
    print("%s  %.2fs  in %.1fs (x%.1f)" % (os.path.basename(j["file"]), d, time.time() - t0, (time.time() - t0) / d), flush=True)
