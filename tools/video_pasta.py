"""VIDEO "5 pastas, 5 pairings" (60 s, verticale, inglese, senza Alex). Stato: PROVA.

Segue lo storyboard v2 approvato da Giulio l'11/12/2026 (tools/storyboard_pasta.py, videos/5_pastas_storyboard.md):
stesse paste, stessi piatti, stesse inquadrature, ora animate. Un solo mondo 3D (world/places/howitworks_pasta.js) con
tutte le paste, i piatti e gli oggetti, animato fotogramma per fotogramma (spec.itemFrames, spec.camFrames);
finitura V3 con palette FISSA di 56 colori per tutto il video; grafica V3 (titoli ARCADE, orologino e tempo,
etichetta con linea guida, sottotitoli, firma); voce Kokoro af_heart (tools/voce_pasta.py); chiptune 120 BPM
(engine/audio/song_pasta.py); gerarchia VOCE > MUSICA > EFFETTI; loop perfetto (ultimo fotogramma ~ fotogramma 0).

Struttura di ogni scena pasta (10 s, tempi relativi): A 0-2 solido che gira piano, titolo e tempo (pop a 0,5);
B 2-3,5 trasparenza a dithering; C 3,5-5 pausa ferma, la sagoma scura del piatto si colora sull'abbinamento,
etichetta; D 5-8 la pasta scende nel piatto e si completa, camera sempre in movimento; E 8-9 piatto finito che gira;
F 9-10 il piatto sparisce a dithering e al suo posto compare la pasta dopo.

Uso:
  python3 -m tools.video_pasta proof           -> output/pasta/proof.mp4 (0-15 s + 45-60 s) + contatto + QA
  python3 -m tools.video_pasta proof 20 30     -> un tratto a scelta
  python3 -m tools.video_pasta full            -> output/pasta/5_pastas.mp4 (solo dopo l'ok al proof)
  python3 -m tools.video_pasta still 0,150,300 -> output/pasta/still.png (fotogrammi singoli, prove)
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from engine.audio import song_pasta as SONG
from engine.audio import synth as S
from engine.web3d import frames
from engine.world_video import finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools import storyboard_pasta as SB

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pasta"
TMP = OUT / "_cache"
VOCE = ROOT / "audio" / "voice" / "5_pastas_af_heart"
FPS, DUR = 30, 60.0
N = int(FPS * DUR)
W, H = 360, 640
ORDINE = SB.ORDINE
CAMS, HOOK = SB.CAMS, SB.HOOK
PROPS = ["olio", "cucchiaio", "forchetta", "brocca", "pane"]
PROP_SCALA = {"pane": 0.6}


# ------------------------------------------------------------------ utilità
def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def seg(u, a, b):
    return min(1.0, max(0.0, (u - a) / (b - a)))


def lerp_cam(a, b, u):
    return {"eye": [x + (y - x) * u for x, y in zip(a["eye"], b["eye"])],
            "target": [x + (y - x) * u for x, y in zip(a["target"], b["target"])],
            "mm": a.get("mm", 50) + (b.get("mm", 50) - a.get("mm", 50)) * u}


def orbit(c, deg):
    ex, ey, ez = c["eye"]
    tx, _, tz = c["target"]
    a = math.radians(deg)
    dx, dz = ex - tx, ez - tz
    return {"eye": [tx + dx * math.cos(a) - dz * math.sin(a), ey, tz + dx * math.sin(a) + dz * math.cos(a)],
            "target": list(c["target"]), "mm": c.get("mm", 50)}


def toward(c, k):
    e, t = np.array(c["eye"]), np.array(c["target"])
    return {"eye": list(e + (t - e) * k), "target": list(c["target"]), "mm": c.get("mm", 50)}


# ------------------------------------------------------------------ voce (tempi assoluti)
def _t_battute():
    t = {"h1": 0.3, "h2": 1.55, "h3": 3.2, "c1": 55.3, "c2": 57.1, "c3": 59.0}
    for i, n in enumerate(ORDINE):
        s, p = 5.0 + 10 * i, n[:2]
        t[f"{p}_a"], t[f"{p}_c"], t[f"{p}_d1"] = s + 0.03, s + 3.6, s + 5.1
    return t


def battute():
    meta = {m["id"]: m for m in json.load(open(VOCE / "lines.json"))}
    t = _t_battute()
    # seconde metà delle battute: subito dopo la prima (pausa breve); il ketchup dopo una pausa lunga e il bip
    t["fu_d1"] = 45.0 + 6.0
    for p in ("pe", "fa", "sp", "co"):
        t[f"{p}_d2"] = t[f"{p}_d1"] + meta[f"{p}_d1"]["dur"] + (0.1 if p == "fa" else 0.28)
    t["bip"] = t["fu_d1"] + meta["fu_d1"]["dur"] + 0.02
    t["fu_d2"] = t["bip"] + BIP + 0.02
    out = [dict(id=k, t=t[k], dur=m["dur"], text=m["text"], wav=VOCE / f"{k}.wav") for k, m in meta.items()]
    return sorted(out, key=lambda b: b["t"]), t


BIP = 0.34
_B = None


def B():
    global _B
    if _B is None:
        _B = battute()
    return _B


SUB = {"h1": "*Five* pastas.", "h2": "*Five* perfect partners.", "h3": "Stop *mixing* them up.",
       "pe_c": "*Oil* and *Parmesan*.", "pe_d1": "Fridge empty? *Dinner solved.*", "pe_d2": "And somehow it still *wins*.",
       "fa_c": "*Pesto*.", "fa_d1": "Looks like a *bow tie*, tastes like a *green hug*.",
       "sp_c": "*Carbonara*.", "sp_d1": "And please, *no cream*.", "sp_d2": "We need to talk about the *cream*.",
       "co_c": "*Bolognese*.", "co_d1": "Every shell is a *tiny bowl*.", "co_d2": "Still bringing the *bread*, though.",
       "fu_c": "*Tomato* and *basil*.", "fu_d1": "I said *tomato*, not f***ing ketchup.",
       "c1": "What's your *favorite* pasta?", "c2": "Let me know in the *comments*.", "c3": "*Ciao!*"}
for _n in ORDINE:
    SUB[_n[:2] + "_a"] = SB.frase_tempo(_n)
UNITE = {"fa_d2": "fa_d1", "fu_d2": "fu_d1"}          # seconde metà che restano sotto lo stesso sottotitolo


def sottotitolo(t):
    """Sottotitolo della battuta in corso: da quando parte a 0,35 s dopo la fine (o fino alla battuta dopo)."""
    bs, tt = B()
    fine = {}
    for b in bs:
        k = UNITE.get(b["id"], b["id"])
        fine[k] = max(fine.get(k, 0), b["t"] + b["dur"])
    inizi = sorted((t0, k) for k, t0 in tt.items() if k in SUB)
    for j, (t0, k) in enumerate(inizi):
        dopo = inizi[j + 1][0] if j + 1 < len(inizi) else 99.0
        t1 = 59.6 if k == "c3" else min(fine[k] + 0.35, dopo)      # "Ciao!" spento a 59,6 (prompt)
        if t0 - 0.03 <= t < t1:
            return SUB[k]
    return None


# ------------------------------------------------------------------ stato del mondo a ogni fotogramma
def _pasta(n, show=1, **k):
    d = {"show": show, "x": 0, "y": 0, "z": 0, "rot": SB.ROT_A[n], "tilt": SB.TILT.get(n, [0, 0]), "clear": 0.0,
         "fade": 1.0, "inv": False}
    d.update(k)
    return d


def _piatto(show=1, fade=1.0, dark=0.0, rot=20.0, extra=1.0, inv=False):
    return {"show": show, "x": 0, "y": 0, "z": 0, "rot": rot, "dark": dark, "fade": fade, "inv": inv,
            "layers": {"piatto": fade, "pasta": fade, "condimento": fade, "extra": extra * fade}}


def _prop(show=1, x=0.0, y=0.0, z=0.0, rot=0.0, tilt=(0, 0), fade=1.0):
    return {"show": show, "x": x, "y": y, "z": z, "rot": rot, "tilt": list(tilt), "fade": fade, "inv": False}


def r_iniziale(i):
    """Rotazione della pasta i all'inizio della sua scena e quanto gira fino alla pausa ferma (3,5 s, ease-out)."""
    n = ORDINE[i]
    if i == 0:                                         # la penne arriva dal giro dell'apertura: a 5,0 è a 40 gradi
        return SB.theta(5.5) % 360 + SB.ROT0, 252.0    # 252 gradi in 3,5 s: parte a 144 gradi/s come il giro
    return SB.ROT_A[n] - 40.0, 40.0


