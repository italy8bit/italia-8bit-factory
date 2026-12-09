# HOW TO MAKE REAL ITALIAN PIZZA — storyboard (30,0 s, 900 fotogrammi a 30 fps)

Dati del montaggio: `videos/pizza30.json`. Mondo 3D: `world/places/pizza_kitchen.js`.
Tecnica switch: `reference/switch_2d_3d.md`. Musica: `engine/audio/song_pizza30.py`.
Formato: 360x640 nativi, ingrandimento 3x nearest -> 1080x1920, H.264 yuv420p, AAC, +faststart.
Niente lupo, niente persone o mani, niente voce. Testi solo in inglese.

## 1. Storyboard e tempi (fotogrammi a 30 fps)
| # | Tempo | Fotogrammi | Cosa si vede | Camera |
|---|---|---|---|---|
| S1 | 0,00-5,00 | 0-149 | Cucina: muro di intonaco cotto, finestra con sole e scuri verdi, credenza azzurra con maiolica e rame, tavolo di legno con tovaglia a quadretti, tagliere con un cerchio di farina. Fasci di luce e pulviscolo. | HOOK: push-in rapido 0-1,0, deriva lenta 1,0-3,4, rotazione secca in vista zenitale 3,4-4,4 |
| | 0,30-3,50 | 9-104 | TITOLO d'impatto: HOW TO MAKE (da sinistra, 0,30) / REAL ITALIAN (da destra, 0,45) / **PIZZA** esplode con lampo bianco e scossa a 1,00 (sulla battuta, colpo di grancassa), poi si sfalda a dither 3,15-3,50 | |
| S2 | 5,00-11,00 | 150-329 | Vista dall'alto: gli ingredienti cadono dall'alto con ombra e si posano, ognuno con la sua etichetta | 2D piatto |
| | 5,00 / 6,00 / 7,00 / 8,00 / 8,50 | 150 / 180 / 210 / 240 / 255 | atterrano: impasto, salsa, mozzarella, basilico, grana | |
| | 8,50-10,25 | 255-307 | **SWITCH 1**: inclinazione in 3D, tenuta eroe con scintille, ritorno al 2D | orbita |
| | 10,25-10,95 | 307-328 | gli altri ingredienti si sollevano e liberano il tavolo; l'impasto scivola al centro sul tagliere | |
| S3A | 11,00-15,00 | 330-449 | l'impasto si allarga ruotando (un giro); il cucchiaio arriva da in alto a destra, goccia di salsa, spirale controllata con bordo libero | avvicinamento lieve 10,25-11,2 |
| | 13,60-15,00 | 408-449 | **SWITCH 2**: la salsa in 3D (spessore del cornicione), ritorno al 2D | orbita |
| S3B | 15,00-17,00 | 450-509 | 10 pezzi di mozzarella cadono uno alla volta, disposizione naturale, si vede il rosso tra i pezzi | 2D piatto |
| | 16,00-17,00 | 480-509 | **SWITCH 3**: in 3D, la camera resta inclinata | orbita |
| S3C | 17,00-22,00 | 510-659 | il tavolo si dissolve a dither nel pavimento refrattario del forno; fuoco a sinistra, brace, scintille, luce arancione, calore che tremola | orbita lenta (yaw 18 -> 34) |
| | 18,20-21,60 | 546-647 | cottura in time-lapse: il cornicione cresce e si dora con macchie scure, la mozzarella si scioglie e prende punti dorati, la salsa diventa più scura e lucida | |
| S3D | 21,90-23,10 | 657-692 | bagliore del forno (dither verso il bianco caldo); sotto il bagliore il forno torna tavolo | **SWITCH 4** 3D -> 2D (22,0-22,9) |
| | 23,00-24,60 | 690-737 | la grattugia passa da sinistra a destra, pioggia di grana; 6 foglie di basilico scendono ondeggiando e si posano | 2D piatto |
| S4 | 25,00-27,50 | 750-824 | pizza eroe dall'alto, vapore leggero, push-in lento con rotazione di 9° | |
| | 27,50-30,00 | 825-899 | pull-back fino all'inquadratura iniziale; uno sbuffo di farina copre la pizza e lascia il cerchio di farina sul tagliere ("pronti per la prossima pizza") | ritorno esatto alla chiave di 0,0 |

