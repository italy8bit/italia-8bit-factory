"""Il catalogo dei luoghi pronti (js/luoghi/): ogni luogo con le sue luci, due persone ai segni e la pianta dei posti.
  python3 -m manifesto.luoghi                  l'elenco, con segni e luci di ognuno
  python3 -m manifesto.luoghi bar vicolo       disegna questi luoghi -> output/guarda/luogo_<nome>.png (--tutto = anche i piani stretti)
  python3 -m manifesto.luoghi bar --vita       con la gente e gli animali di sfondo (nella regia: "vita": true)
  python3 -m manifesto.luoghi studio --set '{"di": "quiz"}'      un luogo che ha piu' versioni
  python3 -m manifesto.luoghi --collauda       apre tutti i luoghi, con la gente, in ogni luce: dice quali non si disegnano (circa due minuti)"""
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


def prove(luogo, luci, posti, tutto=False, chi=CHI, w=360, h=640, vita=False, st=None):
    """Un'inquadratura per ogni luce (campo largo con due persone) e, con tutto, anche i piani stretti."""
    a, b = posti; base = dict(luogo=luogo, **(dict(vita=True, pelle=2) if vita else {}), **(dict(set=st) if st else {}), chi={chi[0]: dict(dove=a), chi[1]: dict(dove=b)}, durata=2); L = [(f"{luogo} {l}", dict(luce=l, inquadra=[dict(da=0, a=2, piano="totale", chi="tutti")])) for l in luci]
    if tutto: L += [(f"mezza {luci[0]}", dict(luce=luci[0], inquadra=[dict(da=0, a=2, piano="mezza", chi="tutti")])), (f"primo {luci[0]}", dict(luce=luci[0], inquadra=[dict(da=0, a=2, piano="primo", chi=chi[0])])), (f"quinta {luci[0]}", dict(luce=luci[0], inquadra=[dict(da=0, a=2, piano="mezza", chi=chi[1], dietro=chi[0])])), (f"lungo {luci[0]}", dict(luce=luci[0], inquadra=[dict(da=0, a=2, piano="lungo", chi="tutti")]))]
    return [(n, dict(file="regista", nome="scena", tempi=[.8], w=w, h=h, opz=base | z)) for n, z in L]


def collauda(quali=None, processi=3):
    """Ogni luogo, con la gente di sfondo e in ogni luce, disegnato in piccolo: chi si rompe, o viene tutto dello stesso colore, finisce nell'elenco."""
    N = quali or nomi(); male = []; X = {}
    try: X = {n: x["punti"].get("elenco", x["punti"]) for n, x in zip(N, [x[0] for _F, x in disegna([dict(file="regista", nome="elenco", tempi=[0], opz=dict(luogo=n), dati=True) for n in N], processi=processi)])}
    except RuntimeError:   # qualcuno non si apre: si cerca quale, uno per volta
        for n in N:
            try: X[n] = scheda(n)
            except RuntimeError as e: male.append((n, "non si apre: " + errore(e)))
    J = [(n, l, j) for n, x in X.items() for l, (_t, j) in zip(x["luci"], prove(n, x["luci"], [q if q in x["segni"] else x["segni"][0] for q in x["prova"]], w=90, h=160, vita=True))]
    for i in range(0, len(J), 24):
        G = J[i:i + 24]
        try: R = disegna([j for *_x, j in G], processi=processi)
        except RuntimeError:
            R = []
            for n, l, j in G:
                try: R.append(disegna([j], processi=1)[0])
                except RuntimeError as e: male.append((n, f"luce {l}: " + errore(e))); R.append(None)
        for (n, l, _j), r in zip(G, R):
            if r is not None and r[0][0][..., :3].astype(int).std() < 6: male.append((n, f"luce {l}: immagine quasi vuota"))
    return J, male


def errore(e): return next((r.split("Error:", 1)[1].strip() for r in str(e).splitlines() if "Error:" in r), str(e).splitlines()[0])[:200]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("luoghi", nargs="*"); ap.add_argument("--tutto", action="store_true"); ap.add_argument("--vita", action="store_true"); ap.add_argument("--collauda", action="store_true"); ap.add_argument("--set", default="{}"); ap.add_argument("--rid", type=int, default=2); ap.add_argument("--processi", type=int, default=4); a = ap.parse_args(); st = json.loads(a.set)
    if a.collauda:
        J, male = collauda(a.luoghi or None); print(f"{len({n for n, *_x in J})} luoghi, {len(J)} luci provate"); [print(f"  BLOCCA  {n}: {x}") for n, x in male]; print("tutti a posto" if not male else f"{len(male)} da sistemare"); raise SystemExit(bool(male))
    S = {n: x["elenco"] for n, x in zip(a.luoghi or nomi(), [X[0] for _F, X in disegna([dict(file="regista", nome="elenco", tempi=[0], opz=dict(luogo=n, set=st), dati=True) for n in a.luoghi or nomi()], processi=a.processi)]) for x in [x["punti"]]}
    for n, x in S.items(): print(f"{n}: segni {', '.join(x['segni'])} | luci {', '.join(x['luci'])}")
    if a.luoghi:
        J = [j for n in a.luoghi for j in prove(n, S[n]["luci"], S[n]["prova"], a.tutto, vita=a.vita, st=st)]; R = disegna([j for _n, j in J], processi=a.processi); os.makedirs(FUORI, exist_ok=True)
        print(foglio([F[0][..., :3] for F, _x in R], [n for n, _j in J], f"{FUORI}/luogo_{'_'.join(a.luoghi)}.png", min(8, len(J)), a.rid))
