# Alex in 3D, dentro Manifesto

Stato: **PROVA, [PROPOSTA]**. Giulio, 28/12/2026: "Siamo già ad un buon livello, ma c'è da sistemare qualcosa"; ci lavora Andrei (`RIPARTI.md`). Da guardare: `png/22_alex.png` (modello, gesti, luoghi), `png/23_alex_facce.png`
(facce e bocca), `python3 -m manifesto.film alex_prova --prova` (clip di 20 s, senza voce).

**L'Alex ufficiale non cambia.** Nella V3 resta il disegno 2.5D approvato, e la Bibbia (2.12) dice che quello non diventa un modello 3D.
Questo è un secondo Alex, che vive solo in Manifesto. Se un giorno deve sostituire l'altro, si cambia prima la Bibbia, e lo decide Giulio.

## Alex rifatto sulla foto (28/12/2026, Andrei) [PROPOSTA]
Direzione di Andrei: "deve essere più carino", "più espressivo possibile e con delle fattezze carine", come un cartone animato ma nel nostro stile; niente video finché le immagini ferme non vanno, un passo alla volta. Riferimenti in `reference/alex_3d/`.
- Prima prova (`output/alex_3d/testa_prima_dopo.png`): **bocciata** (mascella grande, bocca strana, basette a caso, occhi tondi e piatti).
- Seconda prova (`testa_2.png`, `facce_2.png`): "siamo ancora lontani, prova a fare delle modifiche guardando questa foto" (la foto è `reference/alex_3d/01_giro_e_dettagli.jpg`).
- **Terza prova, da approvare**: `corpo_3.png`, `dettagli_3.png`, `facce_3.png`, misurata sulla foto vista per vista.

Cosa c'è adesso (`manifesto/js/elementi/alex.js`):
- **Testa**: cranio più basso, mento pieno, muso corto, naso piccolo e alto. Sorriso a U con la fossetta alle punte (`labbro`, `ricci`). Orecchie a punta tonda che nascono dalla testa. Tre puntini dei baffi.
- **Occhi**: tondi e chiari, iridi rotonde verso il naso, ombra sotto la palpebra, sopracciglia ad arco.
- **Guance**: due falde che nascono dalla pelle (`falda`), con le punte curve; quella lontana si vede anche a tre quarti.
- **Bocca aperta**: scende solo il labbro di sotto col mento; bordo scuro attorno (`filoG`); a denti stretti le due file si toccano (`grata`). La griglia deve avere sempre lo stesso numero di punti, se no il fotogramma si rompe.
- **Corpo**: spalle strette, fianchi morbidi, gambe un filo più lunghe, piedi a tre dita.
- **Zampe**: tre dita e il **pollice**. Usano le stesse forme delle mani delle persone (indice, medio, mignolo, pollice), quindi tutti i gesti e le prese valgono.
- **Foulard**: collo con le pieghe, triangolo grande, nodo dietro con due foglie. **Coda**: più corta e piena.
- **Voce**: `labialeAlex` fa la media di cinque istanti e apre meno. Vale solo per Alex.
- Prove di giorno: `z.ora` ('mattina', 'mezzogiorno'...) in `manifesto/scene/alex.js`.

Ancora lontano dalla foto: di profilo il sorriso è più corto e l'occhio è più vicino al bordo; il passo della camminata è più piccolo; il pelo non c'è (nel nostro stile sono pixel pieni). Da decidere: questo Alex è più tenero del disegno V3 approvato, che ha lo sguardo da furbo.

