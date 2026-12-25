"""ALEX DONGHI A STRATI: gerarchia dei pezzi (fase 2). Viste: profilo 90 e 3/4 45 (muso a destra).

Ogni PEZZO ha un nome, un genitore e un perno. La posa sposta e ruota un pezzo attorno al suo perno; i figli lo
seguono (testa -> muso -> naso). Gli STRATI sono l'ordine di pittura (dietro -> davanti) sulla STESSA tela,
perché il contorno dipende da cosa c'è sotto (nero verso lo sfondo, marrone morbido sopra il corpo).

Pelle unica con giunti morbidi: dove il disegno approvato ha una sola sagoma (cranio + guance + muso, busto + gamba
vicina di 3/4) ogni pezzo porta la SUA forma, ma lo strato le unisce e le dipinge insieme. Spostando il muso, la
testa si ridisegna unita: niente cuciture, il bordo e la luce seguono la nuova sagoma.

Come si muove senza bitmap: dentro un pezzo le coordinate della griglia (F.X, F.Y) vengono trasformate (come
lupo_pose.rotated), quindi le forme si ridisegnano già spostate/ruotate sulla griglia nativa. Spostamenti senza
rotazione arrotondati a pixel interi (regola dei pixel stabili). Il dithering resta fisso sullo schermo.

Posa vuota = lupo approvato identico al pixel (test: python3 -m tests.test_alex).

Uso:
    from characters import alex as A
    A.draw(F, x, g, k, "profilo", posa={"muso": (2, 0, 0), "testa": (0, 0, -8)})   # (dx, dy, gradi)
    python3 -m characters.alex -> output/alex/02_gerarchia.png
"""
from __future__ import annotations

import math
from contextlib import contextmanager

import numpy as np

from characters import lupo_34 as L34
from characters import lupo_gambe as G
from characters import lupo_mani as M
from characters import lupo_walk as Lw
from characters.base import lupo_base_v2 as B

HS = B.HS
HEAD = (1.0, float(B.HEAD_Y))          # centro del cranio (unità dal punto (x, g)), uguale nelle due viste
NECK = (1.0, float(B.NECK_Y + 2))      # collo (perno della testa e del foulard)


def _hp(a, b):
    """Punto della testa (a, b in unità testa dal centro del cranio) -> unità del corpo."""
    return (HEAD[0] + a * HS, HEAD[1] + b * HS)


# coda: punti di controllo per vista (servono alla gerarchia per i giunti coda2/coda3)
def _ruota_u(pts, deg):
    a = math.radians(deg)
    cx, cy = pts[0]
    return [(cx + (u - cx) * math.cos(a) - (v - cy) * math.sin(a), cy + (u - cx) * math.sin(a) + (v - cy) * math.cos(a))
            for u, v in pts]


# punti di controllo della coda (unità dal punto (x, g)) in ogni vista, come nei disegni approvati
CODA_U = {
    "profilo": _ruota_u([(-10, -38), (-42, -26), (-56, -58), (-32, -80)], 2 * math.sin(1.0)),
    "34": [(-6, -37), (-38, -24), (-54, -58), (-30, -80)],
    "34dietro": [(-6, -37), (-38, -24), (-54, -58), (-30, -80)],
    "dietro": [(-u, v) for u, v in B.TPOSE["tail"]],
    "davanti": [(u, v) for u, v in B.TPOSE["tail"]],
}
CODA_N, CODA_J = 24, (8, 16)          # punti del percorso; dove iniziano coda2 e coda3


def _coda_giunti(view):
    path = B.bez(CODA_U[view], CODA_N)
    return tuple(map(float, path[0])), tuple(map(float, path[CODA_J[0]])), tuple(map(float, path[CODA_J[1]]))



# ---------------------------------------------------------------------------
# GERARCHIA: nome -> (genitore, perno). Perni in unità del disegno dal punto (x, g) = centro dei piedi sul suolo.
# ---------------------------------------------------------------------------
GERARCHIA = {
    "profilo": {
        "corpo": (None, (0, 0)),
        "bacino": ("corpo", (0, -34)),
        "coda": ("bacino", (-10, -38)),
        "gamba lontana": ("bacino", (3, -34)),
        "gamba vicina": ("bacino", (-1, -34)),
        "busto": ("bacino", (0, -40)),
        "braccio lontano": ("busto", (-1, -73)),
        "braccio vicino": ("busto", (2, -73)),
        "foulard": ("busto", NECK),
        "nodo": ("foulard", (-13, -79)),
        "testa": ("busto", NECK),
        "orecchio lontano": ("testa", _hp(3, -15)),
        "orecchio vicino": ("testa", _hp(-5, -14)),
        "guance": ("testa", _hp(-10, 6)),
        "muso": ("testa", _hp(10, 4)),
        "naso": ("muso", _hp(34, 1.5)),
        "bocca": ("muso", _hp(12, 6)),
        "occhio": ("testa", _hp(14.5, -6.5)),
        "sopracciglio": ("testa", _hp(12.5, -18)),
    },
    "34": {
        "corpo": (None, (0, 0)),
        "bacino": ("corpo", (0, -36)),
        "coda": ("bacino", (-6, -37)),
        "gamba lontana": ("bacino", (10.5, -36)),
        "gamba vicina": ("bacino", (-7, -36)),
        "busto": ("bacino", (1, -40)),
        "braccio lontano": ("busto", (15, -71)),
        "braccio vicino": ("busto", (-13, -71)),
        "foulard": ("busto", NECK),
        "testa": ("busto", NECK),
        "orecchio lontano": ("testa", _hp(5, -15.5)),
        "orecchio vicino": ("testa", _hp(-16, -13.5)),
        "guance": ("testa", _hp(-12, 7)),
        "muso": ("testa", _hp(12, 4)),
        "naso": ("muso", _hp(31, 2.5)),
        "bocca": ("muso", _hp(8, 8)),
        "occhio vicino": ("testa", _hp(3, -4.5)),
        "sopracciglio vicino": ("testa", _hp(3, -15.5)),
        "occhio lontano": ("testa", _hp(16.5, -5.5)),
        "sopracciglio lontano": ("testa", _hp(16.5, -16.5)),
    },
    # da dietro (180): sinistra/destra = dello schermo (da dietro coincidono con i lati del lupo)
    "dietro": {
        "corpo": (None, (0, 0)),
        "bacino": ("corpo", (0, -36)),
        "coda": ("bacino", (0, -36)),
        "gamba sinistra": ("bacino", (-10, -36)),
        "gamba destra": ("bacino", (10, -36)),
        "busto": ("bacino", (0, -40)),
        "braccio sinistro": ("busto", (-17, -71)),
        "braccio destro": ("busto", (17, -71)),
        "foulard": ("busto", (0, NECK[1])),
        "nodo": ("foulard", (0, NECK[1])),
        "testa": ("busto", (0, NECK[1])),
        "orecchio sinistro": ("testa", (-14.5 * HS, HEAD[1] - 13 * HS)),
        "orecchio destro": ("testa", (14.5 * HS, HEAD[1] - 13 * HS)),
    },
    # 3/4 da dietro (135, muso a destra; specchiato = 225, muso a sinistra): la sagoma del 3/4 con la profondità
    # rovesciata. Vicino = a destra dello schermo, lontano = a sinistra; il muso sta DIETRO il cranio.
    "34dietro": {
        "corpo": (None, (0, 0)),
        "bacino": ("corpo", (0, -36)),
        "coda": ("bacino", (-6, -37)),
        "gamba lontana": ("bacino", (-7, -36)),
        "gamba vicina": ("bacino", (10.5, -36)),
        "busto": ("bacino", (1, -40)),
        "braccio lontano": ("busto", (-13, -71)),
        "braccio vicino": ("busto", (15, -71)),
        "foulard": ("busto", NECK),
        "nodo": ("foulard", (-8, NECK[1])),
        "testa": ("busto", NECK),
        "orecchio lontano": ("testa", _hp(-16, -13.5)),
        "orecchio vicino": ("testa", _hp(5, -15.5)),
        "guance": ("testa", _hp(-12, 7)),
        "muso": ("testa", _hp(12, 4)),
        "naso": ("muso", _hp(31, 2.5)),
    },
}


def _hf(a, b):
    """Punto della testa davanti/dietro (centrata su x) -> unità del corpo."""
    return (a * HS, HEAD[1] + b * HS)


GERARCHIA["davanti"] = {
    "corpo": (None, (0, 0)),
    "bacino": ("corpo", (0, -36)),
    "coda": ("bacino", (0, 0)),
    "gamba sinistra": ("bacino", (-10, -36)),
    "gamba destra": ("bacino", (10, -36)),
    "busto": ("bacino", (0, -40)),
    "braccio sinistro": ("busto", (-17, -71)),
    "braccio destro": ("busto", (17, -71)),
    "foulard": ("busto", (0, NECK[1])),
    "testa": ("busto", (0, NECK[1])),
    "orecchio sinistro": ("testa", _hf(-14.5, -13)),
    "orecchio destro": ("testa", _hf(14.5, -13)),
    "guance": ("testa", _hf(0, 7)),
    "muso": ("testa", _hf(0, 6)),
    "naso": ("muso", _hf(0, 5.4)),
    "bocca": ("muso", _hf(0, 12)),
    "occhio sinistro": ("testa", _hf(-10.5, -2.5)),
    "sopracciglio sinistro": ("testa", _hf(-10.5, -13)),
    "occhio destro": ("testa", _hf(10.5, -2.5)),
    "sopracciglio destro": ("testa", _hf(10.5, -13)),
}
for _v in GERARCHIA:
    _r, _j2, _j3 = _coda_giunti(_v)
    _par = GERARCHIA[_v]["coda"][0]
    GERARCHIA[_v]["coda"] = (_par, _r)
    GERARCHIA[_v]["coda2"] = ("coda", _j2)
    GERARCHIA[_v]["coda3"] = ("coda2", _j3)
VISTE = tuple(GERARCHIA)


# ---------------------------------------------------------------------------
# trasformazioni (matrici 3x3, coordinate dello schermo, y in giù, gradi + = senso orario)
# ---------------------------------------------------------------------------
def _T(dx, dy):
    return np.array([[1.0, 0, dx], [0, 1.0, dy], [0, 0, 1.0]])


def _R(deg, cx, cy):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return _T(cx, cy) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]) @ _T(-cx, -cy)


