"""Test di tremolio v4 (Compito 4): 1 secondo di camera lenta (solo deriva + piccolo dolly) nel vicolo.

Conta i pixel che fanno A -> B -> A in tre fotogrammi (sfarfallio) prima e dopo lo stabilizzatore.
Uso: python3 -m tests.v4.jitter_camera   (circa 1 minuto)
"""
import json
import multiprocessing as mp

import numpy as np

from engine.stabilize import Deflicker
from scenes.italy import trastevere_v4 as V

SPEC = json.load(open("videos/v4_prova_trastevere.json"))["scenes"][0]
P = dict(SPEC["params"], duration=1.2, events=[], bpm=120, speed=[{"t": 0, "speed": 0.0}])
P["camera3d"] = {"start": {"eye": [0.2, 3.0, -1.2], "target": [0.2, 2.1, -14.0], "mm": 28}, "punch_beats": [],
                 "moves": [{"type": "dolly", "at_beat": 0, "beats": 3, "to": {"eye": [0.2, 3.0, -1.5]}}]}
S = V.build(P)


def frame(i):
    return S.frame(i / 30)


def flicker(frames):
    n = 0
    for a, b, c in zip(frames, frames[1:], frames[2:]):
        n += int((np.all(a == c, -1) & np.any(a != b, -1)).sum())
    return n / (len(frames) - 2) / frames[0][..., 0].size * 100


if __name__ == "__main__":
    with mp.get_context("fork").Pool(4) as pool:
        raw = pool.map(frame, range(31))
    st, out = Deflicker(), []
    for f in raw:
        r = st.push(f, S, True)
        if r is not None:
            out.append(r)
    out.append(st.flush())
    a, b = flicker(raw), flicker(out)
    print(f"sfarfallio con camera lenta: grezzo {a:.2f}% dei pixel, dopo lo stabilizzatore {b:.2f}%")
    print("OK" if b < 0.05 else "TREMA: da correggere")
