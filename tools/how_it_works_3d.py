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

FPS, DUR = 30, 8.0
KEY = np.array([255, 0, 255], np.uint8)
STEPS = [(0.0, 1.6, "The *moka*: three parts"),
         (1.6, 4.5, "Boiler, *filter*, upper chamber"),
         (4.5, 5.8, "Heat makes *steam*: it pushes the water up"),
         (5.8, 8.0, "*Coffee* rises and fills the top")]
# etichette dei pezzi durante la PAUSA (moka aperta ferma), poi quelle del funzionamento
LABELS = [("UPPER CHAMBER", "upper", (40, -20), 2.4, 1.5), ("FILTER", "filter", (60, -6), 2.55, 1.35),
          ("BOILER", "boiler", (50, 10), 2.7, 1.2), ("WATER", "water", (-110, 30), 4.8, 1.8),
          ("STEAM", "steam", (70, -10), 5.0, 1.6), ("COFFEE", "coffee", (60, -30), 5.9, 1.1)]


def main():
    cfg = STYLE.load("v2")
    W, H = cfg["width"], cfg["height"]
    ws = {"place": "howitworks_moka", "width": W, "height": H, "style": "v2", "styleCfg": cfg, "stylePost": cfg["post"],
          "skyKey": 1, "anchors": ["moka", "boiler", "filter", "upper", "water", "steam", "coffee", "valve"]}
    bg = BP.title_card_v2(BP.background_v2(W, H))
    sc = {"events": [{"type": "label", "text": t, "at": a, "offset": list(o), "beat": s / 0.5, "dur": d / 0.5} for t, a, o, s, d in LABELS],
          "subtitle": [{"text": s, "beat": a / 0.5, "dur": (b - a) / 0.5} for a, b, s in STEPS]}
    ov = HV.OverlayV2({"bpm": 120, "handle": ""}, [(0, DUR, None, sc)], FPS)
    cues = [(0.8, "swish"), (1.6, "whoosh"), (4.0, "swish"), (4.5, "flame"), (5.0, "gurgle"), (5.5, "gurgle"), (6.0, "gurgle"),
            (6.4, "swish")] + \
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
