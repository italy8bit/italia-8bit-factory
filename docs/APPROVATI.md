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
| Modulo How It Works della pasta (stesso mondo blu dei dolci: fondale, piedistallo, luci) | `world/places/howitworks_pasta.js` | IN REVISIONE | 11/12/2026 |
| 5 paste, 5 piatti e oggetti di scena in codice (bottiglia e brocca generiche, senza marchi) | `world/lib/pasta.js`, reference `reference/pasta/` | IN REVISIONE | 11/12/2026 |
| Mappa Italia "dal satellite" in codice (rilievo SRTM/ETOPO, terra che segue i confini ISTAT, paesi vicini scuriti) + 20 regioni con confini crema | `tools/italia_mappa_sheet.py`, `assets/geo/italia/`, `output/made_in_italy/mappa_sheet.png` | APPROVATO (look e versione 3D `world/places/italia_mappa.js`) | 11/12/2026 |

Nota: gli ambienti sono APPROVATI perché la tua bozza della Bibbia li elenca come "approvati esistenti" (sezione 4).
La data è quella dei fogli orari.

## Video
| Cosa | File | Stato | Data |
|---|---|---|---|
| Made in Italy: storyboard v2 (25 scene, 30 s; loghi ancorati al 48% della regione, pop grande che si ancora, zoom per regione 2,2-4,5x) | `videos/made_in_italy_storyboard.md`, `tools/storyboard_made_in_italy.py`, `output/made_in_italy/storyboard.png` | APPROVATO | 11/12/2026 |
| Made in Italy: i 20 loghi (15 di Giulio + 5 da Commons, Armani con aquila), max 100x44 px nativi, contorno scuro se il contrasto è basso | `assets/loghi/made_in_italy/`, `tools/loghi_sheet.py`, `output/made_in_italy/loghi_sheet.png` | APPROVATO | 11/12/2026 |
| Made in Italy "one brand per region" (video n.2, 30 s, mappa 3D, voce af_heart, voce > musica > effetti) | `archive/made_in_italy/`, `tools/video_made_in_italy.py` | APPROVATO E ARCHIVIATO | 11/12/2026 |
| "5 pastas, 5 pairings": storyboard v2 (27 momenti, 60 s, piatti pieni) | `tools/storyboard_pasta.py`, `archive/5_pastas/5_pastas_storyboard.png`, `videos/5_pastas_storyboard.md`, fonti `docs/fonti/pasta.md` | APPROVATO (Giulio: "ok approvato, vai col proof") | 11/12/2026 |
| "5 pastas, 5 pairings": proof (0-15 s + 45-60 s) | `tools/video_pasta.py`, voce `tools/voce_pasta.py`, musica `engine/audio/song_pasta.py`, `output/pasta/proof_ipad.mp4` | PROVA (rifatto il 12/12 col look griglia scelto da Giulio) | 12/12/2026 |
| "5 pastas, 5 pairings" (video n.3, 60 s, cielo notturno, griglia 3D, voce af_heart senza bip, sottotitolo "f***ing") + thumbnail e caption | `archive/5_pastas/`, `tools/video_pasta.py`, `tools/thumbnail_pasta.py` | ARCHIVIATO (Giulio: "Archivia il progetto") | 12/12/2026 |
| pizza30 "How to make real Italian pizza" (video ufficiale n.1) | `archive/pizza30/` | APPROVATO E CONSEGNATO | 09/12/2026 |

## Documenti
| Cosa | File | Stato | Data |
|---|---|---|---|
| Regola audio: voce > musica > effetti | `docs/BIBBIA.md` 5.5, `CLAUDE.md` | APPROVATO | 11/12/2026 |
| Bibbia v1.3 (eccezione loghi "Made in Italy") | `docs/BIBBIA.md` | APPROVATO | 11/12/2026 |
| Bibbia v1.2 (chiusa) | `docs/BIBBIA.md` | APPROVATO | 10/12/2026 |
