"""PROVA ESTETICA (non è ancora il sistema vestiti): lupo legionario davanti e di profilo, pezzi disegnati sopra il lupo nudo.
Uso: python3 -m characters.outfit_prova -> output/lupo_outfit/00_prova_legionario.png"""
from __future__ import annotations
import math
import numpy as np
from PIL import Image
from characters.base import lupo_base_v2 as B
from characters import lupo_mani as M, lupo_gambe as G

def ramps(F):
    F.P["steel"] = B._r("#3e4a5e", "#6b7c93", "#9fb0c4", "#cfdbe8", "#f2f7fb")
    F.P["gold"] = B._r("#6e4a10", "#a8761c", "#d9a62e", "#f0c850", "#fbe69a")
    F.P["redc"] = B._r("#5a1410", "#8e2118", "#c0392b", "#e0533e", "#f2806a")
    F.P["leath"] = B._r("#2a160c", "#4a2a16", "#6e4222", "#905a30", "#b07a48")
    F.P["wood"] = B._r("#3a1e10", "#5e3418", "#8a5426", "#b07636", "#d09a52")

def lay(F, m, ramp, blur=3.0, **kw):
    B.layer(F, m, [(None, ramp)], blur=blur, fur=False, **kw)

def lines(F, pts_list, w, col):
    for pts in pts_list:
        B.line(F, pts, w, col)

def spear(F, a, b, k, tipw=1):
    m = B.tube(F, [a, b], [1.7 * k, 1.7 * k])[0]
    lay(F, m, "wood", 2 * k)
    d = np.array(b) - np.array(a); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]])
    p0 = np.array(b)
    tip = B.poly(F, [tuple(p0 + n * 3.4 * k), tuple(p0 + d * 12 * k), tuple(p0 - n * 3.4 * k), tuple(p0 - d * 1 * k)])
    lay(F, tip, "steel", 2 * k)

def crest(F, cx, cy, rx, ry, kh, tilt=0):
    top = B.oval(F, cx, cy, rx * kh, ry * kh, ang=tilt)
    top &= (F.Y < cy + ry * 0.75 * kh)
    lay(F, top, "redc", 3 * kh)
    for i in range(-5, 6):
        x0 = cx + i * rx * 0.17 * kh
        B.line(F, [(x0, cy - ry * kh * 0.2), (x0 + i * 0.6 * kh, cy + ry * 0.3 * kh)], max(1, 0.8 * kh), F.P["redc"][0])

