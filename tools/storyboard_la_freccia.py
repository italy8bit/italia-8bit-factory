"""Storyboard di "La freccia, questa sconosciuta" (18/12/2026, PROVA): un fotogramma chiave per inquadratura.

    python3 -m tools.storyboard_la_freccia   -> output/la_freccia/storyboard.png

Tempi da tools/scaletta_freccia.py (voce B2 veloce). Asset approvati: abitacolo v3b, leva, rotonda, SUV v2,
banconota. Grafica come livello separato: sottotitoli dove chi parla si vede, cerchio parlante dove non si vede,
IMPACT sul SUV (4b), frecce + "?" sopra Alex (3d).
"""
from __future__ import annotations

import os
import re
import subprocess

import numpy as np
from PIL import Image, ImageDraw

from characters import banconota as BN
from characters import lupo_luce as LU
from characters import lupo_mani as M
from characters.base import lupo_base_v2 as B
from engine.gfx import arcade_font as AF
from engine.gfx import cerchio_parlante as CER
from engine.gfx import hud_v2 as HV
from engine.world_video import finish_frame, median56, noglow_mask, put_sky, sky_backdrop, style_glow, world_spec
from tools import prova_freccia as PF
from tools import scaletta_freccia as SC
from tools.proof_columbus import profondita
from tools.storyboard_columbus import grafica
from tools.storyboard_who_is_alex import proietta

W, H = 360, 640
OUT = PF.OUT

# camere dell'abitacolo (dal foglio 01 approvato) + primo piano per i "Capisci?"
DUE, ALEX_MB, SPI = (PF.INQ[i][1] for i in range(3))
ALEX_PP = {"eye": [-0.45, 1.48, -1.65], "target": [-0.5, 1.4, 0.3], "mm": 27}
# fuori: rotonda e SUV (dai fogli 03 e 04 approvati)
ROT = {n: (cam, opt) for n, cam, opt in PF.INQ_ROT}
SUV = {n: (cam, opt) for n, cam, opt in PF.INQ_SUV}
FIN = {"eye": [1.6, 1.15, 14.5], "target": [7.5, 0.9, 3.5], "mm": 26}          # dal finestrino di Alex verso il SUV
SUV_X = {"suv": True, "gialla": False, "verdeZ": 60}

# id -> (luogo, camera, opzioni, espressione di Alex, espressione di Spicchio)
SHOT = {
    "1a": ("auto", ALEX_MB, {}, "ma che fai", "neutro"),
    "1b": ("auto", DUE, {}, "sicuro", "sorpresa"),
    "1c": ("auto", SPI, {}, "sicuro", "furba"),
    "1d": ("auto", ALEX_MB, {}, "capisci", "neutro"),
    "2a": ("clip", 1.3, {}, None, None),
    "2b": ("clip", 3.1, {}, None, None),
    "2c": ("auto", SPI, {}, "sicuro", "furba"),
    "2d": ("auto", ALEX_PP, {}, "capisci", "neutro"),
    "3a": ("rot",) + ROT["drone dall'alto"] + (None, None),
    "3b": ("rot",) + ROT["dietro l'auto di Alex"] + (None, None),
    "3c": ("rot",) + ROT["la gialla in rotonda"] + (None, None),
    "3d": ("auto", ALEX_MB, {}, "ma che fai", "neutro"),
    "4a": ("auto", DUE, {}, "sicuro", "furba"),
    "4b": ("rot", SUV["dal basso, di 3/4"][0], dict(SUV_X, **SUV["dal basso, di 3/4"][1]), None, None),
    "4c": ("rot", SUV["cerchio e griglia"][0], dict(SUV_X, **SUV["cerchio e griglia"][1]), None, None),
    "4d": ("rot", SUV["di lato mentre gira"][0], dict(SUV_X, **SUV["di lato mentre gira"][1]), None, None),
    "4e": ("rot", SUV["da dietro, frecce spente"][0], dict(SUV_X, **SUV["da dietro, frecce spente"][1]), None, None),
    "4f": ("auto", SPI, {}, "sicuro", "parla"),
    "4g": ("auto", ALEX_PP, {}, "capisci", "neutro"),
    "5a": ("rot", FIN, dict(SUV_X, suvS=44), None, None),
    "5b": ("rot", SUV["da dietro, frecce spente"][0], dict(SUV_X, suvS=54), None, None),
    "6a": ("auto", DUE, {}, "sicuro", "furba"),
    "6b": ("auto", ALEX_MB, {}, "occhiolino", "neutro"),
}
CHIAVI = ["freccia", "frecce", "rotonda", "suv", "dieci euro", "cinque centimetri", "indicatori di direzione"]


