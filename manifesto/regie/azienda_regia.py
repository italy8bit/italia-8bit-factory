"""La regia di "Come funziona un'azienda italiana" rifatta in Manifesto con l'Alex nuovo (chiesta da Andrei, 31/12/2026). Uso: python3 manifesto/regie/azienda_regia.py  ->  regie/azienda.json
Quattordici scene: il reato delle 17, la puntualita', la febbre a casa e in ufficio, la carriera, la famiglia, il traduttore, lo yacht (la scena approvata, uguale), la penna, le dimissioni, la piazza, l'azienda "diversa".
L'ultima inquadratura e' la prima con un'altra vernice: si ricomincia da capo."""
from _attrezzi import Film, L, cartello
F = Film("azienda"); T = F.T; V = F.V["battute"]; D = F.durata
AL = lambda dove, **k: dict(alex=dict(dove=dove, opzioni=dict(ricco=1, seme=.573), **k)); CAPO = lambda dove, a="titolare": dict(capo=dict(attore=a, dove=dove)); COLL = dict(fulvio=dict(dove="collegaS"), teresa=dict(dove="collegaD"))
def O(luogo, **k):
    for p in k["inquadra"]: p.setdefault("limiti", False)
    return dict(luogo=luogo, pelle=2, calmo=True, ricco=1, animato=1) | k
A = lambda q=.05: dict(mossa="avanti", quanto=q); TAGLIO = dict(taglio=True)
FRONTE = lambda da, **k: L(da, [0, 1.42, 3.55], [0, 1.28, -.6], 46, **(A(.04) | k))      # la scrivania di Alex vista da davanti: apre e chiude il film
MALATO = lambda chi="alex", **k: [dict(e="borsaGhiaccio", addosso=[chi, "cranio"], x=0, y=.215, z=.03, rx=8, s=1.25, **k), dict(e="termometroB", addosso=[chi, "cranio"], x=.045, y=-.105, z=.25, gira=24, s=1.2, **k)]

# ---------------------------------------------------------------- 1. il reato delle 17 (rifatta l'1/1/2027 come l'ha chiesta Giulio: primo piano di Alex, la camera che vola sull'orologio, la sirena bitonale)
K = lambda t, pos, guarda, fov, rullio=0: dict(t=t, pos=pos, guarda=guarda, fov=fov, rullio=rullio); VIA_ = lambda da, *k, **x: dict(da=da, via=list(k)) | x
CLAC = 5.5; SIR = 6.0; assert T("01c>") <= CLAC <= T("01c>") + .25, T("01c>")      # lo scatto e la sirena cadono sul battito (120 BPM)
S2 = T("03>+0.30"); FUGA = [-.70, 1.20, -42]; G = lambda t: round(t, 3)
VISO0 = ([.30, 1.46, 3.10], [.0, 1.29, -.50], 47); VISO1 = ([.10, 1.44, 2.35], [.0, 1.29, -.50], 45); ORO0 = ([-.12, 2.37, -1.02], [-.12, 2.42, -3.0], 42); ORO1 = ([-.12, 2.39, -1.42], [-.12, 2.42, -3.0], 41); SIRE = ([-.72, 2.36, -1.72], [-.98, 2.50, -2.9], 46); LARGO = ([.10, 1.42, 5.35], [-.38, 1.22, -.20], 50)
VOLO = (T("01b-0.02"), T("01b:lavoro-0.02"))
S1 = dict(titolo="Il reato", da=0, a=S2, succede="Un interrogatorio? No: e' un ufficio. La lancetta scatta sulle cinque, parte la sirena e Alex e' gia' sulla porta, mani in alto. Il titolare lo ferma", camera="Alex alla scrivania con l'ufficio attorno; la camera gli vola sopra la testa fino all'orologio; frustata sulla sirena; all'indietro di corsa su tutto l'ufficio; il titolare; Alex", luce="il faro da interrogatorio, poi i neon dell'ufficio, poi la sirena rossa e blu",
 opz=O("azienda", luce=[[0, "sospetto"], [VOLO[0], "giorno", .10], [SIR, "bitono", .05]], scossa=[[CLAC, .8, .22], [SIR, 1.4, .45], ["02-0.12", .7, .3]],
  set=dict(bitono=True, faro=FUGA[:2], ore=[[0, 16.955], [G(CLAC - .02), 16.983], [G(CLAC + .05), 17.0]], secondi=[[0, 54], [1.5, 55], [3.5, 56], [4.0, 57], [4.5, 58], [5.0, 59], [CLAC, 60]], sirena=[SIR, 99]),
  chi=AL("scrivania") | COLL | CAPO([.66, 1.00, -62]), presenti=dict(capo=[["02-0.12", 99]]), va=dict(alex=[[SIR, None, FUGA, TAGLIO]]),
  cose=[dict(e="cartellaLavoro", x=-1.08, y=.60, z=1.50, gira=-30, da=SIR, va=[[0, [-1.08, .62, 1.50]], [G(SIR + .95), [-1.08, .62, 1.50]], [G(SIR + 1.35), [-1.12, 0, 1.58], "rimbalzo"]])],
  guarda=dict(alex=[[-9, "noi"], ["01:italia+0.10", [-1.5, 1.15, 1.6]], ["01:gravissimo-0.04", "noi"], ["02-0.10", "capo"], ["03:finito>+0.05", "noi"]], capo=[[-9, "alex"], ["02:mezza-0.15", [.30, 1.02, 1.55]], ["02:giornata", "alex"]], fulvio=[[-9, [-.8, 1.0, -.6]], [SIR, "alex"]], teresa=[[-9, [.8, 1.0, -.6]], [SIR, "alex"]]),
  azioni=dict(alex=[[-9, "fermo"], [SIR, "resa", dict(da=1)], ["03-0.15", "orologio", {}, .3], ["03:pure-0.20", "boss", {}, .3]],
   capo=[[-9, "fianchi"], ["02-0.10", "chevuoi", {}, .2], ["02:mezza-0.15", "orologio", {}, .3]], fulvio=[[-9, "tastiera"], [SIR, "scandalo", dict(da=1), .2]], teresa=[[-9, "tastiera"], [SIR, "paura", {}, .2]]),
  facce=dict(alex=[[-9, "sospettoso"], ["01:gravissimo+0.10", "furbo", .25], [SIR, "beccato", .05], ["03-0.10", "sprezzante", .2], ["03:pure-0.1", "sfacciato", .2]], capo=[[-9, "scandalizzata"], ["02:mezza", "arrabbiata", .2]], fulvio=[[-9, "stanca"], [SIR, "sconvolta", .1]], teresa=[[-9, "concentrata"], [SIR, "sconvolta", .1]]),
  riempi=[["02>", 99, "alex", .35]],
  inquadra=[VIA_(0, K(0, *VISO0), K(VOLO[0], *VISO1), trema=.004),
   VIA_(VOLO[0], K(VOLO[0], *VISO1), K(G(VOLO[0] + .26), [.02, 1.98, .05], [-.04, 1.95, -2.2], 56, 3), K(VOLO[1], *ORO0)),
   VIA_(VOLO[1], K(VOLO[1], *ORO0), K(CLAC, *ORO1), K(G(SIR - .06), *ORO1), trema=.003),
   VIA_(G(SIR - .06), K(G(SIR - .06), *ORO1), K(G(SIR + .12), *SIRE), K(G(SIR + .62), [-.76, 2.38, -1.90], [-.98, 2.50, -2.9], 46, -3)),
   VIA_(G(SIR + .62), K(G(SIR + .62), [-.76, 2.38, -1.90], [-.98, 2.50, -2.9], 46, -3), K(G(SIR + .84), [.35, 1.95, 1.70], [-.55, 1.60, -1.6], 60, 2), K(G(SIR + 1.08), *LARGO), K(T("02-0.12"), [.02, 1.40, 4.85], [-.48, 1.22, -.10], 49)),
   L("02-0.12", [-.42, 1.50, 2.85], [.60, 1.42, .95], 40, mossa="schianto", quanto=1.55, tempo=.22), L("03-0.12", [.34, 1.44, 2.80], [-.66, 1.25, 1.20], 41, **A(.08))]))

