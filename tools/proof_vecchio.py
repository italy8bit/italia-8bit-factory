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

from characters import alex_anim as AA
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import npc as N
from characters.base import lupo_base_v2 as B
from engine.gfx import cerchio_parlante as CP
from engine.stabilize import Deflicker
from engine.web3d import frames
from engine.world_video import finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools import storyboard_vecchio as SB
from tools import vecchio_fermi as T
from tools.proof_columbus import profondita
from tools.storyboard_who_is_alex import ALTEZZA_M, NPC_M, PAL, PX_K1, firma, proietta, sottotitolo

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
    7: (22.6, "Di *Internet* non mi fido!", None),
    8: (24.6, "Poi legge che domani spengono il *sole*... e avvisa *trentasette* gruppi.", "sicuro"),
    9: (29.15, "Pronto? *Pronto*?!", None),
    10: (30.8, "Quello è il *telecomando*.", "capisci"),
    11: (32.75, "Ho la *febbre*.", None),
    12: (34.15, "Non sono un medico, ma... *latte e miele*.", None),
    13: (36.7, "E la *macchina* non parte.", None),
    14: (38.65, "*Latte e miele*.", None),
    15: (43.25, "Non si sa *mai*!", None),
    16: (44.75, "Ha il *caricabatterie* del '98. Il telefono, no.", "capisci"),
    17: (48.35, "Per fortuna io sono diverso. Io sono *moderno*.", None),
    18: (51.5, "Sempre con quel *telefono*!", None),
    19: (53.1, "", None),                                      # la scritta è quella dell'IMPACT
    20: (56.4, "*Benvenuto*.", None),
    21: (57.85, "...*Capisci*?", None),
}
_dur = {r["n"]: r for r in json.load(open(os.path.join(VOCI, "durate.json")))}
VOCE = [dict(n=n, a=a, b=a + _dur[n]["durata"], chi=_dur[n]["chi"], testo=t, expr=e) for n, (a, t, e) in BATTUTE.items()]


def cam(eye, target, mm):
    return {"eye": list(eye), "target": list(target), "mm": mm}


S_LARGA, S_STR, S_DUE, B_L = (SB.CAM[k] for k in ("sal_larga", "sal_stretta", "sal_due", "bar_largo"))
B_N = SB.CAM["bar_nonno"]
FIN = T.CAM["finale"]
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
    ("4a", 22.0, 24.5, "salotto", cam((0.65, 1.5, 0.05), (-0.22, 1.46, -3), 27), cam((0.55, 1.5, -0.2), (-0.21, 1.45, -3), 27), False),
    ("4b", 24.5, 29.0, "salotto", cam((-0.1, 1.5, 1.2), (-0.15, 1.2, -3), 27), S_LARGA, False),
    ("4c", 29.0, 30.5, "salotto", cam((-0.15, 1.55, 0.05), (-0.15, 1.5, -3), 27), S_STR, False),
    ("4d", 30.5, 32.5, "salotto", S_STR, cam((-0.15, 1.54, -0.3), (-0.15, 1.49, -3), 27), False),
    ("5a", 32.5, 34.0, "bar", B_L, cam((-0.05, 1.64, 2.0), (-0.05, 1.14, -2.2), 26), True),
    ("5b", 34.0, 36.5, "bar", B_N, cam((-0.42, 1.53, 0.68), (-0.45, 1.25, -2.2), 30), True),
    ("5c", 36.5, 38.5, "bar", B_L, cam((-0.05, 1.64, 2.0), (-0.05, 1.14, -2.2), 26), True),
    ("5d", 38.5, 40.0, "bar", B_N, cam((-0.42, 1.53, 0.76), (-0.45, 1.25, -2.2), 30), True),
    ("6a", 40.0, 41.5, "armadio", T.CAM["trema"], cam((0.15, 1.5, 3.1), (0.15, 1.4, -4), 29), False),
    ("6b", 41.5, 44.5, "armadio", T.CAM["valanga"], T.CAM["valanga"], True),
    ("6d", 44.5, 48.0, "armadio", cam((0.15, 1.62, 2.9), (0.13, 1.25, -4), 30), SB.CAM["arm_vicino"], True),
    ("7a", 48.0, 51.5, "cantiere", FIN, FIN, "fissa"),
    ("7b", 51.5, 53.0, "cantiere", FIN, FIN, "fissa"),
    ("7c", 53.0, 54.5, "cantiere", SB.CAM["can_impact"], SB.CAM["can_impact"], False),
    ("7d", 54.5, 57.5, "cantiere", FIN, FIN, "fissa"),
    ("7f", 57.5, 59.0, "cantiere", FIN, cam((-0.08, 1.93, -3.1), (-0.1, 1.27, 0.7), 24), True),
    ("7g", 59.0, 60.0, "cantiere", cam((-0.75, 1.85, 5.1), (0.1, 1.42, -2.5), 25), T.CAM["hook"], False),
]
TAZZE = [(17.5, 2), (18.0, 5), (18.5, 9), (19.0, 14)]


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def camera(s, t):
    _, a, b, _, c0, c1, _ = s
    u = ease((t - a) / (b - 1 / FPS - a))
    f = lambda k: [x + (y - x) * u for x, y in zip(c0[k], c1[k])]
    if s[0] == "6b":                                         # i sacchetti fanno tremare la camera
        i = round((t - a) * FPS)
        q = 0.05 * max(0.0, 1 - i / 42) * (1 if i > 3 else 0)
        j = i // 2
        return {"eye": [c0["eye"][0] + q * (1, -1, 0.6, -0.4)[j % 4], c0["eye"][1] + q * (-0.7, 0.8, 1, -1)[j % 4], c0["eye"][2]],
                "target": f("target"), "mm": c0["mm"]}
    return {"eye": f("eye"), "target": f("target"), "mm": c0["mm"] + (c1["mm"] - c0["mm"]) * u}


