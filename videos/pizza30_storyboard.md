# HOW TO MAKE REAL ITALIAN PIZZA — storyboard (30,0 s, 900 fotogrammi a 30 fps)

Dati del montaggio: `videos/pizza30.json`. Mondo 3D: `world/places/pizza_kitchen.js`.
Tecnica switch: `reference/switch_2d_3d.md`. Musica: `engine/audio/song_pizza30.py`.
Formato: 360x640 nativi, ingrandimento 3x nearest -> 1080x1920, H.264 yuv420p, AAC, +faststart.
Niente lupo, niente persone o mani, niente voce. Testi solo in inglese.

## 1. Storyboard e tempi (fotogrammi a 30 fps) — versione 2: ritmo rapido come l'aggancio
| # | Tempo | Fotogrammi | Cosa si vede | Camera |
|---|---|---|---|---|
| S1 | 0,00-5,00 | 0-149 | Cucina: muro di intonaco cotto, finestra con sole e scuri verdi, credenza azzurra con maiolica e rame, tavolo con tovaglia a quadretti, tagliere con cerchio di farina, fasci di luce | HOOK: push-in rapido 0-1,0, deriva 1,0-3,4, rotazione secca in vista zenitale 3,4-4,4 |
| | 0,30-3,50 | 9-104 | TITOLO d'impatto: HOW TO MAKE (da sinistra 0,30) / REAL ITALIAN (da destra 0,45) / **PIZZA** esplode con lampo e scossa a 1,00 sulla battuta; si sfalda a dither 3,15-3,50 | |
| S2 | 5,00-11,00 | 150-329 | Ingredienti dall'alto: cadono in 0,22 s e rimbalzano in 0,12 s, uno ogni mezzo secondo (sulla musica) | 2D piatto |
| | 5,00 / 5,50 / 6,00 / 6,50 / 7,00 | 150 / 165 / 180 / 195 / 210 | impasto, salsa, mozzarella, basilico, grana | |
| | 7,50-9,55 | 225-286 | **SWITCH 1**: 3D in 0,35 s, orbita eroe che gira attorno agli ingredienti, ritorno in 0,35 s | orbita |
| | 9,75-10,50 | 292-314 | gli ingredienti volano via in 0,4 s, l'impasto salta al centro; la camera si avvicina | |
| S3A | 11,00-15,00 | 330-449 | l'impasto si allarga girando (0,45 s); cucchiaio (0,25 s), goccia, spirale (0,7 s) | 2D piatto |
| | 12,75-14,55 | 382-436 | **SWITCH 2**: salsa in 3D, orbita, ritorno | orbita |
| S3B | 15,00-17,00 | 450-509 | 10 pezzi di mozzarella cadono in 0,5 s | 2D piatto |
| | 15,60-17,00 | 468-509 | **SWITCH 3**: in 3D, la camera resta inclinata | orbita |
| S3C | 17,00-21,80 | 510-653 | il tavolo si dissolve nel forno in 0,5 s; cottura in time-lapse 17,6-20,6; fuoco, brace, calore che tremola | orbita continua (yaw 18 -> 48) |
| S3D | 21,80-25,00 | 654-749 | bagliore e ritorno al tavolo (21,8-22,6); grattugia e pioggia di grana 22,6-23,2; basilico 23,2-23,7 | **SWITCH 4** 3D -> 2D 21,9-22,4 |
| S4 | 25,00-28,30 | 750-848 | pizza eroe, vapore, push-in con rotazione di 12° | |
| | 28,20-30,00 | 846-899 | sbuffo di farina e pull-back rapido all'inquadratura iniziale | ritorno esatto alla chiave di 0,0 |

## 2. Durate (totale 30,0 s)
S1 5,0 + S2 6,0 + S3 14,0 + S4 5,0 = **30,0 s = 900 fotogrammi**. Cadute e switch sulle battute (0,5 s).

## 3. Movimenti di camera (chiavi in `pizza30.json`)
1. 0,0-1,0 push-in d'aggancio; 1,0-3,4 deriva; 3,4-4,4 rotazione in vista zenitale.
2. 7,5-9,55 switch 1 con orbita eroe (yaw -20 -> -42).
3. 10,0-10,5 avvicinamento al centro.
4. 12,75-14,55 switch 2 con orbita (yaw -20 -> -38).
5. 15,6-15,95 switch 3, orbita nel forno fino a 21,9 (yaw 18 -> 48).
6. 21,9-22,4 switch 4: ritorno alla vista zenitale sotto il bagliore.
7. 25,0-28,3 push-in eroe con rotazione; 28,3-30,0 pull-back all'apertura.

## 4. Gli switch 2D/3D (`reference/switch_2d_3d.md`)
| Switch | Innesco | Switch | Tenuta eroe (orbita) | Ritorno |
|---|---|---|---|---|
| 1 Ingredienti | atterra il grana 7,00 | 7,50-7,85 | 7,85-9,20 | 9,20-9,55 |
| 2 Salsa | la spirale si chiude 12,45 | 12,75-13,10 | 13,10-14,20 | 14,20-14,55 |
| 3 Mozzarella | atterra l'ultimo pezzo 15,50 | 15,60-15,95 | 15,95-17,00 | resta in 3D: tavolo -> forno a dither |
| 4 Forno -> tavolo | bagliore 21,80 | 21,90-22,40 | — | grana e basilico cadono dall'alto |

## 5. Etichette degli ingredienti
PIZZA DOUGH 5,05 · TOMATO SAUCE 5,55 · MOZZARELLA 6,05 · FRESH BASIL 6,55 · GRATED GRANA 7,05; tutte spariscono a 9,50.
Macchina da scrivere a 60 lettere al secondo, uscita a dither.

## 6. Sottotitoli (inglese, 70 lettere al secondo)
| Testo | Da | A |
|---|---|---|
| HOW TO MAKE REAL ITALIAN PIZZA (titolo) | 0,30 | 3,50 |
| SPREAD THE TOMATO SAUCE | 11,50 | 14,60 |
| ADD FRESH MOZZARELLA | 15,00 | 16,90 |
| BAKE UNTIL GOLDEN | 17,20 | 21,60 |
| FINISH WITH GRANA & BASIL | 22,60 | 24,90 |
| THAT'S IT. BUON APPETITO! | 25,20 | 27,90 |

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
