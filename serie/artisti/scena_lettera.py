"""SCENA 4 di Leonardo, LA LETTERA (24-33 s dell'episodio): pilota del palco pop-up.
  python3 -m serie.artisti.scena_lettera            -> output/artisti/05_scena_lettera.mp4 + _ipad + foglio + QA
  python3 -m serie.artisti.scena_lettera prova 1.2 3.9 -> istanti in output/artisti/_prova.png
Ordine dei temi come nella lettera vera (ponti, cannoni, carri coperti... pittura alla fine); numeri non mostrati.
"""
import functools
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

from characters import alex_anim as AA
from characters import alex_costumi as AC
from characters import lupo_mani as M
from characters.base import lupo_base_v2 as B
from engine.gfx import hud_v2 as HV
from serie.artisti import palco as P

T0, DUR, FPS = 24.0, 9.0, 30
N = int(DUR * FPS)
OUT = "output/artisti"
VOCE = "audio/voice/artisti/leonardo_copione"
PEZZI = [p for p in json.load(open(VOCE + ".json"))["pezzi"] if p["scena"] == 4]
LX, LY, LW, LH = -39, -120, 104, 478                 # lettera: centro x, bordo alto, misure
INK, ROSSO, BLU, LEGNO, FERRO = "#3a2016", "#b8382a", "#2f6f8f", "#a8683a", "#5a5a66"
MI, FI = (-39, -134), (41, -41)                      # Milano e Firenze sulla carta


def geo(lon, lat):
    return (lon - 10.2) * 39 + 0, -(lat - 43.2) * 55 - 10


# ------------------------------------------------------------------------------------------- le cose di carta
def mappa():
    w, h, x0, y0 = 300, 250, -150, -235
    c = P.pergamena(w, h, 3, (168, 200, 198), (112, 150, 160))
    terra = Image.new("L", c.im.size, 0)
    from PIL import ImageDraw, ImageFilter
    d = ImageDraw.Draw(terra)
    for f in json.load(open("assets/geo/italia/regioni_istat_2026.geojson"))["features"]:
        g = f["geometry"]
        for pol in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            q = [geo(*p[:2]) for p in pol[0]]
            if len(q) > 2:
                d.polygon([((x - x0) * P.S, (y - y0) * P.S) for x, y in q], fill=255)
    terra = terra.filter(ImageFilter.MedianFilter(5))
    bordo = terra.filter(ImageFilter.MaxFilter(9))
    al = c.im.getchannel("A")
    c.im.paste(Image.new("RGBA", c.im.size, (58, 32, 22, 255)), (0, 0), bordo)
    c.im.paste(P.pergamena(w, h, 5).im.convert("RGB"), (0, 0), terra)
    c.im.putalpha(al)
    c.d = ImageDraw.Draw(c.im)
    r = np.random.default_rng(2)
    for lon, lat in [(10.0, 44.35), (10.45, 44.2), (10.9, 44.05), (9.55, 44.5), (11.55, 43.95), (9.1, 44.6)]:        # Appennino
        x, y = geo(lon, lat)
        x, y = x - x0 + r.uniform(-1, 1), y - y0
        c.poli([(x - 6, y + 4), (x, y - 5), (x + 6, y + 4)], "#b08a58")
        c.poli([(x, y - 5), (x + 6, y + 4), (x + 1, y + 4)], "#7a5636", ink=None)
    for (x, y), n, dx in ((MI, "MILAN", 12), (FI, "FLORENCE", -30)):
        c.ell(x - x0, y - y0, 3, 3, ROSSO)
        c.titolo(n, x - x0 + dx, y - y0 + 6, .9)
    return c.piatta()


