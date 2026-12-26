"""Fogli di prova dello stile "Neon Tricolore". Uso: python3 -m neon_tricolore.fogli [stile|elementi|luci|mondo|font] (senza nome: tutti)."""
import sys
import numpy as np
from .motore import BLU, RAMPE, rendi, componi, salva
from . import colori
from .font import scrivi, riga
OUT = "neon_tricolore/png"
CHIAVE = ((-2.3, 2.9, 2.3), (1.9, 1.9, 2.0), 1.35, 1)     # luce principale: bianca, da sinistra
RETRO = ((3, 2.2, -3.), (.5, .6, 1.), .1, 1)               # filo di luce da dietro
O = lambda e, x=0, z=0, s=1., rot=0., n=0, y=0: f"O({n}.,ry(p-vec3({x:.3f},{y:.3f},{z:.3f}),{rot:.3f}),{s:.3f},{e})"

def foglio(titolo, sotto, w=640, h=480):
    I = np.zeros((h, w, 3), np.uint8); I[:] = colori.ORA.scala[0][1]
    scrivi(I, titolo, 16, 12, 18, 2, 3, glow=7); scrivi(I, sotto, w - 16, 16, 10, 2, 1, "d", contorno=0); return I

def posa(I, im, x, y, cornice=False):
    h, w = im.shape[:2]
    if cornice: I[y - 2:y + h + 2, x - 2:x + w + 2] = colori.ORA.scala[0][3]
    I[y:y + h, x:x + w] = im
def nota(I, t, x, y, c=2, k=1, a="s", h=10): scrivi(I, t, x, y, h, c, k, a, contorno=0)

ELEMENTI = [("moka", "MOKA", .5, 1), ("tazzina", "ESPRESSO", -.5, 1.15), ("gelato", "GELATO", 0, .92), ("pizza", "PIZZA", .3, 1), ("calice", "VINO", 0, 1), ("basilico", "BASILICO", 0, 1),
            ("pino", "PINO", 0, .92), ("lampione", "LAMPIONE", 0, .76), ("colosseo", "COLOSSEO", .3, .92), ("pisa", "PISA", 0, .72), ("barca", "BARCA", .35, .92), ("scooter", "SCOOTER", -.45, 1.1)]

def elementi():
    I = foglio("ELEMENTI", "12 OGGETTI, *3 COLORI*, UNA LUCE"); js = []
    for e, _, r, s in ELEMENTI:
        L = [CHIAVE, RETRO] if e != "lampione" else [((0, 1.9, 0), (13, 13, 13.8), 2.9, 0), ((-2.3, 2.9, 2.3), (.6, .6, .7), .1, 1)]
        if e == "colosseo": L = L + [((0, .95, 0), (5, .5, .8), 1.7, 0)]
        js.append(dict(w=152, h=126, mappa=O(e, s=s, rot=r), luci=L, ro=(0, 5.2, 10.5), ta=(.12, .98, 0), fov=17.3))
    for i, (G, E) in enumerate(zip(rendi(js), ELEMENTI)):
        x, y = 16 + i % 4 * 152, 44 + i // 4 * 144
        posa(I, componi(G, glow=11), x, y); nota(I, E[1], x + 76, y + 130, (2, 1, 3)[i % 3], a="c")
    salva(I, f"{OUT}/02_elementi.png")

def stile():
    I = foglio("NEON *TRICOLORE*", "PROVA 1: *LE REGOLE*")
    prim = ("O(0.,p,1.,forme)", )
    js = [dict(w=120, h=122, mappa=O("moka", rot=.5), luci=[(CHIAVE[0], CHIAVE[1], 1.15, 1), RETRO], ro=(0, 5.2, 10.5), ta=(0, 1.0, 0), fov=17.4),
          dict(w=296, h=236, mappa="add(box(ry(p-vec3(-1.35,.62,-.5),.5),vec3(.62),.06),10.);gO=1.;add(sph(p-vec3(.0,.6,-.1),.6),20.);gO=2.;add(cyl(p-vec3(1.3,.85,-.6),.5,.85)-.03,30.);",
               luci=[((-1.0, 2.3, -1.9), (2.1, 2.1, 2.2), 2.05, 1), ((-2, 2.4, 3), (.62, .62, .72), .1, 1)], ro=(0, 6.0, 10), ta=(0, .45, 0), fov=21.5)]
    G = rendi(js)
    for i, t in enumerate(("1 FORMA", "2 VETRO", "3 BORDO 2PX", "4 LUCE", "5 GLOW")):
        x = 16 + i * 122; posa(I, componi(G[0], i + 1, glow=12), x, 44); nota(I, t, x + 60, 172, (2, 2, 1, 2, 3)[i], a="c")
    posa(I, componi(G[1], glow=15), 16, 198); nota(I, "L'OMBRA PRENDE IL *COLORE*", 16, 440)
    nota(I, "TRE FORME, UNA LUCE BIANCA", 16, 456, 1)
    y = 198
    for nome, r, c in (("SFONDO", BLU[[0, 1, 2, 3, 4, 5]], 2), ("VERDE", RAMPE[1][:6], 1), ("BIANCO", RAMPE[2], 2), ("ROSSO", RAMPE[3][:6], 3)):
        nota(I, nome, 336, y, c)
        for i, q in enumerate(r):
            x = 336 + i * 48; I[y + 13:y + 37, x:x + 44] = q
            if nome != "SFONDO" and i == (0 if nome == "BIANCO" else 1): nota(I, "BORDO", x + 22, y + 21, 2, a="c", h=7)
            nota(I, "".join(f"{int(v):02X}" for v in q), x + 22, y + 40, 2, a="c", h=7) if riga("AAAAAA", 7)[0].shape[1] < 47 else None
        y += 62
    salva(I, f"{OUT}/01_stile.png")

