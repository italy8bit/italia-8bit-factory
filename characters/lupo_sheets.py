"""Fogli modello del lupo (character sheet modulare), tutti disegnati in codice.

    python3 -m characters.lupo_sheets          # scrive output/lupo/*.png

Ogni foglio è disegnato alla risoluzione nativa e ingrandito 4x nearest (pixel netti).
Il foglio 01 è il model sheet "pulito" (niente testo); gli altri hanno etichette di guida.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from PIL import Image

from engine import px
from engine.gfx import draw as D
from . import lupo as L

OUT = "output/lupo"
SCALE = 4
TXT = px.hx("#3f2117")       # testo etichette (marrone scuro)
TXT2 = px.hx("#94613d")      # testo secondario
GUIDE = px.hx("#1f8a8a")     # guide del rig (teal: non esiste nel personaggio, non si confonde)
GUIDE2 = px.hx("#b8dcd4")
LINE = px.hx("#d9c7a3")      # righe della griglia


class Sheet:
    def __init__(self, w, h):
        self.c = px.Canvas(w, h)
        self.c.fill(L.BG)

    @property
    def rgb(self):
        return self.c.rgb

    def title(self, s, sub=None):
        D.text(self.rgb, 6, 4, s, TXT, font="serif", outline=None, shadow=False)
        if sub:
            D.text(self.rgb, 6, 21, sub, TXT2, outline=None, shadow=False)

    def label(self, x, y, s, color=TXT, align="center"):
        D.text(self.rgb, x, y, s, color, outline=None, shadow=False, align=align)

    def hline(self, y, x0, x1, color=LINE, dash=0):
        y = int(y)
        for x in range(int(x0), int(x1)):
            if not dash or (x // dash) % 2 == 0:
                if 0 <= y < self.c.h and 0 <= x < self.c.w:
                    self.rgb[y, x] = color

    def vline(self, x, y0, y1, color=LINE, dash=0):
        x = int(x)
        for y in range(int(y0), int(y1)):
            if not dash or (y // dash) % 2 == 0:
                if 0 <= y < self.c.h and 0 <= x < self.c.w:
                    self.rgb[y, x] = color

    def marker(self, x, y, color=GUIDE):
        """Cerchietto con punto centrale = perno di un'articolazione."""
        xi, yi = int(math.floor(x)), int(math.floor(y))
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d2 = dx * dx + dy * dy
                if 5 <= d2 <= 10 or d2 == 0:
                    if 0 <= yi + dy < self.c.h and 0 <= xi + dx < self.c.w:
                        self.rgb[yi + dy, xi + dx] = color

    def save(self, name):
        os.makedirs(OUT, exist_ok=True)
        path = f"{OUT}/{name}.png"
        img = Image.fromarray(self.rgb).resize((self.c.w * SCALE, self.c.h * SCALE), Image.NEAREST)
        img.save(path)
        print(f"  {path}  {img.size[0]}x{img.size[1]}")
        return path


def ghost(sheet, draw_fn, amount=0.62):
    """Disegna il personaggio sbiadito (sagoma guida su cui tracciare il rig)."""
    tmp = px.Canvas(sheet.c.w, sheet.c.h)
    draw_fn(tmp)
    bg = px.hx(L.BG).astype(np.float32)
    mix = (tmp.rgb.astype(np.float32) * (1 - amount) + bg * amount).astype(np.uint8)
    sheet.rgb[tmp.alpha] = mix[tmp.alpha]


# ---------------------------------------------------------------------------
# 01 model sheet: fronte, profilo, retro in T-pose (pulito, senza testo)
# ---------------------------------------------------------------------------

def sheet_turnaround():
    s = Sheet(480, 220)
    g = 196
    L.body_front(s.c, 84, g, 1.0)
    L.body_side(s.c, 240, g, 1.0)
    L.body_front(s.c, 396, g, 1.0, back=True)
    return s.save("01_model_sheet_tpose")


# ---------------------------------------------------------------------------
# 02 proporzioni e articolazioni
# ---------------------------------------------------------------------------

