"""La compagnia si presenta: i 72 personaggi delle schede (js/compagnia.json), uno per volta, a casa loro e con la loro voce. Tre film: compagnia_1 (1-23), compagnia_2 (24-45), compagnia_3 (46-72).
Uso: python3 manifesto/regie/compagnia_regia.py        -> regie/compagnia_N_copione.json e regie/compagnia_N.json (i tempi si contano dalla voce: dopo "voce_studio.py prepara" si rilancia)

Come si scrive la regia di una persona, in una riga per campo. I pezzi sono separati da "|"; davanti c'e' la parola a cui sono agganciati (senza parola = dall'inizio della scena), dietro quello che succede:
  piani   "figura 14 avanti | piano mezza -16 | televisore primo 10"      piano, lato in gradi, movimento, altro=valore
  facce   "neutra | piano furba | televisore scandalizzata"
  gesti   "conserte | piano indica | televisore occhio"                   la cosa da tenere in mano arriva da sola col gesto
  chiavi  "terzo piano, televisore"                                       le parole accese nei sottotitoli
  suoni   "quattro notifica -6 | > applauso"                              nome e, se serve, volume in dB
Una parola detta due volte si prende col numero: "due2". "parola>" = quando ha finito di dirla, "parola+.3" = tre decimi dopo, ">" da solo = fine della battuta."""
import json, math, os, re, sys
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, "..", ".."))
from manifesto.npc import CON_COSA, compagnia
from manifesto.testi import larghezza
C = compagnia(); NOMI = list(C); pul = lambda w: re.sub(r"[^\wàèéìòù']", "", w.lower())
PARTI = [("compagnia_1", 1, 23, "GLI ABITANTI"), ("compagnia_2", 24, 45, "ANCORA ABITANTI"), ("compagnia_3", 46, 72, "STORIA E MASCHERE")]

