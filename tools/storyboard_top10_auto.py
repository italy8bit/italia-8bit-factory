"""STORYBOARD "Top 10 auto 2026" (PROVA, 17/12/2026): fotogrammi chiave a 360x640 nativi, disegnati in 2D come
anteprima del mondo 3D (blocchi che salgono, camera che li segue). Copione: docs/scripts/top10_auto_2026.md.

Livelli: fondo (cielo di notte, paese in silhouette, pavimento scuro; scena 1 e chiusura in IMPACT verde) -> blocchi e auto (tools/auto_sprite.py) -> grafica separata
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
S = 32.0                          # pixel per metro nelle scene delle auto (camera fissa: tutti i blocchi entrano)
TERRA = 470                       # pavimento fisso: la base di tutti i blocchi, alla base del cerchio di Alex
PASSO = 250                       # distanza tra un blocco e il precedente (pixel), senza sovrapporsi
H_BASE = 4.0                      # altezza del blocco della n.10 (metri); gli altri in proporzione alle vendite
VENDITE = {"yaris": 27665, "mg_zs": 27835, "aygo_x": 28596, "clio": 30680, "yaris_cross": 33585, "c3": 34028,
           "grande_panda": 35120, "sandero": 41140, "avenger": 43869, "panda": 99612}
ORDINE = ["yaris", "mg_zs", "aygo_x", "clio", "yaris_cross", "c3", "grande_panda", "sandero", "avenger", "panda"]
COL = AS.colori_casuali()
H_BLOCCO = {k: H_BASE * v / VENDITE["yaris"] for k, v in VENDITE.items()}
ORIZZ = 236                       # orizzonte (camera quasi orizzontale: resta fermo anche quando la camera sale)

_cache = {}


TRICOLORE = ["verde", "bianco", "rosso"]   # n.10 verde, n.9 bianco, n.8 rosso, n.7 verde... (Giulio 17/12)
LATO = 4.6                        # lato della base dei blocchi (metri), uguale per tutti
COL_BLOCCO = {k: TRICOLORE[i % 3] for i, k in enumerate(ORDINE)}


def spr(key, s=S, blocco=0.0):
    k = (key, s, round(blocco, 2))
    if k not in _cache:
        _cache[k] = AS.sprite(key, COL[key], s=s, blocco=blocco, blocco_col=COL_BLOCCO[key], blocco_lato=LATO)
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
# Notte (Giulio 17/12): cielo notturno, paese in silhouette scura dietro, pavimento semplice e scuro.
NOTTE_ALTO, NOTTE_ORIZZ = np.array([8, 10, 30]), np.array([34, 40, 78])
SILHOUETTE = (16, 17, 30)
PAVIMENTO = (24, 25, 36)


def cielo(fr, con_luna=True):
    W = fr.shape[1]                                                 # anche più largo dello schermo (camera che scorre)
    for y in range(H):
        t = min(1.0, y / ORIZZ) ** 1.5
        fr[y] = (NOTTE_ALTO * (1 - t) + NOTTE_ORIZZ * t).astype(np.uint8)
    rnd = random.Random(11)
    for _ in range(70 * W // 360):                                             # stelle fisse, piccole
        x, y = rnd.randrange(W), rnd.randrange(int(ORIZZ * 0.85))
        fr[y, x] = (200, 206, 230) if rnd.random() < 0.7 else (250, 240, 190)
    if con_luna:
        luna(fr)


def luna(fr):
    """Luna piccola a pixel, lontanissima: resta ferma anche quando la camera scorre."""
    cx, cy = 300, 64
    yy, xx = np.mgrid[:H, :fr.shape[1]]
    fr[(np.hypot(xx - cx, yy - cy) < 9) & ~(np.hypot(xx - cx - 4, yy - cy + 2) < 8)] = (244, 236, 200)


def paese(fr, base, scuro=SILHOUETTE, rnd_seed=7):
    """Silhouette del paesello: case con tetto a falde, un campanile e una cupola, tutto in un colore."""
    W = fr.shape[1]
    rnd = random.Random(rnd_seed)
    x = -10
    while x < W + 10:
        w = rnd.randint(14, 30)
        h = rnd.randint(10, 24)
        fr[max(0, base - h):base, max(0, x):min(W, x + w)] = scuro
        for i in range(w // 2 + 2):
            y = base - h - (w // 2 + 1 - i) // 2
            for xx in (x + i, x + w - 1 - i):
                if 0 <= xx < W and 0 <= y < H:
                    fr[max(0, y):max(0, base - h), xx] = scuro
        if rnd.random() < 0.10:   # campanile
            fr[max(0, base - h - 30):base - h, max(0, x + 2):min(W, x + 8)] = scuro
            fr[max(0, base - h - 34):base - h - 30, max(0, x + 3):min(W, x + 7)] = scuro
        x += w + rnd.randint(0, 4)
    for cx in range(96, W, 720):                                     # cupola (una ogni 720 px)
        cupola(fr, cx, base, scuro)


def cupola(fr, cx, base, scuro):
    yy, xx = np.mgrid[:H, :fr.shape[1]]
    fr[(np.hypot((xx - cx) * 1.0, (yy - (base - 34)) * 1.25) < 20) & (yy < base)] = scuro
    fr[max(0, base - 64):base - 52, cx - 1:cx + 2] = scuro


def tetti(fr, sale=0.0):
    """Paese lontano in silhouette: più la camera sale, più scende sotto l'orizzonte; sotto, pavimento scuro."""
    base = ORIZZ + 8 + int(sale * 1.2)
    paese(fr, base)
    fr[base:, :] = PAVIMENTO


