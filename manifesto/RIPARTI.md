# Da dove si riparte (30/12/2026)

## 0. La dispensa e le rubriche: APPROVATE (Giulio, 30/12: "Tutto bellissimo [...] Approvo tutto")
> "Ti chiedo di proseguire manifesto, creare schede npcs, in modo che molti abbiano voci e caratteristiche diverse. [...] Definisci delle rubriche fisse che possano essere realizzabili con il nostro motore."

- **Che cosa c'è:** `ANALISI.md` (che cosa va e che cosa no), `RUBRICHE.md` (dieci format), `COMPAGNIA.pdf` (72 schede), `LUOGHI.md` (94 luoghi), `NOMI.md` (tutto il resto), fogli da `png/25` a `png/33` (si rifanno con `python3 -m manifesto.dispensa`).
- **Video di prova:** `esperti_pisa`, `sportello4_michelangelo` (i piloti), `compagnia_1`, `_2`, `_3` (le voci). Si rifanno con `python3 -m manifesto.film <nome> --prova`.
- **Che cosa deve decidere Giulio:** quali rubriche partono, quali voci e personaggi non convincono (dal numero), se unire nel `main`.
- **Prossimo passo dopo l'ok:** `python3 -m manifesto.rubrica nuova nonna_court <film>`: le battute sono già scritte, mancano le voci di quel film.
- **Controlli del 30/12:** film chiusi identici alla 0.4, 94 luoghi in 473 luci tutti a posto, 72 schede a posto, nessun nome doppio.
- Ramo: `claude/optimistic-franklin-cyd7wc`.


Poi due lavori separati, due sessioni. Ognuna parte dal `main`. Regole e nomi: `GUIDA.md` (come si fa un video), `NOMI.md` (tutto quello che si
può richiamare per nome), `CAST.md` (personaggi e voci), `SCHEDA.md` (stile).

## 1. Il video di Cesare, "The Bill of Rome" (Giulio)
> "Partire dal video di Cesare e crearne uno finito da pubblicare eventualmente per capire come ragiona." (Giulio, 28/12/2026)

- **Che cosa c'è già:** prova animata di 30 s, in inglese, loop, approvata il 27/12 ("PERFETTO"). Copione `regie/bill_of_rome_copione.json`,
  regia `regie/bill_of_rome.json`, voci `voci/bill_of_rome/` (narratore e nipote), musica ed effetti dentro la regia.
- **Rivedere la prova:** `python3 -m manifesto.film bill_of_rome --prova`. I video non sono nel repository: si rifanno col comando.
- **Render completo:** `python3 -m manifesto.film bill_of_rome`, poi `python3 -m manifesto.verifica bill_of_rome --video`.
- **Da decidere con Giulio prima di cominciare:** finire questo stesso video, oppure farne uno nuovo nello stesso stile.
- **Da non toccare:** la prova approvata. Se si cambia qualcosa si lavora su una copia con un altro nome (es. `bill_of_rome_2`).
- **Mancano per pubblicare:** copertina, titolo, descrizione e hashtag; una prova su un telefono vero (il file intero pesa molto e i social ricomprimono).
- **Pubblicare:** lo decide e lo fa Giulio. Fino a quel momento vale "non si pubblica".
- Per registrare battute nuove serve lo studio delle voci (`bash manifesto/studio/installa.sh`: circa 12 GB, 5 minuti, provato da zero il 28/12). I campioni delle voci e le battute registrate sono gia' nel repository.

### FINITO il 28/12: `bill_of_rome_2`, 60 s. PUBBLICATO lo stesso giorno (Giulio: "Controllato da telefono OK, pubblico oggi OK")
> "Dirigi tu, dialogo, scene, camera e tutto quello che pensi possa migliorare." (Giulio, 28/12/2026)

