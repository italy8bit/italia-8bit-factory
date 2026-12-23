"""Parte comune delle scene pop-up: camera con passaggi, Alex nei costumi, carte geografiche, sottotitoli, resa di una scena.

Una scena è una classe con: n, T0, DUR, CAMERA, EFFETTI, PALETTE (istanti campione), cose() -> texture, mondo(t, C) -> (img, cam),
lupo(t) -> None o dict(px, py, alto, ex, br, costume...). La camera entra ed esce correndo sul tavolo: niente stacchi.
"""
from __future__ import annotations

import functools
import json
import math
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from characters import alex as A
from characters import alex_anim as AA
from characters import alex_costumi as AC
from characters import lupo_mani as M
from characters.base import lupo_base_v2 as B
from engine.gfx import hud_v2 as HV
from serie.artisti import palco as P

FPS = 30
OUT = "output/artisti"
CACHE = OUT + "/_cache"
VOCE = "audio/voice/artisti/leonardo_copione"
PEZZI = json.load(open(VOCE + ".json"))["pezzi"]
INK, ROSSO, BLU, LEGNO, FERRO, ORO = "#3a2016", "#b8382a", "#2f6f8f", "#a8683a", "#5a5a66", "#e0a844"
RIPOSO = M.Arm(72, 20, "riposo")
APERTA, INDICA, PALMO = (M.Arm(60, -110, "aperta", front=True), M.Arm(70, -130, "indica", front=True), M.Arm(45, -100, "palmo", front=True))
LANCIO = M.Arm(-20, -40, "aperta", front=True)


# ------------------------------------------------------------------------------------------- camera
def vuoto():
    """Buio caldo della stanza oltre il tavolo."""
    f = np.empty((640, 360, 3), np.float32)
    f[:] = np.linspace(.5, 1.1, 640)[:, None, None] * np.array((66, 36, 46))
    return f


class Scena:
    n, T0, DUR = 0, 0., 1.
    entra, esce = (-230, 0), (230, 0)                    # da dove arriva e dove scappa la camera (unità)
    CAMERA, EFFETTI, PALETTE = [], [], (1,)
    trema = ()                                           # istanti dei botti

    def vista(self, t):
        v = P.chiavi(self.CAMERA, t)
        for k, d in ((max(0, 1 - t / .3) ** 2, self.entra), (max(0, (t - self.DUR + .27) / .27) ** 2, self.esce)):
            v[0] += k * d[0]
            v[1] += k * d[1]
        for b in self.trema:
            if t > b:
                a = 2.2 * math.exp(-(t - b) * 9)
                v[0] += a * math.sin(t * 90)
                v[1] += a * math.cos(t * 77)
        return v

    def cam(self, t):
        v = self.vista(t)
        return P.Cam(*v[:5], tz=v[5] if len(v) > 5 else 0)

    def lupo(self, t):
        return None

    @functools.cached_property
    def C(self):
        return self.cose()

    @functools.cached_property
    def tab(self):
        return P.tabella(P.tavolozza([self.mondo(t, self.C)[0] for t in self.PALETTE]))

    def disegna(self, i):
        t = i / FPS
        a, b = self.vista(max(0, t - .5 / FPS)), self.vista(min(self.DUR, t + .5 / FPS))
        v = float(np.hypot(*(b - a)[:2])) * P.FOC / a[2]
        n = 1 if v < 14 else min(6, 2 + int(v / 14))      # scia solo quando la camera corre
        acc = 0
        for q in range(n):
            acc = acc + self.mondo(t + ((q + .5) / n - .5) * .6 / FPS, self.C)[0]
        fr = P.quantizza(acc / n, self.tab)
        w = self.lupo(t)
        if w:
            alex(fr, self.cam(t), i, **w)
        self.sopra(fr, t)
        return fr

    def sopra(self, fr, t):
        pass


