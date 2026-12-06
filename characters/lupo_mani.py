"""ZAMPE (mani) E BRACCIA del Lupo V2: vista davanti, di 3/4 e di profilo (fase "parte per parte": mani).

Problema del disegno base: una sola mano ("mitt", vista di piatto) che viene solo GIRATA. Con le braccia giù la mano
della posa a T ruota di 75 gradi e punta in fuori: niente polso, niente gomito.

Regole delle zampe (decise col titolare):
- è una ZAMPA, non una mano: niente pollice. Palmo tondo, 3 dita a fagiolo, cuscinetti crema sul palmo;
- ogni zampa ha un perno fisso al polso; la rotazione sullo schermo ritocca solo l'angolo;
- la zampa può GIRARE SU SE STESSA (rollio phi): 0 = si vede il dorso, 90 = di lato (lato dell'indice verso chi
  guarda, palmo verso il corpo), 180 = si vede il palmo. Le forme vengono ricalcolate (scambio di disegni continuo),
  così la stessa zampa serve davanti e di 3/4: girando il lupo, la zampa vicina mostra più dorso, quella lontana
  più palmo.

Il file base (characters/base/lupo_base_v2.py) NON si modifica: qui si aggiungono zampe e braccia da fuori.
Le specifiche vecchie (a1, a2, "mitt") passano al disegno base: posa vecchia = pixel identici.

Sistema locale della zampa: u = dal polso verso la punta delle dita, v = verso il corpo (quando il braccio pende).
Lato s: +1 = destra dello schermo (zampa sinistra del lupo), -1 = sinistra; v si specchia da solo.

Uso: python3 -m characters.lupo_mani
  -> output/lupo_mani/01_mani.png (zampe davanti), 02_pose_mani.png (pose davanti, prima/dopo),
     03_zampa_gira.png (ogni zampa che gira su se stessa), 04_pose_34.png (pose di 3/4, prima/dopo),
     05_pose_profilo.png (pose di profilo, prima/dopo), 06_tre_viste.png (stesse pose davanti, 3/4, profilo)
"""
from __future__ import annotations

import math
from contextlib import contextmanager
from dataclasses import dataclass

import numpy as np

from characters.base import lupo_base_v2 as B

# zampe: nome -> (forma, rollio phi nella vista davanti, piega delle dita 0..1, descrizione)
HANDS = {
    "riposo": ("open", 62, 0.35, "lungo il fianco"),
    "dorso": ("open", 0, 0.0, "dita giù"),
    "palmo": ("open", 180, 0.0, "saluto, stop"),
    "aperta": ("spread", 180, 0.0, "ta-dà, guarda qua"),
    "pugno": ("fist", 0, 1.0, "visto dal dorso"),
    "indica": ("point", 90, 1.0, "un dito teso"),
    "presa": ("grip", 90, 1.0, "tiene un oggetto"),
    "fianco": ("fist", 12, 0.8, "zampa sul fianco"),
}

# rotazione del lupo verso destra (0 = davanti, 45 = 3/4): la usa draw_arm dentro new_arms(turn=...)
_TURN = [0.0]


@dataclass
class Arm:
    """Braccio nuovo. a1 = braccio (0 = in fuori orizzontale, 90 = giù), a2 = avambraccio rispetto al braccio,
    hand = zampa, wrist = piega del polso (gradi, + = verso il corpo), roll = rollio extra della zampa (gradi),
    f1/f2 = scorcio (1 = lungo intero), front = disegnato sopra la testa, prop = oggetto in mano (zampa "presa")."""
    a1: float
    a2: float
    hand: str = "riposo"
    wrist: float = 0.0
    roll: float = 0.0
    f1: float = 1.0
    f2: float = 1.0
    front: bool = False
    prop: object = None


# ---------------------------------------------------------------------------
# sistema locale
# ---------------------------------------------------------------------------
class Frame:
    def __init__(self, F, W, ang, k, s):
        self.F, self.k, self.s, self.ang = F, k, s, ang
        a = math.radians(ang)
        self.A = np.array([math.cos(a), math.sin(a)])
        self.N = s * np.array([-math.sin(a), math.cos(a)])     # verso il corpo quando il braccio pende
        self.W = np.array(W, dtype=np.float64)

    def P(self, u, v):
        return tuple(self.W + (u * self.A + v * self.N) * self.k)

    def O(self, u, v, ru, rv, d=0.0):
        """Ovale nel sistema della zampa: ru lungo le dita, rv di traverso, d = gradi verso il corpo."""
        return B.oval(self.F, *self.P(u, v), ru * self.k, max(rv, 0.6) * self.k, ang=self.ang + self.s * d)

    def T(self, pts, rads):
        return B.tube(self.F, [self.P(*p) for p in pts], [r * self.k for r in rads])[0]

    def L(self, pts):
        return [self.P(*p) for p in pts]


