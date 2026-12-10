# NPC DEL MONDO: scheda per la Bibbia ufficiale (versione "NPC v1", approvata il 7/12)

Questa scheda spiega gli abitanti del mondo 8BIT ITALY: cosa sono, come sono fatti, come si muovono e come stanno
accanto ad Alex Donghi. In fondo c'è il **testo da incollare** nel prompt master.

---

## 1. Chi sono
- Sono gli **abitanti** del mondo: vivono nelle case, passeggiano per le vie e, se serve, parlano con Alex.
- Danno vita alla scena **senza appesantirla**: pochi pezzi, poche animazioni, sempre le stesse regole.
- Sono **comparse**. Il protagonista è sempre Alex.

## 2. Come sono fatti
- **Niente braccia e niente gambe.** Ogni NPC è fatto di **testa, collo e busto a uovo**, e fluttua sopra la sua ombra.
- **Proporzioni umane stilizzate:**
  - la testa è ovale, un po' più alta che larga, con orecchie e collo visibile;
  - il busto è un uovo verticale: largo alle spalle, più stretto in basso, chiuso tondo;
  - i **bambini sono circa il 70% degli adulti** e hanno la testa più tonda;
  - gli anziani sono un po' più bassi e più tondi degli adulti.
- **Pittura identica ad Alex:** forme morbide "da peluche", luce da alto-sinistra, toni a gradini con retino
  (dithering Bayer 4x4), contorno scuro verso lo sfondo, linea morbida dove un pezzo sta sopra un altro.
- **Sempre disegnati in codice** e ridisegnati a ogni fotogramma sulla griglia dei pixel. Mai immagini ingrandite.
- **Viste disponibili:** davanti e dietro.

## 3. I 6 abitanti

| NPC | Età | Capelli e testa | Vestiti | Segni distintivi |
|---|---|---|---|---|
| **Bimbo** | bambino | castani, ciuffi spettinati | maglietta a righe blu, crema, arancio e rosso | guance rosate, sorriso largo |
| **Bimba** | bambina | castano ramato, due codini | vestitino crema a fiorellini rossi | fiocchi rossi, orecchini a punto, guance rosate |
| **Uomo** | adulto | neri e ricci | camicia-giacca verde oliva aperta su maglietta nera | barba corta, taschini |
| **Donna** | adulta | neri, chignon basso, ricciolo sulla tempia | camicetta blu a pois bianchi con volant sulle spalle | orecchini a cerchio d'oro, ciglia |
| **Nonno** | anziano | grigi ai lati, cappello di paglia con nastro nero | giacca a quadri, gilet arancio, camicia bianca, cravatta | baffi grigi grandi, rughe sulle guance |
| **Nonna** | anziana | grigi con chignon alto | vestito blu a fiorellini bianchi, grembiule crema | orecchini d'oro, rughe agli occhi |

## 4. Misure (approvate il 7/12)

| Chi | Altezza nel mondo | Nota |
|---|---|---|
| **Alex Donghi** | circa 2 m, orecchie comprese (scala **k 1,45**) | circa un terzo dello schermo in verticale |
| **NPC adulto** | 1,45 m alla cima della testa | arriva alle spalle di Alex |
| **NPC anziano** | circa 1,35 m | |
| **NPC bambino** | circa 1,05 m | arriva al petto di Alex |

- Le misure valgono **nel mondo**: chi è più lontano dalla camera diventa più piccolo, con la stessa prospettiva dello sfondo 3D.
- A riposo tutti fluttuano poco sopra il suolo. La loro ombra sta a terra, sotto di loro.