# ---------------------------------------------------------------- 2. la puntualita' (due scene: fuori dalla finestra prima e' buio, poi e' giorno)
S2B = T("05-0.25"); S3 = T("05>+0.30"); S2S = dict(titolo="Dieci minuti prima", da=S2, a=S2B, succede="All'alba sono gia' tutti dentro. Gratis", camera="la scrivania al buio, dormono tutti; su 'gratis' Alex ci guarda", luce="buio",
 testi=cartello("*7:50*", None, .08, round(T("04:gratis-0.1") - S2, 2), y=104, h=40),
 opz=O("azienda", luce="presto", set=dict(ore=[[0, 7.83], [99, 7.9]]), chi=AL("scrivania") | COLL,
  guarda=dict(alex=[[-9, [0, .9, .6]], ["04:gratis-0.15", "noi"]], fulvio=[[-9, [-.8, .9, -.6]]], teresa=[[-9, [.8, .9, -.6]]]),
  azioni=dict(alex=[[-9, "dormicchia"], ["04:gratis-0.20", "fermo", {}, .25], ["04:gratis", "boh", {}, .25]], fulvio=[[-9, "dormicchia"]], teresa=[[-9, "sbadiglia"]]),
  facce=dict(alex=[[-9, "assonnato"], ["04:gratis-0.15", "annoiato", .15]], fulvio=[[-9, "dorme"]], teresa=[[-9, "sfinita"]]), riempi=[[0, 99, "alex", .3]], inquadra=[FRONTE(0)]))
S2C = dict(titolo="Quando vuole", da=S2B, a=S3, succede="Il titolare arriva a meta' mattina col macchinone, ed entra come a teatro", camera="dalla finestra arriva il macchinone; il titolare entra e saluta", luce="giorno",
 testi=cartello("*10:50*", None, .05, round(T("05:dare-0.15") - S2B, 2), y=104, h=40),
 opz=O("azienda", luce="giorno", set=dict(ore=[[0, 10.83], [99, 10.9]], suv=["05-0.15", "05:quando"], apre=[[0, 1]]), chi=AL("scrivania") | COLL | CAPO("portaCapo"), presenti=dict(capo=[["05:dare-0.4", 99]]), va=dict(capo=[["05:dare-0.4", "05:l'esempio", [1.06, -.60, -18]]]),
  guarda=dict(alex=[[-9, "finestra"], ["05:dare-0.15", "capo"], ["05:l'esempio-0.1", "noi"]], capo=[[-9, "noi"]], fulvio=[[-9, "capo"]], teresa=[[-9, "capo"]]),
  azioni=dict(alex=[[-9, "fermo"], ["05:l'esempio-0.1", "applauso", {}, .3]], fulvio=[[-9, "tastiera"]], teresa=[[-9, "tastiera"]], capo=[[-9, "saluta"], ["05:l'esempio-0.15", "gala", {}, .3]]),
  facce=dict(alex=[[-9, "scettico"], ["05:l'esempio-0.1", "occhi al cielo", .25]], fulvio=[[-9, "stanca"]], teresa=[[-9, "annoiata"]], capo=[[-9, "trionfante"]]),
  inquadra=[L(0, [-1.75, 1.92, -.55], [-2.12, 1.40, -3.0], 50, **A(.06)), L("05:dare-0.20", [.12, 1.48, 3.20], [.42, 1.24, -.62], 47, **A(.05))]))

