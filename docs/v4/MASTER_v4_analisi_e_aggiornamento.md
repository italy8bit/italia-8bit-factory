# MASTER v4: analisi dei 3 video e aggiornamento del master prompt

Questo documento ha due parti. La **Parte A** è l'analisi fotogramma per fotogramma (con misure vere) dei tre video. La **Parte B** è il testo da incollare nelle istruzioni del progetto (Master Project Instructions v3 → v4). Le aggiunte al MASTER VISUAL PROMPT sono in una sezione a parte (B1) e **non sono applicate finché non le approvi tu**.

---

# PARTE A: ANALISI

## A1. Misure (strumento `tools/analyze_video.py`, stessi parametri per tutti)

| Misura | Riferimento (spazzolino) | Pizza (2D, 3 piani) | Scooter (3D low poly) |
|---|---|---|---|
| Durata | 32,0 s | 40,0 s | 4,6 s |
| Movimento medio per fotogramma | **7,9** | 3,8 | 14,0 (un solo volo di camera) |
| Fotogrammi fermi | **0 %** | 8 % | 0 % |
| Tagli netti | 6 in 32 s (il resto è camera continua) | 16 | 0 |
| Audio | presente | presente | **assente (silenzio totale)** |
| Tempo musicale | 120 BPM | 120 BPM | n/d |
| Livello audio (RMS / picco) | -15,1 / -2,4 dB | -15,2 / -3,2 dB | n/d |
| Centroide spettrale | 1735 Hz | 2150 Hz | n/d |

Energia per banda (dB relativi al totale, riferimento): sub 20-60 Hz **-8,4**, bassi 60-250 Hz **-1,9**, 250-500 Hz -10,0, melodia 500-1100 Hz -11,4, alti 1,1-4 kHz -15,3, aria 4-10 kHz -21,9.

I valori completi sono in `baseline_metrics.json`.

## A2. Video riferimento "spazzolino elettrico" (Video-10939), cosa fa

**Struttura (tempi approssimati da 48 fotogrammi campionati a 1,5 fps più strisce a 10 fps):**

| Tempo | Cosa succede |
|---|---|
| 0-1,2 s | Titolo "HOW DOES AN ELECTRIC TOOTHBRUSH WORK?" su banner, sottotitolo "128 STROKES EVERY SECOND". Testina enorme in primo piano sul bordo, denti e gengive, spazio con stelle. HUD `REAL SPEED`, contatore 7680 |
| 1,2-1,4 s | Whip di camera verso il manico intero |
| 1,4-2,5 s | Spazzolino in piedi, tenda rossa sullo sfondo. La testina entra con **POP!** (scala con overshoot) |
| 2,5-4,7 s | Parola **CLICK!**, **anelli concentrici** che si espandono, HUD `SLOWING...` con contatore che scende da 7680 a 120, sfocatura di movimento sulla testina |
| 4,7-6,5 s | `64x SLOWER`, banner "IT DOESN'T SPIN", parole **LEFT / RIGHT** a ogni oscillazione, archi tratteggiati che mostrano il verso |
| 6,5-10 s | Capitolo 1 "WHAT SWINGS IT?": la camera **scende** (tilt) dentro il guscio trasparente, etichette PIN, SHAFT, WHEEL, LEVER con linea guida e quadratino |
| 10-16 s | Ingranaggio, leva, "MOTOR'S GEAR"; **orbita** attorno ai pezzi mentre girano, frecce curve. `x2 FASTER!`, tuffo di camera verso il capitolo 2 |
| 16-20 s | Capitolo 2 "INSIDE THE MOTOR": magneti rossi e blu, bobine, anello. `32x SLOWER` |
| 20-25 s | Capitolo 3 "WHAT FEEDS IT?": interruttore, cella 1.2V, bobina di carica con anelli tratteggiati. Poi "ALL TOGETHER", pull-back sul manico intero con etichette HEAD, MOTOR, CELL, GEARS, SHAFT |
| 25-30 s | Tachimetro a lancetta con contatore. Rampa di velocità a gradini: `x2 FASTER!` ripetuto (4, 8, 16, 32, 64, 128), contatore 480 → 960 → 1920 → 3840 → 7680, poi `REAL SPEED` |
| 30-32 s | Pull-back finale dalla bocca, ritorno alla prima inquadratura (**loop**) |

