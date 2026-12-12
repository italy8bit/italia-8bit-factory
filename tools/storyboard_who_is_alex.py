"""STORYBOARD di "Who is Alex Donghi?" (30 s, verticale, inglese, con Alex). IN REVISIONE.

Dieci riquadri veri alla griglia nativa 360x640 (stile V3): mondo 3D (spiaggia nuova in PROVA, vicolo e piazzetta
approvati), Alex 2.5D (piedi in metri, prospettiva dalla stessa camera, luce del giorno, colori approvati), NPC,
accessori in PROVA (occhiali, calice di spritz), tavolo del bar in PROVA, sottotitoli e firma (hud_v2), etichette
ARCADE, freccia "follow". Tempi e inquadrature: prompt della chat del 12/12 + reference di Giulio
(`reference/who_is_alex/storyboard_ref.jpg`). Profondità: il tavolo e le sedie passano davanti (maschera 3D).

Uso: python3 -m tools.storyboard_who_is_alex -> output/who_is_alex/storyboard.png (+ riquadri 1080x1920)
"""
from __future__ import annotations

import math
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

from characters import alex as A
from characters import alex_accessori as AC
from characters import alex_anim as AA
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import lupo_walk as Lw
from characters import npc as N
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.gfx import font
from engine.gfx import hud_v2 as HV
from engine.web3d import frames
from engine.world_video import KEY, anim_time, finish_frame, sky_backdrop, world_spec

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "who_is_alex")
W, H = 360, 640
PAL = B.palette("notte", eyes="verde")
ALTEZZA_M = 2.0                 # Alex con le orecchie
PX_K1 = 160                     # pixel di Alex (orecchie comprese) a k = 1
NPC_M = 1.45 / 68.5             # metri per unità di disegno NPC
TAV = (7.5, 3.0)                # tavolo del bar nella piazzetta (x, z)

# ---------------------------------------------------------------- camere (eye, target, mm)
BEACH_WIDE = {"eye": [0.0, 26.0, 9.0], "target": [0.0, 0.0, -1.5], "mm": 30}
BEACH_CLOSE = {"eye": [0.0, 4.6, 0.9], "target": [0.0, 0.0, -0.15], "mm": 30}
VICOLO = {"eye": [-0.3, 1.6, 6.0], "target": [-0.3, 1.45, 0.0], "mm": 25.73}      # = world/places/vicolo.js CAM
BAR_WIDE = {"eye": [7.5, 1.75, 8.4], "target": [7.5, 1.15, 2.4], "mm": 28}
BAR_ZOOM = {"eye": [7.5, 1.55, 5.3], "target": [7.5, 1.3, 2.3], "mm": 30}
BAR_FRONT = {"eye": [7.5, 1.5, 4.6], "target": [7.5, 1.4, 2.3], "mm": 30}
BAR_SIDE = {"eye": [5.8, 1.5, 4.4], "target": [7.45, 1.4, 2.35], "mm": 30}


def lerp_cam(a, b, u):
    return {"eye": [x + (y - x) * u for x, y in zip(a["eye"], b["eye"])],
            "target": [x + (y - x) * u for x, y in zip(a["target"], b["target"])], "mm": a["mm"] + (b["mm"] - a["mm"]) * u}


def proietta(cam, p):
    """Punto del mondo (m) -> (x, y) sullo schermo 360x640 e pixel per metro (come aim() di three.js)."""
    e = np.array(cam["eye"], float)
    fw = np.array(cam["target"], float) - e
    fw /= np.linalg.norm(fw)
    rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt)
    up = np.cross(rt, fw)
    foc = (H / 2) / (12 / cam["mm"])
    d = np.asarray(p, float) - e
    zc = d @ fw
    return W / 2 + foc * (d @ rt) / zc, H / 2 - foc * (d @ up) / zc, foc / zc


# ---------------------------------------------------------------- mondo 3D
def spec_of(place, extra=None):
    w3 = {"place": place, "loop_period": 6}
    w3.update(extra or {})
    return {"name": f"wia_{place}", "style": "v3", "lang": "en", "bpm": 120, "hud": False, "audio": False,
            "sky": "giorno", "world3d": w3, "scenes": [{"name": "s", "duration": 30.0, "subtitle": [], "events": []}]}