def nf(s):
    return round((s[2] - s[1]) * FPS)


def stato_armadio(t):
    if t < 41.5:
        u = (t - 40.0) / 1.5
        colpi = 1.0 if (t % 0.5) < 0.3 else 0.35             # trema a scatti, sul battito
        return {"apri": 0.0, "cade": 0.0, "trema": (0.35 + 0.95 * u) * colpi}
    return {"apri": min(1.0, (t - 41.5) / 0.22), "cade": min(1.0, max(0.0, (t - 41.55) / 1.25))}


def spec_of(s):
    n = nf(s)
    place = "cantiere" if s[3] == "cantiere" else "interni"
    w3 = {"place": place, "room": s[3], "loop_period": P, "camFrames": [camera(s, s[1] + i / FPS) for i in range(n)]}
    if s[3] == "bar":
        w3["tazze"] = [max(q for ta, q in TAZZE if ta <= s[1] + i / FPS + 1e-6) if s[1] < 22 else 2 for i in range(n)]
    if s[3] == "armadio":
        w3["armadio"] = [stato_armadio(s[1] + i / FPS) for i in range(n)]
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
    if s[1] >= 22:
        return scena23(s, i, fr, dep, t, c, idd, tk)
    # bar: a ogni "ora" il Nonno sprofonda un po' dietro il tavolino e gli scende la palpebra
    ore = sum(t >= a - 1e-6 for a, _ in TAZZE) - 1
    giu = 0.035 * ore
    return nonno(fr, (-0.05, 0.12 - giu, -1.55), c, dep, i, t, talk=tk, su=salto(t, TAZZE[ore][0], 2.5, 0.2) if t < 19.4 else 0,
                 lid=max(0.14 * ore, 1.0 if 21.45 < t else 0.0))


# ---------------------------------------------------------------- parti 2 e 3
def altro(fr, chi, p, c, dep, i, t, su=0.0, lid=None, **kw):
    f = i - i % 2
    k = NPC_M * proietta(c, p)[2]
    h = round((N.fluttua(f, chi) / 2.0 + su) * k) / k
    return T.npc(fr, chi, p, c, dep, hover=h, lid=N.palpebra(f, chi) if lid is None else lid, **kw), h * k


_BUSTE = []


