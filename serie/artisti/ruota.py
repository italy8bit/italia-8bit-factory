"""INTRO FISSA della serie "Italian Artists Explained in 1 Minute": carosello degli artisti (disegno di Giulio, 23/12/2026).
Riquadri che scorrono da sinistra a destra (NOME, COGNOME, opera al centro); quello scelto fa un pop leggero con
fasci di luce dietro. Tempi, camera, musica e suoni sono sempre gli stessi: cambia SOLO l'artista scelto.

    python3 -m serie.artisti.ruota leonardo            # -> output/artisti/intro_leonardo.mp4 + foglio di contatto + QA
    python3 -m serie.artisti.ruota leonardo prova 0 3.6 8.3   # solo alcuni istanti
    python3 -m serie.artisti.ruota sfondo              # rifà la piazza (una volta sola, poi resta in cache)

Serve la voce: serie/artisti/voce.py. Uso negli episodi: `Intro("leonardo").disegna(i)` dà il fotogramma i (360x640).
"""
from __future__ import annotations

import functools
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

from engine.gfx import arcade_font as AF
from engine.gfx import hud_v2 as HV
from serie.artisti.opere import opera

W, H, FPS, DUR = 360, 640, 30, 10.0
N = int(FPS * DUR)
OUT = "output/artisti"
CACHE = os.path.join(OUT, "_cache")
ARTISTI = json.load(open("serie/artisti/artisti.json"))
ORD = list(ARTISTI)
CHIAMATI = ("michelangelo", "raffaello", "botticelli", "caravaggio")
RISERVA = "leonardo"
# misure dal disegno di Giulio (px nativi): box 214x336 al centro del telefono, nome e cognome sopra, opera in mezzo
CX, CY, BW, BH = 180, 336, 214, 336
OW, OH, Y_NOME, Y_COGNOME, Y_OPERA = 132, 198, 20, 45, 88
PASSO, RIMPICC = 270, 0.30
T_NOMI, T_SCELTO = (3.5, 4.25, 5.0, 5.75), 8.0
I_NOMI, I_SCELTO, VEL0 = 13, 26, 4.0                 # posti nel mazzo; velocità iniziale (riquadri al secondo)
PED, KICK = -24, -11                                 # dB sotto il mix: tappeto basso e cassa
PERIODO = 5.0                                        # giro della piazza


# ------------------------------------------------------------------------------------------- movimento
def _pchip(xs, ys, v0):
    x, y = np.array(xs, float), np.array(ys, float)
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    m[0] = v0
    for k in range(1, len(x) - 1):
        if d[k - 1] * d[k] > 0:
            a, b = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (a + b) / (a / d[k - 1] + b / d[k])

    def f(t):
        if t <= x[0]:
            return y[0] + (t - x[0]) * v0             # prima dell'inizio gira già: serve al loop di fine episodio
        if t >= x[-1]:
            return y[-1]
        k = int(np.searchsorted(x, t, "right") - 1)
        u = (t - x[k]) / h[k]
        return ((1 + 2 * u) * (1 - u) ** 2 * y[k] + u * (1 - u) ** 2 * h[k] * m[k]
                + u * u * (3 - 2 * u) * y[k + 1] + u * u * (u - 1) * h[k] * m[k + 1])
    return f


_CH = [(0, 0), (1.2, 4.8), (2.4, 9.4)]
for _k, _t in enumerate(T_NOMI):
    _CH += [(_t + 0.02, I_NOMI + _k - 0.06), (_t + 0.40, I_NOMI + _k + 0.06)]
_CH += [(6.6, 18.4), (7.1, 21.9), (7.5, 24.2), (7.8, 25.55), (T_SCELTO, I_SCELTO)]
posto = _pchip([a for a, _ in _CH], [b for _, b in _CH], VEL0)


def mazzo(scelto):
    """Funzione posto -> artista. Uguale in tutti gli episodi, tranne l'artista scelto (e chi lo sostituisce)."""
    nomi = [RISERVA if a == scelto else a for a in CHIAMATI]
    fila = ORD[4:] + ORD[:4]
    posti = {k: fila[k % 10] for k in range(I_NOMI)}
    if posti[I_NOMI - 1] == nomi[0]:
        posti[I_NOMI - 1] = "canova"
    posti.update({I_NOMI + k: a for k, a in enumerate(nomi)})
    altri = [a for a in ORD[::-1] if a != scelto]
    if altri[0] == nomi[3]:
        altri = altri[1:] + altri[:1]
    posti.update({I_NOMI + 4 + k: altri[k % 9] for k in range(I_SCELTO - I_NOMI - 4)})
    posti[I_SCELTO] = scelto
    dopo = [a for a in altri if a != posti[I_SCELTO - 1]]
    posti.update({I_SCELTO + 1 + k: dopo[k % 8] for k in range(3)})
    return lambda j: posti[j] if j in posti else fila[j % 10]


