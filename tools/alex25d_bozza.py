"""BOZZA ALEX 2.5D (10/12/2026): foglio da guardare che mostra cosa vuol dire "Alex 2.5D" (docs/ALEX_2_5D.md).

Sfondo: il porticciolo ligure (banchina) in stile v3, stessa camera dei fogli orari, tre orari.
Alex è disegnato in 2D in codice (characters/alex.py, colori approvati) ma sta nel mondo 3D in METRI:
la camera 3D dice dove cadono i piedi e quanto è alto in pixel (circa 2 m con le orecchie), sotto ha un'ombra
a terra e prende la luce dell'orario (characters/lupo_luce.grade). Niente grafica: è solo una prova di integrazione.

Uso: python3 -m tools.alex25d_bozza -> output/alex/10_bozza_2_5d.png
"""
from __future__ import annotations

import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from characters import alex as A
from characters import alex_anim as AA
from characters import lupo_luce as LU
from characters.base import lupo_base_v2 as B
from tools import fogli_orari as FO

W, H = 360, 640
SCENA = "porto_banchina"
SHOT = FO.SCENES[SCENA][1]["shots"][0]
PAL = B.palette("notte", eyes="verde")           # colori approvati di Alex (Bibbia 2.4)
ALTEZZA_M = 2.0                                  # Alex con le orecchie
PX_K1 = 160                                      # pixel di Alex (orecchie comprese) a k = 1


def proietta(p):
    """Punto del mondo (m) -> (x, y) sullo schermo 360x640 e pixel per metro, come la camera three.js del luogo."""
    e = np.array(SHOT["eye"], float)
    fw = np.array(SHOT["target"], float) - e
    fw /= np.linalg.norm(fw)
    rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt)
    up = np.cross(rt, fw)
    fov = 2 * math.atan(12 / SHOT.get("mm", 35))
    foc = (H / 2) / math.tan(fov / 2)
    d = np.asarray(p, float) - e
    zc = d @ fw
    return W / 2 + foc * (d @ rt) / zc, H / 2 - foc * (d @ up) / zc, foc / zc


def ombra(fr, x, y, rx, ry, a=0.62):
    yy, xx = np.ogrid[:H, :W]
    m = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 <= 1
    fr[m] = (fr[m].astype(np.float32) * a).astype(np.uint8)


def metti_alex(fr, piedi, vista="34", luce="giorno", specchio=False, f=0, expr=None):
    """Alex con i piedi nel punto `piedi` (metri): scala dalla prospettiva, ombra a terra, luce dell'orario."""
    sx, sy, pxm = proietta(piedi)
    k = ALTEZZA_M * pxm / PX_K1
    x, g = int(round(sx)), int(round(sy))
    ombra(fr, x, g + 1, 30 * k, 4.5 * k)
    F = B.Fig(W, H, PAL)
    F.rgb[:] = fr
    A.draw(F, x, g, k, vista, posa=AA.posa(vista, f, k), expr=expr or AA.espressione(f), specchio=specchio)
    out = LU.grade(F.rgb, F.alpha, luce)
    return out, k


def main(out="output/alex/10_bozza_2_5d.png"):
    orari = [("giorno", "giorno"), ("tramonto", "tramonto"), ("sera", "notte")]
    with ThreadPoolExecutor(3) as ex:
        bgs = dict(zip([o for o, _ in orari], ex.map(lambda o: FO.render(SCENA, o[0]), orari)))
    # banchina: piano a y = 0 tra z 0 e 16 (world/places/porto.js). Vicino: alto circa un terzo dello schermo.
    vicino, lontano = (-1.4, 0.0, 3.6), (-0.9, 0.0, 0.2)
    pan, cap = [], []
    # 1. lo sfondo 3D da solo
    pan.append(bgs["giorno"].copy()); cap.append(("1. MONDO 3D", "il porto in three.js, stile V3, senza Alex"))
    # 2. Alex messo nel mondo
    fr, k = metti_alex(bgs["giorno"].copy(), vicino, "34", "giorno", expr="capisci")
    pan.append(fr); cap.append(("2. ALEX NEL MONDO", f"piedi a terra in metri, alto 2 m, ombra (k {k:.2f})"))
    # 3. prospettiva e viste: più lontano = più piccolo, girato = altro disegno
    fr, _ = metti_alex(bgs["giorno"].copy(), lontano, "profilo", "giorno", specchio=True)
    fr, _ = metti_alex(fr, vicino, "davanti", "giorno", expr="sorriso vero")
    pan.append(fr); cap.append(("3. PROSPETTIVA E VISTE", "lontano più piccolo; davanti e profilo = 2 disegni"))
    # 4-5. luce dell'orario: i colori restano quelli di Alex, cambia solo la luce sopra
    for o, luce in (("tramonto", "tramonto"), ("sera", "notte")):
        fr, _ = metti_alex(bgs[o].copy(), vicino, "34", luce, expr="odio amo")
        pan.append(fr); cap.append((f"{len(pan)}. LUCE: {o.upper()}", "stessi colori, luce e bordo dell'orario"))

    S, g, top, bot = 2, 20, 90, 96
    sheet = Image.new("RGB", (len(pan) * (W * S + g) + g, top + H * S + bot), (14, 18, 28))
    d = ImageDraw.Draw(sheet)
    fb, fs, fc = FO._fonts()
    d.text((g, 14), "BOZZA: ALEX DONGHI 2.5D", font=fb, fill=(244, 170, 60))
    d.text((g, 62), "Disegno 2D in codice dentro il mondo 3D: posizione in metri, prospettiva, ombra, luce dell'orario. "
                    "Dettagli: docs/ALEX_2_5D.md", font=fs, fill=(236, 244, 248))
    for i, (im, (t1, t2)) in enumerate(zip(pan, cap)):
        x = g + i * (W * S + g)
        sheet.paste(Image.fromarray(im).resize((W * S, H * S), Image.NEAREST), (x, top))
        d.text((x, top + H * S + 10), t1, font=fc, fill=(110, 200, 224))
        d.text((x, top + H * S + 46), t2, font=fs, fill=(200, 210, 220))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print("  scritto", out)


if __name__ == "__main__":
    main()
