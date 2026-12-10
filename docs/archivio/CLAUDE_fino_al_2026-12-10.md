> ARCHIVIO: questo era CLAUDE.md fino al 10/12/2026. Contiene regole superate dalla Bibbia 1.1 (lupo 3D obbligatorio,
> durata sempre sotto 60 s, QA con tools/qa_report.py, 270x480). Utile solo per i dettagli tecnici e la storia.

# CLAUDE.md: regole del progetto ITALIA 8-BIT VIDEO FACTORY

Brand 8BIT ITALY, firma @8bititaly. Video verticali 9:16 in pixel art 16-bit sull'Italia.
L'utente lavora da iPad e non è uno sviluppatore: risposte in italiano semplice, brevi,
e ogni fase deve consegnare un file da guardare (MP4/PNG) in `output/`.

## REGOLE v4 (valgono per ogni video nuovo; specifica completa: `docs/v4/MASTER_v4_analisi_e_aggiornamento.md`)
- **Griglia 120 BPM a 30 fps**: 1 battito = 15 fotogrammi, 1 battuta = 4 battiti = 60 fotogrammi (2 s),
  ottavi = 7-8 fotogrammi. Ogni evento visivo e sonoro cade su un battito (`engine/motion/beat.py`, `BeatClock`).
  Nota: nel vecchio overlay 2D "beat" nel JSON = 15 fotogrammi, cioè proprio un battito a 120 BPM.
- **Ease obbligatorio**: nessun movimento lineare. Curve in `engine/motion/easing.py` (smootherstep di default).
  Una funzione lineare è ammessa solo se esplicita e commentata (es. scorrimento del tempo).
- **Colpetti a ritmo** (`engine/motion/hit.py`): anticipo 2 f, attacco 3 f ease-out, massimo SUL battito,
  rilascio 9-12 f a molla smorzata, secondario in ritardo 2-4 f, variazione con seme fisso, max 3-5 per battuta.
- **Mondo continuo**: si passa da un'idea all'altra con la camera (`engine/motion/director.py`), una mossa
  principale ogni battuta + secondaria, colpo di camera sul battito forte, deriva quando è ferma.
  Massimo 1 taglio netto ogni 5 s, solo su una battuta.
- **Ogni elemento ha un materiale** (intonaco, terracotta, travertino, sanpietrini, legno, ferro, vetro, stoffa,
  metallo verniciato, acqua, vegetazione, pelle/vestiti, neve). Nessuna superficie a colore unico.
- **Audio obbligatorio**: 120 BPM, cassa e sub su ogni battito, RMS circa -15 dB, picco circa -2,4 dB.
  Gli effetti nascono dalla stessa lista di eventi che muove colpetti e grafica. Un video muto non si consegna.
- **QA obbligatoria prima di consegnare**: `python3 tools/qa_report.py output/<nome>.mp4` (gira da sola alla fine
  di `render.py`). Esito "NON CONSEGNABILE" = non si consegna. Obiettivi: movimento medio 5,5-10, fermi < 1 %,
  tagli <= 1 ogni 5 s, rapporto on/off 1,03-1,8, RMS -17..-13 dB, 120 BPM ±3, loop, foglio di contatto guardato.
- Istruzioni master del progetto (testo unico per tutti i video): `docs/master/MASTER_PROJECT_INSTRUCTIONS_v4.md`.
- Il MASTER VISUAL PROMPT resta intatto. Proposta 3D (non approvata): `docs/master/master_visual_prompt_3d_proposta.md`.
- Dipendenze solo per la QA: `requirements-qa.txt` (scipy, opencv-python-headless). Il motore resta numpy+Pillow+ffmpeg.
- Test automatici: `python3 -m pytest tests/v4 -q`. Tremolio con camera lenta: `python3 -m tests.v4.jitter_camera`.
- Prova v4 (5 s, scooter a Trastevere): `python3 render.py videos/v4_prova_trastevere.json` (circa 3 minuti).
  Builder `italy.trastevere_v4`: camera dal `Director` (`params.camera3d`), colpetti dalla lista `events`
  (`"hit": "scooter"`), rallentatore `params.speed`, etichette agganciate a punti 3D con `project(t, at)`.
- `render.py`: le scene ricevono `events` e `bpm` nei params; `"workers": 4` calcola i fotogrammi in parallelo;
  `"loop": false` solo per le prove (la QA segnala il loop come non richiesto).
- Lezione della prova: con texture fitte anche la deriva lenta "conta" molto nel movimento medio. Mosse corte
  (pochi metri per battuta), camera che aspetta il soggetto invece di inseguirlo, rallentatore nelle parti dense.

