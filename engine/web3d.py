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
