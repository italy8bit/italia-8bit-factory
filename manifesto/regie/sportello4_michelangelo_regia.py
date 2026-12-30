"""La regia di "Sportello 4: Michelangelo", 30 s, pilota della rubrica. Uso: python3 manifesto/regie/sportello4_michelangelo_regia.py   ->  regie/sportello4_michelangelo.json
Lo schema vale per ogni puntata: Fulvio non alza gli occhi, il grande arriva dalla fila, tre rimbalzi sempre piu' piccoli, l'esplosione, il colpo di scena, la fila riparte."""
from _attrezzi import Film, P, L, cartello
F = Film("sportello4_michelangelo"); T = F.T; S2, S3 = 24.5, 27.5; PRIMA = 30 - S3
POSTO = dict(luogo="sportelli", luce="neon", pelle=2, calmo=True); SET = dict(di="comune", liberi=[0, 1, 0], lavori=3)
CARTE = [0, 1.02, -1.98]      # i fogli sul banco: Fulvio guarda sempre quelli
FILA = dict(dante=dict(dove=[.50, .62, 186]), colombo=dict(dove=[-.46, 1.02, 176]), nerone=dict(dove=[.18, 1.66, 182]))
scena = dict(titolo="Lo sportello", da=0, a=S2, succede="Michelangelo arriva allo sportello col pennello in mano. Dietro di lui, in fila, Dante, Colombo e Nerone. Fulvio non alza mai gli occhi dai timbri", camera="da dietro il vetro ai visi della fila, poi botta e risposta sempre piu' stretto; alla fine si guarda giu' dal buco del soffitto", luce="i neon del Comune",
 testi=cartello("SPORTELLO *4*", None, .10, 1.42, y=104, h=33) + cartello("*MICHELANGELO*", "ROMA, 1508", 1.55, 2.95, h=31),
 opz=POSTO | dict(set=SET, vita=dict(senza=["impiegato2", "cliente", "fila"]),
  chi=dict(fulvio=dict(dove="impiegato2"), michelangelo=dict(dove=[0, .30, 180]), **FILA),
  va=dict(michelangelo=[["01>+0.15", "01>+1.15", "sportello2"], ["07>+0.05", "07>+0.95", "lavori"]], dante=[["07>+0.3", "07>+1.1", [.10, -.62, 182]]]),
  tiene=dict(michelangelo=[["D", "pennello", -9, 99]], dante=[["D", "libroAperto", -9, "06-0.3"]], fulvio=[["D", "penna", "03-0.4", "05-0.3"]]),
  guarda=dict(fulvio=[[-9, CARTE], ["05:delega", "michelangelo"], ["06>+0.4", CARTE], ["09", "noi"], ["09>+0.1", CARTE]],
   michelangelo=[[-9, "fulvio"], ["05>+0.35", "noi"], ["06-0.15", "fulvio"], ["07>+0.05", [2.1, 1.2, -1.5]], ["08-0.1", "fulvio"], ["09>+0.15", [2.0, 3.2, -.55]]],
   dante=[[-9, [.4, 1.05, .3]], ["06", "michelangelo"], ["07>+0.4", "fulvio"]], colombo=[[-9, "michelangelo"]], nerone=[[-9, [-2.1, 2.6, -1.5]], ["06", "michelangelo"]]),
  facce=dict(fulvio=[[-9, "annoiata"], ["05-0.1", "furba"], ["06>+0.2", "annoiata"], ["09", "stanca"], ["09:soffitto>", "beata"]],
   michelangelo=[[-9, "fiera"], ["03>", "perplessa"], ["04", "presuntuosa"], ["05>+0.1", "sconvolta"], ["06-0.1", "furiosa"], ["07", "arrabbiata"], ["07>+1.0", "sorpresa"], ["08", "sconvolta"], ["09>+0.25", "sorpresa"], ["09>+1.0", "brilla"]],
   dante=[[-9, "concentrata"], ["06:papa", "spaventata"], ["07", "scettica"]], colombo=[[-9, "stanca"], ["06:papa", "sorpresa"], ["07", "furba"]], nerone=[[-9, "annoiata"], ["06:papa", "scandalizzata"], ["07", "annoiata"]]),
  azioni=dict(fulvio=[[-9, "timbra"], ["01:avanti-0.1", "andiamo"], ["01>+0.3", "tastiera"], ["03-0.4", "scrive"], ["05-0.3", "conserte"], ["06>+0.45", "timbra"], ["07:sportello-0.2", "indica", dict(x=.6)], ["09-0.2", "boh"], ["09:devono-0.1", "cielo"], ["09>+0.15", "timbra"]],
   michelangelo=[[-9, "fianchi"], ["02:dipingere-0.2", "cielo"], ["03", "fermo"], ["04-0.1", "giuro"], ["05", "conserte"], ["06-0.12", "esaspera"], ["07-0.4", "fianchi"], ["07>+0.05", "fermo"], ["08-0.12", "chevuoi"], ["09-0.2", "fermo"], ["09>+0.9", "regge", dict(y=1.52, x=.24, z=.30)]],
   dante=[[-9, "legge"], ["06-0.05", "paura"], ["07-0.3", "fermo"], ["08", "orologio"]], colombo=[[-9, "orologio"], ["03", "fermo"], ["06-0.02", "scandalo"], ["07", "conserte"]], nerone=[[-9, "sbadiglia"], ["02", "conserte"], ["06", "scandalo"], ["07", "sbadiglia"]]),
  inquadra=[P(-3, "primo", "fulvio", lato=12, mossa="avanti", quanto=.08), L("01:prossimo+0.25", [-.62, 1.40, -2.82], [.16, 1.24, .60], 54, limiti=False, mossa="avanti", quanto=.06),
   P("02-0.15", "primo", "michelangelo", lato=12, mossa="avanti", quanto=.08), P("03-0.15", "mezza", "fulvio", lato=-12), P("04-0.15", "primo", "michelangelo", lato=-10, mossa="avanti"),
   P("05-0.15", "primissimo", "fulvio", lato=8, mossa="avanti", quanto=.08), P("05>+0.2", "primissimo", "michelangelo", lato=6, mossa="avanti", quanto=.12), L("06-0.12", [.16, 1.44, -2.04], [-.02, 1.45, .30], 58, limiti=False, mossa="schianto", quanto=.12),
   P("06>+0.4", "primo", "fulvio", lato=-8), P("07:sportello-0.1", "mezza", "fulvio", lato=14), L("07>+0.12", [2.42, 1.62, 2.35], [1.98, 1.62, -1.2], 56, limiti=False, mossa="avanti", quanto=.08),
   P("08-0.12", "primo", "michelangelo", lato=-14, mossa="schianto"), P("09-0.2", "primo", "fulvio", lato=10), P("09:devono-0.05", "mezza", "fulvio", lato=-6, mossa="avanti"), L("09>+0.2", [1.86, 3.02, -.30], [1.63, 1.35, .30], 50, limiti=False, mossa="avanti", quanto=.16)]))
