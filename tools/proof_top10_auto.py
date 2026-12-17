"""PROOF di "Top 10 auto 2026" (60 s, inglese, verticale) - PROVA.
Storyboard: tools/storyboard_top10_auto.py (output/top10_auto/03_storyboard.png). Copione: docs/scripts/top10_auto_2026.md.
Voce: tools/voce_top10_auto.py (audio/voice/top10_auto/). Musica chiptune 120 BPM in codice + effetti.

    python3 -m tools.proof_top10_auto tutto        # fotogrammi (4 processi), audio, montaggio, foglio di contatto, QA
    python3 -m tools.proof_top10_auto prova 7 8.5  # solo alcuni istanti -> output/top10_auto/proof_prova.png

Disegno a 360x640 nativi (stessi pezzi dello storyboard: auto in codice, blocchi a base quadrata, grafica separata)
-> 3x nearest = 1080x1920. Blocchi in fila nel mondo: la camera scorre verso il blocco nuovo (parallasse di cielo e paese); per la Panda sale.
Loop: l'ultimo mezzo secondo è il primo fotogramma dell'hook (stesso angolo del bagliore).
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image

from engine.gfx import arcade_font as AF
from engine.gfx import hud_v2 as HV
from tools import storyboard_top10_auto as SB

W, H = SB.W, SB.H
FPS, DUR = 30, 60.0
N = int(DUR * FPS)
OUT = SB.OUT
TMP = os.path.join(OUT, "_proof")
VOCE = os.path.join("audio", "voice", "top10_auto", "voce.wav")
V = json.load(open(os.path.join("audio", "voice", "top10_auto", "pezzi.json")))["pezzi"]

ORD = SB.ORDINE
# inizio della scena di ogni auto (s); la Panda ha la sua salita lunga
T_AUTO = {"yaris": 6.0, "mg_zs": 10.0, "aygo_x": 14.0, "clio": 18.0, "yaris_cross": 22.0, "c3": 26.0,
          "grande_panda": 30.0, "sandero": 34.0, "avenger": 39.0, "panda": 44.0}
SCIVOLA = 0.30          # la camera scivola dal blocco prima al nuovo
SALITA = 1.20           # il blocco sale dal pavimento
RITARDO = {"avenger": 0.5}  # un battito di pausa prima della n.2
T_LARGA = 48.9          # pull-back sui 4 blocchi
T_FINALE = 54.0         # chiusura in IMPACT
T_LOOP = 59.5           # si torna al primo fotogramma dell'hook
GIRI = 45.0             # gradi al secondo del bagliore (periodo 1 s: torna uguale a ogni secondo)
CX = 210


def ease_out(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def ease_back(u, k=1.4):
    """Sale, supera un poco la cima e si assesta."""
    u = min(1.0, max(0.0, u))
    return 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2


# ----------------------------------------------------------------------------------------------- voce
def livelli():
    with wave.open(VOCE) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch).mean(1) / 32768
    hop = sr // FPS
    env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if (i + 1) * hop <= len(x) else 0.0
                    for i in range(N)])
    ref = np.percentile(env[env > 1e-4], 90)
    lv = np.where(env < 0.12 * ref, 0, np.where(env < 0.5 * ref, 1, 2))
    lv[1::2] = lv[0::2][:len(lv[1::2])]
    return lv


LV = None


def battuta(t):
    """Indice del pezzo di voce che si legge all'istante t (resta finché parte il successivo, al massimo +1,2 s)."""
    for k, p in enumerate(V):
        fine = min(p["fine"] + 1.2, V[k + 1]["inizio"] - 0.05) if k + 1 < len(V) else p["fine"] + 1.2
        if p["inizio"] - 0.1 <= t < fine:
            return k
    return None


def alex(fr, i, t):
    k = battuta(t)
    if k is None:
        return
    p = V[k]
    talk = int(LV[i]) if p["inizio"] <= t <= p["fine"] else 0
    expr = "capisci" if "Capisci" in p["testo"] else "sicuro"
    pop = i - int(round((p["inizio"] - 0.1) * FPS))
    SB.cerchio(fr, p["testo"], i, expr=expr, talk=talk, pop=pop)


# ----------------------------------------------------------------------------------------------- scene
def blocco(fr, key, cx, prog, cam_y=0, flash=False):
    """Blocco con l'auto, salito di `prog` (0..1+) dal pavimento: sotto il pavimento non si vede (taglio netto)."""
    im, foot = SB.spr(key, SB.S, SB.H_BLOCCO[key])
    if flash:
        im = im.copy()
        m = im[..., 3] > 0
        im[..., :3][m] = (im[..., :3][m].astype(int) * 0.5 + 128).astype(np.uint8)
    terra = SB.TERRA + cam_y
    alto = SB.H_BLOCCO[key] * SB.S * 0.99                     # quanto il blocco sporge quando è tutto su
    y = int(round(terra - im.shape[0] + (1 - prog) * alto))
    h = max(0, min(im.shape[0], terra - y))
    if h > 0:
        SB.incolla(fr, im[:h], cx - foot[0], y)
    return y, y + foot[1]


