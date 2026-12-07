"""GAMBE E PIEDI del Lupo V2 nelle tre viste base: davanti (0), 3/4 (45), profilo (90). Fase "parte per parte".

Problema del disegno base: le gambe sono "incollate" al corpo (un solo pezzo con il busto), sempre dritte, con il
piede sempre uguale. Non si possono piegare, alzare, mettere sulle punte o far sedere il lupo.

Qui ogni gamba è una catena come il braccio: ANCA (perno fisso sul corpo) -> GINOCCHIO -> CAVIGLIA -> PIEDE.
- La posa si scrive come spostamenti dalla posa in piedi, in unità del disegno: Leg(knee=(avanti/fuori, su),
  ankle=(avanti/fuori, su)). Davanti "avanti/fuori" vale verso l'esterno (si specchia da solo); di 3/4 e di profilo
  vale verso destra (dove guarda il muso). knee=None: il ginocchio si trova da solo (cinematica inversa).
- Il corpo può scendere o salire (drop, unità del disegno: + = giù): gambe piegate, salto, seduto.
  Anche e busto seguono il corpo, ginocchi e caviglie restano riferiti al suolo.
- Piedi: più disegni con lo stesso perno (caviglia): "piatto", "punta" (sulle punte, tallone su), "pianta" (la pianta
  guarda chi guarda: cuscinetti crema, solo quando ha senso, per esempio seduto con le gambe in avanti).
  Di profilo il piede ruota sulla caviglia (fa, + = punta in giù).
- Le gambe dritte restano unite al corpo (come il disegno base); quelle con over=True (ginocchio su, seduto) sono
  un pezzo a parte disegnato davanti alla pancia, senza linea all'anca.
- Leg() = posa in piedi: davanti e di 3/4 il lupo è IDENTICO al disegno base (test); di profilo None lascia la
  gamba del profilo approvato.

Il file base (characters/base/lupo_base_v2.py) NON si modifica.
Uso: python3 -m characters.lupo_gambe
  -> output/lupo_gambe/01_piedi.png (i piedi in grande), 02_gambe_tre_viste.png (pose nelle tre viste)
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from characters import lupo_mani as M
from characters.base import lupo_base_v2 as B


@dataclass
class Leg:
    """Gamba. knee/ankle = spostamento (avanti o in fuori, in su) dalla posa in piedi; knee=None = calcolato.
    foot = disegno del piede; fa = rotazione del piede di profilo (+ punta giù); over = davanti alla pancia."""
    knee: tuple | None = (0.0, 0.0)
    ankle: tuple = (0.0, 0.0)
    foot: str = "piatto"
    fa: float = 0.0
    over: bool = False


STAND = Leg()
FOOTS = ("piatto", "punta", "pianta")


def _ik(H, A, l1, l2, dirx):
    """Ginocchio tra anca H e caviglia A (lunghezze l1, l2), dalla parte dirx (+1 destra, -1 sinistra)."""
    dx, dy = A[0] - H[0], A[1] - H[1]
    d = min(math.hypot(dx, dy), (l1 + l2) * 0.999)
    base = math.atan2(dy, dx)
    a = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    k1 = (H[0] + l1 * math.cos(base - a), H[1] + l1 * math.sin(base - a))
    k2 = (H[0] + l1 * math.cos(base + a), H[1] + l1 * math.sin(base + a))
    return k1 if (k1[0] - k2[0]) * dirx > 0 else k2


def _pads(F, cx, cy, k, sx=1.0):
    """Cuscinetti della pianta (pianta che guarda chi guarda): uno grande in basso, tre fagioli in alto."""
    m = B.oval(F, cx, cy + 3.2 * k, 4.6 * k * sx, 3.6 * k)
    for dx, dy in ((-4.4, -3.4), (0.0, -5.0), (4.4, -3.4)):
        m |= B.oval(F, cx + dx * k * sx, cy + dy * k, 2.1 * k * sx, 2.0 * k)
    return m


def foot_shape(F, A, k, s, kind, view, fw=1.0):
    """Piede attaccato alla caviglia A. Restituisce (sagoma, cuscinetti, unghie) per la vista davanti o di 3/4.
    s = lato (+1 destra schermo, -1 sinistra), fw = larghezza (gamba lontana di 3/4 un po' più stretta)."""
    ax, ay = A
    z = np.zeros(F.X.shape, bool)
    claws = []
    pads = z
    # davanti il piede sta un poco in fuori (s), di 3/4 punta verso destra (dove guarda il muso)
    fx = s * 1 if view == "front" else 4
    cx = (lambda d: ax + s * 1 * k + d * k) if view == "front" else (lambda d: ax + (6 + d) * k)
    ds = (-4, 0, 4) if view == "front" else (-3, 1, 5)
    rx = 11 if view == "front" else 12 * fw
    if kind == "piatto":
        m = B.oval(F, ax + fx * k, ay + 4 * k, rx * k, 5.8 * k)
        claws = [[(cx(d), ay + 4.5 * k), (cx(d), ay + 7.8 * k)] for d in ds]
    elif kind == "punta":
        # sulle punte: tallone su, si vede il piede più corto e più alto, unghie in basso
        m = B.oval(F, ax + fx * 0.8 * k, ay + 5.6 * k, (rx - 2.2) * k, 6.6 * k)
        claws = [[(cx(d * 0.8), ay + 8.6 * k), (cx(d * 0.8), ay + 11.6 * k)] for d in ds]
    elif kind == "pianta":
        # la pianta guarda chi guarda: piede tondo in piedi sul tallone, cuscinetti crema
        sx = 1.0 if view == "front" else 0.78
        px_ = ax + (s * 1.5 if view == "front" else 3.0) * k
        m = B.oval(F, px_, ay + 2.5 * k, 9.4 * k * sx * fw, 10.4 * k)
        pads = _pads(F, px_, ay + 2.5 * k, k, sx * fw) & m
    else:
        raise ValueError(kind)
    return m, pads, claws


def _tail_pts(pts, g, gb, k, drop):
    """Coda: la radice segue il corpo; se il corpo scende (piegato, seduto) il resto non va sotto il suolo."""
    yb = gb if drop <= 0 else g
    return [(px, (gb if i == 0 else yb) + v * k) for i, (px, v) in enumerate(pts)]


def _claws(F, claws, k):
    for ln in claws:
        B.line(F, ln, max(1, 0.9 * k))


# ---------------------------------------------------------------------------
# vista davanti: stesso disegno di B.body_front, con le gambe nuove
# ---------------------------------------------------------------------------
F_HIP, F_KNEE, F_ANKLE = (10, 36), (12, 21), (12, 9)          # (fuori, su): anca dal corpo, il resto dal suolo
F_L1, F_L2 = math.hypot(2, 15), 12.0


def _front_leg(x, g, gb, k, s, leg):
    H = (x + s * F_HIP[0] * k, gb - F_HIP[1] * k)
    A = (x + s * (F_ANKLE[0] + leg.ankle[0]) * k, g - (F_ANKLE[1] + leg.ankle[1]) * k)
    if leg.knee is None:
        Kn = _ik(H, A, F_L1 * k, F_L2 * k, s)
    else:
        Kn = (x + s * (F_KNEE[0] + leg.knee[0]) * k, g - (F_KNEE[1] + leg.knee[1]) * k)
    return H, Kn, A


def body_front(F, x, g, k, arms, legs=(STAND, STAND), expr="sicuro", drop=0.0):
    """Lupo davanti con braccia nuove (M.Arm o tuple vecchie) e gambe nuove. legs = (sinistra schermo, destra).
    drop = quanto scende il corpo (unità del disegno, + = giù)."""
    gb = g + drop * k
    e = B.EXPR[expr] if isinstance(expr, str) else expr
    p = B.TPOSE
    front = tuple(s for s, a in zip((-1, 1), arms) if isinstance(a, M.Arm) and a.front)
    with M.new_arms():
        B.tail(F, _tail_pts([(x + u * k, v) for u, v in p["tail"]], g, gb, k, drop), k)
        m = B.oval(F, x, gb - 62 * k, 19 * k, 20 * k) | B.oval(F, x, gb - 46 * k, 23 * k, 17.5 * k)
        m |= B.oval(F, x, gb - 75 * k, 20 * k, 8.5 * k)
        feet = np.zeros_like(m)
        pads = np.zeros_like(m)
        claws, over = [], []
        for s, leg in zip((-1, 1), legs):
            H, Kn, A = _front_leg(x, g, gb, k, s, leg)
            tb = B.tube(F, [H, Kn, A], [10.5 * k, 9 * k, 7.6 * k])[0]
            fm, fp, cl = foot_shape(F, A, k, s, leg.foot, "front")
            if leg.foot != "pianta":
                fm = fm & (F.Y < g)
            if leg.over:
                over.append((H, tb, fm, fp, cl))
                continue
            m |= tb
            feet |= fm
            pads |= fp
            claws += cl
        m |= feet
        m = (B._blur(B._blur(m.astype(np.float32), 3 * k), 3 * k) > 0.44) & (F.Y < g)
        if not over:
            m &= ~B.poly(F, [(x - 5 * k, g + 1), (x - 1 * k, gb - 27 * k), (x + 1 * k, gb - 27 * k), (x + 5 * k, g + 1)])
        belly = B.oval(F, x, gb - 48 * k, 16 * k, 20 * k) | B.oval(F, x, gb - 70 * k, 12 * k, 7 * k)
        mats = [(None, "fur"), (belly & m, "cream")]
        if pads.any():
            mats.append((pads & m, "cream", -0.28))
        B.layer(F, m, mats, blur=8 * k)
        _claws(F, claws, k)
        for H, tb, fm, fp, cl in over:            # gambe davanti alla pancia: pezzo a parte, niente linea all'anca
            mats = [(None, "fur")] + ([(fp, "cream", -0.28)] if fp.any() else [])
            B.layer(F, (tb & (F.Y < g)) | fm, mats, blur=6 * k, joins=[(H[0], H[1], 9 * k)])
            _claws(F, cl, k)
        for s, spec in zip((-1, 1), arms):
            if s not in front:
                B.draw_arm(F, x, gb, k, s, spec)
        B.head(F, x, gb + B.HEAD_Y * k, k * B.HS, e)
        B.bandana_front(F, x, gb + (B.NECK_Y + 2) * k, k)
        for s, spec in zip((-1, 1), arms):
            if s in front:
                B.draw_arm(F, x, gb, k, s, spec)


# ---------------------------------------------------------------------------
# vista di 3/4: stesso disegno di lupo_34.body_34, con le gambe nuove (muso a destra)
# ---------------------------------------------------------------------------
T_LEGS = ((-8, 1.0), (9.5, 0.9))           # (x della gamba, larghezza): vicina a sinistra, lontana a destra
T_L1, T_L2 = math.hypot(1, 15), 12.0


def _t_leg(x, g, gb, k, lx, fw, leg):
    H = (x + (lx + 1) * k, gb - 36 * k)
    A = (x + (lx + leg.ankle[0]) * k, g - (9 + leg.ankle[1]) * k)
    if leg.knee is None:
        Kn = _ik(H, A, T_L1 * k, T_L2 * k, 1)
    else:
        Kn = (x + (lx + leg.knee[0]) * k, g - (21 + leg.knee[1]) * k)
    return H, Kn, A


def body_34(F, x, g, k, arms, legs=(STAND, STAND), expr="sicuro", talk=0, drop=0.0):
    """Lupo di 3/4 (muso a destra) con braccia nuove e gambe nuove. arms/legs = (vicino, lontano)."""
    from characters import lupo_34 as L34
    gb = g + drop * k
    e = B.EXPR[expr] if isinstance(expr, str) else expr
    with M.new_arms(turn=45.0):
        B.tail(F, _tail_pts([(x - 6 * k, -37), (x - 38 * k, -24), (x - 54 * k, -58), (x - 30 * k, -80)], g, gb, k, drop), k)
        B.draw_arm(F, x - 2 * k, gb, k, 1, arms[1], dim=-0.16)      # braccio lontano, dietro al corpo
        m = B.oval(F, x + 1 * k, gb - 62 * k, 17.5 * k, 20 * k) | B.oval(F, x + 2 * k, gb - 46 * k, 21 * k, 17 * k)
        m |= B.oval(F, x, gb - 75 * k, 17 * k, 8.5 * k)
        pads = np.zeros_like(m)
        claws, over, far = [], [], None
        for (lx, fw), leg, s in zip(T_LEGS, legs, (-1, 1)):
            H, Kn, A = _t_leg(x, g, gb, k, lx, fw, leg)
            tb = B.tube(F, [H, Kn, A], [10.5 * k * fw, 9 * k * fw, 7.6 * k * fw])[0]
            fm, fp, cl = foot_shape(F, A, k, s, leg.foot, "34", fw)
            if leg.foot != "pianta":
                fm = fm & (F.Y < g)
            if leg.over:
                over.append((H, tb, fm, fp, cl, fw))
                continue
            if s > 0:                       # gamba lontana: pezzo a parte dietro la vicina, più scura
                far = (tb | fm, fp, cl)
                continue
            m |= tb | fm
            pads |= fp
            claws += cl
        if far is not None:
            fmask = (B._blur(B._blur(far[0].astype(np.float32), 3 * k), 3 * k) > 0.44) & (F.Y < g)
            fmats = [(None, "fur")] + ([(far[1] & fmask, "cream", -0.28)] if far[1].any() else [])
            B.layer(F, fmask, fmats, blur=6 * k, bias=-0.14)
            _claws(F, far[2], k)
        m = (B._blur(B._blur(m.astype(np.float32), 3 * k), 3 * k) > 0.44) & (F.Y < g)
        cream = (B.oval(F, x + 7 * k, gb - 48 * k, 13 * k, 20 * k) | B.oval(F, x + 6 * k, gb - 70 * k, 10 * k, 7 * k)) & m
        mats = [(None, "fur"), (cream, "cream")]
        if pads.any():
            mats.append((pads & m, "cream", -0.28))
        B.layer(F, m, mats, blur=8 * k)
        _claws(F, claws, k)
        for H, tb, fm, fp, cl, fw in over:
            mats = [(None, "fur")] + ([(fp, "cream", -0.28)] if fp.any() else [])
            B.layer(F, (tb & (F.Y < g)) | fm, mats, blur=6 * k, joins=[(H[0], H[1], 9 * k * fw)])
            _claws(F, cl, k)
        L34.head_34(F, x + 1 * k, gb + B.HEAD_Y * k, k * B.HS, e, talk)
        y = gb + (B.NECK_Y + 2) * k
        band = B.poly(F, [(x - 14 * k, y - 4 * k), (x + 4 * k, y - 1.5 * k), (x + 17 * k, y - 4 * k), (x + 16 * k, y + 2.5 * k),
                          (x + 4 * k, y + 5 * k), (x - 13 * k, y + 2.5 * k)])
        band |= B.poly(F, np.vstack([B.bez([(x - 11 * k, y), (x - 2 * k, y + 10 * k), (x + 6 * k, y + 19 * k)], 8),
                                     B.bez([(x + 6 * k, y + 19 * k), (x + 12 * k, y + 10 * k), (x + 16 * k, y)], 8)]))
        B.layer(F, band, [(None, "red")], blur=4 * k, fur=False)
        B.line(F, [(x - 4 * k, y + 4.5 * k), (x + 6 * k, y + 13 * k)], max(1, 0.8 * k), F.P["red"][1])
        B.draw_arm(F, x + 4 * k, gb, k, -1, arms[0])                  # braccio vicino, davanti


# ---------------------------------------------------------------------------
# vista di profilo: il profilo approvato (lupo_walk, fermo) con le gambe nuove al posto di Lw.leg
# ---------------------------------------------------------------------------
S_L1, S_L2 = 14.3, 11.1


def _side_leg(F, hip, k, G, near, leg):
    """Gamba di profilo disegnata come in lupo_walk.leg, ma con ginocchio, caviglia e piede dalla posa."""
    A = (hip[0] + leg.ankle[0] * k, G - (9 + leg.ankle[1]) * k)
    if leg.knee is None:
        Kn = _ik(hip, A, S_L1 * k, S_L2 * k, 1)
    else:
        Kn = (hip[0] + leg.knee[0] * k, G - (21 + leg.knee[1]) * k)
    r = (12, 10, 9) if near else (10.5, 9, 8.5)
    m = B.tube(F, [hip, Kn, A], [r[0] * k, r[1] * k, r[2] * k])[0] & (F.Y < G)     # seduto: l'anca tocca il suolo
    off, rx, ry = (8, 14, 6.6) if near else (7, 13, 6.4)
    c, s = math.cos(math.radians(leg.fa)), math.sin(math.radians(leg.fa))
    fcx, fcy = A[0] + off * k * c - 3.4 * k * s, A[1] + off * k * s + 3.4 * k * c
    raw = B.oval(F, fcx, fcy, rx * k, ry * k, ang=leg.fa)
    foot = raw & (F.Y < G)
    toe = None
    if leg.fa > 8 and (raw & (F.Y >= G - 1)).any():
        # sulle punte: tallone su, le dita restano piatte sul suolo (si piega l'avampiede)
        tx = A[0] + (off + rx * 0.62) * k * c - 3.4 * k * s
        toe = tx
        foot |= B.oval(F, tx, G - 3.4 * k, 7.2 * k, 3.8 * k) & (F.Y < G)
    B.layer(F, m | foot, [(None, "fur")], blur=6 * k, bias=0 if near else -0.4,
            joins=[(hip[0], hip[1], 9 * k)] if near else ())
    if near and toe is not None:
        for d in (0.5, 3.2, 5.9):
            B.line(F, [(toe + d * k, G - 4.2 * k), (toe + d * k, G - 1.2 * k)], max(1, 0.9 * k))
    elif near:
        for d in (13, 17, 20.5):
            dd = d - 8
            px, py = A[0] + (8 + dd) * k * c - 1 * k * s, A[1] + (8 + dd) * k * s + 4 * k * c
            q = (px - 3.2 * k * s, py + 3.2 * k * c)
            if max(py, q[1]) > G - 0.5:            # la punta schiacciata sul suolo: unghie solo sopra
                continue
            B.line(F, [(px, py), q], max(1, 0.9 * k))
    return A


def body_side(F, x, g, k, arms, legs=(None, None), expr="sicuro", drop=0.0):
    """Lupo di profilo (muso a destra) con braccia nuove e gambe nuove. arms/legs = (vicino, lontano);
    una gamba None resta quella del profilo approvato."""
    from characters import lupo_walk as Lw
    d_px = int(round(drop * k))                  # il busto si sposta a pixel interi (come il respiro)
    old_leg = Lw.leg

    def leg_new(F_, hip, ph, near, amp=1.0):
        leg = legs[0] if near else legs[1]
        if leg is None:
            return old_leg(F_, hip, ph, near, amp)
        return _side_leg(F_, (hip[0], hip[1] + d_px), k, Lw.G, near, leg)
    old_tail = B.tail

    def tail_new(F_, pts, k_, *a, **kw):           # come davanti: seduto, la coda resta sopra il suolo
        if d_px > 0:
            pts = [pts[0]] + [(px, py - d_px) for px, py in pts[1:]]
        return old_tail(F_, pts, k_, *a, **kw)
    Lw.leg, B.tail = leg_new, tail_new
    try:
        M.draw_side(F, x, g, k, arms, expr=expr, breath=-d_px)
    finally:
        Lw.leg, B.tail = old_leg, old_tail


# ---------------------------------------------------------------------------
# pose delle gambe nelle tre viste: nome -> (davanti, 3/4, profilo); ognuna = (gambe, drop, braccia)
# braccia: nome di una posa di M.VIEW_POSES oppure tupla di M.Arm per vista
# ---------------------------------------------------------------------------
L = Leg
SIT_ARMS = ((M.Arm(48, 28, "riposo", wrist=6, f2=0.9), M.Arm(48, 28, "riposo", wrist=6, f2=0.9)),   # davanti
            (M.Arm(62, -48, "riposo", wrist=8), M.Arm(66, -40, "riposo", wrist=8)),            # 3/4
            (M.Arm(40, -40, "riposo", roll=-30), M.Arm(46, -36, "riposo", roll=-124)))         # profilo
LEG_POSES = {
    "in piedi": (((STAND, STAND), 0, "riposo"),
                 ((STAND, STAND), 0, "riposo"),
                 ((None, None), 0, "riposo")),
    "gambe larghe": (((L((5, 0), (9, 0)), L((5, 0), (9, 0))), 2, "pugni"),
                     ((L((-5, 0), (-8, 0)), L((5, 0), (8, 0))), 2, "pugni"),
                     ((L(None, (6, 0)), L(None, (-6, 0))), 1, "pugni")),
    "passo": (((STAND, L((0, 3), (-1, 7), "punta")), 0, "riposo"),
              ((L(None, (7, 0)), L(None, (-6, 4), "punta")), 1, "riposo"),
              ((L(None, (10, 0)), L(None, (-10, 3), fa=28)), 2, "riposo")),
    "punte": (((L((0, 4), (0, 4), "punta"), L((0, 4), (0, 4), "punta")), -4, "riposo"),
              ((L((0, 4), (0, 4), "punta"), L((0, 4), (0, 4), "punta")), -4, "riposo"),
              ((L(None, (1, 4), fa=34), L(None, (1, 4), fa=34)), -4, "riposo")),
    "piegato": (((L((4, 2), (1, 0)), L((4, 2), (1, 0))), 9, "pugni"),
                ((L(None, (1, 0)), L(None, (2, 0))), 9, "pugni"),
                ((L(None, (2, 0)), L(None, (1, 0))), 9, "pugni")),
    "ginocchio su": (((STAND, L((1, 13), (1, 9), over=True)), 0, "riposo"),
                     ((L((7, 11), (5, 5), over=True), STAND), 0, "riposo"),
                     ((L((13, 14), (8, 6), fa=18), None), 0, "riposo")),
    "salto": (((L((2, 18), (1, 15), "punta"), L((2, 18), (1, 15), "punta")), -16, "ta-da"),
              ((L((4, 18), (1, 14), "punta"), L((5, 18), (2, 14), "punta")), -16, "ta-da"),
              ((L((9, 19), (-1, 14), fa=40), L((5, 17), (-5, 12), fa=40)), -16, "ta-da")),
    "seduto": (((L((3, 10), (4, 5), "pianta", over=True), L((3, 10), (4, 5), "pianta", over=True)), 24, 0),
               ((L((8, 10), (13, 6), "pianta", over=True), L((10, 9), (17, 5), "pianta")), 24, 1),
               ((L((13, 13), (24, 4), fa=-80), L((11, 13), (21, 4), fa=-80)), 24, 2)),
}


def _arms(view, arms):
    if isinstance(arms, int):
        return SIT_ARMS[arms]
    name = M.VIEW_POSES[arms][view]
    return (M.POSES, M.POSES_34, M.POSES_SIDE)[view][name]


def draw_pose(F, x, g, k, name, view):
    """Disegna la posa di gambe `name` nella vista 0 (davanti), 1 (3/4) o 2 (profilo)."""
    legs, drop, arms = LEG_POSES[name][view]
    arms = _arms(view, arms)
    if view == 0:
        body_front(F, x, g, k, arms, legs, drop=drop)
    elif view == 1:
        body_34(F, x, g, k, arms, legs, drop=drop)
    else:
        body_side(F, x, g, k, arms, legs, drop=drop)


# ---------------------------------------------------------------------------
# fogli
# ---------------------------------------------------------------------------
INK, SOFT, RED = M.INK, M.SOFT, M.RED


def foot_sprite(view, kind, k, P, fa=0.0):
    """Un piede da solo con un pezzo di stinco: (rgb, alpha, caviglia)."""
    n = int(60 * k)
    F = B.Fig(n, n, P)
    A = (n / 2, n / 2)
    top = (A[0], A[1] - 9 * k)
    if view == "side" and fa < -30:               # seduto: gamba distesa in avanti, punta del piede in su
        _side_leg(F, (A[0] - 14 * k, A[1]), k, A[1] + 9 * k, True, Leg((7, -12), (14, 0), fa=fa))
        return F.rgb, F.alpha, A
    if view == "side":
        up = 4 if fa > 8 else 0                    # sulle punte la caviglia sale: si vede il tallone alzato
        _side_leg(F, (A[0], A[1] - 14 * k), k, A[1] + (9 + up) * k, True, Leg((0, -5 + up), (0, up), fa=fa))
        return F.rgb, F.alpha, A
    s = 1
    tb = B.tube(F, [top, A], [8.2 * k, 7.6 * k])[0]
    fm, fp, cl = foot_shape(F, A, k, s, kind, view)
    mats = [(None, "fur")] + ([(fp, "cream", -0.28)] if fp.any() else [])
    B.layer(F, tb | fm, mats, blur=6 * k)
    _claws(F, cl, k)
    return F.rgb, F.alpha, A


def sheet_feet(path="output/lupo_gambe/01_piedi.png"):
    """I piedi in grande (croce rossa = caviglia) e accanto a grandezza vera."""
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    items = [("front", "piatto", 0, "DAVANTI", "piatto"), ("front", "punta", 0, "DAVANTI", "sulle punte"),
             ("front", "pianta", 0, "DAVANTI", "pianta (seduto)"), ("34", "piatto", 0, "3/4", "piatto"),
             ("34", "punta", 0, "3/4", "sulle punte"), ("side", "piatto", 0, "PROFILO", "piatto"),
             ("side", "piatto", 34, "PROFILO", "sulle punte"), ("side", "piatto", -80, "PROFILO", "seduto, punta su")]
    rgb = M._canvas(460, 300)
    D.text(rgb, 8, 6, "LUPO V2 - PIEDI", INK, outline=None, shadow=False)
    D.text(rgb, 452, 6, "CROCE ROSSA: CAVIGLIA", RED, outline=None, shadow=False, align="right")
    for i, (view, kind, fa, lab, sub) in enumerate(items):
        cx = 56 + (i % 4) * 114
        cy = 86 + (i // 4) * 134
        big, a_big, Ab = foot_sprite(view, kind, 2.0, P, fa)
        dx, dy = M._paste(rgb, big, a_big, cx - 10, cy)
        x0, y0 = int(Ab[0] + dx), int(Ab[1] + dy)
        rgb[y0, x0 - 2:x0 + 3] = (220, 40, 30)
        rgb[y0 - 2:y0 + 3, x0] = (220, 40, 30)
        small, a_small, _ = foot_sprite(view, kind, 0.95, P, fa)
        M._paste(rgb, small, a_small, cx + 40, cy + 24)
        D.text(rgb, cx, cy + 46, lab, INK, outline=None, shadow=False, align="center")
        D.text(rgb, cx, cy + 55, sub, SOFT, outline=None, shadow=False, align="center")
    M._save(rgb, path)


def sheet_views(path="output/lupo_gambe/02_gambe_tre_viste.png"):
    """Le pose delle gambe nelle tre viste base: davanti (0), 3/4 (45), profilo (90)."""
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    names = list(LEG_POSES)
    CW, RH, LW, TOP = 128, 214, 58, 30
    F = B.Fig(LW + CW * len(names), TOP + RH * 3, P)
    D.text(F.rgb, 8, 4, "LUPO V2 - GAMBE E PIEDI NELLE TRE VISTE", INK, outline=None, shadow=False)
    for j, n in enumerate(names):
        D.text(F.rgb, LW + CW * j + CW // 2, 18, n.upper(), INK, outline=None, shadow=False, align="center")
    for i, (lab, deg) in enumerate((("DAVANTI", "0"), ("3/4", "45"), ("PROFILO", "90"))):
        g = TOP + RH * i + RH - 8
        D.text(F.rgb, 6, g - 100, lab, INK, outline=None, shadow=False)
        D.text(F.rgb, 6, g - 90, deg + " GRADI", SOFT, outline=None, shadow=False)
        F.rgb[g, LW:] = (222, 208, 178)                                   # linea del suolo
        for j, n in enumerate(names):
            draw_pose(F, LW + CW * j + CW // 2 - (6 if i == 2 else 0), g, 0.95, n, i)
    M._save(F.rgb, path, scale=3)


if __name__ == "__main__":
    sheet_feet()
    sheet_views()
