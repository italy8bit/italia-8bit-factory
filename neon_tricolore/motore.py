"""Stile "Neon Tricolore" (PROVA, 25/12/2026): dai dati 3D (scena.glsl) all'immagine in pixel.
Palette chiusa blu/verde/bianco/rosso, traslucenza, contorno di 2 px della stessa famiglia, glow con dithering."""
import hashlib, json, os, subprocess, tempfile
import numpy as np
from PIL import Image
QUI = os.path.dirname(os.path.abspath(__file__))
hx = lambda s: np.array([[int(c[i:i+2], 16) for i in (0, 2, 4)] for c in s.split()], float)
BLU = hx("050818 0A1130 101C49 18296A 24409A 3A60CC 6A90F0")
RAMPE = {1: hx("07301F 0B5236 0F7D4B 18AD62 3ADB86 96F8BD E4FFEE"),
         2: hx("46548A 6F7FB0 9AAAD0 C3CFEA E6ECFA FFFFFF"),
         3: hx("40091C 780D28 B4162F E62B40 FF6470 FFB5B8 FFE9E8"),
         4: hx("082544 0D4270 146CAE 1F9BE6 5CC6FA AEE7FF E8F8FF")}   # azzurro, dal 26/12/2026
BORDO = {1: hx("0B5236")[0], 2: hx("44528A")[0], 3: hx("780D28")[0], 4: hx("0D4270")[0]}
GLOW = {1: hx("12804E 0C4A44"), 2: hx("7288C4 32458A"), 3: hx("A81C40 521640"), 4: hx("1E78BE 14427E")}   # vicino, lontano
PIENO = {1: hx("3ADB86")[0], 2: hx("FFFFFF")[0], 3: hx("FF3B4E")[0], 4: hx("5CC6FA")[0]}
TINTE_PAV = hx("0A2740 0C4048 0F6A58 2A1040 541640 8C1C42")   # pavimento toccato da luce verde o rossa
TINTA = {1: np.array([.16, .95, .52]), 2: np.array([.80, .87, 1.]), 3: np.array([1., .20, .27])}
ALFA = {1: .62, 2: .74, 3: .64}
FONDO = 1