# ---------------------------------------------------------------- 3. la febbre: a casa, al telefono
S4 = T("06>+1.55"); R = lambda x: G(T(x) - S3); CHIAMA = R("06-0.62"); VIA6 = R("06>+0.06"); LETTO = MALATO()      # R = secondi dall'inizio della scena
S3S = dict(titolo="Trentanove", da=S3, a=S4, succede="Si e' svegliato con la febbre: a letto, borsa del ghiaccio e termometro. Chiama il capo in viva voce: dal telefono esce una nuvola di cubetti che diventa il capo e parla. Poi il telefono se lo risucchia", camera="dal termometro all'indietro fino ad Alex nel letto; i due insieme; il capo che si gonfia; il viso di Alex", luce="la mattina con le tende chiuse, la luce la fanno i cubetti",
 opz=O("camera", luce="febbre", set=dict(sobria=True), chi=AL("letto1", voce="nessuno") | dict(capo=dict(attore="titolare", dove=[.44, -1.02, -20], particelle=dict(n=7600, da="telefono", bocca=[0, .02, .06], nasce=[G(CHIAMA + .12), .75], muore=[VIA6, .62], s=1.10, su=.02, gonfia=[["06:oggi-0.1", 1], ["06:oggi+0.25", 1.16], ["06:cinque-0.05", 1.16], ["06:cinque+0.15", 1.34]], onde=True, verso=[-.48, 1.25, -1.5]))),
  cose=LETTO + [dict(e="vivaVoce", nome="telefono", o=dict(squilla=[G(CHIAMA - .55), G(CHIAMA - .08)]), x=.06, y=.80, z=-.66, rx=22, gira=-6, s=1.15)],
  guarda=dict(alex=[[-9, [.3, 1.1, 1.2]], ["05b:febbre", "noi"], [G(CHIAMA - .35), [.06, .8, -.6]], [G(CHIAMA + .25), [.44, 1.55, -1.0]], ["06>+0.10", [.06, .8, -.6]], ["06>+0.80", "noi"]], capo=[[-9, [-.55, 1.35, -.2]], ["06:va", [-.1, 1.5, 1.8]], ["06:oggi", [-.55, 1.30, .3]]]),
  azioni=dict(alex=[[-9, "fermo"], ["06:va-0.1", "preghiera", {}, .3], ["06:cinque", "fermo", {}, .3]], capo=[[-9, "fianchi"], ["06-0.1", "chevuoi", {}, .25], ["06:va-0.1", "gala", {}, .3], ["06:oggi-0.1", "nono", dict(da=1), .25]]),
  facce=dict(alex=[[-9, "dorme"], ["05b:svegliato-0.15", "assonnato", .25], ["05b:febbre", "commosso", .3], [G(CHIAMA + .15), "sorpreso", .12], ["06:va-0.1", "tenero", .3], ["06:cinque+0.1", "ma che fai", .2], ["06>+0.75", "annoiato", .2]], capo=[[-9, "scandalizzata"], ["06:va", "contenta", .2], ["06:oggi", "presuntuosa", .2]]),
  riempi=[[0, 99, "alex", .40]],
  inquadra=[VIA_(0, K(0, [.10, 1.13, -.52], [-.35, 1.10, -1.30], 38), K(G(.45), [.09, 1.14, -.46], [-.35, 1.11, -1.30], 38), K(R("05b>"), [.02, 1.44, .95], [-.34, 1.14, -1.45], 42)),
   VIA_(R("05b>"), K(R("05b>"), [.02, 1.44, .95], [-.34, 1.14, -1.45], 42), K(G(CHIAMA + .55), [.10, 1.50, 2.15], [.08, 1.27, -1.25], 48), K(R("06:oggi-0.12"), [.12, 1.50, 1.95], [.10, 1.29, -1.25], 47)),
   L("06:oggi-0.12", [-.34, 1.30, 1.35], [.14, 1.43, -1.10], 51, **A(.08)),
   VIA_(R("06>-0.02"), K(R("06>-0.02"), [.42, 1.16, .62], [-.10, 1.10, -1.25], 48), K(R("06>+0.50"), [.38, 1.18, .45], [-.16, 1.12, -1.30], 46), K(R("06>+0.95"), [-.20, 1.30, .10], [-.45, 1.19, -1.55], 42), K(R("06>+1.55"), [-.24, 1.30, -.02], [-.46, 1.20, -1.55], 41))]))
S5 = T("08>+0.45"); S4S = dict(titolo="Bravo!", da=S4, a=S5, succede="Alex al lavoro con la febbre. Starnutisce. Il titolare applaude: pero' in pausa", camera="Alex malato alla scrivania; il titolare accanto; Alex ci guarda", luce="giorno",
 opz=O("azienda", luce="giorno", set=dict(ore=[[0, 9.0], [99, 9.1]], carte=2), chi=AL("scrivania") | COLL | CAPO("accantoD"), presenti=dict(capo=[["08-0.16", 99]]), cose=MALATO(),
  guarda=dict(alex=[[-9, [0, 1.0, .5]], ["08-0.1", "capo"], ["08:starnutisci", "noi"]], capo=[[-9, [.15, 1.25, .75]]], fulvio=[[-9, "alex"]], teresa=[[-9, "alex"]]),
  azioni=dict(alex=[[-9, "tastiera"], ["08-0.16", "fermo"]], capo=[[-9, "applaude"], ["08:però", "nono", dict(da=1), .25]], fulvio=[[-9, "tastiera"]], teresa=[[-9, "tastiera"]]),
  facce=dict(alex=[[-9, "assonnato"], [.28, "perde la pazienza", .1], ["08-0.16", "tenero", .1], ["08:starnutisci", "giudico", .2], ["08:pausa", "occhi al cielo", .2]], capo=[[-9, "contenta"], ["08:però", "presuntuosa", .2]], fulvio=[[-9, "spaventata"]], teresa=[[-9, "spaventata"]]),
  inquadra=[FRONTE(0), L("08-0.16", [.12, 1.46, 3.20], [.42, 1.24, -.60], 47, **A(.05))]))