# ------------------------------------------------------------------------------------------- Alex
def _paglia(F, x, g, k, view, testa):
    """Cappello di paglia tra le orecchie: tesa larga e cupola bassa."""
    x0, x1, y0, y1 = AC._bbox(testa)
    hh, cx, w = y1 - y0, (x0 + x1) / 2, x1 - x0
    y = y0 + .25 * hh
    cup = B.oval(F, cx, y - .06 * hh, .27 * w, .22 * hh) & (F.Y < y + 1)
    v = np.clip(.8 - .6 * (F.X - (cx - .27 * w)) / (.54 * w), 0, 1)
    tesa = B.oval(F, cx, y, .47 * w, .062 * hh)
    B.layer(F, tesa, [(None, "berretto")], blur=1 * k, fur=False, v=v * .8)
    B.layer(F, cup, [(None, "berretto")], blur=2 * k, fur=False, v=v)
    F.rgb[cup & (F.Y > y - .07 * hh) & (F.Y < y - .02 * hh)] = (120, 60, 34)


_r = B._r
COSTUMI = {
    "farsetto": dict(tunica=_r("#0a2630", "#123e4c", "#1e5a68", "#30788a", "#58a0aa"), berretto=_r("#2a1408", "#4e2810", "#7a421c", "#a0602c")),
    "contadino": dict(tunica=_r("#4a3a22", "#7a6238", "#a88a52", "#ceb074", "#ead6a0"), berretto=_r("#8a5a1a", "#c08a30", "#e4b850", "#f8dc88"), cap=_paglia),
    "pittore": dict(tunica=_r("#6a5a4a", "#a08c74", "#ccb898", "#e8dabc", "#fbf4e0"), berretto=_r("#1a1430", "#322a5a", "#4c4284", "#6e62a8")),
    "scultore": dict(tunica=_r("#4a4a5c", "#74788c", "#a4aabc", "#ccd2dc", "#f0f2f4"), berretto=_r("#1c2a4a", "#2c4470", "#44649a", "#6a8cc0")),
    "garzone": dict(tunica=_r("#3a1c10", "#6a3418", "#9a5426", "#c47c40", "#e6aa6c"), berretto=_r("#22201e", "#403c38", "#625c54", "#8a8278")),
    "elegante": dict(tunica=_r("#1c0a18", "#3c1230", "#661e4a", "#923464", "#c06088"), berretto=_r("#100c14", "#241c2c", "#3c3048", "#5a4a68")),
    "viaggio": dict(tunica=_r("#1a2418", "#2e4228", "#48643a", "#688a50", "#90ae70"), berretto=_r("#2a1408", "#4e2810", "#7a421c", "#a0602c"), mantello=True),
    "maestro": dict(tunica=_r("#140e1e", "#281c3a", "#40305a", "#5c487c", "#7e68a0"), berretto=_r("#0c0a10", "#1c1822", "#302a38", "#4a4254"), mantello=True),
}


def braccia(a, b, u):
    u = P.liscio(u)
    return M.Arm(a.a1 + (b.a1 - a.a1) * u, a.a2 + (b.a2 - a.a2) * u, a.hand if u < .5 else b.hand, wrist=a.wrist + (b.wrist - a.wrist) * u,
                 front=b.front if u >= .5 else a.front)


