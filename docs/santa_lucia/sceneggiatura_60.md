# Santa Lucia: sceneggiatura v3 (60 s, voce + parole chiave, 120 BPM)

**Formato:** voce femminile narrante (Piper, stile "calda") + **cartelli brevi con le sole parole chiave** +
chiptune natalizia sotto (si abbassa quando parla la voce). Testo della voce in `tools/santa_lucia_testo.py`.
Voce misurata: **49 s di parlato su 60** → restano 11 s per gag, switch 3D e respiri.

**Regola anti-noia:** ogni 4-7 s cambia luogo o succede qualcosa di buffo. Lucia **non arriva mai due volte
nello stesso modo** (porta, tetto, nave, cassa, nuvola, pattini, asinello).

**Tormentone:** l'**asinello** è nascosto in ogni scena (dietro una colonna, sulla barca, sulla gondola,
con le candele sulle orecchie...). Nel finale diventa protagonista. Fa rivedere il video ("dov'è l'asinello?").

## Scaletta

| # | Tempo | Voce (letta) | Cartello (parole chiave) | Cosa si vede / come entra Lucia | HUD / banner |
|---|---|---|---|---|---|
| 1 | 0-7 | "Al Nord, in tante città, i regali non li porta Babbo Natale: li porta lei. E se la spii... cenere negli occhi!" | Regali? *Non* Babbo Natale... / *cenere negli occhi*! | **Borgo innevato.** Babbo Natale perplesso. Si apre la porta di una stanza accesa: **Lucia esce dalla porta** (già fatto). Switch 3D, lancia la cenere: il bambino alla finestra si addormenta, "z". | NORD ITALIA · 2026 |
| 2 | 7-14 | "È Santa Lucia, ragazza di Siracusa di millesettecento anni fa. Il suo nome? Da lux: luce." | *Santa Lucia* di Siracusa / LUX = *luce* | **◄◄ REWIND** (contatore 2026 → 304). Siracusa di giorno, case bianche e mare. **Lucia salta fuori da dietro una casa e si siede sul tetto**, gambe a penzoloni. Su "luce" si accende l'aureola e la scena si illumina. | SIRACUSA · 304 |
| 3 | 14-18,5 | "Regalò tutto ai poveri. E il fidanzato, offeso, la denunciò." | Tutto ai *poveri* / il fidanzato la *denuncia* | **Salta giù dal tetto**, lancia monete a due poveri (piccoli). Il fidanzato (piccolo) la indica arrabbiato, "!". | |
| 4 | 18,5-24 | "Dice la leggenda: mille uomini e mille buoi non la spostarono. E il fuoco non la toccava." | *Mille buoi* non la spostano / il *fuoco* non la tocca | Soldatini e buoi tirano una corda legata a lei: **braccia incrociate, occhi chiusi, non si muove**. Switch 3D sulla tenuta. Fiammelle a pixel attorno: lei brilla, niente. (Niente violenza.) | |
| 5 | 24-29,5 | "È la santa della vista: ecco gli occhi sul piatto. Il suo giorno? Il tredici dicembre." | La santa della *vista* / *13 dicembre* | Alza il piattino: **gli occhi sbattono e guardano noi** (gag). Il cielo si fa scuro, resta l'aureola accesa. Timbro "13 DIC". | 13 DIC |
| 6 | 30-34 | "Da qui il detto: Santa Lucia, il giorno più corto che ci sia!" | Il giorno *più corto* / che ci sia | Lucia su una collina **tira giù il sole con una corda**: tramonto lampo, si accendono le stelle. | |
| 7 | 34-38 | "E in Sicilia, quel giorno, niente pane: si mangiano cuccìa e arancine!" | Niente pane: / *cuccìa* e *arancine*! | Porto di Palermo, arriva la nave del grano: **Lucia spunta dai sacchi di grano** e fa la giocoliera con tre arancine. L'asinello mangia la cuccìa. | PALERMO |
| 8 | 38-44,5 | "Ma il bello viene dopo: il suo corpo finisce a Costantinopoli... e nel milleduecentoquattro lo rubano i Veneziani!" | 1039: *Costantinopoli* / 1204: lo rubano i *Veneziani* | **Mappa del Mediterraneo** a pixel: Lucia viaggia sulla barca Siracusa → Costantinopoli, poi una nave veneziana la "ruba" e corre a Venezia. Contatore 1039 → 1204. | MAPPA · 1039 → 1204 |
| 9 | 44,5-49 | "Ecco perché la stazione di Venezia si chiama Santa Lucia." | Stazione *Venezia Santa Lucia* | **Lucia esce da una cassa sulla gondola**, salta sui pali (già fatto), switch 3D davanti alla stazione col vetro azzurro. | VENEZIA · SANTA LUCIA FS · 1861 |
| 10 | 49-52,5 | "Anche Dante la mette nella Divina Commedia: è lei che corre ad aiutarlo." | *Dante* / Divina Commedia | **Salto da un paesaggio all'altro:** Lucia salta fuori dall'inquadratura e atterra **su una nuvola** nel cielo stellato. Dante piccolo dorme su una roccia: lei lo solleva in alto. | DIVINA COMMEDIA |
| 11 | 52,5-56 | "In Svezia le ragazze si vestono come lei, con le candele in testa." | *Svezia*: corona di *candele* | Notte nordica, casette rosse, ghiaccio. Una fila di ragazze con le candele. **Lucia arriva camminando su un filo di lucine** tra due case, salta sul ghiaccio e pattina, con la corona di candele. L'asinello ha le candele sulle orecchie. | SVEZIA |
| 12 | 56-60 | "Stanotte lasciale carote e fieno per l'asinello... e non spiarla!" | *Carote* e *fieno* per l'asinello / e *non spiarla*! | Ritorno al **borgo**: **Lucia arriva in groppa all'asinello**, che mangia carote e fieno davanti alla porta. Lei si gira verso il bambino ("non spiarla!"), rientra nella porta che si chiude → **loop** sul fotogramma 0. | NORD ITALIA · 2026 |

