"""Provini della voce di Alex: la stessa manciata di battute detta da voci diverse, con Alex in primo piano e il labiale vero. Scena "provino" di scene/alex.js.
  python (dello studio voci) provini_alex.py prepara <provini.json>     taglia e mette in fila le battute -> <provini>_pronti.json + un wav per voce
  python3 -m manifesto.provini_alex gira <provini.json> esci.mp4        disegna e monta (niente musica, volume uguale per tutte)
provini.json: {"battute": [{"testo", "gesto", "faccia", "giro", "dopo"}...], "voci": [{"nome": "A  IL BOSS", "prese": [wav, wav...]}]}. L'ultima battuta finisce con "Capisci?" (occhiolino)."""
import json, os, subprocess, sys
import numpy as np
FPS, SR, TESTA, CODA = 30, 48000, .9, 1.0


def prepara(f):
    import soundfile as sf
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import voce_studio as VS
    C = json.load(open(f, encoding="utf8")); R = []
    for i, v in enumerate(C["voci"]):
        pezzi, B, t, BT = [], {}, TESTA, v.get("battute", C["battute"])      # una voce puo' avere battute sue (il paragone con l'originale)
        for k, (b, p) in enumerate(zip(BT, v["prese"])):
            y, sr = sf.read(p); assert sr == SR; y = y if y.ndim == 1 else y.mean(1); y = VS.stringi_pause(VS.rifila(y), b.get("pausa", .45)); d = VS.livello(y); y = np.tanh(y * 10 ** ((-20 + b.get("volume", 0) - 10 * np.log10(np.mean(10 ** (d[d > d.max() - 25] / 10)))) / 20) * 1.02) / 1.02
            w, lettere, sicuro = VS.parole(y, b["testo"]); t += b.get("dopo", .5) if k else 0; pezzi.append((t, y, VS.bocca(y, lettere))); B[f"{k + 1:02d}"] = dict(da=round(t, 3), a=round(t + len(y) / SR - .06, 3), chi="alex", testo=b["testo"], parole=[dict(p=p_, da=round(t + a, 3), a=round(t + z, 3)) for p_, a, z in w]); t += len(y) / SR; print(v["nome"], k + 1, "%.2f s  sicuro %.1f" % (len(y) / SR, sicuro), flush=True)
        dur = round((t + CODA) * FPS) / FPS; n = int(dur * FPS); T = np.arange(n) / FPS; m = {c: np.zeros(n) for c in "ale"}; suono = np.zeros(int(dur * SR))
        for q, y, bo in pezzi:
            i0 = int(q * SR); suono[i0:i0 + len(y)] += y[:len(suono) - i0]; dentro = (T >= q) & (T < q + len(y) / SR)
            for c, x in zip("ale", bo): m[c][dentro] = np.interp((T[dentro] - q) * 100 - .5, np.arange(len(x)), x)
        w = f"{f[:-5]}_{i}.wav"; sf.write(w, suono, SR, subtype="PCM_16"); cap = B[f"{len(pezzi):02d}"]["parole"][-1]["da"]
        R.append(dict(nome=v["nome"], wav=w, durata=dur, occhiolino=round(cap - .12, 3), passi=[[0 if not k else round(B[f"{k + 1:02d}"]["da"] - .28, 3), b["gesto"], b["faccia"], b["giro"]] for k, b in enumerate(BT)], voce=dict(fps=FPS, battute=B, bocca=dict(alex=dict(i=0, **{c: [int(round(100 * x)) for x in m[c]] for c in m})))))
    json.dump(R, open(f[:-5] + "_pronti.json", "w", encoding="utf8"), ensure_ascii=False)


def gira(f, esci, processi=4):
    from .font import scrivi; from .video import disegna
    R = json.load(open(f[:-5] + "_pronti.json", encoding="utf8")); W, H = 540, 960
    F = (disegna([dict(file="alex", nome="provino", w=W, h=H, tempi=[i / FPS for i in range(int(round(r["durata"] * FPS)))], opz=dict(ora="mattina", ricco=1, voce=r["voce"], da=0, passi=r["passi"], occhiolino=r["occhiolino"]))], processi=processi)[0] for r in R)      # una voce per volta: tutte insieme non stanno in memoria
    fuori = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *[x for r in R for x in ("-i", r["wav"])], "-filter_complex", "".join(f"[{i + 1}:a]" for i in range(len(R))) + f"concat=n={len(R)}:v=0:a=1,loudnorm=I=-14:TP=-1.5,aresample=48000[a]", "-map", "0:v", "-map", "[a]",
                              "-vf", "scale=1080:1920:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", esci], stdin=subprocess.PIPE)
    for r, (X, _x) in zip(R, F):
        for x in X[..., :3]: x = np.ascontiguousarray(x).copy(); scrivi(x, r["nome"], W // 2, 800, 40, 2, 3, "c", glow=3); fuori.stdin.write(x.tobytes())
    fuori.stdin.close(); assert fuori.wait() == 0; print(esci)


if __name__ == "__main__": prepara(sys.argv[2]) if sys.argv[1] == "prepara" else gira(*sys.argv[2:4])