class Ctx:
    """Stato del disegno: tela, posizione, matrici del mondo di ogni pezzo."""

    def __init__(self, F, x, g, k, view, posa, specchio=False):
        self.F, self.x, self.g, self.k, self.view = F, x, g, k, view
        self.X0, self.Y0 = F.X, F.Y
        # specchio: si ribaltano le COORDINATE attorno a x (non l'immagine): luce e dithering restano giusti
        self.M0 = np.array([[-1.0, 0, 2 * x], [0, 1.0, 0], [0, 0, 1.0]]) if specchio else np.eye(3)
        self.W = {}
        H = GERARCHIA[view]
        for nome in H:
            self._world(nome, H, posa or {})
        self.hm = None                 # sagoma della testa (per tagliare il sopracciglio lontano di 3/4)

    def P(self, u, v):
        return (self.x + u * self.k, self.g + v * self.k)

    def _world(self, nome, H, posa):
        if nome in self.W:
            return self.W[nome]
        par, (u, v) = H[nome]
        Mp = self.M0 if par is None else self._world(par, H, posa)
        dx, dy, deg = (tuple(posa.get(nome, (0, 0, 0))) + (0, 0, 0))[:3]
        px_, py_ = self.P(u, v)
        Mw = Mp @ _T(dx * self.k, dy * self.k) @ _R(deg, px_, py_)
        for lin in (np.eye(2), np.diag([-1.0, 1.0])):          # solo spostamento (anche specchiato): pixel interi
            if np.abs(Mw[:2, :2] - lin).max() < 1e-9:
                Mw = Mw.copy()
                Mw[:2, :2] = lin
                Mw[:2, 2] = np.round(Mw[:2, 2])
        self.W[nome] = Mw
        return Mw

    def perno(self, nome):
        """Posizione del perno sullo schermo (con la posa)."""
        u, v = GERARCHIA[self.view][nome][1]
        p = self.W[nome] @ np.array([*self.P(u, v), 1.0])
        return float(p[0]), float(p[1])

    @contextmanager
    def under(self, nome):
        """Dentro il blocco si disegna nel sistema del pezzo `nome` (già spostato/ruotato dalla posa)."""
        F = self.F
        Mw = self.W[nome]
        keep = (F.X, F.Y, B.dot)
        if np.allclose(Mw, np.eye(3)):
            F.X, F.Y = self.X0, self.Y0
        else:
            Mi = np.linalg.inv(Mw)
            F.X = (Mi[0, 0] * self.X0 + Mi[0, 1] * self.Y0 + Mi[0, 2]).astype(np.float32)
            F.Y = (Mi[1, 0] * self.X0 + Mi[1, 1] * self.Y0 + Mi[1, 2]).astype(np.float32)
            dot0 = keep[2]

            def dot(F_, x, y, color, n=1):
                # si trasforma il centro del quadratino (così anche specchiato cade sui pixel giusti)
                q = Mw @ np.array([math.floor(x) + n / 2, math.floor(y) + n / 2, 1.0])
                return dot0(F_, round(q[0] - n / 2), round(q[1] - n / 2), color, n)
            B.dot = dot
        try:
            yield
        finally:
            F.X, F.Y, B.dot = keep


# ---------------------------------------------------------------------------
# CODA A SEGMENTI: coda -> coda2 -> coda3 (catena). La forma è la coda approvata (B.tail): il suo percorso
# (24 punti) è diviso in tre tratti; ogni tratto segue il suo pezzo, i figli seguono il padre. Si ridisegna
# sempre la coda intera sul percorso piegato: sagoma, luce e punta crema restano unite (niente cuciture).
# ---------------------------------------------------------------------------
def _tail_path(F, path, k, dim=0.0):
    """B.tail con il percorso già pronto (stesso disegno, riga per riga)."""
    t = np.linspace(0, 1, len(path))
    rads = (3.5 + 13 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.75) ** 0.8) * k
    rads[-1] = 1.5 * k
    m, sv, side = B.tube(F, path, rads)
    d = path[-1] - path[-4]
    d = d / (np.linalg.norm(d) + 1e-6)
    nrm = np.array([d[1], -d[0]])
    j = int(0.86 * (len(path) - 1))
    pj, rj = path[j], rads[j]
    end = path[-1] + d * 7 * k
    extra = B.poly(F, [tuple(pj + nrm * rj * 0.9), tuple(end), tuple(pj - nrm * rj * 0.9)])
    newm = extra & ~m
    m = m | extra
    sv = np.where(newm, 1.0, sv)
    zz = np.abs(((side + 1) * 2.2) % 1.0 - 0.5) * 2
    tip = m & (sv > 0.62 + 0.09 * zz)
    B.layer(F, m, [(None, "fur"), (tip, "cream")], blur=6 * k, bias=dim)


def _coda(c, F, e, o):
    """Coda a segmenti della vista c.view: a riposo è identica al pixel alla coda approvata."""
    path = B.bez([c.P(u, v) for u, v in CODA_U[c.view]], CODA_N)
    Wi = np.linalg.inv(c.W["coda"])
    for nome, i0 in (("coda2", CODA_J[0]), ("coda3", CODA_J[1])):
        R = Wi @ c.W[nome]                                   # piega del tratto rispetto alla radice
        if not np.allclose(R, np.eye(3)):
            q = np.c_[path[i0 + 1:], np.ones(len(path) - i0 - 1)] @ R.T
            path = path.copy()
            path[i0 + 1:] = q[:, :2]
    with c.under("coda"):
        _tail_path(F, path, c.k)


# ---------------------------------------------------------------------------
# STRATI DEL PROFILO (dal profilo approvato: lupo_walk.frame fermo + braccia nuove di lupo_mani)
# ---------------------------------------------------------------------------
@contextmanager
def _walk_globals(c):
    keep = (Lw.X, Lw.G, Lw.K)
    Lw.X, Lw.G, Lw.K = c.x, c.g, c.k
    try:
        yield
    finally:
        Lw.X, Lw.G, Lw.K = keep


_coda_profilo = _coda


def _braccio_profilo(near):
    def f(c, F, e, o):
        S = c.P(2, -73) if near else c.P(-1, -73)
        arm = o.get("braccio vicino" if near else "braccio lontano") or (M.SIDE_RIPOSO if near else M.FAR_SIDE_RIPOSO)
        with c.under("braccio vicino" if near else "braccio lontano"):
            M.draw_arm_side(F, S, c.k, near, arm, dim=0.05 if near else -0.16)
    return f


def _gamba_profilo(near):
    def f(c, F, e, o):
        nome = "gamba vicina" if near else "gamba lontana"
        hip = c.P(-1, -34) if near else c.P(3, -34)
        leg = o.get(nome)
        passo = o.get("passo")                    # camminata: (fase 0..1, ampiezza, anca giù in px)
        with c.under(nome), _walk_globals(c):
            if passo is not None:
                ph, amp, yo = passo
                Lw.leg(F, (hip[0], hip[1] + yo), ph if near else ph + 0.5, near=near, amp=amp)
            elif leg is None:
                Lw.leg(F, hip, 0.0 if near else 0.5, near=near, amp=0.0)
            else:
                G._side_leg(F, hip, c.k, c.g, near, leg)
    return f


def _busto_profilo(c, F, e, o):
    x, g, k = c.x, c.g, c.k
    with c.under("busto"):
        m = B.oval(F, x, g - 62 * k, 15 * k, 20 * k) | B.oval(F, x + 4 * k, g - 46 * k, 17.5 * k, 16.5 * k)
        m |= B.oval(F, x + 1 * k, g - 75 * k, 13 * k, 9 * k) | B.oval(F, x, g - 34 * k, 13 * k, 7 * k)
        m = B._blur(B._blur(m.astype(np.float32), 3 * k), 3 * k) > 0.44
        cream = B.oval(F, x + 15.5 * k, g - 48 * k, 9.5 * k, 20 * k) & m
        B.layer(F, m, [(None, "fur"), (cream, "cream")], blur=8 * k)


def _head_xy(c):
    """Centro del cranio sullo schermo: di profilo e di 3/4 a x+1, davanti e da dietro a x (come il disegno base)."""
    dx = 0.0 if c.view in ("dietro", "davanti") else HEAD[0]
    return c.x + dx * c.k, c.g + HEAD[1] * c.k, c.k * HS


def _orecchio_lontano_profilo(c, F, e, o):
    x, y, k = _head_xy(c)
    with c.under("orecchio lontano"):
        far = B.poly(F, B.rotp([(-8, 4), (-1, -14), (4, -27), (7, -24), (9, -10), (9, 6)], 10, x + 3 * k, y - 15 * k, k))
        B.layer(F, far, [(None, "fur")], blur=3 * k, bias=-0.15, fur=False)


def _orecchio_vicino_profilo(c, F, e, o):
    x, y, k = _head_xy(c)
    with c.under("orecchio vicino"):
        B.ear(F, x - 5 * k, y - 14 * k, k, 1, -6)


def _testa_profilo(c, F, e, o):
    """Pelle della testa = cranio (testa) + guance + muso: tre forme, un solo strato."""
    x, y, k = _head_xy(c)
    with c.under("testa"):
        sk = B.oval(F, x, y, 22 * k, 21 * k)
        back = B.spikes(F, x, y, 22 * k, 21 * k, [128, 150, 172], [6 * k, 8 * k, 6.5 * k], hw=11, curl=-16, mirror=False)
        top = B.spikes(F, x, y, 22 * k, 21 * k, [-116, -98, -80], [4.5 * k, 6.5 * k, 4.5 * k], hw=10, curl=-10, mirror=False)
        tuft = top & ~B.oval(F, x, y + 1 * k, 21 * k, 18.5 * k)
        jaw = B.oval(F, x + 8 * k, y + 10 * k, 17 * k, 9 * k)          # mascella crema sotto il muso
    with c.under("guance"):
        cheek = B.spikes(F, x, y, 22 * k, 21 * k, [118, 138], [6.5 * k, 7.5 * k], hw=10, curl=18, mirror=False)
    with c.under("muso"):
        muz = B.oval(F, x + 20 * k, y + 6 * k, 15 * k, 8.5 * k, ang=-8)
        muz_cream = muz & (F.Y > y + 4 * k - (F.X - x) * 0.12)
    hm = sk | back | cheek | top | muz
    cream = jaw | muz_cream | cheek
    with c.under("testa"):
        B.layer(F, hm, [(None, "fur"), (cream & hm, "cream"), (tuft, "cream", -0.3)], blur=9 * k)
    c.hm = hm


def _naso_profilo(c, F, e, o):
    x, y, k = _head_xy(c)
    with c.under("naso"):
        nm = B.oval(F, x + 34 * k, y + 1.5 * k, 4.4 * k, 3.8 * k)
        B.layer(F, nm, [(None, "dark")], v=np.clip(0.9 - (F.Y - (y - 2 * k)) / (8 * k), 0, 1), fur=False)
        B.dot(F, x + 32.5 * k, y - 0.6 * k, F.P["white"][2], max(1, int(round(1.4 * k))))


