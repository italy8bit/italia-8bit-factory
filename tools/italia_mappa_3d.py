"""Texture della mappa 3D d'Italia (per world/places/italia_mappa.js), dal look approvato l'11/12/2026.

Scrive in assets/geo/italia/:
  - tex_colore.png   colori "dal satellite" alla risoluzione del mosaico (terra che segue i confini ISTAT,
                     paesi vicini scuriti): gli stessi di tools/italia_mappa_sheet.py;
  - tex_regioni.png  numero della regione (1..20) nel canale rosso, x 12 (0 = mare / estero): per il passaggio
                     "regioni" del render, letto con filtro nearest;
  - tex_quota.png    quota in metri + 11000 (16 bit su due canali: R alto, G basso), mare a 0 m.

Uso: python3 -m tools.italia_mappa_3d
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image

from tools import italia_mappa_sheet as M

OUT = M.GEO


def main():
    E = M.elevazione()
    H, W = E.shape
    col, _ = M.colori_satellite(E)
    col_t, _ = M.colori_satellite(np.maximum(E, 3), terra_ovunque=True)
    R = M.regioni_raster(0.0, 0.0, 1.0, W, H, ss=2)
    rgb = col.copy()
    rgb[R > 0] = col_t[R > 0]
    est = (E > 0) & (R == 0)
    g = rgb.mean(-1, keepdims=True)
    rgb[est] = (rgb * 0.45 + g * 0.55)[est] * 0.62 + np.array((20, 30, 40), np.float32) * 0.38
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(os.path.join(OUT, "tex_colore.png"))
    ids = np.zeros((H, W, 3), np.uint8)
    ids[..., 0] = (R * 12).astype(np.uint8)
    Image.fromarray(ids).save(os.path.join(OUT, "tex_regioni.png"))
    q = np.clip(np.where((R > 0) | (E > 0), np.maximum(E, 0), 0) + 11000, 0, 65535).astype(np.uint32)
    qq = np.zeros((H, W, 3), np.uint8)
    qq[..., 0], qq[..., 1] = q >> 8, q & 255
    Image.fromarray(qq).save(os.path.join(OUT, "tex_quota.png"))
    print(W, H, "texture scritte in", OUT)


if __name__ == "__main__":
    main()
