"""VISTA DI 3/4 del Lupo base v2 (muso verso destra, a metà tra davanti e profilo) + bocca che parla.
Serve per far GIRARE il lupo (profilo -> 3/4 -> davanti) e per farlo parlare.
Disegnata in codice come le altre viste (forme ridisegnate, niente bitmap); il lato lontano della faccia è
"schiacciato" ridisegnando con le coordinate compresse (squash), come rotated() per la testa inclinata.
Uso: python3 -m characters.lupo_34 -> output/lupo_base/08_tre_quarti.png"""
from __future__ import annotations

from contextlib import contextmanager

import numpy as np
from PIL import Image

from characters.base import lupo_base_v2 as B
from characters.lupo_pose import draw_front

# bocca che parla: 0 = chiusa, 1 = mezza, 2 = aperta (davanti: forme già esistenti della base)
TALK_FRONT = ("smirk", "o", "laugh")


@contextmanager
def squash(F, cx, sx):
    """Dentro il blocco le forme risultano strette di sx in orizzontale attorno a cx (lato lontano di scorcio)."""
    X = F.X
    F.X = cx + (X - cx) / sx
    try:
        yield
    finally:
        F.X = X


def mouth_34(F, x, y, k, open_=0):
    """Bocca di 3/4: chiusa = sorrisetto; mezza/aperta = bocca scura con lingua, più alta quando è aperta."""
    w = max(1.2, 1.5 * k)
    if open_ == 0:
        B.line(F, B.bez([(x + 31 * k, y + 8.5 * k), (x + 21 * k, y + 12.5 * k), (x + 8 * k, y + 8 * k)]), w)
        B.line(F, [(x + 8 * k, y + 8 * k), (x + 6.5 * k, y + 5.4 * k)], w * 0.8)
        return
    h = 4.4 if open_ == 1 else 6.5
    m = B.poly(F, np.vstack([B.bez([(x + 9 * k, y + 8 * k), (x + 20 * k, y + 10 * k), (x + 31 * k, y + 8.5 * k)], 10),
                             B.bez([(x + 31 * k, y + 8.5 * k), (x + 22 * k, y + (10 + 2 * h) * k), (x + 9 * k, y + 8 * k)], 10)]))
    F.rgb[m] = F.P["mouth"][1]
    tg = B.oval(F, x + 20 * k, y + (9 + 2 * h) * k, 6 * k, (1.2 + h * 0.5) * k) & m
    F.rgb[tg] = F.P["tongue"][2]
    F.rgb[B._edge(m)] = F.P["ink"]
    F.alpha |= m


def head_34(F, x, y, k, e=None, talk=0):
    """Testa di 3/4 (muso a destra). (x, y) = centro del cranio, k già moltiplicato per HS."""
    e = e or B.EXPR["sicuro"]
    ea = e.get("ears", 4)
    with squash(F, x + 15 * k, 0.75):                   # orecchio lontano, di scorcio e più scuro
        B.ear(F, x + 15 * k, y - 14 * k, k, 1, ea, dim=-0.12)
    B.ear(F, x - 10 * k, y - 14 * k, k, -1, ea + 4)
    sk = B.oval(F, x, y, 23.5 * k, 21 * k)
    near = [176, 196, 216]                              # basette del lato vicino (come la v2, punte all'insù)
    ch = B.spikes(F, x, y, 23.5 * k, 21 * k, near, [7.5 * k, 9 * k, 7.5 * k], hw=10, curl=-18, mirror=False)
    top = B.spikes(F, x, y, 23.5 * k, 21 * k, [-114, -96, -78], [4.5 * k, 6.5 * k, 4.5 * k], hw=10, curl=-8, mirror=False)
    tuft = top & ~B.oval(F, x, y + 1 * k, 22.5 * k, 18.5 * k)
    muz = B.oval(F, x + 19 * k, y + 5.5 * k, 14 * k, 8 * k, ang=-6)        # muso che sporge a destra
    hm = sk | ch | top | muz | B.oval(F, x - 2 * k, y + 4 * k, 25 * k, 17 * k)
    cream = (B.oval(F, x + 3 * k, y + 9 * k, 20 * k, 12.5 * k) | B.oval(F, x - 12 * k, y + 7 * k, 11 * k, 9 * k) |
             B.oval(F, x + 15 * k, y + 7 * k, 8 * k, 8 * k) | (muz & (F.Y > y + 4 * k)) | (ch & (F.Y > y + 2 * k)))
    # striscia blu sul dorso del naso (come la vista davanti), spostata verso il muso
    cream &= ~B.poly(F, [(x + 1 * k, y - 9 * k), (x + 9 * k, y - 9 * k), (x + 30 * k, y + 1 * k), (x + 30 * k, y + 4 * k), (x + 6 * k, y + 2 * k)])
    B.layer(F, hm, [(None, "fur"), (cream & hm, "cream"), (tuft, "cream", -0.3)], blur=9 * k)
    # naso in punta al muso
    nx, ny = x + 31 * k, y + 2.5 * k
    nm = B.oval(F, nx, ny, 5 * k, 3.8 * k) | B.poly(F, [(nx - 4.4 * k, ny - 1 * k), (nx + 4 * k, ny - 1 * k), (nx - 0.5 * k, ny + 4.2 * k)])
    B.layer(F, nm, [(None, "dark")], v=np.clip(0.9 - (F.Y - (ny - 3.2 * k)) / (8 * k), 0, 1), fur=False)
    B.dot(F, nx - 2.4 * k, ny - 2.2 * k, F.P["white"][2], max(1, int(round(1.5 * k))))
    mouth_34(F, x, y, k, talk)
    modes = e.get("eyes", "open")
    modes = (modes, modes) if isinstance(modes, str) else modes
    br = e.get("brow", (0, 0, 0))
    e2 = dict(e, look=(0.35, e.get("look", (0, 0))[1]))      # sguardo verso dove guarda il muso
    ex, ey = x - 5 * k, y - 2.5 * k                            # occhio vicino
    B.eye(F, ex, ey, k, -1, modes[0], e2)
    B.brow(F, ex, ey, k, -1, br[0], br[1], br[2])
    fx = x + 12.5 * k                                          # occhio lontano, stretto di scorcio
    with squash(F, fx, 0.62):
        B.eye(F, fx, ey, k, 1, modes[1], e2)
        B.brow(F, fx, ey, k, 1, br[0] + e.get("brow_r", 0), br[1], br[2])