## Regole
- Tutto disegnato e animato **in codice**: niente AI per immagini o video, niente API a pagamento.
- Prima di ogni fase: piano in 3-5 righe. Dopo: test reali (`ffprobe`, foglio di contatto, test dei pixel).
- Un commit per fase. Tenere aggiornati `README.md` e questo file.
- Lo stile segue la "Code Render Spec" (sezione 3 del prompt master). Il MASTER VISUAL PROMPT non si modifica
  (unica eccezione, voluta dal titolare in v5: la frase sul lupo ora lo richiede sempre).
- Niente testo dentro le scene: HUD, banner, firma e sottotitoli sono un livello grafico separato.
- Zone sicure: 15% in alto (y < 72 nativi) e 20% in basso (y > 384 nativi) libere da cose importanti.
- **Durata: SEMPRE sotto i 60 secondi** (vale per tutti i video, anche parlati; si sfora solo se lo chiede il titolare).
- **Voce e carattere del lupo**: `docs/lupo_voce.md` (boss di quartiere, voce bassa con raspa, pause prima della battuta).
- **Mascotte lupo 8BIT ITALY in OGNI video** (gancio, chiusura/loop e come guida nel mezzo), sempre il modello
  `world/lib/wolfsdf.js` fedele alle schede `reference/lupo/`. Regole complete: `docs/master/MASTER_PROJECT_INSTRUCTIONS_v7.md`, sezione 3G.
- **Prompt master attuale: v7** (`docs/master/MASTER_PROJECT_INSTRUCTIONS_v7.md`): stili v1/v2/v3, luce fisica per orario,
  cieli, libreria di texture, HOW IT WORKS, set fisso del balcone (sezione 13). Le v4-v6 restano per confronto.

## Stack
- Python 3 + numpy + Pillow + ffmpeg. Nessun'altra dipendenza.
- Risoluzione nativa 270x480, ingrandita 4x nearest neighbor a 1080x1920, 30 fps.
- Export: H.264 `yuv420p`, AAC, `+faststart`.

## Struttura
- `render.py`: comando unico, legge `videos/<nome>.json` e scrive `output/<nome>.mp4`,
  `_contact.png` (foglio di contatto) e `_frame0.png` (primo fotogramma a 1080x1920).
- `engine/`: motore generico (niente di specifico di un video).
  - `video.py`: scrittura MP4 via ffmpeg, `probe()`.
  - `contact.py`: foglio di contatto.
  - `envcheck.py`: controllo ambiente.
  - `px.py`: primitive pixel art (ellisse, rettangolo, poligono, linea, foglia, rumore a blocchi,
    luce da alto-sinistra, `paint(forma, rampa, valore)` con dithering Bayer e contorno scuro), rampe `RAMPS`.
  - `camera.py`: camera a mosse additive (dolly, pullback, tilt, pan, truck, orbit, whip), easing, time ramping (`speed`, `tau`).
  - `scene.py`: `Layer` (profondità z, funzione draw) e `LayeredScene` (composizione, cache, motion blur orizzontale).
  - `stabilize.py`: stabilizzatore anti-fremito per gli zoom lenti.
  - `gfx/font.py`: font bitmap originali (SANS 5x7 con accenti, SERIF pesante, LCD 7 segmenti).
  - `gfx/draw.py`: testo con contorno, parole chiave `*così*`, linee, dischi, maschere.
  - `gfx/components.py`: HUD, banner, badge, callout, parole-effetto, tachimetro, anelli, onda d'urto,
    scintille, ellisse tratteggiata, contatore LCD, firma, sottotitoli (2x, zona y 398-460).
  - `gfx/overlay.py`: legge `subtitle` ed `events` di ogni scena (tempi in battute: 1 battuta = 15 fotogrammi)
    e disegna tutto sopra la scena; `cues()` fornisce i tempi degli effetti sonori.
  - `audio/synth.py`: musica chiptune originale 120 BPM (basso 55-65 Hz su ogni battuta, melodia quadra
    400-1100 Hz), effetti (pop, click, tick, ping, whoosh, boom, riser, swish), tape-stop, mix a -15 dB RMS.
    `render.py` genera l'audio da solo dagli eventi (`Overlay.cues()`); `"audio": false` nel JSON lo spegne.
- `scenes/`: un modulo per builder di scena; espone `build(params, camera)` che restituisce
  un oggetto con `frame(t) -> ndarray (480, 270, 3) uint8`.
  - `kitchen.py`: la cucina condivisa da tutte le scene del video pizza (cielo/borgo z=60, muro z=14,
    piano z=10, basilico in primo piano z=5) e gli oggetti riusabili (tagliere, pizza, bottiglia d'olio,
    ciotola di mozzarelle, pomodori, vaso di basilico, canovaccio, farina).
  - `pizza_hook.py`: scena 1 (e base della scena 7, loop). Vapore, scintille e farina nell'aria
    sono livelli non statici che usano `canvas.t` (tempo di animazione, rallentabile).
- `videos/`: video come dati (JSON). Campi: `name`, `lang`, `subtitles`, `voice`, `contact_every`,
  `scenes[]` con `builder`, `duration`, `params`, `camera` (`focus`, `subject_z`, `moves[]`, `speed[]`).