def _bocca_profilo(c, F, e, o):
    x, y, k = _head_xy(c)
    w = max(1.2, 1.5 * k)
    talk = _apertura(e, o)
    with c.under("bocca"), _con_denti(F, k, talk, e):
        if talk:
            # bocca aperta di profilo: labbro di sopra lungo il muso, mandibola che scende arrotondata, lingua in fondo;
            # sempre dentro la sagoma della testa (il muso)
            d = 3.6 if talk == 1 else 5.8
            up = B.bez([(x + 31 * k, y + 6.6 * k), (x + 22 * k, y + 9.6 * k), (x + 12 * k, y + 6.4 * k)])
            lo = B.bez([(x + 12 * k, y + 6.4 * k), (x + 15 * k, y + (8 + d) * k), (x + 25 * k, y + (8.6 + d) * k),
                        (x + 31 * k, y + 7.4 * k)])
            m = B.poly(F, np.vstack([up, lo]))
            if c.hm is not None:
                m &= c.hm
            F.rgb[m] = F.P["mouth"][1]
            F.rgb[m & (F.Y < y + 10 * k)] = F.P["mouth"][0]
            tg = B.oval(F, x + 20 * k, y + (8.4 + d) * k, 6.5 * k, 2.6 * k) & m
            F.rgb[tg] = F.P["tongue"][2]
            F.rgb[B._edge(m)] = F.P["ink"]
            F.alpha |= m
            B.line(F, [(x + 12 * k, y + 6.4 * k), (x + 10.5 * k, y + 4 * k)], w * 0.8)     # angolo della bocca
        else:
            B.line(F, B.bez([(x + 32 * k, y + 6.5 * k), (x + 22 * k, y + 11 * k), (x + 12 * k, y + 6 * k)]), w)
            B.line(F, [(x + 12 * k, y + 6 * k), (x + 10.5 * k, y + 3.6 * k)], w * 0.8)


# ---------------------------------------------------------------------------
# DENTI (7/12, titolare): quando la bocca è aperta compare una fila di denti da lupo a zig-zag, SMUSSATI (punta
# piatta, non aguzza), color avorio, appesi al bordo alto della bocca; con "Ma che fai?!" anche una fila piccola sotto.
# Si disegnano DOPO la bocca, solo dentro l'interno scuro appena dipinto: valgono per tutte le viste e le forme.
# ---------------------------------------------------------------------------
APERTE = {"laugh": 2, "shout": 2, "oh": 2, "o": 1}


def _apertura(e, o):
    """0 chiusa, 1 mezza, 2 aperta: dal parlato (opzioni["talk"]) o dalla bocca dell'espressione."""
    return int(o.get("talk") or APERTE.get(e.get("mouth", "smirk"), 0))


def _denti(F, before, k, sotto=False):
    P = F.P
    cambiati = (F.rgb != before).any(axis=2)
    scuro = np.zeros_like(cambiati)
    for col in list(P["mouth"]) + list(P["tongue"]):
        scuro |= (F.rgb == col).all(axis=2)
    zanne = cambiati & (F.rgb == P["white"][2]).all(axis=2)     # le zanne lunghe del disegno base: troppo aggressive
    m = cambiati & (scuro | zanne)                               # interno della bocca appena dipinta
    cols = np.where(m.any(axis=0))[0]
    if len(cols) < 3:
        return
    x0, x1 = cols.min(), cols.max()
    n = max(2, int(round((x1 - x0 + 1) / max(3.5, 4.0 * k))))
    per = (x1 - x0 + 1) / n
    hmax = max(1.5, 2.0 * k)
    top = m.argmax(axis=0)
    bot = m.shape[0] - 1 - m[::-1].argmax(axis=0)
    dente = np.zeros_like(m)
    for xx in cols:
        u = ((xx - x0 + 0.5) / per) % 1.0
        h = hmax * min(1.0, 1.25 * (1 - abs(2 * u - 1)) + 0.15)   # zig-zag con la punta smussata (piatta)
        alto = m[:, xx].sum()
        hh = int(round(min(h, alto * 0.42)))
        dente[top[xx]:top[xx] + hh, xx] = True
        if sotto:
            hs = int(round(min(h * 0.6, alto * 0.25)))
            if hs:
                dente[bot[xx] - hs + 1:bot[xx] + 1, xx] = True
    dente &= m
    F.rgb[zanne & ~dente] = P["mouth"][1]                        # al posto delle zanne: i denti smussati
    F.rgb[dente] = P["white"][1]
    punte = dente & ~np.roll(dente, -1, axis=0) & ~np.roll(dente, 1, axis=0)
    F.rgb[dente & ~np.roll(dente, -1, axis=0)] = P["white"][0]   # punta appena più scura
    F.rgb[punte] = P["white"][1]


@contextmanager
def _con_denti(F, k, talk, e):
    before = F.rgb.copy()
    yield
    if talk:
        _denti(F, before, k, sotto=e.get("mouth") == "shout" and talk == 2)



# ---------------------------------------------------------------------------
# PUNTO LUCE FISSO (7/12, titolare): il riflesso bianco dell'occhio non deve mai sparire. Il disegno base lo mette
# solo se la parte alta dell'iride è scoperta: con la palpebra bassa ("capisci", "odio amo", metà del battito di
# ciglia) saltava. Qui, quando il base non l'ha messo, il riflesso SCIVOLA giù sotto la palpebra restando sull'iride
# (stessa x, segue lo sguardo). Si disegna nelle coordinate del pezzo: segue testa, scorcio e specchio.
# ---------------------------------------------------------------------------
def _luce_occhio(F, ex, ey, k, s, mode, e, escludi=None, forza=False):
    if mode in ("happy", "closed"):
        return
    lid, slant = e.get("lid", 0.0), e.get("slant", 0.0)
    lx, ly = e.get("look", (0, 0))
    rx, ry, irx, iry = 6.8 * k, 8.2 * k, 4.8 * k, 6.0 * k
    if mode == "wide":
        rx, ry, irx, iry = 7.0 * k, 8.6 * k, 3.2 * k, 4.0 * k
    sc = B.oval(F, ex, ey, rx, ry, ang=-s * 6)
    lidline = ey - ry + lid * 2 * ry + slant * (-s) * (F.X - ex) * 0.42 * (1 if lid > 0 else 0)
    vis = sc & (F.Y >= lidline)
    ix, iy = ex + lx * 1.9 * k - s * 0.6 * k, ey + ly * 2.0 * k + 0.8 * k
    iris = B.oval(F, ix, iy, irx, iry) & vis
    if not forza and (iris & B.oval(F, ix - 1.8 * k, iy - 2.4 * k, 1.2 * k, 1.2 * k)).any():
        return                                                    # il disegno base l'ha già messo (identico)
    libero = iris & ~(F.rgb == F.P["ink"]).all(axis=2)            # niente sopra la linea della palpebra
    if escludi is not None:
        libero &= ~escludi                                        # niente dove poi passa davanti il muso
    r = max(0.7, 0.9 * k)
    for step in range(16):
        spot = B.oval(F, ix - 1.8 * k, iy - 2.4 * k + step * 0.5 * k, r, r) & libero
        if spot.sum() >= max(1, int(round(1.8 * k)) ** 2 * 0.6):
            F.rgb[spot] = F.P["white"][2]
            return
    if libero.sum() >= 2:
        # occhio quasi chiuso (resta una fessura): un solo pixel di luce, il più vicino al suo posto
        d = np.where(libero, (F.X - (ix - 1.8 * k)) ** 2 + (F.Y - (iy - 2.4 * k)) ** 2, np.inf)
        F.rgb[np.unravel_index(np.argmin(d), d.shape)] = F.P["white"][2]



def _occhio(F, ex, ey, k, s, mode, e, escludi=None):
    """B.eye con il punto luce FISSO: i riflessi del disegno base si tengono solo dentro l'iride visibile (con la
    palpebra bassa finivano sopra la palpebra, fuori dall'occhio); se il riflesso grande non ci sta, scivola giù."""
    d0, rec = B.dot, []
    B.dot = lambda F_, x_, y_, col, n=1: rec.append((x_, y_, col, n))
    try:
        B.eye(F, ex, ey, k, s, mode, e)
    finally:
        B.dot = d0
    if mode in ("happy", "closed"):
        return
    lid, slant = e.get("lid", 0.0), e.get("slant", 0.0)
    rx, ry = (7.0 * k, 8.6 * k) if mode == "wide" else (6.8 * k, 8.2 * k)
    sc = B.oval(F, ex, ey, rx, ry, ang=-s * 6)
    vis = sc & (F.Y >= ey - ry + lid * 2 * ry + slant * (-s) * (F.X - ex) * 0.42 * (1 if lid > 0 else 0))
    libero = vis & ~(F.rgb == F.P["ink"]).all(axis=2)
    if escludi is not None:
        libero &= ~escludi
    messo = False
    for i, (x_, y_, col, n) in enumerate(rec):
        keep = F.rgb.copy()
        d0(F, x_, y_, col, n)
        fuori = ~vis if escludi is None else (~vis | escludi)       # solo fuori dall'occhio (come il base dentro)
        F.rgb[fuori] = keep[fuori]
        if i == 0:
            messo = bool(((F.rgb != keep).any(axis=2) & libero).any())
    if not messo:
        _luce_occhio(F, ex, ey, k, s, mode, e, escludi, forza=True)


# Occhio di profilo (7/12, foto di riferimento del titolare): l'occhio sta alla RADICE del muso, non a metà testa;
# il muso è il piano più vicino e il suo dorso passa SOPRA l'angolo dell'occhio (lo copre un po', con la sua linea).
EYE_SIDE = (14.5, -6.5)          # centro dell'occhio in unità testa (prima: 13, -4)
EYE_SIDE_V1 = (13.0, -4.0)
BROW_SIDE = (-2.0, -11.5)        # sopracciglio rispetto all'occhio (prima: 0, -14)


def _muz_side(F, x, y, k):
    return B.oval(F, x + 20 * k, y + 6 * k, 15 * k, 8.5 * k, ang=-8)


def _eye_xy(o, x, y, k):
    ex, ey = EYE_SIDE_V1 if o.get("occhio_v1") else EYE_SIDE
    return x + ex * k, y + ey * k


