"""Foglio delle modifiche (passi 1-2-3) su fotogrammi chiave, con post e grafica.
python3 -m tests.sheet_steps videos/pizza30.json 3.0,6.5,12.5,18.5 output/pizza30_steps_sheet.png"""
import json, sys
from pathlib import Path
from PIL import Image
from engine.web3d import frames, anchors, video_spec
from engine.film3d import post
from engine.gfx.overlay3d import Overlay3D

v = json.loads(Path(sys.argv[1]).read_text())
ts = [float(x) for x in sys.argv[2].split(",")]
spec = video_spec(v)
anc = anchors(spec, ts)
ov = Overlay3D(v, anc, int(v.get("fps", 30)))
ims = []
for i, fr in enumerate(frames(spec, ts)):
    fr = post(fr.copy(), ts[i], v, anc[i]); ov.draw(fr, ts[i], i)
    ims.append(Image.fromarray(fr).resize((fr.shape[1] * 2, fr.shape[0] * 2), Image.NEAREST))
W, H = ims[0].size
sh = Image.new("RGB", (W * len(ims), H))
for i, im in enumerate(ims): sh.paste(im, (W * i, 0))
sh.save(sys.argv[3])
