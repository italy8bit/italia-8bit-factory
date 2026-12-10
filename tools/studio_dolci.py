"""FOGLIO STUDIO: pandoro e panettone (PROVA, 10/12/2026) per il video "La guerra di Natale".

Mostra come sono fatti in codice i due dolci (world/lib/dolci.js) e il modulo How It Works (world/places/howitworks_dolci.js):
forme e misure, viste (solido, dall'alto, trasparente, fetta), texture a pixel e rampe di colori.
I riquadri dei dolci passano dalla finitura V3 (grade, glow, palette, 360x640) come nel video; i campioni delle texture no.

Uso: python3 -m tools.studio_dolci -> output/dolci/01_studio_pandoro_panettone.png
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.web3d import frames
from engine.world_video import finish_frame, world_spec

OUT = Path("output/dolci")
ROOT = Path(__file__).resolve().parents[1]


def video(items, cam, **kw):
    return {"name": "studio_dolci", "style": "v3", "sky": "notte", "bpm": 120, "palette": "frame",
            "world3d": dict({"place": "howitworks_dolci", "items": items, "cam": cam}, **kw),
            "scenes": [{"name": "a", "duration": 2}]}


def still(items, cam, **kw):
    v = video(items, cam, **kw)
    raw = next(frames(world_spec(v), [0.5]))
    return finish_frame(raw, v, None, 0.5)                     # 360x640 con la finitura V3


TRE4 = {"eye": [0.0, 0.4, 0.95], "target": [0, 0.13, 0], "mm": 42}
ALTO = {"eye": [0.0, 0.85, 0.02], "target": [0, 0.0, 0], "mm": 42}
VICINO = {"eye": [0.06, 0.26, 0.42], "target": [0.04, 0.09, 0.03], "mm": 42}

PANNELLI = [
    ("PANDORO", [
        ("solido, 3/4", [{"what": "pandoro"}], TRE4, {}),
        ("dall'alto: stella a 8 punte", [{"what": "pandoro"}], ALTO, {}),
        ("con lo zucchero a velo", [{"what": "pandoro", "sugar": 1}], TRE4, {"sugarFall": 0.6}),
        ("trasparente (How It Works)", [{"what": "pandoro", "clear": 1}], TRE4, {}),
        ("la fetta a stella esce", [{"what": "pandoro", "clear": 1, "open": 1, "x": -0.06}], TRE4, {}),
        ("fetta: mollica gialla uniforme", [{"what": "pandoro", "clear": 1, "open": 1, "x": -0.06}],
         {"eye": [0.12, 0.42, 0.35], "target": [0.09, 0.13, 0], "mm": 42}, {}),
    ]),
    ("PANETTONE", [
        ("solido, 3/4", [{"what": "panettone"}], TRE4, {}),
        ("dall'alto: taglio a croce", [{"what": "panettone"}], ALTO, {}),
        ("trasparente: uvetta e canditi", [{"what": "panettone", "clear": 1}], TRE4, {}),
        ("lo spicchio esce", [{"what": "panettone", "open": 1, "x": -0.03}], TRE4, {}),
        ("spicchio: alveoli, uvetta, canditi", [{"what": "panettone", "open": 1, "x": -0.03}], VICINO, {}),
        ("piatto: canditi spostati sul bordo", [{"what": "piatto"}], {"eye": [0, 0.62, 0.1], "target": [0, 0, 0], "mm": 42},
         {"pedestal": False}),
    ]),
]
CAMPIONI = [("pdCrosta", "crosta pandoro"), ("pdZucchero", "crosta + zucchero"), ("pdMollica", "mollica pandoro"),
            ("ptCrosta", "cupola panettone"), ("carta", "pirottino di carta"), ("ptMollica", "mollica panettone"),
            ("piatto", "piatto"), ("busta", "bustina zucchero")]
RAMPE_NOMI = ["pd_crosta", "pd_mollica", "pt_crosta", "pt_mollica", "uvetta", "arancia", "cedro", "carta", "zucchero"]


def rampe():
    src = (ROOT / "world/lib/dolci.js").read_text()
    out = {}
    for n in RAMPE_NOMI:
        i = src.index(f"  {n}:")
        out[n] = json.loads(src[src.index("[", i):src.index("]", i) + 1].replace("'", '"'))
    return out


def campioni():
    n = len(CAMPIONI)
    v = video([], {"eye": [0, 1.2, 0.53], "target": [0, 1.2, 0], "mm": 50}, pedestal=False, swatches=[c for c, _ in CAMPIONI])
    ws = world_spec(v)
    ws["width"], ws["height"] = 1920, 256
    img = next(frames(ws, [0.5]))
    return img


def fonts():
    try:
        return (ImageFont.truetype("DejaVuSans-Bold.ttf", 40), ImageFont.truetype("DejaVuSans-Bold.ttf", 22),
                ImageFont.truetype("DejaVuSans.ttf", 19))
    except OSError:
        f = ImageFont.load_default()
        return f, f, f


NOTE = {
    "PANDORO": [
        "FORMA: tronco di cono a stella con 8 punte, alto 23 cm (20 + punta tonda 3), largo 20 cm alla base, 6 cm in cima.",
        "Costruito anello per anello (31 anelli x 96 spicchi): raggio che si stringe salendo, valli profonde 27% in basso",
        "e 12% in alto, creste tonde e valli strette. FETTA: lo stesso solido tagliato tra due altezze, chiuso da stelle di mollica.",
        "TEXTURE 64x64 a pixel: crosta oro bruno più cotta alla base e nelle valli, pori; mollica giallo burro con alveoli finissimi.",
        "TRASPARENTE: il guscio sparisce a puntini Bayer 4x4 fissi sullo schermo (come la moka), dentro il nucleo di mollica,",
        "anelli e creste azzurri come guida. ZUCCHERO: bianco sulle creste e sulla punta che sfuma a puntini; cade a granelli di 1 px.",
    ],
    "PANETTONE": [
        "FORMA: profilo ruotato (tornio): cilindro di 18 cm alto 10 cm nel pirottino, cupola di 7,5 cm che sborda di 1 cm.",
        "Cupola con bozzi irregolari ma fissi (rumore morbido, mai casuale nel tempo). SPICCHIO: lo stesso profilo ruotato",
        "solo per 45 gradi, chiuso da due facce di taglio. Carta del pirottino a pieghe verticali, senza scritte né marchi.",
        "TEXTURE: cupola bruno scuro con taglio a croce (scarpatura) che mostra la mollica tostata e qualche uvetta bruciata;",
        "taglio: mollica crema con alveoli allungati in verticale, uvetta scura a grappoli, cubetti di arancia e cedro canditi.",
        "TRASPARENTE: guscio a puntini + 90 pezzetti dentro (uvetta 55%, arancia 27%, cedro 18%) in posizioni fisse.",
    ],
}


def main(out=OUT / "01_studio_pandoro_panettone.png"):
    OUT.mkdir(parents=True, exist_ok=True)
    fb, fm, fs = fonts()
    CW, CH, Y0 = 360, 400, 130                                  # ritaglio del riquadro 360x640 attorno al dolce
    g = 16
    cols = 6
    W = g + cols * (CW + g)
    rows_img = []
    for nome, pans in PANNELLI:
        ims = [still(it, cam, **kw)[Y0:Y0 + CH] for _, it, cam, kw in pans]
        rows_img.append((nome, pans, ims))
    sw = campioni()
    rp = rampe()
    H = 110 + len(rows_img) * (60 + CH + 40 + 140) + 60 + sw.shape[0] + 60 + len(rp) * 30 + 140
    sheet = Image.new("RGB", (W, H), (14, 18, 28))
    d = ImageDraw.Draw(sheet)
    d.text((g, 18), "STUDIO: PANDORO E PANETTONE (in codice, three.js + finitura V3)", font=fb, fill=(244, 170, 60))
    d.text((g, 70), "Video \"La guerra di Natale\" - stato: PROVA, da approvare. File: world/lib/dolci.js, "
                    "world/places/howitworks_dolci.js. Misure vere (dolci da 1 kg).", font=fs, fill=(236, 244, 248))
    y = 110
    for nome, pans, ims in rows_img:
        d.text((g, y + 14), nome, font=fm, fill=(110, 200, 224))
        y += 60
        for i, ((cap, *_), im) in enumerate(zip(pans, ims)):
            x = g + i * (CW + g)
            sheet.paste(Image.fromarray(im), (x, y))
            d.text((x, y + CH + 8), f"{i + 1}. {cap}", font=fs, fill=(220, 226, 232))
        y += CH + 40
        for j, riga in enumerate(NOTE[nome]):
            d.text((g, y + j * 22), riga, font=fs, fill=(200, 210, 220))
        y += 140
    d.text((g, y + 14), "TEXTURE A PIXEL (64x64, dithering Bayer 4x4, colori dalle rampe qui sotto)", font=fm, fill=(110, 200, 224))
    y += 60
    s2 = Image.fromarray(sw)
    sheet.paste(s2, (g, y))
    step = s2.width / len(CAMPIONI)
    for i, (_, lab) in enumerate(CAMPIONI):
        d.text((g + int(step * (i + 0.5)) - int(d.textlength(lab, font=fs) / 2), y + s2.height + 4), lab, font=fs, fill=(220, 226, 232))
    y += s2.height + 50
    d.text((g, y), "RAMPE DI COLORE (dal più scuro al più chiaro)", font=fm, fill=(110, 200, 224))
    y += 34
    for n, cols_ in rp.items():
        d.text((g, y + 3), n, font=fs, fill=(220, 226, 232))
        for i, hx in enumerate(cols_):
            d.rectangle([g + 170 + i * 70, y, g + 170 + i * 70 + 64, y + 24], fill=hx)
            d.text((g + 170 + len(cols_) * 70 + 10, y + 3), "", font=fs)
        y += 30
    y += 14
    for j, riga in enumerate([
        "Regole rispettate: tutto in codice (niente immagini AI), niente scritte o marchi sui dolci e sulle confezioni,",
        "texture stabili (stesso disegno a ogni fotogramma), trasparenze a puntini fissi sullo schermo (niente formicolio).",
        "Da decidere con Giulio: tono dei colori (crosta del pandoro più chiara o più scura?), quanta uvetta e canditi si vedono.",
    ]):
        d.text((g, y + j * 22), riga, font=fs, fill=(244, 170, 60) if j == 2 else (200, 210, 220))
    sheet = sheet.crop((0, 0, W, y + 80))
    sheet.save(out)
    print("scritto", out)


if __name__ == "__main__":
    main()