def _occhio_profilo(c, F, e, o):
    x, y, k = _head_xy(c)
    ex, ey = _eye_xy(o, x, y, k)
    with c.under("muso"):
        muz = _muz_side(F, x, y, k)
    if e.get("eyes") == "happy" and not o.get("occhio_v1"):
        # occhio felice (sorriso vero): arco all'insù, sempre dietro il muso
        keep = F.rgb.copy()
        with c.under("occhio"):
            B.line(F, B.bez([(ex - 4.2 * k, ey + 1.8 * k), (ex + 0.2 * k, ey - 3.2 * k), (ex + 4.4 * k, ey + 1.4 * k)]), 2.0 * k)
        F.rgb[muz] = keep[muz]
        return
    if e.get("eyes") == "closed" and not o.get("occhio_v1"):
        # occhio chiuso (battito di ciglia): una linea curva, sempre dietro il muso
        keep = F.rgb.copy()
        with c.under("occhio"):
            B.line(F, B.bez([(ex - 4.2 * k, ey), (ex + 0.4 * k, ey + 3.2 * k), (ex + 4.4 * k, ey + 0.4 * k)]), 2.0 * k)
        F.rgb[muz] = keep[muz]
        return
    with c.under("occhio"):
        sc = B.oval(F, ex, ey, 4.6 * k, 7.6 * k)
        lid = e.get("lid", 0.0)
        vis = sc & (F.Y >= ey - 7.6 * k + lid * 15 * k)
        if not o.get("occhio_v1"):
            vis &= ~muz                      # il muso sta davanti: copre l'angolo dell'occhio
        F.rgb[vis] = F.P["white"][2]
        ir = B.oval(F, ex + 1.6 * k, ey + 0.8 * k, 3.2 * k, 5.4 * k) & vis
        t = np.clip((F.Y - (ey - 5 * k)) / (11 * k), 0, 1)
        F.rgb[ir] = F.P.get("iris", F.P["amber"])[np.clip((t * 4.2).astype(int), 0, 4)][ir]
        F.rgb[B.oval(F, ex + 2.4 * k, ey + 1 * k, 1.6 * k, 3.2 * k) & vis] = F.P["dark"][0]
        F.rgb[B._edge(vis)] = F.P["ink"]
        te = vis & ~np.roll(vis, 1, axis=0)
        F.rgb[te | (np.roll(te, 1, axis=0) & vis)] = F.P["ink"]
        F.alpha |= vis
        if o.get("occhio_v1"):
            B.dot(F, ex + 0.6 * k, ey - 2.4 * k, F.P["white"][2], max(1, int(round(1.4 * k))))
        else:
            # punto luce fisso: segue lo sguardo, scivola sotto la palpebra, resta sempre dentro l'occhio
            hx = ex + 0.6 * k + e.get("look", (0, 0))[0] * 1.0 * k
            hy = max(ey - 2.4 * k, ey - 7.6 * k + lid * 15 * k + 2.2 * k)
            keep = F.rgb.copy()
            B.dot(F, hx, hy, F.P["white"][2], max(1, int(round(1.4 * k))))
            fuori = ~(vis & ~(keep == F.P["ink"]).all(axis=2))
            F.rgb[fuori] = keep[fuori]
    if not o.get("occhio_v1"):
        # dorso del naso: la linea del muso passa sopra l'occhio e prosegue un poco oltre (piega morbida)
        top = muz & ~np.roll(muz, 1, axis=0)                       # bordo alto del muso
        near = B._blur(sc.astype(np.float32), 2.5 * k) > 0.02         # attorno all'occhio
        crease = top & near
        over = crease & (vis | np.roll(vis, 1, axis=0) | np.roll(vis, -1, axis=0))
        F.rgb[crease & ~over] = F.P["fur"][0]                         # piega morbida sulla pelliccia
        F.rgb[over] = F.P["ink"]                                      # sopra l'occhio: linea netta


def _sopracciglio_profilo(c, F, e, o):
    x, y, k = _head_xy(c)
    ex, ey = _eye_xy(o, x, y, k)
    br = e.get("brow", (0, 0, 0))
    with c.under("sopracciglio"):
        if o.get("occhio_v1"):
            pts = B.bez([(ex + 5 * k, ey - 9.5 * k - br[0] * k + br[1] * k), (ex, ey - 14 * k - br[0] * k),
                         (ex - 7 * k, ey - 12 * k - br[0] * k)])
        else:   # sull'arcata: un po' più indietro e più vicino all'occhio, la punta arriva al bordo della fronte
            bx, by = BROW_SIDE
            pts = B.bez([(ex + (bx + 5) * k, ey + (by + 4.5) * k - br[0] * k + br[1] * k),
                         (ex + bx * k, ey + by * k - br[0] * k), (ex + (bx - 7) * k, ey + (by + 2) * k - br[0] * k)])
        m, _, _ = B.tube(F, pts, np.linspace(2.0, 0.8, len(pts)) * k)
        if not o.get("occhio_v1") and c.hm is not None:
            m &= c.hm                        # resta sull'arcata: non esce dalla sagoma della fronte
        B.flat(F, m, F.P["dark"][1])


def _foulard_profilo(c, F, e, o):
    x, k = c.x, c.k
    yb = c.g + NECK[1] * k
    with c.under("foulard"):
        band = B.poly(F, [(x - 12 * k, yb - 5 * k), (x + 13 * k, yb - 3 * k), (x + 16 * k, yb + 1 * k),
                          (x + 15 * k, yb + 6 * k), (x + 18 * k, yb + 17 * k), (x + 10 * k, yb + 7 * k), (x - 12 * k, yb + 1 * k)])
        B.layer(F, band, [(None, "red")], blur=4 * k, fur=False)


def _nodo_profilo(c, F, e, o):
    k = c.k
    with c.under("nodo"):
        B.bandana_knot(F, c.x - 13 * k, c.g + NECK[1] * k - 1 * k, k * 0.85)


# ---------------------------------------------------------------------------
# STRATI DI 3/4 (da lupo_gambe.body_34 in piedi + lupo_34.head_34)
# ---------------------------------------------------------------------------
_coda_34 = _coda


def _braccio_34(near):
    def f(c, F, e, o):
        nome = "braccio vicino" if near else "braccio lontano"
        arm = o.get(nome) or (M.NEAR_RIPOSO if near else M.FAR_RIPOSO)
        with c.under(nome), M.new_arms(turn=45.0):
            if near:
                B.draw_arm(F, c.x + 4 * c.k, c.g, c.k, -1, arm)
            else:
                B.draw_arm(F, c.x - 2 * c.k, c.g, c.k, 1, arm, dim=-0.16)
    return f


def _leg_34(c, F, nome, i, leg):
    (lx, fw), s = G.T_LEGS[i], (-1, 1)[i]
    with c.under(nome):
        H, Kn, A = G._t_leg(c.x, c.g, c.g, c.k, lx, fw, leg)
        tb = B.tube(F, [H, Kn, A], [10.5 * c.k * fw, 9 * c.k * fw, 7.6 * c.k * fw])[0]
        fm, fp, cl = G.foot_shape(F, A, c.k, s, leg.foot, "34", fw)
    return tb, fm, fp, cl


def _gamba_lontana_34(c, F, e, o):
    k, g = c.k, c.g
    tb, fm, fp, cl = _leg_34(c, F, "gamba lontana", 1, o.get("gamba lontana") or G.STAND)
    if True:
        fm = fm & (c.Y0 < g)
        far = tb | fm
        fmask = (B._blur(B._blur(far.astype(np.float32), 3 * k), 3 * k) > 0.44) & (c.Y0 < g)
        fmats = [(None, "fur")] + ([(fp & fmask, "cream", -0.28)] if fp.any() else [])
        B.layer(F, fmask, fmats, blur=6 * k, bias=-0.14)
        with c.under("gamba lontana"):
            G._claws(F, cl, k)


def _busto_34(c, F, e, o):
    """Pelle del busto = busto + gamba vicina (giunto morbido all'anca: le forme si fondono con la sfocatura)."""
    x, g, k = c.x, c.g, c.k
    with c.under("busto"):
        m = B.oval(F, x + 1 * k, g - 62 * k, 17.5 * k, 20 * k) | B.oval(F, x + 2 * k, g - 46 * k, 21 * k, 17 * k)
        m |= B.oval(F, x, g - 75 * k, 17 * k, 8.5 * k)
        cream_b = (B.oval(F, x + 7 * k, g - 48 * k, 13 * k, 20 * k) | B.oval(F, x + 6 * k, g - 70 * k, 10 * k, 7 * k))
    tb, fm, fp, cl = _leg_34(c, F, "gamba vicina", 0, o.get("gamba vicina") or G.STAND)
    fm = fm & (c.Y0 < g)
    m |= tb | fm
    m = (B._blur(B._blur(m.astype(np.float32), 3 * k), 3 * k) > 0.44) & (c.Y0 < g)
    mats = [(None, "fur"), (cream_b & m, "cream")]
    if fp.any():
        mats.append((fp & m, "cream", -0.28))
    with c.under("busto"):
        B.layer(F, m, mats, blur=8 * k)
    with c.under("gamba vicina"):
        G._claws(F, cl, k)


def _orecchio_34(near):
    def f(c, F, e, o):
        x, y, k = _head_xy(c)
        ea = e.get("ears", 4)
        with c.under("orecchio vicino" if near else "orecchio lontano"):
            if near:
                nx = x + L34.EAR_NEAR["dx"] * k
                with L34.squash(F, nx, L34.EAR_NEAR["sq"]):
                    B.ear(F, nx, y + L34.EAR_NEAR["dy"] * k, k, -1, B.apertura(ea, -1) + L34.EAR_NEAR["tilt"])
            else:
                fx = x + L34.EAR_FAR["dx"] * k
                with L34.squash(F, fx, L34.EAR_FAR["sq"]):
                    B.ear(F, fx, y + L34.EAR_FAR["dy"] * k, k, 1, ea + L34.EAR_FAR["tilt"], back=True, dim=-0.16)
    return f


def _testa_34(c, F, e, o):
    """Pelle della testa di 3/4 = cranio (testa) + guance + muso. La striscia blu sul dorso del naso va col muso."""
    x, y, k = _head_xy(c)
    with c.under("testa"):
        sk = B.oval(F, x, y, 23.5 * k, 21 * k)
        top = B.spikes(F, x, y, 23.5 * k, 21 * k, [-114, -96, -78], [4.5 * k, 6.5 * k, 4.5 * k], hw=10, curl=-8, mirror=False)
        tuft = top & ~B.oval(F, x, y + 1 * k, 22.5 * k, 18.5 * k)
        cream_t = B.oval(F, x + 3 * k, y + 9 * k, 20 * k, 12.5 * k)          # mento e mascella
    with c.under("guance"):
        ch = B.spikes(F, x, y, 23.5 * k, 21 * k, [176, 196, 216], [7.5 * k, 9 * k, 7.5 * k], hw=10, curl=-18, mirror=False)
        cheeks = B.oval(F, x - 2 * k, y + 4 * k, 25 * k, 17 * k)
        cream_g = B.oval(F, x - 12 * k, y + 7 * k, 11 * k, 9 * k) | (ch & (F.Y > y + 2 * k))
    with c.under("muso"):
        muz = B.oval(F, x + 19 * k, y + 5.5 * k, 14 * k, 8 * k, ang=-6)
        cream_m = B.oval(F, x + 15 * k, y + 7 * k, 8 * k, 8 * k) | (muz & (F.Y > y + 4 * k))
        stripe = B.poly(F, [(x + 1 * k, y - 9 * k), (x + 9 * k, y - 9 * k), (x + 30 * k, y + 1 * k), (x + 30 * k, y + 4 * k),
                            (x + 6 * k, y + 2 * k)])
    hm = sk | ch | top | muz | cheeks
    cream = (cream_t | cream_g | cream_m) & ~stripe
    with c.under("testa"):
        B.layer(F, hm, [(None, "fur"), (cream & hm, "cream"), (tuft, "cream", -0.3)], blur=9 * k)
    c.hm = hm


def _naso_34(c, F, e, o):
    x, y, k = _head_xy(c)
    nx, ny = x + 31 * k, y + 2.5 * k
    with c.under("naso"):
        nm = B.oval(F, nx, ny, 5 * k, 3.8 * k) | B.poly(F, [(nx - 4.4 * k, ny - 1 * k), (nx + 4 * k, ny - 1 * k), (nx - 0.5 * k, ny + 4.2 * k)])
        B.layer(F, nm, [(None, "dark")], v=np.clip(0.9 - (F.Y - (ny - 3.2 * k)) / (8 * k), 0, 1), fur=False)
        B.dot(F, nx - 2.4 * k, ny - 2.2 * k, F.P["white"][2], max(1, int(round(1.5 * k))))


