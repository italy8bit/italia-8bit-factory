"""SCHELETRO 2D del Lupo base v1 (fase 1 dell'animazione).

Le articolazioni NON sono stimate: sono i punti che il disegno approvato usa davvero
(characters/base/lupo_base_v1.py: spalla SH, braccio UA, avambraccio FA, tubi delle gambe, centro della testa,
collo/foulard, perno delle orecchie, curva della coda). Così quando le parti verranno disegnate dalle ossa,
la posa di riposo darà esattamente il lupo approvato.

Convenzioni
- Unità k = 1, origine = centro dei piedi sul suolo, y verso il BASSO (come sullo schermo). Punto mondo = (x + u*k, g + v*k).
- Angoli in gradi sullo schermo: positivo = senso orario.
- Viste: "front" (davanti), "side" (profilo, muso a destra). "back" = davanti specchiato (stesse ossa).
- Lati ANATOMICI (come servirà al 3D): "_l" = sinistra del lupo, "_r" = destra del lupo.
  Davanti la sinistra del lupo sta a destra dello schermo; da dietro a sinistra; di profilo (muso a destra)
  si vede il lato destro ("_r" vicino, "_l" lontano). La stessa posa (dati) vale in tutte le viste.
  I limiti sono scritti per "_l" nella vista davanti e specchiati in automatico per "_r".
- Limiti = quanto può ruotare ogni osso rispetto alla posa di riposo (min, max), nel piano dell'immagine.

API
- bones(view) -> lista di Bone (genitori prima dei figli)
- solve(view, pose={nome: gradi}) -> {nome_giunto: (u, v)} posizioni con la posa applicata (cinematica diretta)
- clamp(view, pose) -> posa con gli angoli dentro i limiti
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from characters.base import lupo_base_v1 as B


@dataclass
class Bone:
    name: str
    parent: str | None
    a: str            # giunto di partenza (perno)
    b: str            # giunto finale
    lim: tuple        # (min, max) gradi
    group: str        # centro | testa | braccio | gamba | coda


def _bez(pts, t):
    p = [np.array(q, float) for q in pts]
    return tuple((1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3])


# ---------------------------------------------------------------------------
# GIUNTI DI RIPOSO, ricavati dal disegno approvato
# ---------------------------------------------------------------------------
def _ear_tip(s, side_view=False):
    k = B.HS
    hx, hy = 0.0, B.HEAD_Y
    if side_view:
        bx, by = hx + 1 - 5 * k, hy - 14 * k
        tip = B.rotp([(4, -27)], -6, bx, by, k, 1)[0]
        return (bx, by), tip
    ang = B.EXPR["sicuro"]["ears"]
    bx, by = hx + s * 14.5 * k, hy - 13 * k
    tip = B.rotp([(4, -27)], s * ang, bx, by, k, s)[0]
    return (bx, by), tip


def rest_joints(view="front"):
    J = {}
    if view in ("front", "back"):
        J["root"] = (0.0, 0.0)
        J["pelvis"] = (0.0, -36.0)          # inizio dei tubi delle gambe
        J["chest"] = (0.0, -62.0)           # centro del busto (ovale alto)
        J["neck"] = (0.0, B.NECK_Y + 2.0)   # fascia del foulard
        J["head"] = (0.0, float(B.HEAD_Y))  # centro del cranio
        J["crown"] = (0.0, B.HEAD_Y - 21 * B.HS)
        for s, sd in ((1, "l"), (-1, "r")):
            S, E, W, hang = B.arm_chain(0, 0, 1, s, *B.TPOSE["arms"][0][:2])
            J[f"shoulder_{sd}"], J[f"elbow_{sd}"], J[f"wrist_{sd}"] = S, E, W
            a = math.radians(hang)
            A = np.array([math.cos(a), math.sin(a)])
            J[f"paw_{sd}"] = tuple(np.array(W) + A * 20.0)          # punta delle dita della zampetta
            J[f"hip_{sd}"] = (s * 10.0, -36.0)
            J[f"knee_{sd}"] = (s * 12.0, -21.0)
            J[f"ankle_{sd}"] = (s * 12.0, -9.0)
            J[f"toe_{sd}"] = (s * 13.5, -1.0)
            J[f"ear_{sd}"], J[f"eartip_{sd}"] = _ear_tip(s)
        tp = B.TPOSE["tail"]
        for i, t in enumerate((0, 0.25, 0.5, 0.75, 1.0)):
            J[f"tail{i}"] = _bez(tp, t)
        if view == "back":   # da dietro: specchio orizzontale (la sinistra del lupo va a sinistra dello schermo)
            J = {n: (-u, v) for n, (u, v) in J.items()}
        return J
    # profilo (muso a destra): braccio vicino di scorcio (punta verso chi guarda), gamba lontana dietro
    J["root"] = (0.0, 0.0)
    J["pelvis"] = (-1.0, -36.0)
    J["chest"] = (1.0, -62.0)
    J["neck"] = (1.0, B.NECK_Y + 2.0)
    J["head"] = (1.0, float(B.HEAD_Y))
    J["snout"] = (1 + 34 * B.HS, B.HEAD_Y + 1.5 * B.HS)
    J["shoulder_r"] = (2.0, -73.0)
    J["paw_r"] = (2.0, -73.0)                       # di scorcio: lunghezza zero in questa vista
    for sd, (hx, kx, ax, tx) in (("r", (-2, 1, 0, 22)), ("l", (3, 5, 4, 24))):
        J[f"hip_{sd}"] = (float(hx), -34.0)
        J[f"knee_{sd}"] = (float(kx), -20.0)
        J[f"ankle_{sd}"] = (float(ax), -9.0)
        J[f"toe_{sd}"] = (float(tx), -3.0)
    J["ear_r"], J["eartip_r"] = _ear_tip(1, side_view=True)
    tp = [(-10, -38), (-42, -26), (-56, -58), (-32, -80)]
    for i, t in enumerate((0, 0.25, 0.5, 0.75, 1.0)):
        J[f"tail{i}"] = _bez(tp, t)
    return J


# ---------------------------------------------------------------------------
# OSSA (gerarchia + limiti). Limiti per il lato destro dello schermo; il sinistro è speculare.
# ---------------------------------------------------------------------------
_FRONT = [
    # nome,        genitore,      da,         a,          limiti,       gruppo
    ("root",       None,          "root",     "pelvis",   (0, 0),       "centro"),
    ("spine",      "root",        "pelvis",   "chest",    (-15, 15),    "centro"),
    ("chest",      "spine",       "chest",    "neck",     (-12, 12),    "centro"),
    ("neck",       "chest",       "neck",     "head",     (-20, 20),    "testa"),
    ("head",       "neck",        "head",     "crown",    (-25, 25),    "testa"),
    ("ear_{s}",    "head",        "ear_{s}",  "eartip_{s}", (-20, 70),  "testa"),
    ("clav_{s}",   "chest",       "chest",    "shoulder_{s}", (-15, 15), "braccio"),
    ("arm_{s}",    "clav_{s}",    "shoulder_{s}", "elbow_{s}", (-120, 85), "braccio"),
    ("forearm_{s}", "arm_{s}",    "elbow_{s}", "wrist_{s}", (-150, 0),  "braccio"),
    ("paw_{s}",    "forearm_{s}", "wrist_{s}", "paw_{s}",  (-60, 60),    "braccio"),
    ("hipb_{s}",   "root",        "pelvis",   "hip_{s}",  (0, 0),       "gamba"),
    ("thigh_{s}",  "hipb_{s}",    "hip_{s}",  "knee_{s}", (-45, 10),    "gamba"),
    ("shin_{s}",   "thigh_{s}",   "knee_{s}", "ankle_{s}", (-10, 10),   "gamba"),
    ("foot_{s}",   "shin_{s}",    "ankle_{s}", "toe_{s}",  (-25, 25),   "gamba"),
]
_SIDE = [
    ("root",       None,          "root",     "pelvis",   (0, 0),       "centro"),
    ("spine",      "root",        "pelvis",   "chest",    (-20, 25),    "centro"),
    ("chest",      "spine",       "chest",    "neck",     (-15, 20),    "centro"),
    ("neck",       "chest",       "neck",     "head",     (-30, 30),    "testa"),
    ("head",       "neck",        "head",     "snout",    (-30, 30),    "testa"),
    ("ear_r",      "head",        "ear_r",    "eartip_r", (-60, 30),    "testa"),
    ("clav_r",     "chest",       "chest",    "shoulder_r", (-10, 10),  "braccio"),
    ("arm_r",      "clav_r",      "shoulder_r", "paw_r",  (-180, 180),  "braccio"),
    ("hipb_{s}",   "root",        "pelvis",   "hip_{s}",  (0, 0),       "gamba"),
    ("thigh_{s}",  "hipb_{s}",    "hip_{s}",  "knee_{s}", (-100, 40),   "gamba"),
    ("shin_{s}",   "thigh_{s}",   "knee_{s}", "ankle_{s}", (0, 140),    "gamba"),
    ("foot_{s}",   "shin_{s}",    "ankle_{s}", "toe_{s}",  (-40, 30),   "gamba"),
]
_TAIL = [("tail1", "root", "tail0", "tail1"), ("tail2", "tail1", "tail1", "tail2"),
         ("tail3", "tail2", "tail2", "tail3"), ("tail4", "tail3", "tail3", "tail4")]


def bones(view="front"):
    tab = _SIDE if view == "side" else _FRONT
    out = []
    for name, par, a, b, lim, grp in tab:
        if "{s}" not in name:
            out.append(Bone(name, par, a, b, lim, grp))
            continue
        for sd in ("l", "r"):
            f = lambda z: z.format(s=sd) if z else z
            lo, hi = lim
            if sd == "r" and view != "side":          # specchio: il lato destro ruota al contrario
                lo, hi = -hi, -lo
            out.append(Bone(f(name), f(par), f(a), f(b), (lo, hi), grp))
    for name, par, a, b in _TAIL:
        out.append(Bone(name, par, a, b, (-35, 35), "coda"))
    if view == "back":   # da dietro tutto è specchiato: anche i versi di rotazione sullo schermo
        out = [Bone(o.name, o.parent, o.a, o.b, (-o.lim[1], -o.lim[0]), o.group) for o in out]
    return out


# ---------------------------------------------------------------------------
# CINEMATICA DIRETTA
# ---------------------------------------------------------------------------
def _rot_about(p, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    T = np.array([[1, 0, p[0]], [0, 1, p[1]], [0, 0, 1.0]])
    Ti = np.array([[1, 0, -p[0]], [0, 1, -p[1]], [0, 0, 1.0]])
    return T @ R @ Ti


def clamp(view, pose):
    lim = {b.name: b.lim for b in bones("front" if view == "back" else view)}
    out = {}
    for n, v in pose.items():
        if n in ("x", "y"):
            out[n] = v
        elif n in lim:
            lo, hi = lim[n]
            out[n] = min(max(v, lo), hi)
    return out


def solve(view="front", pose=None, J0=None):
    """Posizioni dei giunti con la posa applicata. pose: {osso: gradi, "x": spostamento, "y": spostamento}."""
    pose = pose or {}
    if view == "back":   # stessa posa della vista davanti, poi specchio
        Jf = solve("front", dict(pose, x=-pose.get("x", 0.0)))
        return {n: (-u, v) for n, (u, v) in Jf.items()}
    J0 = J0 or rest_joints(view)
    M = {}
    J = {}
    base = np.array([[1, 0, pose.get("x", 0.0)], [0, 1, pose.get("y", 0.0)], [0, 0, 1.0]])
    for b in bones(view):
        Mp = M[b.parent] if b.parent else base
        M[b.name] = Mp @ _rot_about(J0[b.a], pose.get(b.name, 0.0))
        for jn in (b.a, b.b):
            if jn not in J or jn == b.b:
                v = M[b.name] @ np.array([J0[jn][0], J0[jn][1], 1.0])
                J[jn] = (float(v[0]), float(v[1]))
    return J


def world(J, x, g, k):
    return {n: (x + u * k, g + v * k) for n, (u, v) in J.items()}
