"""Render dello sfondo del vicolo (stile v3, giorno): N fotogrammi 360x640 -> .npy (cielo animato).
Uso: python3 -m tools.render_vicolo <uscita.npy> [cielo] [fotogrammi] [camera JSON]"""
import sys, time
import numpy as np
from engine.web3d import frames
from engine.world_video import anim_time, finish_frame, sky_backdrop, world_spec
sky = sys.argv[2] if len(sys.argv) > 2 else "giorno"
import json
CAM = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {"eye": [0, 1.45, 5.7], "target": [0, 2.1, 0], "fov": 50}
N = int(sys.argv[3]) if len(sys.argv) > 3 else 150
spec = {"name": "vicolo", "style": "v3", "lang": "en", "bpm": 120, "hud": False, "audio": False, "sky": sky,
        "world3d": {"place": "vicolo", "loop_period": 5, "wolf": False, "cam": CAM},
        "scenes": [{"name": "vicolo", "duration": 5.0, "subtitle": [], "events": []}]}
t0 = time.time()
ws = world_spec(spec); bd = sky_backdrop(spec)
raws = list(frames(ws, [(f / 30, anim_time(spec, f / 30)) for f in range(N)]))
print("3D", time.time() - t0, len(raws))
out = np.stack([finish_frame(r, spec, bd, f / 30) for f, r in enumerate(raws)])
np.save(sys.argv[1], out)
print("ok", out.shape, time.time() - t0)
