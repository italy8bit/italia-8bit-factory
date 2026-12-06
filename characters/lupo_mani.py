"""MANI E BRACCIA del Lupo V2, vista davanti (fase "parte per parte": mani).

Problema del disegno base: una sola mano ("mitt", vista di piatto) che viene solo GIRATA. Con le braccia giù la mano
della posa a T ruota di 75 gradi e punta in fuori: niente polso, niente gomito.
Soluzione (scambio di disegni, come nei cartoni 2D a pezzi): ogni mano ha più VISTE disegnate apposta, tutte con
lo stesso perno (il polso). La rotazione ritocca solo l'angolo; quando la mano gira davvero si cambia disegno.

Il file base (characters/base/lupo_base_v2.py) NON si modifica: qui si aggiungono mani e braccia da fuori.
Le specifiche vecchie (a1, a2, "mitt") passano al disegno base: posa vecchia = pixel identici.

Sistema locale della mano: u = dal polso verso la punta delle dita, v = verso il corpo (quando il braccio pende).
Lato s: +1 = destra dello schermo (zampa sinistra del lupo), -1 = sinistra; v si specchia da solo.

Uso: python3 -m characters.lupo_mani   -> output/lupo_mani/01_mani.png, 02_pose_mani.png
"""
from __future__ import annotations

import math
from contextlib import contextmanager
from dataclasses import dataclass

import numpy as np

from characters.base import lupo_base_v2 as B

# viste della mano (nome -> descrizione per il foglio)
HANDS = {
    "riposo": "lungo il fianco",
    "dorso": "dita giù",
    "palmo": "saluto, stop",
    "aperta": "ta-dà, guarda qua",
    "pugno": "visto dal dorso",
    "indica": "indice teso",
    "pollice": "pollice su",
    "presa": "tiene un oggetto",
    "fianco": "mano sul fianco",
}


@dataclass
class Arm:
    """Braccio nuovo. a1 = braccio (0 = in fuori orizzontale, 90 = giù), a2 = avambraccio rispetto al braccio,
    hand = vista della mano, wrist = piega del polso (gradi, + = verso il corpo), f1/f2 = scorcio (1 = lungo intero),
    front = disegnato sopra la testa (mano alzata davanti al muso)."""
    a1: float
    a2: float
    hand: str = "riposo"
    wrist: float = 0.0
    f1: float = 1.0
    f2: float = 1.0
    front: bool = False
    prop: object = None           # oggetto in mano (funzione prop(F, x, y, k)), solo con la mano "presa"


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
        """Ovale nel sistema della mano: ru lungo le dita, rv di traverso, d = gradi verso il corpo."""
        return B.oval(self.F, *self.P(u, v), ru * self.k, rv * self.k, ang=self.ang + self.s * d)

    def T(self, pts, rads):
        return B.tube(self.F, [self.P(*p) for p in pts], [r * self.k for r in rads])[0]

    def L(self, pts):
        return [self.P(*p) for p in pts]


def _curve(fr, pts, n=8):
    return [tuple(q) for q in B.bez([fr.P(*p) for p in pts], n)]


# ---------------------------------------------------------------------------
# le viste della mano: ognuna restituisce un dizionario di pezzi
#   body  = maschera unita al braccio (stessa pasta, niente linea al polso)
#   over  = pezzi davanti (pollice, dita piegate): pittati dopo, con il loro contorno morbido
#   cream = cuscinetti color crema (solo palmo)
#   lines = pieghe delle dita (marrone scuro del pelo)
#   hole  = buco per l'oggetto tenuto in mano
# ---------------------------------------------------------------------------
def _upright_fist(fr: Frame, out: dict, view: str):
    """Pugno dritto (pollice su, tiene un oggetto): qualunque sia l'avambraccio, il pugno sta in piedi.
    Le dita piegate si vedono impilate davanti (dal lato dove punta l'avambraccio), il pollice sta sopra."""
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
    if view == "pollice":
        out["over"].append((B.tube(F, [Q(1.5, -5.5), Q(2.6, -17.5)], [3.9 * k, 3.4 * k])[0], 0.10))
    else:
        out["over"].append((B.oval(F, *Q(3.0, -6.6), 6.0 * k, 3.0 * k, ang=0), 0.10))
        out["grip"] = Q(1.2, 0.5)