## Rischi e complicazioni
| | Rischio | Quanto pesa | Cosa si è fatto | Com'è oggi |
|---|---|---|---|---|
| 1 | **Non sembra più lui.** È già successo: il lupo 3D chiuso il 10/12 era leggibile, ma era "un altro lupo" | alto | Forme prese dalle tre viste approvate: testa larga, occhi, sopracciglia, ghigno, ciuffi, pancia, foulard, coda | somiglia molto; decide l'occhio di Giulio |
| 2 | **Facce rigide.** Nel vecchio 3D occhi e bocca erano figurine appoggiate sulla testa | alto | Il viso è una pelle sola che si deforma: mandibola, denti, lingua, palpebre, sopracciglia una per una, guance, orecchie | 15 facce, si passa dall'una all'altra senza scatti |
| 3 | **Il muso copre la bocca** di fronte, e di tre quarti copre l'occhio lontano | medio | Muso corto di fronte, bocca disegnata dalla curva vera del labbro | di fronte bene; **a tre quarti stretti l'occhio lontano quasi sparisce**: angolo migliore 0-30 gradi |
| 4 | **Blu su blu.** Pelo indaco contro sfondo Navy e azzurro | medio | Colori del pelo suoi, presi dalla Bibbia (2.4), un filo più spenti; bordo scuro suo | si stacca di giorno, di notte e al buio |
| 5 | **Due stili di colore.** Manifesto ha pochi colori, Alex ne porta di nuovi (indaco, crema) | medio | Solo Alex li usa; foulard e iride usano il rosso e il verde di Manifesto | [PROPOSTA] da approvare |
| 6 | **Zampe**: senza pollice i gesti si leggevano peggio che con una mano | medio | Dal 28/12 tre dita e il pollice, con le stesse forme delle mani delle persone; il dito che indica si allunga un poco | indicare, salutare, brindare e tenere oggetti bene; "che vuoi" da rivedere in movimento; **le braccia corte non arrivano alla bocca**: quando beve abbassa la testa, meglio stringere e staccare |
| 7 | **Proporzioni**: testa enorme, 2 m con le orecchie. Accanto agli altri il muso invade | medio | Inquadrature tarate su di lui; con lui le persone stanno più distanti (circa 1,1 m) | ok; i segni `sinistra` e `destra` dei luoghi sono troppo vicini per Alex |
| 8 | **Due Alex in giro** finché V3 e Manifesto convivono | medio | Finché è test non si pubblica nulla | decisione di Giulio, più avanti |
| 9 | **Vestiti e accessori** (Colombo, occhiali da sole) non passano da soli dal 2D | basso | Da rifare in 3D uno per uno, quando servono | non fatti |
| 10 | **Voce nuova**: la bocca va tarata sulla voce vera | basso | La bocca apre, si allarga e si stringe già come quella degli altri attori | da provare con la voce nuova |

## Chi è (dalla sua scheda, non cambia)
Boss buono, furbo, arrogante solo su cibo e tradizioni; poi qualcuno lo sgonfia. Tenero con nonna e dolci. Prende in giro le abitudini, non le persone.
Lento, gesti piccoli, si sistema il foulard, pausa e sguardo in camera. Chiude con "Capisci?" a bassa voce e occhiolino.
Mai: urla, saltelli, caricatura, "mamma mia".

## Colori
Pelo `10142C 1A2244 263160 35447C 495B98 6C7FBE A9B8E6`, crema `3A3140 6A5A62 9A8A86 C4B2A4 E0D0BE F0E6D6 FCF4E6`: `MANTO` in `colori.py`.
Il pelo parte dai toni della Bibbia, con i chiari un po' più spenti perché le luci di Manifesto sono forti. Foulard Tomato, iride Green.

## Come si usa
Nella regia è un attore come gli altri: `"alex": {"dove": [-0.6, 1.0, 60], "faccia": "sicuro"}`. Ha facce e gesti suoi (elenco in `NOMI.md`), e capisce anche quelli delle persone.
- `foulard` e `capisci` vanno fatti partire da zero: `["04", "capisci", {"da": 1}]`. L'occhiolino arriva un secondo dopo.
- In coppia: circa 1,1 m di distanza, posizioni scritte a mano. Viso fra 0 e 30 gradi dalla camera.
- Se cammina, la camera lo segue con `"segue": true` nel piano.
- Codice: `js/elementi/alex.js` (corpo, viso, facce, gesti). Prove veloci: `scene/alex.js`, fogli `python3 -m manifesto.fogli alex alex_facce`.