def scritta(testo):
    """Sottotitolo: parolaccia con l'asterisco vero (Bibbia v1.8), parole chiave in arancio."""
    t = re.sub(r"cazzo", "c∗∗∗o", testo)
    for k in CHIAVI:
        t = re.sub(rf"\b({k})\b", r"*\1*", t, count=1, flags=re.I)
    return t


def rot(cam, opt, maschera=False):
    from engine.web3d import frames
    w3 = {"place": "rotonda", "loop_period": 8.0, "cam": cam, "verdeFreccia": "dx"}
    w3.update(opt)
    spec = {"name": "la_freccia_sb", "style": "v3", "lang": "it", "bpm": 120, "hud": False, "audio": False,
            "sky": "giorno", "world3d": w3, "scenes": [{"name": "s", "duration": 1.0, "subtitle": [], "events": []}]}
    ws, bd = world_spec(spec), sky_backdrop(spec)
    raw = next(iter(frames(ws, [(0.25, 0.25)])))
    spec["_palette_v3"] = median56(style_glow(put_sky(raw, bd, 0.25), dict(spec, _palette_probe=True),
                                              noglow_mask(raw, spec)))
    fin = finish_frame(raw, spec, bd, 0.25)
    if not maschera:
        return fin, None
    d = profondita(next(iter(frames(dict(ws, depthPass=True, soloDavanti="suv"), [(0.25, 0.25)]))))
    return fin, d < 290


def clip(t):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", os.path.join(OUT, "02_leva.mp4"),
                        "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    big = np.frombuffer(p.stdout, np.uint8).reshape(1920, 1080, 3)
    return big[1::3, 1::3].copy()


def impact(fr, m):
    """IMPACT MODE (Bibbia 8): fondo verde, "SUV" gigante dietro, il SUV coi suoi colori + outline avorio."""
    from tools.proof_who_is_alex import outline, parola_impact, verde
    out = verde(fr)
    parola_impact(out, [("SUV", "crema")], 7, 190)
    out[m] = fr[m]
    return outline(out, m, None)


def zampa_10(fr):
    """Zampa destra di Alex con la banconota che esce dal finestrino (in primo piano, dal basso a sinistra)."""
    F = B.Fig(W, H, PF.PAL)
    F.rgb[:] = fr
    F.alpha[:] = False
    k = 5.6

    def tiene(F_, x, y, k_):
        BN.draw(F_.rgb, F_.alpha, x + 15 * k_, y - 1 * k_, 26 * k_, -10, numero=True, piega=0.15)
    Wr = (128, 400)
    am = B.tube(F, [(-30, 600), Wr], [7.0 * k, 5.4 * k])[0]
    M.paint_hand(F, Wr, -25, k, 1, "presa", extra_body=am, prop=tiene)
    return LU.grade(F.rgb, F.alpha, "giorno")


