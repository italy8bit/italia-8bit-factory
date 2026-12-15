"""Proof di "The history of pizza" (90 s, Giulio 14/12: "90 s, testo intero"): tutto il video, fotogramma per fotogramma.

    python3 -m tools.proof_storia_pizza               # tutto: palette, 4 pezzi in parallelo, montaggio, foglio
    python3 -m tools.proof_storia_pizza prova 1.0 9   # solo alcuni istanti (PNG in output/storia_pizza/prova_*.png)

Storyboard v2 approvato (videos/storia_pizza_storyboard.md): mondo unico world/places/storia_pizza.js, montaggio
dinamico dove serve (whip-pan fra i luoghi, punch-in, stacchi di reazione), Alex pizzaiolo piccolo (a grandezza vera
solo al forno e nell'IMPACT), Spicchio piccolo che vola e sbuca, un IMPACT "CANADA?!". I tempi di ogni stacco vengono
dalle voci vere (audio/voice/storia_pizza/pezzi.json).

Pipeline V3 come "Who is Alex Donghi?": mondo 3D (camera per fotogramma) -> stabilizzatore -> cielo + grade + palette
fissa per tutto il video -> Alex 2.5D, Spicchio, NPC -> scia del whip-pan -> scritte grandi, sottotitoli e firma
(livello separato) -> 3x -> MP4 col mix VOCE > MUSICA > EFFETTI (tools/audio_storia_pizza.py).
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

from characters import alex_anim as AA
from characters import alex_pizzaiolo as AP
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import npc as N
from characters import npc_base as NB
from characters import npc_parcheggiatore as PA
from characters import spicchio as SPI
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.scene import hblur
from engine.world_video import anim_time, finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools import proof_who_is_alex as PW
from tools import storyboard_storia_pizza as SBP
from tools import storyboard_who_is_alex as SB

FPS = 30
DUR = 96.0
N_F = int(DUR * FPS)
W, H = 360, 640
OUT = SBP.OUT
TMP = os.path.join(OUT, "proof_tmp")
VOCI = os.path.join(SBP.ROOT, "audio", "voice", "storia_pizza")
MIX = os.path.join(OUT, "audio_prova.wav")
CAM, GRUPPI, LUCE = SBP.CAM, SBP.GRUPPI, SBP.LUCE
ease, ease_out, pan, traccia, mix = PW.ease, PW.ease_out, PW.pan, PW.traccia, PW.mix

# ---------------------------------------------------------------- voci: tempi veri
PZ = {p["id"]: p for p in json.load(open(os.path.join(VOCI, "pezzi.json")))["pezzi"]}


def T(i):
    return PZ[i]["inizio"]


def E(i):
    return PZ[i]["fine"]


def parola_t(i, w):
    """Istante (stimato sulle lettere) in cui la battuta i arriva alla parola w."""
    p = PZ[i]
    return p["inizio"] + p["testo"].find(w) / max(1, len(p["testo"])) * (p["fine"] - p["inizio"])


# ---------------------------------------------------------------- camere
def _assi(cam):
    e = np.array(cam["eye"], float)
    fw = np.array(cam["target"], float) - e
    fw /= np.linalg.norm(fw)
    rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt)
    return fw, rt


def sposta(cam, avanti=0.0, destra=0.0, su=0.0, mm=None):
    fw, rt = _assi(cam)
    d = fw * avanti + rt * destra + np.array([0, su, 0])
    return {"eye": list(np.array(cam["eye"], float) + d), "target": list(np.array(cam["target"], float) + d),
            "mm": cam["mm"] if mm is None else mm}


def da_a(a, b, t, t0, dur, fn=ease):
    return SB.lerp_cam(a, b, fn((t - t0) / dur))


def primo_piano(piedi, verso, dist=1.45, h=0.78, mm=32, lato=0.0):
    """Camera sul muso di Alex (piccolo, scala 0,55) in piedi in `piedi`, guardando da `verso` (punto del mondo)."""
    p = np.array(piedi, float)
    d = np.array(verso, float) - p
    d[1] = 0
    d /= np.linalg.norm(d)
    rt = np.cross(d, [0, 1, 0])
    tg = p + np.array([0, h, 0])
    return {"eye": list(tg + d * dist + rt * lato + np.array([0, 0.05, 0])), "target": list(tg), "mm": mm}


# Alex in pizzeria: sempre nello stesso punto (loop), vicino al banco
A1 = SBP.suolo(CAM["P_ZOOM"], 116, 640)
CU_A1 = primo_piano(A1, CAM["P_ZOOM"]["eye"], 2.4, 0.74, 30, lato=-0.2)
CU_A1_IN = primo_piano(A1, CAM["P_ZOOM"]["eye"], 2.05, 0.76, 30, lato=-0.17)
CTA_CAM = primo_piano(A1, CAM["P_ZOOM"]["eye"], 3.7, 0.62, 30, lato=-0.55)     # Alex intero + Spicchio: la domanda
IMPACT_CAM = ({"eye": [0.0, 1.2, 4.4], "target": [0.0, 1.75, 0.0], "mm": 30},
              {"eye": [0.0, 1.25, 3.95], "target": [0.0, 1.75, 0.0], "mm": 30})


# ---------------------------------------------------------------- il piano delle inquadrature
# (inizio, luogo, nome, camera(t)); i whip-pan stanno fra due luoghi diversi
def _shots():
    """Testo v3 (Giulio 15/12): un luogo per capitolo, 2-4 inquadrature lunghe con la camera che scivola piano;
    stacchi veloci solo all'hook, alla battuta "probably fake", all'IMPACT e alla chiusura."""
    c = CAM
    t_cu = E("hook") + 0.1
    t_ga = T("y997") - 0.35
    t_gmed = T("word") - 0.15
    t_tav = T("rent") - 0.15
    t_due = T("worth") - 0.12
    t_vi = T("naples") - 0.35
    t_vmed = T("tomato") - 0.15
    t_vcu = T("moving") - 0.1
    t_pb = T("y1889") - 0.35
    t_pbt = T("esposito") - 0.15
    t_piz = T("colori") - 0.12
    t_carr = T("marg") - 0.15
    t_cl = T("proof") - 0.15
    t_who = T("who") - 0.1
    t_bo = T("bo") - 0.1
    t_on = T("andpine") - 0.35
    t_imp = T("canadian") - 0.05
    t_tab = T("y1962") - 0.1
    t_can = T("brand") - 0.12
    t_forno = T("unesco") - 0.35
    t_banco = T("hands") - 0.15
    t_zoom2 = T("pine") - 0.15
    t_cu2 = T("onpizza") - 0.1
    t_cta = T("cta") - 0.1
    t_cap = T("capisci") - 0.1
    t_out = DUR - 0.9
    G_ALTO = sposta(c["G_WIDE"], -6, 0, 14)
    PB_ALTO = dict(c["PB_WIDE"], target=[0, 26, 340])
    PB_PIZZA = {"eye": [12.0, 1.45, 409.4], "target": [12.75, 0.8, 408.0], "mm": 30}     # la pizza tricolore da vicino
    FORNO_DENTRO = sposta(c["P_FORNO"], 1.3, 0, -0.05)
    lin = lambda u: u                                                   # noqa: E731
    S = [
        (0.0, "pz", "P_ZOOM", lambda t: da_a(c["P_TOT"], c["P_ZOOM"], t, 0.0, 0.55, ease_out)),
        (0.55, "pz", "P_ZOOM", lambda t: c["P_ZOOM"]),
        (t_cu, "pz", "CU_A1", lambda t: da_a(CU_A1, CU_A1_IN, t, t_cu, 0.25)),
        (t_ga, "ga", "G_WIDE", lambda t: da_a(G_ALTO, c["G_WIDE"], t, t_ga, t_gmed - t_ga, ease_out)),
        (t_gmed, "ga", "G_MED_A", lambda t: da_a(sposta(c["G_MED"], -0.3), sposta(c["G_MED"], 0.5), t, t_gmed, t_tav - t_gmed, lin)),
        (t_tav, "ga", "G_TAV", lambda t: da_a(sposta(c["G_TAV"], -0.9), sposta(c["G_TAV"], 0.25), t, t_tav, t_due - t_tav, lin)),
        (t_due, "ga", "G_MED", lambda t: da_a(sposta(c["G_MED"], 0, -0.6), c["G_MED"], t, t_due, 0.4)),
        (t_vi, "vi", "V_WIDE", lambda t: da_a(sposta(c["V_WIDE"], -1.0), sposta(c["V_WIDE"], 0.6), t, t_vi, t_vmed - t_vi, lin)),
        (t_vmed, "vi", "V_MED", lambda t: da_a(sposta(c["V_MED"], -0.5), c["V_MED"], t, t_vmed, t_vcu - t_vmed, lin)),
        (t_vcu, "vi", "V_CLOSE", lambda t: c["V_CLOSE"]),
        (t_pb, "pb", "PB_WIDE", lambda t: da_a(PB_ALTO, c["PB_WIDE"], t, t_pb, 2.0, ease_out)),
        (t_pbt, "pb", "PB_TAV", lambda t: da_a(sposta(c["PB_TAV"], -1.2), sposta(c["PB_TAV"], 0.3), t, t_pbt, t_piz - t_pbt, lin)),
        (t_piz, "pb", "PB_PIZZA", lambda t: da_a(PB_PIZZA, sposta(PB_PIZZA, 0.15), t, t_piz, t_carr - t_piz, lin)),
        (t_carr, "pb", "PB_CARR", lambda t: da_a(sposta(c["PB_CARR"], -0.5), c["PB_CARR"], t, t_carr, t_cl - t_carr, lin)),
        (t_cl, "pb", "PB_CLOSE", lambda t: da_a(sposta(c["PB_CLOSE"], -1.0), c["PB_CLOSE"], t, T("fake") + 0.6, 0.25)),
        (t_who, "pb", "PB_CARR_S", lambda t: c["PB_CARR"]),
        (t_bo, "pb", "PB_CLOSE", lambda t: c["PB_CLOSE"]),
        (t_on, "on", "O_EXT", lambda t: da_a(c["O_EXT"], sposta(c["O_EXT"], 0.7), t, t_on, t_imp - t_on, lin)),
        (t_imp, "on", "IMPACT", lambda t: sposta(c["O_EXT"], 0.7 + 0.8 * (t - t_imp))),
        (t_tab, "on", "O_TAB", lambda t: da_a(sposta(c["O_TAB"], -1.0), c["O_TAB"], t, t_tab, t_can - t_tab, lambda u: ease_out(u / 0.1) * 0.85 + 0.15 * u)),
        (t_can, "on", "O_CAN", lambda t: da_a(sposta(c["O_CAN"], -0.4), c["O_CAN"], t, t_can, t_forno - t_can, lin)),
        (t_forno, "pz", "P_FORNO", lambda t: da_a(FORNO_DENTRO, c["P_FORNO"], t, t_forno, 0.9)),
        (t_banco, "pz", "P_BANCO", lambda t: da_a(c["P_BANCO"], sposta(c["P_BANCO"], 0.35), t, t_banco, t_zoom2 - t_banco, lin)),
        (t_zoom2, "pz", "P_ZOOM", lambda t: c["P_ZOOM"]),
        (t_cu2, "pz", "CU_A1", lambda t: da_a(CU_A1, CU_A1_IN, t, t_cu2, t_cta - t_cu2, lin)),
        (t_cta, "pz", "P_CTA", lambda t: da_a(CTA_CAM, sposta(CTA_CAM, 0.35), t, t_cta, t_cap - t_cta, lin)),
        (t_cap, "pz", "CU_A1", lambda t: CU_A1_IN),
        (t_out, "pz", "P_TOT", lambda t: da_a(CU_A1_IN, c["P_TOT"], t, t_out, DUR - t_out, ease)),
    ]
    return S


SHOTS = _shots()
WHIP, WHIP_ANG, WHIP_BLUR = 0.2, 1.0, 30
TAGLI_WHIP = [s[0] for k, s in enumerate(SHOTS) if k and s[1] != SHOTS[k - 1][1]]


def shot_at(t):
    k = 0
    for j, s in enumerate(SHOTS):
        if s[0] <= t:
            k = j
    return k


def cam_base(t):
    k = shot_at(t)
    s = SHOTS[k]
    return s[1], s[3](t), k


def piano(i):
    """(luogo, camera, scia in px, mossa veloce?, indice dell'inquadratura) del fotogramma i."""
    t = i / FPS
    luogo, cam, k = cam_base(t)
    blur, ang = 0, 0.0
    for Tc in TAGLI_WHIP:
        if Tc - WHIP <= t < Tc:
            u = (t - (Tc - WHIP)) / WHIP
            ang, blur = WHIP_ANG * u * u, WHIP_BLUR * u
        elif Tc <= t < Tc + WHIP:
            u = 1 - (t - Tc) / WHIP
            ang, blur = -WHIP_ANG * u * u, WHIP_BLUR * u
    l2, c2, _ = cam_base(max(0.0, t - 1.0 / FPS))
    passo = np.abs(np.r_[cam["eye"], cam["target"]] - np.r_[c2["eye"], c2["target"]]).max() if l2 == luogo else 1.0
    return luogo, pan(cam, ang), int(round(blur)), bool(blur > 0 or passo > 0.02), k


# ---------------------------------------------------------------- voce: bocche
def bocca(nome):
    with wave.open(os.path.join(VOCI, f"{nome}.wav")) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch).mean(1) / 32768
    hop = sr // FPS
    env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if (i + 1) * hop <= len(x) else 0.0
                    for i in range(N_F)])
    ref = np.percentile(env[env > 1e-4], 90)
    lv = np.where(env < 0.12 * ref, 0, np.where(env < 0.5 * ref, 1, 2))
    lv[1::2] = lv[0::2][:len(lv[1::2])]
    return lv


