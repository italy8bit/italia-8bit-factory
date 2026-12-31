# MANIFESTO (motore grafico a parte)

**Da dove si riparte: `RIPARTI.md`** (il video di Cesare con Giulio, Alex in 3D con Andrei).

Stato: **versione 0.5, in lavorazione** (Giulio, 30/12/2026). I video sono test e non si pubblicano, tranne quelli che Giulio approva uno per uno (il primo: "The Bill of Rome" 2, 28/12). Foglio da guardare: `png/00_manifesto.png`.

> "Ok salva motore grafico e palette attuale con un nome. Non va a modificare nulla di quello che abbiamo bibbiato fino ad
> oggi. Diventa un altro motore grafico, da usare in futuro e su cui voglio continuare a portare modifiche in futuro fino a
> che sarà pronto." (Giulio, 26/12/2026)

- **Lo stile ufficiale resta la V3.** Bibbia, `CLAUDE.md`, Alex, NPC e motore V3 non cambiano. Queste regole valgono solo qui dentro.
- Per usarlo in un video da pubblicare serve l'ok di Giulio.
- Il nome l'ha scelto Claude e si può cambiare: i colori ricordano i manifesti italiani d'epoca, e il Manifesto del
  Futurismo è italiano. Fino al 26/12 si chiamava "Neon Tricolore" (cartella `neon_tricolore/`).

## Versioni
| Versione | Data | Cosa c'è |
|---|---|---|
| Neon Tricolore | 25/12/2026 | La prima idea: 5 fogli e la clip della moka. In `prima_versione/`, coi colori di allora |
| **0.1** | 26/12/2026 | Il nome Manifesto. Motore veloce, tavolozza "manifesto", libreria, persone con le mani, font, 8 luci, 8 movimenti di camera, 2 filmati |
| **0.2** | 27/12/2026 | Voce recitata, bocca e viso che parlano, sottotitoli a tempo con la voce, gesti da attrice, sala della nonna, teatro e strada. Film "The Italian Goodbye". Disegno e colori della 0.1 non sono cambiati |
| **0.3** | 27/12/2026 | Il giorno (mattina, mezzogiorno, pomeriggio), la spiaggia e i suoi gesti, la voce della Nonna, il provino delle voci, le schede di regia larghe, la prova animata leggera (`--prova`), un attrezzo per guardare i film (`guarda.py`). Film "The Two-Hour Rule", 60 s, chiuso come test. Il disegno e i colori della 0.2 non sono cambiati |
| **0.4** | 27/12/2026 | Le basi per i video cinematografici: personaggi fissi, inquadrature pronte, 17 volti, 31 costumi, 25 luoghi, voci nuove, 22 musiche, effetti, pelle a colori, controlli, `GUIDA.md` e `NOMI.md`. Volti, costumi, luoghi, musiche e voci (narratore, zio, bimbo) salvati da Giulio il 27/12. Pelle mediterranea per i film nuovi. Sketch "The Bill of Rome", approvato come test |
| **0.5** | 30/12/2026 | La dispensa: 63 luoghi, 72 abitanti con voce, 107 vestiti nuovi (145 in tutto), animali, veicoli, tempo che cambia, rumori; motore sempre acceso, film lunghi; dieci rubriche con due piloti. I film chiusi restano identici alla 0.4. Analisi in `ANALISI.md`. Approvata tutta da Giulio il 30/12 |

**Come si va avanti**
1. Si lavora solo in questa cartella. Se serve qualcosa della V3 si legge, non si modifica (oggi: three.js e il font piccolo delle schede di regia).
2. I colori approvati non si toccano. Colori nuovi = un'altra tavolozza in `colori.py`, con un nome suo, da confrontare.
3. Dopo ogni modifica: `python3 -m manifesto.controllo`. Dice cosa è cambiato rispetto alla versione salvata e fa il foglio prima/dopo.
4. Quando Giulio approva: si alza `VERSIONE` in `__init__.py`, una riga nuova qui sopra, `controllo --salva`, foglio 00 rifatto.
5. "Pronto" lo dice Giulio. Solo allora si decide se e come entra nella Bibbia.

