# CLAUDE.md: regole del progetto ITALIA 8-BIT VIDEO FACTORY

Brand 8BIT ITALY, firma @8bititaly. Video verticali 9:16 in pixel art 16-bit sull'Italia.
L'utente lavora da iPad e non è uno sviluppatore: risposte in italiano semplice, brevi,
e ogni fase deve consegnare un file da guardare (MP4/PNG) in `output/`.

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
