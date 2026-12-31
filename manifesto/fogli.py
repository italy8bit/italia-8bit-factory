"""I fogli di Manifesto. Uso: python3 -m manifesto.fogli [identita|oggetti|strada|case|persone|gesti|font|luci|colori|giorno|pelle|pelle_colorata|luoghi|costumi|volti|alex|alex_facce|gioconda]  (senza nome: tutti)
Escono in manifesto/png/: 00 la carta d'identita', 06-12 la libreria, 13 la prova dei colori, 14 il giorno, 15 le ombre sulla pelle, 16 i luoghi pronti, 17 i costumi, 18 le facce nuove, 19 e 20 la pelle a colori, 22 e 23 Alex in 3D, 24 la Gioconda dal quadro vero (01-05 sono in prima_versione/png/).
I movimenti di camera stanno nelle schede di regia (schede.py) e nel filmato "In piazza"."""
from __future__ import annotations
import glob, json, os, re, sys
import numpy as np
from PIL import Image
from . import colori, NOME, VERSIONE
from .base import salva
from .font import scrivi
from .testi import disegna as scrivi_testi
from .video import disegna, QUI
OUT = os.path.join(QUI, "png"); PROC = 4
BLU = colori.ORA.scala[0]
BAGNI = len(re.findall(r"(?m)^  \w+(?=\(t|:)", open(os.path.join(QUI, "js", "elementi", "bagnanti.js"), encoding="utf8").read()))
GESTI = len(re.findall(r"(?m)^  \w+(?=\(t|:)", open(os.path.join(QUI, "js", "elementi", "persone.js"), encoding="utf8").read().partition("export const ANIME = {")[2].partition("\n};")[0]))


def foglio(titolo, sotto, w=640, h=480):
    I = np.zeros((h, w, 3), np.uint8); I[:] = colori.ORA.scala[0][1]
    scrivi(I, titolo, 16, 12, 18, 2, 3, glow=7); scrivi(I, sotto, w - 16, 16, 10, 2, 1, "d", contorno=0); return I


def posa(I, im, x, y, cornice=False):
    h, w = im.shape[:2]
    if cornice: I[y - 2:y + h + 2, x - 2:x + w + 2] = colori.ORA.scala[0][3]
    I[y:y + h, x:x + w] = im


def nota(I, t, x, y, c=2, k=1, a="s", h=10): scrivi(I, t, x, y, h, c, k, a, contorno=0)      # c = 2 avorio, gli altri giallo


