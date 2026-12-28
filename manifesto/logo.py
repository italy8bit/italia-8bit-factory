"""Il logo di 8BIT ITALY ridisegnato in codice sulla sua griglia (88 x 52 caselle) con i colori della palette Manifesto, e la foto profilo.
  python3 -m manifesto.logo      rifa' tutti i file di brand/ (logo a colori, per fondi chiari, a un colore, SVG, foto profilo)
L'originale mandato da Giulio e' brand/logo_8bit_italy_originale.png. Le proporzioni sono le sue; cambiano solo i colori: Ivory, Green, Tomato."""
from __future__ import annotations
import os
import numpy as np
from PIL import Image
from . import colori
from .base import alone, disco, sposta
from .copertina import B, H, W, X, Y, fondo_di, raggi, tono
CW, CH = 88, 52; DOVE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand"); NAVY = colori._toni("101B35")[0]; esa = lambda c: "#%02X%02X%02X" % tuple(int(v) for v in c)
SCRITTA, VERDE, BIANCO, ROSSO, ITALY = 1, 2, 3, 4, 5
PICCOLE = {"I": ["##"] * 9, "T": ["########"] * 2 + ["...##..."] * 7, "L": ["##....."] * 7 + ["#######"] * 2,
           "A": ["...##...", "...##...", "..####..", "..####..", ".##..##.", ".##..##.", ".######.", "##....##", "##....##"],
           "Y": ["##....##", "##....##", ".##..##.", ".##..##.", "..####..", "...##...", "...##...", "...##...", "...##..."]}


def griglia():
    """La mappa del logo: 88 x 52 caselle, 0 = vuoto, poi SCRITTA, VERDE, BIANCO, ROSSO, ITALY."""
    G = np.zeros((CH, CW), int)
    def q(x, y, w, h, v=SCRITTA): G[y:y + h, x:x + w] = v
    for x, angoli in ((1, True), (28, False)):      # l'8 e la B: aste da 7, traverse da 6, due finestre 9x6
        q(x, 0, 23, 30); q(x + 7, 6, 9, 6, 0); q(x + 7, 18, 9, 6, 0)
        for lato in ((x, x + 19) if angoli else (x + 19,)):
            for y in (0, 13, 26): q(lato, y, 4, 4, 0)
    q(55, 0, 7, 30); q(66, 0, 21, 6); q(73, 0, 7, 30)      # I, T
    for r in range(5):      # la bandierina, con i due tagli in diagonale
        a, b = 29 - (r + 1) // 2, 62 - (r + 1) // 2; q(0, 34 + r, a - 1, 1, VERDE); q(a, 34 + r, b - 1 - a, 1, BIANCO); q(b, 34 + r, CW - b, 1, ROSSO)
    for c, centro in zip("ITALY", (7, 21, 39, 57, 74)):
        m = np.array([[v == "#" for v in r] for r in PICCOLE[c]]); x = centro - m.shape[1] // 2; G[43:52, x:x + m.shape[1]][m] = ITALY
    return G


def colori_di(tipo="colore"):
    """colore = per fondi scuri; scuro = per fondi chiari (lettere Navy); uno = tutto Ivory."""
    a, v, r = tono("bianco", 6), tono("verde", 3), tono("rosso", 3); s = NAVY if tipo == "scuro" else a
    return {9: NAVY, SCRITTA: s, VERDE: a if tipo == "uno" else v, BIANCO: a, ROSSO: a if tipo == "uno" else r, ITALY: s}


def mappa(tipo="colore"):
    """La griglia; sui fondi chiari la bandierina ha una cornice Navy, se no il suo bianco sparirebbe."""
    G = griglia()
    if tipo == "scuro": G = np.pad(G, ((0, 0), (1, 1))); z = G[33:40]; z[z == 0] = 9
    return G


def piatto(q, tipo="colore", margine=6):
    """Il logo piatto, sfondo trasparente, q pixel per casella."""
    G = np.pad(mappa(tipo), margine); o = np.zeros(G.shape + (4,), np.uint8); C = colori_di(tipo)
    for k, c in C.items(): o[G == k] = [*(int(v) for v in c), 255]
    return Image.fromarray(o).resize((o.shape[1] * q, o.shape[0] * q), 0)


