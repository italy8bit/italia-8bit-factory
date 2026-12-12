# ITALIA 8-BIT VIDEO FACTORY

Motore che crea video verticali (9:16) in pixel art sull'Italia, per TikTok, Reels e Shorts.
Tutto è disegnato in codice: niente intelligenza artificiale per le immagini, niente costi.

## Come si usa
Un video è descritto da un file di testo in `videos/` (formato JSON). Per crearlo:

```bash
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
- Fase 4 (grafica: HUD, banner, badge, etichette, effetti, sottotitoli, firma): fatta.
  Prova di tutti gli elementi: `python3 render.py videos/test_gfx.json`
- Fase 5 (audio: musica chiptune originale ed effetti sonori generati in codice): fatta.
  La musica e gli effetti si creano da soli a ogni render, agganciati agli eventi grafici.
- Fase 6 (scene 2-7: ingredienti, impasto e frigo, salsa e mozzarella, forno a raggi X, finale, loop): fatta.
- Fase 7 (video completo e controllo qualità): fatta.

## Archivio
Il primo video (Pizza Margherita 2D, 40 s) è stato rimosso. Il video ufficiale è `videos/pizza30.json` (archiviato, tag `pizza30-final`).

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

## Personaggi speciali (chibi 8-bit)
- `python3 -m characters.chibi` -> `output/personaggi/santa_lucia_foglio.png` (manichino + pose di Santa Lucia)
- Santa Lucia 60 s: sceneggiatura `docs/santa_lucia/sceneggiatura_60.md`, prova voce `python3 -m tools.santa_lucia_voce_prova`
- Pezzo 1 borgo del Nord: `python3 -m tools.santa_lucia_borgo` -> `output/santa_lucia/pezzo1_borgo.mp4`
- Prova animata Venezia 2D->3D: `python3 -m tools.santa_lucia_venezia_anim` -> `output/santa_lucia/prova_venezia.mp4`
- Testo v5 letto con la voce chiara: `python3 -m tools.santa_lucia_testo_prova` -> `output/santa_lucia/testo_v5_chiara.m4a`
- Pezzo 2 Siracusa (13,3 s): `python3 -m tools.santa_lucia_siracusa` -> `output/santa_lucia/pezzo2_siracusa.mp4`
- Pezzo 3 leggenda e occhi (11 s): `python3 -m tools.santa_lucia_leggende` -> `output/santa_lucia/pezzo3_leggende.mp4`
- Pezzo 4 il giorno piu' corto (5,5 s): `python3 -m tools.santa_lucia_sole` -> `output/santa_lucia/pezzo4_sole.mp4`
- Pezzo 5 Palermo (8 s): `python3 -m tools.santa_lucia_palermo` -> `output/santa_lucia/pezzo5_palermo.mp4`
- Pezzo 1 mappa del Nord + borgo (8 s): `python3 -m tools.santa_lucia_borgo` -> `output/santa_lucia/pezzo1_borgo.mp4`
- Pezzo 6 il viaggio sulla mappa (5 s): `python3 -m tools.santa_lucia_mappa` -> `output/santa_lucia/pezzo6_viaggio.mp4`
- Pezzo 7 Venezia (4,5 s): `python3 -m tools.santa_lucia_venezia` -> `output/santa_lucia/pezzo7_venezia.mp4`
- Pezzo 8 finale (5 s): `python3 -m tools.santa_lucia_finale` -> `output/santa_lucia/pezzo8_finale.mp4`
- VIDEO COMPLETO (60 s, musica + voce): `python3 -m tools.santa_lucia_video` -> `output/santa_lucia/santa_lucia_60.mp4`
- Voce esterna (Gemini/ChatGPT): copione e tempi in `docs/santa_lucia/voce_esterna.md`; i file vanno in `audio/voce_esterna/santa_lucia/` (`01_borgo.wav` ... `10_finale.wav`), il montaggio li usa da solo.
- Mappe dal satellite (rilievo SRTM/NASA, regioni ISTAT): `tools/santa_lucia_sat.py`.
- ✅ COMPLETATO E PUBBLICATO (12/12). Copertine: `python3 -m tools.santa_lucia_thumb` -> `THUMB_9x16.png`, `THUMB_4x5.png`, `THUMB_3x4.png`; testi in `CAPTION_SOCIAL.md`.
- Video da caricare (Instagram, Shorts, TikTok): `python3 -m tools.santa_lucia_video` -> `output/santa_lucia/SANTA_LUCIA_SOCIAL.mp4` + `SANTA_LUCIA_COPERTINA.png`.
- Anteprima di un pezzo con voce e musica vere: `python3 -m tools.santa_lucia_video anteprima finale`. Video completo circa 69 s (finale con CTA).
- Comparse (asinello, bue, poveri, fidanzato, soldato, Dante, ragazza svedese, Lucia seduta): `output/personaggi/comparse_foglio.png`
- Video Santa Lucia: `docs/santa_lucia/info.md` (info verificate), `docs/santa_lucia/sceneggiatura.md`
## Video ufficiale: How to make real Italian pizza (30 s, 3D + switch 2D/3D)
- Storyboard completo: `videos/pizza30_storyboard.md`; montaggio come dati: `videos/pizza30.json`.
- Tecnica: `reference/switch_2d_3d.md` (un solo mondo 3D; il "2D" è la camera dall'alto a focale lunga).
- Prova (15 fps, circa 1 minuto): `python3 render.py videos/pizza30.json --proof`
  -> `output/pizza30_proof.mp4`, `output/pizza30_proof_contact.png` (un fotogramma ogni 0,5 s),
  `output/pizza30_storyboard.png`.
- Completo (30 fps, circa 2 minuti), solo dopo l'approvazione: `python3 render.py videos/pizza30.json`
  -> `output/pizza30.mp4`. Controllo qualità: `python3 -m engine.qa videos/pizza30.json` -> `output/pizza30_qa.txt`.