def sheet_proportions():
    s = Sheet(480, 250)
    s.title("PROPORZIONI E ARTICOLAZIONI", "1 testa: 40 px  -  altezza 3,5 teste (orecchie escluse)")
    g = 236
    # griglia a teste
    for n in range(0, 8):
        y = g - n * 20
        s.hline(y, 18, 470, LINE if n % 2 == 0 else px.hx("#e8dcc0"), dash=0 if n % 2 == 0 else 2)
        if n % 2 == 0 or n == 7:
            s.label(4, y - 4, f"{n / 2:g}".replace(".", ","), TXT2, align="left")
    # fronte con perni
    L.body_front(s.c, 92, g, 1.0)
    for name, (x, y) in L.joints_front(92, g, 1.0).items():
        if name != "testa":
            s.marker(x, y)
    # profilo con perni
    L.body_side(s.c, 220, g, 1.0)
    for name, (x, y) in L.joints_side(220, g, 1.0).items():
        if name != "testa":
            s.marker(x, y)
    # guida del rig: sagoma sbiadita, ossa e anelli di spigoli (edge loop) attorno alle pieghe
    ghost(s, lambda c: L.body_front(c, 372, g, 1.0))
    J = L.joints_front(372, g, 1.0)
    bones = [("collo", "testa"), ("radice coda", "collo"), ("bacino", "radice coda")]
    for n in ("sx", "dx"):
        bones += [("collo", f"spalla {n}"), (f"spalla {n}", f"gomito {n}"), (f"gomito {n}", f"polso {n}"),
                  ("bacino", f"anca {n}"), (f"anca {n}", f"ginocchio {n}"), (f"ginocchio {n}", f"caviglia {n}")]
    for a, b in bones:
        L.stroke(s.c, [J[a], J[b]], 1.0, GUIDE)
    # mani e dita: ossa corte
    for side, n in ((-1, "sx"), (1, "dx")):
        wx, wy = J[f"polso {n}"]
        L.stroke(s.c, [(wx, wy), (wx + side * 8, wy)], 1.0, GUIDE)
        for dy in (-3, 0, 3):
            L.stroke(s.c, [(wx + side * 10, wy + dy), (wx + side * 16, wy + dy)], 1.0, GUIDE)
    # coda: catena di 4 ossa
    tp = L.bez([(372 + 6, g - 56), (372 + 22, g - 50), (372 + 29, g - 34), (372 + 28, g - 16)], 5)
    L.stroke(s.c, [J["radice coda"]] + [tuple(p) for p in tp], 1.0, GUIDE)
    for p in tp:
        s.marker(*p)
    # anelli: 3 linee perpendicolari a ogni piega (spalla, gomito, polso, anca, ginocchio, caviglia)
    for n in ("sx", "dx"):
        for j, w in ((f"spalla {n}", 8), (f"gomito {n}", 7), (f"polso {n}", 6)):
            x, y = J[j]
            for d in (-3, 0, 3):
                s.vline(x + d, y - w, y + w, GUIDE if d == 0 else GUIDE2)
        for j, w in ((f"anca {n}", 11), (f"ginocchio {n}", 8), (f"caviglia {n}", 7)):
            x, y = J[j]
            for d in (-3, 0, 3):
                s.hline(y + d, x - w, x + w, GUIDE if d == 0 else GUIDE2)
    for name, (x, y) in J.items():
        s.marker(x, y)
    s.label(92, 40, "FRONTE", TXT2)
    s.label(220, 40, "PROFILO", TXT2)
    s.label(372, 40, "OSSA + ANELLI DI PIEGA", TXT2)
    return s.save("02_proporzioni_articolazioni")


# ---------------------------------------------------------------------------
# 03 corpo e arti: vista esplosa, pieghe, code
# ---------------------------------------------------------------------------

