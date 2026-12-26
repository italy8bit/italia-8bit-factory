"""Fogli della libreria di Neon Tricolore (motore veloce). Uso: python3 -m neon_tricolore.fogli2 [oggetti|strada|case|persone|gesti|font|camera]  (senza nome: tutti)
Escono in neon_tricolore/png/, numerati dopo i primi cinque."""
from __future__ import annotations
import sys
import numpy as np
from .fogli import foglio, posa, nota, OUT
from .font import scrivi
from .motore import BLU, salva
from .testi import disegna as scrivi_testi
from .video import disegna
PROC = 4


def griglia(I, voci, col, w, h, y0, passo_y, file="catalogo", nome="uno", x0=None, etichette=True):
    """voci = [(etichetta, opz, t)]. Un riquadro per elemento."""
    R = disegna([dict(file=file, nome=nome, w=w, h=h, tempi=[t], opz=o) for _e, o, t in voci], processi=PROC); L = I.shape[1]; g = (L - 32 - col * w) // max(1, col - 1); x0 = 16 if x0 is None else x0
    for i, ((e, _o, _t), (F, _x)) in enumerate(zip(voci, R)):
        x, y = x0 + i % col * (w + g), y0 + i // col * passo_y; posa(I, F[0][..., :3], x, y)
        if etichette: nota(I, e, x + w // 2, y + h + 4, (2, 1, 3)[i % 3], a="c")


U = lambda e, giro=28, t=0., **o: dict(e=e, giro=giro) | o
OGGETTI = [("MOKA", U("moka", 35), 0), ("ESPRESSO", U("tazzina", 25), 0), ("CORNETTO", U("cornetto"), 0), ("CANNOLO", U("cannolo"), 0), ("PIZZA", U("pizzaTonda", 20, alt=38), 0), ("SPAGHETTI", U("spaghetti", 30), 0),
           ("GELATO", U("gelato"), 0), ("POMODORO", U("pomodoro"), 0), ("BASILICO", U("basilico"), 0), ("ANGURIA", U("anguria", 30), 0), ("PARMIGIANO", U("parmigiano", 35), 0), ("VINO", U("calice"), 0),
           ("FIASCO", U("fiasco"), 0), ("OLIO", U("bottigliaOlio"), 0), ("ESPRESSO BAR", U("macchina", 24), 0), ("MANDOLINO", U("mandolino", 24), 0), ("RADIO", U("radio", 24), 0), ("TELEVISORE", U("televisore", 24), 0),
           ("FOTOCAMERA", U("fotocamera", 24), 0), ("VALIGIA", U("valigia", 28), 0), ("OMBRELLO", U("ombrello"), 0), ("MASCHERA", U("maschera", 18), 0), ("PALLONE", U("pallone"), 0), ("SOSPESO", U("tazzina", 25, o=dict(spirito=True, pieno=0), su=.5), 0)]
STRADA = [("SCOOTER", U("scooter", 60), 0), ("AUTO", U("auto", 55), 0), ("MOTOCARRO", U("motocarro", 50), 0), ("BICI", U("bici", 60), 0), ("TRENO", U("treno", 55), 0), ("JET", U("jet", 40, su=1.2), 0),
          ("GONDOLA", U("gondola", 50), 0), ("BARCA", U("barca", 45), 0), ("LAMPIONE", U("lampione"), 0), ("PANCHINA", U("panchina", 30), 0), ("TAVOLINO", U("tavolino"), 0), ("OMBRELLONE", U("ombrellone"), 0),
          ("FONTANA", U("fontana"), 0), ("EDICOLA", U("edicola", 30), 0), ("BANCARELLA", U("bancarella", 28), 0), ("SEMAFORO", U("semaforo", 24), 0), ("LANTERNA", U("lanterna", 40, su=.6), 0), ("GATTO", U("gatto", 24), 0),
          ("PINO", U("pino"), 0), ("ULIVO", U("ulivo"), 0), ("ARANCIO", U("arancio"), 0), ("VITE", U("vite", 24), 0), ("MONTAGNE", U("montagna", 20), 0), ("VULCANO", U("vesuvio", 10), 0)]
CASE = [("CASA", U("casa", 30), 0), ("BURANO", U("burano", 28), 0), ("PALAZZO", U("palazzo", 28), 0), ("CASALE", U("casale", 26), 0), ("TRULLO", U("trullo", 20), 0),
        ("CHIESA", U("chiesa", 26), 0), ("BAR", U("bar", 24), 0), ("TORRE", U("torre", 32), 0), ("RIFUGIO", U("rifugio", 28), 0), ("PONTE", U("ponte", 28), 0),
        ("COLOSSEO", U("colosseo", 24), 0), ("PISA", U("pisa", 10), 0), ("DUOMO", U("duomo", 30), 0), ("TEMPIO", U("tempio", 32), 0), ("FARO", U("faro", 20), 0)]
PERSONE = [("BARISTA", "barista", "numero", 0), ("CLIENTE", "cliente", "saluta", 0), ("NONNA", "nonna", "fianchi", 0), ("PIZZAIOLO", "pizzaiolo", "gira", 0), ("VIGILE", "vigile", "stop", 0), ("GONDOLIERE", "gondoliere", "fermo", 0), ("TURISTA", "turista", "boh", .6), ("SIGNORA", "signora", "chevuoi", .1),
           ("IMPIEGATO", "impiegato", "telefono", 0), ("NONNO", "nonno", "conte", 0), ("MUSICISTA", "musicista", "suona", 0), ("CAMERIERE", "cameriere", "serve", 0), ("RAGAZZA", "ragazza", "balla", .25), ("CONTADINO", "contadino", "ok", 0), ("BIMBO", "bimbo", "esulta", .25), ("BIMBA", "bimba", "saluta", 0)]
MANI = [("CHE VUOI", "pigna", {}), ("OK", "ok", {}), ("UNO", "punta", {}), ("DUE", "due", {}), ("APERTA", "aperta", {}), ("PUGNO", "pugno", {}), ("PRENDE", "presa", {}), ("RIPOSO", "rilassata", {})]


def oggetti(): I = foglio("OGGETTI", "24 COSE, *TUTTE TRASLUCIDE*", 960, 720); griglia(I, OGGETTI, 6, 150, 146, 44, 168); salva(I, f"{OUT}/06_oggetti.png", 2)
def strada(): I = foglio("STRADA E NATURA", "24 ELEMENTI PER LE SCENE", 960, 720); griglia(I, STRADA, 6, 150, 146, 44, 168); salva(I, f"{OUT}/07_strada_natura.png", 2)
def case(): I = foglio("CASE E MONUMENTI", "FINESTRE *ACCESE*, DI NOTTE", 960, 720); griglia(I, CASE, 5, 182, 200, 44, 224); salva(I, f"{OUT}/08_case.png", 2)
def persone(): I = foglio("PERSONE", "16 PERSONAGGI, *BRACCIA E MANI VERE*", 960, 720); griglia(I, [(n, dict(chi=c, anima=a, fov=21, y=.98, giro=8), t) for n, c, a, t in PERSONE], 8, 114, 312, 44, 336, "mani", "gesto"); salva(I, f"{OUT}/09_persone.png", 2)


def gesti():
    I = foglio("MANI E GESTI", "5 DITA, SI MUOVONO *A TEMPO*", 960, 720); griglia(I, [(n, dict(forma=f) | o, 0) for n, f, o in MANI], 8, 114, 150, 44, 0, "mani", "mano"); y = 226
    for titolo, chi, an, c, tt in (("CHE VUOI", "signora", "chevuoi", 3, (0, .125, .25, .375)), ("BACIO DELLO CHEF", "ragazza", "bacio", 1, (.25, .6, 1.05, 1.3)), ("BOH", "nonno", "boh", 2, (0, .5, .8, 1.3))):
        pass
    righe = [("CHE VUOI", "nonna", "chevuoi", 3, (0, .125, .25, .375)), ("BUONO", "ragazza", "bacio", 1, (.2, .7, 1.1, 1.35)), ("BOH", "nonno", "boh", 2, (0, .5, .8, 1.2)), ("BEVE", "barista", "beve", 4, (0, 1.0, 1.6, 2.6)), ("CAMMINA", "viaggiatore", "cammina", 1, (0, .25, .5, .75)), ("SUONA", "musicista", "suona", 3, (0, .06, .12, .19))]
    R = disegna([dict(file="mani", nome="gesto", w=112, h=212, tempi=list(tt), opz=dict(chi=ch, anima=an, fov=16.5 if an != "cammina" else 21, y=1.2 if an != "cammina" else .98, giro=70 if an == "cammina" else 10, tazza=an == "beve")) for _n, ch, an, _c, tt in righe], processi=PROC)
    for i, ((n, _ch, _a, c, _t), (F, _x)) in enumerate(zip(righe, R)):
        x0, yy = 16 + i % 2 * 472, y + i // 2 * 0
        break
    for i, ((n, _ch, _a, c, _t), (F, _x)) in enumerate(zip(righe, R)):
        x0, yy = 16 + i % 2 * 480, 224 + i // 2 * 0
    q = np.zeros((3 * 164, 960, 3), np.uint8); q[:] = BLU[1]
    for i, ((n, _ch, _a, c, _t), (F, _x)) in enumerate(zip(righe, R)):
        x0, yy = 16 + i % 2 * 480, i // 2 * 164
        for j in range(4): q[yy:yy + 144, x0 + j * 113:x0 + j * 113 + 112] = F[j][30:174, :, :3] if _a != "cammina" else F[j][60:204, :, :3]
        nota(q, n, x0 + 226, yy + 148, c, a="c")
    I[222:222 + q.shape[0]] = q; salva(I, f"{OUT}/10_mani_gesti.png", 2)


def font():
    I = foglio("FONT *2*", "MAIUSCOLO, 4 COLORI, SI *ACCENDE*", 960, 720)
    for i, (t, c) in enumerate((("ABCDEFGHIJKLMNOPQRS", 2), ("TUVWXYZ0123456789", 1), ("ÀÈÉÌÒÙ!?.,:'+-&%€°♥→", 3))): scrivi(I, t, 480, 48 + i * 42, 26, c, c, "c", glow=9)
    nota(I, "NEON: LE PAROLE SI ACCENDONO *A TEMPO*, UNA PER BATTITO", 16, 184, 2)
    v = [dict(testo="PRIMA IL *CAFFÈ*", da=0, a=9, y=30, h=26, chiave=4, entra="neon", passo=.25)]; fasi = (.0, .27, .53, 1.2)
    for i, t in enumerate(fasi): f = np.zeros((90, 226, 3), np.uint8); f[:] = BLU[2]; scrivi_testi(f, [v[0] | dict(margine=6)], t, 30); posa(I, f, 16 + i * 234, 202)
    nota(I, "TIMBRO: ARRIVA GRANDE E SI FERMA", 16, 306, 2)
    v = [dict(testo="*BASTA!*", da=0, a=9, y=26, h=36, chiave=3, entra="timbro", margine=6)]
    for i, t in enumerate((.0, .034, .1, .5)): f = np.zeros((90, 226, 3), np.uint8); f[:] = BLU[2]; scrivi_testi(f, v, t, 30); posa(I, f, 16 + i * 234, 324)
    for i, (t, c, k, n) in enumerate((("LA *MOKA*", 2, 1, "VERDE: LA PAROLA CHIAVE"), ("NON SI *LAVA*", 2, 3, "ROSSO: L'ENFASI"), ("RESTA *SOSPESO*", 2, 4, "AZZURRO: UN SIGNIFICATO"))): x = 160 + i * 320; scrivi(I, t, x, 440, 24, c, k, "c", glow=9); nota(I, n, x, 476, k, a="c")
    for i, (h, t) in enumerate(((44, "TITOLO 44"), (30, "CAPTION 30"), (18, "SOTTOTITOLO 18"), (12, "ETICHETTA 12"))): scrivi(I, t, 16, 506 + (0, 58, 104, 136)[i], h, 2, 2, glow=(12, 10, 7, 0)[i], contorno=2 if h > 14 else 0)
    from .film import velo
    f = np.zeros((200, 470, 3), np.uint8); r = np.random.default_rng(4); f[:] = BLU[3]
    for k in range(60): y, x, w, h = r.integers(0, 190), r.integers(0, 440), r.integers(20, 90), r.integers(10, 60); f[y:y + h, x:x + w] = [BLU[4], (24, 173, 98), (195, 207, 234), (230, 43, 64)][k % 4]
    V = [dict(testo="SI LEGGE *SEMPRE*", da=-1, a=9, y=84, h=30, chiave=4, entra="fisso", velo=.75)]; velo(f, V, 0); scrivi_testi(f, V, 0, 30); posa(I, f, 474, 502); nota(I, "SFONDO PIENO: SI ACCENDE UN'OMBRA A PUNTINI DIETRO LE PAROLE", 474 + 235, 706 - 0, 2, a="c", h=8)
    salva(I, f"{OUT}/11_font2.png", 2)


if __name__ == "__main__":
    F = dict(oggetti=oggetti, strada=strada, case=case, persone=persone, gesti=gesti, font=font)
    for n in sys.argv[1:] or F: F[n](); print(n)
