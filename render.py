#!/usr/bin/env python3
"""Comando unico: python render.py videos/<nome>.json  ->  output/<nome>.mp4

Il motore legge il video come dati (scene, camera, durate) e non contiene
nulla di specifico di un singolo video.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import scenes
from engine.contact import contact_sheet
from engine.envcheck import check
from engine.video import FPS, VideoWriter, probe


def load_video(path: Path) -> dict:
    spec = json.loads(path.read_text(encoding="utf-8"))
    spec.setdefault("name", path.stem)
    spec.setdefault("fps", FPS)
    return spec


def build_timeline(spec: dict):
    """Lista di (inizio, durata, oggetto scena)."""
    out, t0 = [], 0.0
    for sc in spec["scenes"]:
        mod = scenes.load(sc["builder"])
        obj = mod.build(sc.get("params", {}), sc.get("camera"))
        out.append((t0, float(sc["duration"]), obj))
        t0 += float(sc["duration"])
    return out, t0


def render(spec: dict, out_dir: Path = Path("output"), contact_every: float = 1.5) -> Path:
    fps = int(spec["fps"])
    timeline, total = build_timeline(spec)
    n = int(round(total * fps))
    out = out_dir / f"{spec['name']}.mp4"
    writer = VideoWriter(out, fps=fps, audio=spec.get("audio_file"), duration=n / fps)
    keys, next_key = [], 0.0
    started = time.time()
    for i in range(n):
        t = i / fps
        for t0, dur, obj in timeline:
            if t < t0 + dur or (t0, dur, obj) == timeline[-1]:
                frame = obj.frame(t - t0)
                break
        writer.write(frame)
        if t + 1e-9 >= next_key or i == n - 1:
            keys.append((t, frame))
            next_key += contact_every
        if i % 30 == 0:
            print(f"\r  fotogramma {i + 1}/{n}", end="", flush=True)
    writer.close()
    print(f"\r  {n} fotogrammi in {time.time() - started:.1f}s          ")
    contact_sheet(keys, out_dir / f"{spec['name']}_contact.png", cols=min(len(keys), 6),
                  title=f"{spec['name']}  ({total:.1f}s)")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Renderizza un video descritto in JSON")
    ap.add_argument("video", type=Path, help="videos/<nome>.json")
    ap.add_argument("--out", type=Path, default=Path("output"))
    args = ap.parse_args()
    if not check(verbose=False):
        check()
        return 1
    spec = load_video(args.video)
    print(f"Render di {spec['name']} ...")
    out = render(spec, args.out)
    info = probe(out)
    print(f"OK  {out}  {info['width']}x{info['height']}  {info['fps']:.0f} fps  "
          f"{info['duration']:.2f}s  audio={'si' if info['audio'] else 'no'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