def fondo(fr, sale=0.0):
    cielo(fr)
    tetti(fr, sale)


# ----------------------------------------------------------------------------------------------- IMPACT
# Stile IMPACT (Bibbia 8) per la scena 1 e la chiusura (Giulio 17/12): fondo verde monocromo, soggetto coi suoi
# colori e contorno avorio spesso, scritta gigante ARCADE dietro il soggetto.
VERDI = np.array([[0x1E, 0x3E, 0x06], [0x42, 0x73, 0x08], [0x7E, 0x9B, 0x17], [0xB2, 0xC9, 0x46],
                  [0xF9, 0xFA, 0xCD]], np.uint8)
AVORIO = (0xFB, 0xF6, 0xE2)


def fondo_impact(fr, ang):
    """Bagliore pop pixelato che ruota, nei verdi IMPACT, con il paese in silhouette verde scuro in basso."""
    cx, cy = 180, 330
    yy, xx = np.mgrid[:H, :W]
    a = (np.degrees(np.arctan2(yy - cy, xx - cx)) - ang) % 360
    raggio = np.hypot(xx - cx, yy - cy)
    settore = (a // 22.5).astype(int) % 2
    by = AS.BAYER[yy % 4, xx % 4]
    img = np.where(settore[..., None] == 0, VERDI[2], VERDI[1])
    t = np.clip(raggio / 170.0, 0, 1)
    img[(1 - t) ** 2 + (by - 0.5) * 0.25 > 0.42] = VERDI[3]
    img[(1 - t) ** 2 + (by - 0.5) * 0.25 > 0.62] = VERDI[4]
    fr[:] = img.astype(np.uint8)
    paese(fr, 520, tuple(int(c) for c in VERDI[0]))
    fr[520:] = VERDI[0]


def _sposta(m, dy, dx):
    o = np.zeros_like(m)
    h, w = m.shape
    o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return o


def parola_impact(fr, testo, y0, scala):
    """Scritta gigante IMPACT: faccia crema/giallo pallido, estrusione e bordo verde scuro (Bibbia 8.4)."""
    m = AF.text_mask(testo)
    scala = max(1, min(scala, 324 // m.shape[1]))                  # sempre dentro lo schermo, con margine
    m = np.repeat(np.repeat(m, scala, 0), scala, 1)
    h, w = m.shape
    full = np.zeros((H, W), bool)
    x0 = (W - w) // 2
    full[y0:y0 + h, max(0, x0):max(0, x0) + min(w, W)] = m[:, max(0, -x0):max(0, -x0) + min(w, W)]
    ext = np.zeros_like(full)
    for k in range(1, scala + 2):
        ext |= _sposta(full, k, k // 2 + 1)
    ext &= ~full
    rim = AF._dilate(full | ext, 2) & ~(full | ext)
    fr[rim] = VERDI[0]
    fr[ext] = VERDI[1]
    yy = (np.arange(H)[:, None] - y0) / h
    b = AS.BAYER[np.arange(H)[:, None] % 4, np.arange(W)[None, :] % 4]
    basso = (yy > 0.45) & ((yy - 0.45) / 0.55 * 1.4 > b)
    col = np.where(basso[..., None], np.array([0xEE, 0xE8, 0x8C]), VERDI[4])
    fr[full] = col[full]
    fr[full & ~_sposta(full, 1, 0)] = (255, 255, 240)
    return y0 + h


def contorno(im, r=3):
    """Contorno avorio continuo di r pixel attorno alla sagoma (Bibbia 8.3), senza toccare i colori."""
    a = im[..., 3] > 0
    a = np.pad(a, r)
    out = np.zeros((*a.shape, 4), np.uint8)
    out[AF._dilate(a, r)] = (*AVORIO, 255)
    out[r:-r, r:-r][im[..., 3] > 0] = im[im[..., 3] > 0]
    return out


# ----------------------------------------------------------------------------------------------- grafica
def etichetta(fr, key, x, y_top_auto):
    et = np.asarray(AS.etichetta(AUTO[key][0]))
    incolla(fr, et, x - et.shape[1] // 2, y_top_auto - et.shape[0] - 6)


def numero(fr, key, x, y, valore=None):
    n = f"{VENDITE[key] if valore is None else valore:,}"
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


# Cerchio di Alex sul pavimento scuro, sotto la base dei blocchi (Giulio, 17/12; eccezione Bibbia v1.7 punto 10)
CP.POSTI[("pavimento", "sinistra")] = (102, TERRA + 52)
PAV = ("pavimento", "sinistra")


def cerchio(fr, testo, i=0, expr=None, posto=PAV, talk=1, pop=0):
    CP.cerchio(fr, "alex", i, testo, talk=talk, expr=expr, posto=posto, pop=pop)


# ----------------------------------------------------------------------------------------------- scene
def auto_su_blocco(fr, key, cx, terra, h, s=S, flash=False):
    """Blocco con l'auto sopra, appoggiato al pavimento `terra` (il punto più basso del blocco). Ritorna
    (y in cima all'immagine, y del punto a terra dell'auto = cima del blocco)."""
    im, foot = spr(key, s, h)
    if flash:   # l'auto compare: un fotogramma più chiaro
        im = im.copy()
        m = im[..., 3] > 0
        im[..., :3][m] = (im[..., :3][m].astype(int) * 0.5 + 128).astype(np.uint8)
    y = terra - im.shape[0]
    incolla(fr, im, cx - foot[0], y)
    return y, y + foot[1]


def faccia(key, s=S):
    """Centro della faccia davanti del blocco, rispetto al punto a terra dell'auto (per il numero)."""
    a = AUTO[key][0]
    cam = AS.Camera(s, 30.0, 8.0)
    c = np.array([a["L"] / 2, 0, 0])
    p, _ = cam.p(np.array([(a["L"] / 2 - LATO / 2, 0.0, -0.55), (a["L"] / 2, 0.0, 0.0)]), c)
    return int(round(p[0, 0] - p[1, 0])), int(round(p[0, 1] - p[1, 1]))


def scena_auto(key, prog=1.0, testo=None, mostra_num=True, prev=True, flash=False, i=0, nome=True):
    """Scena di un'auto: camera fissa, pavimento fisso a TERRA; il blocco sale fino a prog; a sinistra, a PASSO
    pixel, il blocco precedente (più basso). Il cerchio di Alex sta sempre in basso a sinistra, alla base."""
    fr = np.zeros((H, W, 3), np.uint8)
    n = ORDINE.index(key)
    fondo(fr, 0)
    cx = 210
    if prev and n > 0:
        pk = ORDINE[n - 1]
        auto_su_blocco(fr, pk, cx - PASSO, TERRA, H_BLOCCO[pk])
    hh = max(0.05, H_BLOCCO[key] * prog)
    top, cima = auto_su_blocco(fr, key, cx, TERRA, hh, flash=flash)
    if prog >= 1.0 and nome:
        etichetta(fr, key, cx, top)
        if mostra_num:
            dx, _ = faccia(key)
            numero(fr, key, cx + dx, cima + 14)
    if testo:
        cerchio(fr, testo, i)
    firma(fr)
    return fr


def scena_hook(key, ang, voce, titoli=True, i=0):
    """Scena 1 in IMPACT: bagliore verde che gira, TOP 10 gigante dietro l'auto, l'auto col contorno avorio."""
    fr = np.zeros((H, W, 3), np.uint8)
    fondo_impact(fr, ang)
    if titoli:
        im = np.asarray(AF.render("BEST SELLING CARS", "cream"))
        incolla(fr, im, (W - im.shape[1]) // 2, 104)
        parola_impact(fr, "TOP 10", 150, 7)
    im, foot = spr(key, 60.0, 0.0)
    im = contorno(im)
    incolla(fr, im, 180 - im.shape[1] // 2, 392 - im.shape[0])
    if titoli:
        im = np.asarray(AF.render("OF 2026 IN ITALY", "cream"))
        incolla(fr, im, (W - im.shape[1]) // 2, 470)
    if voce:
        sottotitolo(fr, voce)
    firma(fr)
    return fr


def scena_panda_sale(i=0):
    """La camera sale lungo il blocco della Panda; sotto a sinistra l'Avenger resta indietro."""
    fr = np.zeros((H, W, 3), np.uint8)
    fondo(fr, 220)
    pk = "avenger"
    auto_su_blocco(fr, pk, 210 - PASSO, 640 + 150, H_BLOCCO[pk])   # la camera è salita: l'Avenger resta sotto
    im, foot = spr("panda", S, H_BLOCCO["panda"])
    incolla(fr, im, 210 - foot[0], 150 - foot[1])               # la cima è ancora sopra, la camera la insegue
    for k in range(5):                                              # linee di velocità sul blocco
        x = 120 + k * 22
        fr[200 + k * 37:260 + k * 37, x:x + 2] = (255, 246, 210)
    cerchio(fr, "One: *Fiat Panda*.", i)
    firma(fr)
    return fr


def scena_panda_larga(i=0, testo="More than *double* the number two.", scritte=True, talk=1):
    """Pull-back: gli ultimi 4 blocchi a confronto, la Panda più del doppio dell'Avenger."""
    fr = np.zeros((H, W, 3), np.uint8)
    cielo(fr)
    tetti(fr, 0)
    s = 14.0
    terra = TERRA
    xs = {"grande_panda": 56, "sandero": 140, "avenger": 224, "panda": 308}   # il cerchio ora sta sotto, sul pavimento
    for k, x in xs.items():
        im, foot = spr(k, s, H_BLOCCO[k])
        y = terra - im.shape[0]
        incolla(fr, im, x - foot[0], y + 2)
    im = np.asarray(AF.render("99,612", "gold"))
    incolla(fr, im, W - 12 - im.shape[1], 104)
    if scritte:
        im = np.asarray(AF.render("2.3X", "gold", 2))
        incolla(fr, im, 120 - im.shape[1] // 2, 150)
        HV.text(fr, "MORE THAN DOUBLE", 120 - HV.measure("MORE THAN DOUBLE") // 2, 186)
    if testo:
        cerchio(fr, testo, i, talk=talk)
    firma(fr)
    return fr


def scena_finale(i=0, capisci=False, ang=0, testo=None, talk=1, expr=None, scritta=3):
    """Chiusura in IMPACT: WHO BEATS / THE PANDA / IN 2027? gigante dietro la Panda col contorno avorio; Alex nel
    cerchio sul pavimento. scritta = quante righe della scritta gigante si vedono (entrano una per volta)."""
    fr = np.zeros((H, W, 3), np.uint8)
    fondo_impact(fr, ang)
    y = 104
    for n, riga in enumerate(["WHO BEATS", "THE PANDA", "IN 2027?"]):
        if n < scritta:
            y = parola_impact(fr, riga, y, 5) + 8
    im = contorno(spr("panda", 60.0, 0.0)[0])
    incolla(fr, im, 200 - im.shape[1] // 2, 360 - im.shape[0])
    if testo is None:
        testo, expr = ("*Capisci?*", "capisci") if capisci else ("Who beats the Panda in 2027?", expr)
    if testo:
        cerchio(fr, testo, i, expr=expr, talk=talk)
    firma(fr)
    return fr


# ----------------------------------------------------------------------------------------------- quadri
VOCE_HOOK = "The 10 best-selling cars of 2026 in Italy... the first one will shock you!"
QUADRI = [
    (0.0, "HOOK IMPACT: bagliore che gira, le 10 auto si scambiano", lambda: scena_hook("yaris", 0, VOCE_HOOK)),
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
    (55.0, "CHIUSURA IMPACT: la domanda", scena_finale),
    (58.0, "CHIUSURA IMPACT: Capisci? e occhiolino", lambda: scena_finale(capisci=True)),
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
