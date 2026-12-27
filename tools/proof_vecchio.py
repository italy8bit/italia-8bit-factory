"""Prova animata di "Il vecchio italiano" in 3 parti (27/12/2026): 0-22 s, 22-40 s, 40-60 s.

    python3 -m tools.proof_vecchio palette          # una volta: 56 colori fissi per tutto il video (3 parti comprese)
    python3 -m tools.proof_vecchio rendi 1 2a 3a    # fotogrammi di alcune inquadrature della parte 1 (senza nomi: tutte)
    python3 -m tools.proof_vecchio audio 1          # voce > musica > effetti
    python3 -m tools.proof_vecchio monta 1          # -> output/vecchio_italiano/parte1.mp4 + foglio di contatto
    python3 -m tools.proof_vecchio prova 1 3.4 8.2  # solo qualche fotogramma, in un foglio
Tagli sulla griglia dei 120 BPM (mezzo secondo). Voci scelte: Nonno 1, Uomo 2, Alex standard.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

from characters import npc as N
from engine.gfx import cerchio_parlante as CP
from engine.stabilize import Deflicker
from engine.web3d import frames
from engine.world_video import finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools import storyboard_vecchio as SB
from tools import vecchio_fermi as T
from tools.proof_columbus import profondita
from tools.storyboard_who_is_alex import NPC_M, firma, proietta, sottotitolo

FPS, P, W, H = 30, 6.0, 360, 640
TMP = os.path.join(T.OUT, "_proof")
PALETTE = "videos/vecchio_italiano_palette.json"
VOCI = "audio/voice/vecchio_italiano"
PARTI = {1: (0.0, 22.0), 2: (22.0, 40.0), 3: (40.0, 60.0)}

# battute: n del file -> (inizio, testo a schermo, espressione di Alex nel cerchio)
BATTUTE = {
    0: (0.5, "Il vecchio italiano. Non sa niente... ma te lo *spiega*.", "sicuro"),
    1: (4.4, "Vive nel presente. Contro la sua *volontà*.", "capisci"),
    2: (7.25, "Una volta sì che si stava *bene*!", None),
    3: (10.0, "Avevano il *bagno* in cortile.", "capisci"),
    4: (12.6, "Alla tua età io *lavoravo*!", None),
    5: (15.3, "Infatti è in pensione da *trent'anni*.", "sorriso vero"),
    6: (20.0, "Sono *distrutto*.", None),
}
_dur = {r["n"]: r for r in json.load(open(os.path.join(VOCI, "durate.json")))}
VOCE = [dict(n=n, a=a, b=a + _dur[n]["durata"], chi=_dur[n]["chi"], testo=t, expr=e) for n, (a, t, e) in BATTUTE.items()]


def cam(eye, target, mm):
    return {"eye": list(eye), "target": list(target), "mm": mm}


S_LARGA, S_STR, S_DUE, B_L = (SB.CAM[k] for k in ("sal_larga", "sal_stretta", "sal_due", "bar_largo"))
DIV = (-0.15, 0.42, -2.85)                                   # il Nonno sul divano
# id: (inizio, fine, luogo, camera iniziale, camera finale, serve la profondità?)
SHOTS = [
    ("1a", 0.0, 4.0, "cantiere", T.CAM["hook"], cam((-0.35, 1.72, 4.05), (0.08, 1.38, -2.5), 26), False),
    ("2a", 4.0, 7.0, "salotto", cam((0.35, 1.5, 2.5), (-0.1, 1.12, -3), 26), cam((-0.05, 1.45, 1.9), (-0.15, 1.12, -3), 27), False),
    ("2b", 7.0, 9.5, "salotto", S_STR, cam((-0.15, 1.54, -0.25), (-0.15, 1.49, -3), 27), False),
    ("2c", 9.5, 12.0, "salotto", cam((-0.15, 1.54, -0.25), (-0.15, 1.49, -3), 27), cam((-0.15, 1.53, -0.42), (-0.15, 1.48, -3), 27), False),
    ("3a", 12.0, 15.0, "salotto", cam((-0.35, 1.5, 1.15), (-0.17, 1.15, -3), 25), cam((0.0, 1.5, 0.95), (-0.13, 1.15, -3), 25), False),
    ("3b", 15.0, 17.5, "salotto", cam((-1.05, 1.56, 0.1), (-0.32, 1.5, -3), 27), cam((-0.95, 1.55, -0.1), (-0.33, 1.49, -3), 27), False),
    ("3c", 17.5, 19.5, "bar", B_L, B_L, True),
    ("3d", 19.5, 22.0, "bar", B_L, cam((-0.05, 1.58, 1.65), (-0.05, 1.13, -2.2), 27), True),
]
TAZZE = [(17.5, 2), (18.0, 5), (18.5, 9), (19.0, 14)]


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def camera(s, t):
    _, a, b, _, c0, c1, _ = s
    u = ease((t - a) / (b - 1 / FPS - a))
    f = lambda k: [x + (y - x) * u for x, y in zip(c0[k], c1[k])]
    return {"eye": f("eye"), "target": f("target"), "mm": c0["mm"] + (c1["mm"] - c0["mm"]) * u}


def nf(s):
    return round((s[2] - s[1]) * FPS)


def spec_of(s):
    n = nf(s)
    place = "cantiere" if s[3] == "cantiere" else "interni"
    w3 = {"place": place, "room": s[3], "loop_period": P, "camFrames": [camera(s, s[1] + i / FPS) for i in range(n)]}
    if s[3] == "bar":
        w3["tazze"] = [max(q for ta, q in TAZZE if ta <= s[1] + i / FPS + 1e-6) for i in range(n)]
    return {"name": "vecchio_italiano", "style": "v3", "lang": "it", "bpm": 120, "hud": False, "audio": False,
            "sky": "giorno", "world3d": w3, "scenes": [{"name": "s", "duration": 60.0, "subtitle": [], "events": []}]}


# ---------------------------------------------------------------- bocche dal volume della voce
_INV = {}


def volume(n):
    """Volume della battuta n fotogramma per fotogramma, 0..1."""
    if n not in _INV:
        import soundfile as sf
        x, sr = sf.read(os.path.join(VOCI, f"{n:02d}.wav"), dtype="float32")
        k = sr // FPS
        v = np.array([np.sqrt(np.mean(x[i:i + k] ** 2)) for i in range(0, len(x), k)])
        _INV[n] = v / (np.percentile(v, 95) + 1e-9)
    return _INV[n]


def bocca(t, chi, livelli):
    for v in VOCE:
        if v["chi"] == chi and v["a"] <= t < v["b"]:
            i = int((t - v["a"]) * FPS)
            i -= i % 2                                       # la bocca cambia ogni 2 fotogrammi, come tutto il resto
            e = volume(v["n"])
            x = float(e[min(i, len(e) - 1)])
            return int(sum(x > s for s in livelli))
    return 0


def salto(t, t0, alto=5.0, dur=0.3):
    """Saltello (unità del disegno): su e giù, con un rimbalzino."""
    u = (t - t0) / dur
    if 0 <= u < 1:
        return alto * 4 * u * (1 - u)
    if 1 <= u < 1.6:
        v = (u - 1) / 0.6
        return alto * 0.25 * 4 * v * (1 - v)
    return 0.0


def ciglia(t, *tempi):
    """Palpebra 0..1 per battiti di ciglia lenti, scelti dalla regia."""
    for t0 in tempi:
        u = (t - t0) / 0.32
        if 0 <= u < 1:
            return 1.0 if 0.25 <= u < 0.7 else 0.5
    return 0.0


def nonno(fr, p, c, dep, i, t, su=0.0, lid=None, **kw):
    f = i - i % 2
    k = NPC_M * proietta(c, p)[2]
    h = round((N.fluttua(f, "nonno") / 2.0 + su) * k) / k
    return T.npc(fr, "nonno", p, c, dep, hover=h, lid=N.palpebra(f, "nonno") if lid is None else lid, **kw)


def scena(s, i, fr, dep):
    t, c, idd = i / FPS, camera(s, i / FPS), s[0]
    tk = bocca(t, "N", (0.10, 0.38, 0.75))
    if idd == "1a":                                          # "...ma te lo spiega": si gira e ti guarda [PROPOSTA]
        gira = 3.0
        return nonno(fr, (0.05, 0, 0.62), c, dep, i, t, su=salto(t, gira - 0.13, 6), vista="dietro" if t < gira else "davanti",
                     lid=None if t < gira else ciglia(t, 3.5))
    if idd == "2a":
        return nonno(fr, DIV, c, dep, i, t, lid=max(0.28 if t > 6.0 else 0.0, ciglia(t, 5.0, 6.2)))
    if idd == "2b":
        return nonno(fr, DIV, c, dep, i, t, talk=tk, su=salto(t, 7.3, 3) + salto(t, 8.65, 6), lid=0.0)
    if idd == "2c":                                          # la faccia gli cade: sguardo basso, due battiti lenti
        return nonno(fr, DIV, c, dep, i, t, lid=max(0.0 if t < 10.4 else 0.35, ciglia(t, 10.9, 11.45)))
    if idd == "3a":
        fr = nonno(fr, (-0.62, 0.42, -2.8), c, dep, i, t, talk=tk, su=salto(t, 13.55, 6), lid=0.0 if t < 14.2 else ciglia(t, 14.5))
        p = (0.36, 0.42, -2.75)
        f = i - i % 2
        k = NPC_M * proietta(c, p)[2]
        h = round(N.fluttua(f, "bimbo") / 2.0 * k) / k
        fr = T.npc(fr, "bimbo", p, c, dep, lid=max(0.5, N.palpebra(f, "bimbo")), hover=h)
        x, y, _ = proietta(c, (p[0], p[1] + 0.33, p[2] + 0.3))
        scorre = 1 if (i // 6) % 4 == 0 else 0               # il pollice che scorre: il telefono sussulta
        return SB.telefono(fr, round(x), round(y - h * k) + scorre, 0.62)
    if idd == "3b":
        return nonno(fr, DIV, c, dep, i, t, lid=max(0.0 if t < 16.5 else 0.45, ciglia(t, 15.6, 17.1)))
    # bar: a ogni "ora" il Nonno sprofonda un po' dietro il tavolino e gli scende la palpebra
    ore = sum(t >= a - 1e-6 for a, _ in TAZZE) - 1
    giu = 0.035 * ore
    return nonno(fr, (-0.05, 0.12 - giu, -1.55), c, dep, i, t, talk=tk, su=salto(t, TAZZE[ore][0], 2.5, 0.2) if t < 19.4 else 0,
                 lid=max(0.14 * ore, 1.0 if 21.45 < t else 0.0))


def grafica(s, i, fr):
    t = i / FPS
    for v in VOCE:
        if s[1] <= v["a"] < s[2] and v["a"] - 0.1 <= t < v["b"] + 0.4:
            if v["chi"] == "A":
                pop = i - round((v["a"] - 0.1) * FPS)
                CP.cerchio(fr, "alex", i, v["testo"], talk=bocca(t, "A", (0.12, 0.55)), expr=v["expr"], pop=pop, posto=("alto", "sinistra"))
            else:
                sottotitolo(fr, v["testo"])
    firma(fr)
    return fr


# ---------------------------------------------------------------- palette, render, audio, montaggio
def palette():
    """Un campione di tutti i luoghi del video, così le 3 parti hanno gli stessi 56 colori."""
    V = {"apri": 1.0, "cade": 0.42}, {"apri": 1.0, "cade": 1.0}, {"apri": 0.0, "cade": 0.0}
    gruppi = [("cantiere", {"camShots": [T.CAM["hook"], T.CAM["finale"]]}),
              ("interni", {"room": "salotto", "shots": [S_LARGA, S_STR, S_DUE]}),
              ("interni", {"room": "bar", "shots": [B_L, SB.CAM["bar_nonno"]], "tazze": [14, 2]}),
              ("interni", {"room": "armadio", "shots": [T.CAM["valanga"]] * 2 + [T.CAM["trema"]], "armadio": list(V)})]
    imgs = []
    for place, w in gruppi:
        sp = spec_of(SHOTS[0])
        sp["world3d"] = {"place": place, "loop_period": P, **w}
        ws, bd = world_spec(sp), sky_backdrop(sp)
        n = len(w.get("shots") or w["camShots"])
        for j, raw in enumerate(frames(ws, [(float(j), 1.0 + j) for j in range(n)])):
            imgs.append(style_glow(put_sky(raw, bd, float(j)), dict(sp, _palette_probe=True), noglow_mask(raw, sp)))
    json.dump(median56(np.concatenate(imgs, axis=0)), open(PALETTE, "w"), default=lambda a: np.asarray(a).tolist())
    print(PALETTE)


def rendi(idx, salva):
    pal = json.load(open(PALETTE))
    for s in SHOTS:
        i0 = round(s[1] * FPS)
        run = [i for i in idx if i0 <= i < i0 + nf(s)]
        if not run:
            continue
        sp = dict(spec_of(s), _palette_v3=pal)
        ws, bd = world_spec(sp), sky_backdrop(sp)
        tempi = [((i - i0) / FPS, (i / FPS) % P) for i in run]
        dep = [profondita(r) for r in frames(dict(ws, depthPass=True), tempi)] if s[6] else [None] * len(run)
        stab, k = Deflicker(), 0

        def emit(raw):
            nonlocal k
            if raw is not None:
                i = run[k]
                salva(i, grafica(s, i, scena(s, i, finish_frame(raw, sp, bd, i / FPS), dep[k])))
                k += 1
        continui = len(run) > 1 and run[1] == run[0] + 1
        for raw in frames(ws, tempi):
            emit(stab.push(raw, None, continui))
        emit(stab.flush())
        print("fatto", s[0], len(run), flush=True)


def salva_png(i, img):
    os.makedirs(TMP, exist_ok=True)
    Image.fromarray(img).save(os.path.join(TMP, f"{i:04d}.png"))


def _tazzina(S, seme):
    t = np.arange(int(0.16 * S.SR)) / S.SR
    f = 2500 + 170 * seme
    return (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.63 * t)) * np.exp(-t * 38)


def _toc(S, f):
    t = np.arange(int(0.05 * S.SR)) / S.SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 90)


def effetti(parte, dur):
    from engine.audio import song_vecchio as SONG
    from engine.audio import synth as S
    fx = np.zeros((int(dur * S.SR) + S.SR, 2))
    if parte == 1:
        n = int(4.0 * S.SR)                                  # motore dell'escavatore, lontano
        t = np.arange(n) / S.SR
        mot = S.onepole(S.noise(4.0, 4), 260)[:n] * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * t)) * np.minimum(1, (4.0 - t) / 0.25)
        S.add(fx, mot, 0.0, 0.5, 0.3)
        S.add(fx, S.sfx("pop"), 2.87, 0.6)                   # si gira
        for a in (8.65, 13.55):
            S.add(fx, S.sfx("pop"), a, 0.35)
        q0 = 0
        for j, (a, q) in enumerate(TAZZE):
            for m in range(q - q0 if j else 2):
                S.add(fx, _tazzina(S, (m * 3 + j) % 7), a + 0.035 * m, 0.30, -0.3 + 0.1 * m)
            q0 = q
        for m in range(8):                                   # orologio veloce: le ore al bar
            S.add(fx, _toc(S, 1500 if m % 2 else 1100), 17.5 + 0.25 * m, 0.35, -0.5)
    return fx[:int(dur * S.SR)]


def audio(parte):
    """VOCE > MUSICA > EFFETTI: musica circa 17 dB sotto mentre si parla. -14 LUFS, picco <= -1,5 dBTP."""
    import soundfile as sf
    from engine.audio import song_vecchio as SONG
    from engine.audio import synth as S
    a0, b0 = PARTI[parte]
    dur, sr = b0 - a0, S.SR
    voce = np.zeros((int(dur * sr) + sr, 2))
    spans = []
    for v in VOCE:
        if a0 <= v["a"] < b0:
            x, r = sf.read(os.path.join(VOCI, f"{v['n']:02d}.wav"), dtype="float64")
            x = np.interp(np.arange(int(len(x) * sr / r)) * r / sr, np.arange(len(x)), x)
            X = np.fft.rfft(x)                               # taglio dolce sotto i 90 Hz
            X *= 1 / np.sqrt(1 + (90 / np.maximum(np.fft.rfftfreq(len(x), 1 / sr), 1e-3)) ** 8)
            x = np.fft.irfft(X, len(x))
            x *= 0.13 / np.sqrt(np.mean(x[np.abs(x) > 0.02 * np.abs(x).max()] ** 2))      # tutte le voci alla stessa altezza
            S.add(voce, x * (0.8 if v["n"] == 0 else 1.0), v["a"] - a0, 1.0)              # l'hook è sottovoce
            spans.append((v["a"] - a0, v["b"] - a0))
    voce = voce[:int(dur * sr)]
    mus = getattr(SONG, f"parte{parte}")(dur)
    fx = effetti(parte, dur)
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-12)
    att = np.abs(fx).max(1) > 1e-4
    mus = mus * 0.13 / rms(mus) * 10 ** (-7 / 20) * S.duck_env(dur, spans, 10 ** (-10 / 20), 0.12)[:, None][:len(voce)]
    fx = fx * 0.13 / rms(fx[att]) * 10 ** (-15 / 20) * S.duck_env(dur, spans, 10 ** (-7 / 20), 0.05)[:, None][:len(voce)]
    mix = voce + mus + fx
    raw, out = os.path.join(TMP, f"raw{parte}.wav"), os.path.join(TMP, f"audio{parte}.wav")
    os.makedirs(TMP, exist_ok=True)
    S.write_wav(raw, mix / np.abs(mix).max() * 0.9)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    f"afade=t=in:d=0.02,afade=t=out:st={dur - 0.02}:d=0.02,alimiter=limit=0.5:attack=1:release=40,"
                    "loudnorm=I=-14:TP=-3:LRA=11", "-ar", "48000", "-ac", "2", out], check=True)
    print(out)
    return out


def monta(parte):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    a, b = PARTI[parte]
    out = os.path.join(T.OUT, f"parte{parte}.mp4")
    wr = VideoWriter(out, FPS, os.path.join(TMP, f"audio{parte}.wav"), b - a, size=(W, H), scale=3)
    keys = []
    for i in range(round(a * FPS), round(b * FPS)):
        img = np.asarray(Image.open(os.path.join(TMP, f"{i:04d}.png")).convert("RGB"))
        wr.write(img)
        if i % 15 == 0:
            keys.append((i / FPS, img))
    wr.close()
    contact_sheet(keys, os.path.join(T.OUT, f"parte{parte}_contatto.png"), cols=11, title=f"Il vecchio italiano - parte {parte}")
    print(out)


def main(a):
    if a[0] == "palette":
        return palette()
    parte = int(a[1])
    f0, f1 = (round(x * FPS) for x in PARTI[parte])
    if a[0] == "rendi":
        rendi([i for s in SHOTS if not a[2:] or s[0] in a[2:] for i in range(round(s[1] * FPS), round(s[2] * FPS)) if f0 <= i < f1], salva_png)
    elif a[0] == "prova":
        got = {}
        rendi(sorted(round(float(x) * FPS) for x in a[2:]), got.__setitem__)
        k = sorted(got)
        Image.fromarray(np.concatenate([got[i] for i in k], 1)).save(os.path.join(TMP, "prova.png"))
    else:
        {"audio": audio, "monta": monta}[a[0]](parte)


if __name__ == "__main__":
    main(sys.argv[1:])