def sheet_body():
    s = Sheet(480, 370)
    s.title("CORPO E ARTI", "parti separate (vista esplosa), pieghe di gomito e ginocchio, pose della coda")
    L.body_front(s.c, 112, 222, 1.0, explode=1.3)
    s.label(118, 252, "VISTA ESPLOSA (PARTI SEPARATE)", TXT2)
    # pieghe del gomito (braccio destro dal lato, spalla fissa)
    s.label(330, 40, "GOMITO 0 / 45 / 90 / 130", TXT)
    for i, bend in enumerate((0, 45, 90, 130)):
        sx, sy = 252 + i * 52, 62
        el, wr, hang = L._arm_chain(sx, sy, 1, 10, bend, 1.0)
        L.fill(s.c, L.tube(s.c, [(sx, sy), el, wr], [r for r in L.ARM_R]), "pelo")
        L.hand(s.c, wr[0], wr[1], hang, L.HK, "rilassata")
        s.marker(*el)
    # pieghe del ginocchio (profilo)
    s.label(330, 122, "GINOCCHIO 0 / 45 / 90 / 120", TXT)
    for i, bend in enumerate((0, 45, 90, 120)):
        hx_, hy = 262 + i * 52, 146
        kn, an = L._side_leg(hx_, hy, bend * 0.5, bend, 1.0)
        L.foot_side(s.c, an[0], an[1], L.FK, ang=bend * 0.5)
        L.fill(s.c, L.tube(s.c, [(hx_, hy), kn, an], [r for r in L.LEG_R]), "pelo")
        s.marker(*kn)
    # code
    s.label(240, 266, "CODA: RIPOSO / FELICE / ALLERTA / PAURA / CURIOSA (4 OSSA, PUNTA CREMA)", TXT)
    for i, kind in enumerate(("riposo", "felice", "allerta", "paura", "curiosa")):
        rx, ry = 70 + i * 86, 310
        if kind == "allerta":
            rx += 18
        L.tail(s.c, rx, ry, 1.0, kind)
        s.marker(rx, ry)
        s.label(rx - 10, 358, kind.upper(), TXT2)
    return s.save("03_corpo_arti_coda")


# ---------------------------------------------------------------------------
# 04 mani e piedi
# ---------------------------------------------------------------------------

def sheet_hands():
    s = Sheet(480, 320)
    s.title("MANI E PIEDI", "3 dita + pollice, palmo crema con cuscinetti; piedi grandi a 3 dita")
    k = 3.2
    names = [("aperta", "dorso"), ("rilassata", "dorso"), ("pugno", "dorso"), ("presa", "dorso"),
             ("indica", "dorso"), ("pollice", "dorso"), ("artigli", "dorso"), ("aperta", "palmo")]
    for i, (pose, view) in enumerate(names):
        col, row = i % 4, i // 4
        cx, cy = 34 + col * 116, 72 + row * 98
        ang = -90 if pose != "pollice" else 0
        wx, wy = cx, cy + 30
        if pose == "pollice":
            wx, wy = cx - 24, cy + 6
        L.hand(s.c, wx, wy, ang, k, pose, view=view)
        s.marker(wx, wy)
        lab = pose.upper() + (" (PALMO)" if view == "palmo" else "")
        s.label(cx + 6, cy + 38, lab, TXT2)
    # piedi
    gy = 306
    s.label(240, 240, "PIEDE: DAVANTI / PROFILO / PIANTA / TALLONE", TXT)
    L.foot_front(s.c, 70, gy, 2.4, 1)
    L.foot_side(s.c, 150, gy - 9 * 2.4 + 6, 2.4, ground=gy)
    L.foot_sole(s.c, 300, gy - 22, 1.7)
    L.foot_front(s.c, 400, gy, 2.4, 1, back=True)
    return s.save("04_mani_piedi")


# ---------------------------------------------------------------------------
# 05 testa: giro completo e componenti (occhi, sopracciglia, bocche, orecchie)
# ---------------------------------------------------------------------------

def _patch(s, x, y, rx, ry, rmp="pelo"):
    L.fill(s.c, L.oval(s.c, x, y, rx, ry), rmp, v=0.6, outline=False)


