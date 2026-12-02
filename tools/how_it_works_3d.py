"""SCENA "HOW IT WORKS" (stile v2) con il soggetto 3D al centro. Regola per tutte le scene "come funziona":
  1. soggetto solido al centro          2. si scompone e diventa traslucido: si vedono tutti i pezzi
  3. si richiude e mostra il funzionamento (liquidi che si muovono)
  4. torna solido e alla posizione di partenza (primo e ultimo fotogramma uguali: si attacca alla scena dopo)
Sfondo blueprint v2 al posto del colore chiave, passi in basso, etichette con linea guida sui punti 3D, suoni.
Uso: python3 -m tools.how_it_works_3d -> output/how_it_works_moka_3d.mp4"""
from pathlib import Path

import numpy as np
from PIL import Image

from engine import style as STYLE
from engine.audio import synth
from engine.contact import contact_sheet
from engine.gfx import blueprint as BP, hud_v2 as HV
from engine.video import VideoWriter
from engine.web3d import frames

FPS, DUR = 30, 6.0
KEY = np.array([255, 0, 255], np.uint8)
STEPS = [(0.0, 1.0, "The *moka*: three parts"),
         (1.0, 3.0, "Boiler, *filter*, upper chamber"),
         (3.0, 4.4, "Heat makes *steam*: it pushes the water up"),
         (4.4, 6.0, "*Coffee* rises and fills the top")]
LABELS = [("UPPER CHAMBER", "upper", (40, -20), 1.8, 1.2), ("FILTER", "filter", (60, -6), 1.9, 1.1),
          ("BOILER", "boiler", (50, 10), 2.0, 1.0), ("WATER", "water", (-110, 30), 3.3, 1.7),
          ("STEAM", "steam", (70, -10), 3.5, 1.5), ("COFFEE", "coffee", (60, -30), 4.3, 1.0)]


def main():
    cfg = STYLE.load("v2")
    W, H = cfg["width"], cfg["height"]
    ws = {"place": "howitworks_moka", "width": W, "height": H, "style": "v2", "styleCfg": cfg, "stylePost": cfg["post"],
          "skyKey": 1, "anchors": ["moka", "boiler", "filter", "upper", "water", "steam", "coffee", "valve"]}
    bg = BP.title_card_v2(BP.background_v2(W, H))
    sc = {"events": [{"type": "label", "text": t, "at": a, "offset": list(o), "beat": s / 0.5, "dur": d / 0.5} for t, a, o, s, d in LABELS],
          "subtitle": [{"text": s, "beat": a / 0.5, "dur": (b - a) / 0.5} for a, b, s in STEPS]}
    ov = HV.OverlayV2({"bpm": 120, "handle": ""}, [(0, DUR, None, sc)], FPS)
    cues = [(0.9, "swish"), (1.8, "pop"), (3.0, "flame"), (3.5, "gurgle"), (4.0, "gurgle"), (4.5, "gurgle"), (5.0, "swish")] + \
           [(s, "pop") for _, _, _, s, _ in LABELS]
    wav = Path("output/tmp/how_it_works_moka_3d.wav"); wav.parent.mkdir(parents=True, exist_ok=True)
    synth.MIX.update({"style": "italian", "music": 0.35, "fx": 0.5})
    synth.mix_safe(DUR, cues, wav)
    out = Path("output/how_it_works_moka_3d.mp4")
    wr = VideoWriter(out, FPS, wav, DUR, size=(W, H), scale=3)
    n = int(DUR * FPS)
    keys, first, last = [], None, None
    for i, (img, anc) in enumerate(frames(ws, [(i / FPS, i / FPS) for i in range(n)], with_anchors=True)):
        fr = img.copy()
        m = (fr == KEY).all(-1)
        fr[m] = bg[m]
        if first is None:
            first = fr.copy()
        last = fr.copy()
        ov.draw(fr, i / FPS, anc)
        wr.write(fr)
        if i % 15 == 0:
            keys.append((i / FPS, fr))
    wr.close()
    contact_sheet(keys, Path("output/how_it_works_moka_3d_contact.png"), cols=6, title=f"how_it_works_moka_3d  ({DUR:.0f}s)")
    print("scritto", out, "| primo/ultimo fotogramma (scena): pixel diversi", int((first != last).any(-1).sum()))


if __name__ == "__main__":
    main()
