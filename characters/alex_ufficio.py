"""ALEX DIPENDENTE (PROVA, 25/12/2026): accessori sopra il disegno approvato di Alex, che NON cambia.

draw(F, x, g, k, vista, cose={"cartellino", "febbre", "coperta", "lettera"}, braccia=(sin, des), **kw di alex.draw)
- cartellino: tesserino bianco appeso al petto; - febbre: termometro in bocca, borsa del ghiaccio, guance rosse;
- coperta: plaid a quadri sulle spalle (sotto la testa e il foulard); - lettera: busta nella zampa "presa" (dimissioni).
Vista "davanti" (le altre viste: solo Alex).
"""
from __future__ import annotations

import numpy as np

from characters import alex as A
from characters import alex_costumi as CO
from characters import lupo_mani as M
from characters.base import lupo_base_v2 as B

RAMPE = dict(carta=B._r("#b0a48c", "#dcd2ba", "#f6f0de", "#fffcf2"), ghiaccio=B._r("#2a5a90", "#4a8ac4", "#7cb8e4", "#b8e0f8"),
             plaid=B._r("#6a1c18", "#a43024", "#cc4a30", "#e87850"), vetro=B._r("#8aa8b4", "#c4dce4", "#eef8fa", "#ffffff"),
             oro=B._r("#6a4004", "#a8700c", "#e0a81c", "#f8d040"))


def _lay(F, m, r, v=None, blur=1.5):
    B.layer(F, m, [(None, r)], blur=blur, fur=False, v=v)


def _rect(F, cx, cy, w, h):
    return (np.abs(F.X - cx) <= w / 2) & (np.abs(F.Y - cy) <= h / 2)


def busta(F, x, y, k):
    m = _rect(F, x + 2 * k, y - 9 * k, 27 * k, 18 * k)
    _lay(F, m, "carta", np.full(F.X.shape, 0.72, np.float32))
    for s in (-1, 1):
        ln = B.tube(F, [(x + 2 * k + s * 12.5 * k, y - 17 * k), (x + 2 * k, y - 8.5 * k)], [0.5 * k, 0.5 * k])[0]
        F.rgb[ln & m] = F.P["carta"][0]
    F.rgb[B.oval(F, x + 2 * k, y - 8 * k, 2.2 * k, 2.2 * k)] = (196, 38, 31)


def draw(F, x, g, k, vista="davanti", cose=(), braccia=None, opzioni=None, **kw):
    for n, r in RAMPE.items():
        F.P.setdefault(n, r)
    cose, o = set(cose), dict(opzioni or {})
    if vista == "davanti":
        sx, dx = braccia or (M.RIPOSO, M.RIPOSO)
        if "lettera" in cose:
            dx = M.Arm(20, -95, "presa", f2=0.8, prop=busta)
        o.setdefault("braccio sinistro", sx)
        o.setdefault("braccio destro", dx)
    elif braccia:
        o.setdefault("braccio vicino", braccia[0])
        o.setdefault("braccio lontano", braccia[1])
    if vista != "davanti":
        return A.draw(F, x, g, k, vista, opzioni=o, **kw)
    nomi = [n for n, _, _ in A.STRATI[vista]]
    testa = set(nomi[nomi.index("orecchio sinistro"):])
    c = A.draw(F, x, g, k, vista, opzioni=o, solo=set(nomi) - testa, **kw)
    if "coperta" in cose:                                   # plaid: ovale sulle spalle, aperto davanti, a quadri
        m = B.oval(F, x, g - 48 * k, 31 * k, 33 * k) & (F.Y > g - 80 * k) & (F.Y < g - 20 * k)
        m &= ~((np.abs(F.X - x) < (F.Y - (g - 68 * k)) * 0.16) & (F.Y > g - 68 * k))
        v = np.clip(0.8 - (F.X - x + 30 * k) / (90 * k), 0, 1)
        _lay(F, m, "plaid", v, 3 * k)
        u1, u2 = ((F.X - x) / k) % 13, ((F.Y - g) / k) % 13
        F.rgb[m & (u1 < 2.2)] = (F.rgb[m & (u1 < 2.2)] * 0.55 + np.array([246, 226, 180]) * 0.45).astype(np.uint8)
        F.rgb[m & (u2 < 2.2)] = (F.rgb[m & (u2 < 2.2)] * 0.7 + np.array([20, 30, 60]) * 0.3).astype(np.uint8)
    A.draw(F, x, g, k, vista, opzioni=o, solo=testa, **kw)
    if "cartellino" in cose and "coperta" not in cose:
        cx, cy = x + 11.5 * k, g - 55 * k
        _lay(F, _rect(F, cx, cy, 10 * k, 12.5 * k), "carta", np.full(F.X.shape, 0.75, np.float32))
        F.rgb[_rect(F, cx, cy - 1.6 * k, 5 * k, 5 * k)] = (52, 104, 190)
        F.rgb[_rect(F, cx, cy + 3.6 * k, 6 * k, 1.2 * k)] = (120, 110, 100)
        _lay(F, _rect(F, cx, cy - 7 * k, 3.4 * k, 2.6 * k), "oro", np.full(F.X.shape, 0.6, np.float32), 0.6)
    if "febbre" in cose:
        hx, hy, hk = A._head_xy(c)
        with c.under("testa"):
            for s in (-1, 1):
                m = B.oval(F, hx + s * 17 * hk, hy + 8 * hk, 5 * hk, 3 * hk) & (((F.X.astype(int) + F.Y.astype(int)) % 2) == 0)
                F.rgb[m] = (232, 84, 70)
            a, b = (hx + 5 * hk, hy + 15 * hk), (hx + 23 * hk, hy + 9 * hk)              # termometro
            _lay(F, B.tube(F, [a, b], [1.9 * hk, 1.9 * hk])[0], "vetro", np.full(F.X.shape, 0.7, np.float32), hk)
            F.rgb[B.tube(F, [a, (hx + 19 * hk, hy + 10.3 * hk)], [0.7 * hk, 0.7 * hk])[0]] = (220, 40, 30)
            sac = B.oval(F, hx, hy - 24 * hk, 12.5 * hk, 7.5 * hk) | B.oval(F, hx - 2 * hk, hy - 21 * hk, 14 * hk, 5 * hk)
            _lay(F, sac, "ghiaccio", None, 3 * hk)                                       # borsa del ghiaccio
            _lay(F, _rect(F, hx, hy - 32.5 * hk, 8 * hk, 3.4 * hk), "carta", np.full(F.X.shape, 0.6, np.float32), hk)
    return c


if __name__ == "__main__":
    from PIL import Image
    prove = [({"cartellino"}, "sicuro", None), ({"febbre", "coperta"}, "preoccupato", None), ({"lettera", "cartellino"}, "determinato", None)]
    out = []
    for cose, e, br in prove:
        F = B.Fig(150, 190, B.palette("notte", eyes="verde"))
        F.rgb[:] = (246, 236, 210)
        draw(F, 75, 182, 1.05, "davanti", cose, br, expr=e)
        out.append(F.rgb.copy())
    im = Image.fromarray(np.concatenate(out, 1))
    im.resize((im.width * 3, im.height * 3), 0).save("output/azienda/02_alex_accessori.png")