# camera che si muove: i blocchi stanno in fila nel mondo (uno ogni PASSO px), la camera scorre verso il nuovo
# blocco mentre sale; cielo e paese scorrono più lenti (parallasse), così si capisce che si muove la camera.
PAN = 0.60              # durata del movimento di camera verso il blocco nuovo
P_CIELO, P_PAESE = 0.06, 0.35
_STRISCE = {}


def strisce():
    if not _STRISCE:
        largo = SB.PASSO * len(ORD)
        cielo = np.zeros((H, W + int(largo * P_CIELO) + 4, 3), np.uint8)
        SB.cielo(cielo, con_luna=False)
        sil = np.zeros((H, W + int(largo * P_PAESE) + 4, 3), np.uint8)
        SB.paese(sil, 320, (255, 255, 255))
        _STRISCE["cielo"], _STRISCE["paese"] = cielo, sil[..., 0] > 0
    return _STRISCE["cielo"], _STRISCE["paese"]


def fondo(fr, cam_x, cam_y=0):
    cielo, sil = strisce()
    x0 = int(round(cam_x * P_CIELO))
    fr[:] = cielo[:, x0:x0 + W]
    SB.luna(fr)
    base = SB.ORIZZ + 8 + int(round(cam_y * 0.6))
    xs = int(round(cam_x * P_PAESE))
    m = sil[:, xs:xs + W]
    dy = base - 320
    if dy >= 0:
        fr[dy:][m[:H - dy]] = SB.SILHOUETTE
    else:
        fr[:H + dy][m[-dy:]] = SB.SILHOUETTE
    if base < H:
        fr[base:] = SB.PAVIMENTO


def camera_x(t, n):
    a = T_AUTO[ORD[n]]
    if n == 0:
        return 0.0
    return SB.PASSO * (n - 1 + ease_io((t - a) / PAN))


