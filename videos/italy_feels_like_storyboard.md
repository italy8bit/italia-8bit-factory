# HOW ITALY MUST FEEL LIKE: storyboard e prompt delle scene

Stile: Code Render Spec di 8BIT ITALY (pixel art 16-bit, dithering Bayer, contorni scuri,
palette calda terracotta/oro/corallo/blu mediterraneo, tre piani veri, niente testo nelle scene).
Luce: sempre alba, tramonto oppure ora blu con lampioni accesi. Mai luce piatta di mezzogiorno.

## 1. Cosa prendiamo dal video di riferimento (solo tempi e struttura)
- Durata 9,4 s, verticale, montaggio a cartoline.
- 0-2 s: raffica di 6-8 inquadrature brevissime (circa 0,3 s l'una).
- 2-9 s: inquadrature regolari da circa 0,55-0,6 s.
- Alcune inquadrature tornano due volte (in quel video il furgone, il koala, il surf).
- La frase "how australia must feel like..." in piccolo nel primo terzo, solo nei primi 2-3 secondi.
- L'ultima inquadratura è la prima: il video gira in loop.
- Ogni cartolina ha un movimento minimo (camera lenta) e piccole animazioni di vita.

## 2. Adattamento: tagli a tempo della canzone
- Canzone scelta dall'utente (aggiunta poi nell'app social). Il riferimento misurato va a **104 BPM**:
  1 battuta = 0,577 s = 17,3 fotogrammi. Se la canzone ha un altro BPM basta cambiare `"bpm"` nel JSON.
- Le scene si scrivono in battute (`"beats"`); il motore aggancia ogni taglio al fotogramma più vicino
  alla battuta vera (errore massimo ±16 ms, mezzo fotogramma), senza deriva.
