"""STORYBOARD di "Come funziona un'azienda italiana" (90 s, verticale, italiano; idea di Andrei, 25/12/2026). PROVA.

Un fotogramma chiave vero (stile V3) per ogni inquadratura: ufficio 3D (`world/places/ufficio.js`), Alex dipendente
2.5D (`characters/alex_ufficio.py`), NPC dell'azienda (`characters/npc_azienda.py`), grafica a parte.
I tempi arrivano dalla voce (`audio/voice/azienda/scaletta.json`, da tools/voce_azienda.py).

    python3 -m tools.storyboard_azienda            -> output/azienda/03_storyboard.png (4 processi)
    python3 -m tools.storyboard_azienda 1a 3b      -> output/azienda/_prova.png, solo quei riquadri
    python3 -m tools.storyboard_azienda animatica  -> output/azienda/04_animatica.mp4 (riquadri + voci, 90 s)
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

from characters import alex_anim as AA
from characters import alex_ufficio as AU
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters import npc_azienda as NA
from characters import npc_base as NB
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.gfx import cerchio_parlante as CER
from engine.gfx import hud_v2 as HV
from engine.web3d import frames
from engine.world_video import finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools.proof_columbus import profondita, zcam
from tools.storyboard_columbus import grafica
from tools.storyboard_who_is_alex import ALTEZZA_M, NPC_M, PX_K1, proietta

W, H = 360, 640
OUT = "output/azienda"
PAL = B.palette("notte", eyes="verde")
SCAL = "audio/voice/azienda/scaletta.json"
ORO_CAPO = ((92, 58, 8), (224, 168, 28))                     # [PROPOSTA] bordo del cerchio parlante del capo: oro


def C(eye, target, mm):
    return {"eye": list(eye), "target": list(target), "mm": mm}


# posti in ufficio (piedi, in metri). SEDUTO: i piedi stanno sotto il pavimento, la scrivania copre le gambe
SEDUTO, INPIEDI, DAVANTI = (0.0, -0.1, -0.75), (0.05, 0.0, -0.75), (0.0, 0.0, 1.0)
TOTALE = C((0.0, 1.72, 4.5), (0.1, 1.42, -2.0), 22)
MEDIO = C((0.2, 1.55, 2.7), (0.2, 1.38, -1.5), 24)
PRIMO = C((0.05, 1.5, 1.55), (0.05, 1.42, -0.8), 25)
FINESTRA = C((-0.3, 1.7, 1.6), (-1.25, 1.5, -4.0), 27)
OROLOGIO = C((0.42, 2.0, -0.7), (0.42, 2.3, -4.4), 24)
DIREZ = C((0.35, 1.75, 4.2), (0.1, 1.45, -2.4), 25)
TIMBRA = C((0.5, 1.6, 2.5), (2.05, 1.32, -1.5), 23)
CAPO_PP = C((0.0, 1.55, 0.35), (0.0, 1.32, -2.0), 28)
# palpebre a mezz'asta, sopracciglia stanche, orecchie basse
STANCO = dict(eyes="open", lid=0.55, look=(0, 0.35), brow=(1, -2.2, 0), brow_r=0, mouth="grumpy", ears=26)
TA_DA, PUGNI, FIANCHI = M.POSES["ta-da"], M.POSES["pugni"], M.POSES["mani sui fianchi"]
SALUTO, INDICA = M.POSES["saluto"], M.POSES["indica"]

# id -> luogo/spec extra, cielo, camera, alex=(piedi, vista, espressione, cose, braccia), npc=[(nome, piedi, vista, talk, severo)],
#       voce = battuta sentita, titoli = [(testo, stile, scala, y)], nota = cosa succede
S = {
    "1a": dict(cam=TOTALE, alex=(SEDUTO, "davanti", "sorriso vero", {"cartellino"}, None),
               npc=[("collega", (-1.75, 0.06, -2.95), "davanti", 0, True), ("figlio", (1.55, 0.0, -3.05), "davanti", 0, True)],
               voce="1a", titoli=[("17:00", "gold", 3, 104)], nota="HOOK: scattano le 17:00, tutti si girano"),
    "1b": dict(cam=MEDIO, alex=(INPIEDI, "davanti", "preoccupato", {"cartellino"}, None),
               npc=[("capo", (1.0, 0, -1.7), "davanti", 2, True)], voce="1b", nota="Il capo gli spunta alle spalle"),
    "1c": dict(cam=C((0.05, 1.85, 4.3), (0.1, 1.5, -2.0), 23), alex=(INPIEDI, "davanti", "ma che fai", {"cartellino"}, TA_DA),
               npc=[("capo", (1.0, 0, -1.8), "davanti", 0, True)], voce="1c",
               titoli=[("COME FUNZIONA", "cream", 1, 104), ("UN'AZIENDA", "gold", 2, 122), ("ITALIANA", "gold", 2, 156)], nota="TITOLO"),
    "2a": dict(extra={"ora": [7, 50]}, sky="alba", luce="alba_mare", cam=TIMBRA, alex=((1.75, 0, -1.05), "34", STANCO, set(), None),
               voce="2a", titoli=[("07:50", "gold", 3, 104), ("GRATIS", "cream", 2, 150)], nota="Alex timbra all'alba, ufficio vuoto"),
    "2b": dict(extra={"ora": [10, 40], "auto": {"x": -2.1, "z": -10.5, "ry": -1.0}}, cam=FINESTRA,
               npc=[("capo", (-0.55, 0, -2.6), "davanti", 0, False)], voce="2b", titoli=[("10:40", "gold", 3, 104)],
               nota="Il titolare arriva col SUV, con calma"),
    "3a": dict(luogo="interni", extra={"room": "salotto"}, cam=C((0.0, 1.5, 2.3), (0.0, 1.1, -3.0), 25), sky="alba", luce="alba_mare",
               alex=((0.0, -0.3, -2.35), "davanti", "preoccupato", {"febbre", "coperta"}, None), voce="3a", cerchio=("alto", "destra"), nota="Il capo telefona: cerchio parlante"),
    "3b": dict(extra={"ora": [8, 0]}, cam=MEDIO, alex=(SEDUTO, "davanti", "preoccupato", {"febbre", "coperta"}, None),
               voce="3b", sub="La salute è importante. Ma basta coprirsi bene.", titoli=[("39 DI FEBBRE", "gold", 1, 108)],
               nota="Al lavoro con 39: plaid, termometro, ghiaccio"),
    "3b2": dict(cam=CAPO_PP, extra={"direzione": True}, npc=[("capo", (0, 0.2, -2.2), "davanti", 0, False)], voce="3b", seppia=True,
                sub="Il titolare ha avuto il raffreddore nell'ottantasette, e non ha mai smesso di lavorare.",
                titoli=[("1987", "cream", 3, 104)], nota="Ricordo eroico in seppia: naso rosso"),
    "3c": dict(extra={"ora": [8, 5]}, cam=MEDIO, alex=(SEDUTO, "davanti", STANCO, {"febbre", "coperta"}, None),
               npc=[("capo", (1.0, 0, -1.7), "davanti", 3, False)], voce="3c", titoli=[("SPIRITO GIUSTO!", "gold", 1, 108)], nota="Il capo è fierissimo"),
    "4a1": dict(extra={"ora": [9, 0], "pianta": 0.0, "carte": 0.0}, cam=TOTALE, alex=(SEDUTO, "davanti", "sorriso vero", {"cartellino"}, None),
                voce="4a", sub="La carriera richiede pazienza.", titoli=[("ANNO 1", "cream", 2, 104), ("1.400 EURO", "gold", 2, 138)], nota="La pianta è un germoglio"),
    "4a2": dict(extra={"ora": [13, 0], "pianta": 0.45, "carte": 0.5}, cam=TOTALE, alex=(SEDUTO, "davanti", "sicuro", {"cartellino"}, None),
                voce="4a", sub="Dopo cinque anni, cento euro in più.", titoli=[("ANNO 5", "cream", 2, 104), ("1.500 EURO", "gold", 2, 138)], nota="Stessa inquadratura: crescono pianta e carte"),
    "4a3": dict(extra={"ora": [18, 30], "pianta": 1.0, "carte": 1.0}, sky="tramonto", luce="tramonto", cam=TOTALE,
                alex=(SEDUTO, "davanti", STANCO, {"cartellino"}, None),
                voce="4a", sub="Dopo venti, forse, responsabile.", titoli=[("ANNO 20", "cream", 2, 104), ("1.800 EURO", "gold", 2, 138)], nota="La pianta è un albero, lui è sempre lì"),
    "4b": dict(extra={"ora": [9, 10], "pianta": 1.0, "carte": 0.3}, cam=C((0.55, 1.65, 3.9), (0.6, 1.4, -2.0), 24),
               alex=(SEDUTO, "davanti", "ma che fai", {"cartellino"}, None),
               npc=[("capo", (1.62, 0, -1.6), "davanti", 0, False), ("figlio", (0.95, 0, -1.5), "davanti", 2, False)],
               voce="4c", titoli=[("RESPONSABILE", "gold", 1, 108)], nota="Il figlio del titolare, arrivato lunedì"),
    "5a": dict(extra={"ora": [16, 55]}, cam=C((0.1, 1.6, 5.0), (0.1, 1.25, -2.0), 20),
               alex=((-0.25, 0, 1.0), "davanti", STANCO, {"cartellino"}, None),
               npc=[("figlio", (1.12, 0, 0.55), "davanti", 0, False), ("collega", (-1.12, 0, 0.75), "davanti", 0, False),
                    ("capo", (0.5, 0, 0.8), "davanti", 3, False)], voce="5a", titoli=[("FAMIGLIA ♥", "gold", 2, 108)],
               nota="Tutti in posa: la foto di famiglia"),
    "5b": dict(extra={"ora": [21, 15], "auto": {"x": -3.6, "z": -13.5, "ry": 2.2}, "carte": 0.9}, sky="notte", luce="notte", cam=C((-0.55, 1.75, -0.15), (-1.35, 1.5, -4.4), 21),
               alex=((-0.62, 0, -2.95), "34dietro", "sicuro", {"cartellino"}, None), voce="5b",
               titoli=[("21:15", "gold", 3, 104)], nota="Lui resta, il SUV se ne va"),
    "6b": dict(cam=CAPO_PP, extra={"direzione": True, "ora": [10, 0]}, npc=[("capo", (0, 0.2, -2.2), "davanti", 2, False)], voce="6b",
               titoli=[("= TI PAGHERÒ", "cream", 1, 100), ("POCO", "gold", 2, 120)], nota="TRADUTTORE 1: il capo parla, sotto esce la verità"),
    "6c": dict(cam=C((0.45, 1.45, 0.1), (0.0, 1.34, -2.2), 30), extra={"direzione": True}, npc=[("capo", (0, 0.2, -2.2), "davanti", 1, False)], voce="6c",
               titoli=[("= NON", "cream", 1, 100), ("SUCCEDERÀ", "gold", 2, 120)], nota="TRADUTTORE 2"),
    "6d": dict(cam=C((0.62, 1.55, 0.95), (0.42, 1.08, -2.0), 26), extra={"direzione": True}, npc=[("capo", (0, 0.2, -2.2), "davanti", 3, False)], voce="6d",
               titoli=[("= IO HO", "cream", 1, 100), ("LO YACHT", "gold", 2, 120)], nota="TRADUTTORE 3: accanto c'è il modellino"),
    "7b": dict(extra={"direzione": True}, cam=DIREZ, alex=((-0.62, 0, 0.35), "34dietro", "sicuro", {"cartellino"}, None),
               npc=[("capo", (0.05, 0.25, -2.2), "davanti", 3, True)], voce="7b", titoli=[("AGOSTO?!", "gold", 2, 108)],
               nota="Le ferie: anche il padre nel quadro lo fissa"),
    "8a": dict(extra={"ora": [7, 20], "pianta": 0.0}, sky="alba", cam=C((-1.2, 1.55, 1.1), (-1.7, 1.3, -3.0), 25),
               npc=[("collega", (-1.75, 0, -2.95), "davanti", 0, False)], voce="8a", titoli=[("07:20", "gold", 3, 104)],
               nota="Il collega modello: scrivania perfetta, già lì"),
    "8b": dict(extra={"ora": [17, 0]}, cam=C((0.25, 1.65, 4.9), (0.3, 1.4, -2.0), 24),
               alex=((0.8, 0, 0.75), "profilo", "sicuro", {"cartellino"}, None),
               npc=[("collega", (0.0, 0.05, -0.95), "davanti", 3, True)], voce="8b", titoli=[("TRADITORE!", "gold", 2, 108)], nota="Alex esce puntuale"),
    "9a": dict(extra={"ora": [11, 0]}, cam=PRIMO, alex=(INPIEDI, "davanti", "determinato", {"lettera", "cartellino"}, None),
               voce="9a", titoli=[("MI DIMETTO", "gold", 2, 108)], nota="La lettera"),
    "9b": dict(extra={"direzione": True}, cam=CAPO_PP, npc=[("capo", (0, 0.2, -2.2), "davanti", 3, True)], voce="9b", nota="Il capo non ci crede"),
    "10a": dict(luogo="piazzetta", extra={}, sky="giorno", cam=C((7.5, 1.75, 8.4), (7.5, 1.35, 2.4), 25),
                alex=((7.5, 0, 3.6), "davanti", "sorriso vero", set(), TA_DA), voce="10a", titoli=[("LIBERO!", "gold", 2, 108)],
                nota="Fuori, al sole: finalmente libero (piazzetta approvata)"),
    "10b": dict(cam=MEDIO, extra={"ora": [16, 59]}, alex=(SEDUTO, "davanti", "ma che fai", {"cartellino"}, None),
                npc=[("capo2", (1.0, 0, -1.7), "davanti", 3, False)], voce="10b", titoli=[("AZIENDA NUOVA", "gold", 1, 108)],
                nota="Lavoro nuovo: stesso ufficio, cambia solo la cravatta"),
    "10c": dict(cam=TOTALE, extra={"ora": [16, 59]}, alex=(SEDUTO, "davanti", "occhiolino", {"cartellino"}, None),
                npc=[("collega", (-1.75, 0.06, -2.95), "davanti", 0, False), ("figlio", (1.55, 0.0, -3.05), "davanti", 0, False)],
                voce="10c", nota="LOOP: scattano le 17:00, si riparte da 1a"),
}
CHIAVI = ["reato", "in orario", "le cinque", "dieci minuti prima", "Gratis", "quando può", "Trentanove", "raffreddore", "spirito giusto",
          "cento euro", "responsabile", "lunedì", "famiglia", "straordinari non pagati", "traduttore", "fare le ossa", "più avanti",
          "stessa barca", "agosto", "collega modello", "traditore", "voglia di lavorare", "dimetto", "avere una vita", "nobilita"]


def sotto(testo):
    n = 0
    for k in CHIAVI:
        if k in testo and n < 2:
            testo, n = testo.replace(k, f"*{k}*", 1), n + 1
    return testo


def mondo(q):
    cam = q["cam"]
    w3 = {"place": q.get("luogo", "ufficio"), "loop_period": 8, "ritratto": NA.ritratto()}
    w3.update(q.get("extra", {}))
    w3["cam"], w3["shots"] = cam, [cam]                       # interni.js legge shots, ufficio.js cam
    if w3["place"] == "piazzetta":
        w3["camShots"] = [cam]
    spec = {"name": "azienda_sb", "style": "v3", "lang": "it", "bpm": 120, "hud": False, "audio": False, "sky": q.get("sky", "giorno"),
            "world3d": w3, "scenes": [{"name": "s", "duration": 1.0, "subtitle": [], "events": []}]}
    ws, bd, t = world_spec(spec), sky_backdrop(spec), 0.25
    raw = next(iter(frames(ws, [(t, t)])))
    spec["_palette_v3"] = median56(style_glow(put_sky(raw, bd, t), dict(spec, _palette_probe=True), noglow_mask(raw, spec)))
    depth = profondita(next(iter(frames(dict(ws, depthPass=True), [(t, t)]))))
    return finish_frame(raw, spec, bd, t).copy(), depth


def personaggi(fr, depth, q):
    cam = q["cam"]
    chi = [("npc", n[1][2], n) for n in q.get("npc", [])] + ([("alex", q["alex"][0][2], q["alex"])] if q.get("alex") else [])
    for tipo, z, d in sorted(chi, key=lambda c: c[1]):         # dal più lontano al più vicino
        piedi = d[1] if tipo == "npc" else d[0]
        sx, sy, pxm = proietta(cam, piedi)
        prima = fr.copy()
        if tipo == "npc":
            F = NB.Fig(W, H)
            F.rgb[:] = fr
            NA.draw(F, d[0], int(round(sx)), int(round(sy)), NPC_M * pxm, d[2], 0, d[3], 0, d[4])
            out, m = F.rgb.copy(), np.any(F.rgb != fr, axis=-1)
        else:
            k = ALTEZZA_M * pxm / PX_K1
            if piedi[1] >= 0:
                yy, xx = np.ogrid[:H, :W]
                om = ((xx - sx) / (30 * k)) ** 2 + ((yy - sy - 1) / (4.5 * k)) ** 2 <= 1
                fr[om & (depth > zcam(cam, piedi) - 0.6)] = (fr[om & (depth > zcam(cam, piedi) - 0.6)] * 0.62).astype(np.uint8)
            F = B.Fig(W, H, PAL)
            F.rgb[:] = fr
            F.alpha[:] = False
            _, vista, expr, cose, br = d
            AU.draw(F, int(round(sx)), int(round(sy)), k, vista, cose, br, posa=AA.posa(vista, 8, k), expr=expr)
            out, m = LU.grade(F.rgb, F.alpha, q.get("luce", "giorno")), F.alpha
        cov = m & (depth < zcam(cam, (piedi[0], 1.0, piedi[2])) - 0.22)    # regola della profondità (Bibbia 2.12)
        out[cov] = prima[cov]
        fr = out
    return fr


def cerchio_capo(fr, testo, nome="capo", posto=("basso", "destra"), i=8, talk=2, severo=False):
    cx, cy = CER.POSTI[posto]
    r = CER.R_SAFE
    dentro = CER.anello(fr, cx, cy, r, "doppio", ORO_CAPO)
    F = NB.Fig(W, H)
    F.rgb[:] = fr
    NA.draw(F, nome, cx, cy + 112, 2.0, "davanti", 0, talk, 0, severo)
    fr[dentro] = F.rgb[dentro]
    if not testo:                                             # solo il volto: le parole stanno nei sottotitoli grandi
        return fr
    x0, y0, _, _ = CER.box_fumetto(testo, cx, cy, r, posto)
    return CER.fumetto(fr, testo, cx, cy, r, "sinistra" if posto[1] == "destra" else "destra", y=y0, bordo=ORO_CAPO[0], x=x0)


def cuore(fr, cx, cy, s=2):
    for r, row in enumerate(("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")):
        for c, v in enumerate(row):
            if v == "1":
                fr[cy + r * s:cy + (r + 1) * s, cx + c * s:cx + (c + 1) * s] = (232, 67, 44)


def fotogramma(idd):
    q = S[idd]
    voci = {r["id"]: r for r in json.load(open(SCAL))["righe"]}
    fr, depth = mondo(q)
    fr = personaggi(fr, depth, q)
    if q.get("seppia"):
        sx, sy, pxm = proietta(cam := q["cam"], q["npc"][0][1])
        k = NPC_M * pxm                                        # naso rosso da raffreddore
        m = NB.oval(NB.Fig(W, H), sx, sy - 45.5 * k, 2.6 * k, 2.0 * k)
        g = fr.astype(np.float32).mean(-1, keepdims=True)
        rosso = fr[m].astype(np.float32) * 0.35 + np.array([226, 60, 44]) * 0.65
        fr = np.clip((0.2 * fr + 0.8 * g) * np.array([1.12, 0.94, 0.7]) + 8, 0, 255).astype(np.uint8)
        fr[m] = rosso.astype(np.uint8)
    testo = sotto(q.get("sub") or voci[q["voce"]]["testo"])
    for t, stile, sc, y in q.get("titoli", []):
        heart = t.endswith(" ♥")
        t = t.replace(" ♥", "")
        AF.draw(fr, 180 - (12 if heart else 0), y, t, stile, sc, "center")
        if heart:
            cuore(fr, 180 + AF.render(t, stile, sc).width // 2 - 6, y + 10, 3)
    if q.get("cerchio"):
        cerchio_capo(fr, testo, posto=q["cerchio"])
        testo = ""
    grafica(fr, testo, None)
    return idd, fr


def tempi():
    """Inizio e fine di ogni inquadratura: la somma fa 90 s esatti."""
    d = json.load(open(SCAL))
    r = {x["id"]: x for x in d["righe"]}
    a4, b4 = r["4a"]["da"], r["4b"]["da"]
    t = {k: r[v["voce"]]["da"] for k, v in S.items()}
    t.update({"3b2": r["3b"]["inizio"] + (r["3b"]["fine"] - r["3b"]["inizio"]) * 0.42, "4a2": a4 + (b4 - a4) * 0.4, "4a3": a4 + (b4 - a4) * 0.7, "4a1": a4, "4b": b4, "6b": r["6a"]["da"], "7b": r["7a"]["da"],
              "9b": r["9b"]["da"], "10a": r["10a"]["da"]})
    ids = list(S)
    return {k: (t[k], t[ids[i + 1]] if i + 1 < len(ids) else d["durata"]) for i, k in enumerate(ids)}


def animatica():
    """I riquadri a tempo con le voci vere (niente musica né movimento): serve a giudicare il ritmo."""
    import subprocess
    tt, fps = tempi(), 30
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "720x1280", "-r", str(fps), "-i", "-",
                          "-i", f"{OUT}/_voce.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=7", "-ar", "48000", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                          "-crf", "18", "-c:a", "aac", "-b:a", "160k", "-t", "90", "-movflags", "+faststart", f"{OUT}/04_animatica.mp4"], stdin=subprocess.PIPE)
    n = 0
    for i, (_, b) in tt.items():
        im = Image.open(f"{OUT}/riquadri/{i}.png")
        dati = im.resize((720, 1280), Image.NEAREST).tobytes()
        while n < round(b * fps):
            p.stdin.write(dati)
            n += 1
    p.stdin.close()
    assert p.wait() == 0 and n == 2700, n
    print(f"{OUT}/04_animatica.mp4", n / fps, "s")


def main(ids):
    tutto = not ids
    ids = ids or list(S)
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        fr = dict(ex.map(fotogramma, ids))
    tt = tempi()
    tiles = []
    for i in ids:
        lab = np.full((30, W, 3), 24, np.uint8)
        HV.text(lab, f"{i}   {tt[i][0]:05.2f} - {tt[i][1]:05.2f} s", 6, 4, col=(244, 170, 60))
        HV.text(lab, S[i]["nota"], 6, 17)
        tiles.append(np.pad(np.concatenate([fr[i], lab]), ((0, 8), (0, 8), (0, 0)), constant_values=24))
        if tutto:
            os.makedirs(f"{OUT}/riquadri", exist_ok=True)
            Image.fromarray(fr[i]).save(f"{OUT}/riquadri/{i}.png")
    col = min(5, len(tiles))
    while len(tiles) % col:
        tiles.append(np.full_like(tiles[0], 24))
    sh = np.concatenate([np.concatenate(tiles[r:r + col], 1) for r in range(0, len(tiles), col)])
    p = f"{OUT}/03_storyboard.png" if tutto else f"{OUT}/_prova.png"
    im = Image.fromarray(sh)
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(p) if tutto else im.save(p)
    print(p, sh.shape)


if __name__ == "__main__":
    animatica() if sys.argv[1:] == ["animatica"] else main(sys.argv[1:])