GRUPPO = O("moka", -1.15, -.15, 1, .5, 0) + O("calice", .2, .55, .95, 0, 1) + O("basilico", 1.5, -.35, .95, 0, 2)
def luci():
    I = foglio("LUCI E OMBRE", "STESSA SCENA, *4 LUCI*")
    casi = [("LAMPADA BIANCA", 2, [((-1.9, 5.0, 3.6), (7.5, 7.5, 7.8), 11, 0)], .12), ("CONTROLUCE", 2, [((.8, 2.6, -3.4), (9, 9, 9.6), 9.5, 0), ((-1, 3, 3), (.18, .2, .32), .1, 1)], .10),
            ("NEON *VERDE* E ROSSO", 3, [((-3.2, 2.0, 1.6), (.3, 6, 1.2), 6.8, 0), ((3.4, 2.0, 1.7), (9, .4, .9), 6.8, 0)], .10), ("FINESTRA", 1, [((-2.6, 2.7, 1.5), (2.4, 2.4, 2.5), 6, 2), ((3, 2.2, -3.), (.35, .42, .8), .1, 1)], .15)]
    G = rendi([dict(w=300, h=196, mappa=GRUPPO, luci=l, amb=a, ro=(0, 5.2, 10.5), ta=(.15, .9, 0), fov=20.5, finestra=(.2, .7)) for _, _, l, a in casi])
    for i, g in enumerate(G):
        x, y = 16 + i % 2 * 308, 44 + i // 2 * 216; posa(I, componi(g, glow=12), x, y, True); nota(I, casi[i][0], x + 150, y + 201, casi[i][1], a="c")
    salva(I, f"{OUT}/03_luci.png")

def stelle(I, seme, n=26, giu=250):
    r = np.random.default_rng(seme); m = (I == BLU[1]).all(-1)
    for _ in range(n):
        y, x = r.integers(20, giu), r.integers(8, I.shape[1] - 8)
        if m[y-3:y+4, x-3:x+4].all(): I[y, x] = RAMPE[2][r.integers(1, 5)]

SCENE = [
 ("roma", dict(mappa=O("colosseo", -.5, -5.2, 2.0, .3, 0) + O("lampione", 1.35, .5, 1.12, 0, 1) + O("scooter", -.5, 1.5, 1.05, -.5, 2) + O("pino", -2.5, -1.7, 1.35, .4, 3) + "gS=1.;gO=5.;add(sph(p-vec3(2.7,6.75,-14.),.62),28.);",
   luci=[((1.35, 2.75, .5), (9, 9, 9.6), 9, 0), ((2.6, 3.4, -1.5), (.55, .62, .95), 9, 1), ((-.5, 1.6, -5.2), (12, 1.0, 1.6), 5, 0), ((-2, 2, 4), (.32, .34, .45), .1, 1)], ro=(0, 4.2, 14), ta=(0, 2.0, 0), fov=35), "ROMA", "DI NOTTE", 3, "LA CITTÀ *SI ACCENDE*", 3),
 ("mare", dict(acqua=1, mappa=O("barca", -.25, 1.6, 1.25, .35, 0) + "gS=1.;gO=1.;add(ell(p-vec3(1.75,0.,-2.2),vec3(1.25,.62,.9)),10.);add(ell(p-vec3(.75,0.,-1.7),vec3(.5,.3,.45)),11.);" + O("faro", 1.75, -2.2, .98, 0, 2, .5) + O("vesuvio", -1.9, -13, 1.35, 0, 3),
   luci=[((1.75, 3.05, -2.2), (9, 9, 9.6), 10, 0), ((-1.9, 4.1, -12.4), (26, 2, 3), 12, 0), ((-2.4, 2.8, 2.6), (1.15, 1.2, 1.4), 7, 1)], ro=(0, 3.9, 14), ta=(0, 2.25, 0), fov=35), "IL GOLFO", "RESPIRA", 1, "E IL *VULCANO* BORBOTTA", 3),
 ("caffe", dict(mappa=O("moka", -.62, -.35, 1.12, .5, 0) + O("tazzina", .55, 1.0, .8, -.5, 1) + O("basilico", .95, -1.35, 1.0, 0, 2),
   luci=[((-2.6, 2.7, 1.5), (2.5, 2.5, 2.6), 7, 2), ((3, 2.2, -3.), (.4, .5, .95), .1, 1)], amb=.15, ro=(0, 5.4, 10.5), ta=(.12, 1.45, 0), fov=37, finestra=(.1, .75)), "IL CAFFÈ", "È SERIO", 3, "PRIMA IL CAFFÈ, *POI IL MONDO*", 1)]
