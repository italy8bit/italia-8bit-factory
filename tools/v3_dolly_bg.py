# DA LANCIARE NELLA COPIA DEL BRANCH claude/affectionate-hamilton-roy0fk (motore 3D stile v3): python3 v3_dolly_bg.py <cartella>
"""Sfondo 3D stile v3 (porto, giorno, estate) con DOLLY ZOOM sul punto del lupo. Salva fotogrammi + camera."""
import json, math, sys, time
import numpy as np
sys.path.insert(0, ".")
from engine import world_video as WV
from engine.web3d import frames

N, FPS = 150, 30
WOLF = np.array([-0.2, 0.0, 6.6])
PPM = 100.0                        # pixel per metro sul piano del lupo (uscita 360x640): costante = dolly zoom
YT = 1.85                          # altezza del punto mirato: i piedi cadono a circa y 505
U = np.array([0.3, 0.12, 1.0]); U /= np.linalg.norm(U)
spec = {"name": "dz", "style": "v3", "palette": "estate", "sky": "giorno", "loop": False, "hud": False,
        "world3d": {"place": "porto", "loop_period": 8}, "scenes": [{"name": "A", "duration": N / FPS}]}
ws = WV.world_spec(spec)
shots, cams = [], []
for i in range(N):
    s = i / (N - 1); e = s * s * (3 - 2 * s)
    d = 13.0 + (5.5 - 13.0) * e
    T = np.array([WOLF[0], YT, WOLF[2]])
    eye = T + U * d
    mm = PPM * 12 * d / 320.0
    shots.append({"eye": eye.tolist(), "target": T.tolist(), "mm": mm})
    cams.append({"eye": eye.tolist(), "target": T.tolist(), "mm": mm})
ws["shots"] = shots
bd = WV.sky_backdrop(spec)
out = np.zeros((N, 640, 360, 3), np.uint8)
t0 = time.time()
for i, raw in enumerate(frames(ws, [(i, i / FPS) for i in range(N)])):
    out[i] = WV.finish_frame(raw, spec, bd, i / FPS)
np.save(sys.argv[1] + "/bg.npy", out)
json.dump(cams, open(sys.argv[1] + "/cams.json", "w"))
print("ok", out.shape, round(time.time() - t0), "s")
