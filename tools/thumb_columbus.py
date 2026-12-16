"""Thumbnail 9:16 di Columbus v2 in stile IMPACT (Giulio, 16/12): scena 1, Alex aggrappato alla tavola, senza
Spicchio. Fondo verde IMPACT, outline avorio attorno ad Alex e alla tavola, dietro Alex "CRISTOFORO" (bianco) e
"COLOMBO" (rosso) col font dei titoli IMPACT (ARCADE). Firma @8bititaly in basso al centro, come la thumbnail
approvata di "Who is Alex Donghi?".

    COLUMBUS_PERGAMENA=1 python3 -m tools.thumb_columbus [t]
"""
import os
import sys

import numpy as np
from PIL import Image

from tools import proof_columbus_v2 as P
from tools import impact_frame as IF
from engine.gfx import arcade_font as AF
from engine.gfx import hud_v2 as HV

W, H = P.W, P.H
BIANCO = (np.array([255, 255, 255]), np.array([226, 230, 236]))
ROSSO = (np.array([0xE8, 0x43, 0x2C]), np.array([0xB0, 0x26, 0x1A]))


def parola(img, testo, col, sx, sy, cy, prof=3):
    """Scritta ARCADE nello stile IMPACT di "WHO AM I?" (faccia crema o rossa con fondo dithered, bordo ed estrusione
    verde scuro), ma allungata in verticale (sy > sx) come i font "stretched" (Giulio, 16/12)."""
    m = np.repeat(np.repeat(AF.text_mask(testo, spacing=1), sy, 0), sx, 1)
    h, w = m.shape
    x0, y0 = (W - w) // 2, int(cy - h / 2)
    full = np.zeros((H, W), bool)
    full[y0:y0 + h, x0:x0 + w] = m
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
        face = np.where(basso[..., None], ROSSO[1], ROSSO[0])
    else:
        face = np.where(basso[..., None], np.array([0xEE, 0xE8, 0x8C]), IF.PAL[4])
    img[full] = face[full]
    if col != "rosso":
        img[full & ~IF.shift(full, 1, 0)] = [255, 255, 240]


def main(t=8.0):
    from engine.web3d import frames
    import json
    pal = json.load(open(os.path.join(P.TMP, "palette.json")))
    lv, chi = P.bocche()
    i = int(round(t * P.FPS))
    s = dict(P.scena(i / P.FPS))
    assert s["n"] == 1, "la thumbnail viene dalla scena 1"
    for k in ("spi", "spi2d"):                               # Spicchio non presente
        s.pop(k, None)
    P.scena = lambda _t: s                                    # solo il mondo e Alex: niente grafica
    P.sottotitolo = lambda _t: ""
    P.battuta = lambda _t: None
    P.scritta = lambda *a: None
    P.grafica = lambda *a: None
    spec = dict(P.spec_of_cache(s), _palette_v3=pal)
    tt = [(i / P.FPS, P.anim_time(spec, i / P.FPS))]
    ws = P.world_spec(spec)
    raw = next(iter(frames(ws, tt)))
    senza = next(iter(frames(dict(ws, tavola=None), tt)))
    dp = P.profondita(next(iter(frames(dict(ws, depthPass=True), tt)))) if P.con_profondita(s) else None
    bd = P.sky_backdrop(spec)
    fin = P.finish_frame(raw, spec, bd, i / P.FPS)
    fin0 = P.finish_frame(senza, spec, bd, i / P.FPS)
    fr = P.disegna(i, fin, lv, chi, dp)
    tav = (np.abs(fin.astype(int) - fin0.astype(int)).sum(-1) > 40) & (fin[..., 0].astype(int) > fin[..., 2] + 10)
    lab, sizes = IF.components(tav)                           # solo il pezzo grande (la tavola), non ombre e riflessi
    tav = lab == max(sizes, key=sizes.get)
    tav = IF.erode(IF.dilate(tav, 1), 1)
    alex = np.any(fr != fin, axis=-1)
    m = IF.fill_holes(alex | tav)
    GIU = 28                                                  # Alex e tavola un po' più in basso: spazio per la scritta
    fr = np.concatenate([np.zeros((GIU, W, 3), np.uint8), fr[:H - GIU]])
    m = np.concatenate([np.zeros((GIU, W), bool), m[:H - GIU]])
    out = IF.to_green(fin.astype(float)).astype(np.uint8)
    parola(out, "CRISTOFORO", "crema", 2, 5, 50)
    parola(out, "COLOMBO", "rosso", 3, 6, 132)
    out[m] = fr[m]
    ring = IF.dilate(m, 4) & ~m
    edge = IF.dilate(m, 5) & ~IF.dilate(m, 4)
    out[edge] = IF.PAL[0]
    out[ring] = IF.IVORY
    f, y = "@8bititaly", H - 30
    w = HV.measure(f)
    HV.box(out, (W - w) // 2 - 8, y - 4, (W + w) // 2 + 8, y + 13)
    HV.text(out, f, (W - w) // 2, y)
    dst = os.path.join(P.OUT, "columbus_v2_thumbnail.png")
    Image.fromarray(out).resize((W * 3, H * 3), Image.NEAREST).save(dst)
    Image.fromarray(fr).resize((W * 2, H * 2), Image.NEAREST).save("/tmp/claude-0/s/922544198023/scratchpad/thumb_src.png")
    print(dst)


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 8.0)