def bustine():
    """Posti finali delle 37 bustine (schermo): lontane tra loro, mai sul viso del Nonno o sul cerchio."""
    if not _BUSTE:
        testo = BATTUTE[8][1]
        base = np.zeros((H, W, 3), np.uint8) + 7
        s = np.any(T.npc(base, "nonno", DIV, S_LARGA, None) != base, axis=-1)
        s = s | np.roll(s, 12, 0) | np.roll(s, -12, 0) | np.roll(s, 8, 1) | np.roll(s, -8, 1)
        vieta = CP.ingombro(("alto", "sinistra"), testo) | s
        x, y, _ = proietta(S_LARGA, (DIV[0], DIV[1] + 0.42, DIV[2] + 0.4))
        rng = np.random.default_rng(12)
        for _ in range(60000):
            if len(_BUSTE) == 37:
                break
            bx, by = rng.uniform(16, W - 16), rng.uniform(70, 590)
            sc = 0.75 + 1.0 * min(1.0, np.hypot(bx - x, by - y) / 330)
            x0, x1, y0, y1 = int(bx - 14 * sc), int(bx + 14 * sc), int(by - 12 * sc), int(by + 11 * sc)
            if x0 < 3 or x1 > W - 3 or vieta[max(0, y0):y1, x0:x1].any():
                continue
            if any(abs(bx - a) < 11.5 * (sc + q) and abs(by - b) < 9.2 * (sc + q) for a, b, q in _BUSTE):
                continue
            _BUSTE.append((bx, by, sc))
        assert len(_BUSTE) == 37, len(_BUSTE)
    return _BUSTE


def parte_busta(j):
    """Secondo in cui parte la bustina j: poche, poi a raffica, tutte fuori prima di 28,6."""
    return 26.3 + 2.0 * (j / 36) ** 0.7


def miscela(a, b, u):
    import dataclasses
    u = ease(u)
    g = lambda n: getattr(a, n) + (getattr(b, n) - getattr(a, n)) * u
    return dataclasses.replace(b if u > 0.4 else a, a1=g("a1"), a2=g("a2"), wrist=g("wrist"), f1=g("f1"), f2=g("f2"))


def alex_scena(fr, p, c, dep, i, expr="sicuro", vista="davanti", occhi=True, **kw):
    """Alex vivo: respiro, coda, orecchie e palpebre (mai sull'occhiolino)."""
    e = expr
    if occhi:
        lid = AA.palpebra(i)
        if lid > 0:
            base = T.A.EXPR_ALEX.get(expr) or B.EXPR[expr]
            e = dict(base, eyes="closed") if lid >= 1 else dict(base, lid=max(base.get("lid", 0.0), lid))
    return T.alex(fr, p, c, dep, expr=e, vista=vista, f=i, **kw)


def impact(fr, c, i, t):
    """IMPACT MODE: fondo verde, Alex coi suoi colori e outline avorio, "AI MIEI" e "TEMPI!" a tempo con la voce."""
    from tools.proof_who_is_alex import outline, parola_impact, verde
    j = i - round(53.0 * FPS)
    base = verde(fr)
    if t >= 53.1:
        parola_impact(base, [("AI MIEI", "crema")], 3, 130, ingrandisci=1.15 if t < 53.17 else 1.0)
    if t >= 53.5:
        parola_impact(base, [("TEMPI!", "rosso")], 4, 184, ingrandisci=1.12 if t < 53.57 else 1.0)
    sx, sy, px = proietta(c, (-0.25, 0, 0.6))
    kk = ALTEZZA_M * px / PX_K1 * (1.0 + 0.12 * max(0.0, 1 - j / 5))
    urto = (0, 3, -3, 2, -1, 0)
    d = urto[min(5, max(0, round((t - 53.5) * FPS)))] if t >= 53.5 else 0
    F = B.Fig(W, H, PAL)
    F.rgb[:] = base
    F.alpha[:] = False
    su = miscela(M.RIPOSO, M.Arm(-25, -50, "palmo", front=True), min(1.0, (j + 2) / 6))
    SB.CA.A.draw(F, int(sx) + d, int(sy) + 70, kk, "davanti", posa=AA.posa("davanti", i, kk), expr="ma che fai",
                 opzioni={"talk": max(1, bocca(t, "A", (0.12, 0.45))), "braccio sinistro": su, "braccio destro": su})
    al, m = LU.grade(F.rgb, F.alpha, "giorno"), np.asarray(F.alpha, bool)
    base[m] = al[m]
    return outline(base, m, None)


