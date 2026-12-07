"""PRIMO VIDEO DI PROVA CON ALEX (7/12): porticciolo ligure di GIORNO (sfondo 3D stile v3, foglio degli orari).

Alex (boss di quartiere, sornione: docs/lupo_voce.md nel ramo dello stile v3) entra camminando di profilo da destra,
si ferma, si gira di 3/4 verso chi guarda, saluta, poi parla con la voce del titolare (audio/voice/alex/prova_voce.wav):
zampa sul fianco, indica chi guarda, chiude con l'occhiolino. Bocca a tempo con la voce (volume per fotogramma),
respiro, ciglia, coda e orecchie da characters/alex_anim.py. Tutto ridisegnato a ogni posa (pose "a due").

Sfondo: fotogrammi 360x640 del porto di giorno calcolati con il motore 3D del ramo dello stile v3
(`tools/fogli_orari.spec_for("porto_largo", "giorno")`), salvati in un file .npy (argomento 1).
Uso: python3 -m tools.alex_prova_porto <sfondo.npy> -> output/alex/08_prova_porto.mp4 + _contact.png
"""
from __future__ import annotations

import dataclasses
import math
import sys
import wave

import numpy as np

from characters import alex as A
from characters import alex_anim as AA
from characters import lupo_mani as M
from characters import lupo_walk as Lw
from characters.base import lupo_base_v2 as B
from engine.audio import synth as S
from engine.gfx import draw as D

FPS = 30
W, H = 360, 640
DUR = 16.0
K = 1.25
G = 600                          # suolo (piedi) sulla banchina
X_STOP = 196
WALK_T = 3.0                     # 3 passi doppi (1 s ciascuno), l'ultimo rallenta fino a fermarsi
TURN_T = 3.4                     # si gira di 3/4
WAVE = (3.9, 5.0)                # saluto
VOICE_T = 5.1                    # parte la voce
P = B.palette("notte", eyes="verde")
VOICE = "audio/voice/alex/prova_voce.wav"


# ---------------------------------------------------------------------------- voce: volume per fotogramma
def _voice():
    with wave.open(VOICE) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
        return a, w.getframerate()


VOX, VSR = _voice()