def giro_items(t, t0):
    """Le 5 paste che girano (apertura e chiusura), come nello storyboard."""
    it, mix = SB.items_giro(t, t0)
    out = []
    for d in it:
        n = d["what"]
        if d.get("show"):
            out.append(_pasta(n, rot=d["rot"], tilt=d["tilt"], fade=d["fade"], inv=d.get("inv", False)))
        else:
            out.append({"show": 0})
    return out, mix


def cam_scena(i, u):
    n = ORDINE[i]
    c = CAMS[n]
    if u < 3.1:
        if i == 0:
            return lerp_cam(HOOK, orbit(c["A"], -10 + 16 * u / 3.1), ease(u / 1.0))
        return orbit(c["A"], -14 + 20 * u / 3.1)
    if u < 3.5:
        return lerp_cam(orbit(c["A"], 6), c["C"], ease((u - 3.1) / 0.4))
    if u < 5.0:
        return c["C"]                                     # pausa ferma
    whip = 55 * ease(seg(u, 7.85, 8.15)) if n == "spaghetti" else 0.0
    dcam = orbit(lerp_cam(c["C"], c["D"], ease((u - 5.0) / 0.7)), -10 + 6 * (u - 5.0) + whip)
    if u < 8.0:
        return dcam
    ecam = orbit(toward(c["E"], 0.06 * (u - 8.0)), 6 * (u - 8.0) + whip)
    dfin = orbit(c["D"], -10 + 18 + 6 * (u - 8.0) + whip)
    cur = lerp_cam(dfin, ecam, ease((u - 8.0) / 0.6))
    if u < 9.0:
        return cur
    nxt = HOOK if i == 4 else orbit(CAMS[ORDINE[i + 1]]["A"], -14)
    e9 = lerp_cam(orbit(c["D"], 14 + whip), orbit(toward(c["E"], 0.06), 6 + whip), 1.0)
    return lerp_cam(e9, nxt, ease(u - 9.0))