- `audio/`, `reference/`, `tests/`, `output/`.

## Pixel stabili (regola tecnica, non cambiarla senza rifare il test)
- I livelli NON sono bitmap ingrandite: ogni livello è una funzione `draw(canvas)` ridisegnata a ogni
  fotogramma sulla griglia nativa con la trasformazione `schermo = F + s*(mondo - F - o)`.
- Scala costante (pan, tilt, orbita, whip): spostamento arrotondato a pixel interi di schermo, il livello scorre rigido.
- Scala che cambia (dolly): dithering fisso sullo schermo + stabilizzatore A->B->A solo sui pixel lenti (< 1 px/fotogramma).
- Test: `python3 -m tests.test_jitter [builder]` deve dare 0 oscillazioni.
- Profondità: 10 = piano medio (scala 1, parallasse 1). Sfondo > 10, primo piano < 10.

## Grafica (livello separato, mai dentro la scena)
- HUD sempre in alto (y 6-26): etichetta automatica dalla velocità della camera (REAL SPEED, 64x SLOWER, x2 FASTER!),
  barra a segmenti = avanzamento del video, contatore LCD = tempo (o `hud.counter`).
- Banner sotto l'HUD (y 32), firma `@8bititaly` in basso a sinistra (y 465), sottotitoli sopra la firma.
- Posizioni `at` degli eventi in coordinate del piano medio: seguono la camera.

## Audio
- Picchi: il WAV esce a circa -3 dBFS perché la codifica AAC alza i picchi; misurato sull'MP4 resta sotto -1,5 dBFS.
- Micro-dissolvenze di 20 ms all'inizio e alla fine (senza, l'AAC "spara" un picco sopra 0 dB).
- `mix_safe()` codifica in AAC, misura il picco reale e abbassa il limitatore finché resta sotto -1,5 dBFS.
- Controllo: `ffmpeg -i output/<nome>.mp4 -af astats -f null -` (RMS circa -15 dB, picco circa -2 dB).

## Scene del video pizza (builder)
`pizza_hook` (1, e 7 con `params.loop`), `pizza_ingredients` (2, vista dall'alto), `pizza_dough` (3, frigo a destra
sotto il piano, time ramping), `pizza_sauce` (4, mozzarella a x 436), `pizza_oven` (5, forno a raggi X),
`pizza_finale` (6, pull-back). Il forno sta sotto il piano (x 60-240) in tutte le scene frontali.
Ogni scena entra con un whip-pan da -320 e la 1 e la 6 escono con un whip-pan a +320.

## Montaggio a tempo di musica
- `"bpm"` nel JSON del video (predefinito 120) e `"beat_offset"` (secondi della prima battuta).
- Una scena può avere `"beats"` invece di `"duration"`: i tagli si agganciano al fotogramma più vicino alla
  battuta assoluta (niente deriva). Anche gli eventi grafici usano le battute del BPM del video.
- `"audio": "click"` = clic guida su ogni battuta (controllo); `"audio": false` = traccia muta (la canzone
  la aggiunge l'utente nell'app social).

## Loop
La scena 7 usa `tau_end = 0` (animazioni identiche al fotogramma 0) e la camera finisce nello stato iniziale
della scena 1: `render.py` stampa i pixel diversi tra primo e ultimo fotogramma (deve essere 0).
Il sottotitolo della scena 1 parte dalla battuta 1 e quello della 7 finisce prima: così anche la grafica coincide.

## Comandi
```bash
python3 -m engine.envcheck            # controllo ambiente
python3 render.py videos/test_card.json
python3 render.py videos/test_layers.json   # prova camera e parallasse
python3 render.py videos/pizza_scena1.json  # scena 1 pizza (riferimento)
python3 render.py videos/pizza_margherita.json   # video completo (40 s, 7 scene)
python3 -m tests.checklist videos/pizza_margherita.json   # checklist di qualità (sezione 7)
python3 render.py videos/test_gfx.json      # prova di tutti i componenti grafici
python3 -m tests.test_jitter pizza_hook test_layers   # test pixel stabili
```

## MONDO 3D LOW POLY (video "how italy must feel like...")
Specifica: prompt `prompt_claude_code_mondo_3d_lowpoly.md` (fasi 1-7). Stack scelto e verificato:
- **three.js** (copia locale in `world/vendor/three`, MIT) dentro **Chromium senza schermo** (Playwright di Node,
  WebGL2 software SwiftShader: `--use-gl=angle --use-angle=swiftshader`). Nessuna scheda grafica serve.
