"""STORYBOARD di "Columbus" (90 s, inglese, muto): un fotogramma chiave V3 finito per scena, con Alex (costume
approvato, luce della scena), marinai, sottotitolo, didascalie e firma sul livello grafico separato.

    python3 -m tools.storyboard_columbus            -> output/columbus/05_storyboard.png
    python3 -m tools.storyboard_columbus 3 8        -> solo alcune scene (prova veloce)

Le note di regia (camera, movimento, transizioni) sono in docs/scripts/columbus_storyboard.md.
"""
from __future__ import annotations

import sys
import textwrap

import numpy as np
from PIL import Image, ImageDraw

from characters import alex_costumi as AC
from characters import lupo_luce as LU
from characters import npc_base as NB
from characters import npc_marinai as MA
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.gfx import hud_v2 as HV
from engine.web3d import frames
from engine.world_video import finish_frame, sky_backdrop, world_spec
from tools.prova_columbus import FLOTTA, ISOLA, LT_ISOLA, OUT
from tools.storyboard_who_is_alex import ALTEZZA_M, NPC_M, PX_K1, proietta

W, H = 360, 640
PAL = B.palette("notte", eyes="verde")
PONTE = (1.3, 0.61, -0.4)                         # Alex sul ponte della Santa Maria
SPIAGGIA = (35.2, 0.05, 9.0)                      # Alex sulla spiaggia di Guanahani, lontano dal villaggio
ISOLA_V = dict(ISOLA, villaggio={"a": 0.6})

# n, da, a, titolo, t, cielo, tempesta, luce, world3d extra, camera, Alex (piedi, vista, espressione) o None,
# NPC [(nome, piedi, vista)], sottotitolo, didascalia
SCENE = [
    (1, 0, 7, "HOOK", 2.5, "alba", 0, "alba_mare", {"lightTweak": {"front": -0.5, "side": 0.3, "elev": 9}},
     {"eye": [5.2, 1.6, -4.4], "target": [1.3, 1.7, -0.4], "mm": 32}, (PONTE, "34", "sicuro"), [],
     "Imagine leaving everything behind… to sail into an *ocean* you barely understand.", None),
    (2, 7, 15, "MISSIONE", 11.0, "giorno", 0, None, {"place": "mappa_1492", "route": 0.35},
     {"eye": [0, 32, 6], "target": [0, 0, -4], "mm": 30}, None, [],
     "In *1492*, Christopher Columbus, born in *Genoa*, set sail from Spain, hoping to reach *Asia* by sailing west.",
     "1492 · WESTWARD EXPEDITION"),
    (3, 15, 24, "PARTENZA", 19.0, "giorno", 0, "giorno", {"calm": 0.35, "porto": {"z": 14}, "ships": [{"tipo": "nao", "x": 0, "z": 0, "ry": 0}]},
     {"eye": [9.5, 3.6, -9], "target": [1.0, 1.6, 0.5], "mm": 28}, (PONTE, "34", "sorriso vero"),
     [("nostromo", (-2.2, 0.61, 1.4), "davanti"), ("mozzo", (-0.6, 0.61, 1.9), "davanti")],
     "Three ships. The *Santa Maria*, the *Pinta* and the *Niña*. And a boss from Genoa. Capisci?", "PALOS, SPAIN"),
    (4, 24, 34, "SCALA", 29.0, "giorno", 0, "giorno", {"porto": {"z": 150}, "ships": FLOTTA[:1]},
     {"eye": [1.6, 2.5, -6.0], "target": [1.3, 1.7, 8.0], "mm": 28}, (PONTE, "dietro", "sicuro"), [],
     "The coast slowly disappeared. Ahead of them was the *Atlantic*.", None),
    (5, 34, 45, "TRAVERSATA", 40.0, "giorno", 0, "giorno", {},
     {"eye": [5.6, 2.0, 2.4], "target": [1.3, 1.75, -0.4], "mm": 36}, (PONTE, "davanti", "capisci"), [],
     "Relax, gentlemen. I know *exactly* where we're going. …Mostly.", None),
    (6, 45, 55, "TENSIONE", 49.97, "tempesta", 1, "tempesta", {"calm": 0.6},
     {"eye": [6.0, 2.2, 4.0], "target": [1.3, 1.6, -0.4], "mm": 30}, (PONTE, "davanti", "preoccupato"),
     [("marinaio", (-1.6, 0.61, -2.4), "davanti"), ("marinaio2", (-0.6, 0.61, -3.4), "davanti")],
     "SAILOR: Admiral… how much longer?  ALEX: Not much. I hope.", None),
    (7, 55, 64, "SEGNI", 59.0, "giorno", 0, "giorno", {"calm": 0.4, "uccelli": {"x": -3, "y": 7.5, "z": -5, "r": 5, "n": 5}, "ramo": [-6, -5]},
     {"eye": [5.2, 1.2, 2.6], "target": [1.3, 2.4, -0.4], "mm": 30}, (PONTE, "34", "sorpreso"), [],
     "Then, after weeks at sea… something *changed*.", None),
    (8, 64, 74, "TERRA!", 68.0, "notte", 0, "notte_lanterna", {"lanterna": [2.4, 1.4, -1.1]},
     {"eye": [6.0, 2.2, 4.0], "target": [1.3, 1.6, -0.4], "mm": 30}, (PONTE, "davanti", "sorriso vero"),
     [("marinaio2", (2.2, 0.61, -3.6), "davanti")],
     "SAILOR: *LAND!* LAND AHEAD!  ALEX: Well… I told you.", None),
    (9, 74, 83, "ARRIVO", 78.0, "alba", 0, "alba_mare", {"ships": [], "island": ISOLA_V, "lightTweak": LT_ISOLA},
     {"eye": [46, 2.0, 14], "target": [30, 2.2, 9], "mm": 30}, (SPIAGGIA, "34", "sicuro"), [],
     "On October 12, 1492, they reached *Guanahani*, home of the *Lucayan* people. Columbus renamed it San Salvador.",
     "GUANAHANI, 12 OCTOBER 1492"),
    (10, 83, 90, "CHIUSURA", 88.0, "alba", 0, "alba_mare", {"ships": [], "island": ISOLA_V, "lightTweak": LT_ISOLA},
     {"eye": [30.5, 2.8, 8.2], "target": [35.2, 1.55, 9.0], "mm": 34}, (SPIAGGIA, "davanti", "occhiolino"), [],
     "One voyage would change the course of history. But this was only the *beginning*. Capisci?", None),
]