**Cosa lo rende vivo (le cose da imitare):**
1. **Un solo mondo 3D continuo.** Si passa da una parte all'altra con la camera che scende, orbita e si tuffa, non con scene che si sostituiscono. Solo 6 tagli in 32 s.
2. **Mai fermo.** 0 % di fotogrammi fermi. Anche mentre si spiega, la camera deriva lentamente e qualcosa gira, oscilla o pulsa.
3. **Ogni evento ha una "firma" completa:** scatto dell'oggetto con overshoot + parola effetto che entra con rimbalzo + anelli concentrici + suono. Mai un evento muto o un'entrata brusca.
4. **Ritmo a griglia di battiti** (120 BPM, un battito = 0,5 s = 15 fotogrammi). Titoli, etichette, parole effetto e cambi di velocità entrano sul battito. I tagli di capitolo cadono su battute da 2 s.
5. **Materiali leggibili** anche con pochi pixel: guscio di vetro traslucido con riflessi, ingranaggi gialli e arancio con spigoli luminosi, magneti rosso/blu, bobine di rame, plastica bianca con riflesso, mattoni di pietra sullo sfondo, contorni scuri sottili e puntini di luce (specular).
6. **Luce teatrale:** fondo blu notte, luce di bordo (rim light) sui contorni, bagliore morbido sull'azione, stelle e polvere nell'aria.
7. **Etichette con linea guida** che si disegna e si aggancia al pezzo, con piccolo quadratino finale, e che seguono la camera.
8. **HUD vivo:** il testo di stato cambia (`REAL SPEED` → `SLOWING...` → `64x SLOWER`), la barra a segmenti si svuota e lampeggia di bianco al cambio, il contatore LCD scende e sale a scatti.

**Audio (spettrogramma + misure):**
- **120 BPM**, un colpo basso su **ogni battito** (intervallo mediano 0,499 s). Si vede come righe verticali regolari che partono dal basso fino alle alte.
- Energia dominante sotto i 250 Hz (sub 20-60 Hz e basso 60-250 Hz). Il resto è una "melodia" a bande strette tra circa **400 e 1100 Hz** (picchi attorno a 409, 452, 495, 517, 754, 775 Hz), con armoniche luminose fino a 10 kHz: suoni **chiptune "high tone bit"** (onde quadre e impulsive, arpeggi).
- Tra 2,5 e 4 s c'è una **discesa di tono** (tape-stop / glissando verso il basso) in corrispondenza dello slow motion, e verso 28 s un **crescendo di rumore** acuto per l'accelerazione finale.
- Volume costante: RMS circa **-15 dB**, picchi circa **-2,4 dB**.

## A3. Video "scooter" (proto_trastevere), 3D low poly, Claude Code

**Fotogrammi (3 al secondo):** 0-0,7 s volo alto sopra il vicolo con grande bandiera tricolore in primo piano; 0,7-2 s la camera scende e avanza passando sotto bandierine e panni, scooter azzurro in lontananza; 2-3 s lo scooter si avvicina, cielo al tramonto con gradiente arancio-giallo, uccelli; 3-4,6 s **primo piano** dei due passeggeri sorridenti (lei con fascia rossa, vestito giallo a pois).

**Cosa funziona:** vero spazio 3D con profondità, vicolo ricchissimo (persiane verdi, balconi, vasi, bandierine, luci, panni, scooter parcheggiati, sanpietrini), cielo a gradiente con dithering, personaggi riconoscibili e simpatici, grana pixel uniforme (circa 3 px a 1080 px), didascalia e firma al posto giusto.