def hand_parts(fr: Frame, view: str) -> dict:
    O, T = fr.O, fr.T
    z = np.zeros(fr.F.X.shape, bool)
    out = dict(body=z.copy(), over=[], cream=z.copy(), lines=[], hole=z.copy(), grip=None)

    if view == "riposo":
        # rilassata lungo il fianco, vista di 3/4 dal lato del pollice: dita unite e un poco piegate
        # verso la gamba (due pieghe in fondo), pollice davanti verso il corpo con il suo contorno
        body = O(8.0, -0.4, 9.6, 7.8)
        body |= O(15.2, 0.4, 7.4, 7.2, d=8)
        for v in (-4.2, 0.2, 4.2):
            body |= O(19.6, v + 1.4, 3.8, 3.4, d=8)
        out["body"] = body
        out["over"].append((T([(6.0, 4.0), (14.6, 6.6)], [3.9, 3.0]), 0.10))
        out["lines"] = [fr.L([(16.6, -1.8), (22.0, -1.4)]), fr.L([(17.0, 2.2), (21.8, 2.6)])]

    elif view in ("dorso", "palmo"):
        # di piatto, dita giù (o su): 3 dita tonde e il pollice di lato
        tv = 1 if view == "dorso" else -1            # dorso: pollice verso il corpo; palmo: in fuori
        body = O(9.5, 0, 10.0, 8.4)
        for v in (-4.8, 0.0, 4.8):
            body |= O(17.6, v * 1.04, 4.0, 3.5)
        body |= O(5.5, tv * 8.6, 4.4, 3.4, d=-tv * 35)
        out["body"] = body
        if view == "dorso":
            out["lines"] = [fr.L([(15.6, -2.4), (21.0, -2.5)]), fr.L([(15.6, 2.4), (21.0, 2.5)])]
        else:
            pads = O(9.8, 0.4, 4.0, 4.6)
            for u, v in ((16.6, -4.9), (18.0, 0.0), (16.6, 4.9)):
                pads |= O(u, v, 2.0, 1.8)
            out["cream"] = pads & body

    elif view == "aperta":
        # ta-dà: palmo verso chi guarda, 3 dita aperte a ventaglio, pollice in fuori
        body = O(8.0, 0, 8.6, 8.0)
        tips = []
        for sp in (-30, 0, 30):
            t = math.radians(sp)
            a0 = (10.0 + 2.0 * math.cos(t), 4.6 * math.sin(t))
            a1 = (a0[0] + 9.0 * math.cos(t), a0[1] + 9.0 * math.sin(t))
            body |= T([a0, a1], [3.3, 3.0])
            tips.append(a1)
        body |= T([(3.5, -5.5), (6.5, -13.5)], [3.4, 3.0])
        out["body"] = body
        pads = O(8.8, 0.0, 3.8, 4.4)
        for (u, v) in tips:
            pads |= O(u - 0.8, v, 1.9, 1.8)
        pads |= O(6.2, -12.6, 1.9, 1.7)
        out["cream"] = pads & body

    elif view == "pugno":
        # pugno visto dal dorso: nocche in fila sulla punta, pollice di lato verso il corpo
        body = O(8.5, 0, 9.2, 8.6)
        for v in (-4.8, 0.0, 4.8):
            body |= O(14.0, v, 3.6, 3.2)
        out["body"] = body
        out["over"].append((O(6.0, 7.4, 5.0, 3.2, d=-30), 0.08))
        out["lines"] = [fr.L([(12.0, -2.4), (16.2, -2.4)]), fr.L([(12.0, 2.4), (16.2, 2.4)])]

    elif view == "indica":
        # pugno di taglio con l'indice teso lungo l'avambraccio; dita piegate dal lato +v, pollice sopra (-v)
        body = O(7.5, 0.5, 8.6, 8.2)
        for u in (5.5, 9.6, 13.4):
            body |= O(u, 6.0, 2.8, 3.4)
        body |= T([(8.0, -1.6), (23.5, -2.4)], [3.1, 2.8])
        out["body"] = body
        out["over"].append((O(9.0, -5.4, 6.8, 2.8, d=4), 0.10))
        out["lines"] = [_curve(fr, [(7.6, 3.4), (8.4, 6.2), (7.8, 8.8)], 6),
                        _curve(fr, [(11.6, 3.4), (12.2, 6.4), (11.6, 8.8)], 6)]

    elif view in ("pollice", "presa"):
        _upright_fist(fr, out, view)

    elif view == "fianco":
        # mano sul fianco: dorso, dita piegate in avanti verso la pancia, pollice nascosto dietro
        body = O(8.0, 0, 8.8, 8.0)
        for v in (-4.4, 0.0, 4.4):
            body |= O(14.2, v, 3.6, 3.2)
        out["body"] = body
        out["lines"] = [fr.L([(12.4, -2.2), (16.4, -2.2)]), fr.L([(12.4, 2.2), (16.4, 2.2)])]

    else:
        raise ValueError(view)
    return out


