"""Fase 2: tre versioni dello stesso fotogramma (palette e luce diverse) + 3 s di video della migliore."""
from __future__ import annotations

import sys
import time

import numpy as np
from PIL import Image, ImageDraw

from engine.contact import contact_sheet
from engine.video import VideoWriter
from engine.web3d import frames

W, H, K, FPS = 360, 640, 3, 30

if __name__ == "__main__":
    best = sys.argv[1] if len(sys.argv) > 1 else "A"
    ims = []
    for look in "ABC":
        fr = next(frames({"place": "lookdev", "look": look, "width": W, "height": H}, [1.0]))
        ims.append(fr)
    sheet = Image.new("RGB", (W * 3 * 2 + 40, H * 2 + 40), (20, 16, 24))
    d = ImageDraw.Draw(sheet)
    for i, fr in enumerate(ims):
        sheet.paste(Image.fromarray(fr).resize((W * 2, H * 2), Image.NEAREST), (10 + i * (W * 2 + 10), 30))
        d.text((10 + i * (W * 2 + 10), 8), f"versione {'ABC'[i]}", fill=(240, 220, 180))
    sheet.save("output/lookdev_ABC.png")
    from engine.web3d import render_clip
    dt = render_clip({"place": "lookdev", "look": best, "width": W, "height": H}, 3.0, f"output/lookdev_{best}.mp4",
                     FPS, K, contact=0.5)
    print(f"3 s di video in {dt:.1f}s ({dt / 3:.1f}s per secondo di video)")
