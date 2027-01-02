# REGISTRO DEGLI ASSET APPROVATI

Qui c'è tutto ciò che Giulio ha approvato. **Claude Code non modifica queste cose senza il suo permesso.**
Come funziona: quando Giulio dice "ok, approvato" su qualcosa, Claude Code aggiunge una riga qui (cosa, file, data) nello
stesso commit. Per cambiare un asset approvato serve un nuovo ok, e la riga si aggiorna con la nuova versione.

Prima compilazione: 10/12/2026, ricostruita dalla storia dei commit e dalle schede, **confermata da Giulio il 10/12/2026**.

## Stati
- **APPROVATO**: non si tocca senza ok.
- **IN REVISIONE**: in attesa del tuo ok.
- **PROVA**: esperimento, si può cambiare o buttare.

## Personaggi
| Cosa | File | Stato | Data |
|---|---|---|---|
| Alex Donghi v4 (carattere, aspetto, 6+ viste, rig, espressioni, denti, punto luce) | `characters/alex.py`, `docs/ALEX_BIBBIA.md`, fogli `output/alex/01-09` | APPROVATO | 07/12/2026 |
| Alex: animazione "fermo ma vivo" | `characters/alex_anim.py`, `output/alex/07_fermo_vivo.mp4` | APPROVATO | 07/12/2026 |
| Alex: prova al porto (cammina, si gira, saluta, parla) | `tools/alex_prova_porto.py`, `output/alex/08_prova_porto.mp4` | PROVA | 07/12/2026 |
| Disegno base del lupo (da cui nasce Alex) | `reference/lupo_base/lupo_base_v2_3viste.png` | APPROVATO | 03/12/2026 |
| NPC v1: i 6 abitanti, misure (Alex k 1,45 m, adulto 1,45 m), `npc_base` | `characters/npc.py`, `characters/npc_base.py`, `docs/NPC_BIBBIA.md` | APPROVATO | 07/12/2026 |
| NPC: prova nel vicolo con Alex | `tools/npc_prova_vicolo.py`, `output/npc/03_prova_vicolo.mp4` | PROVA | 07/12/2026 |
| Alex: occhiali da sole (su/giù) e calice di spritz senza marchio (accessori sopra il disegno approvato) | `characters/alex_accessori.py`, `output/who_is_alex/accessori.png` | APPROVATO | 13/12/2026 |
| Alex: costume di Colombo SENZA mantello (tunica verde con bottoni e cintura, berretto nero tra le orecchie; foulard e disegno invariati) | `characters/alex_costumi.py`, `output/columbus/02_costume_colombo.png` | APPROVATO | 14/12/2026 |
| Alex 2.5D: come si integra nel 3D (con la regola della profondità) | `docs/ALEX_2_5D.md`, `output/alex/10_bozza_2_5d.png` | APPROVATO | 10/12/2026 |

## Stile
| Cosa | File | Stato | Data |
|---|---|---|---|
| Stile V3 (render 540x960, grade, glow, palette 56 fissa per video, uscita 360x640 x3) | `styles/v3.json`, `engine/world_video.py` | APPROVATO | 03/12/2026 |
| Grade "estate mediterranea" sempre attivo (Alex escluso) | `engine/gfx/grade.py` | APPROVATO | 03/12/2026 |
| Libreria cieli, nuvole lente su 3 livelli | `assets/sky`, `engine/gfx/sky.py` | APPROVATO | 02/12/2026 |
| Luce fisica per orario (alba, giorno, tramonto, notte; interni) | `styles/lights.json`, `world/lib/lighting.js` | APPROVATO | 03/12/2026 |
| IMPACT MODE (verde, outline avorio, scritta dietro) | `tools/impact_frame.py`, `output/impact_mode_frame.png` | IN REVISIONE (regola nella Bibbia; la prova va rifatta col font ARCADE) | 07/12/2026 |
| Palette "azzurro pop" | `engine/gfx/grade.py` | PROVA (salvata, uso da decidere) | 02/12/2026 |
| Prova palette n.2 (azzurro) | `tools/extra/palette_v2_blu.py` | PROVA | 07/12/2026 |

## Ambienti
| Cosa | File | Stato | Data |
|---|---|---|---|
| Porto ligure | `world/places/porto.js` | APPROVATO | 06/12/2026 |
| Campagna toscana (casale, pergola, vigneto, cipressi) | `world/places/campagna.js` | APPROVATO | 06/12/2026 |
| Balcone con cupola e tetti | `world/places/balcone.js` | APPROVATO | 06/12/2026 |
| Piazzetta con fontana | `world/places/piazzetta.js` | APPROVATO | 06/12/2026 |
| Borgo dalle foto (collina, vicolo, vigneto, facciata) | `world/places/paesello.js`, `world/places/vicolo.js` | APPROVATO | 06/12/2026 |
| Interni: cucina, salumeria, barberia, trattoria, soggiorno | `world/places/interni.js` | APPROVATO | 06/12/2026 |
| Fogli orari (4 orari x 4 scenari) | `output/fogli_orari/` | APPROVATO (riferimento) | 06/12/2026 |
| Spiaggia italiana dall'alto (ombrelloni, teli, battigia, mare) | `world/places/spiaggia.js` | APPROVATO | 13/12/2026 |
| Piazzetta: tavolo del bar apparecchiato (solo con `spec.tavolo`; senza, la piazzetta approvata non cambia) | `world/places/piazzetta.js` | APPROVATO | 13/12/2026 |
| Santa Lucia (Italia in miniatura) | `world/places/santa_lucia.js` | PROVA | 06/12/2026 |
| Columbus: porto di Palos 1492, mappa del 1492 (`world/places/mappa_1492.js`, `assets/geo/mondo/`), croci sulle vele; fogli `output/columbus/01_prova_palos.png`, `01_prova_mappa.png` | PROVA | 14/12/2026 |
| Columbus: 4 marinai 2D (mozzo, marinaio col berretto rosso, marinaio col fazzoletto, nostromo con barba grigia) da `npc_base` | `characters/npc_marinai.py`, `output/columbus/03_marinai.png` | APPROVATO | 14/12/2026 |
| Columbus: villaggio Lucayan solo da lontano (7 capanne tonde col tetto di paglia, fuoco col fumo periodico, 3 canoe in secca, 1 canoa con 2 rematori minuscoli) | `world/places/oceano.js` (`island.villaggio`), `output/columbus/01_prova_lucayan.png` | APPROVATO | 14/12/2026 |
| Columbus: luci di Alex sul ponte (alba_mare, giorno, tempesta, lampo, notte_lanterna con bagliore caldo) e lanterna 3D | `characters/lupo_luce.py` (LUCI aggiunte, le 3 vecchie invariate), `world/places/oceano.js` (`lanterna`), `output/columbus/04_luci_alex.png` | APPROVATO | 14/12/2026 |
| Columbus: storyboard 10 scene (fotogrammi chiave) + font con ñ · … (SANS e ARCADE) | `tools/storyboard_columbus.py`, `docs/scripts/columbus_storyboard.md`, `engine/gfx/font.py`, `engine/gfx/arcade_font.py`, `output/columbus/05_storyboard.png` | APPROVATO (scena 2 solo voce) | 14/12/2026 |
| Columbus: proof 90 s con voce (Kokoro am_michael, marinai am_onyx/am_fenrir), senza musica; uccelli e ramo | `tools/proof_columbus.py`, `tools/voce_columbus.py`, `output/columbus/proof_columbus.mp4` (non in git), `proof_columbus_contact.png` | IN REVISIONE | 14/12/2026 |
| Columbus v2: dialogo nuovo di Giulio (Alex + Spicchio, 6 scene); Spicchio usato anche in Columbus (codice e voce `af_nicole` dal ramo della pizza); 3 navi lontane all'orizzonte nell'hook; il Portogallo non si cita | `docs/scripts/columbus_v2_valutazione.md`, `characters/spicchio.py`, `tools/voce_columbus_v2.py` | APPROVATO | 15/12/2026 |
| Columbus v2: voce 97 s (Alex am_michael 1,17, Spicchio af_nicole 1,19, +0,3 s tra le scene) | `tools/voce_columbus_v2.py`, `audio/voice/columbus_v2/` | APPROVATO | 15/12/2026 |
| Columbus v2: storyboard 20 riquadri (Alex in mare con la tavola, mappa NASA allargata, Spagna, mappa immaginata/vera, colonizzazione, conquista, villaggio vuoto) | `tools/storyboard_columbus_v2.py`, `docs/scripts/columbus_v2_storyboard.md`, `output/columbus/06_storyboard_v2.png` | APPROVATO | 15/12/2026 |
| Columbus v2: proof 97 s (voce + whoosh e pop, niente musica; QA consegnabile, loop 0,61) | `tools/proof_columbus_v2.py`, `output/columbus/proof_columbus_v2.mp4` (non in git), `proof_columbus_v2_contact.png` | IN REVISIONE | 15/12/2026 |
| Columbus: oceano low poly (onde periodiche, riflesso del sole, tempesta), navi 1492 (nao e caravella), isola con palme, cielo "tempesta" (`engine/gfx/sky.py`, `styles/lights.json`), prova onde `output/columbus/columbus_prova_onde.mp4` | `world/places/oceano.js`, `world/lib/nave.js`, `tools/prova_columbus.py`, `output/columbus/01_prova_mare.png`, `01_prova_isola.png` | PROVA | 13/12/2026 |
| Mappa Italia "dal satellite" in codice (rilievo SRTM/ETOPO, terra che segue i confini ISTAT, paesi vicini scuriti) + 20 regioni con confini crema | `tools/italia_mappa_sheet.py`, `assets/geo/italia/`, `output/made_in_italy/mappa_sheet.png` | APPROVATO (look e versione 3D `world/places/italia_mappa.js`) | 11/12/2026 |