R = dict(
 carmela=("figura 14 avanti | al mezza -16 | non2 primo 10", "neutra | Però furba | luce sospettosa | due scandalizzata | non2 complice | > occhiolino", "conserte | Però sussurra | non2 occhio", "terzo piano, televisore", "accesa interruttore -8"),
 ciro=("figura -12 avanti | Perché mezza 16 | La primo -8", "contenta | Allora furba | capello fiera | La malinconica | ascoltata complice", "presenta | Perché taglia | La confida", "comodo, ascoltata", "Perché forbici -4"),
 ambrogio=("figura 12 avanti | Cinque mezza -14 | mandami primo 10", "stanca | call concentrata | quattro presuntuosa | mandami sfinita", "orologio | Cinque telefono | mandami dopo", "call, mail", "mail notifica -4 | call2 vibra -8"),
 marisa=("figura -14 avanti | No mezza 12 | Ai primo -10", "scettica | stai contenta | coraggioso perplessa | Ai presuntuosa | giacca annoiata", "scandalo | No nono | coraggioso cosicosi | Ai fianchi", "coraggioso, giacca", ""),
 nando=("totale 6 | Roma primo 14 | Mo mezza -10", "scettica | Roma presuntuosa | anni annoiata | Mo furba | scorciatoia ride", "volante | fretta chevuoi | Roma volante", "tremila anni, scorciatoia", "0 clacson -8 | > clacson -6"),
 bruna=("figura 14 avanti | Le mezza -14 | Sono2 primo 8", "annoiata | certo scettica | parcheggio presuntuosa | confessione trionfante", "conserte | Le ferma | Sono2 annota", "quattro frecce, confessione", "0 fischietto -8"),
 gino=("figura -12 avanti | Te mezza 14 | cosette2-.5 primo -8", "fiera | Te complice | Antipasto golosa | dolce estasiata | cosette2 furba", "stop | Te tiprego | Antipasto conta | cosette2-.4 bacio", "due cosette, cosette2", "> piatto_rotto -14"),
 assunta=("figura -24 avanti stringi=.8 | Quanto mezza -6 | Finché primo -20", "contenta | Poco scandalizzata | Siediti contenta | vuole pensa | basta presuntuosa | Finché complice", "mescola | mangiato fame | Quanto assaggia | Finché mostra", "poco, quanto basta, mano", "0 frigge -14"),
 osvaldo=("figura 16 avanti | Non mezza -14 | stavano primo 10", "scettica | destra presuntuosa | Non annoiata | sessantotto malinconica | stavano delusa", "umarell | tubo indica | Non nono | Ma umarell", "destra, sessantotto", "0 martello -14 | Non trapano -20"),
 rocco=("figura -14 avanti | Due mezza 12 | miei-.4 primo -8", "contenta | finito fiera | due2 furba | tuoi occhiolino", "ok | Due martella | due2 nono", "due giorni, miei", "Due martello -10"),
 teresa=("figura 10 avanti | tu mezza -14 | avessi-.5 primo 8", "neutra | Interrogo trionfante | tu scettica | avrei sconvolta | avessi presuntuosa | quattro furba", "silenzio | tu indica | avrei nono | avessi spiega | Come fianchi", "se io avrei, quattro", "quattro sbagliato -8"),
 donpino=("figura 12 avanti | Quaranta mezza -12 | di primo 8", "contenta | breve beata | Quaranta fiera | di complice | tortellini golosa", "abbraccio | Quaranta dopo | di confida", "breve, tortellini", "> campana -10"),
 agata=("figura -12 | La mezza 14 avanti | Ma primo -8", "fiera | Provvidenza beata | Ma furba | telefonato complice", "fischia | fila andiamo | La prega | telefonato chiamami", "provvidenza, telefonato", "0 fischietto -6 | > pallone -8"),
 pina=("figura 14 avanti | Ah mezza -12 | Suo primo 6", "scettica | Tu sospettosa | Ah sorpresa | mah2 annoiata | peggio disgustata", "conserte | Tu chevuoi | mah2 conserte | peggio menefrego", "figlio, peggio", ""),
 tonio=("figura -22 avanti | Mi mezza 12 | poi primo -10", "fiera | No sorpresa | occhi commossa | giuro fiera | poi malinconica | andare colpevole", "mostra | Mi giuro | poi ciao1", "così2, per rispetto", "0 gabbiano -10 | andare tuffo -8"),
 efisio=("totale 14 avanti | sole-.5 mezza -10 | telefono2 primo 10", "neutra | piove pensa | sole scettica | pecore furba", "appoggia | Domani cielo | Il appoggia", "piove, pecore", "0 pecora -12 | > pecora -5"),
 elsa=("figura 12 avanti | Ma mezza -12 | posto-.4 primo 8", "contenta | disturbare imbarazzata | Ma presuntuosa | trent'anni furba", "tiprego | Ma fianchi | posto-.3 indica", "disturbo, trent'anni", ""),
 bepi=("figura 14 avanti | Eh mezza -12 | Facciamo primo 8", "ride | Eh pensa | montagna malinconica | Facciamo trionfante", "brinda", "un'ombra, due", "due cincin -8"),
 nives=("figura -14 avanti | Sono mezza 12 | Io primo -8", "scettica | uno scandalizzata | montagna fiera | Io arrabbiata", "fianchi | Sono orologio | La indica | Io andiamo", "uno, montagna", "Sono ticchettio -10"),
 fulvio=("mezza 0 avanti | No primo 14 | Sportello mezza -8 | Che primissimo 4", "annoiata | No perplessa | Serve stanca | quattro neutra | chiuso trionfante", "timbra | No nono | Serve dopo | Sportello timbra", "timbro del timbro, chiuso", "0 timbro -4 | Sportello timbro -6 | > timbro -4"),
 loredana=("figura 12 avanti | fidanzatino-.4 mezza -12 | quando-.2 primo 8", "innamorata | bello estasiata | fidanzatino furba | confetti golosa", "abbraccio | bello applaude | fidanzatino confida | quando tiprego", "bello, confetti", ""),
 dino=("figura -14 avanti | tuffavo-.3 mezza 14", "fiera | leggenda presuntuosa | tuffavo estasiata | pesci malinconica", "fianchi | ero presenta | tuffavo racconta | applaudivano applaude", "leggenda, pesci", "tuffavo tuffo -8 | > applauso -10"),
 ilaria=("figura 14 avanti | Senti primo -12 | Dice mezza 12", "complice | Ssst concentrata | parla brilla | Dice scandalizzata | duemiladiciannove arrabbiata", "asciuga | Ssst silenzio | Senti orecchio | Dice fianchi", "motore, duemiladiciannove", "Senti auto_non_parte -10"),

 italo=("figura 14 avanti | Prima mezza -12 | E primo 10", "furba | maturo fiera | terza brilla | silenzio malinconica | curva beata", "fianchi | giallo idea | Prima volante | silenzio-.3 silenzio | Quello racconta", "verde maturo, curva", "Prima auto_passa -8"),
 tito=("figura -10 avanti | La mezza 12 | caffè-.2 primo -6", "fiera | Non scandalizzata | voce fiera | cristallo estasiata | capite commossa | caffè contenta", "canta | Non stop | La canta | caffè-.2 porge", "voce, cristallo, caffè", "> applauso -8"),
 ugo=("figura 12 avanti | Tutti mezza -12 | Poi primo 8", "sfinita | salita stanca | ritorno fiera | brioche golosa | Due furba", "esulta | Tutti esaspera | Anche fianchi | brioche bacio", "in salita, brioche", "0 bici -10"),
 renata=("figura -12 avanti | Il mezza 12 | Restate primo -6", "neutra | diretta fiera | chiuso sorpresa | ieri perplessa | Restate contenta", "microfono", "portone, chiuso2", "0 tuono -14 | > porta_chiude -8"),
 gualtiero=("totale 0 avanti | Stasera mezza 12 | che primo -8 | dopo-.1 mezza 0 indietro", "ride | Stasera furba | incredibile sorpresa | diremo complice | dopo ride", "presenta | Stasera gala | che silenzio | dopo indica", "buonasera, pubblicità", "0 sigla -10 | > applauso -6"),
 kevin=("figura 14 avanti | Sono mezza -12 | tipo primo 8", "annoiata | arrivo neutra | strada presuntuosa | sono2 colpevole", "telefono | strada-.4 menefrego | sono2 sbadiglia", "in strada, letto", "0 notifica -8"),
 giada=("figura -26 avanti | Nonna mezza 14 | Più primo -10", "contenta | Fermi scandalizzata | Nonna contenta | naturale2 concentrata | Guarda brilla", "scatta | Fermi stop | Nonna scatta", "sugo, naturale2", "0 foto -6 | Guarda foto -6"),
 sofia=("figura 12 avanti | perché2-.1 mezza -12 | perché3-.1 primo 8", "sorpresa | ritardo perplessa | arrabbiato sospettosa | partito brilla", "alzaMano | treno indica | arrabbiato chevuoi | partito saltella", "perché, perché2, perché3", ""),
 leo=("figura -12 avanti | Si2 mezza 12 | Posso primo -8", "presuntuosa | così fiera | Flavio trionfante | Posso imbarazzata", "alzaMano | Veramente numero | Si2 spiega | Posso alzaMano", "Anfiteatro Flavio, bagno", "Flavio giusto -8"),
 samira=("figura 12 avanti | No mezza -12 | Va primo 8", "contenta | esiste presuntuosa | No scettica | Va delusa | maglietta imbarazzata", "spiega | esiste nono | Va sospira", "colpo d'aria, maglietta", ""),
 amadou=("mezza 10 avanti | carbonara primo -10 schianto | Va mezza 12 | Fuori primo 4", "neutra | panna perplessa | carbonara sconvolta | Va contenta | Esci neutra | Fuori arrabbiata", "assaggia | carbonara esaspera | Va ok | Esci andiamo | Fuori nono", "panna, esci", "carbonara sbagliato -8 | > porta_sbatte -8"),
 li=("mezza 8 avanti | due primo -12 | Le mezza 10", "complice | Macchiato contenta | lamentele furba | offre occhiolino", "asciuga | Macchiato conta | due confida | Le serve", "il solito, casa", "0 caffe -12 | > tazzina -8"),
 rosa=("figura 12 avanti | No mezza -12 | Come primo 8", "colpevole | Respiri contenta | verde neutra | rosa imbarazzata | me furba | peggio triste", "porge | Respiri conforta | No nono | Come presenta | Ma boh", "raccomandata, peggio", "0 campanello -10"),
 ottavio=("figura 14 avanti quota=basso | Dal mezza -12 | Nel primo 8", "fiera | ristrutturazione presuntuosa | Dal annoiata | sedere imbarazzata", "gala | Dal niente | gradirei tiprego", "ristrutturazione, millesettecentotré", "> crollo -16"),
 gaetano=("figura -12 avanti | arriverà mezza 14 | Di primo -8", "neutra | dodici2 fiera | domani imbarazzata | disagio contenta", "annuncia | Di boh | Ci inchino", "otto e dodici2, domani", "0 annuncio -8 | > treno_fischio -12"),
 ettore=("figura 10 avanti | Ma mezza -14 | io2-.1 primo 10", "arrabbiata | commento2 furiosa | rigore sconvolta | basilico furiosa", "conserte | non2 stop | Ma esaspera | io2 giuro", "non2 commento2, basilico", "> boato -12"),
 toni=("figura 12 avanti | Poi mezza -12 | schiena2 figura 8 orbita", "triste | Sempre sfinita | basso brilla | schiena2 estasiata", "sospira | Poi orecchio | basso febbre | schiena2 balla", "il basso, guarisce", ""),
 wanda=("figura 10 avanti | busta-.6 mezza -12 | bolletta-.3 primo 8 | Più primissimo -4", "concentrata | luce estasiata | busta sorpresa | bolletta spaventata | Centoquaranta sconvolta | Più neutra", "magia | bolletta paura | Centoquaranta soldi", "luce, bolletta, iva", "0 gong -14 | bolletta scontrino -8"),
 priamo=("figura -12 avanti | Se mezza 12 | Sono primo -6", "pensa | Dipende scettica | Se presuntuosa | duecento furba", "pensa | Se spiega | dipende2 cosicosi | Sono soldi", "dipende, duecento euro", "> moneta -8"),
 virgilio=("figura 10 avanti | destra-.5 mezza -14 | Eravamo primo 8 | diciannove primissimo -4 schianto", "stanca | storia annoiata | bar brilla | venti pensa | diciannove spaventata", "spiega | destra-.4 indica | Eravamo conta | diciannove paura", "storia, bar, diciannove", ""),
 brandon=("figura 14 avanti | One mezza -12 | Yes primo 8", "contenta | look estasiata | Honey contenta | pizza golosa | Yes fiera", "fianchi | look scatta | One numero | another ok", "cappuccino, pizza, after", "look foto -8"),
 kelly=("figura -12 avanti | Why mezza 12 | What primo -8", "contenta | Dinner golosa | Why perplessa | three sconvolta", "legge | Why chevuoi | What esaspera", "six o'clock, three", "0 campana -14"),

 nerone=("figura 12 avanti quota=basso | No mezza -12 | Tu2 primo 8", "fiera | sentimento beata | tu furiosa | senza delusa", "cetra | tu indica | senza-.2 piange", "applaudite, sentimento2", "sentimento applauso -8"),
 cleopatra=("figura -12 avanti | roma2 mezza 12 | E primo -6", "annoiata | roma2 fiera | aspettare furba", "fianchi | roma2 presenta | E sventaglia", "Roma2, aspettare", ""),
 spartaco=("figura 12 avanti quota=basso | Oppure mezza -12 | io2 primo 8", "neutra | porta arrabbiata | Oppure fiera | esco trionfante", "conserte | Oppure brandisce | io2 andiamo", "porta, esco", "0 boato -16 | > spada -6"),
 livia=("figura 12 avanti | Io primo -10", "contenta | caro complice | pensata furba | te occhiolino", "regge | Io confida | te brinda", "tua, prima di te", "> cincin -10"),
 polo=("totale 14 avanti | questo mezza -12 | comincio primo 8", "innamorata | stelle estasiata | niente furba | Siediti contenta", "racconta | stelle cielo | questo niente | Siediti conforta", "stelle, dall'inizio", ""),
 lucrezia=("figura -12 avanti | Perché primo 10", "complice | vino contenta | nessuno triste | io imbarazzata", "regge | Perché boh", "solo vino, nessuno", "Perché versa -10"),
 machiavelli=("figura 12 avanti | Io primo -10", "neutra | sorridi contenta | Io furba | vinto trionfante", "pensa | sorridi presenta | Io pensa", "sorridi, ho già vinto", ""),
 michelangelo=("figura -12 avanti | Quando2 mezza 14 | E primo -8 schianto", "annoiata | finito arrabbiata | E sospettosa | Papa furiosa", "martella | Quando2 conserte | E esaspera", "finito2, Papa", "0 martello -8"),
 raffaello=("figura 10 avanti | Non mezza -12 | Michelangelo primo 8", "contenta | Scusate imbarazzata | bene beata | intenzione furba | arrabbiato spaventata", "dipinge | Non boh | Michelangelo confida", "mi è venuto bene, Michelangelo", ""),
 caravaggio=("figura 12 avanti | E mezza -12 | Vuoi primo 8", "concentrata | tutta fiera | guardi sospettosa | quadro furba | problema furiosa", "regge | problema-.2 leprendi", "spegni la luce, problema", "luce> soffio -8"),
 caterina=("figura -12 avanti | Anche mezza 12 | Mangiate primo -8", "fiera | questo2 presuntuosa | forchetta trionfante | senza annoiata", "sventaglia | Anche conta | Mangiate presenta", "noi, forchetta", ""),
 casanova=("figura 12 avanti | Suo mezza -12 | Dov'è primo 8", "innamorata | notte complice | marito furba | scale spaventata | finestra sorpresa", "inchino | notte bacio | Suo orecchio | Dov'è scruta", "la notte, finestra", "scale passo -8 | > bussa -6"),
 vivaldi=("figura -10 avanti | Ho mezza 12 | La-.1 primo -8", "fiera | Allegro brilla | detto arrabbiata | assonnato delusa | pioggia sorpresa | dopo furiosa", "violino | Primavera dirige | assonnato esaspera | La stop", "allegro, dopo", "> tuono -12"),
 volta=("figura 10 avanti | Adesso mezza -12 | Ha primo 8", "contenta | Zinco concentrata | tocchi furba | sentito sorpresa | Prego presuntuosa", "conta | Adesso porge | Ha idea | Prego inchino", "rame, zinco, prego", "qui> bip -6"),
 marconi=("figura -14 avanti | Mi2 mezza 12 | È primo -8", "concentrata | senti perplessa | Tre sorpresa | esse estasiata | Dall'altra commossa", "silenzio | Mi orecchio | Tre conta n=3 | Dall'altra cielo", "tre punti, dell'oceano", "Tre bip -4 | Tre+.25 bip -4 | Tre+.5 bip -4"),
 puccini=("figura 12 avanti | Però mezza -12 | Lentamente primo 8", "contenta | luminoso beata | Però triste | qualcuno furba | Lentamente malinconica | archi commossa", "dirige | Però stop | Lentamente dirige", "morire, archi", ""),
 artusi=("figura 12 avanti | Lento mezza -12 | fretta-.6 primo 8", "contenta | brodo fiera | Lento beata | fretta scandalizzata | famiglie furba", "assaggia | uno numero | Lento mescola | famiglie-.4 nono", "il brodo, cattive famiglie", "0 bolle -12"),
 margherita=("figura -12 avanti | Un'altra mezza 12 | Per2 primo -8", "contenta | popolare presuntuosa | fetta golosa | me imbarazzata | Regno fiera", "assapora | Non nono | Per2 giuro", "popolare, regno", ""),
 esposito=("figura 12 avanti | Pomodoro mezza -12 | Però primo 8", "spaventata | Pomodoro fiera | Però imbarazzata | voi colpevole", "inchino | Pomodoro porge | Però mostra | Lo giuro", "basilico, con le mani", ""),
 pulcinella=("figura 12 avanti | dico2-.2 mezza -12 | modo-.2 primo 8", "furba | nessuno complice | tutti ride | credere occhiolino", "confida | nessuno silenzio | dico2 gala | modo occhio", "segreto, a tutti", ""),
 arlecchino=("figura -10 avanti quando=1.3 | Due mezza -12 | indovina primo 8", "ride | là sorpresa | padroni furba | mangia golosa", "saltella | Due conta n=2 | indovina fame", "due padroni, chi la mangia", "0 fischietto -14 | là soffio -6"),
 colombina=("figura 12 avanti | Il mezza -12 | Come primo 8", "complice | padrone furba | lui annoiata | sempre occhiolino", "spazza | fare fianchi | Il confida | Come intesa", "crede, sempre", "0 spazza -10"),
 pantalone=("figura -12 avanti | Per primissimo 6 schianto | E mezza 12 | cucchiaino-.4 primo -8", "neutra | Quanto sconvolta | caffè scandalizzata | zucchero sospettosa | cucchiaino furba | casa golosa", "conta | Quanto esaspera | E chevuoi | cucchiaino-.4 confida | portare sgraffigna", "quanto, cucchiaino", "Quanto moneta -6"),
 balanzone=("figura 12 avanti | premesso mezza -12 | non-.1 primo 8", "fiera | ovvero concentrata | premesso presuntuosa | semplice trionfante | non imbarazzata", "spiega | premesso numero | semplice-.4 presenta | non boh", "ovvero, la domanda", ""),
 brighella=("mezza 10 avanti | fila-.3 primo -10 | Ma mezza 8", "furba | conosce complice | fa occhiolino | Ma neutra | niente colpevole", "confida | conosce intesa | fila sgraffigna | Ma nono", "uno, niente", ""),
 befana=("figura -20 avanti | Carbone mezza 12 | Però primo -8", "scettica | disordine scandalizzata | te furba | Però contenta | mostro occhiolino", "spazza | Carbone indica | te porge | mica nono", "carbone, dolce", "0 spazza -10"),
 babbo=("figura 12 avanti | Va mezza -12 | Le primo 8", "contenta | volare stanca | pezzettino golosa | cos'è sorpresa | Ah estasiata | Le beata", "saluta | grazie stop | pezzettino fame | Le menefrego", "un pezzettino, renne", "0 campane_festa -14"))

