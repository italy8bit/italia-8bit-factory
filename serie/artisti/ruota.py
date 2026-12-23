"""INTRO FISSA della serie "Italian Artists Explained in 1 Minute": carosello degli artisti (disegni di Giulio, 23/12/2026).
Stile IMPACT: piazzetta al tramonto sotto un verde trasparente; scorrono da sinistra a destra NOME e, sotto, il quadro col
contorno avorio (nessun riquadro). Quello scelto fa un pop leggero con fasci di luce dietro. Tempi, camera, musica e
suoni sono sempre gli stessi: cambia SOLO l'artista scelto.

    python3 -m serie.artisti.ruota leonardo            # -> output/artisti/intro_leonardo.mp4 + foglio di contatto + QA
    python3 -m serie.artisti.ruota leonardo prova 0 3.6 8.3   # solo alcuni istanti
    python3 -m serie.artisti.ruota sfondo              # rifà la piazza (già salvata: serve solo se cambia)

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

W, H, FPS, DUR = 360, 640, 30, 7.0
N = int(FPS * DUR)
OUT = "output/artisti"
CACHE = os.path.join(OUT, "_cache")
ARTISTI = json.load(open("serie/artisti/artisti.json"))
ORD = list(ARTISTI)
CX, CY = 180, 322                                    # centro del quadro
OW, OH = 160, 240                                    # quadro (2:3)
PASSO, RIMPICC = 360, 0.30
# curva di velocità disegnata da Giulio (23/12): picco, crollo entro il primo secondo, poi lenta e costante, infine si ferma
T_SCELTO, I_SCELTO = 5.0, 12                         # si ferma a 5 s sul posto 12
VEL0, CROLLO, T_FRENO = 16.0, 0.23, 3.5              # quadri al secondo in partenza; rapidità del crollo (s); inizio della frenata finale
LENTA = (I_SCELTO - VEL0 * CROLLO) / (T_FRENO - CROLLO + (T_SCELTO - T_FRENO) / 2)     # velocità lenta: circa 2 al secondo
TRASPARENZA = 0.80                                   # quanto il verde copre la piazza
PED, KICK = -24, -11                                 # dB sotto il mix: tappeto basso e cassa
PIAZZA = "serie/artisti/piazza.mp4"                  # sfondo già reso e salvato nel progetto
PERIODO = 5.0                                        # giro della piazza


# ------------------------------------------------------------------------------------------- movimento
def posto(t):
    """Posto del mazzo al centro all'istante t (integrale della curva di velocità di Giulio)."""
    if t <= 0:
        return t * VEL0                               # prima dell'inizio gira già: serve al loop di fine episodio
    t = min(t, T_SCELTO)
    p = LENTA * min(t, T_FRENO) + (VEL0 - LENTA) * CROLLO * (1 - math.exp(-t / CROLLO))
    if t > T_FRENO:                                   # frenata finale, uniforme fino a zero
        d = T_SCELTO - T_FRENO
        p += LENTA * d / 2 * (1 - (1 - (t - T_FRENO) / d) ** 2)
    return I_SCELTO if t >= T_SCELTO else p


ULTIMI = 7                                           # posti che si vedono piano: qui l'artista scelto non passa mai prima


def mazzo(scelto):
    """Funzione posto -> artista. L'inizio (tutti i posti tranne gli ultimi) è identico in tutti gli episodi."""
    fila = ORD[4:] + ORD[:4]
    posti = {}
    altri = [a for a in ORD[::-1] if a not in (scelto, fila[(I_SCELTO - ULTIMI - 1) % 10])]
    n = ULTIMI
    posti.update({I_SCELTO - ULTIMI + k: altri[k] for k in range(n)})
    posti[I_SCELTO] = scelto
    posti.update({I_SCELTO + 1 + k: altri[(n + k) % len(altri)] for k in range(3)})
    return lambda j: posti[j] if j in posti else fila[j % 10]


# ------------------------------------------------------------------------------------------- nome e quadro
VERDI = np.array([(0x1E, 0x3E, 0x06), (0x42, 0x73, 0x08), (0x7E, 0x9B, 0x17), (0xB2, 0xC9, 0x46), (0xF9, 0xFA, 0xCD)], float)
AVORIO, SCURO = (0xFB, 0xF6, 0xE2), (0x14, 0x2A, 0x04)       # Bibbia 8.2 e 8.3
ORO = [(110, 62, 20), (200, 132, 40), (244, 196, 84), (255, 236, 160)]


