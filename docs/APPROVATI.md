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
| Santa Lucia (Italia in miniatura) | `world/places/santa_lucia.js` | PROVA | 06/12/2026 |
| Pandoro e panettone 3D (solidi, trasparenti, fetta, spicchio, zucchero, piatto) | `world/lib/dolci.js`, foglio `output/dolci/01_studio_pandoro_panettone.png` | IN REVISIONE | 10/12/2026 |
| Modulo How It Works dei dolci (fondale blu notte, piedistallo) | `world/places/howitworks_dolci.js` | IN REVISIONE | 10/12/2026 |
| Cucina di Natale (cucina approvata + tovaglia nuova fino a 1/3 delle gambe + dolci 20x20 cm + piatto 3D; la cucina non cambia) | `world/places/cucina_natale.js` | IN REVISIONE | 10/12/2026 |
| Addobbi di Natale (albero con lucine gialle che fanno luce vera, pacchi, ghirlanda, stella di carta, corona, candele) | `world/lib/natale.js`, reference `reference/natale/` | IN REVISIONE | 10/12/2026 |

Nota: gli ambienti sono APPROVATI perché la tua bozza della Bibbia li elenca come "approvati esistenti" (sezione 4).
La data è quella dei fogli orari.

## Video
| Cosa | File | Stato | Data |
|---|---|---|---|
| pizza30 "How to make real Italian pizza" (video ufficiale n.1) | `archive/pizza30/` | APPROVATO E CONSEGNATO | 09/12/2026 |
| "La guerra di Natale: pandoro vs panettone": storyboard | `tools/storyboard_dolci.py`, `output/pandoro_panettone_storyboard_v3.png`, fonti `docs/fonti/pandoro_panettone.md` | APPROVATO (v2 + pandoro 20 cm, luci dell'albero pulsanti) | 10/12/2026 |
| "La guerra di Natale": proof render (voce clonata dal campione, musica chiptune di Natale) | `tools/video_dolci.py`, `tools/musica_natale.py`, `tools/voce_dolci.py`, `audio/voice/pandoro_panettone/`, `output/pandoro_panettone_proof_contact.png` | PROVA (aspetta l'ok di Giulio) | 10/12/2026 |

## Documenti
| Cosa | File | Stato | Data |
|---|---|---|---|
| Bibbia v1.2 (chiusa) | `docs/BIBBIA.md` | APPROVATO | 10/12/2026 |
