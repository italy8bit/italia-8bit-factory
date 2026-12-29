"""Il motore sempre acceso: tiene aperti tre Chromium cosi' ogni prova parte subito (senza, ogni comando perde 15-20 secondi a preparare gli shader).
Uso: python3 -m manifesto.servizio accendi [quanti] | spegni | stato      (con lo studio delle voci al lavoro: accendi 2, dopo che il modello e' caricato)
Una volta acceso lo usano da soli tutti i comandi di Manifesto (video.disegna). Si spegne da solo dopo tre ore senza lavoro. I pixel sono gli stessi: lo controlla `python3 -m manifesto.controllo`."""
from __future__ import annotations
import fcntl, json, os, subprocess, sys, time, urllib.request
QUI = os.path.dirname(os.path.abspath(__file__)); DIR = os.environ.get("MANIFESTO_SERVIZIO", "/tmp/manifesto_servizio"); QUANTI = 3


def _leggi(k):
    try: d = json.load(open(os.path.join(DIR, f"{k}.json"))); os.kill(d["pid"], 0); return d
    except (OSError, ValueError, KeyError): return None


def vivi(): return [k for k in range(QUANTI) if _leggi(k)] if os.path.isdir(DIR) and not os.environ.get("MANIFESTO_FREDDO") else []


def corri(gruppo):
    """Un gruppo di lavori sul primo motore libero -> (male, righe), oppure None se non ce n'e' nessuno acceso."""
    while True:
        V = vivi()
        if not V: return None
        for k in V:
            with open(os.path.join(DIR, f"{k}.lucchetto"), "w") as f:
                try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except OSError: continue
                try:
                    q = urllib.request.Request(f"http://127.0.0.1:{_leggi(k)['porta']}/lavori", json.dumps(gruppo).encode(), method="POST")
                    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(q, timeout=7200) as r: d = json.load(r); return d["male"], d["righe"]
                except (OSError, ValueError, TypeError, KeyError): return None      # il motore e' caduto: si fa alla vecchia maniera
        time.sleep(.1)


def accendi(n=QUANTI):
    os.makedirs(DIR, exist_ok=True); P = []
    for k in range(n):
        if _leggi(k): continue
        P.append((k, subprocess.Popen(["node", os.path.join(QUI, "js", "servizio.cjs"), DIR, str(k)], stdout=open(os.path.join(DIR, f"{k}.log"), "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)))
    t = time.time()
    while any(not _leggi(k) for k, _p in P) and time.time() - t < 240:
        if any(p.poll() is not None for _k, p in P): break
        time.sleep(.3)
    return stato()


def spegni():
    for k in range(QUANTI):
        d = _leggi(k)
        if d:
            try: urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://127.0.0.1:{d['porta']}/spegni", timeout=10).read()
            except OSError: pass
    return stato()


def stato(): V = vivi(); return f"motore acceso: {len(V)} di {QUANTI}" if V else "motore spento"


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "stato"; t = time.time(); print(accendi(int((sys.argv[2:] or [QUANTI])[0])) if c == "accendi" else {"spegni": spegni, "stato": stato}[c](), f"({time.time() - t:.0f} s)")
