# I luoghi di Manifesto

Fatto da `python3 -m manifesto.nomi`: non si scrive a mano. Per vederne uno: `python3 -m manifesto.luoghi <nome> --vita`.
La descrizione dice anche che cosa si puo' scrivere in `"set"`. I segni sono i posti delle persone (`"dove"`).

**`accampamento`** · L'accampamento di notte: il falo' al centro, le tende, gli stendardi. o.epoca: 'roma' (scudi e stendardi) o 'mille' (tricolori, barili e casse).  
luci: fuoco, mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo  
segni: fuocoS, fuocoD, fuocoC, tenda, tendaD, centro, sinistra, destra, lontano

**`aereo`** · La cabina dell'aereo: tre file di passeggeri, cappelliere, oblo' con le nuvole che passano. "set": { "applauso": [t0, t1], "turbolenza": [[t0, t1]] }: l'applauso all'atterraggio e' una specialita' di famiglia.  
luci: giorno, sera, notte  
segni: centro, sinistra, destra, corridoioS, corridoioD, centroS, centroD, finestrinoS, finestrinoD, corsia, corsia2

**`ambulatorio`** · Lo studio del dottore: la scrivania in mezzo, il lettino, la tabella della vista, lo scheletro che ascolta tutto.  
luci: giorno, sera  
segni: centro, sinistra, destra, dottore, paziente, lettino, bilancia, vista, porta

**`arena`** · L'arena romana vista dalla sabbia: gradinate piene di toghe, il palco dell'imperatore, le grate dei leoni. set: tifo: 0..1 | vuota: true (le prove dei gladiatori, nessuno sugli spalti)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, palco, gridS, gridD

**`ascensore`** · L'ascensore: la cabina si vede dal pianerottolo. "set": { "porte": [[0, 0], [1.2, 1]] } = chiuse a 0 s, aperte a 1,2 s; "piani": [[0, 0], [6, 4]] = le spie dei piani sopra la porta.  
luci: sera, guasto  
segni: centro, sinistra, destra, dietroS, dietroD, dietro, pianerottolo, attesaS, attesaD, portaS, portaD

**`attesa`** · La sala d'attesa del dottore: "chi e' l'ultimo?". I protagonisti siedono sul fondo, di fronte a noi; ai lati c'e' tutto il quartiere, che sente e commenta.  
luci: giorno, sera  
segni: centro, sinistra, destra, sedia1, sedia2, sedia3, sedia4, porta, ingresso

**`auto`** · Dentro l'auto, visti dal parabrezza: due sedili davanti, il volante, la strada che scappa dal lunotto. o.guida: 'D' o 'S' = chi guida (dal punto di vista del pubblico).  
luci: giorno, tramonto, notte  
segni: guida, passeggero

**`autostrada`** · L'autostrada ad agosto: la coda che non si muove, le valigie sul tetto, la gente scesa dalle macchine. set: scorre: true (il traffico va)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, auto, sportello, sdraio, passaggioS, passaggioD

**`azienda`** · [PROPOSTA] L'azienda italiana: la scrivania di Alex in mezzo, due colleghi dietro, orologio, ritratto del titolare, porta del capo, finestra sul parcheggio, sirena per chi esce in orario. Luce in piu': allarme, neon, straordinari, polvere  
luci: giorno, neon, presto, straordinari, polvere, sospetto, bitono, allarme  
segni: centro, sinistra, destra, scrivania, inPiedi, collegaS, collegaD, accantoD, accantoS, davantiS, davantiD, portaCapo, finestra, uscita, corridoio

**`bagno`** · Il bagno di casa: vasca con la papera, lavabo, water e soprattutto il bidet. "set": {"acqua": true} riempie la vasca di schiuma.  
luci: giorno, sera, notte  
segni: centro, sinistra, destra, bidet, bidetS, bidetD, water, sulBidet, vasca, specchio, porta

