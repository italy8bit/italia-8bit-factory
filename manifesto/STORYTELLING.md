# Lo storytelling di Manifesto

Chiesto da Giulio il 30/12: "Voglio che studi il DOPAMINE ADDICTION LOOP e lo rendi lo scheletro del nostro storytelling." Film leggeri, sketch da
seguire dall'inizio alla fine, attori sempre diversi, loop finale solo quando non rovina il film. **Queste regole sono una [PROPOSTA]** finché Giulio
non le approva. Valgono per Manifesto; per la V3 resta la Bibbia (6.2 e loop obbligatorio nei verticali).

Il foglio da guardare è `png/34_storytelling.png`. Il controllo è `python3 -m manifesto.storia <film>`.

## 1. L'idea in una riga
**Chi guarda deve sempre aspettare qualcosa.** Un film è una catena di domande piccole: se ne apre una, la si tende, la si paga, e nel pagarla se ne apre un'altra.

| Mossa | Che cosa fa | Bibbia 6.2 | Esempio ("The Bill of Rome" 2) |
|---|---|---|---|
| **APRE** | fa nascere una domanda | Hook | "Caesar wasn't killed for power." Allora perché? |
| **TIRA** | la risposta si avvicina ma non arriva | Anticipation | "Only one thing... still scares him." |
| **PAGA** | la risposta, diversa da quella attesa | Payoff | "Caesar... who pays the bill?" |
| **RILANCIA** | la paga apre la domanda dopo | Open loop | "I forgot my wallet." E adesso? |

La domanda la fa chi guarda, nella sua testa. Nessuno deve pronunciarla. Una domanda aperta si chiama **filo**.

## 2. Lo scheletro
| Parte | Quando | Che cosa succede |
|---|---|---|
| **Presa** | 0-5% (entro 1,5 s) | la prima battuta contiene già la cosa strana. Niente saluti, niente presentazioni |
| **Gioco** | fino al 20% | si capisce la regola dello scherzo: "se questo è vero, allora..." |
| **Giri** (2 o 3) | 20-70% | ogni giro apre, tira, paga. Ognuno più grande del precedente e **di un altro tipo** |
| **Svolta** | circa 70-80% | cambia chi comanda, o si scopre che la regola valeva anche per chi la imponeva |
| **Botto** | 80-93% | la paga migliore. Se si può, chiude la prima domanda |
| **Coda** | ultimi 1-4 s | un gesto, uno sguardo, il tempo di ridere |

| | 30 s | 60 s | 90 s |
|---|---|---|---|
| Giri | 2 | 3 | 4-5 |
| Paghe | 3-5 | 5-8 | 7-10 |
| Parole (dialogo) | 35-50 | 65-100 | 120-150 |
| Persone che parlano | 2, con un terzo a sorpresa | 2-4 | 3-6 |

**Il gioco si scrive in una frase**, nel copione alla voce `gioco`. Esempio: "Se un taglio di capelli è un matrimonio, andare da un altro barbiere è un
tradimento." Se la frase non viene, lo sketch non c'è ancora. Poi ogni giro risponde a: "se è vero questo, che cos'altro è vero?"

**I tipi di paga**: *risata*, *svolta* (cambia la situazione), *verità* (un fatto vero che sorprende), *gesto* (si vede e non si dice), *tenero*. Mai tre
uguali di fila: alla terza chi guarda la vede arrivare.

## 3. Che cosa dice la ricerca, e che cosa ne facciamo
Onestà prima di tutto: "dopamine addiction loop" è un'espressione da social, **non un termine scientifico**. Nessuno ha misurato la dopamina di chi guarda i
nostri video. La usiamo come immagine per costruire bene; quello che c'è di solido è questo.

