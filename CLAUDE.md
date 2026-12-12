# CLAUDE.md: regole del progetto ITALIA 8-BIT VIDEO FACTORY

Brand 8BIT ITALY, firma @8bititaly. Video verticali 9:16 in pixel art 16-bit sull'Italia.
L'utente lavora da iPad e non è uno sviluppatore: risposte in italiano semplice, brevi,
e ogni fase deve consegnare un file da guardare (MP4/PNG) in `output/`.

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

## PERSONAGGI SPECIALI CHIBI 8-BIT (Santa Lucia e futuri: Babbo Natale, Befana, Dante...)
- `characters/chibi.py`: stampo chibi (testa grande, braccia e gambe, gambe larghe, contorno nero 1 px per pezzo,
  ombra automatica di 1 px a destra e in basso). Sprite 48x40 pixel, mappe di lettere = colori della palette.
- Manichino uguale per tutti (testa, busto, gambe, braccia in pose `fianco`, `su`, `lancio`, `incrociate`;
  il braccio sinistro e' lo specchio del destro) + facce (`calma`, `occhi_chiusi`, `furba`).
- Personaggio = palette + pezzi negli slot `dietro`, `sopra_gambe`, `sopra_busto`, `capelli`, `copricapo`, `oggetto`.
- Santa Lucia: veste bianca, mantello rosso, capelli lunghi scuri, aureola; piattino con gli occhi in mano;
  pose `arrivo`, `potere`, `furba`, variante `candele` (corona svedese).
- Foglio: `python3 -m characters.chibi`. Santa Lucia e' il primo personaggio salvato: base per i video futuri.
- Video Santa Lucia: info verificate in `docs/santa_lucia/info.md`, sceneggiatura in `docs/santa_lucia/sceneggiatura.md`.
- Stile ispirato a sprite chibi 8-bit generici: mai copiare personaggi esistenti.
- Vista di profilo (muso a destra): `compose_side(char, step 0-3, arm, face)`, camminata a 4 pose (`WALK`),
  braccio vicino `avanti`/`giu`/`indietro`/`indica`; il personaggio aggiunge i pezzi in `char["profilo"]`.
- Video Santa Lucia in 3D (scelto il 9/12): mondo V3 360x640, Lucia sprite chibi **2x** (circa 17% della larghezza; 3x e' troppo grande, deciso il 9/12) disegnato sopra nel punto
  `anchors()["piedi"]` del luogo. Luogo `world/places/venezia.js` (stazione, fondamenta, canale, ponte, gondola;
  `spec.lucia = [{t, x}]`). Vista "2D" = camera di lato sul canale (pitch 3, mm 90, dist 75); switch 3D = pitch 14,
  yaw -30, mm 36. Prova: `python3 -m tools.santa_lucia_3d` -> `output/santa_lucia/prova3d_*.png`.
  Testo dei cartelli in italiano, cartello a 2x in basso (y 522).
- Il video si fa A PEZZI (un file per luogo, `tools/santa_lucia_<luogo>.py`), poi si uniscono; pezzi comuni in
  `tools/santa_lucia_common.py` (sprite 2x, cartello a dither, stelline attorno a Lucia per TUTTA la scena,
  neve, sbuffi, segni ? ! z, `render()` con stabilizzatore spento nello switch).
- Pezzo 1 borgo (5 s, cartelli 1-2): `python3 -m tools.santa_lucia_borgo` -> `output/santa_lucia/pezzo1_borgo.mp4`.
  Luogo `world/places/borgo.js` (notte, neve, case con persiane, lucine, abete, luna; `spec.lucia=[{t,x,a}]`
  con `a` = quota: Lucia ARRIVA DALL'ALTO; `spec.babbo` = x di Babbo). Finestra del bambino `KID_WIN`
  (ancore `win_*`, `davanzale`): il bambino e' uno sprite ritagliato nel rettangolo della finestra.
  Lucia NON scende dal cielo: esce da una stanza accesa (`LUCIA_DOOR`, anta che si apre con `spec.porta`),
  ritagliata nella porta finche' e' dentro (ancore `door_tl`, `door_br`). Pezzo da 6 s con voce.
- Comparse (Babbo, bambino) PIU' PICCOLE di Lucia: scala 1,5 (`put_sprite(..., k=1.5)`), Lucia 2x.
- VOCE narrante (prova): `engine/audio/voice.py` = Piper TTS (gratuito, locale, `pip install piper-tts`), voce
  femminile italiana "paola"; il modello va in `audio/voices/` (ignorato da git, si scarica da solo).
  `render(..., voice=[(t, testo, velocita')])`; `synth.mix(..., voice=)` abbassa la musica sotto la voce.
  Una frase di cartello letta dura circa 3 s (velocita' 0,82): 12 cartelli + voce non stanno in 30 s.
- DECISO (10/12): video da **60 s con voce** (sceneggiatura v3 `docs/santa_lucia/sceneggiatura_60.md`). Testo della
  voce e parole chiave dei cartelli in `tools/santa_lucia_testo.py` (fonte unica). Stili voce in `voice.STYLES`:
  `svelta`, `calda` (proposto: 49 s di parlato su 60), `racconto`; `warm()` = bassi +3 dB, acuti morbidi, eco corta.
  Prova: `python3 -m tools.santa_lucia_voce_prova` -> `output/santa_lucia/voce_{A,B,C}_*.m4a`.
  Lucia entra ogni volta in modo diverso; l'asinello e' nascosto in ogni scena (tormentone).
  2D = mm 120, dist 75; switch verso destra (yaw 25). Comparse in `characters/chibi.py`: `BABBO_NATALE`, `BAMBINO`,
  facce `perplessa`, `sorpresa` (foglio: `output/personaggi/comparse_foglio.png`).
- Prova animata Venezia (6 s): `python3 -m tools.santa_lucia_venezia_anim` -> `output/santa_lucia/prova_venezia.mp4`.
  Camminata LENTA (6 m in 3 s, 6 fotogrammi a posa) -> si gira (3,15 s) -> switch 3D 3,35-3,70 s -> tenuta eroe.
  Banner "VENEZIA | SANTA LUCIA FS". Lucia cammina SUI PALI in primo piano (`POLES` in venezia.js: passo 1,5 m,
  cima 3 m, saltello a ogni palo). Vetrate della stazione con texture a pixel di vetro azzurro (riflessi bianchi,
  tramonto riflesso in alto). Gondola dietro i pali (z 3,75, parte a x -7, 2,6 m/s).
- Prova porticato (solo fotogramma, richiesta di Giulio): `spec.portico = true` in venezia.js sostituisce le vetrate gialle
  con una loggia gotica (archi acuti a coppie, colonne, quadrilobi, balaustra, muro interno in ombra con porte accese).
  `python3 -m tools.santa_lucia_portico_test` -> `output/santa_lucia/test_portico.png` e `_confronto.png`. Di base e' spento.
- Comparse nuove (60 s) in `characters/chibi.py`: `POVERO`, `POVERA`, `FIDANZATO`, `SOLDATO`, `DANTE`, `RAGAZZA_SVEDESE`
  (+ `CANDLE_ITEM`), facce `arrabbiata`, `felice`; gambe `LEG_POSES` (`seduta`, `seduta2`: Lucia seduta sul bordo);
  quadrupedi di profilo `ASINELLO`, `BUE` con `compose_quad(char, step, blanket)`.
- Pezzo 2 Siracusa (11,5 s, globale 7,0-18,5): `python3 -m tools.santa_lucia_siracusa` -> `output/santa_lucia/pezzo2_siracusa.mp4`.
  Luogo `world/places/siracusa.js` (giorno, anno 304, lastre crema, case con terrazze, tempio dorico, palme, muretto
  per l'asinello; ancore `tetto_dietro`, `tetto`, `muretto`). REWIND 2026->304, Lucia sbuca da dietro la casa bassa
  e si siede sul tetto, switch 3D, raggi su "luce", monete ai poveri, fidanzato arrabbiato. Voce provvisoria (stile C).
- Testo v4 (11/12, 158 parole) in `tools/santa_lucia_testo.py`, voce `allegra` (`T.STILE`): ascolto completo
  `python3 -m tools.santa_lucia_testo_prova` -> `output/santa_lucia/testo_v4_allegra.m4a` (circa 57 s con le pause).
- Pezzo 3 leggende+occhi (11 s, globale 18,5-29,5): `python3 -m tools.santa_lucia_leggende` -> `output/santa_lucia/pezzo3_leggende.mp4`.
  `siracusa.js` con `spec.foro` (niente case, tempio dorico INTERO a z -13 con frontone e gradini) e `spec.wall`.
  Lucia compare in uno sbuffo, corda con soldati e buoi che si spezza (tutti a gambe all'aria), fuoco a pixel
  (`flame`, `fire_ring`), nuvoletta con gli occhioni del piattino che guardano e fanno l'occhiolino.
- Pezzo 4 sole (5,5 s, globale 29,5-35): `python3 -m tools.santa_lucia_sole` -> `output/santa_lucia/pezzo4_sole.mp4`.
  Luogo `world/places/collina.js` (collinetta sul mare, ulivi, pagliaio, sole `spec.sole=[{t,y}]`, `spec.fase`
  giorno/tramonto/notte): TRE passate con la stessa camera fuse a dither Bayer (`S.render(..., frames=)`).
  Lucia prende il sole col lazo e lo tira giu' a strattoni, il sole cade in mare, stelle, switch 3D.
- Pezzo 5 Palermo (10 s): `python3 -m tools.santa_lucia_palermo` -> `output/santa_lucia/pezzo5_palermo.mp4`. Luogo
  `world/places/palermo.js` (banchina, nave a vela `spec.nave=[{t,x}]`, sacchi, citta' con cupole rosse, monte
  roccioso). Alba dal nero, poveri affamati con ciotole, nave che attracca, Lucia spunta dal sacco, arancine.
- TESTO v5 + voce `chiara` (11/12): frasi complete con contesto (v4 troppo scarna). Voce `chiara` = piu' lenta, niente
  filtro caldo (la `allegra` sembrava raffreddata e si mangiava le parole). Parlato 76,5 s: col montaggio circa 85 s.
  Ascolto: `python3 -m tools.santa_lucia_testo_prova` -> `output/santa_lucia/testo_v5_chiara.m4a`.
- DECISO (11/12): TESTO v6 = 60 s, 10 battute (tolti Dante, Svezia, Costantinopoli), 48 s di parlato con voce `chiara`.
  `T.battuta(nome)` per prendere una battuta. Montaggio in `S.PIECES` (pezzo, durata), `S.start()`, `S.progress()`.
- Comparse VIVE: `put_sprite` fa "respirare" di 1 px ogni sprite con scala diversa da Lucia (`S.alive`, `S.NOW`).
- Siracusa piu' colorata (tende a strisce, drappi, buganvillee, panni stesi, vasi di fiori, bancarella di frutta,
  anfore, passanti `walker`), palme folte con fronde che ricadono, OMBRE CHIARE (emisfero 1,75, sole 1,35).
  Palermo: vela a strisce rosse e gialle, bandierine, marinai, barchette colorate, cassette di agrumi, gabbiani.
- MUSICA originale `engine/audio/song_santalucia.py` (60 s, sol maggiore, campanelle, glockenspiel, carillon; sezioni
  allineate ai pezzi; loop). `synth.mix(..., song=)` usa un brano proprio. Ascolto: `output/santa_lucia/musica_santalucia.m4a`.
- Voce: il testo v4 va bene; la voce NO (11/12: troppo veloce, scandisce male). Da rifare prima del montaggio.
  Da riscrivere anche la frase degli occhi ("protegge la vista" non si capisce).
- MONTAGGIO (12/12): 8 pezzi in `S.PIECES` (totale 60,3 s): `pezzo1_borgo` (8 s: MAPPA DEL NORD 0-3,4 s con Lucia che
  saltella tra le citta', poi il vecchio borgo spostato di 2,4 s), `pezzo2_siracusa` (13,3), `pezzo3_leggende` (11),
  `pezzo4_sole` (5,5), `pezzo5_palermo` (8), `pezzo6_viaggio` (5, mappa 2D `tools/santa_lucia_mappa.py`: nave
  Siracusa -> Venezia, asinello a nuoto), `pezzo7_venezia` (4,5, `tools/santa_lucia_venezia.py`), `pezzo8_finale`
  (5, `tools/santa_lucia_finale.py`: Lucia in groppa all'asinello, carote e fieno, bambino che dorme, buio finale).
  Ogni `S.render` scrive `<pezzo>_audio.json` (durata, effetti, voce). `python3 -m tools.santa_lucia_video` unisce i
  video senza ricodifica e rifa' l'audio intero (musica `song_santalucia` + effetti + voce + whoosh a ogni taglio)
  -> `output/santa_lucia/santa_lucia_60.mp4`. Mappa: `M.base_map(view, t)`, `view = (lon, lat, pixel per grado)`.
  Pezzi da rifare con calma col testo nuovo (decisione del proprietario: "dopo"): borgo e Venezia sono adattati.
- CORREZIONI 12/12 (solo fotogrammi, `python3 -m tools.santa_lucia_fix_frames [pezzo]` -> `output/santa_lucia/fix_<pezzo>.png`;
  `S.still_frames()` + `S.stills()` fanno fotogrammi singoli senza video): frase dei buoi con contesto ("Quando i Romani
  vollero portarla via..."), 3 cartelli; Siracusa SENZA rewind (lampo di sole 0,3 s); mappa con coste smussate (Chaikin),
  laghi, Po, Appennini, Elba, Africa; nuvole BASSE `cloudBand()` in pixel.js (quelle alte non si vedevano in 2D);
  chicche: borgo (pupazzo di neve, slitta, lampione), collina (cipressi, fiori, staccionata, barca), foro (cipressi,
  statua, rocchi, anfore), Palermo (cima, lampione), asinello in gondola a Venezia (ancore `gondola`, `gondola_bordo`).
  Voce: nuovi stili `umana`/`umana2` (piu' intonazione, un filo di stanza, tono diverso per frase): prova
  `output/santa_lucia/voce_prova_{chiara,umana,umana2}.m4a`. Da scegliere col proprietario, poi si rifa' il video.
- 12/12 (2): voce `chiara` confermata. Tempio di Siracusa DIPINTO (colonne scanalate, greca, fregio blu/rosso, timpano
  azzurro con statua e acroteri d'oro, vasi blu dipinti); comparse `CITTADINO`/`CITTADINA` (toga, alloro) sui gradini.
  GANCIO: domanda "CHI PORTA I REGALI AL NORD?" nei primi 1,9 s (`hook()` in borgo). Cambi d'inquadratura ogni 3-4 s
  (Siracusa: giro a 5,0 s e stacco sul fidanzato a 10,45; leggende: stacco sul piattino a 8,6, tempi sulla frase nuova).
  Sorpresa a Palermo: l'asinello acchiappa l'arancina. FINALE IN LOOP: banner "E DA TE CHI LI PORTA?", poi si scioglie
  nel primo fotogramma del pezzo 1 (`loop_frame()`): ultimo = primo. Leggende 10,7 s: totale 60,0 s (musica in loop).
  Corretto `S.rays`: il velo del lampo restava acceso prima dei raggi (Siracusa sembrava slavata nei primi 7 s).
- `skyDome` accetta rampe con meno di 8 colori (ripete l'ultimo). Font SANS: aggiunto `=`.
## VIDEO 3D CON SWITCH 2D/3D ("pizza30", primo video ufficiale)
- Tecnica autorevole: `reference/switch_2d_3d.md` (fasi: 2D piatto, innesco, switch 0,5 s, tenuta eroe, ritorno).
- `world/lib/orbitcam.js`: camera a orbita a chiavi `{t, target, dist, pitch, yaw, mm}` (Hermite monotona,
  mm e dist logaritmici). 2D = pitch 90, mm 120; 3D = pitch 50±5, yaw ±20, mm 40-45, dist proporzionale a mm.
- `world/places/pizza_kitchen.js`: cucina, ingredienti, pizza (profilo che passa da palla a disco), forno.
  Dissolvenza ambiente a dither (`patch(..., {vis})`), cottura a dither (`{cook, map2}`), salsa a spirale (`{spiral}`).
  Tutto è funzione pura di t; ogni movimento periodico deve avere periodo che divide 30 s (loop a 0 pixel).
- `engine/film3d.py`: render dei video `"format": "3d"` (render.py lo usa da solo; `--proof` = 15 fps).
  Post in Python: bagliore del forno e tremolio del calore. Controllo loop: t=0 contro t=durata.
- `engine/gfx/overlay3d.py`: titolo d'impatto, etichette ancorate agli oggetti (proiezioni 3D da
  `window.anchorsAt(t)`, `engine/web3d.anchors`), sottotitoli, scintille, firma. Zona sottotitoli y 525-555.
- `engine/audio/song_pizza30.py`: brano originale (seme 3001) in buffer circolare: il loop audio non ha stacchi.
- Contorni del post: per questo luogo `edgeLap 1` (seconda differenza della profondità, niente contorni sui piani).
- Sprite con dissolvenza a dither: `depthWrite: false`, altrimenti il post li riempie di contorno scuro.
- Ritmo: tutte le animazioni seguono il ritmo dell'aggancio: cadute 0,22 s + rimbalzo 0,12 s, switch 0,35 s con orbita eroe.
- I fasci di luce e il pulviscolo non fanno ombra (`userData.noShadow`): altrimenti macchia scura sul tavolo.
- Titolo d'aggancio (hook): parte a 0,3 s, righe che scivolano dai lati, PIZZA esplode a 1,0 s sulla battuta
  (`graphics.title.delays`); camera: push-in rapido 0-1,0 s, rotazione dall'alto 3,4-4,4 s.
- Nella scena 3 il punto di mira della camera è la superficie della pizza (y 0,03): pizza ferma al centro anche in 3D.
- `engine/qa.py`: `python3 -m engine.qa videos/pizza30.json` -> `output/pizza30_qa.txt` (PASS/FAIL, LOOP PASS,
  CONSEGNABILE). Usa `output/<nome>_report.json` e `_anchors.json` scritti dal render.
- Flusso: storyboard + prova -> approvazione del proprietario -> render completo -> QA -> CONSEGNABILE.
- 12/12 (3): MAPPE DAL SATELLITE (le stesse del video Made in Italy): `tools/santa_lucia_sat.py` (rilievo SRTM/NASA
  in `assets/geo/italia`, confini ISTAT delle regioni, palette fissa + Bayer, Mercatore). `M.proj` e `M.base_map(view,
  t, lit=)` ora usano questa mappa (la vecchia disegnata a mano resta come `base_map_old`). Vista viaggio (13,4, 42,2, 38).
  Mappa del Nord: domanda "CHI PORTA I REGALI AL NORD ITALIA?", solo Bergamo -> Verona -> Trento, regioni che si
  accendono d'oro (Lombardia, Veneto, Trentino, poi Friuli ed Emilia-Romagna) con i loro nomi.
  Borgo: Babbo Natale SUL TETTO (`spec.babboTetto`, ancora `babbo` sul colmo) con la RENNA accanto (`C.RENNA`,
  ancora `renna`). Voce borgo: "Al Nord Italia, ...".
- VOCE ESTERNA (Gemini/ChatGPT): copione e tempi in `docs/santa_lucia/voce_esterna.md`. File `01_borgo.*` ...
  `10_finale.*` (o un unico `tutte.*` con 2 s di silenzio tra le frasi) in `audio/voce_esterna/santa_lucia/`:
  `tools/santa_lucia_video.py` li usa al posto di Piper (`V.load_external`: silenzi tagliati, RMS -15,5 dB,
  accelerazione fino al 15% senza cambiare tono se la frase non sta nel suo spazio).
- Da rifare prima di postare: pezzi 1 (borgo), 6 (viaggio) e 8 (finale: il loop usa il nuovo inizio), poi l'unione.
- VOCE SCELTA (12/12 sera): "B vivace" = Chatterbox multilingue (MIT, locale, CPU) con timbro copiato dal video
  Gemini del proprietario (`exaggeration 0.75, cfg_weight 0.35, temperature 0.8, seed 7`, lingua "it"). Controllo:
  trascrizione con faster-whisper + somiglianza di timbro. Ordine nuovo deciso: VENEZIA ALL'INIZIO (domanda), risposta
  nel viaggio, loop finale verso Venezia.
- Cartello di testo: stili `S.CARD_STYLES` (prugna, rosso con neve, abete con agrifoglio, zucchero, notte con lucine),
  scelta in `S.CARD_STYLE`. Prova: `python3 -m tools.santa_lucia_prova_testo` -> `output/santa_lucia/prova_testo2.png` (varianti della 5: 5A grande, 5B neve, 5C lucine, 5D festa, 5E grande festa; `pad`, `lh`, `snow`, `lights`, `flakes`, `bulb`).
- VIDEO FINALE (12/12 sera): ordine Venezia (domanda "PERCHÉ SI CHIAMA SANTA LUCIA?") -> Nord -> Siracusa -> leggende ->
  sole -> Palermo -> viaggio (risposta) -> finale che si scioglie nel primo fotogramma di Venezia. Testo stile `5B_neve`.
  Voce B per tutte le frasi: `<venv>/bin/python -m tools.santa_lucia_voce_b [nome]` -> `audio/voce_esterna/santa_lucia/<nome>.wav`
  (Whisper controlla ogni frase, riprova con altri semi). Nel montaggio le frasi partono al loro tempo ma mai sopra la
  precedente, accelerate insieme quanto basta (x1,06). `python3 -m tools.santa_lucia_video` -> `santa_lucia_60.mp4` e
  `SANTA_LUCIA_SOCIAL.mp4` (Reels/Shorts/TikTok: 1080x1920, 30 fps, H.264 High 4.2, AAC 48 kHz stereo; non va su git,
  e' oltre 100 MB) + `SANTA_LUCIA_COPERTINA.png`. Lettera `É` aggiunta al font SANS.
- MODIFICHE GIULIO (12/12, ora gestisce lui il progetto): titoli in alto `S.banner()` nello stile dei cartelli
  (blu, bordo oro, neve, lucine; piu' grandi dei sottotitoli). Domande d'apertura sotto il titolo: Venezia y 158,
  Nord diviso in due (CHI PORTA I REGALI y 172 / AL NORD ITALIA? y 452). Finale 14,4 s con battuta di Giulio
  ("La notte del 12 dicembre...") e CTA "E te? Hai fatto il bravo quest'anno?" (voce `cta.wav`): Lucia al centro in
  groppa all'asinello, piu' grande, indica, saluta, occhiolino, poi loop su Venezia. Totale circa 69,4 s.
  Gerarchia audio: voce > musica > effetti (`FX_GAIN 0.4` in `santa_lucia_video.py`, `synth.mix(fx_gain=)`).
  Anteprima di un pezzo con la voce vera: `python3 -m tools.santa_lucia_video anteprima <pezzo>`.
- SANTA LUCIA COMPLETATO E PUBBLICATO (12/12): video finale `output/santa_lucia/SANTA_LUCIA_SOCIAL.mp4` (69,4 s, non su git),
  testi social `output/santa_lucia/CAPTION_SOCIAL.md`, copertine `python3 -m tools.santa_lucia_thumb` ->
  `THUMB_9x16.png` (Reels/TikTok/Shorts), `THUMB_4x5.png` (feed Instagram), `THUMB_3x4.png` (griglia profilo).
  Progetto archiviato: non serve altro lavoro, resta come base per i prossimi personaggi.
