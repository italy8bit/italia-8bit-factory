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
- Niente mascotte lupo nei video, salvo richiesta esplicita (la scheda del lupo esiste: vedi sotto).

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

## MASCOTTE LUPO (scheda modulare per il 3D)
- **LUPO V2 = BASE UFFICIALE = Lupo base v2** (scheda completa e come portarlo in altri branch: `characters/LUPO_V2.md`) (approvato, proporzioni decise dal titolare): riferimento
  `reference/lupo_base/lupo_base_v2_riferimento.jpg`, ricostruito in codice in `characters/base/lupo_base_v2.py`
  (copia fissa di `characters/lupo3.py`, non modificare) e immagine `reference/lupo_base/lupo_base_v2_3viste.png`
  (palette `notte`, occhi `verde`). Rispetto alla v1: ciuffo in testa più piccolo (crema con ombra), 3 basette per lato
  con le punte all'insù, pancia tonda da mascotte (busto basso 23x17,5, crema 16x20),
  guance piene, mento liscio, piedi blu con 3 unghie (niente crema), zampette con cuscinetti (palmo davanti, dorso
  dietro), di profilo la zampa sta davanti al petto, coda con punta crema a zig-zag, ciuffi sulla nuca.
  Confronto: `output/lupo_base/00_riferimento_vs_codice.png`. La v1 (`lupo_base_v1.py`) resta solo come storico.
