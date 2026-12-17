# The 10 Best-Selling Cars in Italy in 2026: copione v2 (PROVA, 17/12/2026)

Verticale 60 s (30 battute a 120 BPM), inglese, con Alex, niente IMPACT, chiptune in codice.
Base: prompt della chat del 17/12 + decisioni di Giulio del 17/12 (sotto). Stato: **PROVA**, aspetta l'ok di Giulio.

## Decisioni di Giulio (17/12)
- Apertura detta da Alex: "The 10 best-selling cars of 2026 in Italy… the first one will shock you!"
- 2-3 "Capisci?" in più nel dialogo.
- Auto come **sprite 2D vista 3/4 frontale** (finta profondità), sopra **parallelepipedi** che salgono dal pavimento
  con altezza proporzionale alle vendite; la camera segue la salita (riferimento: video "Best Selling Shoes Brands").
  Sequenza per ogni auto: il blocco sale dal pavimento -> compare l'auto -> il blocco si assesta -> compare il numero
  delle vendite -> si passa all'auto successiva.
- Design delle auto il più vicino possibile al vero, riconoscibile, **senza marchi né scritte**; il brand si cita solo
  a voce e nella grafica.
- Dati di Giulio così come sono; **non** si dice che sono gennaio-novembre.

## Decisioni di Giulio (17/12, pomeriggio)
- Auto approvate (`output/top10_auto/02_dieci_auto.png`), Alex solo nel cerchio parlante.
- **Hook:** 5 auto che si scambiano di continuo al centro della scena, dietro un **bagliore di luce pop e pixelato
  che ruota**. Titolo in alto "TOP 10" + "BEST SELLING CARS"; titolo in basso "OF 2026 IN ITALY".
- **Nome sopra ogni auto:** due righe centrate, MARCA sopra e MODELLO sotto (es. FIAT / GRANDE PANDA).

## Decisioni di Giulio (17/12, sera)
- Hook: **tutte e 10** le auto a rotazione, una per battito (0,5 s): 10 auto in 5 s, poi i titoli escono.
- Bagliore: lo decide Claude (raggi giallo/arancio pixelati che girano).
- Hook senza Alex e senza cerchio: la voce dell'hook è fuori campo con i sottotitoli; il cerchio compare dalla scena 2.
- Numero "27,665" + "CARS SOLD", fondo con cielo e tetti lontani, loop che torna all'hook: ok.
- Yaris: si usa 27,665.

## Decisioni di Giulio (17/12, dopo lo storyboard)
- Scena 1 in stile IMPACT; chiusura sempre in IMPACT ("WHO BEATS / THE PANDA / IN 2027?" gigante, Alex nel cerchio).
- Cielo notturno, paese in silhouette scura, pavimento semplice e scuro.
- Blocchi cubici (base quadrata), tricolore: 10 verde, 9 bianco, 8 rosso, 7 verde, ... 1 Panda verde.

## Decisioni di Giulio (17/12, dopo il primo proof)
- Numero delle vendite che sale col blocco e si ferma in cima; cerchio di Alex sul pavimento; Yaris/C3 scambiate; virgola.
- Posizione in grande (#10, #9...) sopra il nome; la camera si muove verso il blocco nuovo (non la grafica che scivola).

## Dati (cumulato UNRAE gennaio-novembre 2026; altezze in proporzione, base 0)
| Pos | Modello | Immatricolazioni | Altezza (Yaris = 1) | Fonti |
|---|---|---|---|---|
| 1 | Fiat Panda | 99,612 | 3,60 | ACI L'Automobile, Macitynet |
| 2 | Jeep Avenger | 43,869 | 1,59 | ACI L'Automobile, Macitynet |
| 3 | Dacia Sandero | 41,140 | 1,49 | ACI L'Automobile, Macitynet |
| 4 | Fiat Grande Panda | 35,120 | 1,27 | ACI L'Automobile |
| 5 | Citroën C3 | 34,028 | 1,23 | ACI L'Automobile |
| 6 | Toyota Yaris Cross | 33,585 | 1,21 | ricerca 17/12 (Motor1/Motorbox) |
| 7 | Renault Clio | 30,680 | 1,11 | ottobre + novembre UNRAE (somma) |
| 8 | Toyota Aygo X | 28,596 | 1,03 | ottobre + novembre UNRAE (somma) |
| 9 | MG ZS | 27,835 | 1,01 | ottobre + novembre UNRAE (somma) |
| 10 | Toyota Yaris | 27,665 | 1,00 | da verificare: ottobre + novembre dà 27,642 (-23) |

## Copione (stima ~2,9 parole/s, voce am_michael)
| # | Da-a (s) | Auto | Battuta di Alex | Stima |
|---|---|---|---|---|
| 1 | 0-6 | hook | "The 10 best-selling cars of 2026 in Italy… the first one will shock you!" | 5,1 s |
| 2 | 6-10 | 10 Yaris | "Ten: Toyota Yaris. Small, hybrid, sips fuel like espresso." | 3,1 s |
| 3 | 10-14 | 9 MG ZS | "Nine: MG ZS. Chinese-owned, parked all over Italy." | 3,4 s |
| 4 | 14-18 | 8 Aygo X | "Eight: Toyota Aygo X. It parks where nobody should. *Capisci?*" | 3,4 s |
| 5 | 18-22 | 7 Clio | "Seven: Renault Clio. The French classic Italians keep choosing." | 3,1 s |
| 6 | 22-26 | 6 Yaris Cross | "Six: Toyota Yaris Cross. A Yaris that went to the gym." | 3,8 s |
| 7 | 26-30 | 5 C3 | "Five: Citroën C3. Comfort first. Italians love a soft ride." | 3,4 s |
| 8 | 30-34 | 4 Grande Panda | "Four: Fiat Grande Panda. The Panda's big sister. Already a hit." | 3,8 s |
| 9 | 34-39 | 3 Sandero | "Three: Dacia Sandero. Simple, honest, king of LPG. No frills. *Capisci?*" | 4,4 s |
| 10 | 39-44 | 2 Avenger | "Two: Jeep Avenger. American badge, built in Poland, loved in Italy." | 3,8 s |
| 11 | 44-54 | 1 Panda | "One: Fiat Panda. 99,612. More than double the number two. Every street, every parking spot. I love it. Don't tell anyone." | 8,5 s |
| 12 | 54-60 | chiusura | "Next year? The Panda isn't going anywhere. Who beats it? … *Capisci?*" + occhiolino | 4,1 s |

"Capisci?" in tutto: 3 (scene 4, 9, 12). Le durate vere si misurano quando si genera la voce.

## Proposte aperte (aspettano l'ok)
- [PROPOSTA] Alex salta da un blocco all'altro sul battito, così resta sempre all'altezza della camera.
- [PROPOSTA] Panda: il blocco sale molto più alto, Alex resta sull'Avenger a guardare in su, la camera si allontana
  e mostra tutti e 10 i blocchi insieme (è già la barra di confronto, "2.3x" in grafica).
- [PROPOSTA] Loop: nella chiusura i blocchi rientrano nel pavimento e Alex atterra nel punto del primo fotogramma.
- [PROPOSTA] Fondo: cielo "giorno" + pavimento chiaro + tetti italiani lontani (salendo scendono: senso d'altezza).
- [PROPOSTA] Numero e nome su livello grafico agganciato al blocco (come le etichette, Bibbia 5.4), non scritti sul blocco.
- [PROPOSTA] Hook: "…and number one will shock you!" (in un countdown "the first one" può sembrare la Yaris).