# ---------------------------------------------------------------- 4. la carriera
VOLA = ["09-0.25", "09:euro"]; S6 = T("12>+0.88"); S5S = dict(titolo="Vent'anni dopo", da=S5, a=S6, succede="L'orologio corre, le carte crescono, arrivano le ragnatele. Alex si prepara a essere nominato. Il responsabile e' un altro", camera="la scrivania ferma mentre il tempo vola; il titolare con Alex che si sistema; il figlio; padre e figlio; la faccia di Alex", luce="giorno, poi la polvere di vent'anni",
 testi=cartello("*20* ANNI", "DOPO", .30, round(T("09:forse") - S5, 2), y=104, h=36, h2=22),
 opz=O("azienda", luce=[[0, "giorno"], ["09:cento", "polvere", .8]], set=dict(ore=[[0, 9.0], [VOLA[0], 9.0], [VOLA[1], 57.0], [99, 57.2]], carte=3, cresce=VOLA), chi=AL("scrivania") | COLL | CAPO([.78, .98, -34]) | dict(figlio=dict(dove=[-.40, .98, 4])),
  presenti=dict(capo=[["10-0.35", "12>+0.02"]], figlio=[["11-0.16", "12>+0.02"]]), va=dict(alex=[["09:diventi-0.2", "09:diventi+0.4", "inPiedi"]], capo=[["11-0.16", None, [.52, .92, -10], TAGLIO]]),
  cose=[dict(e="cade", o=dict(cosa="coriandoli", n=50, largo=2.6, alto=2.6, fondo=1.6), x=0, y=0, z=1.0, da="11-0.16")],
  guarda=dict(alex=[[-9, [0, .9, .5]], ["09:cento", "noi"], ["10-0.2", "capo"], ["10:nuovo", "noi"], ["11-0.16", "figlio"], ["12:solo>", "noi"]], capo=[[-9, "noi"], ["11+0.2", "figlio"], ["11:portato", "noi"]], figlio=[[-9, "noi"]], fulvio=[[-9, [-.8, .9, -.6]], ["10-0.2", "capo"]], teresa=[[-9, [.8, .9, -.6]], ["10-0.2", "capo"]]),
  azioni=dict(alex=[[-9, "tastiera"], ["09:cento", "conte", {}, .3], ["09:diventi-0.1", "foulard", dict(da=1), .3], ["10+0.2", "fermo", {}, .3], ["10:nuovo-0.1", "inchino", {}, .3], ["11-0.16", "fermo"]], capo=[[-9, "annuncia"], ["10:nuovo-0.2", "presenta", {}, .3], ["11-0.16", "applaude"], ["12-0.15", "conforta", {}, .25]], figlio=[[-9, "ciao2"], ["11:papà-0.15", "colletto", {}, .3], ["12", "ok", {}, .3]], fulvio=[[-9, "tastiera"]], teresa=[[-9, "tastiera"]]),
  facce=dict(alex=[[-9, "determinato"], ["09:cento", "annoiato", .3], ["09:diventi", "compiaciuto", .3], ["10:nuovo", "fiero", .25], ["11-0.16", "sorpreso", .1], ["12>-0.2", "ma che fai", .2]], capo=[[-9, "trionfante"], ["12-0.1", "commossa", .2]], figlio=[[-9, "presuntuosa"], ["11:papà", "beata", .25], ["12", "furba", .2]], fulvio=[[-9, "sfinita"]], teresa=[[-9, "sfinita"]]),
  riempi=[["11-0.16", "12>+0.06", "figlio", .4]],
  inquadra=[FRONTE(0, quanto=.02), L("10-0.20", [-.30, 1.50, 4.00], [.30, 1.24, .20], 47, **A(.05)), L("11-0.16", [.08, 1.46, 4.55], [.06, 1.26, .95], 45, **A(.05)), L("12>+0.02", [-.10, 1.40, 1.75], [-.02, 1.26, -.52], 42, mossa="avanti", quanto=.10)]))

# ---------------------------------------------------------------- 5. la famiglia
SN = T("14-0.35"); S7 = T("14>+0.40"); S6S = dict(titolo="La famiglia", da=S6, a=SN, succede="L'abbraccio di gruppo", camera="il gruppo stretto nell'abbraccio", luce="giorno",
 opz=O("azienda", luce="giorno", set=dict(ore=[[0, 9.9], [99, 9.95]], carte=3), chi=AL([-.42, 1.05, 18]) | dict(fulvio=dict(dove=[-.96, .72, 26]), teresa=dict(dove=[.98, .74, -26])) | CAPO([.32, .98, -4]),
  guarda=dict(alex=[[-9, "capo"], ["13:famiglia-0.1", "noi"]], capo=[[-9, "noi"]], fulvio=[[-9, "capo"]], teresa=[[-9, "capo"]]),
  azioni=dict(alex=[[-9, "fermo"]], capo=[[-9, "gala"], ["13:qui-0.1", "abbraccio", {}, .3]], fulvio=[[-9, "applausolento"]], teresa=[[-9, "applausolento"]]),
  facce=dict(alex=[[-9, "scettico"], ["13:famiglia", "finto tonto", .2]], capo=[[-9, "commossa"], ["13:famiglia", "estasiata", .2]], fulvio=[[-9, "commossa"]], teresa=[[-9, "contenta"]]),
  inquadra=[L(0, [.02, 1.46, 5.35], [0, 1.18, .95], 53, **A(.08))]))
S6N = dict(titolo="Gli straordinari", da=SN, a=S7, succede="Le dieci e mezza di sera: tutti ancora alla scrivania. In famiglia non si paga", camera="la scrivania al buio, uguale a quella delle 7:50; su 'pagare' Alex crolla con la testa fra le zampe", luce="buio, solo la lampada",
 testi=cartello("*+5* ORE", "+0 EURO", round(T("14") - SN, 2), round(T("14:pagare-0.1") - SN, 2), y=104, h=36, h2=24),
 opz=O("azienda", luce="straordinari", set=dict(ore=[[0, 22.5], [99, 22.52]], carte=3), chi=AL("scrivania") | COLL,
  guarda=dict(alex=[[-9, [0, .9, .5]], ["14:pagare-0.15", "noi"]], fulvio=[[-9, [-.8, .9, -.6]]], teresa=[[-9, [.8, .9, -.6]]]),
  azioni=dict(alex=[[-9, "tastiera"], ["14:pagare-0.1", "sconforto", {}, .3]], fulvio=[[-9, "tastiera"]], teresa=[[-9, "tastiera"]]),
  facce=dict(alex=[[-9, "assonnato"], ["14:pagare-0.1", "annoiato", .2]], fulvio=[[-9, "sfinita"]], teresa=[[-9, "stanca"]]), riempi=[[0, 99, "alex", .3]], inquadra=[FRONTE(0)]))

