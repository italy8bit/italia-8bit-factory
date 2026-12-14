"""STORYBOARD v2 di "The history of pizza" (60 s, verticale, inglese, Alex pizzaiolo + Spicchio). IN REVISIONE.

Mondo unico `world/places/storia_pizza.js` (metodo Santa Lucia): pizzeria, Gaeta 997, vicolo del Settecento,
Plebiscito 1889, basso del dopoguerra, diner in Ontario 1962, il plastico con la mappa NASA. Montaggio dinamico
(stile "Who is Alex Donghi?", Giulio 14/12) usato dove serve: un cambio ogni 1-2 s nelle battute veloci, inquadrature
più lunghe dove il luogo deve "respirare". Riquadri veri a 360x640 (V3), Alex 2.5D (piedi in metri, stessa camera),
Spicchio, NPC, scritte grandi ARCADE, IMPACT "CANADA?!", sottotitoli e firma. Tabella dei movimenti:
`videos/storia_pizza_storyboard.md`.

Uso: python3 -m tools.storyboard_storia_pizza [--rifai] -> output/storia_pizza/storyboard_v2.png (+ riquadri 1080x1920)
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

from characters import alex_anim as AA
from characters import alex_pizzaiolo as AP
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import npc as N
from characters import npc_base as NB
from characters import npc_parcheggiatore as PA
from characters import spicchio as SP
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.gfx import font
from engine.gfx import hud_v2 as HV
from engine.web3d import frames
from engine.world_video import anim_time, finish_frame, sky_backdrop, world_spec
from tools import proof_who_is_alex as PW
from tools import storyboard_who_is_alex as SB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "storia_pizza")
TMP = os.path.join(ROOT, "output", "tmp", "sb2")
W, H = 360, 640
proietta, sottotitolo, firma = SB.proietta, SB.sottotitolo, SB.firma

# ---------------------------------------------------------------- inquadrature (eye, target, mm) per luogo e cielo
LT = {n: json.load(open(os.path.join(ROOT, "tools", "prove_luoghi", f"{n}.json")))["world3d"].get("lightTweak")
      for n in ("gaeta", "vic", "basso", "pleb", "ontario", "plastico")}
GRUPPI = {
    "pz": ("notte", {"inside": True}, {
        "P_TOT": ([0, 1.5, 3.4], [0, 1.2, -3], 18), "P_ZOOM": ([0.1, 1.4, 2.3], [0, 1.15, -3], 24),
        "P_CLOSE": ([0.5, 1.45, 2.4], [-0.3, 1.2, 0.2], 32), "P_FORNO": ([0.6, 1.4, 1.4], [-0.2, 1.25, -2], 24),
        "P_BANCO": ([1.5, 1.75, 0.7], [2.9, 0.9, -1.7], 22)}),
    "ga": ("alba", {"lightTweak": LT["gaeta"]}, {
        "G_WIDE": ([420, 30, 40], [405, 0, -20], 20), "G_TAV": ([401.0, 1.55, 3.6], [402.3, 0.8, 1.0], 26),
        "G_MED": ([399.4, 1.5, 5.6], [402.3, 1.1, 0.8], 24)}),
    "vi": ("giorno", {"lightTweak": LT["vic"]}, {
        "V_WIDE": ([-400.3, 1.5, 4.5], [-400, 4, -80], 20), "V_MED": ([-399.2, 1.45, 0.6], [-398.8, 0.9, -3.0], 24),
        "V_CLOSE": ([-399.9, 1.5, 2.6], [-399.6, 1.25, -0.5], 32)}),
    "ba": ("giorno", {"lightTweak": LT["basso"]}, {
        "B_WIDE": ([1.3, 1.6, -391], [-1.4, 1.3, -401], 20), "B_PAD": ([0.2, 1.5, -396.8], [-1.3, 0.75, -398.7], 26),
        "B_MED": ([1.4, 1.5, -394.2], [-0.6, 1.1, -398.2], 24)}),
    "pb": ("tramonto", {"lightTweak": LT["pleb"]}, {
        "PB_WIDE": ([0, 1.6, 432], [0, 11, 340], 18), "PB_TAV": ([10.4, 1.5, 411.2], [12.6, 0.9, 408.2], 26),
        "PB_CARR": ([10.2, 2.1, 412.2], [15.5, 1.1, 403.5], 22), "PB_CLOSE": ([9.4, 1.5, 412.4], [11.4, 1.2, 409.4], 30)}),
    "on": ("tramonto", {"lightTweak": LT["ontario"], "route66_numeri": True}, {
        "O_EXT": ([-399, 1.3, 431], [-400, 3.4, 400], 20), "O_TAB": ([-398.7, 1.3, 399.6], [-397.6, 0.8, 401.0], 28),
        "O_CAN": ([-397.95, 1.05, 400.75], [-397.58, 0.85, 401.3], 30), "O_INT": ([-408, 1.4, 398.8], [-398, 1.0, 396.0], 22)}),
    "pl": ("notte", {"lightTweak": LT["plastico"], "plastico_rotta": True, "luci29": {"t0": 5.0, "dt": 0.04}}, {
        "PL_WIDE": ([450, 13, 421], [418, 0, 402], 18), "PL_NAVE": ([409.5, 3, 423.5], [405, 0.6, 416.3], 24),
        "PL_CA": ([363, 3.2, 414], [355.6, 1.8, 407], 22), "PL_IS": ([421, 3.5, 383], [416, 1.6, 371], 22),
        "PL_IT": ([441, 9, 420], [448, 0, 405], 22), "PL_IT_OFF": ([441, 9, 420], [448, 0, 405], 22),
        "PL_ALEX": ([441.5, 2.4, 421.5], [446.5, 1.0, 410.5], 24)}),
}
LUCE = {"pz": "giorno", "ga": "giorno", "vi": "giorno", "ba": "giorno", "pb": "tramonto", "on": "tramonto", "pl": "notte"}
CAM = {n: dict(eye=e, target=t, mm=m) for g in GRUPPI.values() for n, (e, t, m) in g[2].items()}
GRUPPO = {n: k for k, g in GRUPPI.items() for n in g[2]}


def rendi(key):
    sky, extra, shots = GRUPPI[key]
    names = list(shots)
    w3 = {"place": "storia_pizza", "loop_period": 8, **extra,
          "shots": [{"eye": e, "target": t, "mm": m} for e, t, m in shots.values()]}
    spec = {"name": "sb2", "style": "v3", "lang": "en", "bpm": 120, "hud": False, "audio": False, "sky": sky, "world3d": w3,
            "scenes": [{"name": "s", "duration": 60.0, "subtitle": [], "events": []}]}
    ws, bd = world_spec(spec), sky_backdrop(spec)
    times = [(i + 0.5, anim_time(spec, i + 0.5)) for i in range(len(names))]
    for n, raw, (_, ta) in zip(names, frames(ws, times), times):
        Image.fromarray(finish_frame(raw, spec, bd, ta)).save(os.path.join(TMP, f"{n}.png"))


def sfondi(rifai=False):
    os.makedirs(TMP, exist_ok=True)
    keys = [k for k, g in GRUPPI.items() if rifai or any(not os.path.exists(os.path.join(TMP, f"{n}.png")) for n in g[2])]
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(rendi, keys))
    return {n: np.asarray(Image.open(os.path.join(TMP, f"{n}.png")).convert("RGB")) for n in CAM}


def suolo(cam, x, y, quota=0.0):
    """Punto del pavimento (quota in m) che la camera vede al pixel (x, y)."""
    e = np.array(cam["eye"], float)
    fw = np.array(cam["target"], float) - e
    fw /= np.linalg.norm(fw)
    rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt)
    up = np.cross(rt, fw)
    foc = (H / 2) / (12 / cam["mm"])
    d = fw + rt * (x - W / 2) / foc - up * (y - H / 2) / foc
    return tuple(e + d * ((quota - e[1]) / d[1]))


# ---------------------------------------------------------------- personaggi (Alex pizzaiolo, Spicchio, NPC)
TA = M.Arm(28, -20, "aperta", wrist=-40)
GESTI = {
    None: {},
    "ta-da": {"braccio sinistro": TA, "braccio destro": TA},
    "indica": {"braccio destro": M.Arm(-4, -4, "indica")},
    "fianchi": {"braccio sinistro": M.Arm(32, 84, "fianco", wrist=-14), "braccio destro": M.Arm(32, 84, "fianco", wrist=-14)},
    "palmo34": {"braccio vicino": M.Arm(-30, -48, "palmo", roll=45)},
    "indica34": {"braccio vicino": M.Arm(150, 12, "indica", roll=45)},
    "ta-da34": {"braccio vicino": M.Arm(30, -22, "aperta", wrist=-40, roll=45), "braccio lontano": M.Arm(-8, -10, "aperta", wrist=-30, roll=-45)},
    "pugno34": {"braccio vicino": M.Arm(-8, -128, "pugno", front=True)},
    "tiene34": {"braccio vicino": M.Arm(78, 95, "presa", f2=0.8)},
}


ALEX_SCALA = 0.55                # Giulio 14/12: Alex più piccolo; a grandezza vera solo dove serve (il forno)
SPICCHIO_M = 0.45                # Spicchio è un oggetto di scena: piccolo (meno degli NPC), vola, sbuca dal forno o dall'alto


def alex(fr, piedi, cam, luce, vista="34", expr="capisci", gesto=None, talk=1, specchio=False, maschera=False, scala=None):
    sx, sy, pxm = proietta(cam, piedi)
    k = SB.ALTEZZA_M * pxm / SB.PX_K1 * (ALEX_SCALA if scala is None else scala)
    x, g = int(round(sx)), int(round(sy))
    fr = fr.copy()
    if not maschera:                                              # ombra morbida sotto i piedi
        yy, xx = np.ogrid[:H, :W]
        m = ((xx - x) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
        fr[m] = (fr[m].astype(np.float32) * 0.62).astype(np.uint8)
    F = B.Fig(W, H, SB.PAL)
    F.rgb[:] = fr
    o = dict(GESTI[gesto]); o["talk"] = talk
    AP.draw(F, x, g, k, vista, posa=AA.posa(vista, 0, k), expr=expr, opzioni=o, specchio=specchio)
    out = LU.grade(F.rgb, F.alpha, luce)
    return (out, F.alpha.copy()) if maschera else out


def spicchio(fr, piedi, cam, luce, **kw):
    sx, sy, pxm = proietta(cam, piedi)
    k = SPICCHIO_M * pxm / SP.H_TOT
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    SP.draw(F, int(round(sx)), int(round(sy)), k, **kw)
    return LU.grade(F.rgb, F.alpha, luce)


def npc(fr, nome, piedi, cam, corona=False, talk=0):
    sx, sy, pxm = proietta(cam, piedi)
    k = SB.NPC_M * pxm
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    x, g = int(round(sx)), int(round(sy))
    if nome == "parcheggiatore":
        PA.draw(F, x, g, k, lid=0.0, talk=talk)
        return F.rgb.copy()
    c = N.draw(F, nome, x, g, k, "davanti", N.palpebra(0, nome), talk, 0)
    if corona:                     # la regina stilizzata: piccola corona d'oro (da lontano, mai riconoscibile)
        cx, cy = c.x, c.hy - c.hry - 2.2 * k
        mk = NB.poly(F, [(cx - 7 * k, cy + 3 * k), (cx - 7 * k, cy - 2 * k), (cx - 3.5 * k, cy + 0.5 * k), (cx, cy - 4 * k),
                         (cx + 3.5 * k, cy + 0.5 * k), (cx + 7 * k, cy - 2 * k), (cx + 7 * k, cy + 3 * k)])
        NB.layer(F, mk, [(None, "oro", 0.1)], blur=1.5 * k)
    return F.rgb.copy()


TESTA_MIN = 172                                  # sotto la scritta grande (y 128 +- 24 a scala 3)


def sopra(cam, luce, px, py, kind, kw):
    """Sposta i piedi più in alto sullo schermo (più lontano) finché la cima del personaggio sta sotto TESTA_MIN."""
    vuoto = np.zeros((H, W, 3), np.uint8)
    while py > 380:
        if kind == "A":
            _, m = alex(vuoto, suolo(cam, px, py), cam, luce, maschera=True, **kw)
        else:
            sx, sy, pxm = proietta(cam, suolo(cam, px, py))
            F = NB.Fig(W, H)
            SP.draw(F, int(round(sx)), int(round(sy)), SPICCHIO_M * pxm / SP.H_TOT, **kw)
            m = F.alpha
        ys = np.nonzero(m.any(1))[0]
        if not len(ys) or ys[0] >= TESTA_MIN:
            return py
        py -= 12
    return py


def raggio(cam, x, y, dist):
    """Punto a `dist` m dalla camera lungo il raggio del pixel (x, y): i piedi di Spicchio che vola."""
    e = np.array(cam["eye"], float)
    fw = np.array(cam["target"], float) - e
    fw /= np.linalg.norm(fw)
    rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt)
    up = np.cross(rt, fw)
    foc = (H / 2) / (12 / cam["mm"])
    d = fw + rt * (x - W / 2) / foc - up * (y - H / 2) / foc
    return tuple(e + d / np.linalg.norm(d) * dist)


def parola(img, s, y=128, stile="gold", scala=2):
    """Scritta grande ARCADE (livello grafico): parole in oro, nomi e date in crema."""
    AF.draw(img, W // 2, y, s, stile, scala, align="center")


# ---------------------------------------------------------------- i riquadri
# n, tempo, plate, personaggi, scritta, sottotitolo, CAM, VOCE, GESTO/EFFETTO, nota
def riquadri(P):
    S = []

    def add(t, plate, chars, voce, sub, cam, gesto, eff, scritta=None, nota="", pre=None):
        fr = P[plate].copy()
        if pre:
            fr = pre(fr)
        c, luce = CAM[plate], LUCE[GRUPPO[plate]]
        for ch in chars:
            kind, a = ch[0], ch[1:]
            if kind in "AS":
                (px, py), kw = a[0], dict(a[1] if len(a) > 1 else {})
                if kind == "A" and kw.get("scala") is None:
                    py = min(py, 622)                     # Alex piccolo: i piedi restano dentro l'inquadratura
                if scritta and kind == "A":                                   # la scritta sta SOPRA la testa: se serve, il
                    py = sopra(c, luce, px, py, kind, kw)    # personaggio arretra finché la testa è sotto
                if kind == "S":                            # Spicchio vola: punto a `dist` m lungo il raggio del pixel
                    fr = spicchio(fr, raggio(c, px, py, kw.pop("dist")), c, luce, **kw)
                    continue
                fr = alex(fr, suolo(c, px, py), c, luce, **kw)
            else:
                (px, py), kw = a[1], (a[2] if len(a) > 2 else {})
                fr = npc(fr, a[0], suolo(c, px, py), c, **kw)
        for w in (scritta or []):
            parola(fr, *w)
        sottotitolo(fr, sub)
        firma(fr)
        S.append(dict(img=fr, t=t, cam=cam, voce=voce, gesto=gesto, eff=eff, nota=nota, scritta=scritta))

    # ---- 1. HOOK: pizzeria, sera
    add("0,0-0,5", "P_TOT", [("A", (112, 480), dict(expr="capisci", gesto="tiene34", talk=0))], "-", "",
        "zoom veloce 0,5 s dal totale al banco (ease)", "Alex impasta, tranquillo", "whoosh",
        nota="Primo e ultimo fotogramma uguali (loop).")
    add("0,5-2,2", "P_ZOOM", [("A", (84, 640), dict(expr="capisci", gesto="tiene34", talk=0)),
                              ("S", (178, 300), dict(dist=3.6, pose="provoca", expr="furba", ananas=True, vista="davanti"))],
        "S: So... Italians love pineapple on pizza too, right?", "So... Italians love *pineapple* on pizza too, right?",
        "camera ferma", "Spicchio sbuca dal forno e vola fuori, con l'ananas", "pop",
        [("PINEAPPLE?", 128, "gold", 2)], "Scritta su 'pineapple' (1,6 s).")
    add("2,2-3,0", "P_CLOSE", [("A", (178, 640), dict(vista="davanti", expr="ma che fai", gesto="ta-da", talk=2))],
        "(silenzio, 0,4 s)", "", "punch-in 0,25 s sul muso di Alex", "occhi sgranati, baffi su per lo shock [PROPOSTA]",
        "boom piccolo", nota="Reazione: la pausa fa la battuta.")
    add("3,0-4,0", "P_CLOSE", [("A", (178, 640), dict(vista="davanti", expr="odio amo", gesto="indica", talk=1))],
        "A: Sit down.", "Sit down.", "ferma, poi whip-pan verso Gaeta (0,2+0,2 s)", "indica la sedia", "whoosh")
    # ---- 2. 997, Gaeta all'alba
    add("4,0-6,0", "G_WIDE", [], "A: Year 997. Gaeta.", "Year *997*. Gaeta.",
        "entrata del whip-pan, discesa lenta sul borgo", "-", "whoosh in entrata", [("997", 128, "cream", 3)],
        "Il luogo respira: 2 s senza tagli.")
    add("6,0-8,0", "G_TAV", [], "A: The first 'pizza' ever written? A rent... paid in twelve pizzas.",
        "The first 'pizza' ever written? A rent... paid in *twelve pizzas*.", "punch-in 0,3 s sulle pizze",
        "-", "blip per ogni pizza (12)", [("12 PIZZAS", 128, "gold", 2)], "Contatore: le pizze si illuminano una a una.")
    add("8,0-10,0", "G_MED", [("A", (96, 640), dict(expr="capisci", gesto="palmo34", talk=1)),
                              ("S", (270, 330), dict(dist=3.0, pose="aperte", expr="sorpresa", vista="34specchio"))],
        "S: I was worth a rent?! / A: First delivery in history. No tip. [PROPOSTA]", "First delivery in history. *No tip.*",
        "carrello rapido 0,3 s su Alex e Spicchio", "Alex zampa aperta; Spicchio braccia su", "pop",
        nota="Battuta 'No tip' da approvare.")
    # ---- 3. Napoli, il vicolo del Settecento
    add("10,0-12,0", "V_WIDE", [("N", "nonna", (52, 500)), ("N", "uomo", (305, 490)),
                                ("A", (282, 700), dict(expr="capisci", gesto="ta-da34", talk=1))],
        "A: Then Naples: cheap street food.", "Then Naples: cheap *street food*.",
        "whip-pan, poi dolly avanti nel vicolo", "Alex ta-da verso il vicolo", "whoosh", [("NAPLES", 128, "cream", 2)])
    add("12,0-13,5", "V_MED", [("S", (280, 330), dict(dist=2.6, pose="indica", expr="sorpresa", vista="34"))],
        "S: Wait... tomato is a foreigner?", "Wait... *tomato* is a foreigner?", "stacco di reazione su Spicchio e i pomodori",
        "Spicchio indica la cesta", "pop", [("TOMATO?", 128, "gold", 2)])
    add("13,5-15,0", "PL_NAVE", [], "(musica: la nave arriva dalle Americhe)", "",
        "tuffo nel plastico: camera giù sulla rotta, la nave avanza", "-", "whoosh, onde",
        nota="Rotta a puntini dall'America a Napoli, pomodori sul ponte.")
    add("15,0-16,0", "V_CLOSE", [("A", (180, 640), dict(vista="davanti", expr="odio amo", gesto="fianchi", talk=1))],
        "A: ...Moving on.", "...Moving on.", "ritorno nel vicolo, primo piano", "si sistema il foulard, sguardo altrove",
        "-", nota="Alex 'la perde un po''.")
    # ---- 4. Napoli 1889, piazza del Plebiscito al tramonto
    add("16,0-18,0", "PB_WIDE", [("N", "donna", (180, 470), dict(corona=True))],
        "A: 1889: the queen tastes red, white and green.", "1889: the queen tastes *red, white and green*.",
        "whip-pan, poi tilt giù sul palazzo", "-", "whoosh", [("1889", 128, "cream", 3)],
        "Regina = NPC con corona, piccola e lontana.")
    add("18,0-19,5", "PB_TAV", [("A", (78, 720), dict(expr="sorriso vero", gesto="ta-da34", talk=2))],
        "A: The Margherita is born!", "The *Margherita* is born!", "punch-in 0,25 s sulla pizza tricolore",
        "Alex ta-da", "pop", [("MARGHERITA", 128, "gold", 2)])
    add("19,5-20,5", "PB_CARR", [("N", "parcheggiatore", (250, 600))],
        "(fischio del parcheggiatore) [PROPOSTA]", "", "stacco di reazione sulla carrozza",
        "il parcheggiatore abusivo fa segno 'vieni, vieni'", "fischietto", nota="Gag visiva, senza parole: da approvare.")
    add("20,5-23,0", "PB_CLOSE", [("A", (150, 740), dict(vista="davanti", expr="ma che fai", gesto="indica", talk=1))],
        "A: (scratch) Except... it existed decades before. And the royal letter? Probably fake.",
        "And the royal letter? Probably *fake*.", "stop secco (scratch), punch-in", "Alex 'ma che fai'",
        "scratch del disco", [("FAKE?", 128, "gold", 3)], "Leggenda smontata (fonti: Nat Geo, Wikipedia).")
    add("23,0-25,0", "PB_CARR", [("S", (232, 300), dict(dist=4.2, pose="saluto", expr="ride", vista="davanti"))],
        "S: Fake news in 1889!", "*Fake news* in 1889!", "carrello rapido su Spicchio", "Spicchio ride", "pop")
    # ---- 5. il basso del dopoguerra: la pizza fritta
    add("25,0-27,0", "B_WIDE", [("N", "nonna", (118, 560))],
        "A: After the war: fried pizza 'a ogge a otto'.", "After the war: fried pizza *'a ogge a otto'*.",
        "whip-pan, poi dolly verso la porta del basso", "-", "whoosh, sfrigolio", [("A OGGE A OTTO", 128, "gold", 2)])
    add("27,0-29,0", "B_PAD", [], "A: Eat today, pay in eight days.", "Eat today, *pay in eight days*.",
        "punch-in 0,3 s sulla padella", "-", "sfrigolio", [("PAY IN 8 DAYS", 128, "cream", 2)])
    add("29,0-31,0", "B_MED", [("A", (250, 640), dict(expr="capisci", gesto="palmo34", talk=1, specchio=True))],
        "A: Buy now, pay later? Naples did it first.", "Buy now, pay later? *Naples did it first.*",
        "carrello indietro su Alex", "zampa 'dopo, dopo'", "pop")
    # ---- 6. il Canada: plastico, diner, IMPACT
    add("31,0-32,5", "PL_CA", [], "S: And me?", "And me?", "volo sul plastico dall'Italia al Canada (1,5 s, ease)",
        "-", "whoosh lungo", nota="La camera attraversa l'Atlantico e scende sulla bandierina.")
    add("32,5-34,5", "O_EXT", [("A", (92, 660), dict(expr="capisci", gesto="indica34", talk=1)),
                               ("S", (288, 330), dict(dist=3.6, pose="riposo", expr="neutro", vista="34specchio", ananas=True))],
        "A: Pineapple pizza isn't Hawaiian. Isn't Italian. It's...", "Pineapple pizza isn't Hawaiian. Isn't Italian. It's...",
        "dolly avanti verso il diner", "Alex indica il diner", "-")
    S.append(None)                                                     # 21: IMPACT (fatto a parte)
    add("37,0-39,0", "O_TAB", [], "A: 1962. A Greek-born cook. Canned pineapple.", "1962. A Greek-born cook. *Canned pineapple.*",
        "taglio dentro il diner, punch-in sul tavolo", "-", "pop", [("1962", 128, "cream", 3)], "Niente nome, niente volto.")
    add("39,0-40,5", "O_CAN", [], "A: 'Hawaiian'? The brand on the can.", "'Hawaiian'? The brand on the *can*.",
        "punch-in 0,25 s sulla lattina", "-", "pop", [("HAWAIIAN?", 128, "gold", 2)], "Lattina senza marca.")
    add("40,5-42,0", "PL_IS", [], "A: 2017: Iceland's president wanted to ban it.", "2017: Iceland's president wanted to *ban* it.",
        "whip-pan sul plastico, bandierina d'Islanda", "-", "whoosh", [("2017", 128, "cream", 3)], "Solo bandiere, nessuna persona.")
    add("42,0-43,0", "PL_CA", [], "A: Canada's prime minister defended it. A diplomatic crisis... over a fruit.",
        "A diplomatic crisis... over a *fruit*.", "carrello veloce sulla bandierina del Canada", "-", "pop",
        [("A FRUIT", 128, "gold", 2)])
    # ---- 7. le 29 pizzerie
    add("43,0-45,0", "PL_IT", [], "A: An American pizza giant opened 29 shops in Italy.", "An American pizza giant opened *29 shops* in Italy.",
        "volo sull'Italia, vista dall'alto", "-", "blip", [("29", 128, "gold", 3)], "Nessun marchio.")
    add("45,0-47,0", "PL_IT_OFF", [], "A: Seven years later? All closed. / S: Ouch.", "Seven years later? *All closed.*",
        "ferma: le luci si spengono una a una", "-", "click per ogni luce", [("7 YEARS", 128, "cream", 2)])
    add("47,0-49,0", "PL_ALEX", [("A", (170, 600), dict(vista="davanti", expr="capisci", gesto="ta-da", talk=1))],
        "A: Nothing personal. We just... know pizza. (Bo.) [PROPOSTA]", "Nothing personal. We just... *know pizza.*",
        "Alex in piedi sul plastico, l'Italia dietro", "alzata di spalle, zampe aperte", "-",
        nota="'Bo.' da approvare (parola italiana).")
    # ---- 8. UNESCO e loop
    add("49,0-51,5", "P_FORNO", [("A", (290, 730), dict(expr="sorriso vero", gesto="pugno34", talk=1, specchio=True, scala=1.0))],
        "A: 2017: UNESCO protected the art of the Neapolitan pizzaiuolo.", "2017: *UNESCO* protected the art of the Neapolitan pizzaiuolo.",
        "tuffo nel forno, poi carrello indietro", "pugno su, orgoglio", "whoosh, fuoco", [("UNESCO", 128, "gold", 3)])
    add("51,5-55,0", "P_BANCO", [("A", (84, 740), dict(expr="sorriso vero", gesto="tiene34", talk=1))],
        "A: Not the pizza. The hands that make it.", "Not the pizza. *The hands that make it.*",
        "primo piano sulle zampe che stendono l'impasto", "impasta, l'impasto gira in aria", "-",
        [("THE HANDS", 128, "gold", 2)])
    add("55,0-57,0", "P_ZOOM", [("A", (64, 640), dict(expr="capisci", gesto="tiene34", talk=0)),
                                ("S", (250, 150), dict(dist=2.6, pose="provoca", expr="furba", ananas=True, vista="34specchio"))],
        "S: So... pineapple?", "So... *pineapple*?", "stacco: Spicchio scende dall'alto", "Spicchio provoca", "pop")
    add("57,0-59,2", "P_CLOSE", [("A", (178, 640), dict(vista="davanti", expr="occhiolino", gesto=None, talk=1))],
        "A: Pineapple on pizza? Follia. Capisci? [PROPOSTA 'Follia']", "Pineapple on pizza? Follia. *Capisci?*",
        "primo piano", "occhiolino su 'Capisci?'", "-")
    add("59,2-60,0", "P_TOT", [("A", (112, 480), dict(expr="capisci", gesto="tiene34", talk=0))], "-", "",
        "dolly out 0,8 s fino al riquadro 1", "torna a impastare", "whoosh", nota="LOOP: identico al riquadro 1.")
    # ---- IMPACT "CANADA?!": fondo verde, scritta dietro Alex, outline avorio (riquadro 21)
    g = PW.verde(P["O_EXT"])
    PW.parola_impact(g, [("CANADA", "crema"), ("?!", "rosso")], 4, 176)
    cam = {"eye": [0.0, 1.2, 4.4], "target": [0.0, 1.75, 0.0], "mm": 30}
    fr, m = alex(g, (0.0, 0, 0.0), cam, "giorno", vista="davanti", expr="ma che fai", gesto="ta-da", talk=2, maschera=True, scala=1.0)
    PW.outline(fr, m, g)
    sottotitolo(fr, "...*CANADIAN.*"); firma(fr)
    i = S.index(None)
    S[i] = dict(img=fr, t="34,5-37,0", cam="taglio netto sulla parola, piccolo push-in", voce="A: ...CANADIAN.",
                gesto="zampe aperte, baffi dritti [PROPOSTA]", eff="boom", nota="Unico IMPACT. Thumbnail.", scritta=[("CANADA?!",)])
    for n, s in enumerate(S):
        s["n"] = n + 1
    return S


def scrivi(S, x, y, s, col=(236, 244, 248), maxw=None):
    if maxw:
        while font.measure(s, "sans") > maxw and len(s) > 4:
            s = s[:-2] + "…" if "…" not in s else s[:-3] + "…"
    HV.text(S, s, x, y, col, shadow=False)


def main():
    P = sfondi("--rifai" in sys.argv)
    sc = riquadri(P)
    cols = 6
    cw, ch = W + 20, H + 106
    Wt, Ht = cols * cw + 20, ((len(sc) + cols - 1) // cols) * ch + 100
    S = np.full((Ht, Wt, 3), (16, 26, 46), np.uint8)
    AF.draw(S, 20, 14, "THE HISTORY OF PIZZA - STORYBOARD V2", "cream", 1)
    scrivi(S, 20, 46, "60 s, 9:16, inglese, Alex pizzaiolo + Spicchio, 1 IMPACT. Mondo unico (7 luoghi veri), montaggio "
                      "dinamico dove serve. Riquadri veri a 360x640 (V3). IN REVISIONE.", (160, 180, 200))
    scrivi(S, 20, 62, "[PROPOSTA] = battute o gag da approvare. Tabella completa dei movimenti: videos/storia_pizza_storyboard.md. "
                      "Fonti: docs/fonti/storia_pizza.md.", (160, 180, 200))
    for i, s in enumerate(sc):
        x, y = 20 + (i % cols) * cw, 90 + (i // cols) * ch
        S[y:y + H, x:x + W] = s["img"]
        ty = y + H + 6
        scrivi(S, x, ty, f"{s['n']}. {s['t']} s", (244, 170, 60), maxw=W)
        scrivi(S, x, ty + 14, "CAM: " + s["cam"], maxw=W)
        scrivi(S, x, ty + 28, "VOCE: " + s["voce"], maxw=W)
        scrivi(S, x, ty + 42, "GESTO: " + s["gesto"], maxw=W)
        scrivi(S, x, ty + 56, "EFFETTO: " + s["eff"] + ("   " + s["nota"] if s["nota"] else ""), (160, 180, 200), maxw=W)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "storyboard_v2.png")
    Image.fromarray(S).save(path)
    d = os.path.join(OUT, "storyboard_v2_riquadri")
    os.makedirs(d, exist_ok=True)
    for s in sc:
        Image.fromarray(np.kron(s["img"], np.ones((3, 3, 1), np.uint8))).save(os.path.join(d, f"{s['n']:02d}.png"))
    print(path, len(sc))
    return sc


if __name__ == "__main__":
    main()