P_ALEX, P_NONNO = (-0.5, 0, 0.6), (0.62, 0.2, 0.7)


def scena23(s, i, fr, dep, t, c, idd, tk):
    if idd == "4a":                                          # il telefono sale, vibra, lui si ritrae
        fr = nonno(fr, DIV, c, dep, i, t, talk=tk, su=salto(t, 22.75, 5), lid=0.0 if t < 23.1 else max(0.5, ciglia(t, 24.05)))
        su = ease((t - 22.05) / 0.4)
        vib = (1, -1, 0)[(i // 2) % 3] if 22.45 < t < 22.95 or 23.95 < t < 24.3 else 0
        return SB.telefono(fr, 92 + vib, round(700 - 262 * su + (1 if (i // 15) % 2 else 0)), 1.8)
    if idd == "4b":
        fr = nonno(fr, DIV, c, dep, i, t, talk=0, su=salto(t, 26.25, 3), lid=max(0.45 if t < 26.2 else 0.0, ciglia(t, 27.4)))
        x, y, px = proietta(c, (DIV[0], DIV[1] + 0.42, DIV[2] + 0.4))
        s_tel = 0.8 * px / proietta(S_LARGA, (DIV[0], DIV[1] + 0.42, DIV[2] + 0.4))[2]
        ricca = []
        for j, (bx, by, sc) in enumerate(bustine()):
            u = (t - parte_busta(j)) / 0.42
            if u <= 0:
                continue
            v = 1 - (1 - min(1.0, u)) ** 3
            arco = 26 * np.sin(np.pi * v)
            galla = round(1.4 * np.sin(2 * np.pi * (t / 1.0 + j * 0.37))) if u > 1 else 0
            ricca.append((x + (bx - x) * v, y + (by - y) * v - arco + galla, 0.35 + (sc - 0.35) * v))
        for b in sorted(ricca, key=lambda q: q[2]):
            SB.bustina(fr, *b)
        vib = (1, -1)[(i // 2) % 2] if 26.3 < t < 28.4 else 0
        return SB.telefono(fr, round(x) + vib, round(y), s_tel)
    if idd in ("4c", "4d"):
        f = i - i % 2
        su = salto(t, 29.15, 3) + salto(t, 29.72, 6)
        zitto = idd == "4d"
        lid = max(0.0 if t < 31.9 else 0.3, ciglia(t, 31.0, 31.55)) if zitto else 0.0
        fr = nonno(fr, DIV, c, dep, i, t, talk=tk if not zitto else (1 if t < 31.95 else 0), su=su, lid=lid)
        x, y, px = proietta(c, (DIV[0] + 0.33, DIV[1] + 1.0, DIV[2]))
        k = NPC_M * px
        y -= round((N.fluttua(f, "nonno") / 2.0 + su) * k)
        if t > 32.0:                                          # beccato: il telecomando gli scivola giù
            y += 900 * (t - 32.0) ** 2
        return SB.telecomando(fr, round(x), round(y), 1.7)
    if idd in ("5a", "5c"):
        tu = bocca(t, "U", (0.10, 0.38, 0.75))
        fr = nonno(fr, (-0.5, 0.12, -1.55), c, dep, i, t, su=salto(t, 37.75, 2.5) if idd == "5c" else 0)
        giu = -2.0 * ease((t - 32.6) / 0.5) if idd == "5a" else 0
        return altro(fr, "uomo", (0.42, 0.12, -1.7), c, dep, i, t, talk=tu, su=giu + salto(t, 36.95, 3), lid=0.5 if idd == "5a" else None)[0]
    if idd in ("5b", "5d"):                                  # solenne: chiude gli occhi, poi la sentenza
        lento = ciglia(t, 34.6) if idd == "5b" else 0.0
        chiusi = 1.0 if 35.0 <= t < 35.35 else 0.0
        colpo = salto(t, 35.45, 4) if idd == "5b" else salto(t, 38.65, 4)
        return nonno(fr, (-0.5, 0.12, -1.55), c, dep, i, t, talk=tk, su=colpo, lid=max(lento, chiusi, 0.3 if t > 39.5 or 36.3 < t < 36.5 else 0))
    if idd == "6a":
        if t >= 40.2:
            y0 = -4 if t < 40.27 else 0
            for r_, y in (("ARMADIO:", 100), ("NON APRIRE", 126)):
                SB.AF.draw(fr, W // 2, y + y0, r_, "cream", 1, "center")
        return fr
    if idd in ("6b", "6d"):                                  # il Nonno spunta dal mucchio
        if t < 42.9:
            return fr
        e = min(1.0, (t - 42.9) / 0.2)
        p = (0.15, 0.32 - 1.0 * (1 - e) ** 2, -1.75)
        lid = 0.0 if idd == "6b" else max(0.0 if t < 46.9 else 0.4, ciglia(t, 45.6, 47.3))
        return nonno(fr, p, c, dep, i, t, talk=tk, su=salto(t, 43.05, 6) + salto(t, 43.9, 4), lid=lid)
    if idd == "7g":                                          # torna il primo fotogramma: il loop si chiude
        return nonno(fr, (0.05, 0, 0.62), c, dep, i, t, vista="dietro")
    if idd == "7c":
        return impact(fr, c, i, t)
    ta = bocca(t, "A", (0.12, 0.5))
    if idd in ("7a", "7b"):
        xb = 2.1 - 0.72 * (t - 50.0)                         # il bimbo passa dietro, piano, incollato al telefono
        if t > 50.0:
            p = (xb, 0.42, 1.35)
            fr, h = altro(fr, "bimbo", p, c, dep, i, t, lid=max(0.5, N.palpebra(i - i % 2, "bimbo")))
            x, y, _ = proietta(c, (p[0] + 0.34, p[1] + 0.62, p[2] - 0.3))
            q = SB.telefono(fr.copy(), round(x), round(y - h), 0.62)
            fr = T.dietro(q, fr, np.any(q != fr, axis=-1), dep, 5.0)
    if idd == "7a":
        g = miscela(M.NEAR_RIPOSO, M.Arm(-30, -48, "palmo", roll=45), (t - 48.3) / 0.3) if t < 50.0 else \
            miscela(M.Arm(-30, -48, "palmo", roll=45), M.NEAR_RIPOSO, (t - 50.0) / 0.35)
        if 48.6 < t < 50.0:                                  # la zampa batte il tempo mentre si vanta
            g.wrist += 14 * np.sin(2 * np.pi * (t - 48.6) * 2)
        return alex_scena(fr, P_ALEX, c, dep, i, "capisci" if t > 50.05 else "sicuro", "34", cappello=False, opz={"talk": ta, "braccio vicino": g})
    if idd == "7b":
        g = miscela(M.RIPOSO, M.Arm(8, -6, "indica"), (t - 51.5) / 0.2)
        if t > 51.75:
            g.a1 += 5 * np.sin(2 * np.pi * (t - 51.75) * 3)  # il dito che rimprovera
        return alex_scena(fr, P_ALEX, c, dep, i, "ma che fai", cappello=False, occhi=False, opz={"talk": max(ta, 1), "braccio sinistro": g})
    if idd == "7d":
        u = (t - 54.95) / 0.3                                # cade il cappello: tocca a 55,25, rimbalza e si assesta
        cade = 150 * (1 - u * u) if u < 1 else 5 * max(0.0, np.sin(np.pi * min(1.0, (u - 1) / 0.6)))
        storto = 16 * (1 - u) + 6 if u < 1 else -6 + 12 * max(0.0, 1 - (u - 1) / 0.8)
        if t > 55.7:                                         # il Nonno scivola accanto, come se fosse sempre stato lì
            v = ease((t - 55.7) / 0.6)
            fr = nonno(fr, (2.0 + (P_NONNO[0] - 2.0) * v, P_NONNO[1], P_NONNO[2]), c, dep, i, t, talk=tk, su=salto(t, 56.4, 3),
                       lid=None if t < 57.2 else 0.35)
        lid = max(ciglia(t, 55.7, 56.95), 0)
        e = "ma che fai" if t < 55.25 else dict(B.EXPR["sorpreso"], **({"eyes": "closed"} if lid >= 1 else {"lid": lid} if lid else {}))
        opz = {"braccio sinistro": miscela(M.Arm(8, -6, "indica"), M.RIPOSO, (t - 55.25) / 0.3)}
        if t < 54.95:
            return alex_scena(fr, P_ALEX, c, dep, i, "ma che fai", cappello=False, occhi=False, opz=opz)
        return T.alex(fr, P_ALEX, c, dep, expr=e if isinstance(e, dict) else e, f=i if t > 55.9 else 0, cade=max(0.0, cade), storto=storto, opz=opz)
    # 7f: ...Capisci? con l'occhiolino
    fr = nonno(fr, P_NONNO, c, dep, i, t, lid=0.35 if t < 57.7 else ciglia(t, 58.3))
    g = miscela(M.RIPOSO, M.Arm(62, -95, "aperta", wrist=-20), (t - 57.6) / 0.25)
    e = "capisci" if t < 58.05 else "occhiolino"
    return T.alex(fr, P_ALEX, c, dep, expr=e, f=i, opz={"talk": ta, "braccio destro": g})


def grafica(s, i, fr):
    t = i / FPS
    for v in VOCE:
        if s[1] <= v["a"] < s[2] and v["a"] - 0.1 <= t < v["b"] + 0.4:
            if v["chi"] == "A" and s[0][0] == "7":           # nel finale Alex si vede: sottotitolo
                if v["testo"]:
                    sottotitolo(fr, v["testo"])
            elif v["chi"] == "A":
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
        if s[6] == "fissa":                                  # camera ferma: basta una profondità
            dep = [profondita(next(iter(frames(dict(ws, depthPass=True), tempi[:1]))))] * len(run)
        else:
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
            emit(stab.push(raw, None, continui and s[0] != "6b"))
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
    if parte == 2:
        def bip(f0, f1, d):
            f = np.linspace(f0, f1, int(d * S.SR))
            return np.sin(2 * np.pi * np.cumsum(f) / S.SR) * np.linspace(1, 0, len(f)) ** 1.5
        for a in (22.45, 22.6, 23.95, 24.1):                 # il telefono vibra
            n = int(0.11 * S.SR)
            S.add(fx, np.sign(np.sin(2 * np.pi * 92 * np.arange(n) / S.SR)) * 0.35 * np.hanning(n), a - 22, 0.5, -0.3)
        for j in range(37):                                  # un pop per bustina, sempre più acuto
            S.add(fx, bip(480 + 22 * j, 900 + 34 * j, 0.06), parte_busta(j) - 22, 0.34, float(np.clip((bustine()[j][0] - 180) / 200, -0.8, 0.8)))
        S.add(fx, bip(900, 300, 0.32), 32.0 - 22, 0.35, 0.3)  # il telecomando scivola
        S.add(fx, _toc(S, 330), 32.36 - 22, 0.9, 0.3)
    if parte == 3:
        rng = np.random.default_rng(5)
        t = 40.0
        while t < 41.5:                                      # legno che balla, sempre più fitto
            S.add(fx, _toc(S, rng.uniform(190, 420)), t - 40, 0.35 + 0.4 * (t - 40), rng.uniform(-0.3, 0.3))
            t += rng.uniform(0.05, 0.13) * (1.35 - 0.5 * (t - 40))
        S.add(fx, S.sfx("boom"), 1.5, 0.6)
        for j in range(60):                                  # plastica che fruscia
            d = rng.uniform(0.04, 0.13)
            x = np.diff(S.noise(d, 900 + j), prepend=0)
            S.add(fx, x * np.hanning(len(x)), 1.55 + 1.35 * rng.beta(1.6, 2.2), rng.uniform(0.25, 0.6), rng.uniform(-0.7, 0.7))
        S.add(fx, S.sfx("pop"), 2.95, 0.7)
        S.add(fx, S.sfx("whoosh", 3), 12.75, 0.5); S.add(fx, S.sfx("boom"), 13.05, 0.8)
        S.add(fx, _toc(S, 330), 15.25, 1.1); S.add(fx, _toc(S, 480), 15.43, 0.45)      # il cappello
    return fx[:int(dur * S.SR)]


def mescola(parte):
    """VOCE > MUSICA > EFFETTI: musica circa 17 dB sotto mentre si parla. La musica ha 0,6 s di coda per unire le parti."""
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
            S.add(voce, x * (0.8 if v["n"] == 0 else {18: 1.12, 19: 1.25, 21: 0.95}.get(v["n"], 1.0)), v["a"] - a0, 1.0)              # l'hook è sottovoce
            spans.append((v["a"] - a0, v["b"] - a0))
    voce = voce[:int(dur * sr)]
    coda = 0.0 if parte == 3 else 0.6
    n = int(dur * sr)
    mus = getattr(SONG, f"parte{parte}")(dur, coda)
    fx = effetti(parte, dur)
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-12)
    att = np.abs(fx).max(1) > 1e-4
    suona = np.abs(mus).max(1) > 0.01
    mus = mus * 0.13 / rms(mus[suona]) * 10 ** (-7 / 20) * S.duck_env(dur + coda + 0.1, spans, 10 ** (-10 / 20), 0.12)[:, None][:len(mus)]
    fx = fx * 0.13 / rms(fx[att]) * 10 ** (-15 / 20) * S.duck_env(dur, spans, 10 ** (-7 / 20), 0.05)[:, None][:len(voce)]
    return voce + mus[:n] + fx, mus[n:]


def audio(parte):
    """Una parte (1-3) o tutto (0). -14 LUFS, picco <= -1,5 dBTP: solo guadagno e limitatore, i silenzi restano silenzi."""
    from engine.audio import synth as S
    if parte:
        mix, _ = mescola(parte)
    else:
        pezzi, resto = [], np.zeros((0, 2))
        for q in PARTI:
            m, coda = mescola(q)
            m[:len(resto)] += resto * np.linspace(1, 0, len(resto))[:, None]
            pezzi.append(m)
            resto = coda
        mix = np.concatenate(pezzi)
    dur = len(mix) / S.SR
    raw, out = os.path.join(TMP, f"raw{parte}.wav"), os.path.join(TMP, f"audio{parte}.wav")
    os.makedirs(TMP, exist_ok=True)
    S.write_wav(raw, mix / np.abs(mix).max() * 0.9)
    g = 0.0
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                        f"volume={g:.2f}dB,alimiter=limit=0.68:attack=2:release=60:level=0,afade=t=in:d=0.02,"
                        f"afade=t=out:st={dur - 0.02}:d=0.02", "-ar", "48000", "-ac", "2", out], check=True)
        e = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-i", out, "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        lufs = float([r for r in e.splitlines() if "I:" in r][-1].split()[1])
        if abs(lufs + 14) < 0.2:
            break
        g += -14 - lufs
    print(out, lufs, "LUFS")
    return out


def monta(parte):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    a, b = PARTI[parte] if parte else (0.0, 60.0)
    nome = f"parte{parte}" if parte else "prova_completa"
    out = os.path.join(T.OUT, nome + ".mp4")
    wr = VideoWriter(out, FPS, os.path.join(TMP, f"audio{parte}.wav"), b - a, size=(W, H), scale=3)
    keys = []
    for i in range(round(a * FPS), round(b * FPS)):
        img = np.asarray(Image.open(os.path.join(TMP, f"{i:04d}.png")).convert("RGB"))
        wr.write(img)
        if i % 15 == 0:
            keys.append((i / FPS, img))
    wr.close()
    contact_sheet(keys, os.path.join(T.OUT, nome + "_contatto.png"), cols=12, title=f"Il vecchio italiano - {nome}")
    print(out)


def main(a):
    if a[0] == "palette":
        return palette()
    parte = int(a[1])
    f0, f1 = (round(x * FPS) for x in (PARTI[parte] if parte else (0.0, 60.0)))
    if a[0] == "rendi":
        rendi([i for s in SHOTS if not a[2:] or s[0] in a[2:] for i in range(round(s[1] * FPS), round(s[2] * FPS)) if f0 <= i < f1], salva_png)
    elif a[0] == "prova":
        got = {}
        rendi(sorted(round(float(x) * FPS) for x in a[2:]), got.__setitem__)
        k = sorted(got)
        Image.fromarray(np.concatenate([got[i] for i in k], 1)).save(os.path.join(TMP, f"prova{parte}.png"))
    else:
        {"audio": audio, "monta": monta}[a[0]](parte)


if __name__ == "__main__":
    main(sys.argv[1:])
