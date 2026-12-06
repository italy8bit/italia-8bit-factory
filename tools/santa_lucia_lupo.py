"""Il LUPO V2 per il video Santa Lucia: pose delle 8 scene (zampe e gambe nuove della progettazione 2D/2.5D)
e due oggetti in mano (carota per l'asinello, cucchiaio di cuccìa). Il disegno base non si tocca: si usano
solo le funzioni pubbliche di `lupo_mani` (davanti, 3/4) e gli oggetti si aggiungono da fuori come `prop_handle`.

Uso di prova: python3 -m tools.santa_lucia_lupo  -> output/santa_lucia/lupo_pose.png
"""
from __future__ import annotations

import numpy as np
from PIL import Image

from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters.base import lupo_base_v2 as B

Arm = M.Arm
H1 = 160.0                                # altezza in pixel del lupo a k = 1 (come nel paesello)


def _ramps(F):
    F.P.setdefault("carota", B._r("#5a1e08", "#a83c0e", "#e0661a", "#f6923a", "#ffc070"))
    F.P.setdefault("ciuffo", B._r("#123a14", "#1f6a22", "#3c9a30", "#6cc040", "#a8e070"))
    F.P.setdefault("wood", B._r("#3a1e10", "#5e3418", "#8a5426", "#b07636", "#d09a52"))
    F.P.setdefault("latta", B._r("#3a3a48", "#6c6c7c", "#a4a4b4", "#d0d0dc", "#f4f4fa"))
    F.P.setdefault("cuccia", B._r("#6a4a20", "#a87c3c", "#d8b070", "#f0d8a0", "#fff4d8"))


def prop_carota(F, x, y, k):
    """Carota per l'asinello, tenuta per il ciuffo: punta in alto a destra (la porge)."""
    _ramps(F)
    m = B.tube(F, [(x, y + 2 * k), (x + 9 * k, y - 12 * k), (x + 15 * k, y - 22 * k)], [4.2 * k, 3.0 * k, 0.9 * k])[0]
    B.layer(F, m, [(None, "carota")], blur=2 * k, fur=False)
    for dx, dy in ((-5, 7), (-1, 9), (-7, 3)):
        lf = B.tube(F, [(x, y + 2 * k), (x + dx * k, y + dy * k)], [1.6 * k, 0.8 * k])[0]
        B.layer(F, lf, [(None, "ciuffo")], blur=1 * k, fur=False)


def prop_cucchiaio(F, x, y, k):
    """Cucchiaio di legno con la cuccìa (chicchi di grano bolliti, crema): la paletta in alto, verso la bocca."""
    _ramps(F)
    m = B.tube(F, [(x, y + 8 * k), (x, y - 12 * k)], [1.5 * k, 1.5 * k])[0]
    B.layer(F, m, [(None, "wood")], blur=1 * k, fur=False)
    b = B.oval(F, x, y - 16 * k, 4.6 * k, 3.4 * k)
    B.layer(F, b, [(None, "wood")], blur=1.5 * k, fur=False)
    c = B.oval(F, x, y - 17.5 * k, 3.8 * k, 2.2 * k)
    B.layer(F, c, [(None, "cuccia")], blur=1 * k, fur=False)


RIPOSO = M.POSES["riposo"][0]
# (vista, braccia, espressione, inclinazione della testa)
POSE = {
    # 1 HOOK: spunta dal davanzale e zittisce: zampa aperta davanti al petto, sotto il muso (il viso resta libero)
    "zitto": ("front", (RIPOSO, Arm(-60, -118, "palmo", front=True)), dict(B.EXPR["occhiolino"], mouth="o"), -6),
    # 2 la piazza: ta-dà, presenta la festa
    "tada": ("front", M.POSES["ta-da"] if "ta-da" in M.POSES else (Arm(30, 10, "aperta"), Arm(30, 10, "aperta")), "risata", 0),
    # 3 Siracusa: indica la lampada (3/4, muso a destra)
    "indica": ("34", M.POSES_34["indica avanti"], "sicuro", 0),
    # 4 la lampada: guarda su, stupito, zampa sul fianco
    "stupito": ("34", M.POSES_34["zampa sul fianco"], "sorpreso", 0),
    # 5 il Nord: porge la carota all'asinello
    "carota": ("34", (Arm(150, 12, "presa", roll=45, prop=prop_carota), M.POSES_34["riposo"][1]), "risata", 0),
    # 6 il porto: assaggia la cuccìa
    "cuccia": ("34", (Arm(70, 120, "presa", f2=0.8, prop=prop_cucchiaio), M.POSES_34["riposo"][1]), "occhiolino", 0),
    # 8 LOOP: occhiolino e saluto
    "occhiolino": ("front", M.POSES["saluto"], "occhiolino", 0),
}


def draw(F, x, g, k, name):
    view, arms, expr, tilt = POSE[name]
    if isinstance(expr, dict):                 # espressione su misura: registrata con un nome (EXPR vuole un nome)
        B.EXPR.setdefault("_sl_" + name, expr)
        expr = "_sl_" + name
    if view == "front":
        M.draw_front(F, x, g, k, arms, expr=expr, tilt=tilt)
    else:
        M.draw_34(F, x, g, k, arms, expr=expr)


def sprite(name, k, light="notte", eyes="verde"):
    """Lupo disegnato alla sua scala k (mai ingrandito), con la luce della scena: (rgb, alpha, X, G)."""
    pal = B.palette(LU.LUCI[light]["palette"], eyes=eyes)
    Wc, Hc = int(170 * k) + 60, int(200 * k) + 40
    X, G = Wc // 2, Hc - 10
    F = B.Fig(Wc, Hc, pal)
    draw(F, X, G, k, name)
    rgb = LU.grade(F.rgb, F.alpha, light)
    return rgb, F.alpha, X, G


def paste(out, spr, fx, fy, clip_y=None):
    """Incolla il lupo a pixel interi con i piedi (X, G) in (fx, fy). clip_y: righe sotto clip_y nascoste (davanzale)."""
    rgb, a, X, G = spr
    ys, xs = np.nonzero(a)
    tx, ty = xs + int(fx) - X, ys + int(fy) - G
    H, W = out.shape[:2]
    ok = (tx >= 0) & (tx < W) & (ty >= 0) & (ty < H)
    if clip_y is not None:
        ok &= ty < clip_y
    out[ty[ok], tx[ok]] = rgb[ys[ok], xs[ok]]
    return ys.min() + int(fy) - G, xs.min() + int(fx) - X, xs.max() + int(fx) - X   # cima della testa, x min, x max


if __name__ == "__main__":
    from pathlib import Path
    names = list(POSE)
    cells = []
    for n in names:
        rgb, a, X, G = sprite(n, 1.0, "notte")
        c = np.full((240, 220, 3), (60, 64, 90), np.uint8)
        paste(c, (rgb, a, X, G), 110, 225)
        cells.append(c)
    Path("output/santa_lucia").mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.concatenate(cells, 1)).resize((220 * len(cells) * 2, 480), Image.NEAREST).save("output/santa_lucia/lupo_pose.png")
    print("output/santa_lucia/lupo_pose.png")
