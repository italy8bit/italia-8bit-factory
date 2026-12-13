"""Proof di "Who is Alex Donghi?" (28 s): tutto il video, fotogramma per fotogramma, come sarà nel render finale.

    python3 -m tools.proof_who_is_alex               # tutto: palette, 3 pezzi in parallelo, montaggio, foglio, QA
    python3 -m tools.proof_who_is_alex prova 1.0 9   # solo alcuni istanti (PNG in output/who_is_alex/prova_*.png)

Decisioni di Giulio (13/12): zoom veloce 0-0,5 s e "Sooo..." appena la camera atterra, 0,3 s di pausa, poi la
battuta; tra una scena e l'altra transizione con la camera in movimento (whip-pan o carrello rapido), sempre veloce;
durata 28 s (14 battute a 120 BPM: va bene anche sotto i 30 s).

Pipeline V3: mondo 3D (camera per fotogramma) -> stabilizzatore -> cielo + grade + palette fissa (unica per i tre
ambienti) -> Alex 2.5D e NPC in codice -> scia del whip-pan -> sottotitoli e firma (livello separato) -> 3x -> MP4 col
mix VOCE > MUSICA > EFFETTI di tools/audio_who_is_alex.py.
"""
from __future__ import annotations

import dataclasses
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image

from characters import alex_accessori as AC
from characters import alex_anim as AA
from characters import lupo_mani as M
from characters import npc as NPCM
from characters import lupo_luce as LU
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.gfx import hud_v2 as HV
from engine.gfx import sprite_etichette as SE
from tools import impact_frame as IF
from engine.scene import hblur
from engine.world_video import (KEY, anim_time, finish_frame, median56, noglow_mask, put_sky, sky_backdrop,
                                style_glow, world_spec)
from tools import storyboard_who_is_alex as SB

FPS = 30
DUR = 28.0
N = int(DUR * FPS)
W, H = SB.W, SB.H
OUT = SB.OUT
TMP = os.path.join(OUT, "proof_tmp")
VOCE = os.path.join(SB.ROOT, "audio", "voice", "who_is_alex", "am_michael.wav")
MIX = os.path.join(OUT, "audio_prova.wav")
TAV = SB.TAV


# ---------------------------------------------------------------- tempi e curve
def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def ease_out(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def mossa(t, a, b, ca, cb):
    """Camera da ca a cb tra a e b (veloce, morbida ai capi)."""
    return SB.lerp_cam(ca, cb, ease((t - a) / (b - a)))


def pan(cam, ang):
    """Whip-pan: gira la camera attorno al suo asse verticale (anche quando guarda giù dall'alto)."""
    if not ang:
        return cam
    e = np.array(cam["eye"], float)
    d = np.array(cam["target"], float) - e
    fw = d / np.linalg.norm(d)
    rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt)
    up = np.cross(rt, fw)
    c, s = math.cos(ang), math.sin(ang)
    d2 = d * c + np.cross(up, d) * s + up * (up @ d) * (1 - c)
    return dict(cam, target=list(e + d2))


# ---------------------------------------------------------------- il piano: luogo e camera per fotogramma
WHIP, WHIP_ANG, WHIP_BLUR = 0.2, 1.0, 30
TAGLI = {3.0: ("spiaggia", "vicolo"), 8.5: ("vicolo", "piazzetta"), 21.4: ("piazzetta", "spiaggia")}

# camere in più (13/12, Giulio: montaggio più dinamico, qualche primo piano). Alex disteso: occhiali a z -0,6,
# punte delle orecchie a z -1,1, piedi a z 0,95. Al bar la testa è a 1,3-2,1 m.
FACCIA_IMPACT_A = {"eye": [0.0, 2.6, -0.64], "target": [0.0, 0.0, -0.84], "mm": 30}     # primissimo piano (IMPACT)
FACCIA_IMPACT_B = {"eye": [0.0, 2.3, -0.64], "target": [0.0, 0.0, -0.84], "mm": 30}     # ... con piccolo push-in
FACCIA = {"eye": [0.0, 2.6, -0.35], "target": [0.0, 0.0, -0.55], "mm": 30}             # "Capisci?"
SPIAGGIA_STRETTO = {"eye": [0.0, 3.4, 0.3], "target": [0.0, 0.0, -0.3], "mm": 30}
CU_FOOD = {"eye": [8.05, 1.55, 5.6], "target": [7.6, 1.75, 2.3], "mm": 30}              # spazio sopra la testa
CU_FOOTBALL = {"eye": [6.95, 1.3, 5.5], "target": [7.45, 1.8, 2.3], "mm": 30}           # per la scritta
CU_DONNA = {"eye": [5.7, 1.4, 5.2], "target": [6.2, 1.3, 2.7], "mm": 30}   # "my mum": la camera va sulla mamma
FRONT_PUNCH = {"eye": [7.5, 1.5, 4.1], "target": [7.5, 1.45, 2.3], "mm": 30}
X_STOP = -2.0 + 0.9 * (7.1 - 3.0)
VIC_CU = {"eye": [X_STOP, 1.25, 2.5], "target": [X_STOP, 1.2, 0.0], "mm": 28}