def _curve(fr, pts, n=8):
    return [tuple(q) for q in B.bez([fr.P(*p) for p in pts], n)]


# ---------------------------------------------------------------------------
# la zampa: forme ricalcolate dal rollio phi
#   body  = sagoma unita al braccio (stessa pasta, niente linea al polso)
#   cream = cuscinetti color crema (si vedono quando il palmo guarda chi guarda)
#   lines = pieghe tra le dita (marrone scuro del pelo)
#   grip  = punto dove passa l'oggetto tenuto in mano
# Sezione della zampa: larghezza Aw (di traverso alle dita) e spessore Ap (dorso-palmo). Un punto a w (verso
# l'indice) e p (verso il palmo) cade sullo schermo a v = w*cos(phi) + p*sin(phi).
# ---------------------------------------------------------------------------
def _proj(phi):
    c, sn = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    return c, sn, (lambda w, p: w * c + p * sn)


def _back_lines(fr, out, c, sn, Aw, Ap, u0, u1, hw, ws=(-2.4, 2.4)):
    """Pieghe tra le dita sul dorso: si vedono solo quando il dorso guarda chi guarda, e non troppo sul bordo."""
    if c <= 0.3:
        return
    for w in ws:
        p = -Ap * math.sqrt(max(0.0, 1 - (w / Aw) ** 2))
        v = w * c + p * sn
        if abs(v) < hw - 1.6:
            out["lines"].append(fr.L([(u0, v), (u1, v)]))


def _palm_pads(fr, out, body, c, sn, Ap, toes):
    """Cuscinetti del palmo: uno grande al centro e uno su ogni dito (toes = [(u, w)])."""
    if c >= -0.3:
        return
    ac = abs(c)
    pads = fr.O(10.8, Ap * 0.6 * sn, 4.2, 4.6 * ac)
    for u, w in toes:
        pads |= fr.O(u, w * c + Ap * 0.6 * sn, 2.0, 1.9 * ac + 0.2)
    out["cream"] = pads & body


