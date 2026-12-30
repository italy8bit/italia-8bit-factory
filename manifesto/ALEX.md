# Alex in 3D, dentro Manifesto

Stato: **PROVA, [PROPOSTA]**. Giulio, 28/12/2026: "Siamo già ad un buon livello, ma c'è da sistemare qualcosa"; ci lavora Andrei (`RIPARTI.md`). Da guardare: `png/22_alex.png` (modello, gesti, luoghi), `png/23_alex_facce.png`
(facce e bocca), `python3 -m manifesto.film alex_prova --prova` (clip di 20 s, senza voce).

**L'Alex ufficiale non cambia.** Nella V3 resta il disegno 2.5D approvato, e la Bibbia (2.12) dice che quello non diventa un modello 3D.
Questo è un secondo Alex, che vive solo in Manifesto. Se un giorno deve sostituire l'altro, si cambia prima la Bibbia, e lo decide Giulio.

## Alex rifatto con Andrei (28-29/12/2026) [PROPOSTA]
Direzione di Andrei: "deve essere più carino", "più espressivo possibile e con delle fattezze carine", come un cartone animato ma nel nostro stile, e senza allontanarsi "dall'Alex originale". Riferimenti in `reference/alex_3d/`.
Per Alex Andrei permette di uscire dalle regole di Manifesto quando serve all'animazione ("fai pure").
- Prima, seconda e terza prova (`output/alex_3d/`, file `_2` e `_3`): superate. Critiche: mascella grande, bocca strana, occhi piatti, testa a pallone, troppo lontano dall'originale.
- Nona prova, 29/12: `bocca_9.png` (confronto coi video di Andrei), `facce_9.png`, `parla_9_contatto.png`. Andrei: "ci siamo già di più", ma di profilo la nuca era troppo tonda, la testa da squadrare un poco, ciuffi sulla nuca, naso e muso più in alto.
- Decima prova, 29/12: `prima_adesso_10.png`, `voce_10_contatto.png`. Andrei: "ci stiamo avvicinando", ma orecchie troppo grandi, occhi "scavati" e poco vivi, basette e sopracciglia che sembrano pezzi attaccati, muso da allungare e portare all'insù.
- Undicesima prova, 29/12: `prima_adesso_11.png`, `voce_11_contatto.png`. Andrei: "occhi più piccoli, le orecchie vanno bene, le basette più morbide [...] un po' più ondulanti, che abbiano più forma e che siano più pelo", e di proporre Alex in vari stili di animazione che non si allontanino dal nostro.
- **Dodicesima prova, 29/12, PROVA (non ancora approvata)**: `prima_adesso_12.png`, `stili/foglio_stili.jpg`. Orecchie: vanno bene ad Andrei, non si toccano più. Video con la voce vera: `python3 -m manifesto.prova_alex voce`.
- **Sei stili [PROPOSTA]** (`manifesto/stili_alex.py`, scena `stile`): com'è adesso, cartone, passo uno, manifesto stampato, pixel arcade, cinema. Stesso modello e stessa battuta; cambiano come si muove (`z.modo`) e come si colora. Si rifanno con `python3 -m manifesto.stili_alex gira`, poi `monta` (tutti insieme) o `uno <stile>`. Andrei, 29/12: gli stili si tengono da parte, ma il lupo da usare e su cui si lavora è quello di base ("com'è adesso"), che va ancora migliorato.
- **Tredicesima prova, 29/12, forme e proporzioni: "mi va bene" di Andrei**, salvo coda e nuca, sistemate nella quattordicesima: `prima_adesso_13.png`, `dettagli_13.png`; i nove punti di partenza sono in `da_migliorare_13.png` e Andrei ha detto di farli tutti. Testa più grande (dal 30% al 32% dell'altezza, senza orecchie), corpo snello, muso pieno col mento e il sorriso che sale, nuca tonda, meno ciocche, più bianco negli occhi, zampe piccole, foulard corto, pelo a ciocche su pancia e coda. Busto, gambe, piedi, braccia e mani sono una forma sola: `sopraForma` in `alex.js` appoggia i pezzi vicini sulla stessa pelle fusa, così non ci sono pieghe.
- **Quattordicesima prova, 29/12: espressioni e pose accettate da Andrei** ("andiamo con le espressioni nuove, con le tue proposte, le pose nuove con le tue proposte"); la faccia "non mi convince ancora del tutto", ma "per ora teniamola così": `coda_nuca_14.png`, `espressioni_14.png`, `pose_14.png`. Coda liscia, con le ciocche che finiscono sui denti del confine crema; nuca a due strati di ciocche larghe, diverse e pettinate da una parte. Andrei vuole ridargli "la vera identità di Alex", quella della V3: le facce storiche sono state confrontate con `output/alex/09_espressioni_denti.png` (mezzo sorriso storto, palpebre basse, occhi più sgranati in "ma che fai"), poi quindici facce e quindici pose nuove **[PROPOSTA]** prese dalla sua scheda. Clip muta di 12 s: scena `carattere` in `scene/alex.js` (fa il boss, si scioglie davanti a un dolce, lo beccano, si ricompone, "Capisci?").
  - Facce: `boss`, `pausa` (prima della battuta), `giudico`, `furbo`, `sospettoso`, `beccato`, `finta di niente`, `goloso`, `commosso` (la nonna), `schifato`, `occhi al cielo`, `fiero`, `offeso`, `assonnato`, `perde la pazienza`.
  - Pose: `dito`, `basta`, `preghiera`, `pensa`, `sconforto` (mani nei capelli), `spolvera`, `vieni`, `passeggia`, `scaccia`, `esplode` (una volta per video), `adora`, `buono`, `segreto`, `spiega`, `beccato` (3 s, da zero, la faccia se la mette da solo e alla fine torna il boss).
  - Col mento alto il ghigno sembra un broncio: il boss tiene la testa dritta. La zampa sugli occhi non si fa: il muso non si copre.
- **Quindicesima prova, 29/12, PROVA (non ancora approvata)**: il corpo e il lato sfacciato. `corpo_15.png`, `pose_15.png`, `espressioni_15.png`; clip muta di 14,5 s: scena `sfacciato` in `scene/alex.js`.
  - **Zampe**: non più mani. Una pelle sola (`pelleFusa`, forma in `formaZampa`): palmo cicciotto, tre dita corte, pollicione, cuscinetti rosa grandi, unghiette (nel pugno rientrano). Le forme restano quelle di `MANI`, quindi tutti i gesti valgono ancora. Quando indica, l'indice si allunga. Piedi uguali: pelle sola con la caviglia, dita grosse, unghiette, cuscinetti sotto. Gomiti e spalle tondi.
  - **Foulard**: un telo solo che esce dal collo, gira e cade a punta, con poche pieghe larghe e l'orlo; nodo al centro della nuca con due lembi. Non fare pieghe fitte e regolari: da lontano sembrano strisce.
  - **Sfacciato [PROPOSTA]**: facce `sfacciato` `arrogante` `sprezzante` `compiaciuto` `annoiato` `provoca` `te l'avevo detto` `finto tonto` `sfida`; pose `unghie` `mento` `io` `applauso` `occhio` `orologio` `orecchio` `inchino` `bacio` `nega` `snobba` `sghignazza` `ciuffo`. Quelle che si fanno una volta sola (`mento` `occhio` `inchino` `bacio`) vogliono `{ da: 1 }`. Anche commosso, tenero, goloso e assonnato tengono il sorriso storto.
  - **`E.filaViva`** al posto di `E.fila` **[PROPOSTA]**: gli occhi partono per primi, poi testa, busto, braccio e per ultima la zampa; coda e orecchie arrivano dopo. Carica prima del gesto, sbatte le palpebre mentre cambia, la zampa gira davanti al corpo.
- **Sedicesima prova, 29/12, SCARTATA: basette grandi** (`basette_16.png`, `basette_facce_16.png`). Andrei: "sono enormi e allargano troppo la faccia", "lo fa sembrare un grande lupo e non è più carino", "troppo appuntite", "sproporzionate in confronto alla faccia". Quelle di prima vanno bene, "però dovevamo migliorarlo".
- **Diciassettesima prova, 29/12: basette, la via di mezzo. Andrei: si lavora sulla B, le `corte`** ("lavoriamo sulla c", corretto subito in "sulla b scusa"). Voleva "delle prove diverse" fra quelle di prima e quelle grandi; se non convincono si tengono quelle di prima. Restano validi i suoi desideri: più verso l'alto che verso il basso, più vive, che partano un po' prima verso il muso e che facciano parte della faccia. Tre prove: `basette_17.png`, `basette_facce_17.png`; clip muta di 10 s: scena `basette`.
  - Erano `ritoccate` (le stesse di prima, punte morbide e un po' in su), `corte` (un ciuffo blu e due bianchi, piccoli) e `soffici` (tre blu e tre bianchi). Le due non scelte si ritrovano nel commit `4d9fa65`.
  - **Regola: la testa non si allarga.** Le punte stanno sotto `x = .350`.
  - **Forma**: ciuffi corti a triangolo, base larga, piatti, punta smussata. Nascono sotto la pelle della guancia ed escono piano: una pelle sola, nessuna riga e nessuna gobba. La riga fra blu e crema è quella della faccia, precisa, e poi scivola lungo il bordo del ciuffo: il bianco della guancia non cresce.
  - **Vita**: `basetteDi` (in `alex.js`) le muove con la faccia, lato per lato: il sorriso le spinge su, il ghigno alza di più quella dalla sua parte, la rabbia le alza e le arruffa, la tristezza le ammorbidisce. Al massimo 12 gradi su e giù e 6 in fuori (`SALE`, `APRE`). **`E.peloVivo(t, m, muovi)`** aggiunge il ritardo: quando la testa gira restano indietro e poi rimbalzano, prima la radice e poi la punta. Una scena può spingerle a mano con `p.bas = { su, fuori, apri, gonfia, S, D }`.
- **Diciottesima prova, 29/12, IN REVISIONE: la B rifinita e via l'aria stanca [PROPOSTA].** Andrei: "c'è un piccolo dettaglio sotto l'occhio che fa sembrare alex stanco proviamolo a togliere". `occhio_18.png`, `basette_18.png` (prima e adesso); clip muta: scena `basette`.
  - **Le `corte` sono le basette di Alex** (codice in `js/elementi/basette.js`, numeri in `BASETTE`). `E.alex({ basette: 'prima' })` rimette quelle della quindicesima prova: restano di riserva finché Andrei non approva.
  - **Rifinite**: dietro tre ciuffi scuri e morbidi (`dietro`) nei vuoti fra quelli davanti, mai dietro una punta bianca (sembrerebbe doppia); la nuca comincia più indietro, così le sue lame non spuntano fra blu e bianco; si muovono un poco di più. La testa resta sempre più stretta che con quelle di prima: 6% da `sicuro`, fra 2% e 9% nelle altre facce.
  - **Sotto l'occhio** l'aria stanca la facevano tre pezzi insieme: il cerchio in rilievo attorno all'occhio (tolto), la palpebra di sotto appoggiata con un bordo a V (rifatta: adesso `sotto` è la guancia che sale fino al bianco e prende la luce della pelle che copre, vedi `appoggio`), la fossetta della bocca quando il ghigno sale nel blu (`fos` in `scolpito`: lì sparisce, e la guancia che le fa posto è larga e bassa). È sparito anche il gradino fra blu e bianco nella risata.
  - Regola: sotto l'occhio niente cerchi, pieghe o solchi. La palpebra di sopra, bassa, è il suo sguardo sornione e resta.
  - Dubbi: la nuca da dietro ha ancora ciocche a lama, più dure delle basette; i ciuffi, visti proprio di punta da dietro, sembrano cornetti.
  - Facce, pose nuove e movimento proposti con la quindicesima prova si riprendono dopo, quando lo dice Andrei.
- **Diciannovesima prova, 29/12, PROVA: dieci secondi animati, "The Jacket" [PROPOSTA].** Andrei: "fammi piccola prova animata stile manifesto di 10 secondi con alex, inventa dialogo e voce e poi ripartiamo da qua". Film `alex_giacca` (`python3 -m manifesto.film alex_giacca`), in inglese, in piazza, di mattina: Alex fa il boss, arriva la Nonna e gli chiede dov'è la giacca.
  - È la prima volta di Alex sfumato dentro una scena vera, accanto a una persona di Manifesto: il montaggio adesso regge i film a 540x960 (`"ricco": 1`, spiegato in `GUIDA.md`). I film chiusi non cambiano.
  - **Voce di prova [PROPOSTA]**: `voci/alex_prova.wav`, uomo sui quarant'anni, calda, un po' roca, sorniona; inventata con le parole, non è la copia di nessuno. "Capisci?" si registra dentro una frase italiana ("Eh, amico mio... capisci?") e si ritaglia: da solo, o in coda a una frase inglese, lo storpia. La voce definitiva la decide Giulio.
  - **Sguardo** (`"animato": 1`): partono gli occhi, poi la testa, poi il busto, con un battito di ciglia nel giro. Quando non parla la bocca resta quella della faccia.
  - Faccia rassegnata: `sorriso` a -0,85. Fra -0,25 e zero, quando parla sembra che sorrida.
- **Ventesima prova, 29/12, IN REVISIONE: labbro di sotto e orecchie [PROPOSTA].** Andrei: "prima di fare altre [facce] dobbiamo correggere il labbro che si vede sotto la bocca, è troppo visibile ok che dà profondità però lo fa sembrare meno carino", e "farei di poco le orecchie più grandi". `labbro_orecchie_20.png` (prima e adesso), `facce_20.png` (tutte le 39 facce), clip `alex_giacca` rifatta.
  - **Bocca chiusa**: via il rigonfiamento e la piega sotto la riga. La profondità la dà un mento piccolo e tondo, più in basso, uguale anche quando parla.
  - **Bocca aperta**: il labbro è un filo rosa malva (materiale 18, `labbroR`), più fine verso gli angoli, in una curva sola: `cuore` toglie la punta in mezzo. I denti di sotto poggiano sul labbro. Riserva: `E.alex({ labbro: 'senza' })`. Nel modo classico resta scuro.
  - **Bocca triste** che parla: arco sopra e quasi dritta sotto (`arco`), non più una V rovesciata.
  - Quando fa la "O" la riga del sorriso si accorcia invece di diventare puntini.
  - **Orecchie** +9% (`KO`): rispetto alla testa poco più di quelle che andavano bene nell'undicesima prova, ben sotto quelle "troppo grandi" della decima.
  - Facce nuove: si riprendono dopo l'ok di Andrei su labbro e orecchie.
- **Voce in italiano, provini del 30/12, PROVA [PROPOSTA].** Andrei: "deve essere calda un po arrogante che ripeti il suo carattere", per "40 secondi senza lamentarsi". Quattro voci sulle battute vere: A velluto, B sfacciato, C roco, D boss (`voci/proposte/alex_it/`, `note.json` spiega come usarle). Video: `python3 -m manifesto.provini_alex` (`voci_alex.mp4`). Quella di "The Jacket" in italiano cambia troppo da una battuta all'altra: scartata.
  - Regia delle battute: "amused" o "arrogant" su una frase corta fa gridare la voce in alto; meglio "low", "calm", "quiet". Registrare almeno tre prese e controllare l'altezza.

Cosa c'è adesso (`manifesto/js/elementi/alex.js`):
- **Alex "ricco"** (`ricco: 1`): sfumato, coi materiali suoi (`RICCO` in `colori.py`) a 540x960. Senza, resta nel modo classico a pochi toni: i film usano ancora quello.
- **Testa**: cranio a cuneo con la nuca corta e un poco squadrata (`dQ`: un uovo con gli angoli tondi), ciocche blu sulla nuca, muso che si stacca dalla guancia (`MUSO`), occhi dentro le orbite (`OCCHI`), muso lungo e all'insù, orecchie piccole.
- **Basette** (`basette.js`, vedi diciassettesima e diciottesima prova): tre ciuffi scolpiti con la guancia e tre scuri dietro, vivi. **Nuca** (`falda`): una superficie sola che parte dalla pelle con la stessa pendenza e finisce a ciocche curve, sfalsate su due file, con fili leggeri; le punte si muovono appena con l'aria. Mai coni infilati nella testa: dove escono si vede la riga.
- **Occhi**: medi (rimpiccioliti nella dodicesima), quasi a filo della pelle, iride e luci grandi. **Sopracciglia** (`ARCO`): lunghe, sottili, a punta verso fuori; quando parla seguono la voce (`labialeAlex`).
- **Bocca** (imparata dai video di Andrei): la riga del sorriso (`larga`) resta ferma sulla guancia e **si apre solo il mezzo** (`apre`): stretta per la O, larga per la A. Il mento quasi non si muove. Quattro canini, dentini in mezzo, buio ai lati, labbro di sotto sottile e rosa (ventesima prova). A denti stretti le due file si toccano (`grata`).
- **Ritmo del parlato** (scena `parla` in `scene/alex.js`): apre in 4-5 fotogrammi, tiene, passa da una forma all'altra senza chiudere sempre; testa e sopracciglia seguono.
- **Voce vera** (scena `voce`): pezzi di Columbus v2 con la voce approvata; la bocca letta da quei pezzi sta in `voci/alex_parla.json`, fatta con lo stesso metodo di `voce_studio.py` (`parole` e `bocca`). `labialeAlex` è tarato su questa: chiude su M, B e P, fa la O, si allarga sulla I.
- La griglia della testa deve avere **sempre lo stesso numero di punti**, se no il fotogramma si rompe.
- Passaggi fra i gesti: `uq` fa fare la strada al braccio, senza scatti. `E.filaViva` li rende sfalsati (occhi, testa, busto, braccio, zampa).
- **Zampe e piedi** (`pelleFusa`): una pelle sola ricalcolata a ogni fotogramma, tre dita corte e il pollicione, cuscinetti e unghiette; stesse forme delle mani delle persone. **Foulard** (`telo`): un telo solo con poche pieghe.

Da sistemare:
1. Di profilo la "O" e la "U" quasi non si vedono: si apre solo il davanti del muso.
2. Lingua piatta; la riga del sorriso sparisce un po' di colpo quando fa la "O"; di fronte la riga del sorriso si assottiglia vicino agli angoli.
3. Corpo: mancano ciuffetti di pelo su gomiti e polsi (liscio); di profilo l'anca fa ancora una piccola gobba.
4. Camminata da rivedere con `filaViva`. "Che vuoi": la zampa si legge come un saluto.
5. Nel modo classico i denti stretti ora si leggono, tranne "determinato" che resta sottile.
6. Alex "ricco" accanto alle persone di Manifesto è più dettagliato di loro: nella diciannovesima prova stanno bene insieme, ma si vede che lui ha più sfumature. Il montaggio a 540x960 c'è.
7. Valigia: la presa (`prese.js`, comune a tutti) la tiene dalle ruote invece che dal manico. Da correggere controllando che i film chiusi restino identici.
8. La voce nuova di Alex arriverà dopo (decisione di Giulio): allora si rifà la lettura della bocca.

## Rischi e complicazioni
| | Rischio | Quanto pesa | Cosa si è fatto | Com'è oggi |
|---|---|---|---|---|
| 1 | **Non sembra più lui.** È già successo: il lupo 3D chiuso il 10/12 era leggibile, ma era "un altro lupo" | alto | Forme prese dalle tre viste approvate: testa larga, occhi, sopracciglia, ghigno, ciuffi, pancia, foulard, coda | somiglia molto; decide l'occhio di Giulio |
| 2 | **Facce rigide.** Nel vecchio 3D occhi e bocca erano figurine appoggiate sulla testa | alto | Il viso è una pelle sola che si deforma: mandibola, denti, lingua, palpebre, sopracciglia una per una, guance, orecchie | 15 facce, si passa dall'una all'altra senza scatti |
| 3 | **Il muso copre la bocca** di fronte, e di tre quarti copre l'occhio lontano | medio | Muso corto di fronte, bocca disegnata dalla curva vera del labbro | di fronte bene; **a tre quarti stretti l'occhio lontano quasi sparisce**: angolo migliore 0-30 gradi |
| 4 | **Blu su blu.** Pelo indaco contro sfondo Navy e azzurro | medio | Colori del pelo suoi, presi dalla Bibbia (2.4), un filo più spenti; bordo scuro suo | si stacca di giorno, di notte e al buio |
| 5 | **Due stili di colore.** Manifesto ha pochi colori, Alex ne porta di nuovi (indaco, crema) | medio | Solo Alex li usa; foulard e iride usano il rosso e il verde di Manifesto | [PROPOSTA] da approvare |
| 6 | **Zampe**: senza pollice i gesti si leggevano peggio che con una mano | medio | Dal 28/12 tre dita e il pollice, con le stesse forme delle mani delle persone; il dito che indica si allunga un poco | indicare, salutare, brindare e tenere oggetti bene; "che vuoi" da rivedere in movimento; **le braccia corte non arrivano alla bocca**: quando beve abbassa la testa, meglio stringere e staccare |
| 7 | **Proporzioni**: testa enorme, 2 m con le orecchie. Accanto agli altri il muso invade | medio | Inquadrature tarate su di lui; con lui le persone stanno più distanti (circa 1,1 m) | ok; i segni `sinistra` e `destra` dei luoghi sono troppo vicini per Alex |
| 8 | **Due Alex in giro** finché V3 e Manifesto convivono | medio | Finché è test non si pubblica nulla | decisione di Giulio, più avanti |
| 9 | **Vestiti e accessori** (Colombo, occhiali da sole) non passano da soli dal 2D | basso | Da rifare in 3D uno per uno, quando servono | non fatti |
| 10 | **Voce nuova**: la bocca va tarata sulla voce vera | basso | La bocca apre, si allarga e si stringe già come quella degli altri attori | da provare con la voce nuova |

## Chi è (dalla sua scheda, non cambia)
Boss buono, furbo, arrogante solo su cibo e tradizioni; poi qualcuno lo sgonfia. Tenero con nonna e dolci. Prende in giro le abitudini, non le persone.
Lento, gesti piccoli, si sistema il foulard, pausa e sguardo in camera. Chiude con "Capisci?" a bassa voce e occhiolino.
Mai: urla, saltelli, caricatura, "mamma mia".

## Colori
Pelo `10142C 1A2244 263160 35447C 495B98 6C7FBE A9B8E6`, crema `3A3140 6A5A62 9A8A86 C4B2A4 E0D0BE F0E6D6 FCF4E6`: `MANTO` in `colori.py`.
Il pelo parte dai toni della Bibbia, con i chiari un po' più spenti perché le luci di Manifesto sono forti. Foulard Tomato, iride Green.

## Come si usa
Nella regia è un attore come gli altri: `"alex": {"dove": [-0.6, 1.0, 60], "faccia": "sicuro"}`. Ha facce e gesti suoi (elenco in `NOMI.md`), e capisce anche quelli delle persone.
- `foulard` e `capisci` vanno fatti partire da zero: `["04", "capisci", {"da": 1}]`. L'occhiolino arriva un secondo dopo.
- In coppia: circa 1,1 m di distanza, posizioni scritte a mano. Viso fra 0 e 30 gradi dalla camera.
- Se cammina, la camera lo segue con `"segue": true` nel piano.
- Codice: `js/elementi/alex.js` (corpo, viso, facce, gesti). Prove veloci: `scene/alex.js`, fogli `python3 -m manifesto.fogli alex alex_facce`.