def x_alex_vicolo(t):
    return -2.0 + 0.9 * (min(t, 7.1) - 3.0)


def percorso(keys, t):
    """keys = [(da, a, camera)]: la camera arriva a `camera` tra da e a (mossa veloce, morbida ai capi)."""
    cam = keys[0][2]
    for k, (a, b, c) in enumerate(keys[1:], 1):
        if t >= b:
            cam = c
        elif t >= a:
            return SB.lerp_cam(cam, c, ease((t - a) / (b - a)))
    return cam


BAR = [(8.5, 8.5, SB.BAR_WIDE), (9.3, 9.5, CU_FOOD), (10.15, 10.4, CU_FOOTBALL), (11.4, 11.7, SB.BAR_ZOOM),
       (12.35, 12.55, CU_DONNA), (13.25, 13.45, SB.BAR_ZOOM), (15.25, 15.55, SB.BAR_FRONT), (16.24, 16.36, FRONT_PUNCH),
       (18.15, 18.45, SB.BAR_SIDE)]
SPIAGGIA_FINE = [(21.4, 21.4, SB.BEACH_CLOSE), (22.55, 22.75, SPIAGGIA_STRETTO), (24.4, 24.6, SB.BEACH_CLOSE),
                 (25.8, 25.95, FACCIA), (26.85, 27.6, SB.BEACH_WIDE)]                  # dolly out = primo fotogramma
IMPACT1, IMPACT2 = (1.84, 2.8), (18.5, 21.2)


def cam_base(t):
    if t < 3.0:                     # 0-0,5 zoom veloce; "Sooo..."; push-in al primissimo piano; IMPACT "WHO AM I?"
        if t < 1.6:
            return "spiaggia", SB.lerp_cam(SB.BEACH_WIDE, SB.BEACH_CLOSE, ease_out(t / 0.5))
        if t < IMPACT1[0]:
            return "spiaggia", mossa(t, 1.6, IMPACT1[0], SB.BEACH_CLOSE, FACCIA_IMPACT_A)
        return "spiaggia", SB.lerp_cam(FACCIA_IMPACT_A, FACCIA_IMPACT_B, min(1.0, (t - IMPACT1[0]) / 0.96))
    if t < 8.5:                     # carrellata che lo segue; quando si ferma, carrello rapido al primo piano
        x = x_alex_vicolo(t) - 0.25
        c = {"eye": [x, 1.6, 6.0], "target": [x, 1.45, 0.0], "mm": 25.73}
        return "vicolo", c if t < 7.05 else mossa(t, 7.05, 7.3, {"eye": [X_STOP - 0.25, 1.6, 6.0],
                                                                 "target": [X_STOP - 0.25, 1.45, 0.0], "mm": 25.73}, VIC_CU)
    if t < 21.4:
        return "piazzetta", percorso(BAR, t)
    return "spiaggia", percorso(SPIAGGIA_FINE, t)


def piano(i):
    """(luogo, camera, scia in px, mossa veloce?) del fotogramma i."""
    t = i / FPS
    luogo, cam = cam_base(t)
    blur, ang = 0, 0.0
    for T in TAGLI:
        if T - WHIP <= t < T:                               # esce girando sempre più veloce
            u = (t - (T - WHIP)) / WHIP
            ang, blur = WHIP_ANG * u * u, WHIP_BLUR * u
        elif T <= t < T + WHIP:                             # entra dal lato opposto e frena
            u = 1 - (t - T) / WHIP
            ang, blur = -WHIP_ANG * u * u, WHIP_BLUR * u
    l2, c2 = cam_base(max(0.0, t - 1.0 / FPS))
    passo = np.abs(np.r_[cam["eye"], cam["target"]] - np.r_[c2["eye"], c2["target"]]).max() if l2 == luogo else 1.0
    return luogo, pan(cam, ang), int(round(blur)), bool(blur > 0 or passo > 0.05)


