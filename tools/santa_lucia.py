"""SANTA LUCIA (stile v3): i fotogrammi chiave delle 8 scene dello storyboard, su un foglio unico.

Un solo mondo 3D continuo (`world/places/santa_lucia.js`: l'Italia in miniatura con il paese innevato al Nord,
Siracusa antica e il porto siciliano), luce fisica per orario dalla libreria (notte, tramonto, notte, alba).
Il LUPO V2 (2D, progettazione lupo) si incolla a pixel interi nel punto 3D dei suoi piedi, alla scala data dalla
camera, con la luce della scena (`lupo_luce.grade`). Grafica v2/v3 sopra: testo inglese in alto (sotto il 15%),
sottotitolo italiano in basso (sopra il 20%), etichette, parole-effetto, firma @8bititaly. Mai testo sul viso del lupo.

Uso: python3 -m tools.santa_lucia [--only 1,3] [--raw]
  -> output/santa_lucia/scena_<n>.png (1080x1920) e output/santa_lucia/santa_lucia_scene.png (foglio delle 8 scene)
  --raw  solo gli sfondi 3D (senza lupo né grafica), per controllare il mondo
"""
from __future__ import annotations

import argparse
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from characters import lupo_luce as LU
from engine.gfx import font
from engine.gfx import hud_v2 as HUD
from tools import santa_lucia_lupo as WOLF

OUT = Path("output/santa_lucia")
OW, OH = 360, 640
HM = 1.2                                   # altezza del lupo nel mondo (metri)
T = 0.5                                    # istante del fotogramma (neve, fiamme e onde già in moto)
LU.LUCI.setdefault("alba", dict(palette="giorno", sole=(-1, -1), mul=(1.0, 0.92, 0.9), rim=(255, 206, 170), rim_a=0.6))

# apertura della finestra del davanzale (come nel mondo): x, y del davanzale, alto, faccia interna del muro
OPEN_W, SILL_Y, OPEN_H, Z_IN = 0.84, 0.92, 1.25, -12.42
SILL_CAM = {"eye": [0.08, 1.3, -14.25], "target": [0.12, 1.07, -8], "mm": 21}

SCENES = [
    dict(n=1, time="0-2 s", title="HOOK: il davanzale", sky="notte", light="notte", inside=True, shot=SILL_CAM,
         wolf=dict(pose="zitto", pos=[0.2, 0.32, -11.35], clip="window"),
         en="In parts of Italy, *Santa* isn't first.", it="In parti d'Italia, Babbo Natale arriva dopo.",
         fx=dict(word="POP!", at=(272, 236))),
    dict(n=2, time="2-4 s", title="Pull-back sulla piazza", sky="notte", light="notte",
         shot={"eye": [2.6, 2.2, 11.6], "target": [0.3, 3.9, -12], "mm": 20},
         wolf=dict(pose="tada", feet=(96, 522)),
         en="Meet *Santa Lucia*.", it="Ecco Santa Lucia.", banner=("SANTA LUCIA", "13 DECEMBER")),
    dict(n=3, time="4-9 s", title="Capitolo 1: Siracusa antica", sky="tramonto", light="tramonto",
         shot={"eye": [98.0, 1.55, 241.0], "target": [104.4, 2.2, 231.2], "mm": 24},
         wolf=dict(pose="indica", feet=(140, 556)),
         en="A young martyr from *Syracuse*, died in 304.", it="Una giovane martire di Siracusa, morta nel 304."),
    dict(n=4, time="9-14 s", title="Capitolo 2: la lampada, cala la notte", sky="notte", light="notte",
         shot={"eye": [101.45, 1.34, 237.15], "target": [102.75, 1.12, 235.8], "mm": 32},
         wolf=dict(pose="stupito", feet=(64, 455)),
         en="Her name means *light*. And Dec 13 was once close to the *longest night*.",
         it="Il suo nome è luce. E il 13 dicembre era vicino alla notte più lunga.",
         label=dict(text="LUX = LIGHT", at=[102.74, 1.17, 236.0], off=(-40, -96), big=True)),
    dict(n=5, time="14-20 s", title="Capitolo 3: il Nord, i doni", sky="notte", light="notte",
         shot={"eye": [15.2, 1.95, 7.0], "target": [23.4, 0.95, 1.9], "mm": 24},
         wolf=dict(pose="carota", feet=(70, 560)),
         en="In Verona, Brescia, Bergamo... she brings *gifts*!", it="A Verona, Brescia, Bergamo... porta i doni!",
         fx=dict(word="WOW!", at=(250, 150))),
    dict(n=6, time="20-26 s", title="Capitolo 4: Sicilia, la nave del grano", sky="alba", light="alba",
         shot={"eye": [66.6, 2.15, 211.2], "target": [61.8, 2.6, 190.0], "mm": 24},
         wolf=dict(pose="cuccia", feet=(108, 550)),
         en="In Sicily, legend says she ended a famine with ships full of *wheat*.",
         it="In Sicilia si narra che fermò una carestia con navi piene di grano.",
         label=dict(text="1646", at=[60.5, 9.0, 182.0], off=(40, -24), big=True)),
    dict(n=7, time="26-28 s", title="Pull-back: Nord e Sud insieme", sky="notte", light="notte", aerial=True,
         shot={"eye": [60.0, 175.0, 365.0], "target": [46.0, 0.0, 104.0], "mm": 24},
         en="One saint, *one light*.", it="Una santa, una luce."),
    dict(n=8, time="28-30 s", title="LOOP: ritorno al davanzale", sky="notte", light="notte", inside=True, shot=SILL_CAM,
         wolf=dict(pose="occhiolino", pos=[0.2, 0.32, -11.35], clip="window"),
         en="Does she visit *your town*?", it="Passa anche da te?"),
]


