"""LUCE per le scene di carta: pittura a rilievo (le forme prendono volume) e raggio che esce dal buio. Nato per Caravaggio.
- Rilievo: si dipinge a pezzi; ogni pezzo si gonfia e riceve la luce da una direzione. Dà la versione piatta e quella in chiaroscuro.
- raggio(): mappa di luce sullo schermo (0..1) di un fascio che parte da un punto e mira a un altro.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from serie.artisti import palco as P

Y, X = np.mgrid[:P.H, :P.W].astype(np.float32)


def _sfoca(a, r):
    """Sfocatura morbida in virgola mobile (3 medie mobili), senza gradini."""
    r = max(1, int(r))
    for asse in (0, 1) * 3:
        n = a.shape[asse]
        q = np.pad(a, [(r + 1, r) if k == asse else (0, 0) for k in (0, 1)], "constant")
        c = np.cumsum(q, asse, dtype=np.float64)
        a = ((c[2 * r + 1:] - c[:n]) if asse == 0 else (c[:, 2 * r + 1:] - c[:, :n])).astype(np.float32) / (2 * r + 1)
    return a


class Rilievo:
    """Tela w x h unità su cui si posano pezzi di forma; luce = direzione da cui arriva (x, y in basso, z verso chi guarda)."""

    def __init__(self, w, h, luce=(-.74, -.5, .46), ambiente=.035):
        self.w, self.h, self.s = w, h, P.S
        n = (int(h * self.s), int(w * self.s))
        self.piatto, self.lit, self.al = np.zeros((*n, 3), np.float32), np.zeros((*n, 3), np.float32), np.zeros(n, np.float32)
        self.L, self.amb = np.array(luce) / np.linalg.norm(luce), ambiente

    def _maschera(self, pts, buchi=()):
        im = Image.new("L", (self.al.shape[1], self.al.shape[0]), 0)
        d = ImageDraw.Draw(im)
        d.polygon([(x * self.s, y * self.s) for x, y in pts], fill=255)
        return np.asarray(im.filter(ImageFilter.GaussianBlur(1)), np.float32) / 255

    def pezzo(self, pts, col, gonfio=4., forza=4.2, getta=0., lucido=0., pieghe=None, ink=True):
        """Forma piena. gonfio = quanto è largo il bordo tondo; getta = ombra portata sui pezzi sotto; pieghe(x, y) = altezza in più."""
        col = np.array(Image.new("RGB", (1, 1), col).getpixel((0, 0)), np.float32)
        m = self._maschera(pts)
        ys, xs = np.nonzero(m > .01)
        g = int(gonfio * self.s)
        y0, y1, x0, x1 = max(0, ys.min() - 3), ys.max() + 4, max(0, xs.min() - 3), xs.max() + 4
        q = m[y0:y1, x0:x1]
        if getta:                                          # l'ombra cade dalla parte opposta alla luce
            dx, dy = int(-self.L[0] * getta * self.s), int(-self.L[1] * getta * self.s)
            om = np.zeros_like(m)
            a, b = m.shape
            om[max(0, dy):a + min(0, dy), max(0, dx):b + min(0, dx)] = m[max(0, -dy):a - max(0, dy), max(0, -dx):b - max(0, dx)]
            self.lit *= 1 - .86 * _sfoca(om, getta * self.s * .3)[..., None]
        h = _sfoca(q, g * .5) * g * forza * .5
        if pieghe is not None:
            yy, xx = np.mgrid[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] / self.s
            h = h + pieghe(xx, yy) * self.s
        gy, gx = np.gradient(h)
        nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
        dif = np.clip((-gx * self.L[0] - gy * self.L[1] + self.L[2]) * nz, 0, 1)
        k = self.amb + 1.18 * np.clip((dif - .16) / .84, 0, 1) ** 1.25
        luce = col * k[..., None] * np.array((1.06, .98, .84)) + (lucido * dif ** 14)[..., None] * np.array((255, 238, 200))
        for tela, c in ((self.piatto, col * (1 - .12 * (q < .5))[..., None]), (self.lit, luce)):
            p = tela[y0:y1, x0:x1]
            p[:] = p * (1 - q[..., None]) + c * q[..., None]
        if ink:
            self.linea(list(pts) + [pts[0]], "#2a1a14", .45, solo="piatto")
        self.al = np.maximum(self.al, m)

    def linea(self, pts, col, sp=.4, solo=None, op=1., fuori=False):
        im = Image.new("L", (self.al.shape[1], self.al.shape[0]), 0)
        ImageDraw.Draw(im).line([(x * self.s, y * self.s) for x, y in pts], fill=255, width=max(1, int(sp * self.s)), joint="curve")
        m = np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255 * op
        if fuori:                                          # linea nell'aria, oltre le forme
            self.al = np.maximum(self.al, m[..., 0])
        c = np.array(Image.new("RGB", (1, 1), col).getpixel((0, 0)), np.float32)
        for nome in ("piatto", "lit"):
            if solo in (None, nome):
                t = getattr(self, nome)
                setattr(self, nome, t * (1 - m) + (c if nome == "piatto" or solo or fuori else c * np.clip(t.max(-1, keepdims=True) / 190, .1, 1)) * m)

    def tex(self, quale="lit", al=None):
        a = getattr(self, quale)
        return P.Tex(Image.fromarray(np.dstack([a, (self.al if al is None else al) * 255]).clip(0, 255).astype(np.uint8), "RGBA"), self.w, self.h)


def raggio(da, a, largo, morbido=.35):
    """Fascio dal punto `da` (anche fuori schermo) verso `a`; largo = mezza apertura in gradi. Restituisce la mappa 0..1."""
    d0 = math.atan2(a[1] - da[1], a[0] - da[0])
    ang = np.arctan2(Y - da[1], X - da[0]) - d0
    ang = np.abs((ang + np.pi) % (2 * np.pi) - np.pi)
    lg = math.radians(max(.05, largo))
    u = np.clip((lg - ang) / (lg * morbido), 0, 1)
    dist = np.hypot(X - da[0], Y - da[1]) / max(1, math.hypot(a[0] - da[0], a[1] - da[1]))
    return u * u * (3 - 2 * u) * np.clip(1.75 - .62 * dist, 0, 1.12) * np.clip(1.55 - np.maximum(0, dist - .86) * 1.9, .3, 1)


# ------------------------------------------------------------------------------------------- scene a lume di lampada
from serie.artisti.scena import FPS, Scena, alex  # noqa: E402  (scena non usa questo modulo)

_LEGNI = {}


def tavolo_scuro(w=1000, h=1000):
    """Il tavolo dell'episodio di Caravaggio: lo stesso legno, molto più scuro."""
    if (w, h) not in _LEGNI:
        t = P.legno(w, h)
        for a in t.liv:
            a[..., :3] *= np.array((.62, .52, .5))
        _LEGNI[w, h] = t
    return _LEGNI[w, h]