def front(F, x, g, k):
    ramps(F)
    keep = B.ear
    B.ear = lambda *a, **kw: None                       # le orecchie stanno sotto l'elmo
    try:
        G.body_front(F, x, g, k, M.POSES["riposo"])
    finally:
        B.ear = keep
    # corazza a fasce
    tor = (B.oval(F, x, g - 62 * k, 19.5 * k, 21 * k) | B.oval(F, x, g - 75 * k, 20 * k, 8.5 * k)) & (F.Y > g - 82 * k) & (F.Y < g - 44 * k) & (abs(F.X - x) < 16.5 * k)
    lay(F, tor, "steel", 5 * k)
    for yy in range(0, 6):
        y = g - (78 - yy * 6.2) * k
        B.line(F, [(x - 16 * k, y), (x + 16 * k, y)], max(1, 0.9 * k), F.P["steel"][0])
    for yy in (1, 3):
        for dx in (-9, 9):
            B.dot(F, x + dx * k, g - (75 - yy * 6.2) * k, F.P["gold"][3], max(1, int(round(1.4 * k))))
    B.line(F, [(x, g - 80 * k), (x, g - 46 * k)], max(1, 0.9 * k), F.P["steel"][1])
    # spalline + maniche rosse
    for s in (-1, 1):
        sh = B.oval(F, x + s * 18.5 * k, g - 72 * k, 9 * k, 7 * k)
        lay(F, sh, "steel", 3 * k)
        for dy in (-2, 2):
            B.line(F, [(x + s * 11 * k, g - (72 - dy) * k), (x + s * 26 * k, g - (72 - dy) * k + 2 * k)], max(1, 0.8 * k), F.P["steel"][1])
        sl = B.oval(F, x + s * 21.5 * k, g - 63 * k, 6.5 * k, 4.5 * k, ang=s * 60)
        lay(F, sl, "redc", 3 * k)
    # cintura e gonnellino
    pt = np.zeros(F.X.shape, bool)
    for i in range(-5, 6):
        cx = x + i * 3.2 * k
        pt |= B.poly(F, [(cx - 1.55 * k, g - 44 * k), (cx + 1.55 * k, g - 44 * k), (cx + 1.5 * k, g - 28 * k), (cx - 1.5 * k, g - 28 * k)])
    lay(F, pt, "redc", 2 * k)
    for i in range(-5, 6):
        B.line(F, [(x + i * 3.2 * k + 1.6 * k, g - 44 * k), (x + i * 3.2 * k + 1.6 * k, g - 28 * k)], max(1, 0.7 * k), F.P["redc"][0])
    bt = B.poly(F, [(x - 18 * k, g - 47 * k), (x + 18 * k, g - 47 * k), (x + 18 * k, g - 43 * k), (x - 18 * k, g - 43 * k)])
    lay(F, bt, "leath", 2 * k)
    lay(F, B.oval(F, x, g - 45 * k, 3.4 * k, 3 * k), "gold", 1.5 * k)
    # elmo
    kh, hy = k * B.HS, g + B.HEAD_Y * k
    dome = B.oval(F, x, hy - 9 * kh, 25 * kh, 22.5 * kh) & (F.Y < hy - 10 * kh)
    lay(F, dome, "steel", 5 * kh)
    for s in (-1, 1):
        ck = B.poly(F, [(x + s * 20 * kh, hy - 10.5 * kh), (x + s * 26 * kh, hy - 8 * kh), (x + s * 25 * kh, hy + 4 * kh),
                        (x + s * 21 * kh, hy + 9 * kh), (x + s * 19 * kh, hy + 1 * kh)])
        lay(F, ck, "steel", 3 * kh)
        B.line(F, [(x + s * 25 * kh, hy - 8 * kh), (x + s * 25 * kh, hy + 4 * kh), (x + s * 21 * kh, hy + 9 * kh)], max(1, 0.9 * kh), F.P["gold"][2])
    B.line(F, [(x - 25 * kh, hy - 10.5 * kh), (x + 25 * kh, hy - 10.5 * kh)], max(1.5, 1.4 * kh), F.P["gold"][2])
    crest(F, x, hy - 32 * kh, 22, 12, kh)
    lay(F, B.poly(F, [(x - 1.5 * kh, hy - 32 * kh), (x + 1.5 * kh, hy - 32 * kh), (x + 3 * kh, hy - 22 * kh), (x - 3 * kh, hy - 22 * kh)]), "steel", 1)
    # scudo e lancia
    sx, sy = x + 31 * k, g - 58 * k
    shield = B.poly(F, [(sx - 11 * k, sy - 30 * k), (sx + 11 * k, sy - 30 * k), (sx + 11 * k, sy + 30 * k), (sx - 11 * k, sy + 30 * k)])
    lay(F, shield, "redc", 3 * k)
    wing = B.poly(F, [(sx, sy - 22 * k), (sx + 6 * k, sy - 4 * k), (sx, sy + 22 * k), (sx - 6 * k, sy - 4 * k)])
    lay(F, wing, "gold", 2 * k)
    lay(F, B.oval(F, sx, sy, 4.4 * k, 4.4 * k), "steel", 1.5 * k)
    lines(F, [[(sx - 11 * k, sy - 30 * k), (sx + 11 * k, sy - 30 * k), (sx + 11 * k, sy + 30 * k), (sx - 11 * k, sy + 30 * k), (sx - 11 * k, sy - 30 * k)]], max(1, 1.2 * k), F.P["gold"][1])
    spear(F, (x - 37 * k, g - 2 * k), (x - 46 * k, g - 106 * k), k)