def _bocca_34(c, F, e, o):
    x, y, k = _head_xy(c)
    talk = _apertura(e, o)
    with c.under("bocca"), _con_denti(F, k, talk, e):
        L34.mouth_34(F, x, y, k, talk)


# Occhi di 3/4 (7/12, stessa regola del profilo): gli occhi stanno alla RADICE del muso; il muso è il piano più
# vicino e copre l'angolo dell'occhio lontano (la linea del dorso del naso gli passa sopra); l'occhio vicino sta
# sopra il muso. (dx, dy) in unità testa dal centro del cranio, sq = quanto è stretto (scorcio).
EYE34 = {"vicino": (3.0, -4.5, 0.86), "lontano": (16.5, -5.5, 0.58)}
BROW34 = {"vicino": (0.0, 1.5), "lontano": (-3.0, 3.0)}      # sopracciglio rispetto all'occhio
EYE34_V1 = {"vicino": (L34.EYE_NEAR["dx"], -3.0, L34.EYE_NEAR["sq"]), "lontano": (L34.EYE_FAR["dx"], -3.0, L34.EYE_FAR["sq"])}


def _muz_34(F, x, y, k):
    return B.oval(F, x + 19 * k, y + 5.5 * k, 14 * k, 8 * k, ang=-6)


def _occhio_34(near, part):
    """part = 'occhio' o 'sopracciglio'. Il lato lontano resta dentro la sagoma della testa (gira dietro la fronte)
    e, con gli occhi nuovi, sta dietro il muso."""
    def f(c, F, e, o):
        x, y, k = _head_xy(c)
        modes = e.get("eyes", "open")
        modes = (modes, modes) if isinstance(modes, str) else modes
        br = e.get("brow", (0, 0, 0))
        e2 = dict(e, look=(0.55, e.get("look", (0, 0))[1]))
        lato = "vicino" if near else "lontano"
        v1 = o.get("occhio34_v1")
        dx, dy, sq = (EYE34_V1 if v1 else EYE34)[lato]
        cx, ey = x + dx * k, y + dy * k
        if part == "sopracciglio" and not v1:          # sull'arcata: un po' più giù e (il lontano) verso il centro
            bdx, bdy = BROW34[lato]
            cx, ey = cx + bdx * k, ey + bdy * k
        keep = (F.rgb.copy(), F.alpha.copy())
        esc = None
        if part == "occhio" and not near and not v1:
            with c.under("muso"):
                esc = _muz_34(F, x, y, k) | ~c.hm
        with c.under(f"{part} {lato}"), L34.squash(F, cx, sq):
            if part == "occhio":
                _occhio(F, cx, ey, k, -1 if near else 1, modes[0 if near else 1], e2, esc)
            else:
                B.brow(F, cx, ey, k, -1 if near else 1, br[0] + (0 if near else e.get("brow_r", 0)), br[1], br[2])
        out = ~c.hm if (not near or not v1) else np.zeros_like(c.hm)      # niente fuori dalla testa
        if not near and not v1:
            with c.under("muso"):
                muz = _muz_34(F, x, y, k)
            out = out | muz                                               # il muso sta davanti all'occhio lontano
        F.rgb[out], F.alpha[out] = keep[0][out], keep[1][out]
        if part == "occhio" and modes[0 if near else 1] not in ("happy", "closed"):
            # il riflesso del base può finire sotto il muso (scorcio): se non ne è rimasto nessuno, lo si rimette
            ch = (F.rgb != keep[0]).any(axis=2)
            ir = np.zeros_like(ch)
            for col in list(F.P["iris"]) + [F.P["dark"][0]]:
                ir |= (F.rgb == col).all(axis=2)
            vic = ir | np.roll(ir, 1, 0) | np.roll(ir, -1, 0) | np.roll(ir, 1, 1) | np.roll(ir, -1, 1)
            if not (ch & vic & (F.rgb == F.P["white"][2]).all(axis=2)).any():
                with c.under(f"{part} {lato}"), L34.squash(F, cx, sq):
                    _luce_occhio(F, cx, ey, k, -1 if near else 1, modes[0 if near else 1], e2, out, forza=True)
        if not near and not v1 and part == "occhio":
            # dorso del naso sopra l'occhio lontano: linea netta sopra l'occhio, piega morbida accanto
            changed = (F.rgb != keep[0]).any(axis=2)
            top = muz & ~np.roll(muz, 1, axis=0)
            near_eye = B._blur(changed.astype(np.float32), 2.5 * k) > 0.02
            crease = top & near_eye
            over = crease & (changed | np.roll(changed, 1, axis=0) | np.roll(changed, -1, axis=0))
            F.rgb[crease & ~over] = F.P["fur"][0]
            F.rgb[over] = F.P["ink"]
    return f


def _foulard_34(c, F, e, o):
    x, k = c.x, c.k
    y = c.g + NECK[1] * k
    with c.under("foulard"):
        band = B.poly(F, [(x - 14 * k, y - 4 * k), (x + 4 * k, y - 1.5 * k), (x + 17 * k, y - 4 * k), (x + 16 * k, y + 2.5 * k),
                          (x + 4 * k, y + 5 * k), (x - 13 * k, y + 2.5 * k)])
        band |= B.poly(F, np.vstack([B.bez([(x - 11 * k, y), (x - 2 * k, y + 10 * k), (x + 6 * k, y + 19 * k)], 8),
                                     B.bez([(x + 6 * k, y + 19 * k), (x + 12 * k, y + 10 * k), (x + 16 * k, y)], 8)]))
        B.layer(F, band, [(None, "red")], blur=4 * k, fur=False)
        B.line(F, [(x - 4 * k, y + 4.5 * k), (x + 6 * k, y + 13 * k)], max(1, 0.8 * k), F.P["red"][1])


# ---------------------------------------------------------------------------
# STRATI DA DIETRO (180): dal disegno base B.body_front(back=True), con braccia e gambe nuove
# niente faccia, niente crema sulla pancia, niente unghie (si vedono i talloni); coda DAVANTI al corpo
# ---------------------------------------------------------------------------
def _braccio_dietro(s):
    def f(c, F, e, o):
        nome = "braccio sinistro" if s < 0 else "braccio destro"
        arm = o.get(nome) or M.RIPOSO
        with c.under(nome), M.new_arms(turn=0.0):
            B.draw_arm(F, c.x, c.g, c.k, s, arm, pads=False)
    return f


def _corpo_dietro(c, F, e, o):
    """Pelle del corpo da dietro = busto + due gambe (giunti morbidi alle anche)."""
    x, g, k = c.x, c.g, c.k
    with c.under("busto"):
        m = B.oval(F, x, g - 62 * k, 19 * k, 20 * k) | B.oval(F, x, g - 46 * k, 23 * k, 17.5 * k)
        m |= B.oval(F, x, g - 75 * k, 20 * k, 8.5 * k)
    feet = np.zeros_like(m)
    for s in (-1, 1):
        with c.under("gamba sinistra" if s < 0 else "gamba destra"):
            ax = x + s * 12 * k
            m |= B.tube(F, [(x + s * 10 * k, g - 36 * k), (x + s * 12 * k, g - 21 * k), (ax, g - 9 * k)],
                        [10.5 * k, 9 * k, 7.6 * k])[0]
            feet |= B.oval(F, ax + s * 1 * k, g - 5 * k, 11 * k, 5.8 * k) & (c.Y0 < g)
    m |= feet
    m = (B._blur(B._blur(m.astype(np.float32), 3 * k), 3 * k) > 0.44) & (c.Y0 < g)
    with c.under("bacino"):
        m &= ~B.poly(F, [(x - 5 * k, g + 1), (x - 1 * k, g - 27 * k), (x + 1 * k, g - 27 * k), (x + 5 * k, g + 1)])
    with c.under("busto"):
        B.layer(F, m, [(None, "fur")], blur=8 * k)


_coda_dietro = _coda


def _orecchio_dietro(s):
    def f(c, F, e, o):
        x, y, k = _head_xy(c)
        with c.under("orecchio sinistro" if s < 0 else "orecchio destro"):
            B.ear(F, x + s * 14.5 * k, y - 13 * k, k, s, B.apertura(e.get("ears", 4), s), back=True)
    return f


def _testa_dietro(c, F, e, o):
    x, y, k = _head_xy(c)
    with c.under("testa"):
        sk = B.oval(F, x, y, 25 * k, 21 * k)
        ang = [-4, 16, 36]
        ln = [7.5 * k, 9 * k, 7.5 * k]
        ch = B.spikes(F, x, y, 25 * k, 21 * k, ang + [180 - a for a in ang], ln + ln, hw=10, curl=-18)
        top = B.spikes(F, x, y, 25 * k, 21 * k, [-108, -90, -72], [4.5 * k, 6.5 * k, 4.5 * k], hw=10, curl=-6)
        tuft = top & ~B.oval(F, x, y + 1 * k, 24 * k, 18.5 * k)
        hm = sk | ch | top | B.oval(F, x, y + 4 * k, 27 * k, 17 * k)
        B.layer(F, hm, [(None, "fur"), (tuft, "cream", -0.3)], blur=9 * k)
    c.hm = hm


def _foulard_dietro(c, F, e, o):
    x, k = c.x, c.k
    y = c.g + NECK[1] * k
    with c.under("foulard"):
        band = B.poly(F, [(x - 17 * k, y - 4 * k), (x, y - 1.5 * k), (x + 17 * k, y - 4 * k), (x + 16 * k, y + 2.5 * k),
                          (x, y + 5 * k), (x - 16 * k, y + 2.5 * k)])
        B.layer(F, band, [(None, "red")], blur=4 * k, fur=False)


def _nodo_dietro(c, F, e, o):
    with c.under("nodo"):
        B.bandana_knot(F, c.x, c.g + NECK[1] * c.k, c.k)


# ---------------------------------------------------------------------------
# STRATI DEL 3/4 DA DIETRO (135, muso a destra): sagoma del 3/4, profondità rovesciata
# ---------------------------------------------------------------------------
def _braccio_34dietro(near):
    def f(c, F, e, o):
        nome = "braccio vicino" if near else "braccio lontano"
        arm = o.get(nome) or (M.NEAR_RIPOSO if near else M.FAR_RIPOSO)
        # turn = -45: si vede il dorso delle zampe (da dietro i cuscinetti non si vedono)
        with c.under(nome), M.new_arms(turn=-45.0):
            if near:
                B.draw_arm(F, c.x - 2 * c.k, c.g, c.k, 1, arm)
            else:
                B.draw_arm(F, c.x + 4 * c.k, c.g, c.k, -1, arm, dim=-0.16)
    return f