# ---------------------------------------------------------------- 6. il traduttore
S8 = T("21>+0.35"); CUF = dict(e="cuffiaInterprete", addosso=["alex", "cranio"], o=dict(r=.278, h=.335), x=0, y=-.01, z=.0); S7S = dict(titolo="Il traduttore", da=S7, a=S8, succede="Un colloquio di lavoro. Accanto al titolare c'e' Alex con la cuffia da interprete e traduce tutto in diretta", camera="l'ufficio intero; il titolare; Alex; i due insieme; la candidata che capisce; il titolare; il no", luce="giorno",
 opz=O("ufficioCapo", luce="giorno", chi=AL("interprete") | CAPO("capo") | dict(giada=dict(dove=[-.02, 1.45, 184], vestito="cardigan")), cose=[CUF], presenti=dict(giada=[[-99, "16-0.15"], ["19>+0.05", "20-0.12"]]),
  guarda=dict(alex=[[-9, "giada"], ["15:tradotto-0.1", "noi"], ["16-0.1", "capo"], ["17-0.1", "noi"], ["18-0.1", "capo"], ["19-0.1", "noi"], ["20-0.1", "capo"], ["21-0.55", "noi"]], capo=[[-9, "giada"]], giada=[[-9, "capo"], ["17-0.1", "alex"], ["18-0.1", "capo"], ["19-0.1", "alex"], ["20-0.1", "capo"], ["21-0.1", "alex"]]),
  azioni=dict(alex=[[-9, "fermo"], ["15:tradotto-0.2", "tada", {}, .3], ["16+0.1", "orecchio", {}, .35], ["17-0.1", "spiega", {}, .3], ["18+0.05", "orecchio", {}, .3], ["19-0.1", "conte", {}, .25], ["20+0.05", "orecchio", {}, .3], ["21-0.15", "nega", {}, .25]], capo=[[-9, "fermo"], ["16-0.1", "racconta", {}, .3], ["18-0.1", "spiega", {}, .3], ["20-0.1", "dopo", {}, .3]], giada=[[-9, "fermo"]]),
  facce=dict(alex=[[-9, "furbo"], ["16", "scettico", .25], ["17-0.05", "annoiato", .2], ["18", "scettico", .2], ["19-0.05", "sprezzante", .2], ["20", "sospettoso", .2], ["21-0.1", "giudico", .15]], capo=[[-9, "presuntuosa"], ["18-0.1", "commossa", .2], ["20-0.1", "furba", .2]], giada=[[-9, "contenta"], ["17:trenta", "perplessa", .2], ["19", "delusa", .2], ["19:poco", "sconvolta", .15]]),
  riempi=[[0, 99, "alex", .35]],
  inquadra=[L(0, [-1.30, 1.72, 4.40], [-.32, 1.10, -.70], 50, **A(.06)), L("16-0.15", [.22, 1.50, 1.30], [.02, 1.38, -1.0], 44, **A(.06)), L("17-0.12", [-.62, 1.42, 1.15], [-1.02, 1.24, -.98], 42, **A(.05)), L("18-0.12", [-.40, 1.45, 2.65], [-.50, 1.22, -1.0], 50, **A(.05)), L("19>+0.05", [-.75, 1.52, -.55], [-.02, 1.38, 1.45], 42, **A(.06)), L("20-0.12", [.34, 1.48, .95], [.02, 1.40, -1.0], 44, **A(.06)), L("21-0.14", [-.88, 1.36, 1.00], [-1.13, 1.27, -.98], 40, mossa="avanti", quanto=.10)]))

# ---------------------------------------------------------------- 7. lo yacht: la scena approvata da Andrei il 31/12, uguale (cambia la voce di Alex)
Y = [.05, -1.53, 9.0]; R = "23:sacrifici+0.10"; W = "27>+0.30"; S9 = T("28>+0.55"); S8S = dict(titolo="Lo yacht", da=S8, a=S9, succede="Sembra un ufficio: Alex chiede le ferie, il titolare parla di crisi. La camera arretra ed e' uno yacht. L'azienda siamo tutti: Alex rema", camera="due persone davanti alla parete, primo piano del titolare, carrello all'indietro che svela tutto, campo e controcampo, lungo dal mare che si stringe su Alex", luce="ufficio, poi mattina",
 opz=O("yacht", luce=[[0, "ufficio"], [R, "mattina", .7]], chi=AL("dipendente") | CAPO("capo"),
  va=dict(alex=[["24-0.20", None, "dialogoA", TAGLIO], [W, None, "canottino", TAGLIO]], capo=[["24-0.20", None, "dialogoC", TAGLIO], [W, None, "prua", TAGLIO]]),
  guarda=dict(alex=[[-9, "capo"], ["23>+0.35", "mare"], ["23>+1.25", "cappello"], ["24-0.20", "capo"], ["27>-0.15", "noi"], [W, "noi"]], capo=[[-9, "alex"], ["23:dobbiamo", "noi"], ["23>+0.30", "alex"], [W, "noi"]]),
  azioni=dict(alex=[[-9, "fianco"], ["22:ferie-0.25", "tada", {}, .35], ["23-0.10", "fermo", {}, .35], ["24-0.20", "fermo"], ["24:yacht-0.25", "chevuoi", dict(da=1), .3], ["25+0.10", "conte", {}, .4], ["26-0.20", "io", {}, .3], [W, "rema"]],
   capo=[[-9, "conserte"], ["23-0.45", "scandalo", dict(da=1), .25], ["23:dobbiamo-0.2", "tieni", {}, .35], ["23>+0.45", "brinda", {}, .4], ["24-0.20", "tieni"], ["27-0.10", "brinda", {}, .35], [W, "brinda"]]),
  facce=dict(alex=[[-9, "sfacciato"], ["23+0.15", "ma che fai", .2], ["23:dobbiamo", "scettico", .25], ["23>+0.35", "sorpreso", .2], ["24-0.20", "sospettoso"], ["25+0.25", "giudico", .25], ["26-0.10", "preoccupato", .25], ["27+0.25", "beccato", .2], [W, "pausa"], ["28:cambia-0.10", "annoiato", .3], ["28:rema>+0.10", "occhi al cielo", .3]],
   capo=[[-9, "neutra"], ["23-0.12", "scandalizzata", .15], ["23:dobbiamo-0.1", "commossa", .3], ["23>+0.35", "fiera", .3], ["24+0.4", "sorpresa", .2], ["25-0.15", "presuntuosa", .25], ["27-0.10", "furba", .2], [W, "trionfante"]]),
  tiene=dict(capo=[["D", "spritz", "23:dobbiamo-0.1", 99]]),
  cose=[dict(e="berrettoCapitano", addosso=["capo", "testa"], da="23>+0.02", va=[["23>+0.02", [0, 1.7, 0]], ["23>+0.40", [0, 0, 0], "entra"]]), dict(e="canottino", x=Y[0], y=Y[1], z=Y[2], gira=14, da=W), dict(e="cimaTraino", o=dict(a=[Y[0] - .25, Y[1] + .30, Y[2] - 1.05], b=[0, .30, 6.35]), da=W),
   dict(e="remoA", mano=["alex", "D"], presa=[0, -.09, .02], mira=[Y[0] - .68, Y[1] + .44, Y[2] + .27], da=W), dict(e="remoA", mano=["alex", "S"], presa=[0, -.09, .02], mira=[Y[0] + .70, Y[1] + .44, Y[2] - .07], da=W)],
  riempi=[[0, "23-0.02", "alex", .35], ["24-0.20", "25-0.12", "alex", .45], ["26-0.12", "27-0.12", "alex", .5], [W, 99, "alex", .35]],
  inquadra=[L(0, [-.10, 1.30, 3.45], [-.10, 1.16, -.4], 46, **A(.10)), L("23-0.02", [.16, 1.60, 1.60], [.45, 1.40, -.36], 36, **A(.06)), L("23:dobbiamo-0.05", [.30, 1.52, 1.25], [.42, 1.44, -.36], 36, **A()), L(R, [4.7, 4.35, 12.3], [.22, .30, 1.0], 45, passa=1.75, come="morbida", **A()), L("24-0.20", [.80, 1.45, 2.75], [-.55, 1.24, 1.12], 47, **A(.06)),
   L("25-0.14", [-.55, 1.52, 2.95], [.70, 1.34, .95], 42, **A()), L("26-0.14", [.74, 1.40, 2.42], [-.53, 1.31, 1.12], 46, **A()), L("27-0.14", [-.32, 1.50, 2.55], [.72, 1.42, .95], 38, **A()), L(W, [2.7, .95, 17.2], [.20, -.78, 6.5], 33, **A()), L("28:cambia-0.15", [1.15, .05, 12.9], [.10, -.90, 9.0], 34, passa=1.1, come="morbida", **A())]))

