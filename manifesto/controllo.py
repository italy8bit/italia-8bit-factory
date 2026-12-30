"""Controllo di Manifesto: ridisegna venticinque fotogrammi campione, di notte e di giorno, e li confronta con quelli dell'ultima versione salvata (riferimento/).
Uso: python3 -m manifesto.controllo            dice quanti pixel sono cambiati; se e' cambiato qualcosa fa il foglio prima/dopo in output/
     python3 -m manifesto.controllo --salva    i fotogrammi di adesso diventano il riferimento: solo quando Giulio approva una versione nuova"""
from __future__ import annotations
import os, sys
import numpy as np
from PIL import Image
from . import VERSIONE, colori
from .fogli import PERSONE, SCENE, foglio, posa, scene
from .base import salva
from .guarda import quadri
from .video import disegna, QUI
DOVE = os.path.join(QUI, "riferimento"); FUORI = os.path.join(QUI, "..", "output", "manifesto_prima_dopo.png")


VOCE = [("italian_goodbye", 12.2), ("italian_goodbye", 16.4), ("two_hours", 16.9), ("two_hours", 24.6), ("two_hours", 34.0), ("two_hours", 45.4), ("bill_of_rome", 5.0), ("bill_of_rome", 15.7), ("bill_of_rome", 23.0), ("bill_of_rome_2", 20.0), ("mona_lisa", 30.0), ("esperti_pisa", 12.0), ("sportello4_michelangelo", 22.0), ("compagnia_1", 50.0), ("compagnia_3", 60.0)]      # film con voce e giorno (dalla 0.3), pelle mediterranea (dalla 0.4), gli ultimi sei dalla 0.5


def campioni():
    """Otto scene finite, con testi e firma, quindici quadri dei film con la voce e i diciotto personaggi in due file."""
    P = disegna([dict(file="mani", nome="fila", w=1408, h=316, tempi=[0], opz=dict(gente=[[c, a, t] for _n, c, a, t in PERSONE[i:i + 9]], passo=1.19)) for i in (0, 9)], processi=2)
    return {f"{f}_{n}": im for (f, n, _t), im in zip(SCENE, scene(SCENE)())} | {f"{f}_{t:g}s": im for (f, t), im in zip(VOCE, quadri(VOCE))} | {f"persone_{i + 1}": F[0][..., :3] for i, (F, _x) in enumerate(P)}


def scrivi_png(im, path):
    """PNG con la tavolozza contata: esatto e leggero."""
    c, i = np.unique(im.reshape(-1, 3), axis=0, return_inverse=True); assert len(c) <= 256, f"{len(c)} colori"
    p = Image.fromarray(i.reshape(im.shape[:2]).astype(np.uint8), "P"); p.putpalette(c.astype(np.uint8).tobytes()); p.save(path, optimize=True)


def confronto(nuovi):
    vecchi = {n: np.asarray(Image.open(os.path.join(DOVE, n + ".png")).convert("RGB")) if os.path.exists(os.path.join(DOVE, n + ".png")) else np.zeros((1, 1, 3), np.uint8) for n in nuovi}      # chi non ha ancora un riferimento risulta tutto cambiato
    diversi = {n: (vecchi[n] != nuovi[n]).any(-1) if vecchi[n].shape == nuovi[n].shape else np.ones(nuovi[n].shape[:2], bool) for n in nuovi}
    for n, d in diversi.items(): print(f"{n:18s} pixel cambiati {d.mean():7.2%}")
    return vecchi, [n for n, d in diversi.items() if d.any()]


if __name__ == "__main__":
    assert colori.ORA.nome == "manifesto", "il riferimento usa la tavolozza manifesto"; N = campioni()
    if "--salva" in sys.argv:
        os.makedirs(DOVE, exist_ok=True)
        for n, im in N.items(): scrivi_png(im, os.path.join(DOVE, n + ".png"))
        print(f"salvati {len(N)} fotogrammi: riferimento della versione {VERSIONE}"); sys.exit()
    V, C = confronto(N)
    if not C: print(f"IDENTICO alla versione {VERSIONE} salvata"); sys.exit()
    k = [n for n in C if N[n].shape[1] == 360] or C[:1]; w, h = N[k[0]].shape[1], N[k[0]].shape[0]; I = foglio("PRIMA E *DOPO*", f"IN ALTO LA VERSIONE {VERSIONE}, SOTTO ADESSO", 16 + len(k) * (w + 16), 44 + 2 * (h + 16))
    for i, n in enumerate(k): posa(I, V[n], 16 + i * (w + 16), 44); posa(I, N[n], 16 + i * (w + 16), 60 + h)
    salva(I, FUORI, 1); print(f"CAMBIATI {len(C)} fotogrammi su {len(N)}: guardare il foglio prima/dopo")
