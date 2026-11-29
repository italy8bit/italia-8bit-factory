# ITALIA 8-BIT VIDEO FACTORY

Motore che crea video verticali (9:16) in pixel art sull'Italia, per TikTok, Reels e Shorts.
Tutto è disegnato in codice: niente intelligenza artificiale per le immagini, niente costi.

## Come si usa
Un video è descritto da un file di testo in `videos/` (formato JSON). Per crearlo:

```bash
python3 render.py videos/test_card.json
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
- Prossime: Fase 4 (grafica: HUD, banner, sottotitoli, firma), Fase 5 (audio), Fasi 6-7 (altre scene e video completo)
