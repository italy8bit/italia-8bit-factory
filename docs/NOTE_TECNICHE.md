# NOTE TECNICHE (dettagli spostati da CLAUDE.md il 3/12)

Archivio completo, NON si legge a ogni sessione: aprire solo la sezione che serve (cercare il titolo `###`).
CLAUDE.md contiene regole, decisioni del titolare e un indice di queste sezioni.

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

### Video 3D completo: `videos/coffee.json` (How Italians make coffee, con il lupo su richiesta)
- `render.py` riconosce il blocco `"world3d"` e usa `engine/world_video.py`: mondo unico (`world/places/coffee.js`),
  render a **270x480 x4** (così la grafica 2D funziona uguale), stabilizzatore, overlay, audio, versione senza voce, SRT.
- `"scenes"` qui sono solo tratti di tempo per sottotitoli ed eventi; `"subtitle"` può essere una lista.
- Eventi: `"at"` può essere il nome di un punto di aggancio 3D (`world3d.anchors`, proiettati da `main.js` dopo i pixel);
  tipo `"sfx"` = solo suono; `"sound"` cambia il suono di un evento. Nuovi suoni: water, spoon, clink, flame, gurgle, sip, pour.
- Tempo: la pagina riceve `[t, tau]`; `tau` = rallentatore (`world3d.speed`) + correzione finale per il loop
  (`loop_period` 8 s: tutte le animazioni d'ambiente devono essere periodiche di 8 s, anche la deriva della camera).
- Lupo: `world/lib/wolf.js` (IK a 2 ossa per le zampe, visemi A/E/O/U/M/F/C dalla stessa mappa della voce,
  palpebre, sopracciglia, orecchie; bandana e coda in ritardo). Scala 0,76 in cucina: deve stare nel quadro con la moka.
- Inquadratura verticale stretta: il lupo sta accanto al fornello quasi alla stessa profondità della moka,
  camera davanti (z circa 0) con 30-34 mm. Le camere sono chiavi nel JSON (`ease` per tratto, `punch` = colpi di camera).
- Voce: `synth.chip_voice` (segnaposto 8-bit) o `"voice_file"`; ducking della musica sulle battute (`synth.duck_env`).
- Prova veloce: `python3 -m tests.still_world videos/coffee.json 0,6.5,18 output/x.png`.
- Controlli fatti: loop 0 pixel, ffprobe 1080x1920 30 fps h264 yuv420p AAC 48 kHz, RMS -15 dB, picco -2,1 dB.
- Versione attuale tutta in **inglese** (sottotitoli, etichette, voce "perfect"). Gancio allungato di 1 s con
  `world3d.offset`: la regia del luogo usa t - offset, camera/voce/rallentatore nel JSON sono in tempo assoluto.
- Evento `"title"` (`components.title_card`): titolo grande pixel bold pop-up, righe con `|`, parola chiave in oro.
- Regia attuale: 0-3 s gancio sul balcone (titolo, niente scritta POP), 3-5 s cucina grandangolo, **stacco a 5,0 s**
  (due chiavi a 4,966 e 5,0) su primo piano **80 mm** della moka fino a 16,8 s (scomposta, acqua, barattolo, filtro;
  breve allargamento a 50 mm per il dito "no"), poi raccordo morbido al grandangolo sulla fiamma.

### Video 3D: `videos/rome.json` (A Day in Ancient Rome at 64x Speed, soggettiva, solo inglese)
- Luogo `world/places/rome.js`: 5 aree lontane nello stesso mondo (BAL x=0, STREET 1000, FORUM 2000, COLOS 3000,
  BATHS 4000), si vede solo quella di `world3d.areas` ([t, nome]). Figure romane in `world/lib/romans.js`
  (tunica, toga, stola, gladiatore, soldato; modi walk/talk/cheer/fight/idle).
- Ora del giorno `world3d.hours` ([t, ore], anche oltre 24): cielo a 8 fasce interpolato (`SKIES`), sole, emisfero,
  nebbia, lampade e finestre (`glow`), stelle e luna (`LIGHT_KEYS`). 30:00 = alba del giorno dopo = primo fotogramma.
- Soggettiva: chiavi camera con `ease` whipOut/whipIn per i passaggi (stacco a metà del whip, sfocatura da `whips`),
  passo automatico quando la camera avanza; mano in soggettiva da `world3d.hand` (spazio camera, `item: "bread"`).
- Animazioni d'ambiente periodiche in 8 s (nuvole: giri interi di 900 m in 8 s, effetto time-lapse).
- HUD: evento `hud` con `color` e `clock` [[battuta della scena, "HH:MM"], ...] (orologio LCD che avanza, anche oltre mezzanotte).
- Nuovi suoni: steps, crowd, clang, splash. Senza battute di voce non si creano `_novoice.mp4` né `.srt`.
- Controlli fatti: loop 0 pixel, ffprobe 1080x1920 30 fps h264/AAC, RMS -15 dB, picco -2,4 dB.

### Mascotte lupo dalla scheda (`reference/lupo/*.png`) e prova `videos/lupo_gangster_napoli.json`
- Modello: `world/lib/mascot.js` (`createMascot({outfit: 'base'|'mafioso'})`), colori fissi `MASCOT_COLORS`
  (pelo #865236, luce #B38459, crema #F6D7A3, contorno #271D19, ambra #E08A1C) aggiunti alla palette dal luogo con
  `paletteAdd` (`world/main.js` sostituisce i colori più vicini). Rampe `lupo`, `lupocrema`, `smoking` in `engine/px.py`.
  API: `face({grin, crook, brows, lids, look, ears})`, `glasses(k)`, `reach(i, punto, pole)`, `hand(i, 'fist'|'point'|'two'|'open')`.
  Il vecchio `world/lib/wolf.js` (grigio) resta solo per il video del caffè.
- Scheda di controllo: luogo `mascot_sheet` (t = 0..5 viste). Vicolo dei Quartieri Spagnoli: `world/places/napoli_alley.js`.
- Controllo qualità 4D senza dipendenze extra: `python3 -m engine.qa output/<nome>.mp4` -> `_qa.txt`/`_qa.json`
  (CONSEGNABILE / NON CONSEGNABILE). RMS calcolato sulla media dei canali (lo script v4 con `-ac 1` sommava, +3 dB).
- `engine/world_video.anim_time`: la rampa del loop non parte mai prima di 0 (video corti).

### Lupo a superficie unica (`world/lib/wolfsdf.js`) - lavoro in corso sulla sagoma
- Il lupo è UNA sola mesh: forme SDF (ellissoidi, coni arrotondati) fuse con `smin` e trasformate con surface nets.
  Testa, busto, braccia, gambe, coda, orecchie e ciuffi non sono pezzi separati. Colore per faccia (`faceColor`).
  Occhi, naso, sopracciglia, sorriso, interno orecchie, dita dei piedi e bandana sono dettagli appoggiati (`surf`).
- Scheda di controllo: `python3 -m tests.wolf_sheet` -> `output/lupo_tpose.png` (fronte/profilo/retro + reference)
  e `output/lupo_tpose_fronte.png`. Render 256x256 ingrandito 4x (grana come la scheda). Luogo `world/places/wolf_tpose.js`.
- Regole imparate: i ciuffi sottili che toccano un'altra parte creano buchi (le guance puntano di lato, non verso le spalle);
  i toni d'ombra di pelo e crema sono in `WOLF_COLORS` (altrimenti la palette li rende lilla).
- Occhi 2D fedeli alla scheda (`eyeShapes`): sclera ovale alta tagliata in alto da una linea che scende verso il naso,
  iride ambra e pupilla grande spostate verso il naso (sguardo in camera, niente strabismo), luce in alto a sinistra
  in ENTRAMBI gli occhi, palpebra scura spessa, sopracciglio spesso verso il naso. I piani degli occhi guardano quasi
  in avanti (normale 35% superficie + 65% asse z), così i due occhi non divergono.
- Scheletro (`BONES`): hips, spine, chest, head, armX_up/lo, handX, legX_up/lo, footX, tail1-4 (X = R a -x, L a +x).
  `SkinnedMesh` con pesi morbidi (distanza dal segmento meno il raggio dell'osso, alla quarta; la testa è rigida
  e si piega solo il collo). I dettagli (occhi, naso, bandana, dita) sono figli dell'osso giusto.
  `wolf.pose({osso: [rx, ry, rz]})`. Prova: `output/lupo_pose.png` (posa con saluto, gamba avanti, coda).
- Zampe APERTE (palmo piatto, quattro dita unite, pollice): mai un dito solo teso, perché a braccio alzato sembra
  un gesto volgare. Bandana a fiocco (nodo, due ali corte, due lembi a punta a V, triangolo dietro).
  Orecchie meno schiacciate e ciuffi all'indietro per la sagoma di profilo.
  Il triangolo dietro della bandana è una stoffa che segue la superficie della schiena (`back(x, y)`), non un piano.
  Coda a ricciolo: 7 punti (`T`) e raggi (`TR`), punta crema con bordo a denti di sega (`saw`), 4 ossa tail1-4 lungo la curva.
- Bordo scuro esterno attorno alla figura su fondo bianco: `tests/wolf_sheet.border`, 2 px nativi (3 era troppo).

### Prompt master v5 (`docs/master/MASTER_PROJECT_INSTRUCTIONS_v5.md`)
- È la v4 (copiata dal ramo `feat/master-v4`, tenuta accanto per confronto) più la mascotte obbligatoria: novità in testa,
  frase del MASTER VISUAL PROMPT sul lupo, regola visiva, nuova sezione 3G (aspetto, colori, costruzione, regia),
  controllo del foglio di contatto (4D), storyboard (FASE C) e dashboard.
- Il video del caffè usa ora la mascotte ufficiale (`createWolfSDF` in `world/places/coffee.js`, scala 1,05, ossa
  `WB.*`, `mw.face`, `mw.reach`; braccia conserte con gomiti in fuori e in avanti; colpetto di camera 0,5° a ogni
  battito, nullo sul battito per il loop). Controllo qualità: CONSEGNABILE. Roma (senza lupo) è precedente alla v5.
- API del lupo per la recitazione: `face({jaw, width, round, brows: [destro, sinistro], lids, ears})` (bocca 2D per il
  lip sync, palpebre che scendono, sopracciglia mobili, ossa earR/earL), `reach(lato, puntoMondo, pole)` (IK delle braccia).

### Prompt master v6: video parlati (`docs/master/MASTER_PROJECT_INSTRUCTIONS_v6.md`, sezione 4E)
- Percorso fisso: hook, lead, body 1, open loop, body 2, open loop, body 3, CTA; 60-90 s; tempi in battute da 2 s.
- Lupo conduttore: inglese semplice con accento italiano, esclamazioni italiane circa ogni 10-15 s (al massimo una
  parolaccia, coperta da beep), battute e giochi di parole sugli italiani, pause comiche, a parte in camera.
- Copioni in `docs/scripts/`. Primo: `docs/scripts/how_italians_make_coffee_v2.md` (76 s). Voce: sintesi vocale con
  voce italiana che legge l'inglese (da collegare).
- Voce Google TTS: `engine/tts.py` (voce italiana che legge l'inglese = accento italo-inglese; copione -> SSML con
  pause, enfasi sulle MAIUSCOLE, *italiano* un filo più lento e alto; cache in `audio/tts_cache/`, fuori da git;
  `voice_track` restituisce anche le durate vere per il lip sync). Chiave: segreto di rete dell'ambiente
  "italia-8bit-factory", host texttospeech.googleapis.com, intestazione X-Goog-Api-Key (mai nel codice).
  Provini delle voci maschili: `python3 -m engine.tts voci` -> `output/voce_provini.wav`.
- Voci gratuite locali (in prova): ChatTTS (solo inglese e cinese, niente accento italiano) e Kokoro con la voce
  italiana `im_nicola` (B = pronuncia inglese + esclamazioni italiane, C = tutto letto all'italiana). Installate in
  `/home/user/voci/.venv` (fuori dal progetto; si rifanno con uv: torch, kokoro, misaki[en], vocos,
  vector_quantize_pytorch, pybase16384 + espeak-ng). Script dei provini: `tools/voce_provini*.py`,
  provini in `output/voce_provini/*.m4a`. Modelli da Hugging Face (host aperti nell'ambiente "italia-8bit-factory").

### Lupo: bocche, sopracciglio, bandana (`world/lib/wolfsdf.js`)
- Bocche dalla tavola di lip sync (`MOUTH_SHAPES`): AEI, O, CDG, TH, L, FV, QW, UW, CH, S, R, SHOUT + SMILE e BMP chiuse.
  `face({mouth: 'AEI', open: 0..1})` oppure da jaw/width/round. Con la bocca aperta il sorriso chiuso e la linea
  centrale spariscono (un solo movimento). Scheda: `python3 -m tests.wolf_mouths` -> `output/lupo_bocche.png`.
- Un solo sopracciglio (quello animato), appoggiato all'occhio; tolta la linea scura fissa sopra l'occhio.
- Bandana con contorno scuro di circa 1 px (gusci scuri dietro ogni pezzo, `hull`), come il contorno del lupo.

### Font titoli ARCADE (`engine/gfx/arcade_font.py`)
- Ogni carattere disegnato a mano su griglia 6x7 (7 per M, W, #, %), ingrandito 2x, angoli smussati, bordo scuro 2 px,
  ombra 2 px in basso; crema a 3 bande per i titoli, gradiente giallo-arancio per numeri e parole chiave (`style="gold"`).
  `render(text, style, scale)` -> RGBA, `draw(frame, x, y, text, style, scale, align)`. Scheda: `output/font_arcade.png`.
  Da collegare a `components.title_card` al prossimo video.

### Da fare (richieste dell'utente, prossimo giro sul video parlato)
- Tempi più lenti ed espressivi (si può superare 90 s); recitazione più ampia.
- Musica chiptune meno ripetitiva e più italiana; effetti sonori più bassi; voce del lupo più alta ed espressiva.
- Colpo di camera su ogni battito più deciso; piccolo bagliore blu attorno ai contorni della moka e degli oggetti importanti.
- Giro "audio e tempi" fatto: musica `synth.music_italian` (tarantella chiptune a sezioni A/B/C/D: mandolino a tremolo,
  fisarmonica sui levare, basso alternato, progressioni napoletane; `mix.plan` = sezione per tappa); livelli in
  `synth.MIX` dal JSON (`mix`: music 0.6, fx 0.38, voice 2.0, duck 0.22); voce Kokoro con velocità e volume per
  battuta (`audio/voice/coffee_talk/script.json`); tutte le 41 battute con pause di reazione (135 s); scatto di camera
  sul battito `world3d.beat_kick` (1,9°, sale in 2 fotogrammi, 0 sul battito); bagliore blu `world3d.glow`
  (gusci azzurri dietro moka, barattolo, tazzina, zuccheriera, manopola); titoli col font ARCADE.
  Regia del parlato tutta calcolata dalle battute in `tools/build_coffee_talk.py`.
- Modalità "funzionamento" della moka (`world3d.isolate` = [{t0, t1, bg, cam}] in `world/places/coffee.js`): sfondo
  uniforme, resta solo la moka sulla fiamma, gusci IN SEZIONE (metà posteriore + bordo del taglio), acqua e caffè
  tagliati con la faccia piatta, caffè macinato nel filtro. Fotogramma di prova: `output/moka_funzionamento.png`.

### Video 3D: `videos/beer_mountain.json` (lupo gangster al bar di montagna, 5 s, loop)
- Luogo `world/places/mountain_bar.js`: terrazza di legno, fiume con schiuma che scorre, abeti, montagne innevate,
  chalet, ombrelloni, clienti seduti, cameriere, passanti; amica a blocchi con IK a due ossa (`aimArm`), boccale in mano.
- Lupo `createWolfSDF({outfit: 'gangster'})`: gilet scuro, camicia, cravatta sottile, fedora con nastro rosso (niente bandana).
- Dialogo a due voci: `tools/voice_kokoro.py` accetta `voice`/`who` per battuta (im_nicola lupo, if_sara amica);
  `voice_from_layout` crea una bocca per chi parla (`mouth_env` lupo, `mouth_env_b` l'altro). Voci in `audio/voice/beer/`.
- `"hud": false` nel JSON del video toglie l'HUD. Loop 0 pixel (tutto in `tau`, anche lo scatto di camera).
- QA: BPM non rilevato (voce e risata coprono il battito, come nel video del caffè), movimento 5,1.

### Abilità Anatomy (`.claude/skills/anatomy/`, MIT, da github.com/wheresryan22/anatomy)
- Figure isometriche dettagliate e interattive (SVG/WebGL in pagina HTML) che spiegano un oggetto pezzo per pezzo.
- Si usa **solo quando l'utente lo chiede** (es. la moka "in dettaglio" dentro un video), mai di default.
- Nel video: la pagina si può fotografare con il Chromium già usato per il 3D e montare come inserto; da collegare
  la prima volta che serve. Origine e cosa è stato tolto: `.claude/skills/anatomy/ORIGINE.md`.
- Prima figura: moka esplosa `tools/anatomy/moka/build.mjs` (`--apart`) -> `output/moka_anatomy*.html`; corpi ottagonali
  con `octa()` (tronco di piramide a facce piatte, il tornio dell'abilità darebbe un contorno tondo). Colori SOLO dalla
  tavolozza `world/palette.json` (classi `.mk-*`). Pixel art: `python3 -m tools.anatomy.pixelize a.png [b.png] out.png`
  (270x480, colori della tavolozza, contorno 1 px, 4x) -> `output/moka_anatomy_pixel.png`.
- Moka in sezione: `tools/anatomy/moka/cutaway.mjs` -> `output/moka_sezione_{0,1,2}.html` (0 acqua in caldaia, 1 l'acqua
  sale nel tubo e bagna il caffè, 2 il caffè esce dal camino). Taglio con un piano verticale rivolto a chi guarda:
  `body()` disegna pareti interne della metà dietro (`clipBack`), corona e sezione delle pareti; `liquid()` = superficie
  (metà dietro) + sezione. Foglio pixel: `output/moka_sezione_pixel.png`.

### Sfondo BLUEPRINT per le scene "come funziona" (`engine/gfx/blueprint.py`)
- `python3 -m engine.gfx.blueprint ["TITOLO"]` -> `output/bg_how_it_works.png` (1080x1920) e `_native.png` (270x480).
- Blu elettrico #336ba3 con macchie #254987 in dithering Bayer, grana a pixel, griglia a puntini/crocette, cornice,
  vignettatura; solo colori della tavolozza. Titolo font ARCADE stile `"blue"` (nuovo: azzurri chiari, contorno blu
  notte) a y 76, firma `@8bititaly` in SANS sotto, con due righelli ai lati. `background()` e `title_card()` riusabili.
- Testi allineati a SINISTRA a x 18 (titolo e firma una riga sotto); titolo scelto "HOW IT WORKS" (più giusto di
  "How It's Made", che vuol dire "come è fabbricato" ed è anche il nome di un programma TV). File: `output/bg_how_it_works.png`.
- La "bibbia delle texture" a percentuali (10/50/70%) è stata provata e SCARTATA dal titolare: non riproporla.

### Cieli base 2D e nuvole (`engine/gfx/sky.py`)
- `sky.sky(nome, t)` con nome "alba", "giorno", "tramonto", "notte" -> (480, 270, 3): sfumatura a bande (colori della
  tavolozza, passaggi in dithering Bayer), sole con alone (alba/tramonto con righe orizzontali sul disco), luna con
  crateri, stelle che brillano in modo periodico (alcune a croce).
- `sky.Clouds(nome, seed, period=8)`: nuvole sprite RGBA in codice (sbuffi di cerchi, base piatta, 4 toni per ora del
  giorno in `CLOUD_COLORS`) su 3 livelli `far`/`mid`/`near` con velocità diverse (1, 2, 3 giri per periodo), a pixel
  interi. `draw(frame, t)` o `draw_layer(frame, t, livello)` per metterci oggetti in mezzo. Loop 0 pixel a t = period.
- Prova: `python3 -m engine.gfx.sky` -> `output/cieli.png` (cielo / nuvole / insieme) e `output/cieli_loop.mp4` (8 s).
- Nuvole LENTE (richiesta del titolare): 1/2/3 px nativi al secondo (lontane/medie/vicine). Nei video in loop
  (`period`) ondeggiano avanti e indietro con la stessa velocità massima, così il loop resta esatto.

### Libreria di texture fisse (`assets/`, catalogo `assets/catalog.json`)
- Idea del titolare: texture fisse in PNG che il montaggio va a prendere (niente ridisegni, niente sorprese).
  Il titolare può aggiungere qui le sue texture. Primo blocco: `assets/sky/<alba|giorno|tramonto|notte>.png` e
  `assets/sky/clouds/<nome>_<far|mid|near>_<i>.png` (rifatti con `python3 -m engine.gfx.sky --export`).
- REGOLA: ogni video nuovo ha un cielo della libreria. Nel JSON: `"sky": "tramonto"` | `{"hour": 19}` | `"auto"`.
  Scelta: orario se comunicato (ore 5-7.5 alba, 7.5-17.5 giorno, 17.5-20.5 tramonto, altrimenti notte), poi parole del
  prompt (alba/sunrise, tramonto/sunset/sera, notte/night/stelle), altrimenti giorno (`sky.pick`, `sky.resolve`).
- Video 3D: con `"sky"` la pagina disegna il cielo in colore chiave magenta (uniform `skyKey` nel post-filtro di
  `world/lib/pixel.js`, solo pixel a profondità infinita: sparisce anche il vecchio cielo e le nuvole sprite 3D) e
  `world_video.put_sky` lo sostituisce con `sky.Backdrop` (cielo + nuvole) prima della grafica. `skyName` arriva alla
  pagina: i luoghi dovrebbero adattare luce e nebbia all'ora (da fare luogo per luogo; ora la luce resta quella del luogo).
  Prova: `tests.still_world` fa lo stesso. `videos/beer_mountain.json` ha `"sky": "giorno"` (pomeriggio di sole).
- Libreria allargata (`engine/library.py`, `python3 -m engine.library` rifà tutto + prove):
  `assets/materials/` 14 quadrotti 32x32 senza giunte (intonaco ocra/rosa/giallo/bianco, mattoni, pietra a vista, tufo,
  travertino, sampietrini, cotto, maiolica, marmo, lastricato, parquet); `assets/water/` mare, fiume, fontana, laguna
  (strisce di 12 fotogrammi, loop, 8 fps); `assets/fx/` vapore, fumo, fiamma_gas, fuoco (RGBA, 12 fps);
  `assets/props/` lampione, lanterna_muro, scooter_menta/rosso/azzurro (scooter generico anni '60, mai il nome di un
  marchio), tavolino_bar, balcone_gerani, vaso_basilico, vaso_geranio (contorno #120a0e).
  API: `load(gruppo, nome)`, `frames`, `frame_at(gruppo, nome, t)`, `tiled(quadrotto, w, h, ox, oy)`, `blit`.
  Prove: `output/libreria_materiali.png`, `libreria_oggetti.png`, `libreria_via.png`, `libreria_animati.mp4`.
  Ultimo passo deciso dal titolare: schede di luce per i 4 cieli (dopo la libreria).
- Il mondo resta 3D low poly in stile 8-bit: la libreria serve a VESTIRE forme 3D. `world/lib/library.js`:
  `matTex(nome, repeat)` e `waterTex(nome)` (acqua animata, `set(tau)`) caricano i PNG da `/assets/` (servito da
  `engine3d/runner.cjs`). Prova: luogo `world/places/piazzetta.js` (UV "a scatola" in metri, `TILE` = 1,2 m per
  quadrotto, così 1 texel è circa 1 pixel a 10 m) e `videos/libreria_3d.json` (5 s, loop 0 pixel, cielo "giorno").
  QA: movimento 11,8 (camera un po' veloce) e battito 0,97: è una prova tecnica, non un video da pubblicare.
- Finestre (`assets/windows/`, 32x48 e anta 16x48): `persiana` (anta in legno verde a stecche: luce sopra, ombra sotto,
  venatura, cornice, fermo), `persiana_chiusa` (due ante), `finestra_vetro` (cornice bianca, montante, traverse, vetro
  con cielo riflesso e stanza scura), `finestra_tende_chiuse`, `finestra_tende_aperte` (tende raccolte con laccio rosso).
  Mai più il "blocco marrone vuoto" al posto del vetro. Prova: `output/libreria_finestre.png`.

### Particelle 3D: three.quarks (`world/vendor/quarks/`, MIT, v0.18.0 da npm, per three >= r182; noi r188)
- File: `three.quarks.esm.js` (import di 'three' e 'quarks.core' riscritti in percorsi relativi) e `quarks.core.esm.js`.
- `world/lib/particles.js`: `particles(scene, build, {seed, dt, warm})` -> `fx.at(tau)` in `update()`. Deterministico:
  Math.random con seme solo durante quarks, passi fissi da 1/60 s, si ricomincia da 0 se il tempo torna indietro
  (`warm` = secondi di pre-riscaldamento). Verificato: due render dello stesso istante sono identici.
- Particelle quadrate (texture 2x2 bianca, colore per particella): il post-filtro le porta alla tavolozza = pixel art.
- Prova: luogo `world/places/particelle_test.js` (zampillo, fumo, fiamma, scintille) -> `output/particelle_prova.png`.
- Limite: un sistema di particelle non torna identico dopo un periodo; per i loop esatti serve una dissolvenza o
  emettitori periodici (da fare quando serve). Gli effetti 2D della libreria (`assets/fx`) restano per gli inserti.

### Prova di stile "illustrazione" (dal video di riferimento del titolare; SOLO prova, prompt master invariato)
- `python3 -m tools.style_test` -> `output/stile_piazza_sera.mp4` (5 s). Piazzetta con `look: "sera"`: 360x640 (x3),
  luce morbida (Lambert, niente gradini toon), texture calmate (`matTex(..., {soft: 0.45})`), filo di luce chiaro al
  posto del contorno scuro (`rimMode` nel post-filtro), notte blu con lampioni caldi (PointLight), finestre della
  libreria (alcune accese), particelle three.quarks (zampillo, scintille sull'acqua), HUD in stile riferimento
  (didascalia che si scrive, riquadro ZOOM con scala, etichette sottolineate con linea guida verso il punto 3D).
- Tutto opzionale: senza `look`/`rimMode` i video esistenti non cambiano.

### STILI: v1 (predefinito) e v2 (`styles/v1.json`, `styles/v2.json`, `engine/style.py`)
- **v1** = tutto il lavoro originale (270x480 x4, toon, contorno scuro, grafica v1). Senza `"style"` nel JSON resta v1.
- **v2** = `"style": "v2"` nel JSON del video: la grafica "illustrazione" fusa col mondo 3D low poly. 360x640 x3,
  materiali morbidi (Lambert) e texture calmate (`world/lib/style.js` -> `styleOf(spec).surf/soft`), post-filtro dello
  stile (`stylePost`: `rimMode` filo di luce, dithering fitto, nebbia a 6 gradini) sommato a quello del luogo,
  grafica `engine/gfx/hud_v2.py` (`OverlayV2`): per scena `"caption"` (si scrive), `"zoom"` [[battuta, valore]],
  eventi `{"type": "label", "text", "at": punto 3D, "offset": [dx, dy], "beat"}`, sottotitoli in riquadro, firma.
  Luci, movimenti e texture restano quelli del luogo (la piazzetta in v2 usa la sua versione serale).
- Riferimento: `videos/piazza_v2.json` -> `output/piazza_v2.mp4` (render normale con `render.py`).
- Controllo fatto: in v1 la scena è identica a prima (unica differenza la firma, che lo still di prova non disegna).
- Luoghi nati in v1 usati in v2: `world/main.js` converte i materiali toon in Lambert morbidi (stessi colori e texture)
  quando lo stile chiede `material: "soft"`. Attenzione: se un luogo cambia un materiale a ogni fotogramma tenendo il
  riferimento al vecchio toon, in v2 quel cambio si perde (da controllare luogo per luogo prima del render finale).

### Storyboard (`tools/storyboard.py`)
- `python3 -m tools.storyboard videos/<video>.json v2` -> `output/<nome>_storyboard_v2.png`: un fotogramma 3D per
  momento chiave (2 battute per tappa, 1 nel gancio) con la grafica dello stile, numero, tempo, tappa e battuta.
  Al posto del "funzionamento" (`world3d.isolate`) mette gli inserti Anatomy (moka esplosa con etichette, moka in
  sezione: l'acqua sale, il caffè esce) su fondo blu notte v2, ridotti alla tavolozza. Nessun video renderizzato.

### Cielo e luce coerenti in stile v2 (`styles/lights.json`, `engine/gfx/sky.py` soft, `tools/sky_light_sheet.py`)
- Il cielo comanda la luce. Una scheda per cielo: lato e altezza del sole/luna (stesso lato del disco nel cielo),
  `front` (+1 illumina le facciate verso la camera, -1 controluce), colori e forza di sole, cielo e suolo, nebbia =
  orizzonte, filo di luce (`rim`) del colore del cielo, lampioni (intensità, 0 = spenti e vetro grigio), quota di
  finestre accese, luce della fontana. `world_spec` in v2 passa la scheda alla pagina (`spec.light`) e la usa per nebbia
  e filo di luce; i luoghi segnano solo dove stanno le luci della città (esempio: `world/places/piazzetta.js`).
- Cieli v2: `sky(..., soft=True)` sfumatura a puntini su tutta la banda (niente fasce piene), sole/luna e nuvole in
  scala con la risoluzione; nuvole v2 `cloud_sprite(..., soft=True)` con filo di luce dal lato del sole e bordo a puntini.
  In v1 nulla cambia (stesse texture della libreria).
- Foglio: `python3 -m tools.sky_light_sheet` -> `output/cieli_v2_piazza.png` (sopra cielo e nuvole, sotto la piazza).
- Da fare: portare la scheda luce negli altri luoghi (cucina del caffè, bar in montagna) e mescolare le schede quando
  l'orario cambia durante un video.
- Scheda luce collegata a TUTTI i luoghi (stile v2): `world/lib/lighting.js` `lightRig(place, scheda)` applicato da
  `world/main.js` dopo ogni update (tranne i luoghi con `ownsLight`, come la piazzetta): sole del luogo (prima
  DirectionalLight) con colore/forza/direzione della scheda rispetto alla camera iniziale, HemisphereLight, luce di
  riempimento senza ombre dal lato camera (`fill`, `fill_col` nella scheda: i personaggi restano leggibili col sole
  basso e di notte), luci della città segnate dai luoghi con `userData.practical` = 'lamp' | 'fountain' | 'window'
  (`userData.base` = forza piena). In v2 il cielo c'è sempre (`"auto"` se il video non lo dice).
- Luci segnate finora: bar in montagna (3 lampade, 2 finestre dello chalet), cucina del caffè (lampada al soffitto).
  In v1 sono a intensità 0: verificato che il fotogramma v1 del bar è identico pixel per pixel.
- Fogli: `output/cieli_v2_bar_montagna.png`, `cieli_v2_balcone_caffe.png`, `cieli_v2_cucina_caffe.png`
  (`python3 -m tools.sky_light_sheet <video.json> <t> <out.png> "<titolo>"`).

### HOW IT WORKS in stile v2: la moka animata (`tools/how_it_works_v2.py`)
- `node tools/anatomy/moka/cutaway.mjs --anim` (150 fotogrammi + punti da etichettare in `output/tmp/moka_anim/`,
  stato continuo `stateAt(t)`: brocca che versa l'acqua fino alla valvola, imbuto col caffè che scende, parte alta che
  si chiude, fiamma, bolle e vapore, l'acqua sale nel tubo e bagna il caffè, il caffè sale nel camino, fontana e
  raccolta) poi `python3 -m tools.how_it_works_v2` -> `output/how_it_works_moka_v2.mp4` (5 s, 360x640 x3, AAC).
- Sfondo `engine/gfx/blueprint.background_v2` + `title_card_v2` (griglia ogni 12 px, crocette ogni 60, sfumature a
  puntini, titolo ARCADE "blue" e firma a sinistra a y 100) -> `output/bg_how_it_works_v2.png`.
- Grafica: passi 1-4 nel riquadro v2 in basso (sottotitoli), etichette WATER, VALVE, FILTER, STEAM, CHIMNEY con
  linea guida (OverlayV2), suoni water, flame, gurgle, pop. La moka è ridotta alla tavolozza (pixel), fondo trasparente.

### REGOLA delle scene "HOW IT WORKS" (decisa dal titolare)
1. Soggetto al centro, SOLIDO, su sfondo blueprint v2 (titolo e firma a sinistra in alto).
2. Il soggetto si scompone un po' e diventa TRASLUCIDO (gusci semitrasparenti + spigoli azzurri): si vedono tutti i pezzi,
   con le etichette.
3. Si richiude e mostra il FUNZIONAMENTO (per la moka: fiamma, bolle e vapore, l'acqua sale nel tubo, il caffè sale
   nel camino ed esce a fontana, la caldaia si svuota). Passi scritti nel riquadro v2 in basso.
4. Torna SOLIDO e alla POSIZIONE DI PARTENZA (primo e ultimo fotogramma quasi uguali: si attacca alla scena dopo).
- DISSOLVENZA (non stacco): da solido a traslucido e ritorno in circa 1 s, a puntini Bayer 4x4 FISSI sullo schermo
  (`ditherMat` in `howitworks_moka.js`: il guscio scarta i pixel sotto la soglia di opacità; niente formicolio quando
  l'oggetto ruota); gli spigoli azzurri entrano nella seconda metà della dissolvenza.
- SCOMPOSIZIONE A STRATI sfalsati (`stagger` 0,15 s: filtro, parte alta, coperchio; al contrario quando si richiude).
- PAUSA: appena aperto il soggetto si BLOCCA (niente rotazione né movimento) per circa 1,5 s con le etichette dei pezzi,
  poi si ricompone e mostra il funzionamento. Controllo: durante la pausa cambiano solo i pixel delle etichette.
- Scaletta moka (6,2 s, più veloce su richiesta; la PAUSA resta 1,5 s): 0-0,5 solida, 0,5-1,2 dissolvenza, 1,0-1,8
  apertura a strati, 1,8-3,3 pausa ferma, 3,3-4,0 chiusura, 3,9-5,4 funzionamento, 5,2-5,9 dissolvenza a solida,
  fino a 6,0 ritorno alla rotazione di partenza (rotazione più rapida: stessi 0,8 rad in 1,6 s all'andata).
- 3D vero e fluido (non la sezione a metà): luogo `world/places/howitworks_moka.js` (moka low poly in cm, `shell()` =
  guscio con opacità e spigoli, liquidi come solidi che crescono, tempi in `spec.timeline`), montaggio
  `python3 -m tools.how_it_works_3d` -> `output/how_it_works_moka_3d.mp4` (6,2 s, 360x640 x3, AAC).
  Per un altro oggetto: nuovo luogo con gli stessi 4 tempi (xray, apart, funzionamento, ritorno) e lo stesso montaggio.
- FONTI (regola del titolare): ogni "how it works" spiega come funziona DAVVERO l'oggetto (es. una chitarra), con
  nozioni prese online SOLO da fonti attendibili, niente "fuffa":
  - SI: produttori e loro manuali tecnici, università e corsi universitari, musei della scienza e della tecnica,
    enti di normazione e organismi pubblici, enciclopedie con redazione (es. Britannica, Treccani), libri e articoli
    scientifici o tecnici, riviste specializzate serie.
  - NO come fonte unica: blog e siti anonimi, siti pieni di pubblicità o scritti per i motori di ricerca, social,
    forum, video senza fonti, testi generati in automatico. Wikipedia solo come punto di partenza: si controllano le
    fonti che cita e si usano quelle.
  - Ogni fatto (pezzi, come funziona, numeri come pressioni o temperature) confermato da almeno 2 fonti attendibili
    indipendenti; se non concordano o non si trovano, NON va nel video (meglio dire meno che dire sbagliato).
  - Le fonti si salvano in `docs/fonti/<oggetto>.md` (titolo, sito, link, cosa conferma) prima di fare la scena.


### SET FISSO: il balcone (`world/places/balcone.js`, riutilizzabile in altri video)
- Tavolo rotondo con TOVAGLIA a quadretti rossi e bianchi come strato vero appoggiato (piano + falda con pieghe),
  posacenere in ceramica con sigaretta e piantina in vasetto al centro, due sedie bistrot; pavimento in cotto,
  ringhiera in ferro battuto con riccioli e fioriera di gerani, vasi (gerani, limone, basilico), muro con portafinestra,
  persiane, lanterna, edera, filo di lucine (si accendono con la scheda luce: `userData.practical`, `userData.dark`).
- Sfondo 3D low poly: 6 file di case che salgono verso la cupola (finestre e persiane della libreria, alcune accese di
  notte, balconcini fioriti, comignoli, panni stesi), cupola a 8 spicchi con costoloni e lanterna, campanile a fasce,
  colline e cipressi. Inquadrature fisse in `SHOTS` (largo, tavolo, città, angolo) o `spec.shots`.
- Giro 2: finestre più grandi (1,3x2 m) messe dall'alto verso il basso (le file in alto sono quelle visibili tra i
  tetti), file di case più sfalsate in salita (cupola e campanile alzati di conseguenza), più finestre accese di notte
  (`userData.bias` 0,25 sopra la quota della scheda luce, alone più forte), tetti a COPPI (texture `coppi`: canale scuro,
  dorso chiaro, bordo d'ombra della tegola sopra), alberi tra le case: cipressi, pini a ombrello, ulivi.
- Giro 3: cipressi SMUSSATI (sagoma a fiamma con punta arrotondata, `cypProfile` con LatheGeometry a 7 lati, due toni;
  il titolare non vuole i coni a punta), al massimo 6 bandiere italiane appese all'ultimo piano delle case visibili
  (asta inclinata, telo con onda leggera, texture 12x8 verde/bianco/rosso).
- Prova: `videos/balcone_v2.json`; foglio senza video `python3 -m tools.set_sheet videos/balcone_v2.json giorno,notte
  "LARGO,TAVOLO,CITTÀ,ANGOLO" output/balcone_storyboard.png`.

### GLOW a pixel (prova per lo stile v2, dal 2° video di riferimento; `engine/gfx/glow.py`)
- Analisi del riferimento: nucleo chiaro, alone a BANDE con dithering (pieno, scacchiera 50%, puntini 25%), colore che
  va dal colore della luce verso arancio e poi rosa/magenta al bordo (luci fredde: blu -> viola), filo di luce sui bordi.
- `glow(frame, strength, threshold, radius)`: solo luci vere (calde o fredde: |R-B| alto), mai le superfici bianche
  illuminate; sfocature a 3 raggi, 3 bande con soglie Bayer fisse, colori riportati alla tavolozza + 9 colori di alone.
- Prova sul balcone: `python3 -m tools.glow_sheet` -> `output/balcone_glow_storyboard.png` (giorno/notte, senza/con) e
  `output/balcone_glow_zoom.png`. Di giorno quasi invisibile (nessuna luce accesa), di notte su finestre, lucine, lampade.
  DENTRO lo stile v2 (ok del titolare): `styles/v2.json` -> `glow` con forza/soglia/raggio per alba, giorno, tramonto,
  notte; `world_video.style_glow(fr, spec)` dopo `put_sky` (prima di sottotitoli e grafica), anche in `tests.still_world`
  e `tools.set_sheet`. In v1 nessun glow.
- Oggetti SENZA glow: `userData.noGlow = true` sulla mesh (es. la tovaglia del balcone). In v2 (`glowMask`) il post-filtro
  mette il bit basso del blu a 1 su quei pixel (secondo giro delle normali con alfa 0, differenza di 1/255 invisibile);
  `world_video.noglow_mask(fr, spec)` lo legge PRIMA di `put_sky` e `style_glow(fr, spec, maschera)` li esclude.

### Prove di PALETTE (`tools/palette_test.py` -> `output/palette_prove.png`, solo immagine)
- Stessa scena (balcone v2 di giorno con il lupo: `world3d.wolf`, inquadratura frontale) separata in sfondo e lupo con
  la maschera (`wolfMask` = `userData.noGlow` sul lupo). 4 varianti: 1 sfondo 15 colori caldi smorzati + lupo pieno con
  contorno; 2 sfondo in UNA rampa blu (ombre blu notte, luci quasi bianche) + lupo caldo; 3 italiana sciapa (toni
  polverosi e chiari); 4 poster duotono (ombre viola, luci pesca) + filo di luce azzurro sul lupo. In attesa di scelta.
- Correzione importante: la maschera `noGlow` prima NON funzionava (three forza alfa 1 sui materiali opachi: `OPAQUE`);
  ora il secondo giro usa `MeshNormalMaterial({opacity: 0, transparent: true, blending: NoBlending})`.

### Pulizia dello stile v2 (richiesta del titolare: meno dispersivo, meno colorato)
- Palette "azzurro pop" SALVATA come grade speciale (`engine/gfx/grade.py`, `grade(frame, maschera_lupo, "azzurro_pop")`):
  SOLO per le scene in cui il lupo dice qualcosa di importante e pop (se ne riparlerà; non ancora collegata ai video).
- Vetri delle finestre (`engine/library.py window`): vetro "specchio" semplice, un solo azzurro chiaro, puntini radi in
  basso, due strisce diagonali di riflesso; niente più metà blu scuro / metà azzurro.
- Muri e tetti meno contrastati: `styles/v2.json` `tex_soft` 0,68; tegole del balcone calmate in v2; `ditherBias` 0,45.
- DENOISE leggero (`engine/gfx/denoise.py`, `styles/v2.json` -> `denoise`): un pixel cambia solo se 3 vicini su 4 hanno
  lo stesso colore e la differenza di luminosità è piccola (soglia 34): spariscono grana e puntini sparsi, restano occhi,
  bordi e contorni. Applicato in `style_glow` prima del glow, solo alla scena (mai a scritte e grafica).
- Il lupo del balcone (`world3d.wolf`) non fa mai alone (`noGlow`); lampada sopra il tavolo più debole (base 2,2).
- Prova: `python3 -m tools.clean_test` -> `output/balcone_pulito.png` (prima | dopo giorno | dopo notte) e `_zoom.png`.


### Prove di PROFONDITÀ (`tools/depth_test.py` -> `output/profondita_prove.png` e `_zoom.png`, solo immagini)
- Sfondo separato rendendo una seconda volta con `world3d.hideBg` (nasconde le mesh oltre la ringhiera, z < -1,7):
  dove compare il colore chiave c'è sfondo. Primo piano (lupo, tavolo, balcone) invariato.
- Varianti: A attuale; B prospettiva aerea (velo azzurro 35%, contrasto 0,7, denoise forte); C aerea forte (8 toni);
  D sfondo in soli azzurri analoghi; E palette corta 16 colori (11 caldi primo piano + 5 azzurri sfondo). In attesa.
- Cielo "giorno" più chiaro e alberi più chiari: provati e poi ANNULLATI su richiesta del titolare (si torna allo stato
  della "pulizia dello stile v2": cielo da #254987, cipressi #14281c/#25552b, pini #25552b/#367331).
- Palette di RIFERIMENTO del titolare (costa ligure, 8 colori): #7E0808 #DB6E5F #213253 #638FB3 #6C8569 #C9C8A3
  #E9AB42 #F7DC89. Prova `python3 -m tools.palette_ref_test` -> `output/palette_riferimento.png`: 1 case in palette,
  2 tutta la scena in palette (lupo con i suoi colori di pelo), 3 case in palette più accesa (+35% saturazione) e lupo
  con contorno. Quantizzazione a 2 colori più vicini con dithering Bayer SOLO tra colori vicini. In attesa di scelta.
- 4 MOMENTI del balcone col lupo seduto (stesse pose, inquadrature e focali diverse): `python3 -m tools.four_moments`
  -> `output/balcone_4_momenti.png` (alba 22 mm da destra, giorno 35 mm frontale, tramonto 30 mm tre quarti da
  sinistra, notte 50 mm dal basso).
- PROVA "golden hour" dal riferimento del titolare (solo test, stili invariati): `python3 -m tools.golden_test` ->
  `output/prova_golden.png` (attuale | prova | riferimento) e `_solo.png`. Solo per la prova: 540x960, scheda luce
  dorata bassa da sinistra-davanti (`GOLDEN`), ombre morbide (`spec.softShadows` -> PCFSoftShadowMap, opzione nuova in
  `world/main.js`, spenta di default), filo di luce dorato, grade in Python (ombre blu, luci oro, vignettatura).
- PROVA 2 "golden hour" (solo test, rompe i paletti ma resta pixel): `python3 -m tools.golden_test2` ->
  `output/prova_golden2.png` (prova 1 | prova 2 | riferimento). Opzioni NUOVE, tutte spente di default:
  `spec.noPalette` (il filtro non riduce alla tavolozza a 64; la palette, 56 colori, si ricava dall'immagine con
  median cut e si applica con dithering solo tra colori vicini), `spec.ao` (AO in spazio schermo nel post-filtro,
  12 campioni sulla profondità), `world3d.shadowWide` nel balcone (ombre del sole su tutta la città, mappa 4096).
  Lupo schiarito e scaldato, glow solo sullo sfondo (case/cupola), grade oro/blu.
- PROVE LUCE in cucina col lupo (solo test): `python3 -m tools.kitchen_test` -> `output/cucina_luci.png`
  (1 v2 attuale, 2 v2 + luci: sole radente forte, cielo/riempimento deboli, ombre morbide, AO; 3 pipeline "chat" +
  luci: 540x960, palette dall'immagine + colori del lupo, grade oro/blu, glow). Luce in `LIGHT` dentro lo script.
- STORYBOARD con luci migliorate e HOW IT WORKS 3D aggiornato: `python3 -m tools.storyboard_lit v2|chat` ->
  `output/coffee_storyboard_v2_luci.png` e `coffee_storyboard_chat_luci.png` (20 riquadri; 5 della moka 3D: solida,
  traslucida, aperta in pausa con etichette, funzionamento, di nuovo solida). Nota: sul balcone il muso del lupo resta
  in ombra (la luce `LIGHT` è pensata per la cucina); a talk 0:17 le braccia spariscono perché le mani afferrano la moka
  ancora sullo scaffale dietro di lui (regia del parlato da sistemare, non toccata).

### STILE v3 e luci v2 aggiornate (3/12, ok del titolare)
- `styles/v3.json` = pipeline "chat" (prova golden): base v2 + luci v2, render 540x960 con `noPalette`, finitura
  `world_video.chat_finish` (grade `engine/gfx/grade.golden`, glow caldo, palette 56 colori dall'immagine + colori del
  lupo, riduzione a 360x640 con `grade.dquant`), uscita 360x640 x3; punti di aggancio riscalati per la grafica v2.
- Luci v2 aggiornate: `styles/lights.json` (sole più forte e radente, emisfero e riempimento più deboli, `front` > 0
  anche all'alba e al tramonto, lampioni di notte più forti) + `styles/v2.json` `soft_shadows` (PCF) e `ao` 0,85.
  Vale anche per v3. Il muro di casa del balcone non proietta ombra (col sole da sinistra oscurava tavolo e lupo).
- Cieli in uso: i 4 cieli v2 (`sky(..., soft=True)`: alba, giorno, tramonto, notte) con le nuvole v2; il "giorno"
  è quello originale (#254987 in alto), la prova più chiara è stata annullata.
- Foglio "il lupo nei suoi ambienti": `python3 -m tools.inout_sheet v2|v3` -> `output/lupo_ambienti_<stile>.png`
  (fuori: balcone nuovo alba/giorno/tramonto/notte con focali 22/35/30/50 mm; dentro: cucina del caffè).
- Ancora da fare: il video del caffè usa il suo VECCHIO balcone (coffee.js), non il set nuovo `balcone.js`; braccia
  del lupo a talk 0:17 (mani sulla moka ancora sullo scaffale).

### LUCE FISICA PER ORARIO (3/12, dalle foto di riferimento del titolare) - stili v2 e v3
- Materiali PBR in v2/v3 (`material: "pbr"`: `world/main.js` converte toon/Lambert in MeshStandardMaterial opaco,
  roughness 0,85, metalness 0, stessi colori e texture). v1 invariato.
- `styles/lights.json` riscritto "fisico": alba = arancio basso (elev 9), ombre lunghe e morbide; giorno = bianco
  neutro ALTO (elev 62), forte, cielo e rimbalzo luminosi, ombre corte e nette (scena chiara); tramonto = arancio/rosso
  basso (elev 8), ombre lunghe; notte = luna fredda debole, ambiente blu, lampade calde. `shadow_soft` per orario,
  `normalBias` contro l'"acne" d'ombra sul lupo. Niente filtri colore sull'immagine in v2; in v3 il grade oro/blu è
  dosato per orario (`grade_by_sky`: giorno 0,25, notte 0).
- Cielo "giorno" più luminoso SOLO in v2/v3 (`sky.SKIES_V2`), v1 invariato.
- PASSAGGI GRADUALI: `"sky": {"timeline": [[t, "alba"], [t2, "giorno"], ...]}` -> le schede luce si mescolano nel
  tempo (`lighting.js scheduleAt`, colori e numeri interpolati, direzione del sole ricalcolata a ogni fotogramma) e il
  cielo si dissolve a puntini Bayer (`sky.Backdrop` con timeline).
- Prova: `python3 -m tools.light_times` -> `output/luce_orari.png` (4 orari in v2 e v3 + striscia di passaggio).
- INTERNI: un luogo può dire `interior: true` o `interior: () => bool` (la cucina del caffè: camera x < 1,75). In casa
  `lighting.js` fa entrare la luce dalla finestra (mai controluce pieno, front >= 0,45, sole fra 18° e 40°, colore
  meno saturo), alza cielo e rimbalzo (luce indiretta dalle pareti); di notte la luna quasi sparisce e fa la lampada
  (calda, base 5). Prova: `python3 -m tools.light_times_in` -> `output/luce_orari_dentro.png`.

### PAESAGGI per le prove di luce (3/12): campagna toscana e porticciolo ligure (stile v2)
- Due set nuovi, stesso livello di dettaglio del balcone, cielo e nuvole della libreria, luce dalla scheda del cielo:
  `world/places/campagna.js` (strada bianca, viale di cipressi, girasoli, casale in pietra con colombaia, pergola con
  tavolo apparecchiato e lucine, pozzo, limoni, panni stesi, motocarro, galline, contadino che cammina, fumo dal
  comignolo, vigna a filari, uliveto, rotoballe, campi a toppe, borgo con torre e campanile) e `world/places/porto.js`
  (banchina con bitte, cime, reti, casse, bar con ombrelloni, scooter generico, gatto, gabbiano; gozzi che dondolano,
  boe, molo col faro e pescatori; borgo di case alte e colorate con persiane verdi e tetti di ardesia, chiesa col
  campanile, macchia mediterranea, fasce a vigna). Video: `videos/campagna_v2.json`, `videos/porto_v2.json`.
  `world3d.wolf: true` = lupo in piedi (in campagna saluta). Inquadrature: 0 = largo, 1 = mezza figura.
- Pezzi comuni in `world/lib/landscape.js`: `worldUV`, `Batch` (tante forme, un materiale = una mesh), alberi
  (cipresso smussato, pino, ulivo, albero da frutto), `terrain` (facce piatte, materiale per faccia, sempre verso l'alto),
  `windowAt` (finestre della libreria che si accendono), `birds`, `aim`, `standWolf`.
- Fogli: `python3 -m tools.landscape_light [campagna|porto|tutti]` -> `output/luce_<set>.png` (righe: senza lupo,
  con lupo, mezza figura; colonne: alba, giorno, tramonto, notte) e `output/luce_<set>_<cielo>_<senza|lupo>.png` (1080x1920).
- Visto nei fogli: al tramonto il sole è in controluce (front negativo) e il lupo diventa quasi nero; all'alba e al
  tramonto il mare del porto è molto scuro (l'acqua prende solo la luce del cielo). Da decidere col titolare.

### Voce del lupo con carattere (`tools/wolf_voice.py`, 3/12)
- Identità e regole di recitazione: `docs/lupo_voce.md`. Copione di prova: `audio/voice/moka_breve/script.json`
  (6 battute dello storyboard breve `docs/scripts/moka_breve_v3.md`).
- Ambienti fuori dal progetto (si rifanno con uv se il contenitore è nuovo): `/home/user/voci/.venv` (kokoro, misaki[en],
  soundfile, modello spaCy en_core_web_sm dalla pagina github di spacy-models) e `/home/user/voci/.cb` (chatterbox-tts,
  faster-whisper, stesso modello spaCy) + `apt-get install espeak-ng`. Chatterbox: la filigrana "perth" manca, si usa
  quella vuota (`DummyWatermarker`).
- Passi: `kokoro` (voce base + campione `ref_nicola.wav`), `chatter` (Chatterbox clona il timbro, `exaggeration` =
  recitazione; 3 tentativi per frase, Whisper sceglie il più fedele; scarta i tentativi troppo lunghi), `fx` (catena
  "boss" ffmpeg: rubberband -2/-3,5 semitoni con formanti, petto 150 Hz, presenza 2,6 kHz, raspa asoftclip,
  compressore, stanza piccola, loudnorm -16 LUFS) -> `output/voce_lupo/*.m4a`, `check` (trascrizioni Whisper).
- Visto: exaggeration 1,3 ("teatrale") non è stabile (inventa parole, a volte 40 s di audio): scartato. 0,6-0,9 va bene.
  Whisper in inglese sente male le parole italiane ("Capisci" -> "Kapishu"): è normale, non è un errore della voce.

## Cielo continuo e dinamico (stili v2 e v3, 3/12)
- Problema: il cielo a fasce dithering (tavolozza limitata) veniva appiattito dal denoise (v2) e dalla palette/grade
  della finitura v3 -> "rettangoli" pieni e aspetto bruciato. Il "giorno" più chiaro (SKIES_V2) era stato annullato: tolto.
- Ora `engine/gfx/sky.py` `smooth_sky()`: stessi colori chiave originali (`SKIES`) interpolati in continuo, dithering
  di +-1,5 livelli solo anti-gradini, sfumatura che "respira" (periodo = loop, 0 pixel di differenza tra 0 e 8 s),
  alone morbido del sole/luna; stelle e luna come prima. Nuvole originali a 3 livelli (1/2/3 px/s).
- `engine/world_video.py` `finish_frame()`: cielo + filtri dello stile, poi il cielo pulito viene rimesso SOPRA dove c'era
  il colore chiave (maschera ridotta NEAREST per v3), così i filtri non lo toccano. Usato da render, `tests/still_world.py`
  e `tools/landscape_light.py` (ora con stile: `python3 -m tools.landscape_light porto v3`).

## Grade "estate mediterranea" dello stile v3 (3/12, approvato: base di v3)
- Richiesta del titolare: circa +30-40% di vita (riferimento: porticciolo estivo saturo), senza ridisegnare nulla.
- `engine/gfx/grade.py` `estate(img, amount, keep)`: esposizione +10%, grigi freddi/lilla -> pietra calda, vibranza
  (più forte sui colori spenti e sui caldi), azzurri -> turchese, verdi -> smeraldo, contrasto a S, luci oro, ombre
  blu-verde/viola. Il lupo (maschera noGlow) non viene mai toccato. Si applica PRIMA della palette v3 e anche al cielo.
- Sempre attivo in v3: dosi per orario in `styles/v3.json` -> `estate_by_sky` (giorno 1, alba 0,45, tramonto 0,35,
  notte 0,3). `"palette": "base"` nel video lo spegne, `"palette": "estate"` lo forza negli altri stili. Prova: `python3 -m tools.landscape_light porto v3 estate` -> `output/luce_porto_v3_estate.png`.

## Prova: lupo blu (Lupo base v2) in 10 scenari v3 + interni (3/12, NON definitiva)
- Il lupo blu con gli occhi verdi viene dalla sessione "Wolf mascot modular character sheet" (ramo
  `claude/magical-heisenberg-tsoctj`): qui ci sono solo COPIE identiche dei file che servono (`characters/`), per la prova.
  Il lupo ufficiale dei video resta `world/lib/wolfsdf.js` finché il titolare non decide.
- `tools/lupo_blu_scenari.py`: set 3D renderizzato senza lupo 3D (stile v3, cielo per orario), poi il lupo 2D disegnato
  a 360x640 con l'altezza giusta per la prospettiva (punti `_piedi`/`_testa` passati con `world3d.extraAnchors`, nuova
  opzione di `world/main.js`), luce di scena (`characters/lupo_luce.py` + luci `alba`, `interno`, `interno_sera`,
  `interno_freddo` aggiunte a runtime) e ombra sotto i piedi. Niente occlusione: il lupo va messo in punti liberi.
- `world/places/interni.js` (nuovo, `videos/interni_v3.json`): `room` = cucina | salumeria | barbiere | trattoria | salotto.
  Stanza vera con finestre aperte (il sole entra, fuori case di fronte, panni stesi, cielo della libreria), oggetti
  animati in loop (salumi che oscillano, ventilatore, palo del barbiere, candele, pendolo, gatto che respira, TV).
  Lampade 'lamp' (accese la sera). `interior: true`.
- Uscita: `output/lupo_blu/01..10_*.png` (1080x1920) e `output/lupo_blu/scenari.png`.
- (3/12, seconda prova) Il lupo blu DENTRO la scena 3D: `world/lib/wolfsdf.js` ha le pelli `SKINS` (`base` = ufficiale,
  `blu` = colori del Lupo base v2) con `createWolfSDF({skin})`. `world/main.js`: `world3d.guestWolf = {pos, skin, ry?, wave?}`
  mette il lupo 3D in QUALSIASI luogo (girato verso la prima camera, posa in piedi, noGlow) e `world3d.camShots`
  sceglie l'angolazione per ogni secondo (stesso tau = stesso istante). Palette v3: colori fissi `WOLF_KEEP_BLU`
  (senza, gli occhi verdi diventano grigi). Strumento `tools/lupo3d_angoli.py` -> `output/lupo_blu_3d/` (A set, B 3/4, C dal basso).
  Ingombro: il modello è alto circa 1,5 m come il lupo di prima (il lupo 2D incollato era più piccolo).


## Prova: LUPO V2 (2D) dentro il paesello 3D (5/12, `tools/lupo_paesello.py`)
- File del Lupo V2 portati dal ramo `claude/magical-heisenberg-tsoctj` (vedi `characters/LUPO_V2.md`), `tests.test_rig` TUTTO OK.
- Il paesello accetta `spec.camFrames` (una camera {eye, target, mm} per fotogramma, indice = round(t*30)): la camera
  la decide lo script, che con la stessa formula di `aim()` proietta i piedi del lupo (metri) sullo schermo 360x640.
- Grandezza del lupo: K = pixel per metro x 1,2 m / 160 px (altezza misurata a K = 1), arrotondata a 0,02.
  Camminata nel mondo: STEP = 4*A/N * 1,2/160 m per fotogramma (il piede a terra non scivola, con qualsiasi K).
- Dolly zoom: pixel per metro costanti sul piano del lupo (mm = PPM*12*d/320); camera alzata di 0,3 m e dritta,
  così il lupo sta sotto il centro senza muoversi sullo schermo.
- Salto (nuovo): carica (braccia indietro, schiacciato 9%), volo a parabola (allungato allo stacco), atterraggio
  schiacciato 11% che torna su. Schiacciamento = righe intere tolte/duplicate con i piedi fermi (`squash_rows`).
- Ombra fredda sotto i piedi: più piccola e chiara quando è in aria. Luce `alba` del lupo aggiunta da fuori a `LUCI`.
- Sfondi in cache: `output/tmp/lupo_paesello/<scena>.npy` (`--bg` per rifarli). Voce: `chip_voice` (segnaposto),
  bocca dalla lettera che si sta dicendo (vocali A/E aperta, O/U "o", M chiusa).
- Limiti visti: il lupo è sempre davanti a tutto (niente oggetti 3D che lo coprono); facciata vicina = si vede solo
  il piano terra (con la camera alta il lupo esce dal fotogramma).

## Fogli degli orari per la "Bibbia" dello stile (6/12, `tools/fogli_orari.py`)
- Richiesta del titolare: 4 fogli SOLO SFONDI (niente lupo, niente testo nelle scene), stile v3, luci dinamiche,
  scenari vivi: 1 alba, 2 giorno, 3 tramonto, 4 sera, ognuno con 4 scenari diversi presi dai set già fatti.
- `python3 -m tools.fogli_orari [alba giorno tramonto sera]` (circa 30 s) -> `output/fogli_orari/foglio_<n>_<orario>.png`
  (3000x1484: 4 fotogrammi 2x in fila, titolo, nota luce dell'orario, nome e luci di ogni scena), i singoli
  `output/fogli_orari/<n>_<orario>/<A-D>_<scena>.png` (1080x1920) e `panoramica_16.png` (i 16 a 1x, una riga per orario).
  `--prova [cartella]` = tutti i candidati nei 4 orari, per scegliere.
- Luce: SOLO quella della libreria (`styles/lights.json`, cielo `engine/gfx/sky.py`), nessuna scheda nuova.
  "Sera" = cielo e scheda "notte" (luna, stelle, lampioni 34, metà finestre accese). `t = 0,5 s` (animazioni in moto).
- Scelta: alba = campagna larga, vigneto, balcone fiorito, cucina; giorno = porto largo, paese sulla collina, tetti e
  cupola, salumeria; tramonto = banchina del porto, balcone, campagna larga, trattoria; sera = piazzetta con fontana,
  casale con la pergola (inquadratura NUOVA: eye [2.6, 2.0, -9.5], target [9, 2.2, -23], 24 mm), tetti e cupola, salotto.
  Campagna larga (alba/tramonto) e tetti (giorno/sera) tornano apposta per confrontare la luce sullo stesso posto.
- Scartati dopo la prova: paesello "vicolo" (luminarie a stella che sembrano galleggiare nel cielo, fili orizzontali),
  paesello "facciata" (piatta, pavimento magenta di giorno), bar del porto (gli ombrelloni coprono tutto).
- Visto: gli interni all'alba sono scuri e poco saturi; il fumo del comignolo del casale sono sfere low poly grigie
  (si notano di notte); il cielo v3 resta a sfumatura continua (fino a circa 3000 colori per fotogramma, il resto è palette).
- Controllo: luminosità media giorno 112 > alba 79 > tramonto 74 > sera 60; la sera ha più pixel di luce calda (4,2%).
