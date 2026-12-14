# COSTRUIRE LUOGHI, PALAZZI E STRUTTURE (metodo di lavoro)

Scritta il 15/12/2026 su richiesta di Giulio ("salva tutto così che per le prossime volte sai già come comportarti"),
dopo i luoghi del video "The history of pizza" (pizzeria, Gaeta 997, vicolo del Settecento, piazza del Plebiscito
1889). Vale per ogni nuovo ambiente 3D. Se contraddice la Bibbia, vince la Bibbia.

Codice di riferimento: `world/places/storia_pizza.js` (esempio completo) e `world/lib/architettura.js` (ricette
riusabili: texture e pezzi). Prove: `output/storia_pizza/mondo/01..04_*.png`.

## 1. Il metodo (da Santa Lucia)
- **Un mondo unico** per video: ogni luogo è una "zona" lontana dalle altre (es. x = ±400, z = +400), la nebbia
  nasconde le altre, la camera salta con gli stacchi. Dal mondo di Santa Lucia si prende il **metodo**, non le cose:
  tutto deve essere a tema del video (anche le parole-effetto).
- **Luoghi veri**: le scene accadono dove le racconta il testo. Prima di costruire: foto di Giulio in
  `reference/<video>/foto/`, capire **cosa sono** (luogo, epoca, date con due fonti) e scriverlo nelle note.
  Controllare l'epoca (es. la basilica del 1816-1846 c'era nel 1889) e cosa si vede davvero da lì (dal Plebiscito il
  Vesuvio non si vede: non si mette).
- Dalle foto si prendono forme, colori e atmosfera; **mai** volti, marchi, scritte, striscioni, murales.

## 2. Gerarchia del dettaglio (la regola di Giulio)
1. **Protagonisti della scena** (quello che lo spettatore deve riconoscere): dettagliati e accurati, a pezzi veri.
   Esempio basilica: scalinata a gradoni; colonne con base, fusto scanalato, capitello a volute, abaco; trabeazione a
   tre fasce + fregio + dentelli + gocciolatoio; frontone con timpano incassato, cornici inclinate in rilievo, scudo
   senza lettere, tre statue in cima; fondo del portico con portone a formelle e nicchie con statue; cupola a spicchi
   di piombo, gradoni alla base, tamburo con lesene e finestrelle, lanterna a colonnine, croce.
2. **Contorno** (palazzi, colonnati): ricchi ma ripetibili. Palazzo: intonaco con texture, piano terra a bugnato
   con botteghe, marcapiani, finestre con cornice e timpanetto, persiane, balconcini di ferro, cornicione.
3. **Sfondo lontano**: masse semplici col colore giusto.
- **Se una cosa difficile non si legge, si semplifica o si sostituisce** con qualcosa di chiaro: la pianta della
  pizzeria è diventata un quadro col Vesuvio; il Vesuvio in fondo al vicolo è stato tolto; le statue equestri si
  tengono da lontano, niente primi piani.

## 3. Muri e superfici: mai piatti
- **Sempre una texture**, mai un colore pieno su una superficie grande:
  - libreria `assets/materials/`: travertino, marmo, tufo, mattoni, cotto, intonaco_bianco/giallo/ocra/rosa,
    lastricato, sampietrini, pietra_a_vista, maiolica, parquet. Si tingono con `color` (es. travertino tinto
    `#fbf6ee` = marmo chiaro, `#d4ccc4` = pietra grigia).
  - texture in pixel di `world/lib/architettura.js` (`TX`): scanalature, piombo (cupole), bugnato, fregio dorico,
    balaustra, basoli a ventaglio, basoli di sbieco, mosaico.
- **Rilievo vero**: cornici, lesene, marcapiani, dentelli sono piccoli box che sporgono di 10-40 cm. Con la luce
  radente fanno ombra e danno profondità. Sui box grandi usare `worldUV(geo, tile)` (piastrella in metri).
- Le parti "vuote" (fondo di portici, porte, arcate) non nere piene: pietra più scura con porte e finestre dentro.
  Il nero vero non si usa: buio = `#2a2226`.

## 4. Colori e luce
- Giulio vuole toni **caldi e accesi** ("troppo scuro" a Gaeta). Pareti ocra, arancio, rosa, crema; persiane
  verdi; tetti chiari; mare turchese. Riferimento: il porto di Palos del ramo Colombo.
- **Il cielo comanda la luce** (`styles/lights.json`); per ogni luogo si ritocca con `lightTweak` nello spec. Valori
  provati:
  - alba calda (Gaeta, dal ramo Colombo): `{"elev":26,"front":0.8,"sun":"#ffdcb8","sun_i":4.4,"hemi_sky":"#c4c8ec","hemi_i":1.4}`
  - giorno nel vicolo: `{"elev":48,"front":0.5,"sun":"#ffe4c0","sun_i":4.0,"hemi_sky":"#d8d0f0","hemi_ground":"#e0a070","hemi_i":1.9,"fill":0.7,"fill_col":"#ffd8b0"}`
  - tramonto in piazza: `{"elev":18,"sun":"#ffa050","sun_i":4.2,"hemi_sky":"#d0a0c0","hemi_ground":"#c07048","hemi_i":1.7,"front":0.6,"fill":1.0}`
- I **grigi virano al viola/blu** sotto il cielo: pietre e basoli chiari (rampa `grigi` 0.72-0.78), rocce grigio
  chiaro con tanta macchia verde (non grigio-viola piatto).
- Sole basso = ombre lunghe: un edificio alle spalle della camera che copre la piazza si mette `castShadow = false`.
- Vegetazione: pini a ombrello, macchia, ginestre gialle. **Mai** cipressi a cono appuntito, alberi slavati.

## 5. Errori già trovati (controllare sempre)
- Pezzi sulla facciata col segno sbagliato: finestre e portoni **dentro** il muro (x = bordo - 0,03, non + 0,03).
- Normale sbagliata in un arco di colonnato: il muro di fondo finiva **davanti** alle colonne.
- Camera dentro un edificio (inquadratura tutta di un colore).
- Ringhiere fatte con un box pieno = blocchi blu: si fanno corrimano + sbarre sottili.
- Pizze che sembrano crostate: colore impasto e poche bruciature.

## 6. Come si prova
- Uno spec di prova (esempi salvati in `tools/prove_luoghi/`: pz, gaeta, vic, pleb) con 3 inquadrature: **largo** (eye a 1,6 m), **dettaglio**, **dall'alto**.
  `python3 -m tests.still_world <spec>.json 0.5,1.5,2.5 output/<video>/mondo/NN_<luogo>.png`
- Guardare il foglio, correggere, rifare; poi commit `PROVA` e mandare il PNG a Giulio con poche righe.
- Niente scritte in scena (frontoni lisci, insegne vuote), niente marchi, niente volti riconoscibili.

## 7. Personaggi nei luoghi
- Comparse e figure semplici (es. il **parcheggiatore abusivo**): NPC classici da `characters/npc_base.py`, senza
  braccia e gambe, molto semplici (Giulio 15/12).
- Alex in costume: capi disegnati sopra il disegno approvato (`characters/alex_accessori.py`,
  `characters/alex_pizzaiolo.py`), mai modificando `alex.py`.
