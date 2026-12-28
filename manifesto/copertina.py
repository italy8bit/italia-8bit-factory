"""Le copertine (thumbnail) di Manifesto: 1080x1920, disegnate dallo stesso motore dei film, un file di poche righe per ogni copertina.
  python3 -m manifesto.copertina <nome> [<nome> ...]      legge copertine/<nome>.json e fa png/copertine/<nome>.png
Lo stampo e' sempre lo stesso: sfondo di UN colore (la tinta del film), soggetto a colori pieni con il bordo avorio, scritta gigante di massimo 4 parole, cartellino con luogo e data, firma.
Quello che conta sta nel riquadro centrale 3:4 (y 80-560 dei 640): e' quanto mostrano le griglie di Instagram e TikTok.
Il file, per esempio copertine/bill_of_rome_2_solo.json:
  {"schema": "solo", "tinta": "rosso", "cartellino": "ROME, 44 B.C.", "titolo": ["WHO", "*PAID?*"], "chi": "cesare", "faccia": "colpevole", "gesto": "boh"}
schema = solo (un viso) | duello (due visi: "chi", "faccia", "gesto" e "tinta" sono liste di due) | cosa (chi tiene o mostra un oggetto: "cose" come nella regia).
tinta = rosso | azzurro | giallo | verde | notte. Se manca la sceglie il preset, guardando copertine/feed.json (le copertine scelte, dalla prima all'ultima): cinque colori in giro fisso, cosi' nel profilo due vicine non sono mai uguali.
  python3 -m manifesto.copertina --feed      disegna la griglia del profilo e dice se due copertine vicine hanno lo stesso colore
titolo = una riga per voce, la *parola chiave* in giallo, massimo 4 parole in tutto. La testa si mette da sola sotto la scritta.
Per ritoccare: "zoom" (1.1 = piu' vicino), "copre" (quanti pixel di scritta copre la testa), "alto" (altezza delle lettere), "vestito", "centro" dei raggi, "posa" (qualunque voce della regia, vince su tutto)."""
from __future__ import annotations
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from . import colori
from .base import alone, bayer, disco, sposta
from .font import riga
from .video import disegna, QUI
W, H = 360, 640; FAM = dict(suolo=0, verde=1, bianco=2, rosso=3, azzurro=4, blu=5); B = bayer(H, W); Y, X = np.mgrid[:H, :W]
tono = lambda fam, k: colori.ORA.scala[FAM[fam]][k]
GIRO = ["rosso", "azzurro", "giallo", "verde", "notte"]; SOLE = colori._toni("6E4A1F 9C6A2A C48A38 DDA548 EAB957 F3CE80 F9E8BE")      # l'ordine dei colori nel profilo; SOLE = le ombre e le luci del Sun
fondo_di = lambda t, k: SOLE[k] if t == "giallo" else tono("blu" if t == "notte" else t, k)      # i toni dello sfondo
LATO = dict(giallo="rosso", notte="azzurro"); LUCE = dict(giallo="bianco", notte="azzurro")      # il fianco delle lettere e il controluce, dove il colore dello sfondo non si staccherebbe


def sfuma(v, toni):
    """v da 0 a 1 -> uno dei toni, con i puntini fra l'uno e l'altro."""
    k = np.clip(v, 0, .9999) * (len(toni) - 1); i = np.floor(k).astype(int); i += (k - i) > B; return np.asarray(toni)[np.clip(i, 0, len(toni) - 1)]


def raggi(fam, c, n=13, gira=.12, disco_r=0):
    """Il sole di carta dei vecchi manifesti: raggi a due toni, piu' scuri verso i bordi, e un disco dietro alla testa."""
    dx, dy = X - c[0], Y - c[1]; r = np.hypot(dx, dy); a = np.arctan2(dy, dx) + gira; chiaro = np.floor(a / (2 * np.pi) * 2 * n).astype(int) % 2 == 0; v = np.clip(1.02 - r / 470, 0, 1); T = [fondo_di(fam, k) for k in range(5)]
    img = np.where(chiaro[..., None], sfuma(v * .95, T[1:5]), sfuma(v * .80, T[0:4])).astype(float)
    if disco_r: img[r <= disco_r] = sfuma(.55 + .45 * (disco_r - r) / disco_r, [fondo_di(fam, 4), fondo_di(fam, 5)])[r <= disco_r]; img[(r > disco_r) & (r <= disco_r + 3)] = tono("bianco", 6)
    return img


