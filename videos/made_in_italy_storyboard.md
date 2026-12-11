# Storyboard: Made in Italy, one brand per region (APPROVATO E ARCHIVIATO, 11/12/2026)

Prompt della chat dell'11/12/2026 + decisioni di Giulio dell'11/12 (loghi fino a 100 px, logo Armani con aquila,
logo al fotogramma 8, payoff con loghi piccoli, 4 alcolici confermati, contatore n/20, musica chiptune).
Immagine: `output/made_in_italy/storyboard.png`; riquadri a 1080x1920 in `output/made_in_italy/storyboard_riquadri/`.
Generatore: `python3 -m tools.storyboard_made_in_italy`.

## Dati
- Durata **30,0 s** (900 fotogrammi, 30 fps). Verticale 9:16, 1080x1920 (nativo 360x640 x3). Inglese. Senza Alex.
  IMPACT MODE: no. Loop perfetto: sì.
- Ambiente: mappa d'Italia approvata (look in `tools/italia_mappa_sheet.py`), da costruire in three.js come
  `world/places/italia_mappa.js`: rilievo SRTM/ETOPO, terra che segue i confini ISTAT, paesi vicini scuriti, luce del
  giorno da alto-sinistra, camera dall'alto inclinata di circa 10° (parallasse di Alpi e Appennini).
- Musica: chiptune originale in codice, 120 BPM (1 regione = 2 battiti). Voce: TTS inglese, 2 campioni da scegliere.

## Ritmo di ogni regione (1,0 s = 30 fotogrammi)
| Fotogrammi | Cosa succede |
|---|---|
| 0-3 | la camera è arrivata; la regione diventa gialla trasparente (la "domanda": chi guarda prova a indovinare) |
| 4-7 | la regione si riempie di giallo dorato a dithering |
| 8-10 (battito) | pop del logo: 55% -> 115% -> 155% della misura ancorata; blip; il contatore sale (n/20); nome nel sottotitolo; la voce inizia entro 2 fotogrammi |
| 10-15 | logo grande (145%), leggibile, sempre dentro lo schermo e fuori dalle safe area |
| 15-19 | il logo si rimpicciolisce e si ancora alla regione |
| 20-29 | la camera va alla regione dopo; il logo resta ancorato: si muove e scala con la mappa, non vola mai da solo |

Regioni da 2,0 s (Piemonte, Emilia-Romagna, Sicilia): stessa cosa nel primo secondo; il secondo è per la battuta.
Riempimento: 3 toni di giallo dorato secondo il rilievo, bordo Bayer di 2 px verso il satellite, confini crema da 1 px.
Loghi: ancorati alla regione, rettangolo del logo circa 48% dell'area della regione (almeno 88% dentro i confini), centro vicino al baricentro. Zoom della camera per regione: il logo ancorato è largo circa 120 px nativi (zoom tra 2,2x e 4,5x). Fuori palette, contorno scuro da 1 px se il contrasto col fondo reale è basso. Test: `output/made_in_italy/test_copertura_loghi.png`, `test_pop_toscana.png`.

