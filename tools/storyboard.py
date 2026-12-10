"""STORYBOARD di un video 3D senza renderizzare il video: un fotogramma per momento chiave, con la grafica
dello stile scelto, e sotto ogni riquadro: numero, tempo, tappa, cosa succede (battuta).
Inserti Anatomy (moka esplosa / in sezione) al posto della modalità "funzionamento" (world3d.isolate).

Uso: python3 -m tools.storyboard videos/<nome>.json v3 -> output/<nome>_storyboard_<stile>.png
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.gfx import hud_v2 as HV
from engine.web3d import frames
from engine.world_video import anim_time, put_sky, sky_backdrop, world_spec

SP = Path("output/tmp/storyboard")          # file di lavoro (output/tmp/ non va nei commit)
SP.mkdir(parents=True, exist_ok=True)
ROOT = Path(__file__).resolve().parents[1]


def anatomy_shots():
    """Fotografa le pagine Anatomy della moka (esplosa e in sezione, 3 momenti) -> PNG puliti."""
    out = ROOT / "output"
    subprocess.run(["node", "tools/anatomy/moka/build.mjs", "--apart"], check=True, capture_output=True)
    subprocess.run(["node", "tools/anatomy/moka/cutaway.mjs"], check=True, capture_output=True)
    js = SP / "sb_shot.cjs"
    js.write_text("""const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 900, height: 1600 }, deviceScaleFactor: 1 });
