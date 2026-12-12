"""Santa Lucia: fotogrammi di controllo delle correzioni del 12/12 (niente video, si guarda e si approva).

python3 -m tools.santa_lucia_fix_frames [pezzo ...]  ->  output/santa_lucia/fix_<pezzo>.png
"""
from __future__ import annotations

import sys

from tools import santa_lucia_common as S

SHOTS = {"siracusa": [1.2, 4.5, 6.0, 9.5, 11.5], "leggende": [1.5, 4.0, 6.2, 9.0], "sole": [0.6, 2.6, 4.8],
         "palermo": [1.5, 3.65, 4.0, 6.5], "borgo": [0.0, 1.0, 2.0, 3.0, 4.2, 7.0], "venezia": [0.6, 1.6, 3.5], "mappa": [0.5, 2.5, 4.6], "finale": [1.2, 3.5, 6.2, 8.3, 9.6, 10.4, 10.9, 11.8, 12.95, 13.6]}


def main(names=None):
    import importlib
    for name in names or SHOTS:
        mod = importlib.import_module(f"tools.santa_lucia_{name}")
        spec = getattr(mod, "SPEC", None)
        if name == "borgo":
            spec, ov = mod.shifted(mod.SPEC, mod.OFF), mod.overlay8
        else:
            ov = mod.overlay
        fr = getattr(mod, "frames", None)
        shots = S.still_frames(spec, SHOTS[name], ov, frames=fr)
        S.stills(f"output/santa_lucia/fix_{name}.png", shots, cols=len(shots), label=f"Correzioni 12/12: {name}")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
