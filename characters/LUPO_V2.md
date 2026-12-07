> Mascotte: **Alex Donghi**. Versioni salvate: "Alex Donghi v1" (ramo `claude/epic-brahmagupta-7ho04f`: davanti, 3/4, profilo);
> "Alex Donghi v2" (ramo `claude/cool-brahmagupta-bnzylj`: gerarchia a strati `characters/alex.py` + viste da dietro:
> dietro 180, 3/4 da dietro 225, profilo dall'altro lato 270, foglio `output/alex/03_viste_dietro.png`).

# LUPO V2 (versione ufficiale della mascotte, da usare in tutte le pagine)

"Lupo V2" = il **Lupo base v2** approvato dal titolare, con tutto quello che sa fare.
(Da non confondere col vecchio `characters/lupo2.py`, "Lupo v2 rev. 6": è solo storico.)

## Dove sta
Nato nel branch `claude/magical-heisenberg-tsoctj`. Portato (solo il lupo, senza scenari) anche nel branch
`claude/epic-brahmagupta-7ho04f`, dove si lavora parte per parte (prima le mani: `characters/lupo_mani.py`).
Le scene al porto (righe 10-12 della tabella) sono rimaste nel branch d'origine. Per portarlo in un altro branch:
```bash
git fetch origin claude/magical-heisenberg-tsoctj
git checkout FETCH_HEAD -- characters/LUPO_V2.md characters/base characters/rig.py characters/rig_sheet.py \
  characters/lupo3.py characters/lupo_pose.py characters/lupo_kit.py characters/lupo_idle.py characters/lupo_walk.py \
  characters/lupo_luce.py characters/lupo_34.py characters/lupo_turn.py characters/lupo_scena_porto.py \
  characters/lupo_scena_saluto.py characters/lupo_saluto_5s.py tests/test_rig.py reference/lupo_base reference/sfondi/porto_v3_estate_giorno.png \
  reference/sfondi/porto_v3_estate_tramonto.png
python3 -m tests.test_rig      # deve dire TUTTO OK
```
Serve anche `engine/` (px, gfx/draw, video), già presente in tutti i branch del progetto.

## Cosa contiene
| Cosa | File | Risultato |
|---|---|---|
| Disegno base (3 viste, palette `notte`, occhi `verde`) | `characters/base/lupo_base_v2.py` | `reference/lupo_base/lupo_base_v2_3viste.png` |
| Scheletro 2D | `characters/rig.py` | `output/lupo_base/01_scheletro.png` |
| Pose (davanti) | `characters/lupo_pose.py` | `02_pose.png` |
| Kit di montaggio (23 pezzi + perni) | `characters/lupo_kit.py` | `03_kit_montaggio.png`, `kit/` |
| Fermo ma vivo | `characters/lupo_idle.py` | `04_idle.mp4` |
| Camminata di profilo | `characters/lupo_walk.py` | `05_camminata.mp4` |
| Luce di scena (giorno, tramonto, notte) | `characters/lupo_luce.py` | `07_luce_scena.png` |
| Vista 3/4 e bocche | `characters/lupo_34.py` | `08_tre_quarti.png` |
| Giro continuo profilo -> davanti | `characters/lupo_turn.py` | `09_giro.png` |
| Scena completa al porto | `characters/lupo_scena_saluto.py` | `10_saluto_porto_giorno.mp4` |
| Saluto 5 s (stile v3) | `characters/lupo_saluto_5s.py` | `11_saluto_5s_giorno.mp4` |
| Dolly zoom 5 s sul porto 3D stile v3 | `characters/lupo_dolly_v3.py` | `12_dolly_v3.mp4` |

## Come si usa in un video
```python
from characters.base import lupo_base_v2 as B          # disegno e palette
from characters.lupo_pose import draw_front, POSES      # davanti con posa
from characters.lupo_walk import frame                  # profilo: camminata (amp=1) o fermo (amp=0)
from characters.lupo_turn import body_turn              # qualunque angolo 0 (davanti) .. 90 (profilo)
from characters.lupo_luce import grade, LUCI            # luce della scena sul lupo
```
Regole: si disegna sempre sulla griglia nativa (mai ingrandire bitmap), il lupo si incolla nella scena a pixel
interi, il file base non si modifica (luce e palette nuove si aggiungono da fuori).

## Zampe (mani) e braccia nuove, vista davanti e di 3/4: `characters/lupo_mani.py`
Il disegno base aveva una sola mano che veniva solo girata: con le braccia giù puntava in fuori, senza gomito.
Regola del titolare: è una ZAMPA, niente pollice. 8 zampe con il perno al polso: `riposo` (lungo il fianco),
`dorso`, `palmo`, `aperta` (ta-dà), `pugno`, `indica` (un dito teso), `presa` (tiene un oggetto: `prop`), `fianco`.
Ogni zampa gira su se stessa con un solo angolo (rollio): 0 = dorso, 90 = di lato, 180 = palmo (cuscinetti crema).
Braccio: `Arm(a1, a2, hand, wrist, roll, f1, f2, front, prop)`; a1 = braccio (0 in fuori, 90 giù), a2 = avambraccio,
wrist = piega del polso (+ verso il corpo), roll = rollio extra, f1/f2 = scorcio, front = sopra la testa.
Gomito con piega se a2 > 35°.
```python
from characters import lupo_mani as M
M.draw_front(F, x, g, k, M.POSES["mano sul fianco"])        # davanti: (sinistra schermo, destra schermo)
M.draw_34(F, x, g, k, M.POSES_34["tiene"])                  # 3/4, muso a destra: (braccio vicino, braccio lontano)
```
Di profilo (90 gradi): `M.draw_side(F, x, g, k, M.POSES_SIDE["saluto"])` con (braccio vicino, braccio lontano).
Il corpo è il profilo approvato (`lupo_walk`, fermo); il braccio gira nel piano dello schermo: a1 = 90 giù,
meno di 90 in avanti, più di 90 indietro; a2 negativo = avambraccio piegato in avanti. La zampa è la stessa delle
altre viste girata di 90 gradi: la vicina mostra il dorso, la lontana (dietro, più scura) il palmo.
Di profilo i cuscinetti non si vedono mai (titolare): le zampe aperte (saluto, ta-dà) e quella lontana mostrano il dorso.
Da ricordare: nel movimento, il giro (`lupo_turn.body_turn`) deve passare alle braccia nuove.
Le stesse pose nelle tre viste: `M.VIEW_POSES` (riposo, saluto, sul fianco, indica, ta-dà, tiene, pugni).
Fogli: `output/lupo_mani/01_mani.png`, `02_pose_mani.png`, `03_zampa_gira.png`, `04_pose_34.png`,
`05_pose_profilo.png`, `06_tre_viste.png`.
Test: `python3 -m tests.test_mani`.

## Gambe e piedi, nelle tre viste: `characters/lupo_gambe.py`
Il disegno base aveva le gambe incollate al corpo, sempre dritte. Ora ogni gamba è una catena come il braccio:
anca (perno sul corpo) -> ginocchio -> caviglia -> piede, nelle tre viste (davanti, 3/4, profilo).
- Posa = spostamenti dalla posa in piedi: `Leg(knee=(avanti o in fuori, su), ankle=(avanti o in fuori, su))`;
  davanti "in fuori" si specchia da solo, di 3/4 e di profilo vale verso il muso. `knee=None`: ginocchio calcolato.
- `drop` = quanto scende il corpo (+ giù, - su): piegato, salto, seduto. L'anca segue il corpo, ginocchio e caviglia
  restano riferiti al suolo; da seduto la coda resta sopra il suolo.
- Piedi (perno = caviglia): `piatto`, `punta` (tallone su), `pianta` (cuscinetti crema, solo quando la pianta guarda
  chi guarda, per esempio seduto con le gambe in avanti). Di profilo il piede ruota sulla caviglia (`fa`, + = punta
  giù); sulle punte le dita restano piatte a terra.
- Gambe dritte unite al corpo come nel disegno base; `over=True` (ginocchio su, seduto) = pezzo davanti alla pancia.
- `Leg()` (in piedi) = disegni approvati identici al pixel in tutte e tre le viste (test).
```python
from characters import lupo_gambe as G
G.draw_pose(F, x, g, k, "seduto", 0)                        # 0 davanti, 1 di 3/4, 2 di profilo
G.body_front(F, x, g, k, arms, (G.Leg(), G.Leg((1, 13), (1, 9), over=True)))   # ginocchio su (destra schermo)
```
Fogli: `output/lupo_gambe/01_piedi.png`, `02_gambe_tre_viste.png`. Test: `python3 -m tests.test_gambe`.

## Testa di 3/4 (45 gradi) sistemata: `characters/lupo_34.py`
Viste base: davanti 0°, 3/4 45°, profilo 90°. A 45° un punto della testa (a = di lato, b = in avanti) va sullo
schermo a circa (a + b) x 0,7: gli occhi stanno davanti, quindi scivolano verso il muso; le orecchie stanno dietro
gli occhi, quindi scivolano verso la nuca.
- Occhio vicino a x + 2 (stretto 0,86), occhio lontano a x + 15,5 (stretto 0,58), sguardo verso il muso;
  il sopracciglio lontano è tagliato sulla sagoma della testa.
- Orecchio vicino a x - 16 (stretto 0,80, inclinato verso la nuca, si vede il crema); orecchio lontano a x + 5,
  dietro la testa, stretto 0,62, più scuro, se ne vede il dorso. Sparito il rettangolino chiaro sull'orecchio.
- Le posizioni sono costanti in cima al file (`EYE_NEAR`, `EYE_FAR`, `EAR_NEAR`, `EAR_FAR`).
- `head_34(..., prima=True)` e `body_34(..., prima=True)` ridisegnano la versione vecchia (solo per il confronto).
Foglio: `output/lupo_testa/01_testa_34.png` (prima/dopo, le tre viste, 6 espressioni). Test: `python3 -m tests.test_testa34`.
Giro continuo (`lupo_turn.head_turn`): occhi, orecchie, muso, naso e bocca passano per tre disegni approvati
(davanti 0°, 3/4 45°, profilo 90°) con `key3(th, v0, v45, v90)`: a 45° il giro coincide con la testa di 3/4,
agli altri angoli si muove morbido tra i disegni. Cambiando le costanti di `lupo_34` cambia anche il giro.

Da fare: coda, testa (bocche ed espressioni), poi il movimento (camminata vista davanti, giro con braccia nuove).

## Prossimi passi
Voce vera + bocca a tempo, sfondo che si muove (mondo 3D), versione tramonto, corsa/salto,
camminata vista di fronte, modello 3D low poly.