def mondo(solo=None):
    S = [s for s in SCENE if not solo or s[0] == solo]; ims = []
    for g, (n, _, t1, t2, c, cap, k) in zip(rendi([dict(w=360, h=640, **s[1]) for s in S]), S):
        im = componi(g, glow=14); (n != "caffe") and stelle(im, 7)
        h = 34 if riga(t2, 34)[0].shape[1] < 270 else 30
        scrivi(im, t1, 180, 100, h, 2, ancora="c", glow=11); scrivi(im, t2, 180, 100 + h + 16, h, c, ancora="c", glow=11)
        scrivi(im, cap, 180, 540, 12, 2, k, "c", glow=6); nota(im, "@8BITITALY", 12, 618)
        salva(im, f"{OUT}/04_mondo_{n}.png"); ims.append(im)
    if solo: return
    I = foglio("IL MONDO", "3 FOTOGRAMMI VERTICALI", 1144, 700)
    for i, im in enumerate(ims): posa(I, im, 16 + i * 376, 48, True)
    salva(I, f"{OUT}/04_mondo.png", 2)

def font():
    I = foglio("FONT *TRICOLORE*", "CAPTION BOLD, *DISEGNATO IN CODICE*")
    for i, t in enumerate(("ABCDEFGHIJKLM", "NOPQRSTUVWXYZ", "0123456789", "ÀÈÉÌÒÙ!?.,:'+-%@")): scrivi(I, t, 20, 54 + i * 38, 22, (2, 1, 3, 2)[i], glow=8)
    for i, (t, c, n) in enumerate((("CIAO", 2, "BIANCO: BASE"), ("PASTA", 1, "VERDE: PAROLA CHIAVE"), ("BASTA!", 3, "ROSSO: ENFASI"))):
        x = 20 + i * 206; scrivi(I, t, x, 218, 36, c, glow=12); nota(I, n, x, 268, c)
    scrivi(I, "IL CAFFÈ NON È UNA *BEVANDA*", 320, 300, 18, 2, 1, "c", glow=8); scrivi(I, "È UNA *QUESTIONE DI STATO*", 320, 334, 18, 2, 3, "c", glow=8)
    scrivi(I, "8", 372, 74, 104, 2, glow=14)      # anatomia della lettera
    for i, (t, c) in enumerate((("ANGOLI TAGLIATI", 2), ("TRATTO GROSSO", 2), ("BORDO 2PX", 1), ("GLOW DITHERING", 3))): nota(I, t, 482, 80 + i * 26, c)
    nota(I, "CAPTION 18", 20, 380); nota(I, "SOTTOTITOLO 12", 20, 414); nota(I, "ETICHETTA 10", 20, 446)
    scrivi(I, "ROMA *DI NOTTE*", 176, 374, 18, 2, 3, glow=8); scrivi(I, "PRIMA IL CAFFÈ, *POI IL MONDO*", 176, 412, 12, 2, 1, glow=6)
    nota(I, "NOTE PICCOLE, SENZA BORDO, *LEGGIBILI*", 176, 446)
    salva(I, f"{OUT}/05_font.png")

if __name__ == "__main__":
    colori.usa("neon")      # i primi cinque fogli restano con i colori del 25/12
    F = dict(stile=stile, elementi=elementi, luci=luci, mondo=mondo, font=font)
    for n in sys.argv[1:] or F: F[n]()
