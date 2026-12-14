"""LUCE DI SCENA per il Lupo base v2: il lupo prende la luce dello sfondo.
1) palette "giorno" (blu più chiaro e caldo, crema calda) aggiunta a quelle del lupo (il file base non cambia);
2) grade(): colore della luce sul corpo (moltiplica) + bordo di luce calda di 1 px sul lato del sole.
Le luci sono dati in LUCI. Uso: python3 -m characters.lupo_luce -> output/lupo_base/07_luce_scena.png
(confronto prima/dopo su porto giorno e tramonto, nessun video)."""
from __future__ import annotations

import numpy as np
from PIL import Image

from characters import lupo_walk as Lw
from characters.base import lupo_base_v2 as B

B.PALETTES["giorno"] = dict(fur=B._r("#1a2752", "#2a3d78", "#3e57a2", "#5a76c4", "#82a0e0"),
                            cream=B._r("#b29a80", "#d8bf9e", "#eedabb", "#f9ecd6", "#fffaee"))

# sole = direzione da cui arriva la luce (dx, dy sullo schermo); mul = colore della luce sul corpo;
# rim = colore del bordo illuminato, rim_a = quanto si vede
LUCI = {
    "giorno":   dict(palette="giorno", sole=(-1, -1), mul=(1.03, 1.0, 0.95), rim=(255, 244, 196), rim_a=0.55),
    "tramonto": dict(palette="giorno", sole=(-1, 0), mul=(0.92, 0.70, 0.62), rim=(255, 160, 80), rim_a=0.85),
    "notte":    dict(palette="notte", sole=(1, -1), mul=(0.80, 0.86, 1.05), rim=(150, 190, 255), rim_a=0.35),
}
# luci del video "Columbus" (PROVA 14/12/2026): si aggiungono, le tre sopra non cambiano.
# bagliore = (colore, forza, lato): luce calda di una lanterna che sale da un lato del corpo (si somma, non scurisce)
LUCI.update({
    "alba_mare":      dict(palette="giorno", sole=(-1, 0), mul=(1.03, 0.9, 0.86), rim=(255, 200, 150), rim_a=0.75),
    "tempesta":       dict(palette="notte", sole=(-1, -1), mul=(0.64, 0.7, 0.84), rim=(170, 190, 230), rim_a=0.3),
    "lampo":          dict(palette="notte", sole=(1, -1), mul=(1.18, 1.22, 1.35), rim=(255, 255, 255), rim_a=0.95),
    "notte_lanterna": dict(palette="notte", sole=(1, 0), mul=(0.66, 0.72, 0.94), rim=(255, 186, 104), rim_a=0.85,
                           bagliore=((255, 150, 60), 0.42, 1)),
})


def grade(rgb, alpha, luce):
    """Applica la luce di scena ai pixel del lupo (alpha). Restituisce una copia."""
    L = LUCI[luce]
    out = rgb.astype(np.float32)
    out[alpha] *= np.array(L["mul"], np.float32)
    dx, dy = L["sole"]
    # bordo verso il sole: pixel del lupo il cui vicino dalla parte del sole è sfondo
    nb = np.zeros_like(alpha)
    h, w = alpha.shape
    ys, xs = slice(max(0, dy), h + min(0, dy)), slice(max(0, dx), w + min(0, dx))
    yd, xd = slice(max(0, -dy), h + min(0, -dy)), slice(max(0, -dx), w + min(0, -dx))
    nb[ys, xs] = ~alpha[yd, xd]
    # salta il contorno nero: il bordo di luce sta sul primo pixel di colore dentro il contorno
    ink = np.all(rgb == np.array(B.COMMON["ink"]), axis=-1)
    rim = alpha & ~ink & _grow(nb & alpha, dx, dy)
    out[rim] = out[rim] * (1 - L["rim_a"]) + np.array(L["rim"], np.float32) * L["rim_a"]
    if "bagliore" in L and alpha.any():
        col, forza, lato = L["bagliore"]
        xs = np.nonzero(alpha.any(0))[0]
        u = np.clip((np.arange(w) - xs[0]) / max(1, xs[-1] - xs[0]), 0, 1)
        u = (u if lato > 0 else 1 - u) ** 2
        add = (alpha & ~ink)
        out[add] += (np.array(col, np.float32) * forza)[None, :] * u[np.nonzero(add)[1], None]
    return np.clip(out, 0, 255).astype(np.uint8)


def _grow(m, dx, dy):
    """m spostato di un pixel verso l'interno (lontano dal sole), unito a m."""
    h, w = m.shape
    g = m.copy()
    g[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)] |= m[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)]
    return g


def wolf(palette_name, k=1.0):
    """Lupo fermo di profilo sulla sua tela (rgb, alpha)."""
    Lw.K = k
    F = B.Fig(Lw.W, Lw.H, B.palette(palette_name, eyes="verde"))
    Lw.frame(0, amp=0.0, F=F, ground=False)
    return F.rgb, F.alpha


def paste(bg, rgb, alpha, x, gy):
    out = bg.copy()
    cx = x + 2
    yy, xx = np.mgrid[gy - 6:gy + 6, int(cx - 30):int(cx + 30)]
    sh = ((xx + 0.5 - cx) / 26) ** 2 + ((yy + 0.5 - gy) / 4.5) ** 2 < 1
    reg = out[gy - 6:gy + 6, int(cx - 30):int(cx + 30)]
    reg[sh] = (reg[sh] * np.array([0.55, 0.6, 0.75])).astype(np.uint8)
    ys, xs = np.nonzero(alpha)
    out[ys + gy - Lw.G, xs + int(round(x - Lw.X))] = rgb[ys, xs]
    return out


def main():
    panels = []
    for ora in ("giorno", "tramonto"):
        bg = np.array(Image.open(f"reference/sfondi/porto_v3_estate_{ora}.png").convert("RGB"))[1::3, 1::3]
        r0, a0 = wolf("notte")
        r1, a1 = wolf(LUCI[ora]["palette"])
        for rgb in (r0, grade(r1, a1, ora)):
            panels.append(paste(bg, rgb, a0 if rgb is r0 else a1, 180, 505)[320:540, 90:290])
    sheet = np.concatenate(panels, axis=1)
    path = "output/lupo_base/07_luce_scena.png"
    Image.fromarray(sheet).resize((sheet.shape[1] * 3, sheet.shape[0] * 3), Image.NEAREST).save(path)
    print(" ", path)


if __name__ == "__main__":
    main()
