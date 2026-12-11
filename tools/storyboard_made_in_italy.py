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
        self.loghi = {}
        for k in range(1, 21):
            self.loghi[k] = L.carica(L.trova(k))
        self.ancore = ancore(self, COPERTURA)
        # palette fissa del video: dalla vista intera e da due viste ravvicinate
        campioni = [self.base(*self.vista_regione(k, 2.2))[0] for k in (2, 8, 19)] + [self.base(*self.vista_piena())[0]]
        img = Image.fromarray(np.concatenate(campioni, 0).astype(np.uint8))
        pal = img.quantize(56, method=Image.Quantize.MEDIANCUT).getpalette()[:56 * 3]
        self.P = np.array(pal, np.float32).reshape(-1, 3)

    def vista_piena(self):
        return self.x0, self.y0, self.ppn

    def vista_regione(self, k, zoom=None):
        zoom = zoom or zoom_regione(self, k)
        ppn = self.ppn / zoom
        cx, cy = self.ancore[k]["mx"], self.ancore[k]["my"]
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


COPERTURA = 0.48          # il logo (rettangolo) copre circa il 45-50% della regione
DENTRO = 0.88             # almeno l'88% del rettangolo del logo sta dentro la regione
LOGO_SCHERMO = 120        # larghezza del logo ancorato quando la camera è sulla sua regione (px nativi)
POP = 1.45                # nel pop il logo compare più grande, poi si rimpicciolisce sull'ancora


