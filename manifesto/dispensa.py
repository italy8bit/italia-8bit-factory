"""I fogli della dispensa [PROPOSTA]: tutto quello che si e' aggiunto a fine 2026, da guardare in un colpo solo.
  python3 -m manifesto.dispensa                    li rifa' tutti (con il motore libero, circa cinque minuti)
  python3 -m manifesto.dispensa interni animali    solo questi: interni esterni vie veicoli animali vestiti oggetti
Escono in png/27_interni.png ... png/33_oggetti.png."""
import os, sys
import numpy as np
from PIL import Image
from . import npc
from .fogli import foglio, nota, posa
from .nomi import tutte
from .video import disegna, QUI
INTERNI = "trattoria negozio barbiere scuola officina attesa ambulatorio chiesa discoteca palestra supermercato ascensore studio radio bagno camera cameretta cantina vagone aereo stazione sportelli taverna domus terme castello scriptorium laboratorio cinema fabbrica".split()
ESTERNI = "stadio arena parco porto lungomare fattoria vigna terrazza natale sagra fermata cantiere colosseo pisa duomo pompei bosco neve monumento scogliera giardino lunapark tetti sottomare luna cortile balconi autostrada isola carovana battaglia distributore".split()
ANIMALI = "cane micio cavallo asino mucca bue maiale pecora agnello capra stambecco coniglio topo volpe cinghiale orso cervo leone elefante cammello riccio gallina gallo pulcino anatra oca cigno rondine gufo aquila passero corvo fenicottero pavone pesce delfino polpo granchio tartaruga medusa stellaMare cavalluccio farfalla insetto lucertola rana".split()
MEZZI = "carrettoSiciliano carrozzella carroCoperto biga trattore escavatore monoposto autoEpoca vaporiera carrozzaTreno funivia seggiovia motoscafo gommone peschereccio vaporetto caravella trireme bragozzo aereo biplano elicottero mongolfiera dirigibile deltaplano razzo ufo drone".split()


def pagina(nome, titolo, sotto, J, E, w, h, col, blocco=48):
    """J = lavori per il motore, E = etichette. A blocchi, per non riempire la memoria."""
    R = []
    for i in range(0, len(J), blocco): R += [F[0][..., :3] for F, _x in disegna(J[i:i + blocco], processi=3)]
    r = -(-len(R) // col); I = foglio(titolo, sotto, 32 + col * (w + 8) - 8, 44 + r * (h + 22) + 6)
    for i, (im, e) in enumerate(zip(R, E)): x, y = 16 + i % col * (w + 8), 44 + i // col * (h + 22); posa(I, im, x, y); nota(I, e.upper(), x + w // 2, y + h + 5, a="c")
    p = os.path.join(QUI, "png", nome + ".png"); P = Image.fromarray(I); (P if w > 200 else P.resize((P.width * 2, P.height * 2), 0)).quantize(128).save(p, optimize=True); print(p, os.path.getsize(p) // 1024, "KB", flush=True)


def scena(luogo, x, st=None, w=270, h=480):
    a, b = x["prova"]; return dict(file="regista", nome="scena", tempi=[1.], w=w, h=h, opz=dict(luogo=luogo, luce=x["luce"], set=st or {}, vita=True, pelle=2, calmo=True, durata=2, chi={"fiamma": dict(dove=a), "nonna": dict(dove=b)}, inquadra=[dict(da=0, a=2, piano="totale", chi="tutti")]))


def luoghi(nome, titolo, N):
    S = tutte(); pagina(nome, titolo, f"{len(N)} LUOGHI NUOVI, CON LA GENTE CHE CI VIVE - PROPOSTA", [scena(n, S[n]) for n in N], N, 270, 480, 8, 24)


def vie(): x = tutte()["via"]; R = npc.nomi()["regioni"]; pagina("29_vie", "LE VIE", f"{len(R)} STRADE DIVERSE, DA NORD A SUD - PROPOSTA", [scena("via", x, dict(regione=r)) for r in R], list(R), 270, 480, 7, 24)


def uno(e, o=None, w=190, **k): return dict(file="catalogo", nome="uno", w=w, h=w, tempi=[.3], opz=dict(e=e, o=o or {}, giro=k.pop("giro", 38), alt=14) | k)


def veicoli():
    T = npc.nomi()["veicoli"]; V = [(t, uno(f, dict(tipo=t)) if f != "livree" else uno("vettura", dict(tipo="berlina", livrea=t))) for f in ("vettura", "livree", "furgone", "autobus", "camion", "moto", "rotelle") for t in T[f]] + [(n, uno(n)) for n in MEZZI]
    pagina("30_veicoli", "VEICOLI", f"{len(V)} MODELLI: DA TERRA, MARE E CIELO - PROPOSTA", [j for _n, j in V], [n for n, _j in V], 190, 190, 10)


def animali(): pagina("31_animali", "ANIMALI", f"{len(ANIMALI)}, OGNUNO COL SUO MODO DI MUOVERSI - PROPOSTA", [uno(n) for n in ANIMALI], ANIMALI, 190, 190, 10)


def vestiti():
    G = list(npc.nomi()["guardaroba"]); D = set("canotta postina infermiera sposa laureata suora hostess grembiulino vestaglia commessa leopardata sciura cardigan noir befana angelo vigilessa cuoca maga mondina charleston anni50 anni60 popolana damaBarocca nobildonna regina colombina servo vestale imperatrice greca egizia giornalista palestra trench".split()); DO, UO = "fiamma carmela teresa loredana elsa ilaria giada samira bruna".split(), "ciro kevin tonio rocco nando gino osvaldo ambrogio fulvio".split()
    pagina("32_vestiti", "IL GUARDAROBA NUOVO", f"{len(G)} VESTITI, DALL'ANTICA ROMA A OGGI - PROPOSTA", [dict(file="compagnia", nome="figura", w=120, h=190, tempi=[.6], opz=dict(chi=(DO if v in D else UO)[i % 9], vestito=v, giro=-14)) for i, v in enumerate(G)], G, 120, 190, 15)


def oggetti(): C = list(npc.nomi()["cose"]); pagina("33_oggetti", "OGGETTI", f"{len(C)} COSE DA METTERE IN SCENA O IN MANO - PROPOSTA", [uno("cosa", dict(tipo=c), 110) for c in C], [c[:13] for c in C], 110, 110, 18)


if __name__ == "__main__":
    F = dict(interni=lambda: luoghi("27_interni", "INTERNI", INTERNI), esterni=lambda: luoghi("28_esterni", "ESTERNI", ESTERNI), vie=vie, veicoli=veicoli, animali=animali, vestiti=vestiti, oggetti=oggetti)
    for n in sys.argv[1:] or F: F[n]()
