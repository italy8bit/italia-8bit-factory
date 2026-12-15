"""STORYBOARD di "Columbus" v2 (dialogo di Giulio del 15/12, Alex + Spicchio, 97 s, inglese) - PROVA.

Un fotogramma chiave V3 finito per ogni "cosa raccontata" (montaggio dinamico leggero: quando Alex o Spicchio
raccontano, si vede quello che dicono). Tempi e sottotitoli dalla voce v2 (audio/voice/columbus_v2/pezzi.json).
Sul livello grafico separato: scritta grande (ARCADE, oro = parola chiave, crema = nome), sottotitolo, firma.

    python3 -m tools.storyboard_columbus_v2           -> output/columbus/06_storyboard_v2.png
    python3 -m tools.storyboard_columbus_v2 1 3       -> solo alcuni riquadri (prova veloce)

Le note di regia sono in docs/scripts/columbus_v2_storyboard.md.
"""
from __future__ import annotations

import json
import sys
import textwrap

import numpy as np
from PIL import Image, ImageDraw

from characters import alex_costumi as AC
from characters import lupo_luce as LU
from characters import npc_base as NB
from characters import npc_marinai as MA
from characters import spicchio as SP
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.gfx import hud_v2 as HV
from engine.web3d import frames
from engine.world_video import finish_frame, sky_backdrop, world_spec
from tools.proof_columbus import ISOLA_V, LT_ISOLA, OUT, profondita, _davanti, zcam
from tools.storyboard_who_is_alex import ALTEZZA_M, NPC_M, PX_K1, proietta

W, H = 360, 640
PAL = B.palette("notte", eyes="verde")
VOX = json.load(open("audio/voice/columbus_v2/pezzi.json"))["pezzi"]
KX = 0.8191520442889918                              # cos 35 gradi, come xy() di mappa_1492.js


def xy(lon, lat):
    return lon * KX, -(lat - 35)


def C(eye, target, mm):
    return {"eye": list(eye), "target": list(target), "mm": mm}


DECK = 0.61 + 0.25 + 0.8 * 0.775                     # ponte della nao sopra il mare (lift di oceano.js, mare calmo)
PONTE = (1.3, DECK, -0.4)
MARE_A = (0.0, -0.85, 0.0)                           # Alex in acqua fino al petto (piedi sotto il pelo dell'acqua)
LONTANE = [{"tipo": "nao", "x": -30, "z": -95, "ry": 0.3}, {"tipo": "caravella", "x": 8, "z": -120, "ry": -0.2},
           {"tipo": "caravella", "x": 34, "z": -100, "ry": 0.15}]
NAVI = [{"tipo": "nao", "x": 0, "z": 0, "ry": 0}, {"tipo": "caravella", "x": -26, "z": -22, "ry": 0.05, "phase": 0.33},
        {"tipo": "caravella", "x": -40, "z": 12, "ry": -0.04, "phase": 0.66}]
GEN, PAL_, BAH = xy(8.93, 44.41), xy(-6.9, 37.2), xy(-74.5, 24.1)
HOOK_W = {"ships": LONTANE, "tavola": {"x": 0.1, "z": 0.95, "ry": 0.08}, "calm": 0.7}
HOOK_CAM = C((1.0, 1.7, 5.4), (0.2, 0.55, 0.0), 28)

