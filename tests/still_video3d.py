"""Fotogrammi singoli di un video 3D (per controllare velocemente).
python3 -m tests.still_video3d videos/pizza30.json 0,5,9.3 [uscita.png]"""
import json, sys, time
from pathlib import Path
from PIL import Image
from engine.web3d import frames, video_spec

if __name__ == "__main__":
    v = json.loads(Path(sys.argv[1]).read_text())
    ts = [float(x) for x in sys.argv[2].split(",")]
    out = sys.argv[3] if len(sys.argv) > 3 else "/tmp/claude-0/still.png"
    t0 = time.time()
    fr = list(frames(video_spec(v), ts))
    print(f"{len(fr)} fotogrammi in {time.time() - t0:.1f}s")
    W, H = fr[0].shape[1], fr[0].shape[0]
    sheet = Image.new("RGB", (W * 2 * len(fr), H * 2))
    for i, f in enumerate(fr):
        sheet.paste(Image.fromarray(f).resize((W * 2, H * 2), Image.NEAREST), (W * 2 * i, 0))
    sheet.save(out)