# gambe da dietro: (x della gamba, larghezza) come il 3/4 ma la gamba a destra ora è la vicina (più larga)
TB_LEGS = ((-8, 0.9), (9.5, 1.0))


def _leg_34dietro(c, F, nome, i, leg):
    (lx, fw), s = TB_LEGS[i], (-1, 1)[i]
    with c.under(nome):
        H, Kn, A = G._t_leg(c.x, c.g, c.g, c.k, lx, fw, leg)
        tb = B.tube(F, [H, Kn, A], [10.5 * c.k * fw, 9 * c.k * fw, 7.6 * c.k * fw])[0]
        fm, fp, cl = G.foot_shape(F, A, c.k, s, leg.foot, "34", fw)
    return tb, fm & (c.Y0 < c.g)


def _gamba_lontana_34dietro(c, F, e, o):
    k, g = c.k, c.g
    tb, fm = _leg_34dietro(c, F, "gamba lontana", 0, o.get("gamba lontana") or G.STAND)
    fmask = (B._blur(B._blur((tb | fm).astype(np.float32), 3 * k), 3 * k) > 0.44) & (c.Y0 < g)
    with c.under("gamba lontana"):
        B.layer(F, fmask, [(None, "fur")], blur=6 * k, bias=-0.14)


def _busto_34dietro(c, F, e, o):
    """Pelle del busto da dietro = busto + gamba vicina (a destra). Niente crema: si vede la schiena."""
    x, g, k = c.x, c.g, c.k
    with c.under("busto"):
        m = B.oval(F, x + 1 * k, g - 62 * k, 17.5 * k, 20 * k) | B.oval(F, x + 2 * k, g - 46 * k, 21 * k, 17 * k)
        m |= B.oval(F, x, g - 75 * k, 17 * k, 8.5 * k)
    tb, fm = _leg_34dietro(c, F, "gamba vicina", 1, o.get("gamba vicina") or G.STAND)
    m |= tb | fm
    m = (B._blur(B._blur(m.astype(np.float32), 3 * k), 3 * k) > 0.44) & (c.Y0 < g)
    with c.under("busto"):
        B.layer(F, m, [(None, "fur")], blur=8 * k)


def _naso_34dietro(c, F, e, o):
    """Il naso sta dietro la punta del muso: se ne vede solo un pezzetto scuro."""
    x, y, k = _head_xy(c)
    nx, ny = x + 31 * k, y + 2.5 * k
    with c.under("naso"):
        nm = B.oval(F, nx, ny, 5 * k, 3.8 * k)
        B.layer(F, nm, [(None, "dark")], v=np.clip(0.7 - (F.Y - (ny - 3.2 * k)) / (8 * k), 0, 1), fur=False)


def _muso_34dietro(c, F, e, o):
    """Il muso sta DIETRO il cranio: spunta solo la punta, con il sotto color crema."""
    x, y, k = _head_xy(c)
    with c.under("muso"):
        muz = B.oval(F, x + 19 * k, y + 5.5 * k, 14 * k, 8 * k, ang=-6)
        cream = muz & (F.Y > y + 6 * k)
        B.layer(F, muz, [(None, "fur"), (cream, "cream", -0.1)], blur=6 * k, bias=-0.06)


def _orecchio_34dietro(near):
    """Da dietro si vede il dorso di tutte e due le orecchie. La vicina (a destra, sopra la nuca) è di scorcio,
    la lontana (verso la nuca a sinistra) si vede larga ma più scura."""
    def f(c, F, e, o):
        x, y, k = _head_xy(c)
        ea = e.get("ears", 4)
        with c.under("orecchio vicino" if near else "orecchio lontano"):
            if near:
                fx = x + L34.EAR_FAR["dx"] * k
                with L34.squash(F, fx, L34.EAR_FAR["sq"]):
                    B.ear(F, fx, y + L34.EAR_FAR["dy"] * k, k, 1, ea + L34.EAR_FAR["tilt"], back=True)
            else:
                nx = x + L34.EAR_NEAR["dx"] * k
                with L34.squash(F, nx, L34.EAR_NEAR["sq"]):
                    B.ear(F, nx, y + L34.EAR_NEAR["dy"] * k, k, -1, B.apertura(ea, -1) + L34.EAR_NEAR["tilt"], back=True, dim=-0.16)
    return f


def _testa_34dietro(c, F, e, o):
    """Pelle della testa vista da dietro: cranio, nuca, ciuffi delle guance ai due lati; crema solo sul ciuffo."""
    x, y, k = _head_xy(c)
    with c.under("testa"):
        sk = B.oval(F, x, y, 23.5 * k, 21 * k)
        top = B.spikes(F, x, y, 23.5 * k, 21 * k, [-114, -96, -78], [4.5 * k, 6.5 * k, 4.5 * k], hw=10, curl=-8, mirror=False)
        tuft = top & ~B.oval(F, x, y + 1 * k, 22.5 * k, 18.5 * k)
    with c.under("guance"):
        ch = B.spikes(F, x, y, 23.5 * k, 21 * k, [176, 196, 216], [7.5 * k, 9 * k, 7.5 * k], hw=10, curl=-18, mirror=False)
        ch |= B.spikes(F, x, y, 23.5 * k, 21 * k, [8, 28], [6.5 * k, 7.5 * k], hw=10, curl=18, mirror=False)
        cheeks = B.oval(F, x - 2 * k, y + 4 * k, 25 * k, 17 * k)
    hm = sk | ch | top | cheeks
    with c.under("testa"):
        B.layer(F, hm, [(None, "fur"), (tuft, "cream", -0.3)], blur=9 * k)
    c.hm = hm


def _foulard_34dietro(c, F, e, o):
    x, k = c.x, c.k
    y = c.g + NECK[1] * k
    with c.under("foulard"):
        band = B.poly(F, [(x - 14 * k, y - 4 * k), (x + 4 * k, y - 1.5 * k), (x + 17 * k, y - 4 * k), (x + 16 * k, y + 2.5 * k),
                          (x + 4 * k, y + 5 * k), (x - 13 * k, y + 2.5 * k)])
        B.layer(F, band, [(None, "red")], blur=4 * k, fur=False)


def _nodo_34dietro(c, F, e, o):
    with c.under("nodo"):
        B.bandana_knot(F, c.x - 8 * c.k, c.g + NECK[1] * c.k, c.k * 0.92)



# ---------------------------------------------------------------------------
# STRATI DA DAVANTI (0): da lupo_gambe.body_front in piedi + testa del disegno base, divisa in piani
# (sinistra/destra = dello schermo)
# ---------------------------------------------------------------------------
def _corpo_davanti(c, F, e, o):
    """Pelle del corpo = busto + due gambe (giunti morbidi alle anche), pancia crema, unghie per ogni piede."""
    x, g, k = c.x, c.g, c.k
    with c.under("busto"):
        m = B.oval(F, x, g - 62 * k, 19 * k, 20 * k) | B.oval(F, x, g - 46 * k, 23 * k, 17.5 * k)
        m |= B.oval(F, x, g - 75 * k, 20 * k, 8.5 * k)
        belly = B.oval(F, x, g - 48 * k, 16 * k, 20 * k) | B.oval(F, x, g - 70 * k, 12 * k, 7 * k)
    feet = np.zeros_like(m)
    claws = []
    for s_, nome in ((-1, "gamba sinistra"), (1, "gamba destra")):
        leg = o.get(nome) or G.STAND
        with c.under(nome):
            H, Kn, A_ = G._front_leg(x, g, g, k, s_, leg)
            m |= B.tube(F, [H, Kn, A_], [10.5 * k, 9 * k, 7.6 * k])[0]
            fm, fp, cl = G.foot_shape(F, A_, k, s_, leg.foot, "front")
        feet |= fm & (c.Y0 < g)
        claws.append((nome, cl))
    m |= feet
    m = (B._blur(B._blur(m.astype(np.float32), 3 * k), 3 * k) > 0.44) & (c.Y0 < g)
    with c.under("bacino"):
        m &= ~B.poly(F, [(x - 5 * k, g + 1), (x - 1 * k, g - 27 * k), (x + 1 * k, g - 27 * k), (x + 5 * k, g + 1)])
    with c.under("busto"):
        B.layer(F, m, [(None, "fur"), (belly & m, "cream")], blur=8 * k)
    for nome, cl in claws:
        with c.under(nome):
            G._claws(F, cl, k)


def _braccio_davanti(s_):
    def f(c, F, e, o):
        nome = "braccio sinistro" if s_ < 0 else "braccio destro"
        arm = o.get(nome) or M.RIPOSO
        with c.under(nome), M.new_arms(turn=0.0):
            B.draw_arm(F, c.x, c.g, c.k, s_, arm)
    return f


def _orecchio_davanti(s_):
    def f(c, F, e, o):
        x, y, k = _head_xy(c)
        with c.under("orecchio sinistro" if s_ < 0 else "orecchio destro"):
            B.ear(F, x + s_ * 14.5 * k, y - 13 * k, k, s_, B.apertura(e.get("ears", 4), s_))
    return f


def _testa_davanti(c, F, e, o):
    """Pelle della testa = cranio (testa) + guance (basette e guance crema) + muso (maschera crema e dorso blu)."""
    x, y, k = _head_xy(c)
    with c.under("testa"):
        sk = B.oval(F, x, y, 25 * k, 21 * k)
        top = B.spikes(F, x, y, 25 * k, 21 * k, [-108, -90, -72], [4.5 * k, 6.5 * k, 4.5 * k], hw=10, curl=-6)
        tuft = top & ~B.oval(F, x, y + 1 * k, 24 * k, 18.5 * k)
        wide = B.oval(F, x, y + 4 * k, 27 * k, 17 * k)
    with c.under("guance"):
        ang = [-4, 16, 36]
        ln = [7.5 * k, 9 * k, 7.5 * k]
        ch = B.spikes(F, x, y, 25 * k, 21 * k, ang + [180 - a for a in ang], ln + ln, hw=10, curl=-18)
        cream_g = (B.oval(F, x - 14 * k, y + 7 * k, 11.5 * k, 9 * k) | B.oval(F, x + 14 * k, y + 7 * k, 11.5 * k, 9 * k) |
                   (ch & (F.Y > y + 2 * k)))
    with c.under("muso"):
        cream_m = B.oval(F, x, y + 9 * k, 21.5 * k, 13 * k)
        stripe = B.poly(F, [(x - 5 * k, y - 9 * k), (x + 5 * k, y - 9 * k), (x + 3.2 * k, y + 1 * k), (x - 3.2 * k, y + 1 * k)])
    hm = sk | ch | top | wide
    cream = (cream_m | cream_g) & ~stripe
    with c.under("testa"):
        B.layer(F, hm, [(None, "fur"), (cream & hm, "cream"), (tuft, "cream", -0.3)], blur=9 * k)
    c.hm = hm


