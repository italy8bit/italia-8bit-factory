# Le rubriche fisse di Manifesto

Dieci format che il motore sa già fare. Una rubrica è un gioco che si ripete: chi guarda riconosce in due secondi
**dove siamo, chi c'è e che cosa sta per succedere**, e aspetta solo di vedere come va a finire stavolta.
Format approvati da Giulio il 30/12/2026. Quali partono e quando si decide insieme; le battute di ogni puntata nuova hanno sempre il loro ok.

- Foglio da guardare: `png/26_rubriche.png` (tre fotogrammi per rubrica). Due hanno già un **pilota animato**.
- Le puntate d'esempio, complete di battute: `modelli/rubriche/`. Si leggono con `python3 -m manifesto.rubrica leggi`.

## In breve

| | Rubrica | La promessa | Durata, lingua | Dove | Fissi | Lavoro |
|---|---|---|---|---|---|---|
| 1 | **The Experts** (pilota) | Tre pensionati commentano i cantieri più grandi della storia | 30 s, EN | il cantiere | Osvaldo e altri due | medio |
| 2 | **Sportello 4** (pilota) | Un genio della storia contro la burocrazia | 30 s, IT o EN | l'ufficio pubblico | Fulvio | **poco** |
| 3 | **Nonna's Court** | La Nonna processa i delitti di cucina | 30 s, EN | il tribunale | Nonna, Fiamma | **poco** |
| 4 | **The Bill of...** | Un problema meschino di oggi in un momento enorme di ieri | 60 s, EN | ogni volta diverso | nessuno | tanto |
| 5 | **True Story, Italian Edition** | Una storia vera che sembra inventata | 90 s, EN | ogni volta diverso | il Narratore | tanto |
| 6 | **Yesterday's News** | Il telegiornale serio su notizie vecchie di secoli | 30 s, EN | lo studio e un inviato | Gualtiero, Renata | medio |
| 7 | **The Mouth of Truth** | Vero o falso con la mano nella bocca di pietra | 30 s, EN | la Bocca della Verità | la Bocca, Kelly, Brandon | **poco** |
| 8 | **Speak Italian Without Speaking** | Un gesto italiano per puntata | 30 s, EN | la scuola | Teresa, Kelly | medio |
| 9 | **The Elevator** | Due in ascensore parlano del tempo. Uno dei due è famoso | 30 s, EN | l'ascensore | Kevin | **poco** |
| 10 | **The Derby** | Due vicini litigano per una cosa minuscola | 30 s, EN | una via | cambiano | medio |

*Lavoro*: **poco** = si cambiano battute e ospite, le inquadrature restano. Medio = qualche inquadratura o oggetto nuovo.
Tanto = luoghi, costumi e regia da fare apposta.

## Il consiglio [PROPOSTA]

Partire con **quattro**, non con dieci. Troppe rubriche insieme non diventano mai un'abitudine.

1. **The Experts**: è la più nostra. Gli umarell esistono solo in Italia e si capiscono ovunque.
2. **Nonna's Court**: il cibo divide e fa scrivere commenti. La Nonna è già approvata ed è la più facile da ripetere.
3. **The Bill of...**: la formula è già collaudata coi due film su Cesare. È quella "da cinema".
4. **Sportello 4**: costa pochissimo e può vivere anche in italiano.

Tenute per dopo: *The Elevator* e *The Mouth of Truth*, che costano poco e servono nelle settimane piene.

**Una settimana tipo** (ipotesi, da provare):