# riquadro: (pezzo di voce, titolo, cielo, luce di Alex, mondo, camera, Alex, Spicchio, NPC, scritta grande, didascalia)
#   Alex = (piedi, vista, espressione); Spicchio = (punto a terra/acqua, altezza del volo m, vista, espressione, posa)
#   oppure ("2d", x, y, k, vista, espressione, posa) = disegnato sopra la mappa (livello del personaggio)
#   scritta = (testo, stile) ; mappa: etichette [(testo, lon, lat)]
QUADRI = [
    (1, "HOOK: PERSO IN MARE", "alba", "alba_mare", dict(HOOK_W), HOOK_CAM,
     (MARE_A, "davanti", "preoccupato"), ((-1.7, 0.0, -2.6), 0.8, "34", "furba", "fianchi"), [], ("NO IDEA", "gold"), None),
    (3, "NO! RECREATING HISTORY", "alba", "alba_mare", dict(HOOK_W), C((0.45, 1.45, 3.0), (0.0, 0.85, 0.0), 34),
     (MARE_A, "davanti", "arrabbiato"), None, [], ("HISTORY!", "gold"), None),
    (6, "MAPPA: GENOVA 1451", "giorno", None, {"place": "mappa_1492", "nasa": True, "pinFrames": {"genova": 0}, "route": 0.0,
                                               "fleetAt": 0.0},
     C((GEN[0], 15, GEN[1] + 4.2), (GEN[0], 0, GEN[1]), 30), None, None, [], ("1451", "gold"),
     [("GENOA", 8.93, 44.41)]),
    (8, "SPICCHIO: THE ITALIANS?", "giorno", None, {"place": "mappa_1492", "nasa": True, "pinFrames": {"genova": 0},
                                                    "route": 0.0, "fleetAt": 0.0},
     C((GEN[0] - 1, 26, GEN[1] + 7), (GEN[0] - 1, 0, GEN[1] + 1), 30), None, ("2d", 250, 420, 2.0, "34specchio", "furba", "provoca"),
     [], ("ITALIANS?", "gold"), [("GENOA", 8.93, 44.41)]),
    (10, "SPAGNA CHE SI ACCENDE", "giorno", None, {"place": "mappa_1492", "nasa": True, "spagna": 1.0, "route": 0.0,
                                                   "pinFrames": {"genova": 0}, "fleetAt": 0.0},
     C((-3, 30, 2), (-2, 0, -6), 30), None, ("2d", 286, 452, 1.7, "davanti", "offesa", "fianchi"), [], ("SPAIN!", "gold"),
     [("GENOA", 8.93, 44.41)]),
    (12, "IL PIANO: OVEST VERSO L'ASIA", "giorno", None, {"place": "mappa_1492", "route": 0.6, "fleetAt": 0.55},
     C((-52, 95, 36), (-48, 0, 2), 30), None, None, [], ("ASIA", "gold"), [("ASIA?", -74.5, 24.1)]),
    (16, "PALOS, 3 AGOSTO 1492", "giorno", "giorno", {"calm": 0.35, "porto": {"z": 14}, "ships": NAVI[:1]},
     C((9.0, 3.6, -8), (1.0, 1.7, 0.3), 28), (PONTE, "34", "sorriso vero"), None,
     [("nostromo", (-2.2, DECK, 1.4)), ("mozzo", (-0.6, DECK, 1.9))], ("AUGUST 3, 1492", "gold"), "PALOS, SPAIN"),
    (17, "NIÑA (stacco su ogni nave)", "giorno", None, {"ships": NAVI},
     C((-14, 3.5, 2), (-40, 3.0, 12), 30), None, None, [], ("NIÑA", "cream"), None),
    (19, "SPICCHIO: WHAT COULD GO WRONG?", "tempesta", "tempesta", {"calm": 0.6, "storm": 1},
     C((6.4, 3.1, 4.2), (1.3, 2.3, -0.4), 30), (PONTE, "davanti", "preoccupato"),
     ((-0.6, DECK, -3.2), 1.1, "34", "ride", "aperte"), [], ("WRONG?", "gold"), None),
    (20, "L'EQUIPAGGIO PERDE LA SPERANZA", "notte", None, {"lanterna": [2.4, 1.4 + DECK - 0.61, -1.1]},
     C((5.5, 2.4, 3.6), (0.2, 1.7, -0.8), 28), None, None,
     [("marinaio", (-0.4, DECK, -1.4)), ("marinaio2", (1.6, DECK, -2.4)), ("nostromo", (0.4, DECK, 0.3))], ("HOPE", "gold"), None),
    (23, "SPICCHIO: TERRIBLE AT TURNING BACK", "giorno", "giorno", {},
     C((5.6, 2.3 + DECK - 0.61, 2.4), (1.3, 1.95 + DECK - 0.61, -0.4), 30), (PONTE, "34", "determinato"),
     ((-0.4, DECK, -3.0), 1.0, "34", "furba", "indica"), [], ("TURNING BACK", "gold"), None),
    (25, "LAND!", "alba", "alba_mare", {"island": {"x": 150, "z": -14, "r": 36}, "lightTweak": LT_ISOLA},
     C((4.2, 3.0, 2.8), (150, 3, -14), 34), None, None, [], ("LAND!", "gold"), None),
    (28, "MAPPA VERA: BAHAMAS", "giorno", None, {"place": "mappa_1492", "nasa": True, "route": 1.0, "fleetAt": 0.97,
                                                 "pinFrames": {"palos": 0, "arrivo": 0}},
     C((BAH[0] + 2, 22, BAH[1] + 6), (BAH[0] + 2, 0, BAH[1]), 30), None, None, [], ("BAHAMAS", "gold"),
     [("BAHAMAS", -74.5, 24.1)]),
    (31, "COSA CREDEVA: L'ASIA", "giorno", None, {"place": "mappa_1492", "route": 1.0, "fleetAt": 0.97},
     C((-60, 58, 26), (-55, 0, 2), 30), None, None, [], ("ASIA", "gold"), [("ASIA", -74.5, 24.1)]),
    (32, "COSA ERA: UN CONTINENTE", "giorno", None, {"place": "mappa_1492", "nasa": True, "route": 1.0, "fleetAt": 0.97,
                                                     "pinFrames": {"arrivo": 0}},
     C((-60, 58, 26), (-55, 0, 2), 30), None, None, [], ("CONTINENT", "gold"), [("AMERICA", -90, 35)]),
    (36, "I LUCAYAN: MIGLIAIA DI ANNI", "alba", None, {"ships": [], "island": ISOLA_V, "lightTweak": LT_ISOLA},
     C((66, 9, 50), (14, 1, 10), 26), None, None, [], ("THOUSANDS OF YEARS", "gold"), None),
    (39, "COLONIZZAZIONE: ROTTE E NAVI", "giorno", None, {"place": "mappa_1492", "nasa": True, "route": 1.0, "fleetAt": 0.97,
                                                           "colonie": 0.8},
     C((-36, 96, 20), (-36, 0, 7), 30), None, None, [], ("COLONIZATION", "gold"), None),
    (40, "CONQUISTA: SPILLI SULLE COSTE", "giorno", None, {"place": "mappa_1492", "nasa": True, "route": 1.0, "fleetAt": 0.97,
                                                            "colonie": 1.0, "conquista": 1.0},
     C((-62, 80, 22), (-62, 0, 12), 30), None, None, [], ("CONQUEST", "gold"), None),
    (40, "SOFFERENZA: IL VILLAGGIO VUOTO", "tramonto", None,
     {"ships": [], "island": dict(ISOLA_V, villaggio={"a": 0.6, "vuoto": True}), "lightTweak": LT_ISOLA},
     C((58, 6, 34), (16, 1, 10), 28), None, None, [], ("SUFFERING", "cream"), None),
    (42, "LOOP: CAPISCI? HISTORY.", "alba", "alba_mare", dict(HOOK_W), C((0.45, 1.45, 3.0), (0.0, 0.85, 0.0), 34),
     (MARE_A, "davanti", "occhiolino"), None, [], None, None),
]


