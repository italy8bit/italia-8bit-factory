"""Il catalogo degli oggetti pronti: ogni elemento della libreria (js/elementi/) disegnato da solo, col suo nome e le misure.
  python3 -m manifesto.catalogo                         l'elenco dei nomi, file per file
  python3 -m manifesto.catalogo antico arredo           disegna gli oggetti di quei file -> output/guarda/catalogo_<file>.png
  python3 -m manifesto.catalogo --nomi braciere,pozzo   solo questi"""
from __future__ import annotations
import argparse, os, re
import numpy as np
from PIL import Image, ImageDraw
from .video import disegna, QUI
from .guarda import FUORI
SALTA = {"persone", "recita", "facce", "costumi", "cast", "prese", "tutti", "bagnanti"}      # non sono oggetti
NO = set("duna GENTE gente conTazza conCalice chiomaFiamma guancia lenti vicolo facciaMare scia luminarie foschia".split())


def elenco():
    """{file: [nomi]} di tutto quello che si puo' mettere in scena."""
    return {x[:-3]: [n for n in re.findall(r"(?m)^export (?:function|const) (\w+) ?(?:=|\()", open(os.path.join(QUI, "js", "elementi", x), encoding="utf8").read()) if n not in NO and not n.isupper()] for x in sorted(os.listdir(os.path.join(QUI, "js", "elementi"))) if x.endswith(".js") and x[:-3] not in SALTA}


def foglio(nomi, path, col=8, lato=200, processi=4, opz=None):
    R = disegna([dict(file="regista", nome="oggetto", w=lato, h=lato, tempi=[.4], opz=dict(nome=n) | (opz or {}).get(n, {})) for n in nomi], processi=processi); C = []
    for n, (F, X) in zip(nomi, R):
        p = Image.new("RGB", (lato, lato + 14), (11, 18, 38)); p.paste(Image.fromarray(F[0][..., :3])); q = X[0]["punti"]["elenco"]; D = ImageDraw.Draw(p); D.text((3, lato + 1), n, fill=(234, 185, 87)); m = f"{q['largo']:g}x{q['alto']:g}x{q['fondo']:g}"; D.text((lato - 6 * len(m) - 3, lato + 1), m, fill=(150, 165, 190)); C.append(np.asarray(p))
    C += [np.zeros_like(C[0])] * (-len(C) % col); os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray(np.vstack([np.hstack(C[i:i + col]) for i in range(0, len(C), col)])).save(path, optimize=True); return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("file", nargs="*"); ap.add_argument("--nomi"); ap.add_argument("--col", type=int, default=8); ap.add_argument("--lato", type=int, default=200); a = ap.parse_args(); L = elenco()
    if a.nomi: print(foglio(a.nomi.split(","), f"{FUORI}/catalogo.png", min(a.col, len(a.nomi.split(","))), a.lato))
    elif a.file: print(foglio([n for f in a.file for n in L[f]], f"{FUORI}/catalogo_{'_'.join(a.file)}.png", a.col, a.lato))
    else:
        for f, n in L.items(): print(f"{f:<11}", ", ".join(n))