**Cosa lo separa dal riferimento:**
1. **Audio assente.** Il riferimento vive sulla musica.
2. **Un solo movimento di 4,6 s.** Manca la struttura a battute: nessuna mossa nuova ogni 2 s, nessun "evento".
3. **Nessun colpetto a ritmo:** bandierine, persone, luci, uccelli e scooter si muovono, ma non a tempo e senza accenti.
4. **Nessuna grafica di spiegazione** (HUD, banner, etichette, anelli, parole effetto).
5. **Materiali ancora un po' uniformi:** manca la differenza tra materiali (vetro, ferro, stoffa, pietra bagnata) fatta di riflessi e puntini di luce.
6. **Il volo iniziale è più veloce di quanto si legga** (movimento medio 14 contro 7,9). Meglio due mosse di 2 s con ease in e out che una da 4,6 s.
7. **Non c'è loop** (il finale non torna all'inizio).

## A4. Video "pizza" (pizza_margherita), 2D a tre piani

**Fotogrammi (1 al secondo):** hook con pizza (0-3 s), ingredienti dall'alto (3-7), impasto con mani (7-11), frigo teal (11-15), salsa e mozzarella (15-21), forno con tachimetro (21-29), cucina con pizza e contatore (29-36), ritorno alla pizza con domanda finale (36-40). HUD in alto con tempo, banner, badge capitolo, sottotitoli in riquadro scuro.

**Cosa funziona:** struttura a capitoli, HUD, banner, contatore LCD, tachimetro, firma, audio a 120 BPM con effetti, loop, palette calda coerente.

**Cosa lo separa dal riferimento:**
1. **Scene piatte e frontali.** Nessuna prospettiva che cambia, nessun tuffo di camera. 8 % di fotogrammi fermi; movimento medio 3,8 (metà del riferimento).
2. **Scene che si sostituiscono** (16 tagli, di cui diversi nei passaggi) invece di un mondo continuo.
3. **Gli oggetti non reagiscono ai battiti.** Gli ingredienti compaiono già al loro posto; manca l'entrata con overshoot, l'impatto, gli anelli.
4. **Sottotitoli in riquadro scuro** che chiudono la parte bassa e "rompono" la scena; nel riferimento il testo sta dentro la scena (etichette) e il resto è pulito.
5. **Spesso una sola idea per 3-5 s senza cambio di camera** (ingredienti 4 s, forno 8 s con poca variazione).
6. **Mancano i materiali** (vetro dello sportello, metallo del forno, ceramica, legno) e i dettagli di vita (vapore a tempo, scintille, olio che brilla).

## A5. Sintesi: il "gap" da colmare

| Aspetto | Riferimento | Pizza | Scooter | Obiettivo v4 |
|---|---|---|---|---|
| Spazio | 3D continuo | 2D a piani | 3D | 3D continuo per ogni video |
| Camera | Volo + orbita + tilt, sempre in moto | Quasi fissa | Un solo volo | Nuova mossa ogni 2 s (una battuta), ease in/out |
| Ritmo | Tutto sul battito | Solo HUD e suoni | Nessuno | Colpetti a tempo su più livelli |
| Audio | 120 BPM chiptune high tone | 120 BPM | Assente | Obbligatorio, a specifica |
| Dettaglio | Materiali e luce | Texture ma piatto | Ricco ma uniforme | Ogni elemento ha un materiale |
| Loop | Sì | Sì | No | Sì |

---

# PARTE B: AGGIORNAMENTO DEL MASTER (da incollare)

Le sezioni qui sotto **sostituiscono o integrano** quelle indicate della v3. Tutto il resto della v3 resta com'è.

## B1. MASTER VISUAL PROMPT: aggiunte proposte (da approvare)

Il testo attuale **resta intatto**. Si propone di aggiungere in fondo questo paragrafo, usato quando la scena è in 3D:

