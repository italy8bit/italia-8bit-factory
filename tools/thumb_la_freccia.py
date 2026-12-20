"""Thumbnail 9:16 di "La freccia, questa sconosciuta" in stile IMPACT (Giulio, 20/12): 5 copertine da scene diverse.

    python3 -m tools.thumb_la_freccia      -> output/la_freccia/thumb_1..5.png (1080x1920) + thumb_foglio.png

Come Columbus v2: fondo verde IMPACT dal fotogramma, scritta "LA" (crema) + "FRECCIA" (rossa) col font dei titoli
allungato in verticale, il soggetto coi suoi colori e l'outline avorio, @8bititaly in basso al centro.
1 Alex e Spicchio in macchina, 2 primo piano della zampa sulla leva (freccia accesa), 3 il SUV dal basso,
4 Alex con le frecce e il "?", 5 la zampa coi 10 euro e il SUV.
"""
import json
import os

import numpy as np
from PIL import Image

from engine.gfx import hud_v2 as HV
from engine.world_video import finish_frame, sky_backdrop, world_spec
from tools import impact_frame as IF
from tools import proof_la_freccia as P
from tools import storyboard_la_freccia as SB
from tools.proof_columbus import profondita
from tools.thumb_columbus import parola

W, H = P.W, P.H

# (nome, istante, camera fissa o None = quella del video, espressioni (Alex, Spicchio), bocche (Alex, Spicchio),
#  altezza della scritta (cy di "LA", cy di "FRECCIA"))
BASSO = (452, 540)                       # scritta in basso su due righe
RIGA, RIGA_Y = "riga", 538               # una riga sola in basso, sotto i personaggi e sopra la firma
ALTO = (92, 196)
COPERTINE = [
    ("1_macchina", 6.3, SB.DUE, ("ma che fai", "sorpresa"), (2, 0), RIGA),
    ("2_leva", 21.07, None, None, None, RIGA),       # zampa alzata, la leva si vede sotto
    ("3_suv", 59.4, None, None, None, (92, 196)),
    ("4_punto", 46.0, SB.ALEX_MB, ("ma che fai", "neutro"), (2, 0), RIGA),
    ("5_dieci_euro", 76.5, None, None, None, ALTO),
]