- Rendering **deterministico**: `world/main.js` espone `setup(spec)` e `renderFrame(t)`; il tempo arriva solo da fuori.
- `engine3d/runner.cjs` serve `world/`, apre il browser e scrive i fotogrammi RGB grezzi su stdout.
- `engine/web3d.py`: `frames(spec, times)` li legge in Python (poi grafica, audio, ffmpeg come per i video 2D).
- Risoluzione nativa **360x640**, ingrandita **3x nearest** a 1080x1920 (`VideoWriter(size=..., scale=3)`).
- Pipeline pixel (`world/lib/pixel.js`): texture procedurali 16/32 px con Bayer (`TEX`), materiali toon a 4 gradini,
  cielo a bande dithered, post-filtro: contorni (profondità + normali) e palette fissa a 64 colori
  (`world/palette.json`, generata da `python3 -m engine.palette64` insieme a `world/ramps.json`).
- Luoghi: un modulo per luogo in `world/places/<nome>.js` con `create(spec, ctx)` -> `{scene, camera, update(t)}`.
- Inquadrature come dati in `shots/`, montaggio in `videos/`.
- Prova di fattibilità: `python3 -m tests.spike3d` (output/spike3d.png e .mp4, tempi).
- Tempo misurato (Fase 1): circa 160 ms a fotogramma = circa 5 s di calcolo per secondo di video.
- Look scelto (Fase 2): versione **B** = colori pieni e saturi (sat 1.2), dithering del filtro solo nei passaggi
  (ditherBias 0.55), luce toon a 4 gradini, ombre nette `BasicShadowMap`, nebbia a 4 gradini.
- `THREE.ColorManagement.enabled = false`: i colori nel codice sono già quelli della palette (niente conversioni).
- Il cielo (`skyDome`) segue la camera (altrimenti viene tagliato dal piano lontano).
- Texture: mipmap "nearest" in lontananza + stabilizzatore A->B->A (`engine/web3d.stabilized`) per il formicolio:
  `python3 -m tests.jitter3d lookdev B` (grezzo circa 3,7% dei pixel, dopo lo stabilizzatore 0).
- Tempo (Fase 2): circa 4 s di calcolo per secondo di video.
- Fase 3: luoghi `colosseo` (anche `time: "notte"`), `milano`, `trecime` in `world/places/`; camera a chiavi con
  `world/lib/cam.js` (Catmull-Rom, focale in mm, lieve "a mano"); folle a blocchi e piccioni in `world/lib/people.js`.
  Inquadrature in `shots/*.json`. Tempi misurati: 5-9 s di calcolo per secondo di video.

## NPC DEL MONDO (6 abitanti, 2.5D come Alex Donghi)
- `characters/npc_base.py` = BASE PIATTA (manichino) da cui partono tutti gli NPC (anche futuri, di altre epoche):
  primitive e pittura di Alex, proporzioni `ETA` (testa ovale, collo, busto a uovo `uovo()`, niente arti; bambini
  circa 0,7 degli adulti), volto vivo, animazione. Foglio `python3 -m characters.npc_base` -> `output/npc/02_npc_base.png`.
- `characters/npc.py`: bimbo, bimba, uomo, donna, nonno, nonna = dati (`NPC`) + vestiti + capelli sopra la base.
  I vestiti sono disegnati sulle misure `VESTI_REF` e scalati con `c.ux`/`c.uy`.
- `draw(F, nome, x, g, k, vista="davanti"|"dietro", lid, talk, hover)`.
- Volto vivo: `palpebra(f, nome)` (sequenza di Alex socchiuso-chiuso-chiuso-socchiuso, ognuno sfasato;
  gli anziani a volte due battiti), bocca `talk` 0 chiusa / 1 / 2 / 3 (con denti), `bocca_da_volume(v)`.
- Fluttuazione: `fluttua(f, nome)` = chiavi sulle battute (sale 3 unità in 1 battuta, scende in 1: velocità x2
  approvata il 7/12), ease in/out
  smoothstep come `alex_anim`, pixel interi, pose a due, ombra che si stringe.
- Foglio: `python3 -m characters.npc` -> `output/npc/01_npc_sheet.png`. Test: `python3 -m tests.test_npc`.
- Prova di misure (7/12): `tools/npc_prova_vicolo.py <sfondo.npy>` -> `output/npc/03_prova_vicolo.mp4` (5 s, giorno,
  vicolo v3 `tools/v3/vicolo.js`, camera che scorre a 0,6 m/s; Alex cammina su z=0, NPC davanti alle case).
  Scala nel mondo: NPC adulto 1,45 m alla testa (`NPC_M`), bimbi circa 1,05 m; Alex `ALEX_K` (1,45 = circa 2 m con
  le orecchie). `--scala` -> `output/npc/04_scala_alex.png` (Alex a k 1,25 / 1,45 / 1,65 accanto agli NPC).
- MISURE APPROVATE (titolare, 7/12, salvataggio "NPC v1"): Alex `ALEX_K = 1,45` (circa 2 m con le orecchie, un terzo
  dello schermo); NPC adulto 1,45 m alla testa, bimbi circa 1,05 m, anziani circa 1,35 m (`NPC_M`). I 6 NPC sono approvati.