## Ingressi di Lucia (mai uguali)
porta della stanza accesa → salto da dietro una casa fino al tetto → salto giù dal tetto → spunta dai sacchi di
grano → sulla barca sulla mappa → esce da una cassa sulla gondola → salto fuori campo e atterraggio su una nuvola →
camminata su un filo di lucine e pattini → in groppa all'asinello.

## Passaggi tra i luoghi
REWIND (borgo → Siracusa) · salto fuori campo · tramonto lampo (sole) · mappa animata (viaggio) · whip verso
Venezia · salto su una nuvola (Dante) · ritorno al borgo con la porta che si chiude (loop).

## Se 60 s risultano lunghi: due video da 30 s
Il taglio naturale è a **29,5 s** (fine del "13 dicembre"). La seconda parte ha bisogno di una frase d'apertura
nuova (es. "Santa Lucia, parte 2: il corpo rubato!"). Si decide dopo aver visto il montaggio completo.

## Da costruire (a pezzi, un file per luogo)
- Personaggi nuovi (stampo chibi, **più piccoli di Lucia**, scala 1,5): **asinello**, 2 poveri, fidanzato,
  soldatini, Dante (piccolo, mantello rosso e corona d'alloro, stile generico), ragazze svedesi; buoi piccoli.
- Luoghi 3D: Siracusa (case bianche, mare, rovine), collina col sole, porto di Palermo, cielo con nuvola, Svezia.
  Già fatti: borgo, Venezia.
- Grafica: mappa del Mediterraneo a pixel, REWIND, timbro "13 DIC".
- Musica: chiptune natalizia originale da 60 s (campanelle, basso, melodia), con la voce sopra.

## Controlli prima di pubblicare
- ⚠️ "Gli occhi sul piatto" è una leggenda medievale: la voce dice "ecco gli occhi sul piatto", senza raccontarla come storia vera.
- ⚠️ Tolto il furto del 1981 (date da ricontrollare): rientra solo se verificato.
- Niente oggetti o personaggi presi da giochi o film (Dante disegnato in modo generico).

## DA FARE (nota del 10/12, sera)
- FATTO (11/12): testo v4 piu' vivo in `tools/santa_lucia_testo.py` (la v3 resta come `BATTUTE_V3`). La tabella
  sopra mostra ancora la v3: fa fede il file. Ascolto: `python3 -m tools.santa_lucia_testo_prova` (circa 57 s).
- FATTO (11/12): stile voce `allegra` (C piu' svelta, espressiva, voce alzata del 5%).
- FATTO (11/12): pezzo 3 leggende + occhi (scene 4 e 5).
- Voce (11/12, proprietario): troppo veloce e scandisce male. Da rifare (piu' lenta, frasi spezzate, pause).
- Frase degli occhi da riscrivere (proprietario, 11/12): "protegge la vista" non si capisce.
- FATTO (11/12): pezzo 4 il sole tirato giu' col lazo (scena 6).
- FATTO (11/12): testo v5 (frasi complete) e voce `chiara`; durata parlata 76,5 s -> decidere: video ~85 s o 2 video.
- FATTO (11/12): pezzo 5 Palermo (scena 7).
- Prossimo pezzo: 6 mappa del viaggio (scena 8).
- IDEA del proprietario (11/12): all'inizio, sulla frase "Al Nord, i regali non li porta Babbo Natale...", MAPPA
  dell'Italia dall'alto con le citta' dove passa Santa Lucia (Bergamo, Brescia, Verona, Mantova, Cremona, Lodi,
  Udine...): Lucia salta da un punto all'altro (o solo X sulle citta'). Non aggiunge tempo: stessa frase della voce.
  La stessa mappa serve per il viaggio Siracusa -> Venezia.
