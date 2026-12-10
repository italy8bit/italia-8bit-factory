"""PROVA NPC + ALEX NEL VICOLO (5 s, giorno): misure e convivenza dei personaggi.

Sfondo: il vicolo del paese in stile v3 (`world/places/vicolo.js` nel ramo dello stile v3, materiali, finestre e oggetti
della libreria assets/), camera di lato che scorre a destra (carrello 0,6 m/s), salvato in .npy (argomento 1).
Questo script ricalcola la STESSA proiezione della camera 3D, così Alex e gli NPC stanno nel mondo in metri:
- Alex cammina di profilo verso destra sulla linea z = 0 (davanti a tutti), senza parlare;
- i 6 NPC fluttuano davanti alle case (z da -0,6 a -1,3), sbattono le palpebre; uomo e donna chiacchierano
  (bocca a 3 aperture), la nonna saluta Alex con due parole quando passa.
Scala: ALEX_K (Alex a k=1 è alto 160 px, orecchie comprese); NPC in metri: un adulto arriva a 1,45 m (testa).

Uso: python3 -m tools.npc_prova_vicolo <sfondo.npy> [ALEX_K]  -> output/npc/03_prova_vicolo.mp4 + _contact.png
     python3 -m tools.npc_prova_vicolo <sfondo.npy> --scala      -> output/npc/04_scala_alex.png (Alex 3 misure)
"""
from __future__ import annotations

import math
import sys

import numpy as np

from characters import alex as A
from characters import alex_anim as AA
from characters import lupo_mani as M
from characters import lupo_walk as Lw
from characters import npc as N
from characters import npc_base as NB
from characters.base import lupo_base_v2 as B
from engine.gfx import draw as D

FPS, W, H, DUR = 30, 360, 640, 5.0
# camera del vicolo (identica a quella passata a world/places/vicolo.js)
CAM = {"eye": (-0.3, 1.6, 6.0), "target": (-0.3, 1.45, 0.0), "fov": 50.0, "vx": 0.6}
ALEX_K = 1.45
NPC_M = 1.45 / 68.5            # metri per unità di disegno NPC (adulto: 68,5 unità da terra alla testa = 1,45 m)
PAL = B.palette("notte", eyes="verde")

# dove stanno gli NPC: (nome, x m, z m). I bambini più avanti (giocano sul bordo della via).
POSTI = [("nonna", -1.75, -1.3), ("bimbo", -0.55, -0.6), ("bimba", 0.05, -0.7), ("nonno", 1.35, -1.3),
         ("uomo", 2.75, -1.2), ("donna", 3.45, -1.25)]


# ---------------------------------------------------------------------------- proiezione (come three.js)
def _basis(t):
    ex, ey, ez = CAM["eye"]
    tx, ty, tz = CAM["target"]
    e = np.array([ex + CAM["vx"] * t, ey, ez])
    fw = np.array([tx + CAM["vx"] * t, ty, tz]) - e
    fw /= np.linalg.norm(fw)
    rt = np.cross(fw, [0, 1, 0])
    rt /= np.linalg.norm(rt)
    up = np.cross(rt, fw)
    return e, fw, rt, up


FOC = (H / 2) / math.tan(math.radians(CAM["fov"] / 2))


def proietta(t, p):
    """Punto del mondo (m) -> (x, y) schermo 360x640 e pixel per metro a quella distanza."""
    e, fw, rt, up = _basis(t)
    d = np.asarray(p, float) - e
    zc = d @ fw
    return W / 2 + FOC * (d @ rt) / zc, H / 2 - FOC * (d @ up) / zc, FOC / zc


# ---------------------------------------------------------------------------- Alex che cammina (profilo, verso destra)
CYC = 30                                         # fotogrammi per doppio passo


def alex_x_m(t, k):
    """Posizione in metri: il piede a terra resta fermo sul selciato (velocità = passo del disegno)."""
    pxm = proietta(0, (0, 0, 0))[2]
    v = 4 * Lw.A * k / pxm                        # m per doppio passo
    return -0.62 + v * t * FPS / CYC