# ---------------------------------------------------------------- sottotitoli e scritte grandi
SUB = {
    "hook": "So... Italians love *pineapple* on pizza too, right?", "sit": "Sit down. Here's the *real story*.",
    "y997": "Year *997*. Gaeta, a town near Naples.",
    "word": "The oldest written *'pizza'* we know of? It's in a *rent contract*.",
    "rent": "Part of the rent? *Twelve pizzas*, at Christmas and at Easter.",
    "worth": "I was worth a *rent*?!", "tip": "First delivery in history. *No tip.*",
    "naples": "Centuries later, in *Naples*, pizza is cheap street food for the poor.",
    "tomato": "And the *tomato*? It arrived from the *Americas*.", "foreign": "Wait... tomato is a *foreigner*?",
    "moving": "...Moving on.",
    "y1889": "Naples, *1889*. Queen Margherita visits the city.",
    "esposito": "Pizza maker Raffaele Esposito bakes her a pizza like the *Italian flag*:",
    "colori": "red *tomato*, white *mozzarella*, green *basil*.",
    "marg": "The queen loves it. So they call it... *Margherita*.",
    "proof": "The proof? A *thank-you letter* from the royal palace.",
    "fake": "But historians say that letter is probably *fake*.",
    "earlier": "And that pizza existed *decades earlier*.",
    "who": "So who wrote the letter?", "bo": "Booooh.",
    "andpine": "And *pineapple pizza*?", "hawaii": "Not from *Hawaii*. Not from *Italy*. It's...",
    "canadian": "...*CANADIAN.*",
    "y1962": "Canada, *1962*. A Greek-born cook puts *canned pineapple* on a pizza.",
    "brand": "Why 'Hawaiian'? That was the *brand name on the can*.",
    "unesco": "In 2017, *UNESCO* made the art of the Neapolitan pizza maker *world heritage*.",
    "hands": "Not the pizza. *The hands that make it.*", "pine": "So... *pineapple*?", "onpizza": "Pineapple on pizza?",
    "follia": "Pineapple on pizza? *Follia.*", "cta": "And you? Pineapple on pizza... *yes or no*? Tell me in the *comments*.",
    "capisci": "*Capisci?*",
}
ORDINE = [p for p in PZ if PZ[p]["chi"] != "-"]