def items_scena(i, u):
    n = ORDINE[i]
    paste = [{"show": 0} for _ in ORDINE]
    piatti = [{"show": 0} for _ in ORDINE]
    props = [{"show": 0} for _ in PROPS]
    r0, dr = r_iniziale(i)
    # la pasta
    if u < 3.5:
        rot = r0 + dr * (1 - (1 - u / 3.5) ** 2)
        paste[i] = _pasta(n, rot=rot, clear=ease(seg(u, 2.0, 3.5)))
    elif u < 5.0:
        paste[i] = _pasta(n, rot=r0 + dr, clear=1.0)
    elif u < 5.8:
        e = ease((u - 5.0) / 0.8)
        paste[i] = _pasta(n, rot=r0 + dr, clear=1.0, y=-0.07 * e, fade=1 - e, inv=True)
    # il piatto
    rot = 20.0 + (10.0 * (u - 5.0) if u > 5.0 else 0.0)
    if 2.6 <= u < 9.0:
        fade = ease(seg(u, 2.6, 3.4))
        dark = 0.75 * (1 - ease(seg(u, 3.7, 4.4)))
        extra = ease(seg(u, 5.6, 7.0))
        piatti[i] = _piatto(fade=fade, dark=dark, rot=rot, extra=extra)
    elif u >= 9.0:
        piatti[i] = _piatto(fade=1 - seg(u, 9.0, 10.0), rot=rot)
    # gli oggetti del funzionamento
    if n == "penne" and 5.6 <= u < 6.9:
        props[0] = _prop(x=-0.03, y=0.09, z=0.02, fade=min(seg(u, 5.6, 5.75), 1 - seg(u, 6.75, 6.9)))
    if n == "farfalle" and 5.3 <= u < 7.0:
        props[1] = _prop(x=0.07, y=0.13, z=0.0, rot=60, tilt=(0, -30 * ease(seg(u, 5.5, 6.1))),
                         fade=min(seg(u, 5.3, 5.5), 1 - seg(u, 6.8, 7.0)))
    if n == "spaghetti":
        if 5.2 <= u < 6.6:
            props[2] = _prop(x=0.02, y=0.11, z=0.0, rot=30 + 400 * (u - 5.2),
                             fade=min(seg(u, 5.2, 5.35), 1 - seg(u, 6.45, 6.6)))
        if 6.5 <= u < 8.6:
            props[3] = _prop(x=0.4 - 0.24 * ease(seg(u, 6.5, 6.9)), y=0.06, z=0.05)
    if n == "conchiglie" and 6.7 <= u < 8.6:
        x = 0.35 - 0.25 * ease(seg(u, 6.7, 7.1)) + 0.25 * ease(seg(u, 8.2, 8.6))
        y = 0.09 - 0.015 * math.sin(math.pi * seg(u, 7.3, 7.9))
        props[4] = _prop(x=x, y=y, z=0.06, rot=160)
    # F: la pasta dopo compare dove c'era il piatto
    if u >= 9.0:
        v = seg(u, 9.0, 10.0)
        if i < 4:
            m = ORDINE[i + 1]
            r1, _ = r_iniziale(i + 1)
            paste[i + 1] = _pasta(m, rot=r1 - 22.9 * (1 - v), fade=v, inv=True)
        else:                                            # fusilli -> torna la penne che gira (chiusura)
            t = 5.0 + 10 * i + u
            fr = (t - (SB.T0 + 55.0)) * 30
            ang = SB.theta(fr / 30) % 360 + SB.ROT0
            paste[0] = _pasta("penne", rot=ang, tilt=[0, 0], fade=v, inv=True)
    return paste + piatti + props