**`balconi`** · Due balconi vicini, al terzo piano: i vicini di casa si parlano (o litigano) da un balcone all'altro, con la strada sotto. set: panaro: [scende, risale] (secondi: il cestino con la corda)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, balconeS, balconeD, balconeS2, balconeD2, balconeAlto, strada

**`bar`** · Il bar visto da dentro: bancone, bottiglie, macchina del caffe', due tavolini. Il barista guarda il pubblico, i clienti stanno davanti al bancone.  
luci: sera, mattina, notte  
segni: cliente, banco1, banco2, banco3, barista, barista2, porta, centro, tavoloA, tavoloB, tavolo2A, tavolo2B

**`barbiere`** · Dal barbiere: due poltrone girate verso il pubblico, gli specchi alle spalle, chi aspetta commentando. Il cliente sta fermo e non puo' scappare: perfetto per i monologhi.  
luci: giorno, sera, notte  
segni: centro, sinistra, destra, poltrona, poltrona2, barbiere, barbiere2, dietro, attesa1, attesa2, attesa3, ingresso

**`battaglia`** · Il campo di battaglia (con piu' fifa che eroismo). set: epoca: "medioevo" (assedio al castello) | "romana" (l'accampamento della legione) | "risorgimento" (camicie rosse e cannoni) | spari: [secondi] (il cannone o la catapulta)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, fuoco, tenda, macchina, passaggioS, passaggioD

**`borgo`** · Il borgo medievale: porta ad arco nelle mura coi merli, la torre, il pozzo, il carretto, le torce accese di notte.  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, torce  
segni: centro, sinistra, destra, pozzo, pozzoD, arco, carretto, lontano

**`bosco`** · Il bosco: tronchi, foglie, funghi, il cinghiale. set: stagione: autunno | primavera | estate | inverno | nebbia: true | casetta: true (la casetta delle fiabe con la luce accesa)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, tronco, ceppo, sentiero, albero

**`bottega`** · La bottega del Rinascimento: il ritratto sul cavalletto, la macchina per volare appesa, libri, sfera armillare, candele, una finestra sulle colline.  
luci: giorno, candele  
segni: cavalletto, modella, banco, finestra, centro, sinistra, destra, porta

**`camera`** · set: sobria: true (senza crocifisso) | luce in piu': febbre [PROPOSTA] (la mattina con le tende chiuse, per la telefonata col capo di cubetti)  
luci: notte, giorno, febbre, sera  
segni: centro, sinistra, destra, letto1, letto2, bordoS, piedi, finestra, specchio, porta

**`cameretta`** · La cameretta: letto a castello, trenino che gira, aeroplanino appeso, giochi per terra dove si inciampa sempre.  
luci: giorno, sera, notte  
segni: centro, sinistra, destra, scrivania, lettoSotto, porta, tappeto

**`campagna`** · La campagna: filari sulle colline, casale, ulivi, cipressi, papaveri, il muretto dove sedersi. Tutte le ore e la notte con la luna.  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, notte  
segni: centro, sinistra, destra, murettoS, murettoD, ulivo, lontano

**`cantiere`** · Il cantiere con gli umarells: buca, escavatore, gru, transenne, e davanti i pensionati con le mani dietro la schiena che dirigono i lavori. set: fermo: true (nessuno lavora)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, transenna1, transenna2, transenna3, buca, passaggioS, passaggioD

**`cantina`** · La cantina: volta di mattoni, botti, bottiglie impolverate, salami e un solo tavolo con la candela. Il posto dei segreti di famiglia.  
luci: candela, giorno, lampadina  
segni: centro, sinistra, destra, botti, dietro, scala

**`carovana`** · Il deserto della Via della seta: dune, cammelli carichi, tende, tappeti, il fuoco la sera. set: epoca: "polo" (Marco Polo) | "oggi" (la gita organizzata)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, tappetoS, tappetoD, tappetoD2, fuoco, tenda

**`castello`** · La sala del trono: pietra, tappeto rosso, stendardi, vetrate alte, armature e guardie. "set": { "vuoto": true } toglie il trono.  
luci: giorno, sera, notte  
segni: centro, sinistra, destra, trono, supplice, latoS, latoD, portone