- REGOLE NPC DA SEGUIRE SEMPRE quando si scrivono video con gli NPC: leggere `docs/NPC_BIBBIA.md` (scheda ufficiale).

## LUPO V2 (mascotte 2D, richiesta dal titolare il 6/12)
- Nome della mascotte: **Alex Donghi** (nome e cognome, deciso dal titolare il 7/12). Salvataggi: "Alex Donghi v1" (ramo `claude/epic-brahmagupta-7ho04f`) e "Alex Donghi v2" (ramo `claude/cool-brahmagupta-bnzylj`:
  gerarchia a strati + viste da dietro, 7/12)
  (lupo nudo: davanti, 3/4, profilo; zampe e testa di 3/4 sistemate; gambe e piedi messi da parte).
- Il lupo resta in 2D (niente 3D): disegnato in codice, si lavora "parte per parte" (mani, braccia, gambe, testa, coda).
- Scheda: `characters/LUPO_V2.md`. Disegno base `characters/base/lupo_base_v2.py`: NON si modifica, le parti nuove
  si aggiungono da fuori. Gli scenari (porto, paesello) servono solo come riferimento o sfondo.
- Regola delle parti: ogni parte ha più disegni (viste) con lo stesso perno; la rotazione ritocca solo l'angolo,
  quando la parte gira davvero si cambia disegno (scambio di disegni).
- È una ZAMPA, non una mano: niente pollice (deciso dal titolare). Proporzioni da peluche: zampa tonda e cicciotta
  da ogni lato, polso più stretto; pieghe delle dita sempre dentro la sagoma.
- Zampe davanti e di 3/4: `characters/lupo_mani.py` (`Arm`, `HANDS`, `paw_parts`, `POSES`, `POSES_34`, `draw_front`,
  `draw_34`), test `python3 -m tests.test_mani`. Rollio della zampa: 0 dorso, 90 di lato, 180 palmo; di 3/4
  (`new_arms(turn=45)`) la zampa vicina mostra più dorso, quella lontana più palmo.
  Le specifiche vecchie `(a1, a2, "mitt")` passano al disegno base: pose vecchie identiche al pixel.
- Zampe di profilo (90°): `draw_side(F, x, g, k, (vicino, lontano))`, pose `POSES_SIDE`. Corpo = profilo approvato
  (`lupo_walk.frame` fermo, si sostituisce solo `Lw.arm`); il braccio gira nel piano dello schermo (a1 = 90 giù,
  meno di 90 in avanti), braccio x0,88 e avambraccio x0,82; la zampa è la stessa girata di 90° (vicina dorso,
  lontana palmo). Il saluto sta sotto il muso per non coprire la faccia.
- Le stesse pose nelle tre viste: `VIEW_POSES`, foglio `output/lupo_mani/06_tre_viste.png` (`sheet_views`).
- Di profilo i cuscinetti NON si vedono (deciso dal titolare): zampe aperte e lontane mostrano il dorso.
- DA RICORDARE (titolare): quando faremo il movimento, aggiornare le braccia del giro (`lupo_turn.body_turn`)
  con le zampe nuove (ora usa ancora le braccia vecchie).
- 3/4: le gambe sono due pezzi uniti (la lontana dietro, più scura, a x 9,5), senza il taglio tra le due.
- Gambe e piedi: `characters/lupo_gambe.py`, test `python3 -m tests.test_gambe`. Catena anca -> ginocchio -> caviglia
  -> piede come le braccia: `Leg(knee=(avanti/fuori, su), ankle=(avanti/fuori, su), foot, fa, over)` = spostamenti
  dalla posa in piedi (anca dal corpo, ginocchio e caviglia dal suolo); `knee=None` = cinematica inversa.
  `drop` abbassa/alza il corpo (+ giù). Piedi `piatto`, `punta`, `pianta` (cuscinetti solo con la pianta verso chi
  guarda, es. seduto); di profilo il piede ruota (`fa`, + punta giù) e sulle punte le dita restano piatte a terra.
  `body_front`, `body_34`, `body_side` (profilo: sostituisce `Lw.leg` e, da seduto, `B.tail`); `Leg()` = in piedi =
  disegni approvati identici al pixel. Pose `LEG_POSES` (in piedi, gambe larghe, passo, punte, piegato, ginocchio su,
  salto, seduto) per le tre viste; fogli `output/lupo_gambe/01_piedi.png`, `02_gambe_tre_viste.png`.
- Viste base: davanti 0°, 3/4 45°, profilo 90°.
- Testa di 3/4 corretta (`characters/lupo_34.py`, costanti `EYE_NEAR`, `EYE_FAR`, `EAR_NEAR`, `EAR_FAR`): gli occhi
  stanno davanti e scivolano verso il muso (lontano più stretto, sopracciglio tagliato sulla testa), le orecchie
  stanno dietro gli occhi e scivolano verso la nuca (lontana dietro, scura, se ne vede il dorso). Sparito il
  rettangolino chiaro sull'orecchio. `prima=True` ridisegna la versione vecchia (solo per il confronto).
  Foglio `output/lupo_testa/01_testa_34.png`, test `python3 -m tests.test_testa34`.