def taglio(a, b):
    """Il duello: due mondi divisi da un taglio in diagonale. I raggi partono dal centro."""
    A, C = raggi(a, (180, 380), 11), raggi(b, (180, 380), 11); m = 180 - (Y - 380) * .16; s = X < m; img = np.where(s[..., None], A, C); img[np.abs(X - m) <= 2] = tono("bianco", 6); return img


def soggetto(posa):
    """Chi posa, scontornato: pixel e maschera. Lo studio e' js/luoghi/copertina.js."""
    z = dict(luogo="copertina", pelle=2, inquadra=[dict(da=0, trema=0) | posa["cam"]]) | {k: v for k, v in posa.items() if k not in ("cam", "t")}
    (F, _), = disegna([dict(file="regista", nome="scena", w=W, h=H, tempi=[posa.get("t", 1.2)], opz=z)], processi=1); F = F[0, ..., :3]
    vuoto = (F == tono("suolo", 1)).all(-1); g = np.pad(vuoto, 1, constant_values=True); im = Image.fromarray((g * 255).astype(np.uint8)).copy(); ImageDraw.floodfill(im, (0, 0), 128); a = np.asarray(im) == 255; cuore = a.copy()
    for dy, dx in disco(2): cuore &= sposta(a, dy, dx, False)
    while cuore.any(): y, x = np.argwhere(cuore)[0]; ImageDraw.floodfill(im, (int(x), int(y)), 128); cuore &= np.asarray(im) != 128      # i buchi chiusi (fra il braccio e i capelli) sono sfondo anche loro
    return F, np.asarray(im)[1:-1, 1:-1] != 128


def incolla(img, F, m, bordo=3, glow=None):
    """Il soggetto col bordo avorio (si stacca anche piccolo piccolo) e, fuori, un alone scuro a puntini."""
    b = m.copy()
    for dy, dx in disco(bordo): b |= sposta(m, dy, dx, False)
    alone(img, ~b, b, glow or [colori._toni("101B35")[0]] * 2, 11, .9); img[b & ~m] = tono("bianco", 6); img[m] = F[m]


