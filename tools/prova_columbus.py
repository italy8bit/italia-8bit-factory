"""PROVA "Columbus" (13/12/2026): fotogrammi fermi dell'oceano e delle navi con cieli diversi, in un solo foglio.
Uso: python3 -m tools.prova_columbus [mare] -> output/columbus/01_prova_mare.png
Ogni riquadro è un fotogramma V3 finito (360x640); sotto c'è il nome dell'inquadratura."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
from engine.web3d import frames
from engine.world_video import world_spec, sky_backdrop, finish_frame

OUT = Path("output/columbus")

# flotta: Santa Maria davanti, Pinta e Niña dietro (prua verso +x)
FLOTTA = [{"tipo": "nao", "x": 0, "z": 0, "ry": 0},
          {"tipo": "caravella", "x": -30, "z": -26, "ry": 0.05, "phase": 0.33},
          {"tipo": "caravella", "x": -48, "z": 14, "ry": -0.04, "phase": 0.66}]

ISOLA = {"x": 0, "z": 0, "r": 36}
LT_ISOLA = {"elev": 26, "front": 0.8, "sun": "#ffdcb8", "sun_i": 4.4, "hemi_sky": "#c4c8ec", "hemi_i": 1.4}
SHOTS = {
    "mare": [
        # hook: camera bassa sull'acqua, verso il sole (scia di luce), nave lontana a sinistra
        ("1 HOOK: ACQUA, ALBA", "alba", 0, {"lightTweak": {"front": -0.8, "side": 0.25, "elev": 7},
                                         "cam": {"eye": [40, 1.2, 60], "target": [30, 0.0, 30], "mm": 24}}),
        ("1 NAVE A PRUA, ALBA", "alba", 0, {"cam": {"eye": [24, 9, 15], "target": [4, 6, 0], "mm": 26}}),
        ("5 TRAVERSATA, GIORNO", "giorno", 0, {"cam": {"eye": [30, 46, 60], "target": [-18, 0, -2], "mm": 28}}),
        ("6 TEMPESTA", "tempesta", 1, {"cam": {"eye": [-22, 5, 20], "target": [2, 6, 0], "mm": 26}}),
    ],
    "isola": [
        ("9 GUANAHANI, ALBA (TOTALE)", "alba", 0, {"ships": [], "island": ISOLA, "lightTweak": {"elev": 26, "front": 0.8, "sun": "#ffdcb8", "sun_i": 4.4, "hemi_sky": "#c4c8ec", "hemi_i": 1.4},
                                                  "cam": {"eye": [66, 9, 50], "target": [14, 1, 10], "mm": 26}}),
        ("9 RASOTERRA SULLA SPIAGGIA", "alba", 0, {"ships": [], "island": ISOLA, "lightTweak": {"elev": 26, "front": 0.8, "sun": "#ffdcb8", "sun_i": 4.4, "hemi_sky": "#c4c8ec", "hemi_i": 1.4},
                                                  "cam": {"eye": [36, 1.6, 26], "target": [12, 3, 4], "mm": 24}}),
        ("8 LA COSTA DALLA NAVE, GIORNO", "giorno", 0, {"island": {"x": -10, "z": -120, "r": 36},
                                                  "ships": [{"tipo": "caravella", "x": 0, "z": 0, "ry": 1.2}],
                                                  "cam": {"eye": [12, 6, 16], "target": [-6, 3, -60], "mm": 30}}),
    ],
    "lucayan": [
        ("9 IL VILLAGGIO DALLA NAVE, ALBA", "alba", 0, {"ships": [], "island": dict(ISOLA, villaggio={"a": 0.6}), "lightTweak": LT_ISOLA,
                                                  "cam": {"eye": [78, 7, 56], "target": [18, 3, 13], "mm": 34}}),
        ("9 VILLAGGIO, GIORNO (PIU' VICINO)", "giorno", 0, {"ships": [], "island": dict(ISOLA, villaggio={"a": 0.6}),
                                                  "cam": {"eye": [52, 9, 40], "target": [18, 2.5, 13], "mm": 30}}),
        ("8 LA COSTA DALLA NAVE", "giorno", 0, {"island": {"x": -10, "z": -120, "r": 36, "villaggio": {"a": 1.4}},
                                                  "ships": [{"tipo": "caravella", "x": 0, "z": 0, "ry": 1.2}],
                                                  "cam": {"eye": [12, 6, 16], "target": [-6, 3, -60], "mm": 30}}),
    ],
    "palos": [
        ("3 PALOS DALL'ALTO, MATTINA", "giorno", 0, {"calm": 0.35, "porto": {"z": 14}, "ships": [{"tipo": "nao", "x": 0, "z": 0, "ry": 0}],
                                                  "cam": {"eye": [-10, 48, -46], "target": [0, 2, 16], "mm": 26}}),
        ("3 IL MOLO, BASSO", "giorno", 0, {"calm": 0.35, "porto": {"z": 14}, "ships": [{"tipo": "nao", "x": 0, "z": 0, "ry": 0}],
                                                  "cam": {"eye": [22, 2.6, 9], "target": [0, 6, 6], "mm": 24}}),
        ("3 LA NAVE LASCIA IL MOLO", "alba", 0, {"calm": 0.5, "porto": {"z": 14}, "ships": [{"tipo": "nao", "x": -6, "z": -14, "ry": 0.25},
                                                  {"tipo": "caravella", "x": -34, "z": -24, "ry": 0.2, "phase": 0.4}],
                                                  "cam": {"eye": [40, 14, -46], "target": [-4, 4, 0], "mm": 26}}),
    ],
    "mappa": [
        ("2 MAPPA 1492: TUTTO", "giorno", 0, {"place": "mappa_1492", "route": 1.0,
                                             "cam": {"eye": [-28, 112, 38], "target": [-28, 0, 6], "mm": 30}}),
        ("2 DOLLY SULLA SPAGNA", "giorno", 0, {"place": "mappa_1492", "route": 0.12,
                                             "cam": {"eye": [-6, 24, 10], "target": [-6, 0, 1], "mm": 30}}),
        ("2 LA ROTTA VERSO OVEST", "giorno", 0, {"place": "mappa_1492", "route": 0.6,
                                             "cam": {"eye": [-36, 46, 30], "target": [-40, 0, 10], "mm": 28}}),
    ],
}


def still(label, sky, storm, extra, t=1.0):
    if sky == "tempesta":
        t = 4.97                                       # dentro il lampo (62% del periodo di 8 s)
    spec = {"name": "prova_columbus", "style": "v3", "sky": sky, "loop": False,
            "world3d": dict({"place": "oceano", "loop_period": 8, "ships": FLOTTA, "storm": storm}, **extra),
            "scenes": [{"name": "X", "duration": 2.0}]}
    ws = world_spec(spec)
    raw = next(iter(frames(ws, [(t, t)])))
    return finish_frame(raw, spec, sky_backdrop(spec), t)


def sheet(name):
    OUT.mkdir(parents=True, exist_ok=True)
    tiles = []
    for label, sky, storm, extra in SHOTS[name]:
        print("...", label, flush=True)
        tiles.append((label, Image.fromarray(still(label, sky, storm, extra))))
    w, h = tiles[0][1].size
    sh = Image.new("RGB", (w * len(tiles) + 8 * (len(tiles) - 1), h + 20), (20, 16, 24))
    d = ImageDraw.Draw(sh)
    for i, (label, im) in enumerate(tiles):
        sh.paste(im, (i * (w + 8), 20))
        d.text((i * (w + 8) + 4, 4), label, fill=(240, 230, 210))
    out = OUT / f"01_prova_{name}.png"
    sh.save(out)
    print(out)


if __name__ == "__main__":
    sheet(sys.argv[1] if len(sys.argv) > 1 else "mare")
