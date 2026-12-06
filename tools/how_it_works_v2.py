"""HOW IT WORKS in stile v2: sfondo blueprint v2 (360x640) + moka in sezione animata (Anatomy) in 5 s:
riempimento dell'acqua, imbuto col caffè, chiusura, fiamma, l'acqua sale nel tubo, il caffè sale ed esce.
Passi in riquadro in basso (stile v2), etichette con linea guida, suoni (acqua, gas, borbottio).
Uso: node tools/anatomy/moka/cutaway.mjs --anim && python3 -m tools.how_it_works_v2 -> output/how_it_works_moka_v2.mp4"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

from engine.audio import synth
from engine.contact import contact_sheet
from engine.gfx import blueprint as BP, hud_v2 as HV
from engine.video import VideoWriter
from tools.anatomy.pixelize import PAL

W, H, FPS, DUR = 360, 640, 30, 5.0
SRC = Path("output/tmp/moka_anim")
STEPS = [(0.0, 1.3, "1. Water in the boiler, up to the *valve*"),
         (1.3, 2.3, "2. Filter with *coffee*, then close it"),
         (2.3, 3.4, "3. Flame on: *steam* pushes the water up"),
         (3.4, 5.0, "4. *Coffee* rises and comes out on top")]
LABELS = [("WATER", "water", (-120, 30), 0.4), ("VALVE", "valve", (-95, -30), 0.8), ("FILTER", "filter", (95, -40), 1.6),
          ("STEAM", "steam", (95, 20), 2.7), ("CHIMNEY", "chimney", (90, -40), 3.6)]


def main():
    meta = json.loads((SRC / "meta.json").read_text())
    files = sorted(SRC.glob("f*.png"))
    # riquadro della moka: unione dei contenuti di tutti i fotogrammi (resta fermo)
    bgc = np.asarray(Image.open(files[0]).convert("RGB"))[2, 2].astype(int)
    box = None
    for f in files[::10]:
        a = np.asarray(Image.open(f).convert("RGB")).astype(int)
        ys, xs = np.nonzero(np.abs(a - bgc).sum(-1) > 20)
        b = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    bw, bh = box[2] - box[0], box[3] - box[1]
    k = min(330 / bw, 380 / bh)
    tw, th = int(bw * k), int(bh * k)
    ox, oy = (W - tw) // 2, 148 + (380 - th) // 2
    bg = BP.title_card_v2(BP.background_v2(W, H))
    sx = meta["frames"][0]  # coordinate della figura (unità svg) -> pixel della foto (x3) -> riquadro
    svg_scale = Image.open(files[0]).width / meta["W"]
    tr = lambda p: (ox + (p[0] * svg_scale - box[0]) * k, oy + (p[1] * svg_scale - box[1]) * k)
    # grafica v2 (etichette + passi) tramite OverlayV2: una scena con eventi in battute (bpm 120: 1 battuta = 0,5 s)
    sc = {"events": [{"type": "label", "text": t, "at": a, "offset": list(o), "beat": s / 0.5} for t, a, o, s in LABELS],
          "subtitle": [{"text": s, "beat": a / 0.5, "dur": (b - a) / 0.5} for a, b, s in STEPS]}
    ov = HV.OverlayV2({"bpm": 120, "handle": ""}, [(0, DUR, None, sc)], FPS)
    cues = [(0.05, "water"), (0.6, "water"), (1.5, "pop"), (2.0, "click"), (2.25, "flame"), (2.9, "gurgle"), (3.5, "gurgle"),
            (4.1, "gurgle"), (4.6, "gurgle")] + [(s, "pop") for _, _, _, s in LABELS]
    wav = Path("output/tmp/how_it_works_moka_v2.wav")
    synth.MIX.update({"style": "italian", "music": 0.35, "fx": 0.55})
    synth.mix_safe(DUR, cues, wav)
    out = Path("output/how_it_works_moka_v2.mp4")
    wr = VideoWriter(out, FPS, wav, DUR, size=(W, H), scale=3)
    keys = []
    for i, f in enumerate(files[:int(DUR * FPS)]):
        a = np.asarray(Image.open(f).convert("RGB"))[box[1]:box[3], box[0]:box[2]]
        im = np.asarray(Image.fromarray(a).resize((tw, th), Image.LANCZOS)).astype(float)
        d = ((im[:, :, None, :] - PAL[None, None]) ** 2).sum(-1)
        q = PAL[d.argmin(-1)].astype(np.uint8)
        key = np.abs(im - bgc).sum(-1) < 40                                 # fondo della figura -> trasparente
        fr = bg.copy()
        sub = fr[oy:oy + th, ox:ox + tw]
        sub[~key] = q[~key]
        anc = {n: tr(p) for n, p in meta["frames"][i]["anchors"].items()}
        ov.draw(fr, i / FPS, anc)
        wr.write(fr)
        if i % 15 == 0:
            keys.append((i / FPS, fr.copy()))
    wr.close()
    contact_sheet(keys, Path("output/how_it_works_moka_v2_contact.png"), cols=5, title="how_it_works_moka_v2  (5.0s)")
    Image.fromarray(keys[0][1]).resize((1080, 1920), Image.NEAREST).save("output/bg_how_it_works_v2.png") if False else None
    Image.fromarray(BP.title_card_v2(BP.background_v2(W, H))).resize((1080, 1920), Image.NEAREST).save("output/bg_how_it_works_v2.png")
    print("scritto", out)


if __name__ == "__main__":
    main()
