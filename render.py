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
    spec.setdefault("bpm", 120)
    return spec


def build_timeline(spec: dict):
    """Lista di (inizio, durata, oggetto scena, spec della scena).

    Le scene possono avere "beats" (durata in battute della canzone, a "bpm" del video) oppure
    "duration" (secondi). I tagli sono calcolati sul tempo assoluto delle battute e poi agganciati
    al fotogramma più vicino: niente deriva anche con BPM che non dividono i 30 fps."""
    fps = int(spec["fps"])
    beat = 60.0 / float(spec["bpm"])
    pos = float(spec.get("beat_offset", 0.0))          # secondi della prima battuta nel video
    cuts = [0]
    for sc in spec["scenes"]:
        pos += float(sc["beats"]) * beat if "beats" in sc else float(sc["duration"])
        cuts.append(int(round(pos * fps)))
    out = []
    for sc, f0, f1 in zip(spec["scenes"], cuts, cuts[1:]):
        t0, dur = f0 / fps, (f1 - f0) / fps
        mod = scenes.load(sc["builder"])
        # la scena riceve anche la lista di eventi (stessa lista di grafica e audio) e il BPM
        params = dict(sc.get("params", {}), duration=dur, events=sc.get("events", []), bpm=float(spec["bpm"]))
        obj = mod.build(params, sc.get("camera"), fps)
        out.append((t0, dur, obj, sc))
    return out, cuts[-1] / fps


def render(spec: dict, out_dir: Path = Path("output"), contact_every: float = 1.5) -> Path:
    fps = int(spec["fps"])
    timeline, total = build_timeline(spec)
    n = int(round(total * fps))
    out = out_dir / f"{spec['name']}.mp4"
    overlay = Overlay(spec, timeline, fps) if spec.get("graphics", True) else None
    audio_file = spec.get("audio_file")
    if audio_file is None and spec.get("audio") == "click":
        # guida per il montaggio: un clic su ogni battuta (accentato ogni 4), per verificare i tagli
        audio_file = synth.write_wav(out_dir / "tmp" / f"{spec['name']}.wav",
                                     synth.click_track(n / fps, float(spec["bpm"]), float(spec.get("beat_offset", 0))))
        print(f"  audio: clic guida a {spec['bpm']} BPM")
    elif audio_file is None and spec.get("audio", True):
        cues = [(c.t, c.kind) for c in (Overlay(spec, timeline, fps).cues())]
        audio_file = out_dir / "tmp" / f"{spec['name']}.wav"
        data, aac_peak = synth.mix_safe(n / fps, cues, audio_file)
        rms, peak = synth.levels(data)
        print(f"  audio: {len(cues)} effetti, RMS {rms:.1f} dB, picco {peak:.1f} dBFS (dopo AAC {aac_peak:.1f})")
    writer = VideoWriter(out, fps=fps, audio=audio_file, duration=n / fps)
    stab = Deflicker()
    key_times = {int(round(k * fps)) for k in _frange(0, total, contact_every)} | {n - 1}
    keys, written = [], 0
    ends = {}                                   # primo/ultimo fotogramma (per il controllo del loop)
    started = time.time()

    def emit(fr):
        nonlocal written
        if fr is None:
            return
        if written == 0:
            ends["scene_first"] = fr.copy()
        ends["scene_last"] = fr.copy()
        if overlay is not None:
            fr = fr.copy()
            overlay.draw(fr, written / fps)
        if written == 0:
            ends["first"] = fr
        ends["last"] = fr
        writer.write(fr)
        if written in key_times:
            keys.append((written / fps, fr))
        if written == 0:
            upscale_png(fr, out_dir / f"{spec['name']}_frame0.png")
        written += 1

    global _TIMELINE
    _TIMELINE = timeline
    workers = int(spec.get("workers", 1))
    if workers > 1:                     # scene lente (3D in Python): fotogrammi calcolati in parallelo, in ordine
        import multiprocessing as mp
        pool = mp.get_context("fork").Pool(workers)
        produced = pool.imap(_frame_at, [(i, fps) for i in range(n)], chunksize=2)
    else:
        pool, produced = None, (_frame_at((i, fps)) for i in range(n))
    for i, (frame, k, allow) in enumerate(produced):
        obj = timeline[k][2]                    # stessa scena = stesso gruppo per lo stabilizzatore
        emit(stab.push(frame, obj, allow))
        if i % 30 == 0:
            print(f"\r  fotogramma {i + 1}/{n}", end="", flush=True)
    emit(stab.flush())
    if pool is not None:
        pool.close()
    writer.close()
    print(f"\r  {n} fotogrammi in {time.time() - started:.1f}s "
          f"(stabilizzati {stab.fixed} pixel isolati)")
    contact_sheet(keys, out_dir / f"{spec['name']}_contact.png", cols=min(len(keys), 6),
                  title=f"{spec['name']}  ({total:.1f}s)")
    loop_report(spec, ends, out_dir)
    return out


