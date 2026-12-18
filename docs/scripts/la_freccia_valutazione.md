# "La freccia, questa sconosciuta": valutazione del prompt (17/12/2026, PROVA)

Prompt e 2 fogli di storyboard scritti con GPT, portati da Giulio. Controllo contro la Bibbia v1.7.
I fogli di GPT valgono **solo per le inquadrature**: aspetto, colori e personaggi sono i nostri (V3, Alex blu,
Spicchio fetta di pizza). Prompt originale: allegato di Giulio del 17/12 (non nel repo).

## 1. Fatti verificati (contati sul testo)
- 22 battute, **231 parole**. In italiano si parla a circa 2,5-2,8 parole al secondo: solo la voce dura
  **circa 83-92 s**, senza contare le pause comiche che il prompt chiede.
- Quindi **65-75 s non bastano**: il copione intero sta bene in **90 s** (formato della Bibbia).
- Il prompt non è nel formato della sezione 18: mancano lingua/formato/durata esatta, musica, loop, open loop,
  pubblicazione, orario/cielo.

## 2. Contrasti con la Bibbia (servono decisioni di Giulio)
| # | Problema | Regola | Proposta |
|---|---|---|---|
| A | Durata 65-75 s | 30 / 60 / 90 s | **[PROPOSTA]** 90 s, copione intatto (per 60 s bisognerebbe tagliare circa un terzo delle battute) |
| B | 3 volte "cazzo" | Parolacce ammesse solo nell'eccezione "Who is Alex" | **[PROPOSTA]** eccezione per questo video: audio intero, scritte con `∗` (es. "c∗∗∗o"). Oppure togliere |
| C | Manca "Capisci?" in chiusura | Alex chiude con "Capisci?" + occhiolino; il prompt vieta di aggiungere battute | Decidi tu: (1) aggiungo "Capisci?" dopo l'ultima frase; (2) eccezione: solo occhiolino |
| D | Loop non previsto | Loop obbligatorio nei verticali brevi | **[PROPOSTA]** finale = inizio: primo piano di Alex in auto, stessa inquadratura; l'occhiolino finisce sulla posa d'apertura e la prima frase riparte |
| E | Open loop assente | Dopamine Loop: hook, curiosità, payoff, open loop | **[PROPOSTA]** l'open loop è il loop stesso ("dove state andando?" -> "Io non ce la faccio più"); niente battute nuove |
| F | Voce italiana | Voce approvata di Alex `am_michael` è inglese | Kokoro ha solo `im_nicola` (uomo) e `if_sara` (donna) in italiano. **[PROPOSTA]** Alex `im_nicola`, Spicchio `if_sara`: provino prima |
| G | Spicchio nei fogli GPT è un pulcino giallo | Il nostro Spicchio è la fetta di pizza (`characters/spicchio.py`) | Si usa la fetta. Dove sta? **[PROPOSTA]** solo nel cerchio parlante rosso (il prompt dice "fuori campo" e "nel fumetto"); in alternativa seduto sul sedile accanto |
| H | SUV del foglio 5 con griglia a 7 feritoie | Niente design copiati né marchi | SUV nero inventato (griglia nostra, niente stemmi), targa "8BITITALY" come in Top 10 |
| I | Banconota da 10 € | Niente grafiche di terzi | **[PROPOSTA]** banconota stilizzata (rosso-arancio, grande "10", niente disegni BCE copiati) |
| J | "Chi vuol essere milionario?" | Marchi: niente loghi | Solo a voce, nessuna grafica del programma: va bene (ipotesi, nessuna norma della Bibbia lo vieta) |
| K | Tono "SUV da ricchi" | Si prendono in giro le abitudini, non le persone | Va bene: la battuta è sull'abitudine (non mettere la freccia), non su una persona |
| L | IMPACT MODE | Solo se lo chiedi | Non c'è. Se lo vuoi, il candidato è "Vorrei solo sapere dove c∗∗∗o state andando" (ma non nell'ultimo fotogramma) |

## 3. Cosa abbiamo già
- Alex v4 con rig, espressioni, occhiolino, tic del foulard; zampe con rollio (`characters/lupo_mani.py`).
- Spicchio (codice + voce inglese `af_nicole`), cerchio parlante.
- Auto dei Top 10 (sprite 2D 3/4 frontale, targa 8BITITALY): utili come idea, ma qui le auto girano e si vedono
  da più lati, quindi servono in 3D.
- Paesello, vicolo, piazzetta (case per lo sfondo urbano), cieli e luci.

## 4. Cosa manca (lavoro nuovo, tutto in codice)
1. **Abitacolo 3D**: volante, leva delle frecce, cruscotto con spia verde, sedili, finestrino che si abbassa,
   vista dalla strada oltre il parabrezza. Nuovo ambiente: `world/places/auto.js`.
2. **Alex seduto alla guida**: oggi non esiste una posa seduta. Basta il busto (gambe nascoste dal cruscotto):
   zampe sul volante, sguardo sinistra/destra, indica, sventola.
3. **Zampa in primo piano** sulla leva (scena 2) e con la banconota (scena 5): disegno grande nuovo, stesse regole
   (niente pollice, 3 dita a fagiolo).
