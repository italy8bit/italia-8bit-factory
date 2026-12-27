"""Immagini ferme di "Il vecchio italiano" (PROVA 27/12/2026): cantiere, armadio dei sacchetti, cappello di Alex.

    python3 -m tools.vecchio_fermi            # tutto -> output/vecchio_italiano/01..05 (PNG 1080x1920)
    python3 -m tools.vecchio_fermi cantiere   # solo un gruppo: cantiere | armadio | cappello
Mondo V3, personaggi 2.5D con la profondità (Bibbia 2.12), sottotitoli e firma su livello separato.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

from characters import alex as A
from characters import alex_anim as AA
from characters import alex_cappello as CA
from characters import lupo_luce as LU
from characters import npc as N
from characters import npc_base as NB
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.web3d import frames
from engine.world_video import finish_frame, sky_backdrop, world_spec
from tools.proof_columbus import profondita, zcam
from tools.storyboard_who_is_alex import ALTEZZA_M, NPC_M, PAL, PX_K1, firma, proietta, sottotitolo

OUT = os.path.join("output", "vecchio_italiano")
W, H = 360, 640
# camere: (eye, target, mm)
CAM = {
    "hook": {"eye": [-0.55, 1.75, 4.5], "target": [0.1, 1.42, -2.5], "mm": 25},
    "finale": {"eye": [0.0, 1.95, -3.7], "target": [0.0, 1.2, 0.7], "mm": 23},
    "trema": {"eye": [0.15, 1.5, 3.4], "target": [0.15, 1.42, -4], "mm": 29},
    "valanga": {"eye": [0.15, 1.65, 3.4], "target": [0.1, 1.2, -4], "mm": 29},
}


def mondo(place, cams, extra=None, chiave="camShots"):
    w3 = {"place": place, "loop_period": 6, chiave: cams, **(extra or {})}
    spec = {"name": f"vecchio_{place}", "style": "v3", "lang": "it", "bpm": 120, "hud": False, "audio": False,
            "sky": "giorno", "world3d": w3, "scenes": [{"name": "s", "duration": 6.0, "subtitle": [], "events": []}]}
    ws, bd = world_spec(spec), sky_backdrop(spec)
    tempi = [(float(i), 0.6 + i * 1.3) for i in range(len(cams))]
    fin = [finish_frame(r, spec, bd, 1.0) for r in frames(ws, tempi)]
    prof = [profondita(r) for r in frames(dict(ws, depthPass=True), tempi)]
    return fin, prof


def dietro(nuovo, prima, m, depth, z, marg=0.12):
    """Dove il mondo è più vicino del personaggio, torna il mondo."""
    cov = m & (depth < z - marg)
    nuovo[cov] = prima[cov]
    return nuovo


def npc(fr, nome, p, cam, depth, vista="davanti", talk=0, lid=0.0, scala=1.0, hover=0.0):
    sx, sy, pxm = proietta(cam, p)
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    N.draw(F, nome, int(round(sx)), int(round(sy)), NPC_M * pxm * scala, vista, lid, talk, hover)
    m = np.any(F.rgb != fr, axis=-1)
    if depth is None:                                       # niente davanti al personaggio in questa inquadratura
        return F.rgb.copy()
    return dietro(F.rgb.copy(), fr, m, depth, zcam(cam, (p[0], p[1] + 0.8, p[2])))


def alex(fr, p, cam, depth, cappello=True, expr="capisci", vista="davanti", cade=0.0, storto=-6.0, f=0, **kw):
    sx, sy, pxm = proietta(cam, p)
    k, x, g = ALTEZZA_M * pxm / PX_K1, int(round(sx)), int(round(sy))
    prima = fr.copy()
    yy, xx = np.ogrid[:H, :W]
    om = ((xx - x) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
    fr = fr.copy()
    fr[om] = (fr[om] * 0.62).astype(np.uint8)
    F = B.Fig(W, H, PAL)
    F.rgb[:] = fr
    extra = {"cade": cade, "storto": storto} if cappello else {}
    (CA if cappello else A).draw(F, x, g, k, vista, posa=AA.posa(vista, f, k), expr=expr, opzioni=kw.pop("opz", kw), **extra)
    out = LU.grade(F.rgb, F.alpha, "giorno")
    if depth is None:
        return out
    return dietro(out, prima, np.any(out != prima, axis=-1), depth, zcam(cam, (p[0], p[1] + 0.9, p[2])))


def salva(fr, nome):
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(np.kron(fr, np.ones((3, 3, 1), np.uint8))).save(os.path.join(OUT, nome + ".png"))
    print(nome)


def cantiere():
    fin, dep = mondo("cantiere", [CAM["hook"], CAM["finale"]])
    fr = npc(fin[0], "nonno", (0.05, 0, 0.62), CAM["hook"], dep[0], "dietro")
    firma(fr)
    salva(fr, "01_cantiere_hook")
    c = CAM["finale"]
    fr = npc(fin[1], "nonno", (0.62, 0, 0.7), c, dep[1], talk=0)
    fr = alex(fr, (-0.5, 0, 0.6), c, dep[1], expr="occhiolino")
    sottotitolo(fr, "...Capisci?")
    firma(fr)
    salva(fr, "02_cantiere_finale")


def armadio():
    stati = [{"apri": 0.0, "cade": 0.0, "trema": 1.0}, {"apri": 1.0, "cade": 0.42}, {"apri": 1.0, "cade": 1.0}]
    cams = [CAM["trema"], CAM["valanga"], CAM["valanga"]]
    fin, dep = mondo("interni", cams, {"room": "armadio", "armadio": stati}, "shots")
    fr = fin[0].copy()
    for r, y in (("ARMADIO:", 100), ("NON APRIRE", 126)):
        AF.draw(fr, W // 2, y, r, "cream", 1, "center")
    firma(fr)
    salva(fr, "03_armadio_trema")
    fr = fin[1].copy()
    firma(fr)
    salva(fr, "04_armadio_valanga")
    fr = npc(fin[2], "nonno", (0.15, 0.32, -1.75), CAM["valanga"], dep[2], talk=2)
    sottotitolo(fr, "Non si sa mai!")
    firma(fr)
    salva(fr, "05_armadio_nonno")


def cappello():
    """Foglio: Alex senza e col cappello (davanti e 3/4), il cappello che cade, il Nonno per confronto."""
    w, h, k = 560, 360, 1.15
    F = B.Fig(w, h, PAL)
    F.rgb[:] = (238, 214, 160)
    F.alpha[:] = 0
    g = 232
    A.draw(F, 60, g, k, "davanti", expr="ma che fai")
    CA.draw(F, 170, g, k, "davanti", cade=26, storto=14, expr="ma che fai")
    CA.draw(F, 280, g, k, "davanti", expr="occhiolino")
    CA.draw(F, 390, g, k, "34", expr="capisci")
    G = NB.Fig(w, h)
    G.rgb[:] = F.rgb
    N.draw(G, "nonno", 500, g, k * 1.42, "davanti")
    img = G.rgb[:g + 20]
    big = np.kron(img, np.ones((3, 3, 1), np.uint8))
    Image.fromarray(big).save(os.path.join(OUT, "06_cappello.png"))
    print("06_cappello")


if __name__ == "__main__":
    q = sys.argv[1:] or ["cantiere", "armadio", "cappello"]
    for n in q:
        {"cantiere": cantiere, "armadio": armadio, "cappello": cappello}[n]()
