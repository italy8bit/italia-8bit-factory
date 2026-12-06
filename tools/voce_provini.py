"""Provini della voce del lupo: ChatTTS (inglese) e Kokoro (voce italiana Nicola). Scrive WAV 24 kHz in out/."""
import sys, numpy as np, soundfile as sf, torch
torch.manual_seed(0)
LINES = ["Stop! Put down the capsule. Slowly. Nobody has to get hurt.",
         "In Italy we press only two things: garlic... and the referee."]
EXCL = ["Mamma mia!", "Evviva!", "Ciao ciao!"]
SR = 24000
gap = lambda s=0.5: np.zeros(int(SR * s), np.float32)

def f0(x):                                        # altezza media della voce (Hz), per tenere le voci maschili
    x = x[: SR * 3]; fr = []
    for i in range(0, len(x) - 1024, 512):
        w = x[i:i + 1024]
        if np.sqrt((w ** 2).mean()) < 0.02: continue
        ac = np.correlate(w, w, "full")[1023:]
        lo, hi = SR // 300, SR // 70
        k = lo + np.argmax(ac[lo:hi]); fr.append(SR / k)
    return float(np.median(fr)) if fr else 0

which = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else ""
if __name__ != "__main__":
    pass
elif which == "kokoro":
    from kokoro import KPipeline
    en, it = KPipeline(lang_code="a"), KPipeline(lang_code="i")
    say = lambda p, t: np.concatenate([a.numpy() if hasattr(a, "numpy") else a for _, _, a in p(t, voice="im_nicola", speed=0.95)])
    sf.write("out/B_kokoro_nicola_pronuncia_inglese.wav", np.concatenate([say(en, l) for l in LINES for _ in [0]] + [gap()] + [say(it, e) for e in EXCL]), SR)
    sf.write("out/C_kokoro_nicola_lettura_italiana.wav", np.concatenate([np.concatenate([say(it, l), gap()]) for l in LINES] + [say(it, e) for e in EXCL]), SR)
    print("kokoro ok")
else:
    import ChatTTS
    chat = ChatTTS.Chat(); chat.load(compile=False, source="huggingface")
    kept = 0
    for seed in range(1, 40):
        torch.manual_seed(seed * 7)
        spk = chat.sample_random_speaker()
        p = ChatTTS.Chat.InferCodeParams(spk_emb=spk, temperature=0.3, top_P=0.7, top_K=20)
        r = ChatTTS.Chat.RefineTextParams(prompt="[oral_2][laugh_0][break_4]")
        wavs = chat.infer(LINES + EXCL, params_infer_code=p, params_refine_text=r)
        h = f0(wavs[0])
        print(f"seed {seed}: voce {h:.0f} Hz")
        if 70 < h < 145:
            kept += 1
            sf.write(f"out/A{kept}_chattts_voce{seed}.wav", np.concatenate([np.concatenate([w, gap()]) for w in wavs]), SR)
            if kept == 3: break