def sheet_head():
    s = Sheet(480, 420)
    s.title("TESTA: GIRO E COMPONENTI", "fronte / tre quarti / profilo / retro  -  poi occhi, sopracciglia, bocche, orecchie")
    k = 2.0
    y = 104
    L.head_front(s.c, 62, y, k)
    L.head_front(s.c, 178, y, k, turn=0.55)
    L.head_side(s.c, 282, y, k)
    L.head_front(s.c, 412, y, k, back=True)
    for x, lab in ((62, "FRONTE"), (178, "TRE QUARTI"), (300, "PROFILO"), (412, "RETRO")):
        s.label(x, 152, lab, TXT2)
    # occhi
    s.label(6, 166, "OCCHI", TXT, align="left")
    ke = 2.4
    eyes = [("open", {}, "APERTO"), ("open", {"lid": 0.45}, "SOCCHIUSO"), ("wide", {}, "SPALANCATO"),
            ("squint", {}, "STRIZZATO"), ("happy", {}, "FELICE"), ("closed", {}, "CHIUSO"),
            ("open", {"look": (1, 0)}, "GUARDA DX"), ("open", {"look": (0, -1)}, "GUARDA SU")]
    for i, (mode, extra, lab) in enumerate(eyes):
        x, yy = 34 + i * 58, 198
        _patch(s, x, yy, 22, 19)
        e = dict(L.EXPR["neutra"], lid=0.0, look=(0, 0))
        e.update(extra)
        L.eye_front(s.c, x, yy, ke, 1, mode, e)
        s.label(x, 220, lab, TXT2)
    # sopracciglia
    s.label(6, 236, "SOPRACCIGLIA", TXT, align="left")
    brows = [(0, 0, "NEUTRO"), (5, -1, "ALZATO"), (-2, 2.4, "ARRABBIATO"), (1, -2.2, "PREOCCUPATO"),
             (-3, 0.6, "SCETTICO")]
    for i, (r, t, lab) in enumerate(brows):
        x, yy = 48 + i * 94, 268
        _patch(s, x, yy, 30, 18)
        for side in (-1, 1):
            rr = r if not (lab == "SCETTICO" and side == 1) else 4
            L.brow_front(s.c, x + side * 11, yy + 12, 1.6, side, rr, t)
        s.label(x, 288, lab, TXT2)
    # bocche (sul muso)
    s.label(6, 302, "BOCCHE", TXT, align="left")
    mouths = [("smirk", "SORRISETTO"), ("smile", "SORRISO"), ("grin", "RISATA"), ("o", "OH!"),
              ("flat", "PIATTA"), ("frown", "DELUSA"), ("teeth", "DENTI"), ("tongue", "LINGUACCIA")]
    for i, (m, lab) in enumerate(mouths):
        x, yy = 34 + i * 58, 328
        L.fill(s.c, L.oval(s.c, x, yy, 25, 17), "crema", v=0.75)
        L.mouth_front(s.c, x, yy - 2, 2.2, m)
        L.fill(s.c, L.oval(s.c, x, yy - 13, 9, 5.5), "naso", bias=0.1)
        s.label(x, 350, lab, TXT2)
    # orecchie
    s.label(6, 362, "ORECCHIE", TXT, align="left")
    ears = [(-10, "AVANTI"), (0, "DRITTE"), (30, "DI LATO"), (70, "INDIETRO"), (100, "BASSE")]
    for i, (a, lab) in enumerate(ears):
        x = 64 + i * 88
        L.ear_front(s.c, x + 9, 398, 1.2, 1, a)
        L.ear_front(s.c, x - 9, 398, 1.2, -1, a)
        s.label(x, 410, lab, TXT2)
    return s.save("05_testa_componenti")


# ---------------------------------------------------------------------------
# 06 espressioni chiave
# ---------------------------------------------------------------------------