EXTRA = dict(      # quello che non sta in una riga: luce che cambia, ingressi, occhi altrove, cosa in mano, chi si toglie dallo sfondo
 margherita=dict(tiene=[["D", "pizzaMano"]]), artusi=dict(vita={"senza": ["cugino"]}),
 caravaggio=dict(luce=[["", "fuoco"], ["luce>", "notte"]]), arlecchino=dict(dove="lontanoS", va=[["-.45", "+.35", "centro"], ["Anzi-.15", "là+.25", "destra"]]), osvaldo=dict(guarda=[["", [2.4, .3, -1.2]], ["Mah>", "noi"]]),
 sofia=dict(quota="basso"), casanova=dict(guarda=[["", "noi"], ["scale", [3, 2.6, -1]], ["Dov'è", "noi"]]), marconi=dict(guarda=[["", "noi"], ["Dall'altra", [0, 3.4, 3]]]), polo=dict(guarda=[["", "noi"], ["montagne", [1.2, 4.5, 3]], ["questo", "noi"]]))
MUSICA = dict(      # da quale personaggio parte ogni brano
 compagnia_1=[("", "furbo"), ("ambrogio", "ottobit"), ("nando", "roma"), ("gino", "tarantella"), ("osvaldo", "furbo"), ("donpino", "tenerezza"), ("pina", "duello"), ("tonio", "malinconia"), ("elsa", "settecento"), ("bepi", "marcia"), ("fulvio", "mistero"), ("loredana", "dolcevita"), ("ilaria", "ottobit")],
 compagnia_2=[("", "dolcevita"), ("tito", "epico"), ("ugo", "furbo"), ("renata", "tensione"), ("gualtiero", "trionfo"), ("kevin", "ottobit"), ("sofia", "racconto"), ("samira", "tenerezza"), ("amadou", "duello"), ("li", "dolcevita"), ("ottavio", "settecento"), ("gaetano", "marcia"), ("ettore", "epico"), ("toni", "twist"), ("wanda", "mistero"), ("priamo", "furbo"), ("virgilio", "roma"), ("brandon", "tarantella")],
 compagnia_3=[("", "roma"), ("cleopatra", "mistero"), ("spartaco", "epico"), ("livia", "roma"), ("polo", "meraviglia"), ("lucrezia", "noir"), ("machiavelli", "rinascimento"), ("caravaggio", "tensione"), ("caterina", "rinascimento"), ("casanova", "serenata"), ("vivaldi", "settecento"), ("volta", "racconto"), ("puccini", "malinconia"), ("artusi", "tenerezza"), ("margherita", "marcia"), ("esposito", "tarantella"), ("pantalone", "furbo"), ("befana", "mistero"), ("babbo", "meraviglia")])
