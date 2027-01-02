# MAPPA DEL REPOSITORY (dove sta ogni cosa)

Aggiornata il 10/12/2026. La tiene aggiornata Claude Code: Giulio non deve consegnare niente. Basta chiedere
"dov'è il porto?" o "fammi rivedere i fogli orari" e la risposta si trova qui.

## Cartelle
| Cartella | Cosa contiene |
|---|---|
| `docs/` | Bibbia (`BIBBIA.md`), schede di Alex e NPC, bozza 2.5D, questa mappa, registro degli approvati, note tecniche, fonti dei fatti (`fonti/`), script dei video (`scripts/`), vecchi prompt master (`master/`, solo archivio) |
| `characters/` | Alex Donghi (`alex.py`, `alex_anim.py`), NPC (`npc.py`, `npc_base.py`), luce sul 2D (`lupo_luce.py`), pezzi del lupo 2D da cui nasce Alex (`lupo_*.py`, `base/`) |
| `world/` | Mondo 3D three.js: `places/` (un file per ambiente), `lib/` (pixel, luci, libreria materiali, persone, particelle), `vendor/` (three.js, three.quarks) |
| `engine/` | Motore Python: video, camera, grafica (`gfx/`, cerchio parlante `gfx/cerchio_parlante.py`), audio (`audio/`), movimento a tempo (`motion/`), mondo 3D (`web3d.py`, `world_video.py`), QA (`qa.py`) |
| `engine3d/` | Ponte tra Python e il browser senza schermo (`runner.cjs`) |
| `assets/` | Libreria: cieli, materiali, finestre, acqua, oggetti, effetti (`catalog.json`) |
| `styles/` | Stili `v1`, `v2`, `v3` e schede luce per orario (`lights.json`) |
| `videos/` | Un video = un file JSON (scene, durata, camera, sottotitoli) |
| `shots/` | Inquadrature 3D come dati |
| `scenes/` | Scene 2D del primo motore (video pizza 2D, Italia 2D) |
| `tools/` | Script di prova e di produzione (storyboard, fogli orari, prove di Alex e NPC, IMPACT) |
| `serie/artisti/` | Serie "Italian Artists Explained": dati degli artisti, opere in pixel, intro con la ruota, voce, schede degli episodi (`episodi/`) |
| `manifesto/` | **Manifesto**, secondo motore grafico in lavorazione (versione 0.4), separato dalla V3 che resta ufficiale: scheda, fogli e codice |
| `tests/` | Test (Alex, NPC, rig, jitter, movimento) |
| `reference/` | Foto e immagini di riferimento di Giulio: solo ispirazione, mai copiate |
| `audio/` | Voce (campione di Alex in `voice/alex/`) |
| `archive/` | Video finiti e consegnati, **divisi per motore**: in `archive/` quelli del motore ufficiale (V3), in `archive/manifesto/` quelli di Manifesto. Elenco: `archive/REGISTRO.md` |
| `brand/` | **Logo ufficiale** di 8BIT ITALY (colori, fondi chiari, un colore, SVG) e foto profilo; si rifa' con `python3 -m manifesto.logo` |
| `output/` | Tutto ciò che si guarda: PNG, fogli di contatto, MP4 di prova (gli MP4 non vanno nei commit, salvo dove indicato) |