def ombra(fr, x, sy, k):
    yy, xx = np.ogrid[:H, :W]
    m = ((xx - x) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
    fr[m] = (fr[m].astype(np.float32) * 0.62).astype(np.uint8)


def grafica(fr, sub, cap):
    """Livello grafico separato: didascalia in alto (font ARCADE), sottotitolo in basso (SANS), firma."""
    if cap:
        im = np.asarray(AF.render(cap, "cream", 1).convert("RGBA"))
        if im.shape[1] > W - 16:                    # troppo lunga: va su due righe
            a, b = cap.split(" · ") if " · " in cap else cap.rsplit(" ", 1)
            ims = [np.asarray(AF.render(s, "cream", 1).convert("RGBA")) for s in (a, b)]
        else:
            ims = [im]
        y = 40
        for im in ims:
            x = (W - im.shape[1]) // 2
            a = im[..., 3:] / 255.0
            reg = fr[y:y + im.shape[0], x:x + im.shape[1]]
            reg[:] = (reg * (1 - a) + im[..., :3] * a).astype(np.uint8)
            y += im.shape[0] + 2
    righe = textwrap.wrap(sub.replace("*", "\x01"), 52)
    righe = [r.replace("\x01", "*") for r in righe]
    y0 = 550 - (len(righe) - 1) * 6
    for i, r in enumerate(righe):
        if r.count("*") % 2:                        # parola chiave spezzata a capo: chiudi e riapri
            r += "*"
            if i + 1 < len(righe):
                righe[i + 1] = "*" + righe[i + 1]
        w = HV.measure(r)
        HV.text(fr, r, (W - w) // 2, y0 + 12 * i)
    HV.text(fr, "@8bititaly", 12, 622)


def fotogramma(sc):
    n, a, b, tit, t, sky, storm, luce, extra, cam, alex, npcs, sub, cap = sc
    w3 = dict({"place": "oceano", "loop_period": 8, "ships": FLOTTA, "storm": storm, "cam": cam}, **extra)
    spec = {"name": "sb_columbus", "style": "v3", "sky": sky, "loop": False, "world3d": w3,
            "scenes": [{"name": "X", "duration": 90.0}]}
    tt = t % 8 if sky != "tempesta" else 4.97 if n == 6 else t % 8
    raw = next(iter(frames(world_spec(spec), [(tt, tt)])))
    fr = finish_frame(raw, spec, sky_backdrop(spec), tt).copy()
    for nome, p, vista in npcs:                    # NPC sempre dietro Alex: prima loro
        sx, sy, pxm = proietta(cam, p)
        k = NPC_M * pxm
        F = NB.Fig(W, H)
        F.rgb[:] = fr
        f = int(t * 30)
        MA.draw(F, nome, int(round(sx)), int(round(sy)), k, vista, MA.palpebra(f, nome), 2 if n in (6, 8) else 0,
                round(MA.fluttua(f, nome) * k / 2.0) / k)
        fr = F.rgb.copy()
    if alex:
        p, vista, expr = alex
        sx, sy, pxm = proietta(cam, p)
        k = ALTEZZA_M * pxm / PX_K1
        x, g = int(round(sx)), int(round(sy))
        ombra(fr, x, sy, k)
        F = B.Fig(W, H, PAL)
        F.rgb[:] = fr
        F.alpha[:] = False
        AC.draw(F, x, g, k, vista, expr=expr)
        fr = LU.grade(F.rgb, F.alpha, luce)
    grafica(fr, sub, cap)
    return fr


def main(argv):
    sel = [int(a) for a in argv] or [s[0] for s in SCENE]
    tiles = []
    for sc in SCENE:
        if sc[0] not in sel:
            continue
        print("...", sc[0], sc[3], flush=True)
        tiles.append((f"{sc[0]}  {sc[1]}-{sc[2]} s  {sc[3]}", Image.fromarray(fotogramma(sc))))
    cols = min(5, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (W + 8) - 8, rows * (H + 22)), (20, 16, 24))
    d = ImageDraw.Draw(sh)
    for i, (lab, im) in enumerate(tiles):
        x, y = (i % cols) * (W + 8), (i // cols) * (H + 22)
        sh.paste(im, (x, y + 20))
        d.text((x + 4, y + 4), lab, fill=(240, 230, 210))
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / ("05_storyboard.png" if not argv else "05_storyboard_prova.png")
    sh.save(out)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
