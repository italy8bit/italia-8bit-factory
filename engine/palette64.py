"""Palette globale fissa a 64 colori per il mondo 3D (filtro finale con dithering Bayer).

Ricavata dalle rampe calde del progetto (engine/px.RAMPS): si tengono tutte le rampe
"Italia" e si riducono a 64 colori con k-means deterministico, mantenendo sempre il
più scuro e il più chiaro. Esporta world/palette.json (letto dalla pagina three.js).

Uso: python3 -m engine.palette64
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from engine.px import RAMPS

KEEP = ["muro", "intonaco", "ocra", "oro", "limone", "pomodoro", "salsa", "rosa", "crema", "bianco", "pietra",
        "maiolica", "azzurro", "mare", "teal", "cielo", "alba", "notte", "bordeaux", "basilico", "prato", "cipresso",
        "roccia", "legno", "acciaio", "grigi", "persiana", "pelle", "capelli", "rame"]


def build(n: int = 64, seed: int = 7) -> np.ndarray:
    cols = np.unique(np.concatenate([RAMPS[k] for k in KEEP]).astype(np.float32), axis=0)
    rng = np.random.default_rng(seed)
    # partenza: colori ben distribuiti (farthest point sampling)
    lum = cols @ np.array([0.3, 0.59, 0.11])
    centers = [cols[np.argmin(lum)], cols[np.argmax(lum)]]
    while len(centers) < n:
        d = np.min(((cols[:, None, :] - np.array(centers)[None]) ** 2).sum(-1), 1)
        centers.append(cols[np.argmax(d)])
    C = np.array(centers)
    for _ in range(30):
        lab = np.argmin(((cols[:, None, :] - C[None]) ** 2).sum(-1), 1)
        for k in range(n):
            if (lab == k).any() and k > 1:                 # i primi due (nero e bianco caldo) restano fissi
                C[k] = cols[lab == k].mean(0)
    C = np.clip(np.round(C), 0, 255).astype(np.uint8)
    order = np.argsort(C.astype(int) @ np.array([3, 6, 1]))
    return C[order]


def export(path: str | Path = "world/palette.json") -> Path:
    C = build()
    path = Path(path)
    path.write_text(json.dumps(["#%02x%02x%02x" % tuple(int(v) for v in c) for c in C]), encoding="utf-8")
    ramps = {k: ["#%02x%02x%02x" % tuple(int(v) for v in c) for c in r] for k, r in RAMPS.items()}
    (path.parent / "ramps.json").write_text(json.dumps(ramps), encoding="utf-8")
    return path


if __name__ == "__main__":
    p = export()
    print(f"{p}: 64 colori")
