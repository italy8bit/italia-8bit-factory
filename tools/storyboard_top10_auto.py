"""STORYBOARD "Top 10 auto 2026" (PROVA, 17/12/2026): fotogrammi chiave a 360x640 nativi, disegnati in 2D come
anteprima del mondo 3D (blocchi che salgono, camera che li segue). Copione: docs/scripts/top10_auto_2026.md.

Livelli: fondo (cielo giorno, tetti lontani, pavimento) -> blocchi e auto (tools/auto_sprite.py) -> grafica separata
(nome MARCA/MODELLO, numero delle vendite, titoli ARCADE, cerchio parlante di Alex con fumetto, sottotitoli, firma).

    python3 -m tools.storyboard_top10_auto        -> output/top10_auto/03_storyboard.png
"""
from __future__ import annotations

import math
import os
import random
import sys
import textwrap

import numpy as np
from PIL import Image, ImageDraw

from engine.gfx import arcade_font as AF
from engine.gfx import cerchio_parlante as CP
from engine.gfx import hud_v2 as HV
from tools import auto_sprite as AS
from tools.auto_modelli import AUTO

W, H = 360, 640
OUT = os.path.join("output", "top10_auto")
S = 52.0                          # pixel per metro nelle scene delle auto
H_BASE = 4.0                      # altezza del blocco della n.10 (metri); gli altri in proporzione alle vendite
VENDITE = {"yaris": 27665, "mg_zs": 27835, "aygo_x": 28596, "clio": 30680, "yaris_cross": 33585, "c3": 34028,
           "grande_panda": 35120, "sandero": 41140, "avenger": 43869, "panda": 99612}
ORDINE = ["yaris", "mg_zs", "aygo_x", "clio", "yaris_cross", "c3", "grande_panda", "sandero", "avenger", "panda"]
COL = AS.colori_casuali()
H_BLOCCO = {k: H_BASE * v / VENDITE["yaris"] for k, v in VENDITE.items()}
FOOT = (184, 300)                 # dove sta il centro dell'auto (cima del blocco) nelle scene delle auto
ORIZZ = 236                       # orizzonte (camera quasi orizzontale: resta fermo anche quando la camera sale)

_cache = {}


def spr(key, s=S, blocco=0.0):
    k = (key, s, round(blocco, 2))
    if k not in _cache:
        _cache[k] = AS.sprite(key, COL[key], s=s, blocco=blocco)
    return _cache[k]


def incolla(fr, im, x, y):
    h, w = im.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = im[y0 - y:y1 - y, x0 - x:x1 - x]
    a = sub[..., 3] > 0
    fr[y0:y1, x0:x1][a] = sub[..., :3][a]


# ----------------------------------------------------------------------------------------------- fondo
def cielo(fr):
    for y in range(H):
        t = min(1.0, y / ORIZZ)
        fr[y] = (np.array([40, 104, 196]) * (1 - t) + np.array([150, 206, 240]) * t).astype(np.uint8)