**`chiesa`** · La chiesa di paese: volta a botte, vetrate, banchi, candele accese, l'organo in fondo. Si parla sottovoce: perfetta per i segreti, le confessioni e le signore della prima fila.  
luci: giorno, sera, notte  
segni: centro, sinistra, destra, altare, leggio, navataS, navataD, corridoio, banco1, banco2, primaS, primaD, confessionale, portone

**`cinema`** · Il set del film: fondale dipinto di Roma, fontana di cartapesta, binario col carrello, cinepresa, regista, ciak. "set": { "fondale": "roma" | "mare" | "monti" }. Per i dietro le quinte e le rubriche.  
luci: riprese, pausa, buio  
segni: centro, sinistra, destra, regista, cinepresa, fontana, retro

**`colosseo`** · Davanti al Colosseo, oggi: sampietrini, pini, colonne rotte, il finto centurione che vuole i soldi per la foto, i turisti, la carrozzella. set: senzaCenturione: true  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, centurione, fontanella, colonna, fondo, passaggioS, passaggioD

**`copertina`** · Lo studio fotografico delle copertine (manifesto/copertina.py): niente mondo, solo chi posa e le sue luci. Lo sfondo e la scritta li mette la copertina.  
luci: sinistra, destra, basso  
segni: centro, sinistra, destra, dietroS, dietroD, quadroD

**`cortile`** · Il cortile del condominio (casa di ringhiera): balconate su tre lati, panni stesi, la portinaia, i vicini che si gridano dai piani. set: niente  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, balconeS1, balconeD1, balconeS2, balconeD2, portone, pozzo, sgabello

**`cucina`** · La cucina della Nonna: fornello con la pentola, frigo bombato, lavello, finestra, tavolo coi quadri rossi. Il posto giusto per gli sketch di famiglia.  
luci: giorno, sera, notte  
segni: tavoloS, tavoloD, fornello, fornelloVoltata, lavello, frigo, dietro, sinistra, destra, porta

**`discoteca`** · La discoteca: pista che si accende, palla di specchi, deejay sul palco, divanetti, luci che corrono. "set": {"luci": "ferme"} per il dopo, quando si spengono i colori.  
luci: pista, sera, giorno  
segni: centro, sinistra, destra, pistaS, pistaD, pista, dj, palco, bar, divano, ingresso

**`distributore`** · Il distributore sulla strada del mare, estate 1962: spider, Vespe senza marca, jukebox sotto la tettoia. set: epoca: "anni60" | "oggi"  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, pompa, auto, jukebox, sdraio, passaggioS, passaggioD

**`domus`** · La domus romana: l'atrio con la vasca al centro (l'acqua sta in basso nell'inquadratura), pareti rosse, colonne, mosaico, triclini, il giardino in fondo.  
luci: giorno, tramonto, sera, notte  
segni: centro, sinistra, destra, triclinioS, triclinioD, giardino, vascaS, vascaD, larario

**`duomo`** · La piazza del Duomo. set: di: "firenze" (facciata a marmi, cupola rossa, campanile di Giotto) | "milano" (le guglie, il tram, i piccioni)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, panchina, panchina2, gradini, passaggioS, passaggioD

**`fabbrica`** · La fabbrica: "set": { "di": "auto" | "pacchi" | "pasta" }. Il nastro porta avanti il prodotto, i bracci lavorano, le finestre a griglia fanno luce. Per "come e' fatto" e Made in Italy.  
luci: giorno, sera, notte  
segni: centro, sinistra, destra, linea, lineaD, passerella, ingresso

**`fattoria`** · L'aia della fattoria: cascina, fienile, trattore, recinto dei maiali, galline ovunque. set: niente  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, pozzo, trattore, balle, porta, lontano