for (const [f, o] of process.argv.slice(2).map(a => a.split('='))) { await p.goto('file://' + f + '?still'); await p.waitForTimeout(300);
  await (await p.$('.iso-stage svg')).screenshot({ path: o, omitBackground: true }); } await b.close(); })();""")
    pairs = [(out / "moka_anatomy_apart.html", SP / "sb_apart.png")] + [(out / f"moka_sezione_{i}.html", SP / f"sb_cut{i}.png") for i in range(3)]
    subprocess.run(["node", str(js)] + [f"{a}={b}" for a, b in pairs], check=True, capture_output=True)
    return [b for _, b in pairs]


def fit(img: Image.Image, w, h):
    """Toglie lo sfondo della pagina Anatomy (blu #202755) e riduce la figura."""
    a = np.asarray(img.convert("RGBA")).copy()
    bgc = a[2, 2, :3].astype(int)
    a[(np.abs(a[..., :3].astype(int) - bgc).sum(-1) < 24), 3] = 0
    ys, xs = np.nonzero(a[..., 3])
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    im = Image.fromarray(a, "RGBA"); im.thumbnail((w, h), Image.NEAREST)
    return im


def anatomy_panel(paths, W, H, caption, labels):
    """Inserto in stile v2: fondo blu notte, figura Anatomy ridotta alla griglia (pixel della tavolozza), didascalia, etichette."""
    from tools.anatomy.pixelize import PAL
    bg = np.zeros((H, W, 3), np.uint8); bg[:] = HV.NAVY
    y, x = np.mgrid[0:H, 0:W]
    bg[((x * 7 + y * 13) % 97 == 0)] = (30, 44, 70)                         # grana leggera
    canvas = Image.fromarray(bg)
    n = len(paths)
    cw = W // n if n > 1 else W - 40
    for i, p in enumerate(paths):
        im = fit(Image.open(p), cw - 6, int(H * 0.66))
        canvas.paste(im, ((W - cw * n) // 2 + i * cw + (cw - im.width) // 2, 120), im)
    a = np.asarray(canvas.convert("RGB")).astype(float)
    d = ((a[:, :, None, :] - PAL[None, None]) ** 2).sum(-1)
    img = PAL[d.argmin(-1)].astype(np.uint8)
    keep = (np.abs(a - np.array(HV.NAVY)).sum(-1) < 30) | (np.abs(a - np.array((30, 44, 70))).sum(-1) < 10)
    img[keep] = a[keep].astype(np.uint8)
    sc = {"caption": caption, "events": [{"type": "label", "text": t, "at": at, "offset": off, "beat": 0} for t, at, off in labels]}
    ov = HV.OverlayV2({"bpm": 120}, [(0, 99, None, sc)], 30)
    ov.draw(img, 5.0, {})
    return img


def main(video, style):
    spec = json.loads(Path(video).read_text())
    spec["style"] = style
    ws = world_spec(spec)
    W, H = int(ws["width"]), int(ws["height"])
    beat = 60 / spec.get("bpm", 120)
    iso = [(d["t0"], d["t1"]) for d in spec["world3d"].get("isolate", [])]
    # momenti chiave: inizio di ogni battuta (al massimo 2 per tappa), 2 nel gancio
    shots, t0 = [], 0.0
    for sc in spec["scenes"]:
        d = float(sc["duration"])
        subs = [s for s in (sc.get("subtitle") or []) if isinstance(s, dict)]
        pick = [subs[0], subs[len(subs) // 2]] if len(subs) > 1 else subs
        if not subs:
            shots.append((t0 + d * 0.5, sc, None))
        for s in pick:
            shots.append((t0 + s["beat"] * beat + 0.4, sc, s))
        t0 += d
    shots = [s for s in shots if not any(a <= s[0] <= b for a, b in iso)]
    shots.sort(key=lambda s: s[0])
    bd = sky_backdrop(spec)
    imgs = list(frames(ws, [(t, anim_time(spec, t)) for t, _, _ in shots], with_anchors=False))
    panels = []
    for (t, sc, sub), img in zip(shots, imgs):
        img = put_sky(img, bd, t).copy()
        cap = re.sub(r"\*", "", sub["text"]).upper()[:34] if sub else sc["name"]
        sc2 = {"caption": cap, "subtitle": [{"text": sub["text"], "beat": 0, "dur": 99}] if sub else [], "events": []}
        HV.OverlayV2(spec, [(0, 99, None, sc2)], 30).draw(img, 9.0, {})
        panels.append((t, sc["name"], re.sub(r"\*", "", sub["text"]) if sub else "(gancio: titolo, sorso)", img))
    # inserti Anatomy al posto del "funzionamento"
    if iso:
        apart, c0, c1, c2 = anatomy_shots()
        ta = iso[0][0]
        panels.append((ta, "ANATOMY", "Inserto: la moka smontata pezzo per pezzo",
                       anatomy_panel([apart], W, H, "HOW IT WORKS: THE MOKA", [("LID", (240, 150), (20, -10)), ("FILTER", (180, 330), (40, -10)),
                                                                              ("BOILER", (180, 470), (40, -20))])))
        panels.append((ta + 1.7, "ANATOMY", "Inserto: la moka in sezione, il vapore spinge l'acqua su per il tubo",
                       anatomy_panel([c1], W, H, "STEAM PUSHES THE WATER UP", [])))
        panels.append((ta + 3.4, "ANATOMY", "Inserto: il caffè esce dal camino e riempie la parte alta",
                       anatomy_panel([c2], W, H, "COFFEE COMES OUT ON TOP", [])))
        panels.sort(key=lambda p: p[0])
    # foglio: 6 colonne, riquadro 360x640 + testo
    cols = 6
    rows = (len(panels) + cols - 1) // cols
    PW, PH, TH = W, H, 92
    sheet = Image.new("RGB", (cols * (PW + 12) + 12, rows * (PH + TH + 12) + 70), (14, 18, 28))
    dr = ImageDraw.Draw(sheet)
    try:
        fnt = ImageFont.truetype("DejaVuSans.ttf", 17); big = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    except OSError:
        fnt = big = ImageFont.load_default()
    dr.text((14, 18), f"STORYBOARD  {spec.get('title', spec['name'])}  -  stile {style}  ({len(panels)} riquadri)", font=big, fill=(236, 244, 248))
    for i, (t, name, what, img) in enumerate(panels):
        r, c = divmod(i, cols)
        x0, y0 = 12 + c * (PW + 12), 70 + r * (PH + TH + 12)
        sheet.paste(Image.fromarray(img), (x0, y0))
        m, s = divmod(int(t), 60)
        dr.text((x0, y0 + PH + 6), f"{i + 1:02d}  {m}:{s:02d}  {name}", font=fnt, fill=(110, 200, 224))
        words, line, yy = what.split(), "", y0 + PH + 30
        for wd in words:
            if dr.textlength(line + " " + wd, font=fnt) > PW - 4:
                dr.text((x0, yy), line.strip(), font=fnt, fill=(220, 226, 232)); yy += 20; line = ""
            line += " " + wd
        dr.text((x0, yy), line.strip(), font=fnt, fill=(220, 226, 232))
    out = ROOT / "output" / f"{spec['name']}_storyboard_{style}.png"
    sheet.save(out)
    print("scritto", out, len(panels), "riquadri")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "v1")
