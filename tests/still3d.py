"""Un fotogramma (o più) di un luogo 3D, per controllare velocemente. Uso:
python3 -m tests.still3d luogo t [chiave=valore ...]  -> /tmp/claude-0/still3d.png (2x)"""
import json, sys, time
import numpy as np
from PIL import Image
from engine.web3d import frames
if __name__ == "__main__":
    place, ts = sys.argv[1], [float(x) for x in sys.argv[2].split(",")]
    spec = {"place": place, "width": 360, "height": 640}
    for kv in sys.argv[3:]:
        k, v = kv.split("=", 1); spec[k] = v
    t0 = time.time()
    fr = list(frames(spec, ts))
    print(f"{len(fr)} fotogrammi in {time.time() - t0:.1f}s")
    sheet = Image.new("RGB", (360 * 2 * len(fr), 640 * 2))
    for i, f in enumerate(fr):
        sheet.paste(Image.fromarray(f).resize((720, 1280), Image.NEAREST), (720 * i, 0))
    sheet.save("/tmp/claude-0/still3d.png")