def lettera():
    c = P.pergamena(LW, LH, 7)
    cx = LW / 2
    c.titolo("TO THE RULER", cx, 9, .75, INK, True)
    c.titolo("OF MILAN", cx, 19, .75, INK, True)
    c.testo("Dear Sir, I can build:", cx, 33, .62, centro=True)
    for y, t, s in ((102, "BRIDGES", "light, strong, easy to carry"), (174, "CANNONS", "a storm of flying stones"),
                    (246, "WAR MACHINES", "covered, safe, unstoppable")):
        c.titolo(t, cx, y, 1.0 if len(t) < 9 else .82, ROSSO, True)
        c.testo(s, cx, y + 13, .52, centro=True)
        c.linea([(14, y + 23), (LW - 14, y + 23)], "#a8804e", .5)
    for y, t in ((296, "CATAPULTS"), (326, "SHIPS"), (356, "PALACES")):
        c.titolo(t, 14, y, .75, INK)
    return c.piatta()


def riga(s, u=.74):
    c = P.Carta(len(s) * 6 * u + 2, 8 * u + 1)
    w = c.testo(s, 0, .5, u, INK)
    t = c.piatta()
    t.usata = w / c.w
    return t


def castello():
    c = P.Carta(46, 50)
    for x0, x1, y in ((3, 13, 22), (33, 43, 22), (11, 35, 28)):
        c.rett(x0, y, x1, 47, "#c0603e")
        for k in range(int((x1 - x0) // 4) + 1):
            if x0 + k * 4 + 2 <= x1:
                c.rett(x0 + k * 4, y - 3, x0 + k * 4 + 2.2, y, "#c0603e")
    c.rett(17, 12, 29, 30, "#d8784c")
    c.poli([(15, 12), (23, 3), (31, 12)], "#8a2a1a")
    c.ell(23, 19, 3, 3, "#fbf0d0")
    c.poli([(18, 47), (18, 39), (20, 36), (23, 35), (26, 36), (28, 39), (28, 47)], "#3a1a14")
    for x in (8, 38):
        c.rett(x - 1.2, 28, x + 1.2, 33, "#3a1a14", ink=None)
    return c.fine()


def busta():
    c = P.Carta(24, 17)
    c.rett(2, 2, 22, 15, "#f2dfb2")
    c.linea([(2, 2), (12, 9.5), (22, 2)], INK, .6)
    c.ell(12, 9.5, 2.6, 2.6, ROSSO)
    return c.fine()


def timbro():
    c = P.Carta(66, 22)
    c.rett(1.5, 1.5, 64.5, 20.5, (0, 0, 0, 0), ink=ROSSO, sp=1.1)
    c.titolo("HIRE ME!", 33, 6.5, 1.0, ROSSO, True)
    return c.piatta()


def ponte(pz):
    c = P.Carta(92, 34)
    y = lambda x: 27 - 19 * math.sin(math.pi * (x - 4) / 84) ** .9 if 4 < x < 88 else 27
    a, b = ((4, 33), (59, 88), (31, 61))[pz]
    xs = np.linspace(a, b, 14)
    c.poli([(x, y(x)) for x in xs] + [(x, y(x) + 4) for x in xs[::-1]], LEGNO)
    for x in np.arange(a + 2, b, 7):
        c.poli([(x - 1.2, y(x) - 5), (x + 1.2, y(x) - 5), (x + 1.2, y(x) + 6), (x - 1.2, y(x) + 6)], "#7a4426")
        if x + 7 < b:
            c.linea([(x, y(x) + 5), (x + 7, y(x + 7) - 4)], "#5a2e1a", 1.1)
    c.linea([(x, y(x) - 5) for x in xs], "#e0a868", 1.2)
    return c.fine(.8)


def acqua(f):
    c = P.Carta(84, 20)
    x = np.linspace(0, 84, 40)
    c.poli([(q, 3 + 1.4 * math.sin(q * .35 + f)) for q in x] + [(q, 17 + 1.4 * math.sin(q * .3 + f + 1)) for q in x[::-1]], BLU)
    for k in range(9):
        q, r = (k * 23 + f * 6) % 76 + 2, 6 + (k * 5) % 9
        c.linea([(q, r), (q + 6, r)], "#8fd0d8", .9)
    return c.piatta()


def soldato():
    c = P.Carta(12, 20)
    c.linea([(10, 1), (10, 18)], INK, .8)
    c.poli([(10, 1), (3, 3.5), (10, 6)], ROSSO)
    c.rett(3.5, 10, 8, 18, BLU)
    c.ell(5.7, 8, 2.3, 2.4, "#e8b088")
    c.poli([(3, 7.5), (5.7, 4), (8.4, 7.5)], FERRO)
    return c.fine(.6)


def cannone(parte):
    c = P.Carta(66, 42)
    if parte == "canna":
        c.poli([(10, 27), (12, 17), (56, 3), (61, 14), (18, 31)], "#c88a34")
        for u in (.12, .5, .88):
            x, y = 12 + 44 * u, 17 - 14 * u
            c.poli([(x - 1.5, y - 1), (x + 2.5, y - 2.2), (x + 7, y + 11.5 - u), (x + 3, y + 13 - u)], "#f0c060")
        c.ell(58.5, 8.7, 2.6, 6.4, "#2a1a14")
    else:
        c.poli([(3, 36), (26, 21), (40, 21), (42, 27), (12, 40)], LEGNO)
        c.ell(32, 29, 11, 11, "#7a4426")
        c.ell(32, 29, 7.6, 7.6, "#d8a868")
        for a in np.arange(0, 180, 45):
            q, r = 8 * math.cos(math.radians(a)), 8 * math.sin(math.radians(a))
            c.linea([(32 - q, 29 - r), (32 + q, 29 + r)], "#7a4426", 1.8)
        c.ell(32, 29, 2.4, 2.4, FERRO)
    return c.fine()


def fumo(k=0):
    c = P.Carta(26, 24)
    r = np.random.default_rng(k)
    for x, y, q in [(8, 14, 6), (17, 14, 7), (12, 8, 6)] + [(r.uniform(6, 20), r.uniform(7, 17), 4) for _ in range(3)]:
        c.ell(x, y, q, q, "#f6ecd4", ink=None)
    return c.fine(.8)


def scoppio():
    c = P.Carta(34, 34)
    for R, r, col in ((16, 8, "#f08a2a"), (10, 5, "#fff0a0")):
        c.poli([(17 + (R if k % 2 else r) * math.cos(k * math.pi / 9), 17 + (R if k % 2 else r) * math.sin(k * math.pi / 9)) for k in range(18)], col, ink=None)
    return c.fine(.6)


def palla():
    c = P.Carta(16, 16)
    c.ell(8, 8, 6, 6, "#3a3a46")
    c.ell(6, 5.6, 1.7, 1.5, "#b0b0c0", ink=None)
    return c.fine(.6)


def carro(f):
    """Carro coperto a cono (dal disegno di Leonardo): i cannoni girano tutt'intorno. f = fase 0..7."""
    c = P.Carta(84, 56)
    for k in range(3):
        c.ell(22 + 20 * k, 50, 5, 4.6, "#5a2e1a")
    fuori = [(k + f / 8) * math.pi / 7 for k in range(-1, 8)]
    c.poli([(4, 40), (80, 40), (74, 50), (10, 50)], "#8a5230")
    for a in fuori:
        if 0 <= a <= math.pi:
            x, w = 42 - 36 * math.cos(a), 1.2 + 2.2 * math.sin(a)
            dx = -6 * math.cos(a)
            c.poli([(x - w, 42), (x + w, 42), (x + w + dx, 48), (x - w + dx, 48)], "#e0a844")
    c.poli([(3, 41), (42, 9), (81, 41), (62, 44.5), (42, 45.5), (22, 44.5)], LEGNO)
    for a in fuori:
        if 0 < a < math.pi:
            c.linea([(42, 9.5), (42 - 38 * math.cos(a), 41 + 4 * math.sin(a))], "#6a3a20", .9)
    c.poli([(35, 15), (42, 9), (49, 15), (47, 18), (37, 18)], "#c88a4e")
    c.linea([(42, 9), (42, 1)], INK, .8)
    c.poli([(42, 1), (54, 4), (42, 7)], ROSSO)
    return c.fine()


def catapulta():
    c = P.Carta(34, 28)
    c.rett(3, 20, 31, 24, LEGNO)
    c.linea([(8, 21), (26, 5)], "#7a4426", 2.4)
    c.linea([(20, 21), (18, 11)], "#7a4426", 2)
    c.ell(27, 4.6, 3.6, 3, FERRO)
    c.ell(9, 24, 3, 3, "#5a2e1a"), c.ell(25, 24, 3, 3, "#5a2e1a")
    return c.fine()


def nave():
    c = P.Carta(34, 32)
    c.poli([(3, 20), (31, 20), (26, 29), (8, 29)], LEGNO)
    c.linea([(17, 20), (17, 2)], INK, 1)
    c.poli([(18, 3), (29, 16), (18, 17)], "#f6ecd4")
    c.poli([(16, 5), (6, 17), (16, 17)], ROSSO)
    return c.fine()


def palazzo():
    c = P.Carta(34, 32)
    c.rett(4, 12, 30, 30, "#e0b070")
    c.poli([(2, 12), (17, 3), (32, 12)], "#b0502e")
    for k in range(4):
        c.rett(6.5 + k * 6, 16, 9.5 + k * 6, 30, "#6a3a20", ink=None)
    return c.fine()


def pennellata():
    """Pennellata di colore caldo con le setole irregolari e qualche schizzo."""
    c = P.Carta(96, 26)
    r, x = np.random.default_rng(5), np.linspace(3, 90, 50)
    y = lambda q: 13 + 4 * np.sin(q * .13)
    for k in range(13):
        s, a, b = -8 + k * 1.25, r.uniform(0, 5), r.uniform(0, 7)
        q = np.linspace(3 + a, 90 - b, 50)
        col = ("#a82a20", "#c83a28", "#d8482e", "#e0602e")[r.integers(4)] if k < 9 else ("#e8892e", "#f0a83a")[k % 2]
        c.linea(list(zip(q, y(q) + s)), col, 1.9)
    for _ in range(9):
        c.ell(r.uniform(8, 92), r.choice([2.5, 23.5]) + r.uniform(-1, 1), *[r.uniform(.5, 1.3)] * 2, "#c83a28", ink=None)
    return c.piatta()


def pennello():
    c = P.Carta(16, 46)
    c.poli([(6.3, 2), (9.7, 2), (10.4, 28), (5.6, 28)], "#8a2a1a")
    c.rett(5, 28, 11, 34, "#d8b050")
    c.poli([(5, 34), (11, 34), (11.6, 39), (8, 45), (4.4, 39)], "#c83a28")
    return c.fine(.8)


def rotolo():
    h = 11
    v = np.linspace(-1, 1, h * P.S)[:, None]
    s = np.sqrt(1 - v ** 2 * .98)
    col = np.array((236, 212, 160)) * s[..., None] * (1 - .28 * (v[..., None] + 1) / 2) + np.array((60, 26, 20)) * (1 - s[..., None]) * .8
    a = np.repeat(np.dstack([col, np.full((h * P.S, 1, 1), 255.)]), int(LW + 4) * P.S, 1)
    return P.Tex(Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"))


def macchia():
    y, x = np.mgrid[-1:1:120j, -1:1:240j]
    a = np.clip(1.15 - np.hypot(x, y), 0, 1) ** 1.2 * 150
    return P.Tex(Image.fromarray(np.dstack([np.full_like(a, 20), np.full_like(a, 8), np.full_like(a, 16), a]).astype(np.uint8), "RGBA"), 40, 14)


@functools.lru_cache(1)
def cose():
    d = dict(tavolo=P.legno(900, 1100), mappa=mappa(), lettera=lettera(), castello=castello(), busta=busta(), timbro=timbro(),
             soldato=soldato(), affusto=cannone("a"), canna=cannone("canna"), scoppio=scoppio(), palla=palla(), catapulta=catapulta(),
             nave=nave(), palazzo=palazzo(), pennellata=pennellata(), pennello=pennello(), rotolo=rotolo(), macchia=macchia(),
             riga1=riga("...oh, I can"), riga2=riga("also paint."))
    d.update({f"ponte{k}": ponte(k) for k in range(3)})
    d.update({f"acqua{k}": acqua(k * math.pi / 2) for k in range(4)})
    d.update({f"fumo{k}": fumo(k) for k in range(3)})
    d.update({f"carro{k}": carro(k) for k in range(8)})
    c = P.Carta(3, 3)
    c.ell(1.5, 1.5, 1.3, 1.3, ROSSO, ink=None)
    d["punto"] = c.piatta()
    return d


# ------------------------------------------------------------------------------------------- regia (secondi della scena)
CAMERA = [  # t, x, y, distanza, inclinazione, rotazione
    (0.0, 30, -56, 128, 34, -10), (0.65, 28, -58, 122, 34, -7), (1.45, -26, -112, 168, 40, 8), (1.95, -34, -118, 142, 36, 6),
    (2.35, LX, LY + 24, 168, 58, 0), (2.95, LX, LY + 26, 156, 58, 0), (3.45, LX, LY + 88, 180, 40, -12), (3.72, LX, LY + 90, 170, 39, -9),
    (4.0, LX, LY + 160, 180, 40, 12), (4.24, LX, LY + 162, 170, 38, 9), (4.55, LX, LY + 232, 182, 38, -10), (5.35, LX, LY + 234, 166, 34, 6),
    (6.3, LX + 2, LY + 420, 166, 44, 0), (7.6, LX + 1, LY + 424, 150, 42, 3), (9.0, LX, LY + 426, 142, 40, 5)]
SROTOLA = [(2.0, 0), (2.4, 58), (3.0, 60), (3.45, 142), (3.72, 144), (4.0, 214), (4.24, 216), (4.55, 286), (5.3, 290), (6.2, LH)]
VOLO = (0.7, 1.5)
BOTTO = 4.12


def vista(t):
    """Camera della scena; entra ed esce correndo sul tavolo come tutte le altre."""
    v = P.chiavi(CAMERA, t)
    v[0] += 230 * (max(0, (t - DUR + .27) / .27) ** 2 - max(0, 1 - t / .3) ** 2)
    return v


def lettera_vola(t):
    u = P.liscio((t - VOLO[0]) / (VOLO[1] - VOLO[0]))
    return FI[0] - 14 + (MI[0] + 14 - FI[0]) * u, FI[1] + (MI[1] + 6 - FI[1]) * u, 24 * (1 - u) + 44 * math.sin(math.pi * u), u


class Lettera:
    """La stessa scena vista dal montaggio dell'episodio."""
    n, T0, DUR = 4, T0, DUR
    C = property(lambda s: cose())
    tab = property(lambda s: tab())
    EFFETTI = property(lambda s: EFFETTI)
    disegna = staticmethod(lambda i: disegna(i))


def mondo(t):
    """Disegna il mondo di carta (senza Alex) e restituisce (immagine float, camera)."""
    C, fr = cose(), np.zeros((640, 360, 3), np.float32)
    x, y, d, p, r = vista(t)
    sc = math.exp(-(t - BOTTO) * 9) * 2.2 if t > BOTTO else 0
    cam = P.Cam(x + sc * math.sin(t * 90), y + sc * math.cos(t * 77), d, p, r)
    ly = lambda q: LY + q
    srot = float(P.chiavi(SROTOLA, t)[0])
    P.piano(fr, cam, C["tavolo"], 0, 60)
    if y < 160:
        P.piano(fr, cam, C["mappa"], 0, -110)
    if t < 2.6:                                                            # rotta tratteggiata
        for k in range(1, 14):
            u = k / 14
            if lettera_vola(t)[3] > u:
                P.piano(fr, cam, C["punto"], FI[0] + (MI[0] - FI[0]) * u, FI[1] + (MI[1] - FI[1]) * u, .9)
    if t < 4.2:
        P.popup(fr, cam, C["castello"], MI[0], MI[1] + 1, P.molla((t - 1.3) / .4), 1.0)
    if srot > 0:                                                           # la lettera si srotola
        q = min(1, srot / LH)
        O = np.array([LX - LW / 2, LY, .3])
        P.quad(fr, cam, C["lettera"], O, (LW, 0, 0), (0, LH, 0), v1=q)
    if 2.38 < t < 4:
        u = min(1, (t - 2.38) / .14)
        P.piano(fr, cam, C["timbro"], LX + 2, ly(49), 2.0 - 1.15 * u, -9, op=u, z=.5)
    # --- ponte
    b = 3.36
    if b < t < 5:
        yb = ly(90)
        P.piano(fr, cam, C[f"acqua{int(t * 8) % 4}"], LX, yb + 1, P.molla((t - b) / .3), z=.4)
        for k in range(3):
            P.popup(fr, cam, C[f"ponte{k}"], LX, yb - 2 + k * .1, P.molla((t - b - .07 * k) / .3), z=.5)
        for k in range(4):
            v = (t - b - .12) * 55 - k * 12
            if 0 < v < 80:
                xs = LX - 40 + v
                P.popup(fr, cam, C["soldato"], xs, yb - 1, 1, .8, z=8 + 15 * math.sin(math.pi * v / 80) + abs(math.sin(t * 18 + k)), ombra=False)
    # --- cannone
    b = 3.9
    if b < t < 5.7:
        yb, u = ly(162), t - BOTTO
        rin = 7 * math.exp(-u * 7) if u > 0 else 0
        su = P.molla((t - b) / .3)
        P.popup(fr, cam, C["canna"], LX - 6 - rin, yb - 1, su, 1.1, z=5)
        P.popup(fr, cam, C["affusto"], LX - 6 - rin * .6, yb, su, 1.1)
        if u > 0:
            for k in range(3):
                P.popup(fr, cam, C[f"fumo{k}"], LX + 32 + k * 7 + u * 14, yb + .2 * k, 1, .4 + min(1, u * 4) * (.7 + .15 * k), z=25 + k * 5 + u * 26,
                        op=max(0, 1 - u / .8), ombra=False)
            if u < .12:
                P.popup(fr, cam, C["scoppio"], LX + 32, yb + 1, 1, .8 + u * 8, z=12, ombra=False)
            if u < .5:                                                     # la palla arriva addosso alla camera
                v = u / .34
                a = np.array([LX + 28, yb, 34.])
                q = a + (cam.pos + (14, 0, -8) - a) * v
                P.popup(fr, cam, C["palla"], q[0], q[1], 1, .9, z=q[2] - 7, ombra=False)
    # --- carro coperto
    b = 4.46
    if b < t < 6.4:
        yb, su = ly(236), P.molla((t - b) / .32)
        xx = LX + 3 * math.sin((t - b) * 5)
        P.popup(fr, cam, C[f"carro{int((t - b) * 22) % 8}"], xx, yb, su, .92)
        for k in range(5):
            u = t - b - .28 - k * .15
            if 0 < u < .45:
                s = (-1, 1, -.4, .6, -.9)[k]
                P.popup(fr, cam, C[f"fumo{k % 3}"], xx + s * (34 + u * 36), yb + 2, 1, .35 + u * 1.3, z=6 + u * 18, op=1 - u / .45, ombra=False)
    for n, q, b in (("catapulta", 304, 5.35), ("nave", 334, 5.5), ("palazzo", 364, 5.62)):
        if b < t < 7:
            P.popup(fr, cam, C[n], LX + 28, ly(q), P.molla((t - b) / .3), 1.1)
    # --- la pittura, in fondo
    if t > 6.45:
        P.piano(fr, cam, C["riga1"], LX - 39 + C["riga1"].w / 2, ly(408), z=.4, u1=min(1, (t - 6.45) / .5))
        if t > 6.95:
            P.piano(fr, cam, C["riga2"], LX - 39 + C["riga2"].w / 2, ly(420), 1.0, z=.4, u1=min(1, (t - 6.95) / .6))
    if t > 7.45:
        u = P.liscio((t - 7.45) / .75)
        P.piano(fr, cam, C["pennellata"], LX - 1, ly(446), 1.0, z=.4, u1=max(.02, u))
        xs = -45 + 90 * u
        if t < 8.6:
            P.popup(fr, cam, C["pennello"], LX - 1 + xs, ly(447) + 5 * math.sin((xs + 48) * .13), 1, .9, piega=60, gira=8 * math.sin(t * 20) * (u < 1),
                    op=min(1, (8.6 - t) / .2))
    if 0 < srot < LH - 1:
        P.quad(fr, cam, C["rotolo"], (LX - LW / 2 - 2, LY + srot + 3, 9), (LW + 4, 0, 0), (0, 3, -10))
    if t < VOLO[1] + .55:                                                   # la busta vola sopra a tutto
        a, b_, z, u = lettera_vola(t)
        P.popup(fr, cam, C["busta"], a, b_, 1, 1.0 if t < VOLO[1] else max(.01, 1 - (t - VOLO[1]) / .5), z=z, gira=-20 * math.sin(2 * math.pi * u), op=float(t > .25))
    if t > 5.7:
        P.piano(fr, cam, C["macchia"], LX + 25, ly(425), 1.05, z=.5)
    elif t < 2:
        P.piano(fr, cam, C["macchia"], 47, -45, .95, z=.5)
    return fr, cam


# ------------------------------------------------------------------------------------------- Alex
RIPOSO = M.Arm(72, 20, "riposo")


def braccia(a, b, u):
    u = P.liscio(u)
    return M.Arm(a.a1 + (b.a1 - a.a1) * u, a.a2 + (b.a2 - a.a2) * u, a.hand if u < .5 else b.hand, wrist=a.wrist + (b.wrist - a.wrist) * u,
                 front=b.front if u >= .5 else a.front)


def alex(fr, cam, t, i):
    """Alex in farsetto (costume a strati approvato, altri colori), ridisegnato sulla griglia nativa."""
    if t < 1.5:
        px, py, alto, ex = 47, -46, 46, "sicuro" if t < .7 else "sorriso vero"
        su = M.Arm(-20, -40, "aperta", front=True)
        br = braccia(M.Arm(40, -90, "palmo", front=True), su, (t - .5) / .25)
    elif t > 5.7:
        px, py, alto = LX + 25, LY + 425, 50
        ex = "sicuro" if t < 6.55 else "capisci" if t < 7.5 else "sorriso vero"
        br = braccia(RIPOSO, M.Arm(60, -110, "aperta", front=True), (t - 6.6) / .3)
    else:
        return
    x, g, prof = cam.punto((px, py, .5))
    k = alto * P.FOC / prof / 163 * math.cos(math.radians(8))
    if not (-80 < x < 440):
        return
    ox = int(x) - 110
    w, h = 220, int(200 * k) + 8
    pal = B.palette("notte", eyes="verde")
    pal["tunica"] = B._r("#0a2630", "#123e4c", "#1e5a68", "#30788a", "#58a0aa")
    pal["berretto"] = B._r("#2a1408", "#4e2810", "#7a421c", "#a0602c")
    F = B.Fig(w, h, pal)
    F.alpha[:] = False
    lato = "braccio destro" if "braccio destro" in BRACCI else BRACCI[-1]
    AC.draw(F, x - ox, h - 4, k, "davanti", posa=AA.posa("davanti", i, k), expr=ex, opzioni={lato: br})
    y0 = int(round(g)) - (h - 4)
    ys, xs = np.nonzero(F.alpha)
    yy, xx = ys + y0, xs + ox
    m = (yy >= 0) & (yy < 640) & (xx >= 0) & (xx < 360)
    fr[yy[m], xx[m]] = F.rgb[ys[m], xs[m]]


from characters import alex as _A  # noqa: E402
BRACCI = [n for n, _, _ in _A.STRATI["davanti"] if "braccio" in n]


# ------------------------------------------------------------------------------------------- fotogramma e video
@functools.lru_cache(1)
def tab():
    return P.tabella(P.tavolozza([mondo(t)[0] for t in (.3, 1.6, 2.6, 3.7, 4.2, 5.0, 7.0, 8.4)]))


def corsa(t):
    a, b = vista(max(0, t - .5 / FPS)), vista(min(DUR, t + .5 / FPS))
    return float(np.hypot(*(b - a)[:2])) * P.FOC / a[2]


def disegna(i):
    t = i / FPS
    v = corsa(t)
    n = 1 if v < 14 else min(5, 2 + int(v / 14))                              # scia solo quando la camera corre
    acc = 0
    for q in range(n):
        f, cam = mondo(t + ((q + .5) / n - .5) * .6 / FPS)
        acc = acc + f
    fr = P.quantizza(acc / n, tab())
    _, cam = (None, cam) if n == 1 else (None, P.Cam(*vista(t)))
    alex(fr, cam, t, i)
    for p in PEZZI:
        a, b = p["inizio"] - T0, p["fine"] - T0
        if a - .05 <= t < b + .25:
            w = HV.measure(p["testo"])
            HV.box(fr, (360 - w) // 2 - 8, 546, (360 + w) // 2 + 8, 563)
            HV.text(fr, p["testo"], (360 - w) // 2, 550)
            break
    HV.text(fr, "@8bititaly", 12, 622)
    return fr


EFFETTI = [("whoosh", .7, .8), ("pop", 1.32, 1), ("swish", 2.0, .8), ("boom", 2.45, .5), ("pop", 3.38, 1), ("pop", 3.46, .8), ("whoosh", 3.75, .6),
           ("pop", 3.92, .8), ("boom", BOTTO, 1), ("whoosh", 4.3, .6), ("pop", 4.48, 1), ("click", 4.75, .8), ("click", 4.9, .8), ("click", 5.05, .8),
           ("riser", 5.3, .5), ("pop", 5.37, .6), ("pop", 5.52, .6), ("pop", 5.64, .6), ("ping", 6.5, .5), ("swish", 7.45, .9), ("sparkle", 8.2, .8)]


def main(a):
    cose(), tab()                                                              # preparati una volta, ereditati dai processi
    if a and a[0] == "prova":
        with ProcessPoolExecutor(4) as ex:
            ff = list(ex.map(disegna, [int(round(float(t) * FPS)) for t in a[1:]]))
        r = [np.concatenate(ff[k:k + 6] + [np.zeros_like(ff[0])] * (6 - len(ff[k:k + 6])), 1) for k in range(0, len(ff), 6)]
        Image.fromarray(np.concatenate(r)).save(f"{OUT}/_prova.png")
        return
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    os.makedirs(f"{OUT}/_cache", exist_ok=True)
    wav = P.audio(VOCE + ".wav", T0, DUR, [(p["inizio"] - T0, p["fine"] - T0) for p in PEZZI], EFFETTI, f"{OUT}/_cache/lettera.wav")
    out, keys = f"{OUT}/05_scena_lettera.mp4", []
    wr = VideoWriter(out, FPS, wav, DUR, size=(360, 640), scale=3)
    with ProcessPoolExecutor(4) as ex:
        for i, f in enumerate(ex.map(disegna, range(N), chunksize=6)):
            wr.write(f)
            if i % 15 == 0 or i == N - 1:
                keys.append((i / FPS, f))
    wr.close()
    contact_sheet(keys, f"{OUT}/05_scena_lettera_contact.png", cols=7, title="Leonardo, scena 4: la lettera (pilota pop-up)")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "scale=720:1280:flags=neighbor", "-c:v", "libx264", "-crf", "24", "-preset", "fast",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out.replace(".mp4", "_ipad.mp4")], check=True)
    subprocess.run([sys.executable, "-m", "engine.qa", out, "--no-loop"])


if __name__ == "__main__":
    main(sys.argv[1:])
