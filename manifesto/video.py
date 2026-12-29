"""Manifesto: dalla scena (scene/*.js) ai fotogrammi. Chiama Chromium e legge i pixel gia' composti."""
from __future__ import annotations
import json, os, subprocess, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from . import colori, servizio
QUI = os.path.dirname(os.path.abspath(__file__))


def disegna(lavori, processi=3, dice=False, grezzi=False):
    """lavori: [{file, nome, w, h, tempi:[secondi], opz:{}}] -> per ogni lavoro (array n,h,w,4, [extra]).
    I colori sono quelli della tavolozza in uso; grezzi=True lascia le chiavi del motore (si tingono dopo con colori.ORA.scambia)."""
    base = tempfile.mkdtemp(prefix="manifesto_"); pezzi = []
    for k, l in enumerate(lavori):
        l = dict(w=360, h=640, opz={}) | l; l["out"] = os.path.join(base, str(k)); os.makedirs(l["out"]); n = len(l["tempi"])
        q = n if l.get("dati") else 24; [pezzi.append(l | dict(fotogrammi=list(range(i, min(n, i + q))))) for i in range(0, n, q)]
    gruppi = [pezzi[i::processi] for i in range(processi) if pezzi[i::processi]]

    def corri(g):
        r = servizio.corri(g)
        if r is not None: return subprocess.CompletedProcess([], r[0], "\n".join(x for x in r[1] if not x.startswith("[")) + "\n", "\n".join(r[1]))
        f = tempfile.mktemp(suffix=".json", dir=base); json.dump(g, open(f, "w"))
        return subprocess.run(["node", os.path.join(QUI, "js", "avvia.cjs"), f], capture_output=True, text=True)
    try:
        with ThreadPoolExecutor(len(gruppi)) as ex: esiti = list(ex.map(corri, gruppi))
        male = [e.stderr for e in esiti if e.returncode]
        if male: raise RuntimeError("\n".join(male)[:4000])
        if dice: print("".join(e.stdout + e.stderr for e in esiti).strip())
        out = []
        for k, l in enumerate(lavori):
            w, h = l.get("w", 360), l.get("h", 640); F, X = [], []
            for i in range(len(l["tempi"])):
                b = os.path.join(base, str(k), f"{i:05d}"); F.append(np.fromfile(b + ".rgba", np.uint8).reshape(h, w, 4)); X.append(json.load(open(b + ".json")))
            F = np.stack(F); out.append((F if grezzi or l.get("dati") else colori.ORA.scambia(F), X))
        return out
    finally: shutil.rmtree(base, ignore_errors=True)