def prop_handle(F, x, y, k):
    """Oggetto di prova tenuto in mano: un manico di legno dritto (passa dietro alle dita)."""
    m = B.tube(F, [(x, y - 13 * k), (x, y + 12 * k)], [2.6 * k, 2.6 * k])[0]
    F.P.setdefault("wood", B._r("#3a1e10", "#5e3418", "#8a5426", "#b07636", "#d09a52"))
    B.layer(F, m, [(None, "wood")], blur=2 * k, fur=False)


def paint_hand(F, W, ang, k, s, view, extra_body=None, joins=(), dim=0.0, prop=None):
    """Disegna la mano (e, se dato, il braccio unito in un solo pezzo). prop(F, x, y, k) = oggetto in mano."""
    fr = Frame(F, W, ang, k, s)
    h = hand_parts(fr, view)
    if prop is not None and h["grip"] is not None:
        prop(F, *h["grip"], k)
    body = h["body"] if extra_body is None else (h["body"] | extra_body)
    body &= ~h["hole"]
    mats = [(None, "fur")]
    if h["cream"].any():
        mats.append((h["cream"], "cream", -0.28))
    B.layer(F, body, mats, blur=6 * k, joins=joins, bias=dim)
    for m, bias in h["over"]:
        m = m & ~h["hole"]
        F.alpha &= ~m          # il pezzo davanti ha il suo contorno morbido verso la mano
        B.layer(F, m, [(None, "fur")], blur=3 * k, bias=bias + dim, fur=False)
    for ln in h["lines"]:
        B.line(F, ln, max(1, 0.9 * k), F.P["fur"][0])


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
    am = B.tube(F, [S, E, W], [8.2 * k, 7.0 * k, 5.6 * k])[0]
    ang = fa + s * arm.wrist          # piega del polso: + verso il corpo (lato +v della mano)
    paint_hand(F, W, ang, k, s, arm.hand, extra_body=am, joins=[(S[0], S[1], 9 * k)], dim=dim, prop=arm.prop)
    # gomito: piega morbida all'interno quando il braccio è piegato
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
def new_arms():
    """Dentro il blocco B.draw_arm accetta anche Arm (le specifiche vecchie restano al disegno base)."""
    old = B.draw_arm

    def disp(F, x, g, k, s, spec, dim=0.0, pads=True):
        if isinstance(spec, Arm):
            return draw_arm(F, x, g, k, s, spec, dim=dim)
        return old(F, x, g, k, s, spec, dim=dim, pads=pads)
    B.draw_arm = disp
    try:
        yield
    finally:
        B.draw_arm = old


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


# ---------------------------------------------------------------------------
# pose di prova (braccio sinistra schermo, braccio destra schermo)
# ---------------------------------------------------------------------------
RIPOSO = Arm(64, 14, "riposo", wrist=6)
FIANCO = Arm(32, 84, "fianco", wrist=-14)
POSES = {
    "riposo": (RIPOSO, RIPOSO),
    "saluto": (Arm(-25, -50, "palmo", front=True), RIPOSO),
    "mano sul fianco": (FIANCO, RIPOSO),
    "mani sui fianchi": (FIANCO, FIANCO),
    "indica": (RIPOSO, Arm(-4, -4, "indica")),
    "pollice su": (RIPOSO, Arm(40, -125, "pollice", f2=0.8, front=True)),
    "ta-da": (Arm(28, -20, "aperta", wrist=-40), Arm(28, -20, "aperta", wrist=-40)),
    "tiene": (RIPOSO, Arm(78, 95, "presa", f2=0.8, prop=prop_handle)),
    "pugni": (Arm(64, 14, "pugno", wrist=4), Arm(64, 14, "pugno", wrist=4)),
}
# angolo con cui ogni mano compare nel foglio grande (lato destro dello schermo; 90 = giù, 0 = in fuori, -90 = su)
SHOW = dict(riposo=90, dorso=90, palmo=-90, aperta=-30, pugno=90, indica=0, pollice=-100, presa=-100, fianco=105)


