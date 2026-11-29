"""Pixel stabili nel mondo 3D: 1 s di camera lenta, conta i pixel che fanno A->B->A
(il "formicolio"). Uso: python3 -m tests.jitter3d [luogo] [look]"""
from __future__ import annotations

import sys

import numpy as np

from engine.web3d import frames
from tests.test_jitter import flicker_count

if __name__ == "__main__":
    place = sys.argv[1] if len(sys.argv) > 1 else "lookdev"
    look = sys.argv[2] if len(sys.argv) > 2 else "B"
    pd = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    fr = list(frames({"place": place, "look": look, "width": 360, "height": 640, "postDither": pd},
                     [1.0 + i / 30 for i in range(31)]))
    f = flicker_count(fr)
    from engine.stabilize import Deflicker
    st, out = Deflicker(), []
    for x in fr:
        o = st.push(x, None, True)
        if o is not None:
            out.append(o)
    out.append(st.flush())
    print(f"   con stabilizzatore: {flicker_count(out)} pixel che oscillano")
    changes = sum(int(np.any(fr[i] != fr[i + 1], -1).sum()) for i in range(30))
    print(f"[{place}/{look}] pixel che oscillano in 1 s: {f} su {changes} cambi ({100 * f / max(changes, 1):.1f}%), "
          f"{100 * f / (360 * 640 * 29):.3f}% dei pixel")
