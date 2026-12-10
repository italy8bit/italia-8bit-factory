# ALEX DONGHI 2.5D: cosa vuol dire (APPROVATA)

Versione 1.0, approvata da Giulio il 10/12/2026. Le regole sono nella Bibbia, sezione 2.12; qui i dettagli.

**Da guardare:** `output/alex/10_bozza_2_5d.png` (porto: mondo 3D, Alex nel mondo, prospettiva e viste, luce di
tramonto e sera). Si rifà con `python3 -m tools.alex25d_bozza`.

## In una frase
Alex è un **disegno 2D fatto in codice** (non un modello 3D) che **vive dentro il mondo 3D**: sta in un punto preciso
della scena in metri, diventa più grande o più piccolo con la prospettiva, prende la luce dell'orario e fa ombra a
terra. "2" perché è disegnato piatto, "0,5" perché sa dove si trova nello spazio.

## Come funziona, passo per passo
1. **Il mondo 3D** (three.js) disegna l'ambiente: porto, vicolo, cucina... (`world/places/*.js`).
2. **Il punto di Alex**: il video dice dove stanno i piedi di Alex nel mondo, in metri (es. `[0, 0, 6.6]`), e la
   direzione in cui guarda.
3. **La proiezione**: dalla stessa camera del mondo 3D si calcola dove cadono sullo schermo i piedi e la testa.
   Da qui escono la posizione e l'**altezza in pixel** (k = 1,45 m di corpo, circa 2 m con le orecchie).
4. **La vista giusta**: in base all'angolo tra lo sguardo di Alex e la camera si sceglie uno degli
   **8 disegni** (davanti, 3/4, profilo, 3/4 da dietro, dietro e le loro copie speculari). Non si ruota un'immagine:
   quando Alex si gira, cambia disegno.
5. **Il disegno**: Alex viene **ridisegnato a ogni fotogramma** alla risoluzione finale (360x640), con le pose del rig
   (`characters/alex.py`, `characters/alex_anim.py`): niente immagini ingrandite, quindi i pixel restano netti.
6. **La luce**: i colori di Alex restano i suoi (blu, crema, foulard rosso), ma si scalda all'alba e al tramonto e
   diventa più fredda e scura di notte (`characters/lupo_luce.py`). La luce arriva sempre dall'alto a sinistra.
7. **L'ombra**: un'ombra morbida a pixel sotto i piedi, del colore delle ombre della scena.
8. **Profondità** (decisa il 10/12/2026): Alex usa la profondità del mondo 3D. Gli oggetti più vicini alla camera di
   Alex passano davanti a lui, quelli più lontani restano dietro. Il muso non viene mai coperto: se succederebbe, si
   sposta la camera, Alex o l'oggetto. Gli NPC stanno sempre dietro Alex, davanti alle case.
9. **La finitura**: lo sfondo passa per la finitura V3 (grade, glow, palette); **Alex no** (escluso dal grade),
   così i suoi colori non cambiano da una scena all'altra.
10. **La grafica** (sottotitoli, firma, titoli) va sopra a tutto, come sempre.

## Perché così e non un modello 3D
- Il disegno approvato (v4) resta identico al pixel: niente rischio di "lupo diverso" da un video all'altro.
- Le espressioni (capisci, ma che fai, odio amo, sorriso vero) e i denti smussati restano disegnati a mano in codice.
- Si può cambiare in futuro il rig o le animazioni senza toccare gli ambienti, e viceversa.
- L'esperimento del lupo 3D è chiuso (10/12/2026): i file sono stati tolti, restano solo nella storia di git.

## Cosa esiste già (verificato il 10/12)
| Pezzo | Dove | Stato |
|---|---|---|
| Disegno, 8 viste, rig a strati, espressioni | `characters/alex.py` | fatto, test `python3 -m tests.test_alex` OK |
| Fermo ma vivo, camminata di profilo, gesti, occhiolino | `characters/alex_anim.py` | fatto, test OK |
| Proiezione dalla camera 3D, Alex nel mondo in metri | `tools/npc_prova_vicolo.py` | prova (vicolo con i 6 NPC) |
| Luce per orario sul 2D | `characters/lupo_luce.py`, `tools/lupo_blu_scenari.py` | prova (10 scenari) |
| Ombra sotto i piedi | `tools/npc_prova_vicolo.py`, `tools/lupo_blu_scenari.py` | prova |
| Bocca a tempo con la voce | `tools/alex_prova_porto.py` | prova (porto di giorno) |

## Cosa manca (lavoro da fare)
1. Un modulo unico `engine/alex25d.py` che faccia i passi 2-9 per qualsiasi video (oggi sono sparsi in 3 prove).
2. Nel JSON del video un blocco `"alex"` con posizione, direzione, pose e battute; scelta automatica della vista.
3. Un test che verifichi altezza in pixel, piedi a terra (niente "scivolate") e colori di Alex invariati.
4. **Profondità** (scelta la strada 2): leggere la profondità del mondo 3D per ogni pixel e far passare davanti ad
   Alex ciò che è più vicino alla camera (nella bozza il vaso in primo piano finisce dietro Alex: va corretto nel
   modulo, non nella singola scena).
5. Le cose già in "Da fare" della Bibbia: camminata di 3/4 e frontale, giro fluido, tic del foulard, luce di notte
   e di tramonto (oggi al tramonto in controluce Alex diventa quasi nero).