def sfondi(place, shots, extra=None, davanti=None):
    """Un fotogramma finito per inquadratura (t = indice dell'inquadratura) e, se chiesto, le maschere degli oggetti
    'davanti' (tag -> maschera 360x640)."""
    spec = spec_of(place, dict(extra or {}, camShots=[s for s, _ in shots]))
    ws = world_spec(spec)
    bd = sky_backdrop(spec)
    times = [(float(i), anim_time(spec, ts)) for i, (_, ts) in enumerate(shots)]
    out = [finish_frame(raw, spec, bd, ts) for raw, (_, ts) in zip(frames(ws, times), shots)]
    masks = {}
    for tag in davanti or ():
        ws2 = dict(ws, soloDavanti=tag)
        ms = []
        for raw in frames(ws2, times):
            m = ~(raw == KEY).all(-1)
            ms.append(np.asarray(Image.fromarray(m.astype(np.uint8) * 255).resize((W, H), Image.NEAREST)) > 127)
        masks[tag] = ms
    return out, masks


# ---------------------------------------------------------------- personaggi
def alex(fr, piedi, cam, vista="davanti", expr="capisci", occhiali="su", posa=None, opz=None, specchio=False,
         calice=None, ombra=True, f=0, abbassa=0.0, taglio=None):
    """Alex con i piedi in `piedi` (m). abbassa = metri di cui scende (seduto: le gambe finiscono sotto il tavolo)."""
    sx, sy, pxm = proietta(cam, piedi)
    k = ALTEZZA_M * pxm / PX_K1
    x, g = int(round(sx)), int(round(sy + abbassa * pxm))
    if ombra:
        yy, xx = np.ogrid[:H, :W]
        m = ((xx - x) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
        fr[m] = (fr[m].astype(np.float32) * 0.62).astype(np.uint8)
    F = B.Fig(W, H, PAL)
    F.rgb[:] = fr
    c = AC.draw(F, x, g, k, vista, occhiali, posa=posa if posa is not None else AA.posa(vista, f, k), expr=expr,
                opzioni=opz or {}, specchio=specchio)
    if calice:
        calice.calice(F)
    out = LU.grade(F.rgb, F.alpha, "giorno")
    if taglio is not None:                     # seduto: sotto la tovaglia le gambe non si vedono
        yt = int(round(proietta(cam, taglio)[1]))
        out[yt:] = fr[yt:]
    return out, (x, g, k, c)


def npc(fr, nome, piedi, cam, f=0, talk=0):
    sx, sy, pxm = proietta(cam, piedi)
    k = NPC_M * pxm
    x, g = int(round(sx)), int(round(sy))
    from characters import npc_base as NB
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    N.draw(F, nome, x, g, k, "davanti", N.palpebra(f, nome), talk, round(N.fluttua(f, nome) * k / 2.0) / k)
    return F.rgb.copy()


def walk_opz(ph, k):
    """Camminata di profilo (come tools/npc_prova_vicolo.py): posa e braccia a fase ph."""
    import dataclasses
    amp = 1.0
    hh = math.sqrt(25.0 ** 2 - (Lw.A * amp) ** 2)
    yo = int(round(25 * k - hh * k)) - int(round(amp * (1 - math.cos(4 * math.pi * ph))))
    swing = 28 * amp * math.sin(2 * math.pi * ph)
    posa = dict(AA.posa("profilo", 0, k, clips=("coda", "orecchie")))
    for n in ("busto", "coda"):
        a = posa.get(n, (0, 0, 0))
        posa[n] = (a[0], a[1] + yo / k, a[2])
    posa["testa"] = (0, 0, round(3 * amp * math.cos(4 * math.pi * (ph - 0.06)), 1))
    op = {"passo": (ph, amp, yo),
          "braccio vicino": dataclasses.replace(M.SIDE_RIPOSO, a1=M.SIDE_RIPOSO.a1 + swing),
          "braccio lontano": dataclasses.replace(M.FAR_SIDE_RIPOSO, a1=M.FAR_SIDE_RIPOSO.a1 - swing)}
    return posa, op


# ---------------------------------------------------------------- grafica (livello separato)
def sottotitolo(img, s):
    """Sottotitolo centrato a y 86% (550), su una o due righe; '∗' = asterisco vero (f∗∗∗)."""
    if not s:
        return
    parole, righe = s.split(), [""]
    for p in parole:
        prova = (righe[-1] + " " + p).strip()
        if HV.measure(prova) > 300 and righe[-1]:
            righe.append(p)
        else:
            righe[-1] = prova
    y0 = int(H * 0.86) - 11 * (len(righe) - 1)
    wmax = max(HV.measure(r) for r in righe)
    HV.box(img, (W - wmax) // 2 - 8, y0 - 4, (W + wmax) // 2 + 8, y0 + 13 + 11 * (len(righe) - 1))
    for i, r in enumerate(righe):
        HV.text(img, r, (W - HV.measure(r)) // 2, y0 + 11 * i)


def firma(img):
    HV.text(img, "@8bititaly", 12, H - 18)


def freccia(img, x, y, n=1.0):
    """Freccia a pixel verso il tasto follow (rosso foulard, contorno scuro), punta verso destra-basso."""
    yy, xx = np.mgrid[0:H, 0:W]
    u, v = (xx - x + (yy - y)) / math.sqrt(2), (yy - y - (xx - x)) / math.sqrt(2)   # u lungo la freccia
    asta = (u > -34 * n) & (u < 0) & (np.abs(v) < 4 * n)
    punta = (u >= -2) & (u < 16 * n) & (np.abs(v) < (16 * n - u) * 0.9)
    m = asta | punta
    bordo = np.zeros_like(m)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            bordo |= np.roll(np.roll(m, dy, 0), dx, 1)
    img[bordo & ~m] = (22, 10, 8)
    img[m] = (232, 67, 44)
    img[m & (v < -1.5 * n)] = (255, 117, 80)


# ---------------------------------------------------------------- i riquadri
def scene():
    pr_full = AC.Presa(1.0)
    beach_shots = [(BEACH_WIDE, 0.0), (BEACH_CLOSE, 3.5), (BEACH_CLOSE, 25.0), (BEACH_CLOSE, 27.5),
                   (lerp_cam(BEACH_CLOSE, BEACH_WIDE, 0.55), 29.0)]
    vic_cam = dict(VICOLO, eye=[VICOLO["eye"][0] + 0.6 * 2.0, *VICOLO["eye"][1:]],
                   target=[VICOLO["target"][0] + 0.6 * 2.0, *VICOLO["target"][1:]])
    bar_shots = [(BAR_WIDE, 11.0), (BAR_ZOOM, 15.5), (BAR_FRONT, 18.5), (BAR_SIDE, 22.5)]
    with ThreadPoolExecutor(3) as ex:
        jb = ex.submit(sfondi, "spiaggia", beach_shots)
        jv = ex.submit(sfondi, "vicolo", [(vic_cam, 7.0)], {"cam": {"eye": vic_cam["eye"], "target": vic_cam["target"], "fov": 50}})
        jp = ex.submit(sfondi, "piazzetta", bar_shots, {"tavolo": {"x": TAV[0], "z": TAV[1]}}, ("tavolo", "sedie"))
        (bb, _), (bv, _), (bp, mp) = jb.result(), jv.result(), jp.result()

    # Alex disteso visto dall'alto: è la vista "davanti" sdraiata sul telo (testa verso il mare); zampa sinistra
    # dietro la testa, la destra tiene il calice sul petto
    def disteso(fr, cam, expr, occ, talk=0, pieno=1.0):
        pr = AC.Presa(pieno)
        op = {"braccio sinistro": M.FIANCO,
              "braccio destro": M.Arm(78, 95, "presa", f2=0.8, prop=pr), "talk": talk}
        return alex(fr, (0.0, 0.03, 0.95), cam, "davanti", expr, occ, opz=op, calice=pr, ombra=False)

    S = []
    # 1. 0,0 s: vista aerea
    fr = bb[0].copy()
    for nome, p in (("bimbo", (-4.6, 0, -7.0)), ("donna", (3.9, 0, -7.6)), ("bimba", (1.2, 0, -8.2)),
                    ("nonna", (-6.0, 0, -4.6)), ("uomo", (5.3, 0, -1.4)), ("nonno", (-2.6, 0, 3.2)),
                    ("bimba", (-6.4, 0, 1.2)), ("donna", (2.8, 0, 6.0)), ("uomo", (-4.4, 0, 8.2)), ("bimbo", (6.2, 0, 9.6))):
        fr = npc(fr, nome, p, BEACH_WIDE)
    fr, _ = disteso(fr, BEACH_WIDE, "sicuro", "su")
    firma(fr)
    S.append(dict(img=fr, n=1, t="0,0", f="HOOK", cam="Dall'alto, ferma; 0,5-2,0 zoom veloce (whoosh)",
                  voce="(mare, voci da spiaggia)", nota="Primo fotogramma = ultimo (loop). Occhiali su, spritz."))
    # 2. 3,5 s: primo piano dall'alto, occhiali abbassati
    fr, _ = disteso(bb[1].copy(), BEACH_CLOSE, "capisci", "giu", talk=1)
    sottotitolo(fr, "So... who the f∗∗∗ am I?"); firma(fr)
    S.append(dict(img=fr, n=2, t="2,0-5,0", f="HOOK", cam="Primo piano dall'alto (fine dello zoom)",
                  voce="So... who the fuck am I? (3,0-5,0)", nota="2,5: abbassa gli occhiali, ci guarda da sopra."))
    # 3. 7,0 s: vicolo, carrellata laterale
    fr = bv[0].copy()
    for nome, xm, zm in (("nonna", 0.2, -1.3), ("uomo", 2.5, -1.2), ("bimba", 3.4, -0.8)):
        fr = npc(fr, nome, (xm, 0, zm), vic_cam, f=7)
    posa, op = walk_opz(0.3, 1.4)
    op["talk"] = 1
    fr, _ = alex(fr, (1.15, 0, 0), vic_cam, "profilo", "sorriso vero", "giu", posa=posa, opz=op)
    sottotitolo(fr, "My name is Alex Donghi and... mamma mia..."); firma(fr)
    S.append(dict(img=fr, n=3, t="5,0-10,5", f="IDENTITA'", cam="Carrellata laterale che lo segue (vicolo, giorno)",
                  voce="My name is Alex Donghi and... mamma mia... yes... I'm from Italy.",
                  nota="Cammina a tempo; guarda in camera; petto in fuori su 'Italy'. NPC dietro."))
    # 4-7: piazzetta, tavolo del bar
    sedute = [("donna", (TAV[0] - 1.25, -0.2, TAV[1] - 0.55)), ("nonno", (TAV[0] + 1.25, -0.2, TAV[1] - 0.55)),
              ("uomo", (TAV[0] + 0.62, -0.2, TAV[1] - 1.15))]
    def bar(i, cam, vista, expr, opz, sub, specchio=False):
        fr = bp[i].copy()
        for nome, p in sorted(sedute, key=lambda q: -np.linalg.norm(np.array(cam["eye"]) - q[1])):
            fr = npc(fr, nome, p, cam, f=i * 11)
        fr[mp["sedie"][i]] = bp[i][mp["sedie"][i]]
        fr, info = alex(fr, (TAV[0], 0.15, TAV[1] - 0.72), cam, vista, expr, "giu", opz=opz, ombra=False,
                        abbassa=0.22, specchio=specchio, taglio=(TAV[0], 0.15 + 0.76 - 0.6, TAV[1] + 0.455))
        fr[mp["tavolo"][i]] = bp[i][mp["tavolo"][i]]
        sottotitolo(fr, sub); firma(fr)
        return fr, info
    fr, _ = bar(0, BAR_WIDE, "davanti", "sorriso vero", {"braccio destro": M.Arm(28, -20, "aperta", wrist=-40), "talk": 1},
                "Of course I love food. I love football.")
    S.append(dict(img=fr, n=4, t="10,5-13,5", f="CUORE", cam="Piano totale del tavolo (piazzetta, giorno)",
                  voce="Of course I love food. I love football.",
                  nota="3 NPC dietro le sedie (senza braccia). Rosso, 4 calici: 2 pieni, 1 a metà, 1 vuoto."))
    fr, _ = bar(1, BAR_ZOOM, "davanti", "sorriso vero", {"braccio sinistro": M.Arm(32, 84, "fianco", wrist=-14),
                                                          "braccio destro": M.Arm(-25, -50, "palmo", front=True), "talk": 1},
                "And... my mum... the best girl in the world!")
    S.append(dict(img=fr, n=5, t="13,5-17,5", f="CUORE", cam="13,5: zoom veloce fino al primo piano",
                  voce="And... my mum... the best girl in the world!",
                  nota="Su 'mum' sorriso vero, occhi sinceri sopra gli occhiali; musica più dolce."))
    fr, _ = bar(2, BAR_FRONT, "davanti", "capisci", {"braccio destro": M.Arm(-8, -128, "pugno", front=True), "talk": 1},
                "I'm here to teach you *everything* about Italy.")
    S.append(dict(img=fr, n=6, t="17,5-20,5", f="MISSIONE", cam="Primo piano frontale, guarda in camera",
                  voce="I'm here to teach you everything about Italy.", nota="Si sistema il foulard (tic). Accento musicale."))
    fr, info = bar(3, BAR_SIDE, "34", "capisci", {"braccio vicino": M.Arm(-30, -48, "palmo", roll=45), "talk": 1},
                   "Food. History. Culture. Statistics...")
    for txt, x, y, al in (("FOOD", 14, 120, "left"), ("HISTORY", W - 14, 120, "right"),
                          ("CULTURE", 14, 430, "left"), ("STATS", W - 14, 430, "right")):
        AF.draw(fr, x, y, txt, "gold", 1, al)
    S.append(dict(img=fr, n=7, t="20,5-23,0", f="MISSIONE", cam="Primo piano laterale; esce con whip-pan",
                  voce="Food. History. Culture. Statistics...",
                  nota="Si gira verso la camera; un'etichetta ARCADE + blip per parola."))
    # 8-10: di nuovo in spiaggia
    fr, _ = disteso(bb[2].copy(), BEACH_CLOSE, "capisci", "giu", talk=1, pieno=0.6)
    freccia(fr, 300, 452)
    sottotitolo(fr, "So unless you're French, or you put pineapple on pizza... hit that follow button."); firma(fr)
    S.append(dict(img=fr, n=8, t="23,0-27,0", f="INVITO", cam="Primo piano dall'alto (spiaggia del riquadro 1)",
                  voce="So unless you're French, or you put pineapple on pizza... hit that follow button.",
                  nota="Freccia verso il tasto follow (posizione da decidere)."))
    fr, _ = disteso(bb[3].copy(), BEACH_CLOSE, "occhiolino", "giu", pieno=0.6)
    sottotitolo(fr, "Capisci?"); firma(fr)
    S.append(dict(img=fr, n=9, t="27,3-28,0", f="OPEN LOOP", cam="Primo piano dall'alto, fermo",
                  voce="Capisci? (basso, con occhiolino)", nota="Poi rialza gli occhiali e beve (28,0)."))
    fr = bb[4].copy()
    fr, _ = disteso(fr, lerp_cam(BEACH_CLOSE, BEACH_WIDE, 0.55), "sicuro", "su", pieno=1.0)
    firma(fr)
    S.append(dict(img=fr, n=10, t="28,0-30,0", f="LOOP", cam="Dolly out fino alla vista del riquadro 1",
                  voce="(mare)", nota="A 30,0 torna identico al riquadro 1: occhiali su, calice pieno."))
    return S


def scrivi(S, x, y, s, col=(236, 244, 248), maxw=None):
    if maxw:
        while font.measure(s, "sans") > maxw and len(s) > 4:
            s = s[:-2] + "…" if "…" not in s else s[:-3] + "…"
    HV.text(S, s, x, y, col, shadow=False)


def main(path=os.path.join(OUT, "storyboard.png")):
    sc = scene()
    cols = 5
    cw, ch = W + 20, H + 92
    Wt, Ht = cols * cw + 20, ((len(sc) + cols - 1) // cols) * ch + 110
    S = np.full((Ht, Wt, 3), (16, 26, 46), np.uint8)
    AF.draw(S, 20, 14, "WHO IS ALEX DONGHI? - STORYBOARD", "cream", 1)
    scrivi(S, 20, 46, "30,0 s, 9:16, inglese, con Alex. Riquadri veri alla griglia nativa 360x640 (V3). IN REVISIONE: "
                      "spiaggia, occhiali, calice e tavolo sono PROVE da approvare prima del proof.", (160, 180, 200))
    scrivi(S, 20, 62, "Loop: il riquadro 10 finisce identico al riquadro 1. Occhiali: giù da 2,5 a 28,0 (si vedono gli occhi), "
                      "su a inizio e fine. Musica e voce: da confermare.", (160, 180, 200))
    scrivi(S, 20, 78, "Reference di Giulio usata solo per camera e inquadrature: Alex resta il lupo blu v4, "
                      "niente scritte sulla maglia né insegne.", (160, 180, 200))
    for i, s in enumerate(sc):
        x, y = 20 + (i % cols) * cw, 100 + (i // cols) * ch
        S[y:y + H, x:x + W] = s["img"]
        ty = y + H + 6
        scrivi(S, x, ty, f"{s['n']}. {s['t']} s  {s['f']}", (244, 170, 60), maxw=W)
        scrivi(S, x, ty + 14, "CAM: " + s["cam"], maxw=W)
        scrivi(S, x, ty + 28, "VOCE: " + s["voce"], maxw=W)
        scrivi(S, x, ty + 42, s["nota"], (160, 180, 200), maxw=W)
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(S).save(path)
    d = os.path.join(OUT, "storyboard_riquadri")
    os.makedirs(d, exist_ok=True)
    for s in sc:
        Image.fromarray(np.kron(s["img"], np.ones((3, 3, 1), np.uint8))).save(os.path.join(d, f"{s['n']:02d}.png"))
    print(path)
    return path


if __name__ == "__main__":
    main()
