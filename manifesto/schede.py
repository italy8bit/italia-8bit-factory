"""Schede di regia: per ogni scena tre fotogrammi, cosa succede, camera, luce, suono e la pianta vista dall'alto con il percorso della camera.
Uso: python3 -m manifesto.schede caffe_sospeso  ->  manifesto/png/regia_<film>_1.png, _2.png
Se le scene hanno "gesti": [[secondo del film, cosa fa], ...] la scheda e' quella larga: un fotogramma per gesto, con il gesto scritto sotto, le camere numerate
nella pianta e un primo foglio _0 con tutto il film in un colpo d'occhio."""
from __future__ import annotations
import argparse, hashlib, json, os
import numpy as np
from PIL import Image, ImageDraw
from .film import caldo, carica, impronta, opzioni, velo, firma, CACHE, QUI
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
    scrivi(I, f"{s['n']}", M, 14, 34, 3, 3, glow=8); scrivi(I, s["titolo"].upper(), M + max(44, larghezza(str(s["n"]), 34) + 16), 20, 24, 2, 1, glow=7); vir = lambda v: f"{round(v, 1):g}".replace(".", ","); scrivi(I, f"DA {vir(s['da'])} A {vir(s['a'])} SECONDI", W - M, 26, 14, 2, 2, "d", glow=0)
    for i, t in enumerate(tempi):
        im = F[i][..., :3].copy(); velo(im, s.get("testi", []), t); scrivi_testi(im, s.get("testi", []), t, 30); velo(im, sottotitoli.veli(voce, s["da"] + t), s["da"] + t) if voce else None; sottotitoli.disegna(im, voce, s["da"] + t, 30); firma(im); x = M + i * 380; I[64:706, x - 1:x + 361] = BLU[4]; I[65:705, x:x + 360] = im
    y0 = 722; mw, mh = 400, H - y0 - M; I[y0 - 1:y0 + mh + 1, W - M - mw - 1:W - M + 1] = BLU[4]; I[y0:y0 + mh, W - M - mw:W - M] = pianta(X[3:], mw, mh, next((x["mappa"] for x in X if "mappa" in x), []))
    y = y0; larg = W - 3 * M - mw - 118
    for nome, k, c in (("SUCCEDE", "succede", 3), ("CAMERA", "camera", 3), ("LUCE", "luce", 3), ("SUONO", "suono", 3)): scrivi(I, nome, M, y + 1, 12, c, c, glow=0, contorno=0); y = max(y + 34, testo(I, s[k], M + 118, y, larg)) + 7
    return I


def fotogramma(s, im, t, voce):
    """Il fotogramma come si vedra' nel film: aria che trema, scritte, firma."""
    im = im[..., :3].copy(); im = caldo(im, t, s["caldo"]) if s.get("caldo") else im; T = s["da"] + t
    velo(im, s.get("testi", []), t); scrivi_testi(im, s.get("testi", []), t, 30); velo(im, sottotitoli.veli(voce, T), T); sottotitoli.disegna(im, voce, T, 30); firma(im); return im


LONTANO = 60                                   # una camera piu' lontana di cosi' sta in un set a parte e non entra nella pianta


