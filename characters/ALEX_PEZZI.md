# ALEX DONGHI: tabella dei pezzi (inventario, 7/12)

Cosa esiste oggi del lupo approvato (Alex v1, in piedi, braccia a riposo), letto direttamente dal codice mentre
disegna: `python3 -m characters.alex_inventario` -> `output/alex/01_inventario_strati.png`.
**Strato** = ordine di pittura: 1 = il più lontano (dietro a tutto), l'ultimo sta davanti a tutto.
Coordinate in unità del disegno: `(x, g)` = centro dei piedi sul suolo, y verso il basso; i punti della testa
sono in unità testa (x1,3) dal centro del cranio `(x+1, g-108)`.

## Profilo 90° (muso a destra): 15 strati
| Strato | Pezzo | Genitore (proposto) | Perno | Lato | Codice | Disegni che esistono già |
|---|---|---|---|---|---|---|
| 1 | coda | bacino | radice (x-10, g-38) | dietro | `B.tail` | 1 forma a "C", dondola (camminata) |
| 2 | braccio lontano + zampa | busto (spalla) | spalla (x-1, g-73) | lontano, più scuro | `lupo_mani.draw_arm_side` | 7 pose (`POSES_SIDE`), 8 zampe |
| 3 | gamba lontana + piede | bacino (anca) | anca (x+3, g-34) | lontano, più scuro | `lupo_walk.leg` / `lupo_gambe._side_leg` | 8 pose (`LEG_POSES`), camminata |
| 4 | busto e pancia | bacino | bacino (x, g-34) | centro | `lupo_walk.frame` | 1 |
| 5 | gamba vicina + piede + unghie | bacino (anca) | anca (x-1, g-34) | vicino | `lupo_walk.leg` / `lupo_gambe._side_leg` | 8 pose, piede piatto/punta |
| 6 | orecchio lontano | testa | base (x+3, y-15) | lontano | `B.head_side` | 1 |
| 7 | orecchio vicino | testa | base (x-5, y-14) | vicino | `B.ear` | 1 (si inclina) |
| 8 | testa: cranio, guance **e muso insieme** | collo | collo (x+1, g-78) | centro | `B.head_side` | 1 |
| 9 | naso | (testa) | (x+34, y+1,5) | centro | `B.head_side` | 1 |
| 10 | bocca | (testa) | angolo (x+32, y+6,5) | centro | `B.head_side` | 2: chiusa / aperta |
| 11 | occhio | (testa) | centro (x+13, y-4) | vicino | `B.head_side` | palpebra (lid) |
| 12 | sopracciglio | (testa) | sopra l'occhio | vicino | `B.head_side` | alzata, inclinazione |
| 13 | foulard | collo | collo (x, g-78) | centro | `lupo_walk.frame` | 1 |
| 14 | nodo del foulard | foulard | nodo (x-13, g-79) | dietro la nuca | `B.bandana_knot` | 1 |
| 15 | braccio vicino + zampa | busto (spalla) | spalla (x+2, g-73) | vicino | `lupo_mani.draw_arm_side` | 7 pose, 8 zampe con rollio |

## 3/4 45° (muso a destra): 15 strati
| Strato | Pezzo | Note |
|---|---|---|
| 1 | coda | come il profilo |
| 2 | braccio lontano | dietro al corpo, più scuro (`lupo_mani`, `POSES_34`) |
| 3 | gamba lontana | pezzo a parte, più scura, x 9,5 (`lupo_gambe.body_34`) |
| 4 | **busto, pancia e gamba vicina insieme** | una sola sagoma |
| 5 | orecchio lontano | schiacciato 0,62, se ne vede il dorso (`EAR_FAR`) |
| 6 | orecchio vicino | schiacciato 0,80, inclinato verso la nuca (`EAR_NEAR`) |
| 7 | **testa: cranio, guance e muso insieme** | `lupo_34.head_34`: il muso è dentro la stessa sagoma |
| 8 | naso | punta del muso (x+31, y+2,5) |
| 9 | bocca | 3 aperture (parla: 0, 1, 2) |
| 10-11 | occhio e sopracciglio vicino | x+2, schiacciato 0,86 (`EYE_NEAR`) |
| 12-13 | occhio e sopracciglio lontano | x+15,5, schiacciato 0,58, sopracciglio tagliato sulla testa (`EYE_FAR`) |
| 14 | foulard | triangolo spostato verso il muso |
| 15 | braccio vicino | davanti a tutto |

