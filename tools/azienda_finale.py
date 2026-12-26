"""VERSIONE FINALE di "Come funziona un'azienda italiana": copione rivisto con Andrei il 26/12/2026, yacht dentro.

AZIENDA=90 (di base): tools/azienda/finale90.py, 90 s, meno cambi. AZIENDA=106: tools/azienda/finale.py, la prima versione da 106 s.

Le inquadrature, le voci e le scene nuove stanno in tools/azienda/finale.py; il motore è quello di tools/proof_azienda.py.
    python3 -m tools.voce_azienda_finale                   # voci
    python3 -m tools.azienda_finale scaletta               # tempi -> audio/voice/azienda/finale/scaletta.json
    python3 -m tools.parole_azienda FW MODELLO audio/voice/azienda/finale/     # tempi parola per parola
    python3 -m tools.azienda_finale prova y3:0.5 8d:1.2    # inquadratura:secondi dal suo inizio -> output/azienda/_prova.png
    python3 -m tools.azienda_finale scene [nomi...]        # fotogrammi puliti (4 processi)
    python3 -m tools.azienda_finale monta                  # audio, montaggio, copia ipad, foglio, QA
"""
import functools
import json
import os
import shutil
import subprocess
import sys
import types
from pathlib import Path

import numpy as np
from PIL import Image

from tools import proof_azienda as PA
from tools.azienda import finale as F106

V90 = os.environ.get("AZIENDA", "90") == "90"
if V90:
    from tools.azienda import finale90 as F
else:
    F = F106

FPS, VOX = PA.FPS, F.VOX if V90 else "audio/voice/azienda/finale"
VECCHI, PULITI_106, TMP = "output/azienda/_puliti", "output/azienda/_finale/puliti", F.TMP if V90 else "output/azienda/_finale"
PULITI, DST = TMP + "/puliti", F.DST if V90 else "output/azienda/09_versione_finale.mp4"
TAGLI, _n = [], 0
for nome, base, idd, a, b, modo in F.TAGLI:
    TAGLI.append(types.SimpleNamespace(nome=nome, base=base, idd=idd, a=a, b=b, modo=modo, n=_n, off=_n - a))      # n = primo fotogramma nel video
    _n += b - a
TOTALE = _n
OFF_106, _n = {}, 0
for nome, _, _, a, b, _ in F106.TAGLI:
    OFF_106[nome], _n = _n - a, _n + b - a
T = {s.nome: s for s in TAGLI}
SCENA, CAMERA, DISEGNA = PA.scena, PA.camera, PA.disegna


def nel_video(nome, t):
    return t + T[nome].off / FPS


def modulo_base(s):
    import importlib
    if s.base == 1:
        return None
    return importlib.import_module("tools.azienda." + {"b": "prova_b", "y": "prova_c"}.get(s.base, f"parte{s.base}"))


def scaletta():
    from tools import voce_azienda_finale as VF
    TESTI = dict(VF.TESTI, **getattr(F, "TESTI", {}))
    import soundfile as sf
    os.makedirs(VOX, exist_ok=True)
    righe = []
    for i, (s, t) in F.VOCI.items():
        if V90 and i not in F.TESTI:
            shutil.copy(f"audio/voice/azienda/finale/{i}.wav", f"{VOX}/{i}.wav")
        elif V90:
            VF.scrivi(i, *TESTI[i], Path(VOX))
        elif i in F.UGUALI:
            shutil.copy(f"audio/voice/azienda/{i}.wav", f"{VOX}/{i}.wav")
        x = sf.info(f"{VOX}/{i}.wav")
        a = nel_video(s, t)
        righe.append({"id": i, "chi": TESTI[i][0], "testo": TESTI[i][1], "inizio": round(a, 3), "fine": round(a + x.duration, 3)})
    righe.sort(key=lambda r: r["inizio"])
    for p, q in zip(righe, righe[1:]):
        if q["inizio"] < p["fine"] + 0.06:
            print("!! voci attaccate:", p["id"], q["id"], round(q["inizio"] - p["fine"], 2))
    json.dump({"durata": TOTALE / FPS, "righe": righe}, open(VOX + "/scaletta.json", "w"), indent=1, ensure_ascii=False)
    for r in righe:
        print(f"{r['id']:5} {r['chi']} {r['inizio']:6.2f}-{r['fine']:6.2f}  {r['testo']}")
    print("durata", TOTALE / FPS, "s")


def righe():
    return json.load(open(VOX + "/scaletta.json"))["righe"]


