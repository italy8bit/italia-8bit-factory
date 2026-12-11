"""Foglio di revisione dei 20 loghi di "Made in Italy" (PROVA, per Giulio).

Ogni logo sta in assets/loghi/made_in_italy/NN_<nome>.(svg|png|jpg). Il logo non si ridisegna e non si deforma:
  - SVG: rasterizzato da Chromium (tools/svg_png.cjs) a 8x la misura finale;
  - poi ridotto alla griglia nativa (max LOGO_W x LOGO_H px, proporzioni intatte) e reso a pixel netti
    (alfa a soglia 50%), infine ingrandito 3x nearest come il video.
Ogni casella mostra il logo nativo su giallo dorato (il riempimento delle regioni) e sul mare della mappa.

Uso: python3 -m tools.loghi_sheet  ->  output/made_in_italy/loghi_sheet.png
"""
from __future__ import annotations

import glob
import os
import subprocess

import numpy as np
from PIL import Image

from tools.italia_mappa_sheet import ORDINE, testo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "assets", "loghi", "made_in_italy")
CACHE = os.path.join(ROOT, "output", "made_in_italy", "_cache")
LOGO_W, LOGO_H = 100, 44         # massimo in pixel nativi (100 px approvato da Giulio l'11/12)
ORO = (252, 200, 66)             # giallo dorato (GOLD dell'ARCADE)
MARE = (30, 112, 176)


def trova(i):
    f = sorted(glob.glob(os.path.join(DIR, f"{i:02d}_*")))
    f = [x for x in f if os.path.splitext(x)[1].lower() in (".svg", ".png", ".jpg", ".jpeg", ".webp")]
    return f[0] if f else None


def carica(path):
    if path.lower().endswith(".svg"):
        os.makedirs(CACHE, exist_ok=True)
        out = os.path.join(CACHE, os.path.basename(path) + ".png")
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(path):
            subprocess.run(["node", os.path.join(ROOT, "tools", "svg_png.cjs"), path, out, str(LOGO_W * 8)],
                           check=True, cwd=ROOT)
        path = out
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    # JPG/PNG/WebP senza trasparenza: è sfondo solo il colore dei bordi COLLEGATO ai bordi (riempimento dai bordi),
    # così il bianco dentro il logo (es. le lettere di Loacker) resta
    if a[..., 3].min() == 255:
        h, w = a.shape[:2]
        bord = np.concatenate([a[0, :, :3], a[-1, :, :3], a[:, 0, :3], a[:, -1, :3]])
        fondo = np.median(bord, 0)
        simile = np.abs(a[..., :3] - fondo).max(-1) < 48
        bg = np.zeros((h, w), bool)
        bg[0], bg[-1], bg[:, 0], bg[:, -1] = simile[0], simile[-1], simile[:, 0], simile[:, -1]
        while True:
            n = bg.copy()
            n[1:] |= bg[:-1]; n[:-1] |= bg[1:]; n[:, 1:] |= bg[:, :-1]; n[:, :-1] |= bg[:, 1:]
            n &= simile
            if (n == bg).all():
                break
            bg = n
        a[..., 3] = np.where(bg, 0, 255)
        # briciole di ritaglio vicino ai bordi della foto (es. una lettera tagliata): via il 3% esterno
        mh, mw = max(2, h * 3 // 100), max(2, w * 3 // 100)
        a[:mh, :, 3] = 0; a[-mh:, :, 3] = 0; a[:, :mw, 3] = 0; a[:, -mw:, 3] = 0
    # ritaglia al contenuto
    ys, xs = np.nonzero(a[..., 3] > 8)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return a


def nativo(a, box=None):
    """box: (larghezza, altezza) massime in px nativi; senza, LOGO_W x LOGO_H."""
    h, w = a.shape[:2]
    bw, bh = box or (LOGO_W, LOGO_H)
    s = min(bw / w, bh / h)
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    # riduzione per area con alfa premoltiplicato, poi soglia: pixel netti, colori del marchio
    pm = a.copy()
    pm[..., :3] *= pm[..., 3:4] / 255
    ch = [np.asarray(Image.fromarray(pm[..., c], "F").resize((nw, nh), Image.BOX)) for c in range(4)]
    r = np.stack(ch, -1)
    al = r[..., 3:4]
    rgb = np.where(al > 0, r[..., :3] * 255 / np.maximum(al, 1e-3), 0)
    return np.clip(rgb, 0, 255).astype(np.uint8), (al[..., 0] >= 80)   # 80: i tratti sottili non si spezzano


INK = (39, 29, 25)


def lum(c):
    c = np.asarray(c, np.float32)
    return c[..., 0] * 0.299 + c[..., 1] * 0.587 + c[..., 2] * 0.114


def posa(dst, x, y, rgb, m, fondo):
    """Posa il logo; se il contrasto col fondo è basso aggiunge un contorno scuro da 1 px (regola del prompt)."""
    h, w = m.shape
    d = np.sqrt(((rgb[m].astype(np.float32) - np.asarray(fondo, np.float32)) ** 2).sum(-1))
    if abs(lum(rgb[m]).mean() - lum(fondo)) < 70 or (d < 150).mean() > 0.3:
        o = np.zeros((h + 2, w + 2), bool)
        for dy in range(3):
            for dx in range(3):
                o[dy:dy + h, dx:dx + w] |= m
        sub = dst[y - 1:y + h + 1, x - 1:x + w + 1]
        sub[o] = INK
    sub = dst[y:y + h, x:x + w]
    sub[m] = rgb[m]


def main(path=os.path.join(ROOT, "output", "made_in_italy", "loghi_sheet.png")):
    K = 3
    cw, ch = 2 * (LOGO_W + 12) * K + 24, (LOGO_H + 12) * K + 64
    cols, rows = 4, 5
    W, H = cols * cw + 24, rows * ch + 70
    S = np.full((H, W, 3), (16, 26, 46), np.uint8)
    testo(S, 16, 14, "MADE IN ITALY: 20 LOGHI (NATIVI, QUI 3X)", scale=2)
    testo(S, 16, 40, "SINISTRA SU GIALLO DORATO, DESTRA SUL MARE. CONTORNO SCURO AUTOMATICO SE IL CONTRASTO E' BASSO", (160, 180, 200))
    for i, (_, reg, marca) in enumerate(ORDINE):
        n = i + 1
        cx, cy = 16 + (i % cols) * cw, 64 + (i // cols) * ch
        f = trova(n)
        testo(S, cx, cy, f"{n}. {reg.upper()}", (160, 180, 200))
        testo(S, cx, cy + 12, marca, (244, 170, 60), scale=2)
        bw, bh = (LOGO_W + 12), (LOGO_H + 12)
        for j, fondo in enumerate((ORO, MARE)):
            box = np.zeros((bh, bw, 3), np.uint8)
            box[:] = fondo
            if f:
                rgb, m = nativo(carica(f))
                posa(box, (bw - m.shape[1]) // 2, (bh - m.shape[0]) // 2, rgb, m, fondo)
            big = np.kron(box, np.ones((K, K, 1), np.uint8))
            x = cx + j * (bw * K + 8)
            S[cy + 34:cy + 34 + big.shape[0], x:x + big.shape[1]] = big
        if not f:
            testo(S, cx + 8, cy + 34 + bh * K // 2 - 4, "MANCA", (232, 60, 50), scale=2)
        else:
            testo(S, cx, cy + 36 + bh * K, os.path.basename(f)[:46], (120, 140, 160))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(S).save(path)
    print(path)
    return path


if __name__ == "__main__":
    main()