def paw_parts(fr: Frame, kind: str, phi: float, curl: float) -> dict:
    O, T = fr.O, fr.T
    z = np.zeros(fr.F.X.shape, bool)
    out = dict(body=z.copy(), cream=z.copy(), lines=[], grip=None)
    c, sn, pv = _proj(phi)

    if kind == "open":
        # zampa aperta: palmo tondo e 3 dita a fagiolo; piegando (curl) le dita vanno verso il palmo
        Aw, Ap = 8.8, 7.2
        hw = math.hypot(Aw * c, Ap * sn)
        body = O(10.6, 0, 9.6, hw)
        toes = []
        for w in (-4.9, 0.0, 4.9):
            u = 18.4 - curl * 2.6
            p = curl * 3.6
            body |= O(u, pv(w, p), 4.4, math.hypot(3.8 * c, 4.6 * sn))
            toes.append((u - 1.0, w))
        out["body"] = body
        _back_lines(fr, out, c, sn, Aw, Ap, 16.0 - curl * 2.2, 22.4 - curl * 2.6, hw)
        _palm_pads(fr, out, body, c, sn, Ap, toes)
        if c <= 0.6 and sn > 0.5 and curl > 0.2:
            # di lato: la piega delle dita verso il palmo
            out["lines"].append(_curve(fr, [(15.0, pv(0, Ap * 0.9)), (17.2, pv(0, Ap * 0.5)), (18.0, pv(0, 0.4))], 6))

    elif kind == "spread":
        # zampa aperta "ta-dà": 3 dita a fagiolo allargate a ventaglio, cuscinetti in vista
        Aw, Ap = 8.8, 7.0
        hw = math.hypot(Aw * c, Ap * sn)
        body = O(9.6, 0, 8.8, hw)
        toes = []
        for al in (-32.0, 0.0, 32.0):
            a = math.radians(al)
            u, w = 9.6 + 9.6 * math.cos(a), 9.6 * math.sin(a)
            dv = math.degrees(math.atan2(math.sin(a) * c, math.cos(a)))
            body |= O(u, pv(w, 0.0), 4.8, math.hypot(3.8 * c, 4.2 * sn), d=dv)
            toes.append((u + 0.6, w * 1.05))
        out["body"] = body
        if c < -0.3:
            ac = abs(c)
            pads = O(10.0, Ap * 0.6 * sn, 4.0, 4.4 * ac)
            for u, w in toes:
                pads |= O(u, w * c, 2.0, 1.9 * ac + 0.2)
            out["cream"] = pads & body

    elif kind in ("fist", "point"):
        # pugno: dita chiuse sul palmo; di dorso si vedono le nocche in fila, di lato le dita piegate a scalini
        Aw, Ap = 9.0, 8.4
        hw = math.hypot(Aw * c, Ap * sn)
        body = O(9.8, 0, 8.8, hw)
        for w in (-4.9, 0.0, 4.9):
            body |= O(15.0, pv(w, 1.6), 3.9, math.hypot(3.4 * c, 3.6 * sn))
        if abs(sn) > 0.5:
            sv = 1 if sn > 0 else -1
            for u in (7.4, 11.2, 14.8):
                body |= O(u, sv * Ap * 0.86, 3.0, 3.1)
            for u in (9.3, 13.0):
                out["lines"].append(_curve(fr, [(u, sv * (Ap - 4.2)), (u + 0.7, sv * (Ap - 1.4)),
                                                (u + 0.2, sv * (Ap + 1.6))], 6))
        out["body"] = body
        _back_lines(fr, out, c, sn, Aw, Ap, 13.0, 17.4, hw)
        if c < -0.3:
            # dal lato del palmo: le dita chiuse si vedono come tre fagioli piegati, con la piega in alto
            out["lines"].append(fr.L([(10.2, -hw * 0.8), (10.2, hw * 0.8)]))
            for w in (-2.45, 2.45):
                out["lines"].append(fr.L([(10.2, w * c), (16.4, w * c)]))
        if kind == "point":
            # un dito teso (quello dal lato dell'indice), grosso e tondo come le altre dita
            v0 = pv(3.0, -1.6)
            out["body"] |= T([(10.0, v0), (23.5, v0 - 0.4)], [3.9, 3.6])

    elif kind == "grip":
        _grip(fr, out)

    else:
        raise ValueError(kind)
    return out


def _grip(fr: Frame, out: dict):
    """Zampa che tiene un oggetto (manico dritto): il pugno sta in piedi qualunque sia l'avambraccio; le dita chiuse
    si vedono impilate dal lato dove punta l'avambraccio, il manico esce sopra e sotto."""
    F, k = fr.F, fr.k
    h = 1.0 if fr.A[0] > 0.2 else (-1.0 if fr.A[0] < -0.2 else -fr.s)
    C = fr.W + fr.A * 6.5 * k

    def Q(dx, dy):
        return (C[0] + h * dx * k, C[1] + dy * k)
    body = B.oval(F, *Q(0, 0.5), 8.4 * k, 8.8 * k)
    for dy in (-4.6, 0.0, 4.6):
        body |= B.oval(F, *Q(5.6, dy + 0.5), 3.8 * k, 3.0 * k)
    out["body"] = body
    out["lines"] = [[Q(3.2, dy + 0.5), Q(8.6, dy + 0.5)] for dy in (-2.3, 2.3)]
    out["grip"] = Q(1.2, 0.5)


def prop_handle(F, x, y, k):
    """Oggetto di prova tenuto in mano: un manico di legno dritto (passa dietro alle dita)."""
    m = B.tube(F, [(x, y - 13 * k), (x, y + 12 * k)], [2.6 * k, 2.6 * k])[0]
    F.P.setdefault("wood", B._r("#3a1e10", "#5e3418", "#8a5426", "#b07636", "#d09a52"))
    B.layer(F, m, [(None, "wood")], blur=2 * k, fur=False)


