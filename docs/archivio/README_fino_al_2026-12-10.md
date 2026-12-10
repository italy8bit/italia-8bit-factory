# ITALIA 8-BIT VIDEO FACTORY

Motore che crea video verticali (9:16) in pixel art sull'Italia, per TikTok, Reels e Shorts.
Tutto è disegnato in codice: niente intelligenza artificiale per le immagini, niente costi.

## Come si usa
Un video è descritto da un file di testo in `videos/` (formato JSON). Per crearlo:

```bash
python3 render.py videos/pizza_margherita.json
```

Il risultato finisce in `output/`:
- `output/<nome>.mp4`: il video finale (1080x1920, 30 fps, con audio)
- `output/<nome>_contact.png`: un'immagine con i fotogrammi chiave, per controllarlo a colpo d'occhio
- `output/<nome>_frame0.png`: il primo fotogramma a piena risoluzione

## Cosa serve
Python 3, numpy, Pillow, ffmpeg. Per controllare: `python3 -m engine.envcheck`

## Stato
- Fase 1 (struttura e video di prova): fatta
- Fase 2 (motore: forme pixel art, livelli, camera 3D, pixel stabili): fatta.
  Prova: `python3 render.py videos/test_layers.json`. Test: `python3 -m tests.test_jitter`
- Fase 3 (scena 1 della pizza, versione di riferimento): fatta.
  `python3 render.py videos/pizza_scena1.json` crea `output/pizza_scena1.mp4`
- Fase 4 (grafica: HUD, banner, badge, etichette, effetti, sottotitoli, firma): fatta.
  Prova di tutti gli elementi: `python3 render.py videos/test_gfx.json`
- Fase 5 (audio: musica chiptune originale ed effetti sonori generati in codice): fatta.
  La musica e gli effetti si creano da soli a ogni render, agganciati agli eventi grafici.
- Fase 6 (scene 2-7: ingredienti, impasto e frigo, salsa e mozzarella, forno a raggi X, finale, loop): fatta.
- Fase 7 (video completo e controllo qualità): fatta.

## Il primo video: Pizza Margherita
```bash
python3 render.py videos/pizza_margherita.json          # circa 1 minuto e mezzo
python3 -m tests.checklist videos/pizza_margherita.json  # checklist di qualità
```
Risultati in `output/`: `pizza_margherita.mp4` (40 s), `_contact.png` (un fotogramma ogni 1,5 s),
`_loop.png` (primo e ultimo fotogramma affiancati), `_caption.txt` (testo per il post).

## Come si scrivono testi ed effetti
Nel file JSON, ogni scena ha `"subtitle"` (la parola chiave va tra asterischi, es. `"*250°C*"`)
e una lista `"events"` con i tempi in battute (1 battuta = mezzo secondo). Esempio:
`{"type": "banner", "beat": 0, "dur": 5, "text": "PIZZA *MARGHERITA*|AT HOME"}` (la `|` va a capo).

## Nuovo: mondo 3D low poly ("how italy must feel like...")
Il mondo 3D è fatto con three.js e disegnato in pixel art, tutto in codice, senza scheda grafica.
- Fase 1 (fattibilità): fatta. Prova: `python3 -m tests.spike3d` crea `output/spike3d.png` e `output/spike3d.mp4`.
- Fase 2 (look: luce a bande, ombre, nebbia, nuvole, palette): fatta. Confronto delle 3 versioni:
  `python3 -m tests.lookdev3d B` crea `output/lookdev_ABC.png` e `output/lookdev_B.mp4`.
- Fase 3 (tre inquadrature di prova): fatta. `python3 -m tests.phase3` crea `output/shot_colosseo_tramonto.mp4`,
  `output/shot_milano_notte.mp4`, `output/shot_trecime_alba.mp4` e i fogli di contatto.