# ---------------------------------------------------------------------------------------------------------------
# sfondo 3D
# ---------------------------------------------------------------------------------------------------------------
def spec_for(sc):
    w3 = {"place": "santa_lucia", "loop_period": 8, "wolf": False, "shots": [sc["shot"]]}
    if sc.get("inside"):
        w3["inside"] = True
    if sc.get("aerial"):
        w3["aerial"] = True
    return {"name": f"santa_lucia_{sc['n']}", "style": "v3", "lang": "en", "bpm": 120, "hud": False, "audio": False,
            "sky": sc["sky"], "world3d": w3, "scenes": [{"name": f"s{sc['n']}", "duration": 4.0}]}


def render_bg(sc):
    from engine.web3d import frames
    from engine.world_video import anim_time, finish_frame, sky_backdrop, world_spec
    spec = spec_for(sc)
    ws = world_spec(spec)
    bd = sky_backdrop(spec)
    t0 = time.time()
    (raw,) = list(frames(ws, [(T, anim_time(spec, T))]))
    out = finish_frame(raw, spec, bd, T)
    print(f"  scena {sc['n']}: sfondo in {time.time() - t0:.0f} s", flush=True)
    return out


# ---------------------------------------------------------------------------------------------------------------
# lupo
# ---------------------------------------------------------------------------------------------------------------
def project(p, cam):
    """Punto del mondo -> (x, y) sullo schermo 360x640 e pixel per metro a quella distanza (come aim() di three.js)."""
    eye, tgt = np.array(cam["eye"], float), np.array(cam["target"], float)
    f = tgt - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0.0, 1.0, 0.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    v = np.asarray(p, float) - eye
    d, t = v @ f, 12.0 / cam["mm"]
    return OW / 2 + (v @ r) / d / t * OH / 2, OH / 2 - (v @ u) / d / t * OH / 2, OH / 2 / (d * t)


def ground_at(cam, sx, sy):
    """Punto del suolo (y = 0) che la camera vede nel pixel (sx, sy): dove mettere i piedi del lupo."""
    eye, tgt = np.array(cam["eye"], float), np.array(cam["target"], float)
    f = tgt - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0.0, 1.0, 0.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    t = 12.0 / cam["mm"]
    d = f + r * (sx - OW / 2) / (OH / 2) * t - u * (sy - OH / 2) / (OH / 2) * t
    return list(eye + d * (-eye[1] / d[1]))