## 2. Durate (totale 30,0 s)
S1 5,0 + S2 6,0 + S3 14,0 (3A 4,0 + 3B 2,0 + 3C 5,0 + 3D 3,0) + S4 5,0 = **30,0 s = 900 fotogrammi**.
Ogni scena e ogni switch cade su una battuta (120 BPM: 1 battuta = 0,5 s = 15 fotogrammi), tranne gli
atterraggi che cadono sui mezzi tempi.

## 3. Movimenti di camera (camera a orbita, chiavi in `pizza30.json`)
1. 0,0-1,0 push-in rapido d'aggancio (dist 2,45 -> 1,72 m, 28 -> 30 mm), poi deriva lenta fino a 3,4.
2. 3,4-4,4 rotazione secca in vista zenitale vera (pitch 30 -> 90°, focale 120 mm).
3. 8,5-10,25 switch 1 (orbita 3D sugli ingredienti e ritorno).
4. 10,25-11,2 lieve avvicinamento al centro (altezza visibile 1,6 -> 1,0 m).
5. 13,6-15,0 switch 2 (salsa).
6. 16,0-16,5 switch 3 (mozzarella), poi orbita lenta nel forno 16,5-22,0.
7. 22,0-22,9 switch 4: ritorno alla vista zenitale sotto il bagliore.
8. 25,0-27,5 push-in eroe con rotazione lenta (yaw 0 -> 9°).
9. 27,5-30,0 pull-back all'inquadratura d'apertura.
Interpolazione Hermite monotona: niente scatti, niente sbordi, velocità zero nelle tenute e al punto di loop.

## 4. Gli switch 2D/3D (tecnica di `reference/switch_2d_3d.md`)
| Switch | Innesco | Switch (C) | Tenuta eroe (D) | Ritorno (E) |
|---|---|---|---|---|
| 1 Ingredienti | atterra l'ultimo ingrediente (grana) 8,50 | 8,50-9,00: pitch 90 -> 50°, yaw 0 -> -20°, 120 -> 44 mm, distanza 5,33 -> 1,95 m | 9,00-9,75 deriva lenta, scintille | 9,75-10,25 al 2D piatto |
| 2 Salsa | la spirale si chiude 13,60 | 13,60-14,10: pitch 52°, yaw -20°, 42 mm | 14,10-14,55 scintille | 14,55-15,00 al 2D |
| 3 Mozzarella | atterra l'ultimo pezzo 15,85 | 16,00-16,50: pitch 55°, yaw +18°, 45 mm | 16,50-17,00 scintille | resta in 3D: dissolvenza a dither tavolo -> forno |
| 4 Forno -> tavolo | pizza cotta, bagliore 21,90 | 22,00-22,90 dal 3D al 2D piatto, dissolvenza a dither forno -> tavolo 22,25-22,75 sotto il bagliore | — | grana e basilico cadono dall'alto (regola 6) |
Sempre: soggetto al centro, dimensione quasi costante (distanza proporzionale alla focale), stessa luce,
palette, griglia di pixel e materiali. Le etichette seguono gli oggetti durante lo switch (ancoraggi 3D).

