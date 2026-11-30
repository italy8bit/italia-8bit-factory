import sys, os, numpy as np, soundfile as sf, torch
torch.set_num_threads(4)
sys.path.insert(0, "/home/user/voci/ChatTTS")
import ChatTTS
from provini import LINES, EXCL, SR, gap, f0
chat = ChatTTS.Chat(); ok = chat.load(compile=False, source="huggingface", device=torch.device("cpu"))
print("caricato", ok, flush=True)
kept = 0
for seed in range(1, 30):
    torch.manual_seed(seed * 7); spk = chat.sample_random_speaker()
    p = ChatTTS.Chat.InferCodeParams(spk_emb=spk, temperature=0.3, top_P=0.7, top_K=20)
    w0 = chat.infer([LINES[0]], params_infer_code=p, skip_refine_text=True)[0]
    h = f0(w0); print(f"seed {seed}: {h:.0f} Hz", flush=True)
    if not (70 < h < 145): continue
    rest = [chat.infer([t], params_infer_code=p, skip_refine_text=True)[0] for t in LINES[1:] + EXCL]
    kept += 1
    sf.write(f"out/A{kept}_chattts_voce{seed}.wav", np.concatenate([np.concatenate([w, gap()]) for w in [w0] + rest]), SR)
    if kept == 3: break