def _naso_davanti(c, F, e, o):
    x, y, k = _head_xy(c)
    with c.under("naso"):
        nm = B.oval(F, x, y + 5.4 * k, 5.4 * k, 3.8 * k) | B.poly(F, [(x - 4.6 * k, y + 4.2 * k), (x + 4.6 * k, y + 4.2 * k),
                                                                     (x, y + 9.6 * k)])
        B.layer(F, nm, [(None, "dark")], v=np.clip(0.9 - (F.Y - (y + 2.2 * k)) / (8 * k), 0, 1), fur=False)
        n1 = max(1, int(round(1.6 * k)))
        B.dot(F, x - 2.6 * k, y + 3.2 * k, F.P["white"][2], n1)
        B.dot(F, x - 2.6 * k + n1, y + 3.2 * k, F.P["white"][1], max(1, int(round(1.0 * k))))


def _bocca_davanti(c, F, e, o):
    x, y, k = _head_xy(c)
    talk = _apertura(e, o)
    kind = e.get("mouth", "smirk")
    if o.get("talk"):                                     # parla: mezza = "o", aperta = bocca grande
        kind = ("o", "laugh")[o["talk"] - 1] if kind not in ("shout", "laugh", "oh") or o["talk"] == 1 else kind
    with c.under("bocca"), _con_denti(F, k, talk, e):
        B.mouth(F, x, y + 9.4 * k, k, kind)


def _occhio_davanti(s_, part):
    def f(c, F, e, o):
        x, y, k = _head_xy(c)
        modes = e.get("eyes", "open")
        modes = (modes, modes) if isinstance(modes, str) else modes
        br = e.get("brow", (0, 0, 0))
        ex, ey = x + s_ * 10.5 * k, y - 2.5 * k
        lato = "sinistro" if s_ < 0 else "destro"
        with c.under(f"{part} {lato}"):
            if part == "occhio":
                _occhio(F, ex, ey, k, s_, modes[0 if s_ < 0 else 1], e)
            else:
                B.brow(F, ex, ey, k, s_, br[0] + (e.get("brow_r", 0) if s_ > 0 else 0), br[1], br[2])
    return f


def _foulard_davanti(c, F, e, o):
    with c.under("foulard"):
        B.bandana_front(F, c.x, c.g + NECK[1] * c.k, c.k)



# ---------------------------------------------------------------------------
# STRATI: (nome dello strato, pezzi che porta, funzione). Ordine = dietro -> davanti.
# ---------------------------------------------------------------------------
STRATI = {
    "profilo": [
        ("coda", ("coda", "coda2", "coda3"), _coda_profilo),
        ("braccio lontano", ("braccio lontano",), _braccio_profilo(False)),
        ("gamba lontana", ("gamba lontana",), _gamba_profilo(False)),
        ("busto", ("busto",), _busto_profilo),
        ("gamba vicina", ("gamba vicina",), _gamba_profilo(True)),
        ("orecchio lontano", ("orecchio lontano",), _orecchio_lontano_profilo),
        ("orecchio vicino", ("orecchio vicino",), _orecchio_vicino_profilo),
        ("pelle della testa", ("testa", "guance", "muso"), _testa_profilo),
        ("naso", ("naso",), _naso_profilo),
        ("bocca", ("bocca",), _bocca_profilo),
        ("occhio", ("occhio",), _occhio_profilo),
        ("sopracciglio", ("sopracciglio",), _sopracciglio_profilo),
        ("foulard", ("foulard",), _foulard_profilo),
        ("nodo", ("nodo",), _nodo_profilo),
        ("braccio vicino", ("braccio vicino",), _braccio_profilo(True)),
    ],
    "34": [
        ("coda", ("coda", "coda2", "coda3"), _coda_34),
        ("braccio lontano", ("braccio lontano",), _braccio_34(False)),
        ("gamba lontana", ("gamba lontana",), _gamba_lontana_34),
        ("pelle del busto", ("busto", "gamba vicina"), _busto_34),
        ("orecchio lontano", ("orecchio lontano",), _orecchio_34(False)),
        ("orecchio vicino", ("orecchio vicino",), _orecchio_34(True)),
        ("pelle della testa", ("testa", "guance", "muso"), _testa_34),
        ("naso", ("naso",), _naso_34),
        ("bocca", ("bocca",), _bocca_34),
        ("occhio vicino", ("occhio vicino",), _occhio_34(True, "occhio")),
        ("sopracciglio vicino", ("sopracciglio vicino",), _occhio_34(True, "sopracciglio")),
        ("occhio lontano", ("occhio lontano",), _occhio_34(False, "occhio")),
        ("sopracciglio lontano", ("sopracciglio lontano",), _occhio_34(False, "sopracciglio")),
        ("foulard", ("foulard",), _foulard_34),
        ("braccio vicino", ("braccio vicino",), _braccio_34(True)),
    ],
    # ordine come B.body_front(back=True): corpo, braccia, coda (davanti), testa, foulard e nodo
    "dietro": [
        ("pelle del corpo", ("busto", "gamba sinistra", "gamba destra"), _corpo_dietro),
        ("braccio sinistro", ("braccio sinistro",), _braccio_dietro(-1)),
        ("braccio destro", ("braccio destro",), _braccio_dietro(1)),
        ("coda", ("coda", "coda2", "coda3"), _coda_dietro),
        ("orecchio sinistro", ("orecchio sinistro",), _orecchio_dietro(-1)),
        ("orecchio destro", ("orecchio destro",), _orecchio_dietro(1)),
        ("pelle della testa", ("testa",), _testa_dietro),
        ("foulard", ("foulard",), _foulard_dietro),
        ("nodo", ("nodo",), _nodo_dietro),
    ],
    # ordine come lupo_gambe.body_front: coda, corpo, braccia, testa (orecchie, pelle, naso, bocca, occhi), foulard
    "davanti": [
        ("coda", ("coda", "coda2", "coda3"), _coda),
        ("pelle del corpo", ("busto", "gamba sinistra", "gamba destra"), _corpo_davanti),
        ("braccio sinistro", ("braccio sinistro",), _braccio_davanti(-1)),
        ("braccio destro", ("braccio destro",), _braccio_davanti(1)),
        ("orecchio sinistro", ("orecchio sinistro",), _orecchio_davanti(-1)),
        ("orecchio destro", ("orecchio destro",), _orecchio_davanti(1)),
        ("pelle della testa", ("testa", "guance", "muso"), _testa_davanti),
        ("naso", ("naso",), _naso_davanti),
        ("bocca", ("bocca",), _bocca_davanti),
        ("occhio sinistro", ("occhio sinistro",), _occhio_davanti(-1, "occhio")),
        ("sopracciglio sinistro", ("sopracciglio sinistro",), _occhio_davanti(-1, "sopracciglio")),
        ("occhio destro", ("occhio destro",), _occhio_davanti(1, "occhio")),
        ("sopracciglio destro", ("sopracciglio destro",), _occhio_davanti(1, "sopracciglio")),
        ("foulard", ("foulard",), _foulard_davanti),
    ],
    "34dietro": [
        ("braccio lontano", ("braccio lontano",), _braccio_34dietro(False)),
        ("gamba lontana", ("gamba lontana",), _gamba_lontana_34dietro),
        ("pelle del busto", ("busto", "gamba vicina"), _busto_34dietro),
        ("coda", ("coda", "coda2", "coda3"), _coda_34),
        ("naso", ("naso",), _naso_34dietro),
        ("muso", ("muso",), _muso_34dietro),
        ("orecchio lontano", ("orecchio lontano",), _orecchio_34dietro(False)),
        ("orecchio vicino", ("orecchio vicino",), _orecchio_34dietro(True)),
        ("pelle della testa", ("testa", "guance"), _testa_34dietro),
        ("foulard", ("foulard",), _foulard_34dietro),
        ("nodo", ("nodo",), _nodo_34dietro),
        ("braccio vicino", ("braccio vicino",), _braccio_34dietro(True)),
    ],
}


# ---------------------------------------------------------------------------
# ESPRESSIONI DI ALEX (7/12, dal carattere: characters/ALEX_CARATTERE.md). Si aggiungono a quelle del disegno base
# (B.EXPR): draw(..., expr="capisci"). brow = (alzata, inclinazione, arco), brow_r = alzata in più del sopracciglio
# destro (davanti) / lontano (3/4): serve alle facce "a due sentimenti".
# ---------------------------------------------------------------------------
EXPR_ALEX = {
    # la sua faccia tipica: sguardo dall'alto, palpebre a metà, un sopracciglio su, mezzo sorriso storto
    "capisci":       dict(eyes="open", lid=0.46, slant=0.9, look=(0.2, 0.1), brow=(-0.5, 2.0, 1), brow_r=5,
                          mouth="smirk", ears=6),
    # indignazione teatrale: occhi sgranati, sopracciglia giù al centro, bocca aperta con i denti sopra e sotto
    "ma che fai":    dict(eyes="wide", look=(0, 0.1), brow=(1, 3.6, 0), brow_r=0, mouth="shout", ears=30),
    # lo odio / lo amo: un sopracciglio arrabbiato e uno alzato, occhi stretti, ma il sorrisetto resta
    "odio amo":      dict(eyes="open", lid=0.34, slant=1.3, look=(-0.3, 0), brow=(-2, 3.2, 0), brow_r=7,
                          mouth="smirk", ears=18),
    # il sorriso vero che gli scappa: occhi felici, sopracciglia morbide, orecchie rilassate
    "sorriso vero":  dict(eyes="happy", brow=(2, -0.8, 2), brow_r=0, mouth="smile", ears=-4),
}


def draw(F, x, g, k, view="profilo", posa=None, expr="sicuro", opzioni=None, solo=None, specchio=False):
    """Disegna Alex nella vista `view` ("profilo", "34", "dietro", "34dietro").
    specchio=True: il lupo girato dall'altra parte (coordinate ribaltate attorno a x: luce sempre da sinistra).
    posa = {pezzo: (dx, dy, gradi)} (unità del disegno, gradi + = senso orario attorno al perno; i figli seguono).
    opzioni = {"braccio vicino": M.Arm, "gamba lontana": G.Leg, "talk": 0..2} (pose interne di braccia e gambe).
    solo = insieme di nomi di strati da dipingere (gli altri si saltano): serve al foglio "esploso".
    Restituisce il Ctx (perni con la posa: ctx.perno(nome))."""
    e = (EXPR_ALEX.get(expr) or B.EXPR[expr]) if isinstance(expr, str) else expr
    c = Ctx(F, x, g, k, view, posa, specchio)
    o = opzioni or {}
    try:
        for nome, _, fn in STRATI[view]:
            if solo is None or nome in solo:
                fn(c, F, e, o)
    finally:
        F.X, F.Y = c.X0, c.Y0
    return c


def figli(view):
    out = {}
    for n, (p, _) in GERARCHIA[view].items():
        out.setdefault(p, []).append(n)
    return out


def albero(view, nome="corpo", pre=""):
    """Gerarchia come testo (per la scheda)."""
    righe = [pre + nome]
    for f in figli(view).get(nome, []):
        righe += albero(view, f, pre + "  ")
    return righe


