"""Foglio di contatto: griglia di fotogrammi chiave in un PNG."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def contact_sheet(frames: list[tuple[float, np.ndarray]], path: str | Path,
                  cols: int = 5, scale: int = 1, title: str = "") -> Path:
    """frames: lista di (secondi, fotogramma nativo RGB). Salva e restituisce il path."""
    if not frames:
        raise ValueError("nessun fotogramma")
    h, w = frames[0][1].shape[:2]
    cw, ch = w * scale, h * scale
    pad, label = 6, 14
    top = 18 if title else 0
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (cw + pad) + pad, top + rows * (ch + pad + label) + pad), (20, 16, 24))
    draw = ImageDraw.Draw(sheet)
    if title:
        draw.text((pad, 4), title, fill=(240, 220, 180))
    for i, (t, fr) in enumerate(frames):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad)
        y = top + pad + r * (ch + pad + label)
        img = Image.fromarray(fr).resize((cw, ch), Image.NEAREST)
        sheet.paste(img, (x, y + label))
        draw.text((x, y), f"{t:5.2f}s", fill=(200, 200, 200))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)
    return path
