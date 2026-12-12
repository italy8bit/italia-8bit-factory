"""CHIBI 8-BIT: stampo per i personaggi "speciali" (Santa Lucia, Babbo Natale, Befana, Dante...).

Stile: testa grande, corpo piccolo, braccia e gambe, gambe larghe, contorno nero di 1 pixel attorno a ogni
pezzo, pochi colori pieni (luce da alto-sinistra: ombra a destra e in basso).

Come funziona (tutto disegnato in codice, pixel per pixel):
- Un MANICHINO uguale per tutti: testa, busto, gambe, braccia in pose (destra disegnata, sinistra specchiata).
- I pezzi sono mappe di lettere; ogni lettera e' un colore della palette del personaggio:
    k nero   s/S pelle (luce/ombra)   c/C maglia   p/P pantaloni   b/B scarpe   h/H capelli
    w bianco occhi   m bocca   r guance   y/Y oro   e/E extra 1   f/F extra 2 (fiamma, accessori)
- Un PERSONAGGIO = palette + pezzi in piu' (capelli, vestito, copricapo, oggetto in mano) negli slot:
    dietro (mantello, capelli lunghi), sopra_gambe (gonna), sopra_busto, capelli, copricapo, oggetto.
- Una POSA = braccia + faccia (+ effetto). Il manichino e le pose non cambiano: cambia solo il vestito.

Foglio: python3 -m characters.chibi  ->  output/personaggi/santa_lucia_foglio.png
"""
from __future__ import annotations

import numpy as np

from engine.px import hx

W, H = 48, 40          # tela dello sprite (pixel nativi)
CX = W - 1             # specchio: x' = CX - x


# ---------------------------------------------------------------------------
# Pezzi: mappe di lettere ('.' = trasparente). Si scrivono in minuscolo: l'ombra (maiuscola)
# sul bordo destro e in basso la mette il codice (luce da alto-sinistra).
# ---------------------------------------------------------------------------
def g(s: str) -> list[str]:
    rows = [r for r in s.strip("\n").split("\n")]
    w = max(len(r) for r in rows)
    return [r.ljust(w, ".") for r in rows]


def sym(s: str) -> list[str]:
    """Pezzo simmetrico: si scrive la meta' sinistra, la destra e' lo specchio."""
    return [r + r[::-1] for r in g(s)]


def mirror(rows):
    return [r[::-1] for r in rows]


class P:
    """Pezzo posizionato: mappa, angolo in alto a sinistra, contorno e ombra si/no."""

    def __init__(self, rows, x, y, outline=True, shade=True):
        self.rows, self.x, self.y, self.outline, self.shade = rows, x, y, outline, shade

    def flipped(self):
        w = len(self.rows[0])
        return P(mirror(self.rows), CX - (self.x + w - 1), self.y, self.outline, self.shade)


# --- manichino -------------------------------------------------------------
HEAD = sym("""
....ssss
..ssssss
.sssssss
ssssssss
ssssssss
ssssssss
ssssssss
ssssssss
ssssssss
.sssssss
.sssssss
..ssssss
....ssss
""")
HEAD_XY = (16, 8)

TORSO = sym("""
.cccccc
ccccccc
ccccccc
ccccccc
.cccccc
.cccccc
.cccccc
""")
TORSO_XY = (17, 21)

LEGS = sym("""
....ppppppp
....ppppppp
....ppppp..
...ppppp...
...pppp....
..pppp.....
..pppp.....
bbbbbbb....
bbbbbbb....
""")
LEGS_XY = (13, 28)
# seduta sul bordo (vista davanti): gambe che penzolano, due pose per farle dondolare
LEGS_SIT = sym("""
....ppppppp
....ppppppp
.....pppp..
.....pppp..
.....pppp..
....bbbbb..
""")
LEGS_SIT2 = g("""
....pppppppppppppp....
....pppppppppppppp....
.....pppp....pppp.....
.....pppp....pppp.....
....bbbbb....pppp.....
.............bbbbb....
""")
LEG_POSES = {"in_piedi": LEGS, "seduta": LEGS_SIT, "seduta2": LEGS_SIT2}

# braccio DESTRO dello schermo (spalla in x 31, y 21). Il sinistro e' lo specchio.
ARMS = {
    # pugno vicino al fianco, gomito in fuori (posa "da combattimento" a riposo)
    "fianco": (g("""
cccc...
ccccc..
cccccc.
.ccccc.
..cccc.
..ssss.
..ssss.
..ssss.
"""), 30, 21),
    # braccio alzato: la mano regge qualcosa sopra la spalla (vassoio)
    "su": (g("""
.....sss
.....sss
.....ccc
....cccc
....ccc.
...cccc.
..cccc..
.cccc...
cccc....
cccc....
ccc.....
"""), 30, 12),
    # braccio teso in alto a destra, mano aperta (lancio)
    "lancio": (g("""
......s.s
.....ssss
.....sss.
....cccc.
...cccc..
..cccc...
.cccc....
cccc.....
cccc.....
ccc......
"""), 30, 13),
}
HAND = {"su": (36, 12), "lancio": (37, 13)}

