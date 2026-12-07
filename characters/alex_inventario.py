"""INVENTARIO A STRATI di Alex Donghi (Lupo V2): quali pezzi esistono oggi e in che ordine vengono dipinti.

Non disegna niente di nuovo: "registra" il lupo approvato mentre viene disegnato (in piedi, braccia a riposo)
nelle tre viste base (profilo 90, 3/4 45, davanti 0). Ogni pennellata (B.layer, B.flat, B.line, B.dot e le
scritture dirette nei pixel, come occhi e pieghe delle dita) viene assegnata al pezzo che la sta disegnando.
Ordine di pittura = ordine degli strati (1 = il più lontano, dietro a tutto).

Uso: python3 -m characters.alex_inventario
  -> output/alex/01_inventario_strati.png (per ogni vista: Alex intero + i pezzi staccati e numerati)
  e stampa la tabella dei pezzi (è la stessa di characters/ALEX_PEZZI.md)."""
from __future__ import annotations

import inspect
import os
from dataclasses import dataclass, field

import numpy as np
from PIL import Image

from characters import lupo_gambe as G
from characters import lupo_mani as M
from characters import lupo_walk as Lw
from characters.base import lupo_base_v2 as B
from engine.gfx import draw as D

ROOT = os.path.dirname(os.path.abspath(__file__))
VIEWS = ((2, "PROFILO 90"), (1, "3/4 45"), (0, "DAVANTI 0"))
PRIMS = ("layer", "flat", "line", "dot")
# funzioni che disegnano un pezzo intero: ogni chiamata è un pezzo (contato per sapere se è il primo o il secondo)
PIECE_FUNCS = ((B, "tail"), (B, "ear"), (B, "eye"), (B, "brow"), (B, "mouth"), (B, "bandana_knot"),
               (B, "bandana_front"), (M, "paint_hand"), (Lw, "leg"))


@dataclass
class Pezzo:
    n: int                      # strato (1 = dietro a tutto)
    nome: str
    rgb: np.ndarray             # colori dipinti dal pezzo (al momento in cui è stato dipinto)
    mask: np.ndarray            # pixel dipinti dal pezzo
    fonti: list = field(default_factory=list)   # funzioni del codice che lo disegnano


# nome del pezzo: (vista, funzione, quante volte è già stata chiamata) oppure (vista, funzione, riga)
NOMI = {
    # profilo (muso a destra): lato vicino = destro del lupo
    (2, "tail", 0): "coda", (2, "paint_hand", 0): "braccio lontano", (2, "leg", 0): "gamba lontana",
    (2, "frame", 117): "busto e pancia", (2, "leg", 1): "gamba vicina",
    (2, "head_side", 525): "orecchio lontano", (2, "ear", 0): "orecchio vicino",
    (2, "head_side", 535): "testa: cranio e muso", (2, "head_side", 537): "naso", (2, "head_side", 538): "naso",
    (2, "head_side", 545): "bocca", (2, "head_side", 546): "bocca", (2, "head_side", 559): "occhio",
    (2, "head_side", 563): "sopracciglio", (2, "frame", 126): "foulard", (2, "bandana_knot", 0): "nodo del foulard",
    (2, "paint_hand", 1): "braccio vicino",
    # 3/4 (muso a destra)
    (1, "tail", 0): "coda", (1, "paint_hand", 0): "braccio lontano", (1, "body_34", 225): "gamba lontana",
    (1, "body_34", 232): "busto, pancia e gamba vicina",
    (1, "ear", 0): "orecchio lontano", (1, "ear", 1): "orecchio vicino",
    (1, "head_34", 90): "testa: cranio e muso", (1, "head_34", 94): "naso", (1, "head_34", 95): "naso",
    (1, "mouth_34", 35): "bocca", (1, "mouth_34", 36): "bocca",
    (1, "eye", 0): "occhio vicino", (1, "brow", 0): "sopracciglio vicino",
    (1, "eye", 1): "occhio lontano", (1, "brow", 1): "sopracciglio lontano",
    (1, "body_34", 244): "foulard", (1, "body_34", 245): "foulard", (1, "paint_hand", 1): "braccio vicino",
    # davanti (sinistra/destra = dello schermo)
    (0, "tail", 0): "coda", (0, "body_front", 162): "busto, pancia, gambe e piedi",
    (0, "paint_hand", 0): "braccio sinistro", (0, "paint_hand", 1): "braccio destro",
    (0, "ear", 0): "orecchio sinistro", (0, "ear", 1): "orecchio destro",
    (0, "head", 504): "testa: cranio e guance", (0, "head", 508): "naso", (0, "head", 509): "naso",
    (0, "head", 510): "naso", (0, "mouth", 0): "bocca",
    (0, "eye", 0): "occhio sinistro", (0, "brow", 0): "sopracciglio sinistro",
    (0, "eye", 1): "occhio destro", (0, "brow", 1): "sopracciglio destro",
    (0, "bandana_front", 0): "foulard",
}
# pezzi che scrivono i pixel PRIMA della loro prima pennellata (occhi)
FIRST_DIRECT = {("head_side", 559)}
# nomi corti per il foglio
SHORT = {"busto, pancia e gamba vicina": "busto+gamba vic.", "busto, pancia, gambe e piedi": "busto e gambe",
         "sopracciglio vicino": "soprac. vicino", "sopracciglio lontano": "soprac. lontano",
         "sopracciglio sinistro": "soprac. sinistro", "sopracciglio destro": "soprac. destro",
         "orecchio sinistro": "orecchio sinistr."}
