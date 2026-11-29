"""Fase 3: le tre inquadrature di prova (3 s ciascuna) con foglio di contatto e tempi di rendering."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from engine.video import probe
from engine.web3d import render_clip

if __name__ == "__main__":
    ids = sys.argv[1:] or ["colosseo_tramonto", "milano_notte", "trecime_alba"]
    for sid in ids:
        shot = json.loads(Path(f"shots/{sid}.json").read_text())
        spec = {"place": shot["place"], "time": shot.get("time"), "camera": shot["camera"], "width": 360, "height": 640}
        dt = render_clip(spec, shot["duration"], f"output/shot_{sid}.mp4", 30, 3, contact=0.5)
        info = probe(f"output/shot_{sid}.mp4")
        print(f"{sid}: {dt:.1f}s di calcolo per {shot['duration']:.0f}s ({dt / shot['duration']:.1f}s per secondo), "
              f"{info['width']}x{info['height']} {info['fps']:.0f} fps")