def paint_hand(F, W, ang, k, s, name, extra_body=None, joins=(), dim=0.0, prop=None, roll=0.0):
    """Disegna la zampa `name` (e, se dato, il braccio unito in un solo pezzo). roll = rollio extra in gradi."""
    kind, phi, curl, _ = HANDS[name]
    fr = Frame(F, W, ang, k, s)
    h = paw_parts(fr, kind, phi + roll, curl)
    if prop is not None and h["grip"] is not None:
        prop(F, *h["grip"], k)
    body = h["body"] if extra_body is None else (h["body"] | extra_body)
    mats = [(None, "fur")]
    if h["cream"].any():
        mats.append((h["cream"], "cream", -0.28))
    B.layer(F, body, mats, blur=6 * k, joins=joins, bias=dim)
    inside = body & ~B._edge(body)
    for ln in h["lines"]:            # pieghe solo dentro la sagoma (mai fuori dal contorno)
        m = B.seg(F, ln, max(1, 0.9 * k)) & inside
        F.rgb[m] = F.P["fur"][0]


# ---------------------------------------------------------------------------
# braccio nuovo
# ---------------------------------------------------------------------------
def chain(x, g, k, s, arm: Arm):
    sx, sy = x + s * B.SH[0] * k, g + B.SH[1] * k
    t1, t2 = math.radians(arm.a1), math.radians(arm.a1 + arm.a2)
    ex, ey = sx + s * math.cos(t1) * B.UA * arm.f1 * k, sy + math.sin(t1) * B.UA * arm.f1 * k
    wx, wy = ex + s * math.cos(t2) * B.FA * arm.f2 * k, ey + math.sin(t2) * B.FA * arm.f2 * k
    fa = math.degrees(math.atan2(math.sin(t2), s * math.cos(t2)))     # angolo dell'avambraccio sullo schermo
    return (sx, sy), (ex, ey), (wx, wy), fa


def draw_arm(F, x, g, k, s, arm: Arm, dim=0.0):
    S, E, W, fa = chain(x, g, k, s, arm)
    am = B.tube(F, [S, E, W], [8.2 * k, 7.0 * k, 5.2 * k])[0]
    ang = fa + s * arm.wrist          # piega del polso: + verso il corpo (lato +v della zampa)
    # lupo girato verso destra: la zampa sinistra dello schermo (vicina) mostra più dorso, la destra (lontana) più palmo
    roll = arm.roll + (_TURN[0] if s > 0 else -_TURN[0])
    paint_hand(F, W, ang, k, s, arm.hand, extra_body=am, joins=[(S[0], S[1], 9 * k)], dim=dim, prop=arm.prop,
               roll=roll)
    # gomito: piega morbida all'interno quando il braccio è piegato
    _elbow(F, E, k, s, arm)


def _elbow(F, E, k, s, arm):
    """Piega del gomito all'interno quando il braccio è piegato più di 35 gradi (s = verso di x del braccio)."""
    bend = abs(arm.a2)
    if bend > 35:
        t1 = math.radians(arm.a1)
        t2 = math.radians(arm.a1 + arm.a2)
        d1 = np.array([s * math.cos(t1), math.sin(t1)])
        d2 = np.array([s * math.cos(t2), math.sin(t2)])
        inner = d2 - d1
        inner /= (np.linalg.norm(inner) or 1)
        c = np.array(E) + inner * 3.2 * k
        tang = d1 + d2
        tang /= (np.linalg.norm(tang) or 1)
        L = min(4.0, 1.5 + bend / 40) * k
        B.line(F, [tuple(c - tang * L), tuple(c + tang * L * 0.4)], max(1, 0.9 * k), F.P["fur"][0])


@contextmanager
def new_arms(turn=0.0):
    """Dentro il blocco B.draw_arm accetta anche Arm (le specifiche vecchie restano al disegno base).
    turn = quanto è girato il lupo verso destra (0 davanti, 45 di 3/4): fa ruotare le zampe su se stesse."""
    old = B.draw_arm
    old_turn = _TURN[0]

    def disp(F, x, g, k, s, spec, dim=0.0, pads=True):
        if isinstance(spec, Arm):
            return draw_arm(F, x, g, k, s, spec, dim=dim)
        return old(F, x, g, k, s, spec, dim=dim, pads=pads)
    B.draw_arm = disp
    _TURN[0] = turn
    try:
        yield
    finally:
        B.draw_arm = old
        _TURN[0] = old_turn


