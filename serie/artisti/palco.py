"""PALCO POP-UP: un motore solo per tutte le scene della serie "Italian Artists Explained".

Un tavolo, dei fogli di carta e sagome ritagliate che si alzano quando la voce le nomina, come in un libro pop-up; una sola
camera virtuale ci vola sopra. Ogni scena è un elenco di cose con un istante d'inizio, quindi non serve costruire ambienti 3D.
Coordinate: x a destra, y verso chi guarda (sud), z in alto. Le texture sono dipinte una volta ad alta definizione e
ricampionate a ogni fotogramma sulla griglia nativa 360x640 (si riduce sempre, mai bitmap ingrandite).
"""
from __future__ import annotations

import functools
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from engine.gfx import arcade_font as AF
from engine.gfx.font import render_mask

W, H, FPS = 360, 640, 30
FOC = 620.0
S = 10                                               # pixel di texture per unità
_PY, _PX = np.mgrid[0:H, 0:W].astype(np.float32) + .5
_B = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47, (H // 4, W // 4)).astype(np.float32)


# ------------------------------------------------------------------------------------------- tempo
def liscio(u):
    u = min(1., max(0., u))
    return u * u * u * (u * (6 * u - 15) + 10)


def molla(u):
    """0 -> 1 con un rimbalzo: l'elemento scatta su e si assesta. u in secondi/durata."""
    if u <= 0:
        return 0.
    return 1 - math.exp(-5.5 * u) * math.cos(8.5 * u)


def chiavi(ks, t):
    """ks = [(t, v1, v2...)]: passaggi morbidi tra le chiavi."""
    if t <= ks[0][0]:
        return np.array(ks[0][1:], float)
    for a, b in zip(ks, ks[1:]):
        if t < b[0]:
            u = liscio((t - a[0]) / (b[0] - a[0]))
            return np.array(a[1:], float) * (1 - u) + np.array(b[1:], float) * u
    return np.array(ks[-1][1:], float)


# ------------------------------------------------------------------------------------------- texture
class Tex:
    """Immagine RGBA (premoltiplicata) con le sue versioni ridotte, grande w x h unità."""

    def __init__(self, im, w=None, h=None, s=S):
        self.w, self.h = w or im.width / s, h or im.height / s
        a = np.asarray(im.convert("RGBA"), np.float32)
        a = np.concatenate([a[..., :3] * a[..., 3:] / 255, a[..., 3:]], -1)
        self.dens = im.width / self.w
        self.liv = [a]
        while min(a.shape[:2]) > 8 and len(self.liv) < 7:
            a = a[:a.shape[0] // 2 * 2, :a.shape[1] // 2 * 2]
            a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
            self.liv.append(a)


class Carta:
    """Foglio su cui ritagliare una sagoma, in unità. `fine()` aggiunge il bordo di carta crema e lo spessore scuro."""

    def __init__(self, w, h, fondo=None, q=2):
        self.w, self.h, self.q = w, h, q              # q = quanto si dipinge più fitto della texture finale
        self.im = Image.new("RGBA", (int(w * S * self.q), int(h * S * self.q)), fondo or (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def _p(self, pts):
        return [(x * S * self.q, y * S * self.q) for x, y in pts]

    def poli(self, pts, col, ink="#2a1a14", sp=.5):
        p = self._p(pts)
        self.d.polygon(p, fill=col)
        if ink:
            self.d.line(p + p[:2], fill=ink, width=int(sp * S * self.q), joint="curve")

    def rett(self, x0, y0, x1, y1, col, **k):
        self.poli([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, **k)

    def ell(self, cx, cy, rx, ry, col, **k):
        self.poli([(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], col, **k)

    def linea(self, pts, col="#2a1a14", sp=.5):
        self.d.line(self._p(pts), fill=col, width=max(1, int(sp * S * self.q)), joint="curve")

    def testo(self, s, x, y, u=1., col="#3a2016", centro=False, font="sans"):
        """Scritta in pixel font: ogni pixel della lettera è grande u unità."""
        m = render_mask(s, font)[0]
        if centro:
            x -= m.shape[1] * u / 2
        for j, i in zip(*np.nonzero(m)):
            self.d.rectangle([(x + i * u) * S * self.q, (y + j * u) * S * self.q, (x + (i + 1) * u) * S * self.q - 1, (y + (j + 1) * u) * S * self.q - 1], fill=col)
        return m.shape[1] * u

    def titolo(self, s, x, y, u=.8, col="#8a2a1a", centro=False):
        """Scritta col font ARCADE dei titoli."""
        c, AF.CELL = AF.CELL, 4                         # caselle da 4: smussi e gambe delle lettere restano giusti
        try:
            m = AF.text_mask(s, spacing=3)
        finally:
            AF.CELL = c
        u = u / 4
        if centro:
            x -= m.shape[1] * u / 2
        for j, i in zip(*np.nonzero(m)):
            self.d.rectangle([(x + i * u) * S * self.q, (y + j * u) * S * self.q, (x + (i + 1) * u) * S * self.q - 1, (y + (j + 1) * u) * S * self.q - 1], fill=col)
        return m.shape[1] * u

    def piatta(self):
        return Tex(self.im.resize((int(self.w * S), int(self.h * S)), Image.BOX), self.w, self.h)

    def fine(self, bordo=1.2):
        im = self.im.resize((int(self.w * S), int(self.h * S)), Image.BOX)
        al = im.getchannel("A").point(lambda v: 255 if v > 60 else 0)
        al = al.filter(ImageFilter.GaussianBlur(bordo * S * .55)).point(lambda v: 255 if v > 14 else 0).filter(ImageFilter.GaussianBlur(1))
        fuori = al.filter(ImageFilter.MaxFilter(5))
        f = Image.new("RGBA", im.size, (60, 36, 26, 0))
        f.putalpha(fuori)
        f.paste(Image.new("RGBA", im.size, (250, 243, 222, 255)), (0, 0), al)
        f.alpha_composite(im)
        t = Tex(f, self.w, self.h)
        om = Image.new("RGBA", im.size, (24, 10, 20, 0))
        om.putalpha(fuori.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * .42)))
        t.ombra = Tex(om, self.w, self.h)
        return t


def pergamena(w, h, seme=1, chiaro=(244, 228, 190), scuro=(206, 172, 118)):
    """Carta antica: macchie morbide, fibre, bordi bruniti e un poco irregolari. Restituisce una Carta su cui scrivere."""
    r = np.random.default_rng(seme)
    ww, hh = int(w * S), int(h * S)
    m = np.zeros((hh, ww), np.float32)
    for n, a in ((9, .5), (3, .3), (.8, .2)):
        q = Image.fromarray(r.random((max(2, int(h / n)) + 2, max(2, int(w / n)) + 2)).astype(np.float32))
        m += np.asarray(q.resize((ww, hh), Image.BICUBIC)) * a
    x, y = np.arange(ww) / S, np.arange(hh) / S
    e = np.minimum(np.minimum(x, w - x)[None], np.minimum(y, h - y)[:, None])
    onda = (np.sin(x * 1.3)[None] + np.sin(y * 1.1 + 1)[:, None] + np.sin(x * .47 + 2)[None] + np.sin(y * .6)[:, None]) * .22
    k = np.clip((m - .3) * 1.1, 0, 1) * .45 + np.clip(1 - e / 5, 0, 1) ** 2 * .6
    col = np.array(chiaro) * (1 - k[..., None]) + np.array(scuro) * k[..., None]
    al = ((e + onda) > .9) * 255
    c = Carta(w, h, q=1)
    c.im = Image.fromarray(np.dstack([col, al]).clip(0, 255).astype(np.uint8), "RGBA")
    c.d = ImageDraw.Draw(c.im)
    return c


def legno(w, h):
    """Tavolo di legno scuro a doghe."""
    s = 3
    r = np.random.default_rng(4)
    ww, hh = int(w * s), int(h * s)
    X, Y = np.meshgrid(np.arange(ww) / s, np.arange(hh) / s)
    d = np.floor(X / 34)
    v = .5 + .18 * np.sin(X * 1.7 + 3 * np.sin(Y * .03 + d * 2) + d * 5) + .1 * np.sin(X * 4.1 + 2 * np.sin(Y * .05 + d)) + r.random((hh, ww)) * .08 + (d % 3) * .07
    v = np.where(X % 34 < .8, .05, v)[..., None].clip(0, 1)
    col = np.array((44, 24, 30)) * (1 - v) + np.array((112, 62, 46)) * v
    return Tex(Image.fromarray(col.astype(np.uint8)), w, h, s)


# ------------------------------------------------------------------------------------------- camera e disegno
class Cam:
    def __init__(self, tx, ty, dist, pitch, yaw=0, tz=0):
        p, a = math.radians(pitch), math.radians(yaw)
        avanti = np.array([-math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), -math.sin(p)])
        self.pos = np.array([tx, ty, tz], float) - avanti * dist
        destra = np.array([math.cos(a), -math.sin(a), 0])
        giu = np.cross(avanti, destra)
        if giu[2] > 0:
            giu = -giu
        self.R = np.stack([destra, giu, avanti])
        self.K = np.array([[FOC, 0, W / 2], [0, FOC, H * .46], [0, 0, 1]])

    def punto(self, p):
        q = self.K @ self.R @ (np.asarray(p, float) - self.pos)
        return q[0] / q[2], q[1] / q[2], q[2]


def quad(fr, cam, tex, O, U, V, op=1., u1=1., v1=1.):
    """Disegna la texture sul rettangolo O + u*U + v*V (u, v in 0..1); u1, v1 = parte già srotolata o scoperta."""
    O, U, V = (np.asarray(q, float) for q in (O, U, V))
    M = cam.K @ cam.R @ np.stack([U, V, O - cam.pos], 1)
    if abs(np.linalg.det(M)) < 1e-3 or op <= 0:
        return
    an = np.array([[0, 0, 1], [u1, 0, 1], [0, v1, 1], [u1, v1, 1]], float).T
    c = M @ an
    if (c[2] > 4).all():
        xs, ys = c[0] / c[2], c[1] / c[2]
        x0, x1, y0, y1 = int(max(0, xs.min())), int(min(W, xs.max() + 2)), int(max(0, ys.min())), int(min(H, ys.max() + 2))
    elif (c[2] <= 4).all():
        return
    else:
        x0, x1, y0, y1 = 0, W, 0, H
    if x1 <= x0 or y1 <= y0:
        return
    I = np.linalg.inv(M).astype(np.float32)
    X, Y = _PX[y0:y1, x0:x1], _PY[y0:y1, x0:x1]
    w = I[2, 0] * X + I[2, 1] * Y + I[2, 2]
    ok = w > 1e-5
    wi = 1 / np.where(ok, w, 1)
    u, v = (I[0, 0] * X + I[0, 1] * Y + I[0, 2]) * wi, (I[1, 0] * X + I[1, 1] * Y + I[1, 2]) * wi
    ok &= (u >= 0) & (u < u1) & (v >= 0) & (v < v1)
    if not ok.any():
        return
    jj, ii = np.nonzero(ok)
    u, v = u[ok], v[ok]
    lv = np.clip(np.round(np.log2(np.maximum(1e-3, dens_px(wi[ok], tex, U))) + .15), 0, len(tex.liv) - 1).astype(int)
    out = np.empty((len(u), 4), np.float32)
    for q in np.unique(lv):
        m = lv == q
        a = tex.liv[q]
        h, l = a.shape[:2]
        fx, fy = np.clip(u[m] * l - .5, 0, l - 1.001), np.clip(v[m] * h - .5, 0, h - 1.001)
        xi, yi = fx.astype(int), fy.astype(int)
        fx, fy = (fx - xi)[:, None], (fy - yi)[:, None]
        out[m] = (a[yi, xi] * (1 - fx) + a[yi, xi + 1] * fx) * (1 - fy) + (a[yi + 1, xi] * (1 - fx) + a[yi + 1, xi + 1] * fx) * fy
    p = fr[y0:y1, x0:x1]
    p[jj, ii] = p[jj, ii] * (1 - out[:, 3:] / 255 * op) + out[:, :3] * op


def dens_px(prof, tex, U):
    """Texel per pixel dello schermo alla profondità data."""
    return prof * tex.liv[0].shape[1] / float(np.linalg.norm(U)) / FOC


def piano(fr, cam, tex, x, y, scala=1., rot=0., op=1., z=0., u1=1., v1=1.):
    """Texture appoggiata sul foglio, centrata in (x, y)."""
    c, s = math.cos(math.radians(rot)) * scala, math.sin(math.radians(rot)) * scala
    U, V = np.array([c * tex.w, s * tex.w, 0]), np.array([-s * tex.h, c * tex.h, 0])
    quad(fr, cam, tex, np.array([x, y, z]) - U / 2 - V / 2, U, V, op, u1, v1)


def popup(fr, cam, tex, x, y, su=1., scala=1., piega=72., z=0., op=1., ombra=True, gira=0.):
    """Sagoma incernierata in (x, y): su=0 sdraiata sulla carta, su=1 in piedi. Con l'ombra sul foglio."""
    if su <= .01:
        return
    a = math.radians(piega * su)
    w, h, g = tex.w * scala, tex.h * scala, math.radians(gira)
    U = np.array([w * math.cos(g), w * math.sin(g), 0])
    alto = np.array([0, -math.cos(a), math.sin(a)]) * h
    base = np.array([x, y, z]) - U / 2
    if ombra and hasattr(tex, "ombra"):
        om = np.array([.42 * math.sin(a), -math.cos(a) - .30 * math.sin(a), 0]) * h
        quad(fr, cam, tex.ombra, base + om + (0, 0, .1), U, -om, op)
    quad(fr, cam, tex, base + alto, U, -alto, op)


# ------------------------------------------------------------------------------------------- colore
OTTO = int(os.environ.get("OTTO", 0))                                             # prova "più 8-bit": pixel grandi OTTO volte e pochi colori (0 = stile della serie)


def tavolozza(fotogrammi, n=56):
    n = 24 if OTTO else n
    a = np.concatenate([np.clip(f[::4, ::4], 0, 255).astype(np.uint8).reshape(-1, 3) for f in fotogrammi])
    # i colori rari contano di più: una foglia o una giubba non devono diventare grigie
    q, inv, cnt = np.unique((a >> 4).astype(int) @ (256, 16, 1), return_inverse=True, return_counts=True)
    som = np.stack([np.bincount(inv, a[:, k]) for k in range(3)], 1) / cnt[:, None]
    a = np.repeat(som.round().astype(np.uint8), np.ceil(cnt ** .4).astype(int), 0)
    return np.array(Image.fromarray(a[None]).quantize(n, Image.MEDIANCUT, kmeans=2, dither=0).getpalette()[:n * 3], float).reshape(-1, 3)


def tabella(pal):
    """Tabella 32x32x32 -> colore più vicino della palette fissa del video."""
    g = np.arange(32) * 8 + 4
    q = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3).astype(float)
    p = np.array([.55, .77, .33])
    return pal[np.argmin((((q[:, None] - pal[None]) * p) ** 2).sum(-1), 1)].astype(np.uint8).reshape(32, 32, 32, 3)


def quantizza(fr, tab, forza=15.):
    if OTTO:                                         # pixel grossi: media del quadretto, più contrasto, niente retino
        h, w = fr.shape[0] // OTTO, fr.shape[1] // OTTO
        q = np.clip(fr, 0, 255).reshape(h, OTTO, w, OTTO, 3).mean((1, 3))
        l = q.mean(-1)
        v = np.pad(l, 1, mode="edge")
        q = q + np.clip(4 * l - v[:-2, 1:-1] - v[2:, 1:-1] - v[1:-1, :-2] - v[1:-1, 2:], -60, 60)[..., None] * .35
        q = (np.clip((q - 128) * 1.12 + 128, 0, 255).astype(int) >> 3)
        return tab[q[..., 0], q[..., 1], q[..., 2]].repeat(OTTO, 0).repeat(OTTO, 1)
    q = (np.clip(fr + _B[..., None] * forza, 0, 255).astype(int) >> 3)
    return tab[q[..., 0], q[..., 1], q[..., 2]].copy()


# ------------------------------------------------------------------------------------------- audio
def audio(voce, t0, dur, pezzi, effetti, dst, melodia=True, musica=None, silenzi=()):
    """VOCE > MUSICA > EFFETTI. voce = wav dell'episodio, letto da t0; effetti = [(nome, istante, volume)]."""
    import subprocess

    from engine.audio import synth as Y
    from engine.audio.song_columbus import lowpass
    sr, n = Y.SR, int(dur * Y.SR)
    st = lambda x: np.stack([x, x], 1) if np.ndim(x) == 1 else np.asarray(x)
    v = st(Y.load_wav(voce, t0 + dur))[int(t0 * sr):][:n]
    v = np.pad(v, ((0, n - len(v)), (0, 0)))
    mus, fx = st(Y.music_italian(dur, [(0, "A")]))[:n], np.zeros((n, 2))
    if musica is not None:                                # traccia già scritta (musica.py): ha la sua batteria
        mus = musica[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    for nome, t, g in effetti:
        s, i = st(Y.sfx(nome)), int(t * sr)
        fx[i:min(n, i + len(s))] += s[:max(0, n - i)] * g
    fx = np.stack([c - lowpass(c, 160, 2) for c in fx.T], 1)
    parla = np.zeros(n, bool)
    for a, b in pezzi:
        parla[int(a * sr):int(b * sr)] = True
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-12)
    rv = rms(v[parla])
    giu = lambda f: Y.duck_env(dur, pezzi, 10 ** (-6 / 20), f)[:n, None]
    if not melodia and musica is None:                                       # solo battito e basso: la musica nuova si scrive alla fine
        mus = mus * 0
    buio = np.ones(n)                                     # silenzi = [(da, a)]: musica e battito quasi spariscono
    for a, b in silenzi:
        tq = np.arange(n) / sr
        buio = np.minimum(buio, 1 - .94 * np.clip((tq - a) / .12, 0, 1) * np.clip((b - tq) / .25, 0, 1))
    mix = v + buio[:, None] * mus * 10 ** (-11 / 20) * rv / rms(mus) * giu(.2) + fx * 10 ** (-14 / 20) * rv / rms(fx[np.abs(fx).max(1) > 1e-3]) * giu(.05)
    tk = np.arange(int(.35 * sr)) / sr
    kk = np.sin(2 * np.pi * np.cumsum(50 * (1 + 1.5 * np.exp(-tk * 30))) / sr) * np.exp(-tk * 9)
    kick, tt = np.zeros(n), np.arange(n) / sr
    for b in range(int(dur * 2)):
        i = int(b * .5 * sr)
        kick[i:min(n, i + len(kk))] += kk[:n - i]
    ped = np.sin(2 * np.pi * 55 * tt) * (.8 + .2 * np.sin(2 * np.pi * 2 * tt))
    m = rms(mix)
    if musica is not None:                                # il battito resta fermo anche quando la voce abbassa la musica
        ped = np.sin(2 * np.pi * 82.41 * tt) * (.8 + .2 * np.sin(2 * np.pi * 2 * tt))      # mi basso tenuto, appena percepibile
    mix = mix + (ped * m * 10 ** (-24 / 20) / rms(ped) + buio * kick * m * 10 ** (-11 / 20) / rms(kick))[:, None]
    raw = dst.replace(".wav", "_raw.wav")
    Y.write_wav(raw, mix)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"apad,atrim=0:{dur},afade=t=in:d=0.02,afade=t=out:st={dur - .02}:d=0.02,"
                    "lowpass=f=11000,alimiter=limit=0.45:attack=1:release=40,loudnorm=I=-14:TP=-3:LRA=11", "-ar", "48000", "-ac", "2", dst], check=True)
    return dst
