> Nota (10/12/2026): la regola ufficiale ora è `docs/BIBBIA.md` v1.1, che prevale su questa scheda. Differenze: i gesti di Alex sono liberi (nessun limite di numero) e IMPACT MODE / loop valgono solo nei verticali con Alex.

# ALEX DONGHI: scheda per la Bibbia ufficiale (versione "Alex Donghi v4", approvata il 7/12)

Questa scheda spiega la mascotte di 8BIT ITALY: chi è, come è fatto, come si muove, dove stanno le reference e gli
asset, e cosa manca ancora. In fondo c'è il **testo da incollare** nel prompt master.
(Gli abitanti del mondo hanno la loro scheda: `docs/NPC_BIBBIA.md`, ramo `claude/6-npc-character-sheet-gc71bh`.)

---

## 1. Chi è
- **Alex Donghi** (nome e cognome): un lupo antropomorfo, mascotte e voce narrante di 8BIT ITALY.
- È il **"boss buono" del quartiere**: sicuro di sé, sornione, furbo. Conosce tutti e tutti lo conoscono.
  Ti spiega come si fanno le cose in Italia come se ti stesse facendo un favore.
- **Sempre in chiave simpatica**: un po' simpatico e un po' antipatico, arrogante e umile, amore e odio.
  Chi guarda deve pensare: "che antipatico... però lo adoro".

### I contrasti (il cuore del personaggio)
- **Arroganza giusta**: è arrogante sulle cose in cui ha ragione (cibo, tradizioni, "come si fa"), MAI sulle persone.
  L'arroganza viene sempre smontata un attimo dopo (inciampa, gli cade il caffè, qualcuno lo corregge).
- **Umile di nascosto**: quando nessuno lo guarda fa le stesse cose che critica; se si accorge di essere visto torna serio.
- **Amore e odio**: ogni cosa italiana gli piace e lo fa arrabbiare insieme. "Lo odio. Lo amo. È l'Italia."
  Prende in giro l'Italia **con affetto**.
- **Cuore tenero**: ogni tanto gli scappa un sorriso vero, poi torna serio. Debolezze tenere: la nonna e i dolci.
- **Regola d'oro**: in ogni video fa una scena da boss... e la perde un po'.

### Come si muove e parla
- Mai fretta: cammina lento, parla piano, le parole pesano più dei gesti.
- Gesti piccoli e precisi: zampa sul fianco, indica, occhiolino. Niente saltelli né braccia all'aria, salvo UNA volta
  per video, quando perde la pazienza.
- **Tic fisso**: si sistema il foulard quando si sente importante.
- Pausa e sguardo in camera **prima** della battuta finale.
- **Firma**: chiude con "Capisci?", detto basso, con l'occhiolino.

### Cosa NON è
Non è un presentatore allegro, non urla, non è una caricatura ("mamma mia", "it's-a me" vietati), non è cattivo
davvero. Mai battute contro persone reali, città o gruppi: prende in giro le abitudini, non la gente.

## 2. Come è fatto
- **Lupo blu** (palette `notte`), pancia, muso, guance e interno delle orecchie **crema**, **occhi verdi**,
  naso nero lucido, **foulard rosso** al collo (triangolo davanti, nodo sulla nuca).
- **Proporzioni da peluche**: testa grande (circa 1,3 volte il corpo in scala), corpo morbido, gambe corte, coda
  folta con la punta crema, ciuffo crema sulla testa.
- **Zampe, non mani**: niente pollice. Zampa tonda e cicciotta da ogni lato, polso più stretto, pieghe delle dita
  sempre dentro la sagoma. Di profilo i cuscinetti non si vedono.
- **Faccia (piani)**, dal più vicino al più lontano: naso, muso, occhio, sopracciglio.
  Gli occhi stanno alla **radice del muso**; il muso passa davanti all'occhio (di profilo e all'occhio lontano di 3/4)
  e il dorso del naso gli passa sopra con una linea. Sopracciglia sull'arcata.
- **Pittura** (uguale per NPC e mondo 2D): forme morbide, luce da alto-sinistra, toni a gradini con retino
  (dithering Bayer 4x4), contorno scuro verso lo sfondo, linea morbida marrone dove un pezzo sta sopra un altro,
  nessuna linea nei giunti.
- **Sempre disegnato in codice** e ridisegnato a ogni fotogramma sulla griglia dei pixel. Mai immagini ingrandite,
  mai immagini fatte con l'AI.

