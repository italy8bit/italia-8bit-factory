"""Il font di Manifesto: caption bold, futuristico, disegnato in codice e ridisegnato a ogni misura (mai ingrandito).
Ogni lettera = tratti su una griglia 0..1; angoli tagliati in alto a sinistra e in basso a destra (la firma del font)."""
import numpy as np
from . import colori
from .base import disco, sposta, alone
H = lambda y, a=0, b=1: ("h", y, a, b)
V = lambda x, a=0, b=1: ("v", x, a, b)
D = lambda x0, y0, x1, y1: ("d", x0, y0, x1, y1)
_ = dict
# lettera: (larghezza, tratti, angoli tagliati)
G = {
 "A": (1, [H(0), V(0), V(1), H(.6)], "ab"), "B": (1, [H(0), V(0), V(1), H(.5), H(1)], "bdn"), "C": (1, [H(0), V(0), H(1)], "ac"),
 "D": (1, [H(0), V(0), V(1), H(1)], "bd"), "E": (.9, [H(0), V(0), H(.5, 0, .85), H(1)], "a"), "F": (.9, [H(0), V(0), H(.5, 0, .85)], "a"),
 "G": (1, [H(0), V(0), H(1), V(1, .52, 1), H(.52, .55, 1)], "ad"), "H": (1, [V(0), V(1), H(.5)], ""), "I": (0, [V(0)], ""),
 "J": (.9, [V(1), H(1), V(0, .7, 1)], "cd"), "K": (1, [V(0), D(1, 0, .25, .5), D(.25, .5, 1, 1)], ""), "L": (.85, [V(0), H(1)], "c"),
 "M": (1.42, [V(0), V(1), D(0, 0, .5, .72), D(1, 0, .5, .72)], ""), "N": (1.05, [V(0), V(1), D(0, 0, 1, 1)], ""), "O": (1, [H(0), V(0), V(1), H(1)], "abcd"),
 "P": (1, [H(0), V(0), V(1, 0, .6), H(.6)], "be"), "Q": (1, [H(0), V(0), V(1), H(1), V(.62, .62, 1.17)], "abcd"),
 "R": (1, [H(0), V(0), V(1, 0, .55), H(.55), D(.45, .55, 1, 1)], "b"), "S": (1, [H(0), V(0, 0, .5), H(.5), V(1, .5, 1), H(1)], "ad"),
 "T": (1, [H(0), V(.5)], ""), "U": (1, [V(0), V(1), H(1)], "cd"), "V": (1.25, [D(0, 0, .5, 1), D(1, 0, .5, 1)], ""),
 "W": (1.42, [V(0), V(1), D(0, 1, .5, .28), D(1, 1, .5, .28)], ""), "X": (1, [D(0, 0, 1, 1), D(1, 0, 0, 1)], ""), "Y": (1, [V(0, 0, .5), V(1, 0, .5), H(.5), V(.5, .5, 1)], "fe"),
 "Z": (1, [H(0), D(1, 0, 0, 1), H(1)], ""),
 "0": (.88, [H(0), V(0), V(1), H(1)], "abcd"), "1": (.45, [V(1), H(0, 0, 1)], ""), "2": (1, [H(0), V(1, 0, .5), H(.5), V(0, .5, 1), H(1)], "bc"),
 "3": (1, [H(0), V(1), H(.5, .2, 1), H(1)], "bdn"), "4": (1, [V(0, 0, .6), H(.6), V(1)], "f"), "5": (1, [H(0), V(0, 0, .5), H(.5), V(1, .5, 1), H(1)], "d"),
 "6": (1, [H(0), V(0), H(.5), V(1, .5, 1), H(1)], "acd"), "7": (1, [H(0), V(1)], "b"), "8": (1, [H(0), V(0), V(1), H(.5), H(1)], "abcdn"),
 "9": (1, [H(0), V(0, 0, .5), H(.5), V(1), H(1)], "abd"),
 ".": (0, [V(0, 1, 1)], ""), ",": (0, [V(0, 1, 1.27)], ""), ":": (0, [V(0, .3, .3), V(0, .85, .85)], ""), "!": (0, [V(0, 0, .6), V(0, 1, 1)], ""),
 "?": (.9, [H(0), V(1, 0, .5), H(.5, .5, 1), V(.5, .5, .6), V(.5, 1, 1)], "b"), "'": (0, [V(0, 0, .15)], ""), "-": (.6, [H(.5)], ""), "+": (.8, [H(.5), V(.5, .25, .75)], ""),
 "&": (1.12, [H(0, .06, .62), V(.06, 0, .46), V(.62, 0, .3), H(.48, .06, .5), V(0, .5, 1), H(1, 0, .72), D(.3, .4, 1, 1), V(1, .56, .66)], "ac"),
 '"': (.5, [V(0, 0, .15), V(1, 0, .15)], ""), "(": (.4, [H(0, .4, 1), V(0, .1, .9), H(1, .4, 1)], "ac"), ")": (.4, [H(0, 0, .6), V(1, .1, .9), H(1, 0, .6)], "bd"),
 "€": (1.05, [H(0, .2, 1), V(.2), H(1, .2, 1), H(.34, 0, .8), H(.62, 0, .8)], ""), "°": (.45, "anello", ""),
 "→": (1.15, [H(.5), D(.5, .08, 1, .5), D(1, .5, .5, .92)], ""), "♥": (1.15, "cuore", ""),
 "#": (1.1, [V(.22), V(.78), H(.28), H(.72)], ""), "/": (.7, [D(1, 0, 0, 1)], ""), "@": (1.5, [H(0), V(0), H(1), V(1, 0, .65), H(.65, .5, 1), V(.5, .35, .65)], "abc"),
 "%": (1.1, [D(1, 0, 0, 1), V(0, 0, .1), V(1, .9, 1)], ""), "=": (.7, [H(.3), H(.7)], ""), ">": (.6, [D(0, .2, 1, .5), D(1, .5, 0, .8)], ""), "_": (1, [H(1)], ""),
}
COPPIE = {"LT", "LV", "LY", "TA", "AT", "AV", "VA", "AY", "YA", "FA", "PA", "T.", "V.", "Y.", "F.", "P.", "T,", "RT", "RV"}
BASE = {"À": "A`", "È": "E`", "É": "E´", "Ì": "I`", "Ò": "O`", "Ù": "U`"}

