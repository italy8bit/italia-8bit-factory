"""SALUTO 5 s con DOLLY ZOOM in STILE v3: sfondo = porto 3D animato (mare, gozzi, gabbiani, pescatore, panni)
renderizzato nello stile v3 (branch affectionate-hamilton, `tools/v3_dolly_bg.py` lanciato lì -> bg.npy + cams.json);
sopra il LUPO V2 2D, alla stessa grandezza per tutto il video (è il trucco del dolly zoom: la camera avanza e la
focale si allarga, il lupo resta uguale e lo sfondo "si apre"). Il lupo saluta, scuote la testa e sorride.
Il punto dei piedi viene proiettato con la camera di ogni fotogramma e arrotondato a pixel interi.
Uso: python3 -m characters.lupo_dolly_v3 <cartella con bg.npy e cams.json> -> output/lupo_base/12_dolly_v3.mp4"""
from __future__ import annotations

import json
import math
import sys

import numpy as np
from PIL import Image

from characters import lupo_luce as LU
from characters import lupo_walk as L
from characters.base import lupo_base_v2 as B
from characters.lupo_pose import POSES
from characters.lupo_scena_saluto import ARC, front, mix
from engine.video import VideoWriter

K = 1.1
WOLF = np.array([-0.2, 0.0, 6.6])          # punto dei piedi nel mondo 3D (banchina, y = 0)


def project(p, cam, w=360, h=640):
    eye, tgt = np.array(cam["eye"]), np.array(cam["target"])
    f = tgt - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    v = np.asarray(p) - eye
    t = 12.0 / cam["mm"]                          # tan(fov/2) come in world/lib/landscape.aim
    return w / 2 + (v @ r) / (v @ f) / t * h / 2, h / 2 - (v @ u) / (v @ f) / t * h / 2


def wolf(i, F):
    down, wave = POSES["braccia giu"], dict(POSES["saluto"])
    e = dict(B.EXPR["sicuro"], mouth="smile")
    if i in (95, 96, 97):
        e["eyes"] = "closed"
    shake = 6 * math.sin(2 * math.pi * i / 36)                       # testa che scuote leggermente di lato
    if i < 10:
        pose = dict(down)
    elif i < 18:
        u = (i - 9) / 8
        u = u * u * (3 - 2 * u)
        pose = mix(down, ARC, u * 2) if u < 0.5 else mix(ARC, wave, u * 2 - 1)
    elif i < 118:
        pose = dict(wave, forearm_r=wave["forearm_r"] + 22 * math.sin(2 * math.pi * (i - 18) / 14))
    elif i < 128:
        u = (i - 117) / 10
        pose = mix(wave, down, u * u * (3 - 2 * u))
    else:
        pose = dict(down)
        e["mouth"] = "laugh"                                         # sorriso grande alla fine
    pose["head"] = pose.get("head", 0) + shake
    dy = int(round(1 - math.cos(2 * math.pi * i / 60))) // 2
    front(F, L.X, L.G, K, pose, e, dy=dy)


def main(src):
    bg = np.load(f"{src}/bg.npy")
    cams = json.load(open(f"{src}/cams.json"))
    pal = B.palette("giorno", eyes="verde")
    vw = VideoWriter("output/lupo_base/12_dolly_v3.mp4", size=(360, 640), scale=3)
    keep = []
    for i in range(len(bg)):
        F = B.Fig(L.W, L.H, pal)
        wolf(i, F)
        rgb = LU.grade(F.rgb, F.alpha, "giorno")
        out = bg[i].copy()
        fx, fy = project(WOLF, cams[i])
        fx, fy = int(round(fx)), int(round(fy))
        yy, xx = np.mgrid[fy - 7:fy + 7, fx - 40:fx + 40]
        sh = ((xx + 0.5 - fx) / (30 * K)) ** 2 + ((yy + 0.5 - fy) / (4.5 * K)) ** 2 < 1
        reg = out[fy - 7:fy + 7, fx - 40:fx + 40]
        reg[sh] = (reg[sh] * np.array([0.6, 0.62, 0.75])).astype(np.uint8)
        ys, xs = np.nonzero(F.alpha)
        tx, ty = xs + fx - L.X, ys + fy - L.G
        ok = (tx >= 0) & (tx < 360) & (ty >= 0) & (ty < 640)
        out[ty[ok], tx[ok]] = rgb[ys[ok], xs[ok]]
        vw.write(out)
        if i in (0, 30, 60, 90, 120, 149):
            keep.append(out)
    vw.close()
    sheet = np.concatenate(keep, axis=1)
    Image.fromarray(sheet).save("output/lupo_base/12_dolly_v3_contact.png")
    print("  output/lupo_base/12_dolly_v3.mp4")


if __name__ == "__main__":
    main(sys.argv[1])