4. **Strada urbana e rotonda 3D** con aiuola, case attorno; vista dall'alto (drone che gira) e da dietro.
5. **2 auto 3D low poly**: utilitaria qualsiasi (rotonda) e **SUV nero esagerato** (cerchi enormi, vetri scuri).
6. **Frecce che lampeggiano** (luci 3D + spia) con il click-click **a 120 BPM** (un clic per battito: è anche il
   ritmo vero di una freccia).
7. Grafica: tre frecce di direzione + "?" sopra Alex (livello separato), cerchio parlante di Spicchio.
8. Voce italiana (provino), musica (chiptune o muta: da scegliere).

## 5. Scaletta proposta a 90 s (da confermare dopo i provini voce)
| # | Da-a (s) | Scena | Camera (dai fogli GPT) |
|---|---|---|---|
| 1 | 0-14 | L'esasperazione | mezzobusto in auto, leggero push-in |
| 2 | 14-27 | Cinque centimetri | primo piano laterale sulla leva, frecce che lampeggiano |
| 3 | 27-50 | La rotonda | drone che gira sulla rotonda -> da dietro sopra la spalla -> Alex confuso con "?" |
| 4 | 50-70 | Il SUV da ricchi | dal basso sul SUV, dettagli, carrellata laterale mentre gira senza freccia |
| 5 | 70-80 | I dieci euro | primo piano della zampa con la banconota, finestrino giù, SUV che se ne va |
| 6 | 80-90 | La chiusura | primo piano, foulard, sguardo in camera, occhiolino -> loop sull'inizio |
I tempi veri si fissano sulla voce registrata (come per Columbus).

## 6. Passaggi
1. Decisioni di Giulio sui punti A-L.
2. Provini voce italiana (Alex e Spicchio) -> tempi veri delle scene.
3. Fogli di prova degli asset nuovi: abitacolo + Alex seduto, rotonda, SUV, zampa sulla leva.
4. Storyboard nostro (fotogrammi chiave V3) -> ok.
5. Proof 90 s -> ok -> render -> QA -> pacchetto pubblicazione.

## 7. Decisioni di Giulio (17/12)
- Durata **90 s**. Parolaccia **resta** (Bibbia v1.8). "Capisci?" **in chiusura + 2 nel video**: **[PROPOSTA]** dopo
  "...che affaticare un dito." (scena 2) e dopo "...dove vuole andare." (scena 4).
- Voce: provini (`output/la_freccia/provini_voce.mp4`). Copione intero con A1 a velocità 1,20/1,22: **86,6 s** con
  pause corte (0,3 s tra battute, 0,7 s tra scene). Restano circa 3,4 s per le pause comiche e le azioni senza voce
  (SUV che entra, banconota): stretto. Se serve: velocità 1,25 o pause tagliate dove c'è azione.
- Spicchio **in macchina**, sul sedile accanto (prova sulle dimensioni: è alto 1,3 m, Alex 1,45 m di corpo).
- IMPACT **alla comparsa del SUV** (o sulla scena delle frecce): si sceglie nello storyboard.

## 8. Voce v2 (17/12): più carattere
- Kokoro "legge il copione" (Giulio). Provate: la voce di Giulio (registrata da iPad) e Chatterbox Multilingual
  (Resemble AI, codice MIT, italiano, manopola dell'enfasi, copia il timbro da un campione).
- Fatto verificato: con enfasi alta e frasi corte Chatterbox a volte aggiunge parole inventate in coda
  ("A quanto pare, per qualcuno sì" + sillabe a caso): si rifà con un altro seme e si controlla ogni battuta con la
  trascrizione automatica (faster-whisper).
- Ogni battuta di Chatterbox ha una filigrana audio invisibile (Perth) messa dal programma.
- Da verificare prima dell'uso definitivo: la licenza dei pesi del modello (Bibbia 13.4).

## 9. Scaletta vera (18/12, PROVA)
Voce B2 veloce, battuta per battuta (`output/la_freccia/voce/battute.json`): 73,6 s di parlato. Con le pause (0,3 s
tra battute, 0,7 tra scene), 3 pause comiche, 1,5 s di drone sulla rotonda, 1,8 s di finestrino e 1,9 s di occhiolino
finale: **90,0 s**, nel formato (non serve sforare, anche se Giulio lo permetteva).
| Scena | Da-a (s) | Inquadrature |
|---|---|---|
| 1 L'esasperazione | 0-18,5 | Alex mezzobusto, due in macchina, Spicchio, Alex |
| 2 Cinque centimetri | 18,5-31,7 | zampa sulla leva, spia + clic, Spicchio, Alex "Capisci?" |
| 3 La rotonda | 31,7-49,8 | drone, dietro l'auto di Alex, la gialla, Alex con frecce + "?" |
| 4 Il SUV | 49,8-73,6 | due in macchina, **IMPACT "SUV"** (57,3-58,5), cerchio, lato, dietro, Spicchio, Alex "Capisci?" |
| 5 I dieci euro | 73,6-80,8 | zampa con i 10 euro dal finestrino, il SUV se ne va |
| 6 La chiusura | 80,8-90 | due in macchina, Alex "Capisci?" + occhiolino -> stessa inquadratura dell'inizio (loop) |
Tempi esatti: `python3 -m tools.scaletta_freccia`. Storyboard: `output/la_freccia/storyboard.png`.