## 3. Viste (8 direzioni)
| Vista | Gradi | Come si ottiene |
|---|---|---|
| Davanti | 0 | `draw(..., "davanti")` |
| 3/4 | 45 | `"34"` (e 315 con `specchio=True`) |
| Profilo | 90 | `"profilo"` (e 270 con `specchio=True`) |
| 3/4 da dietro | 135 | `"34dietro"` (e 225 con `specchio=True`) |
| Dietro | 180 | `"dietro"`: niente faccia, niente crema sulla pancia, nodo del foulard sulla nuca, **coda davanti** |
- **Specchio**: si ribaltano le coordinate, non l'immagine: la luce resta sempre da alto-sinistra.
- **Regola delle parti**: la rotazione ritocca solo l'angolo; quando una parte gira davvero si **cambia disegno**.

## 4. Gerarchia a pezzi e strati
```
corpo (suolo)
  bacino
    coda -> coda2 -> coda3          (coda a 3 segmenti, sempre una sola sagoma)
    gamba lontana/vicina            (sinistra/destra nelle viste davanti e dietro)
    busto
      braccio lontano/vicino        (zampe con pose e rollio)
      foulard -> nodo
      testa (perno = collo)
        orecchie, guance
        muso -> naso, bocca
        occhi, sopracciglia
```
- Posa = `{pezzo: (dx, dy, gradi)}`: il pezzo si sposta o ruota attorno al suo perno e i figli lo seguono.
- Gli strati si dipingono in ordine sulla **stessa tela** (il contorno dipende da cosa c'è sotto).
- **Pelle unica**: più pezzi, un solo strato (testa = cranio + guance + muso; busto + gambe), così non ci sono cuciture.
- **Posa vuota = Alex approvato identico al pixel** (test automatico).

## 5. Faccia viva
- **Espressioni del carattere** (tre viste): `capisci` (la sua faccia tipica: palpebre a metà, un sopracciglio su,
  mezzo sorriso storto), `ma che fai` (indignazione teatrale: occhi sgranati, bocca aperta con i denti),
  `odio amo` (un sopracciglio arrabbiato e uno alzato, ma il sorrisetto resta), `sorriso vero` (occhi felici).
  Restano anche quelle del disegno base: sicuro, occhiolino, risata, arrabbiato, imbronciato, sorpreso, spaventato,
  preoccupato, determinato.
- **Bocca che parla** in tutte le viste: 0 chiusa (sorrisetto), 1 mezza, 2 tutta aperta. Segue il **volume della
  voce** fotogramma per fotogramma (cambia ogni 2 fotogrammi); sugli accenti la testa sale di 1 pixel.
- **Denti**: con la bocca aperta, fila di denti da lupo a zig-zag **smussati** (punta piatta), avorio; con
  "ma che fai" anche una fila piccola sotto. Niente zanne lunghe: deve sembrare furbo, non cattivo.
- **Punto luce fisso**: il riflesso bianco sta sempre dentro l'iride visibile, segue lo sguardo e la testa; con la
  palpebra bassa scivola giù; sparisce solo a occhio chiuso. Anche il naso ha il suo riflesso.
- **Ciglia**: socchiuso, chiuso, chiuso, socchiuso (2 fotogrammi l'uno).

## 6. Animazioni
Regole comuni: pose chiave sulle **battute** (120 BPM, 1 battuta = 15 fotogrammi = 0,5 s), partenze e arrivi
morbidi, **spostamenti a pixel interi**, ogni posa tenuta **2 fotogrammi** ("a due", come i giochi a 16 bit).
I movimenti si **sommano** (ognuno tocca i suoi pezzi).

| Animazione | Stato | Note |
|---|---|---|
| Fermo ma vivo | fatto | respiro (busto su di 1 px), ciglia, coda a frusta (base, metà, punta in ritardo), scatto delle orecchie; loop di 4 s chiuso al pixel |
| Camminata | fatta di profilo | passo con cinematica inversa, anca che molleggia, braccia opposte, cenno della testa, piede a terra fermo (niente pattinaggio), rallenta fino a fermarsi |
| Giro | base | cambio di vista con 1 pixel di anticipo (profilo -> 3/4) |
| Gesti | fatti | saluto, zampa sul fianco, indica, ta-da, tiene, pugni, riposo; passaggio morbido di 0,4 s tra due gesti |
| Parlare | fatto | bocca a tempo con la voce, denti, testa sugli accenti |
| Occhiolino finale | fatto | espressione `occhiolino` |

## 7. Misure e posto nelle scene
- **Altezza**: circa **2 m** con le orecchie, scala **k 1,45** (circa un terzo dello schermo in verticale; approvato
  il 7/12 nella scheda NPC). NPC adulto 1,45 m (arriva alle spalle di Alex), bambino circa 1,05 m.
- Alex sta **davanti** a tutti (si disegna per ultimo); nessuno copre il suo muso.
- **Zone sicure**: muso e testa fuori dal 15% in alto e dal 20% in basso; i piedi possono stare in basso.
- Ombra morbida ovale sotto i piedi.
- Nei video 3D: risoluzione nativa 360x640 ingrandita 3x; Alex si disegna sopra i fotogrammi dello sfondo.

## 8. Reference (dove trovarle)
| Cosa | Dove |
|---|---|
| Disegno base approvato, 3 viste | `reference/lupo_base/lupo_base_v2_3viste.png` (prima versione: `lupo_base_v1_3viste.png`) |
| Immagine di riferimento del lupo | `reference/lupo_base/lupo_base_v2_riferimento.jpg` |
| Carattere completo | `characters/ALEX_CARATTERE.md` |
| Tabella dei pezzi, gerarchia, storia delle decisioni | `characters/ALEX_PEZZI.md` |
| Scheda tecnica del lupo (zampe, gambe, teste, regole) | `characters/LUPO_V2.md` |
| Voce e carattere della prima versione del lupo | `docs/lupo_voce.md` |
| Fogli finali da guardare | `output/alex/01`...`09` (vedi sotto) |

## 9. Asset e file del progetto
- `characters/base/lupo_base_v2.py`: disegno base. **NON si modifica**: le parti nuove si aggiungono da fuori.
- `characters/alex.py`: Alex a strati (`draw`, `GERARCHIA`, `STRATI`, `EXPR_ALEX`, denti, punto luce).
- `characters/alex_anim.py`: animazione a pose chiave (respiro, coda, orecchie, ciglia).
- `characters/lupo_mani.py` (zampe e gesti), `characters/lupo_gambe.py` (gambe e piedi), `characters/lupo_34.py`
  (testa di 3/4), `characters/lupo_walk.py` (camminata), `characters/lupo_luce.py` (luce di scena del lupo vecchio).
- `characters/alex_inventario.py`: inventario automatico dei pezzi.
- `tools/alex_prova_porto.py`: primo video di prova (porto di giorno, voce, bocca a tempo).
- `audio/voice/alex/prova_voce.wav`: campione della voce (dal video del titolare).
- Test: `python3 -m tests.test_alex` (identità al pixel, specchio, coda, punto luce) e
  `python3 -m tests.test_alex_anim` (loop chiuso, pose a due, pixel interi): devono dire TUTTO OK.
- Fogli: `output/alex/01_inventario_strati.png`, `02_gerarchia.png`, `03_viste_dietro.png`, `04_profilo_occhio.png`,
  `05_34_occhi.png`, `06_davanti_e_coda.png`, `07_fermo_vivo.mp4`, `08_prova_porto.mp4`, `09_espressioni_denti.png`.
- Salvataggi: v1 (ramo `claude/epic-brahmagupta-7ho04f`), v2, v3 e v4 (ramo `claude/cool-brahmagupta-bnzylj`).

## 10. DA FARE (verranno consegnati in futuro)
> **Nota per la Bibbia:** le parti qui sotto NON sono ancora ultimate. Fino alla consegna valgono solo come piano;
> quando saranno pronte questa scheda verrà aggiornata.
- **Voce (da fare)**: per ora esiste solo un **campione** (`audio/voice/alex/prova_voce.wav`) usato nella prova del
  porto. Da decidere e consegnare: come produrre le battute nuove con lo stesso timbro (il titolare le registra, una
  per battuta, sul copione scritto nel carattere di Alex), lingua (inglese con sottotitoli in italiano, oppure tutto in
  italiano) e livelli audio. La bocca si aggancia da sola a qualsiasi registrazione.
- **Vestiti e accessori (da fare)**: gerarchia dei vestiti in generale (ogni capo = un pezzo con genitore e perno, per
  esempio cappello sulla testa, maglietta sul busto, così segue già le animazioni), poi il guardaroba. Esiste solo una
  prova estetica del vestito da legionario (`characters/outfit_prova.py`, `output/lupo_outfit/00_prova_legionario.png`).
- **Luce di scena per Alex (da fare)**: tinta per notte, tramonto e alba e bordo di luce calda (oggi Alex è colorato
  per il giorno; `lupo_luce.py` lo fa per il lupo vecchio).
- **Altro da completare**: camminata di 3/4 e davanti; giro fluido con le braccia nuove (`lupo_turn.body_turn`);
  tic del foulard; regia scritta come dati nel file del video; unione con i rami del motore 3D e di Santa Lucia.

## 11. Cosa NON fare
- Non modificare il disegno base `lupo_base_v2.py`.
- Niente pollice, niente cuscinetti di profilo, niente zanne lunghe.
- Non usare immagini o video fatti con l'AI: tutto si disegna in codice.
- Non scrivere testo dentro la scena (sottotitoli e grafica sono un livello separato).
- Non coprire il muso di Alex e non metterlo nelle zone sicure.
- Non farlo urlare, saltellare o fare la caricatura dell'italiano.

---

## TESTO DA INCOLLARE NEL PROMPT MASTER

```
ALEX DONGHI (mascotte 8BIT ITALY, v4, approvato il 7/12)
- Chi è: lupo antropomorfo, il "boss buono" del quartiere. Sicuro, sornione, furbo; spiega come si fanno le cose in
  Italia come se ti facesse un favore. Sempre simpatico: un po' simpatico e un po' antipatico, arrogante e umile,
  amore e odio. Arroganza giusta solo sulle cose in cui ha ragione (cibo, tradizioni), mai sulle persone, e sempre
  smontata subito dopo. Umile di nascosto, cuore tenero (nonna, dolci). "Lo odio. Lo amo. È l'Italia."
  In ogni video fa il boss e la perde un po'. Chiude con "Capisci?" detto basso, con l'occhiolino.
- Come si muove: lento, gesti piccoli (zampa sul fianco, indica, occhiolino), tic: si sistema il foulard; pausa e
  sguardo in camera prima della battuta. Niente urla, saltelli o caricature ("mamma mia" vietato). Mai battute
  contro persone reali, città o gruppi.
- Aspetto: lupo blu, pancia, muso, guance e interno orecchie crema, occhi verdi, naso nero lucido, foulard rosso
  (triangolo davanti, nodo sulla nuca). Proporzioni da peluche: testa grande, corpo morbido, gambe corte, coda folta
  con punta crema. Zampe senza pollice. Occhi alla radice del muso: il muso passa davanti all'occhio.
- Pittura: forme morbide, luce da alto-sinistra, toni a gradini con dithering Bayer 4x4, contorno scuro verso lo
  sfondo, linea morbida tra i pezzi, giunti senza linea. Tutto disegnato in codice e ridisegnato a ogni fotogramma.
- Viste: 8 direzioni (davanti, 3/4, profilo, 3/4 da dietro, dietro e le loro speculari); da dietro la coda sta davanti.
  Quando una parte gira davvero si cambia disegno.
- Gerarchia: corpo > bacino > (coda > coda2 > coda3, gambe, busto > (braccia, foulard > nodo, testa > (orecchie,
  guance, muso > (naso, bocca), occhi, sopracciglia))). Pose = spostamento e rotazione attorno al perno, i figli seguono.
- Faccia: espressioni capisci, ma che fai, odio amo, sorriso vero (più quelle base). Bocca 0 chiusa, 1 mezza,
  2 aperta, a tempo col volume della voce; denti a zig-zag smussati avorio con la bocca aperta, niente zanne lunghe;
  punto luce sempre dentro l'iride, segue lo sguardo; ciglia socchiuso, chiuso, chiuso, socchiuso.
- Animazione: pose chiave sulle battute (120 BPM), ease in/out, pixel interi, pose tenute 2 fotogrammi, movimenti che
  si sommano. Fatti: fermo ma vivo (respiro, ciglia, coda a frusta, orecchie), camminata di profilo, gesti (saluto,
  zampa sul fianco, indica, ta-da), parlare, occhiolino.
- Misure: circa 2 m con le orecchie (k 1,45, un terzo dello schermo); sta davanti a tutti; muso fuori dalle zone
  sicure (15% in alto, 20% in basso).
- DA FARE (consegna futura): voce definitiva (per ora solo un campione), vestiti e accessori (gerarchia dei vestiti
  e guardaroba), luce di scena per notte e tramonto, camminata di 3/4 e davanti, giro fluido, tic del foulard.
- Vietato: modificare il disegno base, immagini AI, testo dentro la scena, pollice, zanne lunghe, coprire il muso.
```

## Correzione del 25/12/2026 (chiesta da Andrei, in revisione)
Le orecchie restano sempre attaccate alla testa e si piegano tutte e due verso l'esterno (`apertura` in
`characters/base/lupo_base_v2.py`). Nel ghigno i denti stanno dentro la bocca. Disegno normale invariato.