> Real-time low poly 3D world, flat-shaded faceted geometry with chunky bevels, every surface covered with hand-crafted pixel-art textures (16x16 and 32x32 tiles, nearest-neighbor, ordered dithering, 3 to 5 tones per material) and a distinct material identity (plaster, terracotta, wood, wrought iron, glass, stone, fabric, painted metal, water, foliage), with small specular highlight dots, thin dark outlines and warm rim lighting. Rich layered sky with at least five dithered gradient bands, drifting pixel clouds, birds and a glowing sun or moon. Dense, lived-in details: houses with shutters and balconies, laundry, plants, props and animated people with distinct clothes. Stepped toon lighting with emissive windows and lamps. Smooth cinematic camera.

Se un'immagine 2D per riferimento deve restare senza 3D, si usa il Master originale senza questo paragrafo.

## B2. Sezione 3B (sostituisce "MOVIMENTO E CAMERA")

**Un mondo continuo, una camera cinematografica.**
- Ogni video è un **mondo 3D continuo**. Si passa da un'idea all'altra con la camera (tuffo, orbita, tilt, pull-back, whip che attraversa un oggetto), non sostituendo una scena piatta con un'altra. Tagli netti: pochissimi (target: massimo 1 ogni 5 s), sempre su una battuta.
- **Mai fermo:** il movimento medio per fotogramma deve stare tra 5,5 e 10 (riferimento 7,9) e i fotogrammi fermi sotto l'1 %. Anche in una "pausa" la camera deriva lentamente e qualcosa vive nella scena.
- **Una mossa principale ogni battuta (2 s = 4 battiti)**, più una mossa secondaria sovrapposta. Mosse ammesse: dolly in/out, orbita, crane su/giù, tilt che segue un elemento, pan, tracking laterale, push-in lento, pull-back finale, whip-pan di 0,3-0,5 s con sfocatura solo sulla direzione del movimento.
- **Mosse motivate:** la camera va verso ciò di cui si parla, mai a caso. Ogni mossa parte da un'inquadratura leggibile e arriva a un'altra leggibile.
- **Ease in e ease out sempre.** Vietato il movimento lineare. Curve ammesse: smootherstep (default), ease-in-out cubica, ease-out-quart per arrivi, ease-in-out sine per derive. Le derive lente usano sine per non avere punti di partenza o arrivo percepibili.
- **Lente e prospettiva:** campo visivo verticale 38-55° per i campi larghi, 25-35° per i primi piani. Cambi di campo visivo lenti e con ease.
- **Parallasse sempre visibile** su tre piani; camera mai parallela alla facciata più grande. Usa linee di fuga (vicoli, ponti, scalinate) per profondità.
- **Colpo di camera su battito forte:** sul primo battito di una battuta e sugli eventi chiave, impulso di +1,5° di campo visivo o spinta di 2-3 % che rientra in 10-12 fotogrammi con ease-out. Mai più di uno ogni battuta.
- **Time ramping** come nel riferimento: `REAL SPEED` → rallentatore (`64x SLOWER`, `32x SLOWER`) → accelerazione a gradini `x2 FASTER!` a ogni battuta → `REAL SPEED`. Il passaggio ha tape-stop e crescendo audio (4B).
- Movimento agganciato alla griglia dei pixel dove serve a evitare tremolio; le rotazioni lente usano sub-pixel solo se il render non sfarfalla (test in QA).

## B3. Nuova sezione 3D "MATERIALI, TEXTURE E LUCI PIXEL"

**Grana:** circa 3 px a 1080 px di larghezza (render nativo 360x640 ingrandito 3x con nearest neighbor). Consegna opzionale "4K pixel" a 2160x3840 con ingrandimento 2x nearest dal master a 1080x1920.