## Nuovo: NPC del mondo
Sei abitanti senza braccia e gambe (bimbo, bimba, uomo, donna, nonno, nonna) che fluttuano, sbattono le palpebre
e muovono la bocca (3 aperture). Foglio fronte/retro: `python3 -m characters.npc` -> `output/npc/01_npc_sheet.png`.
Base piatta per NPC futuri: `python3 -m characters.npc_base` -> `output/npc/02_npc_base.png`.
Prova di misure con Alex nel vicolo (5 s): `output/npc/03_prova_vicolo.mp4`, confronto taglie `output/npc/04_scala_alex.png`.
## La mascotte: LUPO V2 (2D, parte per parte)
Il lupo blu col foulard rosso, disegnato in codice in 2D. Scheda completa: `characters/LUPO_V2.md`.
```bash
python3 -m tests.test_rig          # scheletro del lupo (deve dire TUTTO OK)
python3 -m characters.lupo_mani    # foglio delle mani e delle pose
python3 -m tests.test_mani         # test delle mani (deve dire TUTTO OK)
python3 -m characters.lupo_34      # vista di 3/4 e foglio della testa di 3/4
python3 -m tests.test_testa34      # test della testa di 3/4 (deve dire TUTTO OK)
```
- Parte 1, zampe (mani) davanti e di 3/4: è una zampa, niente pollice. 8 zampe (riposo, dorso, palmo, aperta, pugno,
  indica, presa, sul fianco) che possono girare su se stesse (0 dorso, 90 di lato, 180 palmo), braccio col gomito.
  Risultati in `output/lupo_mani/`: `01_mani.png` (zampe in grande e a grandezza vera), `02_pose_mani.png` (pose davanti,
  prima/dopo), `03_zampa_gira.png` (la zampa che gira), `04_pose_34.png` (pose di 3/4, prima/dopo),
  `05_pose_profilo.png` (pose di profilo, prima/dopo), `06_tre_viste.png` (stesse pose davanti, 3/4 e profilo).
- Testa di 3/4 (45 gradi) sistemata: occhi verso il muso (il lontano più stretto), orecchie verso la nuca
  (la lontana dietro la testa). Foglio prima/dopo: `output/lupo_testa/01_testa_34.png`.
- Il giro (`output/lupo_base/09_giro.png`) a 45 gradi usa la stessa testa di 3/4.
- Parte 2, gambe e piedi (`python3 -m characters.lupo_gambe`, test `python3 -m tests.test_gambe`): anca, ginocchio,
  caviglia e piede nelle tre viste; piedi piatti, sulle punte, pianta con i cuscinetti (seduto). 8 pose: in piedi,
  gambe larghe, passo, punte, piegato, ginocchio su, salto, seduto. Fogli in `output/lupo_gambe/`:
  `01_piedi.png` (piedi in grande) e `02_gambe_tre_viste.png` (le pose davanti, di 3/4 e di profilo).
## Video: How Italians make coffee (mondo 3D con il lupo)
```bash
python3 render.py videos/coffee.json      # circa 2 minuti e mezzo (31 s, tutto in inglese)
```
Un solo mondo 3D continuo (cucina anni '80-'90 + balcone sui tetti, mattino), camera che non taglia mai,
lupo mascotte 3D con bandana rossa, moka a raggi X, rallentatore 64x, loop perfetto. Risultati in `output/`:
- `how_italians_make_coffee.mp4`: video finale 31 s (titolo pop-up HOW ITALIANS DRINK COFFEE, sottotitoli in inglese) con musica, effetti e voce **segnaposto 8-bit** (sillabe a tempo).
- `how_italians_make_coffee_novoice.mp4`: stesso video, musica già abbassata dove parla il lupo: qui va la voce vera.
- `how_italians_make_coffee_voice.srt`: copione inglese con i tempi esatti, per registrare o generare la voce a tempo.
- `_contact.png` (un fotogramma al secondo), `_loop.png`, `_frame0.png`, `_caption.txt`.
Per usare una voce vera: metti il file in `audio/` e aggiungi `"voice_file": "audio/voce_lupo.wav"` al JSON.

## Video: A Day in Ancient Rome at 64x Speed (soggettiva 3D)
```bash
python3 render.py videos/rome.json        # circa 2 minuti e mezzo (30 s, tutto in inglese)
```
Giornata in soggettiva in un unico mondo 3D di Roma antica: terrazza all'alba (gancio con titolo), mercato della
Subura (8:00, si prende il pane), Foro (12:00), Colosseo dagli spalti (15:00), terme al tramonto (18:30), terrazza
di notte (21:00) e time-lapse fino all'alba: l'ultimo fotogramma è uguale al primo. HUD con orologio LCD che avanza.
Risultati: `output/a_day_in_ancient_rome.mp4`, `_contact.png`, `_loop.png`, `_frame0.png`, `_caption.txt`.