def attiva(s):
    """Prepara il motore per una sola inquadratura, nel tempo della sua parte d'origine."""
    a, b, d, nu = s.a / FPS, s.b / FPS, s.off / FPS, F.NUOVE.get(s.nome, {})
    PA.VOX, PA._LV = VOX, {}
    PA.V = {r["id"]: dict(r, inizio=r["inizio"] - d, fine=r["fine"] - d) for r in righe()}
    PA.inq, PA.tutte, PA.INQ = (lambda t: (s.idd, a, b)), (lambda: [(s.idd, a, b)]), [(s.idd, a, b)]
    mb, sc = modulo_base(s), nu.get("scena")
    PA.camera, PA.disegna = nu.get("camera1", CAMERA), DISEGNA
    if "dopo" in nu:
        def con_dopo(i, fin, depth):
            fr = DISEGNA(i, fin, depth)
            nu["dopo"](fr, i / FPS, PA.camera(s.idd, i / FPS))
            return fr
        PA.disegna = con_dopo
    if mb is None:
        mo = None
        PA.scena = (lambda idd, t: sc(t)) if sc else SCENA
    else:
        mo = types.SimpleNamespace(**{k: getattr(mb, k) for k in dir(mb) if not k.startswith("__")})
        mo.INQ, mo.MONDO = [(s.idd, a, b)], {s.idd: nu.get("mondo") or mb.MONDO[s.idd]}
        for k in ("camera", "sopra", "valori"):
            if k in nu:
                setattr(mo, k, nu[k])
        if sc:
            mo.scena = lambda idd, t: sc(t)
        if s.base == "y":
            F.Y.STOP = F.STOP if V90 else F.Y.STOP
            mo.valori = lambda idd: {"barca": F.Y.barca, "gommone": F.Y.gommone, "tesa": F.Y.tesa}
        PA.scena = SCENA
        PA.sirena = lambda t: 0.0
    PA.modulo = lambda idd: mo


def rendi(s, ii):
    """Fotogrammi ii (tempo d'origine) dell'inquadratura s -> PULITI, numerati nel tempo del video."""
    from engine.stabilize import Deflicker
    from engine.web3d import frames
    attiva(s)
    spec, ws, bd = PA.mondo(s.idd)
    spec["_palette_v3"] = PA._pal()
    tt = [(i / FPS, i / FPS % PA.P) for i in ii]
    dep = [PA.profondita(r) for r in frames(dict(ws, depthPass=True), tt)]
    stab, k = Deflicker(), 0

    def emit(raw):
        nonlocal k
        if raw is not None:
            i = ii[k]
            PA.PROF = dep[k]
            Image.fromarray(PA.disegna(i, PA.finish_frame(raw, spec, bd, i / FPS), dep[k])).save(f"{PULITI}/{i + s.off:04d}.png")
            k += 1
    for raw, i in zip(frames(ws, tt), ii):
        c0, c1 = PA.camera(s.idd, i / FPS), PA.camera(s.idd, (i + 1) / FPS)
        emit(stab.push(raw, None, bool(len(ii) > 1 and np.linalg.norm(np.subtract(c0["eye"], c1["eye"])) < 0.05 and abs(c0["mm"] - c1["mm"]) < 0.2)))
    emit(stab.flush())
    print(s.nome, "fatto", flush=True)


def riusa(s):
    for i in range(s.a, s.b):
        if s.modo == "106":
            shutil.copy(f"{PULITI_106}/{i + OFF_106[s.nome]:04d}.png", f"{PULITI}/{i + s.off:04d}.png")
        elif s.modo == "riusa":
            shutil.copy(f"{VECCHI}/{i:04d}.png", f"{PULITI}/{i + s.off:04d}.png")
        else:                                                 # manifesto: sotto resta il saluto, che va avanti e indietro
            k = (i - s.a) % (2 * 53)
            fr = np.array(Image.open(f"{VECCHI}/{s.a + min(k, 106 - k):04d}.png").convert("RGB"))
            Image.fromarray(F.manifesto(fr, i / FPS)).save(f"{PULITI}/{i + s.off:04d}.png")


@functools.lru_cache(1)
def titoli():
    out = []
    for s in TAGLI:
        mb = modulo_base(s)
        for a, b, *x in F.TITOLI.get(s.nome, (mb.TITOLI if mb else PA.TITOLI)):
            p, q = max(a, s.a / FPS), min(b, s.b / FPS)
            if q - p > 0.25 and x[0] not in PA.DOPPIONI:
                out.append((p + s.off / FPS, q + s.off / FPS, *x))
    return out


@functools.lru_cache(1)
def gruppi():
    PA.PAROLE, PA.tutte = VOX + "/parole.json", lambda: [(s.nome, s.n / FPS, (s.n + s.b - s.a) / FPS) for s in TAGLI]
    PA._gruppi.cache_clear()
    return PA._gruppi()