## Davanti 0°: 14 strati
| Strato | Pezzo | Note |
|---|---|---|
| 1 | coda | dietro al corpo |
| 2 | **busto, pancia, gambe e piedi insieme** | una sola sagoma (le gambe con `over=True` diventano un pezzo a parte) |
| 3-4 | braccio sinistro, braccio destro | `lupo_mani`, 8 pose (`POSES`), zampe con rollio |
| 5-6 | orecchio sinistro, destro | si aprono con l'espressione (`ears`) |
| 7 | testa: cranio e guance | 9 espressioni (`B.EXPR`) |
| 8 | naso | |
| 9 | bocca | 10 forme (smirk, smile, laugh, shout, o, oh, frown, grumpy, wavy, grin) |
| 10-13 | occhi e sopracciglia | 4 tipi di occhio (aperto, sgranato, felice, chiuso), sguardo, palpebra |
| 14 | foulard | triangolo sul petto |

## Cosa salta fuori (da sistemare con la gerarchia)
1. **Pezzi fusi**: il muso è dentro la sagoma della testa (tutte le viste); di 3/4 e davanti busto e gambe sono
   una sola sagoma. Finché sono fusi non si possono spostare da soli: è il motivo per cui il viso di 3/4 è
   difficile da sistemare.
2. **Ordine fisso nel codice**: lo strato di ogni pezzo è scritto dentro funzioni diverse (`lupo_walk.frame`,
   `lupo_34.body_34`, `lupo_gambe.body_*`), con sostituzioni "al volo" tra moduli. Non esiste ancora un elenco
   unico pezzo -> genitore -> perno -> strato.
3. **Il contorno dipende dallo strato**: un pezzo ha il bordo nero verso lo sfondo e marrone morbido dove sta
   davanti al corpo; nei giunti (dischi `joins` sul perno) non ha linea. Quindi gli strati vanno dipinti in
   ordine sulla stessa tela (non come immagini separate incollate), e i giunti morbidi restano sui perni.
4. Il nome dei lati: di profilo e di 3/4 "vicino/lontano"; davanti "sinistra/destra dello schermo".

## Gerarchia a strati (fase 2): `characters/alex.py`, viste profilo e 3/4
Foglio: `output/alex/02_gerarchia.png` (perni e gerarchia, esploso, 4 pose di prova). Test: `python3 -m tests.test_alex`.
```
corpo (suolo)
  bacino
    coda
    gamba lontana, gamba vicina          (pose interne: G.Leg)
    busto
      braccio lontano, braccio vicino    (pose interne: M.Arm)
      foulard -> nodo (solo profilo)
      testa (perno = collo)
        orecchio lontano, orecchio vicino
        guance
        muso -> naso, bocca
        occhio(i), sopracciglio(i)       (3/4: vicino e lontano)
```
- Posa = `{pezzo: (dx, dy, gradi)}`: sposta/ruota il pezzo attorno al suo perno, i figli seguono.
  Esempio: `A.draw(F, x, g, k, "34", posa={"muso": (-2, 0, 0), "occhio lontano": (1, 0, 0)})`.