def sheet_expressions():
    s = Sheet(480, 420)
    s.title("ESPRESSIONI CHIAVE", "stesse proporzioni: cambiano solo occhi, palpebre, sopracciglia, bocca e orecchie")
    names = list(L.EXPR.keys())
    for i, n in enumerate(names):
        col, row = i % 3, i // 3
        x, y = 82 + col * 158, 102 + row * 128
        L.head_front(s.c, x, y, 2.0, L.EXPR[n])
        s.label(x, y + 46, n.upper(), TXT)
    return s.save("06_espressioni")


# ---------------------------------------------------------------------------
# 07 pose di prova (mostrano che le parti funzionano insieme)
# ---------------------------------------------------------------------------
FRONT_POSES = [
    ("A-POSE", L.pose(arm_l=(48, 0), arm_r=(48, 0), leg_l=(5, 0), leg_r=(5, 0))),
    ("MANI AI FIANCHI", L.pose(arm_l=(40, 85), arm_r=(40, 85), hand_l="pugno", hand_r="pugno", expr="determinata")),
    ("COMANDA!", L.pose(arm_l=(40, 85), arm_r=(-38, -4), hand_l="pugno", hand_r="indica", expr="prepotente",
                        tail_front=[(0, 0), (16, -2), (28, -10), (34, -24)])),
    ("CIAO", L.pose(arm_l=(62, 8), arm_r=(-10, -84), hand_r="aperta", view_r="palmo", expr="felice",
                    tail_front=[(0, 0), (14, -6), (26, -18), (24, -34)])),
    ("EVVIVA", L.pose(arm_l=(-52, -18), arm_r=(-52, -18), hand_l="pugno", hand_r="pugno", expr="entusiasta",
                      leg_l=(9, 0), leg_r=(9, 0), tail_front=[(0, 0), (14, -6), (26, -18), (24, -34)])),
    ("BOH?", L.pose(arm_l=(62, -112), arm_r=(62, -112), hand_l="aperta", hand_r="aperta", view_l="palmo",
                    view_r="palmo", expr="curiosa")),
]

WALK = [
    ("CONTATTO", L.side_pose(tpose=False, near_leg=(26, 4, -14), far_leg=(-24, 14, 18), near_arm=(-26, 18),
                             far_arm=(26, 26), auto_ground=True)),
    ("ABBASSO", L.side_pose(tpose=False, near_leg=(12, 22, -2), far_leg=(-18, 48, 34), near_arm=(-12, 18),
                            far_arm=(12, 22), auto_ground=True)),
    ("PASSAGGIO", L.side_pose(tpose=False, near_leg=(0, 2, 0), far_leg=(16, 56, 12), near_arm=(0, 16),
                              far_arm=(0, 16), auto_ground=True)),
    ("ALTO", L.side_pose(tpose=False, near_leg=(-16, 4, 16), far_leg=(30, 22, -6), near_arm=(18, 24),
                         far_arm=(-18, 14), auto_ground=True)),
]


def sheet_poses():
    s = Sheet(480, 420)
    s.title("POSE DI PROVA", "le stesse parti ricomposte: nessuna si deforma, ogni piega cade su un'articolazione")
    g = 196
    for i, (lab, p) in enumerate(FRONT_POSES):
        x = 46 + i * 78
        L.body_front(s.c, x, g, 0.92, p)
        s.label(x, g + 6, lab, TXT2)
    s.label(240, 222, "CAMMINATA (PROFILO): CONTATTO / ABBASSO / PASSAGGIO / ALTO", TXT)
    g2 = 400
    s.hline(g2, 20, 460, LINE)
    for i, (lab, p) in enumerate(WALK):
        x = 74 + i * 110
        L.body_side(s.c, x, g2, 1.0, p)
        s.label(x, 406, lab, TXT2)
    return s.save("07_pose_prova")


# ---------------------------------------------------------------------------
# 08 palette e regole
# ---------------------------------------------------------------------------