## 5. Etichette degli ingredienti
| Etichetta | Compare | Sparisce | Posizione |
|---|---|---|---|
| PIZZA DOUGH | 5,15 | 10,10 | sotto l'impasto (in alto al centro) |
| TOMATO SAUCE | 6,15 | 10,10 | sotto la ciotola (sinistra) |
| MOZZARELLA | 7,15 | 10,10 | sotto il piatto (destra) |
| FRESH BASIL | 8,00 | 10,10 | sotto il basilico (in basso a sinistra) |
| GRATED GRANA | 8,60 | 10,10 | sotto la ciotolina (in basso a destra) |
Entrata a macchina da scrivere con lampo bianco, uscita a dither prima che inizi la preparazione.

## 6. Sottotitoli (inglese)
| Testo | Da | A |
|---|---|---|
| HOW TO MAKE REAL ITALIAN PIZZA (titolo) | 0,30 | 3,50 |
| SPREAD THE TOMATO SAUCE | 12,00 | 14,90 |
| ADD FRESH MOZZARELLA | 15,00 | 16,95 |
| BAKE UNTIL GOLDEN | 17,50 | 21,85 |
| FINISH WITH GRANA & BASIL | 23,00 | 24,95 |
| THAT'S IT. BUON APPETITO! | 25,30 | 27,70 |
Zona sottotitoli y 525-555 (sopra la firma, nel 20% basso); firma `@8bititaly` in basso a sinistra, fissa.
Nessuna temperatura né tempo di cottura.

## 7. Tavolo -> forno -> tavolo (la pizza resta al centro)
- La pizza è un solo oggetto al centro del mondo (0, 0, 0) e la camera orbita sempre attorno a quel punto:
  posizione sullo schermo costante (circa 180, 320) in tutta la scena 3.
- Il forno è costruito **nello stesso punto** del tavolo (pavimento refrattario alla stessa altezza del tagliere).
  I due set si scambiano con una soglia Bayer 4x4 nello shader (`discard`): i pixel del tavolo spariscono
  mentre compaiono quelli del forno. Luce: sole che si spegne, fuoco che si accende (tremolio deterministico).
- Cottura: due texture per crosta, salsa e mozzarella (cruda/cotta) miscelate a dither con un valore che sale
  da 0 a 1, più la crescita del cornicione e lo scioglimento della mozzarella (geometria).
- Ritorno: bagliore a dither che copre lo scambio forno -> tavolo; scala e posizione della pizza invariate.

## 8. Musica (originale, `song_pizza30`, seme 3001)
120 BPM, re maggiore, 15 battute da 2 s. Gancio del titolo (battute 1-2), pulsazione leggera sugli ingredienti
(3-5), frase che sale su impasto e salsa (6-8), crescendo nel forno con rullata e scala (9-11), culmine sulla
guarnizione (12), cadenza Sol-La -> Re sulla pizza finita (13-14), ponte La7 che risolve sulla prima battuta
(15 -> 1). Strumenti: basso a triangolo, mandolino a tremolo, fisarmonica a quadre, batteria a rumore.
Effetti di cucina sintetizzati e bassi (cadute, spirale, sfrigolio, grana, scintille). Nessuna voce.
Loop audio: buffer circolare (le code finiscono all'inizio), niente dissolvenze.

## 9. Piano del loop (primo = ultimo)
- La camera all'istante 30,0 è identica a quella dell'istante 0,0 (stessa chiave) con velocità zero a entrambi i capi.
- Tagliere con cerchio di farina, tovaglia, bicchieri, luce: identici. Pulviscolo con periodo 30 s.
- Nessun titolo né sottotitolo all'inizio e alla fine (il titolo parte a 0,3, l'ultimo sottotitolo finisce a 27,7).
- Controllo automatico: fotogramma a t = 30,0 contro t = 0,0 -> deve essere **0 pixel diversi**.

## 10. Prova
`python3 render.py videos/pizza30.json --proof` -> `output/pizza30_proof.mp4` (15 fps) e
`output/pizza30_proof_contact.png` (un fotogramma ogni 0,5 s). Il render completo a 30 fps
(`python3 render.py videos/pizza30.json`) parte solo dopo l'approvazione.
