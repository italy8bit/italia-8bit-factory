"""PROVA "La freccia": abitacolo 3D (world/places/auto.js) con Alex alla guida e Spicchio accanto (17/12/2026).

    python3 -m tools.prova_freccia abitacolo   -> output/la_freccia/01_abitacolo.png (foglio con più inquadrature)
    python3 -m tools.prova_freccia rotonda     -> output/la_freccia/03_rotonda.png (foglio: rotonda, gialla, auto di Alex)
    python3 -m tools.prova_freccia suv         -> output/la_freccia/04_suv.png (foglio: il SUV nero esagerato)
    python3 -m tools.prova_freccia leva        -> output/la_freccia/02_leva.mp4 (+ 02_leva.png): primo piano della
                                                  zampa che sposta la leva, poi la spia verde che lampeggia col clic

Pipeline V3 come Columbus: mondo 3D -> cielo + grade + palette fissa -> Spicchio (dietro Alex) -> Alex 2.5D con la
regola della profondità (cruscotto, volante e porte passano davanti, mai sul muso) -> foglio 3x.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from PIL import Image

from characters import alex as AL
from characters import alex_anim as AA
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import npc_base as NB
from characters import spicchio as SP
from characters.base import lupo_base_v2 as B
from engine.world_video import finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools.proof_columbus import profondita, zcam
from tools.storyboard_who_is_alex import ALTEZZA_M, PX_K1, proietta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "la_freccia")
W, H, FPS = 360, 640, 30
PAL = B.palette("notte", eyes="verde")

ALEX = (-0.5, 0.22, 0.12)          # = world/places/auto.js ALEX
SPICCHIO = (0.52, 0.62, 0.18)      # = world/places/auto.js SPICCHIO
TIENE = M.Arm(25, 120, "pugno")                 # zampe in alto sul volante, gomiti in fuori (reference 04)

SENZA_CODA = {n for n, _, _ in AL.STRATI["davanti"] if n != "coda"}   # seduto: la coda sta dietro, sullo schienale
BRACCIA = {"braccio sinistro", "braccio destro"}
VOLANTE = (ALEX[0] + 0.03, 0.85, -0.27)   # = WH in world/places/auto.js

# inquadrature del foglio: (titolo, camera, opzioni)
INQ = [
    ("1 due in macchina", {"eye": [0.0, 1.6, -3.1], "target": [0.0, 1.25, 0.4], "mm": 22}, {}),
    ("2 Alex mezzobusto", {"eye": [-0.42, 1.5, -2.05], "target": [-0.5, 1.3, 0.3], "mm": 27}, {}),
    ("3 Spicchio", {"eye": [0.28, 1.45, -2.2], "target": [0.5, 1.28, 0.3], "mm": 27}, {"spi_expr": "furba"}),
]


def spec_of(cam, freccia=None):
    w3 = {"place": "auto", "loop_period": 8.0, "cam": cam, "freccia": freccia}
    return {"name": "la_freccia_prova", "style": "v3", "lang": "it", "bpm": 120, "hud": False, "audio": False,
            "sky": "giorno", "world3d": w3, "scenes": [{"name": "s", "duration": 1.0, "subtitle": [], "events": []}]}


def _davanti(out, prima, m, depth, z, margine=0.1):
    """Regola della profondità (Bibbia 2.12) con margine stretto: in macchina il volante sta a 30-40 cm da Alex."""
    cov = m & (depth < z - margine)
    out[cov] = prima[cov]
    return out


def personaggi(fr, cam, depth, i=0, alex_expr="sicuro", spi_expr="neutro", luce="giorno"):
    # Spicchio prima (sta dietro Alex nell'ordine di disegno), in piedi sul sedile
    sx, sy, pxm = proietta(cam, SPICCHIO)
    k = SP.METRI * pxm / SP.H_TOT
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    bob = 1 if (i // 15) % 2 else 0
    SP.draw(F, int(round(sx)), int(round(sy)) - bob, k, expr=spi_expr, pose="riposo", vista="34specchio", ombra=False)
    m = np.any(F.rgb != fr, axis=-1)
    fr = _davanti(F.rgb.copy(), fr, m, depth, zcam(cam, (SPICCHIO[0], 1.2, SPICCHIO[2])))
    # Alex: piedi nel vano, il cruscotto copre le gambe; zampe sul volante
    sx, sy, pxm = proietta(cam, ALEX)
    k = ALTEZZA_M * pxm / PX_K1
    prima = fr.copy()
    F = B.Fig(W, H, PAL)
    F.rgb[:] = fr
    F.alpha[:] = False
    op = {"braccio sinistro": TIENE, "braccio destro": TIENE}
    posa = AA.posa("davanti", i, k)
    AL.draw(F, int(round(sx)), int(round(sy)), k, "davanti", posa=posa, expr=alex_expr, opzioni=op, solo=SENZA_CODA)
    # le zampe stanno SOPRA il volante (Giulio, 18/12): sui pixel delle braccia conta solo ciò che è più vicino del
    # volante (la copertura del cruscotto), non il volante stesso, che invece resta davanti al corpo
    FB = B.Fig(W, H, PAL)
    FB.alpha[:] = False
    AL.draw(FB, int(round(sx)), int(round(sy)), k, "davanti", posa=posa, expr=alex_expr, opzioni=op, solo=BRACCIA)
    out = LU.grade(F.rgb, F.alpha, luce)
    soglia = np.where(FB.alpha, zcam(cam, VOLANTE) - 0.15, zcam(cam, (ALEX[0], 1.3, ALEX[2])) - 0.1)
    cov = F.alpha & (depth < soglia)
    out[cov] = prima[cov]
    return out


def fotogramma(cam, opt, t=0.25):
    from engine.web3d import frames
    spec = spec_of(cam, opt.get("freccia"))
    ws, bd = world_spec(spec), sky_backdrop(spec)
    raw = next(iter(frames(ws, [(t, t)])))
    probe = dict(spec, _palette_probe=True)
    pal = median56(style_glow(put_sky(raw, bd, t), probe, noglow_mask(raw, spec)))
    spec["_palette_v3"] = pal
    # profondità dei soli oggetti "davanti": sedili e schienali non coprono mai i personaggi (niente glitch)
    depth = profondita(next(iter(frames(dict(ws, depthPass=True, soloDavanti=True), [(t, t)]))))
    fin = finish_frame(raw, spec, bd, t)
    return personaggi(fin, cam, depth, i=opt.get("i", 0), alex_expr=opt.get("alex_expr", "sicuro"),
                      spi_expr=opt.get("spi_expr", "neutro"))


# ---------------------------------------------------------------- 1b: primo piano della zampa sulla leva
CAM_LEVA = {"eye": [-0.78, 1.18, -0.76], "target": [-0.79, 0.9, -0.2], "mm": 16}    # tra quadro e volante
CAM_SPIA = {"eye": [-0.5, 1.36, 0.0], "target": [-0.5, 0.9, -0.785], "mm": 38}     # occhi di Alex sul quadro
LEVA0, LEVA_L = (ALEX[0] + 0.03 - 0.05, 0.85 + 0.05, -0.27 - 0.09), 0.29 * 1.3         # perno e lunghezza (auto.js)
DUR_LEVA, TAGLIO = 4.0, 2.0                       # 0-2 s zampa e leva, 2-4 s spia che lampeggia


def _ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _corsa(t):
    """0 = leva ferma, 1 = tutta giù (freccia a sinistra): la zampa la spinge fra 1,25 e 1,5 s."""
    return _ease((t - 1.25) / 0.25)


def _punta(c):
    a = 0.22 * c
    return (LEVA0[0] - LEVA_L * math.cos(a), LEVA0[1] - LEVA_L * math.sin(a), LEVA0[2])


def _braccio(x, g, k, s, bersaglio, mano):
    """Braccio (a1, a2) col polso più vicino al bersaglio sullo schermo (ricerca a griglia)."""
    best = None
    for a1 in range(-60, 101, 3):
        for a2 in range(0, 151, 3):
            arm = M.Arm(a1, a2, mano)
            _, _, w, _ = M.chain(x, g, k, s, arm)
            d = (w[0] - bersaglio[0]) ** 2 + (w[1] - bersaglio[1]) ** 2
            if best is None or d < best[0]:
                best = (d, arm)
    return best[1]


def _alex_leva(fr, depth, i, t):
    """Alex dietro al volante (busto, senza il braccio destro) + la zampa destra GRANDE, disegnata alla profondità della
    leva: sul volante -> 5 cm più in là -> preme la punta della leva verso il basso."""
    cam = CAM_LEVA
    sx, sy, pxm = proietta(cam, ALEX)
    k = ALTEZZA_M * pxm / PX_K1
    x, g = int(round(sx)), int(round(sy))
    altro = _braccio(x, g, k, -1, proietta(cam, (ALEX[0] + 0.1, 1.0, -0.24))[:2], "pugno")
    posa = AA.posa("davanti", i, k)
    prima = fr.copy()
    F = B.Fig(W, H, PAL)
    F.rgb[:] = fr
    F.alpha[:] = False
    AL.draw(F, x, g, k, "davanti", posa=posa, expr="sicuro", opzioni={"braccio sinistro": altro},
            solo=SENZA_CODA - {"braccio destro"})
    FB = B.Fig(W, H, PAL)
    FB.alpha[:] = False
    AL.draw(FB, x, g, k, "davanti", posa=posa, expr="sicuro", opzioni={"braccio sinistro": altro},
            solo={"braccio sinistro"})
    out = LU.grade(F.rgb, F.alpha, "giorno")
    soglia = np.where(FB.alpha, zcam(cam, VOLANTE) - 0.15, zcam(cam, (ALEX[0], 1.3, ALEX[2])) - 0.1)
    cov = F.alpha & (depth < soglia)
    out[cov] = prima[cov]
    # zampa destra grande (scala della leva), avambraccio che entra dall'alto a destra
    rim_p = (ALEX[0] - 0.16, 0.97, -0.23)
    k2 = ALTEZZA_M * proietta(cam, rim_p)[2] / PX_K1
    rim = proietta(cam, rim_p)[:2]
    pt = proietta(cam, _punta(_corsa(t)))[:2]
    u = _ease((t - 0.7) / 0.5)
    mano = "pugno" if u < 0.5 else "dorso"
    st = (x + B.SH[0] * k, g + B.SH[1] * k)         # spalla destra di Alex: il braccio viene verso la camera
    # da dove a dove va la PUNTA della zampa: dal cerchio del volante alla punta della leva (le dita la premono)
    px = rim[0] + (pt[0] - rim[0]) * u
    py = rim[1] + (pt[1] - 2 * k2 - rim[1]) * u - 14 * k2 * math.sin(math.pi * u)
    fa = math.degrees(math.atan2(py - st[1], px - st[0]))
    ang = fa + (95 - fa) * u                        # la zampa si piega giù sulla leva (polso)
    a = math.radians(ang)
    lung = 9 * k2 if mano == "pugno" else 19 * k2
    wx, wy = px - lung * math.cos(a), py - lung * math.sin(a)
    G = B.Fig(W, H, PAL)
    G.alpha[:] = False
    am = B.tube(G, [st, (wx, wy)], [8.2 * k, 5.4 * k2])[0]
    M.paint_hand(G, (wx, wy), ang, k2, 1, mano, extra_body=am)
    zg = LU.grade(G.rgb, G.alpha, "giorno")
    out[G.alpha] = zg[G.alpha]
    return out


def _clic(sr=48000):
    """Il clic della freccia: un colpetto secco (rumore + tono che si spegne in 30 ms)."""
    n = int(0.035 * sr)
    tt = np.arange(n) / sr
    rng = np.random.default_rng(7)
    env = np.exp(-tt / 0.006)
    return (0.5 * rng.standard_normal(n) * np.exp(-tt / 0.002) + np.sin(2 * np.pi * 1900 * tt) * env
            + 0.4 * np.sin(2 * np.pi * 620 * tt) * np.exp(-tt / 0.012)) * 0.5


def leva():
    import subprocess
    import tempfile
    import wave
    from engine.web3d import frames
    n = int(DUR_LEVA * FPS)
    ts = [i / FPS for i in range(n)]
    tau = [t + 0.5 for t in ts]                     # acceso quando floor(2*tau) è pari: lampi a 1,5 - 2,5 - 3,5 s
    corse = [_corsa(t) for t in ts]
    lati = [("sx" if t >= 1.5 - 1e-6 else None) for t in ts]
    specs = []
    for cam in (CAM_LEVA, CAM_SPIA):
        sp = spec_of(cam)
        sp["world3d"].update({"levaFrames": corse, "frecciaFrames": lati})
        specs.append(sp)
    ws = [world_spec(sp) for sp in specs]
    bd = sky_backdrop(specs[0])
    # palette fissa per tutta la clip: dalle due inquadrature (spia accesa)
    campioni = [next(iter(frames(ws[0], [(1.6, 2.1)]))), next(iter(frames(ws[1], [(2.6, 3.1)])))]
    tile = np.concatenate([put_sky(r, bd, 0) for r in campioni], axis=0)
    pal = median56(style_glow(tile, dict(specs[0], _palette_probe=True), np.concatenate(
        [noglow_mask(r, specs[0]) for r in campioni], axis=0)))
    for sp in specs:
        sp["_palette_v3"] = pal
    depth = profondita(next(iter(frames(dict(ws[0], depthPass=True, soloDavanti=True), [(0.0, 0.5)]))))
    t1 = [(t, u) for t, u in zip(ts, tau) if t < TAGLIO]
    t2 = [(t, u) for t, u in zip(ts, tau) if t >= TAGLIO]
    out = []
    for i, ((t, u), raw) in enumerate(zip(t1, frames(ws[0], t1))):
        out.append(_alex_leva(finish_frame(raw, specs[0], bd, t), depth, i, t))
    for (t, u), raw in zip(t2, frames(ws[1], t2)):
        out.append(finish_frame(raw, specs[1], bd, t))
    os.makedirs(OUT, exist_ok=True)
    # foglio: un fotogramma ogni 0,5 s
    sh = np.concatenate([np.pad(out[j], ((0, 0), (0, 4), (0, 0)), constant_values=20) for j in range(0, n, 15)], axis=1)
    Image.fromarray(sh).save(os.path.join(OUT, "02_leva.png"))
    # audio: un clic a ogni accensione (un clic per battito, 120 BPM)
    sr = 48000
    a = np.zeros(int(DUR_LEVA * sr))
    c = _clic(sr)
    for b in (1.5, 2.5, 3.5):
        j = int(b * sr)
        a[j:j + len(c)] += c
    a = np.clip(a / np.abs(a).max() * 0.6, -1, 1)
    tmp = tempfile.mkdtemp()
    with wave.open(os.path.join(tmp, "a.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a * 32767).astype(np.int16).tobytes())
    for j, f in enumerate(out):
        Image.fromarray(f).resize((1080, 1920), Image.NEAREST).save(os.path.join(tmp, f"{j:04d}.png"))
    path = os.path.join(OUT, "02_leva.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "%04d.png"),
                    "-i", os.path.join(tmp, "a.wav"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", path], check=True)
    print(path)


# ---------------------------------------------------------------- 1c: la rotonda con l'utilitaria gialla
INQ_ROT = [
    ("drone dall'alto", {"eye": [3, 24, 36], "target": [0, 0, 3], "mm": 22}, {"giallaS": 40}),
    ("dietro l'auto di Alex", {"eye": [2.6, 2.6, 28.5], "target": [1.5, 0.8, 6], "mm": 30}, {"giallaS": 37}),
    ("la gialla in rotonda", {"eye": [-6, 1.6, 18], "target": [6, 0.7, 2], "mm": 32}, {"giallaS": 44}),
    ("zenit", {"eye": [0, 60, 16], "target": [0, 0, 5.5], "mm": 22}, {"giallaS": 48}),
]


INQ_SUV = [
    ("dal basso, di 3/4", {"eye": [5.2, 0.45, 26.5], "target": [2.2, 1.5, 33.0], "mm": 22}, {"suvS": 12}),
    ("di lato mentre gira", {"eye": [19, 1.3, 2.0], "target": [8.1, 1.0, 2.0], "mm": 28}, {"suvS": 46}),
    ("da dietro, frecce spente", {"eye": [1.5, 1.5, 22], "target": [4, 1.0, 9], "mm": 30}, {"suvS": 38}),
    ("cerchio e griglia", {"eye": [5.6, 0.85, 29.2], "target": [2.6, 0.8, 32.3], "mm": 30}, {"suvS": 12}),
]


def _foglio_rotonda(inq, nome, extra):
    from engine.web3d import frames
    tiles = []
    for _, cam, opt in inq:
        w3 = {"place": "rotonda", "loop_period": 8.0, "cam": cam, "verdeFreccia": "dx"}
        w3.update(extra)
        w3.update(opt)
        spec = {"name": "la_freccia_rotonda", "style": "v3", "lang": "it", "bpm": 120, "hud": False, "audio": False,
                "sky": "giorno", "world3d": w3, "scenes": [{"name": "s", "duration": 1.0, "subtitle": [], "events": []}]}
        ws, bd = world_spec(spec), sky_backdrop(spec)
        raw = next(iter(frames(ws, [(0.25, 0.25)])))
        spec["_palette_v3"] = median56(style_glow(put_sky(raw, bd, 0.25), dict(spec, _palette_probe=True),
                                                  noglow_mask(raw, spec)))
        tiles.append(finish_frame(raw, spec, bd, 0.25))
    sh = np.concatenate([np.pad(x, ((0, 0), (0, 4), (0, 0)), constant_values=20) for x in tiles], axis=1)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, nome)
    Image.fromarray(sh).resize((sh.shape[1] * 2, sh.shape[0] * 2), Image.NEAREST).save(path)
    print(path)


def rotonda():
    _foglio_rotonda(INQ_ROT, "03_rotonda.png", {})


def suv():
    _foglio_rotonda(INQ_SUV, "04_suv.png", {"suv": True, "gialla": False, "verdeZ": 60})


def abitacolo():
    tiles = [fotogramma(cam, opt) for _, cam, opt in INQ]
    sh = np.concatenate([np.pad(x, ((0, 0), (0, 4), (0, 0)), constant_values=20) for x in tiles], axis=1)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "01_abitacolo.png")
    Image.fromarray(sh).resize((sh.shape[1] * 2, sh.shape[0] * 2), Image.NEAREST).save(path)
    print(path)


if __name__ == "__main__":
    {"abitacolo": abitacolo, "leva": leva, "rotonda": rotonda, "suv": suv}[sys.argv[1] if len(sys.argv) > 1 else "abitacolo"]()