def sheet_palette():
    s = Sheet(480, 300)
    s.title("PALETTE E REGOLE DI STILE", "unici colori del personaggio, dal più scuro al più chiaro")
    y = 36
    for key, name in L.PALETTE_NAMES.items():
        rmp = L.R[key]
        s.label(8, y + 3, name.upper(), TXT, align="left")
        for i, col in enumerate(rmp):
            x0 = 150 + i * 52
            s.rgb[y:y + 13, x0:x0 + 48] = col
            s.rgb[y - 1, x0 - 1:x0 + 49] = L.INK
            s.rgb[y + 13, x0 - 1:x0 + 49] = L.INK
            s.rgb[y - 1:y + 14, x0 - 1] = L.INK
            s.rgb[y - 1:y + 14, x0 + 48] = L.INK
            hexs = "#%02X%02X%02X" % tuple(int(v) for v in col)
            lum = col.astype(float) @ [0.3, 0.59, 0.11]
            D.text(s.rgb, x0 + 24, y + 3, hexs, px.hx("#fffaf0") if lum < 120 else L.INK, outline=None,
                   shadow=False, align="center")
        y += 20
    s.label(8, y + 3, "CONTORNO / SFONDO", TXT, align="left")
    for i, col in enumerate((L.INK, px.hx(L.BG))):
        x0 = 150 + i * 52
        s.rgb[y:y + 13, x0:x0 + 48] = col
        s.rgb[y - 1, x0 - 1:x0 + 49] = L.INK
        s.rgb[y + 13, x0 - 1:x0 + 49] = L.INK
        s.rgb[y - 1:y + 14, x0 - 1] = L.INK
        s.rgb[y - 1:y + 14, x0 + 48] = L.INK
        hexs = "#%02X%02X%02X" % tuple(int(v) for v in col)
        D.text(s.rgb, x0 + 24, y + 3, hexs, px.hx("#fffaf0") if i == 0 else L.INK, outline=None, shadow=False,
               align="center")
    y += 24
    rules = ["LUCE CALDA DA ALTO-SINISTRA, 4 TONI A GRADINI, DITHERING SOLO NEI PASSAGGI",
             "CONTORNO SCURO 1 PX ATTORNO A OGNI PARTE (TESTA, MUSO, ARTI, MANI, DITA)",
             "PELO CIOCCOLATO OVUNQUE; CREMA SOLO SU MUSO, GUANCE, PETTO E PANCIA,",
             "  INTERNO ORECCHIE, PUNTA DELLA CODA E PALMI",
             "BANDANA ROSSA: NODO DAVANTI + 2 LEMBI CORTI (DA DIETRO SOLO LA FASCIA)"]
    for r in rules:
        s.label(8, y, "- " + r, TXT, align="left")
        y += 11
    return s.save("08_palette_regole")


def contact(paths, out=f"{OUT}/00_indice.png", width=1920):
    """Indice: tutti i fogli impilati in un'unica immagine ridotta."""
    imgs = [Image.open(p) for p in paths]
    cols = 2
    cw = width // cols
    thumbs = [im.resize((cw, int(im.size[1] * cw / im.size[0])), Image.NEAREST) for im in imgs]
    rows = [thumbs[i:i + cols] for i in range(0, len(thumbs), cols)]
    H = sum(max(t.size[1] for t in r) for r in rows)
    sheet = Image.new("RGB", (width, H), L.BG)
    y = 0
    for r in rows:
        for j, t in enumerate(r):
            sheet.paste(t, (j * cw, y))
        y += max(t.size[1] for t in r)
    sheet.save(out)
    print(f"  {out}  {sheet.size[0]}x{sheet.size[1]}")
    return out


SHEETS = [sheet_turnaround, sheet_proportions, sheet_body, sheet_hands, sheet_head, sheet_expressions,
          sheet_poses, sheet_palette]


def main(argv):
    only = argv[1:] if len(argv) > 1 else None
    paths = []
    for fn in SHEETS:
        if only and not any(o in fn.__name__ for o in only):
            continue
        paths.append(fn())
    if not only:
        contact(paths)


if __name__ == "__main__":
    main(sys.argv)