| Giorno | Cosa |
|---|---|
| martedì | un comico da 30 s (Experts, Nonna's Court, Sportello 4 a rotazione) |
| giovedì | un altro comico da 30 s, di una rubrica diversa |
| domenica | uno lungo: *The Bill of...* da 60 s o *True Story* da 90 s |

**Come si decide chi resta.** Dopo tre puntate per rubrica si guardano tre numeri: quanti restano dopo i primi 3 secondi,
quanti lo riguardano, quanti lo mandano a un amico. La più debole si ferma e ne entra un'altra. È un metodo, non una
previsione: non sappiamo ancora quale funzionerà.

## Le regole di tutte

- **Hook** entro 1,5 s: si comincia con la battuta che apre il problema, mai con un saluto.
- **Inquadratura firma** e **suono firma** sempre uguali: sono il logo della rubrica.
- **Fatto vero** in ogni puntata storica, scritto nel copione alla voce `fatto`: che cosa è vero, che cosa è leggenda, che
  cosa è inventato. Buono anche per la descrizione o il primo commento.
- **Si prendono in giro le abitudini, mai le persone**: il turista è simpatico, l'impiegato pure.
- **Loop**: l'ultima immagine torna nella prima, se non rovina il finale (Giulio, 30/12: "Un film può anche finire senza loop"). Il test è in `STORYTELLING.md`, 5.
- Le battute si contano: 35-50 parole in 30 s. Se ce ne sono di più, si taglia.
- **Lo scheletro** è quello di `STORYTELLING.md`: ogni esempio ha già i suoi fili, si controllano con `python3 -m manifesto.storia <rubrica>`.
- Il colore della copertina lo sceglie il preset, diverso da quelle vicine.

---

## 1. The Experts (Gli umarell)
**Pilota:** `clip/esperti_pisa_prova.mp4`

**La promessa.** Ovunque in Italia si costruisca qualcosa, ci sono tre pensionati con le mani dietro la schiena che spiegano
come andrebbe fatto. Anche nel 1178.
**Perché può funzionare.** Tutti riconoscono chi commenta senza fare niente. E ogni monumento famoso è una puntata.

| Secondi | Che cosa succede |
|---|---|
| 0-2 | tre schiene in fila davanti al cantiere, la prima critica |
| 2-13 | il cantiere va avanti per secoli, loro restano gli stessi |
| 13-24 | oggi: chi passa ha un altro problema, loro hanno un'opinione |
| 24-30 | gliene combinano una. "Tocca a noi?" e si torna alle tre schiene |

**Inquadratura firma:** tre schiene viste da dietro. **Suono firma:** il martello, poi silenzio quando parlano.
**Cambia:** il monumento, gli anni, il guaio.
**Puntate:** Roma non fu fatta in un giorno ("Two days!") · la cupola di Firenze (vero: gara nel 1418, cupola finita nel
1436) · il Colosseo · il Duomo di Milano · l'Autostrada del Sole (vero: 1956-1964. "It's finished... *already?*") ·
la Cappella Sistina vista da sotto · Pompei ("Nice spot. Quiet.") · la Fontana di Trevi.
**Rischio:** ogni monumento in costruzione è un luogo da adattare. Pisa, Colosseo, Duomo e cantiere ci sono già.

## 2. Sportello 4
**Pilota:** `clip/sportello4_michelangelo_prova.mp4`

**La promessa.** Un personaggio enorme della storia si presenta allo sportello. Gli manca sempre un modulo.
**Perché può funzionare.** La fila allo sportello l'hanno fatta tutti. Il gioco si capisce anche senza conoscere la storia.

| Secondi | Che cosa succede |
|---|---|
| 0-2 | "Avanti il prossimo", timbro |
| 2-6 | l'ospite dice che cosa deve fare: l'impresa della sua vita |
| 6-17 | il modulo, la delega, l'altro sportello |
| 17-24 | l'altro sportello è chiuso, per colpa dell'impresa stessa |
| 24-30 | l'ospite si arrangia. "Avanti il prossimo" |

**Inquadratura firma:** Fulvio di fronte, dietro il banco. **Suono firma:** il timbro.
**Cambia:** l'ospite e la sua richiesta. **La regia resta quasi uguale**: nove battute sempre nello stesso ordine.
**Puntate:** Dante chiede la residenza a Firenze · Colombo ("Motivo del viaggio?" "India." "Qui risulta America.") ·
Garibaldi ("Che cosa ha fatto?" "L'Italia." "Ha lo scontrino?") · Volta e la pila ("Stilo o ministilo?") · Marconi senza
campo · Galileo ("Gira." "Chi?" "La Terra." "Anche lei, allo sportello 3.") · Romolo ("Suo fratello ha firmato?") ·
Babbo Natale, a dicembre.
**Rischio:** la burocrazia in inglese fa ridere meno. Conviene italiano, oppure due versioni con le stesse immagini.

## 3. Nonna's Court
**Esempio:** `modelli/rubriche/nonna_court.json`, *The Carbonara Case*

**La promessa.** La Nonna è il giudice. L'imputato ha fatto qualcosa di terribile a una ricetta.
**Perché può funzionare.** Sul cibo italiano tutti hanno un'opinione e la scrivono sotto. La Nonna fa paura ed è dolcissima.

| Secondi | Che cosa succede |
|---|---|
| 0-3 | l'accusa in una frase: "You put *cream.* In the carbonara." |
| 3-9 | la difesa di Fiamma: è in vacanza |
| 9-16 | il testimone, che è un ingrediente (qui la gallina) |
| 16-25 | la sentenza: "Thirty years. Of my *Sunday lunch.*" "That's it?" "With *seconds.*" |
| 25-30 | si gira verso di noi: "And *you.* What do you put in it?" |

**Inquadratura firma:** il banco del giudice dal basso. **Suono firma:** il timbro della sentenza.
**Puntate:** il cappuccino dopo cena · gli spaghetti spezzati (testimone: lo spaghetto) · il ketchup sulla pasta · l'ananas
sulla pizza (vero: la pizza "Hawaiian" è nata in Canada, quindi "no jurisdiction") · la pasta scolata sotto l'acqua fredda ·
il parmigiano sul pesce · "I'm not hungry" · la Nonna accusata da un'altra nonna.
**Rischio:** la ricetta "vera" è più recente di quanto si creda (la prima carbonara stampata in Italia, nel 1954, aveva il
gruviera). La Nonna non deve mai dire "da secoli". Detto nei commenti, è un ottimo secondo giro.

## 4. The Bill of...
**Esempio:** `modelli/rubriche/bill_of.json`, *The Bill of Florence*

**La promessa.** Che cosa sarebbe successo se il momento più grande della storia avesse avuto un cliente come il tuo.
**Perché può funzionare.** È la formula di *The Bill of Rome*, il film che finora è piaciuto di più.

| Secondi | Che cosa succede |
|---|---|
| 0-3 | l'opera è perfetta. "...*Almost.*" |
| 3-20 | la richiesta meschina, detta con educazione |
| 20-32 | il trucco: Michelangelo finge di correggere il naso |
| 32-50 | il cliente è felice e ne chiede un'altra |
| 50-60 | "That one you *pay.*" |

**Inquadratura firma:** i due di fronte, l'opera si vede solo nei loro occhi. **Suono firma:** il trombone sul "quasi".
**Puntate:** Venezia (Marco Polo e la nota spese di 24 anni) · Napoli (Esposito e la regina che vuole l'ananas) · Milano
(Leonardo e i tempi dell'Ultima Cena) · Genova (Colombo e il preventivo per le Indie) · Pompei (l'agente immobiliare: "Mountain
view") · Vinci (il volo di prova) · Torino (Volta e la garanzia) · Siena (il Palio e l'assicurazione).
**Rischio:** è la più bella e la più cara. Una ogni due settimane è realistica.

## 5. True Story, Italian Edition
**Esempio:** `modelli/rubriche/true_story.json`, *The Island That Lasted Six Months*

**La promessa.** È successo davvero. Raccontato come al cinema.
**Perché può funzionare.** Chi arriva in fondo ha qualcosa da raccontare a cena. È la rubrica che si salva e si manda.

| Secondi | Che cosa succede |
|---|---|
| 0-4 | il fatto impossibile, subito: "the sea near Sicily started to *boil*" |
| 4-50 | tre complicazioni, ognuna più assurda |
| 50-70 | il ribaltamento: l'isola se ne va |
| 70-90 | la coda che non ti aspetti, e una porta aperta |

**Inquadratura firma:** una figura di spalle davanti a una cosa enorme. **Suono firma:** la voce sola, prima della musica.
**Puntate, tutte da ricontrollare prima di scrivere:** la guerra della secchia (Modena e Bologna, 1325: il secchio fu
probabilmente un trofeo, non la causa) · la tomba vuota di Dante (i frati nascosero le ossa, ritrovate nel 1865) · il
Sinodo del cadavere (897) · il corpo di san Marco portato via da Alessandria · la fuga di Casanova dai Piombi · Caravaggio
e il piatto di carciofi · l'uomo che rubò la Gioconda (**già fatta**, è il modello).
**Rischio:** un errore di storia rovina la fiducia. Servono due fonti per ogni fatto.

## 6. Yesterday's News
**Esempio:** `modelli/rubriche/yesterday_news.json`, *The Portrait*

**La promessa.** Il telegiornale serissimo, con secoli di ritardo.
**Perché può funzionare.** Il tono da notiziario si riconosce subito, e il contrasto fa il resto.

Struttura: il titolo in studio (0-6 s) · l'inviata e la vittima (6-16) · il responsabile non si scusa (16-21) · lo studio
senza parole, poi "And now, *yesterday*" (21-30).
**Inquadratura firma:** Gualtiero al banco. **Suono firma:** la sigla, uguale sempre.
**Puntate:** la Gioconda mai consegnata · incendio a Roma, "l'imperatore è molto dispiaciuto e ha un progetto" · la Torre
pende, "è un problema di prospettiva" · Colombo ritrova le Indie nel posto sbagliato · neve sulle Alpi con elefanti · un
frate inventa gli occhiali, "crollano le vendite dei bastoni" · Marco Polo torna dopo 24 anni, la cena è fredda · meteo di
Pompei.
**Rischio:** tragedie vere (Pompei, l'incendio): si ride dell'annunciatore, mai delle vittime.

## 7. The Mouth of Truth
**Esempio:** `modelli/rubriche/mouth_of_truth.json`, *Three Italian Laws*

**La promessa.** Tre cose incredibili sull'Italia. Una è falsa. Tu che cosa dici?
**Perché può funzionare.** È un gioco: chi guarda risponde prima della Bocca, e se sbaglia riguarda.

Struttura: la regola "Lie to me, and I *bite*" (0-3) · prima frase, attesa, *True* (3-11) · seconda, *True* (11-17) ·
la terza la dice Brandon, molto sicuro (17-24) · il morso (24-30).
**Inquadratura firma:** la faccia di pietra di fronte, i due ai lati. **Suono firma:** il ticchettio, poi il responso.
**Puntate:** leggi strane · cibo · animali famosi · invenzioni (gli occhiali: Pisa o Firenze, verso il 1290) · Roma (13
obelischi antichi, più di ogni altra città) · Venezia · parole che gli stranieri credono italiane · la puntata in cui a
mentire è la guida, Virgilio.
**Rischio:** ogni "vero" deve esserlo davvero oggi. Le ordinanze cambiano: ricontrollare.

## 8. Speak Italian Without Speaking
**Esempio:** `modelli/rubriche/hands.json`, *What Do You Want?*

**La promessa.** Impari un gesto in 30 secondi, e lo rifai.
**Perché può funzionare.** Si prova davanti al telefono. È l'unica rubrica che insegna qualcosa da usare subito.

Struttura: "*Close* your mouth" (0-3) · il gesto giusto (3-6) · Kelly lo sbaglia (6-11) · lento e veloce, due significati
(11-20) · la variante proibita (20-26) · i compiti (26-30).
**Inquadratura firma:** Teresa e la lavagna. **Suono firma:** la campanella.
**Puntate:** che vuoi · non me ne importa (la mano sotto il mento) · buono (il dito sulla guancia) · è furbo (l'occhio) ·
andiamo · che noia · se l'intendono · le due mani insieme, "ti prego".
**Rischio:** i gesti cambiano da una città all'altra. **Giulio li deve approvare uno a uno**: qui un errore si nota subito.
Le mani del motore hanno tutte le dita, ma vanno guardate da vicino.

## 9. The Elevator
**Esempio:** `modelli/rubriche/elevator.json`, *Dante*

**La promessa.** Le chiacchiere da ascensore, con qualcuno che non dovrebbe esserci.
**Perché può funzionare.** Poche parole, tanto silenzio, un solo posto. Le porte che si chiudono fanno il loop da sole.

Struttura: si aprono le porte (0-1) · "Which *floor?*" "*Down.*" (1-6) · l'imbarazzo (6-16) · la battuta che rivela chi è
(16-20) · Kevin da solo, le porte si chiudono (20-30).
**Inquadratura firma:** i due di fronte, la porta fa da sipario. **Suono firma:** il campanello del piano.
**Puntate:** Dante · Galileo che lascia cadere le chiavi, e un'altra cosa più leggera · la Nonna con la spesa ("You're *thin*") ·
Casanova e il marito · Colombo che schiaccia il piano sbagliato · Michelangelo che guarda il soffitto · Nerone ("Is it hot,
or is it *me?*") · la Befana e Babbo Natale, zitti.
**Rischio:** va giocata sui tempi. Se si riempie di parole, muore.

## 10. The Derby
**Esempio:** `modelli/rubriche/derby.json`, *Arancino or Arancina?*

**La promessa.** In Italia si può litigare per una vocale.
**Perché può funzionare.** Ognuno sta da una parte, e lo scrive.

Struttura: la parola sbagliata (0-4) · le due ragioni, tutte e due belle (4-17) · si passa ai principi (17-24) · un terzo
ha mangiato la prova (24-30).
**Inquadratura firma:** i due faccia a faccia, la cosa in mezzo. **Suono firma:** le spade sulla parola sbagliata.
**Puntate:** arancino e arancina (vero: Catania e Palermo) · focaccia di Genova e di Recco · tortellini, Bologna e Modena ·
spritz, Venezia e Padova · panettone e pandoro · pizza alta e pizza bassa · bacio, uno o due? · mare e montagna.
**Rischio:** si litiga sulle cose, mai sulle città o sulla gente. Le due parti devono avere ragione tutte e due.

---

## Tenute da parte
- **Radio notte**: una voce, una città che dorme, storie calme. Per gli orizzontali da 5-10 minuti, che in Manifesto
  **non abbiamo ancora mai provato**.
- **Una regione in un minuto**: le vie di 14 regioni ci sono già.
- **Il quiz di Gualtiero** e **il meteo della Nonna** (l'oracolo sono le ginocchia): gli studi ci sono già.

## Come si fa una puntata nuova
```bash
python3 -m manifesto.rubrica                               # l'elenco
python3 -m manifesto.rubrica nuova elevator lift_galileo   # copia l'esempio: regie/lift_galileo_copione.json
```
1. Nel copione si cambiano `titolo`, `cartello`, `chi`, `battute`, `fatto`. Luogo, luce, musica e inquadrature firma restano.
   I tempi seguono le battute ("08-0.12" = poco prima della battuta 08): se cambia il numero delle battute, vanno ritoccati.
2. Ok di Giulio alle battute.
3. Voci, montaggio, prova: la strada è quella di `GUIDA.md`, uguale per tutti i film.
4. `python3 -m manifesto.rubrica controlla` dice se i modelli sono ancora sani (tempi, suoni, cambi di scena).

Per *The Experts* e *Sportello 4* si parte dal pilota: `nuova` copia anche la regia fatta a mano (`regie/<film>_regia.py`).

## Fatti: da dove vengono
Controllati su Wikipedia in inglese il 29-30/12/2026 (voci: Leaning Tower of Pisa, David, Graham Island, Mona Lisa,
Carbonara, Falciano del Massico, List of obelisks in Rome, Glasses, Arancini, Autostrada A1, Florence Cathedral, War of the
Bucket, Tomb of Dante, Cadaver Synod). È **una fonte sola**: prima di un film vero serve la seconda.
Il naso del David lo racconta Vasari e può essere una leggenda. Tutto quello che non è in questo elenco (per esempio la nascita
canadese della pizza con l'ananas, i nomi delle specialità contese) va controllato quando si scrive la puntata.