# ---------------------------------------------------------------- voce: bocca e sottotitoli
def bocca(path=VOCE):
    with wave.open(path) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch).mean(1) / 32768
    hop = sr // FPS
    env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if (i + 1) * hop <= len(x) else 0.0
                    for i in range(N)])
    ref = np.percentile(env[env > 1e-4], 90)
    lv = np.where(env < 0.12 * ref, 0, np.where(env < 0.5 * ref, 1, 2))
    lv[1::2] = lv[0::2][:len(lv[1::2])]                      # ogni apertura resta 2 fotogrammi
    return lv


PZ = {p["testo"]: p for p in json.load(open(os.path.join(SB.ROOT, "audio", "voice", "who_is_alex", "pezzi.json")))["pezzi"]}


def ti(testo):
    return PZ[testo]["inizio"]


SOTTOTITOLI = [                                              # (da, a, testo): '∗' = asterisco vero
    (ti("So..."), ti("who the fuck am I?"), "So..."),
    (ti("who the fuck am I?"), 2.95, "So... who the f∗∗∗ am I?"),
    (ti("My name is Alex Donghi, and..."), ti("mamma mia..."), "My name is Alex Donghi, and..."),
    (ti("mamma mia..."), ti("yes..."), "...mamma mia..."),
    (ti("yes..."), 8.45, "yes... I'm from *Italy*!"),
    (ti("Of course I love food."), ti("I love football."), "Of course I love *food*."),
    (ti("I love football."), 11.6, "I love *football*."),
    (ti("And..."), ti("the woman of my life!"), "And... my mum..."),
    (ti("the woman of my life!"), 15.4, "...the woman of my life!"),
    (ti("I'm here to teach you everything about Italy."), 18.45, "I'm here to teach you *everything* about Italy."),
    (ti("Food."), ti("History."), "Food."),
    (ti("History."), ti("Culture."), "Food. History."),
    (ti("Culture."), ti("Statistics."), "Food. History. Culture."),
    (ti("Statistics."), 21.4, "Food. History. Culture. Statistics..."),
    (ti("So unless you're French,"), ti("or you put pineapple on pizza..."), "So unless you're *French*,"),
    (ti("or you put pineapple on pizza..."), ti("hit that follow button."), "or you put pineapple on pizza..."),
    (ti("hit that follow button."), ti("Capisci?"), "hit that *follow* button."),
    (ti("Capisci?"), 26.85, "Capisci?"),
]
PAROLE = [(ti(w), n) for w, n in (("Food.", "food"), ("History.", "history"), ("Culture.", "culture"),
                                  ("Statistics.", "stats"))]
# attacchi delle parole dentro le battute (dal volume della voce am_michael)
T_AM, T_I, T_ALEX, T_DONGHI, T_FOOD, T_FOOTBALL, T_MUM, T_EVERYTHING = 2.16, 2.34, 3.9, 4.28, 9.5, 10.45, 12.58, 16.36
# scritte grandi sul video (livello grafico, font ARCADE con contorno): (da, a, righe, stile, y del centro)
SCRITTE = [(T_ALEX, 5.25, [("ALEX", T_ALEX), ("DONGHI", T_DONGHI)], "cream", 150),
           (T_FOOD, 10.15, [("FOOD", T_FOOD)], "gold", 205),
           (T_FOOTBALL, 11.4, [("FOOTBALL", T_FOOTBALL)], "gold", 205),
           (T_MUM, 13.3, [("MUM", T_MUM)], "gold", 150)]                 # sopra la testa della mamma


def sottotitolo(t):
    for a, b, s in SOTTOTITOLI:
        if a <= t < b:
            return s
    return None