def draw_front(F, x, g, k, arms, expr="sicuro", tilt=0.0):
    """Lupo davanti con braccia nuove. arms = (braccio sinistra schermo, braccio destra schermo): Arm o vecchie tuple."""
    from characters.lupo_pose import rotated
    front = tuple(s for s, a in zip((-1, 1), arms) if isinstance(a, Arm) and a.front)
    bp = dict(B.TPOSE, arms=tuple(arms), expr=expr, arms_front=front)
    with new_arms():
        if not tilt:
            B.body_front(F, x, g, k, bp)
            return
        B.body_front(F, x, g, k, bp, skip_head=True)
        with rotated(F, x, g + (B.NECK_Y + 2) * k, tilt):
            B.head(F, x, g + B.HEAD_Y * k, k * B.HS, B.EXPR[expr])
        B.bandana_front(F, x, g + (B.NECK_Y + 2) * k, k)
        for s, a in zip((-1, 1), arms):
            if s in front:
                B.draw_arm(F, x, g, k, s, a)


def draw_34(F, x, g, k, arms, expr="sicuro", talk=0, turn=45.0):
    """Lupo di 3/4 (muso a destra) con braccia nuove. arms = (braccio vicino, a sinistra; braccio lontano, dietro)."""
    from characters import lupo_34 as L34
    with new_arms(turn=turn):
        L34.body_34(F, x, g, k, arms=tuple(arms), expr=expr, talk=talk)


# ---------------------------------------------------------------------------
# vista di profilo (90 gradi, muso a destra): stesso lupo del profilo approvato (lupo_walk, fermo), braccia nuove
# ---------------------------------------------------------------------------
SIDE_F1, SIDE_F2 = 0.88, 0.82      # braccio e avambraccio di profilo (come il profilo approvato: un po' più corti)


def chain_side(S, k, arm: Arm):
    """Braccio di profilo: gira nel piano dello schermo attorno alla spalla S.
    a1 = 90 giù, meno di 90 in avanti (verso il muso), più di 90 indietro; a2 negativo = avambraccio piegato in avanti."""
    t1, t2 = math.radians(arm.a1), math.radians(arm.a1 + arm.a2)
    E = (S[0] + math.cos(t1) * B.UA * SIDE_F1 * arm.f1 * k, S[1] + math.sin(t1) * B.UA * SIDE_F1 * arm.f1 * k)
    W = (E[0] + math.cos(t2) * B.FA * SIDE_F2 * arm.f2 * k, E[1] + math.sin(t2) * B.FA * SIDE_F2 * arm.f2 * k)
    return E, W, math.degrees(math.atan2(math.sin(t2), math.cos(t2)))


def draw_arm_side(F, S, k, near, arm: Arm, dim=0.0):
    """Braccio nuovo di profilo. near = braccio vicino (davanti al corpo) o lontano (dietro, più scuro).
    La zampa è la stessa delle altre viste, girata di 90 gradi: la vicina mostra il dorso, la lontana il palmo."""
    s = -1 if near else 1             # lato della zampa come davanti e di 3/4 (vicino = sinistra schermo)
    E, W, fa = chain_side(S, k, arm)
    am = B.tube(F, [S, E, W], [8.2 * k, 7.0 * k, 5.2 * k])[0]
    roll = arm.roll + (90.0 if s > 0 else -90.0)
    paint_hand(F, W, fa + s * arm.wrist, k, s, arm.hand, extra_body=am,
               joins=[(S[0], S[1], 9 * k)] if near else (), dim=dim, prop=arm.prop, roll=roll)
    _elbow(F, E, k, 1, arm)


def draw_side(F, x, g, k, arms, expr="sicuro", breath=0):
    """Lupo fermo di profilo (muso a destra) con braccia nuove. arms = (braccio vicino, braccio lontano).
    Il corpo è quello del profilo approvato (lupo_walk.frame fermo); una vecchia tupla lascia il braccio di prima.
    breath = pixel interi di cui sale il busto (negativo = scende: lo usano le gambe piegate)."""
    from characters import lupo_walk as Lw
    a_near, a_far = arms
    old_arm = Lw.arm

    def arm_new(F_, S, ang, near):
        a = a_near if near else a_far
        if not isinstance(a, Arm):
            return old_arm(F_, S, ang, near)
        draw_arm_side(F_, S, k, near, a, dim=0.05 if near else -0.16)
    keep = (Lw.X, Lw.G, Lw.K)
    Lw.X, Lw.G, Lw.K, Lw.arm = x, g, k, arm_new
    try:
        Lw.frame(0, amp=0.0, breath=breath, expr=expr, F=F, ground=False)
    finally:
        (Lw.X, Lw.G, Lw.K), Lw.arm = keep, old_arm