def pianta_camere(X, chiavi, w, h, mappa=(), mare=None, anche=()):
    """Vista dall'alto con le camere numerate come i fotogrammi. X = tutta la scena a passi fitti (la strada rossa si interrompe agli stacchi), chiavi = i fotogrammi della scheda.
    mare = la z della riva: allora la pianta e' girata, con il mare sempre a sinistra. anche = chi va segnato pure se la camera non lo vede (per esempio chi fa ombra da fuori campo)."""
    k = 3; gira = mare is not None; pt = lambda v: np.array((v[2], -v[0]) if gira else (v[0], v[2]), float); vic = lambda c: abs(c["pos"][0]) < LONTANO; I3 = lambda c: tuple(int(v) for v in c); cam = [x["camera"] for x in X]; P = [pt(c["pos"]) for c in cam]
    K = [(i + 1, pt(c["pos"]), pt(c["guarda"]), c) for i, c in enumerate(x["camera"] for x in chiavi) if vic(c)]; gente = {}
    for x in X:
        for j, g in enumerate(x["gente"]):
            T0 = g.get("testa", (g["x"], 1.1, g["z"]))
            if g["vis"] and vic(x["camera"]) and abs(g["x"]) < LONTANO and (g["nome"] in anche or any(in_campo(x["camera"], T0[0], T0[2], T0[1] * k0) for k0 in (.3, 1))): gente.setdefault((j, g["nome"]), []).append((pt(T0), pt((np.sin(g["ry"]), 0, np.cos(g["ry"])))))
    lun = lambda v: float(np.hypot(*v)); Q = [p for _n, p, _g, _c in K] + [p + (g - p) / max(1e-6, lun(g - p)) * min(lun(g - p), 2.2) for _n, p, g, _c in K] + [p for l in gente.values() for p, _d in l]; a, b = np.min(Q, 0) - .7, np.max(Q, 0) + .7
    if gira and a[0] - mare < 3.5: a[0] = min(a[0], mare - .9)      # il mare si vede sempre, se e' vicino
    sc = min(w / (b[0] - a[0]), h / (b[1] - a[1]), 90); c0 = (a + b) / 2; T = lambda p: ((w / 2 + (p[0] - c0[0]) * sc) * k, (h / 2 + (p[1] - c0[1]) * sc) * k); im = Image.new("RGB", (w * k, h * k), I3(BLU[2])); D = ImageDraw.Draw(im); area = lambda q: abs(sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4)))
    riva = T((mare, 0))[0] if gira else -1
    if riva > 0: D.rectangle([0, 0, riva, h * k], fill=I3(RAMPE[4][1])); D.line([riva, 0, riva, h * k], fill=I3(RAMPE[2][4]), width=2 * k)
    for f in sorted((f for o in mappa for f in o["pezzi"]), key=lambda f: -area(f["p"])):
        g = area(f["p"]); R0 = RAMPE.get(f["fam"], BLU); q = [T(pt((x, 0, z))) for x, z in f["p"]]
        if g < 12 and abs(f["p"][0][0]) < LONTANO and max(abs(f["p"][0][0] - f["p"][2][0]), abs(f["p"][0][1] - f["p"][2][1])) < 9: D.polygon(q, fill=I3(BLU[3] if g > 3 else R0[1]), outline=I3(BLU[5] if g > 3 else R0[3]))
    for (j, n), l in gente.items():
        for (p, _d), (q, _e) in zip(l[:-1], l[1:]):
            if lun(p - q) < 1.2: D.line([T(p), T(q)], fill=GRIGIO, width=k)
        p, d = l[-1]; x, y = T(p); r = max(6 * k, .2 * sc * k); D.line([x, y, x + d[0] * r * 1.8, y + d[1] * r * 1.8], fill=BIANCO, width=3 * k); D.ellipse([x - r, y - r, x + r, y + r], fill=VERDE if n == "attrice" else ROSSO, outline=BIANCO, width=k)
    for i in range(len(P) - 1):
        if vic(cam[i]) and vic(cam[i + 1]) and lun(P[i + 1] - P[i]) < 1.8: D.line([T(P[i]), T(P[i + 1])], fill=ROSSO, width=3 * k)
    for n, p, g, c in K:
        L = lun(g - p)
        if L < .15: continue
        v = (g - p) / L; fo = np.radians(c["fov"]) / 2 * .62; R = min(2.2, L); D.line([T(p + R * np.array([v[0] * np.cos(s * fo) - v[1] * np.sin(s * fo), v[0] * np.sin(s * fo) + v[1] * np.cos(s * fo)])) if s else T(p) for s in (-1, 0, 1)], fill=GRIGIO, width=k)
    I = np.asarray(im.resize((w, h), Image.LANCZOS)).copy(); messi = []; gruppi = []
    for n, p, g, c in K:                       # camere quasi nello stesso punto: un'etichetta sola
        q = np.array(T(p)) / k; v = next((o for o in gruppi if abs(o[0][1] - q[1]) < 22 and abs(o[0][0] - q[0]) < 26), None)
        if v: v[1].append(n)
        else: gruppi.append([q, [n]])
    for q, N in gruppi:
        s = "-".join(str(n) for n in ([N[0], N[-1]] if len(N) > 2 and N == list(range(N[0], N[-1] + 1)) else N)); m = larghezza(s, 13) / 2 + 5; x, y = float(np.clip(q[0], m + 2, w - m - 2)), float(np.clip(q[1], 12, h - 12)); messi.append((x - m, y - 10, x + m, y + 10)); I[int(y - 10):int(y + 11), int(x - m - 1):int(x + m + 1)] = RAMPE[2][4]; I[int(y - 9):int(y + 10), int(x - m):int(x + m)] = BLU[0]; scrivi(I, s, int(x), int(y - 6), 13, 3, 3, "c", glow=0, contorno=1)
    for (j, n), l in gente.items():
        x, y = np.array(T(l[-1][0])) / k; s = {"attrice": "FIAMMA"}.get(n, n.upper()); m = larghezza(s, 11) / 2 + 4
        for dx, dy in ((0, 13), (0, -25), (m + 12, -6), (-m - 12, -6), (0, 27), (0, -39), (m + 14, 10), (-m - 14, 10), (0, 41), (0, -53)):
            cx, cy = float(np.clip(x + dx, m + 2, w - m - 2)), float(np.clip(y + dy, 3, h - 16)); q = (cx - m, cy - 2, cx + m, cy + 13)
            if all(q[2] < o[0] or q[0] > o[2] or q[3] < o[1] or q[1] > o[3] for o in messi): messi.append(q); scrivi(I, s, int(cx), int(cy), 11, 2, 2, "c", glow=0, contorno=2); break
    if riva / k > 52: scrivi(I, "MARE", 9, 9, 11, 2, 2, glow=0, contorno=2)
    via = [str(i + 1) for i, x in enumerate(chiavi) if not vic(x["camera"])]
    if via: scrivi(I, f"{'-'.join(via)}: SET A PARTE", w - 10, h - 20, 11, 3, 3, "d", glow=0, contorno=2)
    return I


