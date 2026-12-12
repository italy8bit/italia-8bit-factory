"""STORYBOARD "5 pastas, 5 pairings" (60 s, 9:16, inglese, senza Alex) con fotogrammi veri del motore.

Mondo: il modulo How It Works blu del video pandoro vs panettone (world/places/howitworks_pasta.js, stesso fondale),
paste e piatti in codice (world/lib/pasta.js). Grafica V3 sopra (titoli ARCADE, etichette SANS, sottotitoli, firma).

Uso: python3 -m tools.storyboard_pasta            -> output/pasta/storyboard.png (+ riquadri a 1080x1920)
     python3 -m tools.storyboard_pasta 0,4,9       -> solo alcuni riquadri affiancati (prove)
"""
from __future__ import annotations

import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine.gfx import arcade_font as AF
from engine.gfx import font as FONT
from engine.gfx import hud_v2 as HV
from engine.web3d import frames
from engine.world_video import finish_frame, sky_backdrop, world_spec

W, H = 360, 640
OUT = Path("output/pasta")
CENTRO = 0.17                                   # come world/places/howitworks_pasta.js
ORDINE = ["penne", "farfalle", "spaghetti", "conchiglie", "fusilli"]
# tempi di cottura (docs/fonti/pasta.md: dal minimo al massimo tra Barilla e De Cecco, linee classiche)
TEMPI = {"penne": ("10-12", "Ten to twelve"), "farfalle": ("11-13", "Eleven to thirteen"),
         "spaghetti": ("9-12", "Nine to twelve"), "conchiglie": ("11-13", "Eleven to thirteen"),
         "fusilli": ("9-11", "Nine to eleven")}
ABBINA = {"penne": "OIL + PARMESAN", "farfalle": "PESTO", "spaghetti": "CARBONARA", "conchiglie": "BOLOGNESE",
          "fusilli": "TOMATO + BASIL"}


# ------------------------------------------------------------------ rotazione dell'apertura e della chiusura
def theta(u):
    """Gradi dopo u giri (u = fotogrammi / 30): 360 a giro, 576 gradi/s ai bordi e 144 a metà (prompt, sezione 5)."""
    k = math.floor(u)
    f = u - k
    return 360 * k + 360 * f + (216 / (2 * math.pi)) * math.sin(2 * math.pi * f)


def giro(t, t0=0.0):
    """Stato della pasta che gira: (indice pasta, indice successiva, angolo, quanto è entrata la successiva 0..1)."""
    fr = round((t - t0) * 30)
    k, f = divmod(fr, 30)
    ang = theta(fr / 30) % 360
    mix = 0.0 if f < 22 else (f - 21) / 8                     # ultimi 8 fotogrammi: dissolvenza Bayer nella successiva
    return k % 5, (k + 1) % 5, ang, mix


T0 = -0.5                                       # fase: il video parte a metà del giro della penne (loop)
ROT0 = -140                                     # a metà giro (fotogramma 0) la penne si vede di 3/4, non di profilo
SCALA = {"penne": 0.72, "farfalle": 0.78, "spaghetti": 0.62, "conchiglie": 0.62, "fusilli": 0.72}
TILT_GIRO = {"conchiglie": [35, 0]}


def items_giro(t, t0=0.0, prima=None):
    a, b, ang, mix = giro(t, t0)
    if prima is not None:
        a = prima
    out = []
    ang += ROT0
    for i, n in enumerate(ORDINE):
        if i == a:
            out.append({"what": n, "rot": ang, "fade": 1 - mix, "show": 1, "scale": SCALA[n], "tilt": TILT_GIRO.get(n, [0, 0])})
        elif i == b and mix > 0:
            out.append({"what": n, "rot": ang, "fade": mix, "inv": True, "show": 1, "scale": SCALA[n], "tilt": TILT_GIRO.get(n, [0, 0])})
        else:
            out.append({"what": n, "show": 0})
    return out, mix