## 5. Volto vivo
- **Palpebre:** sbattono come quelle di Alex, con la stessa sequenza (socchiuso, chiuso, chiuso, socchiuso, 2 fotogrammi l'uno).
  - Un battito ogni 4 secondi.
  - Ogni NPC ha il suo momento, così non chiudono gli occhi tutti insieme.
  - Gli anziani ogni tanto sbattono due volte di fila.
- **Bocca: 4 stati.** 0 chiusa (sorriso), 1 piccola, 2 media, 3 grande con i denti.
  - Quando parlano l'apertura segue il volume della voce, come per Alex.
  - La bocca cambia ogni 2 fotogrammi.
- Gli occhi hanno sempre il **punto luce** (come Alex), tranne quando sono chiusi.

## 6. Animazione
- **Fluttuazione:** salgono di circa 3 pixel in mezzo secondo (1 battuta a 120 BPM) e scendono in mezzo secondo.
  - Partenza e arrivo sono morbidi (ease in/out), con le stesse regole di Alex.
  - Spostamenti a pixel interi, ogni posa tenuta 2 fotogrammi.
  - L'ombra si stringe un poco quando l'NPC sale.
  - Velocità approvata: il doppio della prima prova.
- **Spostarsi nella scena:** scivolano mentre fluttuano. Non camminano, perché non hanno gambe.
- **Niente altro:** niente gesti, niente salti. Le comparse restano semplici.

## 7. Insieme ad Alex
- Alex sta **davanti** (più vicino alla camera). Gli NPC stanno dietro, davanti alle case.
- Si disegna prima chi è più lontano, poi chi è più vicino, Alex per ultimo.
- **Gli NPC non coprono mai il muso di Alex.**
- Quando parlano con Alex lo guardano di fronte (vista davanti). Una battuta alla volta: chi non parla ha la bocca chiusa.
- **Zone sicure:** teste e volti fuori dal 15% in alto e dal 20% in basso dello schermo.

## 8. NPC nuovi (per esempio di un'altra epoca)
- Si parte sempre dalla **base piatta `npc_base`**: un manichino neutro con pelle e tuta grigia, nelle 6 combinazioni
  di età e sesso.
- La base contiene già proporzioni, volto vivo, palpebre, bocca e fluttuazione.
- A un NPC nuovo si aggiungono solo **vestiti e capelli**, disegnati sopra la base.
- Le misure e le animazioni non si cambiano: così tutti gli abitanti restano coerenti.

## 9. Cosa NON fare
- Non aggiungere braccia o gambe.
- Non trasformarli in palle: il busto resta un uovo con il collo.
- Non usare immagini fatte con l'AI: tutto si disegna in codice.
- Non scrivere testo dentro la scena.
- Non renderli più grandi di Alex e non metterli davanti a lui.

## 10. File del progetto
- `characters/npc_base.py`: base piatta (manichino) → `output/npc/02_npc_base.png`
- `characters/npc.py`: i 6 abitanti → `output/npc/01_npc_sheet.png`
- `tools/npc_prova_vicolo.py`: prova nel vicolo con Alex → `output/npc/03_prova_vicolo.mp4`, `04_scala_alex.png`
- `tests/test_npc.py`: test (viste, bocche, palpebre, fluttuazione)

---

## TESTO DA INCOLLARE NEL PROMPT MASTER

```
NPC DEL MONDO (v1, approvati il 7/12)
- Sei abitanti fissi: bimbo, bimba, uomo, donna, nonno, nonna. Sono comparse: il protagonista è sempre Alex Donghi.
- Forma: niente braccia e niente gambe. Testa ovale con orecchie, collo visibile, busto a uovo verticale (largo alle
  spalle, stretto e tondo in basso) che fluttua sopra la sua ombra. Proporzioni umane stilizzate: i bambini sono
  circa il 70% degli adulti, gli anziani un po' più bassi e tondi.
- Pittura identica ad Alex: forme morbide da peluche, luce da alto-sinistra, toni a gradini con dithering Bayer 4x4,
  contorno scuro verso lo sfondo, linea morbida tra i pezzi. Tutto disegnato in codice e ridisegnato a ogni fotogramma.
- Viste: davanti e dietro.
- Look: bimbo con maglietta a righe e ciuffi castani; bimba con codini ramati, fiocchi rossi e vestitino a fiori;
  uomo riccio con barba e camicia-giacca verde oliva su maglietta nera; donna con chignon, cerchi d'oro e camicetta
  blu a pois con volant; nonno con cappello di paglia, baffi grigi, giacca a quadri e gilet arancio; nonna con
  chignon grigio, vestito blu a fiorellini e grembiule crema.
- Misure nel mondo: Alex circa 2 m con le orecchie (k 1,45, circa un terzo dello schermo); NPC adulto 1,45 m,
  anziano circa 1,35 m, bambino circa 1,05 m. Più lontani = più piccoli, con la prospettiva dello sfondo.
- Volto vivo: battito di ciglia come Alex (socchiuso, chiuso, chiuso, socchiuso), uno ogni 4 s, sfasato per ogni
  NPC (gli anziani a volte due di fila); bocca 0 chiusa, 1 piccola, 2 media, 3 grande con denti, a tempo col volume
  della voce; punto luce sempre negli occhi aperti.
- Animazione: fluttuano su e giù di circa 3 px, 1 battuta per salire e 1 per scendere (120 BPM), ease in/out,
  pixel interi, pose a due, ombra che si stringe quando salgono. Si spostano scivolando, senza camminare.
  Niente gesti né salti.
- Con Alex: lui davanti, loro dietro (davanti alle case); non coprono mai il muso di Alex; parlano uno alla volta.
  Volti fuori dalle zone sicure (15% in alto, 20% in basso).
- NPC nuovi (anche di altre epoche): si parte sempre dalla base piatta npc_base e si aggiungono solo vestiti e
  capelli; misure e animazioni restano le stesse.
- Vietato: braccia o gambe, busto a palla, immagini AI, testo dentro la scena, NPC più grandi di Alex o davanti a lui.
```