- Giro continuo (`lupo_turn.head_turn`): occhi, orecchie, muso, naso e bocca passano per TRE disegni approvati,
  davanti (0°), 3/4 (45°, costanti di `lupo_34`) e profilo (90°), con `key3(th, v0, v45, v90)` (curva morbida
  senza rimbalzi). A 45° il giro ha occhi e orecchie della testa di 3/4 (test in `tests.test_testa34`).
## MONDO 3D LOW POLY (tutti i video recenti) - essenziale
Dettagli completi, prove e numeri: `docs/NOTE_TECNICHE.md` (leggere SOLO la sezione che serve, cercando il titolo).
- **three.js** locale (`world/vendor/three`) in **Chromium senza schermo** (SwiftShader). `world/main.js`: `setup(spec)`,
  `renderFrame([t, tau])`; `engine3d/runner.cjs` -> `engine/web3d.py` `frames(spec, times)`. Render deterministico.
- Luoghi: `world/places/<nome>.js` con `create(spec, ctx)` -> `{scene, camera, anchors, update(t, tau), post}`.
  Video come dati in `videos/*.json` col blocco `"world3d"` (`render.py` usa `engine/world_video.py`).
- `THREE.ColorManagement.enabled = false`; colori dalla tavolozza `world/palette.json` (64), rampe `world/ramps.json`.
- Animazioni d'ambiente periodiche in `loop_period` (8 s): loop 0 pixel tra primo e ultimo fotogramma.
- Prova veloce senza video: `python3 -m tests.still_world videos/<v>.json 0.5,1.5 output/x.png`.
- Controllo qualità: `python3 -m engine.qa output/<nome>.mp4` (CONSEGNABILE / NON CONSEGNABILE).

### Stili (`styles/*.json`, `"style"` nel JSON del video)
- **v1** predefinito (270x480 x4, toon, contorno scuro). **v2** "illustrazione" (360x640 x3, PBR opaco, filo di luce,
  glow a pixel, denoise, ombre morbide, AO). **v3** = v2 renderizzato 540x960 + grade oro/blu + palette dall'immagine;
  grade "estate mediterranea" sempre attivo (colori vivi, lupo escluso; `"palette": "base"` lo spegne).
- **Cielo della libreria in OGNI video** (`"sky": "alba|giorno|tramonto|notte"`, `{"hour": h}`, `"auto"`, oppure
  `{"timeline": [[t, nome], ...]}` per passaggi graduali). Il cielo comanda la luce: schede in `styles/lights.json`
  applicate a tutti i luoghi da `world/lib/lighting.js` (sole, emisfero, riempimento, luci `userData.practical` =
  'lamp' | 'window' | 'fountain'). Interni: `interior: true` nel luogo.
- Oggetti senza alone: `userData.noGlow = true` (il lupo sempre).

### Lupo (obbligatorio, regole in `docs/master/MASTER_PROJECT_INSTRUCTIONS_v7.md` sez. 3G)
- Modello unico `world/lib/wolfsdf.js` (`createWolfSDF({outfit})`, `pose`, `face`, `reach`, bocche `MOUTH_SHAPES`),
  colori `WOLF_COLORS` aggiunti con `paletteAdd`. Il vecchio `wolf.js`/`mascot.js` non si usano per i video nuovi.
- Zampe sempre APERTE (mai un dito solo teso). Bandana a fiocco con contorno scuro.

