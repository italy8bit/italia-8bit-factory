# Italian Artists Explained, ep. 01: LEONARDO DA VINCI, copione v1 (APPROVATO, 23/12/2026)

Verticale, inglese, **70 s** (35 battute a 120 BPM). Narratore voce C; Alex muto. Da ascoltare:
`output/artisti/04_copione_leonardo_ipad.mp4`. Fatti: `docs/fonti/leonardo.md`. Stato: approvato da Giulio il 23/12.

| # | Da-a (s) | Voce | Ambiente | Costume di Alex | Cosa fa Alex (la gag) | Camera e passaggio |
|---|---|---|---|---|---|---|
| 1 | 0-7 | Every Italian artist explained in 1 minute... Today, we're talking about... Leonardo da Vinci! | Ruota (bloccata) | non c'è | - | La camera entra nel quadro della Gioconda, nel suo paesaggio |
| 2 | 7-16 | Leonardo was born in 1452, near Vinci, Tuscany. His parents weren't married. And "da Vinci"? It just means... from Vinci. | Campagna toscana, alba (approvata) | Tunica semplice, cappello di paglia | Esce dal casale, si presenta fiero; su "from Vinci" indica il paese e alza le spalle | Panoramica larga -> dolly su Alex; passa davanti un foglio |
| 3 | 16-24 | As a teenager, he joined Verrocchio's workshop in Florence. He never married. No known children. His great love? Curiosity. | Bottega di Firenze (nuova) | Berretto e grembiule sporco di colore | Dipinge; una farfalla gli passa sul muso, molla tutto e la insegue col taccuino | Carrellata tra i cavalletti; segue la farfalla |
| 4 | 24-33 | Then he wrote to the ruler of Milan, asking for a job. Bridges! Cannons! War machines! And near the end... oh, I can also paint. | Corte di Milano (nuova) | Farsetto elegante | Srotola una pergamena infinita; a ogni parola compare un'invenzione; alla fine tira fuori un pennellino, timido | Tre stacchi a tempo sulle invenzioni, poi primo piano |
| 5 | 33-41 | He worked for years on a giant horse. The bronze became cannons. The clay model? Target practice, for the French. | Cortile del castello (nuovo) | Farsetto, scalpello | Ammira il cavallo d'argilla; piovono frecce; resta col pezzo di orecchio in mano | Dal basso (il cavallo è enorme) -> stacco sulla faccia di Alex |
| 6 | 41-47 | How do you spot a Leonardo? Sfumato. Soft shadows, no hard lines. Like smoke. | Dentro il quadro: primo piano del volto | Grembiule | Passa la zampa su una linea dura, che diventa fumo: prima/dopo | Macro sul sorriso; il fumo fa da passaggio |
| 7 | 47-56 | His masterpiece? The Mona Lisa. He never delivered it. He took it to France. Now it's in the Louvre. Italians are totally over it. | Mappa Italia-Francia -> sala del museo (nuova) | Mantello da viaggio | Attraversa le Alpi col quadro in spalla; al museo abbraccia la cornice e non la molla | Vista dall'alto sulla mappa -> dolly sul quadro |
| 8 | 56-63 | He died in France in 1519, at 67. A few paintings. Thousands of pages of ideas. | Stanza di Amboise, candela (nuova) | Mantello da vecchio maestro | Si toglie il berretto; soffia la candela e le pagine volano fuori | Lenta e ferma; seguiamo le pagine in cielo |
| 9 | 63-70 | Follow 8BIT ITALY for the next legendary Italian artist. Trust me... we've got a lot of history to cover! Capisci? | Piazzetta, tramonto | Solo il foulard rosso | Le pagine diventano i quadri della ruota; occhiolino su "Capisci?", poi dà la spinta | La piazza torna verde, la ruota corre = primo fotogramma |

## Dopamine Loop
Hook: la ruota. Curiosità: un genio che elenca le armi e si dimentica di dire che dipinge. Payoff: perché la Gioconda è in
Francia. Open loop: chi è il prossimo?