def blocco(righe, y, largo=316, alto=None, tratto=None, x=180, spazio=9):
    """Il blocco della scritta: ogni riga riempie la larghezza, il tratto e' uguale per tutte, come nei manifesti. alto = altezza delle righe. Torna la mappa: 1 avorio, 2 parola chiave."""
    n = len(righe); alto = alto or [min(84, 178 // n)] * n; alto = alto if isinstance(alto, list) else [alto] * n; M = np.zeros((H, W), int)
    for t, h in zip(righe, alto):
        s = tratto or round(min(alto) * .235); scelta = None
        for w in range(int(h * 1.12), 14, -1):      # lettere strette = tratto piu' sottile: i buchi restano aperti
            q = min(s, round(w * .30)); m, su = riga(t, h, max(3, round(q * .55)), (q, w))
            if m.shape[1] <= largo: scelta = m, su; break
        m, su = scelta or riga(t, h, 3, (4, 14)); x0 = x - m.shape[1] // 2; a = y - su; r = m[max(0, -a):, max(0, -x0):][:H - max(0, a), :W - max(0, x0)]; q = M[max(0, a):max(0, a) + r.shape[0], max(0, x0):max(0, x0) + r.shape[1]]; q[r > 0] = r[r > 0]; y += h + spazio
    return M


def stampa(img, M, fam="rosso", spessore=7, contorno=3):
    """La scritta: faccia avorio (gialla la parola chiave), spessore di cartone verso il basso, contorno Navy."""
    navy = colori._toni("101B35")[0]; giallo = fam == "giallo"; fam = LATO.get(fam, fam); F = M > 0; P = F.copy(); E = np.zeros_like(F)
    for k in range(1, spessore + 1): E |= sposta(F, k, round(k * .55), False)
    P |= E; b = P.copy()
    for dy, dx in disco(contorno): b |= sposta(P, dy, dx, False)
    alone(img, ~b, b, [navy, navy], 9, .8); img[b] = navy; lato = E & ~F; img[lato] = tono(fam, 1); img[lato & sposta(F, 2, 1, False)] = tono(fam, 2)
    ys = np.where(F.any(1))[0]; C = colori.ORA.testo
    for k, c in ((1, C[2]), (2, C[3])):
        if k == 2 and giallo: c = dict(su=[tono("rosso", 3)], giu=[tono("rosso", 2)])      # sul giallo la parola chiave e' rossa
        q = M == k; img[q] = c["su"][0]; righe = np.where(q.any(1))[0]
        if len(righe): 
            tagli = np.split(righe, np.where(np.diff(righe) > 1)[0] + 1)      # ogni riga ha la sua luce: chiara sopra, piu' calda sotto, coi puntini in mezzo
            for t in tagli: u = np.clip((Y - t[0]) / max(1, len(t)) * 2.2 - .75, 0, 1); z = q & (Y >= t[0]) & (Y <= t[-1]) & (u > B); img[z] = c["giu"][0]


def cartellino(img, testo, y, x=180, h=13, fam="sole"):
    """Il cartellino: luogo e data, Navy su giallo."""
    m, su = riga(testo, h); m = m > 0; w = m.shape[1] + 18; x0 = x - w // 2; navy = colori._toni("101B35")[0]; img[y - 2:y + h + 14, x0 - 2:x0 + w + 2] = navy; img[y:y + h + 12, x0:x0 + w] = colori._toni(colori.SUN)[0] if fam == "sole" else tono(fam, 6); r = m[su:su + h + 3]; q = img[y + 6:y + 6 + r.shape[0], x0 + 9:x0 + 9 + r.shape[1]]; q[r] = navy


def firma(img, y=588):
    """@8BITITALY e la bandierina su una targhetta Navy: uguali su tutte, si leggono sopra qualunque cosa."""
    m, su = riga("@8BITITALY", 12); m = m[su:] > 0; w = m.shape[1] + 20; x0 = 180 - w // 2; navy = colori._toni("101B35")[0]; img[y - 2:y + 29, x0 - 2:x0 + w + 2] = tono("bianco", 6); img[y:y + 27, x0:x0 + w] = navy
    q = img[y + 6:y + 6 + m.shape[0], x0 + 10:x0 + 10 + m.shape[1]]; q[m] = tono("bianco", 6); a = [x0 + round(w * k / 3) for k in range(4)]
    for k, c in enumerate(("verde", "bianco", "rosso")): img[y + 23:y + 27, a[k]:a[k + 1]] = tono(c, 6 if c == "bianco" else 3)


def posa_di(c):
    """Dallo schema alla posa completa: dove stanno, dove guardano, da dove li prende la camera."""
    due = c["schema"] == "duello"; L = lambda k, no=None: [c.get(k, no)] if not due else c.get(k, [no, no]); N = ["a", "b"][:1 + due]; zoom = c.get("zoom", 1.); t = c["tinta"]; t = [t, t] if due and isinstance(t, str) else t      # duello su un colore solo: niente taglio
    chi = {n: dict(attore=a, opzioni=dict(carnagione=2), dove=[(-.40, .40)[i], 0, (34, -34)[i]] if due else [.20, -.4, -16] if c["schema"] == "cosa" else "centro", guarda=[(.5, -.5)[i], 1.40, 1.1] if due else "noi") | (dict(vestito=v) if v else {}) for i, (n, a, v) in enumerate(zip(N, L("chi"), L("vestito")))}
    cam = dict(solo=dict(pos=[.16, 1.55, 2.72], guarda=[0, 1.58, 0], fov=34.5), duello=dict(pos=[0, 1.55, 3.7], guarda=[0, 1.60, 0], fov=34), cosa=dict(pos=[-.12, .78, 2.15], guarda=[-.02, 1.47, -.4], fov=48))[c["schema"]]; cam["pos"] = [g + (p - g) / zoom for p, g in zip(cam["pos"], cam["guarda"])]
    gesti = {n: [[-9, *g]] if isinstance(g, list) else [[-9, g]] for n, g in zip(N, L("gesto", "fermo"))}; q = dict(chi=chi, facce={n: [[-9, f]] for n, f in zip(N, L("faccia", "neutra"))}, azioni=gesti, set=dict(dietro=LUCE.get(t[0], t[0]), dietro2=LUCE.get(t[1], t[1])) if due else dict(dietro=LUCE.get(t, t)), cam=cam)
    if c.get("cose"): q["cose"] = c["cose"]
    return q | c.get("posa", {})


def copertina(c):
    t = c["tinta"]; t = [t] if isinstance(t, str) else t; n = len(c["titolo"]); y = c.get("y", 121); M = blocco(c["titolo"], y, c.get("largo", 316), c.get("alto", 62 if n < 3 else 46), c.get("tratto")); fondo = np.where(M.any(1))[0].max() + 7
    q = posa_di(c); F, m = soggetto(q); alto = np.where(m.sum(1) > 14)[0][0]; giu = fondo - c.get("copre", dict(solo=16, duello=-14, cosa=8)[c["schema"]]) - alto      # quanto deve scendere la testa
    if abs(giu) > 2: k = q["cam"]; d = giu * 2 * math.dist(k["pos"], k["guarda"]) * math.tan(math.radians(k["fov"] / 2)) / H; q["cam"] = k | dict(pos=[k["pos"][0], k["pos"][1] + d, k["pos"][2]], guarda=[k["guarda"][0], k["guarda"][1] + d, k["guarda"][2]]); F, m = soggetto(q)
    ce = c.get("centro", [180, 385]); img = taglio(*t) if len(t) > 1 else raggi(t[0], ce, c.get("raggi", 13), c.get("gira", .12)); stampa(img, M, t[0]); incolla(img, F, m)      # la testa sta davanti alla scritta: profondita'
    if c.get("cartellino"): cartellino(img, c["cartellino"], y - 34)
    firma(img); return np.clip(img, 0, 255).astype(np.uint8)


def salva(img, p): os.makedirs(os.path.dirname(p), exist_ok=True); Image.fromarray(img).resize((W * 3, H * 3), 0).save(p, optimize=True); return p


def leggi(n):
    """Il file di una copertina; se la tinta manca prende quella che nel profilo non si vede da piu' tempo."""
    c = json.load(open(os.path.join(QUI, "copertine", n + ".json"), encoding="utf8"))
    if "tinta" not in c:
        F = json.load(open(os.path.join(QUI, "copertine", "feed.json"), encoding="utf8")); F = F[:F.index(n)] if n in F else F; usate = [t for x in F for t in ([leggi(x)["tinta"]] if isinstance(leggi(x)["tinta"], str) else leggi(x)["tinta"][:1])]
        libere = sorted(GIRO, key=lambda t: (len(usate) - 1 - usate[::-1].index(t) if t in usate else -1, GIRO.index(t))); c["tinta"] = libere[:2] if c["schema"] == "duello" else libere[0]
    return c


def png(n): return os.path.join(QUI, "png", "copertine", n + ".png")


def feed(nomi, p, col=3):
    """La griglia del profilo (ritaglio 3:4, la piu' nuova in alto a sinistra). Torna le coppie di vicine con lo stesso colore."""
    N = nomi[::-1]; T = [leggi(n)["tinta"] for n in N]; T = [t if isinstance(t, str) else t[0] for t in T]; g = Image.new("RGB", (col * 366 - 6, -(-len(N) // col) * 486 - 6), (16, 27, 53))
    for k, n in enumerate(N): g.paste(Image.open(png(n)).convert("RGB").crop((0, 240, 1080, 1680)).resize((360, 480), 1), (k % col * 366, k // col * 486))
    g.save(p); return [(N[k], N[j], T[k]) for k in range(len(N)) for j in ([k + 1] if k % col < col - 1 else []) + [k + col] if j < len(N) and T[j] == T[k]]


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    if sys.argv[1:2] == ["--feed"]:
        q = sys.argv[2:] or json.load(open(os.path.join(QUI, "copertine", "feed.json"), encoding="utf8")); v = feed(q, png("griglia_profilo")); print(png("griglia_profilo")); print("\n".join(f"VICINE UGUALI: {a} e {b} ({t})" for a, b, t in v) or "ok: nessuna copertina vicina ha lo stesso colore"); sys.exit()
    def fai(n): c = leggi(n); return salva(copertina(c), png(n)) + "   " + str(c["tinta"])
    with ThreadPoolExecutor(3) as ex: print("\n".join(ex.map(fai, sys.argv[1:])))