def alex_fig(f, k, xloc, g, w, h, bg):
    t = f / FPS
    F = B.Fig(w, h, PAL)
    F.rgb[:] = bg
    ph = (t * FPS / CYC) % 1.0
    amp = 1.0
    hh = math.sqrt(25.0 ** 2 - (Lw.A * amp) ** 2)
    yo = int(round(25 * k - hh * k)) - int(round(amp * (1 - math.cos(4 * math.pi * ph))))
    swing = 28 * amp * math.sin(2 * math.pi * ph)
    posa = dict(AA.posa("profilo", f, k, clips=("coda", "orecchie")))
    for n in ("busto", "coda"):
        a = posa.get(n, (0, 0, 0))
        posa[n] = (a[0], a[1] + yo / k, a[2])
    posa["testa"] = (0, 0, round(3 * amp * math.cos(4 * math.pi * (ph - 0.06)), 1))
    import dataclasses
    op = {"passo": (ph, amp, yo),
          "braccio vicino": dataclasses.replace(M.SIDE_RIPOSO, a1=M.SIDE_RIPOSO.a1 + swing),
          "braccio lontano": dataclasses.replace(M.FAR_SIDE_RIPOSO, a1=M.FAR_SIDE_RIPOSO.a1 - swing)}
    A.draw(F, xloc, g, k, "profilo", posa=posa, expr=AA.espressione(f), opzioni=op, specchio=False)
    return F


def ombra(fr, x, y, rx, ry, a=0.7):
    yy, xx = np.ogrid[:fr.shape[0], :fr.shape[1]]
    m = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 <= 1
    fr[m] = (fr[m].astype(np.float32) * a).astype(np.uint8)