- Raffica iniziale: 6 inquadrature da mezza battuta (0,29 s) = 3 battute.
- Corpo: 15 inquadrature da 1 battuta (0,58 s) = 15 battute.
- Chiusura: 2 battute (1,15 s), identica alla prima inquadratura, per il loop.
- Totale 20 battute = 11,5 s, 22 inquadrature (circa 13-16 luoghi, il resto ripetizioni con un'altra camera).
- Ogni inquadratura: micro-dolly o parallasse laterale (mai ferma), 2-3 animazioni di vita.
- Grafica: solo la frase in alto + firma @8bititaly. Niente HUD, banner o badge.
- Audio dell'MP4: due versioni. Quella da pubblicare è muta (la canzone la aggiunge l'utente nell'app);
  quella di controllo ha un clic su ogni battuta (`"audio": "click"`) per verificare i tagli.
- In pubblicazione: scegliere l'inizio del pezzo di canzone su un colpo forte (battere). Se l'attacco
  cade in mezzo, si sposta tutto il montaggio con `"beat_offset"` (secondi).

## 3. Scenari proposti (scegline 12-14)
Ogni scena ha: luogo, momento di vita, luce, i tre piani, le animazioni e la camera.
I mezzi e gli oggetti sono disegni originali "in stile anni '60", senza loghi né marchi.

### A. Città e vita di strada
**A1. Scooter nei vicoli di Roma (Trastevere), tramonto** ⭐
- Vita: coppia su uno scooter azzurro anni '60, lei con il foulard. Passano tra tavolini all'aperto, una utilitaria gialla parcheggiata e panni stesi tra i balconi.
- Luce: sole basso in fondo al vicolo, controluce dorato, edera sui muri ocra.
- Piani: sfondo con cupola e cielo arancio; piano medio con il vicolo, i tavolini e i camerieri; primo piano con vasi di gerani e una lanterna.
- Animazioni: lo scooter attraversa da sinistra a destra, la tovaglia si muove, un piccione si alza in volo.
- Camera: carrellata laterale veloce che segue lo scooter, con parallasse forte.

**A2. Scooter davanti al Colosseo, alba**
- Vita: lo stesso scooter passa davanti agli archi, insieme a un tram arancione e a un ciclista.
- Luce: alba rosa e oro, archi illuminati da dentro dal sole radente.
- Animazioni: rondini in stormo, lampioni che si spengono.
- Camera: dolly lento in avanti.

**A3. Napoli, vicolo dei Quartieri, tramonto** ⭐
- Vita: una nonna cala il paniere dal balcone, i bambini giocano a pallone, i panni sono stesi.
- Sfondo: il Vesuvio rosa in fondo al vicolo.
- Animazioni: il paniere scende, il pallone rimbalza, i panni ondeggiano.
- Camera: tilt dall'alto (balcone) verso il basso (strada).

**A4. Piazza Navona all'ora blu**
- Vita: un artista di strada, una coppia con il gelato, un cameriere con il vassoio.
- Luce: cielo blu profondo, lampioni caldi, la fontana illuminata.
- Animazioni: l'acqua della fontana, le bolle di sapone del giocoliere.

**A5. Aperitivo sui Navigli a Milano, tramonto**
- Vita: brindisi con calici arancioni su un tavolino sul canale, biciclette che passano.
- Animazioni: il riflesso del sole che tremola nell'acqua, scintille sul brindisi.

**A6. Mercato di Campo de' Fiori, alba**
- Vita: banchi di frutta, fiori e ceste di limoni; un venditore alza la tenda.
- Animazioni: piccioni, una cassetta di arance che rotola.

### B. Costa e mare
**B1. Positano, tramonto** ⭐ (inquadratura di apertura e di chiusura)
- Vita: case colorate a cascata, spiaggia con ombrelloni arancioni, una barca di legno che entra.
- Primo piano: un pergolato di limoni con una terrazza.
- Animazioni: la scia della barca, le onde sulla riva, i gabbiani.
- Camera: dolly lento verso il mare.

**B2. Costiera Amalfitana, strada a tornanti, tramonto**
- Vita: un autobus blu e lo scooter in curva, il mare dorato sotto lo strapiombo.
- Animazioni: i mezzi che curvano, il luccichio del mare.

**B3. Cinque Terre (Manarola), ora blu**
- Vita: case pastello illuminate, barche tirate in secca sulla rampa, un treno regionale che sbuca dalla galleria.
- Animazioni: le finestre che si accendono una a una, il treno.

**B4. Polignano a Mare, tramonto** ⭐ (il nostro "surf")
- Vita: un tuffatore salta dalla scogliera, la gente applaude dalla terrazza.
- Animazioni: il volo del tuffatore, lo spruzzo, le onde.
- Camera: tilt che segue il tuffo.

**B5. Sardegna, cala turchese, alba**
- Vita: una barca a vela all'ancora, l'acqua cristallina.
- Variante "sott'acqua" (come la tartaruga del riferimento): fondale con polpo, castagnole e posidonia, raggi di luce dorati.

**B6. Lago di Como (Varenna), tramonto**
- Vita: un motoscafo d'epoca in legno scivola sull'acqua con la scia dorata, ville con glicine.
- Animazioni: la scia, i riflessi, il glicine mosso dal vento.

### C. Paesaggi e natura
**C1. Val d'Orcia, alba con la nebbia** ⭐
- Vita: una strada bianca a zig-zag con i cipressi, un casale in cima, un'utilitaria d'epoca che sale lenta.
- Animazioni: la nebbia che scorre nella valle, la polvere dietro l'auto.

**C2. Dolomiti, enrosadira al tramonto** ⭐ (come il trekking del riferimento)
- Vita: escursionisti di spalle su un sentiero di cresta, le pareti che diventano rosa.
- Animazioni: i passi, le nuvole basse, un'aquila.

**C3. Sicilia, Taormina con l'Etna, tramonto**
- Vita: il teatro greco in primo piano, l'Etna che fuma in fondo, il mare viola.
- Animazioni: il pennacchio dell'Etna, la luna che sorge.

**C4. Puglia, trulli di Alberobello, alba**
- Vita: un gatto sul muretto a secco, ulivi secolari, una signora che spazza la soglia.
- Animazioni: la coda del gatto, le foglie degli ulivi.

**C5. Langhe, vendemmia al tramonto**
- Vita: filari d'oro, cassette d'uva, un trattorino d'epoca.

### D. Icone (da usare come lampi nella raffica iniziale)
- **D1. Venezia, gondola sul Canal Grande all'alba** ⭐: nebbiolina rosa, il ponte in fondo, il remo che spinge.
- **D2. Firenze dal Piazzale, tramonto** ⭐: il Duomo e il fiume dorato, un ragazzo con la chitarra sui gradini.
- **D3. Pisa all'alba**: il turista che "regge" la torre.
- **D4. Matera all'ora blu**: i Sassi illuminati come un presepe.
- **D5. Fontana di Trevi all'alba, vuota**: una moneta che vola.

## 4. Sequenza proposta (104 BPM, 20 battute = 11,5 s, 22 inquadrature)
| # | battuta | tempo | durata | scena | camera |
|---|---|---|---|---|---|
| 1 | 0 | 0.00 s | 0.5 batt. | B1 Positano (con la frase) | dolly verso il mare |
| 2 | 0.5 | 0.29 s | 0.5 batt. | A1 scooter a Trastevere | carrellata laterale |
| 3 | 1 | 0.58 s | 0.5 batt. | D1 gondola a Venezia | parallasse lenta |
| 4 | 1.5 | 0.87 s | 0.5 batt. | C2 Dolomiti, escursionisti | dolly avanti |
| 5 | 2 | 1.15 s | 0.5 batt. | B4 tuffo a Polignano | tilt |
| 6 | 2.5 | 1.44 s | 0.5 batt. | D2 Firenze dal Piazzale | orbita |
| 7 | 3 | 1.73 s | 1 batt. | A3 Napoli, paniere | tilt giù |
| 8 | 4 | 2.31 s | 1 batt. | C1 Val d'Orcia nella nebbia | parallasse |
| 9 | 5 | 2.88 s | 1 batt. | A1 scooter (altra angolazione) | carrellata |
| 10 | 6 | 3.46 s | 1 batt. | B3 Manarola all'ora blu | dolly |
| 11 | 7 | 4.04 s | 1 batt. | A5 aperitivo e brindisi | dolly in |
| 12 | 8 | 4.62 s | 1 batt. | B6 lago di Como, motoscafo | parallasse |
| 13 | 9 | 5.19 s | 1 batt. | C3 Etna e Taormina | pull-back |
| 14 | 10 | 5.77 s | 1 batt. | B4 tuffo (lo spruzzo) | tilt |
| 15 | 11 | 6.35 s | 1 batt. | A2 Colosseo all'alba | dolly |
| 16 | 12 | 6.92 s | 1 batt. | B5 sott'acqua in Sardegna | deriva |
| 17 | 13 | 7.50 s | 1 batt. | C4 trulli e gatto | dolly |
| 18 | 14 | 8.08 s | 1 batt. | B2 tornanti in Costiera | carrellata |
| 19 | 15 | 8.65 s | 1 batt. | D1 gondola (seconda volta) | parallasse |
| 20 | 16 | 9.23 s | 1 batt. | A4 Navona all'ora blu | orbita |
| 21 | 17 | 9.81 s | 1 batt. | C2 Dolomiti in enrosadira | pull-back |
| 22 | 18 | 10.38 s | 2 batt. | B1 Positano, identica alla #1 | dolly, poi loop |

## 5. Note di produzione
- Scene uniche in questa sequenza: 16. Per restare veloci possiamo partire da 12 (le ⭐ più A2, A5, B3, C3).
- Una scena richiede 1-3 ore di disegno in codice. Le ripetizioni costano poco: stessa scena, camera diversa.
- La palette è la stessa per tutte. L'alba è più rosa e lilla, il tramonto più arancio e corallo, l'ora blu ha luci calde.
- Lo stesso scooter azzurro e la stessa coppia ricorrono in 2-3 scene: è il "filo" del video.
