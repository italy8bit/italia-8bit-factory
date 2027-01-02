# Come si fa un video in Manifesto, passo per passo

Per chi lavora (Claude) in una sessione normale: si parte dai pezzi pronti e si scrive **un solo file**, il copione. Niente codice nuovo se non
manca davvero qualcosa. I nomi da usare stanno in **`NOMI.md`**. Le regole di stile in `SCHEDA.md`, i personaggi in `CAST.md`.
Ricorda: Manifesto è in prova, un video si pubblica solo se Giulio lo dice per quel video (il primo: "The Bill of Rome" 2, 28/12); dopo ogni passo segnato **[OK]** ci si ferma e si aspetta Giulio.

## I passi
| | Cosa | Comando | Si consegna |
|---|---|---|---|
| 0 | Che film è? | se è una rubrica: `python3 -m manifesto.rubrica nuova <rubrica> <film>` fa il copione di partenza (`RUBRICHE.md`) | |
| 1 | Idea e copione **[OK]** | si copia un modello da `modelli/` in `regie/<film>_copione.json` | le battute, nel messaggio |
| 2 | Primo montaggio, senza voce | `python3 -m manifesto.regista <film> --rifai` | niente, serve a noi |
| 3 | Controllo della regia | `python3 -m manifesto.verifica <film>` | niente |
| 4 | Voci | `voce_studio.py registra`, `giudica`, si scrive `"prova"` accanto alle battute, `prepara` | |
| 5 | Provino delle voci **[OK]** | `python3 -m manifesto.provino <film>` | MP4 da ascoltare |
| 6 | Regia vera | si ritocca `regie/<film>.json` (sotto), poi `--leggi` e `verifica` | |
| 7 | Schede di regia **[OK]** | `python3 -m manifesto.schede <film>` | PNG |
| 8 | Prova animata **[OK]** | `python3 -m manifesto.film <film> --prova` e `verifica <film> --video` | MP4 leggero |
| 9 | Render completo, solo se lo chiede Giulio | `python3 -m manifesto.film <film>` | MP4 |

Dopo il passo 4 il passo 2 si rifà: i tagli si agganciano alle voci vere. Attenzione: `--rifai` cancella i ritocchi fatti a mano, quindi si usa solo prima del passo 6.

## Il copione
```json
{"film": "nome", "titolo": "...", "lingua": "en", "durata": 30, "loop": true, "testi": "manifesto",
 "idea": "una frase", "fatto": "che cosa e' vero, con la fonte, e che cosa e' inventato",
 "attrice": {"campione": "fiamma.wav"}, "voci": {"nonna": {"campione": "nonna.wav"}},
 "scene": [{"da": 0, "a": 8, "luogo": "cucina", "luce": "giorno", "cartello": ["*NAPLES*", "1889"],
            "chi": {"fiamma": {"dove": "tavoloS"}, "nonna": {"dove": "tavoloD"}}}],
 "battute": [{"n": "01", "chi": "nonna", "testo": "You are *late.*", "regia": "cold, slow, quiet", "dopo": 0.6, "faccia": "scettica", "gesto": "fianchi"}],
 "suono": {"tono": "A", "tema": "casa", "musica": [{"umore": "furbo"}]}}
```
- Voci pronte: `fiamma.wav`, `nonna.wav`, `narratore.wav`, `zio.wav`, `bimbo.wav`. La pelle mediterranea si mette da sola.
- **I 72 della compagnia** hanno già volto, vestito e voce: basta `"chi": "carmela"`. Schede in `COMPAGNIA.pdf`, elenco in `COMPAGNIA.md`.
- `"vita": true` nella scena = la gente e gli animali di sfondo del luogo; `{"senza": ["turista1"]}` ne toglie qualcuno. `"set"` = le versioni del luogo (`LUOGHI.md`); dentro valgono anche i tempi della voce (`"morde": "07>+0.6"`).
- `chi` nella battuta è il nome della persona in scena. Se non è in scena, è un narratore: la voce resta fuori campo.
- `dopo` = secondi di pausa prima della battuta. Il silenzio prima di una battuta comica vale più della battuta: 0,5-0,9 s.
- `*parola*` = in Sun nei sottotitoli. Una per battuta. I sottotitoli si fanno da soli; `"scritta"` serve solo per i casi speciali.
- `"forte": true` = la battuta che chiude: la camera va sul viso. Al massimo due in un minuto.
- `"attore"` e `"vestito"` cambiano chi la interpreta: `"bruto": {"attore": "romano", "vestito": "toga", "dove": "destra"}`.

