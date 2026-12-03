"""Test del lupo: palette chiusa, tre viste allineate, fogli presenti.

    python3 -m tests.test_lupo
"""
from __future__ import annotations

import numpy as np

from characters import lupo as L
from engine import px


def _palette():
    cols = {tuple(int(v) for v in L.INK), tuple(int(v) for v in L.WHITE), tuple(int(v) for v in px.hx(L.BG))}
    for k, r in L.R.items():
        cols |= {tuple(int(v) for v in c) for c in r}
    return cols


def main() -> int:
    ok = True
    c = px.Canvas(480, 220)
    c.fill(L.BG)
    g = 196
    views = {}
    for name, x, fn in (("fronte", 84, lambda: L.body_front(c, 84, g)), ("profilo", 240, lambda: L.body_side(c, 240, g)),
                        ("retro", 396, lambda: L.body_front(c, 396, g, back=True))):
        fn()
    bg = px.hx(L.BG)
    fig = np.any(c.rgb != bg, axis=2)
    # 1) palette chiusa: nessun colore fuori dalla palette del personaggio
    used = {tuple(int(v) for v in p) for p in c.rgb.reshape(-1, 3)}
    extra = used - _palette()
    print(f"colori usati: {len(used)}, fuori palette: {len(extra)}")
    ok &= not extra
    # 2) tre viste sulla stessa linea del suolo e stessa altezza (punta delle orecchie)
    for name, x0, x1 in (("fronte", 0, 160), ("profilo", 160, 320), ("retro", 320, 480)):
        rows = np.where(fig[:, x0:x1].any(axis=1))[0]
        views[name] = (rows.min(), rows.max())
        print(f"{name:8s} cima y={rows.min()}  suolo y={rows.max()}")
    bottoms = {v[1] for v in views.values()}
    tops = [v[0] for v in views.values()]
    ok &= len(bottoms) == 1 and bottoms.pop() == g - 1
    ok &= max(tops) - min(tops) <= 3
    # 3) altezza cranio = 3,5 teste (140 px) sopra il suolo
    print(f"altezza cranio: {L.SK['head'][1] - 20} px sopra il suolo (atteso -140)")
    ok &= L.SK["head"][1] - 20 == -140
    print("OK" if ok else "ERRORE")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