def ombra(fr, x, sy, k):
    yy, xx = np.ogrid[:H, :W]
    m = ((xx - x) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
    fr[m] = (fr[m].astype(np.float32) * 0.62).astype(np.uint8)


def incolla(fr, im, x, y):
    a = im[..., 3:] / 255.0
    h, w = im.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = im[y0 - y:y1 - y, x0 - x:x1 - x]
    a = sub[..., 3:] / 255.0
    reg = fr[y0:y1, x0:x1]
    reg[:] = (reg * (1 - a) + sub[..., :3] * a).astype(np.uint8)


def grafica(fr, sub, big, cap):
    """Livello grafico separato: didascalia (ARCADE crema), scritta grande sopra la testa, sottotitolo, firma."""
    if cap:
        im = np.asarray(AF.render(cap, "cream", 1).convert("RGBA"))
        incolla(fr, im, (W - im.shape[1]) // 2, 40)
    if big:
        txt, st = big
        sc = 2 if len(txt) <= 10 else 1
        im = np.asarray(AF.render(txt, st, sc).convert("RGBA"))
        incolla(fr, im, (W - im.shape[1]) // 2, 120)
    sub = sub.replace("SPICCHIO: ", "")
    righe = textwrap.wrap(sub.replace("*", "\x01"), 52)
    righe = [r.replace("\x01", "*") for r in righe]
    y0 = 550 - (len(righe) - 1) * 6
    for i, r in enumerate(righe):
        if r.count("*") % 2:
            r += "*"
            if i + 1 < len(righe):
                righe[i + 1] = "*" + righe[i + 1]
        HV.text(fr, r, (W - HV.measure(r)) // 2, y0 + 12 * i)
    HV.text(fr, "@8bititaly", 12, 622)


def spicchio(fr, sp, cam, luce):
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    if sp[0] == "2d":
        _, x, g, k, vista, expr, posa = sp
        SP.draw(F, x, g, k, expr=expr, pose=posa, vista=vista)
        return F.rgb.copy()
    p, volo, vista, expr, posa = sp
    sx, sy, pxm = proietta(cam, p)
    k = SP.METRI * pxm / SP.H_TOT
    x, g = int(round(sx)), int(round(sy))
    sh = NB.oval(F, x, g, 9.0 * k, 2.0 * k)                   # ombra sull'acqua / sul ponte, sotto il volo
    F.rgb[sh] = (F.rgb[sh].astype(np.float32) * 0.8).astype(np.uint8)
    SP.draw(F, x, int(round(g - volo * pxm)), k, expr=expr, pose=posa, vista=vista, ombra=False)
    return F.rgb.copy()


def fotogramma(q):
    nv, tit, sky, luce, extra, cam, alex, sp, npcs, big, cap = q
    v = VOX[nv]
    t = v["inizio"] + 0.3
    w3 = dict({"place": "oceano", "loop_period": 8, "ships": NAVI, "storm": extra.get("storm", 0), "cam": cam}, **extra)
    spec = {"name": "sb_columbus_v2", "style": "v3", "sky": sky, "loop": False, "world3d": w3,
            "scenes": [{"name": "X", "duration": 97.0}]}
    tt = t % 8
    ws = world_spec(spec)
    raw = next(iter(frames(ws, [(tt, tt)])))
    fr = finish_frame(raw, spec, sky_backdrop(spec), tt).copy()
    depth = profondita(next(iter(frames(dict(ws, depthPass=True), [(tt, tt)])))) if alex else None
    for nome, p, in npcs:                                # NPC sempre dietro Alex: prima loro
        sx, sy, pxm = proietta(cam, p)
        k = NPC_M * pxm
        F = NB.Fig(W, H)
        F.rgb[:] = fr
        f = int(t * 30)
        MA.draw(F, nome, int(round(sx)), int(round(sy)), k, "davanti", MA.palpebra(f, nome), 0,
                round(MA.fluttua(f, nome) * k / 2.0) / k)
        fr = F.rgb.copy()
    if alex:
        p, vista, expr = alex
        sx, sy, pxm = proietta(cam, p)
        k = ALTEZZA_M * pxm / PX_K1
        x, g = int(round(sx)), int(round(sy))
        prima = fr.copy()
        if p[1] >= 0:
            ombra(fr, x, sy, k)
        F = B.Fig(W, H, PAL)
        F.rgb[:] = fr
        F.alpha[:] = False
        AC.draw(F, x, g, k, vista, expr=expr)
        zc = zcam(cam, (p[0], max(p[1], 0.0), p[2]))
        fr = _davanti(LU.grade(F.rgb, F.alpha, luce), prima, F.alpha, depth, zc)
    if sp:
        fr = spicchio(fr, sp, cam, luce)
    if extra.get("place") == "mappa_1492":            # nomi sulla mappa (livello grafico): sopra il punto
        for nome, lo, la in (cap if isinstance(cap, list) else []):
            ex, ey, _ = proietta(cam, (xy(lo, la)[0], 1.4, xy(lo, la)[1]))
            im = np.asarray(AF.render(nome, "cream", 1).convert("RGBA"))
            incolla(fr, im, int(ex - im.shape[1] / 2), int(ey - im.shape[0] - 6))
        cap = None
    grafica(fr, v["testo"], big, cap)
    return fr, t


def main(argv):
    sel = [int(a) for a in argv] or list(range(1, len(QUADRI) + 1))
    tiles = []
    for n, q in enumerate(QUADRI, 1):
        if n not in sel:
            continue
        print("...", n, q[1], flush=True)
        fr, t = fotogramma(q)
        tiles.append((f"{n}  {t:.1f} s  {q[1]}", Image.fromarray(fr)))
    cols = min(6, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (W + 8) - 8, rows * (H + 22)), (20, 16, 24))
    d = ImageDraw.Draw(sh)
    for i, (lab, im) in enumerate(tiles):
        x, y = (i % cols) * (W + 8), (i // cols) * (H + 22)
        sh.paste(im, (x, y + 20))
        d.text((x + 4, y + 4), lab, fill=(240, 230, 210))
    OUT.mkdir(parents=True, exist_ok=True) if hasattr(OUT, "mkdir") else None
    import os
    out = os.path.join(str(OUT), "06_storyboard_v2.png" if not argv else "06_storyboard_v2_prova.png")
    sh.save(out)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
