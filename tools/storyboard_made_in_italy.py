"""STORYBOARD di "Made in Italy, one brand per region" (30 s, verticale, inglese, senza Alex).

Un riquadro per scena (25), alla griglia nativa 360x640, con: mappa approvata (anteprima 2D: nel video la mappa sarà in
three.js con rilievo e inclinazione di circa 10 gradi), regioni dorate con bordo Bayer di 2 px, confini crema, loghi
approvati, sottotitoli e firma (hud_v2), titoli ARCADE, contatore n/20. Sotto ogni riquadro: tempi, funzione, camera,
voce, suono.

Uso: python3 -m tools.storyboard_made_in_italy -> output/made_in_italy/storyboard.png
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image

from engine.gfx import arcade_font as A
from engine.gfx import font
from engine.gfx import hud_v2 as HV
from tools import italia_mappa_sheet as M
from tools import loghi_sheet as L

ROOT = M.ROOT
NW, NH = M.NW, M.NH
ORO = [(254, 232, 120), (252, 200, 66), (246, 160, 52)]   # giallo dorato: luce, corpo, ombra
CREMA = M.CREMA
ZOOM = 2.2
CENTRO_Y = 300            # la regione inquadrata sta a metà tra le due safe area
MINI = (32, 18)           # loghi delle regioni già accese / payoff
VERDE, BIANCO, ROSSO = (0, 146, 70), (244, 245, 240), (206, 43, 55)

# (marca come la dice la voce, battuta o None, durata s, camera, suono)
REG = [
    ("Grivel", None, 1, "Dolly-in finisce su Aosta", "Blip"),
    ("Ferrero", "Yes, the Nutella guys.", 2, "Pan a sud-est", "Blip"),
    ("Armani", None, 1, "Pan a est", "Blip"),
    ("Loacker", None, 1, "Pan a nord-est", "Blip"),
    ("Benetton", None, 1, "Pan a sud", "Blip"),
    ("illy", None, 1, "Pan a est", "Blip"),
    ("Costa", None, 1, "Whip-pan a ovest (0,3 s)", "Whoosh + blip"),
    ("Ferrari", "Everybody, stand up.", 2, "Pan a est + push-in sul logo", "Blip + rombo chiptune"),
    ("Gucci", None, 1, "Pan a sud", "Blip"),
    ("Perugina", None, 1, "Pan a sud-est", "Blip"),
    ("Tod's", None, 1, "Pan a nord-est", "Blip"),
    ("Eni", None, 1, "Pan a sud-ovest", "Blip"),
    ("De Cecco", None, 1, "Pan a est", "Blip"),
    ("La Molisana", None, 1, "Pan a sud-est", "Blip"),
    ("MSC", None, 1, "Pan a sud-ovest", "Blip"),
    ("Natuzzi", None, 1, "Pan a est", "Blip"),
    ("Amaro Lucano", None, 1, "Pan a sud-ovest", "Blip"),
    ("Amaro del Capo", None, 1, "Pan a sud", "Blip"),
    ("Averna", "Third amaro. Dinner never ends.", 2, "Pan a sud-ovest", "Blip + bicchieri chiptune"),
    ("Ichnusa", None, 1, "Pan lungo a ovest sul Tirreno", "Blip"),
]


# ---------------------------------------------------------------- dati (una volta sola)
class Mondo:
    def __init__(self):
        E = M.elevazione()
        self.E = E
        self.col, _ = M.colori_satellite(E)
        self.col_terra, _ = M.colori_satellite(np.maximum(E, 3), terra_ovunque=True)
        self.x0, self.y0, self.ppn = M.vista_intera()
        R = M.regioni_raster(self.x0, self.y0, self.ppn)
        # centro di ogni regione in coordinate del mosaico (dalla vista intera)
        self.centro = {}
        for k, (cx, cy) in M.centroidi(R).items():
            self.centro[k] = (self.x0 + (cx + 0.5) * self.ppn, self.y0 + (cy + 0.5) * self.ppn)
        # palette fissa del video: dalla vista intera e da due viste ravvicinate
        campioni = [self.base(*self.vista_regione(k))[0] for k in (2, 8, 19)] + [self.base(*self.vista_piena())[0]]
        img = Image.fromarray(np.concatenate(campioni, 0).astype(np.uint8))
        pal = img.quantize(56, method=Image.Quantize.MEDIANCUT).getpalette()[:56 * 3]
        self.P = np.array(pal, np.float32).reshape(-1, 3)
        self.loghi = {}
        for k in range(1, 21):
            self.loghi[k] = L.carica(L.trova(k))

    def vista_piena(self):
        return self.x0, self.y0, self.ppn

    def vista_regione(self, k, zoom=ZOOM):
        ppn = self.ppn / zoom
        cx, cy = self.centro[k]
        return cx - NW / 2 * ppn, cy - CENTRO_Y * ppn, ppn

    def base(self, x0, y0, ppn):
        R = M.regioni_raster(x0, y0, ppn)
        rgb = M.ricampiona(self.col, x0, y0, ppn)
        rt = M.ricampiona(self.col_terra, x0, y0, ppn)
        rgb[R > 0] = rt[R > 0]
        terra = (M.ricampiona(self.E, x0, y0, ppn) > 0) | (R > 0)
        est = terra & (R == 0)
        g = rgb.mean(-1, keepdims=True)
        rgb[est] = (rgb * 0.45 + g * 0.55)[est] * 0.62 + np.array((20, 30, 40), np.float32) * 0.38
        return rgb, R

    def quantizza(self, rgb):
        h, w, _ = rgb.shape
        d = np.tile(M.BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None] * 14
        idx = (((rgb + d)[:, :, None, :] - self.P[None, None]) ** 2).sum(-1).argmin(-1)
        return self.P[idx].astype(np.uint8)


def bayer_soglia(h, w):
    return np.tile(M.BAYER4 + 0.5, (h // 4 + 1, w // 4 + 1))[:h, :w]


def interno_bordo(m, r=2):
    """Pixel della regione a meno di r px dal suo bordo."""
    e = m.copy()
    for _ in range(r):
        n = e.copy()
        n[1:] &= e[:-1]; n[:-1] &= e[1:]; n[:, 1:] &= e[:, :-1]; n[:, :-1] &= e[:, 1:]
        e = n
    return m & ~e


# ---------------------------------------------------------------- un fotogramma
def fotogramma(W, vista, accese=(), corrente=None, fase=1.0, confini=True, tricolore=0.0,
               loghi_grandi=(), loghi_mini=(), luce=1.0, y_min=100):
    """vista: (x0, y0, ppn). accese: regioni gialle. corrente: regione che si schiarisce/riempie (fase 0..1).
    tricolore: opacità del tricolore sull'Italia (0..1), che si scioglie a dithering."""
    rgb, R = W.base(*vista)
    img = W.quantizza(rgb).astype(np.float32)
    S = bayer_soglia(NH, NW)
    Lm = M.lum(rgb) / 255 if hasattr(M, "lum") else rgb.mean(-1) / 255
    for k in set(accese) | ({corrente} if corrente else set()):
        m = R == k
        if not m.any():
            continue
        if k == corrente and fase < 1:
            if fase < 0.5:                       # si schiarisce
                img[m] = np.clip(img[m] * (1 + 0.5 * fase), 0, 255)
                continue
            dentro = m & (S < (fase - 0.5) * 2)   # si riempie di giallo a dithering
        else:
            dentro = m
        tono = np.where(Lm > 0.62, 0, np.where(Lm > 0.42, 1, 2))
        oro = np.array(ORO, np.float32)[tono]
        sel = dentro & ~(interno_bordo(m) & (S < 0.5))     # bordo Bayer di 2 px verso il satellite
        img[sel] = oro[sel]
    img = img.astype(np.uint8)
    if tricolore > 0:
        ita = R > 0
        ys, xs = np.nonzero(ita)
        xa, xb = xs.min(), xs.max()
        terzo = (np.arange(NW) - xa) / max(1, xb - xa) * 3
        band = np.clip(terzo.astype(int), 0, 2)
        col = np.array((VERDE, BIANCO, ROSSO), np.float32)[band][None].repeat(NH, 0)
        sel = ita & (S < tricolore)
        img[sel] = (img[sel] * 0.45 + col[sel] * 0.55).astype(np.uint8)
    if confini:
        img[M.bordi(R)] = CREMA
    # loghi (livello separato, fuori dalla palette)
    x0, y0, ppn = vista
    for k, grande in [(k, False) for k in loghi_mini] + [(k, True) for k in loghi_grandi]:
        a = W.loghi[k]
        if not grande:
            rgbL, mL = mini(a)
        else:
            rgbL, mL = L.nativo(a)
        h, w = mL.shape
        cx, cy = W.centro[k]
        sx, sy = (cx - x0) / ppn, (cy - y0) / ppn
        if not (0 <= sx < NW and 0 <= sy < NH):
            continue                       # regione fuori inquadratura: niente logo
        x = int(np.clip(sx - w / 2, 3, NW - 3 - w))
        y = int(np.clip(sy - h / 2, y_min, 505 - h))
        L.posa(img, x, y, rgbL, mL, tuple(int(c) for c in img[min(NH - 1, int(sy)), min(NW - 1, int(sx))]))
    return img