def _rett(a, x0, y0, x1, y1, col):
    a[y0:y1, x0:x1, :3] = col
    a[y0:y1, x0:x1, 3] = 255


@functools.lru_cache(256)
def scritta(testo, cella, oro=False):
    """Parola IMPACT col font ARCADE disegnato con caselle di `cella` pixel: faccia crema (o oro), estrusione e bordo verdi."""
    vecchia, AF.CELL = AF.CELL, cella
    try:
        m = np.pad(AF.text_mask(testo, spacing=2), 6)
    finally:
        AF.CELL = vecchia
    est = np.zeros_like(m)
    for k in range(1, cella + 1):
        est[k:] |= m[:-k]
    bordo = AF._dilate(m | est, 2)
    a = np.zeros((*m.shape, 4), np.uint8)
    a[bordo] = (*SCURO, 255)
    a[est] = (*VERDI[1].astype(int), 255)
    u = np.clip((np.arange(m.shape[0]) - 6) / (m.shape[0] - 12), 0, .999)
    fasce = [(255, 240, 150), (254, 214, 84), (248, 172, 50), (236, 128, 36)] if oro else [(255, 255, 244), AVORIO, AVORIO, (238, 232, 160)]
    a[m, :3] = np.array(fasce, np.uint8)[(u * 4).astype(int)][:, None].repeat(m.shape[1], 1)[m]
    a[m, 3] = 255
    return a


@functools.lru_cache(256)
def quadro(chi, mille):
    """Quadro con cornice d'oro e contorno avorio continuo di 4 px, ridisegnato alla misura richiesta."""
    s = mille / 1000
    ow, oh, r = int(round(OW * s / 2)) * 2, int(round(OH * s / 2)) * 2, 12
    a = np.zeros((oh + 2 * r, ow + 2 * r, 4), np.uint8)
    for q, c in ((12, SCURO), (11, AVORIO), (7, (30, 14, 10)), (6, ORO[3]), (5, ORO[2]), (3, ORO[1]), (2, ORO[0]), (1, (30, 14, 10))):
        _rett(a, r - q, r - q, r + ow + q, r + oh + q, c)
    a[r:r + oh, r:r + ow, :3] = opera(ARTISTI[chi]["opera"], ow, oh)
    return a


