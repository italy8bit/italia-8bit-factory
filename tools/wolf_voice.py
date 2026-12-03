"""VOCE DEL LUPO: provini con carattere (docs/lupo_voce.md). Tutto gratuito e locale.

Tre passi (Kokoro e Chatterbox stanno in due ambienti Python separati, fuori dal progetto, in /home/user/voci):
  1. /home/user/voci/.venv/bin/python -m tools.wolf_voice kokoro  <copione.json> <cartella>
     -> voce base Kokoro "im_nicola" (accento italiano) per ogni battuta + campione di riferimento del timbro
  2. /home/user/voci/.cb/bin/python   -m tools.wolf_voice chatter <copione.json> <cartella>
     -> le parti in inglese rifatte con Chatterbox (clona il timbro dal campione, "exaggeration" = recitazione)
        le parti in italiano con Chatterbox multilingue (language_id "it")
  3. python3 -m tools.wolf_voice fx <copione.json> <cartella>
     -> catena "boss" in ffmpeg (più bassa, petto, raspa, compressione) e provini .m4a in output/voce_lupo/

Copione: {"lines": [{"id", "text", "speed"?}], "takes": {nome: {engine, exaggeration, cfg, semitoni, raspa}}}.
Nel testo: *italiano*, (pausa) 0,5 s, (pausa corta) 0,25 s, ... 0,3 s, {beep} = beep chiptune (copre la parolaccia).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 24000


def segments(text):
    toks = re.split(r"(\(pausa corta\)|\(pausa\)|\*[^*]+\*|\{beep\})", text)
    out = []
    for t in toks:
        if not t or not t.strip():
            continue
        if t == "(pausa)": out.append(("gap", 0.5)); continue
        if t == "(pausa corta)": out.append(("gap", 0.25)); continue
        if t == "{beep}": out.append(("beep", 0.3)); continue
        lang = "it" if t.startswith("*") else "en"
        for p in re.split(r"(\.\.\.)", t.strip("*").strip()):
            if p == "...": out.append(("gap", 0.3))
            elif p.strip(): out.append((lang, p.strip()))
    return out


def trim(x, thr=0.01, pad_a=0.005, pad_b=0.03, sr=SR):
    idx = np.nonzero(np.abs(x) > thr)[0]
    return x[max(0, idx[0] - int(pad_a * sr)): idx[-1] + int(pad_b * sr)] if len(idx) else x


def beep(d, sr=SR):
    t = np.arange(int(d * sr)) / sr
    b = 0.32 * np.sign(np.sin(2 * np.pi * 988 * t))
    env = np.minimum(1, np.minimum(t / 0.01, (d - t) / 0.01))
    return (b * env).astype(np.float32)


def assemble(parts, sr=SR):
    return np.concatenate([p.astype(np.float32) for p in parts]) if parts else np.zeros(1, np.float32)


def load(spec_path):
    return json.loads(Path(spec_path).read_text())


# ---------------------------------------------------------------- 1. Kokoro (voce base e timbro di riferimento)
def run_kokoro(spec_path, outdir):
    import soundfile as sf
    from kokoro import KPipeline
    spec = load(spec_path); out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    pipes = {"en": KPipeline(lang_code="a"), "it": KPipeline(lang_code="i")}

    def say(lang, text, speed):
        return trim(np.concatenate([a.numpy() if hasattr(a, "numpy") else a for _, _, a in pipes[lang](text, voice="im_nicola", speed=speed)]))

    for ln in spec["lines"]:
        sp = ln.get("speed", 0.9); parts = []
        for kind, val in segments(ln["text"]):
            if kind == "gap": parts.append(np.zeros(int(val * SR)))
            elif kind == "beep": parts.append(beep(val))
            else: parts.append(say(kind, val, sp)); parts.append(np.zeros(int(0.06 * SR)))
        sf.write(out / f"kokoro_{ln['id']}.wav", assemble(parts), SR)
    ref = spec.get("reference", "Listen to me. In Italy, coffee is not a drink, is a religion. You do it right, or you go home.")
    sf.write(out / "ref_nicola.wav", say("en", ref, 0.88), SR)
    print("kokoro ok", out)


_WH = None


def score(w, sr, text, lang):
    """Quanto la frase generata somiglia al testo (0..1), con Whisper."""
    global _WH
    import difflib
    if _WH is None:
        from faster_whisper import WhisperModel
        _WH = WhisperModel("small", device="cpu", compute_type="int8")
    x = w if sr == 16000 else np.interp(np.arange(0, len(w), sr / 16000), np.arange(len(w)), w).astype(np.float32)
    segs, _ = _WH.transcribe(x, language="it" if lang == "it" else "en", beam_size=3)
    norm = lambda t: re.sub(r"[^a-z ]", "", t.lower()).split()
    return difflib.SequenceMatcher(None, norm(text), norm("".join(s.text for s in segs))).ratio()


# ---------------------------------------------------------------- 2. Chatterbox (recitazione con "exaggeration")
def run_chatter(spec_path, outdir):
    import soundfile as sf
    import torch
    import perth
    if perth.PerthImplicitWatermarker is None:                     # dipendenza opzionale mancante: filigrana vuota
        perth.PerthImplicitWatermarker = perth.DummyWatermarker
    from chatterbox.tts import ChatterboxTTS
    torch.manual_seed(7)
    spec = load(spec_path); out = Path(outdir)
    en = ChatterboxTTS.from_pretrained(device="cpu"); sr = en.sr
    try:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        it = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    except Exception as e:                                          # se manca il multilingue: italiano da Kokoro
        print("multilingue non disponibile:", e); it = None
    ref = str(out / "ref_nicola.wav")
    for name, tk in spec["takes"].items():
        if tk.get("engine") != "chatterbox":
            continue
        for ln in spec["lines"]:
            dst = out / f"{name}_{ln['id']}.wav"
            if dst.exists():
                continue
            parts = []
            for kind, val in segments(ln["text"]):
                if kind == "gap": parts.append(np.zeros(int(val * sr)))
                elif kind == "beep": parts.append(beep(val, sr))
                else:
                    # più tentativi (semi diversi): si scarta chi dura troppo (il modello a volte non si ferma)
                    # e Whisper sceglie quello che dice davvero il testo
                    limit = 1.2 + 0.11 * len(val); best = None
                    for k in range(tk.get("tries", 3)):
                        torch.manual_seed(tk.get("seed", 7) + 101 * k)
                        if kind == "it" and it is not None:
                            w = it.generate(val, language_id="it", audio_prompt_path=ref, exaggeration=tk["exaggeration"], cfg_weight=tk["cfg"])
                        else:
                            w = en.generate(val, audio_prompt_path=ref, exaggeration=tk["exaggeration"], cfg_weight=tk["cfg"])
                        w = trim(w.squeeze(0).numpy(), sr=sr)
                        if len(w) / sr > limit:
                            continue
                        sc = score(w, sr, val, kind)
                        if best is None or sc > best[0]:
                            best = (sc, w)
                    w = best[1] if best else w
                    print(f"  {val!r}: {best[0] if best else 0:.2f}")
                    parts.append(w[: int(limit * sr)]); parts.append(np.zeros(int(0.05 * sr)))
            sf.write(dst, assemble(parts), sr)
            print("scritto", dst)


# ---------------------------------------------------------------- 3. catena "boss" e provini
def chain(semi=-3.0, rasp=0.5):
    """ffmpeg: più bassa (stessa velocità, formanti giù = petto più grande), petto, presenza, raspa, compressione, stanza."""
    k = 2 ** (semi / 12)
    return ",".join([
        f"rubberband=pitch={k:.4f}:formant=shifted",
        "highpass=f=70",
        "equalizer=f=150:t=q:w=1.0:g=4",
        "equalizer=f=450:t=q:w=1.2:g=-3",
        "equalizer=f=2600:t=q:w=1.0:g=3",
        f"asoftclip=type=atan:threshold={1 - 0.6 * rasp:.2f}:output={1 - 0.3 * rasp:.2f}" if rasp > 0 else "anull",
        "acompressor=threshold=-22dB:ratio=5:attack=4:release=80:makeup=6",
        "aecho=0.8:0.5:18|33:0.12|0.07",
        "loudnorm=I=-16:TP=-2:LRA=7",
    ])


def run_fx(spec_path, outdir):
    spec = load(spec_path); src = Path(outdir); dst = Path("output/voce_lupo"); dst.mkdir(parents=True, exist_ok=True)
    made = []
    for name, tk in spec["takes"].items():
        if tk["engine"].endswith("_off"):
            continue
        base = "kokoro" if tk["engine"] == "kokoro" else name
        files = [src / f"{base}_{ln['id']}.wav" for ln in spec["lines"]]
        if not all(f.exists() for f in files):
            print("manca", name); continue
        # tutte le battute in fila con 0,8 s di silenzio tra una e l'altra -> un file per provino
        lst = src / f"_{name}.txt"
        sil = src / "_sil.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "0.8", str(sil)], check=True)
        lst.write_text("".join(f"file '{f.resolve()}'\nfile '{sil.resolve()}'\n" for f in files))
        joined = src / f"_{name}_joined.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-ar", "24000", "-ac", "1", str(joined)], check=True)
        af = "loudnorm=I=-16:TP=-2:LRA=7" if tk.get("raw") else chain(tk.get("semi", -3), tk.get("rasp", 0.5))
        out = dst / f"{tk['label']}.m4a"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(joined), "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(out)], check=True)
        made.append(out); print("provino", out)
    return made


# ---------------------------------------------------------------- controllo: trascrizione con Whisper (ambiente .cb)
def run_check(spec_path, outdir):
    from faster_whisper import WhisperModel
    spec = load(spec_path); src = Path(outdir)
    m = WhisperModel("small", device="cpu", compute_type="int8")
    rep = []
    for name, tk in spec["takes"].items():
        base = "kokoro" if tk["engine"] == "kokoro" else name
        for ln in spec["lines"]:
            f = src / f"{base}_{ln['id']}.wav"
            if not f.exists() or (base == "kokoro" and name != "kokoro_raw"):
                continue
            segs, _ = m.transcribe(str(f), language="en", beam_size=5)
            rep.append(f"{tk['label']:22s} {ln['id']}  {''.join(x.text for x in segs).strip()}")
    Path(src / "trascrizioni.txt").write_text("\n".join(rep) + "\n"); print("\n".join(rep))


if __name__ == "__main__":
    {"kokoro": run_kokoro, "chatter": run_chatter, "fx": run_fx, "check": run_check}[sys.argv[1]](*sys.argv[2:4])