### Decisioni del titolare (non riproporre il contrario)
- SCARTATI: "bibbia delle texture" a percentuali; cielo "giorno" più chiaro e alberi più chiari (annullati); cipressi
  a cono appuntito (solo smussati a fiamma). Mai nomi di marchi (es. scooter generico anni '60).
- v3 aggiornato col grade "estate" (3/12, approvato). In attesa di scelta: prove di palette, profondità, palette di riferimento ligure, golden hour (vedi note tecniche).
- Palette "azzurro pop" (`engine/gfx/grade.py`) solo per le battute importanti del lupo, non ancora collegata.
- Abilità Anatomy (`.claude/skills/anatomy/`) solo se il titolare la chiede.
- HOW IT WORKS: solido -> traslucido con etichette (pausa ferma 1,5 s) -> funzionamento -> di nuovo solido, dissolvenze
  a puntini Bayer fissi, sfondo blueprint v2. Fatti SOLO da fonti attendibili, 2 conferme per fatto, salvate in
  `docs/fonti/<oggetto>.md` prima di fare la scena.
- Nuvole lente (1/2/3 px nativi al secondo). Testi dei blueprint allineati a sinistra, titolo "HOW IT WORKS".

### Indice delle note tecniche (`docs/NOTE_TECNICHE.md`)
| Argomento | File principali |
|---|---|
| Video caffè (parlato, voce Kokoro/Google TTS, regia a battute) | `videos/coffee*.json`, `world/places/coffee.js`, `tools/build_coffee_talk.py`, `engine/tts.py` |
| Roma antica 64x | `videos/rome.json`, `world/places/rome.js`, `world/lib/romans.js` |
| Bar in montagna, Napoli gangster | `world/places/mountain_bar.js`, `napoli_alley.js` |
| Lupo: costruzione, ossa, occhi, bocche | `world/lib/wolfsdf.js`, `tests/wolf_sheet.py`, `tests/wolf_mouths.py` |
| Font ARCADE, blueprint, HUD v2 | `engine/gfx/arcade_font.py`, `blueprint.py`, `hud_v2.py` |
| Cieli 2D e nuvole | `engine/gfx/sky.py` |
| Libreria texture, acqua, finestre, oggetti | `assets/`, `engine/library.py`, `world/lib/library.js` |
| Particelle three.quarks | `world/lib/particles.js` |
| HOW IT WORKS moka (2D e 3D) | `tools/how_it_works_*.py`, `world/places/howitworks_moka.js` |
| Set balcone | `world/places/balcone.js`, `videos/balcone_v2.json`, `tools/set_sheet.py` |
| Glow, denoise, palette, profondità, golden hour | `engine/gfx/glow.py`, `denoise.py`, `grade.py`, `tools/*_test.py` |
| Luce fisica per orario, interni | `styles/lights.json`, `world/lib/lighting.js`, `tools/light_times*.py` |
| Paesaggi: campagna toscana, porticciolo ligure; cielo continuo v2/v3 | `world/places/campagna.js`, `porto.js`, `world/lib/landscape.js`, `tools/landscape_light.py` |
| Storyboard | `tools/storyboard*.py` |
| Prova lupo blu in 10 scenari, interni (cucina, salumeria, barbiere, trattoria, salotto) | `tools/lupo_blu_scenari.py`, `world/places/interni.js`, `characters/` (copie) |
| LUPO V2 (2D) al paesello 3D: cammina, si gira, saluta, parla, espressioni, dolly zoom, salto | `tools/lupo_paesello.py`, `characters/LUPO_V2.md`, `world/places/paesello.js` (`camFrames`) |
| Fogli degli orari (solo sfondi v3, 4 orari x 4 scenari, per la Bibbia dello stile) | `tools/fogli_orari.py` -> `output/fogli_orari/` |

### Da fare (aperto)
- Prossimo giro sul video parlato: tempi più lenti, recitazione più ampia (vedi note tecniche, "Da fare").
- Il video del caffè usa ancora il vecchio balcone di `coffee.js`; braccia del lupo a talk 0:17.
- Paesaggi: al tramonto il lupo in controluce è quasi nero e il mare del porto è scuro all'alba/tramonto: da decidere.
- Ogni nuova sezione dettagliata va in `docs/NOTE_TECNICHE.md`; qui solo regole, decisioni e una riga d'indice.

## Reference fotografiche
- Prova col lupo: `python3 -m tools.lupo_paesello` (LUPO V2 2D incollato nel paesello 3D, 5 scene, 34 s).
- `reference/paesello/`: foto dell'utente (paese veneto) + `NOTE.md` con elementi, spazi e forme.
  Usarle per dettagli e composizione, mai per copiare la foto. La palette in `NOTE.md` NON va usata.
- Altri luoghi: `reference/verona/`, `napoli/`, `lago_garda/`, `venezia/`, `campagna/`, `mare/`, `varie/` (luogo non indicato).
- Le foto arrivate di lato vanno raddrizzate prima di salvarle.
- Le foto PNG arrivate dall'iPad si salvano in JPG (qualità 88) per non appesantire il progetto.
- Marchi, loghi, scritte, targhe e personaggi visibili nelle foto non si riproducono mai.
- Altre foto arriveranno: stessa struttura `reference/<luogo>/foto/` + `NOTE.md`.

## VIDEO SANTA LUCIA (stile v3, 6/12): per ora solo i fotogrammi delle 8 scene
- Prompt: `prompt_video_santa_lucia.md` (titolare). Fonti verificate: `docs/fonti/santa_lucia.md`.
- Lupo: il LUPO V2 2D della sessione "Progettazione lupo 2D/2.5D" (ramo epic-brahmagupta, zampe e gambe nuove),
  NON il lupo 3D `wolfsdf.js`: richiesta esplicita del titolare per questo video. Pose in `tools/santa_lucia_lupo.py`
  (zitto, ta-dà, indica, stupito, carota, cucchiaio di cuccìa, occhiolino), oggetti in mano aggiunti da fuori.
- Mondo unico `world/places/santa_lucia.js`: Italia in miniatura (lon/lat -> metri, 1 m = 4 km, Brescia = origine)
  con tre luoghi a grandezza vera: paese innevato del Nord (piazza, davanzale con apertura vera, vicolo di Santa
  Lucia con l'asinello), Siracusa antica (tempio dorico, lucerna), porto di Palermo (nave del 1646, cuccìa).
- `python3 -m tools.santa_lucia [--only 1,3] [--raw]` (circa 20 s) -> `output/santa_lucia/santa_lucia_scene.png`
  (foglio 4x2) e `scena_<n>.png` 1080x1920. Lupo posato coi piedi sullo schermo (`feet`, punto del suolo calcolato)
  o nel mondo (`pos`); nelle scene 1 e 8 è fuori dalla finestra, ritagliato sull'apertura vista da dentro.
  Controllo automatico: avvisa se sottotitolo o testo toccano il viso del lupo.
- Font: aggiunto il segno "=" (SANS e SERIF) per "LUX = LIGHT".
- Gerarchia a strati (dal 7/12): tabella dei pezzi `characters/ALEX_PEZZI.md`, inventario automatico
  `python3 -m characters.alex_inventario` (registra il lupo mentre si disegna: strato = ordine di pittura) ->
  `output/alex/01_inventario_strati.png`. Gli strati si dipingono in ordine sulla STESSA tela (il contorno dipende
  da cosa c'è sotto) e i giunti restano morbidi sui perni (`joins`).
- Gerarchia fase 2: `characters/alex.py` (`GERARCHIA` pezzo -> genitore + perno, `STRATI` ordine di pittura,
  `draw(F, x, g, k, "profilo"|"34", posa={pezzo: (dx, dy, gradi)})`). Pezzi fusi = "pelle unica": più pezzi con la
  loro forma, dipinti in un solo strato (testa = cranio + guance + muso). Posa vuota identica al pixel:
  `python3 -m tests.test_alex`. Foglio `output/alex/02_gerarchia.png`.
- Viste da dietro (fase 3): `draw(..., "dietro")` (= `B.body_front(back=True)` con braccia nuove, identico al pixel),
  `"34dietro"` (sagoma del 3/4 con la profondità rovesciata: muso dietro il cranio, coda davanti) e
  `specchio=True` (coordinate ribaltate, non l'immagine: luce da sinistra). Coda davanti al corpo (titolare).
  Foglio `output/alex/03_viste_dietro.png` (dietro 180, 3/4 da dietro 225, profilo altro lato 270).
- Profilo (7/12, approvato): occhio alla radice del muso (`EYE_SIDE` in `characters/alex.py`), il muso sta davanti
  e il dorso del naso passa sopra l'angolo dell'occhio; sopracciglio sull'arcata. `occhio_v1` = versione di prima.
- 3/4 (7/12, approvato): stessa regola, occhi alla radice del muso (`EYE34`), il muso copre l'angolo dell'occhio
  lontano, sopracciglia sull'arcata (`BROW34`). `occhio34_v1` = versione di prima.
- Vista davanti a strati + coda a segmenti (fase 4, 7/12, approvato): `draw(..., "davanti")` identica al pixel al
  lupo approvato; coda `coda -> coda2 -> coda3` in tutte le viste, sempre una sola sagoma. Foglio
  `output/alex/06_davanti_e_coda.png`. Ora Alex ha 6 viste a strati (davanti, 3/4, profilo, dietro, 3/4 dietro, altro lato).
- Animazione fase 1 "fermo ma vivo" (7/12, approvato): `characters/alex_anim.py` (pose chiave sulle battute, clip
  `respiro`, `coda`, `orecchie` + ciglia, si sommano; pixel interi, pose a due). Video `output/alex/07_fermo_vivo.mp4`,
  test `python3 -m tests.test_alex_anim`. Salvataggio "Alex Donghi v3".
- Primo video di prova (7/12, salvato): `tools/alex_prova_porto.py <sfondo.npy>` -> `output/alex/08_prova_porto.mp4`
  (porticciolo di giorno dal ramo dello stile v3, Alex cammina, si gira, saluta e parla con la voce del titolare
  `audio/voice/alex/prova_voce.wav`, bocca a tempo col volume). Camminata nella gerarchia: `opzioni["passo"]`.
- Carattere ed espressioni (7/12, approvato, salvataggio "Alex Donghi v4"): scheda `characters/ALEX_CARATTERE.md`;
  `EXPR_ALEX` (`capisci`, `ma che fai`, `odio amo`, `sorriso vero`), bocca che parla in tutte le viste, denti da lupo
  smussati, punto luce fisso negli occhi (test in `tests.test_alex`). Foglio `output/alex/09_espressioni_denti.png`.
- **Scheda per la Bibbia ufficiale**: `docs/ALEX_BIBBIA.md` (chi è, aspetto, viste, gerarchia, faccia, animazioni,
  misure, reference, asset, DA FARE: voce, vestiti, luce di scena) con il testo da incollare nel prompt master.