FILA = dict(compagnia_1=["carmela", "bruna", "osvaldo", "assunta", "nando", "agata", "dino"], compagnia_2=["giada", "toni", "sofia", "amadou", "tito", "kelly", "gualtiero"], compagnia_3=["cleopatra", "nerone", "pulcinella", "michelangelo", "babbo", "befana", "spartaco"])
GRUPPO = {"brinda": "saluta", "timbra": "ok"}


def pezzi(s): return [x.strip() for x in s.split("|") if x.strip()]


def segna(testo, chiavi):
    """Le parole accese: "due2" = la seconda volta che dice "due"."""
    P = testo.split(); q = [pul(p) for p in P]
    for k in filter(None, (x.strip() for x in chiavi.split(","))):
        W = [(pul(re.sub(r"\d$", "", w)), int(w[-1]) if w[-1].isdigit() else 1) for w in k.split()]; n = W[0][1]; hit = [i for i in range(len(P) - len(W) + 1) if all(q[i + j] == w for j, (w, _n) in enumerate(W))]
        if not hit: raise SystemExit(f'"{k}" non c\'e\' in: {testo}')
        for j in range(len(W)): i = hit[min(n, len(hit)) - 1] + j; P[i] = "*" + P[i].strip("*") + "*"
    return " ".join(P)


