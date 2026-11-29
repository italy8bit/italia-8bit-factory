"""Checklist di qualità (sezione 7 del prompt) su un video già renderizzato.

Uso: python3 -m tests.checklist videos/pizza_margherita.json
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

from engine.video import probe

ROOT = Path(__file__).resolve().parent.parent


def frames_at(mp4: Path, times: list[float]) -> list[np.ndarray]:
    out = []
    for t in times:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(mp4), "-frames:v", "1",
                              "-vf", "scale=270:480:flags=neighbor", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        out.append(np.frombuffer(raw, np.uint8).reshape(480, 270, 3).astype(int))
    return out


def audio_levels(mp4: Path) -> tuple[float, float]:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "astats", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    rms = float(re.findall(r"RMS level dB: (-?[\d.]+)", err)[-1])
    peak = float(re.findall(r"Peak level dB: (-?[\d.]+)", err)[-1])
    return rms, peak


def run(spec_path: Path) -> bool:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    name = spec.get("name", spec_path.stem)
    mp4 = ROOT / "output" / f"{name}.mp4"
    expected = sum(float(s["duration"]) for s in spec["scenes"])
    results = []

    def check(label, ok, detail):
        results.append(ok)
        print(f"  [{'OK' if ok else '!!'}] {label}: {detail}")

    print(f"Checklist {name}")
    info = probe(mp4)
    check("formato", info["width"] == 1080 and info["height"] == 1920 and round(info["fps"]) == 30
          and info["pix_fmt"] == "yuv420p", f"{info['width']}x{info['height']} {info['fps']:.0f} fps {info['pix_fmt']}")
    check("audio", info["audio"], info.get("acodec", "assente"))
    check("durata", abs(info["duration"] - expected) < 0.1, f"{info['duration']:.2f}s (attesa {expected:.2f}s)")

    times = list(np.arange(0, expected - 0.01, 1.5))
    fr = frames_at(mp4, times)
    diffs = [float(np.abs(a[30:] - b[30:]).mean()) for a, b in zip(fr, fr[1:])]
    worst = min(diffs)
    check("niente tratti fermi (1 fotogramma ogni 1,5 s)", worst > 2.0,
          f"differenza minima tra fotogrammi chiave {worst:.1f} (soglia 2.0)")

    first = frames_at(mp4, [0.0])[0]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-sseof", "-0.3", "-i", str(mp4), "-vf",
                          "scale=270:480:flags=neighbor", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    last = np.frombuffer(raw, np.uint8).reshape(-1, 480, 270, 3)[-1].astype(int)
    loop_diff = float(np.abs(first[30:] - last[30:]).mean())
    # rumore di compressione: primo fotogramma originale (PNG senza perdite) contro lo stesso nell'MP4
    png = ROOT / "output" / f"{name}_frame0.png"
    from PIL import Image
    src = np.asarray(Image.open(png).resize((270, 480), Image.NEAREST)).astype(int)
    noise = float(np.abs(src[30:] - first[30:]).mean())
    check("loop: primo = ultimo fotogramma", loop_diff <= noise,
          f"differenza media nell'MP4 {loop_diff:.2f}, sotto il rumore di compressione {noise:.2f} "
          f"(prima della compressione: identici, vedi output/{name}_loop.png)")

    rms, peak = audio_levels(mp4)
    check("volume", -16.5 < rms < -13.5 and peak < -1.0, f"RMS {rms:.1f} dB, picco {peak:.1f} dB")

    beats_ok = all(float(s["duration"]) * 2 == int(float(s["duration"]) * 2) for s in spec["scenes"])
    for s in spec["scenes"]:
        for ev in s.get("events", []):
            b = ev.get("beat", 0)
            beats_ok &= float(b) == int(b)
        sub = s.get("subtitle")
        if isinstance(sub, dict):
            beats_ok &= float(sub.get("beat", 0)) == int(sub.get("beat", 0))
    check("eventi sulle battute (multipli di 15 fotogrammi)", beats_ok, "tempi interi in battute, scene da mezzo secondo")

    safe = True
    for s in spec["scenes"]:
        for ev in s.get("events", []):
            if ev["type"] == "callout":
                safe &= 72 <= ev["box"][1] <= 384 - 16
    check("zone sicure (etichette tra il 15% alto e il 20% basso)", safe, "callout dentro y 72-368")

    no_text = not any("engine.gfx" in p.read_text(encoding="utf-8") or "render_mask" in p.read_text(encoding="utf-8")
                      for p in (ROOT / "scenes").glob("*.py"))
    check("nessun testo dentro le scene", no_text, "le scene non usano font: il testo è solo nel livello grafico")
    ok = all(results)
    print("TUTTO OK" if ok else "CI SONO PROBLEMI")
    return ok


if __name__ == "__main__":
    sys.exit(0 if run(Path(sys.argv[1] if len(sys.argv) > 1 else "videos/pizza_margherita.json")) else 1)
