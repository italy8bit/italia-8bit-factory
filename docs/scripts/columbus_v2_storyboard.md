# Columbus v2: storyboard e regia (15/12/2026, PROVA)

Dialogo di Giulio (Alex + Spicchio), inglese, **97 s** (voce `audio/voice/columbus_v2/`). Stile: montaggio dinamico
leggero (`STILE_MONTAGGIO_DINAMICO.md`): ogni cosa raccontata si vede; movimenti veloci (0,2-0,3 s), whip-pan tra
luoghi diversi, scritta grande (ARCADE, oro) sulla parola chiave sopra la testa di Alex, sottotitoli in basso.
Fotogrammi chiave: `output/columbus/06_storyboard_v2.png` (`python3 -m tools.storyboard_columbus_v2`).

Regole: Spicchio sempre dietro Alex, più piccolo, vola (ombra sull'acqua o sul ponte); mai sul muso di Alex.
Oggetti 3D vicini (tavola, corde) coprono Alex ma non il muso. Nessuna violenza mostrata nella scena 5.

| # | Tempo (s) | Luogo | Camera | Cosa si vede | Scritta grande |
|---|---|---|---|---|---|
| 1 | 0-4,4 | mare aperto | zoom a chiavi 0,5 s dall'alto -> Alex in acqua | Alex aggrappato alla tavola, 3 navi lontane all'orizzonte, Spicchio vola dietro | NO IDEA |
| 2 | 4,4-11,4 | mare aperto | punch-in su "NO!", poi stacco su Spicchio e ritorno | primo piano di Alex arrabbiato; Spicchio furbo | HISTORY! / COLUMBUS |
| 3 | 11,4-18,5 | mappa vera (NASA) | whip-pan; dall'alto sull'Europa, si stringe su Genova | spillo rosso + GENOA | GENOA / 1451 |
| 4 | 18,5-21,2 | mappa vera | piccolo dolly | Spicchio vola sopra l'Italia, furbo | ITALIANS? |
| 5 | 21,2-25,7 | mappa vera | carrello veloce verso ovest | la Spagna si accende d'oro; Spicchio offeso | SPAIN! / TRAITOR |
| 6 | 25,7-35,0 | mappa del 1492 (immaginata) | whip-pan, vista larga | rotta tratteggiata verso ovest fino all'"Asia" | WEST / ASIA / LONG |
| 7 | 35,0-39,6 | porto di Palos | whip-pan, dolly sul ponte | partenza, Alex sul ponte, nostromo e mozzo dietro | AUGUST 3, 1492 |
| 8 | 39,6-42,0 | mare aperto | 3 stacchi di reazione, uno per nave | Niña, Pinta, Santa María | NIÑA / PINTA / SANTA MARÍA |
| 9 | 42,0-47,1 | mare in tempesta | dolly rapido | Alex preoccupato sul ponte, Spicchio ride dietro | WRONG? |
| 10 | 47,1-51,3 | ponte di notte (lanterna) | carrello sui marinai | equipaggio stanco e preoccupato | HOPE |
| 11 | 51,3-55,4 | ponte di giorno | punch-in | Alex determinato che indica avanti; Spicchio dietro | BRAVE / TURNING BACK |
| 12 | 55,4-61,3 | mare all'alba | zoom veloce sull'orizzonte | l'isola compare | OCTOBER 12, 1492 / LAND! |
| 13 | 61,3-67,0 | mappa vera | whip-pan, dall'Atlantico ai Caraibi | rotta completa, spillo sulle Bahamas | CARIBBEAN / BAHAMAS / LUCAYAN |
| 14 | 67,0-71,4 | mappa del 1492 | stessa inquadratura | dove credeva di essere: l'Asia | ASIA |
| 15 | 71,4-77,9 | mappa vera | stessa inquadratura, cambio di mappa (payoff) | le Americhe al posto dell'Asia | CONTINENT / HISTORY |
| 16 | 77,9-87,7 | isola | dolly out lento-veloce | villaggio Lucayan da lontano (fuoco, canoe) | EMPTY? / THOUSANDS OF YEARS |
| 17 | 87,7-90,8 | mappa vera | vista larga sull'Atlantico | tante rotte dall'Europa alle Americhe, piccole navi | COLONIZATION |
| 17b | 90,8-91,6 | mappa vera | punch-in sui Caraibi | spilli rossi che spuntano uno dopo l'altro sulle coste | CONQUEST |
| 17c | 91,6-92,5 | isola al tramonto | whip-pan | villaggio vuoto: fuoco spento, canoe abbandonate, nessuno | SUFFERING |
| 18 | 92,5-97 | mare aperto | stesso punto dell'apertura; dolly out finale 0,7 s = primo fotogramma | Alex in acqua: "Capisci? History." + occhiolino | - |

Nuovo nel mondo: mappa NASA allargata (lon -100..45, lat -10..70), Spagna che si accende (Natural Earth),
rotte della colonizzazione (`spec.colonie`), tavola alla deriva (`spec.tavola`), Spicchio che vola (`ombra=False`).