| Che cosa si sa | Quanto è solido | La nostra regola |
|---|---|---|
| La dopamina è legata al **volere**, più che al piacere ([Berridge e Robinson](https://pmc.ncbi.nlm.nih.gov/articles/PMC5171207)) | buono | l'attesa si cura quanto la battuta |
| I neuroni della dopamina rispondono alla **differenza** tra quello che ci si aspetta e quello che arriva; con esito incerto l'attività sale durante l'attesa ([Fiorillo e altri, 2003](https://pubmed.ncbi.nlm.nih.gov/12649484/)) | buono sulla differenza, discusso sull'attesa; misurato su scimmie | la paga non è mai quella prevista |
| La curiosità è più forte quando **si sa già qualcosa ma non tutto**, e le risposte che sorprendono si ricordano meglio ([Kang e altri, 2009](https://pubmed.ncbi.nlm.nih.gov/19619181/)) | medio, pochi partecipanti | prima un indizio, poi la domanda: mai un mistero vuoto |
| Di un'esperienza restano soprattutto **il momento più forte e la fine** ([Alaybek e altri, 2022](https://ideas.repec.org/a/eee/jobhdp/v170y2022ics0749597822000334.html)) | forte, 174 risultati; ma la media di tutto il film prevede altrettanto bene | il tempo migliore si spende su botto e ultima battuta |
| Le cose lasciate a metà si ricordano meglio (effetto Zeigarnik) | **non regge**: [analisi del 2025](https://ideas.repec.org/a/pal/palcom/v12y2025i1d10.1057_s41599-025-05000-w.html) | non lasciamo finali a metà "perché si ricordano": un filo aperto solo se fa ridere |

Che cosa guardano le piattaforme, detto da loro: YouTube considera quanti scelgono di guardare invece di scorrere, quanto guardano, i mi piace e i sondaggi
([YouTube](https://support.google.com/youtube/answer/11914225?hl=en&co=YOUTUBE._YTVideoType%3Dshorts)). TikTok consiglia agli inserzionisti di dire il punto entro 3 secondi
([TikTok](https://ads.tiktok.com/help/article/creative-best-practices)). Nessuna delle due pubblica una soglia da superare: chi promette "il 70%" lo inventa.

**La promessa si mantiene.** Un'apertura che non viene pagata fa guardare una volta sola. Vogliamo gente che torna perché si è divertita, non perché è rimasta incastrata.

## 4. I dialoghi
1. **Ognuno vuole una cosa**, e le due cose non stanno insieme. Si scrive nel copione alla voce `vuole`.
2. **"Perciò" o "ma", mai "e poi".** Ogni battuta nasce da quella prima. Se due battute si possono scambiare di posto, una è di troppo.
3. **Corte.** 3-5 parole in media, mai più di 11. La parola che conta è l'ultima.
4. **Nessuno spiega la battuta.** Il personaggio la vive sul serio: per Ciro è davvero un tradimento.
5. **Si pianta e si raccoglie.** Quello che serve alla fine si vede all'inizio (la cravatta in "Mah").
6. **Il silenzio è una battuta.** Prima della migliore, 1-2 s di viso che pensa. Uno solo lungo per film.
7. **Si copre il nome**: si deve capire lo stesso chi parla. Kelly chiede scusa, Bruna ordina, Pina dice una sillaba.
8. **Chi comanda cambia** almeno una volta.
9. **Si prendono in giro le abitudini, mai le persone.**
10. **Si legge ad alta voce.** Se inciampo io, inciampa la voce.

## 5. Come si finisce
Il loop è un regalo, non un obbligo. Tre domande: l'ultima battuta fa venire voglia di risentire la prima? La seconda visione cambia senso alla prima? Il film
finirebbe così anche senza loop? **Tre sì: loop. Un solo no: si finisce e basta.**

| Finale | Quando | Esempio |
|---|---|---|
| **Giro** | la fine riapre la prima domanda | "But why did they *really* kill him?" |
| **Botta secca** | l'ultima parola è la migliore: nero subito dopo la risata | "...Extra *foam.*" |
| **Sguardo** | non si può aggiungere niente | il barone che rialza il giornale |
| **Porta aperta** | resta un dubbio che fa ridere (al massimo un filo, scritto in `aperti`) | gli umarell: pende o non pende? |

## 6. Gli attori
Nessun protagonista fisso: i 72 sono una compagnia di teatro. **Prima l'idea, poi le facce.**
- **Chi spinge** (vuole qualcosa subito), **chi resiste** (non può darla), **il terzo** (parla una volta sola, quando non lo si aspetta), **le comparse** (vivono sullo sfondo e non guardano mai in camera).
- Si cercano **contrasti**: voce, età, corpo, quanto parlano, epoca. `python3 -m manifesto.storia coppie oggi` ne propone.
- Chi ha avuto la parte grande in un film, in quello dopo fa la comparsa o riposa. `python3 -m manifesto.storia usati` dice chi ha già avuto parti, e quanto grandi.
- Lo stesso attore può essere una persona diversa in un altro film; gesto, voce e vizio restano suoi. È così che il pubblico si affeziona.

## 7. Come si scrive un copione
1. Il `gioco` in una frase, e che cosa `vuole` ognuno.
2. L'ultima battuta. Poi la prima. In mezzo, i giri.
3. In ogni battuta la mossa: `"filo": "apre A"`, `"tira A"`, `"paga A (risata), apre B"`. Le domande in `"fili": {"A": "Chi è stato?"}`.
   Le cose che si vedono: `"eventi": [{"quando": "13>+0.8", "filo": "paga D (gesto)", "che": "il barone rialza il giornale"}]`.
4. `python3 -m manifesto.storia <film>`: disegna i fili e dice che cosa non torna. Una battuta che non apre, non tira e non paga si toglie.
5. Si legge ad alta voce, si toglie un altro 10%, si mandano le battute a Giulio.

**Che cosa controlla** (soglie tarate sui film approvati, `storia misure`): prima domanda entro 1,5 s; mai più di 2 s senza domande aperte; mai più di 7 s senza
novità; mai più di 25 s senza una paga; ultima paga nell'ultimo 30%; al massimo 4 s dopo la fine. Sono consigli: **il programma conta le domande, non sa se fanno ridere.**
I nostri numeri vengono da 7 film approvati da Giulio, non dal pubblico: quando i film saranno fuori si correggono con quelli veri.

## 8. Quando un film è pubblicato
Si mette la curva di chi resta (YouTube Studio) accanto ai fili. Un calo dentro un giro vuol dire giro lungo o prevedibile; un calo nei primi 2 s vuol dire presa
debole; un picco vuol dire che quel pezzo si riguarda. Si cambia **una cosa per volta**, se no non si impara niente.