_TIMELINE = None


def _frame_at(arg):
    """Fotogramma i del montaggio: (immagine, scena, maschera dello stabilizzatore)."""
    i, fps = arg
    t = i / fps
    for k, (t0, dur, obj, _) in enumerate(_TIMELINE):
        if t < t0 + dur or obj is _TIMELINE[-1][2]:
            frame = obj.frame(t - t0)
            # maschera calcolata subito dopo frame(): usa la copertura dei livelli appena disegnati
            allow = getattr(obj, "stable", lambda _t: False)(t - t0)
            return frame, k, allow


def loop_report(spec: dict, ends: dict, out_dir: Path) -> dict:
    """Confronta primo e ultimo fotogramma: scena pura e con la grafica (HUD escluso)."""
    import numpy as np
    a, b = ends["scene_first"].astype(int), ends["scene_last"].astype(int)
    scene_diff = int(np.any(a != b, axis=-1).sum())
    fa, fb = ends["first"].astype(int), ends["last"].astype(int)
    gfx_diff = int(np.any(fa[30:] != fb[30:], axis=-1).sum())
    sheet = np.concatenate([ends["first"], ends["last"],
                            (np.any(fa != fb, axis=-1)[..., None] * np.array([255, 60, 60])).astype(np.uint8)], 1)
    Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST).save(
        out_dir / f"{spec['name']}_loop.png")
    print(f"  loop: pixel diversi tra primo e ultimo fotogramma = {scene_diff} (scena), "
          f"{gfx_diff} (con grafica, HUD escluso)")
    return {"scene": scene_diff, "graphics": gfx_diff}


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
    ap.add_argument("--no-qa", action="store_true", help="salta il controllo qualità (solo per prove veloci)")
    args = ap.parse_args()
    if not check(verbose=False):
        check()
        return 1
    spec = load_video(args.video)
    print(f"Render di {spec['name']} ...")
    if "world3d" in spec:                      # mondo 3D continuo (three.js): engine/world_video.py
        from engine.world_video import render as render_world
        out = render_world(spec, args.out)
    else:
        out = render(spec, args.out, float(spec.get("contact_every", 1.5)))
    info = probe(out)
    print(f"OK  {out}  {info['width']}x{info['height']}  {info['fps']:.0f} fps  "
          f"{info['duration']:.2f}s  audio={'si' if info['audio'] else 'no'}")
    if spec.get("qa", True) and not args.no_qa:
        return quality_check(out, spec)
    return 0


def quality_check(out: Path, spec: dict) -> int:
    """Ultimo passo obbligatorio (v4): misure, confronto col riferimento, foglio di contatto, esito."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent / "tools"))
        import qa_report
    except ImportError as e:            # scipy/opencv mancanti: lo diciamo chiaramente, non si salta in silenzio
        print(f"QA NON ESEGUITA ({e}): pip install -r requirements-qa.txt")
        return 1
    print("Controllo qualità v4 ...")
    rep = qa_report.run(out, need_loop=spec.get("loop", True))
    return 0 if rep["esito"] == "CONSEGNABILE" else 3


if __name__ == "__main__":
    sys.exit(main())