# ------------------------------------------------------------------ mondo 3D
LOOK = {"sky": "notte", "look": "griglia"}       # look griglia scelto da Giulio il 12/12 (prima: {"sky": "notte"})


def vspec(w3d):
    w3d = dict(w3d, look=LOOK.get("look"), loop_period=60)     # nuvole e stelle del cielo tornano uguali dopo 60 s (loop)
    return {"name": "5_pastas", "style": "v3", "sky": LOOK["sky"], "bpm": 120, "palette": "frame",
            "world3d": dict({"place": "howitworks_pasta"}, **w3d), "scenes": [{"name": "a", "duration": 60}]}


def render3d(w3d, t=0.5):
    v = vspec(w3d)
    raw = next(frames(world_spec(v), [(t, t)]))
    return finish_frame(raw, v, cielo(sky_backdrop(v), w3d["cam"]), t)


def proietta(cam, p):
    e = np.array(cam["eye"], float)
    fw = np.array(cam["target"], float) - e
    fw /= np.linalg.norm(fw)
    rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt)
    up = np.cross(rt, fw)
    foc = (H / 2) / math.tan(math.atan(12 / cam.get("mm", 35)))
    d = np.asarray(p, float) - e
    zc = d @ fw
    return W / 2 + foc * (d @ rt) / zc, H / 2 - foc * (d @ up) / zc


class CieloAllineato:
    """Look "griglia" (12/12, Giulio): il cielo notturno della libreria finisce esattamente dove la camera vede finire il
    pavimento a griglia. A ogni fotogramma si calcola l'altezza dell'orizzonte (bordo del pavimento a 200 m) e il cielo
    si sposta in verticale (senza deformarlo) perché all'orizzonte arrivi la sua riga RIGA: la parte notturna, blu
    scura, con stelle, luna e nuvole (Giulio: "mi piaceva il cielo notturno più che azzurro"). Se l'orizzonte è più
    in basso di RIGA il cielo resta com'è (nessuna riga ripetuta in alto)."""
    RIGA = 200

    def __init__(self, bd, cam):
        self.bd, self.soft = bd, bd.soft
        e = np.array(cam["eye"], float)
        fw = np.array(cam["target"], float) - e
        fw[1] = 0
        n = np.linalg.norm(fw)
        fw = fw / n if n > 1e-6 else np.array([0, 0, -1.0])
        self.hy = proietta(cam, e * [1, 0, 1] + fw * 200.0)[1]

    def frame(self, t):
        sk = self.bd.frame(t)
        h = sk.shape[0]
        off = int(round(max(self.RIGA, self.hy) - self.hy))
        src = np.clip(np.arange(h) + off, 0, h - 1)
        return sk[src]


def cielo(bd, cam):
    return CieloAllineato(bd, cam) if LOOK.get("look") == "griglia" and bd is not None else bd


# ------------------------------------------------------------------ grafica V3 (livello separato)
def larghezza(s):
    """Larghezza del sottotitolo: gli asterischi della parolaccia restano (si vedono), quelli delle parole chiave no."""
    return FONT.measure(s.replace("***", "\0").replace("*", "").replace("\0", "***"), "sans")


def orologio(img, x, y):
    """Orologino pixel 9x9: cerchio crema, lancette arancio."""
    for yy in range(-6, 7):
        for xx in range(-6, 7):
            r = math.hypot(xx, yy)
            if 5.6 <= r <= 6.6:
                img[y + yy + 1, x + xx] = HV.DARK                 # ombra
            if 4.4 <= r <= 5.6:
                img[y + yy, x + xx] = HV.TXT
            elif r < 4.4:
                img[y + yy, x + xx] = HV.NAVY
    for k in range(4):
        img[y - k, x] = HV.ACC
    for k in range(3):
        img[y, x + k] = HV.ACC


