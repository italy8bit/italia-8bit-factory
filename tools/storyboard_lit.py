"""STORYBOARD "How Italians make coffee" con LUCI MIGLIORATE e la sequenza HOW IT WORKS 3D aggiornata. Solo immagini.
  python3 -m tools.storyboard_lit v2    -> stile v2 + luci (sole radente forte, ombre morbide, AO)
  python3 -m tools.storyboard_lit chat  -> pipeline "chat": 540x960, grade oro/blu, glow, palette dall'immagine
Al posto del vecchio "funzionamento" (world3d.isolate) 5 riquadri della scena 3D della moka (solida, traslucida,
aperta in pausa con etichette, funzionamento, di nuovo solida) su sfondo blueprint v2."""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine import style as STYLE
from engine.gfx import blueprint as BP, hud_v2 as HV, sky as SKY
from engine.gfx.glow import glow
from engine.web3d import frames
from engine.world_video import KEY, anim_time, noglow_mask, put_sky, style_glow, world_spec
from tools.golden_test import grade
from tools.kitchen_test import LIGHT
from tools.palette_ref_test import dquant
from tools.how_it_works_3d import LABELS as HIW_LABELS

WOLF = ["#865236", "#B38459", "#F6D7A3", "#5a3424", "#c62a24", "#E08A1C"]
HIW = [(0.3, "La moka chiusa, solida"), (1.0, "Dissolvenza: diventa traslucida"), (2.5, "Aperta e ferma: i tre pezzi"),
       (4.7, "Funzionamento: il vapore spinge l'acqua, il caffè sale"), (6.1, "Torna solida, pronta per la scena dopo")]


def chat_post(img, sky=None):
    out = grade(img)
    out = glow(out, strength=0.5, threshold=0.78, radius=6)
    pal = Image.fromarray(out).quantize(colors=56, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).getpalette()[:168]
    hexes = ["#%02x%02x%02x" % tuple(pal[i:i + 3]) for i in range(0, 168, 3)] + WOLF
    small = np.asarray(Image.fromarray(out).resize((360, 640), Image.LANCZOS))
    q = dquant(small, hexes)
    if sky is not None:
        s = np.asarray(Image.fromarray(sky.astype(np.uint8) * 255).resize((360, 640), Image.NEAREST)) > 0
        q[s] = small[s]
    return q


def scene_panels(spec, mode):
    beat = 60 / spec.get("bpm", 120)
    iso = [(d["t0"], d["t1"]) for d in spec["world3d"].get("isolate", [])]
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
    shots = sorted([s for s in shots if not any(a <= s[0] <= b for a, b in iso)], key=lambda s: s[0])
    ws = world_spec(spec)
    ws.update(light=LIGHT, softShadows=True, ao=0.85)
    ws["stylePost"] = dict(ws["stylePost"], rim=LIGHT["rim"])
    if mode == "chat":
        ws.update(width=540, height=960, noPalette=True)
    W, H = int(ws["width"]), int(ws["height"])
    bd = SKY.Backdrop(spec.get("sky", "giorno"), spec, period=None, w=W, h=H, soft=True)
    out = []
    for (t, sc, sub), raw in zip(shots, frames(ws, [(t, anim_time(spec, t)) for t, _, _ in shots])):
        if mode == "chat":
            img = chat_post(put_sky(raw, bd, t), (raw == KEY).all(-1))
        else:
            img = style_glow(put_sky(raw, bd, t), spec, noglow_mask(raw, spec)).copy()
        cap = re.sub(r"\*", "", sub["text"]).upper()[:34] if sub else sc["name"]
        sc2 = {"caption": cap, "subtitle": [{"text": sub["text"], "beat": 0, "dur": 99}] if sub else [], "events": []}
        HV.OverlayV2(spec, [(0, 99, None, sc2)], 30).draw(img, 9.0, {})
        out.append((t, sc["name"], re.sub(r"\*", "", sub["text"]) if sub else "(gancio: titolo, sorso)", img))
    return out, (iso[0][0] if iso else None)


def hiw_panels(mode, t_at):
    cfg = STYLE.load("v2")
    ws = {"place": "howitworks_moka", "width": 360, "height": 640, "style": "v2", "styleCfg": cfg, "stylePost": cfg["post"],
          "skyKey": 1, "anchors": ["moka", "boiler", "filter", "upper", "water", "steam", "coffee", "valve"]}
    bg = BP.title_card_v2(BP.background_v2(360, 640))
    sc = {"events": [{"type": "label", "text": t, "at": a, "offset": list(o), "beat": s / 0.5, "dur": d / 0.5} for t, a, o, s, d in HIW_LABELS],
          "subtitle": []}
    ov = HV.OverlayV2({"bpm": 120, "handle": ""}, [(0, 9, None, sc)], 30)
    out = []
    for (t, what), (img, anc) in zip(HIW, frames(ws, [(t, t) for t, _ in HIW], with_anchors=True)):
        fr = img.copy(); m = (fr == KEY).all(-1); fr[m] = bg[m]
        if mode == "chat":
            g = grade(fr); g[m] = bg[m]; fr = g
        ov.draw(fr, t + 0.6, anc)
        out.append((t_at + t, "HOW IT WORKS", what, fr))
    return out


def main(mode):
    spec = json.loads(Path("videos/coffee_talk.json").read_text())
    spec["style"] = "v2"; spec["sky"] = "giorno"
    panels, ta = scene_panels(spec, mode)
    if ta is not None:
        panels += hiw_panels(mode, ta)
    panels.sort(key=lambda p: p[0])
    W, H, cols = 360, 640, 6
    rows = (len(panels) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (W + 12) + 12, rows * (H + 104) + 70), (14, 18, 28)); dr = ImageDraw.Draw(sheet)
    try:
        fnt = ImageFont.truetype("DejaVuSans.ttf", 17); big = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    except OSError:
        fnt = big = ImageFont.load_default()
    title = "stile v2 + luci" if mode == "v2" else "stile chat + luci"
    dr.text((14, 18), f"STORYBOARD  How Italians make coffee  -  {title}  ({len(panels)} riquadri)", font=big, fill=(236, 244, 248))
    for i, (t, name, what, img) in enumerate(panels):
        r, c = divmod(i, cols); x0, y0 = 12 + c * (W + 12), 70 + r * (H + 104)
        sheet.paste(Image.fromarray(img), (x0, y0))
        m, s = divmod(int(t), 60)
        dr.text((x0, y0 + H + 6), f"{i + 1:02d}  {m}:{s:02d}  {name}", font=fnt, fill=(110, 200, 224))
        line, yy = "", y0 + H + 30
        for wd in what.split():
            if dr.textlength(line + " " + wd, font=fnt) > W - 4:
                dr.text((x0, yy), line.strip(), font=fnt, fill=(220, 226, 232)); yy += 20; line = ""
            line += " " + wd
        dr.text((x0, yy), line.strip(), font=fnt, fill=(220, 226, 232))
    out = f"output/coffee_storyboard_{'v2_luci' if mode == 'v2' else 'chat_luci'}.png"
    sheet.save(out)
    print("scritto", out, len(panels), "riquadri")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "v2")
