"""PROVA "La freccia": abitacolo 3D (world/places/auto.js) con Alex alla guida e Spicchio accanto (17/12/2026).

    python3 -m tools.prova_freccia abitacolo   -> output/la_freccia/01_abitacolo.png (foglio con più inquadrature)

Pipeline V3 come Columbus: mondo 3D -> cielo + grade + palette fissa -> Spicchio (dietro Alex) -> Alex 2.5D con la
regola della profondità (cruscotto, volante e porte passano davanti, mai sul muso) -> foglio 3x.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

from characters import alex as AL
from characters import alex_anim as AA
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import npc_base as NB
from characters import spicchio as SP
from characters.base import lupo_base_v2 as B
from engine.world_video import finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools.proof_columbus import profondita, zcam
from tools.storyboard_who_is_alex import ALTEZZA_M, PX_K1, proietta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "la_freccia")
W, H, FPS = 360, 640, 30
PAL = B.palette("notte", eyes="verde")

ALEX = (-0.5, 0.22, 0.12)          # = world/places/auto.js ALEX
SPICCHIO = (0.52, 0.62, 0.18)      # = world/places/auto.js SPICCHIO
TIENE = M.Arm(25, 120, "pugno")                 # zampe in alto sul volante, gomiti in fuori (reference 04)

SENZA_CODA = {n for n, _, _ in AL.STRATI["davanti"] if n != "coda"}   # seduto: la coda sta dietro, sullo schienale
BRACCIA = {"braccio sinistro", "braccio destro"}
VOLANTE = (ALEX[0] + 0.03, 0.85, -0.27)   # = WH in world/places/auto.js

# inquadrature del foglio: (titolo, camera, opzioni)
INQ = [
    ("1 due in macchina", {"eye": [0.0, 1.6, -3.1], "target": [0.0, 1.25, 0.4], "mm": 22}, {}),
    ("2 Alex mezzobusto", {"eye": [-0.42, 1.5, -2.05], "target": [-0.5, 1.3, 0.3], "mm": 27}, {}),
    ("3 Spicchio", {"eye": [0.28, 1.45, -2.2], "target": [0.5, 1.28, 0.3], "mm": 27}, {"spi_expr": "furba"}),
]


def spec_of(cam, freccia=None):
    w3 = {"place": "auto", "loop_period": 8.0, "cam": cam, "freccia": freccia}
    return {"name": "la_freccia_prova", "style": "v3", "lang": "it", "bpm": 120, "hud": False, "audio": False,
            "sky": "giorno", "world3d": w3, "scenes": [{"name": "s", "duration": 1.0, "subtitle": [], "events": []}]}


def _davanti(out, prima, m, depth, z, margine=0.1):
    """Regola della profondità (Bibbia 2.12) con margine stretto: in macchina il volante sta a 30-40 cm da Alex."""
    cov = m & (depth < z - margine)
    out[cov] = prima[cov]
    return out


def personaggi(fr, cam, depth, i=0, alex_expr="sicuro", spi_expr="neutro", luce="giorno"):
    # Spicchio prima (sta dietro Alex nell'ordine di disegno), in piedi sul sedile
    sx, sy, pxm = proietta(cam, SPICCHIO)
    k = SP.METRI * pxm / SP.H_TOT
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    bob = 1 if (i // 15) % 2 else 0
    SP.draw(F, int(round(sx)), int(round(sy)) - bob, k, expr=spi_expr, pose="riposo", vista="34specchio", ombra=False)
    m = np.any(F.rgb != fr, axis=-1)
    fr = _davanti(F.rgb.copy(), fr, m, depth, zcam(cam, (SPICCHIO[0], 1.2, SPICCHIO[2])))
    # Alex: piedi nel vano, il cruscotto copre le gambe; zampe sul volante
    sx, sy, pxm = proietta(cam, ALEX)
    k = ALTEZZA_M * pxm / PX_K1
    prima = fr.copy()
    F = B.Fig(W, H, PAL)
    F.rgb[:] = fr
    F.alpha[:] = False
    op = {"braccio sinistro": TIENE, "braccio destro": TIENE}
    posa = AA.posa("davanti", i, k)
    AL.draw(F, int(round(sx)), int(round(sy)), k, "davanti", posa=posa, expr=alex_expr, opzioni=op, solo=SENZA_CODA)
    # le zampe stanno SOPRA il volante (Giulio, 18/12): sui pixel delle braccia conta solo ciò che è più vicino del
    # volante (la copertura del cruscotto), non il volante stesso, che invece resta davanti al corpo
    FB = B.Fig(W, H, PAL)
    FB.alpha[:] = False
    AL.draw(FB, int(round(sx)), int(round(sy)), k, "davanti", posa=posa, expr=alex_expr, opzioni=op, solo=BRACCIA)
    out = LU.grade(F.rgb, F.alpha, luce)
    soglia = np.where(FB.alpha, zcam(cam, VOLANTE) - 0.15, zcam(cam, (ALEX[0], 1.3, ALEX[2])) - 0.1)
    cov = F.alpha & (depth < soglia)
    out[cov] = prima[cov]
    return out


def fotogramma(cam, opt, t=0.25):
    from engine.web3d import frames
    spec = spec_of(cam, opt.get("freccia"))
    ws, bd = world_spec(spec), sky_backdrop(spec)
    raw = next(iter(frames(ws, [(t, t)])))
    probe = dict(spec, _palette_probe=True)
    pal = median56(style_glow(put_sky(raw, bd, t), probe, noglow_mask(raw, spec)))
    spec["_palette_v3"] = pal
    # profondità dei soli oggetti "davanti": sedili e schienali non coprono mai i personaggi (niente glitch)
    depth = profondita(next(iter(frames(dict(ws, depthPass=True, soloDavanti=True), [(t, t)]))))
    fin = finish_frame(raw, spec, bd, t)
    return personaggi(fin, cam, depth, spi_expr=opt.get("spi_expr", "neutro"))


def abitacolo():
    tiles = [fotogramma(cam, opt) for _, cam, opt in INQ]
    sh = np.concatenate([np.pad(x, ((0, 0), (0, 4), (0, 0)), constant_values=20) for x in tiles], axis=1)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "01_abitacolo.png")
    Image.fromarray(sh).resize((sh.shape[1] * 2, sh.shape[0] * 2), Image.NEAREST).save(path)
    print(path)


if __name__ == "__main__":
    {"abitacolo": abitacolo}[sys.argv[1] if len(sys.argv) > 1 else "abitacolo"]()