def grafica(fr, sub=None, title=None, tempo=None, labels=(), firma=True, linee=0.0):
    img = fr.copy()
    if linee > 0:                                             # linee di velocità crema da 1 px, solo nella trasformazione
        for i in range(6):
            y = 230 + i * 22 + (i % 2) * 7
            n = int(18 + 30 * linee * (0.6 + 0.4 * ((i * 37) % 5) / 4))
            x0 = 70 + (i * 13) % 20
            img[y, x0:x0 + n] = (236, 228, 196)
            img[y + 9, W - x0 - n:W - x0] = (236, 228, 196)
    if title:
        AF.draw(img, W // 2, 104, title, "cream", 1, "center")
    if tempo:
        w = AF.draw(np.zeros_like(img), 0, 0, tempo, "gold")
        x = W // 2 - (w + 18) // 2
        orologio(img, x + 6, 137)
        AF.draw(img, x + 18, 128, tempo, "gold")
    for text, (ax, ay), (lx, ly) in labels:
        w = HV.measure(text)
        lx = int(np.clip(lx, 6, W - w - 6)); ly = int(np.clip(ly, 110, int(H * 0.78)))
        HV.text(img, text, lx, ly)
        img[ly + 9, lx:lx + w] = HV.LINE
        tx, ty = (lx + w // 2, ly + 10) if ay > ly else (lx + w // 2, ly - 1)
        HV.line(img, (tx, ty), (ax, ay))
        img[int(ay) - 1:int(ay) + 2, int(ax) - 1:int(ax) + 2] = HV.TXT
    if sub:
        w = larghezza(sub)
        y0 = int(H * 0.86)
        HV.box(img, (W - w) // 2 - 8, y0 - 4, (W + w) // 2 + 8, y0 + 13)
        HV.text(img, sub, (W - w) // 2, y0)
    if firma:
        HV.text(img, "@8bititaly", 12, H - 18)
    return img


# ------------------------------------------------------------------ inquadrature (metri; piedistallo al centro)
def cam(eye, target=(0, 0.14, 0), mm=50):
    return {"eye": list(eye), "target": list(target), "mm": mm}


HOOK = cam([0, 0.36, 1.12], [0, CENTRO + 0.005, 0])          # fissa, frontale, appena dall'alto (= fotogramma 0)
PIATTO_T = (0, 0.075, 0)
CAMS = {
    "penne":      dict(A=cam([0.62, 0.52, 0.92]), C=cam([0.55, 0.55, 1.15], (0, 0.12, 0)), D=cam([0.2, 0.42, 0.5], PIATTO_T, 45),
                       E=cam([0.35, 0.4, 0.72], (0, 0.09, 0))),
    "farfalle":   dict(A=cam([-0.7, 0.24, 0.88]), C=cam([-0.55, 0.3, 0.95]), D=cam([0.0, 0.62, 0.12], (0, 0.05, 0), 45),
                       E=cam([-0.35, 0.42, 0.7], (0, 0.09, 0))),
    "spaghetti":  dict(A=cam([0.05, 0.12, 0.8], (0, 0.2, 0), 40), C=cam([0.0, 0.3, 1.1], (0, 0.16, 0)),
                       D=cam([0.02, 0.55, 0.14], (0, 0.05, 0), 45), E=cam([0.3, 0.42, 0.68], (0, 0.09, 0))),
    "conchiglie": dict(A=cam([0.2, 0.4, 0.72], (0, CENTRO - 0.01, 0)), C=cam([0.3, 0.42, 0.95]),
                       D=cam([0.32, 0.34, 0.42], (0, 0.06, 0), 45), E=cam([-0.3, 0.42, 0.7], (0, 0.09, 0))),
    "fusilli":    dict(A=cam([0.72, 0.48, 0.72], (0, CENTRO, 0)), C=cam([0.45, 0.46, 1.0]),
                       D=cam([0.12, 0.3, 0.46], (0, 0.06, 0), 45), E=cam([-0.1, 0.28, 0.4], (0, 0.06, 0), 45)),
}
ROT_A = {"penne": 55, "farfalle": -25, "spaghetti": 10, "conchiglie": -30, "fusilli": 25}
TILT = {"conchiglie": [50, 0]}


def pasta_item(n, **k):
    d = {"what": n, "rot": ROT_A[n], "tilt": TILT.get(n, [0, 0]), "scale": SCALA[n]}
    d.update(k)
    return d


def P(t, scena, desc, voce, suono, build):
    return dict(t=t, scena=scena, desc=desc, voce=voce, suono=suono, build=build)


def b_giro(t, t0, sub=None, title="5 PASTAS, 5 PAIRINGS", prima=None):
    def f():
        it, mix = items_giro(t, t0, prima)
        fr = render3d({"cam": HOOK, "items": it}, t)
        return grafica(fr, sub=sub, title=title, linee=mix)
    return f


def b_pasta(n, fase, sub=None, dark=1.0, clear=0.0, layers=None, props=(), lab=True, pasta_in_piatto=False):
    """fase: A solido, B trasparenza, C pausa ferma, D funzionamento, E piatto finito."""
    def f():
        c = CAMS[n]["A" if fase in "AB" else fase]
        items = []
        if fase in "ABC":
            items.append(pasta_item(n, clear=clear))
        if fase in "CDE":
            items.append({"what": "piatto:" + n, "dark": dark if fase == "C" else 0.0, "rot": 20,
                          "layers": layers or {"pasta": 1, "condimento": 1, "extra": 1}})
        for p in props:
            items.append(p)
        fr = render3d({"cam": c, "items": items})
        tempo = TEMPI[n][0] + " MIN" if fase in "AB" else None
        labels = []
        if fase == "C" and lab:
            ax, ay = proietta(c, (0.09, 0.07, 0.05))
            ax, ay = proietta(c, (-0.08, 0.07, 0.04))
            labels.append((ABBINA[n], (int(ax), int(ay)), (int(ax) - 70, int(ay) - 70)))
        return grafica(fr, sub=sub, title=n.upper() if fase in "AB" else None, tempo=tempo, labels=labels)
    return f


def frase_tempo(n):
    return f"*{n.capitalize()}*. *{TEMPI[n][1]}* minutes."


PANNELLI = [
    # 1 HOOK 0,0-5,0
    P(0.0, "1 HOOK", "Fotogramma 0: penne piena a metà del suo giro (il punto più lento, 144 gradi/s), camera fissa frontale "
      "appena dall'alto. Titolo ARCADE già visibile. Fase spostata di mezzo giro per il loop (vedi note).", "(silenzio fino a 0,3)", "prima nota dell'intro chiptune",
      b_giro(0.0, T0)),
    P(0.4, "1 HOOK", "Giri da 1,0 s: veloci ai bordi, lenti a metà. Ultimi 8 fotogrammi: la penne si scambia pixel per "
      "pixel (Bayer 4x4) con le farfalle, stesso asse e angolo; linee di velocità crema.", "Five pastas.",
      "swoosh sul battito della trasformazione", b_giro(0.4, T0, sub="*Five* pastas.")),
    P(2.0, "1 HOOK", "Giro 3: spaghetti a metà giro (144 gradi/s).", "Five perfect partners.", "intro",
      b_giro(2.0, T0, sub="*Five* perfect partners.")),
    P(4.1, "1 HOOK", "Giro 5: fusilli; il titolo esce a dithering tra 4,0 e 4,5. A 4,5 torna la penne, che a 5,0 è piena sul piedistallo.",
      "Stop mixing them up.", "swoosh", b_giro(4.1, T0, sub="Stop *mixing* them up.", title=None)),
    # 2 PENNE 5-15
    P(5.6, "2 PENNE A", "Solido: penne sul piedistallo, orbit lento 3/4 dall'alto. Titolo PENNE (pop sul battito a 5,5), "
      "orologino + tempo in giallo-arancio.", "Penne. Ten to twelve minutes.", "pop sul titolo",
      b_pasta("penne", "A", sub=frase_tempo("penne"))),
    P(7.0, "2 PENNE B", "Trasparenza a dithering Bayer: si vedono il tubo vuoto e le guide azzurre.", "(pausa)",
      "fruscio leggero", b_pasta("penne", "B", clear=0.7)),
    P(9.2, "2 PENNE C", "PAUSA FERMA 1,5 s: camera immobile. Sotto la penne c'è la sagoma scura del piatto; si colora "
      "quando la voce dice l'abbinamento. Etichetta con linea guida.", "Oil and Parmesan.", "pop sull'etichetta",
      b_pasta("penne", "C", clear=1.0, dark=0.35, sub="*Oil* and *Parmesan*.")),
    P(11.0, "2 PENNE D", "Funzionamento: macro sul piatto con tilt. Le penne scendono nel piatto, filo d'olio dorato, "
      "pioggia di Parmigiano (particelle fisse).", "Fridge empty? Dinner solved.", "glug dell'olio",
      b_pasta("penne", "D", sub="Fridge empty? *Dinner solved.*", layers={"pasta": 1, "condimento": 1, "extra": 0.6},
              props=[{"what": "olio", "x": -0.03, "y": 0.09, "z": 0.02}])),
    P(13.6, "2 PENNE E", "Solido di nuovo: il piatto finito gira piano. A 14-15 diventa trasparente e porta alle farfalle.",
      "And somehow it still wins.", "tintinnio del formaggio", b_pasta("penne", "E", sub="And somehow it still *wins*.")),
    # 3 FARFALLE 15-25
    P(15.6, "3 FARFALLE A", "Orbit antiorario più basso: le ali a zig-zag in controluce.",
      "Farfalle. Eleven to thirteen minutes.", "pop", b_pasta("farfalle", "A", sub=frase_tempo("farfalle"))),
    P(19.2, "3 FARFALLE C", "Pausa ferma; la sagoma della ciotola sotto.", "Pesto.", "pop",
      b_pasta("farfalle", "C", clear=1.0, dark=0.35, sub="*Pesto*.")),
    P(21.6, "3 FARFALLE D", "Top-down sulla ciotola: il pesto cola dal cucchiaio e avvolge le farfalle; basilico a lato.",
      "Looks like a bow tie, tastes like a green hug.", "splat morbido del pesto",
      b_pasta("farfalle", "D", sub="Looks like a *bow tie*, tastes like a *green hug*.",
              props=[{"what": "cucchiaio", "x": 0.07, "y": 0.13, "z": 0.0, "rot": 60}])),
    # 4 SPAGHETTI 25-35
    P(25.6, "4 SPAGHETTI A", "Tilt-up lungo i fili del mazzo legato con lo spago.", "Spaghetti. Nine to twelve minutes.",
      "pop", b_pasta("spaghetti", "A", sub=frase_tempo("spaghetti"))),
    P(29.2, "4 SPAGHETTI C", "Pausa ferma; sagoma del piatto.", "Carbonara.", "pop",
      b_pasta("spaghetti", "C", clear=1.0, dark=0.35, sub="*Carbonara*.")),
    P(31.4, "4 SPAGHETTI D", "Top-down: la forchetta arrotola gli spaghetti e li posa a nido; tuorlo, pecorino, pepe, "
      "guanciale.", "And please, no cream.", "tick-tick della forchetta",
      b_pasta("spaghetti", "D", sub="And please, *no cream*.",
              props=[{"what": "forchetta", "x": 0.02, "y": 0.11, "z": 0.0, "rot": 30}])),
    P(33.0, "4 SPAGHETTI D (gag)", "A \"cream\" una brocchetta di panna generica entra dal bordo; whip-pan la porta fuori.",
      "We need to talk about the cream.", "whoosh del whip-pan",
      b_pasta("spaghetti", "D", sub="We need to talk about the *cream*.",
              props=[{"what": "brocca", "x": 0.16, "y": 0.06, "z": 0.05}])),
    # 5 CONCHIGLIE 35-45
    P(35.6, "5 CONCHIGLIE A", "Macro push-in dentro la conchiglia: le righe e la cavità.",
      "Conchiglie. Eleven to thirteen minutes.", "pop", b_pasta("conchiglie", "A", sub=frase_tempo("conchiglie"))),
    P(39.2, "5 CONCHIGLIE C", "Pausa ferma; sagoma del piatto fondo.", "Bolognese.", "pop",
      b_pasta("conchiglie", "C", clear=1.0, dark=0.35, sub="*Bolognese*.")),
    P(41.8, "5 CONCHIGLIE D", "Close-up laterale: ogni conchiglia si riempie di ragù; un pezzo di pane entra e fa la "
      "scarpetta.", "Every shell is a tiny bowl. Still bringing the bread, though.", "bloop del ragù",
      b_pasta("conchiglie", "D", sub="Still bringing the *bread*, though.",
              props=[{"what": "pane", "x": 0.1, "y": 0.09, "z": 0.06, "rot": 160, "scale": 0.6}])),
    # 6 FUSILLI + PAYOFF 45-55
    P(45.6, "6 FUSILLI A", "Orbit a cavatappi: la camera gira e sale lungo l'asse.", "Fusilli. Nine to eleven minutes.",
      "pop", b_pasta("fusilli", "A", sub=frase_tempo("fusilli"))),
    P(49.2, "6 FUSILLI C", "Pausa ferma; sagoma del piatto.", "Tomato and basil.", "pop",
      b_pasta("fusilli", "C", clear=1.0, dark=0.35, sub="*Tomato* and *basil*.")),
    P(51.8, "6 FUSILLI D (payoff)", "Pausa lunga, poi la battuta, asciutta. Niente bottiglia in scena (scelta di Giulio): "
      "solo la battuta, sul piatto pieno di fusilli al pomodoro, camera che scivola piano.", "I said tomato, not [bip] ketchup.",
      "bip chiptune sulla parolaccia, la musica sale",
      b_pasta("fusilli", "D", sub="I said *tomato*, not f***ing ketchup.")),
    P(54.0, "6 FUSILLI E", "Push-in leggero sul piatto finito; il piatto diventa trasparente e al suo posto torna la "
      "penne che gira.", "(nessuna voce)", "la musica sale", b_pasta("fusilli", "E")),
    # 7 CTA + LOOP 55-60
    P(55.6, "7 CTA", "Stessi 5 giri dell'apertura, stessa camera. Il titolo rientra a 56,0-56,5.",
      "What's your favorite pasta?", "intro chiptune", b_giro(55.6, T0 + 55.0, sub="What's your *favorite* pasta?", title=None)),
    P(57.0, "7 CTA", "Giro 3 (spaghetti), titolo di nuovo pieno.", "Let me know in the comments.", "musica",
      b_giro(57.0, T0 + 55.0, sub="Let me know in the *comments*.")),
    P(59.1, "7 CTA", "Giro 5 (fusilli).", "Ciao!", "la musica chiude", b_giro(59.1, T0 + 55.0, sub="*Ciao!*")),
    P(59.967, "7 ULTIMO FOTOGRAMMA", "Fotogramma 1799: la penne (tornata a 59,5) un fotogramma prima del fotogramma 0, nel punto lento "
      "del giro: differenza minima. Sottotitolo spento da 59,6.", "-", "prima nota dell'intro",
      b_giro(59.967, T0 + 55.0)),
]


def fonts():
    try:
        return (ImageFont.truetype("DejaVuSans-Bold.ttf", 34), ImageFont.truetype("DejaVuSans-Bold.ttf", 19),
                ImageFont.truetype("DejaVuSans.ttf", 16), ImageFont.truetype("DejaVuSans-Oblique.ttf", 16))
    except OSError:
        f = ImageFont.load_default()
        return f, f, f, f


def wrap(d, s, font, w):
    out, line = [], ""
    for wd in s.split():
        if d.textlength((line + " " + wd).strip(), font=font) > w:
            out.append(line); line = wd
        else:
            line = (line + " " + wd).strip()
    return out + [line] if line else out


def build_all(idx=None):
    sel = PANNELLI if idx is None else [PANNELLI[i] for i in idx]
    with ThreadPoolExecutor(4) as ex:
        return list(ex.map(lambda p: p["build"](), sel))


def main(out=OUT / "storyboard.png"):
    OUT.mkdir(parents=True, exist_ok=True)
    imgs = build_all()
    fb, fm, fs, fi = fonts()
    cols, g, TH = 7, 14, 230
    rows = (len(PANNELLI) + cols - 1) // cols
    sheet = Image.new("RGB", (g + cols * (W + g), 120 + rows * (H + TH + g)), (14, 18, 28))
    d = ImageDraw.Draw(sheet)
    d.text((g, 14), "STORYBOARD - 5 pastas, 5 pairings  (60 s, 9:16, inglese, senza Alex, stile V3)", font=fb, fill=(244, 170, 60))
    d.text((g, 62), f"IN REVISIONE. {len(PANNELLI)} momenti chiave su 7 scene (5 + 5 x 10 + 5 = 60,0 s). Fotogrammi veri del motore: "
                    "mondo blu How It Works del video pandoro/panettone, paste e piatti in codice (PROVA).", font=fs, fill=(236, 244, 248))
    d.text((g, 86), "Tempi di cottura da Barilla + De Cecco (docs/fonti/pasta.md). Voce af_heart. Musica chiptune 120 BPM. "
                    "Livelli: VOCE > MUSICA > EFFETTI. Bip sulla parolaccia. Sui piatti la camera non sta mai ferma (piatti v2, reference di Giulio).", font=fs, fill=(200, 210, 220))
    rq = OUT / "storyboard_riquadri"
    rq.mkdir(exist_ok=True)
    for i, (p, im) in enumerate(zip(PANNELLI, imgs)):
        r, c = divmod(i, cols)
        x0, y0 = g + c * (W + g), 120 + r * (H + TH + g)
        sheet.paste(Image.fromarray(im), (x0, y0))
        Image.fromarray(im).resize((W * 3, H * 3), Image.NEAREST).save(rq / f"{i + 1:02d}.png")
        m, s = divmod(p["t"], 60)
        d.text((x0, y0 + H + 6), f"{i + 1:02d}  {int(m)}:{s:05.2f}  {p['scena']}", font=fm, fill=(110, 200, 224))
        yy = y0 + H + 32
        for ln in wrap(d, p["desc"], fs, W)[:6]:
            d.text((x0, yy), ln, font=fs, fill=(220, 226, 232)); yy += 19
        for ln in wrap(d, "VOCE: " + p["voce"], fi, W)[:3]:
            d.text((x0, yy), ln, font=fi, fill=(244, 170, 60)); yy += 19
        for ln in wrap(d, "SUONO: " + p["suono"], fs, W)[:2]:
            d.text((x0, yy), ln, font=fs, fill=(150, 170, 190)); yy += 19
    sheet.save(out)
    diff = np.abs(imgs[0].astype(int) - imgs[-1].astype(int)).mean()
    print("scritto", out, f"- differenza media fotogramma 0 / ultimo: {diff:.2f}")
    return out


def prova(idx, out="output/tmp/sb_pasta.png"):
    imgs = build_all(idx)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.concatenate(imgs, 1)).save(out)
    print("scritto", out)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        prova([int(x) for x in sys.argv[1].split(",")])
    else:
        main()
