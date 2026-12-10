# 8BIT ITALY: fabbrica dei video

Video in pixel art 16-bit sull'Italia, tutti disegnati e animati in codice. Firma `@8bititaly`.
Protagonista: **Alex Donghi**, il lupo blu "boss buono" del quartiere.

## Da dove partire
| Documento | A cosa serve |
|---|---|
| `docs/BIBBIA.md` | **Le regole del progetto** (fonte di verità, v1.1 del 10/12/2026) |
| `docs/MAPPA.md` | Dove sta ogni cosa, e che fine hanno fatto i vecchi rami |
| `docs/APPROVATI.md` | Cosa è approvato e non si tocca senza permesso |
| `docs/ALEX_BIBBIA.md`, `docs/NPC_BIBBIA.md` | Schede del personaggio e degli abitanti |
| `docs/ALEX_2_5D.md` | Bozza: come Alex vive dentro il mondo 3D |
| `CLAUDE.md` | Istruzioni operative per Claude Code |

## Come si fa un video
```bash
python3 -m engine.envcheck                 # controlla che ci sia tutto
python3 -m tools.storyboard videos/<nome>.json v3   # storyboard (immagine)
python3 render.py videos/<nome>.json       # video + foglio di contatto + controllo qualità
```
Risultati in `output/`: `<nome>.mp4`, `_contact.png`, `_frame0.png`, `_qa.txt` (CONSEGNABILE / NON CONSEGNABILE).

## Formati
- Verticale 9:16, 1080x1920 (pixel art a 360x640 ingrandita 3x), 30 fps: Reels, TikTok, Shorts (30, 60 o 90 s).
- Orizzontale 16:9, 1920x1080 (640x360 x3): YouTube (5, 10 o 15 min). Deciso, ancora da costruire.

## Video consegnati
- `archive/pizza30/`: "How to make real Italian pizza" (video ufficiale n.1, 30 s).

Il README precedente, con i dettagli delle prove fino al 10/12/2026: `docs/archivio/README_fino_al_2026-12-10.md`.