## Dove guardare per...
| Voglio vedere... | File |
|---|---|
| Alex: fogli e prove | `output/alex/` (01-09), video `output/alex/07_fermo_vivo.mp4`, `08_prova_porto.mp4` |
| NPC | `output/npc/01_npc_sheet.png`, `03_prova_vicolo.mp4`, `04_scala_alex.png` |
| Ambienti per orario | `output/fogli_orari/foglio_1_alba.png` ... `foglio_4_sera.png`, `panoramica_16.png` |
| IMPACT MODE | `output/impact_mode_frame.png` |
| Columbus v2 (ARCHIVIATO) | video, thumbnail, caption: `archive/columbus_v2/`; prove e proof `output/columbus/`; codice `tools/proof_columbus_v2.py` |
| Who is Alex Donghi? (ARCHIVIATO) | video, thumbnail, caption: `archive/who_is_alex/`; storyboard e accessori `output/who_is_alex/`; testo `videos/who_is_alex_storyboard.md` |
| Italian Artists 01: Leonardo (ARCHIVIATO) | video, thumbnail, caption: `archive/italian_artists_01_leonardo/`; prove `output/artisti/`; codice e guida `serie/artisti/` |
| Italian Artists 02: Caravaggio (ARCHIVIATO) | video, thumbnail, caption: `archive/italian_artists_02_caravaggio/`; prove `output/artisti/`; codice `serie/artisti/scene_caravaggio_*.py`, `luce.py` |
| Italian Artists 03: Michelangelo (ARCHIVIATO) | video, thumbnail, caption: `archive/italian_artists_03_michelangelo/`; prove `output/artisti/`; codice `serie/artisti/scene_michelangelo_*.py`, `marmo.py` |
| Italian Artists 04: Bernini (ARCHIVIATO) | video, thumbnail, caption: `archive/italian_artists_04_bernini/`; prove `output/artisti/`; codice `serie/artisti/scene_bernini_*.py` |
| Motore "Manifesto" (in lavorazione, a parte dalla V3; ex "Neon Tricolore") | **da dove si riparte `manifesto/RIPARTI.md`**; scheda e comandi `manifesto/SCHEDA.md`; **per fare un video `manifesto/GUIDA.md`**, nomi usabili `manifesto/NOMI.md`, copertine `python3 -m manifesto.copertina`, personaggi `manifesto/CAST.md`; **[PROPOSTA] del 30/12:** rubriche fisse `manifesto/RUBRICHE.md`, analisi `manifesto/ANALISI.md`, i 72 abitanti `manifesto/COMPAGNIA.pdf`, i luoghi `manifesto/LUOGHI.md`; Alex in 3D [PROPOSTA] `manifesto/ALEX.md`; foglio riassuntivo `manifesto/png/00_manifesto.png`; altri fogli `manifesto/png/` (06-14, più `regia_*` = schede di regia); colori in `manifesto/colori.py`; regie `manifesto/regie/`; controllo delle modifiche `python3 -m manifesto.controllo`; voci recitate `manifesto/voci/` e studio di registrazione `manifesto/voce_studio.py`; filmati di prova in `manifesto/clip/` (MP4 non nei commit) |
| Nobody's Home (**motore MANIFESTO**, PUBBLICATO il 2/1/2027) | video, copertina, caption: `archive/manifesto/nobodys_home/`; codice `manifesto/regie/nobodys_home_regia.py`, voci `manifesto/voci/nobodys_home/` |
| Come funziona un'azienda italiana (**motore MANIFESTO**, PUBBLICATO l'1/1/2027) | video, copertina, caption: `archive/manifesto/azienda/`; codice `manifesto/regie/azienda_regia.py`, voci `manifesto/voci/azienda/`; prove `output/azienda_manifesto/` |
| The Bill of Rome 2 (**motore MANIFESTO**, PUBBLICATO il 28/12/2026) | video, thumbnail, caption: `archive/manifesto/bill_of_rome_2/`; codice `manifesto/regie/bill_of_rome_2_regia.py`, voci `manifesto/voci/bill_of_rome_2/` |
| Video ufficiale pizza30 | `archive/pizza30/pizza30_final.mp4` |

## I vecchi rami (riuniti il 10/12/2026)
Prima il lavoro era sparso in 18 rami. Ora è tutto nel ramo unico (poi `main`). I rami vecchi possono restare su
GitHub ma **non servono più**: la loro storia è dentro il ramo unico.

| Ramo vecchio | Cosa conteneva | Che fine ha fatto |
|---|---|---|
| `italian-coffee-project`, `affectionate-hamilton`, `intelligent-hopper`, `nifty-keller`, `4-sheets-lighting-scenarios`, `dazzling-ptolemy` | Una sola linea di lavoro: stili v2/v3, luci, cieli, libreria, ambienti, interni, reference, fogli orari, Santa Lucia | Unita (base del ramo unico) |
| `epic-brahmagupta`, `cool-brahmagupta` | Alex Donghi v1 -> v4 e la sua scheda | Unita |
| `6-npc-character-sheet` | I 6 NPC, `npc_base`, prova nel vicolo | Unita |
| `busy-thompson` | IMPACT MODE, fotogramma di prova | Unita |
| `dreamy-mendel` | Prova palette n.2 (azzurro), solo fotogramma | Unita |
| `feat/master-v4` | Master v4, libreria del movimento (`engine/motion`), QA v4 (`tools/qa_report.py`) | Unita |
| `youthful-johnson` | Video pizza30 (ufficiale n.1) | Archivio in `archive/pizza30/`; il suo codice resta nella storia (commit `cb07db1`) |
| `magical-heisenberg`, `affectionate-volta` | Vecchie versioni del lupo (V1/V2 3D, sprite nel Colosseo) | Superate da Alex: solo nella storia |
| `festive-bell` | Mappa automatica del progetto (graphify) | Superata da questa mappa: solo nella storia |
| `kind-gauss` | Ramo di lavoro di questa sessione | È il ramo unico |

Tolto il 10/12/2026: l'esperimento del lupo 3D (modello, luoghi e video costruiti attorno a lui: caffè, Napoli
gangster, bar in montagna). Si può recuperare dalla storia di git se mai servisse.