# braccia incrociate sul petto (pezzo unico davanti al busto)
CROSSED = g("""
cccc............cccc
ccccc..........ccccc
cccccc........cccccc
.cccccccccccccccccss
..ccccccccccccccccss
""")
CROSSED_FRONT = g("""
ss................
sscccccccccccccccc
.cccccccccccccccc.
""")
CROSSED_XY = (14, 21)

FACES = {
    "calma": g("""
................
................
................
................
................
..kkk......kkk..
...wkk....wkk...
...kkk....kkk...
...kkk....kkk...
..rr........rr..
......k..k......
.......kk.......
"""),
    "occhi_chiusi": g("""
................
................
................
................
..kkk......kkk..
................
................
...k..k....k..k.
....kk......kk..
..rr........rr..
................
.......kk.......
"""),
    "furba": g("""
................
................
................
................
..kkk...........
.....k..........
...wkk.....kkk..
...kkk....k.....
...kkk.....kkk..
..rr........rr..
.........k......
......kkk.......
"""),
    "manichino": g("""
................
................
................
................
................
................
...wkk....wkk...
...kkk....kkk...
...kkk....kkk...
................
......kkkk......
"""),
}


# ---------------------------------------------------------------------------
# Palette (minuscola = luce, maiuscola = ombra)
# ---------------------------------------------------------------------------
BASE_PAL = dict(
    k="#140c10", w="#ffffff", W="#c8d0e0", m="#7a1e24", r="#f08a7a",
    s="#f6c08e", S="#c88458",
    c="#9a9aa6", C="#62626e", p="#6e6e7a", P="#46464f", b="#3a3a42", B="#24242a",
    h="#3a2a26", H="#22160f", i="#6a4a3c", y="#f8d040", Y="#b07a10",
    e="#ffffff", E="#c8c8d8", f="#ffb020", F="#e8501c", a="#9a9aa8", A="#5e5e6c",
)


# ---------------------------------------------------------------------------
# Composizione
# ---------------------------------------------------------------------------
def _dilate4(m):
    d = m.copy()
    d[1:] |= m[:-1]
    d[:-1] |= m[1:]
    d[:, 1:] |= m[:, :-1]
    d[:, :-1] |= m[:, 1:]
    return d


def paint(img, alpha, part: P, pal, dx=0, dy=0):
    rows = part.rows
    h, w = len(rows), len(rows[0])
    full = np.zeros((H, W), bool)
    keys = np.full((H, W), ".", dtype="<U1")
    for yy in range(h):
        for xx in range(w):
            ch = rows[yy][xx]
            X, Y = part.x + xx + dx, part.y + yy + dy
            if ch != "." and 0 <= X < W and 0 <= Y < H:
                full[Y, X] = True
                keys[Y, X] = ch
    if part.shade:   # ombra di 1 pixel sul bordo destro e in basso
        edge = full.copy()
        edge[:, :-1] &= ~full[:, 1:]
        edge2 = full.copy()
        edge2[:-1] &= ~full[1:]
        edge |= edge2
        for yy, xx in zip(*np.nonzero(edge)):
            up = keys[yy, xx].upper()
            if keys[yy, xx].islower() and up in pal:
                keys[yy, xx] = up
    if part.outline:
        ring = _dilate4(full) & ~full
        img[ring] = hx(pal["k"])
        alpha[ring] = True
    for ch in set(keys[full].tolist()):
        sel = full & (keys == ch)
        img[sel] = hx(pal[ch])
        alpha[sel] = True


def arm(pose: str, side: str) -> P:
    rows, x, y = ARMS[pose]
    p = P(rows, x, y)
    return p if side == "d" else p.flipped()


def compose(char: dict, pose: dict, blink=False):
    """Disegna il personaggio in una posa. Restituisce (rgb HxWx3, alpha HxW)."""
    pal = dict(BASE_PAL, **char.get("pal", {}))
    img = np.zeros((H, W, 3), np.uint8)
    alpha = np.zeros((H, W), bool)
    L = []
    L += pose.get("dietro", char.get("dietro", []))
    L += [P(LEG_POSES[pose.get("gambe", "in_piedi")], *LEGS_XY)] + char.get("sopra_gambe", [])
    arms = pose.get("braccia", ("fianco", "fianco"))
    if arms != "incrociate":
        L += [arm(arms[1], "d"), arm(arms[0], "s")]
    L += [P(TORSO, *TORSO_XY)] + char.get("sopra_busto", [])
    L += [P(HEAD, *HEAD_XY)]
    face = "occhi_chiusi" if blink else pose.get("faccia", "calma")
    L += [P(FACES[face], *HEAD_XY, outline=False, shade=False)]
    L += char.get("capelli", [])
    L += pose.get("copricapo", char.get("copricapo", []))
    if arms == "incrociate":
        L += [P(CROSSED, *CROSSED_XY), P(CROSSED_FRONT, CROSSED_XY[0], CROSSED_XY[1] + 4)]
    for part in L:
        paint(img, alpha, part, pal)
    item = pose.get("oggetto")        # oggetto in mano: davanti a tutto
    if item:
        parts, (ax, ay) = item
        hxp, hyp = HAND[arms[1]]
        for part in parts:
            paint(img, alpha, part, pal, hxp - ax, hyp - ay)
    return img, alpha