def stato(f):
    """(items, camera, grafica) al fotogramma f."""
    t = f / FPS
    hud = {"title": None, "a": 0.0, "tempo": None, "label": None, "linee": 0.0}
    vuoti = [{"show": 0} for _ in range(len(ORDINE) + len(PROPS))]
    if t < 5.0 or t >= 55.0:
        t0 = SB.T0 if t < 5.0 else SB.T0 + 55.0
        paste, mix = giro_items(t, t0)
        hud["linee"] = mix
        hud["title"] = "5 PASTAS, 5 PAIRINGS"
        hud["a"] = 1 - ease(seg(t, 4.0, 4.5)) if t < 5.0 else ease(seg(t, 56.0, 56.5))
        return paste + vuoti, HOOK, hud
    i = int((t - 5.0) // 10)
    u = t - 5.0 - 10 * i
    n = ORDINE[i]
    it, cam = items_scena(i, u), cam_scena(i, u)
    if 0.5 <= u < 3.5:
        hud["title"], hud["tempo"] = n.upper(), SB.TEMPI[n][0] + " MIN"
        hud["a"] = min(seg(u, 0.5, 0.63), 1 - seg(u, 3.37, 3.5))
    elif 3.6 <= u < 5.13:
        ax, ay = SB.proietta(CAMS[n]["C"], (-0.08, 0.07, 0.04))
        hud["label"] = (SB.ABBINA[n], (int(ax), int(ay)), (int(ax) - 70, int(ay) - 70))
        hud["a"] = min(seg(u, 3.6, 3.73), 1 - seg(u, 5.0, 5.13))
    return it, cam, hud


# ------------------------------------------------------------------ mondo 3D
def vspec(item_frames, cam_frames):
    first = [dict(d, what=w) for d, w in zip(item_frames[0], ITEM_NOMI)]
    for d, w in zip(first, ITEM_NOMI):
        if w in SB.SCALA:
            d["scale"] = SB.SCALA[w]
        elif w.split(":")[-1] in PROP_SCALA:
            d["scale"] = PROP_SCALA[w]
    return SB.vspec({"items": first, "itemFrames": item_frames, "camFrames": cam_frames, "cam": cam_frames[0]})


ITEM_NOMI = ORDINE + ["piatto:" + n for n in ORDINE] + PROPS


def render_blocco(args):
    """Render 3D + finitura V3 di un blocco di fotogrammi (in un processo a parte)."""
    fr_list, pal, tag = args
    st = [stato(f) for f in fr_list]
    v = vspec([s[0] for s in st], [s[1] for s in st])
    v = dict(v, _palette_v3=pal)
    bd = sky_backdrop(v)
    out = []
    for k, raw in enumerate(frames(world_spec(v), [(k, f / FPS) for k, f in enumerate(fr_list)])):
        out.append(finish_frame(np.array(raw), v, SB.cielo(bd, st[k][1]), fr_list[k] / FPS))
    arr = np.stack(out)
    p = TMP / f"blocco_{tag}.npy"
    np.save(p, arr)
    return str(p)


def _mc(img, n):
    from PIL import Image
    p = Image.fromarray(np.ascontiguousarray(img)).quantize(colors=n, method=Image.Quantize.MEDIANCUT,
                                                           dither=Image.Dither.NONE).getpalette()[:3 * n]
    return ["#%02x%02x%02x" % tuple(p[i:i + 3]) for i in range(0, 3 * n, 3)]


def palette():
    """56 colori fissi per tutto il video: un fotogramma ogni secondo + l'ultimo (anche nel proof)."""
    p = TMP / "palette.json"
    if p.exists():
        return json.loads(p.read_text())
    idx = list(range(0, N, 15)) + [N - 1]
    st = [stato(f) for f in idx]
    v = vspec([s[0] for s in st], [s[1] for s in st])
    bd = sky_backdrop(v)
    imgs = []
    for k, raw in enumerate(frames(world_spec(v), [(k, f / FPS) for k, f in enumerate(idx)])):
        imgs.append(style_glow(put_sky(raw, SB.cielo(bd, st[k][1]), idx[k] / FPS), dict(v, _palette_probe=True), noglow_mask(raw, v)))
    # metà dei 56 colori come sempre (pesati: il blu del fondale, che c'è in ogni fotogramma), metà contando ogni
    # colore una volta sola (a passi di 4 livelli): così anche il giallo delle penne, il verde del pesto e il rosso
    # del sugo hanno i loro toni
    tutto = np.concatenate(imgs, axis=0)
    px = tutto.reshape(-1, 3) // 4 * 4 + 2
    uni = np.unique(px, axis=0)
    side = int(np.ceil(np.sqrt(len(uni))))
    sq = np.zeros((side * side, 3), np.uint8)
    sq[:len(uni)] = uni
    sq[len(uni):] = uni[0]
    pal = _mc(tutto, 28) + _mc(sq.reshape(side, side, 3), 28)
    TMP.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(pal))
    return pal