**Cosa manca per dirlo pronto [PROPOSTA]**
1. Un video vero, con voce e sottotitoli: fatto con "The Italian Goodbye", approvato il 27/12.
2. Il giorno: fatto, foglio `png/14_giorno.png` e video "The Two-Hour Rule" approvati il 27/12.
3. Alex: **modello 3D in prova [PROPOSTA]** dal 27/12, scheda e rischi in `ALEX.md`. Il suo disegno approvato (V3) non si tocca. Manca la voce, che si rifarà più avanti.
4. Il formato orizzontale: mai provato in un video, neanche dopo il 30/12 (le inquadrature col nome sono già scritte anche per il 16:9).
5. Una prova su un telefono vero: i puntini pesano (circa 65 MB per 30 secondi) e i social ricomprimono.

## Cosa ha detto Giulio
- 25/12: stile completamente diverso dalla V3, pixel art a tema Italia, più futuristico e semplice; video che stanno in
  piedi anche senza Alex che racconta. "Molto interessante. Salvalo nel main come una cosa a parte."
- 26/12: "Teniamo solo la prima versione pixelata. Cancella il motore nuovo" (la versione solida, senza pixel: cancellata).
- 26/12: vari elementi, oggetti, case, persone con mani e braccia, tutto traslucido. "Ogni scena verrà diretta con camera e
  luce e descrizione di cosa succede nella scena. I video dovranno essere fluidi, dinamici."
- 26/12, sui colori: "Tutto bellissimo. Non mi convince solo la tonalità dei colori." Ha dato lui i sei colori qui sotto:
  "Per caption base bianca e evidenzia in giallo (Sun)". Visto il foglio `png/13_colori.png`: "Ok salva".
- 26/12, sul video con la voce: "In inglese, voce femminile con carattere che recita non legge. Voglio sia viva non un robot impostato".
- 27/12, visto il video: "Tieni la voce di Fiamma e unisci nel main come Manifesto 0.2".
- 27/12: "Sì, prepara il copione del video di 60 secondi di giorno". Letto il copione di "The Two-Hour Rule": "Va bene così, prepara
  il foglio del giorno e registra le voci". Visto il foglio: "Il foglio del giorno va bene, mandami le voci". Sentite le voci:
  "Tieni la Nonna roca e prepara le schede di regia". Viste le schede: "Sì, tieni Carla e il cielo, passa alla prova animata".
- 27/12, sulla direzione: "Idea è di creare video cinematografici come nei test realizzati. Video storici, narrazione, schetch comici, il
  dialogo, le voci e le inquadrature ne faranno da protagonisti." Alex: "lo guardiamo assieme, quindi hold".
- 27/12, sulla pelle: "bianco forse troppo piatto"; e "le modifiche attuali non vanno retroattivate sugli esperimenti già terminati".
- 27/12, vista la prova animata: "Tutto perfetto. Ti ricordo che siamo solo in fase di test. Attualmente non pubblichiamo alcun video con lo
  stile manifesto".

- 27/12, su Alex: "valuterei porting in 3D. Partiamo da una valutazione dei rischi e complicanze. Proseguiamo poi con la modellazione [...] il modello deve essere animato bene in ogni sua parte, soprattutto le espressioni facciali". La voce: "lo vedremo successivamente".
- 27/12, sulla pelle, visto il confronto: "Confermo mediterranea". Sullo sketch: "Sketch the bill of Rome PERFETTO". "Unisci tutto nel main come manifesto 0.4".

## Colori: tavolozza "manifesto"
| Dove | Nome | Colore |
|---|---|---|
| Elementi | Navy | `#101B35` (sfondo, pavimento, muri interni, capelli, occhi) |
| Elementi | Blue | `#347FAF` |
| Elementi | Green | `#399565` |
| Elementi | Tomato | `#D94F45` |
| Elementi, bianchi | Ivory in luce, grigio freddo in ombra | `#F2E9D8` |
| Caption, base | Ivory | `#F2E9D8` |
| Caption, parola in evidenza | Sun | `#EAB957` |

