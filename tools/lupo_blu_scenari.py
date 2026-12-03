"""PROVA (non definitiva): il lupo blu con gli occhi verdi (Lupo base v2, sessione "Wolf mascot modular character
sheet", codice in characters/) al posto del lupo 3D, in 10 scenari in stile v3: 5 esterni e 5 interni, orari e luci
diverse. Il set 3D viene renderizzato SENZA il lupo 3D; il lupo 2D viene disegnato alla risoluzione d'uscita
(360x640) con l'altezza giusta per la prospettiva (due punti di aggancio: piedi e testa) e prende la luce della scena.
Uso: python3 -m tools.lupo_blu_scenari [nome ...] -> output/lupo_blu/<nn>_<nome>.png + output/lupo_blu/scenari.png"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from characters import lupo_luce as LU
from characters import lupo_pose as LP
from characters.base import lupo_base_v2 as B
from engine.web3d import frames
from engine.world_video import anim_time, finish_frame, sky_backdrop, world_spec

OUT = Path("output/lupo_blu")
WOLF_H = 1.25                     # altezza del lupo nel mondo (m), dalle piante dei piedi alla punta delle orecchie

# luci in più per il lupo 2D (le tre di base sono in characters/lupo_luce.py e non si toccano)
LU.LUCI.setdefault("alba", dict(palette="giorno", sole=(-1, 0), mul=(1.0, 0.86, 0.84), rim=(255, 200, 170), rim_a=0.7))
LU.LUCI.setdefault("interno", dict(palette="giorno", sole=(1, -1), mul=(1.0, 0.9, 0.78), rim=(255, 214, 150), rim_a=0.5))
LU.LUCI.setdefault("interno_sera", dict(palette="giorno", sole=(-1, -1), mul=(0.95, 0.78, 0.62), rim=(255, 180, 100), rim_a=0.65))
LU.LUCI.setdefault("interno_freddo", dict(palette="giorno", sole=(1, -1), mul=(0.92, 0.96, 1.04), rim=(220, 236, 255), rim_a=0.45))

# nome: (video base, cielo, luce del lupo, posa, espressione, piedi [x,y,z], modifiche a world3d, titolo)
SCENARI = {
    # ---------------------------------------------------------------- 5 esterni
    "porto_giorno": ("videos/porto_v2.json", "giorno", "giorno", "braccia giu", "sicuro", [-0.15, 0.0, 4.6],
                     {}, "Porticciolo ligure, mezzogiorno"),
    "campagna_alba": ("videos/campagna_v2.json", "alba", "alba", "saluto", "sicuro", [0.3, 0.0, 2.2],
                      {}, "Campagna toscana, alba"),
    "balcone_mattina": ("videos/balcone_v2.json", "giorno", "giorno", "braccia giu", "occhiolino", [-0.62, 0.0, -0.75],
                        {}, "Balcone, mattina"),
    "piazza_tramonto": ("videos/piazza_v2.json", "tramonto", "tramonto", "testa inclinata", "sicuro", [-1.05, 0.18, 3.0],
                        {}, "Piazzetta con la fontana, tramonto"),
    "porto_notte": ("videos/porto_v2.json", "notte", "notte", "braccia giu", "sicuro", [-0.35, 0.0, 2.6],
                    {"shots": [{"eye": [1.7, 1.55, 11.6], "target": [-3.6, 3.3, -3.0], "mm": 35}]}, "Porticciolo ligure, notte"),
    # ---------------------------------------------------------------- 5 interni (world/places/interni.js)
    "cucina_alba": ("videos/interni_v3.json", "alba", "interno", "saluto", "sicuro", [0.55, 0.0, -0.2],
                    {"room": "cucina"}, "Cucina di casa, alba (moka sul fuoco)"),
    "salumeria_giorno": ("videos/interni_v3.json", "giorno", "interno", "braccia giu", "occhiolino", [-0.55, 0.0, 0.1],
                         {"room": "salumeria"}, "Salumeria, mezzogiorno"),
    "barbiere_pomeriggio": ("videos/interni_v3.json", {"hour": 16.5}, "interno", "testa inclinata", "sicuro", [0.2, 0.0, 0.0],
                            {"room": "barbiere"}, "Barbiere, pomeriggio"),
    "trattoria_sera": ("videos/interni_v3.json", "tramonto", "interno_sera", "braccia giu", "risata", [0.45, 0.0, -0.6],
                       {"room": "trattoria"}, "Trattoria, sera"),
    "salotto_notte": ("videos/interni_v3.json", "notte", "interno_sera", "braccia giu", "sicuro", [0.35, 0.0, -0.4],
                      {"room": "salotto"}, "Salotto della nonna, notte (TV accesa)"),
}


def wolf_sprite(h_px, luce, pose, expr):
    """Lupo davanti, alto h_px pixel (piedi -> orecchie), con la luce della scena. -> (rgb, alpha, piede_x, piede_y)."""
    k = h_px / 160.0                                  # a k=1 il lupo base è alto 160 px
    W, H = int(200 * k) + 40, int(220 * k) + 20
    x, g = W // 2, H - 6
    F = B.Fig(W, H, B.palette(LU.LUCI[luce]["palette"], eyes="verde"))
    ex = B.EXPR.get(expr, B.EXPR["sicuro"]) if isinstance(expr, str) else expr
    LP.draw_front(F, x, g, k, LP.POSES[pose], expr=ex)
    rgb = LU.grade(F.rgb, F.alpha, luce)
    return rgb, F.alpha, x, g


def paste(img, rgb, alpha, fx, fy, foot_x, foot_y, shadow=(0.55, 0.6, 0.75)):
    out = img.copy()
    H, W = out.shape[:2]
    w = alpha.shape[1]
    rx, ry = w * 0.28, max(2.0, w * 0.035)            # ombra morbida sotto i piedi
    yy, xx = np.mgrid[0:H, 0:W]
    d = ((xx + 0.5 - foot_x) / rx) ** 2 + ((yy + 0.5 - foot_y) / ry) ** 2
    sh = d < 1
    out[sh] = (out[sh] * np.array(shadow)).astype(np.uint8)
    ys, xs = np.nonzero(alpha)
    tx, ty = xs + int(round(foot_x - fx)), ys + int(round(foot_y - fy))
    ok = (tx >= 0) & (tx < W) & (ty >= 0) & (ty < H)
    out[ty[ok], tx[ok]] = rgb[ys[ok], xs[ok]]
    return out


def render(name):
    video, sky, luce, pose, expr, feet, w3, title = SCENARI[name]
    spec = json.loads(Path(video).read_text())
    spec["style"] = "v3"
    spec["sky"] = sky
    spec["world3d"].update(w3)
    spec["world3d"]["wolf"] = False
    if feet is None:
        feet = spec["world3d"].get("feet", [0, 0, 0])
    spec["world3d"]["extraAnchors"] = {"_piedi": feet, "_testa": [feet[0], feet[1] + WOLF_H, feet[2]]}
    spec["world3d"]["anchors"] = ["_piedi", "_testa"]
    ws = world_spec(spec)
    bd = sky_backdrop(spec)
    t = 0.5
    (raw, anc), = frames(ws, [(t, anim_time(spec, t))], with_anchors=True)
    img = finish_frame(raw, spec, bd, t)
    sx = img.shape[1] / raw.shape[1]
    (px, py), (hx, hy) = anc["_piedi"], anc["_testa"]
    print(f"    {name}: piedi {px * img.shape[1] / raw.shape[1]:.0f},{py * img.shape[1] / raw.shape[1]:.0f}  alto {abs(py - hy) * img.shape[1] / raw.shape[1]:.0f} px")
    h = abs(py - hy) * sx
    rgb, alpha, fx, fy = wolf_sprite(h, luce, pose, expr)
    shadow = (0.62, 0.62, 0.78) if luce.startswith("interno") or luce == "notte" else (0.55, 0.6, 0.75)
    out = paste(img, rgb, alpha, fx, fy, px * sx, py * sx, shadow)
    return out, title


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    done = []
    for i, n in enumerate(SCENARI):
        if names and n not in names:
            continue
        im, title = render(n)
        Image.fromarray(im).resize((1080, 1920), Image.NEAREST).save(OUT / f"{i + 1:02d}_{n}.png")
        print("  scritto", OUT / f"{i + 1:02d}_{n}.png")
        done.append((im, title))
    if names:
        return
    W, H, g = 360, 640, 12
    cols = 5
    rows = (len(done) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (W + g) + g, rows * (H + 36) + 60), (14, 18, 28))
    dr = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); s = ImageFont.truetype("DejaVuSans.ttf", 15)
    except OSError:
        f = s = ImageFont.load_default()
    dr.text((g, 16), "PROVA: lupo blu (Lupo base v2) in 10 scenari, stile v3 - riga 1 esterni, riga 2 interni",
            font=f, fill=(236, 244, 248))
    for k, (im, title) in enumerate(done):
        x, y = g + (k % cols) * (W + g), 52 + (k // cols) * (H + 36)
        sheet.paste(Image.fromarray(im), (x, y))
        dr.text((x, y + H + 8), title, font=s, fill=(110, 200, 224))
    sheet.save(OUT / "scenari.png")
    print("  scritto", OUT / "scenari.png")


if __name__ == "__main__":
    main(sys.argv[1:])