def ease_io(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def numero_grande(fr, n, x, y_basso):
    """#10, #9 ... in grande (ARCADE oro x2) sopra il nome dell'auto."""
    im = np.asarray(AF.render(f"#{10 - n}", "gold", 2))
    SB.incolla(fr, im, x - im.shape[1] // 2, y_basso - im.shape[0])


def titolo(fr, key, n, x, top):
    et = np.asarray(SB.AS.etichetta(SB.AUTO[key][0]))
    y_et = top - et.shape[0] - 6
    SB.incolla(fr, et, x - et.shape[1] // 2, y_et)
    numero_grande(fr, n, x, y_et - 4)


def scena_fila(i, t, key):
    """Scene 10..1: la camera scorre verso il blocco nuovo, il blocco sale dal pavimento col numero che conta;
    in cima: #N grande, MARCA/MODELLO. Per la Panda (n.1) la salita è lunga e la camera sale con lei."""
    n = ORD.index(key)
    a = T_AUTO[key]
    u = t - a
    panda = key == "panda"
    cam = camera_x(t, n)
    r0 = 0.25 + RITARDO.get(key, 0.0)
    dur = 3.0 if panda else SALITA
    v = (u - r0) / dur
    prog = (ease_back(v, 0.8) if panda else ease_back(v)) if v > 0 else 0.0
    cam_y = 0
    if panda:
        cima0 = SB.TERRA - prog * SB.H_BLOCCO[key] * SB.S * 0.99
        cam_y = int(round(max(0.0, 290 - cima0)))               # la camera sale e tiene la cima a y 290
    fr = np.zeros((H, W, 3), np.uint8)
    fondo(fr, cam, cam_y)
    for k in range(max(0, n - 2), n):                            # i blocchi già saliti, in fila
        blocco(fr, ORD[k], int(round(CX + k * SB.PASSO - cam)), 1.0, cam_y)
    x = int(round(CX + n * SB.PASSO - cam))
    if v > 0:
        top, cima = blocco(fr, key, x, prog, cam_y, flash=0 <= u - r0 < 0.1)
        if panda and 0 < v < 1:                                  # linee di velocità sul blocco che sale
            for k in range(5):
                xx = x - 60 + k * 26
                y0 = (int(t * 900) + k * 53) % 300 + 260
                fr[y0:y0 + 40, xx:xx + 2] = (255, 246, 210)
        dx, _ = SB.faccia(key)
        SB.numero(fr, key, x + dx, cima + 14, valore=int(round(SB.VENDITE[key] * min(1.0, ease_out(v)))))
        if v >= 1.0:
            titolo(fr, key, n, x, top)
    alex(fr, i, t)
    SB.firma(fr)
    return fr


def scena_hook(i, t):
    ang = (t * GIRI) % 360
    if t >= T_LOOP:                                            # loop: identico al primo fotogramma
        return SB.scena_hook(ORD[0], 0.0, None, titoli=True)
    b = min(9, int(t / 0.5))
    key = ORD[b] if t < 5.0 else "grande_panda"
    titoli = t < 5.5
    k = battuta(t)
    voce = V[k]["testo"] if k is not None and V[k]["inizio"] < 6.0 else None
    return SB.scena_hook(key, ang, voce, titoli=titoli)


def scena_larga(i, t):
    fr = SB.scena_panda_larga(i, testo=None, scritte=t >= 49.0)
    alex(fr, i, t)
    return fr


def scena_finale(i, t):
    u = t - T_FINALE
    fr = SB.scena_finale(i, ang=(t * GIRI) % 360, testo="", scritta=min(3, 1 + int(u / 0.5)))
    alex(fr, i, t)
    return fr


def disegna(i):
    t = i / FPS
    if t < 6.0 or t >= T_LOOP:
        return scena_hook(i, t)
    if t >= T_FINALE:
        return scena_finale(i, t)
    if t >= T_LARGA:
        return scena_larga(i, t)
    key = [k for k in ORD if T_AUTO[k] <= t][-1]
    return scena_fila(i, t, key)


# ----------------------------------------------------------------------------------------------- render
def _init():
    global LV
    LV = livelli()


def _parte(rng):
    _init()
    for i in range(*rng):
        p = os.path.join(TMP, f"{i:04d}.png")
        Image.fromarray(disegna(i)).save(p)
    return rng


def fotogrammi(proc=4):
    os.makedirs(TMP, exist_ok=True)
    passo = math.ceil(N / proc)
    with Pool(proc) as pool:
        for r in pool.imap_unordered(_parte, [(a, min(N, a + passo)) for a in range(0, N, passo)]):
            print("  fatto", r, flush=True)


# ----------------------------------------------------------------------------------------------- audio
def musica(dur):
    """Chiptune 120 BPM: tarantella del motore (sezioni A-D), più piena dalla salita della Panda."""
    from engine.audio import synth as S
    piano = [(0, "A"), (6, "A"), (14, "B"), (22, "A"), (30, "B"), (38, "C"), (44, "D"), (54, "A")]
    return S.music_italian(dur, piano)[: int(dur * S.SR)]


def audio():
    """VOCE > MUSICA > EFFETTI. Effetti: pop a ogni cambio d'auto nell'hook, whoosh quando la camera scivola,
    riser mentre il blocco sale, ping quando si assesta, boom sulla Panda. -14 LUFS, picco <= -1,5 dBTP."""
    from engine.audio import synth as S
    sr = S.SR
    n = int(DUR * sr)
    voce = S.load_wav(VOCE, DUR)[:n]
    if voce.ndim == 1:
        voce = np.stack([voce, voce], 1)
    mus = musica(DUR)
    if mus.shape[0] < n:
        mus = np.pad(mus, ((0, n - mus.shape[0]), (0, 0)))
    fx = np.zeros((n, 2))

    def metti(kind, t, g=1.0):
        s = S.sfx(kind)
        if s.ndim == 1:
            s = np.stack([s, s], 1)
        i = int(t * sr)
        e = min(n, i + len(s))
        if i < n:
            fx[i:e] += s[:e - i] * g

    for b in range(10):
        metti("pop", b * 0.5, 0.8)
    metti("whoosh", 5.75)
    for k, a in T_AUTO.items():
        r0 = 0.25 + RITARDO.get(k, 0.0)
        if k != "yaris":
            metti("whoosh", a, 0.7)
        metti("riser", a + r0, 0.5)
        metti("ping", a + r0 + (3.0 if k == "panda" else SALITA) * 0.8, 0.9)
    metti("boom", T_AUTO["panda"] + 0.25 + 2.4, 0.4)
    metti("whoosh", T_LARGA - 0.1)
    metti("pop", 49.0)
    metti("whoosh", T_FINALE - 0.15)
    for k in range(3):
        metti("pop", T_FINALE + 0.5 * k, 0.8)
    metti("whoosh", T_LOOP - 0.1)
    from engine.audio.song_columbus import lowpass as _lp           # effetti senza bassi: il polso resta la cassa
    fx = np.stack([c - _lp(c.astype(np.float64), 220, 2) for c in fx.T], 1)
    spans = [(p["inizio"], p["fine"]) for p in V]
    parla = np.zeros(n, bool)
    for a, b in spans:
        parla[int(a * sr):int(b * sr)] = True
    rv = float(np.sqrt(np.mean(voce[parla] ** 2)) + 1e-12)
    rm = float(np.sqrt(np.mean(mus ** 2)) + 1e-12)
    rf = float(np.sqrt(np.mean(fx[np.abs(fx).max(1) > 1e-3] ** 2)) + 1e-12)
    unite = []                                                      # pause brevi: la musica resta giù (niente sbalzi)
    for a, b in spans:
        if unite and a - unite[-1][1] < 0.8:
            unite[-1] = (unite[-1][0], b)
        else:
            unite.append((a, b))
    dm = S.duck_env(DUR, unite, 10 ** (-6 / 20), 0.25)[:n, None]
    df = S.duck_env(DUR, spans, 10 ** (-6 / 20), 0.05)[:n, None]
    mix = voce + mus * (10 ** (-11 / 20) * rv / rm) * dm + fx * (10 ** (-14 / 20) * rv / rf) * df
    # cassa sub (50 Hz) morbida su ogni battito, sotto la voce: tiene il polso a 120 BPM anche mentre si parla
    tk = np.arange(int(0.35 * sr)) / sr
    kk = np.sin(2 * np.pi * np.cumsum(50 * (1 + 1.5 * np.exp(-tk * 30))) / sr) * np.exp(-tk * 9)
    kick = np.zeros(n)
    for b in range(int(DUR / 0.5)):
        i = int(b * 0.5 * sr)
        e = min(n, i + len(kk))
        kick[i:e] += kk[:e - i]
    # tappeto basso continuo (pedale di La, 55 Hz) molto piano: la musica ha delle pause a fine frase e il silenzio
    # nei bassi farebbe leggere al QA un colpo finto a ogni ripartenza
    tt = np.arange(n) / sr
    ped = np.sin(2 * np.pi * 55 * tt) * (0.8 + 0.2 * np.sin(2 * np.pi * 2 * tt))
    mix = mix + (ped * float(np.sqrt(np.mean(mix ** 2))) * 10 ** (-24 / 20) / float(np.sqrt(np.mean(ped ** 2))))[:, None]
    mix = mix + (kick * float(np.sqrt(np.mean(mix ** 2))) * 10 ** (-11 / 20) / float(np.sqrt(np.mean(kick ** 2))))[:, None]
    os.makedirs(TMP, exist_ok=True)
    raw = os.path.join(TMP, "audio_raw.wav")
    S.write_wav(raw, mix)
    out = os.path.join(TMP, "audio.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    f"apad,atrim=0:{DUR},afade=t=in:d=0.02,afade=t=out:st={DUR - 0.02}:d=0.02,"
                    "lowpass=f=11000,alimiter=limit=0.45:attack=1:release=40,loudnorm=I=-14:TP=-3:LRA=11",
                    "-ar", "48000", "-ac", "2", out], check=True)
    return out


def monta(nome="proof_top10_auto"):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    out = os.path.join(OUT, f"{nome}.mp4")
    wr = VideoWriter(out, FPS, audio(), DUR, size=(W, H), scale=3)
    keys = []
    for i in range(N):
        img = np.asarray(Image.open(os.path.join(TMP, f"{i:04d}.png")).convert("RGB"))
        wr.write(img)
        if i % 15 == 0 or i == N - 1:
            keys.append((i / FPS, img))
    wr.close()
    contact_sheet(keys, os.path.join(OUT, f"{nome}_contact.png"), cols=12,
                  title="Top 10 auto 2026 - proof (60 s, un fotogramma ogni 0,5 s)")
    print("  scritto", out)
    return out


def prova(tempi):
    _init()
    tiles = [disegna(int(round(t * FPS))) for t in tempi]
    sh = np.concatenate([np.pad(x, ((0, 0), (0, 6), (0, 0))) for x in tiles], axis=1)
    p = os.path.join(OUT, "proof_prova.png")
    Image.fromarray(sh).save(p)
    print(p)


def main(argv):
    if argv and argv[0] == "prova":
        prova([float(x) for x in argv[1:]])
    elif argv and argv[0] == "tutto":
        fotogrammi()
        out = monta()
        subprocess.run([sys.executable, "-m", "engine.qa", out])
    elif argv and argv[0] == "monta":
        out = monta()
        subprocess.run([sys.executable, "-m", "engine.qa", out])


if __name__ == "__main__":
    main(sys.argv[1:])