def scritte(fr, t):
    """Parole grandi al centro, sopra la testa di Alex (mai sul muso): entrano con un piccolo rimbalzo."""
    for a, b, righe, stile, yc in SCRITTE:
        if not (a <= t < b):
            continue
        n = len(righe)
        for r, (txt, ta) in enumerate(righe):
            if t < ta:
                continue
            im = AF.render(txt, stile, 3)
            hop = 4 if t - ta < 2 / FPS else 2 if t - ta < 4 / FPS else 0
            y = yc - (n * 46) // 2 + r * 46 - hop
            _incolla(fr, np.asarray(im), (W - im.width) // 2, y)


def _incolla(fr, im, x, y):
    h, w = im.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = im[y0 - y:y1 - y, x0 - x:x1 - x]
    a = sub[..., 3] > 0
    fr[y0:y1, x0:x1][a] = sub[..., :3][a]


# ---------------------------------------------------------------- IMPACT MODE (Bibbia 8): verde, scritta, outline
ROSSO = (np.array([0xE8, 0x43, 0x2C]), np.array([0xB0, 0x26, 0x1A]))


def parola_impact(img, parti, scala, cy, cx=None, mostra=None, ingrandisci=1.0):
    """Scritta ARCADE gigante in stile IMPACT (faccia crema, bordo ed estrusione verde scuro) sul fondo verde.
    parti = [(testo, "crema"|"rosso")]. Restituisce la maschera occupata."""
    ms = [np.repeat(np.repeat(AF.text_mask(tx), scala, 0), scala, 1) for tx, _ in parti]
    if ingrandisci != 1.0:                                  # +15% (etichette): ingrandimento nearest della maschera
        ms = [np.asarray(Image.fromarray(m.astype(np.uint8) * 255).resize(
            (round(m.shape[1] * ingrandisci), round(m.shape[0] * ingrandisci)), Image.NEAREST)) > 127 for m in ms]
    mostra = mostra or [True] * len(parti)
    gap = 6 * scala
    h = max(m.shape[0] for m in ms)
    w = sum(m.shape[1] for m in ms) + gap * (len(ms) - 1)
    x0 = (W - w) // 2 if cx is None else int(cx - w / 2)
    y0 = int(cy - h / 2)
    full = np.zeros((H, W), bool)
    rosso = np.zeros((H, W), bool)
    x = x0
    for m, (_, col), vis in zip(ms, parti, mostra):
        if not vis:
            x += m.shape[1] + gap
            continue
        sub = np.zeros((H, W), bool)
        ys, xs = np.nonzero(m)
        ok = (ys + y0 >= 0) & (ys + y0 < H) & (xs + x >= 0) & (xs + x < W)
        sub[ys[ok] + y0, xs[ok] + x] = True
        full |= sub
        if col == "rosso":
            rosso |= sub
        x += m.shape[1] + gap
    depth = max(2, scala + 1)
    ext = np.zeros_like(full)
    for k in range(1, depth + 1):
        ext |= IF.shift(full, k, k // 2 + 1)
    ext &= ~full
    rim = IF.dilate(full | ext, 2) & ~(full | ext)
    img[rim] = IF.PAL[0]
    img[ext] = IF.PAL[1]
    yy = (np.arange(H)[:, None] - y0) / max(1, h)
    b = IF.BAYER4[np.arange(H)[:, None] % 4, np.arange(W)[None, :] % 4]
    basso = (yy > 0.45) & ((yy - 0.45) / 0.55 * 1.4 > b)
    crema = np.where(basso[..., None], np.array([0xEE, 0xE8, 0x8C]), IF.PAL[4])
    rossa = np.where(basso[..., None], ROSSO[1], ROSSO[0])
    face = np.where(rosso[..., None], rossa, crema)
    img[full] = face[full]
    img[full & ~IF.shift(full, 1, 0) & ~rosso] = [255, 255, 240]
    return full | ext | rim


def verde(fr):
    return np.clip(IF.to_green(fr.astype(float)), 0, 255).astype(np.uint8)


def outline(out, m, fondo, escludi=None):
    """Outline avorio di 4 px nativi (12 px a 1080) e filo verde scuro esterno attorno alla maschera m."""
    ring = IF.dilate(m, 4) & ~m
    edge = IF.dilate(m, 5) & ~IF.dilate(m, 4)
    if escludi is not None:
        ring &= ~escludi
        edge &= ~escludi
    out[edge] = IF.PAL[0]
    out[ring] = IF.IVORY
    return out


def alex_m(fr, piedi, cam, vista, expr, occ, opz, calice=None, f=0, abbassa=0.0, taglio=None):
    """Come storyboard.alex (senza ombra) ma restituisce anche la maschera di Alex (per l'outline IMPACT)."""
    sx, sy, pxm = SB.proietta(cam, piedi)
    k = SB.ALTEZZA_M * pxm / SB.PX_K1
    x, g = int(round(sx)), int(round(sy + abbassa * pxm))
    F = B.Fig(W, H, SB.PAL)
    F.rgb[:] = fr
    AC.draw(F, x, g, k, vista, occ, posa=AA.posa(vista, f, k), expr=expr, opzioni=opz, specchio=False)
    if calice:
        calice.calice(F)
    out = LU.grade(F.rgb, F.alpha, "giorno")
    m = F.alpha.copy()
    if taglio is not None:
        yt = int(round(SB.proietta(cam, taglio)[1]))
        out[yt:] = fr[yt:]
        m[yt:] = False
    return out, m


def etichetta_impact(img, cx, cy, nome, k, fase=0.0):
    """Sprite dell'etichetta con outline avorio e la parola in stile IMPACT sotto (che copre il fondo dello sprite)."""
    sp = SE.sprite(nome, k, fase)
    n = sp.shape[0]
    x0, y0 = int(round(cx - n / 2)), int(round(cy - n / 2))
    m = np.zeros((H, W), bool)
    col = np.zeros((H, W, 3), np.uint8)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + n), min(H, y0 + n)
    sub = sp[ya - y0:yb - y0, xa - x0:xb - x0]
    m[ya:yb, xa:xb] = sub[..., 3] > 0
    col[ya:yb, xa:xb] = sub[..., :3]
    ring = IF.dilate(m, 3) & ~m
    img[IF.dilate(m, 4) & ~IF.dilate(m, 3)] = IF.PAL[0]
    img[ring] = IF.IVORY
    img[m] = col[m]
    parola_impact(img, [(SE.SPRITE[nome][1], "crema")], 1, y0 + n * 0.78, cx, ingrandisci=1.15)


# ---------------------------------------------------------------- gesti (braccia a chiavi, pose tenute 2 fotogrammi)
def mix(a, b, u):
    if u >= 1 or a is b:
        return b
    if a.hand != b.hand or a.front != b.front:
        return a if u < 0.5 else b
    L = lambda p, q: p + (q - p) * u                         # noqa: E731
    return dataclasses.replace(b, a1=L(a.a1, b.a1), a2=L(a.a2, b.a2), wrist=L(a.wrist, b.wrist),
                               roll=L(a.roll, b.roll), f1=L(a.f1, b.f1), f2=L(a.f2, b.f2))


def traccia(keys, t, dur=0.14):
    prev, cur, tk = keys[0][1], keys[0][1], keys[0][0]
    for k, (tt, arm) in enumerate(keys):
        if tt <= t:
            prev, cur, tk = (keys[k - 1][1] if k else arm), arm, tt
    return mix(prev, cur, ease((t - tk) / dur))


def con_presa(arm, pr):
    return dataclasses.replace(arm, prop=pr) if arm.hand == "presa" else arm


FIANCO, RIPOSO = M.FIANCO, M.RIPOSO
CALICE = M.Arm(78, 95, "presa", f2=0.8)
SORSO = M.Arm(40, 150, "presa", f2=0.8)
TA_DA = M.Arm(28, -20, "aperta", wrist=-40)
STOP = M.Arm(-25, -50, "palmo", front=True)
INDICA = M.Arm(-4, -4, "indica")
FOULARD = M.Arm(-8, -128, "pugno", front=True)
FOULARD2 = M.Arm(-2, -136, "pugno", front=True)
PUGNO_SU = M.Arm(-35, -20, "pugno")
TA_DA_SU = M.Arm(-15, -30, "aperta", wrist=-30)          # al bar: sopra il tavolo, si vede anche nel totale
CUORE = M.Arm(40, -150, "palmo", front=True)

# spiaggia: braccio sinistro libero, il destro tiene lo spritz
SX_SPIAGGIA = [(0.0, FIANCO), (ti("who the fuck am I?") + 0.25, TA_DA), (2.75, FIANCO),
               (21.4, FIANCO), (ti("So unless you're French,") + 0.5, TA_DA),
               (ti("or you put pineapple on pizza...") + 0.55, STOP), (ti("hit that follow button."), INDICA),
               (ti("Capisci?") - 0.05, FIANCO)]
DX_SPIAGGIA = [(0.0, CALICE), (27.0, SORSO), (27.5, CALICE)]
# bar (vista davanti): sinistra e destra dello schermo
SX_BAR = [(8.5, RIPOSO), (T_FOOD, TA_DA_SU), (10.1, RIPOSO), (ti("And..."), FIANCO), (15.2, FIANCO), (T_EVERYTHING, TA_DA_SU), (17.2, FIANCO)]
DX_BAR = [(8.5, RIPOSO), (T_FOOD, TA_DA_SU), (10.1, RIPOSO), (T_FOOTBALL, PUGNO_SU), (11.3, RIPOSO), (ti("And..."), RIPOSO),
          (ti("the woman of my life!") + 0.1, CUORE), (15.2, RIPOSO), (15.6, FOULARD), (15.75, FOULARD2),
          (15.9, FOULARD), (16.05, FOULARD2), (16.2, FOULARD), (T_EVERYTHING, TA_DA_SU), (17.2, INDICA), (18.1, RIPOSO)]
# bar (vista 3/4, IMPACT): zampa su a ogni parola
SU_34, META_34 = M.Arm(-30, -48, "palmo", roll=45), M.Arm(0, -40, "palmo", roll=45)
VICINO_34 = [(18.15, M.NEAR_RIPOSO)] + sum(([(tw, SU_34), (tw + 0.32, META_34)] for tw, _ in PAROLE), [])


# ---------------------------------------------------------------- personaggi per luogo
def spiaggia(fr, t, f, cam, talk):
    """Spiaggia (scena 1 e ultima): niente NPC (Giulio, 13/12). Dentro l'IMPACT: verde, "WHO AM I?", outline."""
    if t < 21:
        occ = ease((t - 0.62) / 0.35)                       # durante il "Sooo..." abbassa gli occhiali
        expr = "sicuro" if t < 0.6 else "capisci"
    else:
        occ = 1.0 - ease((t - 26.85) / 0.3)                 # dopo "Capisci?" li rialza e beve
        expr = "occhiolino" if 26.2 <= t < 26.8 else "capisci" if t < 26.8 else "sicuro"
    pr = AC.Presa(0.85)
    op = {"braccio sinistro": traccia(SX_SPIAGGIA, t), "braccio destro": con_presa(traccia(DX_SPIAGGIA, t), pr),
          "talk": int(talk)}
    impact = IMPACT1[0] <= t < IMPACT1[1]
    if impact:                                              # IMPACT: fondo verde, scritta dietro Alex
        fr = verde(fr)
        parola_impact(fr, [("WHO", "crema")], 5, 92)
        if t >= T_AM:                                       # ogni parola entra quando la dice
            parola_impact(fr, [("AM", "rosso"), ("I?", "crema")], 5, 178, mostra=(True, t >= T_I))
    fr, m = alex_m(fr, (0.0, 0.03, 0.95), cam, "davanti", expr, occ, op, calice=pr, f=i_of(t))
    if impact:
        outline(fr, m, None)
    return fr


def i_of(t):
    return int(round(t * FPS))


NPC_VICOLO = [("nonna", (-1.6, 0, -1.3)), ("bimbo", (0.6, 0, -1.2)), ("bimba", (1.9, 0, -0.8)), ("nonno", (3.6, 0, -1.4))]


def vicolo(fr, t, f, cam, talk):
    if t < 7.05:                                            # nel primo piano finale niente NPC (Giulio, 13/12)
        for nome, p in NPC_VICOLO:
            fr = SB.npc(fr, nome, p, cam, f=f)
    x = x_alex_vicolo(t)
    if t < 7.1:                                             # cammina a tempo: un passo per battito
        posa, op = SB.walk_opz(((t - 3.0) / 1.0) % 1.0, 1.4)
        op["talk"] = int(talk)
        fr, _ = SB.alex(fr, (x, 0, 0), cam, "profilo", "sorriso vero", "giu", posa=posa, opz=op, f=f)
    elif t < 7.17:                                          # si gira verso di noi
        fr, _ = SB.alex(fr, (x, 0, 0), cam, "34", "sorriso vero", "giu", opz={"talk": int(talk)}, f=f)
    else:                                                   # "I'm from Italy!": petto in fuori, zampe sui fianchi
        op = {"braccio sinistro": FIANCO, "braccio destro": FIANCO, "talk": int(talk)}
        fr, _ = SB.alex(fr, (x, 0, 0), cam, "davanti", "sicuro", "giu", opz=op, f=f)
    return fr


# NPC seduti sulle sedie ai lati del tavolo (sedile a 0,5 m), niente uomo adulto (Giulio, 13/12)
SEDUTE = [("donna", (TAV[0] - 1.1, 0.5, TAV[1] - 0.3)), ("nonno", (TAV[0] + 1.1, 0.5, TAV[1] - 0.3))]
SEDUTO = dict(piedi=(TAV[0], 0.15, TAV[1] - 0.72), abbassa=0.06, taglio=(TAV[0], 0.15 + 0.76 - 0.6, TAV[1] + 0.455))


def npc_seduto(fr, nome, p, cam, f, scala=0.82):
    """NPC sulla sedia, un po' più piccolo: vicino alla camera più di Alex, ma mai più grande di lui."""
    from characters import npc_base as NB
    sx, sy, pxm = SB.proietta(cam, p)
    if pxm <= 0:
        return fr
    k = SB.NPC_M * pxm * scala
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    NPCM.draw(F, nome, int(round(sx)), int(round(sy)), k, "davanti", NPCM.palpebra(f, nome), 0,
           round(NPCM.fluttua(f, nome) * k / 2.0) / k)
    return F.rgb.copy()


def bar(fr, t, f, cam, talk, bg, masks):
    impact = IMPACT2[0] <= t < IMPACT2[1]
    if impact:                                              # IMPACT: fondo verde, niente NPC
        fr = verde(fr)
    else:
        a = SB.proietta(cam, SEDUTO["piedi"])[2]
        for nome, p in SEDUTE:
            fr = npc_seduto(fr, nome, p, cam, f)
    if t < 18.3:
        vista = "davanti"
        expr = "sorriso vero" if t < 15.5 else "capisci"
        op = {"braccio sinistro": traccia(SX_BAR, t), "braccio destro": traccia(DX_BAR, t), "talk": int(talk)}
    else:
        vista, expr = "34", "capisci"
        op = {"braccio vicino": traccia(VICINO_34, t), "talk": int(talk)}
    fr, m = alex_m(fr, SEDUTO["piedi"], cam, vista, expr, "giu", op, f=f, abbassa=SEDUTO["abbassa"],
                   taglio=SEDUTO["taglio"])
    tav = masks["tavolo"]
    if impact:
        fr = outline(fr, m & ~tav, None, escludi=tav)
        fr[tav] = verde(bg)[tav]
    else:
        fr[tav] = bg[tav]
    return fr


def etichette(fr, t):
    if not (IMPACT2[0] <= t < IMPACT2[1]):
        return
    for (tw, nome), (x, y) in zip(PAROLE, POSTI_ETICHETTE):
        if t >= tw:
            u = ease_out((t - tw) / 0.15)
            etichetta_impact(fr, x, y, nome, K_ETICHETTA * (0.55 + 0.45 * u) + 0.12 * math.sin(math.pi * u), fase=t)


K_ETICHETTA = 1.35 * 1.15                                  # +15% (Giulio, 13/12)
POSTI_ETICHETTE = ((66, 122), (W - 66, 122), (66, 478), (W - 66, 478))   # negli angoli, mai sul volto


# ---------------------------------------------------------------- mondo 3D
def spec_of(luogo):
    w3 = {"place": luogo, "loop_period": 7, "camFrames": [piano(i)[1] for i in range(N)]}
    if luogo == "piazzetta":
        w3["tavolo"] = {"x": TAV[0], "z": TAV[1]}
    return {"name": f"wia_{luogo}", "style": "v3", "lang": "en", "bpm": 120, "hud": False, "audio": False,
            "sky": "giorno", "world3d": w3, "scenes": [{"name": "s", "duration": DUR, "subtitle": [], "events": []}]}


def palette():
    """Palette v3 fissa per tutto il video: un fotogramma ogni secondo da ognuno dei tre ambienti."""
    from engine.web3d import frames
    imgs = []
    for luogo in ("spiaggia", "vicolo", "piazzetta"):
        spec = spec_of(luogo)
        ws, bd = world_spec(spec), sky_backdrop(spec)
        idx = [i for i in range(0, N, 15) if piano(i)[0] == luogo and piano(i)[2] == 0]
        probe = dict(spec, _palette_probe=True)
        for i, raw in zip(idx, frames(ws, [(i / FPS, anim_time(spec, i / FPS)) for i in idx])):
            imgs.append(style_glow(put_sky(raw, bd, i / FPS), probe, noglow_mask(raw, spec)))
    pal = median56(np.concatenate(imgs, axis=0))
    os.makedirs(TMP, exist_ok=True)
    json.dump(pal, open(os.path.join(TMP, "palette.json"), "w"))
    return pal


def carica_palette():
    return json.load(open(os.path.join(TMP, "palette.json")))


def disegna(i, raw_finito, talk, masks=None):
    t = i / FPS
    luogo, cam, blur, _ = piano(i)
    fr = raw_finito.copy()
    if luogo == "spiaggia":
        fr = spiaggia(fr, t, i, cam, talk)
    elif luogo == "vicolo":
        fr = vicolo(fr, t, i, cam, talk)
    else:
        fr = bar(fr, t, i, cam, talk, raw_finito, masks)
    etichette(fr, t)
    scritte(fr, t)
    if blur:
        fr = hblur(fr, blur)
    if COPERTINA:                                           # thumbnail: niente sottotitoli, firma in basso al centro
        f, y = "@8bititaly", H - 30                         # stesso font della firma, minuscolo, su un riquadro
        w = HV.measure(f)
        HV.box(fr, (W - w) // 2 - 8, y - 4, (W + w) // 2 + 8, y + 13)
        HV.text(fr, f, (W - w) // 2, y)
    else:
        SB.sottotitolo(fr, sottotitolo(t))
        SB.firma(fr)
    return fr


COPERTINA = False


def corse(idx):
    """Gruppi di fotogrammi consecutivi nello stesso luogo."""
    out = []
    for i in idx:
        if out and out[-1][-1] == i - 1 and piano(out[-1][-1])[0] == piano(i)[0]:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def rendi(idx, salva):
    """Fotogrammi idx: mondo 3D -> stabilizzatore -> finitura -> personaggi e grafica -> salva(i, img)."""
    from engine.stabilize import Deflicker
    from engine.web3d import frames
    pal = carica_palette()
    talk = bocca()
    for run in corse(idx):
        luogo = piano(run[0])[0]
        spec = dict(spec_of(luogo), _palette_v3=pal)
        ws, bd = world_spec(spec), sky_backdrop(spec)
        times = [(i / FPS, anim_time(spec, i / FPS)) for i in run]
        masks = {}
        if luogo == "piazzetta":
            for tag in ("tavolo",):
                masks[tag] = [np.asarray(Image.fromarray((~(r == KEY).all(-1)).astype(np.uint8) * 255)
                                         .resize((W, H), Image.NEAREST)) > 127
                              for r in frames(dict(ws, soloDavanti=tag), times)]
        stab, k = Deflicker(), 0

        def emit(raw):
            nonlocal k
            if raw is None:
                return
            i = run[k]
            fin = finish_frame(raw, spec, bd, i / FPS)
            salva(i, disegna(i, fin, talk[i], {t: m[k] for t, m in masks.items()} if masks else None))
            k += 1

        for raw, i in zip(frames(ws, times), run):
            emit(stab.push(raw, None, not piano(i)[3]))
        emit(stab.flush())


def salva_png(i, img):
    Image.fromarray(img).save(os.path.join(TMP, f"{i:04d}.png"))
    if i % 30 == 0:
        print(f"  fotogramma {i}", flush=True)


def monta(nome="proof_who_is_alex"):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    out = os.path.join(OUT, f"{nome}.mp4")
    wav = os.path.join(TMP, "audio.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MIX, "-ar", "48000", wav], check=True)
    wr = VideoWriter(out, FPS, wav, DUR, size=(W, H), scale=3)
    keys = []
    for i in range(N):
        img = np.asarray(Image.open(os.path.join(TMP, f"{i:04d}.png")).convert("RGB"))
        wr.write(img)
        if i % 15 == 0 or i == N - 1:
            keys.append((i / FPS, img))
    wr.close()
    contact_sheet(keys, os.path.join(OUT, f"{nome}_contact.png"), cols=8,
                  title="Who is Alex Donghi? - proof (28 s, un fotogramma ogni 0,5 s)")
    print("  scritto", out)
    return out


def main(argv):
    os.makedirs(TMP, exist_ok=True)
    if argv and argv[0] == "palette":
        palette()
    elif argv and argv[0] == "parte":
        a, b = int(argv[1]), int(argv[2])
        rendi(range(a, b), salva_png)
    elif argv and argv[0] == "monta":
        monta()
    elif argv and argv[0] == "copertina":                  # thumbnail: IMPACT "WHO AM I?" completo
        global COPERTINA
        COPERTINA = True
        t = float(argv[1]) if len(argv) > 1 else 2.5
        rendi([int(round(t * FPS))], lambda i, img: Image.fromarray(img).resize((W * 3, H * 3), Image.NEAREST)
              .save(os.path.join(OUT, "who_is_alex_donghi_thumbnail.png")))
    elif argv and argv[0] == "finale":                     # dopo l'ok di Giulio: stessi fotogrammi del proof
        monta("who_is_alex_donghi")
    elif argv and argv[0] == "prova":
        if not os.path.exists(os.path.join(TMP, "palette.json")):
            palette()
        idx = [int(round(float(x) * FPS)) for x in argv[1:]]
        rendi(idx, lambda i, img: Image.fromarray(img).resize((W * 2, H * 2), Image.NEAREST)
              .save(os.path.join(OUT, f"prova_{i / FPS:05.2f}.png")))
    else:
        palette()
        parti = [(0, 300), (300, 560), (560, N)]
        ps = [subprocess.Popen([sys.executable, "-m", "tools.proof_who_is_alex", "parte", str(a), str(b)]) for a, b in parti]
        if any(p.wait() for p in ps):
            raise SystemExit("un pezzo del render non è andato")
        monta()


if __name__ == "__main__":
    main(sys.argv[1:])
