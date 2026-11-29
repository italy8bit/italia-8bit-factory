# CLAUDE.md: regole del progetto ITALIA 8-BIT VIDEO FACTORY

Brand 8BIT ITALY, firma @8bititaly. Video verticali 9:16 in pixel art 16-bit sull'Italia.
L'utente lavora da iPad e non è uno sviluppatore: risposte in italiano semplice, brevi,
e ogni fase deve consegnare un file da guardare (MP4/PNG) in `output/`.

## Regole
- Tutto disegnato e animato **in codice**: niente AI per immagini o video, niente API a pagamento.
- Prima di ogni fase: piano in 3-5 righe. Dopo: test reali (`ffprobe`, foglio di contatto, test dei pixel).
- Un commit per fase. Tenere aggiornati `README.md` e questo file.
- Lo stile segue la "Code Render Spec" (sezione 3 del prompt master). Il MASTER VISUAL PROMPT non si modifica.
- Niente testo dentro le scene: HUD, banner, firma e sottotitoli sono un livello grafico separato.
- Zone sicure: 15% in alto (y < 72 nativi) e 20% in basso (y > 384 nativi) libere da cose importanti.
- Niente mascotte lupo, salvo richiesta esplicita.

## Stack
- Python 3 + numpy + Pillow + ffmpeg. Nessun'altra dipendenza.
- Risoluzione nativa 270x480, ingrandita 4x nearest neighbor a 1080x1920, 30 fps.
- Export: H.264 `yuv420p`, AAC, `+faststart`.

## Struttura
- `render.py`: comando unico, legge `videos/<nome>.json` e scrive `output/<nome>.mp4` + `_contact.png`.
- `engine/`: motore generico (niente di specifico di un video).
  - `video.py`: scrittura MP4 via ffmpeg, `probe()`.
  - `contact.py`: foglio di contatto.
  - `envcheck.py`: controllo ambiente.
- `scenes/`: un modulo per builder di scena; espone `build(params, camera)` che restituisce
  un oggetto con `frame(t) -> ndarray (480, 270, 3) uint8`.
- `videos/`: video come dati (JSON).
- `audio/`, `reference/`, `tests/`, `output/`.

## Comandi
```bash
python3 -m engine.envcheck            # controllo ambiente
python3 render.py videos/test_card.json
```
