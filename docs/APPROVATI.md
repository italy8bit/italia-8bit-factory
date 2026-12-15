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
| Who is Alex Donghi?: thumbnail (IMPACT "WHO AM I?", senza sottotitoli, @8bititaly in basso) | `archive/who_is_alex/who_is_alex_thumbnail.png` (`python3 -m tools.proof_who_is_alex copertina`) | APPROVATO | 13/12/2026 |
| Who is Alex Donghi? (28 s, con Alex, 2 IMPACT, voce am_michael, voce > musica > effetti) | `archive/who_is_alex/`, `tools/proof_who_is_alex.py` | APPROVATO E ARCHIVIATO | 13/12/2026 |
| Who is Alex Donghi?: storyboard (10 riquadri veri, 30 s) | `videos/who_is_alex_storyboard.md`, `tools/storyboard_who_is_alex.py`, `output/who_is_alex/storyboard.png` | APPROVATO | 13/12/2026 |
| Made in Italy: storyboard v2 (25 scene, 30 s; loghi ancorati al 48% della regione, pop grande che si ancora, zoom per regione 2,2-4,5x) | `videos/made_in_italy_storyboard.md`, `tools/storyboard_made_in_italy.py`, `output/made_in_italy/storyboard.png` | APPROVATO | 11/12/2026 |
| Made in Italy: i 20 loghi (15 di Giulio + 5 da Commons, Armani con aquila), max 100x44 px nativi, contorno scuro se il contrasto è basso | `assets/loghi/made_in_italy/`, `tools/loghi_sheet.py`, `output/made_in_italy/loghi_sheet.png` | APPROVATO | 11/12/2026 |
| Made in Italy "one brand per region" (video n.2, 30 s, mappa 3D, voce af_heart, voce > musica > effetti) | `archive/made_in_italy/`, `tools/video_made_in_italy.py` | APPROVATO E ARCHIVIATO | 11/12/2026 |
| The history of pizza: Spicchio, foglio del personaggio (1,3 m, guanti da cartone, braccia e gambe a bastoncino; NON nella Bibbia per ora) | `characters/spicchio.py`, `output/spicchio/01_foglio_spicchio.png` | APPROVATO | 14/12/2026 |
| The history of pizza: voce di Spicchio = Kokoro `af_nicole` (scelta di Giulio) | `tools/spicchio_voci.py`, `output/spicchio/voce_af_nicole.m4a` | APPROVATO | 14/12/2026 |
| The history of pizza: Alex vestito da pizzaiolo (giacca, grembiule, cappello col tricolore, baffoni; eccezione del solo video alla regola "niente caricatura") | `characters/alex_pizzaiolo.py`, `output/storia_pizza/alex_pizzaiolo.png` | APPROVATO | 15/12/2026 |
| Metodo per costruire luoghi e palazzi (Giulio: "salva tutto") | `docs/COSTRUIRE_LUOGHI.md`, `world/lib/architettura.js` | APPROVATO | 15/12/2026 |
| The history of pizza: storyboard v2 (34 riquadri, montaggio dinamico dove serve, Alex piccolo tranne forno e IMPACT, Spicchio piccolo che vola) e le 5 proposte (No tip, Bo, Follia, parcheggiatore, baffi) | `videos/storia_pizza_storyboard.md`, `output/storia_pizza/storyboard_v2.png` | APPROVATO | 14/12/2026 |
| The history of pizza: durata 90 s col testo intero (le voci vere durano circa 70 s, non entrano in 60 s); tempi degli stacchi presi dalle voci | `tools/voce_storia_pizza.py`, `audio/voice/storia_pizza/pezzi.json` | APPROVATO | 14/12/2026 |
| The history of pizza: testo v3 (5 storie per intero, niente mappa, senza pizza fritta, "Booooh"); si fa a pezzi | `videos/storia_pizza_testo_v3.md` | APPROVATO | 15/12/2026 |
| The history of pizza: proof pezzo 1 (0-24 s, pizzeria + Gaeta) | `output/storia_pizza/pezzo_1_contact.png`, `tools/proof_storia_pizza.py` | APPROVATO | 15/12/2026 |
| The history of pizza: durata 96 s con la domanda finale ai commenti; via libera sul testo finale ("12 pizzas", "oldest written 'pizza' we know of", UNESCO "world heritage") | `tools/voce_storia_pizza.py`, `videos/storia_pizza_testo_v3.md` | APPROVATO | 15/12/2026 |
| REGOLA MAPPE: ogni mappa usa la mappa NASA in stile 8bit (rilievi e fondali veri, metodo di Columbus/Made in Italy). Generatore per qualsiasi zona | `tools/mappa_nasa.py`, `assets/geo/nasa/` | APPROVATO | 14/12/2026 |
| The history of pizza: inquadrature del plastico (camera bassa sulla mappa, orizzonte e cielo sopra) | `tools/prove_luoghi/plastico.json`, `output/storia_pizza/mondo/08_plastico.png` | APPROVATO | 14/12/2026 |
| pizza30 "How to make real Italian pizza" (video ufficiale n.1) | `archive/pizza30/` | APPROVATO E CONSEGNATO | 09/12/2026 |

## Documenti
| Cosa | File | Stato | Data |
|---|---|---|---|
| Bibbia v1.4 (eccezioni del video "Who is Alex Donghi?", approvate da Giulio) | `docs/BIBBIA.md` | APPROVATO | 12/12/2026 |
| Regola audio: voce > musica > effetti | `docs/BIBBIA.md` 5.5, `CLAUDE.md` | APPROVATO | 11/12/2026 |
| Bibbia v1.3 (eccezione loghi "Made in Italy") | `docs/BIBBIA.md` | APPROVATO | 11/12/2026 |
| Bibbia v1.2 (chiusa) | `docs/BIBBIA.md` | APPROVATO | 10/12/2026 |
