"""Test di accettazione 4.1: in 1 secondo di camera lenta nessun pixel oscilla.

Oscillazione = un pixel che fa A -> B -> A in tre fotogrammi consecutivi
(il "fremito"). Confronta il motore (ridisegno alla scala giusta) con il
metodo vecchio (bitmap ingrandita con nearest neighbor a ogni fotogramma).

Uso: python3 -m tests.test_jitter [builder]
"""
from __future__ import annotations

import sys

import numpy as np
from PIL import Image

import scenes
from engine.stabilize import Deflicker

SLOW_CAMERA = {
    "focus": [135, 300], "subject_z": 10,
    "moves": [
        {"type": "dolly", "start": 0.0, "dur": 1.0, "from": 0.0, "to": 0.35, "ease": "linear"},
        {"type": "orbit", "start": 0.0, "dur": 1.0, "from": -3, "to": 3, "ease": "linear"},
    ],
}


def flicker_count(frames: list[np.ndarray]) -> int:
    f = np.stack([fr.astype(np.int32) for fr in frames])
    a, b, c = f[:-2], f[1:-1], f[2:]
    same_ac = np.all(a == c, axis=-1)
    diff_ab = np.any(a != b, axis=-1)
    return int((same_ac & diff_ab).sum())


def naive_frames(scene, n: int, fps: int) -> list[np.ndarray]:
    """Metodo vecchio: un unico fotogramma a scala 1, ingrandito ogni volta."""
    base = Image.fromarray(scene.frame(0.0, 0.0))
    w, h = base.size
    fx, fy = scene.camera.focus
    out = []
    for i in range(n):
        s = scene.camera.view(i / fps, 10.0).s
        big = base.resize((int(round(w * s)), int(round(h * s))), Image.NEAREST)
        x0 = int(round(fx * s - fx))
        y0 = int(round(fy * s - fy))
        out.append(np.asarray(big.crop((x0, y0, x0 + w, y0 + h))))
    return out


def run(builder: str = "test_layers", fps: int = 30) -> bool:
    mod = scenes.load(builder)
    scene = mod.build({"static": True}, SLOW_CAMERA, fps)
    n = fps + 1
    raw, stab, ours = [], Deflicker(), []
    for i in range(n):
        fr = scene.frame(i / fps, 0.0)                     # tau fisso: si muove solo la camera
        raw.append(fr)
        out = stab.push(fr, scene, scene.stable(i / fps))
        if out is not None:
            ours.append(out)
    ours.append(stab.flush())
    old = naive_frames(scene, n, fps)
    a, r, b = flicker_count(ours), flicker_count(raw), flicker_count(old)
    total = sum(int(np.any(raw[i] != raw[i + 1], -1).sum()) for i in range(n - 1))
    print(f"[{builder}] pixel che oscillano in 1 s di camera lenta:")
    print(f"   metodo vecchio (bitmap ingrandita): {b}")
    print(f"   motore, solo ridisegno:             {r}  (su {total} cambi di pixel)")
    print(f"   motore + stabilizzatore (finale):   {a}")
    return a == 0


if __name__ == "__main__":
    names = sys.argv[1:] or ["test_layers"]
    ok = all(run(n) for n in names)
    print("PASSATO" if ok else "FALLITO")
    sys.exit(0 if ok else 1)