def paste_alex(fr, f, k, t):
    xm = alex_x_m(t, k)
    sx, sy, pxm = proietta(t, (xm, 0, 0))
    x, g = int(round(sx)), int(round(sy))
    w, h = int(150 * k), int(190 * k)
    x0, y0 = x - w // 2, g - h + int(6 * k)
    ombra(fr, x, g + 1, 26 * k, 4 * k)
    # ritaglio sicuro (Alex può uscire dai bordi)
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    bg = np.zeros((h, w, 3), np.uint8)
    bg[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0] = fr[cy0:cy1, cx0:cx1]
    F = alex_fig(f, k, x - x0, g - y0, w, h, bg)
    sub = F.alpha[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    reg = fr[cy0:cy1, cx0:cx1]
    reg[sub] = F.rgb[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0][sub]
    return x, g


# ---------------------------------------------------------------------------- NPC
def parlato(t, t0, t1, seed):
    """Volume finto di una frase (sillabe a 5-6 al secondo, pause tra le parole) tra t0 e t1."""
    if not (t0 <= t < t1):
        return 0.0
    u = t - t0
    syl = abs(math.sin(math.pi * u * (5.3 + seed * 0.4)))
    word = 0.5 + 0.5 * math.sin(2 * math.pi * u * 1.1 + seed)
    return syl * (0.15 + 0.85 * (word > 0.25)) * (0.45 + 0.55 * word)


BATTUTE = {"uomo": [(0.2, 1.9, 0), (3.4, 4.6, 2)], "donna": [(2.0, 3.3, 1)], "nonna": [(1.0, 1.8, 3)]}


def talk_of(nome, f):
    t = (f - f % 2) / FPS                           # bocca "a due", come Alex
    v = max([parlato(t, a, b, s) for a, b, s in BATTUTE.get(nome, [])] + [0.0])
    return NB.bocca_da_volume(v)


def paste_npc(fr, nome, xm, zm, t, f):
    sx, sy, pxm = proietta(t, (xm, 0, zm))
    k = NPC_M * pxm
    x, g = int(round(sx)), int(round(sy))
    w, h = int(60 * k), int(80 * k)
    x0, y0 = x - w // 2, g - h + int(4 * k)
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    F = NB.Fig(w, h)
    F.rgb[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0] = fr[cy0:cy1, cx0:cx1]
    hov = N.fluttua(f, nome) * k / 2.0               # 3 unità di disegno = circa 1,5 px a k=1: scala col personaggio
    hov = round(hov) / k
    N.draw(F, nome, x - x0, g - y0, k, "davanti", N.palpebra(f, nome), talk_of(nome, f), hov)
    fr[cy0:cy1, cx0:cx1] = F.rgb[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]


def frame(bg, f, k=ALEX_K):
    t = f / FPS
    fr = bg[f].copy()
    for nome, xm, zm in sorted(POSTI, key=lambda p: p[2]):        # prima i più lontani
        paste_npc(fr, nome, xm, zm, t, f)
    paste_alex(fr, f, k, t)
    D.text(fr, 7, H - 15, "@8bititaly", D.CREAM, "sans")
    return fr


# ---------------------------------------------------------------------------- audio: passi + musica leggera
def audio(path):
    from engine.audio import synth as S
    n = int(DUR * S.SR)
    buf = np.zeros((n, 2), np.float32)
    buf += S.music(DUR)[:n] * 0.22
    for i in range(int(DUR * 2)):
        S.add(buf, S.sfx("tick", seed=i), i * 0.5 + 0.02, gain=0.35)
    buf *= 0.5 / max(1e-9, np.abs(buf).max())
    fade = int(0.02 * S.SR)
    buf[:fade] *= np.linspace(0, 1, fade)[:, None]
    buf[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return S.write_wav(path, buf)


def main(bg_path, k=ALEX_K, out="output/npc/03_prova_vicolo"):
    import os
    from PIL import Image
    from engine.video import VideoWriter, probe
    bg = np.load(bg_path, mmap_mode="r")
    NF = int(DUR * FPS)
    assert len(bg) >= NF, len(bg)
    wav = audio(out + ".wav")
    vw = VideoWriter(out + ".mp4", size=(W, H), scale=3, audio=wav)
    keep = []
    for f in range(NF):
        fr = frame(bg, f, k)
        vw.write(fr)
        if f % 15 == 0:
            keep.append(fr)
    vw.close()
    os.remove(wav)
    sh = np.concatenate([np.concatenate(keep[i:i + 5], axis=1) for i in range(0, 10, 5)], axis=0)
    Image.fromarray(sh).save(out + "_contact.png")
    Image.fromarray(keep[4]).resize((W * 3, H * 3), Image.NEAREST).save(out + "_frame.png")
    print(" ", out + ".mp4", probe(out + ".mp4"))


def scala(bg_path, out="output/npc/04_scala_alex.png"):
    """Alex fermo (di 3/4) in 3 misure accanto a uomo, nonna e bimba, stesso sfondo e stessa camera."""
    from PIL import Image
    bg = np.load(bg_path, mmap_mode="r")
    f = 60
    t = f / FPS
    pan = []
    for k in (1.25, 1.45, 1.65):
        fr = bg[f].copy()
        cx = CAM["eye"][0] + CAM["vx"] * t
        for nome, dx, zm in (("uomo", -0.95, -1.2), ("bimba", 0.85, -0.7), ("nonna", 1.35, -1.3)):
            paste_npc(fr, nome, cx + dx, zm, t, 0)
        sx, sy, pxm = proietta(t, (cx + 0.05, 0, 0))
        x, g = int(round(sx)), int(round(sy))
        ombra(fr, x, g + 1, 30 * k, 4.5 * k)
        F = B.Fig(W, H, PAL)
        F.rgb[:] = fr
        A.draw(F, x, g, k, "34", posa=AA.posa("34", 0, k), expr=AA.espressione(0))
        fr = F.rgb
        D.text(fr, W // 2, 92, f"ALEX K {k:.2f}: {160 * k / pxm:.2f} M".replace(".", ","), D.CREAM, "sans", scale=2, align="center")
        D.text(fr, W // 2, 112, "NPC ADULTO 1,45 M - BIMBI 1,05 M", D.CREAM, "sans", scale=1, align="center")
        pan.append(fr)
    sep = np.full((H, 6, 3), 20, np.uint8)
    img = np.concatenate([pan[0], sep, pan[1], sep, pan[2]], axis=1)
    Image.fromarray(img).resize((img.shape[1] * 2, img.shape[0] * 2), Image.NEAREST).save(out)
    print(" ", out)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--scala":
        scala(sys.argv[1])
    else:
        main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else ALEX_K)