# ---------------------------------------------------------------------------
# SANTA LUCIA
# ---------------------------------------------------------------------------
LUCIA_HAIR_BACK = sym("""
....hhhhhh
..hhhhhhhh
.hhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
hhhhhhhhhh
.hhh.hhhhh
..h...hhhh
""")
LUCIA_HAIR = sym("""
.....hhhh
...hhhhhh
..hhhiihh
.hhhihhhh
.hhhhhhhh
hhhhhhh..
hhhhh....
hhhh.....
hhh......
hh.......
hh.......
hh.......
hh.......
h........
""")
LUCIA_CAPE = sym("""
..eeeeeeeee
.eeeeeeeeee
eeeeeeeeeee
eeeeeeeeeee
eeeeeeeeeee
eeeeeeeeeee
eeeeeeeeeee
eeeeeeeeeee
eeeeeeeeeee
eeeeeeeeeee
eeeeeeeeeee
eeeeeeeeeee
eeeeeeeeeee
.eeeeeeeeee
""")
LUCIA_SKIRT = sym("""
...cccccc
...cccccc
..ccccccc
.cccccccc
ccccccccc
""")
LUCIA_BROOCH = sym("""
..eey
eeeey
""")
LUCIA_BELT = sym("""
yyyyyyy
""")
HALO = sym("""
...yyyyy
.yy.....
...YYYYY
""")
CANDLES = g("""
..f.....f......f.....f..
..F.....F......F.....F..
..e.....e......e.....e..
..e.....e......e.....e..
..e.....e......e.....e..
""")
CROWN_LEAVES = sym("""
.dddddddddd
dddddddddd.
""")
PLATE = sym("""
yyyyyyyy
.YYYYYYY
""")
PLATE_EYE = g("""
.ww.
wkkw
wkwW
.WW.
""")
PLATE_PARTS = [P(PLATE, 0, 4, shade=False), P(PLATE_EYE, 3, 1, shade=False), P(PLATE_EYE, 9, 1, shade=False)]
PLATE_ANCHOR = (8, 6)        # il punto del piatto che sta sulla mano

SANTA_LUCIA = {
    "nome": "Santa Lucia",
    "pal": dict(
        h="#2a1712", H="#170c08", i="#6a3e2c",
        c="#f6f2ea", C="#b4b6cc",            # veste bianca
        e="#d62f2a", E="#86141a",            # mantello rosso
        p="#e8e2d8", P="#a8a8c0",            # calze bianche
        b="#9a5a2a", B="#5a2e12",            # sandali
        d="#2f8a3a", D="#175a22",            # foglie della corona (variante)
    ),
    "dietro": [P(HALO, 16, 2, shade=False), P(LUCIA_CAPE, 13, 21), P(LUCIA_HAIR_BACK, 14, 8)],
    "sopra_gambe": [P(LUCIA_SKIRT, 15, 28)],
    "sopra_busto": [P(LUCIA_BELT, 17, 27, shade=False), P(LUCIA_BROOCH, 19, 21, outline=False, shade=False)],
    "capelli": [P(LUCIA_HAIR, 15, 7)],
}
CROWN = [P(CROWN_LEAVES, 13, 7), P(CANDLES, 12, 2, shade=False)]

POSE_LUCIA = {
    "arrivo": dict(braccia=("fianco", "su"), faccia="calma", oggetto=(PLATE_PARTS, PLATE_ANCHOR)),
    "potere": dict(braccia="incrociate", faccia="occhi_chiusi"),
    "furba": dict(braccia=("fianco", "lancio"), faccia="furba"),
    "candele": dict(braccia=("fianco", "fianco"), faccia="calma", copricapo=CROWN,
                    dietro=[P(LUCIA_CAPE, 13, 21), P(LUCIA_HAIR_BACK, 14, 8)]),
}

MANICHINO = {"nome": "Manichino", "pal": {}}


