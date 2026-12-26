"""SCENE DI PROVA per "Come funziona un'azienda italiana" (chieste da Andrei, 26/12/2026). PROVA: il video consegnato non si tocca.

Usa il motore di tools/proof_azienda.py con voci, tempi e cartelle sue: qui 2 = Alex alle 17, 3 = "da solo", 4 = lo yacht.
    python3 -m tools.voce_prove && python3 -m tools.parole_azienda FW MODELLO audio/voice/azienda/prove/   # voci e tempi
    python3 -m tools.prove_azienda prova 0.8 4.6        # solo alcuni istanti -> output/azienda/_prova.png
    python3 -m tools.prove_azienda palette              # 56 colori fissi delle prove (campioni delle tre scene)
    python3 -m tools.prove_azienda puliti 0 32          # fotogrammi, 4 processi
    python3 -m tools.prove_azienda monta                # le tre clip -> output/azienda/08_prova_*.mp4 (+ copia ipad, foglio, QA)
"""
import json
import subprocess
import sys
import types
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tools import proof_azienda as PA

PA.VOX = "audio/voice/azienda/prove"
PA.PAROLE, PA.TMP, PA.PULITI = PA.VOX + "/parole.json", "output/azienda/_prove", "output/azienda/_prove/puliti"
PA.VOCI = json.load(open(PA.VOX + "/scaletta.json"))["righe"]
PA.V = {r["id"]: r for r in PA.VOCI}
PA.PARTI = {2: (0.0, 10.5), 3: (10.5, 22.0), 4: (22.0, 32.0)}
PA.INQ, PA.MONDO, PA.TITOLI, PA.SUB, PA.PLAN, PA.effetti = [], {}, [], [], [], lambda S: []
PALETTE = PA.VOX + "/palette56.json"
PA._pal = lambda: json.load(open(PALETTE))
PA.sirena = lambda t: 0.0
NOMI = {2: "alex_alle_17", 3: "da_solo", 4: "yacht"}
VUOTO = types.SimpleNamespace(INQ=[], MONDO={}, TITOLI=[], SUB=[], PLAN=[])


def parte(n):
    import importlib
    return importlib.import_module(f"tools.azienda.prova_{'abc'[n - 2]}") if n in NOMI else VUOTO


PA.parte = parte
_scena, _personaggi = PA.scena, PA.personaggi


def disegna(i, fin, depth):
    """Come PA.disegna, con un livello in più (dietro): cose che passano tra gli NPC e Alex."""
    t = i / PA.FPS
    idd = PA.inq(t)[0]
    mo, cam = PA.modulo(idd), PA.camera(idd, t)
    A, N = mo.scena(idd, t)
    PA.PROF = depth
    fr = fin.copy()
    for solo in ((None, N), (A, [])):
        PA.scena = lambda *_: solo
        fr = _personaggi(fr, depth, idd, t, cam)
        if solo[0] is None:
            mo.dietro(fr, idd, t, cam)
        if A is None:
            break
    PA.scena = _scena
    mo.sopra(fr, idd, t, cam, i)
    return fr


PA.disegna = disegna


def _campioni(idd):
    from engine.web3d import frames
    spec, ws, bd = PA.mondo(idd)
    a, b = next((s[1], s[2]) for s in PA.tutte() if s[0] == idd)
    tt = [a + 0.1, (a + b) / 2, b - 0.1]
    pr = dict(spec, _palette_probe=True)
    return [PA.style_glow(PA.put_sky(r, bd, t), pr, PA.noglow_mask(r, spec)) for r, t in zip(frames(ws, [(t, t % PA.P) for t in tt]), tt)]


def livella(src):
    """Porta l'audio a -14 LUFS col picco sotto -2 dB (le clip corte escono un po' basse da loudnorm)."""
    import re
    def misura(f, af=""):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", af + "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    g, lim = 0.0, "volume={:.2f}dB,alimiter=limit=0.77:level=0:attack=1:release=60"
    for _ in range(5):
        g += -14.0 - misura(src, lim.format(g) + ",")
    dst = src.replace(".wav", "_ok.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", lim.format(g), "-ar", "48000", dst], check=True)
    return dst


def monta(n):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    a, b = PA.PARTI[n]
    dst = f"{PA.OUT}/08_prova_{NOMI[n]}.mp4"
    wr, keys = VideoWriter(dst, PA.FPS, livella(PA.audio(n)), b - a, size=(PA.W, PA.H), scale=3), []
    for i in range(round(a * PA.FPS), round(b * PA.FPS)):
        im = PA.pronto(i)
        wr.write(im)
        if i % 15 == 0:
            keys.append((i / PA.FPS - a, im))
    wr.close()
    contact_sheet(keys, dst.replace(".mp4", "_foglio.png"), cols=11, title=f"Prova {NOMI[n]}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst, "-vf", "scale=720:1280:flags=neighbor", "-c:v", "libx264", "-crf", "23", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy",
                    "-movflags", "+faststart", dst.replace(".mp4", "_ipad.mp4")], check=True)
    r = subprocess.run([sys.executable, "-m", "engine.qa", dst, "--no-loop"], capture_output=True, text=True)
    return r.stdout[-1500:]


def main(a):
    import os
    os.makedirs(PA.TMP, exist_ok=True)
    if a[0] == "palette":
        with ProcessPoolExecutor(4) as ex:
            im = [x for r in ex.map(_campioni, [s[0] for s in PA.tutte()]) for x in r]
        json.dump(PA.median56(np.concatenate(im, 0)), open(PALETTE, "w"))
    elif a[0] == "prova":
        PA.prova(a[1:])
    elif a[0] == "pezzo":
        PA.rendi(int(a[1]), int(a[2]))
    elif a[0] == "puliti":
        p, q = (round(float(v) * PA.FPS) for v in a[1:3])
        tagli = sorted({round(v * PA.FPS) for _, x, y in PA.tutte() for v in (x, y) if p <= round(v * PA.FPS) <= q} | {p, q})
        c = [min(tagli, key=lambda v: abs(v - (p + (q - p) * j / 4))) for j in range(5)]
        pr = [subprocess.Popen([sys.executable, "-m", "tools.prove_azienda", "pezzo", str(x), str(y)], stdout=open(f"{PA.TMP}/log{x}.txt", "w"), stderr=subprocess.STDOUT) for x, y in zip(c, c[1:]) if y > x]
        assert not any([x.wait() for x in pr]), "un pezzo si è fermato: vedi output/azienda/_prove/log*.txt"
    elif a[0] == "monta":
        with ProcessPoolExecutor(3) as ex:
            for r in ex.map(monta, [int(x) for x in a[1:]] or list(NOMI)):
                print(r)


if __name__ == "__main__":
    main(sys.argv[1:])
