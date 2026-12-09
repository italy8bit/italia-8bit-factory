"""Ponte Python -> mondo 3D three.js (Chromium senza schermo, WebGL software).

frames(spec, times) avvia engine3d/runner.cjs e restituisce i fotogrammi RGB (H, W, 3) uint8,
renderizzati in modo deterministico ai tempi richiesti.
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def _node_env():
    env = dict(os.environ)
    root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    env["NODE_PATH"] = root + (os.pathsep + env["NODE_PATH"] if env.get("NODE_PATH") else "")
    return env


def frames(spec: dict, times):
    spec = dict(spec, times=[float(t) for t in times])
    W, H = int(spec.get("width", 360)), int(spec.get("height", 640))
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(spec, f)
        sp = f.name
    proc = subprocess.Popen(["node", str(ROOT / "engine3d" / "runner.cjs"), sp], stdout=subprocess.PIPE,
                            env=_node_env(), cwd=ROOT)
    n = W * H * 3
    try:
        for _ in spec["times"]:
            buf = proc.stdout.read(n)
            if len(buf) < n:
                raise RuntimeError("il mondo 3D si è fermato (vedi messaggi sopra)")
            yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    finally:
        proc.stdout.close()
        proc.wait()
        os.unlink(sp)


def stabilized(frame_iter, allow=True):
    """Applica lo stabilizzatore anti-formicolio (A->B->A di un solo fotogramma) a una sequenza.
    allow=False per le mosse veloci (whip-pan), dove i salti sono movimento vero."""
    from engine.stabilize import Deflicker
    st = Deflicker()
    for fr in frame_iter:
        out = st.push(fr, None, allow)
        if out is not None:
            yield out
    last = st.flush()
    if last is not None:
        yield last


def render_clip(spec: dict, duration: float, path, fps: int = 30, scale: int = 3, contact=None, audio=None):
    """Renderizza un'inquadratura in MP4 (con stabilizzatore) e, se richiesto, il foglio di contatto."""
    import time
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    W, H = int(spec.get("width", 360)), int(spec.get("height", 640))
    n = int(round(duration * fps))
    t0 = time.time()
    out = VideoWriter(path, fps, audio, n / fps, size=(W, H), scale=scale)
    keys = []
    for i, fr in enumerate(stabilized(frames(spec, [spec.get("t0", 0.0) + i / fps for i in range(n)]),
                                      spec.get("stabilize", True))):
        out.write(fr)
        if contact and i % int(fps * contact) == 0:
            keys.append((i / fps, fr))
    out.close()
    dt = time.time() - t0
    if contact:
        contact_sheet(keys, str(path).replace(".mp4", "_contact.png"), cols=min(6, len(keys)), title=str(spec.get("place")))
    return dt


def anchors(spec: dict, times):
    """Posizioni sullo schermo dei punti di ancoraggio del luogo (per etichette e scintille),
    senza disegnare: una lista di dizionari {nome: [x, y, visibile]} per ogni tempo."""
    spec = dict(spec, times=[float(t) for t in times], mode="anchors")
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(spec, f)
        sp = f.name
    try:
        out = subprocess.run(["node", str(ROOT / "engine3d" / "runner.cjs"), sp], capture_output=True, text=True,
                             env=_node_env(), cwd=ROOT)
        if out.returncode != 0:
            raise RuntimeError(out.stderr[-2000:])
        return [json.loads(l) for l in out.stdout.splitlines() if l.strip()]
    finally:
        os.unlink(sp)


def video_spec(video: dict) -> dict:
    """Spec del mondo 3D ricavata dal JSON di un video in formato 3d."""
    keys = ("place", "width", "height", "camera", "anim", "post")
    return {k: video[k] for k in keys if k in video}