def mini(a):
    keep = (L.LOGO_W, L.LOGO_H)
    L.LOGO_W, L.LOGO_H = MINI
    try:
        return L.nativo(a)
    finally:
        L.LOGO_W, L.LOGO_H = keep


def hud(img, sub=None, contatore=None, titoli=(), targa=False):
    if sub:
        w = HV.measure(sub)
        y0 = int(NH * 0.86)
        HV.box(img, (NW - w) // 2 - 8, y0 - 4, (NW + w) // 2 + 8, y0 + 13)
        HV.text(img, sub, (NW - w) // 2, y0)
    HV.text(img, "@8bititaly", 12, NH - 18)
    if contatore is not None:
        A.draw(img, NW - 8, 100, f"{contatore}/20", "gold", 1, "right")
    if targa and titoli:        # targa blu notte dietro i titoli, sopra i loghi del nord (payoff e open loop)
        y0 = min(t[0] for t in titoli) - 6
        y1 = max(t[0] + 24 * t[3] for t in titoli) + 4
        img[y0:y1, 40:NW - 40] = HV.NAVY
        HV.box(img, 40, y0, NW - 40, y1)
    for (y, t, st, sc) in titoli:
        A.draw(img, NW // 2, y, t, st, sc, "center")
    return img


# ---------------------------------------------------------------- le 25 scene
def scene(W):
    out = []
    piena = W.vista_piena()
    out.append(dict(n=1, t="0,0-1,0", f="HOOK", cam="Ferma, vista intera",
                    voce="'Made in Italy.'", suono="Intro chiptune (120 BPM)",
                    img=hud(fotogramma(W, piena, confini=False, tricolore=1.0), "*Made in Italy.*",
                            titoli=[(102, "MADE IN", "cream", 1), (126, "ITALY", "gold", 2)])))
    # scena 2: a metà del dolly verso Aosta
    a, b = piena, W.vista_regione(1)
    k = 0.45
    mid = tuple(a[i] * (1 - k) + b[i] * k for i in range(2)) + (a[2] * (1 - k) + b[2] * k,)
    out.append(dict(n=2, t="1,0-2,0", f="HOOK", cam="Dolly-in verso nord-ovest",
                    voce="'One brand per region.'", suono="Swoosh",
                    img=hud(fotogramma(W, mid, tricolore=0.4), "One brand per *region*.",
                            titoli=[(102, "MADE IN", "cream", 1)])))
    t = 2.0
    for i, (marca, battuta, dur, cam, suono) in enumerate(REG):
        k = i + 1
        voce = f"'{marca}.'" + (f" '{battuta}'" if battuta else "")
        sub = f"*{marca}*." + (f" {battuta}" if battuta else "")
        vista = W.vista_regione(k)
        img = fotogramma(W, vista, accese=range(1, k), corrente=k, fase=1.0,
                         loghi_grandi=[k], loghi_mini=range(1, k))
        hud(img, sub, contatore=k)
        tt = f"{t:.1f}-{t + dur:.1f}".replace(".", ",")
        out.append(dict(n=k + 2, t=tt, f="REGIONE" + (" + BATTUTA" if battuta else ""),
                        cam=cam, voce=voce, suono=suono, img=img, nome=M.ORDINE[i][1]))
        t += dur
    tutte = range(1, 21)
    out.append(dict(n=23, t="25,0-26,5", f="PAYOFF", cam="Dolly-out alla vista intera (= scena 1)",
                    voce="'How many did you know?'", suono="Accordo pieno",
                    img=hud(fotogramma(W, piena, accese=tutte, loghi_mini=tutte, y_min=156), "How many did you *know*?",
                            titoli=[(102, "HOW MANY DID", "cream", 1), (126, "YOU KNOW?", "gold", 1)], targa=True)))
    out.append(dict(n=24, t="26,5-28,5", f="OPEN LOOP", cam="Ferma, respiro di 1 px",
                    voce="'Comment your score out of twenty.'", suono="Musica",
                    img=hud(fotogramma(W, piena, accese=tutte, loghi_mini=tutte, y_min=156),
                            "Comment your *score* out of 20.",
                            titoli=[(102, "COMMENT YOUR", "cream", 1), (126, "SCORE /20", "gold", 1)], targa=True)))
    # scena 25: a metà del ritorno (loghi e giallo si spengono a dithering, torna il tricolore)
    meta = fotogramma(W, piena, accese=tutte, confini=False, tricolore=0.5,
                      loghi_mini=[k for k in tutte if k % 2 == 0])
    out.append(dict(n=25, t="28,5-30,0", f="RACCORDO LOOP", cam="Ferma",
                    voce="(nessuna voce)", suono="Chiude sulla 1a nota dell'intro",
                    img=hud(meta, "*Made in Italy.*", titoli=[(102, "MADE IN", "cream", 1), (126, "ITALY", "gold", 2)])))
    return out


# ---------------------------------------------------------------- foglio
def scrivi(S, x, y, s, col=(236, 244, 248), scale=1, maxw=None):
    if maxw:
        while font.measure(s, "sans") * scale > maxw and len(s) > 4:
            s = s[:-2] + "…" if "…" not in s else s[:-3] + "…"
    M.testo(S, x, y, s, col, scale)


def main(path=os.path.join(ROOT, "output", "made_in_italy", "storyboard.png")):
    W = Mondo()
    sc = scene(W)
    cols, k = 5, 1
    cw, ch = NW * k + 20, NH * k + 96
    Wt, Ht = cols * cw + 20, ((len(sc) + cols - 1) // cols) * ch + 120
    S = np.full((Ht, Wt, 3), (16, 26, 46), np.uint8)
    M.testo(S, 20, 16, "MADE IN ITALY, ONE BRAND PER REGION - STORYBOARD (30,0 S, 9:16, INGLESE)", scale=2)
    M.testo(S, 20, 44, "Riquadri alla griglia nativa 360x640. Anteprima 2D: nel video la mappa sarà 3D (rilievo, "
                       "inclinazione 10°). Regione: 0-3 si schiarisce, 4-7 si riempie d'oro, fotogramma 8 pop del logo "
                       "+ nome (voce entro 2 fotogrammi), 20-29 la camera va alla prossima.", (160, 180, 200))
    M.testo(S, 20, 60, "Loghi delle regioni già accese: piccoli (32x18) [PROPOSTA]. Contatore n/20 in alto a destra. "
                       "Loop: l'ultimo fotogramma = il primo (tricolore, titolo, nessun logo).", (160, 180, 200))
    M.testo(S, 20, 76, "Musica chiptune 120 BPM: 1 regione = 2 battiti. Voce TTS inglese (2 campioni da scegliere).",
            (160, 180, 200))
    for i, s in enumerate(sc):
        x, y = 20 + (i % cols) * cw, 104 + (i // cols) * ch
        im = s["img"]
        S[y:y + NH, x:x + NW] = im
        ty = y + NH + 6
        titolo = f"{s['n']}. {s['t']} s  {s['f']}" + (f"  ({s['nome']})" if s.get("nome") else "")
        scrivi(S, x, ty, titolo, (244, 170, 60), maxw=NW)
        scrivi(S, x, ty + 16, "CAM: " + s["cam"], maxw=NW)
        scrivi(S, x, ty + 30, "VOCE: " + s["voce"], maxw=NW)
        scrivi(S, x, ty + 44, "SUONO: " + s["suono"], (160, 180, 200), maxw=NW)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(S).save(path)
    # anche i singoli riquadri a 3x (1080x1920) per guardarli bene sull'iPad
    d = os.path.join(os.path.dirname(path), "storyboard_riquadri")
    os.makedirs(d, exist_ok=True)
    for s in sc:
        Image.fromarray(np.kron(s["img"], np.ones((3, 3, 1), np.uint8))).save(os.path.join(d, f"{s['n']:02d}.png"))
    print(path)
    return path


if __name__ == "__main__":
    main()