def window_mask(cam):
    """Pixel dell'apertura della finestra vista da dentro (il lupo fuori si vede solo lì)."""
    pts = [project([sx * OPEN_W / 2, y, Z_IN], cam)[:2] for sx in (-1, 1) for y in (SILL_Y, SILL_Y + OPEN_H)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    m = np.zeros((OH, OW), bool)
    xl = sorted(xs)                                                   # (la camera guarda verso +z: la x è specchiata)
    m[int(np.ceil(min(ys))):int(max(ys)), int(np.ceil(xl[1])):int(xl[2])] = True
    return m


def put_wolf(out, sc):
    w = sc["wolf"]
    cam = sc["shot"]
    if "feet" in w:                                                  # piedi dati sullo schermo -> punto del suolo
        w["pos"] = ground_at(cam, *w["feet"])
    fx, fy, ppm = project(w["pos"], cam)
    k = round(ppm * HM / WOLF.H1 * w.get("k_mul", 1.0) * 50) / 50
    gx, gy = int(round(fx)), int(round(fy))
    print(f"  scena {sc['n']}: lupo piedi ({gx}, {gy}) k {k}", flush=True)
    if w.get("clip") != "window" and 0 <= gy < OH + 8 and -60 < gx < OW + 60:              # ombra morbida e fredda sotto i piedi
        rx, ry = 27 * k, 4.2 * k
        y0, y1, x0, x1 = max(0, gy - 8), min(OH, gy + 8), max(0, gx - int(rx) - 2), min(OW, gx + int(rx) + 2)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        sh = ((xx + 0.5 - gx) / rx) ** 2 + ((yy + 0.5 - gy) / ry) ** 2 < 1
        reg = out[y0:y1, x0:x1]
        dark = np.array([0.55, 0.6, 0.75]) if sc["light"] != "notte" else np.array([0.62, 0.62, 0.72])
        reg[sh] = (reg[sh] * dark).astype(np.uint8)
    spr = WOLF.sprite(w["pose"], k, sc["light"])
    rgb, a, X, G = spr
    if w.get("clip") == "window":
        lay = np.zeros_like(out); al = np.zeros((OH, OW), bool)
        ys, xs = np.nonzero(a)
        tx, ty = xs + gx - X, ys + gy - G
        ok = (tx >= 0) & (tx < OW) & (ty >= 0) & (ty < OH)
        lay[ty[ok], tx[ok]] = rgb[ys[ok], xs[ok]]; al[ty[ok], tx[ok]] = True
        al &= window_mask(cam)
        out[al] = lay[al]
        top = ty[ok].min()
    else:
        top = WOLF.paste(out, spr, gx, gy)[0]
    return dict(k=k, x=gx, top=top, face=(top, top + int(72 * k)), x0=gx - int(40 * k), x1=gx + int(40 * k))


# ---------------------------------------------------------------------------------------------------------------
# grafica (livello separato)
# ---------------------------------------------------------------------------------------------------------------
def big_text(img, s, x, y, scale=2, col=HUD.TXT, face="sans"):
    """Testo bitmap ingrandito a pixel interi, con ombra scura; parole *così* in colore accento."""
    import re
    for p in re.split(r"(\*[^*]+\*)", s):
        if not p:
            continue
        c = HUD.ACC if p.startswith("*") else col
        p = p.strip("*")
        mk = np.asarray(font.render_mask(p, face, scale)[0], bool)
        h, w = mk.shape
        for ox, oy, cc in ((scale, scale, HUD.DARK), (0, 0, c)):
            sub = img[y + oy:y + oy + h, x + ox:x + ox + w]
            sub[mk[:sub.shape[0], :sub.shape[1]]] = cc
        x += w + font.measure(" ", face) * scale
    return x


def measure(s, scale=2, face="sans"):
    return font.measure(s.replace("*", ""), face) * scale


def wrap(s, maxw, scale):
    words, lines, cur = s.split(" "), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if measure(t, scale) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = wd
    lines.append(cur)
    # le parole chiave *a cavallo* di due righe restano accese su entrambe
    fixed, open_ = [], False
    for ln in lines:
        if open_:
            ln = "*" + ln
        open_ = ln.count("*") % 2 == 1
        fixed.append(ln + ("*" if open_ else ""))
    return fixed


def graphics(img, sc, wf):
    H, W = img.shape[:2]
    # testo inglese in alto, sotto la zona sicura del 15% (y 100+), riquadro scuro: mai sul viso del lupo
    lines = wrap(sc["en"], W - 40, 2)
    y0 = 104
    lh = 18
    bh = len(lines) * lh + 10
    if wf and wf["face"][0] < y0 + bh + 4 < wf["face"][1] + 30:     # il viso del lupo sta lì sotto: niente di sovrapposto
        pass
    HUD.box(img, 12, y0 - 6, W - 12, y0 - 6 + bh)
    for i, ln in enumerate(lines):
        big_text(img, ln, (W - measure(ln, 2)) // 2, y0 + i * lh)
    # sottotitolo italiano in basso (sopra la zona del 20% e la firma)
    it = wrap(sc["it"], W - 40, 1)
    yb = 490 - (len(it) - 1) * 11
    tw = max(HUD.measure(t) for t in it)
    sb = ((W - tw) // 2 - 8, yb - 5, (W + tw) // 2 + 8, yb + 11 * len(it) + 3)
    for (x0, y0, x1, y1), nm in ((sb, "sottotitolo"), ((12, 98, W - 12, 98 + bh), "testo")):
        if wf and wf["face"][0] < y1 and wf["face"][1] > y0 and wf["x0"] < x1 and wf["x1"] > x0:
            print(f"  ATTENZIONE scena {sc['n']}: {nm} sul viso del lupo")
    HUD.box(img, *sb)
    for i, t in enumerate(it):
        HUD.text(img, t, (W - HUD.measure(t)) // 2, yb + i * 11)
    HUD.text(img, "@8bititaly", 12, H - 18, HUD.TXT)
    # banner della festa (scena 2), sotto il testo
    if sc.get("banner"):
        a, b = sc["banner"]
        yy = y0 + bh + 6
        wa, wb = measure(a, 2, "serif"), measure(b, 2)
        bw = max(wa, wb) + 28
        HUD.box(img, (W - bw) // 2, yy, (W + bw) // 2, yy + 54, border=HUD.ACC)
        big_text(img, a, (W - wa) // 2, yy + 6, 2, HUD.ACC, "serif")
        big_text(img, b, (W - wb) // 2, yy + 36, 2)
    # etichetta con linea guida verso il punto 3D
    if sc.get("label"):
        lb = sc["label"]
        px, py, _ = project(lb["at"], sc["shot"])
        sc_ = 2 if lb.get("big") else 1
        tw = measure(lb["text"], sc_)
        lx, ly = int(px + lb["off"][0] - tw // 2), int(py + lb["off"][1])
        lx = min(max(14, lx), W - 14 - tw)
        HUD.line(img, (px, py), (lx + tw // 2, ly + 8 * sc_ + 6), HUD.LINE)
        img[int(py) - 1:int(py) + 2, int(px) - 1:int(px) + 2] = HUD.ACC
        HUD.box(img, lx - 6, ly - 4, lx + tw + 6, ly + 8 * sc_ + 6, border=HUD.LINE)
        big_text(img, lb["text"], lx, ly, sc_)
    # parola-effetto (POP!, WOW!)
    if sc.get("fx"):
        f = sc["fx"]
        x, y = f["at"]
        ww = measure(f["word"], 3, "serif")
        big_text(img, f["word"], x - ww // 2, y, 3, (255, 214, 92), "serif")


# ---------------------------------------------------------------------------------------------------------------
def frame(sc, bg):
    out = bg.copy()
    wf = put_wolf(out, sc) if sc.get("wolf") else None
    graphics(out, sc, wf)
    return out


def sheet(imgs, scs):
    """Foglio delle 8 scene: 4 x 2, fotogrammi 2x (720x1280, pixel interi), titolo, tempi e testi sotto."""
    S, g, top, bot = 2, 28, 130, 150
    W_, H_ = OW * S, OH * S
    cols = 4
    rows = (len(imgs) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (W_ + g) + g, rows * (H_ + bot) + top), (14, 18, 28))
    d = ImageDraw.Draw(sh)
    try:
        fb, fs, fc = (ImageFont.truetype("DejaVuSans-Bold.ttf", 46), ImageFont.truetype("DejaVuSans.ttf", 21),
                      ImageFont.truetype("DejaVuSans-Bold.ttf", 25))
    except OSError:
        fb = fs = fc = ImageFont.load_default()
    d.text((g, 20), "SANTA LUCIA  ·  8 scene, stile v3", font=fb, fill=(244, 170, 60))
    d.text((g, 80), "Un solo mondo 3D (Italia in miniatura), luce per orario: notte, notte, tramonto, notte, notte, alba, "
                    "notte, notte. Lupo V2 2D. Testi EN in alto, sottotitoli IT in basso.", font=fs, fill=(236, 244, 248))
    for k, (im, sc) in enumerate(zip(imgs, scs)):
        x, y = g + (k % cols) * (W_ + g), top + (k // cols) * (H_ + bot)
        sh.paste(Image.fromarray(im).resize((W_, H_), Image.NEAREST), (x, y))
        d.text((x, y + H_ + 10), f"{sc['n']}  {sc['title']}", font=fc, fill=(110, 200, 224))
        d.text((x, y + H_ + 44), f"{sc['time']}  ·  cielo {sc['sky']}", font=fs, fill=(200, 210, 220))
        d.text((x, y + H_ + 72), sc["en"].replace("*", ""), font=fs, fill=(236, 244, 248))
        d.text((x, y + H_ + 100), sc["it"], font=fs, fill=(170, 180, 196))
    return sh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--raw", action="store_true")
    a = ap.parse_args()
    only = [int(x) for x in a.only.split(",") if x] or [s["n"] for s in SCENES]
    scs = [s for s in SCENES if s["n"] in only]
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with ThreadPoolExecutor(3) as ex:
        bgs = list(ex.map(render_bg, scs))
    imgs = []
    for sc, bg in zip(scs, bgs):
        im = bg if a.raw else frame(sc, bg)
        imgs.append(im)
        p = OUT / (f"raw_{sc['n']}.png" if a.raw else f"scena_{sc['n']}.png")
        Image.fromarray(im).resize((1080, 1920), Image.NEAREST).save(p)
    out = OUT / ("raw_sheet.png" if a.raw else "santa_lucia_scene.png")
    sheet(imgs, scs).save(out)
    print(f"  scritto {out} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
