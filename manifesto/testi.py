"""Testi animati di Manifesto: le parole si accendono come tubi al neon, a tempo. Livello separato dalla scena.
voce = dict(testo, da, a, y, h=30, x=180, col=2, chiave=3, entra="neon"|"timbro"|"scrivi"|"fisso", passo=.125, glow=11)"""
from functools import lru_cache
import numpy as np
from . import colori
from .base import bayer, disco, sposta
from .font import riga, misure

DIM = 20   # margine attorno al testo per il glow


def _dist(m, R):
    """Distanza (fino a R) dai pixel accesi, in due passate: veloce anche per ogni fotogramma."""
    h, w = m.shape; g = np.where(m, 0., 999.)
    for passo in (1, -1):
        r = range(1, w) if passo == 1 else range(w - 2, -1, -1)
        for x in r: g[:, x] = np.minimum(g[:, x], g[:, x - passo] + 1)
    d = np.full((h, w), 999.)
    for dy in range(-R, R + 1): d = np.minimum(d, np.hypot(sposta(g, dy, 0, 999.), dy))
    return d


@lru_cache(maxsize=600)
def _strato(parole, w, h0, y0, tavolozza):
    """parole = ((testo, h, col, chiave, cx, base, stato, glow, taglio), ...). Torna rgb e alfa della striscia y0..y0+h0."""
    C = colori.TAVOLOZZE[tavolozza].testo; F = np.zeros((h0, w), int); S = np.zeros((h0, w), int); A = np.zeros((h0, w), bool); GR = np.zeros(5)
    for testo, h, col, chiave, cx, base, stato, glow, taglio in parole:
        m, su = riga(testo, h); 
        if taglio < 1: m = m[:, :max(1, int(m.shape[1] * taglio))]
        x = cx if taglio < 1 or cx < 0 else cx - m.shape[1] // 2; y = base - h - su - y0
        if taglio < 1: x = cx - riga(testo, h)[0].shape[1] // 2
        a, b = max(0, y), max(0, x); r = m[a - y:, b - x:][:h0 - a, :w - b]
        if r.size == 0: continue
        z = np.where(r == 1, col, np.where(r == 2, chiave, 0)); q = z > 0; F[a:a + r.shape[0], b:b + r.shape[1]][q] = z[q]; S[a:a + r.shape[0], b:b + r.shape[1]][q] = stato
        meta = np.arange(h0)[:, None] < y + su + h * .5; fascia = np.zeros((h0, w), bool); fascia[a:a + r.shape[0], b:b + r.shape[1]] = q; A |= fascia & meta
        for k in {col, chiave}: GR[k] = max(GR[k], glow)
    B = np.zeros_like(F); SB = np.zeros_like(S)
    for dy, dx in disco(2)[::-1]:
        j, s = sposta(F, dy, dx), sposta(S, dy, dx); q = (j > 0) & (F == 0); B[q] = j[q]; SB[q] = s[q]
    rgb = np.zeros((h0, w, 3)); alfa = np.zeros((h0, w)); tr = bayer(y0 + h0, w)[y0:]
    for k in (4, 2, 1, 3):
        R = int(round(GR[k])); m = ((F == k) & (S > 0)) | ((B == k) & (SB > 0))
        if R < 1 or not m.any(): continue
        d = _dist(m, R); i = np.where((d > 0) & (d <= R), .92 * np.clip(1 - d / (R + 1), 0, 1) ** 1.35, 0); libero = (F == 0) & (B == 0)
        for soglia, c in ((i > tr, C[k]["alone"][1]), (i - .38 > tr * .75, C[k]["alone"][0])): q = libero & soglia; rgb[q] = c; alfa[q] = 1
    for k in (1, 2, 3, 4):
        t = C[k]; bo = t["bordo"][0]
        for z, c in ((A, t["su"][0]), (~A, t["giu"][0])):
            q = (F == k) & z & (S == 1); rgb[q] = c; alfa[q] = t["pieno"]
        q = (F == k) & (S == 2); rgb[q] = t["lampo"][0]; alfa[q] = 1            # lampo dell'accensione
        q = (F == k) & (S == 0); rgb[q] = bo * .55; alfa[q] = .55         # tubo spento
        q = (F == k) & (S == 3); rgb[q] = t["esce"][0]; alfa[q] = 1              # si sta spegnendo
        q = B == k; rgb[q] = bo * np.where(SB[q] == 0, .6, 1)[:, None]; alfa[q] = np.where(SB[q] == 0, .5, 1)
    return rgb, alfa