def ancore(W, copertura, F=3):
    """Per ogni regione: centro e larghezza del logo in coordinate del mosaico (ancorato alla mappa).
    Si cerca il rettangolo più grande con le proporzioni del logo che sta dentro la regione (DENTRO),
    fino a coprire `copertura` dell'area; centro vicino al baricentro."""
    x0, y0, ppn = W.vista_piena()
    p = ppn / F
    R = M.regioni_raster(x0, y0, p, NW * F, NH * F)
    out = {}
    for k in range(1, 21):
        m = R == k
        ys, xs = np.nonzero(m)
        if not len(xs):
            continue
        ya, yb, xa, xb = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        mk = m[ya:yb, xa:xb]
        A = mk.sum()
        I = np.pad(mk.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        a = W.loghi[k]
        r = a.shape[1] / a.shape[0]
        wmax = np.sqrt(copertura * A * r)
        gy, gx = ys.mean() - ya, xs.mean() - xa
        best = None
        hh, ww = mk.shape
        passo = max(1, min(hh, ww) // 40)
        for cy in range(0, hh, passo):
            for cx in range(0, ww, passo):
                if not mk[cy, cx]:
                    continue
                lo, hi = 0.0, wmax
                for _ in range(10):
                    w = (lo + hi) / 2
                    h = w / r
                    y1, y2 = int(round(cy - h / 2)), int(round(cy + h / 2))
                    x1, x2 = int(round(cx - w / 2)), int(round(cx + w / 2))
                    if y1 < 0 or x1 < 0 or y2 > hh or x2 > ww or y2 <= y1 or x2 <= x1:
                        hi = w
                        continue
                    dentro = I[y2, x2] - I[y1, x2] - I[y2, x1] + I[y1, x1]
                    if dentro >= DENTRO * (y2 - y1) * (x2 - x1):
                        lo = w
                    else:
                        hi = w
                d = np.hypot(cy - gy, cx - gx) / max(hh, ww)
                score = lo * (1 - 0.35 * d)
                if best is None or score > best[0]:
                    best = (score, lo, cx, cy)
        _, w, cx, cy = best
        out[k] = dict(mx=x0 + (xa + cx + 0.5) * p, my=y0 + (ya + cy + 0.5) * p, mw=w * p,
                      cop=(w * w / r) / A)
    return out


def zoom_regione(W, k):
    """Zoom della camera sulla regione k: il logo ancorato è largo circa LOGO_SCHERMO px."""
    w_piena = W.ancore[k]["mw"] / W.ppn
    return float(np.clip(LOGO_SCHERMO / max(w_piena, 1e-3), 2.2, 4.5))   # max 4,5x: niente salti di zoom troppo forti


def pop_scala(f):
    """Scala del logo nel fotogramma f della regione (pop al fotogramma 8, grande, poi si ancora)."""
    if f < 8:
        return None
    tab = {8: 0.55, 9: 1.15, 10: 1.55, 11: 1.45}
    if f in tab:
        return tab[f]
    if f <= 15:
        return 1.45
    if f <= 19:
        u = (f - 15) / 4
        u = u * u * (3 - 2 * u)
        return 1.45 + (1.0 - 1.45) * u
    return 1.0


def fase_regione(f):
    if f < 4:
        return f / 8                     # 0 .. 0.375: giallo trasparente
    if f < 8:
        return 0.5 + (f - 4 + 1) / 8     # riempimento a dithering
    return 1.0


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
               loghi_grandi=(), loghi_mini=(), luce=1.0, y_min=100, pop=1.0):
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
            if fase < 0.5:                       # giallo trasparente (come nel riferimento), poi pieno
                al = 0.25 + 0.5 * fase
                img[m] = img[m] * (1 - al) + np.array(ORO[1], np.float32) * al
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
    # loghi (livello separato, fuori dalla palette): ancorati alla mappa, si muovono e scalano con la camera
    x0, y0, ppn = vista
    tutti = [(k, 1.0) for k in loghi_mini] + [(k, pop) for k in loghi_grandi]
    for k, scala in tutti:
        an = W.ancore[k]
        sx, sy = (an["mx"] - x0) / ppn, (an["my"] - y0) / ppn
        a = W.loghi[k]
        r = a.shape[1] / a.shape[0]
        sw = an["mw"] / ppn * scala
        if scala > 1:                        # nel pop: grande ma dentro lo schermo e fuori dalle safe area
            sw = min(sw, NW - 24, (505 - 100) * r)
        if sw < 6:
            continue
        rgbL, mL = L.nativo(a, (int(round(sw)), int(round(sw / r)) + 1))
        h, w = mL.shape
        x, y = int(round(sx - w / 2)), int(round(sy - h / 2))
        if scala > 1:
            x = int(np.clip(x, 12, NW - 12 - w))
            y = int(np.clip(y, 100, 505 - h))
        if x + w <= 0 or y + h <= 0 or x >= NW or y >= NH:
            continue
        # ritaglio ai bordi dello schermo (il logo ancorato può uscire dall'inquadratura)
        xa, ya = max(0, -x), max(0, -y)
        xb, yb = min(w, NW - x), min(h, NH - y)
        sub_rgb, sub_m = rgbL[ya:yb, xa:xb], mL[ya:yb, xa:xb]
        fx, fy = x + xa, y + ya
        if sub_m.shape[0] > 2 and sub_m.shape[1] > 2 and 1 <= fx and fx + sub_m.shape[1] < NW and 1 <= fy and fy + sub_m.shape[0] < NH:
            sotto = img[fy:fy + sub_m.shape[0], fx:fx + sub_m.shape[1]][sub_m].mean(0)   # colore reale sotto il logo
            L.posa(img, fx, fy, sub_rgb, sub_m, tuple(int(c) for c in sotto))
        else:
            sub = img[fy:fy + sub_m.shape[0], fx:fx + sub_m.shape[1]]
            sub[sub_m] = sub_rgb[sub_m]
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
        y0 = max(96, min(t[0] for t in titoli) - 6)
        y1 = max(t[0] + 24 * t[3] for t in titoli) + 4
        img[y0:y1, 4:NW - 4] = HV.NAVY
        HV.box(img, 4, y0, NW - 4, y1)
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
                         loghi_grandi=[k], loghi_mini=range(1, k), pop=pop_scala(12))
        hud(img, sub, contatore=k)
        tt = f"{t:.1f}-{t + dur:.1f}".replace(".", ",")
        out.append(dict(n=k + 2, t=tt, f="REGIONE" + (" + BATTUTA" if battuta else ""),
                        cam=cam, voce=voce, suono=suono, img=img, nome=M.ORDINE[i][1]))
        t += dur
    tutte = range(1, 21)
    out.append(dict(n=23, t="25,0-26,5", f="PAYOFF", cam="Dolly-out alla vista intera (= scena 1)",
                    voce="'How many did you know?'", suono="Accordo pieno",
                    img=hud(fotogramma(W, piena, accese=tutte, loghi_mini=tutte), "How many did you *know*?",
                            titoli=[(102, "HOW MANY DID YOU KNOW?", "gold", 1)], targa=True)))
    out.append(dict(n=24, t="26,5-28,5", f="OPEN LOOP", cam="Ferma, respiro di 1 px",
                    voce="'Comment your score out of twenty.'", suono="Musica",
                    img=hud(fotogramma(W, piena, accese=tutte, loghi_mini=tutte),
                            "Comment your *score* out of 20.",
                            titoli=[(102, "COMMENT YOUR SCORE /20", "gold", 1)], targa=True)))
    # scena 25: a metà del ritorno (loghi e giallo si spengono a dithering, torna il tricolore)
    meta = fotogramma(W, piena, accese=tutte, confini=False, tricolore=0.5,
                      loghi_mini=[k for k in tutte if k % 2 == 0])
    out.append(dict(n=25, t="28,5-30,0", f="RACCORDO LOOP", cam="Ferma",
                    voce="(nessuna voce)", suono="Chiude sulla 1a nota dell'intro",
                    img=hud(meta, "*Made in Italy.*", titoli=[(102, "MADE IN", "cream", 1), (126, "ITALY", "gold", 2)])))
    return out