# ---------------------------------------------------------------- 8. la penna
S10 = T("33>+0.55"); S9S = dict(titolo="La penna", da=S9, a=S10, succede="Il collega modello sgrida Alex che esce in orario. Trent'anni di azienda: gli hanno dato una penna. Non scrive", camera="i due di fronte; il collega; Alex; la penna alzata come una coppa; Alex; il collega che la prova", luce="pomeriggio in ufficio",
 opz=O("azienda", luce="neon", set=dict(ore=[[0, 17.03], [99, 17.1]]), chi=AL([-.55, 1.15, 40]) | dict(fulvio=dict(dove=[.54, 1.15, -40]), teresa=dict(dove="collegaD")),
  presenti=dict(alex=[[-99, "31-0.14"], ["32-0.14", "33-0.45"]]),
  cose=[dict(e="pennaPremio", mano=["fulvio", "D"], presa=[0, -.06, .03], s=1.5, da="31-0.05")],
  guarda=dict(alex=[[-9, "uscita"], ["29:giovani", "fulvio"], ["32>+0.05", "noi"], ["33-0.1", "fulvio"]], fulvio=[[-9, "alex"], ["31+0.05", "noi"], ["32-0.1", "alex"], ["33-0.45", [.45, 1.35, 2.1]], ["33:no", "noi"]], teresa=[[-9, [.8, .9, -.6]], ["29", "fulvio"]]),
  azioni=dict(alex=[[-9, "ciao1"], ["29:giovani", "fermo", {}, .3], ["30-0.1", "chevuoi", dict(da=1), .3], ["31-0.1", "fermo", {}, .3], ["32-0.15", "mento", {}, .3], ["33-0.2", "fermo", {}, .3]], fulvio=[[-9, "orologio"], ["29:voi-0.1", "nono", dict(da=1), .25], ["30", "fianchi", {}, .3], ["31-0.12", "mostra", {}, .2], ["33:no-0.1", "tieni", {}, .3]], teresa=[[-9, "tastiera"]]),
  facce=dict(alex=[[-9, "sfacciato"], ["29:giovani", "scettico", .2], ["30", "sospettoso", .2], ["31+0.15", "sorpreso", .2], ["32-0.1", "finto tonto", .2], ["32>+0.1", "furbo", .2], ["33:no+0.1", "tenero", .3]], fulvio=[[-9, "scandalizzata"], ["29:voi", "arrabbiata", .2], ["30:cosa", "pensa", .25], ["31-0.1", "trionfante", .15], ["32>", "perplessa", .25], ["33:no-0.05", "triste", .2]], teresa=[[-9, "stanca"]]),
  riempi=[[0, 99, "alex", .35]],
  inquadra=[L(0, [.0, 1.44, 5.15], [-.06, 1.18, 1.10], 49, **A(.05)), L("30-0.14", [.62, 1.42, 3.10], [-.36, 1.22, 1.15], 43, **A(.05)), L("31-0.14", [-.22, 1.46, 3.10], [.44, 1.42, 1.15], 43, **A(.08)), L("32-0.14", [.46, 1.40, 3.00], [-.38, 1.25, 1.15], 41, **A(.05)), L("33-0.45", [-.10, 1.50, 3.05], [.50, 1.34, 1.15], 41, mossa="avanti", quanto=.10)]))