def griglia(I, voci, col, w, h, y0, passo_y, file="catalogo", nome="uno", x0=None, etichette=True):
    """voci = [(etichetta, opz, t)]. Un riquadro per elemento."""
    R = disegna([dict(file=file, nome=nome, w=w, h=h, tempi=[t], opz=o) for _e, o, t in voci], processi=PROC); L = I.shape[1]; g = (L - 32 - col * w) // max(1, col - 1); x0 = 16 if x0 is None else x0
    for i, ((e, _o, _t), (F, _x)) in enumerate(zip(voci, R)):
        x, y = x0 + i % col * (w + g), y0 + i // col * passo_y; posa(I, F[0][..., :3], x, y)
        if etichette: nota(I, e, x + w // 2, y + h + 4, a="c")


U = lambda e, giro=28, t=0., **o: dict(e=e, giro=giro) | o
OGGETTI = [("MOKA", U("moka", 35), 0), ("ESPRESSO", U("tazzina", 25), 0), ("CORNETTO", U("cornetto", 172, alt=36), 0), ("CANNOLO", U("cannolo"), 0), ("PIZZA", U("pizzaTonda", 20, alt=38), 0), ("SPAGHETTI", U("spaghetti", 30), 0),
           ("GELATO", U("gelato"), 0), ("POMODORO", U("pomodoro"), 0), ("BASILICO", U("basilico"), 0), ("ANGURIA", U("anguria", 30), 0), ("PARMIGIANO", U("parmigiano", 35), 0), ("VINO", U("calice"), 0),
           ("FIASCO", U("fiasco"), 0), ("OLIO", U("bottigliaOlio"), 0), ("MACCHINA BAR", U("macchina", 24), 0), ("MANDOLINO", U("mandolino", 24), 0), ("RADIO", U("radio", 24), 0), ("TELEVISORE", U("televisore", 24), 0),
           ("FOTOCAMERA", U("fotocamera", 24), 0), ("VALIGIA", U("valigia", 28), 0), ("OMBRELLO", U("ombrello"), 0), ("MASCHERA", U("maschera", 18), 0), ("PALLONE", U("pallone"), 0), ("SOSPESO", U("tazzina", 25, o=dict(spirito=True, pieno=0), su=.5), 0)]
STRADA = [("SCOOTER", U("scooter", 60), 0), ("AUTO", U("auto", 55), 0), ("MOTOCARRO", U("motocarro", 50), 0), ("BICI", U("bici", 60), 0), ("TRENO", U("treno", 55), 0), ("JET", U("jet", 40, su=1.2), 0),
          ("GONDOLA", U("gondola", 50), 0), ("BARCA", U("barca", 45), 0), ("LAMPIONE", U("lampione"), 0), ("PANCHINA", U("panchina", 30), 0), ("TAVOLINO", U("tavolino"), 0), ("OMBRELLONE", U("ombrellone"), 0),
          ("FONTANA", U("fontana"), 0), ("EDICOLA", U("edicola", 30), 0), ("BANCARELLA", U("bancarella", 28), 0), ("SEMAFORO", U("semaforo", 24), 0), ("LANTERNA", U("lanterna", 40, su=.6), 0), ("GATTO", U("gatto", 24), 0),
          ("PINO", U("pino"), 0), ("ULIVO", U("ulivo"), 0), ("ARANCIO", U("arancio"), 0), ("VITE", U("vite", 24), 0), ("MONTAGNE", U("montagna", 20), 0), ("VULCANO", U("vesuvio", 10), 0),
          ("FORNO", U("forno", 24), 0), ("TAVOLATA", U("tavolata", 20), 0), ("LUMINARIE", U("luminarie", 14, o=dict(da=[-2.2, 1.7, 0], a=[2.2, 1.7, 0], passo=.42, r=.15, molle=.7)), 0), ("PARAPETTO", U("parapetto", 26, o=dict(l=3.4)), 0), ("CIPRESSO", U("cipresso"), 0), ("PAPAVERO", U("papavero", 20), 0)]
CASE = [("CASA", U("casa", 30), 0), ("BURANO", U("burano", 28), 0), ("PALAZZO", U("palazzo", 28), 0), ("CASALE", U("casale", 26), 0), ("TRULLO", U("trullo", 20), 0),
        ("CHIESA", U("chiesa", 26), 0), ("BAR", U("bar", 24), 0), ("TORRE", U("torre", 32), 0), ("RIFUGIO", U("rifugio", 28), 0), ("PONTE", U("ponte", 28), 0),
        ("COLOSSEO", U("colosseo", 24), 0), ("PISA", U("pisa", 10), 0), ("DUOMO", U("duomo", 30), 0), ("TEMPIO", U("tempio", 32), 0), ("FARO", U("faro", 20), 0),
        ("CAMPANILE", U("campanile", 28), 0), ("ACQUEDOTTO", U("acquedotto", 26), 0), ("SOTTOPORTICO", U("sottoportico", 24), 0), ("PANNI STESI", U("panni", 18), 0), ("CASA IN FIORE", U("casa", 26, o=dict(muro="rosso", infissi="bianco", coperto="verde", tipo="padiglione", balconi=[[1, 0], [1, 1]], porta=0, seme=5)), 0)]
PERSONE = [("BARISTA", "barista", "numero", 0), ("CLIENTE", "cliente", "saluta", 0), ("NONNA", "nonna", "fianchi", 0), ("PIZZAIOLO", "pizzaiolo", "gira", 0), ("VIGILE", "vigile", "stop", 0), ("GONDOLIERE", "gondoliere", "fermo", 0), ("TURISTA", "turista", "boh", .6), ("SIGNORA", "signora", "chevuoi", .1),
           ("IMPIEGATO", "impiegato", "telefono", 0), ("NONNO", "nonno", "conte", 0), ("MUSICISTA", "musicista", "suona", 0), ("CAMERIERE", "cameriere", "serve", 0), ("RAGAZZA", "ragazza", "balla", .25), ("CONTADINO", "contadino", "ok", 0), ("SCOOTERISTA", "scooterista", "saluta", .3), ("BIMBO", "bimbo", "palleggia", .42), ("BIMBA", "bimba", "balla", .1), ("VIAGGIATORE", "viaggiatore", "cammina", .1)]
MANI = [("CHE VUOI", "pigna", {}), ("OK", "ok", {}), ("UNO", "punta", {}), ("DUE", "due", {}), ("APERTA", "aperta", {}), ("PUGNO", "pugno", {}), ("PRENDE", "presa", {}), ("RIPOSO", "rilassata", {})]


def oggetti(): I = foglio("OGGETTI", "24 COSE, *TUTTE TRASLUCIDE*", 960, 720); griglia(I, OGGETTI, 6, 150, 146, 44, 168); salva(I, f"{OUT}/06_oggetti.png", 2)
def strada(): I = foglio("STRADA E NATURA", "30 ELEMENTI PER LE SCENE", 960, 888); griglia(I, STRADA, 6, 150, 146, 44, 168); salva(I, f"{OUT}/07_strada_natura.png", 2)
def case(): I = foglio("CASE E MONUMENTI", "20 EDIFICI, FINESTRE *ACCESE*", 960, 944); griglia(I, CASE, 5, 182, 200, 44, 224); salva(I, f"{OUT}/08_case.png", 2)
def persone():
    I = foglio("PERSONE", "18 PERSONAGGI, *BRACCIA E MANI VERE*", 1440, 760); R = disegna([dict(file="mani", nome="fila", w=1408, h=316, tempi=[0], opz=dict(gente=[[c, a, t] for _n, c, a, t in PERSONE[i:i + 9]], passo=1.19)) for i in (0, 9)], processi=2)
    for r, (F, _x) in enumerate(R):
        posa(I, F[0][..., :3], 16, 44 + r * 354)
        for i, (n, *_r) in enumerate(PERSONE[r * 9:r * 9 + 9]): nota(I, n, int(720 + (i - 4) * 1.19 * 316 / 2.45), 44 + r * 354 + 320, a="c")
    salva(I, f"{OUT}/09_persone.png", 2)


RIGHE = [("CHE VUOI", 3, 13, 1.29, dict(chi="nonna", anima="chevuoi"), (0, .125, .25, .375)), ("BUONO", 1, 14.4, 1.33, dict(chi="ragazza", anima="bacio"), (.2, .7, 1.1, 1.35)), ("BOH", 2, 15, 1.22, dict(chi="nonno", anima="boh"), (0, .5, .8, 1.2)),
         ("BEVE", 4, 14.6, 1.38, dict(chi="barista", anima="beve", tazza=True), (0, 1.0, 1.6, 2.6)), ("CAMMINA", 1, 20, .92, dict(chi="viaggiatore", anima="cammina", giro=72), (0, .25, .5, .75)), ("SUONA", 3, 15, 1.3, dict(chi="musicista", anima="suona"), (0, .06, .12, .19)),
         ("PALLEGGIA", 4, 15.5, .72, dict(chi="bimbo", anima="palleggia"), (0, .14, .26, .4)), ("GIRA LA PIZZA", 2, 18.2, 1.4, dict(chi="pizzaiolo", anima="gira", x=-.13), (0, .25, .5, .75))]


def gesti():
    I = foglio("MANI E GESTI", "5 DITA, 31 GESTI, *A TEMPO*", 960, 888); griglia(I, [(n, dict(forma=f) | o, 0) for n, f, o in MANI], 8, 114, 150, 44, 0, "mani", "mano")
    R = disegna([dict(file="mani", nome="gesto", w=113, h=144, tempi=list(tt), opz=dict(fov=fov, y=y, giro=10) | o) for _n, _c, fov, y, o, tt in RIGHE], processi=PROC)
    for i, ((n, c, *_r), (F, _x)) in enumerate(zip(RIGHE, R)):
        x0, y0 = 16 + i % 2 * 476, 222 + i // 2 * 164
        for j in range(4): posa(I, F[j][..., :3], x0 + j * 113, y0)
        nota(I, n, x0 + 226, y0 + 148, a="c")
    salva(I, f"{OUT}/10_mani_gesti.png", 2)


def font():
    I = foglio("FONT", "MAIUSCOLO, BASE AVORIO, *EVIDENZA GIALLA*", 960, 720)
    for i, (t, c) in enumerate((("ABCDEFGHIJKLMNOPQRS", 2), ("TUVWXYZ0123456789", 2), ("ÀÈÉÌÒÙ!?.,:'+-&%€°♥→", 3))): scrivi(I, t, 480, 48 + i * 42, 26, c, c, "c", glow=9)
    nota(I, "NEON: LE PAROLE SI ACCENDONO *A TEMPO*, UNA PER BATTITO", 16, 184, 2)
    v = [dict(testo="PRIMA IL *CAFFÈ*", da=0, a=9, y=30, h=26, chiave=4, entra="neon", passo=.25)]; fasi = (.0, .27, .53, 1.2)
    for i, t in enumerate(fasi): f = np.zeros((90, 226, 3), np.uint8); f[:] = BLU[2]; scrivi_testi(f, [v[0] | dict(margine=6)], t, 30); posa(I, f, 16 + i * 234, 202)
    nota(I, "TIMBRO: ARRIVA GRANDE E SI FERMA", 16, 306, 2)
    v = [dict(testo="*BASTA!*", da=0, a=9, y=26, h=36, chiave=3, entra="timbro", margine=6)]
    for i, t in enumerate((.0, .034, .1, .5)): f = np.zeros((90, 226, 3), np.uint8); f[:] = BLU[2]; scrivi_testi(f, v, t, 30); posa(I, f, 16 + i * 234, 324)
    for i, (t, c, k, n) in enumerate((("LA *MOKA*", 2, 3, "LA PAROLA CHIAVE"), ("NON SI *LAVA*", 2, 3, "L'ENFASI"), ("RESTA *SOSPESO*", 2, 3, "IL SIGNIFICATO"))): x = (150, 474, 800)[i]; scrivi(I, t, x, 440, 23, c, k, "c", glow=9); nota(I, n, x, 476, a="c")
    for i, (h, t) in enumerate(((44, "TITOLO 44"), (30, "CAPTION 30"), (18, "SOTTOTITOLO 18"), (12, "ETICHETTA 12"))): scrivi(I, t, 16, 506 + (0, 58, 104, 136)[i], h, 2, 2, glow=(12, 10, 7, 0)[i], contorno=2 if h > 14 else 0)
    # la stessa inquadratura affollata, senza e con l'ombra a puntini dietro le parole
    from .film import velo
    F = disegna([dict(file="sospeso", nome="uscita", w=360, h=640, tempi=[4.6], opz={})], processi=1)[0][0][0][30:226, 126:354, :3]
    for i, (vv, n) in enumerate(((0, "SENZA"), (.75, "CON L'OMBRA A PUNTINI"))):
        q, V = F.copy(), [dict(testo="SI LEGGE *SEMPRE*", da=-1, a=9, y=84, h=20, chiave=4, entra="fisso", velo=vv, margine=6)]
        if vv: velo(q, V, 0)
        scrivi_testi(q, V, 0, 30); posa(I, q, 480 + i * 236, 502); nota(I, n, 594 + i * 236, 702, a="c")
    salva(I, f"{OUT}/11_font.png", 2)


LUCI = [("FINESTRA", "finestra", 2, "IL GIORNO CHE ENTRA"), ("LAMPADINA", "lampadina", 2, "CASA, INTIMITÀ"), ("CONTROLUCE", "controluce", 4, "ARRIVA QUALCUNO"), ("TAGLIO", "taglio", 1, "UN DUBBIO"),
        ("CANDELA", "candela", 3, "LA SERA A DUE"), ("NEON", "neon", 3, "LA NOTTE, IL GUAIO"), ("AZZURRA", "azzurra", 4, "IL MARE, L'ATTESA"), ("TRICOLORE", "tricolore", 1, "LA FESTA")]


def luci():
    """Stessa scena, stessa inquadratura, otto luci. Sotto, la piantina: dove sta la lampada."""
    from .schede import pianta
    I = foglio("LUCI", "STESSA SCENA, *8 LUCI*, 8 SIGNIFICATI", 960, 720); R = disegna([dict(file="luci", nome="luci", w=222, h=240, tempi=[.4], opz=dict(luce=k), mappa=True) for _n, k, _c, _d in LUCI], processi=PROC)
    for i, ((n, _k, _c, d), (F, X)) in enumerate(zip(LUCI, R)):
        x, y = 16 + i % 4 * 235, 44 + i // 4 * 336; posa(I, F[0][..., :3], x, y); I[y + 246:y + 316, x:x + 66] = BLU[4]; I[y + 247:y + 315, x + 1:x + 65] = pianta(X, 64, 68, X[0].get("mappa", []), nomi=False, dentro=[(l["pos"][0], l["pos"][2]) for l in X[0]["luci"]])
        scrivi(I, n, x + 76, y + 256, 15, 3, 3, glow=5); nota(I, d, x + 76, y + 284, 2)
    salva(I, f"{OUT}/12_luci.png", 2)


SCENE = [("caffe_sospeso", 2, 3.4), ("caffe_sospeso", 3, 3.2), ("caffe_sospeso", 4, 4.9), ("caffe_sospeso", 7, 4.3), ("piazza", 1, 1.6), ("piazza", 2, 2.2), ("piazza", 3, 1.3), ("piazza", 8, 2.9)]


def campioni(I, x, y):
    """I sei colori con nome, sfumature e codice."""
    C = colori.ORA.scala
    for g, voci in (("ELEMENTI", (("NAVY", colori.NAVY, C[0]), ("BLUE", colori.BLUE, C[4]), ("GREEN", colori.GREEN, C[1]), ("TOMATO", colori.TOMATO, C[3]), ("BIANCHI", colori.IVORY, C[2]))), ("CAPTION", (("IVORY", colori.IVORY, None), ("SUN", colori.SUN, None)))):
        nota(I, g, x, y, 3, h=12)
        for n, c, sc in voci:
            I[y + 20:y + 74, x:x + 100] = [int(c[i:i + 2], 16) for i in (0, 2, 4)]; I[y + 20:y + 74, [x, x + 99]] = I[[y + 20, y + 73], x:x + 100] = C[0][5] if n == "NAVY" else I[y + 21, x + 1]
            if sc is not None:
                for i in range(7): I[y + 77:y + 91, x + round(i * 100 / 7):x + round((i + 1) * 100 / 7)] = sc[i]
            else: nota(I, "BASE" if n == "IVORY" else "*EVIDENZA*", x, y + 79, 2, 3, h=11)
            nota(I, n, x, y + 100, 2, h=13); nota(I, "#" + c, x, y + 120, 2, h=11); x += 110
        x += 14


def scene(voci):
    """Fotogrammi dei filmati con testi e firma: torna una funzione che li rifa' con la tavolozza in uso."""
    from .film import carica, velo, firma
    S = [(next(s for s in carica(f)["scene"] if s["n"] == n), carica(f)["scene_js"], t) for f, n, t in voci]
    R = [F[0][..., :3] for F, _x in disegna([dict(file=js, nome=s["nome"], w=360, h=640, tempi=[s.get("t0", 0) + t]) for s, js, t in S], processi=PROC, grezzi=True)]

    def pronte():
        out = []
        for (s, _j, t), g in zip(S, R): im = colori.ORA.scambia(g).copy(); velo(im, s["testi"], t); scrivi_testi(im, s["testi"], t, 30); firma(im); out.append(im)
        return out
    return pronte


def identita():
    """Un foglio solo: nome, versione, tavolozza, scene, oggetti e persone."""
    from .guarda import quadri
    from . import catalogo, npc, umori
    from .luoghi import nomi as nomi_luoghi
    conta = lambda f, n: (lambda s: len(re.findall(r"(?m)^  \w+: \{", s[s.index(f"export const {n} = {{"):].split("\n};")[0])))(open(os.path.join(QUI, "js", "elementi", f + ".js"), encoding="utf8").read())
    N = npc.nomi(); GENTE = "_cose acconciature alex compagnia corpi gente gesti gioconda guardaroba prese2 cose cose_antiche cose_casa cose_cibo cose_lavoro cose_svago".split()      # qui dentro non ci sono oggetti, oppure si contano per nome (cose)
    I = np.zeros((1436, 1520, 3), np.uint8); I[:] = BLU[1]; x = 16 + scrivi(I, NOME.upper(), 16, 16, 44, 2, 3, glow=12); nota(I, "MOTORE GRAFICO", x + 22, 20, 2, h=13); nota(I, f"VERSIONE {VERSIONE}", x + 22, 42, 3, h=13); campioni(I, 16, 86)
    nota(I, "COSA C'È DENTRO", 850, 86, 3, h=12)
    for i, (n, t) in enumerate(((sum(len(v) for k, v in catalogo.elenco().items() if k not in GENTE) + len(N["cose"]), "OGGETTI E CASE"), (len(nomi_luoghi()), "LUOGHI"), (conta("cast", "VOLTI") + len(N["compagnia"]), "PERSONAGGI"), (len(N["costumi"]), "COSTUMI"), (len(N["atti"]) + len(N["bagni"]), "GESTI A TEMPO"), (len(umori.UMORI), "MUSICHE"), (5 + len(N["compagnia"]), "VOCI CHE RECITANO"), (len(glob.glob(os.path.join(QUI, "regie", "*_voce.json"))), "FILM CON LA VOCE"))):
        x, y = 850 + i // 4 * 340, 110 + i % 4 * 28; scrivi(I, str(n), x + 30, y, 17, 3, 3, "d", glow=5); nota(I, t, x + 42, y + 3, 2, h=12)
    for i, p in enumerate(quadri([("bill_of_rome", 5.7), ("bill_of_rome", 16.0), ("italian_goodbye", 12.2), ("two_hours", 45.4)])): posa(I, p, 16 + i * 376, 232)
    E = [e for e in OGGETTI + STRADA + CASE if e[0] in ("MOKA", "PIZZA", "MANDOLINO", "GONDOLA", "MOTOCARRO", "COLOSSEO", "PISA", "DUOMO")]; griglia(I, E, 8, 176, 176, 892, 0)
    G = [("fiamma", None), ("nonna", None), ("zio", None), ("bimbo", None), ("narratore", None), ("cesare", None), ("romano", "centurione"), ("leonardo", None), ("donna", "dama"), ("uomo", "veneziano"), ("garibaldi", None)]
    F = disegna([dict(file="cast", nome="fila", w=1520, h=332, tempi=[.4], opz=dict(pelle=2, passo=.84, y=1.0, altezza=2.15, gente=[dict(chi=c, vestito=v, giro=(18, -14)[i % 2]) for i, (c, v) in enumerate(G)]))], processi=1)[0][0][0][..., :3]; posa(I, F, 0, 1104)
    salva(I, f"{OUT}/00_manifesto.png", 2)


def tavolozza():
    """Le scene piu' piene dei due filmati con i colori nuovi; in alto i sei colori con le loro ombre e luci, e le stesse scene con i colori di prima."""
    pronte = scene(SCENE); ora = pronte(); nome = colori.usa("neon"); prima = pronte(); colori.usa(nome); C = colori.ORA.scala; T0 = 232
    I = np.zeros((T0 + 2 * 640 + 32, 1520, 3), np.uint8); I[:] = C[0][1]; scrivi(I, "I COLORI *NUOVI*", 16, 14, 30, 2, 3, glow=10); nota(I, "STESSE SCENE, STESSE LUCI: CAMBIA SOLO LA *TAVOLOZZA*", 16, 56, 2, 3, h=11)
    campioni(I, 16, 86)
    nota(I, "PRIMA", 822, 40, 2, h=12)
    for i, p in enumerate(prima): I[62:62 + 142, 822 + i * 86:822 + i * 86 + 80] = np.asarray(Image.fromarray(p).resize((80, 142), Image.BOX))
    for i, p in enumerate(ora): posa(I, p, 16 + i % 4 * 376, T0 + i // 4 * 656)
    salva(I, f"{OUT}/13_colori.png", 2); return ora


FIAMMA = dict(ciglia=1.6, occhi=1.3, sorriso=-.6)
GIORNO = [("larga", dict(ora="mattina", atto="gala"), "THE *SEA!*"), ("larga", dict(ora="mezzogiorno", atto="esaspera"), "HOUR *TWO.*"), ("larga", dict(ora="pomeriggio", atto="ciao1"), "*TWO HOURS.*"),
          ("primo", dict(ora="mattina", atto="ciao2", viso=dict(bocca=.9)), "FINALLY!"), ("primo", dict(ora="mezzogiorno", atto="scandalo", x=-.33, ry=.35, ombra=1, nonna=[.36, 1.25, -.5], attoN="sussurra", visoN=dict(bocca=.35), pos=[0, 1.5, 4.0]), "SHE LIVES IN *MILAN*"),
          ("corsa", dict(ora="mezzogiorno"), "I'M *FREE!*", 104), ("primo", dict(ora="pomeriggio", atto="mostra", cabine=1, pesca=1, gira=-.55, x=.06, pos=[-.05, 1.5, 3.75], guarda=[-.05, 1.36, 1.3], viso=dict(bocca=0, **FIAMMA)), "OH *NO.*", 92)]


def giorno():
    """Prova del giorno (27/12): stessi colori, il cielo chiaro. Tre ore della stessa spiaggia e quattro inquadrature di "The Two-Hour Rule"."""
    C = colori.ORA.scala; cielo = json.loads(re.sub(r"([\[ ])([VBRA])(?=,)", lambda m: m[1] + str(dict(V=1, B=2, R=3, A=4)[m[2]]), "{" + ",".join(f'"{n}":{c}' for n, c in re.findall(r"(\w+): \{ cielo: (\[\[.*?\]\])", re.sub(r"(?<=[\[ -])\.(?=\d)", "0.", open(os.path.join(QUI, "scene", "giorno.js"), encoding="utf8").read()))) + "}"))
    I = np.zeros((60 + 2 * 672 + 8, 1520, 3), np.uint8); I[:] = C[0][1]; scrivi(I, "MANIFESTO *DI GIORNO*", 16, 14, 28, 2, 3, glow=9); nota(I, 'PROVA PER "THE TWO-HOUR RULE". NESSUN COLORE NUOVO', 1504, 26, 2, a="d", h=11)
    for i, ((n, o, t, *yt), (F, _x)) in enumerate(zip(GIORNO, disegna([dict(file="giorno", nome=n, tempi=[.6], opz=o) for n, o, *_t in GIORNO], processi=2))):
        im = F[0][..., :3].copy(); scrivi_testi(im, [dict(testo=t, da=0, a=9, y=(yt or [466])[0], h=36, entra="fisso", tavolozza="manifesto_giorno")], 3); k = i + (i > 2); x, y = 16 + k % 4 * 376, 60 + k // 4 * 672; posa(I, im, x, y)
        nota(I, ("MATTINA", "MEZZOGIORNO", "POMERIGGIO", "PRIMO PIANO", "ALL'OMBRA", "IN CORSA", "LA PESCA")[i], x + 180, y + 646, 3 if i < 3 else 2, 3, "c", 13)
    x, y = 16 + 3 * 376, 60; nota(I, "I CIELI", x, y, 3, h=14)
    for j, (n, S) in enumerate(cielo.items()):      # gli stessi toni del video: dall'orizzonte (in basso) in su
        S = [s for s in S if s[0] >= 0]; X = x + j * 122; nota(I, n.upper(), X, y + 24, h=10)
        for q, s in enumerate(S[::-1]): a, b = round(q * 150 / len(S)), round((q + 1) * 150 / len(S)); I[y + 40 + a:y + 40 + b, X:X + 112] = C[int(s[1])][int(s[2])]
    for q, r in enumerate(["COSA CAMBIA", "CIELO: *BLUE*, *IVORY* E *TOMATO* CHIARI", "SABBIA: *IVORY*, OMBRE GRIGIO FREDDO", "SOLE: BIANCO, POI *TOMATO* LA SERA", "SCRITTE: OMBRA *NAVY*, NON ALONE", "", "COSA RESTA UGUALE", "COLORI, BORDI, VETRO, PUNTINI", "PERSONE E OGGETTI", "I FILM DI NOTTE GIÀ FATTI"]):
        if r: nota(I, r, x, y + 216 + q * 24, 3 if q in (0, 6) else 2, 3, h=14 if q in (0, 6) else 10)
    nota(I, "I SEI COLORI", x, y + 476, 3, h=14)
    for i, (n, c) in enumerate((("NAVY", colori.NAVY), ("BLUE", colori.BLUE), ("GREEN", colori.GREEN), ("TOMATO", colori.TOMATO), ("IVORY", colori.IVORY), ("SUN", colori.SUN))): X, Y = x + i % 3 * 122, y + 500 + i // 3 * 74; I[Y:Y + 48, X:X + 112] = C[0][5]; I[Y + 1:Y + 47, X + 1:X + 111] = [int(c[k:k + 2], 16) for k in (0, 2, 4)]; nota(I, n, X, Y + 53, h=10)
    salva(I, f"{OUT}/14_giorno.png", 2)


def pelle():
    """[PROPOSTA] Le ombre della pelle di giorno: grigie come nei film (A) o calde (B). Nessun colore nuovo: B usa il tono piu' chiaro del Tomato."""
    due = [dict(chi="fiamma", vestito="mare", x=-.34, giro=14, gesto="racconta"), dict(chi="nonna", x=.36, z=-.05, giro=-16, gesto="fianchi", faccia="scettica")]
    R = [F[0][..., :3] for F, _x in disegna([dict(file="cast", nome="ombre", w=360, h=440, tempi=[.3], opz=dict(ora=o, gente=due, pelle=k)) for o in ("mezzogiorno", "pomeriggio") for k in (0, .01)], processi=4)]
    I = np.zeros((560, 1520, 3), np.uint8); I[:] = colori.ORA.scala[0][1]; scrivi(I, "LE OMBRE *SULLA PELLE*", 16, 14, 28, 2, 3, glow=9); nota(I, "*PROPOSTA* PER LE SCENE DI GIORNO. DI NOTTE NON CAMBIA NIENTE", 1504, 26, 2, 3, a="d", h=11)
    for i, im in enumerate(R): posa(I, im, 16 + i * 376, 64); nota(I, ("A. COM'È ORA: OMBRA GRIGIA", "*B. OMBRA CALDA*")[i % 2], 16 + i * 376 + 180, 514, 2, 3, "c", 13); nota(I, ("MEZZOGIORNO", "POMERIGGIO")[i // 2], 16 + i * 376 + 180, 536, a="c", h=10)
    salva(I, f"{OUT}/15_pelle.png", 2)


FILM = [      # nome, sotto, scena: un fotogramma "da film" per ogni luogo pronto (le parole sono quelle della regia)
    ("BAR", "SERA", dict(luogo="bar", chi=dict(barista=dict(dove="barista2", guarda="fiamma"), fiamma=dict(dove="banco2", guarda="noi")), azioni=dict(fiamma=[[0, "confida"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("CUCINA", "GIORNO", dict(luogo="cucina", luce="giorno", chi=dict(nonna=dict(dove="fornelloVoltata"), bimbo=dict(dove="tavoloS")), azioni=dict(nonna=[[0, "fianchi"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("UFFICIO", "GIORNO", dict(luogo="ufficio", chi=dict(impiegato=dict(dove="impiegato"), zio=dict(dove="sportello"), nonna=dict(dove="fila1")), azioni=dict(zio=[[0, "chevuoi"]]), facce=dict(zio=[[0, "furiosa"]], impiegato=[[0, "annoiata"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("TRENO", "TRAMONTO", dict(luogo="treno", luce="tramonto", chi=dict(donna=dict(dove="finestraS", guarda="libero"), uomo=dict(dove="finestraD", vestito="completo")), facce=dict(donna=[[0, "pensa"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("AUTO", "NOTTE", dict(luogo="auto", luce="notte", chi=dict(zio=dict(dove="guida", guarda="noi"), nonna=dict(dove="passeggero", guarda="zio")), azioni=dict(zio=[[0, "guida"]]), facce=dict(zio=[[0, "colpevole"]], nonna=[[0, "scettica"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("SOGGIORNO", "TV", dict(luogo="soggiorno", luce="tv", chi=dict(zio=dict(dove="divanoS", guarda="noi"), nonna=dict(dove="divanoC", guarda="noi"), bimbo=dict(dove="divanoD", guarda="noi")), facce=dict(zio=[[0, "spaventata"]], nonna=[[0, "dorme"]], bimbo=[[0, "ride"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("STRADA", "NOTTE", dict(luogo="strada", luce="notte", chi=dict(fiamma=dict(dove="sinistra"), uomo=dict(dove="destra")), azioni=dict(uomo=[[0, "indica"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("PIAZZA", "TRAMONTO", dict(luogo="piazza", luce="tramonto", chi=dict(fiamma=dict(dove="tavoloS"), uomo=dict(dove="tavoloD")), facce=dict(fiamma=[[0, "complice"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("MERCATO", "MATTINA", dict(luogo="mercato", chi=dict(contadino=dict(dove="banco"), nonna=dict(dove="cliente", guarda="contadino")), azioni=dict(nonna=[[0, "nono"]]), facce=dict(nonna=[[0, "scettica"]]), inquadra=[dict(piano="totale", chi="tutti", lato=32)])),
    ("VICOLO", "NOTTE", dict(luogo="vicolo", luce="notte", chi=dict(fiamma=dict(dove=[-1.2, 5.4, -28], guarda="noi", vestito="cappotto")), facce=dict(fiamma=[[0, "scettica"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("SALA DELLA NONNA", "SERA", dict(luogo="sala", chi=dict(nonna=dict(dove="sinistra"), fiamma=dict(dove="destra", vestito="cappotto")), azioni=dict(nonna=[[0, "fianchi"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("SPIAGGIA", "MEZZOGIORNO", dict(luogo="spiaggia", luce="mezzogiorno", chi=dict(fiamma=dict(dove="sinistra", vestito="mare"), nonna=dict(dove="destra")), azioni=dict(nonna=[[0, "orologio"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("CAMPAGNA", "POMERIGGIO", dict(luogo="campagna", chi=dict(nonna=dict(dove="murettoS"), bimbo=dict(dove="murettoD")), facce=dict(nonna=[[0, "contenta"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("MONTAGNA", "ALBA", dict(luogo="montagna", luce="alba", chi=dict(zio=dict(dove="centro", guarda="noi")), azioni=dict(zio=[[0, "sollievo"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("VIA ANNI '50", "NOTTE", dict(luogo="via50", luce="notte", chi=dict(donna=dict(dove="sinistra", vestito="dolcevita"), uomo=dict(dove="destra", vestito="completo")), inquadra=[dict(piano="totale", chi="tutti")])),
    ("TEATRO", "OCCHIO DI BUE", dict(luogo="teatro", chi=dict(fiamma=dict(dove="centro", guarda="noi", vestito="festa")), azioni=dict(fiamma=[[0, "gala"]]), facce=dict(fiamma=[[0, "fiera"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("FORO ROMANO", "MATTINA", dict(luogo="foro", luce="mattina", chi=dict(cesare=dict(dove="sinistra"), romano=dict(dove="destra", vestito="centurione")), inquadra=[dict(piano="totale", chi="tutti")])),
    ("SENATO", "RAGGIO", dict(luogo="senato", luce="raggio", chi=dict(cesare=dict(dove="oratore", guarda="noi")), azioni=dict(cesare=[[0, "racconta"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("ACCAMPAMENTO", "FUOCO", dict(luogo="accampamento", chi=dict(romano=dict(dove="fuocoS", vestito="centurione"), uomo=dict(dove="fuocoD", vestito="legionario")), inquadra=[dict(piano="totale", chi="tutti")])),
    ("BORGO", "TORCE", dict(luogo="borgo", luce="torce", chi=dict(dante=dict(dove="sinistra"), uomo=dict(dove="destra", vestito="popolano")), inquadra=[dict(piano="totale", chi="tutti")])),
    ("BOTTEGA", "GIORNO", dict(luogo="bottega", luce="giorno", chi=dict(leonardo=dict(dove="cavalletto", guarda="donna"), donna=dict(dove="modella", vestito="dama", guarda="noi")), facce=dict(donna=[[0, "complice"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("VENEZIA", "CARNEVALE", dict(luogo="venezia", luce="carnevale", chi=dict(uomo=dict(dove="sinistra", vestito="veneziano"), donna=dict(dove="destra", vestito="damaVeneziana")), inquadra=[dict(piano="totale", chi="tutti")])),
    ("NAVE", "ALBA", dict(luogo="nave", luce="alba", chi=dict(colombo=dict(dove="timone", guarda="orizzonte")), facce=dict(colombo=[[0, "fiera"]]), inquadra=[dict(piano="totale", chi="tutti")])),
    ("PIROSCAFO", "TRAMONTO", dict(luogo="nave", luce="tramonto", set=dict(tipo="piroscafo"), chi=dict(uomo=dict(dove="sinistra", vestito="emigrante"), bimbo=dict(dove="destra")), inquadra=[dict(piano="totale", chi="tutti")])),
    ("SALOTTO", "FUOCO", dict(luogo="salotto", luce="fuoco", chi=dict(verdi=dict(dove="poltronaS"), donna=dict(dove="poltronaD", vestito="ottocento")), inquadra=[dict(piano="totale", chi="tutti")])),
    ("NERO", "FUOCO", dict(luogo="nero", luce="fuoco", chi=dict(narratore=dict(dove="centro", guarda="noi")), azioni=dict(narratore=[[0, "racconta"]]), inquadra=[dict(piano="mezza", chi="narratore")])),
    ("CAMPAGNA", "NOTTE", dict(luogo="campagna", luce="notte", chi=dict(fiamma=dict(dove=[-.5, .5, 170], vestito="festa", guarda="casale"), uomo=dict(dove=[.1, .5, 190], guarda="fiamma")), inquadra=[dict(piano="lungo", chi="tutti")])),
    ("FORO ROMANO", "NOTTE", dict(luogo="foro", luce="notte", chi=dict(cesare=dict(dove=[0, -1.6, 180], guarda="tempio")), inquadra=[dict(piano="lungo", chi="tutti")])),
]


def pelle_colorata():
    """[PROPOSTA] La pelle colorata per tutti: quattro toni di giorno e di sera, poi il cast con la carnagione di ognuno, poi le scene difficili prima e dopo."""
    w, h = 360, 440; due = [dict(chi="fiamma", vestito="mare", x=-.34, giro=14, gesto="racconta"), dict(chi="nonna", x=.36, z=-.05, giro=-16, gesto="fianchi", faccia="scettica")]; Z = {n: z for n, _l, z in reversed(FILM)}; G = [("fiamma", None, 1), ("nonna", None, 2), ("zio", None, 2), ("bimbo", None, 1), ("narratore", None, 1), ("cesare", None, 2), ("romano", "centurione", 3), ("donna", "matrona", 2), ("leonardo", None, 1), ("garibaldi", None, 1), ("uomo", "cuoco", 3), ("donna", "dottore", 3)]
    J = [dict(file="cast", nome="ombre", w=w, h=h, tempi=[.3], opz=dict(ora="mezzogiorno", gente=due, pelle=k)) for k in range(4)] + [dict(file="regista", nome="scena", w=w, h=h, tempi=[1.], opz=dict(durata=4) | Z["BAR"] | dict(pelle=k)) for k in range(4)]
    J += [dict(file="cast", nome="fila", w=1504, h=300, tempi=[.4], opz=dict(pelle=k, passo=.80, y=1.0, altezza=2.05, gente=[dict(chi=c, vestito=v, giro=(18, -14)[i % 2], carnagione=x if k else 0) for i, (c, v, x) in enumerate(G)])) for k in (0, 1)] + [dict(file="regista", nome="scena", w=w, h=h, tempi=[1.], opz=dict(durata=4) | Z[n] | dict(pelle=k)) for n in ("SENATO", "NERO", "NAVE", "TEATRO") for k in (0, 2)]
    R = [F[0][..., :3] for F, _x in disegna(J, processi=PROC)]; T = ["COM'È ORA: BIANCA", "1. *CHIARA*", "2. *MEDITERRANEA*", "3. *SCURA*"]
    I = np.zeros((1012, 1520, 3), np.uint8); I[:] = colori.ORA.scala[0][1]; scrivi(I, "LA PELLE *A COLORI*", 16, 14, 28, 2, 3, glow=9); nota(I, "*PROPOSTA*: I FILM GIÀ FINITI RESTANO COM'ERANO", 1504, 26, 2, 3, a="d", h=11)
    for i in range(8): posa(I, R[i], 16 + i % 4 * 376, 64 + i // 4 * 472); nota(I, T[i % 4], 196 + i % 4 * 376, 512 + i // 4 * 472, 2, 3, "c", 13)
    salva(I, f"{OUT}/19_pelle_colorata.png", 2)
    I = np.zeros((1200, 1536, 3), np.uint8); I[:] = colori.ORA.scala[0][1]; scrivi(I, "TUTTI *A COLORI*", 16, 14, 28, 2, 3, glow=9); nota(I, "OGNUNO PUÒ AVERE LA SUA. CAPELLI, BARBE, TOGHE E STATUE RESTANO BIANCHI", 1520, 26, 2, 3, a="d", h=11)
    for i in (0, 1): posa(I, R[8 + i], 16, 60 + i * 330); nota(I, ("ORA", "*PROPOSTA*")[i], 768, 364 + i * 330, 2, 3, "c", 12)
    for i in range(8): j = i // 2; x = 16 + j * 380 + (i % 2) * 184; posa(I, R[10 + i][:, 90:270], x, 722); nota(I, ("ORA", "*PROPOSTA*")[i % 2], x + 90, 1168, 2, 3, "c", 11)
    salva(I, f"{OUT}/20_tutti_a_colori.png", 2)


def pelli_prova(chi=None):
    """Lo stesso fotogramma con quattro pelli (Giulio, 27/12): mediterranea, gialla, arancione, azzurra. Si disegna una volta sola, cambiano solo i colori: il confronto e' alla pari."""
    P = lambda **k: [dict(da=0, a=4) | k]; Z = [("giorno", dict(luogo="piazza", luce="mattina", chi=dict(fiamma=dict(dove="centro", guarda="noi", faccia="complice")), azioni=dict(fiamma=[[-1, "mostra"]]), inquadra=P(piano="mezza", chi="fiamma", lato=-18))),
        ("sera", dict(luogo="bar", luce="sera", chi=dict(zio=dict(dove="centro", guarda="noi", faccia="scettica")), azioni=dict(zio=[[-1, "chevuoi"]]), inquadra=P(piano="mezza", chi="zio", lato=18)))]
    R = [F[0][..., :3] for F, _x in disegna([dict(file="regista", nome="scena", tempi=[1.2], opz=dict(durata=4, pelle=2, **z)) for _n, z in Z], processi=PROC, grezzi=True)]
    I = np.zeros((1400, 1520, 3), np.uint8); I[:] = colori.ORA.scala[0][1]; scrivi(I, "QUALE *PELLE*?", 16, 14, 28, 2, 3, glow=9); nota(I, "STESSO SOGGETTO, STESSO SFONDO, STESSA LUCE", 1504, 26, 2, 3, a="d", h=11)
    for i, (n, p) in enumerate(colori.PELLI_PROVA.items()):
        T = colori.Tavolozza("prova", **colori.MANIFESTO, pelli=[p] * 3)
        for j, r in enumerate(R):
            im = T.scambia(r); posa(I, im, 16 + i * 376, 60 + j * 668); nota(I, f"{i + 1}. *{n.upper()}*", 196 + i * 376, 706 + j * 668, 2, 3, "c", 13); salva(im, f"{OUT}/21_{i + 1}_{n}_{Z[j][0]}.png", 3)
    salva(I, f"{OUT}/21_pelli_prova.png", 2)


def luoghi():
    w, h, col = 216, 384, 7; I = foglio("I LUOGHI PRONTI", "25 POSTI, MODERNI E STORICI: SI CHIAMANO PER NOME, *LA LUCE SI SCEGLIE*", 32 + col * (w + 8) - 8, 44 + 4 * (h + 28) + 8)
    R = disegna([dict(file="regista", nome="scena", w=w, h=h, tempi=[1.0], opz=dict(durata=4) | z) for _n, _l, z in FILM], processi=PROC)
    for i, ((n, l, _z), (F, _x)) in enumerate(zip(FILM, R)): x, y = 16 + i % col * (w + 8), 44 + i // col * (h + 28); posa(I, F[0][..., :3], x, y); nota(I, f"{n}: *{l}*", x + w // 2, y + h + 5, a="c")
    salva(I, f"{OUT}/16_luoghi.png", 2)


COSTUMI = [("ROMA", [("romano", "toga"), ("cesare", None), ("romano", "cittadino"), ("donna", "matrona"), ("romano", "legionario"), ("romano", "centurione")]), ("MEDIOEVO", [("uomo", "popolano"), ("vecchio", "frate"), ("dante", None), ("uomo", "re")]),
           ("RINASCIMENTO", [("leonardo", None), ("uomo", "nobile"), ("donna", "dama"), ("colombo", None), ("galileo", None)]), ("VENEZIA", [("uomo", "veneziano"), ("donna", "damaVeneziana")]),
           ("OTTOCENTO", [("garibaldi", None), ("romano", "garibaldino"), ("verdi", None), ("donna", "ottocento"), ("uomo", "emigrante")]), ("NOVECENTO", [("uomo", "soldato"), ("uomo", "completo"), ("donna", "dolcevita"), ("uomo", "giacca")]),
           ("MASCHERE E MESTIERI", [("uomo", "pulcinella"), ("uomo", "arlecchino"), ("uomo", "cuoco"), ("donna", "dottore"), ("nonna", "pigiama"), ("fiamma", "centurione")])]


def costumi():
    V = [(e, c, v) for e, L in COSTUMI for c, v in L]; w, h, col = 184, 300, 8; I = foglio("I COSTUMI", "DA ROMA ANTICA AGLI ANNI CINQUANTA. *PROPOSTA* DA VEDERE CON GIULIO", 32 + col * (w + 6) - 6, 44 + 4 * (h + 38) + 4)
    R = disegna([dict(file="cast", nome="figura", w=w, h=h, tempi=[.4], opz=dict(chi=c, giro=22 if i % 2 else -22, altezza=2.36, y=1.03) | (dict(vestito=v) if v else {})) for i, (_e, c, v) in enumerate(V)], processi=PROC)
    for i, ((e, c, v), (F, _x)) in enumerate(zip(V, R)): x, y = 16 + i % col * (w + 6), 44 + i // col * (h + 38); posa(I, F[0][..., :3], x, y); nota(I, (v or c).upper() if v else f"*{c.upper()}*", x + w // 2, y + h + 4, a="c", h=11); nota(I, e, x + w // 2, y + h + 20, 2, a="c", h=8)
    salva(I, f"{OUT}/17_costumi.png", 2)


def volti():
    """Le facce nuove, in attesa di Giulio."""
    G = [("zio", "LO ZIO", ["SA TUTTO LUI", "PIÙ PARLA, PIÙ SBAGLIA", "MANI SEMPRE IN MOVIMENTO"], ["neutra", "fiera", "furiosa", "colpevole", "spaventata", "ride"], ["chevuoi", "racconta", "boh"]),
         ("bimbo", "IL NIPOTE", ["FA LE DOMANDE SCOMODE", "SERIO QUANDO GLI ALTRI RIDONO", "UNA PAROLA E CROLLA TUTTO"], ["neutra", "sorpresa", "scettica", "ride", "triste", "complice"], ["indica", "boh", "esulta"]),
         ("narratore", "IL CANTASTORIE", ["RACCONTA LA STORIA AL FUOCO", "SI VEDE ALL'INIZIO E ALLA FINE", "IN MEZZO RESTA SOLO LA VOCE"], ["neutra", "pensa", "complice", "fiera", "triste", "contenta"], ["racconta", "sussurra", "cielo"])]
    L, R1 = 1216, 412; H = 44 + 3 * R1 + 336; I = foglio("TRE FACCE NUOVE", "*PROPOSTA*: DECIDE GIULIO SE ENTRANO NEL CAST", L, H); J = []; p = lambda c: c == "bimbo"
    for c, _n, _r, F, A in G:
        J += [("figura", 150, 388, dict(chi=c, giro=g, altezza=2.3, y=.98)) for g in (0, -40, 180)] + [("viso", 112, 112, dict(chi=c, faccia=f, altezza=.76 if p(c) else .86, y=1.50 if p(c) else 1.445)) for f in F]
        J += [("figura", 232, 174, dict(chi=c, gesto=a, altezza=1.12 if p(c) else 1.24, y=.90 if p(c) else 1.20)) for a in A]
    J.append(("fila", L - 32, 296, dict(gente=[dict(chi="narratore"), dict(chi="zio", gesto="chevuoi"), dict(chi="fiamma", gesto="fianchi"), dict(chi="nonna", gesto="conte"), dict(chi="bimbo", gesto="indica")], altezza=1.95, y=.93, passo=1.12)))
    R = iter([F[0][..., :3] for F, _x in disegna([dict(file="cast", nome=a, w=w, h=h, tempi=[.35], opz=o) for a, w, h, o in J], processi=PROC)])
    for k, (_c, n, righe, F, A) in enumerate(G):
        y = 44 + k * R1
        for i in range(3): posa(I, next(R), 16 + i * 154, y)
        nota(I, n, 490, y + 2, 3, h=16)
        for i, r in enumerate(righe): nota(I, r, 490, y + 28 + i * 17, h=10)
        for i, f in enumerate(F): posa(I, next(R), 490 + i * 118, y + 88); nota(I, f.upper(), 490 + i * 118 + 56, y + 203, a="c", h=8)
        for i in range(len(A)): posa(I, next(R), 490 + i * 236, y + 216)
    posa(I, next(R), 16, H - 326); nota(I, "TUTTI INSIEME, ALLE ALTEZZE VERE", 16, H - 22, 2, h=10); salva(I, f"{OUT}/18_volti.png", 2)


FACCE_ALEX = ["sicuro", "capisci", "ma che fai", "odio amo", "sorriso vero", "occhiolino", "risata", "arrabbiato", "imbronciato", "sorpreso", "spaventato", "preoccupato", "determinato", "tenero", "scettico", "boss", "pausa", "giudico", "furbo", "sospettoso", "beccato", "finta di niente", "goloso", "commosso", "schifato", "occhi al cielo", "fiero", "offeso", "assonnato", "perde la pazienza", "sfacciato", "arrogante", "sprezzante", "compiaciuto", "annoiato", "provoca", "te l'avevo detto", "finto tonto", "sfida"]


def alex():
    """Alex in 3D, in attesa di Giulio: accanto al disegno approvato, i gesti, le luci (foglio 22)."""
    fig = lambda w, h, **o: dict(file="alex", nome="figura", w=w, h=h, tempi=[o.pop("t", .35)], opz=o)
    chi = lambda d, **k: dict(attore="alex", dove=d) | k; sc = lambda luogo, luce, C, piano, chi="tutti", w=228, h=304, **k: dict(file="regista", nome="scena", w=w, h=h, tempi=[.6], opz=dict(luogo=luogo, luce=luce, pelle=2, chi=C, inquadra=[dict(da=0, piano=piano, chi=chi)], durata=4) | k)
    GE = [("LA SUA POSA", "fianco", "sicuro"), ("SI SISTEMA IL FOULARD", "foulard", "scettico"), ("INDICA", "indica", "sicuro"), ("SALUTA", "saluta", "sorriso vero"), ("CHE VUOI", "chevuoi", "ma che fai"), ("BRACCIA CONSERTE", "conte", "imbronciato"), ("BOH", "boh", "preoccupato"), ("PAROLA MIA", "giuro", "tenero")]
    LU = [("MATTINA, CON FIAMMA", sc("piazza", "mattina", {"alex": chi([-.55, 1, 60]), "fiamma": dict(dove=[.5, 1, -60], faccia="contenta")}, "figura")), ("TRAMONTO, CON LA NONNA", sc("piazza", "tramonto", {"alex": chi([-.6, 1, 60], faccia="tenero"), "nonna": dict(dove=[.5, 1, -60], faccia="scettica")}, "mezza")),
          ("NOTTE", sc("piazza", "notte", {"alex": chi("centro", guarda="noi", faccia="capisci")}, "mezza", "alex")), ("AL BUIO, CON UN FARO", sc("nero", "faro", {"alex": chi("centro", guarda="noi", faccia="occhiolino")}, "mezza", "alex"))]
    J = [fig(228, 316, giro=g, gesto="fermo", altezza=2.3, y=.98) for g in (0, -40, -90, 180)] + [fig(228, 260, gesto=g, faccia=f, altezza=2.3, y=1.0, t=.9 if g == "foulard" else .35) for _n, g, f in GE] + [v for _n, v in LU]
    R = iter([F[0][..., :3] for F, _x in disegna(J, processi=PROC)]); L = 32 + 4 * 232 - 4; I = foglio("ALEX IN 3D", "*PROPOSTA*. IL LUPO UFFICIALE DELLA V3 NON CAMBIA", L, 1800); D = Image.open(os.path.join(QUI, "..", "reference", "lupo_base", "lupo_base_v2_3viste.png")).convert("RGB").crop((40, 170, 1910, 960)); D = np.asarray(D.resize((L - 32, round(790 * (L - 32) / 1870)), Image.LANCZOS)); y = 44
    posa(I, D, 16, y); y += D.shape[0]; nota(I, "SOPRA: IL DISEGNO APPROVATO. SOTTO: IL MODELLO 3D, GIRA DA OGNI LATO", 16, y + 8, 3); y += 30
    for i in range(4): posa(I, next(R), 16 + i * 232, y)
    y += 326; nota(I, "GESTI PICCOLI, DA BOSS", 16, y, 3); y += 20
    for i, (n, _g, _f) in enumerate(GE): posa(I, next(R), 16 + i % 4 * 232, y + i // 4 * 282); nota(I, n, 16 + i % 4 * 232 + 114, y + i // 4 * 282 + 264, a="c")
    y += 2 * 282 + 6; nota(I, "NEI LUOGHI DI MANIFESTO, ALLE ALTEZZE VERE", 16, y, 3); y += 20
    for i, (n, _v) in enumerate(LU): posa(I, next(R), 16 + i * 232, y); nota(I, n, 16 + i * 232 + 114, y + 308, a="c")
    salva(I[:y + 330], f"{OUT}/22_alex.png", 2)


def gioconda():
    """La Gioconda rifatta dal quadro vero (foglio 24): accanto alla foto, coi suoi colori (A, scelta da Giulio il 28/12/2026) e coi nostri (B), le facce, e le inquadrature del film prima e dopo."""
    import copy
    from . import film
    from .guarda import scena_di
    f1 = film.carica("mona_lisa"); f0 = copy.deepcopy(f1)      # nel film c'e' gia' la nuova: per il confronto si rimette quella di prima
    for s in f0["scene"]:
        for c in s.get("opz", {}).get("chi", {}).values():
            if c.get("attore") == "monnalisa": c["attore"] = "gioconda"
    def dal(f, t): s = scena_di(f, t); return dict(file=f["scene_js"], nome=s["nome"], tempi=[s.get("t0", 0) + t - s["da"]], opz=film.opzioni(f, s))
    q = lambda w, h, **o: dict(file="gioconda", nome="quadro", w=w, h=h, tempi=[.3], opz=o); W = 488; H = round(W * 1939 / 1488)
    FA = [("IL SUO SORRISO", dict(faccia="gioconda", sguardo=[.5, .05])), ("COMPLICE", dict(faccia="complice")), ("SCETTICA", dict(faccia="scettica")), ("SCANDALIZZATA", dict(faccia="scandalizzata")), ("ANNOIATA", dict(faccia="annoiata")), ("PARLA", dict(faccia="contenta", bocca=[.75, .2]))]
    PR = [("PRIMA", f0, 1.5), ("NUOVA", f1, 1.5), ("PRIMA", f0, 17.5), ("NUOVA", f1, 17.5)]; SC = [("PRESENTA VINCENZO", 10.2), ("NEL BAULE", 52.6), ("IN TRIBUNALE", 73.5), ("OGGI, DIETRO IL VETRO", 83.5)]
    J = [q(W, H, altezza=1.0, cornice=False), q(W, H, altezza=1.0, cornice=False, tinte="manifesto")] + [q(240, 240, y=1.612, altezza=.50, cornice=False, **({"sguardo": [0, 0]} | o)) for _n, o in FA] + [dal(f, t) for _n, f, t in PR] + [dal(f1, t) for _n, t in SC]
    R = iter([F[0][..., :3] for F, _x in disegna(J, processi=PROC)]); I = foglio("LA GIOCONDA, DAL QUADRO VERO", "SCELTA DA GIULIO: *LA A*, COI COLORI DELLA FOTO", 1520, 2700); y = 46
    foto = np.asarray(Image.open(os.path.join(QUI, "..", "reference", "gioconda", "leonardo_gioconda.jpg")).convert("RGB").resize((W, H), Image.LANCZOS))
    for i, (n, im) in enumerate((("IL QUADRO DI LEONARDO", foto), ("*A* I COLORI DELLA FOTO", next(R)), ("*B* I COLORI DI MANIFESTO", next(R)))): posa(I, im, 16 + i * (W + 12), y); nota(I, n, 16 + i * (W + 12) + W // 2, y + H + 6, a="c", h=14)
    y += H + 34; nota(I, "LE FACCE: RECITA COME PRIMA", 16, y, 3, h=14); y += 24
    for i, (n, _o) in enumerate(FA): posa(I, next(R), 16 + round(i * 249.6), y); nota(I, n, 16 + round(i * 249.6) + 120, y + 245, a="c")
    y += 272; nota(I, "STESSE INQUADRATURE DEL FILM, PRIMA E DOPO", 16, y, 3, h=14); y += 24
    for i, (n, _f, _t) in enumerate(PR): posa(I, next(R), 16 + i * 376, y); nota(I, n, 16 + i * 376 + 180, y + 646, 3 if n == "NUOVA" else 2, a="c", h=14)
    y += 676; nota(I, "NEGLI ALTRI LUOGHI", 16, y, 3, h=14); y += 24
    for i, (n, _t) in enumerate(SC): posa(I, next(R), 16 + i * 376, y); nota(I, n, 16 + i * 376 + 180, y + 646, a="c", h=14)
    salva(I[:y + 672], f"{OUT}/24_gioconda.png", 2)


def alex_facce():
    """Tutte le facce di Alex, di fronte e di tre quarti, e la bocca che parla."""
    vis = lambda w, h, **o: dict(file="alex", nome="viso", w=w, h=h, tempi=[.35], opz=dict(dritto=1) | o)
    BO = [("CHIUSA", [0, 0]), ("M-B-P", [.04, .1]), ("E", [.3, .8]), ("A", [1, .2]), ("O", [.7, -.7]), ("U", [.35, -1])]; w = 176; J = [vis(w, w, giro=g, faccia=f) for f in FACCE_ALEX for g in (0, -38)] + [vis(w, w, giro=g, bocca=b, x=.12 if g else 0) for _n, b in BO for g in (0, -90)]
    R = iter([F[0][..., :3] for F, _x in disegna(J, processi=PROC)]); L = 32 + 6 * (w + 6) - 6; I = foglio("LE FACCE DI ALEX", "OGNI FACCIA DI FRONTE E DI TRE QUARTI", L, 44 + -(-len(FACCE_ALEX) // 3) * (w + 26) + 24 + 2 * (w + 6) + 30); y = 44
    for i, f in enumerate(FACCE_ALEX):
        x, yy = 16 + i % 3 * 2 * (w + 6), y + i // 3 * (w + 26); posa(I, next(R), x, yy); posa(I, next(R), x + w, yy); nota(I, f.upper(), x + w, yy + w + 6, a="c")
    y += -(-len(FACCE_ALEX) // 3) * (w + 26) + 4; nota(I, "LA BOCCA QUANDO PARLA, DI FRONTE E DI PROFILO", 16, y, 3); y += 20
    for i, (n, _b) in enumerate(BO): x = 16 + i * (w + 6); posa(I, next(R), x, y); posa(I, next(R), x, y + w + 4); nota(I, n, x + w // 2, y + 2 * w + 10, a="c")
    salva(I, f"{OUT}/23_alex_facce.png", 2)


if __name__ == "__main__":
    F = dict(identita=identita, colori=tavolozza, luci=luci, oggetti=oggetti, strada=strada, case=case, persone=persone, gesti=gesti, font=font, giorno=giorno, pelle=pelle, pelle_colorata=pelle_colorata, pelli_prova=pelli_prova, luoghi=luoghi, costumi=costumi, volti=volti, alex=alex, alex_facce=alex_facce, gioconda=gioconda)
    for n in sys.argv[1:] or F: F[n](); print(n)