- Copione `regie/bill_of_rome_2_copione.json`, regia `regie/bill_of_rome_2_regia.py` (da rilanciare quando cambiano le voci: riaggancia i tagli). Nato sul ramo `claude/bill-of-rome-2`, unito nel `main` il 28/12 (Giulio: "Salva tutto nel main").
- **Dialogo APPROVATO** (Giulio, 28/12: "Battute approvate, genera voci"). **Voci registrate e montate**, APPROVATE con la prova animata (Giulio, 28/12: "Tutto perfetto"). Come rifarne una: `voci/bill_of_rome_2/REGISTRA.md`.
- **Viaggio nel tempo** fra il camino e il Foro (11,0-12,8 s): APPROVATO (Giulio, 28/12: "Ok confermo tutto"). **Render finale fatto** (`python3 -m manifesto.film bill_of_rome_2`): PRONTO, 37 controlli su 40; copia leggera e testi in `archive/manifesto/bill_of_rome_2/`.
- **Prova animata con le voci vere:** `python3 -m manifesto.film bill_of_rome_2 --prova`.
- **Copertina APPROVATA** (Giulio, 28/12: "scelgo la n.1"): `python3 -m manifesto.copertina bill_of_rome_2_solo`. Per i prossimi film: `GUIDA.md`, "La copertina". Caption in `archive/manifesto/bill_of_rome_2/bill_of_rome_2_caption.txt`.
- Se un giorno si ripubblica, il contatore degli anni parte dal 2026 (`ANNI` nella regia).
- **Pezzi nuovi [PROPOSTA]:** il conto che si srotola (`js/elementi/conto.js`), i senatori che si alzano (`"set": {"inpiedi": "19"}` nel luogo `senato`), un oggetto che segue una mano (`"mano": ["bruto", "D"]` in `cose`).

### FINITO il 29/12: `mona_lisa`, 90 s, "The Man Who Stole the Mona Lisa"
> "Procediamo con la numero 1. Parti pure. Stiamo sui 90 secondi poi vediamo se sistemarlo. Le voci le genero dalla sessione con il tts installato, qui facciamo tutto il resto" (Giulio, 28/12/2026)

- Ramo `claude/lucid-bell-u6gsjo`. Copione `regie/mona_lisa_copione.json`, regia `regie/mona_lisa_regia.py` (si rilancia quando cambiano le voci), fonti `docs/fonti/gioconda_furto.md`.
- **Dialogo e prova animata APPROVATI** (Giulio, 28/12: "Per il resto ok, poi vado a registrare le voci"). Voci vere registrate e approvate il 28/12: scelte in fondo a `voci/mona_lisa/REGISTRA.md`.
- **Prova animata:** `python3 -m manifesto.film mona_lisa --prova`.
- **Voci vere e prova APPROVATE** (Giulio, 28/12: "Ok render finale, copertina e captions"). Render finale: `python3 -m manifesto.film mona_lisa`; copia leggera, testi e controlli in `archive/manifesto/mona_lisa/`. `scritte_via` nella regia = la scritta esce prima del cambio scena.
- **Copertina APPROVATA** (Giulio: "Copertina azzurra "I was kidnapped!", unisci tutto nel main"): `python3 -m manifesto.copertina mona_lisa_solo`. Le altre due (`mona_lisa_duello`, `mona_lisa_cosa`) restano come esempi.
- **Unito nel `main`** il 29/12/2026. Non pubblicato: lo decide Giulio, e per il prossimo lavoro serve un altro ok prima di unire. La prossima copertina non e' ne' rossa ne' azzurra (il preset sceglie da solo).
- **Pezzi nuovi [PROPOSTA]:** attori `gioconda` (il quadro che parla) e `vincenzo`; vestiti `camice`, `operaio`, `parigino`, `custode`, `gendarme`, `giudice`; luoghi `louvre`, `scala`, `mansarda` (anche Firenze), `tribunale`; faccia `gioconda`; oggetti in `js/elementi/rapimento.js`.
- **Gioconda nuova APPROVATA** (Giulio, 28/12: "Scelgo A"): attore `monnalisa` (`js/elementi/gioconda.js`), rifatta dal quadro vero coi colori della foto (`colori.DIPINTO`: valgono solo per lei). E' gia' in tutte le scene del film; foglio `png/24_gioconda.png`. La vecchia `gioconda` resta solo per il confronto del foglio.
- **Cambiato con lei:** le sue inquadrature strette (la bocca resta sopra le scritte), il gesto `vetro` (mani contro la teca, bussa), il calzino steso in testa (`calzinoInTesta`), e gli oggetti che seguono una parte del corpo: `"addosso": ["lisa", "capo"]` in `cose`.

