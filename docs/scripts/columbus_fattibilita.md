# "Columbus, one of ours": valutazione di fattibilità (13/12/2026)

Stato: **IN REVISIONE**. Niente è ancora costruito. Prompt ricevuto da Giulio (scritto da ChatGPT, rielaborato dalla chat).
Controllato contro Bibbia v1.4, `docs/APPROVATI.md`, schede di Alex e NPC e codice.

## Verdetto
**Fattibile, ma è il video più grande finora.** Quasi tutto è da costruire: 5 ambienti nuovi, 3 navi, il costume di
Alex, i marinai, la luce di Alex di notte/alba e un cielo da tempesta. Degli asset approvati si riusano solo Alex,
la grafica (HUD, sottotitoli, firma), il sistema dei cieli e il motore. I due rischi tecnici più grossi sono
**il mare** (onde in movimento = rischio tremolio dei pixel) e **la palette fissa di 56 colori** su un video che va
dall'alba alla tempesta alla notte all'isola turchese.

## 1. Cosa non torna con la Bibbia (da sistemare nel prompt)
| # | Punto | Fatto / proposta |
|---|---|---|
| 1 | Il prompt dice "Bibbia v1.2"; quella attuale è la v1.4 | Fatto. Non cambia niente nella pratica |
| 2 | Nella scena 6 la camera "passa tra i marinai": gli NPC passerebbero davanti ad Alex | Fatto: vietato (2.16). [PROPOSTA] marinai solo dietro; in primo piano passano oggetti 3D (corde, barili), mai sul muso |
| 3 | Chi parla? Alex "è" Colombo ma racconta in terza persona ("Columbus... set sail") | Da decidere. [PROPOSTA] Alex è Alex vestito da Colombo e racconta lui la storia: la terza persona diventa una battuta ("Christopher Columbus... nice guy. Very handsome.") |
| 4 | Font: mancano **ñ** (Niña), **·** (nell'HUD) e **…** | Fatto, verificato nel codice. Si aggiungono le 3 lettere ai due font (lavoro piccolo) |
| 5 | Durata: 90 s, mai fatto (finora 28-30 s) | Fatto. Possibile; servono più ambienti, è proprio il caso "90 s" della Bibbia 6.3 |
| 6 | Titolo di lavoro "Columbus, one of ours" | Ipotesi: tono rivendicativo, può attirare commenti negativi. Il titolo di pubblicazione ("He sailed west...") va bene |
| 7 | "Capisci?" in italiano in un video inglese | Fatto: è la firma di Alex, già usata così in "Who is Alex Donghi?". Va bene |

## 2. Punti delicati del contenuto
- **I Lucayan (scena 9).** È la parte più delicata: popolo reale, storia dolorosa (dopo il 1492 fu quasi sterminato).
  Il testo è già neutro ("inhabited by the Lucayan people"). Il rischio è il **disegno**: con gli NPC (busto a uovo,
  niente braccia) si scivola facilmente nella caricatura o nello stereotipo.
  [PROPOSTA] li mostriamo **da lontano**: canoe sulla riva, fumo e capanne del villaggio, figure piccole e dignitose.
  Niente primi piani, niente "costumi". Alex non fa battute su di loro.
- **Colombo è controverso** (soprattutto negli USA). La battuta "a boss from Genoa" scherza sull'orgoglio italiano, va
  bene. Eviterei toni celebrativi tipo "scoprì l'America"; il testo attuale già non lo dice.
- **Fatti:** le 6 fonti vanno salvate in `docs/fonti/columbus.md` (regola 6.1). Nota storica utile: Colombo disse di
  aver visto una luce prima della Pinta (e si prese la ricompensa): "Well... I told you" ci sta a pennello.

## 3. Asset da costruire
| Asset | Esiste? | Difficoltà | Note |
|---|---|---|---|
| **Oceano aperto** (onde, primo piano d'acqua, tempesta, notte) | No (c'è solo la texture piatta `mare` del porto) | **Alta** | Onde periodiche per il loop. Il primo piano d'acqua del fotogramma 0 è il rischio tremolio n.1: va passato al test `jitter3d` prima di tutto |
| **3 navi** (Santa Maria nave grande, Pinta e Niña caravelle) | No | Alta | three.js in codice: scafo, alberi, vele curve che si gonfiano, corde. Le corde sottili a 360x640 tremolano: ne mettiamo poche e spesse. Una nave base + 2 varianti |
| **Ponte della Santa Maria** (scene 1, 6, 8) | No | Media | Assi, barili, timone, corde; serve anche di notte |
| **Porto di Palos 1492** | No (il porto ligure è approvato e non si tocca) | Media | Ambiente nuovo `porto_1492.js`: porto di fiume spagnolo, casse, molo di legno, niente moderno |
| **Mappa Atlantico** (Europa, Africa ovest, "Asia") | Solo Italia (`assets/geo/italia`) | Media | Servono dati del mondo (rilievo). [PROPOSTA] mostrare il mondo **come lo immaginava Colombo**: niente America, Asia "dietro l'angolo" |
| **Spiaggia di Guanahani** (palme, acqua turchese, alba) | No (`spiaggia.js` è italiana, con ombrelloni) | Media | Palme in codice (nuovo asset), sabbia chiara, canoe |
| **Cielo da tempesta** | No: la libreria ha solo alba, giorno, tramonto, notte | Media | Nuovo cielo nella libreria `assets/sky` (serve l'ok) |
| **Uccelli e ramo** (scena 7) | No | Bassa | Uccelli marini a pixel, un ramo che galleggia |
| **Font: ñ · …** | No | Bassa | Vedi sopra |
| **Musica 90 s** | No | Media | Chiptune nuova, con calo (scena 6-7) e ripartenza; deve chiudersi sull'attacco per il loop |
| **Seconda voce** (marinaio) | No | Bassa | Un'altra voce Kokoro, diversa da quella di Alex |

## 4. Alex
- **Costume di Colombo: il lavoro più delicato su Alex.** Il sistema dei vestiti non esiste ancora (Bibbia 2.11): oggi
  si sa solo mettere accessori sopra il disegno (occhiali, spritz) e c'è una vecchia prova del legionario che nascondeva
  le orecchie (vietato: cambia la testa). Il costume deve funzionare in **tutte le viste** usate (davanti, 3/4,
  profilo, dietro) e seguire le animazioni.
  [PROPOSTA] costume **minimo**, con la stessa tecnica degli occhiali: mantello scuro (bordeaux o marrone, non blu,
  se no si confonde col pelo), berretto morbido **tra le orecchie**, cintura. **Il foulard rosso resta** (è il suo
  segno). Prima un foglio PNG con le viste per il tuo ok.
- **Luce di notte e all'alba: da costruire.** Oggi Alex ha i colori "di giorno" e non passa dal grade: nella scena 8
  (notte) sembrerebbe incollato. Serve una tinta di scena sopra i suoi colori (luce fredda di luna, bordo caldo
  all'alba) senza cambiare il disegno. È nella lista "da fare" della Bibbia; serve il tuo ok perché tocca l'aspetto.
- **Cosa manca:** camminata frontale e giro fluido. Il prompt lo sa già. Il giro si fa a stacchi di vista (è la
  regola). Sulla spiaggia può camminare di profilo (c'è).
- **Mantello e vento:** "foulard al vento" (scena 1) è un movimento nuovo del foulard; fattibile, piccolo.

## 5. NPC: 2D o 3D?
- Oggi la regola è: NPC 2D, senza braccia e gambe, da `npc_base` (approvati il 7/12).
- **Mio consiglio: per questo video restare 2D.** Un NPC 3D è un cambio grosso della Bibbia (2.16), andrebbe provato
  a parte su tutti gli ambienti, e accanto ad Alex 2.5D rischia di sembrare di un altro gioco. Si può valutare dopo,
  con calma, su un video più piccolo.
- **Marinai 2D da fare:** 3-4 varianti da `npc_base` (uomo e nonno): berretto di lana, camicia larga, fascia in vita,
  barba. Senza braccia il marinaio "si sporge" e "scivola" bene (fluttuano già).
- **Lucayan:** vedi punto 2 (da lontano, con rispetto).

## 6. Rischi tecnici
1. **Palette fissa di 56 colori** su alba + tempesta + notte + turchese: ogni scena avrà pochi colori, con bande.
   [PROPOSTA] prima di tutto un **foglio di prova** con i 5 ambienti in una sola palette (il prompt lo chiede già).
   Se non regge, una possibile eccezione: palette per gruppi di scene (inizio e fine uguali, così il loop resta).
2. **Tremolio di mare, onde e corde**: si prova su una scena di 3 s prima di costruire il resto.
3. **Loop**: buona idea (fotogramma 0 = acqua all'alba, l'ultimo scende sull'acqua). Il mare deve essere identico:
   onde periodiche e stessa luce. Fattibile.
4. **Tempo di lavoro**: è circa 3-4 volte "Who is Alex Donghi?". Il render in sé va bene (circa 5 s di calcolo per
   secondo di video, quindi 7-10 minuti).

## 7. Reference di Giulio
Le 6 immagini (porto tropicale al tramonto, isola con palme, nave nella tempesta, sloop low poly, porto medievale,
città portuale dall'alto) vanno bene **come atmosfera**: colori, luce, composizione. Alcune vengono da giochi protetti
(per esempio Sea of Thieves): non si copiano forme o design (Bibbia 4.4 e 13.2). Le salvo in
`reference/columbus/` (JPG, qualità 88) con una `NOTE.md`.

## 8. Ordine di lavoro proposto
1. Tu decidi i punti aperti (sotto).
2. **Prove di rischio** (PNG/MP4 brevi): mare + nave all'alba (3 s, test tremolio); foglio palette con 5 ambienti.
3. **Foglio del costume** di Alex (PNG, tutte le viste) + prova luce notte/alba.
4. Marinai (foglio NPC).
5. Ambienti: porto Palos, mappa, spiaggia; cielo tempesta.
6. Storyboard (`tools/storyboard.py`) -> proof -> tuo ok -> render -> QA.

## Decisioni aperte per Giulio
1. Chi parla: Alex che racconta "da Alex" vestito da Colombo? (consiglio: sì)
2. NPC: restiamo 2D per questo video? (consiglio: sì)
3. Costume minimo (mantello, berretto tra le orecchie, cintura, foulard che resta)?
4. Lucayan da lontano (villaggio, canoe), senza primi piani?
5. Mappa "come la vedeva Colombo" (senza America)?
6. Voce di Alex: la stessa di "Who is Alex Donghi?" (Kokoro `am_michael`)? Musica chiptune in codice?
7. Posso partire dalle prove di rischio (mare + palette)?

## Risposte di Giulio (13/12/2026)
1. Alex racconta da Alex vestito da Colombo: sì. 2. NPC: 2D (in attesa di conferma esplicita). 3. Costume minimo: sì.
4-5. Da spiegare meglio (Lucayan "da lontano", mappa "senza America"). 6. Voce `am_michael`: sì; per ora **muto**.
Partiti con la prova del mare e degli ambienti: solo fotogrammi fermi, niente animazioni lunghe (risparmio).

## 14/12/2026
Giulio: NPC 2D ok; Lucayan da lontano ok; mappa "come la vedeva Colombo" (senza America) ok. Nuove reference in `reference/columbus/` (7-17).
Fatto: luce del riflesso del sole corretta, sabbia chiara, palme nuove (tronco ad anelli, foglie larghe), cielo `tempesta`
(nuvole fitte, lampo con fulmine una volta per periodo, luce `tempesta` in `styles/lights.json`), prova delle onde 3 s muta
(`videos/columbus_prova_onde.json`). Tempo di render: circa 50 s di calcolo per 1 s di video (90 s = circa 75 minuti).

## 14/12/2026 (2)
Giulio: croci rosse sulle vele sì. Fatto: croce rossa "patente" sulle vele grandi e sulla latina (`world/lib/nave.js`);
porto di Palos 1492 dentro l'oceano (`spec.porto`, acqua calma `spec.calm`): banchina di pietra, molo, casse, gru, barche,
case bianche, chiesa col campanile, pini; mappa del 1492 `world/places/mappa_1492.js` (dati Natural Earth, dominio pubblico,
`assets/geo/mondo/mondo_1492.json`): Europa e Africa vere, niente America, Asia spostata a ovest dell'Atlantico, rose dei
venti da portolano, rotta tratteggiata, spilli su Genova, Palos e arrivo, tre navi in miniatura.
Mappa sistemata (mare piatto con archetti d'onda, niente quadretti; confine del deserto mosso). Costume di Colombo in
`characters/alex_costumi.py` (strati tra i pezzi di Alex, forme ricavate dalle sagome vere): foglio `output/columbus/02_costume_colombo.png`.