vir = lambda v: f"{v:g}".replace(".", ",")
RL = 1090                                      # altezza della scheda larga


def scheda_larga(s, F, X, chiavi, voce=(), mare=None):
    """Una riga di fotogrammi, uno per gesto, con sotto il secondo e il gesto; poi succede, camera, luce e suono, e la pianta."""
    n = len(s["gesti"]); L = M + n * 380; I = np.zeros((RL, L, 3), np.uint8); I[:] = BLU[1]; scrivi(I, f"{s['n']}", M, 14, 34, 3, 3, glow=8); scrivi(I, s["titolo"].upper(), M + larghezza(str(s["n"]), 34) + 20, 20, 24, 2, 1, glow=7); scrivi(I, f"DA {vir(s['da'])} A {vir(s['a'])} SECONDI", L - M, 26, 14, 2, 2, "d", glow=0)
    for i, (T, g) in enumerate(s["gesti"]):
        x = M + i * 380; I[64:706, x - 1:x + 361] = BLU[4]; I[65:705, x:x + 360] = fotogramma(s, F[i], T - s["da"], voce); scrivi(I, f"{i + 1}", x, 719, 15, 3, 3, glow=0, contorno=0); scrivi(I, f"{vir(round(T, 1))} S", x + 360, 721, 11, 2, 2, "d", glow=0, contorno=0); testo(I, g, x + 24, 718, 268)
    y0 = 808; mw, mh = 520, RL - y0 - M; I[y0 - 1:y0 + mh + 1, L - M - mw - 1:L - M + 1] = BLU[4]; I[y0:y0 + mh, L - M - mw:L - M] = pianta_camere(X, chiavi, mw, mh, next((x["mappa"] for x in X if "mappa" in x), []), mare, s.get("in_pianta", ()))
    y = y0; larg = L - 3 * M - mw - 128
    for nome, k in (("SUCCEDE", "succede"), ("CAMERA", "camera"), ("LUCE", "luce"), ("SUONO", "suono"), ("PROPOSTA", "proposta")):
        if s.get(k): scrivi(I, nome, M, y + 1, 12, 3, 3, glow=0, contorno=0); y = max(y + 26, testo(I, s[k], M + 128, y, larg)) + 9
    return I