def pronto(i):
    from serie.artisti import sottotitoli as SO
    t = i / FPS
    fr = np.array(Image.open(f"{PULITI}/{i:04d}.png").convert("RGB"))
    for a, b, *x in titoli():
        PA.titolo(fr, t, a, b, *x, da=1 if x[3] == 138 else -1)
    s = next(s for s in TAGLI if s.n <= i < s.n + s.b - s.a)
    return SO.disegna(fr, gruppi(), t, F.SUB_Y.get(s.nome, PA.SUB_Y), pieno=True)


def effetti(S):
    nuovi, out = F.effetti(S, PA), []
    for s in TAGLI:
        mb = modulo_base(s)
        fx = nuovi[s.nome] if s.nome in nuovi else [e for e in (mb.effetti(S, PA) if mb else FX1(S)) if s.a / FPS - 0.05 <= e[0] < s.b / FPS - 0.05]
        out += [(max(0.0, t + s.off / FPS), x, g) for t, x, g in fx]
    return out


FX1 = PA.effetti


def monta():
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    from tools.prove_azienda import livella
    vuoto = types.SimpleNamespace(INQ=[], MONDO={}, TITOLI=[], SUB=[], PLAN=[], effetti=lambda S, X: [], KICK_CODA=5, KICK_PAUSA=(nel_video("9a", 73.3), nel_video("9c", 78.6)))
    PA.VOX, PA.VOCI, PA.TMP = VOX, righe(), TMP
    PA.parte, PA.PARTI, PA.effetti = (lambda n: vuoto), {1: (0.0, 0.0), 2: (0.0, TOTALE / FPS)}, effetti
    PA.PLAN = sorted({round(T[n].n / FPS * 2) / 2: v for n, v in F.PLAN}.items())
    suono = livella(PA.audio(2, intero=True))
    wr, keys = VideoWriter(DST, FPS, suono, TOTALE / FPS, size=(PA.W, PA.H), scale=3), []
    for i in range(TOTALE):
        im = pronto(i)
        wr.write(im)
        if i % 15 == 0:
            keys.append((i / FPS, im))
    wr.close()
    contact_sheet(keys, DST.replace(".mp4", "_foglio.png"), cols=18, title="Azienda italiana, versione finale")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", DST, "-vf", "scale=720:1280:flags=neighbor", "-c:v", "libx264", "-crf", "24", "-maxrate", "3500k", "-bufsize", "7000k", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-movflags", "+faststart", DST.replace(".mp4", "_ipad.mp4")], check=True)
    subprocess.run([sys.executable, "-m", "engine.qa", DST])


def _uno(x):
    n, t = x.split(":")
    s = T[n]
    i = min(s.b - 1, s.a + round(float(t) * FPS))
    if s.modo == "nuova":
        rendi(s, [i])
    return i + s.off


def main(a):
    os.makedirs(PULITI, exist_ok=True)
    if a[0] == "scaletta":
        scaletta()
    elif a[0] == "prova":
        from concurrent.futures import ProcessPoolExecutor
        for s in TAGLI:
            if s.modo != "nuova" and not Path(f"{PULITI}/{s.b - 1 + s.off:04d}.png").exists():
                riusa(s)
        with ProcessPoolExecutor(4) as ex:
            ii = list(ex.map(_uno, a[1:]))
        r = [np.pad(pronto(i), ((0, 6), (0, 6), (0, 0))) for i in ii]
        c = min(len(r), 6)
        r += [np.zeros_like(r[0])] * (-len(r) % c)
        Image.fromarray(np.concatenate([np.concatenate(r[k:k + c], 1) for k in range(0, len(r), c)], 0)).save("output/azienda/_prova.png")
    elif a[0] == "pezzo":                                     # nome:primo:ultimo ...
        for x in a[1:]:
            n, p, q = x.split(":")
            rendi(T[n], list(range(int(p), int(q))))
    elif a[0] == "scene":
        ss = [s for s in TAGLI if (not a[1:] or s.nome in a[1:])]
        for s in ss:
            if s.modo != "nuova":
                riusa(s)
        pr = [[] for _ in range(4)]
        for s in sorted((s for s in ss if s.modo == "nuova"), key=lambda s: s.a - s.b):          # le più lunghe prima, alla fila più corta
            min(pr, key=lambda f: sum(q.b - q.a + 12 for q in f)).append(s)
        pp = [subprocess.Popen([sys.executable, "-m", "tools.azienda_finale", "pezzo", *(f"{s.nome}:{s.a}:{s.b}" for s in f)], stdout=open(f"{TMP}/log{k}.txt", "w"), stderr=subprocess.STDOUT) for k, f in enumerate(pr) if f]
        assert not any([p.wait() for p in pp]), "una fila si è fermata: vedi log*.txt nella cartella TMP"
    elif a[0] == "monta":
        monta()


if __name__ == "__main__":
    main(sys.argv[1:])