# ------------------------------------------------------------------ grafica V3
_BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 + 1 / 32
SOGLIA = np.tile(_BAY, (H // 4, W // 4))


def grafica(fr, f):
    _, _, hud = stato(f)
    sub = sottotitolo(f / FPS)
    base = SB.grafica(fr, sub=sub, linee=hud["linee"])
    if hud["a"] <= 0 or not (hud["title"] or hud["label"]):
        return base
    pieno = SB.grafica(fr, sub=sub, title=hud["title"], tempo=hud["tempo"],
                       labels=[hud["label"]] if hud["label"] else (), linee=hud["linee"])
    if hud["a"] >= 1:
        return pieno
    m = SOGLIA < hud["a"]                       # entra ed esce a dithering Bayer fisso sullo schermo
    return np.where(m[..., None], pieno, base)


# ------------------------------------------------------------------ audio
LIV = {"musica": -9.0, "musica_sotto": -17.0, "effetti": -14.0, "effetti_sotto_voce": -6.0}


def cues():
    c = []
    for t0 in (SB.T0, SB.T0 + 55.0):                    # swoosh a ogni trasformazione delle paste che girano
        for k in range(6):
            t = t0 + k + 22 / 30
            if (0 <= t < 5.0) or (55.0 <= t < 60.0):
                c.append((t, "swish"))
    for i, n in enumerate(ORDINE):
        s = 5.0 + 10 * i
        c += [(s + 0.5, "pop"), (s + 2.0, "swish"), (s + 3.6, "pop"), (s + 3.66, "ping"), (s + 9.0, "swish")]
        if n == "penne":
            c += [(s + 5.6, "pour"), (s + 6.5, "clink")]
        if n == "farfalle":
            c += [(s + 5.9, "gurgle")]
        if n == "spaghetti":
            c += [(s + 5.4 + 0.3 * k, "tick") for k in range(4)] + [(s + 7.85, "whoosh")]
        if n == "conchiglie":
            c += [(s + 5.7, "gurgle"), (s + 7.3, "tick")]
    return c


def audio(path, tratti):
    bs, tt = B()
    sr = S.SR
    voce = np.zeros((int(DUR * sr), 2))
    spans = []
    for x in bs:
        v = S.load_wav(x["wav"], x["dur"] + 0.1)
        i = int(x["t"] * sr)
        m = min(len(v), len(voce) - i)
        voce[i:i + m] += v[:m]
        spans.append((x["t"], x["t"] + x["dur"]))
    # bip della parolaccia: sta nella traccia della voce (prende il suo posto), allo stesso livello
    bp = SONG.bip(BIP)
    i = int(tt["bip"] * sr)
    ref = np.sqrt(np.mean(voce[int(tt["fu_d1"] * sr):i] ** 2)) + 1e-9
    voce[i:i + len(bp)] += (bp * ref / np.sqrt(np.mean(bp ** 2)) * 0.8)[:, None]
    spans.append((tt["bip"], tt["bip"] + BIP))
    mus = SONG.musica(DUR)
    fx = SONG.effetti(cues(), DUR)
    parla = np.zeros(len(voce), bool)
    for t0, t1 in spans:
        parla[int(t0 * sr):int(t1 * sr)] = True
    attivo_fx = np.abs(fx).max(1) > 1e-3

    def rms(x, m):
        return float(np.sqrt(np.mean(x[m] ** 2)) + 1e-12)

    # GERARCHIA (Giulio, 11/12/2026): VOCE > MUSICA > EFFETTI (come tools/video_made_in_italy.py)
    X = np.fft.rfft(voce, axis=0)
    fq = np.fft.rfftfreq(voce.shape[0], 1 / sr)
    voce = np.fft.irfft(X * (1 / np.sqrt(1 + (300 / np.maximum(fq, 1)) ** 16))[:, None], n=voce.shape[0], axis=0)
    rv = rms(voce, parla)
    sotto = S.duck_env(DUR, spans, 10 ** ((LIV["musica_sotto"] - LIV["musica"]) / 20), 0.08)[:, None]
    mus = mus * (10 ** (LIV["musica"] / 20) * rv / rms(mus, ~parla))
    M_ = np.fft.rfft(mus, axis=0)
    fqm = np.fft.rfftfreq(mus.shape[0], 1 / sr)
    basso = np.fft.irfft(M_ * (1 / np.sqrt(1 + (fqm / 150) ** 8))[:, None], n=mus.shape[0], axis=0)
    mus = (mus - basso) * sotto + basso
    fxd = S.duck_env(DUR, spans, 10 ** (LIV["effetti_sotto_voce"] / 20), 0.05)[:, None]
    fx = fx * (10 ** (LIV["effetti"] / 20) * rv / rms(fx, attivo_fx)) * fxd
    for nome, x in (("voce", voce), ("musica", mus), ("effetti", fx)):
        print(f"  {nome:8s} sotto la voce {20 * np.log10(rms(x, parla) / rv):6.1f} dB   "
              f"senza voce {20 * np.log10(rms(x, ~parla) / rv):6.1f} dB")
    tot = mus + fx + voce
    pezzo = np.concatenate([tot[int(a * sr):int(b * sr)] for a, b in tratti])
    from tools.video_made_in_italy import limita, misura
    gain, tetto = 1.0, -3.0
    for _ in range(8):
        out = S.band_limit(limita(pezzo * gain, 10 ** (tetto / 20)), 11000)
        nf = int(0.02 * sr)
        ramp = np.linspace(0, 1, nf)[:, None]
        out[:nf] *= ramp
        out[-nf:] *= ramp[::-1]
        S.write_wav(path, out)
        lu = misura(str(path))
        if abs(lu["lufs"] + 14) < 0.4 and lu["true_peak_dbtp"] <= -1.8:
            break
        if lu["true_peak_dbtp"] > -1.8:
            tetto -= lu["true_peak_dbtp"] + 1.8 + 0.2
        gain *= 10 ** ((-14 - lu["lufs"]) / 20)
    print("  audio:", lu)
    return path


# ------------------------------------------------------------------ render
def render(path, tratti, contatto="5 pastas"):
    from engine.contact import contact_sheet
    from engine.stabilize import Deflicker
    from engine.video import VideoWriter
    from PIL import Image
    t_all = time.time()
    TMP.mkdir(parents=True, exist_ok=True)
    pal = palette()
    print(f"  palette fissa: {len(pal)} colori ({time.time() - t_all:.0f} s)", flush=True)
    fr_all = [f for a, b in tratti for f in range(int(round(a * FPS)), int(round(b * FPS)))]
    blocchi = [fr_all[k:k + 75] for k in range(0, len(fr_all), 75)]
    with ProcessPoolExecutor(4) as ex:
        files = list(ex.map(render_blocco, [(b, pal, f"{b[0]:04d}") for b in blocchi]))
    print(f"  3D + finitura: {time.time() - t_all:.0f} s", flush=True)
    wav = audio(path.with_suffix(".wav"), tratti)
    dur = len(fr_all) / FPS
    vw = VideoWriter(path, fps=FPS, audio=wav, duration=dur, size=(W, H), scale=3)
    st = Deflicker()
    chiavi = []
    gruppi = {}
    k = 0
    for fl in files:
        arr = np.load(fl)
        for fr in arr:
            f = fr_all[k]
            img = grafica(fr, f)
            tr = next(j for j, (a, b) in enumerate(tratti) if a * FPS <= f < b * FPS)
            o = st.push(img, gruppi.setdefault(tr, object()), True)
            if o is not None:
                vw.write(o)
            if f % 15 == 0 or f == N - 1:
                chiavi.append((f / FPS, img))
            if f == 0:
                Image.fromarray(img).save(TMP / "frame0.png")
            if f == N - 1:
                Image.fromarray(img).save(TMP / "frame_last.png")
            k += 1
        os.unlink(fl)
    last = st.flush()
    if last is not None:
        vw.write(last)
    vw.close()
    contact_sheet(chiavi, path.with_name(path.stem + "_contact.png"), cols=10,
                  title=f"{contatto} - un fotogramma ogni 0,5 s")
    if (TMP / "frame0.png").exists() and (TMP / "frame_last.png").exists():
        a, b = (np.asarray(Image.open(TMP / x)).astype(float) for x in ("frame0.png", "frame_last.png"))
        print(f"  loop: differenza media primo/ultimo fotogramma {np.abs(a - b).mean():.2f} (limite 3)")
    print(f"scritto {path} in {time.time() - t_all:.0f} s")
    subprocess.run([sys.executable, "-m", "engine.qa", str(path)], cwd=ROOT)
    return path


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "proof"
    OUT.mkdir(parents=True, exist_ok=True)
    if modo == "proof":
        if len(sys.argv) > 3:
            tratti = [(float(sys.argv[2]), float(sys.argv[3]))]
        else:
            tratti = [(0.0, 15.0), (45.0, 60.0)]
        render(OUT / "proof.mp4", tratti, "5 pastas - PROOF (PROVA): 0-15 s + 45-60 s")
    elif modo == "full":
        render(OUT / "5_pastas.mp4", [(0.0, DUR)], "5 pastas, 5 pairings")
    elif modo == "audio":
        audio(OUT / "audio.wav", [(0.0, DUR)])
    elif modo == "still":
        from PIL import Image
        fr = [int(x) for x in sys.argv[2].split(",")]
        pal = palette()
        TMP.mkdir(parents=True, exist_ok=True)
        arr = np.load(render_blocco((fr, pal, "still")))
        Image.fromarray(np.concatenate([grafica(a, f) for a, f in zip(arr, fr)], 1)).save(OUT / "still.png")
        print("scritto", OUT / "still.png")


if __name__ == "__main__":
    main()
