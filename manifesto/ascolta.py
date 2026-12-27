"""Un file da ascoltare su iPad: tanti pezzi in fila, ognuno col suo numero e un'immagine ferma, cosi' chi ascolta puo' dire "tieni la 3".
Uso dal codice: ascolta([dict(suono=<wav o vettore>, titolo="IL NARRATORE A", sotto="che cosa si sente", capitolo="NARRATORE", quadro=dict(file="cast", nome="viso", opz={...}) | None)], "clip/nome.mp4")"""
from __future__ import annotations
import os, subprocess, tempfile, wave
import numpy as np
from PIL import Image
from . import colori, suono as S
from .font import scrivi
from .video import disegna
W, H = 360, 640


def carica(p):
    """Un wav qualunque -> stereo a 48 kHz."""
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(S.SR), "-"], capture_output=True, check=True).stdout, "<f4"); return y.reshape(-1, 2).astype(float)


def pari(y, db=-20.):
    """Tutti allo stesso volume: cosi' si giudica il pezzo e non chi grida di piu'."""
    p = 10 * np.log10(np.convolve((y ** 2).mean(1), np.ones(4800) / 4800, "same")[::480] + 1e-9); return y * 10 ** ((db - 10 * np.log10(np.mean(10 ** (p[p > p.max() - 20] / 10)))) / 20)


def a_capo(t, n=26):
    R = [""]
    for w in t.split(): R = R[:-1] + [(R[-1] + " " + w).strip()] if len(R[-1]) + len(w) < n else R + [w]
    return R


def ascolta(pezzi, fuori, pausa=.8):
    L = [i for i, p in enumerate(pezzi) if p.get("quadro")]; F = {i: f[0][..., :3] for i, (f, _x) in zip(L, disegna([dict(w=W, h=360, tempi=[.4]) | pezzi[i]["quadro"] for i in L], processi=3))} if L else {}; suoni, dir_ = [], tempfile.mkdtemp(); lista = []
    for i, p in enumerate(pezzi):
        I = np.zeros((H, W, 3), np.uint8); I[:] = colori.ORA.scala[0][1]
        if i in F: I[150:510] = F[i]
        scrivi(I, p.get("capitolo", ""), 180, 58, 13, 2, 3, "c", glow=0); scrivi(I, f"{i + 1}. *{p['titolo']}*", 180, 88, 22, 2, 3, "c", glow=6)
        for k, r in enumerate(a_capo(p.get("sotto", ""))): scrivi(I, r, 180, 528 + 20 * k, 12, 2, 3, "c", glow=0)
        y = p["suono"] if not isinstance(p["suono"], str) else carica(p["suono"]); y = pari(y if y.ndim == 2 else np.stack([y, y], 1)); y = np.concatenate([np.zeros((int(.25 * S.SR), 2)), y, np.zeros((int(pausa * S.SR), 2))]); n = round(len(y) / S.SR * 30); y = np.resize(np.concatenate([y, np.zeros((3200, 2))]), (n * 1600, 2)); suoni.append(y)
        f = os.path.join(dir_, f"{i}.png"); Image.fromarray(I).resize((720, 1280), 0).save(f); lista.append(f"file '{f}'\nduration {n / 30:.5f}")
    t = os.path.join(dir_, "l.txt"); open(t, "w").write("\n".join(lista + [lista[-1].split("\n")[0]])); w = S.finisci(np.concatenate(suoni), os.path.join(dir_, "a.wav"), -16.); d = sum(len(y) for y in suoni) / S.SR
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", t, "-i", w, "-t", f"{d:.3f}", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", fuori], check=True); return fuori, round(d, 1)