# funzioni che aggiungono dettagli al pezzo appena dipinto (unghie)
ATTACH = {"_claws"}


class Registratore:
    """Dentro il blocco `with` registra le pennellate su F, divise per pezzo."""

    def __init__(self, view):
        self.view = view
        self.steps = []          # (chiave, maschera, rgb)
        self.calls = []          # pila delle funzioni-pezzo attive: (nome, indice)
        self.count = {}
        self.snap = None
        self.old = []

    def _where(self):
        if self.calls:
            return self.calls[-1]
        for fr in inspect.stack()[2:]:
            if fr.filename.startswith(ROOT) and not fr.filename.endswith("alex_inventario.py"):
                return (fr.function, fr.lineno)
        return ("?", 0)

    def _add(self, key, F, before, shape=None):
        d = (F.rgb != before).any(axis=2)
        if shape is not None:
            d |= shape
        if d.any():
            self.steps.append((key, d, F.rgb.copy()))

    def _prim(self, fn):
        def w(F, *a, **kw):
            key = self._where()
            if self.snap is not None:        # scritture dirette fatte dopo l'ultima pennellata
                # di solito sono dettagli del pezzo appena dipinto (pieghe delle dita, sopracciglio tagliato);
                # l'occhio invece scrive i pixel prima della sua prima pennellata
                gk = key if (not self.steps or key in FIRST_DIRECT or key[0] == "eye") else self.steps[-1][0]
                self._add(gk, F, self.snap)
            before = F.rgb.copy()
            r = fn(F, *a, **kw)
            self._add(key, F, before, _shape(fn.__name__, F, a, kw))
            self.snap = F.rgb.copy()
            return r
        return w

    def _piece(self, name, fn):
        def w(*a, **kw):
            i = self.count.get(name, 0)
            self.count[name] = i + 1
            self.calls.append((name, i))
            try:
                return fn(*a, **kw)
            finally:
                self.calls.pop()
        return w

    def __enter__(self):
        for n in PRIMS:
            self.old.append((B, n, getattr(B, n)))
            setattr(B, n, self._prim(getattr(B, n)))
        for mod, n in PIECE_FUNCS:
            self.old.append((mod, n, getattr(mod, n)))
            setattr(mod, n, self._piece(n, getattr(mod, n)))
        return self

    def __exit__(self, *exc):
        for mod, n, f in reversed(self.old):
            setattr(mod, n, f)

    def finish(self, F):
        if self.snap is not None and self.steps:
            self._add(self.steps[-1][0], F, self.snap)


