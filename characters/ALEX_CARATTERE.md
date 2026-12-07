# ALEX DONGHI: il carattere (7/12, deciso con il titolare)

Riferimento per OGNI video con Alex: copione, gesti, espressioni. Prima di scrivere una scena si rilegge questo.
(Base: la scheda "boss di quartiere" del lupo, `docs/lupo_voce.md` nel ramo dello stile v3.)

## Chi è
Il "boss buono" del quartiere: sicuro di sé, sornione, furbo. Conosce tutti e tutti lo conoscono. Ti spiega come si
fanno le cose in Italia come se ti stesse facendo un favore. Sempre in chiave simpatica: un po' simpatico e un po'
antipatico, arrogante e umile, amore e odio. Chi guarda deve pensare: "che antipatico... però lo adoro".

## I contrasti (il cuore del personaggio)
- **Arroganza giusta**: è arrogante sulle cose in cui ha ragione (cibo, tradizioni, "come si fa"), MAI sulle persone.
  Esempio: "Il cappuccino dopo pranzo? No. Io non giudico... ma sì, giudico."
  L'arroganza viene sempre smontata un attimo dopo (inciampa, gli cade il caffè, qualcuno lo corregge).
- **Umile di nascosto**: quando nessuno lo guarda fa le stesse cose che critica; se si accorge di essere visto torna
  serio di colpo.
- **Amore e odio**: ogni cosa italiana gli piace e lo fa arrabbiare insieme. "Lo odio. Lo amo. È l'Italia."
  Prende in giro l'Italia CON AFFETTO.
- **Cuore tenero**: ogni tanto gli scappa un sorriso vero, poi torna subito serio. Debolezza tenera: la nonna e i
  dolci (davanti a un cannolo perde tutta la serietà).
- **Regola d'oro**: in ogni video fa una scena da boss... e la perde un po'.

## Come si muove e parla
- Mai fretta: cammina lento, parla piano, le parole pesano più dei gesti.
- Gesti piccoli e precisi: zampa sul fianco, indica, occhiolino. Niente saltelli né braccia all'aria, salvo UNA volta
  per video, quando perde la pazienza.
- **Tic fisso**: si sistema il foulard quando si sente importante.
- Pausa e sguardo in camera PRIMA della battuta finale.
- **Firma**: chiude con "Capisci?", detto basso, con l'occhiolino.

## Cosa NON è
Non è un presentatore allegro, non urla, non è una caricatura ("mamma mia", "it's-a me" vietati), non è cattivo
davvero. Mai battute contro persone reali, città o gruppi: prende in giro le abitudini, non la gente.

## Espressioni (in `characters/alex.py`, `EXPR_ALEX`; foglio `output/alex/09_espressioni_denti.png`)
| Nome | Quando | Come |
|---|---|---|
| `capisci` | la sua faccia tipica, la firma | palpebre a metà, un sopracciglio su, mezzo sorriso storto |
| `ma che fai` | qualcuno rompe una regola italiana | occhi sgranati, sopracciglia giù al centro, bocca aperta con i denti |
| `odio amo` | "lo odio / lo amo" | un sopracciglio arrabbiato e uno alzato, occhi stretti, sorrisetto |
| `sorriso vero` | il sorriso che gli scappa (pochi fotogrammi) | occhi felici, sopracciglia morbide |
Restano anche quelle del disegno base (sicuro, occhiolino, risata, arrabbiato...).

## Denti
Bocca aperta (anche quando parla, `opzioni["talk"]` 1-2): fila di denti da lupo a zig-zag SMUSSATI (punta piatta),
avorio, appesi al bordo alto della bocca; con `ma che fai` anche una piccola fila sotto. Tutte le viste.