## Mascotte: il lupo 8BIT ITALY (in ogni video)
Dal prompt master v5 (`docs/master/MASTER_PROJECT_INSTRUCTIONS_v5.md`, sezione 3G) il lupo compare in tutti i video.
Schede di riferimento in `reference/lupo/`, modello in codice in `world/lib/wolfsdf.js` (un solo pezzo, scheletro snodabile).
```bash
python3 -m tests.wolf_sheet     # output/lupo_tpose.png (fronte, profilo, retro) e output/lupo_pose.png (posa di prova)
```

## Prova: il LUPO V2 al paesello (tutto quello che sa fare finora)
```bash
python3 -m tools.lupo_paesello            # circa 10 minuti la prima volta (sfondi 3D), poi 3-4 minuti
python3 -m tools.lupo_paesello --stills   # solo un foglio di prova veloce (output/lupo_paesello_stills.png)
```
34 s in stile v3: il Lupo V2 (2D, ramo magical-heisenberg) dentro il paesello 3D fatto dalle foto. Vicolo al tramonto
(cammina, frena, si gira, saluta), facciata all'alba (parla, 5 espressioni), vigneto (dolly zoom), collina col
campanile (NUOVO: salto), vicolo di notte (vista di 3/4 che parla, occhiolino, saluto). Voce segnaposto 8-bit.
Risultati: `output/lupo_paesello.mp4`, `_contact.png`, `_frame0.png`.

## Fogli degli orari: solo sfondi in stile v3 (per la Bibbia dello stile)
```bash
python3 -m tools.fogli_orari     # circa 30 secondi, niente video
```
4 fogli senza lupo, ognuno con 4 scenari diversi e le luci dell'orario: 1 alba, 2 giorno, 3 tramonto, 4 sera.
Risultati in `output/fogli_orari/`: `foglio_1_alba.png` ... `foglio_4_sera.png`, `panoramica_16.png` e i singoli
fotogrammi 1080x1920 nelle cartelle `1_alba/` ... `4_sera/`.

## Documentazione
- `CLAUDE.md`: regole, decisioni e indice (corto, letto a ogni sessione).
- `docs/NOTE_TECNICHE.md`: tutti i dettagli tecnici e le prove, sezione per sezione.

## Santa Lucia (stile v3): fotogrammi delle 8 scene
`python3 -m tools.santa_lucia` -> `output/santa_lucia/santa_lucia_scene.png` (foglio unico delle 8 scene, lupo V2 2D, mondo 3D unico). Fonti in `docs/fonti/santa_lucia.md`.
## Controllo qualità (v4)
Ogni video, prima di essere consegnato, passa un controllo automatico che lo misura e lo confronta con il
video di riferimento ("spazzolino"). Si lancia così:

```bash
pip install -r requirements-qa.txt                       # una volta sola
python3 tools/analyze_video.py output/mio_video.mp4      # solo le misure
python3 tools/qa_report.py output/mio_video.mp4          # misure + confronto + foglio di contatto + esito
```

Cosa guarda, in parole semplici:
- **movimento medio** (deve stare tra 5,5 e 10; il riferimento fa 7,9): quanto è "vivo" il video;
- **fotogrammi fermi** (meno dell'1 %): la camera non si ferma mai;
- **tagli netti** (al massimo 1 ogni 5 secondi): si passa da un'idea all'altra con la camera;
- **rapporto on/off del battito** (tra 1,03 e 1,8): si vede che le cose si muovono a tempo di musica;
- **audio**: c'è, ha il volume giusto (RMS tra -17 e -13 dB) e va a 120 BPM.

Il risultato è un file `output/mio_video_qa.txt` con scritto **CONSEGNABILE** oppure **NON CONSEGNABILE**
(con l'elenco di cosa non va), e un foglio di contatto `output/mio_video_qa_contact.png` con un fotogramma
ogni mezzo secondo, da guardare a occhio. `render.py` lancia il controllo da solo alla fine di ogni video.