# ---------------------------------------------------------------- 9. le dimissioni
S11 = T("36>+0.80"); PAN = "36-0.25"; S10S = dict(titolo="Le dimissioni", da=S10, a=S11, succede="Alex consegna la busta. Il titolare la prende come un tradimento: dopo tutto quello che ha dato. Un panettone. Scaduto", camera="Alex davanti alla scrivania; il titolare ferito; il panettone sul tavolo fra i due", luce="giorno",
 opz=O("ufficioCapo", luce="giorno", chi=AL([-.30, .98, 180]) | CAPO("capo"), presenti=dict(alex=[[-99, "35-0.14"], ["36:scaduto-0.15", 99]], capo=[[-99, "36:scaduto-0.15"]]),
  cose=[dict(e="bustaDimissioni", mano=["alex", "D"], z=-.05, y=.02, gira=180, da=-99, a="35-0.14"), dict(e="bustaDimissioni", x=-.34, y=.845, z=.18, rx=-90, gira=0, da="35-0.14"), dict(e="panettoneScaduto", x=0, y=.83, z=.12, s=1.2, da=PAN, va=[[PAN, [0, 1.25, .12]], ["36-0.02", [0, .83, .12], "entra"]])],
  guarda=dict(alex=[[-9, "capo"], ["35-0.14", "capo"], ["36:scaduto-0.15", "noi"]], capo=[[-9, "alex"], [PAN, [0, .95, .1]], ["36:scaduto>", "noi"]]),
  azioni=dict(alex=[[-9, "fianco"], ["34-0.25", "mostra", {}, .25], ["35-0.14", "fermo"], ["36+0.05", "tada", {}, .3], ["36:scaduto-0.15", "fianco", {}, .3]], capo=[[-9, "fermo"], ["34:dimetto", "scandalo", dict(da=1), .2], ["35-0.14", "giuro"], ["35:dato-0.2", "esaspera", {}, .3], ["36:scaduto", "fermo", {}, .3]]),
  facce=dict(alex=[[-9, "sfacciato"], ["34", "determinato", .2], ["35", "scettico", .2], ["36-0.1", "giudico", .2], ["36:scaduto-0.1", "sprezzante", .2]], capo=[[-9, "presuntuosa"], ["34:dimetto", "sconvolta", .15], ["35-0.1", "commossa", .2], ["36", "sorpresa", .2], ["36:scaduto+0.1", "imbarazzata", .2]]),
  riempi=[[0, 99, "alex", .45]],
  inquadra=[L(0, [.62, 1.50, -1.25], [-.25, 1.18, .98], 45, **A(.05)), L("35-0.14", [.12, 1.48, 1.15], [.02, 1.36, -1.0], 44, **A(.06)), L(PAN, [0, 1.42, 1.95], [0, 1.14, -.60], 46, **A(.05)), L("36:scaduto-0.15", [.02, 1.42, -1.05], [-.17, 1.14, .98], 46, **A(.05))]))

# ---------------------------------------------------------------- 10. libero
S12 = T("37:un'azienda>+0.30"); S11S = dict(titolo="Libero", da=S11, a=S12, succede="La piazza, il sole, il foulard al vento: finalmente libero. Dura cinque secondi", camera="Alex intero con la piazza dietro, poi il viso", luce="mattina",
 opz=O("piazza", luce="mattina", chi=AL([.1, -1.6, 0]), va=dict(alex=[[0, round(T("37:libero") - S11, 2), "centro"]]), vita=True, guarda=dict(alex=[[-9, "noi"], ["37:trova", [2.2, 1.7, 2.5]]]), azioni=dict(alex=[[-9, "fermo"], ["37:libero-0.1", "tada", {}, .35], ["37:trova", "ciuffo", {}, .35]]), facce=dict(alex=[[-9, "sorriso vero"], ["37:libero", "risata", .3], ["37:trova", "furbo", .25]]),
  inquadra=[L(0, [.55, 1.15, 5.6], [.05, 1.30, .4], 48, **A(.10))]))

# ---------------------------------------------------------------- 11. l'azienda "diversa": la prima inquadratura con un'altra vernice
NU = dict(nuova=True); C12 = "39-0.45"; S13 = D; S12S = dict(titolo="Diversa", da=S12, a=S13, succede="Un'altra vernice, lo stesso titolare, la stessa frase. Alle cinque Alex si alza e la sirena riparte. Capisci?", camera="il titolare nuovo a braccia aperte; Alex che capisce; la scrivania dell'inizio con altri colori; il viso di Alex", luce="giorno, poi allarme",
 opz=O("azienda", luce=[[0, "giorno"], ["39:reato-0.05", "bitono", .05], ["40:capisci-0.16", "giorno", .25]], set=NU | dict(bitono=True, ore=[[0, 9.0], ["39-0.60", 9.0], [C12, 16.95], ["39:orario", 16.984], ["39:orario+0.2", 17.0]], sirena=["39:reato-0.05", "40:capisci-0.16"]),
  chi=AL([-.55, 1.15, 34]) | CAPO([.68, .98, -16], "titolare2") | dict(ambrogio=dict(dove="collegaS"), samira=dict(dove="collegaD", vestito="giornalista")), va=dict(alex=[[C12, None, "scrivania", TAGLIO], ["39:orario", "39:orario+0.5", "inPiedi"]]), presenti=dict(capo=[[-99, C12]]),
  guarda=dict(alex=[[-9, "capo"], ["38:famiglia-0.05", "ritratto"], ["38>-0.05", "noi"], [C12, [0, .9, .5]], ["39:uscire", "noi"]], capo=[[-9, [-.10, 1.30, 3.2]], ["38:qui", "noi"]], ambrogio=[[-9, [-.8, .9, -.6]], ["39:orario+0.2", "alex"]], samira=[[-9, [.8, .9, -.6]], ["39:orario+0.2", "alex"]]),
  azioni=dict(alex=[[-9, "fermo"], ["38+0.1", "saluta", {}, .3], ["38:qui", "fermo", {}, .3], [C12, "tastiera"], ["39:uscire", "fermo", {}, .3], ["40:capisci-0.16", "capisci", dict(da=1), .25]], capo=[[-9, "gala"], ["38:qui-0.1", "abbraccio", {}, .3]], ambrogio=[[-9, "tastiera"], ["39:orario+0.25", "scandalo", dict(da=1), .2]], samira=[[-9, "tastiera"], ["39:orario+0.25", "paura", {}, .2]]),
  facce=dict(alex=[[-9, "sorriso vero"], ["38:qui", "sospettoso", .2], ["38>-0.1", "ma che fai", .2], [C12, "assonnato"], ["39:uscire-0.1", "furbo", .15], ["39:reato", "beccato", .15], ["40:capisci-0.16", "capisci", .2], ["40>+0.15", "occhiolino", .12]], capo=[[-9, "estasiata"]], ambrogio=[[-9, "sfinita"], ["39:orario+0.2", "sconvolta", .1]], samira=[[-9, "stanca"], ["39:orario+0.2", "sconvolta", .1]]),
  riempi=[[0, C12, "alex", .4]],
  inquadra=[L(0, [.06, 1.46, 5.1], [.06, 1.20, 1.08], 48, **A(.04)), L("38>-0.12", [.42, 1.42, 3.15], [-.40, 1.25, 1.15], 42, **A(.08)), FRONTE(C12, quanto=.05), L("39:uscire-0.18", [-.08, 1.95, -.95], [-.12, 2.40, -3.0], 38, **A(.08)), L("39:orario-0.08", [0, 1.34, 3.55], [0, 1.44, -.6], 49, mossa="avanti", quanto=.10), L("40:capisci-0.16", [.16, 1.50, 1.75], [-.03, 1.33, -.52], 42, mossa="avanti", quanto=.06)]))