def body_34(F, x, g, k=1.0, arms=((75, -10, "mitt"), (75, -10, "mitt")), expr="sicuro", talk=0, yo=0):
    """Lupo intero di 3/4. arms = (braccio vicino, braccio lontano) come spec di draw_arm (a1, a2, tipo).
    yo = spostamento in pixel della parte alta (respiro)."""
    e = B.EXPR[expr] if isinstance(expr, str) else expr
    B.tail(F, [(x - 6 * k, g - 37 * k), (x - 38 * k, g - 24 * k), (x - 54 * k, g - 58 * k), (x - 30 * k, g - 80 * k)], k)
    B.draw_arm(F, x - 2 * k, g - yo, k, 1, arms[1], dim=-0.16)      # braccio lontano, dietro al corpo
    m = B.oval(F, x + 1 * k, g - 62 * k, 17.5 * k, 20 * k) | B.oval(F, x + 2 * k, g - 46 * k, 21 * k, 17 * k)
    m |= B.oval(F, x, g - 75 * k, 17 * k, 8.5 * k)
    for lx, fw in ((-8, 1.0), (11, 0.9)):                                # gamba vicina e lontana, piedi verso destra
        m |= B.tube(F, [(x + (lx + 1) * k, g - 36 * k), (x + lx * k, g - 21 * k), (x + lx * k, g - 9 * k)],
                    [10.5 * k * fw, 9 * k * fw, 7.6 * k * fw])[0]
        m |= B.oval(F, x + (lx + 4) * k, g - 5 * k, 12 * k * fw, 5.8 * k) & (F.Y < g)
    m = (B._blur(B._blur(m.astype(np.float32), 3 * k), 3 * k) > 0.44) & (F.Y < g)
    m &= ~B.poly(F, [(x - 1 * k, g + 1), (x + 1.5 * k, g - 24 * k), (x + 3.5 * k, g - 24 * k), (x + 6 * k, g + 1)])
    cream = (B.oval(F, x + 7 * k, g - 48 * k, 13 * k, 20 * k) | B.oval(F, x + 6 * k, g - 70 * k, 10 * k, 7 * k)) & m
    B.layer(F, m, [(None, "fur"), (cream, "cream")], blur=8 * k)
    for lx in (-8, 11):
        for d in (-3, 1, 5):
            B.line(F, [(x + (lx + 6 + d) * k, g - 4.5 * k), (x + (lx + 6 + d) * k, g - 1.2 * k)], max(1, 0.9 * k))
    head_34(F, x + 1 * k, g + B.HEAD_Y * k - yo, k * B.HS, e, talk)
    y = g + (B.NECK_Y + 2) * k - yo
    band = B.poly(F, [(x - 14 * k, y - 4 * k), (x + 4 * k, y - 1.5 * k), (x + 17 * k, y - 4 * k), (x + 16 * k, y + 2.5 * k),
                      (x + 4 * k, y + 5 * k), (x - 13 * k, y + 2.5 * k)])
    band |= B.poly(F, np.vstack([B.bez([(x - 11 * k, y), (x - 2 * k, y + 10 * k), (x + 6 * k, y + 19 * k)], 8),
                                 B.bez([(x + 6 * k, y + 19 * k), (x + 12 * k, y + 10 * k), (x + 16 * k, y)], 8)]))
    B.layer(F, band, [(None, "red")], blur=4 * k, fur=False)
    B.line(F, [(x - 4 * k, y + 4.5 * k), (x + 6 * k, y + 13 * k)], max(1, 0.8 * k), F.P["red"][1])
    B.draw_arm(F, x + 4 * k, g - yo, k, -1, arms[0])                  # braccio vicino, davanti


def main():
    P = B.palette("notte", eyes="verde")
    F = B.Fig(480, 250, P)
    G, K = 238, 1.2
    B.body_side(F, 80, G, K)
    body_34(F, 245, G, K)
    draw_front(F, 400, G, K, {"arm_l": 75, "forearm_l": -10, "arm_r": -75, "forearm_r": 10})
    top = F.rgb
    # bocche che parlano: 3/4 e davanti (chiusa, mezza, aperta)
    H = B.Fig(480, 120, P)
    for i in range(3):
        head_34(H, 34 + i * 74, 72, K * 0.9, talk=i)
    for i, kind in enumerate(TALK_FRONT):
        B.head(H, 282 + i * 72, 72, K * 0.95, dict(B.EXPR["sicuro"], mouth=kind))
    sheet = np.concatenate([top, H.rgb], axis=0)
    path = "output/lupo_base/08_tre_quarti.png"
    Image.fromarray(sheet).resize((sheet.shape[1] * 4, sheet.shape[0] * 4), Image.NEAREST).save(path)
    print(" ", path)


if __name__ == "__main__":
    main()