# ---------------------------------------------------------------------------
# VISTA DI PROFILO (muso a destra) e CAMMINATA a 4 pose
# Stesse regole della vista davanti: pezzi a lettere, contorno per pezzo, ombra automatica.
# Lettere maiuscole scritte a mano (P, B, C) = pezzi lontani, piu' scuri.
# ---------------------------------------------------------------------------
HEAD_SIDE = g("""
....ssssss.....
..ssssssssss...
.ssssssssssss..
ssssssssssssss.
ssssssssssssss.
sssssssssssssss
ssssssssssssss.
ssssssssssssss.
.sssssssssssss.
.ssssssssssss..
..ssssssssss...
....ssssss.....
""")
HEAD_SIDE_XY = (17, 8)
FACE_SIDE = {
    "calma": g("""
...............
...............
...............
...............
..........kkk..
..........wk...
..........kk...
..........kk...
.........rr....
.............k.
............k..
"""),
    "occhi_chiusi": g("""
...............
...............
...............
...............
..........kkk..
...............
...............
..........kkk..
.........rr....
.............k.
............k..
"""),
}
TORSO_SIDE = g("""
.ccccccc.
ccccccccc
ccccccccc
ccccccccc
ccccccccc
ccccccccc
ccccccccc
""")
TORSO_SIDE_XY = (19, 21)
# gambe: (righe da y 31, x 13). p/b = gamba vicina, P/B = gamba lontana
LEGS_SIDE = {
    0: g("""
.......pppppp.....
.......pppppp.....
.....PP.....pp....
....PP.......pp...
...PP.........pp..
.BBBB.........bbbb
.BBBB.........bbbb
"""),
    1: g("""
.......pppppp.....
.......pppppp.....
.......PPppp......
.......PPpp.......
.....BBBpp........
....BBB.bbbbb.....
........bbbbb.....
"""),
    2: g("""
.......pppppp.....
.......pppppp.....
.....pp.....PP....
....pp.......PP...
...pp.........PP..
.bbbb.........BBBB
.bbbb.........BBBB
"""),
    3: g("""
.......pppppp.....
.......pppppp.....
.......ppPPP......
.......ppPP.......
.....bbbPP........
....bbb.BBBBB.....
........BBBBB.....
"""),
}
LEGS_SIDE_XY = (13, 30)
# braccio vicino: avanti, giu', indietro (spalla in x 22, y 21)
ARM_SIDE = {
    "avanti": (g("""
ccc...
cccc..
.cccc.
..ccc.
...sss
...ss.
"""), 21, 21),
    "giu": (g("""
ccc.
cccc
cccc
cccc
.ss.
.ss.
"""), 21, 21),
    "indietro": (g("""
.ccc
cccc
ccc.
cc..
ss..
ss..
"""), 19, 21),
    "indica": (g("""
.......ss.
ccc...sss.
ccccccsss.
ccccccss..
cccc......
"""), 21, 20),
}
WALK = [(0, "indietro"), (1, "giu"), (2, "avanti"), (3, "giu")]   # gambe, braccio vicino

LUCIA_HAIR_SIDE = g("""
....hhhhhhh.....
..hhhhhhhhhhh...
.hhhhhiihhhhhh..
hhhhhihhhhhhhhh.
hhhhhhhhhhhhh...
hhhhhhhhh.......
hhhhhhhh........
hhhhhhhh........
hhhhhhh.........
hhhhhhh.........
hhhhhhh.........
hhhhhhh.........
hhhhhhh.........
hhhhhh..........
hhhhh...........
hhhhh...........
hhhhh...........
hhhhh...........
hhhhh...........
hhhhh...........
.hhh............
""")
LUCIA_CAPE_SIDE = g("""
....eeeee
..eeeeeee
.eeeeeeee
eeeeeeeee
eeeeeeee.
eeeeeeee.
eeeeeeee.
eeeeeee..
eeeeeee..
eeeeeee..
eeeeee...
.eeee....
""")
LUCIA_SKIRT_SIDE = g("""
..ccccccccc..
..cccccccccc.
.ccccccccccc.
.cccccccccccc
cccccccccccc.
""")
HALO_SIDE = g("""
..yyyyyyyyyy..
yy..........YY
..YYYYYYYYYY..
""")
SANTA_LUCIA["profilo"] = {
    "dietro": [P(HALO_SIDE, 16, 2, shade=False), P(LUCIA_CAPE_SIDE, 13, 21)],
    "sopra_gambe": [P(LUCIA_SKIRT_SIDE, 16, 28)],
    "sopra_busto": [P(g("yyyyyyyyy"), 19, 27, shade=False)],
    "capelli": [P(LUCIA_HAIR_SIDE, 15, 7)],
}


def compose_side(char: dict, step: int = 0, arm: str | None = None, face: str = "calma", bob: bool = True):
    """Vista di profilo, muso a destra. step 0-3 = posa della camminata; arm forza il braccio (es. 'indica')."""
    pal = dict(BASE_PAL, **char.get("pal", {}))
    prof = char.get("profilo", {})
    legs, arm_walk = WALK[step % 4]
    arm = arm or arm_walk
    dy = -1 if (bob and step % 2 == 1) else 0           # nelle pose di passaggio il corpo sale di 1 pixel
    img = np.zeros((H, W, 3), np.uint8)
    alpha = np.zeros((H, W), bool)
    up = lambda parts: [P(p.rows, p.x, p.y + dy, p.outline, p.shade) for p in parts]
    L = up(prof.get("dietro", []))
    L += [P(LEGS_SIDE[legs], *LEGS_SIDE_XY)] + up(prof.get("sopra_gambe", []))
    L += up([P(TORSO_SIDE, *TORSO_SIDE_XY)]) + up(prof.get("sopra_busto", []))
    L += up([P(HEAD_SIDE, *HEAD_SIDE_XY), P(FACE_SIDE[face], *HEAD_SIDE_XY, outline=False, shade=False)])
    L += up(prof.get("capelli", []))
    rows, ax, ay = ARM_SIDE[arm]
    L += up([P(rows, ax, ay)])
    for part in L:
        paint(img, alpha, part, pal)
    return img, alpha