**Quanto si può dire:** circa 2,3 parole al secondo, pause comprese. 30 s = 55-65 parole, 60 s = 120-135.

## I tre generi
| | Storia | Narrazione | Sketch |
|---|---|---|---|
| Modello | `modelli/storia_copione.json` | `modelli/narrazione_copione.json` | `modelli/sketch_copione.json` |
| Chi parla | narratore fuori campo + una o due battute dei personaggi | una persona, guardando noi | due persone, frasi corte |
| Come comincia | il momento peggiore, non la data di nascita | una frase che sembra sbagliata | siamo già dentro il litigio |
| Inquadrature | dal lungo al primo piano; un dettaglio per scena | primo piano, guarda noi, pochi stacchi ma camera che si muove | campo, controcampo, di spalle; silenzio sul viso di chi ascolta |
| Musica | `roma` `epico` `tragico` `rinascimento`... | `racconto` `mistero` `meraviglia` | `furbo` `duello` `fuga`, e spenta prima della battuta |
| Come finisce | un fatto vero che sorprende | si torna alla prima frase, ora ha un altro senso | la frase che fa ricominciare tutto |

## La regia: `regie/<film>.json`
Ogni scena ha `inquadra`: un elenco di piani. I tempi si agganciano alla voce, così se una battuta cambia i tagli la seguono:
`"03"` quando comincia, `"03>"` quando finisce, `"03:peach"` quando dice quella parola, `"03-0.12"` un attimo prima (il taglio giusto sta quasi sempre lì).
```json
"inquadra": [{"da": 0, "piano": "totale", "chi": "tutti", "mossa": "avanti"},
             {"da": "02-0.12", "piano": "primo", "chi": "nonna", "dietro": "fiamma"},
             {"da": "02>+0.1", "piano": "primissimo", "chi": "fiamma", "mossa": "schianto"}],
"facce":  {"fiamma": [["02>", "colpevole"]]},  "azioni": {"nonna": [["02-0.2", "fianchi"]]},
"va":     {"nonna": [[0.2, 1.6, "tavoloD"]]},   "guarda": {"fiamma": [["03", "noi"]]},
"luce":   [[0, "giorno"], ["04>", "sera"]],     "solo": [["05", "05>", "fiamma"]]
```
Altri campi utili: `"cose"` (oggetti: `{"e": "gallina", "x": 1, "z": 0, "va": [[t, [x, y, z], "morbida"]]}`, oppure `"mano": ["bruto", "D"]`), `"tiene"` (`{"renata": [["D", "microfono", 0, 9]]}`),
`"presenti"` (`{"leo": [["10-0.8", 99]]}` = c'è solo da lì in poi), `"firma"` nel copione (le inquadrature fisse di una rubrica, in testa alla scena).
**Camera a mano:** `{"da": 0, "pos": [0, 1.5, 3.7], "guarda": [0, 1.5, 0], "fov": 40, "limiti": false}`. Per una regia lunga conviene uno script: `regie/_attrezzi.py`, esempi `sportello4_michelangelo_regia.py` e `esperti_pisa_regia.py`.

**Regole che funzionano sempre**
1. All'inizio di ogni luogo si vede dove siamo, anche solo per mezzo secondo.
2. Mai due piani uguali di fila sulla stessa persona: si cambia grandezza o persona.
3. Dopo la battuta si guarda **chi l'ha ricevuta**. È lì che si ride.
4. Più il momento è importante, più la camera è vicina. Il primissimo piano si usa una o due volte.
5. Una mossa per piano, e piano: `avanti` va bene quasi sempre. `schianto`, `frusta`, `vertigine` al massimo una volta l'una.
6. Un gesto per battuta, mai due. Se la faccia basta, niente gesto. Un gesto si fa una volta e poi ci si ferma (Giulio, 28/12: "solo come gesto non come animazione fissa"):
   chi tiene un oggetto usa `tieni` (braccio fermo) e, quando serve, `["03:parola", "tieni", {"scuoti": 1, "da": 1}]`; chi parla senza gesto scritto muove le mani da solo: con `"calmo": true` nella scena seguono la frase e non la sillaba (metterlo sempre); `racconta` smette di sfregare le mani con `{"per": 0.8, "da": 1}`.
7. In piedi vicini: segni `sinistra` e `destra`. Chi parla a noi: `"guarda": "noi"`.

### Alex in un film [PROPOSTA]
Nelle opzioni della scena (`opz`): `"ricco": 1` (Alex sfumato, scena disegnata a 540x960; testi e firma restano sulla solita griglia) e `"animato": 1` (lo sguardo parte dagli occhi, poi testa e busto; il pelo resta indietro e rimbalza). In `chi`: `"alex": {"dove": [...], "opzioni": {"ricco": 1}}`. Esempio completo: `regie/alex_giacca.json`.
Due trucchi del cinema, buoni per tutti:
- `"va": {"nonna": [["03-0.22", null, [0.44, 1.98, -136], {"taglio": true}]]}`: si sposta di colpo **sullo stacco**, dove non si vede, per avere dietro lo sfondo giusto. Il tempo deve essere lo stesso del piano nuovo.
- `"riempi": [["03-0.22", "03>", "alex", 0.5]]`: la luce morbida accanto alla camera per un viso in ombra (0,5 basta quasi sempre).

### Viaggio nel tempo (da oggi a una storia di ieri)
Tre pezzi pronti, l'esempio e' in `regie/bill_of_rome_2_regia.py`:
1. la camera si tuffa in qualcosa della scena di oggi (camino, finestra, libro): due piani con `pos`, il secondo con `"passa": 0.4, "come": "entra"`;
2. una scena di circa un secondo nel luogo `tempo` (tunnel di quadranti d'orologio): `"set": {"dura": 1.1, "cose": [["scooter", 0.6, 165, 0.8, {...}], ...]}` = oggetto, quando ci passa accanto, angolo, distanza dal centro. Gli oggetti vanno dal piu' recente al piu' antico; il contatore degli anni sono testi con `"secco": true`;
3. `"varco": {"dura": 0.27, "centro": [180, 322], "colore": "azzurro"}` su una scena: si apre a cerchio da quel punto mentre quella prima si avvita. Vale fra due scene qualsiasi.
Il suono e' `riavvolge` (`dura` = secondi fino all'arrivo) con un `colpo` all'arrivo. Una volta per film: se torna spesso non sorprende piu'.

## Il suono
Si scrive in `"suono"` (spiegazione completa in cima a `partitura.py`). Il banco tiene da solo voce > musica > effetti. Ambiente e passi si mettono da soli.
- Un film, **un tema**: lo stesso motivo cambia vestito con l'umore. Meglio 2 o 3 umori in 30 secondi che sei.
- `"zitto": [["06>", "07"]]` spegne la musica: usarlo prima della battuta migliore.
- Un colpo comico (`sbadabum`, `trombone`, `orchestra`) al massimo ogni 15 secondi.
- Per ascoltare: `python3 -m manifesto.umori furbo casa A 8`, `python3 -m manifesto.effetti spade`.
- Animali, mezzi, attrezzi, folla e altri ambienti stanno in `rumori.py` (elenco in `NOMI.md`). Riusciti meno: starnuto, trattore, auto che parte, applauso: solo di sfondo.

## Le voci
Serve lo studio (`bash manifesto/studio/installa.sh`, solo se si registra qualcosa di nuovo; circa 12 GB, 5 minuti). Il campione dice **chi** parla, la nota `regia` dice
**come**: scrivere emozioni e azioni ("small voice, caught, guilty"), non aggettivi vaghi ("good, natural"). Una o due parole sole escono male: in `"detto"` si scrive
una frase più lunga e se ne tiene un pezzo. In `giudica` contano `chiaro` (si capisce?) e `stessa` (è la stessa persona?); fra due prove buone vince la più viva. Se una voce deve avere paura (o rabbia, o pianto): `python manifesto/studio/emozione.py <prove>` dice che emozione si sente; una frase di slancio davanti (`"detto": "Hello? Hello? Police?..."`, poi si taglia con `togli`) scalda la recitazione; `"pausa": 0.45` lascia le esitazioni, che `prepara` altrimenti accorcia a 0,18 s.

## La copertina (thumbnail) [OK di Giulio, 28/12]
`python3 -m manifesto.copertina <nome>` legge `copertine/<nome>.json` e fa `png/copertine/<nome>.png` (1080x1920, circa 10 secondi). Un file sono sei righe (il colore lo sceglie il preset):
```json
{"schema": "solo", "cartellino": "ROME, 44 B.C.", "titolo": ["WHO", "*PAID?*"], "chi": "cesare", "faccia": "colpevole", "gesto": "boh"}
```
- **Sempre uguali:** raggi di un solo colore, personaggio a colori pieni col bordo avorio, scritta gigante avorio e gialla con lo spessore, cartellino giallo, targhetta `@8BITITALY` con la bandierina.
- **Cambiano:** `schema` (`solo` un viso, `duello` due visi e due colori, `cosa` chi tiene un oggetto), colore dello sfondo, titolo, faccia, gesto. Nomi di attori, facce e gesti in `NOMI.md`.
- **Titolo:** due righe, al massimo 4 parole, mai la risposta: una domanda o una promessa. La parola che conta in giallo (`*cosi'*`).
- **Faccia:** una emozione sola e forte. La testa si mette da sola sotto la scritta; `"copre"` dice di quanti pixel la copre.
- **Ritaglio:** le griglie di Instagram e TikTok mostrano solo il centro 3:4. Scritta, viso e cartellino ci stanno dentro da soli: non spostarli piu' in alto.
- Il cartellino dice dove e quando, o la regola del gioco: mai piu' di 20 lettere.
- **Colore dello sfondo: cambia a ogni video** (Giulio, 28/12: "Cosi' da non avere un feed monoscromatico"). Cinque colori della palette in giro fisso: rosso, azzurro, giallo, verde, notte. Senza `"tinta"` nel file il preset prende quello che nel profilo manca da piu' tempo; per sceglierlo a mano si scrive `"tinta": "verde"`.
- **Quando Giulio approva una copertina** si aggiunge il suo nome in fondo a `copertine/feed.json` e si scrive la tinta nel suo file, poi `python3 -m manifesto.copertina --feed`: disegna la griglia del profilo e avvisa se due vicine hanno lo stesso colore.

## Prima di consegnare
1. `python3 -m manifesto.verifica <film> --video`: nessun `BLOCCA`; ogni `GUARDA` va guardato davvero.
2. Il foglio di contatto `clip/<film>_prova_contatto.png`: visi coperti, persone di spalle, scene troppo simili.
3. `python3 -m manifesto.controllo` se si è toccato il motore: i film finiti devono restare identici.
4. Commit (`PROVA`, `IN REVISIONE`, `APPROVATO`) e push. Nel messaggio a Giulio: il file, che cosa guardare, **le criticità vere**, una domanda sola.

## Archiviare un video finito
Sempre in `archive/manifesto/<film>/`, mai insieme a quelli della V3. Prima riga del LEGGIMI: `MOTORE: MANIFESTO (non V3)`, seconda: lo stato. Poi una riga in `archive/REGISTRO.md`.

## Per lavorare veloci
- `python3 -m manifesto.servizio accendi 3` tiene acceso il motore: le prove partono subito. `spegni` alla fine. Mai insieme alla registrazione delle voci: la memoria non basta per tutti e due.
- Tempi misurati con 3 processi: 30 secondi di film circa 4 minuti; 3 minuti di film circa 25. I film lunghi si disegnano a pezzi, non riempiono la memoria.
- Mentre un film si disegna, qualunque altra prova aspetta in coda.

## Se manca un pezzo
- Prima si guardano i fogli: `png/27_interni`, `28_esterni`, `29_vie`, `30_veicoli`, `31_animali`, `32_vestiti`, `33_oggetti` (si rifanno con `python3 -m manifesto.dispensa`).
- **Un oggetto**: `python3 -m manifesto.catalogo` per vedere se c'è già. Se no, una funzione in `js/elementi/`, col nome mai usato (`verifica` trova i doppioni).
- **Un luogo**: si copia `js/luoghi/bar.js` (un interno nuovo: `trattoria.js`; un esterno: `parco.js`) e si guarda con `python3 -m manifesto.luoghi <nome> --tutto --vita`. La prima riga del file è la descrizione che finisce in `LUOGHI.md`. Poi `--collauda <nome>`.
- **Un personaggio della compagnia**: una voce in `js/compagnia.json`, poi `python3 -m manifesto.npc controlla` e `scheda <nome>`.
- **Un vestito**: una riga in `js/elementi/costumi.js`. **Una faccia**: una riga in `facce.js`. **Una musica**: una funzione in `umori.py`.
- Poi `python3 -m manifesto.nomi` aggiorna `NOMI.md` e `LUOGHI.md`. Quello che c'è oggi è approvato (30/12/2026, tranne Alex in 3D); ogni volto, voce, luogo o vestito aggiunto dopo è **[PROPOSTA]** finché Giulio non lo approva.