def punto_di_domanda(fr, cam):
    """Tre frecce (sinistra, su, destra) + "?" sopra la testa di Alex: livello grafico separato."""
    x, y, _ = proietta(cam, (PF.ALEX[0], 1.95, PF.ALEX[2]))
    im = Image.fromarray(fr)
    d = ImageDraw.Draw(im)
    ar = (0xF4, 0xAA, 0x3C)
    for dx, dy, ang in ((-46, 6, 180), (0, -40, 90), (46, 6, 0)):
        cx, cy = x + dx, y + dy
        v = np.array([[12, 0], [0, -9], [0, -4], [-12, -4], [-12, 4], [0, 4], [0, 9]], float)
        a = np.radians(ang)
        r = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        pts = [tuple(p) for p in (v @ r.T + [cx, cy])]
        d.polygon(pts, fill=ar, outline=(39, 29, 25))
    fr = np.asarray(im).copy()
    q = np.asarray(AF.render("?", "cream", 3).convert("RGBA"))
    x0, y0 = int(x - q.shape[1] / 2), int(y - q.shape[0] / 2 + 4)
    a = q[..., 3:] / 255.0
    reg = fr[y0:y0 + q.shape[0], x0:x0 + q.shape[1]]
    reg[:] = (reg * (1 - a) + q[..., :3] * a).astype(np.uint8)
    return fr


def fotogramma(idd, t, voci):
    luogo, cam, opt, ae, se = SHOT[idd]
    if luogo == "auto":
        fr = PF.fotogramma(cam, dict(opt, alex_expr=ae, spi_expr=se, i=int(t * 30)))
    elif luogo == "clip":
        fr = clip(cam)
    else:
        fr, m = rot(cam, opt, maschera=(idd == "4b"))
        if idd == "4b":
            fr = impact(fr, m)
        if idd == "5a":
            fr = zampa_10(fr)
    if idd == "3d":
        fr = punto_di_domanda(fr, cam)
    # chi parla adesso (o l'ultima battuta dell'inquadratura)
    v = next((v for v in voci if v["inizio"] - 0.1 <= t < v["fine"] + 0.5), None)
    if v is None:
        grafica(fr, "", None)
        return fr
    vis = SC.INQ[idd][3]
    testo = scritta(v["testo"])
    if v["chi"] in vis or idd == "4b":          # [PROPOSTA] dentro l'IMPACT niente cerchio: coprirebbe il SUV
        grafica(fr, testo, None)
    else:
        chi = "alex" if v["chi"] == "A" else "spicchio"
        CER.cerchio(fr, chi, int(t * 30), testo, posto=("alto", "destra") if idd == "5a" else ("basso", "sinistra"))
        grafica(fr, "", None)
    return fr


def main():
    tagli, voci, _ = SC.scaletta()
    fine = [t for t, _ in tagli[1:]] + [SC.DURATA]
    tiles = []
    for (t0, idd), t1 in zip(tagli, fine):
        dentro = [v for v in voci if t0 - 0.01 <= v["inizio"] < t1 - 0.01]
        tk = dentro[0]["inizio"] + min(1.0, dentro[0]["durata"] / 2) if dentro else (t0 + t1) / 2
        if idd == "6b":
            tk = t1 - 0.6                                  # occhiolino finale
        print(idd, round(tk, 2), flush=True)
        fr = fotogramma(idd, tk, voci)
        lab = np.full((26, W, 3), 20, np.uint8)
        HV.text(lab, f"{idd}  {t0:05.2f}-{t1:05.2f}  {SC.INQ[idd][1]}", 4, 3)
        lab2 = np.full((14, W, 3), 20, np.uint8)
        tiles.append(np.concatenate([fr, lab, lab2], axis=0))
    col = 6
    while len(tiles) % col:
        tiles.append(np.full_like(tiles[0], 20))
    righe = [np.concatenate([np.pad(x, ((0, 6), (0, 6), (0, 0)), constant_values=20) for x in tiles[r:r + col]], 1)
             for r in range(0, len(tiles), col)]
    sh = np.concatenate(righe, 0)
    path = os.path.join(OUT, "storyboard.png")
    Image.fromarray(sh).save(path)
    print(path)


if __name__ == "__main__":
    main()