# ---------------------------------------------------------------------------
# COMPARSE del video Santa Lucia (stesso manichino): BABBO NATALE e BAMBINO in pigiama
# ---------------------------------------------------------------------------
FACES["perplessa"] = g("""
................
................
................
................
.kkkk...........
...........kkkk.
...wkk....wkk...
...kkk....kkk...
...kkk....kkk...
..rr........rr..
................
......k.kk......
""")
FACES["sorpresa"] = g("""
................
................
................
..kkk......kkk..
................
..wkkk....wkkk..
..kkkk....kkkk..
..kkkk....kkkk..
...kk......kk...
..rr........rr..
.......kk.......
.......kk.......
""")
# berretto a punta che ricade a destra, con risvolto e pompon (stesso pezzo per Babbo e per il berretto da notte)
HAT_DOME = g("""
....cccccccc....
..cccccccccccc..
.cccccccccccccc.
cccccccccccccccc
cccccccccccccccc
cccccccccccccccc
""")
HAT_TIP = g("""
cccc...
.ccccc.
..cccc.
...ccc.
....cc.
""")
HAT_TRIM = g("""
eeeeeeeeeeeeeeeeeeee
eeeeeeeeeeeeeeeeeeee
""")
POMPOM = g("""
.ee.
eeee
eeee
.ee.
""")
HAT = [P(HAT_DOME, 16, 3), P(HAT_TIP, 29, 3), P(HAT_TRIM, 14, 9), P(POMPOM, 33, 7)]
BEARD = sym("""
ee.......
eee......
eeee.....
eeeeeeeee
eeeeeeeee
.eeeeeeee
.eeeeeeee
..eeeeeee
....eeeee
""")
MOUSTACHE = sym("""
..eeeee
eeeeeee
""")
SANTA_COAT = sym("""
...cccccc
..ccccccc
.cccccccc
eeeeeeeee
""")
SANTA_BELT = sym("""
nnnnnyy
""")
SACK = g("""
....ff.....
...ffff....
..ffffff...
.ffffffff..
ffffffffff.
ffffffffff.
ffffffffff.
ffffffffff.
.ffffffff..
""")
BABBO_NATALE = {
    "nome": "Babbo Natale",
    "pal": dict(
        c="#d62f2a", C="#86141a",            # vestito rosso
        e="#fff6ec", E="#b8b8cc",            # pelliccia, barba (bianco)
        p="#d62f2a", P="#86141a",
        b="#2a1c20", B="#120a0e",            # stivali
        n="#24181c", f="#a8743a", F="#6a4420",
    ),
    "dietro": [P(SACK, 4, 13)],
    "sopra_gambe": [P(SANTA_COAT, 15, 28)],
    "sopra_busto": [P(SANTA_BELT, 17, 27, shade=False)],
    "capelli": [P(BEARD, 15, 17), P(MOUSTACHE, 17, 18, outline=False)],
    "copricapo": HAT,
}
KID_HAIR = sym("""
hhhh....
hhh.....
hh......
h.......
""")
BAMBINO = {
    "nome": "Bambino",
    "pal": dict(
        c="#4994c6", C="#254987",            # pigiama e berretto da notte azzurri
        e="#fff6ec", E="#b8b8cc",
        p="#4994c6", P="#254987",
        h="#7d580e", H="#4b2c0f",
    ),
    "capelli": [P(KID_HAIR, 16, 11)],
    "copricapo": [P(HAT_DOME, 16, 3), P(HAT_TIP, 29, 3), P(POMPOM, 33, 7)],
}