soffitto = dict(titolo="Il soffitto", da=S2, a=S3, succede="Michelangelo, sulla scaletta dell'imbianchino, ha rifatto il soffitto del Comune: due mani che si cercano fra le nuvole, e in mezzo il modulo timbrato", camera="da sotto, naso all'insu'; poi i visi della fila", luce="giorno", testi=[],
 opz=POSTO | dict(luce="giorno", set=SET | dict(affresco=True), vita=dict(senza=["impiegato2", "cliente", "fila"]), chi=dict(michelangelo=dict(dove="scala"), fulvio=dict(dove="impiegato2"), dante=dict(dove=[.62, .45, 150]), colombo=dict(dove=[.02, .70, 150]), nerone=dict(dove=[.42, 1.25, 160])), tiene=dict(michelangelo=[["D", "pennello", -9, 99]]),
  guarda=dict(michelangelo=[[-9, [1.8, 3.2, -.4]], [1.0, "noi"]], fulvio=[[-9, CARTE]], **{n: [[-9, [1.8, 3.2, -.4]]] for n in FILA}), facce=dict(michelangelo=[[-9, "beata"], [.9, "fiera"]], dante=[[-9, "estasiata"]], colombo=[[-9, "estasiata"]], nerone=[[-9, "sorpresa"], [2.1, "delusa"]], fulvio=[[-9, "annoiata"]]),
  azioni=dict(michelangelo=[[-9, "alzaMano"], [1.0, "fianchi"]], dante=[[-9, "fermo"], [1.7, "bacio"]], colombo=[[-9, "fermo"], [1.6, "applaude"]], nerone=[[-9, "conserte"]], fulvio=[[-9, "timbra"]]),
  inquadra=[L(0, [1.80, .50, .42], [1.80, 3.10, -.52], 64, limiti=False, mossa="avanti", quanto=.08), L(1.65, [1.55, 2.55, -1.55], [.30, 1.50, .75], 46, mossa="avanti", quanto=.08)]))
giro = dict(titolo="Avanti il prossimo", da=S3, a=30, come=1, t0=-PRIMA, succede="Fulvio timbra, non ha visto niente. Tocca al prossimo: si ricomincia", camera="la stessa ripresa dell'inizio, presa prima", luce="")
suono = dict(tono="G", tema="casa", musica=[dict(umore="furbo", da=0, a="05>", esce="taglio"), dict(umore="furbo", da="07-0.5", a="07>", volume=-3, esce="taglio"), dict(umore="tensione", da="07>+0.1", a="08", volume=-4, esce="taglio"), dict(umore="meraviglia", da=S2, a=S3, volume=2, esce="taglio"), dict(umore="furbo", da=S3, a=30)],
 colpi=[["06-0.02", "orchestra", 0], ["08-0.05", "colpo", -4], ["09>+0.9", "idea", -4], [S2, "luccichio", -2]],
 effetti=[[.08, "timbro", -8], ["01>+0.2", "campanella", -10], ["05>+0.45", "ticchettio", -8], ["06>+0.75", "timbro", -3], ["06>+1.35", "timbro", -3], ["07>+0.5", "plop", -6], ["08>+0.4", "plop", -8], ["09>+0.35", "plop", -6], [S3 + .55, "timbro", -5], [S3 + 1.55, "timbro", -5]],
 zitto=[["05>", "06"], ["08>", "09-0.1"]], voci={"06": "eco"})
F.salva([scena, soffitto, giro], suono)
