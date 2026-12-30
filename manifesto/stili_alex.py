"""[PROPOSTA] Alex in sei stili di animazione (chiesto da Andrei il 29/12/2026: "proponi alex in vari stili di animazione che non si allontanino dal nostro").
Lo stesso modello e la stessa battuta: cambiano il modo di muoversi (scene/alex.js, scena "stile", z.modo) e il modo di colorare (qui, sui pixel del motore).
Uso: python3 -m manifesto.stili_alex foglio | gira [stili...] | monta | uno <stile>      Esce in output/alex_3d/stili/ (i video non vanno nel repository)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from . import colori
from .font import scrivi
from .prova_alex import QUI, audio
from .video import disegna

W, H, SEC = 540, 640, 9.5
FUORI = QUI.parent / "output" / "alex_3d" / "stili"
# nome: (titolo, fotogrammi al secondo, opzioni della scena, misura)
STILI = {
    "adesso": ("COM'E' ADESSO", 30, dict(modo="fluido", ora="mattina", ricco=1), (W, H)),
    "cartone": ("CARTONE", 30, dict(modo="cartone", ora="mattina", ricco=1), (W, H)),
    "passo": ("PASSO UNO", 12, dict(modo="passo", ora="pomeriggio", ricco=1), (W, H)),
    "stampa": ("MANIFESTO STAMPATO", 12, dict(modo="pose", ora="mattina", ricco=1), (W, H)),
    "pixel": ("PIXEL ARCADE", 10, dict(modo="pose", ora="mattina", ricco=0), (W // 3, H // 3 + 1)),
    "cinema": ("CINEMA", 30, dict(modo="cinema", ora="tramonto", ricco=1, controluce=[1.7, [1.9, 1.05, .55]]), (W, H)),
}
P, F_, NA, BO, FO, GO, LI, DE, OC, IB, I, IC, PU, LU, OR, CU, LA, LR = range(1, 19)      # i materiali di Alex (alex.js, MATERIE)
_c = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)


def grezzo(stile, tempi):
    """I fotogrammi del motore senza colori: per Alex (materiale, luce, luce calda), per il resto le chiavi della tavolozza."""
    _, _, z, (w, h) = STILI[stile]; v = json.loads((QUI / "voci" / "alex_parla.json").read_text())
    return disegna([dict(file="alex", nome="stile", w=w, h=h, tempi=list(tempi), opz=dict(voce=v, da=0) | z)], processi=4, grezzi=True)[0][0]


# ------------------------------------------------------------------ attrezzi
def giu(m, n=1):
    """Allarga una maschera di n pixel (tonda)."""
    q = np.pad(m, n); r = q.copy()
    for y in range(-n, n + 1):
        for x in range(-n, n + 1):
            if x * x + y * y <= n * n + .5: r |= np.roll(q, (y, x), (0, 1))
    return r[n:-n, n:-n]
def sposta(a, dy, dx):
    """Come np.roll, ma cio' che esce da un lato non rientra dall'altro."""
    h, w = a.shape[:2]; y, x = np.clip(np.arange(h) - dy, 0, h - 1), np.clip(np.arange(w) - dx, 0, w - 1); return a[y][:, x]
def dita(a, m, l, lm): return a & np.isin(m, (P, F_, FO)) & (l < lm * .80) & (l >= .02)      # le righe scure fra dita, braccia e pancia: il motore le ha gia', qui diventano tratto
def morbido(a, r):
    """Sfocatura leggera e veloce: tre medie per riga e per colonna. Il bordo si ripete, cosi' un lato non sporca l'altro."""
    a = a.astype(np.float32)
    for asse in (0, 1):
        for _ in range(3):
            q = np.concatenate([np.repeat(a.take([0], asse), r + 1, asse), a, np.repeat(a.take([-1], asse), r, asse)], asse); s = np.cumsum(q, asse, dtype=np.float64); n = a.shape[asse]
            a = ((s.take(range(2 * r + 1, n + 2 * r + 1), asse) - s.take(range(0, n), asse)) / (2 * r + 1)).astype(np.float32)
    return a
def rumore(h, w, seme, passo=1):
    r = np.random.default_rng(seme).normal(0, 1, (h // passo + 2, w // passo + 2)); return np.kron(r, np.ones((passo, passo)))[:h, :w]
def raggi(h, w, cx, cy, n=24): y, x = np.mgrid[0:h, 0:w]; return np.floor((np.arctan2(y - cy, x - cx) / (2 * np.pi) + .5) * n).astype(int)
def pezzi(g): return g[..., 3] == 128, g[..., 0].astype(int), g[..., 1] / 255., (g[..., 2] / 255. - .5) * 2


def adesso(g, n): return colori.ORA.scambia(g[None])[0][..., :3]
pixel = adesso


# ------------------------------------------------------------------ 2. cartone: tre toni netti, contorno spesso, fondo piatto
TRE = {P: "24377C 4A68C4 7C9BEC", F_: "C3AFC0 FBF1E0 FFFCF4", NA: "0B0E1C 1A2036 5C6A92", BO: "0C1028 0C1028 232C58", FO: "A3242E EA4A3E FF8468", GO: "4A0F20 6E1A2C 7E2234", LI: "C44E5C F07C80 FFA6A2", DE: "D4CCD2 FFFBF2 FFFFFF",
       OC: "B9C8E0 FFFFFF FFFFFF", IB: "0C4A2C 128046 1C9A56", I: "15935A 2CC878 64E8A0", IC: "4ADC90 8CF4B8 C0FFDA", PU: "060814 0A0E1E 0A0E1E", LU: "FFFFFF FFFFFF FFFFFF", OR: "C08E96 EFC4B4 FFE0CE", CU: "96566C D98C9C F4B4BC", LA: "0C1028 0C1028 232C58", LR: "A86A7C D89AA2 F0C0C0"}
_T3 = np.zeros((32, 3, 3)); [_T3.__setitem__(k, [_c(x) for x in v.split()]) for k, v in TRE.items()]
def cartone(g, n):
    a, m, l, _ = pezzi(g); h, w = a.shape; y, x = np.mgrid[0:h, 0:w]; tratto = a & (l < .09) & ~np.isin(m, (NA, BO, PU, GO, LA, FO))
    b = np.where(a, l, 0); lm = morbido(b, 3) / np.maximum(morbido(a.astype(np.float32), 3), .05); so = np.where(np.isin(m, (P, F_, OR)), .54, .44); lu = np.where(np.isin(m, (P, F_, OR)), .865, .88); k = (lm > so).astype(int) + (np.where(np.isin(m, (NA, FO, DE)), l, lm) > lu)
    d = np.hypot(x - w * .5, y - h * .47); f = np.where((d < h * .40)[..., None], _c("FFD873"), np.where((y > h * .80)[..., None], _c("EFA45A"), _c("6CC8E0")))      # cielo piatto, un sole grande dietro la testa, terra
    f = np.where(((d >= h * .40) & (d < h * .40 + 7))[..., None], _c("FFF0C0"), f); f = np.where((giu(a, 5))[..., None], _c("0C1028"), f)
    o = np.where(a[..., None], _T3[np.where(a, m, 0), k], f); di = dita(a, m, l, lm); o[di | (sposta(di, 0, 1) & a & (m == P))] = _c("16225A"); dentro = tratto | (sposta(tratto, 0, 1) & a & ~np.isin(m, (LU, OC, I, IC, IB, DE))); o[dentro] = _c("0C1028"); return o


# ------------------------------------------------------------------ 3. passo uno: pupazzo di feltro, set di carta, luce morbida
def passo(g, n):
    a, m, l, _ = pezzi(g); h, w = a.shape; r = np.random.default_rng(900 + n); y, x = np.mgrid[0:h, 0:w]; dy, dx = [np.round(rumore(h, w, 40 + i, 1) * .85).astype(int) for i in (0, 1)]      # i peli del bordo stanno fermi sullo schermo, trema solo la luce
    pel = np.isin(m, (P, F_, OR, FO, 0)); yy, xx = np.where(pel, np.clip(y + dy, 0, h - 1), y), np.where(pel, np.clip(x + dx, 0, w - 1), x); a2, m2, l2 = a[yy, xx], m[yy, xx], l[yy, xx]; duro = a & ~np.isin(m, (P, F_, OR, FO)); a2, m2, l2 = a2 | duro, np.where(duro, m, m2), np.where(duro, l, l2)
    lana = .055 * rumore(h, w, 7) + .045 * np.roll(rumore(h, w, 8), 1, 1) + .030 * rumore(h, w, 9, 3); morb = np.isin(m2, (P, F_, OR, FO)); lb = np.where(a2, l2, 0); cu = morbido(lb, 4) / np.maximum(morbido(a2.astype(np.float32), 4), .05); q = np.where(morb & (l2 > .09), .45 * l2 + .55 * cu + lana, l2) + .012 * r.normal()
    col = colori._RICCO()[np.where(a2, m2, 0), np.clip(q * 236 + 4, 0, 255).astype(int)]; gri = col.mean(-1, keepdims=True); col = np.where(morb[..., None], gri + (col - gri) * .84, col) * np.array([1.03, .985, .93])
    f = np.where((y < h * .78)[..., None], _c("D9B98C"), _c("B98A5E")); colli = h * .66 + 26 * np.sin(x / 61.) + 12 * np.sin(x / 23. + 1); f = np.where(((y > colli) & (y < h * .78))[..., None], _c("8FA873"), f); f = f * (1 + .016 * rumore(h, w, 21) + .02 * rumore(h, w, 22, 2))[..., None]; bordo = (y > colli) & (y < colli + 3); f[bordo] = f[bordo] * 1.12
    f = f * (1 - .42 * sposta(morbido(a2.astype(np.float32), 13), 14, 16))[..., None]; v = 1.06 - .42 * (((x - w * .45) / w) ** 2 + ((y - h * .42) / h) ** 2) * 2; return np.where(a2[..., None], col, f) * v[..., None]


# ------------------------------------------------------------------ 4. manifesto stampato: quattro inchiostri, retino, carta, piccolo fuori registro
CARTA, BLU, NOTTE, ROSSO, VERDE = [_c(x) for x in ("F4E8CE", "3E62B0", "14204A", "D94434", "2E9A62")]
def stampa(g, n):
    a, m, l, _ = pezzi(g); h, w = a.shape; y, x = np.mgrid[0:h, 0:w]; u, v = (x + y) / 7.0, (x - y) / 7.0; ret = (np.cos(np.pi * u) * np.cos(np.pi * v) + 1) / 2      # retino a 45 gradi, fermo sulla carta
    b = np.where(a, l, 0); s = morbido(b, 3) / np.maximum(morbido(a.astype(np.float32), 3), .05); di = dita(a, m, l, s); omb = np.clip((.70 - s) / .42, 0, 1); luce_ = np.clip((s - .72) / .22, 0, 1)
    ra = raggi(h, w, w * .5, h * .56, 28); f = np.where((ra % 2 == 0)[..., None], CARTA, np.where((ra % 4 == 1)[..., None], _c("F0C060"), _c("F2CF86"))); f = np.where((giu(a, 6))[..., None], CARTA, f)
    base = np.zeros((h, w, 3)) + CARTA; sp = lambda k: sposta(np.isin(m, k) & a, 1, 2)      # il colore cade due pixel piu' in la' della linea
    o = f.copy(); o[a] = CARTA; blu, ros, ver = sp((P,)), sp((FO, LI, GO)), sp((I, IB, IC)); o[blu] = BLU; o[ros] = ROSSO; o[ver] = VERDE; o[sp((IC,))] = _c("7CCB98"); o[sp((CU, LR))] = _c("E08A84")
    o[blu & (ret < luce_ * .55)] = _c("8FB0E4"); o[blu & (ret < omb * .95)] = NOTTE; o[sp((F_, OR)) & (ret < omb * .62 + np.where(m == OR, .22, 0))] = _c("C98F7A"); o[ros & (ret < omb * .90)] = _c("7E1C2A"); o[ros & (ret < luce_ * .45)] = _c("F08A6A"); o[sp((GO,))] = _c("5A1424")
    ne = a & np.isin(m, (NA, BO, PU, LA)); o[ne] = NOTTE; o[a & (m == NA) & (l > .80)] = CARTA; o[a & np.isin(m, (LU, DE, OC))] = _c("FFF9EA"); tr = a & (l < .09); tr |= sposta(tr, 0, 1) & a & ~np.isin(m, (LU, OC, DE)); tr |= di; o[tr | (giu(a, 2) & ~a)] = NOTTE
    gr = 1 + .018 * rumore(h, w, 31) + .022 * rumore(h, w, 32, 2); manca = rumore(h, w, 33) > 2.75; o = o * gr[..., None]; o[manca] = o[manca] * .45 + CARTA * .55; return o


# ------------------------------------------------------------------ 6. cinema: luce di sera, bordo acceso, bagliore, fondo sfocato
def cinema(g, n):
    a, m, l, c = pezzi(g); h, w = a.shape; y, x = np.mgrid[0:h, 0:w]; r = colori._RICCO(); col = r[np.where(a, m, 0), np.clip(np.where(np.isin(m, (P, F_, FO, OR)), (np.clip(l, 0, 1) ** 1.35) * 1.02, l) * 255, 0, 255).astype(int)] * (1 + c[..., None] * np.array([.50, .10, -.42])) * np.array([1.05, .97, .95])
    A = a.astype(np.float32); pel = np.isin(m, (P, F_, FO, OR)) & a; fil = np.clip(l / .5, .25, 1); de = np.clip(A - morbido(sposta(A, 5, -9), 2), 0, 1) * pel * fil; si = np.clip(A - morbido(sposta(A, 4, 7), 2), 0, 1) * pel * fil; col = col + de[..., None] * (_c("FFD9A0") - col) * .82 + si[..., None] * (_c("8FA8FF") - col) * .42
    t = np.clip(y / (h * .82), 0, 1)[..., None]; f = np.where(t < .5, _c("3E3F86") + (_c("B8658A") - _c("3E3F86")) * t * 2, _c("B8658A") + (_c("FFB878") - _c("B8658A")) * (t * 2 - 1))
    for cx, cy, q, k in ((.80, .52, 62, 1.), (.12, .62, 22, .45), (.27, .47, 13, .35), (.93, .28, 16, .3), (.06, .33, 11, .28)): d = np.hypot(x - cx * w, y - cy * h); f = f + (np.clip((q - d) / 9 + .5, 0, 1) * k)[..., None] * (_c("FFE2A8") - f) * .85
    f = np.where((y > h * .82)[..., None], _c("8A4A62") * (1.12 - .5 * (y / h - .82) / .18)[..., None], f); f = f * (1 + .008 * rumore(h, w, 5))[..., None]
    av = morbido(a.astype(np.float32), 1); av = np.where(a, np.maximum(av, .55), np.minimum(av, .45))[..., None]; pieno = np.where(a[..., None], col, 0); vicino = morbido(pieno, 1) / np.maximum(morbido(a.astype(np.float32), 1), .05)[..., None]; o = np.where(a[..., None], col, vicino) * av + f * (1 - av)
    b = morbido(np.clip(o - 170, 0, 85), 9) * .75; o = 255 - (255 - np.clip(o, 0, 255)) * (255 - np.clip(b, 0, 255)) / 255; v = 1.05 - .55 * (((x - w / 2) / w) ** 2 + ((y - h * .45) / h) ** 2); return o * v[..., None]


def colora(stile, G, n0=0):
    """Fotogrammi grezzi -> immagini finite a 540x640."""
    f = globals()[stile]; R = []
    for i, g in enumerate(G): o = np.clip(np.round(f(g, n0 + i)), 0, 255).astype(np.uint8); R.append(o if o.shape[:2] == (H, W) else np.kron(o, np.ones((3, 3, 1), np.uint8))[:H, :W])
    return np.stack(R)


def targa(o, titolo):
    """Il nome dello stile in basso: livello grafico della prova, non fa parte della scena."""
    o = o.copy(); o[-34:] = np.array([16, 27, 53], np.uint8); I_ = o[-34:].copy(); scrivi(I_, titolo, 14, 11, 12, 2, 1, "s", contorno=0); o[-34:] = I_; return o


def gira(*quali):
    """Disegna i video dei singoli stili e li tiene da parte (.npy) per il montaggio."""
    from concurrent.futures import ThreadPoolExecutor
    FUORI.mkdir(parents=True, exist_ok=True)
    for s in quali or STILI:
        fps = STILI[s][1]; G = grezzo(s, [i / fps for i in range(int(SEC * fps))])
        with ThreadPoolExecutor(4) as ex: R = np.concatenate(list(ex.map(lambda i: colora(s, G[i:i + 12], i), range(0, len(G), 12))))
        np.save(FUORI / f"{s}.npy", R); print(s, len(R), flush=True)


def scrive(nome, F, k):
    su, g = audio(SEC); n, h, w = F.shape[:3]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "30", "-i", "-", *su, "-vf", f"scale={w * k}:{h * k}:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "17",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", *g, str(FUORI / nome)], input=F.tobytes(), check=True); print(FUORI / nome)


def quadro(s): R = np.load(FUORI / f"{s}.npy", mmap_mode="r"); fps = STILI[s][1]; return lambda i: R[min(len(R) - 1, int(i / 30 * fps + 1e-6))]
def monta():
    """I sei stili insieme, 1080x1920: stessa battuta, stesso momento."""
    Q = {s: quadro(s) for s in STILI}; N = list(STILI); scrive("sei_stili.mp4", np.stack([np.concatenate([np.concatenate([targa(Q[s](i), STILI[s][0]) for s in N[r:r + 2]], 1) for r in (0, 2, 4)], 0) for i in range(int(SEC * 30))]), 1)
def uno(s): q = quadro(s); scrive(f"{s}.mp4", np.stack([q(i) for i in range(int(SEC * 30))]), 2)


def foglio(tempi=(1.0, 2.6, 5.3, 8.3)):
    """Un foglio: ogni riga uno stile, stessi momenti."""
    from PIL import Image
    FUORI.mkdir(parents=True, exist_ok=True); R = [np.concatenate(list(colora(s, grezzo(s, tempi))), 1) for s in STILI]; R = [np.concatenate([targa(r[:, :W], STILI[s][0]), r[:, W:]], 1) for s, r in zip(STILI, R)]
    Image.fromarray(np.concatenate(R, 0)).save(FUORI / "foglio_stili.jpg", quality=90); print(FUORI / "foglio_stili.jpg")


if __name__ == "__main__": a = sys.argv[1:] or ["foglio"]; {"foglio": foglio, "gira": gira, "monta": monta, "uno": uno}[a[0]](*a[1:])
