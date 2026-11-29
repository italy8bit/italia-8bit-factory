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
- Lo stile segue la "Code Render Spec" (sezione 3 del prompt master). Il MASTER VISUAL PROMPT non si modifica.
- Niente testo dentro le scene: HUD, banner, firma e sottotitoli sono un livello grafico separato.
- Zone sicure: 15% in alto (y < 72 nativi) e 20% in basso (y > 384 nativi) libere da cose importanti.
- Niente mascotte lupo, salvo richiesta esplicita.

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
