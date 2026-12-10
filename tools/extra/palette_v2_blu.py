"""PROVA DI PALETTE n.2 "TONO AZZURRO" con il LUPO BLU nuovo (pelle `blu` del Lupo base v2 / Alex Donghi).
Stessa scena e stessa inquadratura di tools/palette_test.py (lupo seduto al balcone, stile v2, giorno):
sfondo in una sola rampa blu, lupo nei suoi colori pieni con contorno blu notte. Solo un'immagine.
Uso: python3 -m tools.palette_v2_blu -> output/palette_v2_lupo_blu.png (1080x1920)"""
import json
from pathlib import Path

from PIL import Image

from engine.web3d import frames
from engine.world_video import anim_time, noglow_mask, put_sky, sky_backdrop, world_spec
from tools.palette_test import desat, outline, ramp_map


def main():
    spec = json.loads(Path("videos/balcone_v2.json").read_text())
    spec["sky"] = "giorno"
    spec["world3d"].update(wolf=True, wolfSkin="blu", wolfMask=True,
                           shots=[{"eye": [0.0, 1.22, 1.75], "target": [0, 1.0, -1.6], "mm": 26}])
    ws = world_spec(spec); bd = sky_backdrop(spec)
    raw = next(iter(frames(ws, [(0.5, anim_time(spec, 0.5))])))
    wolf = noglow_mask(raw, spec)
    base = put_sky(raw, bd, 0.5)
    blue = ["#0e1a33", "#1a2f5a", "#254987", "#336ba3", "#4994c6", "#7bbbdc", "#b8deef", "#eaf6fb"]
    out = ramp_map(base, blue, 0.05, 0.98, 0.9)
    out[wolf] = desat(base, 1.15)[wolf]
    out = outline(out, wolf, "#0e1a33")
    H, W = out.shape[:2]
    Path("output").mkdir(exist_ok=True)
    Image.fromarray(out).resize((W * 3, H * 3), Image.NEAREST).save("output/palette_v2_lupo_blu.png")
    print("scritto output/palette_v2_lupo_blu.png", (W * 3, H * 3), "pixel lupo:", int(wolf.sum()))


if __name__ == "__main__":
    main()
