"""Schede di regia: per ogni scena tre fotogrammi, cosa succede, camera, luce, suono e la pianta vista dall'alto con il percorso della camera.
Uso: python3 -m manifesto.schede caffe_sospeso  ->  manifesto/png/regia_<film>_1.png, _2.png"""
from __future__ import annotations
import argparse, os
import numpy as np
from PIL import Image, ImageDraw
from .film import carica, opzioni, velo, firma, QUI
from .video import disegna
from .testi import disegna as scrivi_testi, larghezza
from . import colori, sottotitoli
from .font import scrivi
from engine.gfx.font import render_mask, measure
W, H, M = 1160, 1000, 20
BLU = colori.ORA.scala[0]; RAMPE = {k: colori.ORA.scala[k][k == 2:] for k in (1, 2, 3, 4)}
BIANCO, GRIGIO, VERDE, ROSSO, AZZURRO = (tuple(int(v) for v in c) for c in (RAMPE[2][5], RAMPE[2][3], RAMPE[1][4], RAMPE[3][4], RAMPE[4][4]))
NOMI = {"interno": "BANCO", "scooter": "SCOOTER", "vesuvio": "VESUVIO", "macchina": "MACCHINA"}


def tinta_luce(c):
    """Il colore di una lampada nella pianta: verde, rosso, azzurro oppure bianco."""
    r, g, b = c; return VERDE if g > 1.6 * max(r, b) else ROSSO if r > 1.6 * max(g, b) else AZZURRO if b > 1.5 * r else BIANCO


def testo(I, s, x, y, larg, col=BIANCO, k=2, riga=11):
    """Testo normale (minuscole), a capo da solo. Torna la y finale."""
    r, righe = "", []; s = s.replace("«", "'").replace("»", "'").replace("“", "'").replace("”", "'").replace('"', "'").replace("’", "'")
    for p in s.split(" "):
        if measure((r + " " + p).strip(), scale=k) > larg and r: righe.append(r); r = p
        else: r = (r + " " + p).strip()
    for q in righe + [r]:
        m = np.asarray(render_mask(q, scale=k)[0]); h, w = m.shape; z = I[y:y + h, x:x + w]; z[m[:z.shape[0], :z.shape[1]] > 0] = col; y += riga * k
    return y


def in_campo(c, x, z, y=1.0):
    """Vero se una persona in (x, z) si vede dalla camera c (inquadratura verticale 9:16)."""
    P, G = np.array(c["pos"], float), np.array(c["guarda"], float); f = G - P; f /= np.linalg.norm(f) + 1e-9; d = np.array([x, y, z]) - P; q = d @ f
    if q < .3: return False
    a = np.cross(f, (0, 1, 0)); a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-3 else np.array([1., 0, 0]); t = np.tan(np.radians(c["fov"]) / 2) * 1.12
    return abs(d @ np.cross(a, f)) < q * t and abs(d @ a) < q * t * 9 / 16