# ---------------------------------------------------------------------------
# pose di prova
# ---------------------------------------------------------------------------
RIPOSO = Arm(64, 14, "riposo", wrist=6)
FIANCO = Arm(32, 84, "fianco", wrist=-14)
POSES = {     # vista davanti: (braccio sinistra schermo, braccio destra schermo)
    "riposo": (RIPOSO, RIPOSO),
    "saluto": (Arm(-25, -50, "palmo", front=True), RIPOSO),
    "mano sul fianco": (FIANCO, RIPOSO),
    "mani sui fianchi": (FIANCO, FIANCO),
    "indica": (RIPOSO, Arm(-4, -4, "indica")),
    "ta-da": (Arm(28, -20, "aperta", wrist=-40), Arm(28, -20, "aperta", wrist=-40)),
    "tiene": (RIPOSO, Arm(78, 95, "presa", f2=0.8, prop=prop_handle)),
    "pugni": (Arm(64, 14, "pugno", wrist=4), Arm(64, 14, "pugno", wrist=4)),
}
# vista di 3/4: (braccio vicino = sinistra schermo, braccio lontano = dietro il corpo, a destra)
NEAR_RIPOSO = Arm(70, 10, "riposo", wrist=4)
FAR_RIPOSO = Arm(74, 8, "riposo", wrist=4)
POSES_34 = {
    "riposo": (NEAR_RIPOSO, FAR_RIPOSO),
    "saluto": (Arm(-30, -48, "palmo", roll=45), FAR_RIPOSO),
    "zampa sul fianco": (Arm(36, 80, "fianco", wrist=-14), FAR_RIPOSO),
    "indica avanti": (Arm(150, 12, "indica", roll=45), FAR_RIPOSO),
    "ta-da": (Arm(30, -22, "aperta", wrist=-40, roll=45), Arm(-8, -10, "aperta", wrist=-30, roll=-45)),
    "tiene": (Arm(78, 95, "presa", f2=0.8, prop=prop_handle), FAR_RIPOSO),
    "pugni": (Arm(70, 10, "pugno", wrist=4), Arm(74, 8, "pugno", wrist=4)),
}
# vista di profilo: (braccio vicino, davanti al corpo; braccio lontano, dietro)
# (a1 = 90 giù, meno di 90 in avanti; il braccio vicino passa davanti al corpo: la zampa resta davanti alla pancia,
# il saluto sta sotto il muso per non coprire la faccia). Di profilo i cuscinetti NON si vedono (titolare, 6/12):
# le zampe aperte (saluto, ta-dà) mostrano il dorso, anche quella lontana.
SIDE_RIPOSO = Arm(80, -22, "riposo")
FAR_SIDE_RIPOSO = Arm(86, -18, "riposo", roll=-124)      # dorso anche dietro (rollio 28, come la vicina)
POSES_SIDE = {
    "riposo": (SIDE_RIPOSO, FAR_SIDE_RIPOSO),
    "saluto": (Arm(5, -60, "palmo", roll=-90, wrist=-45), FAR_SIDE_RIPOSO),
    "zampa sul fianco": (Arm(118, -78, "fianco", wrist=-10), FAR_SIDE_RIPOSO),
    "indica avanti": (Arm(-4, -2, "indica", roll=45), FAR_SIDE_RIPOSO),
    "ta-da": (Arm(20, -40, "aperta", wrist=-30, roll=-90), Arm(150, 20, "aperta", roll=90)),
    "tiene": (Arm(96, -92, "presa", f2=0.9, prop=prop_handle), FAR_SIDE_RIPOSO),
    "pugni": (Arm(80, -22, "pugno"), Arm(86, -18, "pugno")),
}
# le stesse pose nelle tre viste (nome nel foglio -> davanti, 3/4, profilo)
VIEW_POSES = {
    "riposo": ("riposo", "riposo", "riposo"),
    "saluto": ("saluto", "saluto", "saluto"),
    "sul fianco": ("mano sul fianco", "zampa sul fianco", "zampa sul fianco"),
    "indica": ("indica", "indica avanti", "indica avanti"),
    "ta-da": ("ta-da", "ta-da", "ta-da"),
    "tiene": ("tiene", "tiene", "tiene"),
    "pugni": ("pugni", "pugni", "pugni"),
}
# angolo con cui ogni zampa compare nel foglio grande (lato destro dello schermo; 90 = giù, 0 = in fuori, -90 = su)
SHOW = dict(riposo=90, dorso=90, palmo=-90, aperta=-30, pugno=90, indica=0, presa=-100, fianco=105)


