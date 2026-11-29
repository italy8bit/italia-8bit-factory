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
from engine.audio import synth
from engine.envcheck import check
from engine.gfx.overlay import Overlay
from engine.stabilize import Deflicker
from engine.video import FPS, VideoWriter, probe, upscale
from PIL import Image


def load_video(path: Path) -> dict:
    spec = json.loads(path.read_text(encoding="utf-8"))
    spec.setdefault("name", path.stem)
    spec.setdefault("fps", FPS)
    return spec


def build_timeline(spec: dict):
    """Lista di (inizio, durata, oggetto scena, spec della scena)."""
    out, t0 = [], 0.0
    for sc in spec["scenes"]:
        mod = scenes.load(sc["builder"])
        params = dict(sc.get("params", {}), duration=float(sc["duration"]))
        obj = mod.build(params, sc.get("camera"), int(spec["fps"]))
        out.append((t0, float(sc["duration"]), obj, sc))
        t0 += float(sc["duration"])
    return out, t0


def render(spec: dict, out_dir: Path = Path("output"), contact_every: float = 1.5) -> Path:
    fps = int(spec["fps"])
    timeline, total = build_timeline(spec)
    n = int(round(total * fps))
    out = out_dir / f"{spec['name']}.mp4"
    overlay = Overlay(spec, timeline, fps) if spec.get("graphics", True) else None
    audio_file = spec.get("audio_file")
    if audio_file is None and spec.get("audio", True):
        cues = [(c.t, c.kind) for c in (Overlay(spec, timeline, fps).cues())]
        data = synth.mix(n / fps, cues)
        audio_file = synth.write_wav(out_dir / "tmp" / f"{spec['name']}.wav", data)
        rms, peak = synth.levels(data)
        print(f"  audio: {len(cues)} effetti, RMS {rms:.1f} dB, picco {peak:.1f} dBFS")
    writer = VideoWriter(out, fps=fps, audio=audio_file, duration=n / fps)
    stab = Deflicker()
    key_times = {int(round(k * fps)) for k in _frange(0, total, contact_every)} | {n - 1}
    keys, written = [], 0
    started = time.time()

    def emit(fr):
        nonlocal written
        if fr is None:
            return
        if overlay is not None:
            fr = fr.copy()
            overlay.draw(fr, written / fps)
        writer.write(fr)
        if written in key_times:
            keys.append((written / fps, fr))
        if written == 0:
            upscale_png(fr, out_dir / f"{spec['name']}_frame0.png")
        written += 1

    for i in range(n):
        t = i / fps
        for t0, dur, obj, _ in timeline:
            if t < t0 + dur or obj is timeline[-1][2]:
                frame = obj.frame(t - t0)
                # maschera calcolata subito dopo frame(): usa la copertura dei livelli appena disegnati
                allow = getattr(obj, "stable", lambda _t: False)(t - t0)
                break
        emit(stab.push(frame, obj, allow))
        if i % 30 == 0:
            print(f"\r  fotogramma {i + 1}/{n}", end="", flush=True)
    emit(stab.flush())
    writer.close()
    print(f"\r  {n} fotogrammi in {time.time() - started:.1f}s "
          f"(stabilizzati {stab.fixed} pixel isolati)")
    contact_sheet(keys, out_dir / f"{spec['name']}_contact.png", cols=min(len(keys), 6),
                  title=f"{spec['name']}  ({total:.1f}s)")
    return out


def upscale_png(frame, path: Path) -> None:
    """Primo fotogramma a 1080x1920 (pixel 4x4), per guardarlo nel dettaglio."""
    Image.fromarray(upscale(frame)).save(path)


def _frange(a: float, b: float, step: float):
    x = a
    while x < b - 1e-9:
        yield x
        x += step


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
    out = render(spec, args.out, float(spec.get("contact_every", 1.5)))
    info = probe(out)
    print(f"OK  {out}  {info['width']}x{info['height']}  {info['fps']:.0f} fps  "
          f"{info['duration']:.2f}s  audio={'si' if info['audio'] else 'no'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