**Ogni elemento ha un materiale.** Nessuna superficie "colore unico":
| Materiale | Texture (16x16 o 32x32) | Come si legge |
|---|---|---|
| Intonaco / stucco | macchie a blocchi e crepe fini | 3-4 toni caldi, dithering, spigoli più chiari |
| Terracotta / tegole | file sfalsate, usura ai bordi | rosso-arancio, ombra bordeaux |
| Travertino / pietra | blocchi irregolari con fughe scure | crema e ocra, poche macchie |
| Sanpietrini | file di piccoli blocchi sfalsati | grigio-viola, riflesso sul bagnato |
| Legno | venature orizzontali | marroni con puntini di luce |
| Ferro battuto | linee sottili scure | quasi nero con un filo di luce |
| Vetro | trasparente con diagonali chiare e bordo luminoso | riflessi bianchi, interno visibile |
| Stoffa / bucato | pieghe a gradini, trama a puntini | colori accesi, ondeggia |
| Metallo verniciato (scooter, pentole) | riflesso a banda e punto speculare | colore saturo, riflesso chiaro netto |
| Acqua | onde a gradini, scintille | blu-teal, luccichio dal sole |
| Vegetazione | ciuffi a blocchi, foglie sfalsate | 3 verdi, controluce |
| Pelle e vestiti | toni piatti con dithering leggero | ombra marcata, dettaglio minimo |
| Neve / ghiaccio | bianco-azzurro con puntini | ombre blu, riflessi |

**Luce a bande (toon)** a 3-4 gradini, luce direzionale calda dall'alto-sinistra, luce di bordo (rim) sui contorni verso la fonte, **bagliore morbido** (glow a gradini) su lampioni, finestre accese e punti d'azione, **puntini speculari** su ogni materiale lucido, contorni scuri sottili.

**Palette globale** di massimo 64 colori, con rampe per ora del giorno (alba, mattino, giorno, tramonto, notte, neve). Applicata con quantizzazione e dithering Bayer finale.

## B4. Nuova sezione "RICCHEZZA DI SCENA" (densità minima per ogni inquadratura)

