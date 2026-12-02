# Bibbia delle texture 8BIT ITALY

Regola fissa per tutti i video: ogni superficie ha la stessa grana a pixel dello sfondo blueprint.
La grana non è un colore nuovo: è il **gradino più scuro dello stesso colore** (stessa rampa di `world/ramps.json`,
riportato alla tavolozza fissa `world/palette.json` o ai colori del lupo). Così la tinta non cambia mai.

## I motivi (dal blueprint)
1. **Stelline**: croci di 5 pixel su una griglia larga 50x50, sfalsata. Compaiono per prime.
2. **Puntini a griglia**: un pixel ogni 10x10.
3. **Grana**: blocchi 2x2 sparsi, mescolati all'ordine Bayer 4x4 (il dithering del progetto).

I motivi sono fissi sullo schermo (come il dithering: regola "pixel stabili") e **annidati**: i pixel del 10% sono
anche nel 50%, quelli del 50% anche nel 70%. Passando da luce a ombra la grana si infittisce senza saltare.

## Le tre dosi
| Zona | Dose | Dove |
|---|---|---|
| Luce | **10%** dei pixel | tutte le texture, sempre |
| Ombra | **50%** | zone ombreggiate |
| Ombra fonda | **70%** | zone ancora più in ombra |

## Chi decide la dose (automatico, nel codice)
Il colore stesso: si trova la rampa del progetto più vicina e la posizione del colore nella rampa
(0 = più scuro, 1 = più chiaro). Posizione >= 0,50 luce (10%), da 0,25 a 0,50 ombra (50%), sotto 0,25 ombra fonda (70%).
La luce toon a 4 gradini del 3D produce già questi gradini, quindi le ombre vere ricevono più grana da sole.

## Eccezioni
- Testi, HUD, sottotitoli, firma, titoli: mai (la bibbia si applica prima della grafica).
- Contorno scuro (#120a0e, #271d19): non ha un gradino sotto, resta pulito.
- Uno sfondo che ha già la sua grana (blueprint) non la riceve due volte.
- In casi speciali il codice può passare una maschera `protect` o dosi diverse.

## Come si usa
- Video 3D: nel JSON `"texture_bible": true` (o `{"levels": [0.1, 0.5, 0.7]}`).
- Qualunque fotogramma: `engine.gfx.texture_bible.apply(frame)`.
- Prova visiva: `python3 -m engine.gfx.texture_bible output/<nome>_frame0.png` -> prima / mappa dosi / dopo.