def nome(fr, chi, x, cella, s=1.0):
    """NOME e COGNOME sopra il quadro. In corsa si rimpicciolisce col quadro; da fermo è nitido 1:1."""
    righe = [(ARTISTI[chi]["nome"], False)] + ([(ARTISTI[chi]["cognome"], True)] if ARTISTI[chi]["cognome"] else [])
    passo = 10 * cella - 2
    y = CY - OH / 2 * s - 18 - passo * len(righe) * s
    if cella == 4:
        y = 176 - passo * len(righe)
    for testo, oro in righe:
        a = scritta(testo, cella, oro)
        if s < .985:
            im = Image.fromarray(a)
            a = np.asarray(im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BOX))
        incolla(fr, a, int(round(x)) - a.shape[1] // 2, int(round(y)) - 6)
        y += passo * s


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
    """14 fasci di luce verde-crema dietro al quadro, più larghi verso fuori; u = secondi dalla scelta."""
    lung = 420 * (1 - (1 - min(1, u / 0.35)) ** 3)
    passo = 360 / 14
    a = (_ANG + u * 9) % passo - passo / 2              # giro lento
    pari = np.floor(((_ANG + u * 9) % 360) / passo) % 2 == 0
    largo = np.where(pari, 6.2, 4.0) * (1 + 0.10 * math.sin(2 * math.pi * u))     # respiro: un giro ogni 2 battiti
    forza = np.clip((lung - _DIST) / 90, 0, 1) * np.clip(1.2 - _DIST / 620, 0, 1)
    fuori = np.clip((largo - np.abs(a)) / 1.4, 0, 1) * forza
    dentro = np.clip((largo * .45 - np.abs(a)) / 1.0, 0, 1) * forza
    for m, col, k in ((fuori, VERDI[3], .85), (dentro, VERDI[4], .95)):
        q = (m > _B)[..., None] * k
        fr[:] = (fr * (1 - q) + np.array(col) * q).astype(np.uint8)
    # alone attorno al riquadro
    dx, dy = np.maximum(0, np.abs(_X - CX) - OW / 2 - 12), np.maximum(0, np.abs(_Y - CY) - OH / 2 - 12)
    m = np.clip(1 - np.hypot(dx, dy) / 34, 0, 1) * min(1, u / .15)
    fr[m * .8 > _B] = VERDI[4]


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
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264rgb", "-qp", "0", "-preset", "veryslow", PIAZZA]            # senza perdita: pixel identici
    subprocess.run(cmd, input=np.stack(out).tobytes(), check=True)


@functools.lru_cache(64)
def verde(k):
    """Verde IMPACT a trasparenza: la luce della piazza diventa verde (5 toni, dithering), sotto resta un po' del colore vero."""
    f = np.asarray(_piazza()[k], float)
    lum = np.clip((f @ (.3, .59, .11) - 18) / 150, 0, 1) ** .8 * 3.1
    q = np.clip(np.floor(lum + _B), 0, 3).astype(int)
    return VERDI[q] * TRASPARENZA + f * (1 - TRASPARENZA)


@functools.lru_cache(1)
def _piazza():
    if not os.path.exists(PIAZZA):
        sfondo()
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", PIAZZA, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)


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
            s, chi = 1 - RIMPICC * min(1, abs(d)), self.mazzo(j)
            scelto = u >= 0
            if scelto:
                s = pop(u)
            mille = 1000 if abs(s - 1) < .012 else int(round(s * 100)) * 10
            a, x = quadro(chi, mille), CX + d * PASSO
            incolla(fr, a, int(round(x)) - a.shape[1] // 2, CY - a.shape[0] // 2)
            nome(fr, chi, x, 4 if scelto else 3, 1.0 if scelto else mille / 1000)

    def disegna(self, i):
        t = i / FPS
        u = t - T_SCELTO
        base = (verde(i % int(PERIODO * FPS)) * (1 if u < 0 else 1 - .22 * min(1, u / .2))).astype(np.uint8)
        if u >= 0:
            raggi(base, u + 1 / FPS)
            if u < .1:                                  # lampo chiaro della scelta, solo dietro al quadro
                base = (base * .45 + VERDI[4] * .55).astype(np.uint8)
        passo = abs(posto(t + .5 / FPS) - posto(t - .5 / FPS)) * PASSO if u < 0 else 0
        n = min(16, 2 + int(passo * .75 / 7)) if passo > 26 else 1                      # scia di movimento quando corre
        if n == 1:
            fr = base
            self._carosello(fr, t)
        else:
            acc = np.zeros((H, W, 3), np.float32)
            for q in range(n):
                f = base.copy()
                self._carosello(f, t + (q / (n - 1) - .5) * .75 / FPS)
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
    metti("whoosh", 0.0, .6)
    metti("riser", T_SCELTO - 1.1, .6)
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
    contact_sheet(keys, os.path.join(OUT, f"intro_{scelto}_contact.png"), cols=5, title=f"Intro serie artisti: {scelto}")
    ipad = out.replace(".mp4", "_ipad.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "scale=720:1280:flags=neighbor", "-c:v", "libx264", "-crf", "24",
                    "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", ipad], check=True)
    subprocess.run([sys.executable, "-m", "engine.qa", out, "--no-loop"])


def foglio():
    """Il momento della scelta per tutti gli artisti, in un solo PNG."""
    with ProcessPoolExecutor(4) as ex:
        fr = list(ex.map(_scelta, ORD))
    righe = [np.concatenate(fr[k:k + 5], 1) for k in range(0, len(fr), 5)]
    Image.fromarray(np.concatenate(righe, 0)).save(os.path.join(OUT, "03_scelta_tutti.png"))


def _scelta(a):
    return Intro(a).disegna(int(6.0 * FPS))


def main(a):
    os.makedirs(OUT, exist_ok=True)
    if a[0] == "sfondo":
        sfondo()
    elif a[0] == "foglio":
        foglio()
    elif len(a) > 2 and a[1] == "prova":
        intro = Intro(a[0])
        Image.fromarray(np.concatenate([intro.disegna(int(round(float(t) * FPS))) for t in a[2:]], 1)).resize(
            (W * 2 * len(a[2:]), H * 2), Image.NEAREST).save(os.path.join(OUT, "_prova.png"))
    else:
        if a[0] not in ARTISTI:
            sys.exit(f"Artista sconosciuto: {a[0]}. Disponibili: {', '.join(ORD)}. Per aggiungerne uno: serie/artisti/LEGGIMI.md")
        video(a[0])


if __name__ == "__main__":
    main(sys.argv[1:])