def bayer(h, w, n=8):
    b = np.array([[0]])
    while len(b) < n: b = np.block([[4*b, 4*b+2], [4*b+3, 4*b+1]])
    return np.tile((b + .5) / n**2, (h//n+1, w//n+1))[:h, :w]

def sposta(a, dy, dx, vuoto=0):
    o = np.full_like(a, vuoto); h, w = a.shape[:2]
    o[max(dy,0):h+min(dy,0), max(dx,0):w+min(dx,0)] = a[max(-dy,0):h-max(dy,0), max(-dx,0):w-max(dx,0)]
    return o

def disco(r, pieno=False):
    return sorted([(y, x) for y in range(-r, r+1) for x in range(-r, r+1) if (x or y) and x*x+y*y <= r*r + (1 if r < 3 else 0)], key=lambda q: q[0]**2+q[1]**2)

def distanza(m, R):
    d = np.full(m.shape, 99.); d[m] = 0
    for dy, dx in disco(R):
        k = np.hypot(dy, dx); d = np.where(sposta(m, dy, dx, False) & (d > k), k, d)
    return d

def quantizza(rgb, pal, banda=2.4):
    """Colore piu' vicino in palette; il dithering sta solo nella fascia di passaggio tra due toni (campi puliti)."""
    h, w = rgb.shape[:2]; pesi = np.array([.35, .5, .3])
    d = ((rgb[:, :, None] - pal[None, None])**2 * pesi).sum(-1); o = np.argsort(d, -1)[..., :2]
    p, q = pal[o[..., 0]], pal[o[..., 1]]; e = q - p
    t = ((rgb - p) * e * pesi).sum(-1) / np.maximum((e * e * pesi).sum(-1), 1e-6)
    t = (np.clip(t, 0, .5) - .5) * banda + .5
    return np.where((t > bayer(h, w, 4))[..., None], q, p)

def alone(img, dove, m, fam, R=13, forza=.85, toni=None):
    """Outer glow: due toni della famiglia, accesi pixel per pixel col dithering."""
    d = distanza(m, R); b = bayer(*m.shape); toni = GLOW[fam] if toni is None else toni
    i = np.where((d > 0) & (d <= R), forza * np.clip(1 - d/(R+1), 0, 1)**1.35, 0)
    img[dove & (i > b)] = toni[1]
    img[dove & (i - .38 > b * .75)] = toni[0]

def rendi(lavori):
    """lavori: lista di dict w,h,mappa,luci,ro,ta,fov,amb,finestra. Torna i dati grezzi."""
    src = open(os.path.join(QUI, "scena.glsl")).read(); js = []
    v = lambda t: ",".join(f"{x:.4f}" for x in t)
    tmp = tempfile.mkdtemp()
    for i, L in enumerate(lavori):
        s = src.replace("@MAP@", "void scene(vec3 p){" + L["mappa"] + "}").replace("@NL@", str(len(L["luci"])))
        s = s.replace("@LUCI@", "".join(f"ls[{k}]=L(vec3({v(p)}),vec3({v(c)}),{r:.3f},{t});" for k, (p, c, r, t) in enumerate(L["luci"])))
        s = s.replace("@RO@", v(L["ro"])).replace("@TA@", v(L["ta"])).replace("@FOV@", f"{np.radians(L['fov']):.4f}")
        s = s.replace("@AMB@", f"{L.get('amb', .16):.3f}").replace("@ACQUA@", f"{float(L.get('acqua', 0)):.1f}").replace("@FIN@", v(L.get("finestra", (0, 0))))
        js.append(dict(w=L["w"], h=L["h"], fs=s, out=f"{tmp}/{i}.bin"))
    # i dati grezzi restano in una cartella temporanea: rifare solo colori e testi e' immediato
    cache = os.path.join(tempfile.gettempdir(), "neon_tricolore"); os.makedirs(cache, exist_ok=True)
    for j in js: j["out"] = f"{cache}/{hashlib.md5((j['fs'] + str((j['w'], j['h']))).encode()).hexdigest()}.bin"
    fare = [j for j in js if not os.path.exists(j["out"])]
    if fare:
        json.dump(fare, open(f"{tmp}/l.json", "w"))
        subprocess.run(["node", os.path.join(QUI, "render.cjs"), f"{tmp}/l.json"], check=True)
    return [np.fromfile(j["out"], "<f4").reshape(4, j["h"], j["w"], 4)[:, ::-1].astype(float) for j in js]

def tono(c): return 255 * (1 - np.exp(-np.maximum(c, 0) * 1.5)) ** .8

def componi(G, passo=5, glow=13, luna=None):
    """passo: 1 forma piatta, 2 +traslucido, 3 +contorno 2 px, 4 +luci e ombre, 5 +glow (tutto)."""
    c0, id0 = G[0][..., :3], G[0][..., 3].round().astype(int); c1, id1 = G[1][..., :3], G[1][..., 3].round().astype(int)
    pav, z0 = G[2][..., :3], G[2][..., 3]; z1, zp = G[3][..., 0], G[3][..., 1]
    h, w = id0.shape; z0 = np.where(id0 > 0, z0, 1e6); z1 = np.where(id1 > 0, z1, 1e6)
    f0, f1 = id0 % 100 // 10, id1 % 100 // 10; em0 = id0 % 10 > 7
    fondo = BLU[FONDO] + np.where(zp[..., None] > 0, tono(pav * .30) * np.array([.62, .62, .74]), 0)
    if passo < 4: fondo[:] = BLU[FONDO]
    if luna: fondo = luna(fondo)
    def piatto(c, f):
        if passo >= 4: return tono(c)
        o = np.zeros_like(c)
        for k in (1, 2, 3): o[f == k] = RAMPE[k][3 if k != 2 else 4]
        return o
    # 1) cio' che si vede dietro, col suo contorno
    dietro = np.where((id1 > 0)[..., None], piatto(c1, f1), fondo)
    for k in (1, 2, 3):
        m = f1 == k
        if (id1 > 0).any(): dietro[m] = dietro[m] * .75 + fondo[m] * .25
    # contorno interno alla trasparenza: 1 px dove cambia l'oggetto dietro
    if passo >= 3:
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            j, zz = sposta(id1, dy, dx), sposta(z1, dy, dx, 1e6)
            e = (id0 > 0) & (j > 0) & (j != id1) & (zz < z1 - .02) & (sposta(id0, dy, dx) == id0)
            for k in (1, 2, 3): dietro[e & (j % 100 // 10 == k)] = BORDO[k] * .8
    # 2) davanti: colore proprio + dietro filtrato dalla tinta (vetro colorato)
    out = quantizza(fondo, BLU)
    rap = pav[..., 0] / np.maximum(pav[..., 1], 1e-6)   # toni verdi e rossi solo dove la luce sul pavimento e' colorata
    tinto = ((rap > 1.1) | (rap < .5)) & (pav.max(-1) > 1e-4) & (passo >= 4)
    if tinto.any(): out[tinto] = quantizza(fondo, np.vstack([BLU, TINTE_PAV]))[tinto]
    for k in (1, 2, 3):
        m = f0 == k; a = np.where(em0, .97, ALFA[k] if passo >= 2 else 1.)[..., None]
        lum = dietro @ np.array([.3, .5, .2]); filt = (lum[..., None] * .55 + dietro * .45) * TINTA[k] * 1.1 if k != 2 else lum[..., None] * TINTA[2] * 1.2
        c = piatto(c0, f0) * a + filt * (1 - a) * 1.15
        if not m.any(): continue
        if k != 2: out[m] = quantizza(c, RAMPE[k])[m]; continue
        # il bianco resta bianco; diventa verde o rosso solo se la luce che lo colpisce e' di quel colore
        r, g, b = c0[..., 0], c0[..., 1], c0[..., 2]; bian = np.vstack([hx("2B3668"), RAMPE[2]])
        if passo < 4: r = g = b
        ver, ros = g > 2.4 * np.maximum(r, b), r > 2.4 * np.maximum(g, b)
        for q, pal in ((m & ~ver & ~ros, bian), (m & ver, RAMPE[1]), (m & ros, RAMPE[3])):
            if q.any(): out[q] = quantizza(c, pal)[q]
    vetro = id0 % 10 == 7   # vetro trasparente (calice): si vede il colore vero di cio' che sta dietro
    if vetro.any() and passo >= 2:
        for k in (0, 1, 3):
            m = vetro & (f1 == k) if k else vetro & (id1 == 0)
            if m.any(): out[m] = quantizza(dietro * (.80 if k else .9) + np.maximum(piatto(c0, f0) - 30, 0) * (.24 if k else .34) , RAMPE[k] if k else np.vstack([BLU, RAMPE[2]]))[m]
    if passo < 3: return out.clip(0, 255).astype(np.uint8)
    # 3) contorni: 1 px tra le parti, 2 px attorno a ogni elemento
    ogg = np.where(id0 > 0, id0 // 100 + 1, 0); bordo = np.zeros((h, w), int); zb = np.where(id0 > 0, z0, 1e6)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        j, zz = sposta(id0, dy, dx), sposta(z0, dy, dx, 1e6)
        e = (ogg == sposta(ogg, dy, dx)) & (j > 0) & (j != id0) & (zz < z0)
        bordo[e] = (j % 100 // 10)[e]
    for dy, dx in disco(2):
        j, zz, oo = sposta(id0, dy, dx), sposta(z0, dy, dx, 1e6), sposta(ogg, dy, dx)
        e = (oo > 0) & (oo != ogg) & (zz < zb - .02); bordo[e] = (j % 100 // 10)[e]; zb = np.where(e, zz, zb)
    # 4) glow solo sul fondo, fuori dal contorno
    if passo >= 5:
        libero = (id0 == 0) & (bordo == 0)
        for k in (2, 1, 3):
            m = (f0 == k) | (bordo == k)
            if m.any(): alone(out, libero, m, k, glow, .62)
            if (em0 & (f0 == k)).any(): alone(out, libero, em0 & (f0 == k), k, glow*2, 1.05)
    for k in (1, 2, 3): out[bordo == k] = BORDO[k]
    return out.clip(0, 255).astype(np.uint8)

def salva(img, path, k=3):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(np.asarray(img, np.uint8)).resize((img.shape[1]*k, img.shape[0]*k), 0).save(path, optimize=True); print(path)