Nota: gli ambienti sono APPROVATI perché la tua bozza della Bibbia li elenca come "approvati esistenti" (sezione 4).
La data è quella dei fogli orari.

## Video
| Cosa | File | Stato | Data |
|---|---|---|---|
| Who is Alex Donghi?: proposte 1, 2, 3, 5, 6 dello storyboard, niente freccia follow, musica chiptune in codice | `videos/who_is_alex_storyboard.md` | APPROVATO | 12/12/2026 |
| Who is Alex Donghi?: sprite delle etichette (pasta, elmo, bandiera, grafico) | `engine/gfx/sprite_etichette.py`, `output/who_is_alex/etichette.png` | APPROVATO | 13/12/2026 |
| Who is Alex Donghi?: voce di Alex = Kokoro `am_michael` (scelta di Giulio) | `tools/voce_who_is_alex.py`, `audio/voice/who_is_alex/am_michael.wav` | APPROVATO | 12/12/2026 |
| Who is Alex Donghi?: musica chiptune e audio di prova | `engine/audio/song_who_is_alex.py`, `tools/voce_who_is_alex.py`, `tools/audio_who_is_alex.py`, `output/who_is_alex/audio_prova.m4a` | APPROVATO | 13/12/2026 |
| Who is Alex Donghi?: durata 28 s, "Sooo..." a 0,5 s dopo lo zoom veloce, transizioni con camera veloce (Giulio, 13/12) | `videos/who_is_alex_storyboard.md` | APPROVATO | 13/12/2026 |
| Who is Alex Donghi?: note sul proof (niente NPC in spiaggia, 2 IMPACT, scritte grandi, primi piani, NPC seduti, niente uomo adulto) | `videos/who_is_alex_storyboard.md`, Bibbia v1.4 punti 5-6 | APPROVATO | 13/12/2026 |
| Columbus v2 (95 s, con Alex e Spicchio, mappe stile tesoro, cerchio parlante, musica "ROTTA A OVEST", voce > musica > effetti) | `archive/columbus_v2/`, `tools/proof_columbus_v2.py` | APPROVATO E ARCHIVIATO | 16/12/2026 |
| Columbus v2: thumbnail (IMPACT stile "WHO AM I?" allungato in verticale: "CRISTOFORO" crema + "COLOMBO" rosso, Alex sulla tavola, senza Spicchio, @8bititaly in basso) | `archive/columbus_v2/columbus_v2_thumbnail.png` (`python3 -m tools.thumb_columbus 2.5`) | APPROVATO E ARCHIVIATO | 16/12/2026 |
| Who is Alex Donghi?: thumbnail (IMPACT "WHO AM I?", senza sottotitoli, @8bititaly in basso) | `archive/who_is_alex/who_is_alex_thumbnail.png` (`python3 -m tools.proof_who_is_alex copertina`) | APPROVATO | 13/12/2026 |
| Who is Alex Donghi? (28 s, con Alex, 2 IMPACT, voce am_michael, voce > musica > effetti) | `archive/who_is_alex/`, `tools/proof_who_is_alex.py` | APPROVATO E ARCHIVIATO | 13/12/2026 |
| Who is Alex Donghi?: storyboard (10 riquadri veri, 30 s) | `videos/who_is_alex_storyboard.md`, `tools/storyboard_who_is_alex.py`, `output/who_is_alex/storyboard.png` | APPROVATO | 13/12/2026 |
| Made in Italy: storyboard v2 (25 scene, 30 s; loghi ancorati al 48% della regione, pop grande che si ancora, zoom per regione 2,2-4,5x) | `videos/made_in_italy_storyboard.md`, `tools/storyboard_made_in_italy.py`, `output/made_in_italy/storyboard.png` | APPROVATO | 11/12/2026 |
| Made in Italy: i 20 loghi (15 di Giulio + 5 da Commons, Armani con aquila), max 100x44 px nativi, contorno scuro se il contrasto è basso | `assets/loghi/made_in_italy/`, `tools/loghi_sheet.py`, `output/made_in_italy/loghi_sheet.png` | APPROVATO | 11/12/2026 |
| Made in Italy "one brand per region" (video n.2, 30 s, mappa 3D, voce af_heart, voce > musica > effetti) | `archive/made_in_italy/`, `tools/video_made_in_italy.py` | APPROVATO E ARCHIVIATO | 11/12/2026 |
| pizza30 "How to make real Italian pizza" (video ufficiale n.1) | `archive/pizza30/` | APPROVATO E CONSEGNATO | 09/12/2026 |

## Documenti
| Cosa | File | Stato | Data |
|---|---|---|---|
| Bibbia v1.4 (eccezioni del video "Who is Alex Donghi?", approvate da Giulio) | `docs/BIBBIA.md` | APPROVATO | 12/12/2026 |
| Regola audio: voce > musica > effetti | `docs/BIBBIA.md` 5.5, `CLAUDE.md` | APPROVATO | 11/12/2026 |
| Bibbia v1.3 (eccezione loghi "Made in Italy") | `docs/BIBBIA.md` | APPROVATO | 11/12/2026 |
| Bibbia v1.2 (chiusa) | `docs/BIBBIA.md` | APPROVATO | 10/12/2026 |

