"""Voce del lupo con Kokoro (gratuito, locale): voce italiana "im_nicola".
Inglese con pronuncia inglese (pipeline 'a'), parti tra *asterischi* in italiano vero (pipeline 'i').
(pausa) = 0,5 s, (pausa lunga) = 1 s, "..." = 0,3 s. Le parti segnate con {beep}...{/beep} vengono registrate
normalmente ma i loro tempi finiscono in "beeps" (il mix le copre con un beep chiptune).

Va lanciato con il Python dove è installato Kokoro (fuori dal progetto):
  /home/user/voci/.venv/bin/python tools/voice_kokoro.py videos/<video>.json audio/voice/<video>
Scrive <dir>/<id>.wav (24 kHz mono) e <dir>/lines.json con durata e intervalli da coprire per ogni battuta.
Le battute già generate con lo stesso testo non si rifanno (cache per testo).
"""
import hashlib, json, re, sys
from pathlib import Path
import numpy as np, soundfile as sf

SR = 24000
VOICE, SPEED = "im_nicola", 0.95


def segments(text):
    """Testo del copione -> lista di (tipo, valore): ('en', testo), ('it', testo), ('gap', secondi), ('beep', on/off)."""
    toks = re.split(r"(\(pausa lunga\)|\(pausa\)|\*[^*]+\*|\{beep\}|\{/beep\}|\[[^\]]*\])", text)
    out = []
    for t in toks:
        if not t or not t.strip():
            continue
        if t.startswith("["):
            continue
        if t == "(pausa lunga)": out.append(("gap", 1.0)); continue
        if t == "(pausa)": out.append(("gap", 0.5)); continue
        if t == "{beep}": out.append(("beep", True)); continue
        if t == "{/beep}": out.append(("beep", False)); continue
        lang = "it" if t.startswith("*") else "en"
        t = t.strip("*").strip()
        parts = re.split(r"(\.\.\.)", t)
        for p in parts:
            if p == "...": out.append(("gap", 0.3))
            elif p.strip(): out.append((lang, p.strip()))
    return out


def trim(x, thr=0.01):
    idx = np.nonzero(np.abs(x) > thr)[0]
    return x[max(0, idx[0] - 120): idx[-1] + 600] if len(idx) else x


def main(video, outdir):
    from kokoro import KPipeline
    pipes = {"en": KPipeline(lang_code="a"), "it": KPipeline(lang_code="i")}
    spec = json.loads(Path(video).read_text())
    lines = spec["world3d"]["voice"]
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    meta = []
    for i, ln in enumerate(lines):
        lid = ln.get("id", f"L{i + 1:02d}")
        sp = float(ln.get("speed", SPEED))
        key = hashlib.sha1((ln.get("voice", VOICE) + str(sp) + ln["text"]).encode()).hexdigest()[:10]
        wav, info = out / f"{lid}_{key}.wav", out / f"{lid}_{key}.json"
        if not wav.exists():
            buf, beeps, beep_on = [], [], None
            for kind, val in segments(ln["text"]):
                pos = sum(len(b) for b in buf) / SR
                if kind == "gap":
                    buf.append(np.zeros(int(val * SR), np.float32))
                elif kind == "beep":
                    if val: beep_on = pos
                    else: beeps.append([beep_on, pos])
                else:
                    a = np.concatenate([np.asarray(x) for _, _, x in pipes[kind](val, voice=ln.get("voice", VOICE), speed=sp * (0.94 if kind == "it" else 1.0))])
                    buf.append(trim(a.astype(np.float32)))
                    buf.append(np.zeros(int(0.06 * SR), np.float32))
            x = np.concatenate(buf)
            sf.write(wav, x, SR)
            info.write_text(json.dumps({"dur": len(x) / SR, "beeps": beeps}))
        d = json.loads(info.read_text())
        meta.append({"id": lid, "file": wav.name, "dur": round(d["dur"], 3), "beeps": d["beeps"], "text": ln["text"],
                     "gain": ln.get("gain", 1.0), "speed": sp, "who": ln.get("who", "wolf")})
        print(f"{lid}: {d['dur']:.2f}s  {ln['text'][:60]}")
    (out / "lines.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