class Buia(Scena):
    """Scena con la sua luce: di base una lampada calda al centro. lampada(t) = (penombra, forza, x, y, raggio) sullo schermo.
    lama(t) = None o (da, a, apertura, forza) per un raggio; davanti() = cose di carta davanti ad Alex."""

    def lampada(self, t):
        return .4, .74, 180, 262, 1.

    def tinta(self, t):                                       # colore della luce
        return np.array((1.08, .99, .84))

    def lama(self, t, cam):
        return None

    def luce(self, t, cam):
        p, f, x, y, r = self.lampada(t)
        f *= 1 + .02 * math.sin(t * 9) + .015 * math.sin(t * 23)              # la fiamma non sta mai ferma
        L = p + f * np.exp(-(((X - x) / (205 * r)) ** 2 + ((Y - y) / (250 * r)) ** 2))
        if P.OTTO:                                                            # 8-bit: luce piatta, senza sfumature
            L = np.full_like(L, p + f * .8)
        m = self.lama(t, cam)
        if m:
            m = raggio(*m[:3]) * m[3]
            L = L + m
        return L, m

    def scenario(self, t, C, fr, cam):
        raise NotImplementedError

    def davanti(self, t, C, fr, cam):
        return False

    def mondo(self, t, C):
        fr, cam = np.zeros((P.H, P.W, 3), np.float32), self.cam(t)
        fr[:] = np.linspace(.5, 1.1, P.H)[:, None, None] * np.array((52, 28, 36))
        self.scenario(t, C, fr, cam)
        L, m = self.luce(t, cam)
        fr *= L[..., None] * self.tinta(t)
        if m is not None:
            fr += (m * np.clip(1.05 - Y / 560, .1, 1))[..., None] * np.array((24, 17, 9))
        return fr, cam

    def disegna(self, i):
        fr0, t = super().disegna, i / FPS
        w, self.lupo = self.lupo, lambda _: None                              # Alex si disegna qui, con la luce della scena
        try:
            fr = fr0(i)
        finally:
            del self.lupo
        cam, a = self.cam(t), w(t)
        L = None
        if a:
            tinta = np.array(a.pop("tinta", (1, 1, 1)), np.float32)
            segno = np.empty((P.H, P.W, 3), np.uint8)
            segno[:] = (255, 0, 255)
            alex(segno, cam, i, **a)
            m = (segno != (255, 0, 255)).any(-1)
            if m.any():
                L, _ = self.luce(t, cam)
                k = min(1., .16 + .9 * float(np.median(L[m])))                # una luce sola per tutta la figura: il disegno resta pulito
                fr[m] = np.clip(segno[m] * k * tinta, 0, 255).astype(np.uint8)
        g = np.full((P.H, P.W, 3), -1e4, np.float32)
        f = fr.astype(np.float32)
        g[:] = f
        if self.davanti(t, self.C, g, cam) is not False:
            m = np.abs(g - f).max(-1) > .5
            if m.any():
                L = self.luce(t, cam)[0] if L is None else L
                g = g * L[..., None] * self.tinta(t)
                fr[m] = P.quantizza(g, self.tab)[m]
        return fr