# ---------------------------------------------------------------------------
# fogli
# ---------------------------------------------------------------------------
def hand_sprite(name, k, P, ang=None, s=1, stub=12.0, roll=0.0):
    """Una zampa da sola (con un pezzo di avambraccio) su una tela trasparente: (rgb, alpha, polso)."""
    ang = SHOW[name] if ang is None else ang
    n = int(70 * k)
    F = B.Fig(n, n, P)
    a = math.radians(ang)
    A = np.array([math.cos(a), math.sin(a)])
    W = (n / 2, n / 2)
    st = (W[0] - A[0] * stub * k, W[1] - A[1] * stub * k)
    am = B.tube(F, [st, W], [6.2 * k, 5.2 * k])[0]
    paint_hand(F, W, ang, k, s, name, extra_body=am, prop=prop_handle if name == "presa" else None, roll=roll)
    return F.rgb, F.alpha, W


def _paste(dst, rgb, alpha, cx, cy):
    """Incolla al centro (cx, cy) il ritaglio della parte disegnata."""
    ys, xs = np.nonzero(alpha)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    h, w = y1 - y0, x1 - x0
    ox, oy = int(cx - w / 2), int(cy - h / 2)
    m = alpha[y0:y1, x0:x1]
    dst[oy:oy + h, ox:ox + w][m] = rgb[y0:y1, x0:x1][m]
    return ox - x0, oy - y0


def _canvas(w, h):
    rgb = np.zeros((h, w, 3), np.uint8)
    rgb[:] = B.hx(B.BG)
    return rgb


def _save(rgb, path, scale=4):
    import os
    from PIL import Image
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(rgb).resize((rgb.shape[1] * scale, rgb.shape[0] * scale), Image.NEAREST).save(path)
    print(" ", path)


INK = (60, 50, 44)
SOFT = (130, 110, 96)
RED = (150, 40, 30)