def side(F, x, g, k):
    ramps(F)
    # scudo dietro la schiena (si disegna prima del lupo)
    lay(F, B.poly(F, [(x - 20 * k, g - 86 * k), (x - 2 * k, g - 86 * k), (x - 2 * k, g - 22 * k), (x - 20 * k, g - 22 * k)]), "leath", 3 * k)
    keep = B.ear
    B.ear = lambda *a, **kw: None
    try:
        G.body_side(F, x, g, k, M.POSES_SIDE["riposo"])
    finally:
        B.ear = keep
    tor = (B.oval(F, x, g - 62 * k, 15.5 * k, 21 * k) | B.oval(F, x + 1 * k, g - 75 * k, 13.5 * k, 9 * k)) & (F.Y > g - 82 * k) & (F.Y < g - 44 * k)
    lay(F, tor, "steel", 5 * k)
    for yy in range(0, 6):
        y = g - (78 - yy * 6.2) * k
        B.line(F, [(x - 14 * k, y), (x + 14 * k, y + 1 * k)], max(1, 0.9 * k), F.P["steel"][0])
    for yy in (1, 3):
        B.dot(F, x + 3 * k, g - (75 - yy * 6.2) * k, F.P["gold"][3], max(1, int(round(1.4 * k))))
    pt = np.zeros(F.X.shape, bool)
    for i in range(0, 5):
        cx = x - 10 * k + i * 5.2 * k
        pt |= B.poly(F, [(cx - 2.4 * k, g - 44 * k), (cx + 2.4 * k, g - 44 * k), (cx + 2.2 * k, g - 27 * k), (cx - 2.2 * k, g - 27 * k)])
    lay(F, pt, "redc", 2 * k)
    for i in range(0, 5):
        B.line(F, [(x - 10 * k + i * 5.2 * k + 2.4 * k, g - 44 * k), (x - 10 * k + i * 5.2 * k + 2.4 * k, g - 27 * k)], max(1, 0.7 * k), F.P["redc"][0])
    lay(F, B.poly(F, [(x - 15 * k, g - 47 * k), (x + 15 * k, g - 47 * k), (x + 15 * k, g - 43 * k), (x - 15 * k, g - 43 * k)]), "leath", 2 * k)
    sh = B.oval(F, x + 1 * k, g - 72 * k, 9 * k, 8 * k)
    lay(F, sh, "steel", 3 * k)
    lay(F, B.oval(F, x + 3 * k, g - 63 * k, 5.5 * k, 4.5 * k), "redc", 3 * k)
    kh, hx, hy = k * B.HS, x + 1 * k, g + B.HEAD_Y * k
    dome = B.oval(F, hx - 2 * kh, hy - 9 * kh, 24 * kh, 22.5 * kh) & (F.Y < hy - 10 * kh)
    dome |= B.oval(F, hx - 2 * kh, hy - 2 * kh, 24 * kh, 20 * kh) & (F.X < hx - 10 * kh) & (F.Y < hy + 2 * kh)
    lay(F, dome, "steel", 5 * kh)
    neck = B.poly(F, [(hx - 22 * kh, hy - 4 * kh), (hx - 12 * kh, hy - 4 * kh), (hx - 14 * kh, hy + 9 * kh), (hx - 27 * kh, hy + 12 * kh)])
    lay(F, neck, "steel", 3 * kh)
    ck = B.poly(F, [(hx - 8 * kh, hy - 10 * kh), (hx + 6 * kh, hy - 10 * kh), (hx + 4 * kh, hy + 9 * kh), (hx - 6 * kh, hy + 9 * kh)])
    lay(F, ck, "steel", 3 * kh)
    B.line(F, [(hx - 8 * kh, hy - 10 * kh), (hx - 6 * kh, hy + 9 * kh), (hx + 4 * kh, hy + 9 * kh)], max(1, 0.9 * kh), F.P["gold"][2])
    B.line(F, [(hx - 26 * kh, hy - 10 * kh), (hx + 22 * kh, hy - 10 * kh)], max(1.5, 1.4 * kh), F.P["gold"][2])
    crest(F, hx - 3 * kh, hy - 32 * kh, 22, 12, kh, tilt=-6)
    spear(F, (x + 10 * k, g - 4 * k), (x + 30 * k, g - 104 * k), k)

def main():
    P = B.palette("notte", eyes="verde")
    F = B.Fig(300, 230, P)
    front(F, 80, 215, 1.0)
    side(F, 215, 215, 1.0)
    Image.fromarray(F.rgb).resize((300 * 4, 230 * 4), Image.NEAREST).save("output/lupo_outfit/00_prova_legionario.png")
    print("  output/lupo_outfit/00_prova_legionario.png")

if __name__ == "__main__":
    main()