class Tempi:
    """Da "due2-.1" al secondo della scena."""
    def __init__(self, b, inizio): self.W = b["parole"]; self.t0 = inizio
    def __call__(self, x):
        if x == "": return 0.
        if re.fullmatch(r"\d", x): return float(x)
        m = re.fullmatch(r"(>|[^\d>+]+?(?=[\d>+-]|$))?(\d)?(>)?([+-]\d*\.?\d+)?", x); w, n, fine, piu = m.groups()
        if not w: return round(self.W[0]["da"] + float(piu or 0) - self.t0, 3)
        if w == ">": return round(self.W[-1]["a"] + .08 + float(piu or 0) - self.t0, 3)
        L = [p for p in self.W if pul(p["p"]) == pul(w)]
        if not L or len(L) < int(n or 1): raise SystemExit(f'"{x}": non trovo la parola in {" ".join(p["p"] for p in self.W)}')
        p = L[int(n or 1) - 1]; return round((p["a"] if fine else p["da"]) + float(piu or 0) - self.t0, 3)


def valore(s):
    try: return json.loads(s if not s.startswith(".") and not s.startswith("-.") else s.replace(".", "0.", 1))
    except ValueError: return s


def leggi(s, T, prima, anticipo, noti=None):
    """[(secondo, [parole del comando])]. La prima, senza aggancio, parte da "prima"."""
    out = []
    for i, x in enumerate(pezzi(s)):
        q = x.split(); libero = i == 0 and (noti is None or q[0] in noti); out.append((prima, q) if libero else (round(max(0, T(q[0]) - anticipo), 3), q[1:]))
    return out