def _faccia(img, full, col, y0, h, prof=3):
    ext = np.zeros_like(full)
    for k in range(1, prof + 1):
        ext |= IF.shift(full, k, k // 2 + 1)
    ext &= ~full
    rim = IF.dilate(full | ext, 2) & ~(full | ext)
    img[rim] = IF.PAL[0]
    img[ext] = IF.PAL[1]
    yy = (np.arange(H)[:, None] - y0) / max(1, h)
    b = IF.BAYER4[np.arange(H)[:, None] % 4, np.arange(W)[None, :] % 4]
    basso = (yy > 0.45) & ((yy - 0.45) / 0.55 * 1.4 > b)
    if col == "rosso":
        face = np.where(basso[..., None], np.array([0xB0, 0x26, 0x1A]), np.array([0xE8, 0x43, 0x2C]))
    else:
        face = np.where(basso[..., None], np.array([0xEE, 0xE8, 0x8C]), IF.PAL[4])
    img[full] = face[full]
    if col != "rosso":
        img[full & ~IF.shift(full, 1, 0)] = [255, 255, 240]


def riga(img, cy, sx=2, sy=6):
    """ "LA" crema + "FRECCIA" rossa su una riga sola (stile della scritta di Columbus, allungata in verticale)."""
    from engine.gfx import arcade_font as AF
    ms = [np.repeat(np.repeat(AF.text_mask(t, spacing=1), sy, 0), sx, 1) for t in ("LA", "FRECCIA")]
    gap = 7 * sx
    w = ms[0].shape[1] + gap + ms[1].shape[1]
    h = max(m.shape[0] for m in ms)
    x, y0 = (W - w) // 2, int(cy - h / 2)
    for m, col in zip(ms, ("crema", "rosso")):
        full = np.zeros((H, W), bool)
        full[y0:y0 + m.shape[0], x:x + m.shape[1]] = m
        _faccia(img, full, col, y0, h)
        x += m.shape[1] + gap


def titolo(img, cy):
    if cy == RIGA:
        riga(img, RIGA_Y)
        return
    parola(img, "LA", "crema", 3, 8, cy[0])
    parola(img, "FRECCIA", "rosso", 3, 8, cy[1])


def firma(img):
    f, y = "@8bititaly", H - 30
    w = HV.measure(f)
    HV.box(img, (W - w) // 2 - 8, y - 4, (W + w) // 2 + 8, y + 13)
    HV.text(img, f, (W - w) // 2, y)


def copertina(nome, t, cam, espr, bocche, cy):
    from engine.web3d import frames
    pal = json.load(open(os.path.join(P.TMP, "palette.json")))
    i = int(round(t * P.FPS))
    s = P.shot(i / P.FPS)
    spec = dict(P.spec_cache(s), _palette_v3=pal)
    if cam is not None:
        spec = dict(spec, world3d=dict(spec["world3d"], camFrames=[cam] * P.N))
        P.camera = lambda idd, u, d, c=cam: c
    if espr is not None:
        P.espressioni = lambda _t, e=espr: e
        P.talk = lambda _i, chi, b=bocche: b[0] if chi == "A" else b[1]
    P.grafica = lambda *a: None                                # niente sottotitoli né cerchi
    P.CER.cerchio = lambda *a, **k: None
    ws = world_spec(spec)
    tt = [(i / P.FPS, P.tau(i / P.FPS))]
    raw = next(iter(frames(ws, tt)))
    luogo = SB.SHOT[s[2]][0]
    dp = profondita(next(iter(frames(dict(ws, depthPass=True, soloDavanti=True), tt)))) if luogo in ("auto", "clip") \
        else None
    suv = profondita(next(iter(frames(dict(ws, depthPass=True, soloDavanti="suv"), tt)))) < 290 \
        if luogo not in ("auto", "clip") else np.zeros((H, W), bool)
    fin = finish_frame(raw, spec, sky_backdrop(spec), i / P.FPS)
    punto = s[2] == "3d"
    if punto:                                                 # il "?" lo si rimette sopra, alla fine
        P.punto_di_domanda = lambda fr, c, u: fr
    fr = P.disegna(i, fin.copy(), dp, None)
    chi = np.any(fr != fin, axis=-1)                         # personaggi e zampe disegnati sopra il mondo
    m = IF.fill_holes(IF.erode(IF.dilate(chi | suv, 1), 1))
    lab, sizes = IF.components(m)
    m = np.isin(lab, [k for k, n in sizes.items() if n > 300])  # via briciole e riflessi
    out = IF.to_green(fin.astype(float)).astype(np.uint8)
    titolo(out, cy)
    out[m] = fr[m]
    ring = IF.dilate(m, 4) & ~m
    edge = IF.dilate(m, 5) & ~IF.dilate(m, 4)
    out[edge] = IF.PAL[0]
    out[ring] = IF.IVORY
    if punto:
        out = SB.punto_di_domanda(out, P.camera(s[2], i / P.FPS - s[0], s[1] - s[0]))
    firma(out)
    dst = os.path.join(P.OUT, f"thumb_{nome}.png")
    Image.fromarray(out).resize((W * 3, H * 3), Image.NEAREST).save(dst)
    print(dst, flush=True)
    return out


def main():
    import importlib
    tiles = []
    for c in COPERTINE:
        importlib.reload(P)                                   # ogni copertina riparte dalle funzioni originali
        tiles.append(copertina(*c))
    sh = np.concatenate([np.pad(x, ((0, 0), (0, 6), (0, 0)), constant_values=20) for x in tiles], axis=1)
    Image.fromarray(sh).save(os.path.join(P.OUT, "thumb_foglio.png"))
    print(os.path.join(P.OUT, "thumb_foglio.png"))


if __name__ == "__main__":
    main()
