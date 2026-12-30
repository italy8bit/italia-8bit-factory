# Il cast di Manifesto

Personaggi con il volto fisso: sono sempre loro in ogni video, cambiano solo i vestiti. Fogli da guardare: `png/cast_<nome>.png`
(si rifanno con `python3 -m manifesto.cast <nome>`). Codice: volti e vestiti in `js/elementi/cast.js`, facce in `js/elementi/facce.js`.
Stato: volti, voci, costumi e luoghi **approvati** da Giulio (27/12/2026: "salva tutto da usare in futuro"). La pelle è quella **mediterranea** (`"pelle": 2`).

## FIAMMA, la protagonista
- **Chi è:** sui trent'anni, alta 1,74 m. Spiritosa, veloce, complice. Parla con noi, non a un pubblico: la verità la dice sottovoce, le bugie a voce alta.
- **Si riconosce da:** caschetto rosso con la fronte libera, sopracciglia che commentano, orecchini bianchi.
- **Voce:** `voci/fiamma.wav`, inglese con un leggero accento italiano; cambia sempre ritmo. Recita, non legge.
- **Vestiti:** `verde`, `cappotto` (azzurro), `mare`, `righe`, `lavoro`, `festa`, tutti approvati.
- **Sempre:** un sopracciglio che commenta; sguardo in camera quando dice la verità; un gesto per ogni battuta, mai due.
- **Mai:** "mamma mia" e caricature; capelli diversi da un video all'altro; spiegare la battuta; il profilo pieno (i capelli le coprono il viso: meglio tre quarti).

## LA NONNA, la legge di casa
- **Chi è:** 78 anni, alta 1,61 m più lo chignon. Immobile, sospettosa, affettuosa. Non spiega: ordina. Il cibo è il suo modo di voler bene.
- **Si riconosce da:** chignon bianco, occhiali azzurri, mani sui fianchi.
- **Voce:** `voci/nonna.wav`, bassa, roca, lenta. Frasi di due o tre parole: le pause fanno più paura delle urla.
- **Vestiti:** `casa` (rosso a pois e grembiule) `domenica`, `notte`, tutti approvati.
- **Sempre:** arriva quando non deve; da sola si inquadra dal basso, come un monumento; una sua parola chiude la scena.
- **Mai:** cattiva o ridicola; correre; frasi lunghe; chiedere scusa.

## Gli altri volti fissi (approvati il 27/12/2026)
| Volto | Chi è | Voce |
|---|---|---|
| `narratore` | il nonno cantastorie, barba bianca | `voci/narratore.wav`: teatrante, scelta da Giulio (n. 1) |
| `zio` | calvo, baffi scuri, bretelle | `voci/zio.wav`: napoletano, scelta da Giulio (n. 4) |
| `bimbo` | il nipote, ricci rossi | `voci/bimbo.wav`: piccolo, scelta da Giulio (n. 7) |

Le voci non scelte restano in `voci/proposte/` e possono servire per comparse. I volti della storia (Cesare, Dante, Leonardo...) e i costumi stanno in `NOMI.md`.

## La compagnia
Altri **72 abitanti** con volto, vestiti, gesti, carattere e voce propri (29-30/12/2026): `COMPAGNIA.pdf` (una scheda per uno), `COMPAGNIA.md` (tabella),
`png/25_compagnia.png` (tutti i visi), video `compagnia_1`, `_2`, `_3` (si presentano a voce). Dati in `js/compagnia.json`. **Approvati tutti da Giulio il 30/12**: si tengono tutti e 72, comparse o protagonisti a seconda del film.

## Le facce
Si chiamano per nome, valgono per tutti: neutra, contenta, ride, complice, scettica, sorpresa, scandalizzata, arrabbiata, furiosa, triste, colpevole,
spaventata, stanca, innamorata, pensa, fiera, annoiata, dorme.

## Per aggiungere un personaggio
1. Una voce in `VOLTI` (capelli, occhiali, corporatura: quello che non cambia) e il suo vestito in `VESTITI`.
2. Una voce in `SCHEDE` di `cast.py` (chi è, voce, gesti, sempre, mai) e si rifà il foglio.
3. Volto e voce restano **[PROPOSTA]** finché Giulio non li approva.