def hand_sprite(name, k, P, ang=None, s=1, stub=12.0):
    """Una mano da sola (con un pezzo di avambraccio) su una tela trasparente: (rgb, alpha, polso)."""
    ang = SHOW[name] if ang is None else ang
    n = int(70 * k)
    F = B.Fig(n, n, P)
    a = math.radians(ang)
    A = np.array([math.cos(a), math.sin(a)])
    W = (n / 2, n / 2)
    st = (W[0] - A[0] * stub * k, W[1] - A[1] * stub * k)
    am = B.tube(F, [st, W], [6.4 * k, 5.6 * k])[0]
    paint_hand(F, W, ang, k, s, name, extra_body=am, prop=prop_handle if name == "presa" else None)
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


def sheet_hands(path="output/lupo_mani/01_mani.png"):
    """Le 9 viste della mano in grande (croce rossa = polso) e accanto a grandezza vera."""
    import os
    from PIL import Image
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    W_, H_ = 560, 300
    rgb = np.zeros((H_, W_, 3), np.uint8)
    rgb[:] = B.hx(B.BG)
    D.text(rgb, 8, 6, "LUPO V2 - MANI (VISTA DAVANTI)", (60, 50, 44), outline=None, shadow=False)
    D.text(rgb, W_ - 8, 6, "CROCE ROSSA: POLSO", (150, 40, 30), outline=None, shadow=False, align="right")
    for i, name in enumerate(HANDS):
        cx = 56 + (i % 5) * 112
        cy = 80 + (i // 5) * 134
        big, a_big, Wb = hand_sprite(name, 1.9, P, stub=8.0)
        dx, dy = _paste(rgb, big, a_big, cx - 8, cy)
        x0, y0 = int(Wb[0] + dx), int(Wb[1] + dy)
        rgb[y0, x0 - 2:x0 + 3] = (220, 40, 30)
        rgb[y0 - 2:y0 + 3, x0] = (220, 40, 30)
        small, a_small, _ = hand_sprite(name, 0.95, P, stub=8.0)
        _paste(rgb, small, a_small, cx + 42, cy + 30)
        D.text(rgb, cx, cy + 50, name.upper(), (60, 50, 44), outline=None, shadow=False, align="center")
        D.text(rgb, cx, cy + 59, HANDS[name], (130, 110, 96), outline=None, shadow=False, align="center")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(rgb).resize((W_ * 4, H_ * 4), Image.NEAREST).save(path)
    print(" ", path)


def sheet_poses(path="output/lupo_mani/02_pose_mani.png"):
    import os
    from PIL import Image
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    W_, H_ = 560, 400
    F = B.Fig(W_, H_, P)
    items = [("PRIMA", None)] + list(POSES.items())
    for i, (name, arms) in enumerate(items):
        x = 58 + (i % 5) * 111
        g = 200 + (i // 5) * 196
        if arms is None:
            from characters import lupo_pose as LP
            LP.draw_front(F, x, g - 12, 0.95, LP.POSES["braccia giu"])
            D.text(F.rgb, x, g - 192, "PRIMA", (150, 40, 30), outline=None, shadow=False, align="center")
            continue
        draw_front(F, x, g - 12, 0.95, arms)
        D.text(F.rgb, x, g - 192, name.upper(), (60, 50, 44), outline=None, shadow=False, align="center")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(F.rgb).resize((W_ * 4, H_ * 4), Image.NEAREST).save(path)
    print(" ", path)


if __name__ == "__main__":
    sheet_hands()
    sheet_poses()