## Scene
| # | Tempo (s) | Funzione | Camera | Immagine e grafica | Voce / sottotitolo | Suono | Transizione |
|---|---|---|---|---|---|---|---|
| 1 | 0,0-1,0 | Hook | Ferma, vista intera | Tricolore semitrasparente sulla sagoma dell'Italia; titolo MADE IN / ITALY (ARCADE, y 102-150) | "Made in Italy." | Intro chiptune | - |
| 2 | 1,0-2,0 | Hook | Dolly-in verso nord-ovest | Il tricolore si scioglie a dithering, si disegnano i confini, esce il titolo | "One brand per region." | Swoosh | Movimento camera |
| 3 | 2,0-3,0 | Regione | Arriva su Aosta (zoom 2,2x) | Valle d'Aosta, logo Grivel (sporge sulle regioni vicine), 1/20 | "Grivel." | Blip | Pan |
| 4 | 3,0-5,0 | Regione + battuta | Pan a sud-est | Piemonte, Ferrero | "Ferrero. Yes, the Nutella guys." | Blip | Pan |
| 5 | 5,0-6,0 | Regione | Pan a est | Lombardia, Armani (aquila GA) | "Armani." | Blip | Pan |
| 6 | 6,0-7,0 | Regione | Pan a nord-est | Trentino-Alto Adige, Loacker | "Loacker." | Blip | Pan |
| 7 | 7,0-8,0 | Regione | Pan a sud | Veneto, Benetton | "Benetton." | Blip | Pan |
| 8 | 8,0-9,0 | Regione | Pan a est | Friuli-Venezia Giulia, illy | "illy." | Blip | Whip-pan |
| 9 | 9,0-10,0 | Regione | Whip-pan a ovest (0,3 s) | Liguria, Costa | "Costa." | Whoosh + blip | Pan |
| 10 | 10,0-12,0 | Regione + battuta | Pan a est + piccolo push-in sul logo | Emilia-Romagna, Ferrari | "Ferrari. Everybody, stand up." | Blip + rombo chiptune | Pan |
| 11 | 12,0-13,0 | Regione | Pan a sud | Toscana, Gucci | "Gucci." | Blip | Pan |
| 12 | 13,0-14,0 | Regione | Pan a sud-est | Umbria, Perugina | "Perugina." | Blip | Pan |
| 13 | 14,0-15,0 | Regione | Pan a nord-est | Marche, Tod's | "Tod's." | Blip | Pan |
| 14 | 15,0-16,0 | Regione | Pan a sud-ovest | Lazio, Eni | "Eni." | Blip | Pan |
| 15 | 16,0-17,0 | Regione | Pan a est | Abruzzo, De Cecco | "De Cecco." | Blip | Pan |
| 16 | 17,0-18,0 | Regione | Pan a sud-est | Molise, La Molisana | "La Molisana." | Blip | Pan |
| 17 | 18,0-19,0 | Regione | Pan a sud-ovest | Campania, MSC | "MSC." | Blip | Pan |
| 18 | 19,0-20,0 | Regione | Pan a est | Puglia, Natuzzi | "Natuzzi." | Blip | Pan |
| 19 | 20,0-21,0 | Regione | Pan a sud-ovest | Basilicata, Amaro Lucano | "Amaro Lucano." | Blip | Pan |
| 20 | 21,0-22,0 | Regione | Pan a sud | Calabria, Vecchio Amaro del Capo | "Amaro del Capo." | Blip | Pan |
| 21 | 22,0-24,0 | Regione + battuta | Pan a sud-ovest | Sicilia, Averna | "Averna. Third amaro. Dinner never ends." | Blip + bicchieri chiptune | Pan lungo sul mare |
| 22 | 24,0-25,0 | Regione | Pan lungo a ovest sul Tirreno | Sardegna, Ichnusa, 20/20 | "Ichnusa." | Blip | Zoom out |
| 23 | 25,0-26,5 | Payoff | Dolly-out alla vista intera (= scena 1) | Italia tutta d'oro, 20 loghi piccoli; HOW MANY DID / YOU KNOW? su targa blu notte; contatore sparisce | "How many did you know?" | Accordo pieno | - |
| 24 | 26,5-28,5 | Open loop | Ferma, respiro di 1 px | COMMENT YOUR / SCORE /20 | "Comment your score out of twenty." | Musica | - |
| 25 | 28,5-30,0 | Raccordo del loop | Ferma | Loghi e giallo si spengono a dithering, torna il tricolore, torna MADE IN ITALY | (nessuna voce) | La musica chiude sulla prima nota dell'intro | Loop sul primo fotogramma |

Somma: 2 + 23 (regioni: 17 x 1 s + 3 x 2 s) + 1,5 + 2 + 1,5 = 30,0 s.

## Dopamine Loop
Hook (0-2 s: tricolore + "one brand per region") -> curiosità (2-25 s: indovina prima del pop, contatore) ->
payoff (25-26,5 s: Italia tutta accesa) -> open loop (26,5-30 s: "comment your score", e il video riparte).

## Loop
L'ultimo fotogramma (29,97 s) è identico al primo: vista intera, tricolore, titolo, nessun logo, palette fissa.
La voce finisce a 28,5 s; la musica chiude sulla prima nota dell'intro (micro-dissolvenze di 20 ms). QA: LOOP PASS.

## Note
- I riquadri sono un'anteprima 2D: nel video la mappa è 3D (rilievo + inclinazione), stessa resa approvata.
- Payoff e open loop: titoli su una riga, su targa blu notte in alto (y 96-128); i loghi restano ancorati.
- Fonti: `docs/fonti/made_in_italy.md`. Confini ISTAT (CC BY): da citare nella descrizione.