**Cielo (sempre presente quando si vede):**
- almeno **5 fasce di gradiente dithered** (per il tramonto: viola profondo → magenta → corallo → arancio → giallo oro → crema all'orizzonte);
- sole o luna con alone a gradini;
- almeno **2 livelli di nuvole** a pixel che scorrono a velocità diverse;
- **uccelli** (stormi di 5-12, ali che battono 2-3 volte al secondo con fasi sfalsate, o rondoni, gabbiani, piccioni a seconda del luogo);
- di notte stelle che brillano a ritmo lento e luna;
- in lontananza sagome di cupole, campanili, colline in tinte più chiare (prospettiva aerea).

**Edifici e ambiente:** facciate con **variazione** (altezza, colore, tetto, finestre diverse), persiane, balconi con ringhiera in ferro, vasi di fiori, tende da sole, insegne senza testo, lampioni, panni stesi, cavi con bandierine, fili e grondaie. Strade con sanpietrini, tombini, gradini, panchine, fontanelle.

**Persone (nelle scene di vita):** almeno **3 persone** per inquadratura di strada o piazza, con vestiti, capelli e camminate diversi, gesti semplici (salutare, bere, sfogliare, portare borse, ridere). Proporzioni coerenti fra scene, nessun volto reale.

**Oggetti di scena:** almeno **8 tipi** per inquadratura (scooter, biciclette, vasi, sedie, tavolini, cassette di frutta, gatti, piccioni, bandiere, lanterne, bottiglie, cestini, ombrelloni).

**Micro-animazioni sempre attive:** bucato e bandiere che ondeggiano, fumo e vapore, foglie, luci che sfarfallano piano, acqua, nuvole, ali, tende al vento, tremolio dei fili, particelle nell'aria (polvere dorata, farina, neve, petali).

**Regola dei tre piani:** primo piano (oggetto o elemento vicino, parzialmente fuori fuoco ottico con scala grande), piano medio (soggetto), sfondo (città, paesaggio, cielo). Il soggetto ha sempre una silhouette leggibile.

## B5. Nuova sezione 3E "ANIMAZIONE A RITMO (I COLPETTI)"

**Griglia:** 120 BPM, 30 fps → 1 battito = **15 fotogrammi** (0,5 s), 1 battuta = 4 battiti = 60 fotogrammi (2 s). Ogni evento visivo e sonoro cade su un battito o su una suddivisione (ottavi = 7-8 fotogrammi).

**Livelli ritmici (ognuno ha il suo ruolo):**
| Livello | Quando | Cosa si muove |
|---|---|---|
| Cassa (kick) | ogni battito | oggetti chiave "respirano" a ritmo (scala +3-6 %), lampade e finestre pulsano di luce, scooter e personaggi ondeggiano di un soffio |
| Rullante (snare) | battiti 2 e 4 | colpo di camera, entrata di etichette, parole effetto, anelli |
| Charleston (hat) | ottavi | scintille, bandierine che fremono, piccole particelle |
| Battuta | ogni 4 battiti | accento più grande: nuova mossa di camera, banner, cambio di velocità, uccelli che spiccano il volo |
| Frase | ogni 8 battute | cambio di capitolo o di luogo |

**Anatomia di un colpetto (valori di partenza da tarare a occhio):**
1. **Anticipo** (anticipation): 2 fotogrammi di contro-movimento (scala -2 %).
2. **Attacco:** 3 fotogrammi con **ease-out** fino al massimo (+4-8 %). Il massimo cade **sul battito**.
3. **Rilascio:** 9-12 fotogrammi con **ease-in-out** o molla smorzata (rapporto di smorzamento 0,5-0,7) con un piccolo rimbalzo di -1 %.
4. **Movimento secondario:** parti morbide (cappelli, stoffa, capelli, bandierine, foglie, antenne) seguono con 2-4 fotogrammi di ritardo e oscillano più a lungo.
5. **Squash and stretch leggero** su oggetti elastici o che rimbalzano (+/- 6 %), sempre conservando il volume.

**Regole perché sembri naturale e non macchinoso:**
- **Mai lineare.** Ogni transizione ha ease in e ease out. Ogni entrata ha overshoot (ease-out-back, 8-12 %), ogni uscita ease-in.
- **Variazione:** ampiezza ±15 %, fase sfalsata di 0-3 fotogrammi per oggetto (con seme fisso per la ripetibilità), durata ±10 %. Due oggetti vicini non pulsano mai identici.
- **Gerarchia:** al massimo **3-5 colpetti contemporanei** in una battuta. Il soggetto principale ha l'ampiezza maggiore, lo sfondo la metà.
- **Respiro:** fra un colpetto e l'altro l'oggetto non resta immobile: ha un movimento di fondo lento (sine, periodo di 2-4 s).
- **Gli accenti sono pochi:** un accento grande ogni battuta, non ogni battito.
- **Coerenza con il materiale:** il metallo pulsa di luce, la stoffa ondeggia, il legno trema appena, l'acqua scintilla, il vetro riflette.
- **Anelli, parole e suoni** sono parte dello stesso colpetto: se c'è un impatto grande, ci sono anelli concentrici (3 anelli sfalsati di 3 fotogrammi, linea di 1 pixel che svanisce in 12 fotogrammi), parola effetto e suono.

## B6. Sezione 3C (integrazione, livello grafico come nel riferimento)

- **HUD in alto:** etichetta di stato con testo che cambia (`REAL SPEED`, `SLOWING...`, `64x SLOWER`, `x2 FASTER!`), barra a segmenti che si svuota e **lampeggia di bianco** a ogni cambio di velocità, contatore LCD verde che scende e sale a scatti.
- **Banner titolo** che entra con ease-out-back in 8 fotogrammi (scorrimento da sopra + overshoot) e **esce con ease-in** in 6. Capitoli con badge rotondo. Una parola chiave colorata.
- **Etichette (callout)** con linea guida che si **disegna in 6 fotogrammi**, quadratino finale che pulsa a tempo; la linea segue il pezzo anche quando la camera si muove.
- **Parole effetto** (POP!, CLICK!, LEFT, RIGHT, x2, WOW!) inclinate di 3-8°, entrano con overshoot, restano 12-18 fotogrammi, escono con ease-in.
- **Anelli e archi tratteggiati** per rotazioni e vibrazioni, tachimetro a lancetta con contatore LCD, sfocatura di movimento solo sulle parti veloci.
- **Sottotitoli senza riquadro scuro pieno:** testo bianco con contorno scuro (e parola chiave colorata) in fascia bassa, oppure riquadro piccolo e semitrasparente. Il testo non deve coprire il soggetto.
- Tipografia: pixel serif pesante per i banner, pixel sans per l'HUD, font LCD per i contatori. Firma @8bititaly in basso a sinistra, sempre visibile.

## B7. Sezione 4B (sostituisce "SUONI", numeri misurati dal riferimento)

Specifica misurata su Video-10939 (spettrogramma + analisi automatica). I valori vanno verificati ascoltando.

- **Tempo 120 BPM**, volume costante: **RMS circa -15 dB, picchi circa -2,4 dB** (tolleranza ±2 dB).
- **Cassa e sub-basso su ogni battito:** note/impulso tra **40 e 65 Hz** con coda breve, più corpo 60-250 Hz. È la banda più energetica del brano.
- **Melodia chiptune "high tone bit":** onde quadre e impulsive (duty 12,5-50 %) e triangolari, note tra **400 e 1100 Hz** con arpeggi veloci in ottave più alte fino a circa **3 kHz**; "ping" ad alta frequenza (circa 1,8 e 2,7 kHz) per etichette, contatori e scintille.
- **Percussioni acute:** rumore filtrato (charleston) sugli ottavi, componenti fino a 10 kHz.
- **Effetti a ogni evento grafico**, sempre sul battito: pop (picco di frequenza che sale), click, whoosh (rumore con filtro che sale), ping di scintilla, tick del contatore, impatto con anelli (colpo basso + ping).
- **Discesa di tono (tape-stop)** di circa 1,5 s quando il tempo rallenta; **crescendo di rumore e salita di tono** di 1-2 s durante le accelerazioni `x2 FASTER!`.
- **Ogni video ha audio.** Un video muto non è consegnabile. Musica originale, mai tracce di riferimento. La voce, se c'è, abbassa la musica (ducking).

## B8. Sezione 4C (invariata) e nuova QA

**Loop:** l'ultima inquadratura coincide con la prima. Firma @8bititaly in basso a sinistra.

**Controlli automatici obbligatori prima di consegnare ogni video** (`tools/analyze_video.py`):
- movimento medio 5,5-10 (riferimento 7,9);
- fotogrammi fermi < 1 %;
- tagli netti al massimo 1 ogni 5 s;
- rapporto on/off battito tra 1,03 e 1,8;
- audio presente, RMS tra -17 e -13 dB, 120 BPM ±3;
- ispezione a occhio del foglio di contatto (1 fotogramma ogni 0,5 s): nessuna inquadratura vuota, piatta o con elementi che compenetrano.

## B9. Ritmo di un video tipo da 30-45 s (aggiornamento della "Struttura tipo")

1. **0-2 s:** hook con parola effetto e anelli, camera in moto, prima inquadratura che sarà anche l'ultima.
2. **2-4 s:** rivelazione del soggetto con whip o tuffo di camera.
3. **4-20 s:** 3 capitoli da 5-6 s. Ogni capitolo cambia **mossa di camera** ogni 2 s, introduce etichette e almeno un evento a ritmo.
4. **20-23 s:** "tutto insieme", pull-back che mostra l'insieme.
5. **23-29 s:** rampa di velocità a gradini con contatore o tachimetro, colpo di scena.
6. **Ultimi 2-3 s:** ritorno alla prima inquadratura (loop).

Una sola idea per inquadratura, sempre: ma ogni idea ha una mossa di camera e un evento a ritmo.