def svg(tipo="colore"):
    G = mappa(tipo); CW = G.shape[1]; C = colori_di(tipo); R = []
    for y in range(CH):
        x = 0
        while x < CW:
            k = G[y, x]; e = x
            while e < CW and G[y, e] == k: e += 1
            if k: R.append([x, y, e - x, 1, k])
            x = e
    U = []      # righe uguali una sotto l'altra = un rettangolo solo
    for r in R:
        p = next((u for u in U if u[0] == r[0] and u[2] == r[2] and u[4] == r[4] and u[1] + u[3] == r[1]), None)
        if p: p[3] += 1
        else: U.append(r)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CW} {CH}" shape-rendering="crispEdges">' + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{esa(C[k])}"/>' for x, y, w, h, k in U) + "</svg>\n"


def profilo(fondo="azzurro", q=3, spessore=8, gira=.12, n=13, lato=340):
    """La foto profilo: 340x340 nativi, tutto dentro al cerchio dei social. Raggi, logo di cartone con lo spessore, alone a puntini."""
    img = raggi(fondo, (180, 320), n, gira)
    G = np.kron(griglia(), np.ones((q, q), int)); M = np.zeros((H, W), int); y0, x0 = 320 - G.shape[0] // 2 - 4, 180 - G.shape[1] // 2 - 2; M[y0:y0 + G.shape[0], x0:x0 + G.shape[1]] = G
    F = M > 0; E = np.zeros_like(M)      # E = lo spessore, col numero del pezzo a cui appartiene
    for k in range(spessore, 0, -1): s = sposta(M, k, round(k * .55), 0); s = np.where((s == ITALY) & (k > spessore // 2), 0, s); E = np.where(s > 0, s, E)
    P = F | (E > 0); b = P.copy()
    for dy, dx in disco(4): b |= sposta(P, dy, dx, False)
    d = b.copy()
    for dy, dx in disco(5): d |= sposta(b, dy, dx, False)
    e = d.copy()
    for dy, dx in disco(5): e &= sposta(d, dy, dx, False)
    b |= e      # le fessure piccole (le finestre dell'8 e della B) diventano Navy piene, senza puntini
    alone(img, ~b, b, [NAVY, NAVY], 13, .9); img[b] = NAVY; fianco = (E > 0) & ~F; luce = fianco & sposta(F, 2, 1, False)
    L = {SCRITTA: "rosso", ITALY: "rosso", BIANCO: "bianco", VERDE: "verde", ROSSO: "rosso"}
    for k, f in L.items(): z = fianco & (E == k); img[z] = tono(f, 2 if f == "bianco" else 1); img[z & luce] = tono(f, 3 if f == "bianco" else 2)
    for k, su, giu in ((SCRITTA, colori.ORA.testo[2]["su"][0], colori.ORA.testo[2]["giu"][0]), (ITALY, tono("bianco", 6), tono("bianco", 6)), (BIANCO, tono("bianco", 6), tono("bianco", 5)), (VERDE, tono("verde", 3), tono("verde", 2)), (ROSSO, tono("rosso", 3), tono("rosso", 2))):
        z = M == k; ys = np.where(z.any(1))[0]; u = np.clip((Y - ys[0]) / len(ys) * 2.2 - .75, 0, 1); img[z] = su; img[z & (u > B)] = giu
    m = (W - lato) // 2; return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[320 - lato // 2:320 + lato // 2, m:m + lato]).resize((lato * 4, lato * 4), 0)


if __name__ == "__main__":
    os.makedirs(DOVE, exist_ok=True); f = lambda n: os.path.join(DOVE, n)
    for tipo, nome in (("colore", "logo_8bit_italy"), ("scuro", "logo_8bit_italy_fondi_chiari"), ("uno", "logo_8bit_italy_un_colore")): piatto(20, tipo).save(f(nome + ".png"), optimize=True); open(f(nome + ".svg"), "w").write(svg(tipo))
    profilo().save(f("foto_profilo.png"), optimize=True); print("\n".join(sorted(os.listdir(DOVE))))