# ------------------------------------------------------------------------------------------- riquadri
NOTTE, NOTTE2, ORO = (16, 26, 46), (26, 42, 70), [(110, 62, 20), (200, 132, 40), (244, 196, 84), (255, 236, 160)]


def _rett(a, x0, y0, x1, y1, col):
    a[y0:y1, x0:x1, :3] = col
    a[y0:y1, x0:x1, 3] = 255


@functools.lru_cache(256)
def riquadro(chi, mille, acceso=False):
    """Riquadro RGBA alla scala mille/1000, ridisegnato a quella misura (niente bitmap ingrandite)."""
    s = mille / 1000
    w, h = int(round(BW * s / 2)) * 2, int(round(BH * s / 2)) * 2
    a = np.zeros((h, w, 4), np.uint8)
    _rett(a, 0, 0, w, h, (10, 12, 24))
    _rett(a, 1, 1, w - 1, h - 1, ORO[3] if acceso else ORO[1])
    _rett(a, 2, 2, w - 1, h - 1, ORO[2] if acceso else ORO[0])
    _rett(a, 4, 4, w - 4, h - 4, (10, 12, 24))
    # fondo blu notte sfumato con dithering a scacchi
    yy, xx = np.mgrid[5:h - 5, 5:w - 5]
    u = 1 - np.abs(yy / h - .45) * 1.7
    b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
    k = np.clip(np.floor(u * 3 + b[yy % 4, xx % 4]), 0, 3)[..., None] / 3
    a[5:h - 5, 5:w - 5, :3] = np.array(NOTTE) * (1 - k) + np.array((44, 66, 104) if acceso else NOTTE2) * k
    for x in (1, w - 7):                               # angoli
        for y in (1, h - 7):
            _rett(a, x, y, x + 6, y + 6, ORO[2])
            _rett(a, x + 1, y + 1, x + 6, y + 6, ORO[0])
            _rett(a, x + 2, y + 2, x + 4, y + 4, ORO[3])
    ow, oh = int(round(OW * s / 2)) * 2, int(round(OH * s / 2)) * 2
    x0, y0 = (w - ow) // 2, int(round(Y_OPERA * s))
    for r, c in ((7, (8, 8, 16)), (6, ORO[3]), (5, ORO[2]), (3, ORO[1]), (2, ORO[0]), (1, (30, 14, 10))):
        _rett(a, x0 - r, y0 - r, x0 + ow + r, y0 + oh + r, c)
    a[y0:y0 + oh, x0:x0 + ow, :3] = opera(ARTISTI[chi]["opera"], ow, oh)
    im = Image.fromarray(a)
    for testo, stile, y in ((ARTISTI[chi]["nome"], "cream", Y_NOME), (ARTISTI[chi]["cognome"], "gold", Y_COGNOME)):
        t = AF.render(testo, stile)
        if s < 0.985:                                  # solo in movimento; da fermo il testo è sempre nitido 1:1
            t = AF.render(testo, stile, 3)
            q = AF.render(testo, stile)
            t = t.resize((max(1, int(q.width * s)), max(1, int(q.height * s))), Image.BOX)
        im.alpha_composite(t, ((w - t.width) // 2, max(0, int(y * s) - 4)))
    return np.asarray(im)


def incolla(fr, a, x, y):
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    p = a[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.uint16)
    al = p[..., 3:]
    fr[y0:y1, x0:x1] = ((p[..., :3] * al + fr[y0:y1, x0:x1].astype(np.uint16) * (255 - al)) // 255).astype(np.uint8)


# ------------------------------------------------------------------------------------------- luce
_Y, _X = np.mgrid[0:H, 0:W]
_ANG = np.degrees(np.arctan2(_Y - CY, _X - CX))
_DIST = np.hypot(_X - CX, _Y - CY)
_B = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32, (H // 4, W // 4))


def raggi(fr, u):
    """14 fasci dorati dietro al riquadro, più larghi verso fuori; u = secondi dalla scelta."""
    lung = 420 * (1 - (1 - min(1, u / 0.35)) ** 3)
    passo = 360 / 14
    a = (_ANG + u * 9) % passo - passo / 2              # giro lento
    pari = np.floor(((_ANG + u * 9) % 360) / passo) % 2 == 0
    largo = np.where(pari, 6.2, 4.0) * (1 + 0.10 * math.sin(2 * math.pi * u))     # respiro: un giro ogni 2 battiti
    forza = np.clip((lung - _DIST) / 90, 0, 1) * np.clip(1.15 - _DIST / 620, 0, 1)
    fuori = np.clip((largo - np.abs(a)) / 1.4, 0, 1) * forza
    dentro = np.clip((largo * .45 - np.abs(a)) / 1.0, 0, 1) * forza
    for m, col, k in ((fuori, (246, 160, 44), .72), (dentro, (255, 232, 140), .9)):
        q = (m > _B)[..., None] * k
        fr[:] = (fr * (1 - q) + np.array(col) * q).astype(np.uint8)
    # alone attorno al riquadro
    dx, dy = np.maximum(0, np.abs(_X - CX) - BW / 2), np.maximum(0, np.abs(_Y - CY) - BH / 2)
    m = np.clip(1 - np.hypot(dx, dy) / 34, 0, 1) * min(1, u / .15)
    fr[m * .8 > _B] = (255, 226, 130)


def pop(u):
    """Pop leggero: cresce fino al 9% in 0,17 s e si assesta al 5%."""
    if u < 0:
        return 1.0
    if u < .17:
        return 1 + .09 * math.sin(u / .17 * math.pi / 2)
    return 1.05 + .04 * math.exp(-(u - .17) * 14)


# ------------------------------------------------------------------------------------------- sfondo
def sfondo():
    """Piazza italiana al tramonto (world/places/piazzetta.js, approvata), giro di 5 s, palette fissa."""
    from engine.web3d import frames
    from engine.world_video import anim_time, finish_frame, sky_backdrop, video_palette, world_spec
    spec = {"name": "artisti_piazza", "style": "v3", "lang": "en", "bpm": 120, "hud": False, "audio": False, "sky": "tramonto",
            "world3d": {"place": "piazzetta", "loop_period": PERIODO, "wolf": False},
            "scenes": [{"name": "piazza", "duration": PERIODO, "subtitle": [], "events": []}]}
    ws, bd, n = world_spec(spec), sky_backdrop(spec), int(PERIODO * FPS)
    pal = video_palette(spec, ws, bd, n)
    spec["_palette_v3"] = pal
    ts = [i / FPS for i in range(n)]
    out = [finish_frame(f, spec, bd, t) for f, t in zip(frames(ws, [(t, anim_time(spec, t)) for t in ts]), ts)]
    os.makedirs(CACHE, exist_ok=True)
    np.save(os.path.join(CACHE, "piazza.npy"), np.stack(out))


@functools.lru_cache(1)
def _piazza():
    p = os.path.join(CACHE, "piazza.npy")
    if not os.path.exists(p):
        sfondo()
    return np.load(p, mmap_mode="r")


# ------------------------------------------------------------------------------------------- intro
class Intro:
    def __init__(self, scelto):
        self.scelto, self.mazzo = scelto, mazzo(scelto)
        p = f"audio/voice/artisti/intro_{scelto}.json"
        self.voce = json.load(open(p))["pezzi"] if os.path.exists(p) else []

    def _carosello(self, fr, t):
        p, u = posto(t), t - T_SCELTO
        c = int(round(p))
        for j in sorted(range(c - 2, c + 3), key=lambda j: -abs(p - j)):
            d = p - j
            if u >= 0 and j != I_SCELTO:
                continue
            s = 1 - RIMPICC * min(1, abs(d))
            if j == I_SCELTO:
                s *= pop(u)
            mille = 1000 if abs(s - 1) < .012 else int(round(s * 100)) * 10
            a = riquadro(self.mazzo(j), mille, u >= 0 and j == I_SCELTO)
            incolla(fr, a, int(round(CX + d * PASSO)) - a.shape[1] // 2, CY - a.shape[0] // 2)

    def disegna(self, i):
        t = i / FPS
        u = t - T_SCELTO
        base = _piazza()[i % int(PERIODO * FPS)].astype(np.float32) * (.62 if u < 0 else .62 - .17 * min(1, u / .2))
        base = base.astype(np.uint8)
        if u >= 0:
            raggi(base, u + 1 / FPS)
            if u < .1:                                  # lampo dorato della scelta, solo dietro al riquadro
                base = (base * .45 + np.array((255, 214, 110)) * .55).astype(np.uint8)
        passo = abs(posto(t + .5 / FPS) - posto(t - .5 / FPS)) * PASSO if u < 0 else 0
        n = 4 if passo > 18 else 1                      # scia di movimento quando corre
        if n == 1:
            fr = base
            self._carosello(fr, t)
        else:
            acc = np.zeros((H, W, 3), np.float32)
            for q in range(n):
                f = base.copy()
                self._carosello(f, t + (q / (n - 1) - .5) * .55 / FPS)
                acc += f
            fr = (acc / n).astype(np.uint8)
        self.grafica(fr, t)
        return fr

    def grafica(self, fr, t):
        for k, p in enumerate(self.voce):
            fine = min(self.voce[k + 1]["inizio"] if k + 1 < len(self.voce) else DUR, p["fine"] + 1.2 if k + 1 < len(self.voce) else DUR)
            if p["inizio"] - .05 <= t < fine - .05 or (k + 1 == len(self.voce) and t >= p["inizio"]):
                w = HV.measure(p["testo"].replace("*", ""))
                y0 = int(H * .86)
                HV.box(fr, (W - w) // 2 - 8, y0 - 4, (W + w) // 2 + 8, y0 + 13)
                HV.text(fr, p["testo"], (W - w) // 2, y0)
                break
        HV.text(fr, "@8bititaly", 12, H - 18)


# ------------------------------------------------------------------------------------------- audio
def audio(scelto, voce=None, dst=None):
    """VOCE > MUSICA > EFFETTI. Uno scatto per ogni riquadro che passa al centro, rullata, colpo e ping alla scelta."""
    from engine.audio import synth as S
    from engine.audio.song_columbus import lowpass
    sr, n = S.SR, int(DUR * S.SR)
    voce = voce or f"audio/voice/artisti/intro_{scelto}.wav"
    pezzi = json.load(open(voce.replace(".wav", ".json")))["pezzi"]

    def st(x):
        x = np.asarray(x)
        x = np.stack([x, x], 1) if x.ndim == 1 else x
        return np.pad(x[:n], ((0, max(0, n - len(x))), (0, 0)))
    v, mus, fx = st(S.load_wav(voce, DUR)), st(S.music_italian(DUR, [(0, "A")])), np.zeros((n, 2))

    def metti(kind, t, g):
        s = S.sfx(kind)
        s = np.stack([s, s], 1) if s.ndim == 1 else s
        i = int(t * sr)
        fx[i:min(n, i + len(s))] += s[:max(0, n - i)] * g
    prima = -1
    for q in range(int(T_SCELTO * 240)):
        k = int(math.floor(posto(q / 240) + .06))
        if k != prima:
            metti("tick", q / 240, .55)
            prima = k
    metti("whoosh", 6.1, .8)
    metti("riser", 6.9, .6)
    metti("boom", T_SCELTO, .6)
    metti("ping", T_SCELTO + .02, 1.0)
    metti("ping", T_SCELTO + .5, .5)
    fx = np.stack([c - lowpass(c, 160, 2) for c in fx.T], 1)
    spans = [(p["inizio"], p["fine"]) for p in pezzi]
    parla = np.zeros(n, bool)
    for a, b in spans:
        parla[int(a * sr):int(b * sr)] = True
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-12)
    rv, rm, rf = rms(v[parla]), rms(mus), rms(fx[np.abs(fx).max(1) > 1e-3])
    dm = S.duck_env(DUR, spans, 10 ** (-6 / 20), .2)[:n, None]
    df = S.duck_env(DUR, spans, 10 ** (-6 / 20), .05)[:n, None]
    mix = v + mus * (10 ** (-11 / 20) * rv / rm) * dm + fx * (10 ** (-14 / 20) * rv / rf) * df
    tk = np.arange(int(.35 * sr)) / sr                  # cassa morbida su ogni battito: 120 BPM
    kk = np.sin(2 * np.pi * np.cumsum(50 * (1 + 1.5 * np.exp(-tk * 30))) / sr) * np.exp(-tk * 9)
    kick = np.zeros(n)
    for b in range(int(DUR * 2)):
        i = int(b * .5 * sr)
        kick[i:min(n, i + len(kk))] += kk[:n - i]
    tt = np.arange(n) / sr                              # tappeto basso piano (La, 55 Hz): niente vuoti nei bassi
    ped = np.sin(2 * np.pi * 55 * tt) * (.8 + .2 * np.sin(2 * np.pi * 2 * tt))
    mix = mix + (ped * rms(mix) * 10 ** (PED / 20) / rms(ped))[:, None]
    mix = mix + (kick * rms(mix) * 10 ** (KICK / 20) / rms(kick))[:, None]
    os.makedirs(CACHE, exist_ok=True)
    out = dst or os.path.join(CACHE, f"{scelto}.wav")
    raw = out.replace(".wav", "_raw.wav")
    S.write_wav(raw, mix)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"apad,atrim=0:{DUR},afade=t=in:d=0.02,afade=t=out:st={DUR - .02}:d=0.02,"
                    "lowpass=f=11000,alimiter=limit=0.45:attack=1:release=40,loudnorm=I=-14:TP=-3:LRA=11", "-ar", "48000", "-ac", "2", out], check=True)
    return out


# ------------------------------------------------------------------------------------------- comandi
def _parte(a):
    scelto, i0, i1 = a
    intro = Intro(scelto)
    return [intro.disegna(i) for i in range(i0, i1)]


def video(scelto):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    _piazza()
    out = os.path.join(OUT, f"intro_{scelto}.mp4")
    wr = VideoWriter(out, FPS, audio(scelto), DUR, size=(W, H), scale=3)
    keys = []
    with ProcessPoolExecutor(4) as ex:
        i = 0
        for blocco in ex.map(_parte, [(scelto, a, min(N, a + 25)) for a in range(0, N, 25)]):
            for f in blocco:
                wr.write(f)
                if i % 15 == 0 or i == N - 1:
                    keys.append((i / FPS, f))
                i += 1
    wr.close()
    contact_sheet(keys, os.path.join(OUT, f"intro_{scelto}_contact.png"), cols=7, title=f"Intro serie artisti: {scelto}")
    subprocess.run([sys.executable, "-m", "engine.qa", out, "--no-loop"])


def provini():
    """Un solo MP4 con le voci candidate del narratore, sullo stesso testo e con la musica."""
    from engine.video import VideoWriter
    voci = [("A", "bm_george", "MAN, BRITISH"), ("B", "am_fenrir", "MAN, AMERICAN"), ("C", "af_heart", "WOMAN, AMERICAN")]
    wav = [audio("leonardo", f"audio/voice/artisti/provino_{v}.wav", os.path.join(CACHE, f"prov_{l}.wav")) for l, v, _ in voci]
    tutto = os.path.join(CACHE, "provini.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + [x for w in wav for x in ("-i", w)]
                   + ["-filter_complex", "concat=n=3:v=0:a=1", tutto], check=True)
    wr = VideoWriter(os.path.join(OUT, "02_provini_voce.mp4"), FPS, tutto, DUR * 3, size=(W, H), scale=3)
    for l, _, nota in voci:
        fr = (_piazza()[0] * .4).astype(np.uint8)
        for testo, st, sc, y in (("VOICE", "cream", 2, 200), (l, "gold", 6, 260), (nota, "cream", 1, 400)):
            t = np.asarray(AF.render(testo, st, sc))
            incolla(fr, t, CX - t.shape[1] // 2, y)
        for _ in range(N):
            wr.write(fr)
    wr.close()


def main(a):
    os.makedirs(OUT, exist_ok=True)
    if a[0] == "sfondo":
        sfondo()
    elif a[0] == "provini":
        provini()
    elif len(a) > 2 and a[1] == "prova":
        intro = Intro(a[0])
        Image.fromarray(np.concatenate([intro.disegna(int(round(float(t) * FPS))) for t in a[2:]], 1)).resize(
            (W * 2 * len(a[2:]), H * 2), Image.NEAREST).save(os.path.join(OUT, "_prova.png"))
    else:
        video(a[0])


if __name__ == "__main__":
    main(sys.argv[1:])