def sottotitolo(t):
    for j, p in enumerate(ORDINE):
        a = T(p)
        b = T(ORDINE[j + 1]) if j + 1 < len(ORDINE) else DUR - 0.9
        b = min(b, E(p) + 0.9)
        if a <= t < b:
            return SUB[p]
    return None


def _scritte():
    return [(parola_t("hook", "pineapple"), E("hook") + 0.1, "PINEAPPLE?", "gold", 2),
            (T("y997") + 0.15, T("word") - 0.15, "997", "cream", 3),
            (parola_t("word", "pizza"), T("rent") - 0.15, "'PIZZA'", "gold", 3),
            (parola_t("rent", "Twelve"), T("worth") - 0.12, "12 PIZZAS", "gold", 2),
            (parola_t("naples", "Naples"), T("tomato") - 0.15, "NAPLES", "cream", 2),
            (parola_t("tomato", "tomato"), T("moving") - 0.1, "TOMATO", "gold", 2),
            (T("y1889") + 0.1, T("esposito") - 0.15, "1889", "cream", 3),
            (parola_t("marg", "Margherita"), T("proof") - 0.15, "MARGHERITA", "gold", 2),
            (parola_t("fake", "fake"), T("who") - 0.1, "FAKE?", "gold", 3),
            (T("y1962") + 0.05, T("brand") - 0.12, "1962", "cream", 3),
            (parola_t("brand", "brand"), T("unesco") - 0.35, "HAWAIIAN?", "gold", 2),
            (parola_t("unesco", "UNESCO"), T("hands") - 0.15, "UNESCO", "gold", 3),
            (parola_t("hands", "hands"), T("pine") - 0.15, "THE HANDS", "gold", 2)]