def riusa(L, chiavi):
    """Come video.disegna, ma cio' che non e' cambiato si rilegge dalla cartella temporanea: ritoccare i testi delle schede costa pochi secondi."""
    os.makedirs(CACHE, exist_ok=True); via = [os.path.join(CACHE, "scheda_" + hashlib.md5((c + json.dumps(l, sort_keys=True)).encode()).hexdigest()[:16]) for l, c in zip(L, chiavi)]; fare = [i for i, v in enumerate(via) if not os.path.exists(v + ".json")]
    if fare:
        for i, (F, X) in zip(fare, disegna([L[i] for i in fare], processi=4)): np.save(via[i] + ".npy", F); json.dump(X, open(via[i] + ".json", "w"))
    return [(np.load(v + ".npy"), json.load(open(v + ".json"))) for v in via]


def fogli_larghi(nome, f, righe=3):
    """Le schede larghe, tre per foglio, piu' il foglio 0: tutto il film in un colpo d'occhio."""
    L = []; q = 61
    for s in f["scene"]: d = s["a"] - s["da"]; b = dict(file=f["scene_js"], nome=s["nome"], opz=opzioni(f, s)); t0 = s.get("t0", 0) - s["da"]; L += [b | dict(tempi=[t0 + T for T, _g in s["gesti"]]), b | dict(w=36, h=64, dati=True, tempi=[s.get("t0", 0) + float(t) for t in np.linspace(0, d - .01, q)], mappa=True)]
    R = riusa(L, [impronta(f, s) for s in f["scene"] for _ in (0, 1)]); voce = sottotitoli.prepara(f); S = [scheda_larga(s, R[2 * i][0], R[2 * i + 1][1], R[2 * i][1], voce, f.get("mare")) for i, s in enumerate(f["scene"])]; out = []; salva = lambda P, n: (Image.fromarray(P).save(os.path.join(QUI, "png", f"regia_{nome}_{n}.png"), optimize=True), out.append(os.path.join(QUI, "png", f"regia_{nome}_{n}.png")))
    salva(insieme(f, [fotogramma(s, R[2 * i][0][s.get("mostra", 0)], s["gesti"][s.get("mostra", 0)][0] - s["da"], voce) for i, s in enumerate(f["scene"])]), 0)
    for k in range(0, len(S), righe):
        g = 14; Z = S[k:k + righe]; P = np.zeros((len(Z) * (RL + g) - g, max(c.shape[1] for c in Z), 3), np.uint8); P[:] = BLU[0]
        for j, c in enumerate(Z): P[j * (RL + g):j * (RL + g) + RL, :c.shape[1]] = c
        salva(P, k // righe + 1)
    return out


LUCI = {"mattina": ("MATTINA", 4, 5), "mezzogiorno": ("MEZZOGIORNO", 2, 5), "pomeriggio": ("POMERIGGIO", 3, 4), "notte": ("NOTTE", 0, 3)}


def insieme(f, F):
    """Il film in un colpo d'occhio: un fotogramma per scena, la striscia dei 60 secondi (luce, voci, musica) e le regole della regia."""
    col = 6; L = M + col * 380; ri = -(-len(F) // col); H0 = 70 + ri * 712; I = np.zeros((H0 + 560, L, 3), np.uint8); I[:] = BLU[1]; scrivi(I, f["titolo"].upper(), M, 16, 32, 3, 3, glow=9); scrivi(I, f"LA REGIA DI {vir(f['durata'])} SECONDI IN UN COLPO D'OCCHIO", L - M, 28, 14, 2, 2, "d", glow=0)
    for i, (s, im) in enumerate(zip(f["scene"], F)):
        x, y = M + i % col * 380, 70 + i // col * 712; I[y + 29:y + 671, x - 1:x + 361] = BLU[4]; I[y + 30:y + 670, x:x + 360] = im; scrivi(I, str(s["n"]), x, y + 4, 18, 3, 3, glow=0, contorno=0); scrivi(I, s["titolo"].upper(), x + larghezza(str(s["n"]), 18) + 10, y + 6, 14, 2, 2, glow=0, contorno=0); scrivi(I, f"{vir(s['da'])} - {vir(s['a'])}", x + 360, y + 8, 11, 2, 2, "d", glow=0, contorno=0)
    y = H0 + 6; x0 = M + 118; px = (L - M - x0) / f["durata"]; X = lambda t: int(round(x0 + t * px)); prima = None
    for n, k in (("LUCE", 0), ("VOCI", 1), ("MUSICA", 2)): scrivi(I, n, M, y + 10 + k * 46, 12, 3, 3, glow=0, contorno=0)
    for s in f["scene"]:
        a, b = X(s["da"]), X(s["a"]); O = s["ora"] if isinstance(s["ora"], list) else [s["ora"]]
        for i, o in enumerate(O):
            n, fam, tono = LUCI[o]; c = BLU[tono] if fam == 0 else RAMPE[fam][tono]; u, v = a + (b - a) * i // len(O), a + (b - a) * (i + 1) // len(O); I[y:y + 36, u + (i == 0):v - (i == len(O) - 1)] = c
            if o != prima and larghezza(n, 11) < v - u - 6: scrivi(I, n, u + 8, y + 12, 11, 2, 2, glow=0, contorno=2); prima = o
        I[y + 92:y + 128, a + 1:b - 1] = BLU[3]; r = [s["musica"]]
        if larghezza(s["musica"].upper(), 10) > b - a - 8 and ", " in s["musica"]: r = [z.strip() for z in s["musica"].split(", ", 1)]
        for i, z in enumerate(r):
            h = 10
            while larghezza(z.upper(), h) > b - a - 6 and h > 7: h -= 1
            scrivi(I, z.upper(), (a + b) // 2, y + 92 + (13 if len(r) == 1 else 5 + i * 15), h, 2, 2, "c", glow=0, contorno=0)
    I[y + 46:y + 82, x0:X(f["durata"])] = BLU[2]
    for b in f["_voce"]["battute"].values(): a, z = X(b["da"]), X(b["a"]); r = 0 if b["chi"] == "lei" else 18; I[y + 46 + r:y + 64 + r, a:max(a + 2, z)] = VERDE if r == 0 else ROSSO
    scrivi(I, "FIAMMA", x0 - 8, y + 50, 9, 1, 1, "d", glow=0, contorno=0); scrivi(I, "NONNA", x0 - 8, y + 68, 9, 4, 4, "d", glow=0, contorno=0); I[y + 68:y + 78, x0 - 60:x0 - 6][(I[y + 68:y + 78, x0 - 60:x0 - 6] != BLU[1]).any(-1)] = ROSSO
    for t in range(0, int(f["durata"]) + 1, 5): I[y + 132:y + 138, X(t) - 1:X(t) + 1] = GRIGIO; scrivi(I, str(t), min(X(t), L - M - 8), y + 142, 10, 2, 2, "c", glow=0, contorno=0)
    meta = (L - 3 * M) // 2; giu = [y + 184, y + 184]
    for i, (n, k) in enumerate((("L'IDEA", "idea"), ("L'AZZURRO", "codice_colore"), ("SOLE E OMBRA", "sole_ombra"), ("COSE CHE TORNANO", "ritorni"), ("DA VERIFICARE", "fatto"))):
        if i == 4: giu = [max(giu)] * 2
        if f.get(k): x = M + i % 2 * (meta + M); scrivi(I, n, x, giu[i % 2], 13, 3, 3, glow=0, contorno=0); giu[i % 2] = testo(I, f[k], x, giu[i % 2] + 22, meta if i < 4 else L - 2 * M) + 16
    return I[:max(giu) + 8]


def fogli(nome, colonne=2, righe=2):
    f = carica(nome); L, TT = [], []
    if any(s.get("gesti") for s in f["scene"]): return fogli_larghi(nome, f)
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