def misure(h):
    s = 1 if h < 8 else max(2, round(h * .23)); return s, max(4, round(h * .74))   # spessore del tratto, larghezza

def glifo(ch, h, mis=None):
    s, w = mis or misure(h); su = s + 2; giu = max(3, round(h * .22)); acc = None   # su = spazio per l'accento, giu = per le code (virgola, Q)
    if ch in BASE: ch, acc = BASE[ch]
    if ch == " ": return np.zeros((su + h + giu, max(2, w // 2)), bool), su
    lw, tr, ang = G.get(ch, G["?"]); W = max(s, round((w - s) * lw) + s); W += (W - s) % 2 if ch in "TMWY" else 0
    m = np.zeros((h + giu, W + 3), bool); px = lambda x: round(x * (W - s)); py = lambda y: round(y * (h - s))
    if tr == "cuore":
        yy, xx = np.mgrid[0:h, 0:W]; a, b = (xx + .5) / W * 2.5 - 1.25, 1.28 - (yy + .5) / h * 2.5; m[:h, :W] = (a * a + b * b - 1) ** 3 - a * a * b ** 3 <= 0; tr = []
    if tr == "anello":
        yy, xx = np.mgrid[0:h, 0:W]; q = np.hypot(xx - (W - 1) / 2, yy - W / 2 + .5); m[:h, :W] = (q <= W / 2) & (q > W * .17); tr = []
    for t in tr:
        if t[0] == "h":
            a = px(t[2])
            if ch == "G" and t[1] == .52: a = min(W - s, max(a, s + max(3, round(s * .6))))   # la G resta aperta anche piccola, se no sembra un 6
            m[py(t[1]):py(t[1]) + s, a:px(t[3]) + s] = 1
        elif t[0] == "v": m[py(t[2]):py(t[3]) + s, px(t[1]):px(t[1]) + s] = 1
        else:
            x0, y0, x1, y1 = t[1:]; a, b = y0 * h, y1 * h; e = s + (s > 2)
            for y in range(int(min(a, b)), min(h + giu - 1, round(max(a, b)))):
                x = round((x0 + (x1 - x0) * (y + .5 - a) / (b - a)) * (W - e)); m[y, max(0, x):x + e] = 1
    c = max(1, round(s * .75)); C = max(1, s // 2)
    taglia = {"a": (0, 0, 1, 1, c), "b": (0, W - 1, 1, -1, C), "c": (h - 1, 0, -1, 1, C), "d": (h - 1, W - 1, -1, -1, c),
              "e": (py(.6 if ch == "P" else .5) + s - 1, W - 1, -1, -1, C), "f": (py(.6 if ch == "4" else .5) + s - 1, 0, -1, 1, C)}
    for k in ang:
        if k == "n":   # tacca a destra tra i due piani (B, 3, 8)
            y = py(.5) + s // 2; n = max(1, s // 3); m[y - n + 1:y + n, W - n:] = 0; continue
        y, x, dy, dx, q = taglia[k]
        for i in range(q):
            for j in range(q - i): m[y + dy * i, x + dx * j] = 0
    m = m[:, :W + (1 if ch == "Q" else 0)]; o = np.zeros((su + h + giu, m.shape[1]), bool); o[su:] = m
    if acc:
        cx = m.shape[1] // 2; n = max(2, s)
        for i in range(n):
            x = cx - n // 2 + i - (s // 2) if acc == "`" else cx + n // 2 - i - (s // 2); o[i, max(0, x):x + s] = 1
    return o, su

def riga(testo, h, sp=None, mis=None):
    """Maschera della riga; *parola* cambia gruppo. Torna (gruppo per pixel, spazio sopra). mis = (tratto, larghezza) per lettere piu' larghe o piu' strette del solito (copertine)."""
    s, _w = mis or misure(h); sp = sp or max(2, round(s * .8) + (1 if h > 12 else 0)); parti = []; g = 1; su = s + 2; prima = ""
    for ch in testo.upper():
        if ch == "*": g = 3 - g; continue
        m, su = glifo(ch, h, mis)
        if prima + BASE.get(ch, ch)[0] in COPPIE and h > 13 and parti:   # coppie larghe (LT, TA, AV...): si avvicinano
            parti[-1] = parti[-1][:, :max(1, sp - max(1, round(h * .07)))]
        parti += [m * g, np.zeros((m.shape[0], sp), int)]; prima = BASE.get(ch, ch)[0]
    return np.hstack(parti[:-1]).astype(int), su

def scrivi(img, testo, x, y, h, col=2, chiave=3, ancora="s", glow=0, contorno=2, sp=None, alfa=None):
    """Scrive su img. x,y = angolo alto della riga (ancora s/c/d). col/chiave = famiglia. contorno 2 px, glow in dithering."""
    m, su = riga(testo, h, sp); W = m.shape[1]; x = int(x - (W // 2 if ancora == "c" else W if ancora == "d" else 0)); y = int(y - su)
    # si lavora solo attorno alla scritta (a passi di 8 px, cosi' i puntini dell'alone cadono negli stessi posti): stesso disegno, molto piu' in fretta
    g = glow + contorno + 1; ya, xa = max(0, y - g) // 8 * 8, max(0, x - g) // 8 * 8; img = img[ya:max(ya, y + m.shape[0] + g), xa:max(xa, x + W + g)]; y -= ya; x -= xa
    if not img.size: return W
    F = np.zeros(img.shape[:2], int); a, b = max(0, y), max(0, x); r = m[a - y:, b - x:][:F.shape[0] - a, :F.shape[1] - b]
    F[a:a + r.shape[0], b:b + r.shape[1]] = np.where(r == 1, col, np.where(r == 2, chiave, 0))
    B = np.zeros_like(F)
    if contorno:
        for dy, dx in disco(contorno)[::-1]:
            j = sposta(F, dy, dx); B[(j > 0) & (F == 0)] = j[(j > 0) & (F == 0)]
    if glow:
        for k in (1, 2, 3, 4):
            q = (F == k) | (B == k)
            if q.any(): alone(img, (F == 0) & (B == 0), q, colori.ORA.testo[k]["alone"], glow, .9)
    yy = np.arange(img.shape[0])[:, None] * np.ones(img.shape[1]); alto = yy < y + su + h * .5
    for k in (1, 2, 3, 4):
        c = colori.ORA.testo[k]; chi, scu = c["su"][0], c["giu"][0]; al = alfa or (1 if c["pieno"] == 1 else .9)
        for z, v in ((alto, chi), (~alto, scu)):
            q = (F == k) & z
            if contorno: img[q] = np.round(v * al + img[q] * (1 - al))
            else: img[q] = chi
        img[B == k] = c["bordo"][0]
    return W