- **Pelle unica (giunti morbidi)**: cranio + guance + muso sono tre pezzi ma un solo strato ("pelle della testa");
  di 3/4 anche busto + gamba vicina ("pelle del busto", fusi dalla sfocatura all'anca). Spostando un pezzo la pelle
  si ridisegna unita: contorno e luce seguono la nuova sagoma, niente cuciture.
- Le forme si ridisegnano sulla griglia nativa (coordinate trasformate, niente bitmap); spostamenti senza rotazione
  a pixel interi; dithering fisso sullo schermo.
- Posa vuota = lupo approvato identico al pixel (profilo e 3/4, tre scale: test).
- Ancora da fare: vista davanti nella stessa gerarchia; coda a segmenti.

## Viste da dietro (fase 3): `characters/alex.py`, foglio `output/alex/03_viste_dietro.png`
- **Dietro (180)**: vista `"dietro"` = disegno base `B.body_front(back=True)` con le braccia nuove (identico al pixel,
  test). Niente faccia né crema sulla pancia, niente unghie (si vedono i talloni), nodo del foulard sulla nuca,
  **coda davanti** al corpo (scelta del titolare, 7/12). Pelle unica: busto + due gambe.
- **3/4 da dietro (135, muso a destra; specchiato 225, muso a sinistra)**: vista `"34dietro"`. La sagoma del lupo è
  simmetrica, quindi a 135 coincide con quella a 45 ma con la profondità rovesciata: vicino e lontano si scambiano
  (vicino = destra), il muso sta DIETRO il cranio (ne spunta la punta col naso), si vede il dorso delle due orecchie,
  la coda passa davanti, zampe dal dorso (niente cuscinetti), nodo sulla nuca.
- **Profilo dall'altro lato (270)**: `draw(..., "profilo", specchio=True)`.
- **Specchio**: `specchio=True` ribalta le COORDINATE attorno a x (non l'immagine): le forme si ridisegnano, quindi
  luce (sempre da in alto a sinistra) e dithering restano giusti. Test: sagoma specchiata = sagoma ribaltata, al pixel.

## Profilo, occhio alla radice del muso (7/12, approvato dal titolare)
Dalla foto di riferimento, i piani della testa dal più vicino al più lontano: naso, muso, occhio, sopracciglio.
- Occhio a `EYE_SIDE = (14,5; -6,5)` unità testa (prima 13; -4): dove la fronte incontra il muso.
- Il muso sta DAVANTI all'occhio: l'occhio è tagliato dalla sagoma del muso e il dorso del naso gli passa sopra
  (linea nera sopra l'occhio, piega morbida marrone oltre).
- Sopracciglio sull'arcata (`BROW_SIDE`, rispetto all'occhio), tagliato sulla sagoma della testa.
- `opzioni={"occhio_v1": True}` ridisegna il profilo di prima (solo per il confronto e il test).
Foglio `output/alex/04_profilo_occhio.png`.

## 3/4, occhi alla radice del muso (7/12, approvato dal titolare)
Stessa regola del profilo. `EYE34` in `characters/alex.py`: occhio vicino (3; -4,5), lontano (16,5; -5,5) unità testa.
- Il muso sta DAVANTI all'occhio lontano: l'occhio è tagliato dalla sagoma del muso e il dorso del naso gli passa
  sopra (linea nera sopra l'occhio, piega morbida accanto). L'occhio vicino sta sopra il muso, accanto al dorso.
- Sopracciglia sull'arcata (`BROW34`: più giù, il lontano verso il centro), tagliate sulla sagoma della testa.
- `opzioni={"occhio34_v1": True}` = 3/4 di prima (confronto e test). Foglio `output/alex/05_34_occhi.png`.

## Vista davanti a strati e coda a segmenti (fase 4, 7/12, approvato dal titolare)
- Vista `"davanti"` nella stessa gerarchia: corpo -> bacino -> coda, gambe; busto -> braccio sinistro/destro, foulard,
  testa -> orecchie, guance, muso (-> naso, bocca), occhi, sopracciglia. Pelle unica: busto + due gambe; testa =
  cranio + guance + muso. Posa vuota identica al pixel a `G.draw_pose(..., "in piedi", 0)` (test, tre scale).
- **Coda a segmenti** in tutte le viste: `coda -> coda2 -> coda3`. Il percorso della coda (24 punti) è diviso ai
  punti 8 e 16; ogni segmento gira attorno al suo giunto e la coda si ridisegna sempre come UNA sagoma (niente tagli).
  Esempio: `posa={"coda": (0, 0, 14), "coda2": (0, 0, 12), "coda3": (0, 0, 10)}` = coda alzata.
- Foglio `output/alex/06_davanti_e_coda.png` (6 viste a strati + coda ferma, su, giù, a S).

## Animazione fase 1: fermo ma vivo (7/12, approvato dal titolare)
`characters/alex_anim.py`: pose chiave sulle battute (120 BPM, 1 battuta = 15 fotogrammi), in mezzo curve morbide;
i movimenti (clip) si ripetono senza scatti e si sommano.
- `respiro` (busto su di 1 px, i figli seguono), `coda` (frusta: coda, coda2, coda3 in ritardo), `orecchie`
  (scatto dopo il battito), ciglia (`CIGLIA`: socchiuso, chiuso, chiuso, socchiuso; di profilo occhio chiuso nuovo).
- Pixel art: spostamenti a pixel interi, ogni posa tenuta 2 fotogrammi. Loop di 8 battute (4 s) chiuso al pixel.
- Video `output/alex/07_fermo_vivo.mp4` (davanti, 3/4, profilo). Test `python3 -m tests.test_alex_anim`.

## Primo video di prova: Alex al porticciolo di giorno (7/12, prova)
`tools/alex_prova_porto.py` -> `output/alex/08_prova_porto.mp4` (16 s, 360x640 ingrandito 3x).
- Sfondo: porticciolo ligure di GIORNO dal foglio degli orari (motore 3D dello stile v3, ramo
  `claude/4-sheets-lighting-scenarios-cbnsrd`, `tools/fogli_orari.spec_for("porto_largo", "giorno")`), fotogrammi in .npy.
- Regia (carattere: boss di quartiere sornione): entra camminando di profilo da destra (`opzioni["passo"]` =
  fase, ampiezza, anca: gambe della camminata approvata dentro la gerarchia; braccia opposte, cenno della testa),
  rallenta e si ferma, si gira di 3/4 con un pixel di anticipo, saluta, parla con la voce del titolare
  (`audio/voice/alex/prova_voce.wav`): zampa sul fianco, indica chi guarda, chiude con l'occhiolino.
- Bocca a tempo: volume della voce per fotogramma -> chiusa / mezza / aperta (`talk` 0-2), testa su di 1 px sugli accenti.
- Audio: voce + musica chiptune bassa + passi, fruscio del giro, pop del saluto.

## Carattere, espressioni, denti e punto luce (7/12, approvato dal titolare) -> "Alex Donghi v4"
- Carattere: `characters/ALEX_CARATTERE.md` (boss buono, arroganza giusta, umile di nascosto, amore e odio).
- Espressioni `EXPR_ALEX` in `characters/alex.py`: `capisci`, `ma che fai`, `odio amo`, `sorriso vero` (tre viste).
  Di profilo nuovi occhio felice e occhio chiuso. Foglio `output/alex/09_espressioni_denti.png`.
- Bocca che parla in tutte le viste (`opzioni["talk"]` 0-2); di profilo bocca aperta vera (labbro lungo il muso,
  mandibola arrotondata, lingua), niente triangolo.
- Denti (`_denti`): fila a zig-zag smussata avorio appesa al bordo alto della bocca aperta, fila piccola sotto con
  "ma che fai"; le zanne lunghe del disegno base sono sostituite (troppo aggressive).
- Punto luce fisso (`_occhio`, `_luce_occhio`): il riflesso sta sempre dentro l'iride visibile, segue lo sguardo e la
  testa; con la palpebra bassa scivola giù (prima spariva o finiva sopra la palpebra); con l'occhio quasi chiuso
  resta 1 pixel. Test in `tests.test_alex` (tutte le espressioni, palpebre e sguardi). Bocca chiusa = identico al pixel.