def pianta(X, w, h, mappa=(), nomi=True, dentro=()):
    """Vista dall'alto: oggetti, persone, luci e strada percorsa dalla camera (freccia = dove guarda). dentro = punti che devono restare in vista."""
    k = 3; cam = [x["camera"] for x in X]; P = np.array([(c["pos"][0], c["pos"][2]) for c in cam]); G = np.array([(c["guarda"][0], c["guarda"][2]) for c in cam]); att = [g for x in X for j, g in enumerate(x["gente"]) if g["vis"] and any(q["gente"][j]["vis"] and in_campo(q["camera"], q["gente"][j]["x"], q["gente"][j]["z"]) for q in X)]; Q = [P] + ([np.array([(g["x"], g["z"]) for g in att])] if att else [])
    d = G - P; L = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; Q.append(P + d / L * np.minimum(L, 3.2)); Q = np.concatenate(Q + ([np.array(dentro, float)] if len(dentro) else [])); a, b = Q.min(0) - .8, Q.max(0) + .8; sc = min(w / (b[0] - a[0]), h / (b[1] - a[1])); c0 = (a + b) / 2; T = lambda x, z: ((w / 2 + (x - c0[0]) * sc) * k, (h / 2 + (z - c0[1]) * sc) * k)
    im = Image.new("RGB", (w * k, h * k), tuple(int(v) for v in BLU[2])); D = ImageDraw.Draw(im)
    for q in range(int(np.floor(c0[0] - w / sc)), int(np.ceil(c0[0] + w / sc)) + 1): D.line([T(q, -99), T(q, 99)], fill=tuple(int(v) for v in BLU[3]), width=1)
    for q in range(int(np.floor(c0[1] - h / sc)), int(np.ceil(c0[1] + h / sc)) + 1): D.line([T(-99, q), T(99, q)], fill=tuple(int(v) for v in BLU[3]), width=1)
    area = lambda q: abs(sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4)))
    for f in sorted((f for o in mappa for f in o["pezzi"]), key=lambda f: -area(f["p"])): R0 = RAMPE.get(f["fam"], BLU); i, j = (1, 3) if f["fam"] in RAMPE else (3, 5); D.polygon([T(*q) for q in f["p"]], fill=tuple(int(v) for v in R0[i]), outline=tuple(int(v) for v in R0[j]))
    for l in X[-1]["luci"]:
        if l["tipo"] == "sole": continue
        x, y = T(l["pos"][0], l["pos"][2]); c = np.array(l["col"]); m = c.max()
        if m < .3: continue
        c = tinta_luce(c / m); r = 5 * k; D.ellipse([x - r, y - r, x + r, y + r], outline=c, width=2 * k)
        for i in range(8): u, v = np.cos(i * np.pi / 4), np.sin(i * np.pi / 4); D.line([x + u * r * 1.4, y + v * r * 1.4, x + u * r * 2.0, y + v * r * 2.0], fill=c, width=k)
    visti = {}; campo = {j for x in X for j, g in enumerate(x["gente"]) if g["vis"] and in_campo(x["camera"], g["x"], g["z"])}
    for i, x in enumerate(X):
        for j, g in enumerate(x["gente"]): g["vis"] and visti.setdefault((j, g["nome"]), []).append((g["x"], g["z"], g["ry"]))
    for (j, n), l in visti.items():
        VE = VERDE if j in campo else tuple(int(v) for v in RAMPE[1][2])      # chi e' fuori campo resta spento
        if len({(round(p[0], 1), round(p[1], 1)) for p in l}) > 1: D.line([T(p[0], p[1]) for p in l], fill=GRIGIO, width=k)
        x, y = T(l[-1][0], l[-1][1]); r = max(6 * k, .22 * sc * k); D.ellipse([x - r, y - r, x + r, y + r], fill=VE, outline=colori.rgb(RAMPE[1][0]), width=k); u, v = np.sin(l[-1][2]), np.cos(l[-1][2]); D.line([x, y, x + u * r * 1.7, y + v * r * 1.7], fill=VE, width=2 * k)
    for i, col in ((0, GRIGIO), (len(X) - 1, BIANCO)):                     # cono di vista: inizio (spento) e fine
        p, v = P[i], (d[i] / L[i]); fo = np.radians(cam[i]["fov"]) / 2 * .62; R = min(2.6, L[i][0]); lati = [p + R * np.array([v[0] * np.cos(s * fo) - v[1] * np.sin(s * fo), v[0] * np.sin(s * fo) + v[1] * np.cos(s * fo)]) for s in (-1, 1)]; D.line([T(*lati[0]), T(*p), T(*lati[1])], fill=col, width=k)
    D.line([T(*p) for p in P], fill=ROSSO, width=3 * k, joint="curve")
    for i in (0, len(X) - 1): x, y = T(*P[i]); r = 4 * k; D.ellipse([x - r, y - r, x + r, y + r], fill=ROSSO if i else colori.rgb(RAMPE[3][0]), outline=BIANCO, width=k)
    if len(P) > 3:
        v = P[-1] - P[-4]; n = np.hypot(*v)
        if n > .02: v = v / n; q = np.array(T(*P[-1])); f = 11 * k; D.polygon([tuple(q + v * f * 1.3), tuple(q + np.array([-v[1], v[0]]) * f * .55), tuple(q - np.array([-v[1], v[0]]) * f * .55)], fill=ROSSO, outline=BIANCO)
    I = np.asarray(im.resize((w, h), Image.LANCZOS)).copy(); punti = {j: tuple(v / k for v in T(l[-1][0], l[-1][1])) for j, l in visti.items()}; messi = [(x - 6, y - 6, x + 6, y + 6) for j, (x, y) in punti.items() if j[0] in campo]
    for (j, n), (x, y) in (punti.items() if nomi else ()):                 # i nomi solo di chi si vede, senza accavallarli
        if j not in campo or not (4 < x < w - 4 and 4 < y < h - 4): continue
        m = larghezza(n.upper(), 10) / 2 + 3
        for dx, dy in ((0, 10), (0, -20), (m + 9, -5), (-m - 9, -5), (0, 22), (0, -32), (m + 9, 8), (-m - 9, 8), (0, 34), (0, -44)):
            cx, cy = float(np.clip(x + dx, m + 2, w - m - 2)), float(np.clip(y + dy, 3, h - 14)); q = (cx - m, cy - 2, cx + m, cy + 12)
            if all(q[2] < o[0] or q[0] > o[2] or q[3] < o[1] or q[1] > o[3] for o in messi): messi.append(q); scrivi(I, n.upper(), int(cx), int(cy), 10, 2, 2, "c", glow=0, contorno=2); break
    return I