## Columbus v2: cerchio personaggio (16/12/2026)
- APPROVATO (Giulio): cerchio variante A (r 52, in basso), bordo blu Alex, bordo rosso Spicchio, fumetto con la battuta.
- APPROVATO: col fumetto niente sottotitoli; Spicchio intero solo in mare (scene 1 e 16), altrove solo cerchio.
- APPROVATO (Giulio, 16/12): si chiama **Cerchio parlante** (`engine/gfx/cerchio_parlante.py`), regola di tutti i video
  (Bibbia 5.4.1): solo zone safe in alto/basso, ancorato a sx/dx, mai sopra Alex; in alto toglie il titoletto.
- APPROVATO (Giulio, 16/12): posti del cerchio dentro il riquadro x 50-310, y 70-470, staccati dai bordi (crop dei social).
- PROVA: mappa stile carta del 1492 semplice (terra tutta ocra, mare azzurro tenue, costa rialzata in prospettiva,
  righe lungo la costa, onde ogni tanto), anche l'Asia immaginata (`tools/mappa_1492_pergamena.py`,
  `output/columbus/08_prova_mappa_pergamena.png`).
- PROVA (Giulio, 16/12 sera): mappa piatta, niente rilievo né righe attorno ai continenti; segni leggeri color sabbia
  sulla terra; Spagna rossa quando si accende; nel mondo del 1492 il pezzo di Groenlandia attaccato alla Russia
  (ponte di terra in `assets/geo/mondo/mondo_1492.json`). Proof completo: da fare quando Giulio lo chiede.
- PROVA (Giulio, 17/12): mappe in stile "carta del tesoro" del 1400: niente rilievi né 3D, terra e mare color carta,
  coste a inchiostro con tratteggio, macchie e pieghe, disegni (rosa dei venti, teschi, serpente, balena, nave),
  margini bruciati sullo schermo; croce rossa al posto dello spillo; rotta a inchiostro; navi disegnate; Spagna
  sobria (velatura scura + contorno); font TESORO per titoli e scritte pop (`engine/gfx/tesoro_font.py`).
  File: `tools/mappa_1492_pergamena.py`, `world/places/mappa_1492.js` (spec.pergamena), `tools/proof_columbus_v2.py`
  (`COLUMBUS_PERGAMENA=1`), `output/columbus/09_prova_mappa_tesoro.png`, `output/font_tesoro.png`.
- PROVA (Giulio, 17/12): stesso trattamento dell'Asia su tutte le mappe: coste vettoriali Natural Earth 1:50m
  (`assets/geo/mondo/terre_ne50.json`) al posto del rilievo, e toppe più definite dove la camera va vicino
  (Mediterraneo occidentale 60 px/grado, Caraibi 50 px/grado), così l'inchiostro resta fine ovunque.
