"""FOGLI DEGLI ORARI (riferimento per la "Bibbia" dello stile v3): solo sfondi, NIENTE lupo, niente testo nelle scene.
Quattro fogli, uno per orario (alba, giorno, tramonto, sera), ognuno con 4 scenari diversi presi dai set già fatti
(porto, campagna, balcone, piazzetta, paesello, interni). La luce la comanda il cielo della libreria
(`styles/lights.json`): sole, ombre, lampioni, finestre e lampade si accendono da soli secondo l'orario.
"Sera" usa la scheda e il cielo "notte" della libreria (luna, stelle, lampade calde accese).

Uso:
  python3 -m tools.fogli_orari                 -> output/fogli_orari/foglio_<n>_<orario>.png + i singoli 1080x1920
  python3 -m tools.fogli_orari alba sera       -> solo i fogli richiesti
  python3 -m tools.fogli_orari --prova         -> tutti i candidati nei 4 orari (scratch, per scegliere)
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.web3d import frames
from engine.world_video import anim_time, finish_frame, sky_backdrop, world_spec

OUT = Path("output/fogli_orari")
T = 0.5                                     # istante del fotogramma (animazioni d'ambiente già in moto)

# orario del foglio -> cielo della libreria
SKY_OF = {"alba": "alba", "giorno": "giorno", "tramonto": "tramonto", "sera": "notte"}
TITLE_OF = {"alba": "ALBA", "giorno": "GIORNO", "tramonto": "TRAMONTO", "sera": "SERA"}

# scenari: nome -> (luogo, opzioni di world3d, titolo). Solo set in stile v2/v3 con la scheda luce del cielo;
# scartati dopo la prova: paesello "vicolo" (luminarie a stella che sembrano galleggiare nel cielo), paesello
# "facciata" (troppo piatta), un'inquadratura del bar del porto (gli ombrelloni coprono tutto).
SCENES = {
    # porticciolo ligure
    "porto_largo": ("porto", {"shots": [{"eye": [0.4, 2.7, 13], "target": [-1.5, 6.5, -60], "mm": 24}]},
                    "Porticciolo ligure"),
    "porto_banchina": ("porto", {"shots": [{"eye": [1.7, 1.55, 11.6], "target": [-3.6, 3.3, -3.0], "mm": 35}]},
                       "Porticciolo, la banchina"),
    # campagna toscana
    "campagna_largo": ("campagna", {"shots": [{"eye": [1.6, 3.4, 10], "target": [-1.5, 1.2, -60], "mm": 24}]},
                       "Campagna toscana"),
    "campagna_pergola": ("campagna", {"shots": [{"eye": [2.6, 2.0, -9.5], "target": [9.0, 2.2, -23], "mm": 24}]},
                         "Casale con la pergola"),           # inquadratura nuova (fogli degli orari)
    # balcone sulla città con la cupola
    "balcone_largo": ("balcone", {"shots": [{"eye": [0.3, 1.6, 2.9], "target": [-0.6, 1.5, -6], "mm": 22}]},
                      "Balcone sulla città"),
    "balcone_citta": ("balcone", {"shots": [{"eye": [0.4, 1.6, -0.6], "target": [-4, 10, -60], "mm": 30}]},
                      "Tetti e cupola"),
    "balcone_angolo": ("balcone", {"shots": [{"eye": [-1.2, 1.3, 1.6], "target": [0.8, 0.9, -1.0], "mm": 28}]},
                       "Balcone, angolo fiorito"),
    # piazzetta con la fontana
    "piazzetta": ("piazzetta", {}, "Piazzetta con la fontana"),
    # paesello (dalle foto di reference)
    "paese_collina": ("paesello", {"set": "collina"}, "Paese sulla collina"),
    "paese_vigneto": ("paesello", {"set": "vigneto"}, "Dentro il vigneto"),
    # interni
    "cucina": ("interni", {"room": "cucina"}, "Cucina di casa"),
    "salumeria": ("interni", {"room": "salumeria"}, "Salumeria"),
    "barbiere": ("interni", {"room": "barbiere"}, "Barbiere"),
    "trattoria": ("interni", {"room": "trattoria"}, "Trattoria"),
    "salotto": ("interni", {"room": "salotto"}, "Salotto della nonna"),
}

# i quattro fogli: 4 scenari diversi per orario, con la nota delle luci che si vedono in quel fotogramma.
# Due scenari tornano in due orari apposta (campagna: alba/tramonto, tetti: giorno/sera) per confrontare la luce.
SHEETS = {
    "alba": [("campagna_largo", "cielo rosa-viola, cipressi scuri, ombre lunghe"),
             ("paese_vigneto", "montagne rosate lontane, filari in luce radente"),
             ("balcone_angolo", "luce calda bassa su gerani e tovaglia"),
             ("cucina", "luce morbida dalla finestra, lampade spente")],
    "giorno": [("porto_largo", "sole alto, mare turchese, ombre corte"),
               ("paese_collina", "luce piena, verdi smeraldo, case chiare"),
               ("balcone_citta", "cupola e coppi in pieno sole"),
               ("salumeria", "luce del giorno, lampade spente")],
    "tramonto": [("porto_banchina", "facciate arancio, prime finestre accese"),
                 ("balcone_largo", "ultima luce calda, ombre lunghe"),
                 ("campagna_largo", "controluce, finestra del casale accesa"),
                 ("trattoria", "lampade accese + rosso dalle finestre")],
    "sera": [("piazzetta", "lampione caldo, fontana azzurra illuminata"),
             ("campagna_pergola", "lucine della pergola, finestre accese, luna"),
             ("balcone_citta", "finestre accese, cupola al buio, stelle"),
             ("salotto", "lampadario e lampada a stelo, luce calda")],
}

# luce di ogni orario in poche parole (dalla scheda in styles/lights.json), scritta sotto il titolo del foglio
LIGHT_NOTE = {
    "alba": "sole arancio basso (9 gradi), ombre lunghe e morbide, cielo rosa-oro, lampade spente",
    "giorno": "sole bianco alto (62 gradi), ombre corte e nette, colori pieni, cielo blu, lampade spente",
    "tramonto": "sole arancio-rosso radente (8 gradi), controluce caldo, lampioni a metà, 30% delle finestre accese",
    "sera": "cielo e luce 'notte' della libreria: luna fredda, ambiente blu, lampioni e lampade calde, metà finestre accese",
}


def spec_for(name: str, orario: str) -> dict:
    place, opts, _ = SCENES[name]
    w3 = {"place": place, "loop_period": 8, "wolf": False}
    w3.update(opts)
    return {"name": f"foglio_{name}_{orario}", "style": "v3", "lang": "en", "bpm": 120, "hud": False,
            "audio": False, "sky": SKY_OF[orario], "world3d": w3,
            "scenes": [{"name": name, "duration": 4.0, "subtitle": [], "events": []}]}


def render(name: str, orario: str) -> np.ndarray:
    """Un fotogramma finito 360x640 in stile v3 (cielo, luci dell'orario, grade, glow, palette)."""
    spec = spec_for(name, orario)
    ws = world_spec(spec)
    bd = sky_backdrop(spec)
    (raw,) = list(frames(ws, [(T, anim_time(spec, T))]))
    return finish_frame(raw, spec, bd, T)


def _fonts():
    try:
        return (ImageFont.truetype("DejaVuSans-Bold.ttf", 46), ImageFont.truetype("DejaVuSans.ttf", 22),
                ImageFont.truetype("DejaVuSans-Bold.ttf", 24))
    except OSError:
        f = ImageFont.load_default()
        return f, f, f


def sheet(orario: str, imgs: list, titles: list, notes: list, idx: int) -> Image.Image:
    """Foglio: 4 fotogrammi 2x (720x1280, pixel interi) in fila, titolo e nota luce sopra, nome e luci sotto."""
    S, g, top, bot = 2, 24, 120, 84
    W, H = 360 * S, 640 * S
    sh = Image.new("RGB", (len(imgs) * (W + g) + g, top + H + bot), (14, 18, 28))
    d = ImageDraw.Draw(sh)
    fb, fs, fc = _fonts()
    d.text((g, 18), f"{idx}. {TITLE_OF[orario]}", font=fb, fill=(244, 170, 60))
    d.text((g, 76), f"Stile v3, solo sfondi. Luce: {LIGHT_NOTE[orario]}.", font=fs, fill=(236, 244, 248))
    for k, (im, tt, nt) in enumerate(zip(imgs, titles, notes)):
        x = g + k * (W + g)
        sh.paste(Image.fromarray(im).resize((W, H), Image.NEAREST), (x, top))
        d.text((x, top + H + 10), f"{chr(65 + k)}  {tt}", font=fc, fill=(110, 200, 224))
        d.text((x, top + H + 44), nt, font=fs, fill=(200, 210, 220))
    return sh


def make(orari):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(o, n) for o in orari for n, _ in SHEETS[o]]
    with ThreadPoolExecutor(3) as ex:
        res = dict(zip(jobs, ex.map(lambda j: render(j[1], j[0]), jobs)))
    allimgs = {}
    for o in orari:
        idx = list(SHEETS).index(o) + 1
        names = [n for n, _ in SHEETS[o]]
        imgs = [res[(o, n)] for n in names]
        for k, (n, im) in enumerate(zip(names, imgs)):
            p = OUT / f"{idx}_{o}" / f"{chr(65 + k)}_{n}.png"
            p.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(im).resize((1080, 1920), Image.NEAREST).save(p)
        out = OUT / f"foglio_{idx}_{o}.png"
        sheet(o, imgs, [SCENES[n][2] for n in names], [nt for _, nt in SHEETS[o]], idx).save(out)
        print("  scritto", out)
        allimgs[o] = imgs
    if len(allimgs) == 4:                     # panoramica: i 16 fotogrammi a 1x, una riga per orario
        g = 8
        pan = Image.new("RGB", (4 * (360 + g) + g + 190, 4 * (640 + g) + g), (14, 18, 28))
        d = ImageDraw.Draw(pan)
        fb = _fonts()[2]
        for r, o in enumerate(SHEETS):
            y = g + r * (640 + g)
            d.text((g, y + 300), TITLE_OF[o], font=fb, fill=(244, 170, 60))
            for c, im in enumerate(allimgs[o]):
                pan.paste(Image.fromarray(im), (190 + g + c * (360 + g), y))
        pan.save(OUT / "panoramica_16.png")
        print("  scritto", OUT / "panoramica_16.png")


def prova(out_dir: Path):
    """Tutti i candidati nei 4 orari, un foglio per orario (per scegliere gli scenari migliori)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    names = list(SCENES)
    for o in SKY_OF:
        jobs = [(o, n) for n in names]
        with ThreadPoolExecutor(3) as ex:
            imgs = list(ex.map(lambda j: render(j[1], j[0]), jobs))
        cols = 6
        rows = (len(imgs) + cols - 1) // cols
        sh = Image.new("RGB", (cols * 364, rows * 664), (14, 18, 28))
        d = ImageDraw.Draw(sh)
        for k, (im, n) in enumerate(zip(imgs, names)):
            x, y = (k % cols) * 364, (k // cols) * 664
            sh.paste(Image.fromarray(im), (x, y))
            d.text((x + 4, y + 644), n, fill=(255, 255, 255))
        sh.save(out_dir / f"prova_{o}.png")
        print("  scritto", out_dir / f"prova_{o}.png")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--prova":
        prova(Path(args[1]) if len(args) > 1 else OUT / "prova")
    else:
        make(args or list(SHEETS))