def scheda(s, F, X, tempi, voce=()):
    I = np.zeros((H, W, 3), np.uint8); I[:] = BLU[1]; durata = s["a"] - s["da"]
    scrivi(I, f"{s['n']}", M, 14, 34, 3, 3, glow=8); scrivi(I, s["titolo"].upper(), M + 44, 20, 24, 2, 1, glow=7); vir = lambda v: f"{v:g}".replace(".", ","); scrivi(I, f"DA {vir(s['da'])} A {vir(s['a'])} SECONDI", W - M, 26, 14, 2, 2, "d", glow=0)
    for i, t in enumerate(tempi):
        im = F[i][..., :3].copy(); velo(im, s.get("testi", []), t); scrivi_testi(im, s.get("testi", []), t, 30); velo(im, sottotitoli.veli(voce, s["da"] + t), s["da"] + t) if voce else None; sottotitoli.disegna(im, voce, s["da"] + t, 30); firma(im); x = M + i * 380; I[64:706, x - 1:x + 361] = BLU[4]; I[65:705, x:x + 360] = im
    y0 = 722; mw, mh = 400, H - y0 - M; I[y0 - 1:y0 + mh + 1, W - M - mw - 1:W - M + 1] = BLU[4]; I[y0:y0 + mh, W - M - mw:W - M] = pianta(X[3:], mw, mh, next((x["mappa"] for x in X if "mappa" in x), []))
    y = y0; larg = W - 3 * M - mw - 118
    for nome, k, c in (("SUCCEDE", "succede", 3), ("CAMERA", "camera", 3), ("LUCE", "luce", 3), ("SUONO", "suono", 3)): scrivi(I, nome, M, y + 1, 12, c, c, glow=0, contorno=0); y = max(y + 34, testo(I, s[k], M + 118, y, larg)) + 7
    return I


def fogli(nome, colonne=2, righe=2):
    f = carica(nome); L, TT = [], []
    for s in f["scene"]:
        d = s["a"] - s["da"]; tre = [min(d - .05, max(.05, u * d)) for u in s.get("chiave", (.12, .5, .9))]; tutti = tre + list(np.linspace(0, d - .01, 13)); TT.append(tre); L.append(dict(file=f["scene_js"], nome=s["nome"], tempi=[s.get("t0", 0) + t for t in tre], opz=opzioni(f, s), mappa=False)); L.append(dict(file=f["scene_js"], nome=s["nome"], w=36, h=64, tempi=[s.get("t0", 0) + t for t in tutti], opz=opzioni(f, s), mappa=True))
    R = disegna(L, processi=4); voce = sottotitoli.prepara(f); S = [scheda(s, R[2 * i][0], R[2 * i + 1][1], TT[i], voce) for i, s in enumerate(f["scene"])]; out = []; n = colonne * righe; g = 12
    for k in range(0, len(S), n):
        P = np.zeros((-(-len(S[k:k + n]) // colonne) * (H + g) - g, colonne * (W + g) - g, 3), np.uint8); P[:] = BLU[0]
        for j, c in enumerate(S[k:k + n]): y, x = j // colonne * (H + g), j % colonne * (W + g); P[y:y + H, x:x + W] = c
        p = os.path.join(QUI, "png", f"regia_{nome}_{k // n + 1}.png"); Image.fromarray(P).save(p, optimize=True); out.append(p)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("film"); print("\n".join(fogli(ap.parse_args().film)))