- Ogni colore ha 7 toni: al centro il suo, le ombre vanno verso il Navy, le luci verso l'Ivory. Per questo stanno bene insieme.
- Il Sun sta **solo** nei testi, mai sugli elementi: così l'evidenza resta forte. Bordo delle lettere sempre Navy.
- Tutti i colori stanno in `colori.py`. Cambiare tavolozza non sposta un pixel e non ridisegna le scene.
  I colori del 25/12 si rivedono mettendo `MANIFESTO_COLORI=neon` davanti al comando.

## Regole visive
- Sfondo Navy. Quattro famiglie di colore: verde, bianco, rosso, azzurro. In più il blu scuro per pavimento, muri interni,
  occhi, scarpe. Nessun altro colore: la tavolozza è chiusa.
- Tutto traslucido: dietro un oggetto si vede quello che c'è, tinto. Le case sono di vetro: si vedono solai, lampadine, scale.
- Bordo di 2 px attorno a ogni elemento, nel tono scuro della sua famiglia (1 px fra le parti interne).
- Luci e ombre calcolate. Ombre marcate. **La luce tinge**: bianco, pavimento e muri blu prendono il colore della lampada.
- Tutte le sfumature sono a puntini (dithering): alone attorno alle cose, bordi delle ombre, ombra dietro ai testi.
- Griglia nativa 360x640, poi x3 = 1080x1920, 30 fotogrammi al secondo.
- Pochi elementi per inquadratura: se la scena è piena, la luce sceglie cosa guardare.
- **Di giorno** (`giorno(p, ora)` in `scene/giorno.js`: mattina, mezzogiorno, pomeriggio) il cielo prende i toni chiari di Blue e Ivory, le ombre
  restano Navy, nessun colore nuovo. Il sole arriva sempre da davanti, sennò i visi diventano grigi. I testi hanno un'ombra Navy al posto
  dell'alone acceso (`"testi": "manifesto_giorno"` nella regia). Chi non chiama `giorno` resta di notte, identico a prima.
- **Codice dei colori [PROPOSTA]**: verde, bianco e rosso raccontano persone e luoghi; l'azzurro ha un solo significato per
  video, deciso prima di cominciare. Nel "Caffè sospeso" è solo il caffè lasciato pagato; "In piazza" lo usa libero (acqua,
  vestiti, piatti): i due filmati servono anche a confrontare le due strade.

## Come si dirige una scena
Ogni scena ha una riga in `regie/<film>.json`: **cosa succede, camera, luce, suono, testi, da quando a quando**.
Da lì escono sia il video sia la scheda di regia (`png/regia_<film>_N.png`): i fotogrammi, la piantina vista dall'alto
con il percorso della camera, e le righe di descrizione. Si approva la scheda, poi si fa il video.
- Scheda normale: tre fotogrammi per scena.
- Scheda larga (dal 27/12, con "The Two-Hour Rule"): la scena ha `"gesti": [[secondo del film, "cosa fa"], ...]`, un fotogramma per
  gesto con il gesto scritto sotto e le camere numerate nella piantina. In più c'è il foglio `_0`: tutto il film in un colpo
  d'occhio, con la striscia di luce, voci e musica. Le idee che aspettano l'ok stanno nella riga `"proposta"`.

**Per fare un video nuovo coi pezzi pronti: `GUIDA.md`** (un solo file da scrivere, i nomi in `NOMI.md`, tre modelli in `modelli/`). La strada lunga, per scene speciali:
1. Idea e script come sempre, con l'ok di Giulio.
2. `regie/<film>_copione.json` le battute con la loro nota di regia, poi le voci e il **provino** (`python3 -m manifesto.provino <film>`): tutto il film con la
   voce al suo posto, i sottotitoli e un quadro fermo per battuta, senza musica. Giulio ascolta e approva.
3. `regie/<film>.json` la regia scena per scena, `scene/<film>.js` cosa si muove (da copiare: `piazza`), `regie/<film>_musica.py` la musica.
4. `python3 -m manifesto.schede <film>`: Giulio guarda e approva le schede di regia.
5. `python3 -m manifesto.film <film> --bozza` per il movimento, da soli; poi `--prova`: la **prova animata** completa di voce, musica e
   sottotitoli in un file leggero (720x1280), che Giulio guarda. Solo dopo il suo ok il video intero, il QA e la consegna.

