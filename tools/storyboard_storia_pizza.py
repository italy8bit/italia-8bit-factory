"""STORYBOARD di "The history of pizza" (60 s, verticale, inglese, Alex + Spicchio). IN REVISIONE.

Riquadri veri alla griglia nativa 360x640 (stile V3): ambienti approvati (trattoria e cucina di interni.js, porto,
vicolo, piazzetta, facciata del paesello, mappa d'Italia), Alex 2.5D (piedi in metri, stessa camera), Spicchio
(approvato il 14/12, 1,3 m), NPC, sottotitoli e firma (hud_v2), scritte ARCADE e IMPACT "CANADA?!".
Gli oggetti ancora da costruire (pizze 3D, forno a legna, banchetto, mappa del mondo, bandiere) sono segnati nelle note.
Testo e tempi: `videos/storia_pizza_prompt.md`.

Uso: python3 -m tools.storyboard_storia_pizza -> output/storia_pizza/storyboard.png (+ riquadri 1080x1920)
"""
from __future__ import annotations

import math
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

from characters import alex as A
from characters import alex_anim as AA
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import npc as N
from characters import npc_base as NB
from characters import spicchio as SP
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.gfx import font
from engine.gfx import hud_v2 as HV
from engine.web3d import frames
from engine.world_video import anim_time, finish_frame, sky_backdrop, world_spec
from tools import impact_frame as IF
from tools import proof_who_is_alex as PW
from tools import storyboard_who_is_alex as SB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "storia_pizza")
W, H = 360, 640
proietta, sottotitolo, firma = SB.proietta, SB.sottotitolo, SB.firma

# ---------------------------------------------------------------- camere (eye, target, mm)
TRATT = {"eye": [0.3, 1.45, 4.3], "target": [0.0, 0.95, -2.0], "mm": 20}
TRATT_CLOSE = {"eye": [0.2, 1.4, 4.2], "target": [0.1, 1.05, -1.0], "mm": 28}
PORTO = {"eye": [1.7, 1.55, 11.6], "target": [-3.6, 3.3, -3.0], "mm": 30}
VIC = {"eye": [0.9, 1.6, 6.0], "target": [0.9, 1.45, 0.0], "mm": 25.73}
PIAZZA = {"eye": [7.5, 1.7, 9.0], "target": [7.0, 1.4, 1.0], "mm": 26}
FACCIATA = {"eye": [0.6, 1.5, 15.0], "target": [0.2, 1.6, 0.0], "mm": 24}
CUCINA = {"eye": [0.3, 1.45, 4.3], "target": [-0.1, 1.0, -2.0], "mm": 22}


def suolo(cam, x, y, quota=0.0):
    """Punto del pavimento (quota in m) che la camera vede al pixel (x, y): serve a mettere i piedi dove li vogliamo."""
    e = np.array(cam["eye"], float)
    fw = np.array(cam["target"], float) - e
    fw /= np.linalg.norm(fw)
    rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt)
    up = np.cross(rt, fw)
    foc = (H / 2) / (12 / cam["mm"])
    d = fw + rt * (x - W / 2) / foc - up * (y - H / 2) / foc
    t = (quota - e[1]) / d[1]
    return tuple(e + d * t)


# ---------------------------------------------------------------- mondo 3D
def spec_of(place, sky, extra=None):
    w3 = {"place": place, "loop_period": 6}
    w3.update(extra or {})
    return {"name": f"sp_{place}", "style": "v3", "lang": "en", "bpm": 120, "hud": False, "audio": False,
            "sky": sky, "world3d": w3, "scenes": [{"name": "s", "duration": 60.0, "subtitle": [], "events": []}]}


def sfondi(place, sky, shots, extra=None):
    spec = spec_of(place, sky, dict(extra or {}, camShots=[s for s, _ in shots]))
    ws = world_spec(spec)
    bd = sky_backdrop(spec)
    times = [(float(i), anim_time(spec, ts)) for i, (_, ts) in enumerate(shots)]
    return [finish_frame(raw, spec, bd, ts) for raw, (_, ts) in zip(frames(ws, times), shots)]