PIANI = {"dettaglio", "primissimo", "primo", "mezza", "figura", "totale", "lungo", "lunghissimo"}; MOSSE = {"ferma", "avanti", "indietro", "orbita", "gru", "schianto", "vertigine", "frusta", "sale", "mano", "scende"}


def scena(n, b, da, a):
    c = C[n]; casa = c["casa"]; T = Tempi(b, da); piani, facce, gesti, _k, _s = R[n]; X = EXTRA.get(n, {}); P = []
    for t, q in leggi(piani, T, 0, .12, PIANI):
        p = dict(da=t, piano=q[0], chi=n, lato=float(q[1]))
        for z in q[2:]: p.update({z.split("=")[0]: valore(z.split("=")[1])} if "=" in z else dict(mossa=z))
        if p.get("mossa") == "avanti": p.setdefault("quanto", .10)
        if n == "sofia" and "quota" not in p: p["quota"] = "occhi"
        P.append(p)
    P[0].setdefault("sy", .085 if P[0]["piano"] != "totale" else .05)      # il nome sta in alto: la testa scende sotto
    if P[0]["piano"] == "figura": P[0]["stringi"] = round(P[0].get("stringi", 1) * 1.07, 3)
    F = [[t if i else -9, q[0]] for i, (t, q) in enumerate(leggi(facce, T, -9, .06, None if False else set(FACCE)))]; G = []
    for t, q in leggi(gesti, T, -9, .15, set(GESTI)): G.append([t, q[0]] + ([{z.split("=")[0]: valore(z.split("=")[1]) for z in q[1:]}] if q[1:] else []))
    tiene = []      # la cosa giusta in mano, solo mentre serve
    for i, g in enumerate(G):
        mio = [list(x) for x in X.get("tiene") or c.get("tiene") or []]; cosa = mio if mio and (g[1] == c["gesto"] or g[1] in ("microfono", "brinda", "porge", "appoggia", "regge", "scatta", "assapora")) else CON_COSA.get(g[1])
        if g[1] == "scrive" and c["epoca"] != "oggi": cosa = [["D", "piuma"]]
        for x in cosa or []: tiene.append(x + [max(-9, g[0] - (0 if i == 0 else .02)), G[i + 1][0] + .02 if i + 1 < len(G) else 99])
    unite = []
    for x in tiene:
        if unite and unite[-1][:2] == x[:2] and abs(unite[-1][3] - x[2]) < .1: unite[-1][3] = x[3]
        else: unite.append(x)
    o = dict(luogo=casa["luogo"], luce=casa["luce"], set=casa.get("set", {}), vita=X.get("vita", True), pelle=2, calmo=True, chi={n: dict(dove=X.get("dove", casa["dove"]))}, inquadra=P, facce={n: F}, azioni={n: G}, guarda={n: [[T(x[0]) if x[0] else -9, x[1]] for x in X.get("guarda", [["", "noi"]])]})
    if unite: o["tiene"] = {n: unite}
    if "luce" in X: o["luce"] = [[T(x[0]) if x[0] else -9, x[1]] for x in X["luce"]]
    if "va" in X: o["va"] = {n: [[T(x[0]), T(x[1]), x[2]] for x in X["va"]]}
    k = NOMI.index(n) + 1; nome = c["nome"].upper(); h = 27
    while larghezza(f"{k} {nome}", h) > 300: h -= 1
    ht = 15
    while larghezza(c["titolo"].upper(), ht) > 316: ht -= 1
    dura = round(a - da, 4); stacchi = [p["da"] for p in P[1:] if p["da"] >= 1.5]; via = round(min(dura - .8, 2.9, *(stacchi or [2.9])), 3);      # il nome grande se ne va col primo stacco
    testi = [dict(testo=f"*{k}* {nome}", da=.12, a=via, y=97, h=h, entra="neon", passo=.07, velo=.42), dict(testo=c["titolo"].upper(), da=.4, a=via, y=97 + h + 9, h=ht, entra="fisso", glow=6, velo=.42), dict(testo=f"*{k}* {nome}", da=round(via + .3, 3), a=dura, y=97, h=13, x=14 + larghezza(f"{k} {nome}", 13) // 2, entra="fisso", glow=5)]
    return dict(titolo=c["nome"], succede=c["carattere"], testi=testi, opz=o)


def insieme(film, titolo, finale=False):
    """Sul palco, tutti in fila: si apre e si chiude cosi'."""
    chi, gesti, facce = {}, {}, {}
    for i, n in enumerate(FILA[film]): d = i < 3; x = -.72 + .72 * i if d else -1.02 + .68 * (i - 3); g = "inchino" if finale else C[n]["gesto"]; g = GRUPPO.get(g, g); chi[n] = dict(dove=[round(x, 2), 1.55 if d else .25, round(-x * 9)]); gesti[n] = [[-9, "saluta" if finale else "fermo"], [round((1.3 if finale else .2) + (.05 if finale else .09) * i, 2), g]]; facce[n] = [[-9, C[n]["faccia"]], [.8 if finale else 1.2, "contenta"]]
    tiene = {n: [x + [round(gesti[n][1][0] - .05, 2), 99] for x in C[n].get("tiene") or CON_COSA[gesti[n][1][1]]] for n in chi if gesti[n][1][1] in CON_COSA}
    t = [dict(testo="CHI SCEGLI?", da=.4, a=2.9, y=100, h=34, entra="neon", passo=.08, velo=.5), dict(testo="DIMMI IL *NUMERO*", da=.8, a=2.9, y=146, h=22, entra="fisso", glow=7, velo=.5)] if finale else [dict(testo="LA *COMPAGNIA*", da=.15, a=2.4, y=100, h=32, entra="neon", passo=.06, velo=.5), dict(testo=titolo, da=.6, a=2.4, y=144, h=18, entra="fisso", glow=7, velo=.5)]
    return dict(titolo="Saluto" if finale else "Tutti in scena", succede="Tutti in fila sul palco", testi=t, opz=dict(luogo="teatro", luce="piena", set=dict(sipario=1, apre=[1.7, 2.8], a=0, pubblico=True) if finale else dict(sipario=0, apre=[.05, .9], pubblico=True), pelle=2, calmo=True, chi=chi, azioni=gesti, facce=facce, guarda={n: [[-9, "noi"]] for n in chi}, inquadra=[dict(da=0, pos=[0, 2.55, 6.3], guarda=[0, 1.22, .6], fov=38, mossa="indietro" if finale else "avanti", quanto=.10)]) | (dict(tiene=tiene) if tiene else {}))


def fai(film, n0, n1, titolo):
    gente = NOMI[n0 - 1:n1]; v = os.path.join(QUI, film + "_voce.json"); V = json.load(open(v, encoding="utf8")) if os.path.exists(v) else None; B = {}; t = 2.5; batt = []; tagli = []
    for i, n in enumerate(gente):      # ogni scena comincia su un battito (mezzo secondo); la voce parte mezzo secondo dopo
        k = f"{n0 + i:02d}"; o = C[n]["voce"]; testo = segna(o["testo"], R[n][3]); prima = pul(testo.split()[0]); L = V["battute"].get(k) if V else None; attacco = .85 if n in ("arlecchino",) else .55; dura = L["parole"][-1]["a"] - L["parole"][0]["da"] if L else len(testo.split()) / 2.3
        tagli.append(t); batt.append(dict(n=k, chi=n, testo=testo, regia=o["regia"], prova=f"compagnia/{'en' if o.get('lingua') == 'en' else 'it'}_{n}_{PROVE[n]}", batte=[prima, round(t + attacco, 3)], pausa=.36)); t = math.ceil((t + attacco + dura + .42) * 2) / 2
    tagli.append(t); durata = t + 3.0; eff = [[.1, "applauso", -8, {"pan": 0}], [round(t + .3, 2), "applauso", -4, {"pan": 0}]]; S = []
    if V and all(abs(V["battute"][b["n"]]["parole"][0]["da"] - b["batte"][1]) < .06 for b in batt):      # la voce e' gia' al suo posto: si puo' fare la regia
        S.append(insieme(film, titolo) | dict(da=0, a=2.5)); T_ = {}
        for i, n in enumerate(gente):
            b = V["battute"][f"{n0 + i:02d}"]; S.append(scena(n, b, tagli[i], tagli[i + 1]) | dict(da=tagli[i], a=tagli[i + 1])); T = Tempi(b, 0)
            for x in pezzi(R[n][4]): q = x.split(); eff.append([round(tagli[i] + .1 if q[0] == "0" else T(q[0]), 3), q[1], float(q[2]) if len(q) > 2 else -6, {"pan": 0}])
        S.append(insieme(film, titolo, True) | dict(da=t, a=durata)); S = [dict(n=i + 1, nome="scena") | s for i, s in enumerate(S)]
    M = MUSICA[film]; quando = lambda n: tagli[gente.index(n)] if n else 0.; mus = [dict(umore=u, da=quando(n), a=quando(M[i + 1][0]) if i + 1 < len(M) else durata, volume=0) for i, (n, u) in enumerate(M)]
    com = dict(titolo=f"La compagnia: {titolo.lower()}", stato="PROVA", idea="Una passerella per scegliere: ogni personaggio nella sua casa, col suo gesto e la sua voce. Il numero in alto e' quello della scheda (COMPAGNIA.pdf).", fatto="I personaggi veri dicono battute inventate: i fatti storici stanno nelle schede.", lingua="it", durata=durata, loop=False)
    json.dump(com | dict(battute=batt), open(os.path.join(QUI, film + "_copione.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    if S: json.dump(com | dict(scene_js="regista", fps=30, bpm=120, stacco=.15, testi="manifesto", suono=dict(musica=mus, effetti=sorted(eff, key=lambda x: x[0]))) | dict(scene=S), open(os.path.join(QUI, film + ".json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(film, f"{durata:g} s", "regia pronta" if S else "copione pronto: ora python voce_studio.py prepara " + film)


PROVE = {k: int(v) for k, v in (x.rsplit("_", 1) for x in "carmela_2 ciro_1 ambrogio_1 marisa_1 nando_8 bruna_2 gino_2 assunta_1 osvaldo_3 rocco_2 teresa_2 donpino_1 agata_2 pina_8 tonio_2 efisio_2 elsa_2 bepi_2 nives_2 fulvio_2 loredana_2 dino_1 ilaria_5 italo_1 tito_2 ugo_2 renata_2 gualtiero_5 kevin_2 giada_1 sofia_6 leo_4 samira_2 amadou_1 li_2 rosa_2 ottavio_1 gaetano_1 ettore_3 toni_2 wanda_1 priamo_1 virgilio_4 brandon_7 kelly_2 nerone_4 cleopatra_1 spartaco_2 livia_2 polo_2 lucrezia_2 machiavelli_4 michelangelo_4 raffaello_2 caravaggio_1 caterina_2 casanova_1 vivaldi_3 volta_1 marconi_1 puccini_1 artusi_2 margherita_1 esposito_2 pulcinella_5 arlecchino_5 colombina_1 pantalone_1 balanzone_1 brighella_2 befana_2 babbo_2".split())}
if __name__ == "__main__":
    from manifesto.npc import nomi
    N = nomi(); FACCE = N["facce"] + N["facce2"]; GESTI = N["anime"] + N["atti"]; COSE = json.dumps(N)
    for n, r in R.items():      # un nome sbagliato si vede subito, non dopo il render
        for x in pezzi(r[1]):
            if x.split()[-1] not in FACCE: raise SystemExit(f"{n}: faccia sconosciuta {x}")
        for x in pezzi(r[2]):
            if not any(q in GESTI for q in x.split()[:2]): raise SystemExit(f"{n}: gesto sconosciuto {x}")
    from manifesto import effetti as F
    for n, r in R.items():
        for x in pezzi(r[4]):
            if x.split()[1] not in F.EFFETTI: raise SystemExit(f"{n}: suono sconosciuto {x}")
    for p in PARTI:
        if len(sys.argv) < 2 or p[0] in sys.argv[1:]: fai(*p)