SCRITTE = _scritte()


def scritte(fr, t):
    for a, b, txt, stile, sc in SCRITTE:
        if a <= t < b:
            hop = 4 if t - a < 2 / FPS else 2 if t - a < 4 / FPS else 0
            AF.draw(fr, W // 2, 128 - hop, txt, stile, sc, align="center")


# ---------------------------------------------------------------- personaggi
class Impasto:
    """Prop della zampa "presa": ricorda dove stringe; il disco d'impasto si disegna dopo Alex e gira in aria."""

    def __init__(self, t):
        self.t, self.at = t, None

    def __call__(self, F, x, y, k):
        self.at = (x, y, k)

    def disegna(self, F):
        if self.at is None:
            return
        x, y, k = self.at
        p = (self.t * 2.0) % 1.0                             # un lancio per battito (120 BPM)
        alto = 4 * p * (1 - p) * 16 * k
        cy = y - 7 * k - alto
        rx, ry = 15 * k, (3.2 + 1.2 * math.sin(2 * math.pi * p)) * k
        bordo = B.oval(F, x, cy, rx, ry)
        dentro = B.oval(F, x, cy - 0.4 * k, rx * 0.8, ry * 0.65)
        F.rgb[bordo] = (214, 160, 92)
        F.rgb[dentro] = (246, 226, 180)
        for j in range(3):                                   # puntini di farina che girano
            a = 2 * math.pi * (j / 3 + p)
            m = B.oval(F, x + math.cos(a) * rx * 0.55, cy - 0.4 * k + math.sin(a) * ry * 0.4, 1.4 * k, 0.8 * k)
            F.rgb[m & dentro] = (226, 196, 140)
        F.alpha[bordo] = True


def lancio(t):
    """Zampa vicina col disco d'impasto sul palmo (vista 3/4): scende un poco mentre il disco è in aria."""
    p = (t * 2.0) % 1.0
    return M.Arm(40, -70 + 12 * math.sin(math.pi * p), "presa", roll=45)


def alex(fr, piedi, cam, luce, t, f, vista="34", expr="capisci", opz=None, talk=0, scala=None, impasta=False,
         maschera=False, specchio=False, baffi_su=0.0):
    sx, sy, pxm = SB.proietta(cam, piedi)
    if pxm <= 0:
        return (fr, np.zeros((H, W), bool)) if maschera else fr
    k = SB.ALTEZZA_M * pxm / SB.PX_K1 * (SBP.ALEX_SCALA if scala is None else scala)
    x, g = int(round(sx)), int(round(sy))
    fr = fr.copy()
    if not maschera:
        yy, xx = np.ogrid[:H, :W]
        m = ((xx - x) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
        fr[m] = (fr[m].astype(np.float32) * 0.62).astype(np.uint8)
    F = B.Fig(W, H, SB.PAL)
    F.rgb[:] = fr
    o = dict(opz or {})
    o["talk"] = int(talk)
    o["baffi_su"] = baffi_su
    imp = None
    if impasta:
        imp = Impasto(t)
        o["braccio vicino"] = dataclasses.replace(lancio(t), prop=imp)
    AP.draw(F, x, g, k, vista, posa=AA.posa(vista, f, k), expr=expr, opzioni=o, specchio=specchio)
    if imp:
        imp.disegna(F)
    out = LU.grade(F.rgb, F.alpha, luce)
    return (out, F.alpha.copy()) if maschera else out


def spicchio(fr, punto, cam, luce, t, scala=1.0, talk=0, **kw):
    p = (punto[0], punto[1] + 0.03 * math.sin(2 * math.pi * t * 1.0), punto[2])     # vola: su e giù piano
    sx, sy, pxm = SB.proietta(cam, p)
    if pxm <= 0 or scala <= 0.02:
        return fr
    k = SBP.SPICCHIO_M * pxm / SPI.H_TOT * scala
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    SPI.draw(F, int(round(sx)), int(round(sy)), k, talk=talk, **kw)
    return LU.grade(F.rgb, F.alpha, luce)


def npc(fr, nome, piedi, cam, f, corona=False, talk=0):
    sx, sy, pxm = SB.proietta(cam, piedi)
    k = SB.NPC_M * pxm
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    x, g = int(round(sx)), int(round(sy))
    if nome == "parcheggiatore":
        PA.draw(F, x, g, k, lid=N.palpebra(f, "uomo"), talk=talk, hover=round(N.fluttua(f, "uomo") * k / 2.0) / k)
        return F.rgb.copy()
    c = N.draw(F, nome, x, g, k, "davanti", N.palpebra(f, nome), talk, round(N.fluttua(f, nome) * k / 2.0) / k)
    if corona:
        cx, cy = c.x, c.hy - c.hry - 2.2 * k
        mk = NB.poly(F, [(cx - 7 * k, cy + 3 * k), (cx - 7 * k, cy - 2 * k), (cx - 3.5 * k, cy + 0.5 * k), (cx, cy - 4 * k),
                         (cx + 3.5 * k, cy + 0.5 * k), (cx + 7 * k, cy - 2 * k), (cx + 7 * k, cy + 3 * k)])
        NB.layer(F, mk, [(None, "oro", 0.1)], blur=1.5 * k)
    return F.rgb.copy()


def _piedi(plate, px, py, scritta=False, scala=None, vista="34"):
    c = CAM[plate]
    if scala is None:
        py = min(py, 622)
    if scritta:
        py = SBP.sopra(c, LUCE[SBP.GRUPPO[plate]], px, py, "A", dict(vista=vista, scala=scala))
    return SBP.suolo(c, px, py)


def _vola(plate, px, py, dist):
    return SBP.raggio(CAM[plate], px, py, dist)


# posti fissi nel mondo (dai riquadri approvati dello storyboard)
P_SP_FORNO = _vola("P_ZOOM", 178, 300, 3.6)
P_SP_BOCCA = SBP.suolo(CAM["P_ZOOM"], 150, 330, 1.0)                     # dentro la bocca del forno (stima)
P_G_A = _piedi("G_MED", 110, 600, True)
P_G_S = _vola("G_MED", 270, 330, 3.0)
P_G_S_ALTO = _vola("G_MED", 300, -80, 3.0)
P_V_A = _piedi("V_WIDE", 282, 700, True, vista="34")
P_V_N = [("nonna", SBP.suolo(CAM["V_WIDE"], 52, 500)), ("uomo", SBP.suolo(CAM["V_WIDE"], 305, 490))]
P_V_S = _vola("V_MED", 280, 330, 2.6)
P_V_S_GIU = _vola("V_MED", 270, 470, 2.6)
P_V_CU = SBP.suolo(CAM["V_CLOSE"], 180, 640)
P_PB_Q = SBP.suolo(CAM["PB_WIDE"], 180, 470)
P_PB_A = _piedi("PB_TAV", 92, 640, True)
P_PB_P = SBP.suolo(CAM["PB_CARR"], 92, 470)
P_PB_CU = _piedi("PB_CLOSE", 150, 740, True, vista="davanti")
P_PB_S = _vola("PB_CARR", 232, 300, 4.2)
P_PB_S_GIU = _vola("PB_CARR", 232, 380, 4.2)
P_O_A = _piedi("O_EXT", 104, 575)
P_O_S = _vola("O_EXT", 288, 330, 3.6)
P_F_A = _piedi("P_FORNO", 290, 730, True, scala=1.0)
P_BANCO_A = _piedi("P_BANCO", 150, 610, True)
P_SP_CTA = SBP.raggio(CTA_CAM, 270, 300, 3.2)
P_SP_ALTO = (_vola("P_ZOOM", 250, -60, 2.6), _vola("P_ZOOM", 250, 150, 2.6))

TA, TA34 = M.Arm(28, -20, "aperta", wrist=-40), M.Arm(30, -22, "aperta", wrist=-40, roll=45)
TA34_L = M.Arm(-8, -10, "aperta", wrist=-30, roll=-45)
PALMO34 = M.Arm(-30, -48, "palmo", roll=45)
INDICA34 = M.Arm(150, 12, "indica", roll=45)
PUGNO34 = M.Arm(-8, -128, "pugno", front=True)
INDICA = M.Arm(-4, -4, "indica")
FIANCO, RIPOSO = M.FIANCO, M.RIPOSO
NEAR, FAR = M.NEAR_RIPOSO, M.FAR_RIPOSO


def braccia(keys, t):
    """keys = [(t, {braccio: Arm})]: ogni braccio passa morbido da una posa all'altra."""
    nomi = sorted({n for _, d in keys for n in d})
    out = {}
    for n in nomi:
        kk = [(tt, d[n]) for tt, d in keys if n in d]
        out[n] = traccia(kk, t)
    return out


def tra(t, a, b):
    return a <= t < b


def entra(da, a, t, t0, dur=0.4):
    """Spicchio che sbuca: punto da `da` ad `a` (mondo) e scala che cresce, in `dur` secondi da t0."""
    u = ease_out((t - t0) / dur)
    return tuple(np.array(da) + (np.array(a) - np.array(da)) * u), 0.3 + 0.7 * u


def personaggi(fr, t, f, k, cam, ta, ts, luce):
    nome = SHOTS[k][2]
    t0 = SHOTS[k][0]
    if nome in ("P_ZOOM", "CU_A1", "P_TOT") and t < 9:                     # pizzeria, l'inizio
        shock = tra(t, E("hook") + 0.1, T("sit"))
        baffi = ease((t - (E("hook") + 0.12)) / 0.12) * (1 - ease((t - (T("sit") + 0.1)) / 0.2))
        if nome == "CU_A1":
            expr = "ma che fai" if shock else "odio amo"
            opz = braccia([(t0, {"braccio lontano": FAR}), (T("sit") + 0.05, {"braccio lontano": TA34_L}),
                           (T("sit") + 1.0, {"braccio lontano": FAR})], t)
            return alex(fr, A1, cam, "giorno", t, f, "34", expr, opz, ta, impasta=not shock and t < T("sit"), baffi_su=baffi)
        fr = alex(fr, A1, cam, "giorno", t, f, "34", "capisci", {}, 0, impasta=True)
        if t >= 0.6:                                                      # Spicchio sbuca dal forno e vola fuori
            p, sc = entra(P_SP_BOCCA, P_SP_FORNO, t, 0.6, 0.45)
            fr = spicchio(fr, p, cam, "giorno", t, scala=sc, talk=ts, pose="provoca", expr="furba", ananas=True,
                          vista="davanti")
        return fr
    if nome == "G_MED_A":                                                 # Alex racconta il contratto
        opz = braccia([(t0, {"braccio vicino": NEAR}), (parola_t("word", "pizza") - 0.2, {"braccio vicino": PALMO34}),
                       (E("word") - 0.1, {"braccio vicino": NEAR})], t)
        return alex(fr, P_G_A, cam, "giorno", t, f, "34", "sorriso vero", opz, ta)
    if nome == "G_MED":                                                   # Spicchio arriva volando dall'alto
        opz = braccia([(t0, {"braccio vicino": NEAR}), (T("tip"), {"braccio vicino": PALMO34}),
                       (E("tip") - 0.2, {"braccio vicino": NEAR})], t)
        fr = alex(fr, P_G_A, cam, "giorno", t, f, "34", "capisci" if t > T("tip") else "sorriso vero", opz, ta)
        p, sc = entra(P_G_S_ALTO, P_G_S, t, t0, 0.4)
        return spicchio(fr, p, cam, "giorno", t, scala=sc, talk=ts, pose="aperte" if t < E("worth") + 0.3 else "fianchi",
                        expr="sorpresa" if t < E("worth") + 0.3 else "offesa", vista="34specchio")
    if nome == "V_WIDE":
        for n, p in P_V_N:
            fr = npc(fr, n, p, cam, f)
        opz = braccia([(t0, {"braccio vicino": NEAR, "braccio lontano": FAR}),
                       (parola_t("naples", "Naples"), {"braccio vicino": TA34, "braccio lontano": TA34_L}),
                       (E("naples") - 0.2, {"braccio vicino": NEAR, "braccio lontano": FAR})], t)
        return alex(fr, P_V_A, cam, "giorno", t, f, "34", "sorriso vero", opz, ta)
    if nome == "V_MED":                                                   # Spicchio sbuca da dietro i pomodori
        if t < T("foreign") - 0.25:
            return fr
        p, sc = entra(P_V_S_GIU, P_V_S, t, T("foreign") - 0.25, 0.35)
        return spicchio(fr, p, cam, "giorno", t, scala=sc, talk=ts, pose="indica", expr="sorpresa", vista="34")
    if nome == "V_CLOSE":
        opz = braccia([(t0, {"braccio sinistro": RIPOSO, "braccio destro": RIPOSO}),
                       (t0 + 0.15, {"braccio destro": PUGNO34}), (E("moving"), {"braccio destro": RIPOSO})], t)
        return alex(fr, P_V_CU, cam, "giorno", t, f, "davanti", "odio amo", opz, ta, scala=SBP.ALEX_SCALA)
    if nome == "PB_WIDE":
        return npc(fr, "donna", P_PB_Q, cam, f, corona=True)
    if nome == "PB_TAV":
        opz = braccia([(t0, {"braccio vicino": NEAR, "braccio lontano": FAR}),
                       (T("colori"), {"braccio vicino": TA34, "braccio lontano": TA34_L}),
                       (E("colori"), {"braccio vicino": NEAR, "braccio lontano": FAR})], t)
        return alex(fr, P_PB_A, cam, "tramonto", t, f, "34", "sorriso vero", opz, ta)
    if nome == "PB_CARR":                                                 # il parcheggiatore fa "vieni, vieni"
        return npc(fr, "parcheggiatore", P_PB_P, cam, f, talk=2 if tra(t, t0, t0 + 0.9) else 0)
    if nome == "PB_CLOSE" and t < T("bo") - 0.1:
        opz = braccia([(t0, {"braccio sinistro": RIPOSO, "braccio destro": RIPOSO}),
                       (T("proof") + 0.4, {"braccio destro": INDICA}), (E("proof"), {"braccio destro": RIPOSO}),
                       (parola_t("fake", "fake"), {"braccio sinistro": TA, "braccio destro": TA}),
                       (E("fake") + 0.1, {"braccio sinistro": RIPOSO, "braccio destro": RIPOSO})], t)
        expr = "ma che fai" if tra(t, T("fake"), E("earlier")) else "capisci"
        return alex(fr, P_PB_CU, cam, "tramonto", t, f, "davanti", expr, opz, ta)
    if nome == "PB_CARR_S":
        fr = npc(fr, "parcheggiatore", P_PB_P, cam, f)
        p, sc = entra(P_PB_S_GIU, P_PB_S, t, t0, 0.35)
        return spicchio(fr, p, cam, "tramonto", t, scala=sc, talk=ts, pose="aperte", expr="sorpresa", vista="davanti")
    if nome == "PB_CLOSE":                                                # "Booooh": alzata di spalle
        opz = braccia([(t0, {"braccio sinistro": RIPOSO, "braccio destro": RIPOSO}),
                       (T("bo"), {"braccio sinistro": TA, "braccio destro": TA})], t)
        return alex(fr, P_PB_CU, cam, "tramonto", t, f, "davanti", "odio amo", opz, ta)
    if nome == "O_EXT":
        opz = braccia([(t0, {"braccio vicino": NEAR}), (T("hawaii") + 0.4, {"braccio vicino": INDICA34})], t)
        fr = alex(fr, P_O_A, cam, "tramonto", t, f, "34", "capisci", opz, ta)
        return spicchio(fr, P_O_S, cam, "tramonto", t, talk=ts, pose="provoca", expr="furba", vista="34specchio", ananas=True)
    if nome == "P_FORNO":
        opz = braccia([(t0, {"braccio vicino": NEAR}), (parola_t("unesco", "UNESCO"), {"braccio vicino": PUGNO34})], t)
        return alex(fr, P_F_A, cam, "giorno", t, f, "34", "sorriso vero", opz, ta, scala=1.0, specchio=True)
    if nome == "P_BANCO":
        return alex(fr, P_BANCO_A, cam, "giorno", t, f, "34", "sorriso vero", {}, ta, impasta=True)
    if nome == "P_CTA":                                                   # "And you? ... Tell me in the comments."
        tl = parola_t("cta", "Tell")
        opz = braccia([(t0, {"braccio lontano": FAR, "braccio vicino": NEAR}),
                       (t0 + 0.3, {"braccio lontano": TA34_L}), (tl - 0.3, {"braccio lontano": TA34_L, "braccio vicino": NEAR}),
                       (tl, {"braccio lontano": FAR, "braccio vicino": INDICA34})], t)
        fr = alex(fr, A1, cam, "giorno", t, f, "34", "sorriso vero", opz, ta)
        return spicchio(fr, P_SP_CTA, cam, "giorno", t, talk=ts, pose="provoca", expr="furba", ananas=True,
                        vista="34specchio")
    if nome in ("P_ZOOM", "CU_A1", "P_TOT"):                              # la chiusura (e il ritorno al loop)
        if nome == "P_ZOOM":
            fr = alex(fr, A1, cam, "giorno", t, f, "34", "capisci", {}, ta, impasta=True)
            p, sc = entra(*P_SP_ALTO, t, t0, 0.5)
            return spicchio(fr, p, cam, "giorno", t, talk=ts, pose="provoca", expr="furba", ananas=True, vista="34specchio")
        if nome == "CU_A1":
            wink = tra(t, T("capisci") - 0.05, DUR - 0.9)
            expr = "occhiolino" if wink else "odio amo" if t < T("follia") else "capisci"
            opz = braccia([(t0, {"braccio lontano": FAR}), (T("follia"), {"braccio lontano": TA34_L}),
                           (T("capisci"), {"braccio lontano": FAR})], t)
            return alex(fr, A1, cam, "giorno", t, f, "34", expr, opz, ta)
        return alex(fr, A1, cam, "giorno", t, f, "34", "capisci", {}, 0, impasta=True)
    return fr


# ---------------------------------------------------------------- IMPACT "CANADA?!"
T_IMP = (SHOTS[[s[2] for s in SHOTS].index("IMPACT")][0], T("y1962") - 0.1)


def impact(fr, t, f, ta):
    g = PW.verde(fr)
    parti = [("CANADA", "crema"), ("?!", "rosso")]
    sc = next(s for s in (4, 3, 2) if sum(AF.text_mask(x).shape[1] for x, _ in parti) * s + 6 * s <= W - 16)
    PW.parola_impact(g, parti, sc, 176)
    u = (t - T_IMP[0]) / (T_IMP[1] - T_IMP[0])
    cam = SB.lerp_cam(*IMPACT_CAM, ease_out(u))
    opz = {"braccio sinistro": TA, "braccio destro": TA}
    out, m = alex(g, (0.0, 0, 0.0), cam, "giorno", t, f, "davanti", "ma che fai", opz, ta, scala=1.0, maschera=True,
                  baffi_su=1.0)
    PW.outline(out, m, g)
    return out


# ---------------------------------------------------------------- mondo 3D
ZONE = ("pz", "ga", "vi", "pb", "on")


def spec_of(z):
    sky, extra, _ = GRUPPI[z]
    extra = dict(extra)
    w3 = {"place": "storia_pizza", "loop_period": 8, **extra, "shots": [CAM["P_TOT"]],
          "camFrames": [piano(i)[1] for i in range(N_F)]}
    return {"name": f"sp_{z}", "style": "v3", "lang": "en", "bpm": 120, "hud": False, "audio": False, "sky": sky,
            "world3d": w3, "scenes": [{"name": "s", "duration": DUR, "subtitle": [], "events": []}]}


_PIANI = None


def piani():
    global _PIANI
    if _PIANI is None:
        _PIANI = [piano(i) for i in range(N_F)]
    return _PIANI


VERDI = ("#4f9e3a", "#2f6e2a")                     # basilico (Giulio 15/12: "schiariscile"): il verde nella palette


def con_verde(pal):
    """La palette mediana non ha verdi veri (il basilico è piccolo): li mettono al posto dei colori più doppioni."""
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)     # noqa: E731
    pal = list(pal)
    for v in VERDI:
        if v in pal:
            continue
        P = np.array([rgb(c) for c in pal])
        d = np.linalg.norm(P[:, None] - P[None], axis=-1) + np.eye(len(P)) * 1e9
        i = int(np.unravel_index(d.argmin(), d.shape)[0])
        pal[i] = v
    return pal


def palette():
    from engine.web3d import frames
    imgs = []
    for z in ZONE:
        spec = spec_of(z)
        ws, bd = world_spec(spec), sky_backdrop(spec)
        idx = [i for i in range(0, N_F, 15) if piani()[i][0] == z and piani()[i][2] == 0]
        probe = dict(spec, _palette_probe=True)
        for i, raw in zip(idx, frames(ws, [(i / FPS, anim_time(spec, i / FPS)) for i in idx])):
            imgs.append(style_glow(put_sky(raw, bd, i / FPS), probe, noglow_mask(raw, spec)))
    pal = con_verde(median56(np.concatenate(imgs, axis=0)))
    os.makedirs(TMP, exist_ok=True)
    json.dump(pal, open(os.path.join(TMP, "palette.json"), "w"))
    return pal


def disegna(i, fin, ta, ts):
    t = i / FPS
    luogo, cam, blur, _, k = piani()[i]
    fr = fin.copy()
    if SHOTS[k][2] == "IMPACT":
        fr = impact(fr, t, i, ta)
    else:
        fr = personaggi(fr, t, i, k, cam, ta, ts, LUCE[luogo])
    scritte(fr, t)
    if blur:
        fr = hblur(fr, blur)
    SB.sottotitolo(fr, sottotitolo(t))
    SB.firma(fr)
    return fr


def corse(idx):
    out = []
    for i in idx:
        if out and out[-1][-1] == i - 1 and piani()[out[-1][-1]][0] == piani()[i][0]:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def rendi(idx, salva):
    from engine.stabilize import Deflicker
    from engine.web3d import frames
    pal = json.load(open(os.path.join(TMP, "palette.json")))
    ta, ts = bocca("alex"), bocca("spicchio")
    for run in corse(idx):
        z = piani()[run[0]][0]
        spec = dict(spec_of(z), _palette_v3=pal)
        ws, bd = world_spec(spec), sky_backdrop(spec)
        times = [(i / FPS, anim_time(spec, i / FPS)) for i in run]
        stab, kk = Deflicker(), 0

        def emit(raw):
            nonlocal kk
            if raw is None:
                return
            i = run[kk]
            fin = finish_frame(raw, spec, bd, i / FPS)
            salva(i, disegna(i, fin, ta[i], ts[i]))
            kk += 1

        for raw, i in zip(frames(ws, times), run):
            emit(stab.push(raw, None, not piani()[i][3]))
        emit(stab.flush())


def salva_png(i, img):
    Image.fromarray(img).save(os.path.join(TMP, f"{i:04d}.png"))
    if i % 30 == 0:
        print(f"  fotogramma {i}", flush=True)


def monta(nome="proof_storia_pizza"):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    out = os.path.join(OUT, f"{nome}.mp4")
    wav = os.path.join(TMP, "audio.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MIX, "-ar", "48000", wav], check=True)
    wr = VideoWriter(out, FPS, wav, DUR, size=(W, H), scale=3)
    keys = []
    for i in range(N_F):
        img = np.asarray(Image.open(os.path.join(TMP, f"{i:04d}.png")).convert("RGB"))
        wr.write(img)
        if i % 15 == 0 or i == N_F - 1:
            keys.append((i / FPS, img))
    wr.close()
    contact_sheet(keys, os.path.join(OUT, f"{nome}_contact.png"), cols=12,
                  title="The history of pizza - proof (96 s, un fotogramma ogni 0,5 s)")
    print("  scritto", out)
    return out


def monta_pezzo(i0, i1, nome):
    from engine.contact import contact_sheet
    from engine.video import VideoWriter
    out = os.path.join(OUT, f"{nome}.mp4")
    wav = os.path.join(TMP, f"{nome}.wav")
    dur = (i1 - i0) / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{i0 / FPS:.3f}", "-t", f"{dur:.3f}", "-i", MIX, "-ar", "48000",
                    wav], check=True)
    wr = VideoWriter(out, FPS, wav, dur, size=(W, H), scale=3)
    keys = []
    for i in range(i0, i1):
        img = np.asarray(Image.open(os.path.join(TMP, f"{i:04d}.png")).convert("RGB"))
        wr.write(img)
        if (i - i0) % 15 == 0:
            keys.append((i / FPS, img))
    wr.close()
    contact_sheet(keys, os.path.join(OUT, f"{nome}_contact.png"), cols=8,
                  title=f"The history of pizza - {nome} ({i0 / FPS:.1f}-{i1 / FPS:.1f} s, un fotogramma ogni 0,5 s)")
    print("  scritto", out)
    return out