- **Animazione, fase 1 = SCHELETRO 2D** (`characters/rig.py`, sul Lupo base v2): giunti di riposo presi dai punti reali del disegno base
  (spalla/gomito/polso da `arm_chain`, braccio 17 + avambraccio 15, tubi delle gambe, centro testa, perni orecchie, curva della coda), ossa con gerarchia
  e limiti (gradi, piano dell'immagine), lati ANATOMICI (`_l` = sinistra del lupo: davanti sta a destra dello schermo;
  di profilo si vede il lato destro). Viste `front` (27 ossa, 25 mobili), `side` (20), `back` (= front specchiato,
  stessa posa). `solve(vista, posa)` = cinematica diretta, `clamp()` = limiti, `world()` = coordinate schermo.
  Foglio: `python3 -m characters.rig_sheet` -> `output/lupo_base/01_scheletro.png`.
  Test: `python3 -m tests.test_rig` (lupo base identico all'immagine approvata, giunti = disegno, FK, simmetria).
- **Fase 2 = POSE** (`characters/lupo_pose.py`, vista davanti): `draw_front(F, x, g, k, posa)` con la posa di `rig.py`
  (braccia -> `arm_chain`; testa inclinata = coordinate ruotate attorno al collo con `rotated()`, forme ridisegnate;
  zampa sopra la spalla -> disegnata davanti alla testa). Posa vuota = lupo base (test in `tests.test_rig`).
  Foglio `python3 -m characters.lupo_pose` -> `output/lupo_base/02_pose.png` (T, braccia giù, saluto, testa inclinata). Zampa abbassata (punta verso il basso) = dorso, non palmo.
- **Kit di montaggio** (`characters/lupo_kit.py`): 23 pezzi separati e completi (testa, orecchie, 6 facce, foulard, nodo,
  busto, braccio/avambraccio/zampa palmo e dorso, coscia/stinco/piede, coda con attaccatura) con perno ->
  `output/lupo_base/03_kit_montaggio.png`, pezzi trasparenti 4x in `output/lupo_base/kit/` + `perni.json`.
- **Fase 3 = FERMO MA VIVO** (`characters/lupo_idle.py`): loop di 2 s (60 fotogrammi) con respiro a pixel interi,
  coda che oscilla attorno all'attaccatura, battito di ciglia, scatto delle orecchie. Ultimo = primo (assert).
  -> `output/lupo_base/04_idle.mp4` (180x320 x6 = 1080x1920, 3 giri) + `04_idle_contact.png`.
- **Fase 4 = CAMMINATA di profilo** (`characters/lupo_walk.py`): loop di 1 s (30 fotogrammi, 2 passi) sul posto.
  Piede su un percorso (appoggio a terra / volo con alzata), ginocchio con cinematica inversa a 2 ossa, anca bassa
  (gamba tesa solo a passo aperto) + molleggio 0-2 px interi, braccia opposte alle gambe, gamba e braccio lontani
  più scuri (bias -0.4 / -0.16), cenno della testa (±4° sul collo, in ritardo sul molleggio), terreno a trattini alla velocità del piede -> `output/lupo_base/05_camminata.mp4`.
- **Prova di scena** (`characters/lupo_scena_porto.py [giorno|tramonto]`): sfondo `reference/sfondi/porto_v3_estate_*.png`
  (dal branch affectionate-hamilton, porto stile v3 estate senza lupo, 1080x1920 = 360x640 x3). Il lupo (K=1) entra
  camminando, frena (`frame(i, amp=...)`, amp 1->0), si ferma e respira; disegnato sulla sua tela e incollato a pixel
  interi + ombra fredda sotto i piedi. -> `output/lupo_base/06_scena_porto_<ora>.mp4` (8 s).
- **Luce di scena** (`characters/lupo_luce.py`): palette `giorno` (aggiunta a runtime, il file base non cambia) e
  `grade(rgb, alpha, luce)` = colore della luce (moltiplica) + bordo di sole 1-2 px sul lato del sole. Luci come dati
  in `LUCI` (giorno, tramonto, notte). Usata da `lupo_scena_porto.py`. Confronto: `output/lupo_base/07_luce_scena.png`.
- **Vista di 3/4 e bocca che parla** (`characters/lupo_34.py`): `head_34(F,x,y,k,e,talk)` e `body_34(...)` (muso a
  destra, braccio vicino davanti, lontano dietro e più scuro); il lato lontano della faccia è ridisegnato stretto con
  `squash()`. Bocca: `talk` 0/1/2 (chiusa, mezza, aperta); davanti `TALK_FRONT` = smirk/o/laugh.
  Foglio `output/lupo_base/08_tre_quarti.png` (profilo, 3/4, davanti + bocche).
- **Giro continuo** (`characters/lupo_turn.py`): un solo angolo `th` (0 davanti, 90 profilo) guida tutte le parti;
  ogni parte ha `a` = x davanti e `b` = x di profilo misurate sui disegni approvati: x = a cos + b sin,
  profondità = b cos - a sin (dietro = più scura). Estremi identici ai disegni originali (davanti braccia giù /
  profilo fermo di `lupo_walk`). `body_turn(F,x,g,k,th)`, `head_turn(...)`. Foglio `output/lupo_base/09_giro.png`.
- **Scena completa** (`characters/lupo_scena_saluto.py [giorno|tramonto]`): 12 s al porto con luce di scena: camminata,
  frenata, attesa, giro 90->0 in 10 fotogrammi (`body_turn` con passetto `lift_near/lift_far`), saluto (zampa che sale
  ad arco vicino al corpo passando per la posa `ARC`, poi avambraccio che oscilla),
  parlato (bocca smirk/o/laugh ogni 3 fotogrammi da `TALK_SEQ`, testa che dondola, senza audio), respiro e ciglia.
  Tempi come costanti in testa al file. -> `output/lupo_base/10_saluto_porto_<ora>.mp4` (circa 50 s di calcolo).
- **Saluto 5 s** (`characters/lupo_saluto_5s.py [giorno|tramonto]`): lupo K=1.3 di fronte al centro del molo (porto v3),
  respira, saluta con la zampa ad arco, parla, abbassa la zampa -> `output/lupo_base/11_saluto_5s_<ora>.mp4`.
- **Dolly zoom stile v3** (`characters/lupo_dolly_v3.py` + `tools/v3_dolly_bg.py` da lanciare nel branch affectionate-hamilton):
  porto 3D animato in stile v3 (estate, giorno), camera che avanza 13->5,5 m con focale che si allarga (pixel per metro
  costanti = 100), LUPO V2 2D sempre uguale sopra (K=1.1), saluta, scuote la testa, sorride -> `output/lupo_base/12_dolly_v3.mp4`.
- **PROSSIMI PASSI (lupo)**: voce vera + bocca a tempo delle parole (prove voce nel branch affectionate-hamilton),
  sfondo che si muove (mondo 3D) al posto dell'immagine ferma, versione tramonto della scena, corsa/salto,
  camminata vista di fronte, infine modello 3D low poly.
- `characters/lupo.py`: il lupo parte per parte (funzioni separate: `head_front`, `head_side`, `ear_front`,
  `eye_front`, `brow_front`, `mouth_front`, `hand`, `foot_*`, `tail`, `body_front`, `body_side`).
  Unità k=1: testa 40 px, altezza 3,5 teste (cranio a 140 px dal suolo). k più grande = stesse forme ridisegnate
  più grandi (mai ingrandire bitmap). Palette chiusa `R` (pelo, crema, bandana, ambra, naso, cuscinetti...).
- Espressioni come dati: `EXPR` (occhi, palpebra e sua inclinazione, sguardo, sopracciglia, bocca, orecchie).
- Pose come dati: `pose(...)` (fronte: angoli braccio/gomito, gamba/ginocchio, mani, coda) e
  `side_pose(...)` (profilo, camminata, `auto_ground`). Mani: `HAND_POSES`; coda: `TAIL`.
- `characters/lupo_sheets.py`: 8 fogli + indice in `output/lupo/` (nativo, ingrandito 4x).
  Il foglio 01 è senza testo (model sheet pulito).
- `characters/LUPO_SCHEDA.md`: proporzioni, articolazioni, regole 3D/movimento, prompt modulari.
- Destinazione assunta: modello low poly animato per three.js (Blender -> glTF), circa 40 ossa.
- Test: `python3 -m tests.test_lupo` (0 colori fuori palette, 3 viste sullo stesso suolo).
- **Vecchio lupo2, rev. 6 (solo storico, NON è il Lupo V2)** (`characters/lupo2.py`, fogli `characters/lupo2_sheets.py` -> `output/lupo_v2/`): aspetto preso da
  `reference/lupo/lupo_master_tpose.png` e `lupo_hero.png` (branch affectionate-hamilton). Corpo = UNA sagoma
  (busto+pancia+gambe+piedi), braccia con giunzione alla spalla senza linea, linea morbida marrone dove una parte
  passa davanti al corpo, nera solo verso lo sfondo (`layer(..., joins=...)`). Luce "gonfia" da sagoma sfocata
  (`inflate`). Testa grande `HS = 1.3`. Espressioni in `EXPR` (9), gesti in `bust()`, palette in `PALETTES` (6).
  Rev. 2: contorni lisci (niente bordo seghettato), ciuffi a foglia speculari (`spikes(..., mirror=True)`),
  sopracciglia più sottili, mani a zampetta (punta crema con 3 dita come i piedi, pollicino).
  Rev. 3: basette 4 per lato curve in su, gambe affusolate, gorgiera crema, nodo bandana sotto il mento,
  coda a C più gonfia (di lato anche da dietro), braccio del profilo visto di punta. Occhi: `palette(nome, eyes="verde")`.
  Il foglio 01 usa la palette `notte` con occhi verde chiaro.
  Rev. 4: un solo fiocco davanti, ciuffo in testa crema (3 viste), fianchi e gambe snelli, coda a ciuffi tondi.
  Rev. 5: foulard rosso a triangolo con nodo di lato (`bandana_front(..., back=)`), ciuffi con punta smussata,
  coda liscia e appuntita con 2 ciuffi grandi in punta.
  Rev. 6: foulard con nodo dietro la nuca (`bandana_knot`), ciuffo chiaro con ombra (materiale con scarto: `(maschera, rampa, dv)`),
  corpo = sagoma unica smussata (blur + soglia). Scena: `python3 -m characters.lupo2_scena` -> `output/lupo_v2/02_lupo_balcone.png`
  (sfondo `reference/sfondi/balcone_v3_giorno.png`, render 3D stile v3 del balcone, senza lupo).