**`fermata`** · La fermata dell'autobus in citta': la pensilina, il traffico, i palazzi, la gente che aspetta. set: bus: [[si ferma, riparte], ...] (senza, l'autobus non arriva mai) | pioggia: true  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, panca1, panca2, panca3, bordo, passaggioS, passaggioD

**`foro`** · Il Foro di Roma antica: due file di colonne, il tempio in fondo, la statua, i bracieri, gli stendardi. Per le storie di senatori, centurioni e mercanti.  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, notte  
segni: centro, sinistra, destra, statua, braciere, rostro, lontano, passaggioS, passaggioD

**`giardino`** · Il giardino all'italiana davanti alla villa: siepi, fontana, statue, limoni, pavone. set: epoca: "oggi" | "settecento" | "rinascimento" (cambiano le comparse)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, panchina, panchina2, fontana, viale, passaggioS, passaggioD

**`isola`** · L'isola deserta delle vignette: una palma, un po' di sabbia, il mare tutto intorno. set: nave: [secondi] = quando passa lontano una nave | zattera: false | gente: true (qualcuno c'e' gia')  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, palma, riva, baule

**`laboratorio`** · Il laboratorio delle idee: "set": { "di": "inventore" (Leonardo) | "alchimista" | "scienziato" (Volta, Galileo, Marconi) }. Banco pieno, macchine appese, carte per terra.  
luci: giorno, sera, notte  
segni: centro, sinistra, destra, bancoS, bancoD, banco, finestra, porta

**`louvre`** · Il Salon Carre' del Louvre, Parigi 1911: pareti rosse coperte di quadri, lucernario, parquet. Al centro il posto della Gioconda. [PROPOSTA]  
luci: giorno, mattina, notte  
segni: quadro, davanti, guardia, guardiaS, visitatore, visitatoreD, centro, sinistra, destra, porta, portaD

**`luna`** · Sulla Luna: crateri, la Terra nel cielo nero, il modulo, la bandiera, e naturalmente la moka. Si va vestiti da "astronauta". set: niente  
luci: spazio  
segni: centro, sinistra, destra, bandiera, tavolino, modulo

**`lunapark`** · Il luna park di sera: ruota panoramica che gira, giostrina, baracconi, palloncini, zucchero filato. set: niente  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, giostra, tiro, dolci, ruota, panchina

**`lungomare`** · Il lungomare con le palme, la balaustra, i lampioni a globo e la gente che passeggia (lo struscio). set: niente  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, panchina, panchina2, ringhiera, chiosco, passaggioS, passaggioD

**`mansarda`** · La stanza di Vincenzo, sotto i tetti di Parigi: letto di ferro, baule, calzini stesi, la finestra sui tetti. [PROPOSTA]  
luci: sera, notte, giorno  
segni: baule, baule2, dentro, sotto, tavolo, tavoloD, sulBaule, letto, finestra, centro, sinistra, destra, porta

**`mercato`** · Il mercato: bancarelle a righe, cassette di frutta, bilancia, gente che urla i prezzi (muta: la voce la mette il copione).  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo  
segni: banco, cliente, clienteS, clienteD, banco2, banco3, centro, lontano

**`montagna`** · La montagna: le Dolomiti, il rifugio rosso, i pini, la staccionata. o.neve: true = tutto bianco.  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, notte  
segni: centro, sinistra, destra, panchina, panchina2, staccionata, rifugio

**`monumento`** · La piazza davanti a un monumento famoso, coi turisti e la gente del posto. set: di: trevi | pantheon | sanpietro | sanmarco | arco | mole | pontevecchio | rialto | casteldelmonte | trinita | bocca | senza: true (niente turisti) | moneta: secondo in cui vola la moneta (trevi)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, bordo, moneta, passaggioS, passaggioD

**`natale`** · La piazza di Natale: l'albero grande, le casette del mercatino, la neve, il presepe con la grotta. set: neve: false | babbo: false  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, albero, bancoS, bancoD, presepe

**`nave`** · Il ponte di una nave in mezzo al mare. o.tipo: 'caravella' (vela con la croce, barra del timone, barili), 'veliero' (dal Settecento: ruota del timone) o 'piroscafo' (fumaiolo, panche, valigie: le storie di chi partiva).  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, notte  
segni: centro, sinistra, destra, timone, prua, murata, murataD, panca

**`negozio`** · Un negozio solo, dodici mestieri: "set": { "di": "panificio" }. Cambiano banco, scaffali, colori, insegna, chi sta dietro al banco e chi aspetta.  
luci: giorno, sera, chiuso  
segni: centro, sinistra, destra, negoziante, cliente, cliente2, fila1, fila2, ingresso

**`nero`** · Il vuoto: buio, pavimento appena visibile e un faro. Per chi racconta, per le confessioni e per i personaggi storici che si presentano.  
luci: faro, fuoco, tricolore  
segni: centro, sinistra, destra, dietro, lontano

**`neve`** · La pista da sci: la seggiovia che gira, il rifugio, gli abeti, gli sciatori della domenica. set: bufera: true  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, panchina, pupazzo, pista, rifugio

**`officina`** · L'officina: la macchina sul ponte, la parete degli attrezzi, gomme e bidoni, la radio accesa. Da qui passa ogni preventivo che raddoppia.  
luci: giorno, sera, notte  
segni: centro, sinistra, destra, meccanico, cliente, sotto, banco, moto, ingresso

**`palestra`** · La palestra: specchi, tapis roulant, pesi, sacco da boxe. Chi si allena, chi parla e chi fa solo le foto.  
luci: giorno, sera  
segni: centro, sinistra, destra, centroS, centroD, tappeto1, tappeto2, cyclette1, cyclette2, pesi, panca, sacco, ingresso

**`parco`** · Il parco di citta': viale, laghetto con le anatre, giochi, vecchietti che giocano a scacchi. set: stagione: primavera | estate | autunno | inverno (cambiano alberi, cielo e quello che cade)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, panchina, panchina2, panchina3, scacchi1, scacchi2, laghetto, viale, passaggioS, passaggioD

**`piazza`** · La piazza del paese: chiesa, fontana, case colorate, panchina, lampioni, un tavolino del bar. Giorno e notte.  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, notte  
segni: centro, sinistra, destra, tavoloS, tavoloD, panchina, panchina2, fontana, lontano, chiesa

**`pisa`** · Il prato dei Miracoli: la torre che pende e i turisti che fanno finta di reggerla. set: dritta: true (per scherzo: la torre si e' raddrizzata), epoca: 'cantiere' (il Medioevo: torre a meta', gru di legno, muratori; piani: 3 = fin dove sono arrivati), sbarra: true (una staccionata, o le transenne di oggi, davanti a tre umarell), pende: .09 (quanto), cede: [2, 5] (da 2 a 5 s scricchiola e pende di piu')  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, umarell1, umarell2, umarell3, capomastro, gregge, regge, foto, bancarella, vialetto

**`pompei`** · La strada di Pompei. set: epoca: "antica" (botteghe, banco del cibo caldo, passanti in toga) | "oggi" (le rovine coi turisti) | erutta: true (il Vesuvio si sveglia: lava, cenere, buio)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, banco, dietroBanco, marciapiedeD, massi, fondo

**`porto`** · Il porticciolo dei pescatori: la banchina, i pescherecci, le reti, le cassette, le case colorate dietro e il faro. set: tempesta: true (pioggia, onde, mare scuro)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, rete, riva, casse, passaggioS, passaggioD

**`radio`** · La radio (o il podcast): due microfoni, il mixer, il vetro della regia col tecnico che fa segno. Luogo per le rubriche parlate: pochi movimenti, tante facce.  
luci: sera, giorno  
segni: centro, sinistra, destra, conduttore, ospite, dietro, divano, porta

**`ritratti`** · [PROPOSTA] La stanza dei ritratti, di notte: una parete di quadri di famiglia e una poltroncina bassa proprio davanti a una cornice vuota. Chi ci siede, al buio, sembra un ritratto.  
luci: torcia, lampada  
segni: poltrona, centro, ladro, sinistra, destra, porta

**`sagra`** · La sagra di paese, di sera: tavolate, luminarie, il palco con l'orchestrina, la griglia che fuma, si balla. set: fuochi: [secondi] = i botti in cielo  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, tavolaS, tavolaS2, tavolaD, tavolaD2, palco, palcoS, palcoD, pista, griglia

**`sala`** · La sala da pranzo della Nonna: tavola lunga, porta in fondo, orologio, cappotti, credenza. Senza parete davanti: la camera entra da li'.  
luci: sera, candele, porta  
segni: porta, capotavola, sedutaS, sedutaS2, sedutaD, sedutaD2, sinistra, destra, credenza

**`salotto`** · Il salotto dell'Ottocento: camino, pianoforte, poltrone, lampadario, quadri, tende. Per gentiluomini, compositori e segreti di famiglia.  
luci: sera, fuoco, giorno  
segni: poltronaS, poltronaD, camino, caminoS, caminoD, piano, finestra, centro, sinistra, destra, porta

**`scala`** · La scala di servizio del Louvre: pietra, una lampadina, la porta chiusa sul cortile. [PROPOSTA]  
luci: sera  
segni: porta, portaS, quadro, idraulico, entra, fuori, centro, sinistra, destra

**`scogliera`** · La scogliera col faro. set: tempesta: true (onde, pioggia, fulmini: "colpi": [secondi]) | naufragio: true (un relitto sugli scogli)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, orlo, orloS, panchina, panchina2

**`scriptorium`** · Lo scriptorium del convento: leggii in fila, finestre ad arco con la luce che taglia, scaffali di codici, candele. Silenzio, inchiostro e qualche pettegolezzo.  
luci: giorno, sera, notte  
segni: centro, sinistra, destra, banco1, banco2, finestra, porta

**`scuola`** · L'aula: lavagna, cartina d'Italia, cattedra, dodici banchi, zaini appesi. Vista dal fondo si vede la maestra, vista dalla cattedra si vedono le facce della classe.  
luci: giorno, nuvolo, sera  
segni: centro, sinistra, destra, maestra, interrogato, cattedra, lavagna, banco1, banco2, porta, fondo

**`senato`** · Il Senato: due gradinate di marmo, il corridoio a scacchi in mezzo, una lama di luce dall'alto. I senatori ci sono gia' (o.vuoto: true li toglie).  
luci: raggio, giorno, congiura  
segni: centro, sinistra, destra, oratore, pedana, ingresso, posto, postoD

**`soggiorno`** · Il soggiorno di oggi: divano, poltrona, abat-jour, finestra. Il pubblico sta al posto del televisore. Luce "tv": la stanza e' illuminata dallo schermo che cambia.  
luci: giorno, sera, tv  
segni: divanoS, divanoC, divanoD, poltrona, centro, sinistra, destra, porta, finestra

**`sottomare`** · In fondo al mare: coralli, alghe, il relitto, lo scrigno, pesci in branco, il polpo, i raggi di sole dall'alto. Si va vestiti da "sub" (ma si parla lo stesso). set: niente  
luci: acqua, abisso  
segni: centro, sinistra, destra, scrigno, relitto

**`spiaggia`** · La spiaggia, solo di giorno: sabbia, mare, cabine a righe, ombrelloni. Il pubblico sta dalla parte della sabbia e guarda il mare; con o.verso "terra" guarda le cabine.  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo  
segni: centro, sinistra, destra, riva, sdraio, lontano

**`sportelli`** · Gli sportelli: "set": { "di": "poste" | "comune" | "banca", "liberi": [1, 0, 0], "lavori": 3, "affresco": true } (lavori = quello sportello e' chiuso: serranda giu', scala, coni e un buco nel soffitto; affresco = il buco l'ha riparato Michelangelo). Vetro, lucina rossa, il serpentone, il distributore dei numeretti e le sedie. Il teatro della pazienza italiana.  
luci: neon, giorno, chiuso  
segni: centro, sinistra, destra, sportello1, sportello2, sportello3, impiegato1, impiegato2, impiegato3, lavori, scala, fila1, fila2, numeretti, sedia1, sedia2, ingresso

**`stadio`** · Lo stadio visto dal campo: la curva piena, la porta, le linee, i fari la sera. set: gol: [secondi] = la curva esplode | colori: ['rosso', 'bianco'] | campetto: true (niente curva: l'oratorio col muretto e la chiesa)  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, dischetto, portaS, bordoS, bordoD

**`stazione`** · La stazione: tettoia di ferro, orologio, tabellone, panchine, il treno fermo al binario. "set": { "porte": [[t, 0..1]], "parte": t } apre le porte del treno e lo fa partire.  
luci: giorno, sera, notte, nebbia  
segni: centro, sinistra, destra, treno, trenoS, panchina1, tabellone, ingresso

**`strada`** · La strada di citta': strisce, semaforo, auto e scooter che passano (o.traffico: false li ferma), palazzi, edicola. Il giro del traffico dura 6 secondi.  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, notte  
segni: centro, sinistra, destra, strisce, dilaDaStrada, passaggioS, passaggioD

**`studio`** · Lo studio televisivo, per le rubriche: "set": { "di": "tg" | "salotto" | "quiz" | "meteo" | "cucina" }. Davanti restano telecamere, riflettori e troupe: si puo' stare "in onda" (dal davanti) o dietro le quinte (retro).  
luci: onda, buio  
segni: centro, sinistra, destra, conduttore, ospite, solo, inviato, retro

**`supermercato`** · Il supermercato: due muri di scaffali, la piramide di barattoli che aspetta solo di cadere, i frigo sul fondo, la cassa a destra. La fila si fa da sola.  
luci: giorno, sera  
segni: centro, sinistra, destra, corsiaS, corsiaD, carrello, piramide, cassa, cliente, fila2, frutta, ingresso

**`taverna`** · La taverna medievale: pietra, travi annerite, il calderone sul fuoco, tavolacci e candele. Buona anche per il Rinascimento e i pirati.  
luci: fuoco, giorno, notte  
segni: centro, sinistra, destra, tavoloS, tavoloD, dietro, camino, porta

**`teatro`** · Il palcoscenico: sipario rosso, luci di ribalta, occhio di bue. o.sipario 0..1 = quanto e' aperto, o.apre: [da, a] = si apre in quei secondi (o.a = fin dove, 0 per chiuderlo), o.pubblico: true = le teste del pubblico in basso.  
luci: occhio, ribalta, piena  
segni: centro, proscenio, sinistra, destra, lontanoS, lontanoD, quintaS, quintaD, dietro

**`tempo`** · Il vortice del tempo: un tunnel di quadranti d'orologio che girano all'indietro, con le epoche che ci vengono incontro. Serve per passare da oggi a una storia di ieri.  
luci: viaggio  
segni: centro

**`terme`** · Le terme romane: volta dipinta, statue nelle nicchie, la vasca calda che fuma in mezzo. I segni "vascaS" e "vascaD" sono seduti nell'acqua: qui si decidevano gli affari.  
luci: giorno, tramonto, sera  
segni: centro, sinistra, destra, vascaS, vascaD, bordoS, bordoD, ingresso

**`terrazza`** · La terrazza sui tetti, con la tavola apparecchiata e le lucine. set: vista: roma | napoli | firenze | milano | mare (che cosa si vede dietro) | tavola: false  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, tavolaS, tavolaD, tavola3, tavola4, parapettoS, parapettoD, griglia

**`tetti`** · Sui tetti, di notte: tegole, comignoli, antenne, gatti e la luna grande. set: befana: true (passa volando sulla scopa) | neve: true  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, sedutoS, sedutoD, comignolo

**`trattoria`** · La trattoria: tovaglie a quadri, travi, salami appesi, il passavivande della cucina, la parete delle foto. Il tavolo dei protagonisti sta al centro, gli altri sono gia' occupati.  
luci: sera, giorno, notte  
segni: centro, sinistra, destra, tavoloS, tavoloD, dietro, banco, oste, cucina, ingresso

**`treno`** · Lo scompartimento del treno: due divani uno di fronte all'altro, il finestrino con la campagna che corre. Il pubblico sta nel corridoio.  
luci: giorno, tramonto, notte  
segni: finestraS, finestraD, corridoioS, corridoioD, porta

**`tribunale`** · L'aula del tribunale, Firenze 1914: banco alto, recinto dell'imputato, la prova del reato sul cavalletto, il pubblico. [PROPOSTA]  
luci: giorno  
segni: giudice, imputato, prova, guardia, centro, sinistra, destra

**`ufficio`** · L'ufficio pubblico: tre sportelli, un impiegato, la fila, l'orologio che non va avanti. Per gli sketch sulla burocrazia.  
luci: giorno, chiuso  
segni: sportello, impiegato, impiegatoS, fila1, fila2, fila3, sedia1, sedia2, sedia3, sinistra, destra, porta

**`ufficioCapo`** · [PROPOSTA] L'ufficio del titolare: scrivania enorme, trono rosso, ritratto di se stesso gigante, coppe, cassaforte, mappamondo. Chi entra resta in piedi.  
luci: giorno, sera  
segni: centro, sinistra, destra, capo, capoInPiedi, interprete, ospite, ospiteS, ospiteD, porta

**`vagone`** · Il vagone visto da dentro: "set": { "di": "metro" | "regionale", "fuori": "galleria" | "campagna" | "citta", "fermate": [[t0, t1]] }. Alle fermate il treno frena, arriva la stazione e si aprono le porte (metro).  
luci: neon, giorno, sera, notte  
segni: centro, sinistra, destra, posto1, posto2, posto3, posto4, portaS, portaD

**`venezia`** · Venezia: la riva in primo piano, il canale che va in fondo fra le case, il ponte, la gondola legata ai pali. Di notte l'acqua riflette tutto.  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, notte, carnevale  
segni: centro, sinistra, destra, riva, ponte, lontanoS, lontanoD, gondola

**`via`** · La via di un borgo o di una citta', diversa per ogni regione: {"luogo": "via", "set": {"regione": "napoli"}}. Case vere della regione sui due lati, in fondo quello che c'e' davvero li' (mare, vulcano, torri, monti).  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, muroS, muroD, sedia, fondo, meta

**`via50`** · Una strada degli anni Cinquanta: il bar con la tazzina al neon, l'utilitaria tonda, lo scooter, i lampioni, i panni. Di notte i neon verdi e rossi.  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, notte  
segni: centro, sinistra, destra, auto, scooter, tavoloS, tavoloD, bar, lontanoS, lontanoD

**`vicolo`** · Il vicolo di Napoli, di notte o di giorno: case ai lati, panni stesi, lanterne, Vesuvio in fondo. Si cammina lungo x; il pubblico guarda dal lato aperto.  
luci: notte, mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo  
segni: centro, sinistra, destra, fondo, vicino, muroA, muroB, porta

**`vigna`** · La vigna in collina, il giorno della vendemmia: filari, ceste, il carretto, il tino dove si pesta l'uva. set: niente  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte  
segni: centro, sinistra, destra, tino, filare, fondo

**`yacht`** · [PROPOSTA] Lo yacht del titolare: sul ponte c'e' una parete di legno con ritratto e grafico, che da vicino sembra un ufficio; da lontano si vedono prua, mare, ombrellone, tricolore e paese colorato. Luce in piu': ufficio  
luci: mattina, mezzogiorno, pomeriggio, alba, tramonto, nuvolo, temporale, notte, ufficio  
segni: centro, sinistra, destra, dipendente, capo, dialogoA, dialogoC, prua, canottino