# ---------------------------------------------------------------------------
# foglio
# ---------------------------------------------------------------------------
POSE_PROVA = {
    "testa giu": {"testa": (0, 0, 12)},
    "muso piu corto": {"muso": (-3, 0, 0)},
    "orecchie": {"orecchio vicino": (0, 0, -25), "orecchio lontano": (0, 0, -20)},
    "busto avanti": {"busto": (0, 0, 10), "coda": (0, 0, -15)},
}
ESPLOSO = {
    "profilo": {"coda": (-14, 6, 0), "braccio lontano": (-4, 4, 0), "gamba lontana": (12, 0, 0),
                "gamba vicina": (-8, 0, 0), "busto": (0, -10, 0), "braccio vicino": (14, 6, 0), "foulard": (0, 6, 0), "nodo": (-8, 2, 0),
                "testa": (0, -12, 0), "orecchio lontano": (6, -10, 0), "orecchio vicino": (-6, -10, 0),
                "guance": (-14, 10, 0), "muso": (26, 6, 0), "naso": (6, -4, 0), "bocca": (2, 8, 0),
                "occhio": (0, -2, 0), "sopracciglio": (-2, -8, 0)},
    "34": {"coda": (-14, 6, 0), "braccio lontano": (8, 4, 0), "gamba lontana": (12, 0, 0),
           "gamba vicina": (-10, 0, 0), "busto": (0, -10, 0), "braccio vicino": (-14, 6, 0), "foulard": (0, 6, 0),
           "testa": (0, -12, 0), "orecchio lontano": (6, -10, 0), "orecchio vicino": (-6, -10, 0),
           "guance": (-16, 10, 0), "muso": (26, 6, 0), "naso": (6, -4, 0), "bocca": (0, 8, 0),
           "occhio vicino": (-2, -2, 0), "sopracciglio vicino": (-2, -8, 0), "occhio lontano": (4, -2, 0),
           "sopracciglio lontano": (4, -8, 0)},
}


def _mark(rgb, p, color, r=1):
    h, w = rgb.shape[:2]
    x, y = int(round(p[0])), int(round(p[1]))
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if abs(dx) + abs(dy) <= r and 0 <= x + dx < w and 0 <= y + dy < h:
                rgb[y + dy, x + dx] = color


def _segment(rgb, a, b, color):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n + 1):
        t = i / max(n, 1)
        _mark(rgb, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), color, 0)


def sheet(path="output/alex/02_gerarchia.png"):
    import os
    from PIL import Image
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    INK, SOFT, RED, BLU = (60, 50, 44), (130, 110, 96), (200, 30, 30), (40, 120, 200)
    rows = []
    for view, title in (("profilo", "PROFILO 90"), ("34", "3/4 45")):
        W, Hh, g = 150, 240, 228
        cells = []
        # 1) a riposo con perni e gerarchia
        F = B.Fig(W, Hh, P)
        c = draw(F, 75, g, 1.0, view)
        for n, (par, _) in GERARCHIA[view].items():
            if par is not None:
                _segment(F.rgb, c.perno(n), c.perno(par), BLU)
        for n in GERARCHIA[view]:
            _mark(F.rgb, c.perno(n), RED, 1)
        cells.append((F.rgb, "PERNI E GERARCHIA"))
        # 2) esploso: ogni pezzo allontanato dal genitore, strati in ordine
        F = B.Fig(W, Hh, P)
        draw(F, 70, g, 1.0, view, posa=ESPLOSO[view])
        cells.append((F.rgb, "ESPLOSO"))
        # 3) pose di prova
        for name, posa in POSE_PROVA.items():
            F = B.Fig(W, Hh, P)
            draw(F, 75, g, 1.0, view, posa=posa)
            cells.append((F.rgb, name.upper()))
        strip = np.concatenate([np.concatenate([np.full((14, W, 3), B.px.hx(B.BG), np.uint8), r], axis=0)
                                for r, _ in cells], axis=1)
        for i, (_, lab) in enumerate(cells):
            D.text(strip, i * W + W // 2, 4, lab, SOFT, outline=None, shadow=False, align="center")
        head = np.full((14, strip.shape[1], 3), B.px.hx(B.BG), np.uint8)
        D.text(head, 4, 4, f"ALEX DONGHI - {title}: {len(STRATI[view])} STRATI, {len(GERARCHIA[view])} PEZZI",
               INK, outline=None, shadow=False)
        rows += [head, strip]
    sh = np.concatenate(rows, axis=0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(sh).resize((sh.shape[1] * 3, sh.shape[0] * 3), Image.NEAREST).save(path)
    print(" ", path)


DIETRO = (("dietro", False, "DIETRO (180)"), ("34dietro", True, "3/4 DA DIETRO (225)"),
          ("profilo", True, "PROFILO, ALTRO LATO (270)"))


def sheet_dietro(path="output/alex/03_viste_dietro.png"):
    """Le tre pose viste da dietro: dietro, 3/4 da dietro e profilo dall'altro lato (muso a sinistra)."""
    import os
    from PIL import Image
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    INK, SOFT = (60, 50, 44), (130, 110, 96)
    W, Hh, g = 150, 236, 226
    cells = []
    for view, sp, lab in DIETRO:
        F = B.Fig(W, Hh, P)
        draw(F, 75, g, 1.0, view, specchio=sp)
        D.text(F.rgb, W // 2, 12, lab, SOFT, outline=None, shadow=False, align="center")
        cells.append(F.rgb)
    sh = np.concatenate(cells, axis=1)
    D.text(sh, 4, 2, "ALEX DONGHI - VISTE DA DIETRO", INK, outline=None, shadow=False)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(sh).resize((sh.shape[1] * 4, sh.shape[0] * 4), Image.NEAREST).save(path)
    print(" ", path)


GIRO = (("davanti", False, "DAVANTI"), ("34", False, "3/4"), ("profilo", False, "PROFILO"),
        ("dietro", False, "DIETRO"), ("34dietro", True, "3/4 DIETRO"), ("profilo", True, "ALTRO LATO"))
CODE = (("riposo", {}), ("su", {"coda": (0, 0, 14), "coda2": (0, 0, 12), "coda3": (0, 0, 10)}),
        ("giu", {"coda": (0, 0, -22), "coda2": (0, 0, -16), "coda3": (0, 0, -10)}),
        ("a esse", {"coda2": (0, 0, -24), "coda3": (0, 0, 40)}))


def sheet_davanti_coda(path="output/alex/06_davanti_e_coda.png"):
    """Riga 1: Alex nelle 6 viste a strati (davanti compreso). Riga 2: la coda a segmenti (coda, coda2, coda3)
    piegata in 4 modi, di profilo e davanti."""
    import os
    from PIL import Image
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    INK, SOFT = (60, 50, 44), (130, 110, 96)
    W, Hh, g = 130, 226, 216
    row1 = []
    for view, sp, lab in GIRO:
        F = B.Fig(W, Hh, P)
        draw(F, 65, g, 0.92, view, specchio=sp)
        D.text(F.rgb, W // 2, 4, lab, SOFT, outline=None, shadow=False, align="center")
        row1.append(F.rgb)
    row2 = []
    for view, x in (("profilo", 78), ("davanti", 62)):
        for name, posa in CODE:
            F = B.Fig(W - 12, Hh - 46, P)
            draw(F, x - 2, g - 46, 0.7, view, posa=posa)
            D.text(F.rgb, (W - 12) // 2, 4, ("CODA " + name).upper(), SOFT, outline=None, shadow=False, align="center")
            row2.append(F.rgb)
    r1 = np.concatenate(row1, axis=1)
    r2 = np.concatenate(row2, axis=1)
    Wt = max(r1.shape[1], r2.shape[1])
    pad = lambda r: np.pad(r, ((0, 0), (0, Wt - r.shape[1]), (0, 0)), mode="edge")
    head = np.full((14, Wt, 3), B.px.hx(B.BG), np.uint8)
    D.text(head, 4, 4, "ALEX DONGHI - 6 VISTE A STRATI", INK, outline=None, shadow=False)
    head2 = head.copy()
    head2[:] = B.px.hx(B.BG)
    D.text(head2, 4, 4, "CODA A SEGMENTI (CODA, CODA2, CODA3): PROFILO E DAVANTI", INK, outline=None, shadow=False)
    sh = np.concatenate([head, pad(r1), head2, pad(r2)], axis=0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(sh).resize((sh.shape[1] * 3, sh.shape[0] * 3), Image.NEAREST).save(path)
    print(" ", path)


FACCE = (("sicuro", "SICURO (PRIMA)"), ("capisci", "CAPISCI?"), ("ma che fai", "MA CHE FAI?!"),
         ("odio amo", "LO ODIO / LO AMO"), ("sorriso vero", "SORRISO VERO"))


def sheet_espressioni(path="output/alex/09_espressioni_denti.png"):
    """Le espressioni del carattere nelle tre viste (davanti, 3/4, profilo) + la bocca che parla con i denti."""
    import os
    from PIL import Image
    from engine.gfx import draw as D
    P = B.palette("notte", eyes="verde")
    INK, SOFT = (60, 50, 44), (130, 110, 96)
    k, CW, CH = 1.7, 150, 128
    xs = {"davanti": 75, "34": 58, "profilo": 56}
    def busto(view, expr, talk=0):
        F = B.Fig(CW, 260, P)
        draw(F, xs[view], 250, k, view, expr=expr, opzioni={"talk": talk} if talk else None)
        return F.rgb[:CH]
    def lab(img, t):
        strip = np.full((12, img.shape[1], 3), B.px.hx(B.BG), np.uint8)
        if t:
            D.text(strip, CW // 2, 3, t, SOFT, outline=None, shadow=False, align="center")
        return np.concatenate([strip, img], axis=0)
    rows = []
    for ex, t in FACCE:
        rows.append(np.concatenate([lab(busto(v, ex), t if v == "davanti" else "") for v in xs], axis=1))
    grid = np.concatenate(rows, axis=0)
    p2 = np.concatenate([np.concatenate([lab(busto(v, "sicuro", tk), ("MEZZA APERTA", "TUTTA APERTA")[tk - 1]
                                             if v == "davanti" else "") for v in xs], axis=1) for tk in (1, 2)], axis=0)
    head = np.full((14, grid.shape[1], 3), B.px.hx(B.BG), np.uint8)
    D.text(head, 4, 4, "ALEX - ESPRESSIONI DEL CARATTERE (DAVANTI, 3/4, PROFILO)", INK, outline=None, shadow=False)
    head2 = head.copy(); head2[:] = B.px.hx(B.BG)
    D.text(head2, 4, 4, "MENTRE PARLA: DENTI DA LUPO SMUSSATI (MEZZA E TUTTA APERTA)", INK, outline=None, shadow=False)
    sh = np.concatenate([head, grid, head2, p2], axis=0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(sh).resize((sh.shape[1] * 3, sh.shape[0] * 3), Image.NEAREST).save(path)
    print(" ", path)


if __name__ == "__main__":
    for v in VISTE:
        print(f"\n{v}")
        print("\n".join(albero(v)))
    sheet()
    sheet_dietro()
    sheet_davanti_coda()
    sheet_espressioni()
