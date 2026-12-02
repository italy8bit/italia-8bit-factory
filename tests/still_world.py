"""Fotogrammi fissi di un video 3D (per controllare velocemente). Uso:
python3 -m tests.still_world videos/coffee.json 0,2.5,6 [out.png]  -> foglio 2x con i tempi richiesti"""
import json, sys, time
from pathlib import Path
from PIL import Image, ImageDraw
from engine.web3d import frames
from engine.world_video import world_spec, anim_time, sky_backdrop, put_sky, style_glow, noglow_mask

if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text())
    ts = [float(x) for x in sys.argv[2].split(",")]
    out = sys.argv[3] if len(sys.argv) > 3 else "output/still_world.png"
    ws = world_spec(spec)
    t0 = time.time()
    bd = sky_backdrop(spec)
    fr = [style_glow(put_sky(f, bd, t), spec, noglow_mask(f, spec)) for f, t in zip(frames(ws, [(t, anim_time(spec, t)) for t in ts]), ts)]
    print(f"{len(fr)} fotogrammi in {time.time() - t0:.1f}s")
    h, w = fr[0].shape[:2]
    sheet = Image.new("RGB", (w * 2 * len(fr), h * 2 + 16), (20, 16, 24))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(fr):
        sheet.paste(Image.fromarray(f).resize((w * 2, h * 2), Image.NEAREST), (w * 2 * i, 16))
        d.text((w * 2 * i + 4, 2), f"{ts[i]:.2f}s", fill=(255, 255, 255))
    sheet.save(out)