def figura(k, i, ex, br=None, bl=None, costume=None, view="davanti", specchio=False, collo=0.):
    """Alex ridisegnato sulla griglia nativa: (rgb, maschera, x dei piedi, y dei piedi) in una tela piccola."""
    w, h = int(150 * k) | 1, int(205 * k) + 8
    pal = B.palette("notte", eyes="verde")
    F = B.Fig(w, h, pal)
    F.alpha[:] = False
    op = {}
    if br:
        op["braccio destro"] = br
    if bl:
        op["braccio sinistro"] = bl
    posa = AA.posa(view, i, k)
    if collo:                                                                 # torcicollo: la testa resta piegata
        a = posa.get("testa", (0, 0, 0))
        posa["testa"] = (a[0], a[1], a[2] + collo)
    kw = dict(posa=posa, expr=ex, opzioni=op, specchio=specchio)
    if costume:
        c = COSTUMI[costume]
        pal.update({q: c[q] for q in ("tunica", "berretto")})
        vecchio = AC.berretto
        AC.berretto = c.get("cap", vecchio)
        try:
            AC.draw(F, w // 2, h - 4, k, view, mantello_on=c.get("mantello", False), **kw)
        finally:
            AC.berretto = vecchio
    else:
        A.draw(F, w // 2, h - 4, k, view, **kw)
    return F.rgb, F.alpha, w // 2, h - 4


def posa_figura(fr, fig, x, y):
    rgb, al, cx, cy = fig
    ys, xs = np.nonzero(al)
    yy, xx = ys + int(round(y)) - cy, xs + int(round(x)) - cx
    m = (yy >= 0) & (yy < 640) & (xx >= 0) & (xx < 360)
    fr[yy[m], xx[m]] = rgb[ys[m], xs[m]]


def alex(fr, cam, i, px, py, alto, ex="sicuro", br=None, bl=None, costume=None, z=0., view="davanti", specchio=False, collo=0.):
    x, g, prof = cam.punto((px, py, z + .5))
    k = alto * P.FOC / prof / 163
    if prof < 20 or not (-90 < x < 450) or not (-20 < g < 900) or k < .15:
        return
    posa_figura(fr, figura(k, i, ex, br, bl, costume, view, specchio, collo), x, g)


def macchia():
    y, x = np.mgrid[-1:1:120j, -1:1:240j]
    a = np.clip(1.15 - np.hypot(x, y), 0, 1) ** 1.2 * 150
    return P.Tex(Image.fromarray(np.dstack([np.full_like(a, 20), np.full_like(a, 8), np.full_like(a, 16), a]).astype(np.uint8), "RGBA"), 40, 14)


# ------------------------------------------------------------------------------------------- carte e cose comuni
@functools.lru_cache(4)
def _poligoni(fonte):
    if fonte == "italia":
        out = []
        for f in json.load(open("assets/geo/italia/regioni_istat_2026.geojson"))["features"]:
            g = f["geometry"]
            out += [(f["properties"]["reg_name"], pol[0]) for pol in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]])]
        return out
    return [("", pol[0]) for pol in json.load(open("assets/geo/mondo/terre_ne50.json"))["poligoni"]]


def carta_geo(lon0, lat0, kx, ky, w, h, fonte="italia", evidenzia=None, seme=3):
    """Foglio w x h centrato su (lon0, lat0). Restituisce (Carta, geo) con geo(lon, lat) in unità dal centro del foglio."""
    geo = lambda lon, lat: ((lon - lon0) * kx, -(lat - lat0) * ky)
    c = P.pergamena(w, h, seme, (168, 200, 198), (112, 150, 160))
    terra, ev = Image.new("L", c.im.size, 0), Image.new("L", c.im.size, 0)
    for nome, pol in _poligoni(fonte):
        q = np.array([geo(*p[:2]) for p in pol]) + (w / 2, h / 2)
        if len(q) > 2 and q[:, 0].max() > 0 and q[:, 0].min() < w and q[:, 1].max() > 0 and q[:, 1].min() < h:
            q = [tuple(p) for p in q * P.S]
            ImageDraw.Draw(terra).polygon(q, fill=255)
            if evidenzia and nome == evidenzia:
                ImageDraw.Draw(ev).polygon(q, fill=255)
    terra, ev = terra.filter(ImageFilter.MedianFilter(5)), ev.filter(ImageFilter.MedianFilter(5))
    al = c.im.getchannel("A")
    c.im.paste((58, 32, 22, 255), (0, 0), terra.filter(ImageFilter.MaxFilter(9)))
    c.im.paste(P.pergamena(w, h, seme + 2).im.convert("RGB"), (0, 0), terra)
    if evidenzia:
        c.im.paste((130, 70, 30, 255), (0, 0), ev.filter(ImageFilter.MaxFilter(9)))
        c.im.paste(P.pergamena(w, h, seme + 4, (206, 210, 142), (160, 164, 90)).im.convert("RGB"), (0, 0), ev)
    c.im.putalpha(al)
    c.d = ImageDraw.Draw(c.im)
    return c, geo


def cartellino(righe, w, h, col=ROSSO, u=1., fondo="#fbf0d0", bordo=INK):
    """Cartellino pop-up con una o due righe nel font dei titoli."""
    c = P.Carta(w, h)
    c.rett(1.5, 1.5, w - 1.5, h - 1.5, fondo, ink=bordo, sp=.8)
    for k, r in enumerate(righe):
        c.titolo(r, w / 2, h / 2 - len(righe) * 5 * u + k * 10 * u + 1.2 * u, u, col, True)
    return c.fine(.6)


