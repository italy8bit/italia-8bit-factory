"""Provini voce di "La freccia, questa sconosciuta" (90 s, italiano). Kokoro ONNX locale e gratuito.

In italiano Kokoro ha solo im_nicola (uomo) e if_sara (donna). Si provano anche le voci approvate in inglese
(Alex am_michael, Spicchio af_nicole) che leggono in italiano, e un mix dei due timbri (stile mescolato).
  python3 -m tools.voce_la_freccia provini   -> output/la_freccia/provini_voce.mp4 (3 Alex + 3 Spicchio)
  python3 -m tools.voce_la_freccia dialogo A 1  -> output/la_freccia/dialogo_A1.mp4 (copione intero, misura i tempi)
Modelli in /home/user/voci (kokoro-v1.0.onnx, voices-v1.0.bin dalle release di github.com/thewh1teagle/kokoro-onnx).
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image

from engine.gfx import font as F

ROOT = Path(__file__).resolve().parents[1]
MOD = Path("/home/user/voci")
OUT = ROOT / "output" / "la_freccia"
SR = 24000

# voci: lettera/numero -> (descrizione, voci da mescolare {nome: peso}, velocità)
ALEX = {"A": ("im_nicola (italiano vero)", {"im_nicola": 1.0}, 1.20),
        "B": ("mix 60% im_nicola + 40% am_michael", {"im_nicola": 0.6, "am_michael": 0.4}, 1.30),
        "C": ("am_michael (voce di Alex) in italiano", {"am_michael": 1.0}, 1.20)}
SPICCHIO = {"1": ("if_sara (italiano vero)", {"if_sara": 1.0}, 1.22),
            "2": ("mix 60% if_sara + 40% af_nicole", {"if_sara": 0.6, "af_nicole": 0.4}, 1.30),
            "3": ("af_nicole (voce di Spicchio) in italiano", {"af_nicole": 1.0}, 1.22)}

# copione intero (scena, chi, testo detto). I 3 "Capisci?" sono le aggiunte decise da Giulio il 17/12:
# uno in chiusura e due nel video (posti proposti: fine scena 2 e fine scena 4).
COPIONE = [
    (1, "A", "Io non ce la faccio più. Ma possibile che in questo Paese nessuno sappia più usare la freccia quando guida?"),
    (1, "S", "La freccia?"),
    (1, "A", "Sì, Spicchio. Quella levetta a sinistra del volante. Si chiama leva degli indicatori di direzione. "
             "Non serve una laurea in ingegneria!"),
    (1, "S", "Ah, pensavo fosse un optional."),
    (1, "A", "A quanto pare, per qualcuno sì."),
    (2, "A", "Devi semplicemente spostare la mano di cinque centimetri. Cinque! "
             "Un piccolo movimento del polso e hai risolto il problema."),
    (2, "S", "Ma non rischi di stancarti?"),
    (2, "A", "Certo. Meglio provocare un incidente che affaticare un dito."),
    (2, "A", "Capisci?"),
    (3, "A", "Ma il capolavoro assoluto lo raggiungiamo in rotonda."),
    (3, "S", "Sentiamo."),
    (3, "A", "Io sono dietro di te. Tu entri, giri, rallenti... e non metti una cazzo di freccia!"),
    (3, "S", "Magari sta decidendo."),
    (3, "A", "E io cosa sono? Un concorrente di Chi vuol essere milionario? Devo indovinare dove cazzo vuoi andare?"),
    (4, "A", "E poi ho notato una cosa curiosa: più la macchina costa, meno vengono utilizzate le frecce."),
    (4, "S", "Una coincidenza?"),
    (4, "A", "No, no. Parliamo proprio del suv da centomila euro. Cerchi enormi, vetri oscurati, pelle ovunque... "
             "ma gli indicatori di direzione non pervenuti."),
    (4, "S", "Però ha il parcheggio automatico."),
    (4, "A", "Certo. La macchina sa parcheggiare da sola, ma il proprietario non sa comunicare dove vuole andare."),
    (4, "A", "Capisci?"),
    (5, "A", "Eh, dimmelo! Ti presto dieci euro io! Così magari riesci a comprare anche le frecce posteriori!"),
    (6, "S", "Alex, ma non è che sei un po' nervoso?"),
    (6, "A", "Io? No. Sono una persona tranquillissima."),
    (6, "A", "Vorrei solo sapere dove cazzo state andando."),
    (6, "A", "Capisci?"),
]
PROVA_ALEX = [0, 11, 13]          # battute del provino di Alex
PROVA_SPICCHIO = [3, 12, 17, 21]  # battute del provino di Spicchio

_K = None


def kokoro():
    global _K
    if _K is None:
        from kokoro_onnx import Kokoro
        _K = Kokoro(str(MOD / "kokoro-v1.0.onnx"), str(MOD / "voices-v1.0.bin"))
    return _K


def stile(mix):
    K = kokoro()
    return sum(K.get_voice_style(n) * w for n, w in mix.items())


def pulisci(s, soglia=0.01):
    a = np.abs(s)
    idx = np.nonzero(a > soglia * max(1e-6, a.max()))[0]
    return s if not len(idx) else s[max(0, idx[0] - int(0.01 * SR)):idx[-1] + int(0.03 * SR)]


# come si dice (il sottotitolo resta scritto giusto). "optional" all'italiana, /ˈɔpʃonal/ (Giulio, 17/12)
PRONUNCIA = {"optional": "òpscional"}
# voci scelte da Giulio il 17/12: Alex B, Spicchio 2, velocità 1,30 (standard dei video in italiano, Bibbia 5.6)
VOCE_ALEX, VOCE_SPICCHIO = "B", "2"


def dici(testo, voce):
    _, mix, vel = voce
    detto = testo
    for k, v in PRONUNCIA.items():
        detto = detto.replace(k, v)
    s, _ = kokoro().create(detto, voice=stile(mix), speed=vel, lang="it")
    s = pulisci(np.asarray(s, np.float32))
    return s * (0.8 if testo == "Capisci?" else 1.0)   # "Capisci?" a voce bassa (Bibbia 2.1)


def zitto(sec):
    return np.zeros(int(sec * SR), np.float32)


def cartello(righe, path):
    """Fotogramma fermo 1080x1920 con le scritte del provino (font SANS del progetto, x6)."""
    im = Image.new("RGB", (180, 320), (16, 26, 46))
    px = np.array(im)
    y = 120
    for r, col in righe:
        on, _ = F.render_mask(r)
        x = max(2, (180 - on.shape[1]) // 2)
        on = on[:, :180 - x]
        px[y:y + on.shape[0], x:x + on.shape[1]][on] = col
        y += 12
    im = Image.fromarray(px)
    im.resize((1080, 1920), Image.NEAREST).save(path)


def mp4(segmenti, nome):
    """segmenti: [(audio, [righe del cartello])] -> un MP4 con il cartello che cambia a ogni segmento."""
    tmp = OUT / "_tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    lista, audio = [], []
    for i, (a, righe) in enumerate(segmenti):
        png = tmp / f"c{i}.png"
        cartello(righe, png)
        lista.append(f"file '{png}'\nduration {len(a) / SR:.3f}\n")
        audio.append(a)
    lista.append(f"file '{png}'\n")
    (tmp / "lista.txt").write_text("".join(lista))
    a = np.concatenate(audio)
    a = a / max(1e-6, np.abs(a).max()) * 0.8
    sf.write(tmp / "a.wav", a, SR)
    dst = OUT / f"{nome}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "lista.txt"),
                    "-i", str(tmp / "a.wav"), "-af", "highpass=f=80,loudnorm=I=-16:TP=-2:LRA=7", "-ar", "48000",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "128k",
                    "-shortest", "-movflags", "+faststart", str(dst)], check=True)
    return dst, len(a) / SR


BIANCO, ARANCIO, BLU, ROSSO = (236, 244, 248), (244, 170, 60), (110, 200, 224), (232, 67, 44)


def provini():
    seg = []
    for k, v in ALEX.items():
        a = np.concatenate([np.concatenate([dici(COPIONE[i][2], v), zitto(0.45)]) for i in PROVA_ALEX])
        seg.append((np.concatenate([zitto(0.6), a]), [("PROVINO ALEX", BLU), (f"voce {k}", ARANCIO), (v[0], BIANCO)]))
    for k, v in SPICCHIO.items():
        a = np.concatenate([np.concatenate([dici(COPIONE[i][2], v), zitto(0.45)]) for i in PROVA_SPICCHIO])
        seg.append((np.concatenate([zitto(0.6), a]), [("PROVINO SPICCHIO", ROSSO), (f"voce {k}", ARANCIO), (v[0], BIANCO)]))
    return mp4(seg, "provini_voce")


def dialogo(a=VOCE_ALEX, s=VOCE_SPICCHIO, pausa=0.3, pausa_scena=0.7):
    seg, scena, tot = [], 1, 0.0
    for sc, chi, t in COPIONE:
        voce = ALEX[a] if chi == "A" else SPICCHIO[s]
        p = pausa_scena if sc != scena else pausa
        scena = sc
        x = np.concatenate([zitto(p), dici(t, voce)])
        tot += len(x) / SR
        seg.append((x, [(f"SCENA {sc}", ARANCIO), ("ALEX" if chi == "A" else "SPICCHIO", BLU if chi == "A" else ROSSO),
                        (f"voci {a}{s}", BIANCO)]))
    seg.append((zitto(0.6), [("FINE", ARANCIO)]))
    return mp4(seg, f"dialogo_{a}{s}")


def provini2(d=Path("/home/user/voci")):
    """Provini v2 (17/12): voce di Giulio (originale, più grave, trasformata) e Chatterbox con enfasi.
    I WAV si fanno con tools/voce_chatterbox.py (ambiente a parte) e rubberband di ffmpeg."""
    leggi = lambda f: sf.read(str(f), dtype="float32")[0]
    battute = lambda sub, idx: np.concatenate([np.concatenate([leggi(d / sub / f"{i:02d}.wav"), zitto(0.4)]) for i in idx])
    alex = [0, 2, 4, 5, 7]
    seg = [(leggi(d / "giulio" / "giulio_alex.wav"), [("GIULIO", ARANCIO), ("registrazione originale", BIANCO)]),
           (leggi(d / "E2_grave.wav"), [("PROVA E", ARANCIO), ("Giulio + voce più grave", BIANCO), ("(ffmpeg rubberband)", BLU)]),
           (leggi(d / "vc_giulio_michael.wav"), [("PROVA D", ARANCIO), ("Giulio con timbro di Alex", BIANCO),
                                                 ("(Chatterbox VC, am_michael)", BLU)]),
           (battute("F", alex), [("PROVA F", ARANCIO), ("Chatterbox, timbro Giulio", BIANCO), ("enfasi media", BLU)]),
           (battute("G", alex), [("PROVA G", ARANCIO), ("Chatterbox, timbro Giulio", BIANCO), ("enfasi alta", BLU)]),
           (battute("H", alex), [("PROVA H", ARANCIO), ("Chatterbox, timbro am_michael", BIANCO), ("enfasi alta", BLU)]),
           (battute("S", [1, 3, 6]), [("PROVA SPICCHIO", ROSSO), ("Chatterbox, timbro if_sara", BIANCO), ("enfasi alta", BLU)])]
    seg = [(np.concatenate([zitto(0.6), a]), r) for a, r in seg]
    return mp4(seg, "provini_voce_v2")


def battute(a=VOCE_ALEX, s=VOCE_SPICCHIO):
    """Ogni battuta del copione in un WAV (voci approvate) + durate in JSON: servono per i tempi delle scene."""
    import json
    d = OUT / "voce"
    d.mkdir(parents=True, exist_ok=True)
    info = []
    for i, (sc, chi, t) in enumerate(COPIONE):
        x = dici(t, ALEX[a] if chi == "A" else SPICCHIO[s])
        sf.write(d / f"{i:02d}.wav", x, SR)
        info.append({"i": i, "scena": sc, "chi": chi, "testo": t, "durata": round(len(x) / SR, 3)})
    (d / "battute.json").write_text(json.dumps(info, ensure_ascii=False, indent=1))
    return d / "battute.json", sum(b["durata"] for b in info)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "provini"
    dst, dur = provini() if cmd == "provini" else provini2() if cmd == "provini2" else battute() if cmd == "battute" \
        else dialogo(*sys.argv[2:4])
    print(dst, f"{dur:.1f} s")