def _shape(name, F, a, kw):
    """Sagoma intera della pennellata (anche dove il colore non cambia): così il pezzo staccato non ha buchi."""
    if name in ("layer", "flat"):
        return np.asarray(a[0], bool)
    if name == "line":
        return B.seg(F, a[0], a[1])
    if name == "dot":
        x, y, n = a[0], a[1], (a[3] if len(a) > 3 else kw.get("n", 1))
        m = np.zeros(F.X.shape, bool)
        xi, yi = int(np.floor(x)), int(np.floor(y))
        m[max(0, yi):max(0, yi + n), max(0, xi):max(0, xi + n)] = True
        return m
    return None


def _nome(view, key):
    fn, x = key
    return NOMI.get((view, fn, x), f"{fn}:{x}")


def pezzi(view, x=100, g=250, k=1.0, P=None, F=None):
    """Disegna Alex in piedi nella vista data registrando i pezzi. Restituisce (F, [Pezzo])."""
    P = P or B.palette("notte", eyes="verde")
    F = F or B.Fig(200, 260, P)
    with Registratore(view) as R:
        G.draw_pose(F, x, g, k, "in piedi", view)
    R.finish(F)
    out: list[Pezzo] = []
    for key, d, rgb in R.steps:
        nome = out[-1].nome if (key[0] in ATTACH and out) else _nome(view, key)
        if out and out[-1].nome == nome:
            p = out[-1]
            p.rgb[d] = rgb[d]
            p.mask |= d
        else:
            out.append(Pezzo(len(out) + 1, nome, np.zeros_like(F.rgb), d.copy()))
            out[-1].rgb[d] = rgb[d]
        src = f"{key[0]}"
        if src not in out[-1].fonti:
            out[-1].fonti.append(src)
    return F, out


# ---------------------------------------------------------------------------
# foglio
# ---------------------------------------------------------------------------
INK, SOFT, RED = (60, 50, 44), (130, 110, 96), (150, 40, 30)
BGC = np.array(B.px.hx(B.BG), np.uint8)
CELL_W, CELL_H = 104, 96


def _tile(p: Pezzo):
    ys, xs = np.nonzero(p.mask)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = np.where(p.mask[y0:y1, x0:x1, None], p.rgb[y0:y1, x0:x1], BGC)
    return crop


def sheet(path="output/alex/01_inventario_strati.png"):
    panels = []
    for view, title in VIEWS:
        F, ps = pezzi(view)
        cols = 6
        rows = (len(ps) + cols - 1) // cols
        W = 200 + cols * CELL_W + 8
        H = max(270, 20 + rows * CELL_H) + 6
        canvas = np.empty((H, W, 3), np.uint8)
        canvas[:] = BGC
        canvas[16:16 + 260, 0:200] = F.rgb
        D.text(canvas, 6, 4, f"{title}: {len(ps)} STRATI", INK, outline=None, shadow=False)
        for i, p in enumerate(ps):
            cx = 204 + (i % cols) * CELL_W
            cy = 18 + (i // cols) * CELL_H
            t = _tile(p)
            h, w = t.shape[:2]
            ox, oy = cx + (CELL_W - w) // 2, cy + 12 + (CELL_H - 22 - h) // 2
            canvas[oy:oy + h, ox:ox + w] = t
            D.text(canvas, cx + 2, cy, f"{p.n}", RED, outline=None, shadow=False)
            D.text(canvas, cx + CELL_W // 2 + 4, cy + CELL_H - 10, SHORT.get(p.nome, p.nome.split(':')[0])[:16].upper(), SOFT, outline=None,
                   shadow=False, align="center")
        panels.append(canvas)
    W = max(p.shape[1] for p in panels)
    panels = [np.pad(p, ((0, 0), (0, W - p.shape[1]), (0, 0)), constant_values=0) for p in panels]
    for p in panels:
        p[:, p.shape[1] - (W - p.shape[1]):] = BGC if W != p.shape[1] else p[:, p.shape[1]:]
    sheet_ = np.concatenate(panels, axis=0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(sheet_).resize((sheet_.shape[1] * 3, sheet_.shape[0] * 3), Image.NEAREST).save(path)
    print(" ", path)


def tabella():
    for view, title in VIEWS:
        _, ps = pezzi(view)
        print(f"\n{title}")
        for p in ps:
            print(f"  {p.n:2d}  {p.nome:32s} {int(p.mask.sum()):5d} px   {', '.join(p.fonti)}")


if __name__ == "__main__":
    tabella()
    sheet()
