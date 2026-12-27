"""Il catalogo dei luoghi pronti (js/luoghi/): ogni luogo con le sue luci, due persone ai segni e la pianta dei posti.
  python3 -m manifesto.luoghi                  l'elenco, con segni e luci di ognuno
  python3 -m manifesto.luoghi bar vicolo       disegna questi luoghi -> output/guarda/luogo_<nome>.png (--tutto = anche i piani stretti)"""
from __future__ import annotations
import argparse, json, os, re
import numpy as np
from .video import disegna, QUI
from .guarda import foglio, FUORI
CHI = ("fiamma", "nonna")


def nomi(): return sorted(x[:-3] for x in os.listdir(os.path.join(QUI, "js", "luoghi")) if x.endswith(".js") and not x.startswith("_"))


def scheda(luogo, processi=2):
    """Segni e luci di un luogo, chiesti al motore (cosi' l'elenco e' sempre vero)."""
    _F, X = disegna([dict(file="regista", nome="elenco", tempi=[0], opz=dict(luogo=luogo), dati=True)], processi=1)[0]; return X[0]["punti"] if "elenco" not in X[0]["punti"] else X[0]["punti"]["elenco"]


def prove(luogo, luci, posti, tutto=False, chi=CHI, w=360, h=640):
    """Un'inquadratura per ogni luce (campo largo con due persone) e, con tutto, anche i piani stretti."""
    a, b = posti; base = dict(luogo=luogo, chi={chi[0]: dict(dove=a), chi[1]: dict(dove=b)}, durata=2); L = [(f"{luogo} {l}", dict(luce=l, inquadra=[dict(da=0, a=2, piano="totale", chi="tutti")])) for l in luci]
    if tutto: L += [(f"mezza {luci[0]}", dict(luce=luci[0], inquadra=[dict(da=0, a=2, piano="mezza", chi="tutti")])), (f"primo {luci[0]}", dict(luce=luci[0], inquadra=[dict(da=0, a=2, piano="primo", chi=chi[0])])), (f"quinta {luci[0]}", dict(luce=luci[0], inquadra=[dict(da=0, a=2, piano="mezza", chi=chi[1], dietro=chi[0])])), (f"lungo {luci[0]}", dict(luce=luci[0], inquadra=[dict(da=0, a=2, piano="lungo", chi="tutti")]))]
    return [(n, dict(file="regista", nome="scena", tempi=[.8], w=w, h=h, opz=base | z)) for n, z in L]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("luoghi", nargs="*"); ap.add_argument("--tutto", action="store_true"); ap.add_argument("--rid", type=int, default=2); ap.add_argument("--processi", type=int, default=4); a = ap.parse_args()
    S = {n: x["elenco"] for n, x in zip(a.luoghi or nomi(), [X[0] for _F, X in disegna([dict(file="regista", nome="elenco", tempi=[0], opz=dict(luogo=n), dati=True) for n in a.luoghi or nomi()], processi=a.processi)]) for x in [x["punti"]]}
    for n, x in S.items(): print(f"{n}: segni {', '.join(x['segni'])} | luci {', '.join(x['luci'])}")
    if a.luoghi:
        J = [j for n in a.luoghi for j in prove(n, S[n]["luci"], S[n]["prova"], a.tutto)]; R = disegna([j for _n, j in J], processi=a.processi); os.makedirs(FUORI, exist_ok=True)
        print(foglio([F[0][..., :3] for F, _x in R], [n for n, _j in J], f"{FUORI}/luogo_{'_'.join(a.luoghi)}.png", min(8, len(J)), a.rid))