def _parole(testo):
    """Divide in parole tenendo il colore chiave: '*CAFFÈ SOSPESO*' -> due parole tutte e due chiave."""
    out, k = [], False
    for p in testo.split(" "):
        ini = k; n = p.count("*"); pulita = p.replace("*", "")
        if n == 1: k = not k
        out.append((pulita, ini or n > 0))
    return out


def larghezza(testo, h): return riga(testo, h)[0].shape[1]


def disegna(img, voci, t, fps=30):
    """Disegna sull'immagine nativa (h,w,3 uint8) i testi attivi al tempo t."""
    H, W = img.shape[:2]
    for v in voci:
        if not (v["da"] <= t < v["a"] + (0 if v.get("secco") else .17)): continue      # secco = sparisce di colpo (i numeri di un contatore)
        h = v.get("h", 30); col, chi = v.get("col", 2), v.get("chiave", 3); entra = v.get("entra", "neon"); G = v.get("glow", 11); passo = v.get("passo", .125); base = v["y"] + h
        ps = _parole(v["testo"])
        while True:                                      # se la riga non sta nel fotogramma si rimpicciolisce da sola
            sp = max(2, misure(h)[1] // 2) + max(2, misure(h)[0]); lar = [larghezza(p, h) for p, _ in ps]; tot = sum(lar) + sp * (len(ps) - 1)
            if tot <= W - 2 * v.get("margine", 26) or h <= 10: break         # 26: ai lati i social tagliano
            h -= 1
        x = v.get("x", W // 2); x = x - tot // 2 if v.get("ancora", "c") == "c" else x
        fine = (t - v["a"]) * fps; stato_fine = fine >= 0; L = []
        for i, ((p, k), l) in enumerate(zip(ps, lar)):
            f = round((t - v["da"] - i * passo) * fps); cx = x + l // 2; x += l + sp; hh, st, g, tg, dy = h, 1, G, 1, 0
            if entra == "neon":
                if f < 0: st, g = 0, 0
                elif f < 6: st, g = [(2, G + 5), (0, 0), (2, G + 4), (1, G + 3), (1, G + 2), (1, G + 1)][f]
            elif entra == "timbro":
                if f < 0: continue
                if f < 5: hh = min(round(h * [1.5, 1.28, 1.1, .94, .98][f]), max(h, int(h * (W - 12) / max(1, l)))); st = 2 if f < 3 else 1; g = G + 5 - f; dy = (hh - h) // 2
            elif entra == "scrivi":
                n = f * fps / 30 * v.get("ritmo", 1.2) / max(1, len(p))
                if f <= 0: continue
                tg = min(1, n)
            if stato_fine: st, g = (3, max(0, G - 3 * int(fine + 1))) if fine < 2.5 else (0, 0)
            L.append((p, hh, chi if k else col, chi, cx, base + dy, st, g, tg))
        if not L: continue
        y0 = max(0, v["y"] - DIM - h // 2 - 6); h0 = min(H - y0, h * 2 + 2 * DIM + 12); rgb, a = _strato(tuple(L), W, h0, y0, v.get("tavolozza", colori.ORA.nome)); z = img[y0:y0 + h0]; z[:] = np.round(rgb * a[..., None] + z * (1 - a[..., None])).astype(np.uint8)
    return img