- PROVA (Giulio, 17/12): scena 1 riscritta (Alex serio e spaventato sulla tavola; Spicchio "How did we end up here?";
  Alex tranquillo "I'm just recreating history."; la camera lascia i due verso l'orizzonte, poi whip sulla mappa);
  voce rifatta, video 95 s; "CHRISTOPHER / COLUMBUS" a schermo a tempo di voce; flotta con camera continua e
  grandangolo (ogni nave intera quando la nomina); tempesta con la nave al centro; terra 10% più scura del mare;
  font SANS con í á ó ú (prima "Santa María" usciva con "?"). Prova: `output/columbus/11_prova_scena1_flotta.png`.
- PROVA (Giulio, 17/12): 3 proposte di musica per Columbus, 120 BPM, re minore, archi + tamburi + percussioni +
  synth in codice (`engine/audio/song_columbus.py`), chiptune quasi assente: A "SALPARE" (epica), B "MARI IGNOTI"
  (scura), C "ROTTA A OVEST" (avventura leggera). File: `output/columbus/musica/proposta_{A,B,C}.mp4`.
- IN REVISIONE (16/12): proof completo Columbus v2, 95 s, mappe stile tesoro, musica C "ROTTA A OVEST" per tutto il
  video (VOCE > MUSICA > EFFETTI, voce pulita sotto i 120 Hz, cassa sub 50 Hz su ogni battito per tenere il polso a
  120 BPM sotto la voce). QA: CONSEGNABILE (-14,2 LUFS, -2,3 dBTP, 120 BPM, loop 0,61).
  File: `output/columbus/proof_columbus_v2_ipad.mp4` (non nel repo, troppo grande).
- IN REVISIONE (16/12): render Columbus v2 dopo il proof, senza cerchio parlante nella scena 1 (Giulio: si vedeva
  per un attimo). QA: CONSEGNABILE. File: `output/columbus/columbus_v2.mp4` (+ `_ipad.mp4`, non nel repo).
- PROVA (16/12): thumbnail 9:16 IMPACT, scena 1 con Alex aggrappato alla tavola, senza Spicchio, fondo verde,
  outline su Alex e tavola, dietro "CRISTOFORO" bianco e "COLOMBO" rosso (font IMPACT/ARCADE).
  File: `output/columbus/columbus_v2_thumbnail.png` (`python3 -m tools.thumb_columbus`).
- APPROVATO (Giulio, 16/12): render e thumbnail di Columbus v2 ("Ok, prepara il pacchetto pubblicazione"). Archivio e
  pacchetto pubblicazione in `archive/columbus_v2/`.
- TERMINATO E ARCHIVIATO (Giulio, 16/12): Columbus v2 con la thumbnail a scritta allungata; ramo unito in main.

## Top 10 auto 2026 (17/12/2026)
- APPROVATO (Giulio, 17/12): eccezioni della Bibbia v1.7 (auto sprite 2D 3/4 su blocchi che salgono, design vicino al
  vero senza marchi, targa "8BITITALY", Alex solo nel cerchio parlante, dati gen-nov presentati come "2026").
- PROVA (17/12): sprite della Panda (Pandina) in codice, modello a sezioni proiettato in 3/4, targa 8BITITALY,
  5 colori. File: `tools/auto_sprite.py`, `output/top10_auto/01_panda.png`.
- PROVA (17/12): le 10 auto in codice dalle foto di Giulio (`reference/top10_auto/`), modelli a sezioni con i
  dettagli di ognuna (griglie, fari, plastiche, tetto nero, binari, cerchi), colori a caso con seme fisso, targa
  8BITITALY, posizione e nome in ARCADE sopra; Ë aggiunta ai font SANS e ARCADE. File: `tools/auto_modelli.py`,
  `tools/auto_sprite.py`, `output/top10_auto/02_dieci_auto.png`.
- APPROVATO (Giulio, 17/12): le 10 auto (anche l'Aygo X al posto della vecchia Aygo della foto), colori a caso col
  seme 2026, targa 8BITITALY, nome sopra l'auto su due righe centrate (MARCA / MODELLO, ARCADE).
  File: `tools/auto_modelli.py`, `tools/auto_sprite.py` (`etichetta`), `output/top10_auto/02_dieci_auto.png`.
- APPROVATO (Giulio, 17/12): hook con tutte e 10 le auto a rotazione (una per battito), bagliore pop pixelato che
  ruota (fatto da Claude), niente Alex né cerchio nell'hook (il cerchio arriva dalla scena 2), numero "27,665" in oro
  + "CARS SOLD" sul blocco, fondo cielo giorno + tetti lontani + pavimento chiaro, blocchi color cartone, finale che
  torna all'hook per il loop; Yaris 27,665 (numero di Giulio).
- APPROVATO (Giulio, 17/12 sera, Bibbia v1.7 punti 7-9): scena 1 e chiusura in IMPACT (auto col contorno avorio,
  scritta gigante dietro, fondo verde col bagliore); resto di notte col paese in silhouette e pavimento scuro;
  blocchi a base quadrata tricolore (10 verde, 9 bianco, 8 rosso...). Sostituisce cielo giorno, tetti e blocchi cartone.
- APPROVATO (Giulio, 17/12): tutti i blocchi partono dallo stesso pavimento (camera fissa, base a y 470 nativi),
  stesso lato di base per tutti, blocchi distanziati (non si sovrappongono), cerchio di Alex fisso in basso a sinistra
  alla base del blocco. Vista 3/4 tenuta (la frontale era facoltativa).
- APPROVATO (Giulio, 17/12): numero che sale col blocco; cerchio fisso sul pavimento (sotto la base dei blocchi);
  colori di Yaris (ora gialla) e C3 (ora verde) scambiati; virgola ARCADE con la codina sotto la riga
  (`engine/gfx/arcade_font.py`, vale per tutti i video). Voce: `tools/voce_top10_auto.py` (am_michael).
- APPROVATO (17/12): storyboard 18 quadri.
- APPROVATO (Giulio, 17/12): posizione in grande (#10, #9 ... #1, ARCADE oro x2) sopra MARCA/MODELLO; niente più
  grafica che scivola: i blocchi stanno in fila e **la camera si muove** verso il blocco nuovo mentre sale (cielo e
  paese in parallasse, luna ferma). Auto e blocchi un po' più piccoli (32 px/m) per far stare #N fuori dalla zona alta.
- APPROVATO (Giulio, 17/12): **video finito**. Archivio `archive/top10_auto_2026/` (MP4, thumbnail, caption, QA).
  Thumbnail: scena 1 IMPACT coi titoli, sagoma blu "bloccata" con "?" (`tools/thumb_top10_auto.py`).
- (era PROVA) proof v2 60 s con voce, musica ed effetti, `tools/proof_top10_auto.py` ->
  `output/top10_auto/proof_top10_auto.mp4` + `proof_top10_auto_contact.png`. File: `tools/storyboard_top10_auto.py`, `output/top10_auto/03_storyboard.png`.

## La freccia, questa sconosciuta (17/12/2026)
- APPROVATO (Giulio, 17/12): 90 s in italiano col copione intero di GPT; "cazzo" resta; "Capisci?" in chiusura + 2 nel
  video; Spicchio in macchina (prova); IMPACT alla comparsa del SUV (momento da decidere). Bibbia v1.8.
- PROVA (17/12): provini voce italiana, 3 Alex (A im_nicola, B mix im_nicola+am_michael, C am_michael in italiano) e
  3 Spicchio (1 if_sara, 2 mix if_sara+af_nicole, 3 af_nicole in italiano), velocità 1,20 / 1,22; copione intero A1
  86,6 s. File: `tools/voce_la_freccia.py`, `output/la_freccia/provini_voce.mp4`, `output/la_freccia/dialogo_A1.mp4`.
- PROVA (17/12): provini voce v2 dopo "mancano di carattere": voce registrata di Giulio (originale, E più grave con
  rubberband, D trasformata col timbro am_michael da Chatterbox VC) e Chatterbox Multilingual in italiano con enfasi
  (F timbro Giulio enfasi 0,5, G timbro Giulio enfasi 0,9, H timbro am_michael enfasi 0,8, Spicchio timbro if_sara 0,8).
  Chatterbox gira in un ambiente a parte (`/home/user/venv_tts`, torch CPU, non nel motore). File:
  `tools/voce_chatterbox.py`, `tools/voce_la_freccia.py provini2`, `output/la_freccia/provini_voce_v2.mp4`.
- APPROVATO (Giulio, 17/12): voci Kokoro mescolate: **Alex B** = 60% im_nicola + 40% am_michael, **Spicchio 2** =
  60% if_sara + 40% af_nicole. "Optional" si dice all'italiana: "òpscional" /ˈɔpʃonal/ (sottotitolo resta "optional").
  File: `tools/voce_la_freccia.py` (`VOCE_ALEX`, `VOCE_SPICCHIO`, `PRONUNCIA`).
- PROVA (17/12): copione intero B2 a velocità 1,20/1,22 = 89,9 s (nessuno spazio per pause e azioni) e a 1,30 = 83,7 s
  (circa 6 s di margine). File: `output/la_freccia/dialogo_B2.mp4`, `output/la_freccia/dialogo_B2_veloce.mp4`.
- APPROVATO (Giulio, 17/12): **dialogo B2 veloce** (velocità 1,30, 83,7 s di voce, circa 6 s per pause e azioni).
  Combinazione e velocità diventano lo **standard dei video in italiano** (Bibbia v1.9, 5.6).
  File: `output/la_freccia/dialogo_B2_veloce.mp4`.
- PROVA (18/12): abitacolo 3D di un'utilitaria inventata (azzurro pastello, sedili sabbia, porte rosse, volante
  avorio, leva delle frecce a sinistra del piantone, spie e frecce esterne che lampeggiano a 120 BPM, via con case,
  persiane verdi, alberi tondi, auto parcheggiate). Alex in piedi nel vano piedi (il cruscotto basso copre le gambe),
  zampe a pugno sul volante (`Arm(30, 80, "pugno")`), coda nascosta (seduto: sta dietro, sullo schienale);
  Spicchio in piedi sul sedile accanto. 3 inquadrature. File: `world/places/auto.js`, `tools/prova_freccia.py`,
  `output/la_freccia/01_abitacolo.png`.
- PROVA (18/12): abitacolo v2 dalle reference di Giulio (`reference/auto_interni/`): sedili in stoffa scozzese con
  fianchi grigi e poggiatesta col buco (variante blu notte come la foto e variante cammello), cruscotto piatto con la
  tasca in stoffa e barra chiara, volante color cuoio a 4 razze col centro rettangolare (senza stemma), leva nera con
  anelli zigrinati. Alex: gomiti in fuori, zampe in alto sul volante ("10 e 10", `Arm(25, 120, "pugno")`), volante
  davanti alle zampe (margine di profondità 0,1 m solo in macchina). File: `world/places/auto.js`,
  `tools/prova_freccia.py`, `output/la_freccia/01_abitacolo.png`.
- PROVA (18/12): abitacolo v3 dalle note di Giulio sul foglio v2: scozzese verde scuro con righe in verdi poco più
  chiari, pannelli porta nel verde di contrasto, carrozzeria verde pastello (luminosità del vecchio azzurro), volante
  nero come la leva; schienali dritti smussati in cima, alti fin dietro la testa, sempre DIETRO ai personaggi (la
  profondità conta solo gli oggetti "davanti": niente glitch nei sedili); zampe SOPRA il volante (il volante resta
  davanti al corpo); copertura bombata del colore del cruscotto sulla parte bassa del volante, che nasconde il vano
  piedi; leva all'altezza del mozzo. Variante cammello tolta.
- PROVA (18/12): abitacolo v3b, tutto verde (Giulio): cruscotto, copertura, piantone, volante e leva in verdi scuri
  (luminosità dei vecchi grigi e neri), cielo dell'auto verde chiaro (luminosità del vecchio crema).
- **APPROVATO (18/12, Giulio)**: abitacolo v3b (`world/places/auto.js`, `output/la_freccia/01_abitacolo.png`).
  Ritocchi successivi per il primo piano: quadro strumenti spostato SOPRA il cruscotto (prima era nascosto dentro),
  spie delle frecce più grandi, tasca in stoffa solo dal lato di Spicchio, leva 1,3 volte più lunga e grossa.
- **APPROVATO (18/12, Giulio, "così come è")**: primo piano della zampa sulla leva (passo 1b), 4 s: zampa destra grande (disegnata alla profondità
  della leva) dal volante alla punta della leva, la spinge giù; stacco sul quadro visto da Alex: freccia sinistra verde
  che lampeggia, un clic per battito (120 BPM). `python3 -m tools.prova_freccia leva` -> `output/la_freccia/02_leva.mp4`.
- **APPROVATO (18/12, Giulio; poi tetto dell'auto di Alex più scuro, `#4f8a5c`)**: rotonda (passo 1c), nuovo ambiente `world/places/rotonda.js`: aiuola tonda con prato, siepe, alberi
  tondi e fiori; anello e 4 bracci con strisce pedonali, denti di squalo e spartitraffico; case colorate con persiane
  verdi; utilitaria gialla (frecce sempre spente) che entra e gira in senso antiorario; auto di Alex verde (stesso
  verde dell'abitacolo) che aspetta con la freccia destra. Auto low poly senza marchi né scritte in
  `world/lib/auto_kit.js`. `python3 -m tools.prova_freccia rotonda` -> `output/la_freccia/03_rotonda.png`.
- PROVA (18/12): SUV nero esagerato (passo 1d), `suv()` in `world/lib/auto_kit.js`: alto e largo, cerchi enormi
  cromati a 5 razze, vetri oscurati, griglia gigante a barre cromate senza stemma, fari a striscia, barre sul tetto,
  pedana, passaruota grossi; frecce presenti ma sempre spente; targhe con bande blu e centro bianco liscio (nessuna
  scritta). Gira nella rotonda (`spec.suv`, `spec.suvS`). `python3 -m tools.prova_freccia suv` ->
  `output/la_freccia/04_suv.png`.
- **APPROVATO (18/12, Giulio)**: SUV v2 dalle reference di Giulio (`reference/suv/`, solo l'idea, nessun design copiato): SUV coupé
  grosso (5,1 x 2,15 m), sagoma da profilo laterale estruso con spigoli arrotondati, tetto che scende verso dietro,
  montante posteriore grosso, barra rossa per tutta la larghezza, scarichi doppi, cerchi da 0,64 m a 10 razze,
  minigonne. **Targhe (Giulio)**: bianche con le bande blu come la targa 8BITITALY, senza scritta (`targa()`, anche
  sull'utilitaria).
- PROVA (18/12): banconota da 10 euro stilizzata (passo 1e), `characters/banconota.py`: solo l'idea della vera
  (rosso-arancio, carta chiara a sinistra, cerchio caldo, arco in mattoni generico, striscia argentata, stelline);
  niente bandiera, firma, scritte o disegni BCE. Griglia fissa 60x32 campionata nearest (pixel netti), si piega e
  ruota, va nella zampa "presa". **[PROPOSTA]** il "10" disegnato sulla banconota (variante senza pronta).
  `python3 -m characters.banconota` -> `output/la_freccia/05_banconota.png`.
- **APPROVATO (18/12, Giulio: "Ok proposta"): banconota da 10 euro col "10" disegnato.**
- PROVA (18/12): scaletta e storyboard (passi 2-3). Tempi veri dalla voce B2 veloce: 73,6 s di parlato + pause e
  azioni = **90 s esatti**, senza sforare. 23 inquadrature, IMPACT "SUV" a 57,3-58,5 s (comparsa del SUV dal basso).
  `python3 -m tools.voce_la_freccia battute` (una volta), `python3 -m tools.scaletta_freccia`,
  `python3 -m tools.storyboard_la_freccia` -> `output/la_freccia/storyboard.png`. **[PROPOSTA]** dentro l'IMPACT
  sottotitolo invece del cerchio (il cerchio coprirebbe il SUV); scritta IMPACT "SUV".
- **APPROVATO (18/12, Giulio: "Approvato, chiptune a 120 BPM, vai col proof"): storyboard e scaletta a 90 s,
  con le due proposte (IMPACT "SUV" col sottotitolo; fumetti lunghi a pezzi). Musica: chiptune 120 BPM
  (`engine/audio/song_la_freccia.py`, giro di 5 battute = 10 s, 9 giri in 90 s per il loop).**
- PROVA (18/12): proof `python3 -m tools.proof_la_freccia tutto` -> `output/la_freccia/proof_la_freccia.mp4`.
- 20/12, Giulio sul proof: camere troppo ferme in macchina, SUV lento. Anteprima (`output/la_freccia/anteprima.mp4`):
  zoom su chi parla nelle inquadrature a due, avvicinamento lento nelle singole, zoom secco sui "Capisci?", deriva
  "a mano" di pochi cm (periodo 90 s, loop esatto), SUV 2-3 volte più veloce. **APPROVATO (20/12, "Genera render
  definitivo")**, con la correzione: nessun cerchio parlante anticipato prima di un taglio (a 5,9 s lampeggiava
  quello di Spicchio). Render definitivo: `FRECCIA_NOME=la_freccia python3 -m tools.proof_la_freccia tutto` ->
  `output/la_freccia/la_freccia.mp4` (QA CONSEGNABILE, 20/12; copia leggera `la_freccia_ipad.mp4`).
- **APPROVATO E ARCHIVIATO (Giulio, 20/12: "Approvato, procediamo e unisci al main"): video finito.** Archivio
  `archive/la_freccia/` (MP4, caption, QA, contatto, storyboard); ramo unito in main.
- PROVA (20/12): 5 thumbnail IMPACT "LA FRECCIA" (scritta stile Columbus: "LA" crema, "FRECCIA" rossa, allungata),
  scene diverse: 1 Alex e Spicchio in macchina, 2 zampa sulla leva, 3 il SUV dal basso, 4 Alex con frecce e "?",
  5 zampa coi 10 euro e il SUV. Nelle 1, 2, 4 la scritta è su una riga in basso (in alto la coprivano i
  personaggi). `python3 -m tools.thumb_la_freccia` -> `archive/la_freccia/thumb_*.png`. Giulio sceglie la copertina.

## Serie "Italian Artists Explained in 1 Minute"
- **APPROVATO (23/12, Giulio)**: regole della serie (Bibbia v1.10) e disegno del carosello (box al centro, NOME, COGNOME,
  opera; scorre verso destra; pop leggero e fasci di luce dietro alla scelta).
- PROVA (23/12): libreria delle 10 opere simbolo in codice (`serie/artisti/opere.py`, `output/artisti/01_opere.png`).
- PROVA (23/12): 3 provini del narratore (A `bm_george`, B `am_fenrir`, C `af_heart`): `output/artisti/02_provini_voce.mp4`.
  Voce provvisoria nell'intro: B.
- PROVA (23/12): intro fissa di 10 s (`serie/artisti/ruota.py`, piazzetta al tramonto), provata su Leonardo e Caravaggio.
  `python3 -m serie.artisti.ruota <artista>`; voce `serie/artisti/voce.py`; test `python3 -m tests.test_artisti`.
- **APPROVATO (23/12, Giulio)**: narratore = voce C (`af_heart`), con i nomi degli artisti SEMPRE pronunciati in italiano
  (campo `fonemi` in `serie/artisti/artisti.json`).
- PROVA (23/12): intro v2, sostituisce la v1. Note di Giulio: niente riquadro blu, solo nome e sotto il quadro; stile IMPACT
  con verde trasparente sulla piazzetta; niente elenco di nomi; testo "Every Italian artist explained in 1 minute... Today,
  we're talking about... <nome>". 7 s. Se approvata serve l'eccezione in Bibbia: IMPACT in apertura e senza Alex (8.1).
- **APPROVATO (23/12, Giulio: "Ok perfetto")**: intro v2 in stile IMPACT (`serie/artisti/ruota.py`) ed eccezione in Bibbia
  (v1.11). Richiesta insieme all'ok: partenza 3 volte più veloce e frenata continua da roulette.
- IN REVISIONE (23/12): intro v3 = v2 + roulette (da 4 a circa 12 quadri al secondo). Voci pronte per tutti e 10 gli
  artisti; `output/artisti/03_scelta_tutti.png`. Guida: `serie/artisti/LEGGIMI.md`.
- IN REVISIONE (23/12): intro v4, curva di velocità disegnata da Giulio: 16 quadri al secondo in partenza, crollo entro 1 s,
  poi circa 2 al secondo costanti, frenata da 3,5 s e stop a 5 s. Sostituisce la v3.
- **APPROVATO E BLOCCATO (23/12, Giulio: "Ok, blocca l'intro")**: intro v4 della serie (`serie/artisti/ruota.py`, 7 s, curva di
  velocità di Giulio). Non si modifica senza il suo permesso; cambia solo l'artista.
- PROVA (23/12): copione v1 di Leonardo, 70 s (`docs/scripts/leonardo_copione.md`), voce `output/artisti/04_copione_leonardo.mp4`.
- **APPROVATO (23/12, Giulio: "Ok copione approvato, unisci al main")**: copione v1 di Leonardo, 70 s.
- PROVA (23/12): regia a libro pop-up, motore `serie/artisti/palco.py`, pilota scena 4 `output/artisti/05_scena_lettera_ipad.mp4`; aspetta l'ok di Giulio.
- **APPROVATO (23/12, Giulio: "Procedi. Bellissimo")**: regia a libro pop-up per tutta la serie (`serie/artisti/palco.py`), pilota della
  lettera a Milano, scritte brevi sui fogli di carta. La musica attuale NON gli piace più: si riscrive alla fine.
- PROVA (23/12): proof intero di Leonardo, 70 s, `output/artisti/06_leonardo_proof_ipad.mp4` (senza melodia).
- APPROVATO da Giulio (23/12): sottotitoli grandi con parola accesa, anche nell'intro (`output/artisti/06_leonardo_proof_ipad.mp4`).
- APPROVATO da Giulio (23/12): musica Italo disco (`disco` in `serie/artisti/musica.py`) per il video di Leonardo; giallo jazz e trap restano nel file.
- APPROVATO (Giulio, 23/12): **video finito e archiviato**, Leonardo `archive/italian_artists_01_leonardo/`.
- APPROVATO (Giulio, 23/12): copertina riutilizzabile della serie, stile IMPACT classico (`serie/artisti/copertina.py`, esempi in `output/artisti/copertine/`).
- APPROVATO (Giulio, 23/12): copione di Caravaggio (ep. 02), colori più scuri, Italo disco che sparisce nei momenti bui (`docs/scripts/caravaggio_copione.md`). Voce in PROVA.
- APPROVATA (Giulio, 23/12): voce di Caravaggio, `audio/voice/artisti/caravaggio_copione.wav`.
- APPROVATO (Giulio, 23/12, "Ok la luce"): Caravaggio scena 5, Chiaroscuro (`serie/artisti/scene_caravaggio_a.py`, luce in `serie/artisti/luce.py`): decide i colori scuri dell'episodio.
- APPROVATO (Giulio, 23/12, "Ok, genera versione finale"): proof intero di Caravaggio, 70 s, `output/artisti/10_caravaggio_proof_ipad.mp4` (scene in `serie/artisti/scene_caravaggio_a/b/c.py`).
- APPROVATO (Giulio, 23/12): **video finito e archiviato**, Caravaggio, con copertina e testi, in `archive/italian_artists_02_caravaggio/`.
- APPROVATO (Giulio, 23/12, "Ok procedi"): copione di Michelangelo (ep. 03), colori chiari, foglia di fico sul David (`docs/scripts/michelangelo_copione.md`). Voce in PROVA.
- APPROVATA (Giulio, 23/12, "Ok la voce"): voce di Michelangelo, `audio/voice/artisti/michelangelo_copione.wav`.
- APPROVATA (Giulio, 23/12, "Ok il David"): Michelangelo scena 5, David (`serie/artisti/scene_michelangelo_a.py`), marmo, colori chiari e foglia di fico (`serie/artisti/marmo.py`).
- APPROVATO (Giulio, 23/12, "Ok, genera versione finale"): Michelangelo, passaggio alla versione finale di 70 s (scene in `serie/artisti/scene_michelangelo_a/b/c.py`).
- APPROVATO (Giulio, 23/12, "Ok approvati"): **video finito e archiviato**, Michelangelo, con copertina e testi, in `archive/italian_artists_03_michelangelo/`.
- APPROVATO (Giulio, 23/12, "Scelgo A, confermo tutto"): Bernini (ep. 04), copione v2, voce, pausa della musica, colori "teatro al tramonto", scena 4 Apollo e Dafne nello **stile di oggi (A)**. La prova più 8-bit (B) resta solo come interruttore, non si usa nella serie (`serie/artisti/scene_bernini_a.py`, interruttore `OTTO=2` in `palco.py`).
- APPROVATO (Giulio, 23/12, "Ok, genera versione finale"): proof intero di Bernini, 70 s, `output/artisti/14_bernini_proof_ipad.mp4` (scene in `serie/artisti/scene_bernini_a/b/c.py`).
- APPROVATO (Giulio, 23/12, "Ok approvati"): **video finito e archiviato**, Bernini, con copertina e testi, in `archive/italian_artists_04_bernini/`.
- PROVA (Giulio, 25/12: "Molto interessante. Salvalo nel main come una cosa a parte"): stile "Neon Tricolore", separato dalla V3, che non cambia. Scheda, fogli e codice in `manifesto/` (dal 26/12 si chiama Manifesto).
- IN REVISIONE (25/12): clip di prova Neon Tricolore, moka che gira con lampada in movimento, 5 s muta (`manifesto/prima_versione/clip_moka.py`).
- SCARTATA (Giulio, 26/12: "Teniamo solo la prima versione pixelata. Cancella il motore nuovo"): Neon Tricolore in versione solida, senza pixel art. Motore e fogli cancellati.
- DECISO (Giulio, 26/12): Neon Tricolore va avanti solo in pixel e dietro le quinte; "per ora lo stile resta v3 ed ufficiale". Ogni scena si dirige con camera, luce e descrizione di cosa succede; video fluidi e dinamici.
- IN REVISIONE (Giulio, 26/12: "Tutto bellissimo. Non mi convince solo la tonalità dei colori"): Neon Tricolore, colori nuovi scelti da lui (elementi Navy `#101B35`, Blue `#347FAF`, Green `#399565`, Tomato `#D94F45`; caption Ivory `#F2E9D8`, evidenza Sun `#EAB957`), foglio `manifesto/png/13_colori.png`, codice in `manifesto/colori.py`.
- IN REVISIONE (26/12): Neon Tricolore, libreria di oggetti, case, natura e persone con braccia e mani (solo in questo stile), fogli 06-12, schede di regia, filmati di prova "Il caffè sospeso" (30 s) e "In piazza" (24 s, un piano sequenza con 8 movimenti di camera). Azzurro come quarto colore: [PROPOSTA], un solo significato per video.
- **DECISO e SALVATO** (Giulio, 26/12: "Ok salva motore grafico e palette attuale con un nome. Non va a modificare nulla di quello che abbiamo bibbiato fino ad oggi. Diventa un altro motore grafico, da usare in futuro"): il motore si chiama **Manifesto** (ex Neon Tricolore), versione **0.1**, cartella `manifesto/`, tavolozza "manifesto" approvata, foglio `manifesto/png/00_manifesto.png`, scheda `manifesto/SCHEDA.md`. **Bibbia, V3, Alex e NPC non cambiano.** Resta in lavorazione: si modifica solo lì dentro finché Giulio non lo dice pronto.
- PROVA (Giulio, 26/12: "Si prepara il video di prova con voce e sottotitoli. In inglese, voce femminile con carattere che recita non legge. Voglio sia viva non un robot impostato"): Manifesto, video **"The Italian Goodbye"**, 30 s, loop, in inglese. Voce inventata "Fiamma" [PROPOSTA] che recita 16 battute, labiale, sottotitoli a tempo, 6 scene dirette. Regia e copione in `manifesto/regie/italian_goodbye*.json`, schede `manifesto/png/regia_italian_goodbye_*.png`, video `manifesto/clip/italian_goodbye.mp4` (si rifà con `python3 -m manifesto.film italian_goodbye`). Vale solo per Manifesto: le voci ufficiali della Bibbia non cambiano.
- **APPROVATO** (Giulio, 27/12: "Tieni la voce di Fiamma e unisci nel main come Manifesto 0.2"): **Manifesto 0.2**. La voce di Manifesto è **Fiamma** (campione `manifesto/voci/fiamma.wav`). Lo stile ufficiale resta la V3; per pubblicare un video in Manifesto serve ancora l'ok di Giulio.
- **APPROVATO** (Giulio, 27/12: "Va bene così, prepara il foglio del giorno e registra le voci"): copione di **"The Two-Hour Rule"**, 60 s, in inglese, di giorno, per Manifesto (`manifesto/regie/two_hours_copione.json`).
- **APPROVATO** (Giulio, 27/12: "Il foglio del giorno va bene"): **Manifesto di giorno**, mattina, mezzogiorno e pomeriggio, senza colori nuovi (`manifesto/png/14_giorno.png`, `manifesto/scene/giorno.js`). Vale solo per Manifesto.
- **APPROVATO** (Giulio, 27/12: "Tieni la Nonna roca e prepara le schede di regia"): voci di "The Two-Hour Rule", 20 battute al loro posto nei 60 s (provino con quadri fermi: `python3 -m manifesto.provino two_hours`). La **Nonna** ha la sua voce, bassa e roca (campione `manifesto/voci/nonna.wav`). Vale solo per Manifesto.
- **APPROVATO** (Giulio, 27/12: "Sì, tieni Carla e il cielo, passa alla prova animata"): Manifesto, **schede di regia di "The Two-Hour Rule"**, 12 scene, 60 s: camera, luce, suono e un fotogramma per ogni gesto (`manifesto/png/regia_two_hours_0.png` tutto il film, `_1`...`_4` scena per scena; regia in `manifesto/regie/two_hours.json`, scene in `manifesto/scene/two_hours.js`). Approvate anche le due idee: Carla che si vede a Milano per un secondo e mezzo (scena 7) e il cielo che corre per un giorno intero prima del loop (scena 12).
- **APPROVATO** (Giulio, 27/12: "Tutto perfetto. Ti ricordo che siamo solo in fase di test. Attualmente non pubblichiamo alcun video con lo stile manifesto"): Manifesto, **prova animata di "The Two-Hour Rule"**, 60 s, loop, in inglese: le 12 scene in movimento con voci, sottotitoli, musica ed effetti scritti in codice (`manifesto/regie/two_hours_musica.py`). File leggero 720x1280, si rifà con `python3 -m manifesto.film two_hours --prova`. È un video di test e si chiude così ("termina così come test, approvato"): niente render completo, **non si pubblica**.
- **APPROVATO** (Giulio, 27/12: "Ok unisci tutto nel main come manifesto 0.3"): **Manifesto 0.3**, con il giorno, la spiaggia, la voce della Nonna e "The Two-Hour Rule" come test. Lo stile ufficiale resta la V3.
- **DECISO** (Giulio, 27/12: "Idea è di creare video cinematografici come nei test realizzati. Video storici, narrazione, schetch comici, il dialogo, le voci e le inquadrature ne faranno da protagonisti"): direzione di Manifesto. Fiamma e la Nonna sono personaggi fissi. **Alex resta fermo**: il suo passaggio al motore 3D si valuta insieme ("Alex lo guardiamo assieme, quindi hold").
- IN REVISIONE (27/12): Manifesto, basi per i video cinematografici, tutte **[PROPOSTA]**: volti, costumi e luoghi (`manifesto/png/16`-`18`), voci in `manifesto/voci/proposte/`, 22 musiche ed effetti, `manifesto/GUIDA.md` e `NOMI.md`.
- IN REVISIONE (Giulio, 27/12: "bianco forse troppo piatto"): Manifesto, pelle a colori come opzione, `manifesto/png/19_pelle_colorata.png` e `20_tutti_a_colori.png`. I film già finiti restano com'erano.
- PROVA (27/12): Manifesto, sketch **"The Bill of Rome"**, 30 s, loop, in inglese, fatto solo coi pezzi pronti (`manifesto/regie/bill_of_rome.json`). Non si pubblica.
- **APPROVATO** (Giulio, 27/12: "Musiche, luoghi, costumi e volti nuovi salva tutto da usare in futuro"): Manifesto, 22 musiche, 25 luoghi, costumi e volti nuovi (fogli `manifesto/png/16`-`18`, elenco `manifesto/NOMI.md`).
- **APPROVATO** (Giulio, 27/12: "Narratore n.1, Zio n.4, Nipote n.7"): Manifesto, voci del narratore, dello zio e del nipote (`manifesto/voci/narratore.wav`, `zio.wav`, `bimbo.wav`).
- **APPROVATO** (Giulio, 27/12: "Pelle ok mediterranea"): Manifesto, pelle mediterranea per i film nuovi. Confrontata con gialla, arancione e azzurra (`manifesto/png/21_pelli_prova.png`), scartate: "Confermo mediterranea".
- **APPROVATO** (Giulio, 27/12: "Sketch the bill of Rome PERFETTO"): Manifesto, sketch **"The Bill of Rome"**, prova animata di 30 s, loop, in inglese (`manifesto/regie/bill_of_rome.json`). Chiuso come test, non si pubblica.
- **APPROVATO** (Giulio, 27/12: "Unisci tutto nel main come manifesto 0.4"): **Manifesto 0.4**. Lo stile ufficiale resta la V3.
- PROVA (Giulio, 27/12: "valuterei porting in 3D [...] Va convertito da v3 a manifesto"): **Alex in 3D dentro Manifesto**, [PROPOSTA]: valutazione dei rischi `manifesto/ALEX.md`, fogli `manifesto/png/22_alex.png` e `23_alex_facce.png`, clip `alex_prova`. L'Alex ufficiale 2.5D della V3 non cambia.
- IN REVISIONE (Giulio, 28/12: "Andrei lavorerà nei prossimi giorni Alex per ora salva tutto nel main. Siamo già ad un buon livello, ma c'è da sistemare qualcosa"): Alex in 3D dentro Manifesto, unito nel `main` come prova, non ancora approvato. Da dove si riparte: `manifesto/RIPARTI.md`.
- **APPROVATO** (Giulio, 28/12: "Battute approvate, genera voci"): dialogo di **"The Bill of Rome" 2**, 60 s, in inglese (`manifesto/regie/bill_of_rome_2_copione.json`). 
- **APPROVATO** (Giulio, 28/12: "Tutto perfetto, aggiungerei solo uno stacco/transizione dalla scena con il camino alla scena dove introduce Cesare nel 44bc"): voci nuove e prova animata di **"The Bill of Rome" 2**.
- **APPROVATO** (Giulio, 28/12: "Ok confermo tutto. Genera render finale"): stacchetto "viaggio nel tempo" di **"The Bill of Rome" 2** (tuffo nel camino, vortice, uscita sul Foro), contatore che parte dal 2026. Render finale fatto il 28/12 e archiviato in `archive/manifesto/bill_of_rome_2/`. **Non pubblicato.**
- **APPROVATO** (Giulio, 28/12: "Copertina scelgo la n.1"): copertina di **"The Bill of Rome" 2**, schema SOLO, "WHO PAID?", fondo rosso (`archive/manifesto/bill_of_rome_2/bill_of_rome_2_thumbnail.png`).
- **APPROVATO** (Giulio, 28/12: "Come preset thumbnail tieni gli sfondi con colori differenti in palette. Cosi' da non avere un feed monoscromatico"): preset delle copertine Manifesto (`manifesto/copertina.py`, guida in `manifesto/GUIDA.md`), un colore diverso a ogni video. IN REVISIONE: gli sfondi giallo e notte, aggiunti dopo la sua richiesta. Le copertine `esempio_*` sono solo prove.
- **APPROVATO PER LA PUBBLICAZIONE** (Giulio, 28/12: "Controllato da telefono OK, pubblico oggi OK"): **"The Bill of Rome" 2**, il primo video in stile Manifesto a uscire. Vale per questo video; per gli altri serve il suo ok.
- **LOGO UFFICIALE** (Giulio, 28/12: "Salvalo anche su main come logo ufficiale"): logo 8BIT ITALY coi colori della palette Manifesto, in `brand/`.
- **FOTO PROFILO UFFICIALE** (Giulio, 28/12: "Azzurro va bene, tienila come foto profilo ufficiale"): `brand/foto_profilo.png`, raggi azzurri e logo in rilievo.
- **PUBBLICATO** (Giulio, 28/12: "Ok archivialo come pubblicato con motore manifesto, mi interessa che sia flag differente da v3 per non confondere"): "The Bill of Rome" 2, in `archive/manifesto/bill_of_rome_2/`. I video Manifesto hanno cartella propria e la riga MOTORE; elenco in `archive/REGISTRO.md`. Descrizione dei canali in `brand/descrizione_canali.md`.
- **APPROVATO** (Giulio, 28/12: "Per il resto ok, poi vado a registrare le voci"): dialogo (28 battute) e prova animata coi bip di **"The Man Who Stole the Mona Lisa"**, 90 s, loop, in inglese, Manifesto (`manifesto/regie/mona_lisa_copione.json`). Mancano voci vere e render finale. Non pubblicato.
- **APPROVATO** (Giulio, 28/12: "Scelgo A"): la **Gioconda rifatta dal quadro vero coi colori della foto** (`manifesto/js/elementi/gioconda.js`, foglio `manifesto/png/24_gioconda.png`). I suoi colori fuori palette valgono solo dentro il quadro: il resto resta nella tavolozza Manifesto.
- **APPROVATO** (Giulio, 28/12: "Tutto ok, attendiamo le voci"): prova animata di **"The Man Who Stole the Mona Lisa"** con la Gioconda A in tutte le scene (ancora coi bip). Si aspettano le voci vere.
- **APPROVATO** (Giulio, 28/12: "Ok render finale, copertina e captions"): **"The Man Who Stole the Mona Lisa"** con le voci vere (90 s, inglese, stile Manifesto). Render finale in `archive/manifesto/mona_lisa/`.
- **APPROVATO** (Giulio, 29/12): copertina azzurra **"I was kidnapped!"** (`mona_lisa_solo`). Pubblicazione da decidere.
- **APPROVATO** (Giulio, 30/12: "Tutto bellissimo, per ora riesci a salvare tutto nel main? Approvo tutto"): **Manifesto 0.5**. Dentro: 72 personaggi con scheda e voce (`manifesto/COMPAGNIA.pdf`), guardaroba e costumi, 63 luoghi nuovi (`manifesto/LUOGHI.md`), veicoli, animali, oggetti (fogli `manifesto/png/25`-`33`), dieci rubriche (`manifesto/RUBRICHE.md`), piloti `esperti_pisa` e `sportello4_michelangelo` come prove. Non comprende Alex in 3D, che resta in revisione con Andrei. Lo stile ufficiale resta la V3; ogni video da pubblicare ha bisogno del suo ok.
- **DECISO** (Giulio, 30/12: "Per ora non so ancora quali personaggi voglio tenere, si possono salvare tutti? La mia idea è di avere tanti attori, che possano fare da comparsa o protagonisti a seconda del video"): si tengono **tutti e 72**; nessun protagonista fisso, ogni storia cambia attori.
- **DECISO** (Giulio, 30/12): il **dopamine loop è lo scheletro** dei film Manifesto, anche sketch leggeri senza una storia; il loop finale si mette se possibile "ma senza rovinare il film. Un film può anche finire senza loop". Vale per Manifesto: nella V3 il loop perfetto dei verticali brevi resta obbligatorio (Bibbia).
- **APPROVATO** (Giulio, 1/1/2027: "Tutto perfetto. Scena 1 campo più largo, si deve vedere anche l'ufficio. Per il resto bellissimo. Sistema solo il piano iniziale allargandolo un po, per il resto mantieni tutto. Renderizzare, thumbnail e caption"): **"Come funziona un'azienda italiana"** in Manifesto con l'Alex nuovo, 119 s, italiano (`manifesto/regie/azienda_regia.py`): hook con volo sull'orologio e sirena bitonale, capo di cubetti dal telefono, voci. Piano iniziale allargato, render finale e testi in `archive/manifesto/azienda/`.
- **APPROVATO** (Giulio, 1/1/2027: "Ok thumbnail n2. Ok captions"): copertina n.2 di **"Come funziona un'azienda italiana"**, schema DUELLO, "Mezza giornata?", fondo giallo e verde (`manifesto/copertine/azienda_duello.json`), e i testi in `archive/manifesto/azienda/azienda_caption.txt`.
- **PUBBLICATI** (Giulio, 1/1/2027: "Unisci al main, archivia come pubblicato. Archivia come pubblicato anche il video I was kidnapped"): **"Come funziona un'azienda italiana"** (`archive/manifesto/azienda/`) e **"The Man Who Stole the Mona Lisa"**, copertina "I was kidnapped!" (`archive/manifesto/mona_lisa/`). Elenco in `archive/REGISTRO.md`.
- **APPROVATO** (Giulio, 1/1/2027: "Procedi", alla domanda se andasse bene il dialogo con la Nonna che alla fine si rivela la vera ladra): **dialogo e finale di "Nobody's Home"** (Manifesto, inglese, circa 100 s, `manifesto/regie/nobodys_home_copione.json`). Sentito il primo provino, Giulio (1/1/2027) ha chiesto una voce del ladro più espressiva e spaventata, la battuta 4 "This is a carpet. Take off your shoes." e ha scritto "Sistema voci e procedi con regia". Ricevuti il provino con la nuova voce (`manifesto/voci/ladro.flac`) e le schede di regia (`manifesto/png/regia_nobodys_home_1-4.png`), alla domanda se andassero bene e se passare alla prova animata ha risposto "Procedo" (2/1/2027): si va avanti con quella voce e quella regia. Vista la prova animata completa: "Render finale, thumnail e captions. Infine unisci tutto al main quando ti confermo la thumbnail" (2/1/2027): prova approvata, render finale fatto (`archive/manifesto/nobodys_home/`). **PUBBLICATO** (Giulio, 2/1/2027: "Cop 2. Ottimo lavoro archivia come pubblicato. Unisci tutto nel main"): copertina n.2 "You're late" (`nobodys_home_solo`), video e testi in `archive/manifesto/nobodys_home/`.