def _levels():
    mono = VOX.mean(axis=1)
    n = VSR // FPS
    r = np.array([np.sqrt((mono[i * n:(i + 1) * n] ** 2).mean()) for i in range(len(mono) // n)])
    r = r / (np.percentile(r, 95) + 1e-9)
    return np.where(r < 0.18, 0, np.where(r < 0.55, 1, 2))


LEV = _levels()


def bocca(f):
    """0 chiusa, 1 mezza, 2 aperta (a due fotogrammi, come le pose)."""
    i = (f - f % 2) - round(VOICE_T * FPS)
    return int(LEV[i]) if 0 <= i < len(LEV) else 0


# ---------------------------------------------------------------------------- braccia: pose interpolate
def _mix(a, b, u):
    u = u * u * (3 - 2 * u)
    num = {f.name: getattr(a, f.name) + (getattr(b, f.name) - getattr(a, f.name)) * u
           for f in dataclasses.fields(a) if isinstance(getattr(a, f.name), (int, float)) and not isinstance(getattr(a, f.name), bool)}
    return dataclasses.replace(a if u < 0.5 else b, **num)


GESTI = [  # (inizio s, posa POSES_34), passaggio di 0,4 s verso la posa successiva
    (0.0, "riposo"), (WAVE[0], "saluto"), (WAVE[1], "riposo"), (VOICE_T + 0.3, "zampa sul fianco"),
    (VOICE_T + 3.6, "indica avanti"), (VOICE_T + 5.6, "zampa sul fianco"), (VOICE_T + 9.2, "riposo"),
]


def braccia_34(t):
    pose = GESTI[0][1]
    for i, (t0, nome) in enumerate(GESTI):
        if t >= t0:
            prev = GESTI[i - 1][1] if i else nome
            u = min(1.0, (t - t0) / 0.4)
            a = tuple(_mix(x, y, u) for x, y in zip(M.POSES_34[prev], M.POSES_34[nome]))
            pose = a
    near, far = pose
    if WAVE[0] + 0.3 <= t < WAVE[1]:                                        # la zampa che saluta oscilla
        near = dataclasses.replace(near, a2=near.a2 + (14 if int(t * 7.5) % 2 else -6))
    return near, far


# ---------------------------------------------------------------------------- camminata
CYC = 30                                                    # fotogrammi per doppio passo
V = 4 * Lw.A * K                                            # px per doppio passo (piede a terra fermo)


def _amp(t):
    return 1.0 if t < WALK_T - 1.0 else max(0.0, (WALK_T - t) / 1.0)


def _x_walk(t):
    """Posizione: integrale della velocità (che scende con l'ampiezza nell'ultimo passo)."""
    dt = 1.0 / FPS
    n = int(round(t * FPS))
    tot = sum(_amp(i * dt) for i in range(int(round(WALK_T * FPS))))
    done = sum(_amp(i * dt) for i in range(min(n, int(round(WALK_T * FPS)))))
    return X_STOP + (tot - done) * V / CYC


def alex(f):
    t = (f - f % 2) / FPS
    F = B.Fig(W, H, P)
    k = K
    base = AA.posa("34", f, k)                               # respiro, coda, orecchie
    e = AA.espressione(f)
    if t < TURN_T:                                          # profilo (girato: cammina verso sinistra)
        ph = (t * FPS / CYC) % 1.0
        amp = _amp(t)
        h = math.sqrt(25.0 ** 2 - (Lw.A * amp) ** 2)
        yo = int(round(25 * k - h * k)) - int(round(amp * (1 - math.cos(4 * math.pi * ph))))
        swing = 28 * amp * math.sin(2 * math.pi * ph)
        x = round(_x_walk(t))
        posa = {n: v for n, v in AA.posa("profilo", f, k, clips=("coda", "orecchie")).items()}
        for n in ("busto", "coda"):
            a = posa.get(n, (0, 0, 0))
            posa[n] = (a[0], a[1] + yo / k, a[2])
        nod = 3 * amp * math.cos(4 * math.pi * (ph - 0.06))
        posa["testa"] = (0, 0, round(nod, 1))
        op = {"passo": (ph, amp, yo),
              "braccio vicino": dataclasses.replace(M.SIDE_RIPOSO, a1=M.SIDE_RIPOSO.a1 + swing),
              "braccio lontano": dataclasses.replace(M.FAR_SIDE_RIPOSO, a1=M.FAR_SIDE_RIPOSO.a1 - swing)}
        A.draw(F, x, G, k, "profilo", posa=posa, expr=e, opzioni=op, specchio=True)
        return F, x
    # 3/4 verso chi guarda (girato: muso a sinistra)
    posa = dict(base)
    if TURN_T <= t < TURN_T + 0.14:                         # anticipo del giro: si abbassa di un pixel
        posa["busto"] = (0, 1 / k, 0)
    lv = bocca(f)
    if lv == 2:                                             # accento: la testa sale di un pixel
        a = posa.get("testa", (0, 0, 0))
        posa["testa"] = (a[0], a[1] - 1 / k, a[2])
    if t >= VOICE_T + 10.2:                                 # chiude con l'occhiolino
        e = dict(B.EXPR["occhiolino"])
    near, far = braccia_34(t)
    op = {"braccio vicino": near, "braccio lontano": far, "talk": lv}
    A.draw(F, X_STOP, G, k, "34", posa=posa, expr=e, opzioni=op, specchio=True)
    return F, X_STOP


def ombra(fr, x):
    yy, xx = np.ogrid[:H, :W]
    m = ((xx - x) / (30 * K)) ** 2 + ((yy - G - 1) / (4.5 * K)) ** 2 <= 1
    fr[m] = (fr[m].astype(np.float32) * 0.62).astype(np.uint8)


def frame(bg, f):
    fr = bg[f].copy()
    F, x = alex(f)
    ombra(fr, x)
    fr[F.alpha] = F.rgb[F.alpha]
    D.text(fr, 7, H - 15, "@8bititaly", D.CREAM, "sans")     # firma in basso a sinistra
    return fr


# ---------------------------------------------------------------------------- audio
def audio(path):
    n = int(DUR * S.SR)
    buf = np.zeros((n, 2), np.float32)
    mus = S.music(DUR) * 0.22
    buf[:len(mus)] += mus[:n]
    for i in range(int(WALK_T * 2)):                        # passi (un tocco a ogni appoggio)
        if _amp(i * 0.5) > 0.2:
            S.add(buf, S.sfx("tick", seed=i), i * 0.5 + 0.02, gain=0.35)
    S.add(buf, S.sfx("swish"), TURN_T - 0.05, gain=0.5)
    S.add(buf, S.sfx("pop"), WAVE[0] + 0.25, gain=0.5)
    v = VOX * (0.32 / (np.sqrt((VOX ** 2).mean()) * 4 + 1e-9))
    i0 = int(VOICE_T * S.SR)
    buf[i0:i0 + len(v)] += v[:n - i0]
    buf *= 0.5 / max(1e-9, np.abs(buf).max())               # picco -6 dBFS (l'AAC alza un poco i picchi)
    fade = int(0.02 * S.SR)
    buf[:fade] *= np.linspace(0, 1, fade)[:, None]
    buf[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return S.write_wav(path, buf)


def main(bg_path, out="output/alex/08_prova_porto"):
    from PIL import Image
    from engine.video import VideoWriter, probe
    bg = np.load(bg_path, mmap_mode="r")
    N = int(DUR * FPS)
    assert len(bg) >= N, len(bg)
    wav = audio(out + ".wav")
    vw = VideoWriter(out + ".mp4", size=(W, H), scale=3, audio=wav)
    keep = []
    for f in range(N):
        fr = frame(bg, f)
        vw.write(fr)
        if f % 30 == 0:
            keep.append(fr)
    vw.close()
    rows = [np.concatenate(keep[i:i + 8], axis=1) for i in range(0, 16, 8)]
    sh = np.concatenate(rows, axis=0)
    Image.fromarray(sh).save(out + "_contact.png")
    Image.fromarray(keep[0]).resize((W * 3, H * 3), Image.NEAREST).save(out + "_frame0.png")
    import os
    os.remove(wav)
    print(" ", out + ".mp4", probe(out + ".mp4"))


if __name__ == "__main__":
    main(sys.argv[1])
