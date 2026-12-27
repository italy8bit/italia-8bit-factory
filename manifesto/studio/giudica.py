"""giudica.py file.wav ...: misura ogni provino una volta sola (risultati in <file>.json), in parallelo. Stampa una riga per provino."""
import sys, os, json, subprocess, concurrent.futures as cf
QUI = "/home/user/voci"; PY = QUI + "/mamba/root/envs/recita/bin/python"
def lavora(l):
    c = "import sys,json; sys.path.insert(0,'%s'); import torch, orecchio as o; torch.set_num_threads(2)\nfor p in sys.argv[1:]:\n    r=o.misura(p); r['parole']=o.parole(p, lingua='it' if p.split('/')[-1].startswith('it') else 'en'); json.dump(r,open(p+'.json','w'))" % QUI
    return subprocess.run([PY, "-c", c, *l], capture_output=True, text=True)
F = sys.argv[1:]; m = [f for f in F if not os.path.exists(f + ".json")]
if m:
    g = [m[i::2] for i in range(2) if m[i::2]]
    with cf.ThreadPoolExecutor(2) as ex:
        for r in ex.map(lavora, g):
            if r.returncode: print(r.stderr[-600:])
for f in F:
    if not os.path.exists(f + ".json"): continue
    r = json.load(open(f + ".json")); w = r["parole"]; print("%-9s %5.2fs alt %3d inton %.2f escur %4.1f vol %.1f utmos %.2f prob %.2f | %s" % (os.path.basename(f)[:-4], r["durata"], r["altezza"], r["intonazione"], r["escursione"], r["volume"], r["utmos"], min([x[3] for x in w] or [0]), " ".join(x[0] for x in w)))