def main(argv):
    os.makedirs(TMP, exist_ok=True)
    if argv and argv[0] == "palette":
        palette()
    elif argv and argv[0] == "parte":
        rendi(range(int(argv[1]), int(argv[2])), salva_png)
    elif argv and argv[0] == "pezzo":                      # un pezzo alla volta (Giulio 15/12): pezzo <da s> <a s> <n>
        a, b, n = float(argv[1]), float(argv[2]), argv[3]
        if not os.path.exists(os.path.join(TMP, "palette.json")):
            palette()
        i0, i1 = int(round(a * FPS)), int(round(b * FPS))
        parti = [(i0 + (i1 - i0) * j // 4, i0 + (i1 - i0) * (j + 1) // 4) for j in range(4)]
        ps = [subprocess.Popen([sys.executable, "-m", "tools.proof_storia_pizza", "parte", str(x), str(y)]) for x, y in parti]
        if any(p.wait() for p in ps):
            raise SystemExit("un pezzo del render non è andato")
        monta_pezzo(i0, i1, f"pezzo_{n}")
    elif argv and argv[0] == "monta":
        monta()
    elif argv and argv[0] == "piano":
        for k, s in enumerate(SHOTS):
            print(f"{k:2d} {s[0]:6.2f} {s[1]} {s[2]}")
    elif argv and argv[0] == "prova":
        if not os.path.exists(os.path.join(TMP, "palette.json")):
            palette()
        idx = [int(round(float(x) * FPS)) for x in argv[1:]]
        rendi(sorted(idx), lambda i, img: Image.fromarray(img).save(os.path.join(OUT, f"prova_{i / FPS:05.2f}.png")))
    else:
        palette()
        n = 4
        parti = [(N_F * j // n, N_F * (j + 1) // n) for j in range(n)]
        ps = [subprocess.Popen([sys.executable, "-m", "tools.proof_storia_pizza", "parte", str(a), str(b)]) for a, b in parti]
        if any(p.wait() for p in ps):
            raise SystemExit("un pezzo del render non è andato")
        monta()


if __name__ == "__main__":
    main(sys.argv[1:])