# ---------------------------------------------------------------- test: copertura e pop
def test_copertura(W, path):
    """Stesse 4 regioni con il logo al 35%, 48% e 60% della regione (ancorato, camera sulla regione)."""
    regioni = [2, 14, 15, 18]
    righe = []
    for cop in (0.35, 0.48, 0.60):
        W.ancore = ancore(W, cop)
        riga = []
        for k in regioni:
            img = fotogramma(W, W.vista_regione(k), accese=[k], loghi_mini=[k])
            hud(img, f"{int(cop * 100)}%  {M.ORDINE[k - 1][1]}")
            riga.append(img)
        righe.append(np.concatenate(riga, 1))
    W.ancore = ancore(W, COPERTURA)
    Image.fromarray(np.kron(np.concatenate(righe, 0), np.ones((2, 2, 1), np.uint8))).save(path)
    print(path)


def striscia_pop(W, k, path):
    """I fotogrammi 0-29 di una regione: giallo trasparente, riempimento, pop grande, ancoraggio."""
    vista = W.vista_regione(k)
    quadri = []
    for f in range(0, 30, 2):
        sc = pop_scala(f)
        img = fotogramma(W, vista, accese=range(1, k), corrente=k, fase=fase_regione(f),
                         loghi_grandi=[k] if sc else [], loghi_mini=range(1, k), pop=sc or 1.0)
        hud(img, f"fotogramma {f}", contatore=k if sc else k - 1)
        quadri.append(img[60:560])
    righe = [np.concatenate(quadri[i:i + 5], 1) for i in range(0, 15, 5)]
    Image.fromarray(np.kron(np.concatenate(righe, 0), np.ones((2, 2, 1), np.uint8))).save(path)
    print(path)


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
                       "inclinazione 10°). Regione: 0-3 giallo trasparente, 4-7 si riempie d'oro, fotogramma 8 pop del logo "
                       "+ nome (voce entro 2 fotogrammi), 20-29 la camera va alla prossima.", (160, 180, 200))
    M.testo(S, 20, 60, "Loghi ANCORATI alla regione (circa 48% della regione), si muovono e scalano con la mappa. Pop: 8-15 grande, 15-19 si ancora. Contatore n/20. "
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
    import sys
    if "test" in sys.argv:
        W = Mondo()
        d = os.path.join(ROOT, "output", "made_in_italy")
        test_copertura(W, os.path.join(d, "test_copertura_loghi.png"))
        striscia_pop(W, 9, os.path.join(d, "test_pop_toscana.png"))
    else:
        main()