# ---------------------------------------------------------------------------
# Foglio di prova
# ---------------------------------------------------------------------------
def sheet(path="output/personaggi/santa_lucia_foglio.png", k=8):
    from pathlib import Path

    from PIL import Image

    from engine.gfx import draw as D

    cells = [
        ("MANICHINO", MANICHINO, dict(braccia=("fianco", "fianco"), faccia="manichino")),
        ("ARRIVO", SANTA_LUCIA, POSE_LUCIA["arrivo"]),
        ("POTERE", SANTA_LUCIA, POSE_LUCIA["potere"]),
        ("FURBA", SANTA_LUCIA, POSE_LUCIA["furba"]),
        ("CANDELE", SANTA_LUCIA, POSE_LUCIA["candele"]),
    ]
    pad = 4
    cw, ch = W + pad * 2, H + 12
    out = np.zeros((ch + 14, cw * len(cells), 3), np.uint8)
    out[:] = hx("#f6ecd2")
    for i, (lab, c, pose) in enumerate(cells):
        img, a = compose(c, pose)
        ox, oy = i * cw + pad, 14
        out[oy + 38, ox + 14:ox + 34] = hx("#d8c8a8")
        reg = out[oy:oy + H, ox:ox + W]
        reg[a] = img[a]
        D.text(out, i * cw + cw // 2, oy + H + 2, lab, hx("#ffffff"), align="center")
    D.text(out, out.shape[1] // 2, 3, "SANTA LUCIA - CHIBI 8-BIT", hx("#ffd040"), align="center")
    big = np.repeat(np.repeat(out, k, 0), k, 1)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(big).save(path)
    return path


# ---------------------------------------------------------------------------
# COMPARSE del video Santa Lucia 60 s (stesso manichino, si disegnano a scala 1,5: piu' piccole di Lucia)
# ---------------------------------------------------------------------------
FACES["arrabbiata"] = g("""
................
................
................
................
..kk........kk..
....kk....kk....
...wkk....wkk...
...kkk....kkk...
...kkk....kkk...
..rr........rr..
......kkkk......
.....k....k.....
""")
FACES["felice"] = g("""
................
................
................
................
................
...kk......kk...
..k..k....k..k..
................
................
..rr........rr..
.....k....k.....
......kkkk......
""")
SHORT_HAIR = sym("""
.....hhh
...hhhhh
..hhhhhh
.hhhhhhh
.hhhhh..
hhhh....
hhh.....
hh......
""")
CURLY_HAIR = sym("""
....h.hh
..hhhhhh
.hhhhhhh
hhhhhhhh
hhhh.h..
hhh.....
hh......
""")
HOOD = sym("""
....eeee
..eeeeee
.eeeeeee
eeeeeeee
eeee....
eee.....
eee.....
eee.....
eee.....
eee.....
eee.....
eee.....
eee.....
""")
HEADSCARF = sym("""
....eeee
..eeeeee
.eeeeeee
eeeeeeee
eeeee...
eeee....
eee.....
""")
GRAY_BEARD = sym("""
e........
ee.......
eee......
eeeeeeeee
.eeeeeeee
..eeeeeee
....eeeee
""")
TOGA_BAND = g("""
ee.........
.eee.......
...eee.....
.....eee...
.......eee.
.........ee
""")
HELMET = sym("""
.......ff
.......ff
....aaaaa
..aaaaaaa
.aaaaaaaa
aaaaaaaaa
aaa......
aaa......
""")
ARMOR = sym("""
.aaaaaa
aaaaaaa
aaaaaaa
yyyyyyy
""")
DANTE_CAP = sym("""
.....ccc
...ccccc
..cccccc
.ccccccc
cccccc..
ccccc...
cccc....
ccc.....
eee.....
eee.....
""")
LAUREL = sym("""
d.d.d.d.d
ddddddddd
""")
CANDLE_HAND = g("""
.f.
.F.
.e.
.e.
.e.
yyy
""")
SWEDE_HAIR = sym("""
.....hhh
...hhhhh
..hhhhhh
.hhhhhhh
hhhhhh..
hhhh....
hhh.....
hhh.....
hhh.....
hhh.....
hh......
""")
SASH = sym("""
eeeeeee
""")
TUNIC_SKIRT = sym("""
...cccccc
..ccccccc
.cccccccc
""")

POVERO = {"nome": "Povero", "pal": dict(c="#a17363", C="#76504c", e="#ca8c43", E="#7d580e", p="#ecac7e", P="#c88458",
                                         b="#4b2c0f", B="#2a1c20", h="#aba1ac", H="#817788"),
          "dietro": [P(HOOD, 15, 6)], "sopra_gambe": [P(TUNIC_SKIRT, 15, 28)], "capelli": [P(GRAY_BEARD, 15, 17)]}
POVERA = {"nome": "Povera", "pal": dict(c="#76504c", C="#4d2d34", e="#d0af90", E="#a17363", p="#f6c08e", P="#c88458",
                                         b="#4b2c0f", B="#2a1c20", h="#4b2c0f", H="#2a1c20"),
          "sopra_gambe": [P(LUCIA_SKIRT, 15, 28)], "capelli": [P(HEADSCARF, 15, 6)]}
FIDANZATO = {"nome": "Fidanzato", "pal": dict(c="#fff6ec", C="#d1c9cb", e="#ac1f1f", E="#6e201c", p="#f6c08e", P="#c88458",
                                               b="#7d580e", B="#4b2c0f", h="#2a1712", H="#170c08"),
             "sopra_gambe": [P(TUNIC_SKIRT, 15, 28)], "sopra_busto": [P(TOGA_BAND, 17, 21, outline=False)],
             "capelli": [P(CURLY_HAIR, 16, 7)]}
SOLDATO = {"nome": "Soldato", "pal": dict(c="#ac1f1f", C="#6e201c", a="#aba1ac", A="#6a7fb4", f="#d23424", F="#86141a",
                                           p="#f6c08e", P="#c88458", b="#4b2c0f", B="#2a1c20", y="#dca024", Y="#7d580e"),
           "sopra_gambe": [P(TUNIC_SKIRT, 15, 28)], "sopra_busto": [P(ARMOR, 17, 21)], "copricapo": [P(HELMET, 15, 3)]}
DANTE = {"nome": "Dante", "pal": dict(c="#ac1f1f", C="#6e201c", e="#fff6ec", E="#d1c9cb", p="#ac1f1f", P="#6e201c",
                                       b="#4b2c0f", B="#2a1c20", d="#4c923e", D="#25552b"),
         "sopra_gambe": [P(SANTA_COAT, 15, 28)], "copricapo": [P(DANTE_CAP, 16, 4), P(LAUREL, 15, 7)]}
RAGAZZA_SVEDESE = {"nome": "Ragazza svedese",
                   "pal": dict(c="#fff6ec", C="#d1c9cb", e="#d23424", E="#86141a", p="#fff6ec", P="#d1c9cb",
                               b="#d1c9cb", B="#817788", h="#f4d13c", H="#b89418", i="#fceb7d"),
                   "dietro": [P(LUCIA_HAIR_BACK, 14, 8)], "sopra_gambe": [P(LUCIA_SKIRT, 15, 28)],
                   "sopra_busto": [P(SASH, 17, 27, shade=False)], "capelli": [P(SWEDE_HAIR, 15, 7)]}
CANDLE_ITEM = ([P(CANDLE_HAND, 0, 0, shade=False)], (1, 5))
# Cittadini romani di Siracusa (12/12, comparse sullo sfondo del tempio): tunica bianca, toga colorata, corona d'alloro d'oro
CITTADINO = {"nome": "Cittadino", "pal": dict(c="#fff6ec", C="#d1c9cb", e="#2a66aa", E="#142e60", p="#f6c08e", P="#c88458",
                                               b="#ae5835", B="#6e201c", h="#142e60", H="#0c1838", d="#7cba44", D="#2e7c30"),
             "sopra_gambe": [P(TUNIC_SKIRT, 15, 28)], "sopra_busto": [P(TOGA_BAND, 17, 21, outline=False)],
             "capelli": [P(SHORT_HAIR, 16, 7)], "copricapo": [P(LAUREL, 15, 7, shade=False)]}
CITTADINA = {"nome": "Cittadina", "pal": dict(c="#fff6ec", C="#bce8f4", e="#f05a34", E="#b01e1e", p="#fff6ec", P="#bce8f4",
                                               b="#e0a048", B="#a8561e", h="#a8561e", H="#7a3418", i="#e0a048",
                                               y="#f4c63c", Y="#b07414", d="#f4d13c", D="#b89418"),
             "dietro": [P(LUCIA_HAIR_BACK, 14, 8)], "sopra_gambe": [P(LUCIA_SKIRT, 15, 28)],
             "sopra_busto": [P(SASH, 17, 27, shade=False)], "capelli": [P(LUCIA_HAIR, 15, 7)],
             "copricapo": [P(LAUREL, 15, 7, shade=False)]}

# ---------------------------------------------------------------------------
# QUADRUPEDI di profilo (muso a destra): ASINELLO e BUE. Due pose di camminata (zampe alternate).
# ---------------------------------------------------------------------------
Q_BODY = g("""
....aaaaaaaaaaaaaaaa....
..aaaaaaaaaaaaaaaaaaaa..
.aaaaaaaaaaaaaaaaaaaaaa.
aaaaaaaaaaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaaaaaaaaaa
.aaaaaaaaaaaaaaaaaaaaaa.
..eeeeeeeeeeeeeeeeeeee..
....eeeeeeeeeeeeeeee....
""")
Q_NECK = g("""
....aaaa
...aaaaa
...aaaaa
..aaaaa.
..aaaaa.
.aaaaa..
.aaaaa..
aaaaaa..
aaaaa...
""")
Q_HEAD = g("""
..aaaaaa.....
.aaaaaaaaa...
aaaaaaaaaaaa.
aaaaaaaaaaeee
aaaaaaaaaeeee
.aaaaaaaeeeee
..aaaaaaeeeee
....aaaaeeee.
.......eeee..
""")
Q_EAR = g("""
.a.
aaa
aea
aea
aea
aea
aaa
""")
Q_HORN = g("""
y..
yy.
.yy
""")
Q_MANE = g("""
...hh
..hh.
..hh.
.hh..
.hh..
hh...
""")
Q_TAIL = g("""
...a
..a.
.a..
.a..
hh..
hhh.
.h..
""")
Q_LEG = g("""
aaa
aaa
aaa
aaa
aaa
aaa
aaa
aaa
bbb
""")
Q_FAR_LEG = [r.replace("a", "A") for r in Q_LEG]
Q_BLANKET = g("""
cccccccccccc
cccccccccccc
cccccccccccc
.cccccccccc.
.yyyyyyyyyy.
""")
ASINELLO = {"nome": "Asinello", "orecchie": "lunghe",
            "pal": dict(a="#817788", A="#564a68", e="#d1c9cb", E="#aba1ac", h="#2a1c20", H="#120a0e",
                        b="#2a1c20", B="#120a0e", c="#d23424", C="#86141a", y="#f4d13c", Y="#b89418")}
BUE = {"nome": "Bue", "orecchie": "corna",
       "pal": dict(a="#ae5835", A="#6e201c", e="#f4e1cd", E="#d0af90", h="#4b2c0f", H="#2a1c20",
                   b="#2a1c20", B="#120a0e", y="#f4e1cd", Y="#aba1ac")}

RENNA = {"nome": "Renna", "orecchie": "palchi",          # renna di Babbo Natale (12/12): palchi, naso rosso, sonaglio
         "pal": dict(a="#9a6236", A="#5e3418", e="#e8cfa4", E="#c09c70", h="#2a1c20", H="#120a0e",
                     b="#2a1c20", B="#120a0e", y="#e8cfa4", Y="#a8865c", c="#d23424", C="#86141a")}
Q_ANTLER = g("""
y...y..y
yy..y.y.
.y.yy.y.
.yyy.yy.
..yyyy..
...yy...
...y....
""")
Q_COLLAR = g("""
cc...
.cc..
..cc.
..yy.
""")


def compose_quad(char: dict, step: int = 0, blanket: bool = True):
    """Quadrupede di profilo (zampe alternate con step 0/1). Restituisce (rgb, alpha) 48x40, zoccoli a riga 37."""
    pal = dict(BASE_PAL, **char.get("pal", {}))
    img = np.zeros((H, W, 3), np.uint8)
    alpha = np.zeros((H, W), bool)
    o = 1 if step % 2 else -1
    L = [P(Q_FAR_LEG, 11 - o, 28), P(Q_FAR_LEG, 26 + o, 28)]
    if char.get("orecchie") == "lunghe":
        L += [P([r.replace("a", "A").replace("e", "E") for r in Q_EAR], 35, 0)]
    L += [P(Q_TAIL, 6, 20), P(Q_BODY, 10, 19), P(Q_NECK, 29, 11), P(Q_HEAD, 32, 8)]
    L += [P(Q_LEG, 13 + o, 28), P(Q_LEG, 28 - o, 28)]
    if char.get("orecchie") == "lunghe":
        L += [P(Q_EAR, 32, 1), P(Q_MANE, 30, 9, outline=False)]
    elif char.get("orecchie") == "palchi":
        L += [P(Q_ANTLER, 30, 2, shade=False), P(Q_ANTLER, 36, 2, shade=False), P(g("cccc\n.yy."), 29, 16)]
    else:
        L += [P(Q_HORN, 33, 5, shade=False), P([r[::-1] for r in Q_HORN], 38, 5, shade=False)]
    if blanket and "c" in char["pal"] and char.get("orecchie") != "palchi":
        L += [P(Q_BLANKET, 15, 16)]
    L += [P(g("kk\nkw"), 37, 11, outline=False, shade=False), P(g("k"), 43, 13, outline=False, shade=False)]
    if char.get("orecchie") == "palchi":                                       # naso rosso
        L += [P(g("cc\ncc"), 43, 10, outline=False, shade=False)]
    for part in L:
        paint(img, alpha, part, pal)
    return img, alpha


def sheet_cast(path="output/personaggi/comparse_foglio.png", k=8):
    """Foglio delle comparse: Babbo Natale e il bambino."""
    from pathlib import Path

    from PIL import Image

    from engine.gfx import draw as D

    cells = [
        ("BABBO", BABBO_NATALE, dict(braccia="incrociate", faccia="perplessa")),
        ("BABBO !", BABBO_NATALE, dict(braccia=("fianco", "fianco"), faccia="sorpresa")),
        ("BIMBO", BAMBINO, dict(braccia=("fianco", "fianco"), faccia="calma")),
        ("DORME", BAMBINO, dict(braccia=("fianco", "fianco"), faccia="occhi_chiusi")),
        ("POVERO", POVERO, dict(braccia=("su", "su"), faccia="calma")),
        ("POVERA", POVERA, dict(braccia=("fianco", "fianco"), faccia="felice")),
        ("FIDANZATO", FIDANZATO, dict(braccia=("fianco", "lancio"), faccia="arrabbiata")),
        ("SOLDATO", SOLDATO, dict(braccia=("fianco", "fianco"), faccia="calma")),
        ("DANTE", DANTE, dict(braccia="incrociate", faccia="occhi_chiusi")),
        ("SVEDESE", RAGAZZA_SVEDESE, dict(braccia=("fianco", "su"), faccia="felice", oggetto=CANDLE_ITEM)),
        ("ASINELLO", "quad", ASINELLO),
        ("BUE", "quad", BUE),
        ("LUCIA SEDUTA", SANTA_LUCIA, dict(braccia=("fianco", "fianco"), faccia="felice", gambe="seduta")),
    ]
    pad = 4
    cw, ch = W + pad * 2, H + 12
    out = np.zeros((ch + 14, cw * len(cells), 3), np.uint8)
    out[:] = hx("#24324e")
    for i, (lab, c, pose) in enumerate(cells):
        img, a = compose_quad(pose) if c == "quad" else compose(c, pose)
        ox, oy = i * cw + pad, 14
        reg = out[oy:oy + H, ox:ox + W]
        reg[a] = img[a]
        D.text(out, i * cw + cw // 2, oy + H + 2, lab, hx("#ffffff"), align="center")
    D.text(out, out.shape[1] // 2, 3, "COMPARSE - CHIBI 8-BIT", hx("#ffd040"), align="center")
    big = np.repeat(np.repeat(out, k, 0), k, 1)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(big).save(path)
    return path


if __name__ == "__main__":
    print(sheet())
    print(sheet_cast())