def sheet_hands(path="output/lupo_mani/01_mani.png"):
    """Le zampe della vista davanti in grande (croce rossa = polso) e accanto a grandezza vera."""
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    rgb = _canvas(460, 300)
    D.text(rgb, 8, 6, "LUPO V2 - ZAMPE (VISTA DAVANTI)", INK, outline=None, shadow=False)
    D.text(rgb, 452, 6, "CROCE ROSSA: POLSO", RED, outline=None, shadow=False, align="right")
    for i, name in enumerate(HANDS):
        cx = 56 + (i % 4) * 114
        cy = 80 + (i // 4) * 134
        big, a_big, Wb = hand_sprite(name, 1.9, P, stub=8.0)
        dx, dy = _paste(rgb, big, a_big, cx - 8, cy)
        x0, y0 = int(Wb[0] + dx), int(Wb[1] + dy)
        rgb[y0, x0 - 2:x0 + 3] = (220, 40, 30)
        rgb[y0 - 2:y0 + 3, x0] = (220, 40, 30)
        small, a_small, _ = hand_sprite(name, 0.95, P, stub=8.0)
        _paste(rgb, small, a_small, cx + 42, cy + 30)
        D.text(rgb, cx, cy + 50, name.upper(), INK, outline=None, shadow=False, align="center")
        D.text(rgb, cx, cy + 59, HANDS[name][3], SOFT, outline=None, shadow=False, align="center")
    _save(rgb, path)


def sheet_turn(path="output/lupo_mani/03_zampa_gira.png"):
    """Ogni zampa che gira su se stessa: da dorso (0) a palmo (180), a passi di 45 gradi."""
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    names = ["dorso", "aperta", "pugno", "indica", "fianco"]
    rolls = (0, 45, 90, 135, 180)
    rgb = _canvas(470, 60 + 68 * len(names))
    D.text(rgb, 8, 6, "LA ZAMPA CHE GIRA SU SE STESSA", INK, outline=None, shadow=False)
    D.text(rgb, 462, 6, "0 DORSO  -  90 DI LATO  -  180 PALMO", SOFT, outline=None, shadow=False, align="right")
    for j, r in enumerate(rolls):
        D.text(rgb, 130 + j * 76, 24, f"{r}", INK, outline=None, shadow=False, align="center")
    for i, name in enumerate(names):
        cy = 64 + i * 68
        D.text(rgb, 8, cy - 4, name.upper(), INK, outline=None, shadow=False)
        base = HANDS[name][1]
        for j, r in enumerate(rolls):
            spr, al, _ = hand_sprite(name, 1.5, P, ang=90 if name != "indica" else 0, stub=6.0, roll=r - base)
            _paste(rgb, spr, al, 130 + j * 76, cy)
    _save(rgb, path)


def _pose_grid(items, draw, path, title, cols=5):
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    rows = (len(items) + cols - 1) // cols
    W_, H_ = 140 * cols, 18 + 196 * rows
    F = B.Fig(W_, H_, P)
    D.text(F.rgb, 8, 4, title, INK, outline=None, shadow=False)
    for i, (name, arms) in enumerate(items):
        x = 66 + (i % cols) * 140
        g = 214 + (i // cols) * 196
        draw(F, x, g - 12, arms)
        D.text(F.rgb, x, g - 192, name.upper(), RED if arms is None else INK, outline=None, shadow=False,
               align="center")
    _save(F.rgb, path)


def sheet_poses(path="output/lupo_mani/02_pose_mani.png"):
    from characters import lupo_pose as LP

    def draw(F, x, g, arms):
        if arms is None:
            LP.draw_front(F, x, g, 0.95, LP.POSES["braccia giu"])
        else:
            draw_front(F, x, g, 0.95, arms)
    _pose_grid([("prima", None)] + list(POSES.items()), draw, path, "LUPO V2 - POSE DAVANTI")


def sheet_poses_34(path="output/lupo_mani/04_pose_34.png"):
    from characters import lupo_34 as L34

    def draw(F, x, g, arms):
        if arms is None:
            L34.body_34(F, x, g, 0.95)
        else:
            draw_34(F, x, g, 0.95, arms)
    _pose_grid([("prima", None)] + list(POSES_34.items()), draw, path, "LUPO V2 - POSE DI 3/4", cols=4)


def sheet_side(path="output/lupo_mani/05_pose_profilo.png"):
    from characters import lupo_walk as Lw

    def draw(F, x, g, arms):
        if arms is None:
            draw_side(F, x, g, 0.95, ((0, 0, "mitt"), (0, 0, "mitt")))      # tuple vecchie = braccia di prima
        else:
            draw_side(F, x, g, 0.95, arms)
    _pose_grid([("prima", None)] + list(POSES_SIDE.items()), draw, path, "LUPO V2 - POSE DI PROFILO", cols=4)


def sheet_views(path="output/lupo_mani/06_tre_viste.png"):
    """Le stesse pose nelle tre viste base: davanti (0), 3/4 (45), profilo (90). Stesso lupo, stesse zampe."""
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    names = list(VIEW_POSES)
    CW, RH, LW, TOP = 142, 200, 58, 30
    F = B.Fig(LW + CW * len(names), TOP + RH * 3, P)
    D.text(F.rgb, 8, 4, "LUPO V2 - LE TRE VISTE CON LE ZAMPE NUOVE", INK, outline=None, shadow=False)
    for j, n in enumerate(names):
        D.text(F.rgb, LW + CW * j + CW // 2, 18, n.upper(), INK, outline=None, shadow=False, align="center")
    views = (("DAVANTI", "0", lambda x, g, n: draw_front(F, x, g, 0.95, POSES[n])),
             ("3/4", "45", lambda x, g, n: draw_34(F, x, g, 0.95, POSES_34[n])),
             ("PROFILO", "90", lambda x, g, n: draw_side(F, x, g, 0.95, POSES_SIDE[n])))
    for i, (lab, deg, draw) in enumerate(views):
        g = TOP + RH * i + RH - 8
        D.text(F.rgb, 6, g - 100, lab, INK, outline=None, shadow=False)
        D.text(F.rgb, 6, g - 90, deg + " GRADI", SOFT, outline=None, shadow=False)
        for j, n in enumerate(names):
            draw(LW + CW * j + CW // 2 - (6 if i == 2 else 0), g, VIEW_POSES[n][i])
    _save(F.rgb, path, scale=3)


if __name__ == "__main__":
    sheet_hands()
    sheet_poses()
    sheet_turn()
    sheet_poses_34()
    sheet_side()
    sheet_views()