def timbro(testo, w, h=20, col=ROSSO, u=.9):
    c = P.Carta(w, h)
    c.rett(1.5, 1.5, w - 1.5, h - 1.5, (0, 0, 0, 0), ink=col, sp=1.1)
    c.titolo(testo, w / 2, h / 2 - 3.8 * u, u, col, True)
    return c.piatta()


def fumo(k=0, col="#f6ecd4"):
    c = P.Carta(26, 24)
    r = np.random.default_rng(k)
    for x, y, q in [(8, 14, 6), (17, 14, 7), (12, 8, 6)] + [(r.uniform(6, 20), r.uniform(7, 17), 4) for _ in range(3)]:
        c.ell(x, y, q, q, col, ink=None)
    return c.fine(.8)


def persona(veste, capo, donna=False):
    c = P.Carta(26, 48)
    c.poli([(8, 20), (18, 20), (22, 46), (4, 46)] if donna else [(7, 20), (19, 20), (20, 46), (6, 46)], veste)
    c.ell(13, 13, 6 if not donna else 5.6, 7, "#ecb890")
    if donna:
        c.poli([(6, 12), (7, 5), (13, 3), (19, 5), (20, 12), (21, 21), (18, 19), (17.5, 10), (13, 8), (8.5, 10), (8, 19), (5, 21)], capo)
    else:
        c.poli([(5.5, 9), (7, 3), (19, 3), (20.5, 9)], capo)
    for x in (10.8, 15.2):
        c.ell(x, 13.5, .8, 1, INK, ink=None)
    c.linea([(11, 17), (15, 17)], INK, .6)
    c.linea([(7, 24), (10, 34)], INK, .6), c.linea([(19, 24), (16, 34)], INK, .6)
    return c.fine(.9)


def cornice(op="gioconda", w=60, h=90, b=5):
    from serie.artisti.opere import opera
    c = P.Carta(w + 2 * b + 4, h + 2 * b + 4)
    c.rett(2, 2, w + 2 * b + 2, h + 2 * b + 2, "#c88a34", sp=.8)
    c.rett(3.5, 3.5, w + 2 * b + .5, h + 2 * b + .5, "#f0c060", ink=None)
    c.rett(1 + b, 1 + b, w + b + 3, h + b + 3, "#8a5a20")
    q = P.S * c.q
    c.im.paste(Image.fromarray(opera(op, w * q, h * q)).convert("RGBA"), ((b + 2) * q, (b + 2) * q))
    return c.fine(1)


def stampa(fr, cam, tex, x, y, t, b, rot=-9, s=1., z=.5):
    """Timbro che cade sul foglio all'istante b."""
    u = min(1., (t - b) / .13)
    if u > 0:
        P.piano(fr, cam, tex, x, y, s * (2.2 - 1.2 * u), rot, op=u, z=z)


# ------------------------------------------------------------------------------------------- resa
_S = None


def _uno(i):
    return _S.disegna(i)


def rendi(sc, istanti=None, processi=4):
    """Fotogrammi di una scena in parallelo. Senza istanti: scrive il video senza perdita in _cache/sNN.mkv."""
    global _S
    _S = sc
    sc.C, sc.tab
    os.makedirs(CACHE, exist_ok=True)
    with ProcessPoolExecutor(processi) as ex:
        if istanti is not None:
            return list(ex.map(_uno, [int(round(t * FPS)) for t in istanti]))
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "360x640", "-r", str(FPS), "-i", "-",
                              "-c:v", "ffv1", "-pix_fmt", "bgr0", f"{CACHE}/s{sc.n}.mkv"], stdin=subprocess.PIPE)
        for f in ex.map(_uno, range(int(round(sc.DUR * FPS))), chunksize=5):
            p.stdin.write(f.tobytes())
    p.stdin.close()                                      # fuori dal gruppo di processi: altrimenti ffmpeg non vede la fine
    assert p.wait() == 0


def tavola(ff, path, col=6):
    r = [np.concatenate(ff[k:k + col] + [np.zeros_like(ff[0])] * (col - len(ff[k:k + col])), 1) for k in range(0, len(ff), col)]
    Image.fromarray(np.concatenate(r)).save(path)