SCENE = [S1, S2S, S2C, S3S, S4S, S5S, S6S, S6N, S7S, S8S, S9S, S10S, S11S, S12S]
M = lambda umore, da, a, v=0, **k: dict(umore=umore, da=da, a=a, volume=v, esce="taglio", **k)
suono = dict(tono="A", tema="casa",
 musica=[M("mistero", 0, 2.5, 0), M("tensione", SIR + .5, S2, -4), M("furbo", S2 + .1, "05:l'esempio>", -1), M("tenerezza", S3 + .1, S3 + CHIAMA - .1, -1), M("trionfo", "06-0.45", "06:oggi-0.05", -6), M("furbo", S4 + .1, "08>", -1), M("racconto", S5 + .1, "10:nuovo", 0), M("furbo", "11-0.1", "12>", -1), M("tenerezza", S6 + .1, SN, 0), M("noir", SN, S7, -1), M("furbo", S7 + .1, "20>", -1),
  M("furbo", S8 + .1, "23:sacrifici", 0), M("furbo", "28-0.4", S9, -2), M("racconto", S9 + .1, "31-0.2", -2), M("tensione", S10 + .1, "35>", -2), M("twist", S11 + .1, S12, 1), M("tenerezza", S12 + .2, "38>-0.05", -1), M("racconto", C12, "39:orario>", -1), M("furbo", "40:capisci-0.16", D, -1)],
 colpi=[["01:gravissimo+0.05", "colpo", -6], [CLAC, "colpo", -1], ["02-0.12", "orchestra", -7], ["05:dare-0.2", "tada", -5], ["06>+0.80", "trombone", -2], ["11-0.16", "tada", -5], ["12>+0.02", "trombone", -5], ["15:tradotto", "idea", -6], ["21-0.02", "colpo", -4], ["23>+0.40", "tada", -3], [W, "colpo", -4], ["31-0.12", "luccichio", -4], ["33:no+0.3", "trombone", -4], ["34:dimetto-0.05", "colpo", -4], ["36:scaduto>+0.1", "sbadabum", -4], ["38>-0.05", "colpo", -5], ["40>+0.1", "idea", -7]],
 effetti=[[1.5, "tic", -6], [VOLO[0] - .05, "soffio", -4], [3.5, "tic", 2], [4.0, "tic", 5, dict(alto=False)], [4.5, "tic", 7], [5.0, "tic", 7, dict(alto=False)], [CLAC, "timbro", 1], [SIR, "bitono", 6, dict(d=2.0)], [SIR + 2, "bitono", -9, dict(d=round(S2 - SIR - 2, 2))], [SIR + .62, "soffio", -8], [SIR + 1.3, "timbro", -9], ["04-0.55", "russare", -10], ["05-0.25", "auto_passa", -6], ["05:vuole+0.1", "clacson", -9], [S3 + CHIAMA - .55, "vibra", -1], [S3 + CHIAMA + .05, "cubetti", 1, dict(d=.8)], ["06:oggi-0.12", "soffio", -10], ["06>+0.04", "cubetti", 5, dict(d=.6, giu=True)], ["06>+0.68", "interruttore", 2], ["08>+0.05", "starnuto", -5], ["09-0.2", "ticchettio", -8], ["09:cento>", "moneta", -8], [SN, "interruttore", -5], ["23>+0.02", "soffio", -6], ["27>+0.45", "gulp", -40], ["33-0.45", "carta", -9], ["34-0.10", "carta", -5], ["36-0.10", "plop", -5], ["36:scaduto", "mosca", -10], [C12, "soffio", -10], ["39:reato-0.05", "bitono", -5, dict(d=round(T("40:capisci-0.16") - T("39:reato-0.05"), 2))]],
 ambiente=[["ufficio", 0, S3, -2], ["aria", S3, S4, 0], ["ufficio", S4, S7, -2], ["aria", S7, S8, 0], ["ufficio", S8, "23:sacrifici+0.4", 0], ["porto", "23:sacrifici", S9, 2], ["ufficio", S9, S10, -2], ["aria", S10, S11, 0], ["uccellini", S11, S12, 0], ["ufficio", S12, D, -2]],
 voci={"06": "telefono"}, zitto=[[2.5, SIR],["31>", "33:no+0.2"], ["35>", "36:scaduto>"]])
STACCHI = sorted({round(x["a"], 3) for x in SCENE} | {round(x["da"] if p["da"] in (0, x["da"]) else T(p["da"]), 3) for x in SCENE for p in x["opz"]["inquadra"]}); INIZI = sorted(q["parole"][0]["da"] for q in V.values())
def via(b):      # la scritta resta un attimo dopo la voce (le battute di una parola sola se no non si leggono), ma sparisce allo stacco e prima di chi parla dopo
    r = b["parole"][-1]["a"]; return round(max(r - .05, min([b["a"] + .32] + [x - .11 for x in STACCHI if x > r - .02][:1] + [x - .08 for x in INIZI if x > r - .02][:1])), 2)
VIA = {n: via(V[n]) for n in V}
for a, b in zip(SCENE, SCENE[1:]): assert abs(a["a"] - b["da"]) < 1e-6 and a["a"] > a["da"], (a["titolo"], a["da"], a["a"])
F.salva(SCENE, suono, scritte_via=VIA)
