"""Fase 1 (spike): il mondo 3D three.js renderizza senza scheda grafica?
Produce output/spike3d.png (1080x1920) e output/spike3d.mp4 (1 s) e misura i tempi."""
from __future__ import annotations

import time

import numpy as np
from PIL import Image

from engine.video import VideoWriter, probe
from engine.web3d import frames

FPS, W, H, K = 30, 360, 640, 3

if __name__ == "__main__":
    spec = {"place": "spike", "width": W, "height": H}
    t0 = time.time()
    out = VideoWriter("output/spike3d.mp4", FPS, None, 1.0, size=(W, H), scale=K)
    first = None
    for i, fr in enumerate(frames(spec, [i / FPS for i in range(FPS)])):
        if first is None:
            first = fr
            t_first = time.time() - t0
        out.write(fr)
    out.close()
    total = time.time() - t0
    Image.fromarray(np.repeat(np.repeat(first, K, 0), K, 1)).save("output/spike3d.png")
    info = probe("output/spike3d.mp4")
    print(f"avvio + primo fotogramma {t_first:.1f}s; 30 fotogrammi in {total:.1f}s "
          f"-> {(total - t_first) / 29 * 1000:.0f} ms/fotogramma, {total:.1f}s per secondo di video")
    print(f"MP4 {info['width']}x{info['height']} {info['fps']:.0f} fps {info['duration']:.2f}s")