**Camera, otto movimenti** (li mostra il filmato "In piazza"): orbita, insegue, schiaffo, gru, dall'alto, attraversa,
vertigine, volo.
**Luci, otto** (foglio 12): finestra (il giorno che entra), lampadina (casa, intimità), controluce (arriva qualcuno), taglio
(un dubbio), candela (la sera a due), neon (la notte, il guaio), azzurra (il mare, l'attesa), tricolore (la festa).
**Scie**: per una frustata si scrive `"mosso": [da, a]` nella scena; le righe di pixel si allungano come nei fumetti.
**Aria che trema** (mezzogiorno, asfalto, forno): `"caldo": [pixel, da, a]` nella scena. Nessun colore nuovo.

## Persone
18 personaggi con braccia, mani con 5 dita, ginocchia e gomiti che si piegano; 31 gesti a tempo di musica (che vuoi, boh, bacio,
uno, due, ok, stop, brinda, suona, impasta, gira la pizza, guida, palleggia...). Teste grandi, facce semplici, pelle bianca
come il marmo. **Valgono solo qui**: gli abitanti della V3 restano senza braccia e gambe (Bibbia 2.16).

**Chi parla** (`js/elementi/recita.js`): `E.attrice()` è la protagonista del film di prova, `E.recita(persona)` dà a chiunque
bocca vera (labbra, denti, lingua), sopracciglia e sguardo. 16 gesti in più da attrice (confida, orologio, scandalo, racconta,
indica dietro, esaspera, sollievo...). La bocca segue la voce: aperta col volume, chiusa su M, B e P, tonda su O e U.

**Pelle**: per i film nuovi quella **mediterranea** (Giulio, 27/12: "Confermo mediterranea", dopo il confronto con gialla, arancione e azzurra, foglio `png/21_pelli_prova.png`). Le altre: bianca (com'era), chiara, scura; fogli `png/19_pelle_colorata.png` e `png/20_tutti_a_colori.png`. Si accende con
`"pelle": 1|2|3` nella scena (tutti) o `"opzioni": {"carnagione": 1|2|3}` nella persona. Chi non la chiede resta bianco: i film finiti non cambiano di un pixel.
Statue, capelli bianchi e toghe restano bianchi. Con la scura le labbra rosse si perdono: più luce, labbra più chiare.

## Voce e sottotitoli
- **La voce si recita, non si legge.** In `regie/<film>_copione.json` ogni battuta ha la sua nota di regia ("sussurra un segreto",
  "finta educata, cantilena"...). Si registrano tre o quattro prove per battuta, si misurano e se ne sceglie una.
- È una **voce inventata** da una descrizione con VoxCPM2 (gratis, gira sul computer, licenza Apache-2.0): donna sui trent'anni,
  leggero accento italiano, si chiama **Fiamma** ed è la voce di Manifesto (Giulio, 27/12). Non è la copia di una persona vera: copiarne una richiede il suo permesso scritto.
  Chi ha fatto il modello chiede di dire chiaramente che la voce è fatta con l'AI.
- **Più personaggi, più voci**: `attrice` nel copione è la voce di tutti, `voci` dà a un personaggio la sua. Per "The Two-Hour Rule" c'è
  **la Nonna** (`voci/nonna.wav`: donna anziana, bassa, roca, lenta), inventata allo stesso modo e approvata da Giulio il 27/12.
- **Battute di una o due parole**: la voce si perde (una nonna diventa acuta come una bambina). Si registra una frase più lunga che
  contiene la battuta e se ne tiene un pezzo. E si controlla `chiaro` in `giudica`: un "Peach?" detto male sembra una parolaccia.
- In `voci/` ci sono i campioni delle tre candidate: `fiamma.wav` (quella del film), `voce_2.wav` (giovane, roca), `voce_3.wav` (calda, americana).
  Per cambiare attrice si cambia il `campione` nel copione e si registra di nuovo. Le prove scelte restano in `voci/<film>/prove/`.
- Vale solo qui: le voci ufficiali di Alex e Spicchio restano quelle della Bibbia (5.6).
- **Le parole comandano tutto**: gesti, luci, camera, oggetti e musica partono sul secondo esatto di una parola (`V.parola('14', 'home')`),
  e le parole forti cadono sul battito dei 120 BPM (`"batte": ["home", 22.55]`). Se la battuta attacca con una vocale gridata ("Alex!") serve anche `"subito": true`: senza, la parola risulta un decimo di secondo in ritardo.
- **Sottotitoli**: due righe al massimo, ogni parola entra quando viene detta, accesa in Sun mentre si sente. Sei modi:
  normale, titolo, piatto (la battuta secca), sussurra, grida, sparse (una parola per finestra). Mai sopra un viso.
- Musica 17 dB sotto la voce; sta zitta quando la battuta è nel silenzio.
```bash
# lo studio serve solo per registrare o ritoccare una voce (ambiente a parte: le istruzioni sono in cima al file)
python manifesto/voce_studio.py registra <film>    # le prove
python manifesto/voce_studio.py giudica <film>     # quanto sono vive, quanto si capiscono, se è la stessa persona
python manifesto/voce_studio.py prepara <film>     # taglia, allinea parole e bocca: fa voci/<film>/ e regie/<film>_voce.json
```

## Testi, musica
- Font proprio, solo maiuscolo, con À È É Ì Ò Ù € ° ♥ → #. Titoli 30-44, caption 26-34, sottotitoli 13-18. Parola chiave fra
  `*asterischi*`: è sempre Sun, il resto Ivory. Le parole si accendono come neon, una per battito. Margine di 26 px ai lati, perché i social tagliano.
- Musica originale scritta in codice per ogni film (`regie/<film>_musica.py`), 120 BPM, mandolino e sintetizzatore.

- **Musica sotto la voce**: ogni film ha la sua partitura in `regie/<film>_musica.py`, con gli strumenti comuni in `suono.py`. Mentre si
  parla la musica sta circa 17 dB sotto la voce e gli effetti ancora più sotto; i silenzi voluti restano silenzi veri.

- **Suono senza scrivere codice**: la chiave `"suono"` della regia (`partitura.py`) mette umori (`umori.py`), colpi, effetti e ambienti (`effetti.py`) e fa il mixaggio.

## Filmati di prova
| Film | Durata | Cosa prova |
|---|---|---|
| `caffe_sospeso` | 30 s, loop | Una storia senza voce: 8 scene, testi, musica, codice dei colori |
| `piazza` | 24 s, loop | Un solo piano sequenza con gli 8 movimenti di camera (i "tagli" segnati dal QA sono movimenti molto veloci, non stacchi) |
| `italian_goodbye` | 30 s, loop, in inglese | Voce che recita, labiale, sottotitoli, 6 scene in tre atti. L'azzurro è "casa sua", la via d'uscita |
| `two_hours` | 60 s, loop, in inglese | "The Two-Hour Rule", di giorno, in spiaggia. Copione, giorno, voci, regia (`png/regia_two_hours_0..4.png`) e prova animata approvati il 27/12. Chiuso come test: niente render completo, non si pubblica |
| `bill_of_rome` | 30 s, loop, in inglese | Lo sketch fatto solo coi pezzi pronti: storia, narrazione e battuta. Pelle mediterranea. Prova animata approvata il 27/12 ("PERFETTO"): niente render completo, non si pubblica |
| `alex_prova` | 20 s, senza voce | Alex in 3D [PROPOSTA]: camminata, foulard, passaggi fra le facce, scena con la Nonna, occhiolino |
| `alex_giacca` | 10 s, in inglese | Alex sfumato dentro una scena vera, con la Nonna in piazza [PROPOSTA]: voce di prova, sguardo che parte dagli occhi, pelo vivo |
| `prima_versione/clip_moka.py` | 5 s, muta | La prima clip (25/12), col disegno originale lento |

I video sono in `clip/` ma non nei commit (circa 65 MB l'uno, più la copia leggera `_ipad.mp4`): si rifanno con un comando.

## Fogli (`png/`)
00 la carta d'identità, 06 oggetti, 07 strada e natura, 08 case e monumenti, 09 persone, 10 mani e gesti, 11 font, 12 luci,
13 prova dei colori (prima e dopo), 14 il giorno, 15 le ombre sul viso, 16 luoghi, 17 costumi, 18 volti nuovi, 19-20 pelle a colori, 21 prova delle pelli, 22-23 Alex in 3D [PROPOSTA], 24 la Gioconda dal quadro vero (scelta la A, coi colori della foto), `regia_*` le schede di regia. 01-05, i fogli del 25/12, sono in `prima_versione/png/`.

## File e comandi
- `js/disegno.js` disegna; `js/palco.js` scena, camera, curve di movimento; `js/elementi/` la libreria; `scene/` le scene;
  `regie/` le regie e le musiche.
- Per la spiaggia: `js/elementi/spiaggia.js` (mare, sabbia, cabine, ombrelloni, orologio solare, pali della cella, torcia), `bagnanti.js`
  (i gesti di chi aspetta: `E.BAGNI`), `milano.js` (guglie, pioggia, piccione, Carla). Persone vere e gesti: `persone.js`, `recita.js`.
- `colori.py` tutti i colori, testi compresi. `testi.py`, `font.py`, `suono.py`, `base.py` (attrezzi per i pixel), `film.py`
  (montaggio), `schede.py` (schede di regia), `fogli.py` (fogli), `controllo.py` (cosa è cambiato), `riferimento/` (i
  fotogrammi della versione salvata).
- `provino.py` (il provino delle voci), `voce_studio.py` (registrare e preparare le voci), `sottotitoli.py`, `js/voce.js` (la scena legge i tempi della voce), `voci/` (le battute pronte).
- `prima_versione/` è il disegno originale del 25/12, lento: serve solo come riferimento.
```bash
python3 -m manifesto.film piazza              # video intero (circa 4 minuti)
python3 -m manifesto.film piazza --bozza      # bozza piccola e veloce
python3 -m manifesto.film two_hours --prova   # prova animata da far vedere: 720x1280, con voce, musica e sottotitoli
python3 -m manifesto.film piazza --scene 3    # una scena sola
python3 -m manifesto.schede piazza            # schede di regia
python3 -m manifesto.provino two_hours        # provino delle voci: si ascolta prima di dirigere
python3 -m manifesto.fogli luci               # un foglio (identita oggetti strada case persone gesti font luci colori giorno)
python3 -m manifesto.regista <film> --rifai  # dal copione al primo montaggio (cancella i ritocchi a mano)
python3 -m manifesto.verifica <film> --video  # tutti i controlli: regia, scritte, visi, video, suono
python3 -m manifesto.nomi                     # aggiorna NOMI.md
python3 -m manifesto.controllo                # cosa è cambiato rispetto alla versione salvata
python3 -m engine.qa manifesto/clip/piazza.mp4
```
Cambiare testi, musica o colori non ridisegna niente; cambiare una scena ridisegna solo quella.

## Dubbi aperti (per Giulio)
1. Un quarto colore indebolisce il tricolore: per questo l'azzurro va usato con un significato.
2. Con pochi colori, caffè, vino e pomodoro sono tutti rossi: si riconoscono dalla forma, non dal colore.
3. Tutti hanno la pelle bianca "marmo": è uniforme, ma i personaggi si distinguono solo da vestiti, capelli e gesti.
4. Il rischio più grande è che dopo dieci video si somiglino tutti: serve una luce dominante diversa per ogni video.
5. Con questi colori è più "manifesto d'epoca" e meno "neon futuristico". Più elegante e più riposante, ma la tazzina azzurra
   del "Caffè sospeso" brilla meno, e "SOSPESO" (ora gialla) non ha più lo stesso colore della tazzina.
6. Green e Tomato hanno la stessa luminosità: chi è daltonico li confonde (era così anche prima). Li separano bordi e ombre:
   mai affidare un significato alla sola coppia verde/rosso.