# ---------------------------------------------------------------- personaggi
def alex(fr, piedi, cam, vista="davanti", expr="capisci", opz=None, luce="giorno", f=0, specchio=False, maschera=False):
    sx, sy, pxm = proietta(cam, piedi)
    k = SB.ALTEZZA_M * pxm / SB.PX_K1
    x, g = int(round(sx)), int(round(sy))
    yy, xx = np.ogrid[:H, :W]
    m = ((xx - x) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
    fr = fr.copy()
    if not maschera:
        fr[m] = (fr[m].astype(np.float32) * 0.62).astype(np.uint8)
    F = B.Fig(W, H, SB.PAL)
    F.rgb[:] = fr
    A.draw(F, x, g, k, vista, posa=AA.posa(vista, f, k), expr=expr, opzioni=opz or {}, specchio=specchio)
    out = LU.grade(F.rgb, F.alpha, luce)
    return (out, F.alpha.copy()) if maschera else out


def spicchio(fr, piedi, cam, luce="giorno", **kw):
    """Spicchio con i piedi in `piedi` (m): 50 unità di disegno = 1,3 m."""
    sx, sy, pxm = proietta(cam, piedi)
    k = SP.METRI * pxm / SP.H_TOT
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    SP.draw(F, int(round(sx)), int(round(sy)), k, **kw)
    return LU.grade(F.rgb, F.alpha, luce)


def npc(fr, nome, piedi, cam, f=0, corona=False):
    sx, sy, pxm = proietta(cam, piedi)
    k = SB.NPC_M * pxm
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    c = N.draw(F, nome, int(round(sx)), int(round(sy)), k, "davanti", N.palpebra(f, nome), 0,
               round(N.fluttua(f, nome) * k / 2.0) / k)
    if corona:                     # regina stilizzata: piccola corona d'oro sopra lo chignon
        cx, cy = c.x, c.hy - c.hry - 2.2 * k
        mk = NB.poly(F, [(cx - 7 * k, cy + 3 * k), (cx - 7 * k, cy - 2 * k), (cx - 3.5 * k, cy + 0.5 * k), (cx, cy - 4 * k),
                         (cx + 3.5 * k, cy + 0.5 * k), (cx + 7 * k, cy - 2 * k), (cx + 7 * k, cy + 3 * k)])
        NB.layer(F, mk, [(None, "oro", 0.1)], blur=1.5 * k)
        for dx in (-3.5, 0, 3.5):
            NB.dot(F, cx + dx * k, cy + 1.2 * k, NB.P["rosso"][3], max(1, int(k)))
    return F.rgb.copy()


# ---------------------------------------------------------------- grafica (livello separato)
def titolo(img, s, y, stile="gold", scala=2):
    AF.draw(img, W // 2, y, s, stile, scala, align="center")


def icona_pizza(img, cx, cy, r):
    """Pizza vista dall'alto (grafica del contatore): cornicione, pomodoro, mozzarella, basilico."""
    F = NB.Fig(W, H)
    F.rgb[:] = img
    NB.layer(F, NB.disc(F, cx, cy, r), [(None, "crosta", 0.05)], blur=1.2)
    NB.layer(F, NB.disc(F, cx, cy, r * 0.74), [(None, "pomodoro", 0.1)], blur=1.0, ink=False)
    for a in (0.3, 2.4, 4.3):
        NB.flat(F, NB.disc(F, cx + math.cos(a) * r * 0.38, cy + math.sin(a) * r * 0.38, r * 0.2), NB.P["mozzarella"][3])
    NB.dot(F, cx, cy, NB.P["verde"][2], 2)
    img[:] = F.rgb


def luci_italia(img, R, n=29, accese=29):
    """n luci sulla terraferma (regioni), deterministiche; le prime `accese` gialle, le altre spente."""
    ys, xs = np.nonzero(R > 0)
    rng = np.random.default_rng(29)
    idx = rng.choice(len(ys), n * 40, replace=False)
    pts = []
    for i in idx:
        p = (xs[i], ys[i])
        if 130 < p[1] < 500 and all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 22 ** 2 for q in pts):
            pts.append(p)
        if len(pts) == n:
            break
    for j, (x, y) in enumerate(pts):
        on = j < accese
        yy, xx = np.ogrid[:H, :W]
        alone = (xx - x) ** 2 + (yy - y) ** 2 <= 36
        if on:
            img[alone] = (img[alone].astype(np.float32) * 0.5 + np.array([255, 210, 90]) * 0.5).astype(np.uint8)
        img[max(0, y - 2):y + 2, max(0, x - 2):x + 2] = (255, 236, 150) if on else (60, 52, 58)
        img[max(0, y - 2):y + 2, max(0, x - 2)] = (30, 20, 16)
    return img


def mappa_italia():
    from tools import storyboard_made_in_italy as SBM
    from tools import video_made_in_italy as VM
    Wm = SBM.Mondo()
    cam = VM.centro(Wm.vista_piena())
    rgb, R, _ = next(iter(VM.mappe(Wm, [cam], [0])))
    return np.clip(rgb, 0, 255).astype(np.uint8), R


# ---------------------------------------------------------------- i riquadri
def scene():
    with ThreadPoolExecutor(4) as ex:
        jt = ex.submit(sfondi, "interni", "notte", [(TRATT, 0.0), (TRATT_CLOSE, 2.5), (TRATT_CLOSE, 57.5), (TRATT, 59.9)],
                       {"room": "trattoria"})
        jp = ex.submit(sfondi, "porto", "giorno", [(PORTO, 6.0)])
        jv = ex.submit(sfondi, "vicolo", "giorno", [(VIC, 12.0)], {"cam": {"eye": VIC["eye"], "target": VIC["target"], "fov": 50}})
        jz = ex.submit(sfondi, "piazzetta", "tramonto", [(PIAZZA, 20.0)])
        jf = ex.submit(sfondi, "paesello", "giorno", [(FACCIATA, 28.0)], {"set": "facciata"})
        jc = ex.submit(sfondi, "interni", "giorno", [(CUCINA, 52.0)], {"room": "cucina"})
        jm = ex.submit(mappa_italia)
        bt, bp, bv, bz, bf, bc = jt.result(), jp.result(), jv.result(), jz.result(), jf.result(), jc.result()
        mappa, R = jm.result()

    S = []
    # 1. HOOK: trattoria, sera. Alex al tavolo, Spicchio entra con l'ananas
    fr = spicchio(bt[0], suolo(TRATT, 262, 470), TRATT, pose="provoca", expr="furba", ananas=True, vista="34specchio")
    fr = alex(fr, suolo(TRATT, 118, 480), TRATT, "34", "sicuro",
              {"braccio vicino": M.Arm(-30, -48, "palmo", roll=45), "talk": 0})
    sottotitolo(fr, "So... Italians love *pineapple* on pizza too, right?"); firma(fr)
    S.append(dict(img=fr, t="0,0-4,0", f="HOOK", cam="Totale della trattoria (sera), push-in su Alex",
                  voce="S: So... Italians love pineapple on pizza too, right?",
                  nota="Spicchio entra da destra con l'ananas. Alex si blocca e guarda in camera."))
    # 2. Alex si gira verso di noi, "ma che fai"
    fr = spicchio(bt[1], suolo(TRATT_CLOSE, 268, 492), TRATT_CLOSE, pose="fianchi", expr="furba", ananas=True, vista="34specchio")
    fr = alex(fr, suolo(TRATT_CLOSE, 128, 505), TRATT_CLOSE, "davanti", "ma che fai",
              {"braccio destro": M.Arm(28, -20, "aperta", wrist=-40), "talk": 1})
    sottotitolo(fr, "Sit down. Let me tell you where you come from."); firma(fr)
    S.append(dict(img=fr, t="2,5-4,0", f="HOOK", cam="Primo piano veloce (0,3 s) su Alex",
                  voce="A: Sit down. (poi whip-pan)", nota="Pausa, sguardo in camera, si sistema il foulard."))
    # 3. 997: porto (borgo di mare), contatore di 12 pizze
    fr = alex(bp[0], suolo(PORTO, 175, 610), PORTO, "34", "sicuro", {"braccio vicino": M.Arm(-8, -128, "pugno", front=True), "talk": 1})
    titolo(fr, "997", 104, "gold", 3)
    for i in range(12):
        icona_pizza(fr, 52 + (i % 6) * 51, 198 + (i // 6) * 30, 10)
    sottotitolo(fr, "The first time anyone wrote 'pizza'? A rent... paid in *twelve* *pizzas*."); firma(fr)
    S.append(dict(img=fr, t="4,0-10,0", f="CURIOSITA' 1", cam="Mezza figura al porto, dall'alto verso il basso",
                  voce="A: ...Year 997. A rent... paid in pizzas. Twelve. / S: I was worth a rent?!",
                  nota="Le 12 pizze compaiono una per battito (blip). Nessun nome di città."))
    # 4. vicolo: cibo di strada; il pomodoro straniero
    fr = bv[0].copy()
    for nome, xm, zm in (("nonna", -0.4, -1.4), ("bimbo", 2.6, -1.1)):
        fr = npc(fr, nome, (xm, 0, zm), VIC, f=12)
    fr = spicchio(fr, (1.75, 0, 0.6), VIC, pose="aperte", expr="sorpresa", vista="34specchio")
    fr = alex(fr, (0.35, 0, 0.3), VIC, "34", "odio amo", {"talk": 1})
    sottotitolo(fr, "Wait... *tomato* is a foreigner?"); firma(fr)
    S.append(dict(img=fr, t="10,0-16,0", f="CURIOSITA' 2", cam="Carrellata nel vicolo, poi top-down sulla mappa",
                  voce="A: Then Naples: cheap street food. / S: Wait... tomato is a foreigner? / A: ...Moving on.",
                  nota="Mappa del pomodoro dalle Americhe: DA COSTRUIRE. Alex si sistema il foulard."))
    # 5. 1889, piazzetta al tramonto, la regina stilizzata
    fr = npc(bz[0], "donna", suolo(PIAZZA, 210, 400), PIAZZA, f=20, corona=True)
    fr = spicchio(fr, suolo(PIAZZA, 272, 488), PIAZZA, luce="tramonto", pose="indica", expr="parla", vista="34specchio")
    fr = alex(fr, suolo(PIAZZA, 118, 492), PIAZZA, "34", "ma che fai", {"talk": 1}, luce="tramonto")
    titolo(fr, "1889", 104, "gold", 3)
    titolo(fr, "FAKE?", 162, "cream", 2)
    sottotitolo(fr, "And the royal letter? Probably *fake*."); firma(fr)
    S.append(dict(img=fr, t="16,0-25,0", f="LEGGENDA SMONTATA", cam="Orbita lenta, stop secco sullo scratch",
                  voce="A: 1889... the Margherita is born! (scratch) Except... it existed decades before. / S: Fake news in 1889!",
                  nota="Regina = NPC donna con corona, da lontano. Pizza tricolore 3D: DA COSTRUIRE."))
    # 6. a ogge a otto: facciata del paesello, la nonna al banchetto
    fr = npc(bf[0], "nonna", suolo(FACCIATA, 110, 470), FACCIATA, f=28)
    fr = alex(fr, suolo(FACCIATA, 240, 500), FACCIATA, "34", "sorriso vero", {"talk": 1}, specchio=True)
    titolo(fr, "A OGGE A OTTO", 110, "gold", 2)
    sottotitolo(fr, "Eat today, pay in eight days. *Buy now, pay later?* Naples did it first."); firma(fr)
    S.append(dict(img=fr, t="25,0-31,0", f="CHICCA", cam="Close-up sul banchetto, pull-back",
                  voce="A: After the war: fried pizza 'a ogge a otto'. Eat today, pay in eight days...",
                  nota="Banchetto e pizza fritta: DA COSTRUIRE. Match cut sulla pizza."))
    # 7. mappa (dall'Italia verso il Canada)
    fr = mappa.copy()
    titolo(fr, "1962", 104, "gold", 3)
    sottotitolo(fr, "Pineapple pizza isn't Hawaiian. It isn't Italian. It's..."); firma(fr)
    S.append(dict(img=fr, t="31,0-34,5", f="PAYOFF 1", cam="Mappa: zoom veloce dall'Italia al Canada",
                  voce="S: And me? / A: Pineapple pizza isn't Hawaiian. Isn't Italian. It's...",
                  nota="Mappa del mondo e Canada: DA COSTRUIRE (qui la mappa d'Italia approvata)."))
    # 8. IMPACT "CANADA?!" (fondo verde, scritta dietro Alex, outline avorio)
    g = PW.verde(mappa)
    PW.parola_impact(g, [("CANADA", "crema"), ("?!", "rosso")], 4, 200)
    cam = {"eye": [0.0, 1.2, 2.3], "target": [0.0, 1.05, 0.0], "mm": 30}
    fr, m = alex(g, (0.0, 0, 0.0), cam, "davanti", "ma che fai",
                 {"braccio destro": M.Arm(28, -20, "aperta", wrist=-40), "braccio sinistro": M.Arm(28, -20, "aperta", wrist=-40),
                  "talk": 2}, maschera=True)
    PW.outline(fr, m, g)
    sottotitolo(fr, "*CANADIAN.*"); firma(fr)
    S.append(dict(img=fr, t="34,5-37,0", f="IMPACT", cam="Primo piano frontale, fondo verde, piccolo push-in",
                  voce="A: ...CANADIAN.", nota="Unico IMPACT. Torna la V3 prima di '1962'. Spicchio fuori campo."))
    # 9. la crisi del 2017 (graficamente: due bandiere, nessuna persona)
    fr = alex(bp[0], suolo(PORTO, 175, 610), PORTO, "34", "odio amo", {"talk": 1})
    titolo(fr, "2017", 104, "gold", 3)
    sottotitolo(fr, "A diplomatic crisis... over a *fruit*."); firma(fr)
    S.append(dict(img=fr, t="37,0-43,0", f="PAYOFF 1", cam="Split: bandiere di Islanda e Canada, poi Alex",
                  voce="A: 1962, a Greek-born cook... 2017: Iceland's president wanted to ban it. Canada's PM defended it...",
                  nota="Bandiere (livello grafico): DA COSTRUIRE. Luogo da scegliere (qui il porto). Nessuna persona."))
    # 10. le 29 pizzerie della catena americana
    fr = luci_italia(mappa.copy(), R, accese=9)
    titolo(fr, "29", 104, "gold", 3)
    titolo(fr, "7 YEARS", 162, "cream", 2)
    sottotitolo(fr, "An American pizza giant opened 29 shops in Italy. Seven years later? *All closed.*"); firma(fr)
    S.append(dict(img=fr, t="43,0-49,0", f="ORGOGLIO", cam="Mappa d'Italia dall'alto, fissa",
                  voce="... / S: Ouch. / A: Nothing personal. We just... know pizza.",
                  nota="Le 29 luci si spengono una a una (qui 9 accese). Nessun marchio."))
    # 11. UNESCO, cucina con il forno
    fr = alex(bc[0], suolo(CUCINA, 180, 500), CUCINA, "davanti", "sorriso vero",
              {"braccio destro": M.Arm(-8, -128, "pugno", front=True), "talk": 1})
    titolo(fr, "UNESCO 2017", 106, "gold", 2)
    sottotitolo(fr, "Not the pizza. *The hands that make it.*"); firma(fr)
    S.append(dict(img=fr, t="49,0-55,0", f="PAYOFF 2", cam="Close-up sulle zampe, poi mezzo busto",
                  voce="A: 2017: UNESCO protected the art of the Neapolitan pizzaiuolo...",
                  nota="Forno a legna 3D e impasto che gira: DA COSTRUIRE."))
    # 12. "Capisci?" e loop
    fr = spicchio(bt[2], suolo(TRATT_CLOSE, 268, 492), TRATT_CLOSE, pose="provoca", expr="furba", ananas=True, vista="34specchio")
    fr = alex(fr, suolo(TRATT_CLOSE, 128, 505), TRATT_CLOSE, "davanti", "occhiolino", {"talk": 0})
    sottotitolo(fr, "S: So... pineapple?  A: Capisci?"); firma(fr)
    S.append(dict(img=fr, t="55,0-59,0", f="OPEN LOOP", cam="Primo piano, poi torna al totale del riquadro 1",
                  voce="S: So... pineapple? / A: Capisci? (basso, occhiolino)",
                  nota="Alex pausa, guarda in camera, occhiolino."))
    fr = alex(bt[3], suolo(TRATT, 118, 480), TRATT, "34", "sicuro", {"braccio vicino": M.Arm(-30, -48, "palmo", roll=45)})
    firma(fr)
    S.append(dict(img=fr, t="59,0-60,0", f="LOOP", cam="Totale della trattoria = riquadro 1",
                  voce="(musica)", nota="Spicchio sta per rientrare da destra: riparte la provocazione."))
    for i, s in enumerate(S):
        s["n"] = i + 1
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
    Wt, Ht = cols * cw + 20, ((len(sc) + cols - 1) // cols) * ch + 100
    S = np.full((Ht, Wt, 3), (16, 26, 46), np.uint8)
    AF.draw(S, 20, 14, "THE HISTORY OF PIZZA - STORYBOARD", "cream", 1)
    scrivi(S, 20, 46, "60 s, 9:16, inglese, Alex + Spicchio (voce af_nicole), 1 IMPACT. Riquadri veri a 360x640 (V3). "
                      "IN REVISIONE: oggetti 'DA COSTRUIRE' ancora mancanti.", (160, 180, 200))
    scrivi(S, 20, 62, "Loop: l'ultimo riquadro torna identico al primo. Fatti e fonti: docs/fonti/storia_pizza.md. "
                      "Testo completo: videos/storia_pizza_prompt.md.", (160, 180, 200))
    for i, s in enumerate(sc):
        x, y = 20 + (i % cols) * cw, 90 + (i // cols) * ch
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
