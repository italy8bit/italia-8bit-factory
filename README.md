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

## Nuovo: la mascotte lupo (scheda modulare per il 3D)
Il lupo di 8BIT ITALY scomposto in parti (testa, occhi, sopracciglia, bocche, orecchie, bandana, torace,
braccia, mani, gambe, piedi, coda), tutto disegnato in codice in pixel art 16-bit.
```bash
python3 -m characters.lupo_sheets   # crea i fogli in output/lupo/ (1 secondo)
python3 -m tests.test_lupo          # palette chiusa, 3 viste allineate, altezza 3,5 teste
```
Fogli: `output/lupo/00_indice.png` (tutti insieme), `01_model_sheet_tpose.png` (fronte, profilo, retro),
`02` proporzioni e articolazioni, `03` corpo e coda, `04` mani e piedi, `05` testa, `06` espressioni,
`07` pose e camminata, `08` palette. Spiegazione completa e prompt pronti: `characters/LUPO_SCHEDA.md`.

### Lupo v2 (più tondo, più espressivo, corpo unico)
```bash
python3 -m characters.lupo2_sheets   # crea output/lupo_v2/ (3 secondi)
```
`00_confronto_v1_v2.png`, `01_model_sheet_v2.png` (fronte, profilo, retro), `02_posa_eroe_v2.png` (9:16),
`03_espressioni_v2.png` (9 espressioni con gesti), `04_palette_v2.png` (6 prove di colore).

## Lupo base v2 e scheletro 2D
- Base approvata: `characters/base/lupo_base_v2.py` (riferimento `reference/lupo_base/lupo_base_v2_riferimento.jpg`),
  immagine `reference/lupo_base/lupo_base_v2_3viste.png`; confronto `output/lupo_base/00_riferimento_vs_codice.png`.
- Scheletro 2D: `characters/rig.py`; foglio `python3 -m characters.rig_sheet` -> `output/lupo_base/01_scheletro.png`;
  test `python3 -m tests.test_rig`.

- Lupo: kit di montaggio `python3 -m characters.lupo_kit`, loop fermo ma vivo `python3 -m characters.lupo_idle`, camminata `python3 -m characters.lupo_walk`, giro `python3 -m characters.lupo_turn`, scena completa `python3 -m characters.lupo_scena_saluto`.

- **LUPO V2** (mascotte ufficiale): scheda e istruzioni in `characters/LUPO_V2.md`.