def tetti(fr, sale=0.0):
    """Tetti italiani lontani (ocra, terracotta, un campanile): più la camera sale, più scendono sotto l'orizzonte."""
    rnd = random.Random(7)
    base = ORIZZ + 8 + int(sale * 1.2)
    x = -10
    while x < W + 10:
        w = rnd.randint(14, 30)
        h = rnd.randint(10, 22)
        muro = rnd.choice([(232, 196, 136), (222, 172, 112), (240, 214, 170), (212, 150, 100)])
        fr[max(0, base - h):base, max(0, x):min(W, x + w)] = muro
        for i in range(w // 2 + 2):   # tetto a due falde, terracotta
            y = base - h - (w // 2 + 1 - i) // 2
            for xx in (x + i, x + w - 1 - i):
                if 0 <= xx < W and 0 <= y < H:
                    fr[max(0, y):base - h, xx] = (176, 72, 44)
        for k in range(2):
            fx = x + 3 + k * (w // 2)
            if 0 <= fx < W - 2:
                fr[base - h + 4:base - h + 7, fx:fx + 2] = (90, 60, 50)
        if rnd.random() < 0.12:   # campanile
            fr[max(0, base - h - 26):base - h, max(0, x + 2):min(W, x + 8)] = (226, 182, 120)
            fr[max(0, base - h - 30):base - h - 26, max(0, x + 1):min(W, x + 9)] = (176, 72, 44)
        x += w + rnd.randint(0, 4)
    fr[base:, :] = (204, 206, 214)                                 # pavimento chiaro
    yy = np.arange(base, H)[:, None]
    fr[base:, :][((yy - base) % 24 == 0).repeat(W, 1)] = (186, 190, 200)   # giunti del pavimento


def fondo(fr, sale=0.0):
    cielo(fr)
    tetti(fr, sale)


def bagliore(fr, ang):
    """Bagliore pop pixelato che ruota (hook): raggi gialli e arancio alternati, centro chiaro, bordo puntinato."""
    cx, cy = 180, 330
    yy, xx = np.mgrid[:H, :W]
    a = (np.degrees(np.arctan2(yy - cy, xx - cx)) - ang) % 360
    raggio = np.hypot(xx - cx, yy - cy)
    settore = (a // 22.5).astype(int) % 2
    by = AS.BAYER[yy % 4, xx % 4]
    giallo, arancio, crema = np.array([252, 206, 64]), np.array([240, 128, 44]), np.array([255, 246, 210])
    img = np.where(settore[..., None] == 0, giallo, arancio)
    t = np.clip(raggio / 150.0, 0, 1)
    centro = (1 - t) ** 2 + (by - 0.5) * 0.25 > 0.35
    img[centro] = crema
    fr[:] = img.astype(np.uint8)


# ----------------------------------------------------------------------------------------------- grafica
def etichetta(fr, key, x, y_top_auto):
    et = np.asarray(AS.etichetta(AUTO[key][0]))
    incolla(fr, et, x - et.shape[1] // 2, y_top_auto - et.shape[0] - 6)


def numero(fr, key, x, y):
    n = f"{VENDITE[key]:,}"
    im = np.asarray(AF.render(n, "gold"))
    incolla(fr, im, x - im.shape[1] // 2, y)
    HV.text(fr, "CARS SOLD", x - HV.measure("CARS SOLD") // 2, y + im.shape[0] + 3)


def titolo(fr, alto=True, basso=True):
    if alto:
        im = np.asarray(AF.render("TOP 10", "gold", 2))
        incolla(fr, im, (W - im.shape[1]) // 2, 104)
        y2 = 104 + im.shape[0] + 4
        im = np.asarray(AF.render("BEST SELLING CARS", "cream"))
        incolla(fr, im, (W - im.shape[1]) // 2, y2)
    if basso:
        im = np.asarray(AF.render("OF 2026 IN ITALY", "cream"))
        incolla(fr, im, (W - im.shape[1]) // 2, 470)


def domanda(fr, righe):
    y = 104
    for t, st in righe:
        im = np.asarray(AF.render(t, st))
        incolla(fr, im, (W - im.shape[1]) // 2, y)
        y += im.shape[0] + 4


def sottotitolo(fr, testo):
    righe = textwrap.wrap(testo, 50)
    y0 = 550 - (len(righe) - 1) * 6
    for i, r in enumerate(righe):
        w = HV.measure(r)
        HV.box(fr, (W - w) // 2 - 6, y0 + 12 * i - 4, (W + w) // 2 + 6, y0 + 12 * i + 11)
        HV.text(fr, r, (W - w) // 2, y0 + 12 * i)


def firma(fr):
    HV.text(fr, "@8bititaly", 12, 622)


def cerchio(fr, testo, i=0, expr=None, posto=("basso", "sinistra")):
    CP.cerchio(fr, "alex", i, testo, talk=1, expr=expr, posto=posto)


# ----------------------------------------------------------------------------------------------- scene
def auto_su_blocco(fr, key, cx, foot_y, h, s=S, flash=False):
    im, foot = spr(key, s, h)
    if flash:   # l'auto compare: un fotogramma più chiaro con scintille
        im = im.copy()
        m = im[..., 3] > 0
        im[..., :3][m] = (im[..., :3][m].astype(int) * 0.5 + 128).astype(np.uint8)
    incolla(fr, im, cx - foot[0], foot_y - foot[1])
    top = foot_y - foot[1]
    return top


def faccia(key, s=S):
    """Centro della faccia davanti del blocco, rispetto al punto a terra dell'auto (per il numero)."""
    a = AUTO[key][0]
    cam = AS.Camera(s, 30.0, 8.0)
    c = np.array([a["L"] / 2, 0, 0])
    p, _ = cam.p(np.array([(-0.35, 0.0, -0.55), (a["L"] / 2, 0.0, 0.0)]), c)
    return int(round(p[0, 0] - p[1, 0])), int(round(p[0, 1] - p[1, 1]))


def scena_auto(key, prog=1.0, testo=None, mostra_num=True, prev=True, flash=False, i=0, nome=True):
    """Scena di un'auto: blocco (che sale fino a prog), auto sopra, a sinistra il blocco precedente più basso."""
    fr = np.zeros((H, W, 3), np.uint8)
    n = ORDINE.index(key)
    h = H_BLOCCO[key]
    sale = (h - H_BASE) * S * 0.25
    fondo(fr, sale)
    terra = FOOT[1] + int(h * S * 0.98)            # dove sta il pavimento sotto i blocchi
    if prev and n > 0:
        pk = ORDINE[n - 1]
        ph = H_BLOCCO[pk]
        auto_su_blocco(fr, pk, FOOT[0] - 190, terra - int(ph * S * 0.98), ph)
    hh = max(0.05, h * prog)
    top = auto_su_blocco(fr, key, FOOT[0], terra - int(hh * S * 0.98), hh, flash=flash)
    if prog >= 1.0 and nome:
        etichetta(fr, key, FOOT[0], top)
        if mostra_num:
            dx, _ = faccia(key)
            numero(fr, key, FOOT[0] + dx, FOOT[1] + 16)
    if testo:
        cerchio(fr, testo, i)
    firma(fr)
    return fr


def scena_hook(key, ang, voce, titoli=True, i=0):
    fr = np.zeros((H, W, 3), np.uint8)
    bagliore(fr, ang)
    im, foot = spr(key, 60.0, 0.0)
    incolla(fr, im, 180 - im.shape[1] // 2, 390 - im.shape[0])
    titolo(fr, titoli, titoli)
    if voce:
        sottotitolo(fr, voce)
    firma(fr)
    return fr


def scena_panda_sale(i=0):
    """La camera sale lungo il blocco della Panda; sotto a sinistra l'Avenger resta indietro."""
    fr = np.zeros((H, W, 3), np.uint8)
    fondo(fr, 220)
    pk = "avenger"
    auto_su_blocco(fr, pk, FOOT[0] - 190, 560, H_BLOCCO[pk])
    im, foot = spr("panda", S, H_BLOCCO["panda"])
    incolla(fr, im, FOOT[0] - foot[0], 120 - foot[1])               # la cima è ancora sopra, la camera la insegue
    for k in range(5):                                              # linee di velocità sul blocco
        x = 120 + k * 22
        fr[200 + k * 37:260 + k * 37, x:x + 2] = (255, 246, 210)
    cerchio(fr, "One: *Fiat Panda*.", i, posto=("basso", "sinistra"))
    firma(fr)
    return fr


def scena_panda_larga(i=0):
    """Pull-back: gli ultimi 4 blocchi a confronto, la Panda più del doppio dell'Avenger."""
    fr = np.zeros((H, W, 3), np.uint8)
    cielo(fr)
    tetti(fr, 0)
    s = 16.0
    terra = 520
    xs = {"grande_panda": 52, "sandero": 124, "avenger": 196, "panda": 284}
    for k, x in xs.items():
        im, foot = spr(k, s, H_BLOCCO[k])
        y = terra - im.shape[0]
        incolla(fr, im, x - foot[0], y + 2)
    im = np.asarray(AF.render("99,612", "gold"))
    incolla(fr, im, 284 - im.shape[1] // 2, 104)
    im = np.asarray(AF.render("2.3X", "gold", 2))
    incolla(fr, im, 150 - im.shape[1] // 2, 150)
    HV.text(fr, "MORE THAN DOUBLE", 150 - HV.measure("MORE THAN DOUBLE") // 2, 186)
    cerchio(fr, "More than *double* the number two.", i, posto=("basso", "sinistra"))
    firma(fr)
    return fr


def scena_finale(i=0):
    fr = scena_auto("panda", mostra_num=False, prev=False, nome=False)
    domanda(fr, [("WHO BEATS", "cream"), ("THE PANDA", "gold"), ("IN 2027?", "cream")])
    cerchio(fr, "Who beats it? ... *Capisci?*", i, expr="capisci")
    return fr


# ----------------------------------------------------------------------------------------------- quadri
VOCE_HOOK = "The 10 best-selling cars of 2026 in Italy... the first one will shock you!"
QUADRI = [
    (0.0, "HOOK: bagliore che gira, le 10 auto si scambiano", lambda: scena_hook("yaris", 0, VOCE_HOOK)),
    (2.5, "HOOK: un'auto ogni battito (0,5 s)", lambda: scena_hook("c3", 50, VOCE_HOOK)),
    (5.5, "HOOK: l'ultima, i titoli escono", lambda: scena_hook("grande_panda", 110, None, titoli=False)),
    (6.6, "10 YARIS: il blocco sale, l'auto compare", lambda: scena_auto("yaris", 0.6, "Ten: *Toyota Yaris*.",
                                                                       prev=False, flash=True)),
    (8.5, "10 YARIS: fermo, numero e nome", lambda: scena_auto("yaris", 1.0, "Small, hybrid, sips fuel like *espresso*.",
                                                              prev=False)),
    (12.5, "9 MG ZS", lambda: scena_auto("mg_zs", 1.0, "Chinese-owned, parked all over *Italy*.")),
    (16.5, "8 AYGO X", lambda: scena_auto("aygo_x", 1.0, "It parks where nobody should. *Capisci?*")),
    (20.5, "7 CLIO", lambda: scena_auto("clio", 1.0, "The *French classic* Italians keep choosing.")),
    (24.5, "6 YARIS CROSS", lambda: scena_auto("yaris_cross", 1.0, "A Yaris that went to the *gym*.")),
    (28.5, "5 C3", lambda: scena_auto("c3", 1.0, "Comfort first. Italians love a *soft ride*.")),
    (32.5, "4 GRANDE PANDA", lambda: scena_auto("grande_panda", 1.0, "The Panda's *big sister*. Already a hit.")),
    (37.0, "3 SANDERO", lambda: scena_auto("sandero", 1.0, "Simple, honest, king of *LPG*. *Capisci?*")),
    (42.0, "2 AVENGER (pausa di 1 battito prima)", lambda: scena_auto("avenger", 1.0,
                                                                       "American badge, built in Poland, loved in *Italy*.")),
    (46.0, "1 PANDA: il blocco non si ferma, la camera sale", scena_panda_sale),
    (50.0, "1 PANDA: pull-back, 2.3X", scena_panda_larga),
    (55.0, "CHIUSURA: domanda, Capisci? e occhiolino", scena_finale),
    (59.9, "LOOP: si torna all'hook (= primo fotogramma)", lambda: scena_hook("yaris", 0, VOCE_HOOK)),
]


def main(argv):
    sel = [int(a) for a in argv] or list(range(1, len(QUADRI) + 1))
    tiles = []
    for n, (t, lab, f) in enumerate(QUADRI, 1):
        if n not in sel:
            continue
        print("...", n, lab, flush=True)
        tiles.append((f"{n}  {t:.1f} s  {lab}", Image.fromarray(f())))
    cols = min(6, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (W + 8) - 8, rows * (H + 22)), (20, 16, 24))
    d = ImageDraw.Draw(sh)
    for i, (lab, im) in enumerate(tiles):
        x, y = (i % cols) * (W + 8), (i // cols) * (H + 22)
        sh.paste(im, (x, y + 20))
        d.text((x + 4, y + 4), lab, fill=(240, 230, 210))
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, "03_storyboard.png" if not argv else "03_storyboard_prova.png")
    sh.save(out)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