## 2. Alex in 3D (Andrei)
> "Andrei lavorerà nei prossimi giorni Alex [...] Siamo già ad un buon livello, ma c'è da sistemare qualcosa." (Giulio, 28/12/2026)

- **Stato:** prova, non ancora approvato. Dal 29/12 c'è la quindicesima prova con Andrei: faccia ferma per ora, espressioni e pose accettate, corpo rifatto (zampe, piedi, foulard), lato sfacciato e `filaViva`. Poi solo le basette: le tre grandi della sedicesima prova sono scartate (allargavano la faccia); fra le tre piccole della diciassettesima Andrei ha scelto di lavorare sulla B, le `corte`. Diciottesima prova, in revisione: la B rifinita e via l'aria stanca sotto l'occhio (`basette_18.png`, `occhio_18.png`). **Diciannovesima prova, 29/12: dieci secondi animati con la Nonna in piazza, "The Jacket", film `alex_giacca`, con battute e voce inventate su richiesta di Andrei [PROPOSTA]: si riparte da qui, con le sue indicazioni.** Il resto delle proposte aspetta che lo dica Andrei. I sei stili di animazione sono da parte (proporzioni, testa, bocca e corpo rivisti, prova con la voce vera): cosa c'è e cosa manca sono in `ALEX.md`, "Alex rifatto con Andrei".
- **Da guardare:** `python3 -m manifesto.film alex_giacca` (la prova animata più recente, circa 5 minuti), `png/22_alex.png`, `png/23_alex_facce.png`, clip vecchia con `python3 -m manifesto.film alex_prova --prova`.
- **Ultimo passo (ventesima prova, in revisione):** labbro di sotto rifatto e orecchie +9% (`labbro_orecchie_20.png`, `facce_20.png`). Si aspetta il giudizio di Andrei, poi si riprendono le facce nuove. **In pausa dal 30/12** (Andrei: "per ora fermiamoci qua"): prima prova un video in un'altra sessione, poi si riparte da qui. Labbro e orecchie non sono ancora approvati.
- **Codice:** `js/elementi/alex.js`. L'Alex ufficiale della V3 (`characters/`) non si tocca. La voce definitiva viene dopo e la decide Giulio: quella di `alex_giacca` è solo di prova.
- Dopo ogni modifica: `python3 -m manifesto.controllo` (i film chiusi devono restare identici) e `python3 -m manifesto.fogli alex alex_facce`.

## 3. "Come funziona un'azienda italiana" in Manifesto con l'Alex nuovo (Andrei, 31/12): PROVA [PROPOSTA]
> "secondo te rifare con la grafica nuova del manifesto e con alex nuovo il video che abbiamo fatto su all'azienda italiana, è fattibile? se si puoi fare una piccola prova"

- **Che cosa c'è:** una scena sola, lo yacht (21 s, italiano, battute approvate della versione V3). Copione `regie/azienda_yacht_copione.json`; la regia si cambia in `regie/azienda_yacht_regia.py`, che scrive `azienda_yacht.json`. Si rifà con `python3 -m manifesto.film azienda_yacht --prova`.
- **Pezzi nuovi, tutti [PROPOSTA]:** luogo `yacht` (da vicino sembra un ufficio, luce `ufficio`), attore `titolare`, oggetti `canottino`, `remoA`, `cimaTraino`, `berrettoCapitano`, `ritrattoCapo`, `graficoCrisi` (`js/elementi/azienda.js`), gesto `rema` di Alex. Nella regia le `cose` con `"mano"` e `"mira"` partono dal palmo e puntano dove serve: è così che i remi seguono le zampe.
- **Provvisorio:** voce di Alex `proposte/alex_it/A_velluto`, voce del titolare `proposte/azienda/capo.wav`: le sceglie Andrei.
- **Per il video intero (94 s)** mancano le altre scene della versione V3 (`docs/scripts/azienda_italiana_90.md`, ramo `claude/tender-fermat-mlsw7y`): una parte alla volta, come piace ad Andrei.
- In questo ramo (`claude/serene-clarke-ykhimx`) c'è già l'Alex del ramo `claude/alex-3d-k7sdir` unito al motore 0.5: i film chiusi non cambiano.