## Fatti, interpretazioni, battute
- Fatti: vedi le fonti. Battute: "oh, I can also paint" (parafrasi della lettera, non una citazione), "Italians are totally
  over it", la farfalla, le Alpi col quadro in spalla.
- Scelte di precisione: "near Vinci" (Anchiano è tradizione); "ruler of Milan" (Ludovico è duca solo dal 1494); niente re al
  capezzale (leggenda).

## Da costruire [PROPOSTA]
Costumi: tunica e cappello, berretto e grembiule, farsetto, mantello. Ambienti: bottega, corte, cortile col cavallo, museo,
stanza di Amboise. Oggetti: pergamena, invenzioni, cavallo, quadro da portare, pagine volanti. Pronti: campagna, piazzetta, ruota.

## Regia pop-up (stile APPROVATO da Giulio il 23/12; scene 2, 3, 5-9 in PROVA)
Proof intero: `output/artisti/06_leonardo_proof_ipad.mp4`. Senza melodia: la musica nuova si scrive alla fine.
Richiesta: ogni scena fa vedere quello che dice il narratore, con elementi che compaiono, icone, grafici e camera dinamica.
Metodo: **libro pop-up**. Un tavolo, fogli di carta, sagome che si alzano sulla parola giusta, una sola camera che vola senza
stacchi. Un motore solo (`serie/artisti/palco.py`) al posto dei 5 ambienti 3D; ogni scena è un file corto di dati.
Pilota: scena 4 (`python3 -m serie.artisti.scena_lettera` -> `output/artisti/05_scena_lettera_ipad.mp4`).

| # | Il foglio | Cosa si alza, e su quale parola | Alex | Passaggio alla scena dopo |
|---|---|---|---|---|
| 2 | Mappa della Toscana | "1452" numeri che girano; "Vinci" il borgo e il segnaposto; "weren't married" due figurine e un cuore a metà; "da Vinci" etichetta col nome, "from Vinci" freccia dal nome al borgo | Cappello di paglia, spunta dal borgo | La camera scivola da Vinci a Firenze sulla stessa mappa |
| 3 | Firenze, pianta della città | "workshop" la bottega si apre come una casa di carta; "never married" casella MARRIED vuota; "children" casella con 0; "Curiosity" il grafico a torta diventa tutto CURIOSITY e ne escono uccello, ingranaggio, occhio, foglia | Berretto e grembiule, insegue la farfalla | Alex scrive la lettera, che vola a Milano |
| 4 | La lettera (pilota pronto) | Milano, timbro HIRE ME!, ponte, cannone, carro coperto, poi il pennello | Farsetto | La pennellata diventa il profilo del cavallo |
| 5 | Progetto tecnico del cavallo | "giant" righello che misura il cavallo contro Alex; "bronze" il metallo cola e diventa cannoni; "target" bersaglio e frecce, il cavallo si affloscia | Resta con l'orecchio in mano | L'argilla diventa polvere e fumo |
| 6 | Studio di un volto | "Sfumato" linea dura contro ombra morbida, cursore prima/dopo; "smoke" fumo di carta | Sfuma con la zampa | Il fumo si apre sulla Gioconda |
| 7 | Mappa Italia-Francia | "never delivered" timbro NOT DELIVERED; "France" rotta sopra le Alpi pop-up; "Louvre" il museo si alza; "over it" barra HOW OVER IT ARE WE? che resta a 0% | Quadro in spalla, poi abbraccia la cornice | La rotta prosegue fino ad Amboise |
| 8 | Taccuino di Leonardo | "1519, at 67" linea della vita 1452-1519; "a few paintings" pochi quadretti; "thousands of pages" una pila di fogli che sale fuori dallo schermo | Mantello, candela | Le pagine volano e diventano i quadri della ruota |
| 9 | Piazzetta | I quadri tornano nella ruota | Solo foulard, occhiolino | Loop |

Regole: niente numeri inventati (la pila di pagine e la barra 0% sono battute visive, non dati); scritte solo sui fogli e corte.
Le scritte sui fogli sono un'eccezione a "niente testo nelle scene": chiesta da Giulio per la lettera, da confermare per le altre.
Da rivedere dopo: sottotitoli più grossi e al centro (Giulio, 23/12).
