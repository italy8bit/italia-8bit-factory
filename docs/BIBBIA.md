# 8BIT ITALY: MASTER PROMPT / PROJECT BIBLE

**Versione 1.4, 12 dicembre 2026 (1.2 chiusa il 10/12, più le eccezioni "Made in Italy" dell'11/12 e "Who is Alex Donghi?" del 12/12, approvate da Giulio).** Base: bozza di Giulio (dicembre 2026) e sue
decisioni del 10/12/2026. Le modifiche future si fanno solo con il suo ok e aggiornano il numero di versione.

Questo documento è la specifica operativa centrale del progetto 8BIT ITALY. La chat Claude e Claude Code lo trattano
come fonte di verità
per struttura, direzione creativa, pipeline, workflow, controlli qualità e regole del progetto. In caso di conflitto
prevale questo documento, salvo modifiche esplicite approvate dal proprietario (Giulio).

Le parti segnate **[PROPOSTA]** non sono ancora regole: aspettano l'ok di Giulio.

### Come si usa: chat e Code
1. **Giulio** chiede alla **chat Claude** un video: argomento, durata, lingua, formato (e IMPACT MODE se lo vuole).
2. **La chat** scrive il **prompt video** seguendo questa Bibbia e il modello della sezione 18: concept, fatti
   verificati con le fonti, testo, Dopamine Loop, scene con tempi, camera, ambienti, Alex, grafica, audio, loop.
   La chat non produce immagini: descrive.
3. **Claude Code** riceve il prompt video, lo confronta con la Bibbia (segnala cosa manca o cosa la contraddice) e
   realizza il video con il workflow della sezione 10: storyboard, proof render, ok di Giulio, render completo, QA.

### Storico delle versioni
| Versione | Data | Cosa cambia |
|---|---|---|
| 1.0 | dicembre 2026 | Bozza di Giulio. |
| 1.1 | 10/12/2026 (mattina) | Numerazione sistemata. Loop obbligatorio in tutti i verticali brevi; IMPACT MODE solo nei verticali brevi con Alex, solo se richiesto in fase di scrittura (al massimo 1 per video), con la scritta nel font dei titoli. Eccezione: il video di Santa Lucia segue le regole con cui è stato iniziato. Gesti di Alex liberi. Tono: si prendono in giro le abitudini, non le persone. Alex 2.5D: bozza in `docs/ALEX_2_5D.md`; esperimento del lupo 3D chiuso. Aggiunti: gerarchia dei documenti, glossario, colori di Alex, grafica (sottotitoli, HUD, firma, titoli), formato 16:9 a 640x360 x3, metrica audio (LUFS), regole git per le sessioni, mappa del repository e registro degli approvati. |
| 1.2 | 10/12/2026 | Bibbia chiusa. Alex 2.5D approvato (2.12) con la regola della profondità: ciò che nel mondo 3D è più vicino alla camera passa davanti ad Alex, mai sul muso. Palette V3 fissa per tutto il video. Registro degli approvati confermato. Aggiunti il flusso chat -> prompt video -> Code e il modello del prompt video (sezione 18). |
| 1.6 | 16/12/2026 | **Cerchio parlante** diventa regola di tutti i video (5.4.1): quando chi parla non si vede, cerchio col personaggio e fumetto, al posto dei sottotitoli, dentro il riquadro centrale staccato dai bordi, mai sopra Alex; se va in alto, il titoletto si toglie. |
| 1.5 | 16/12/2026 | Eccezioni del solo video "Columbus" v2: 97 s, Spicchio solo in mare, cerchio del personaggio con fumetto al posto dei sottotitoli quando chi parla non si vede. |
| 1.4 | 12/12/2026 | Eccezioni del solo video "Who is Alex Donghi?" (sotto, dopo Santa Lucia): "mamma mia" ammesso, battuta su "French" ammessa, parolaccia intera in audio e con asterischi veri nelle scritte. |
| 1.3 | 11/12/2026 | Eccezione "Made in Italy" (3.8 e 13.2): loghi reali dei marchi ammessi solo nel formato "Made in Italy", solo su un livello grafico separato sopra la scena, mai nell'ambiente 3D; non ridisegnati né deformati; fuori dalla palette fissa; fonte di ogni file in `docs/fonti/made_in_italy.md`; Giulio li controlla prima del proof. |

### Gerarchia dei documenti
1. **Questa Bibbia** (`docs/BIBBIA.md`): vince su tutto.
2. **Schede di dettaglio**, che la Bibbia richiama: `docs/ALEX_BIBBIA.md` (Alex), `docs/NPC_BIBBIA.md` (NPC),
   `docs/ALEX_2_5D.md` (Alex 2.5D, approvata).
3. **`CLAUDE.md`**: le regole operative per Claude Code, allineate alla Bibbia (riassunto + comandi).
4. **`docs/MAPPA.md`** (dove sta ogni cosa) e **`docs/APPROVATI.md`** (registro degli asset approvati).
5. **`docs/NOTE_TECNICHE.md`**: dettagli tecnici e storia delle prove.
6. **Archivio storico**: `docs/master/` (prompt master v3-v7, MASTER VISUAL PROMPT in inglese). Hanno **meno autorità**
   di questa Bibbia: si consultano come riferimento, non come regole.

### Eccezione: video di Santa Lucia
Il video di Santa Lucia (in lavorazione con Andrea) si finisce come è stato iniziato, con le sue regole
(`docs/archivio/CLAUDE_fino_al_2026-12-10.md`, sezione "VIDEO SANTA LUCIA"). Tutti i video successivi seguono questa Bibbia.

### Eccezione: video "Who is Alex Donghi?" (approvata da Giulio il 12/12/2026)
Solo per questo video (storyboard: `videos/who_is_alex_storyboard.md`), in deroga a 1.4 e 2.2:
1. "Mamma mia" è ammesso (scena 2).
2. La battuta su "French" è ammessa (scena 5).
3. La parolaccia resta: in audio si sente intera, senza bip; nelle scritte (sottotitolo e titolo) è "f***", con gli
   asterischi mostrati come caratteri (nel testo dell'HUD si scrive `∗`, perché `*parola*` è il colore accento, 5.4).
4. Durata 28,0 s invece di 30 (Giulio, 13/12: "se sfori o sei meno di 30 s va benissimo"): 14 battute a 120 BPM.
5. **Due IMPACT MODE** invece di uno (Giulio, 13/12, con reference): "WHO AM I?" in primissimo piano (1,84-2,8 s) e
   le etichette FOOD/HISTORY/CULTURE/STATS al bar (18,5-21,2 s). Nella prima scritta "AM" è rossa (reference).
6. Scritte grandi sul video (livello grafico separato, font ARCADE con contorno): "ALEX DONGHI", "FOOD", "FOOTBALL",
   "MUM", sopra la testa di Alex, mai sul muso.
Tutti gli altri video seguono le regole normali.

### Eccezione: video "Columbus" v2 (approvata da Giulio il 15-16/12/2026)
Solo per questo video (storyboard: `docs/scripts/columbus_v2_storyboard.md`), in deroga a 5.4 e alla durata fissa:
1. Durata 97 s (Giulio: "puoi sforare"); 95 s dopo la riscrittura della scena 1 (17/12, da confermare col proof).
2. Spicchio (la fetta di pizza del video della pizza, `characters/spicchio.py`) è in scena solo in mare (apertura e
   chiusura), sempre dietro Alex, più piccolo, mai sul suo muso.
3. Il cerchio parlante è nato qui; dalla v1.6 è regola di tutti i video (5.4.1).

## 5.3 Safe area
| Formato | In alto (15%) libero | In basso (20%) per sottotitoli e firma |
|---|---|---|
| Verticale, nativo 360x640 | y < 96 | y > 512 |
| Orizzontale, nativo 640x360 | y < 54 | y > 288 |

`@8bititaly` in basso a sinistra; niente collisioni tra firma, sottotitoli e controlli delle piattaforme; l'azione
importante resta leggibile anche su schermi piccoli.

## 5.4 Grafica: sottotitoli, HUD, firma, titoli (estratti dal codice V3, `engine/gfx/hud_v2.py`)
Sempre su un livello separato sopra la scena, mai dentro gli ambienti. Misure in pixel nativi 360x640.
- **Font del testo:** SANS 5x7 pixel con accenti (`engine/gfx/font.py`); testo `#ECF4F8` con ombra di 1 px `#080E1A`.
  Le parole tra `*asterischi*` diventano color accento `#F4AA3C`.
- **Sottotitoli:** centrati, riquadro blu notte `#101A2E` con bordo `#6EC8E0`, a y = 86% dell'altezza (circa 550),
  sopra la firma. Sempre presenti, anche quando non c'è voce, tranne quando c'è il cerchio parlante (5.4.1).
- **Firma:** `@8bititaly` a x = 12, y = altezza - 18 (circa 622).
- **Didascalia del luogo:** in alto a sinistra (y 76-92), si scrive lettera per lettera (es. "PIAZZA ITALIANA: LA FONTANA").
- **Etichette:** testo sottolineato con linea guida verso un punto 3D della scena; restano tra y 100 e il 78% dell'altezza.
- **Riquadro ZOOM xN** con barra di scala, in alto a destra (facoltativo).
- **Titoli:** font pixel ARCADE (`engine/gfx/arcade_font.py`): lettere molto bold, crema con bordo scuro e ombra
  marcata; numeri e parole chiave con gradiente giallo-arancio a bande.
- **Cerchio parlante:** vedi 5.4.1.
- Lo stile v1 (vecchio, 270x480) aveva un HUD in alto (velocità, barra, contatore LCD): **non** si usa nei video V3.

## 5.4.1 Cerchio parlante (approvato da Giulio il 16/12/2026)
Livello grafico separato, `engine/gfx/cerchio_parlante.py`. Si usa in **ogni scena parlata in cui chi parla non si
vede** (mappe, dettagli, altri personaggi in primo piano).
- **Forma:** cerchio bianco (raggio 48 px nativi) col busto di chi parla che muove la bocca a tempo con la voce e
  respira (1 px, un battito su e uno giù). Bordo 8-bit doppio: **blu per Alex**, **rosso per Spicchio**; per altri
  personaggi un colore loro, da approvare. Entra con un piccolo rimbalzo (2 fotogrammi).
- **Fumetto:** bianco col bordo del colore del cerchio, coda a gradini verso il cerchio, testo SANS scuro con le
  parole chiave in arancio. Contiene la frase che si sta dicendo.
- **Niente sottotitoli** mentre c'è il fumetto: il fumetto li sostituisce.
- **Posto:** dentro il riquadro indicato da Giulio (circa x 50-310, y 70-470 nativi), **staccato dai bordi**: i social
  a volte tagliano i lati e la parte alta. Quattro posti: in basso a sinistra/destra (centro y 412) e in alto a
  sinistra/destra (centro y 122), centro a 102 px dal bordo. Ordine di scelta: basso sinistra, basso destra, alto
  sinistra, alto destra. Vince il primo che, per tutta la battuta, **non tocca mai Alex** (né Spicchio o altri
  personaggi in scena); il posto resta fisso per tutta la battuta.
- **Il cerchio vince sul titoletto:** se va in alto, la didascalia e la parola grande (es. "DISCOVER?") di quel
  momento si tolgono.

## 5.5 Audio e musica
- Riferimento musicale: 120 BPM.
- Due modalità: (1) traccia muta, così Giulio aggiunge la musica nell'app; (2) chiptune originale generata in codice.
- **Da costruire:** 10 varianti musicali davvero diverse (note, composizione, struttura), con ID stabili; la traccia
  scelta e il seed si salvano nel progetto, così lo stesso render si può rifare identico. Oggi esiste un generatore
  (`engine/audio/synth.py`) e una canzone dedicata (`engine/audio/song_pizza30.py` nella storia di pizza30).
- Musica originale o con licenza compatibile. Mai copiare melodie o arrangiamenti.
- **Livelli (deciso il 10/12/2026):** loudness integrata **-14 LUFS ±1** (EBU R128) e **picco reale non sopra
  -1,5 dBTP**, misurati sull'MP4 finale. Il vecchio "RMS -15 dB" resta solo come informazione (sui nostri mix
  corrisponde a circa -14 LUFS: pizza30 misura -14,1 LUFS e -1,9 dBTP).
- **Gerarchia (decisa da Giulio l'11/12/2026, vale per tutti i video): VOCE > MUSICA > EFFETTI.** La voce si capisce
  sempre: mentre parla, la musica sta circa 17 dB sotto e gli effetti ancora più sotto. Senza voce la musica sta
  circa 9 dB sotto il livello della voce, gli effetti circa 14 dB sotto. Si misura sulle tracce separate (riferimento:
  `tools/video_made_in_italy.py`, `LIV`).

## 5.6 Voce
- Voce di Alex: in definizione da parte di Giulio (consegna prevista questa settimana).
- Strumenti di prova presenti: `tools/voice_kokoro.py`, `tools/wolf_voice.py`, `engine/tts.py`.
- Se la voce viene clonata da una persona reale, serve il suo consenso scritto (vedi 13.4).

------------------------------------------------------------------------

# 6. CONTENUTI E STORYTELLING

## 6.1 Formato editoriale
Formato di riferimento: **"How It Works"**, insieme a video brevi divertenti costruiti sul mondo V3 e su Alex.
I contenuti possono essere spiegazioni, storie, aneddoti, curiosità, storia, luoghi, tradizioni, meccanismi,
confronti, cultura e vita quotidiana. Il linguaggio visivo dipende dal contenuto, non da una formula fissa.

HOW IT WORKS: solido -> traslucido con etichette (pausa ferma 1,5 s) -> funzionamento -> di nuovo solido. Fatti solo da
fonti attendibili, 2 conferme per fatto, salvate in `docs/fonti/<argomento>.md` prima di fare la scena.

## 6.2 Dopamine Loop: struttura obbligatoria
1. **Hook / Attention:** immagine inattesa, domanda forte, situazione insolita, azione o battuta, dettaglio
   sorprendente. Niente introduzioni lente.
2. **Anticipation / Curiosity:** mistero, domande, tensione, indizi, informazioni rilasciate a poco a poco, escalation.
3. **Reward / Payoff:** rivelazione, battuta, informazione, trasformazione, soluzione, emozione. Chiaro e
   soddisfacente già alla prima visione.
4. **Investment / Open Loop:** nuova domanda, mistero successivo, personaggio ricorrente, episodio collegato, nuova
   prospettiva. Naturale, mai un cliffhanger artificiale.

## 6.3 Durata adattiva
La durata la sceglie Giulio. Claude Code riprogetta ritmo, densità, numero di scene e fasi in base alla durata: non
si allunga o accorcia lo stesso video.
- **30 s:** hook immediato, sviluppo concentrato, payoff rapido.
- **60 s:** più escalation, più indizi e sorprese.
- **90 s:** storia più sviluppata, più ambienti, più contesto.
- **5 min:** compatto, senza tempi morti. **10 min:** più livelli di spiegazione ed esempi. **15 min:** capitoli
  narrativi e approfondimento.

La somma delle scene coincide esattamente con la durata richiesta.

## 6.4 Storyboard obbligatorio
Ogni storyboard indica: durata totale; timing di ogni scena; funzione narrativa; tipo e movimento di camera; mappe o
grafiche; transizioni in entrata e in uscita; direzione artistica; azioni e reazioni di Alex; voce, dialoghi e pause;
musica ed effetti; payoff; open loop; per i verticali, raccordo tra ultimo e primo fotogramma; IMPACT MODE se
usato.

------------------------------------------------------------------------

# 7. REGIA E STORYTELLING VISIVO

## 7.1 Regia cinematografica
Non solo una camera che avanza lenta: dolly, pan, tilt, tracking, orbit, zoom, whip-pan, parallax, close-up,
macro/dettaglio, cambi di prospettiva, viste dall'alto, satellitari o top-down. Ogni movimento ha un motivo narrativo
o informativo.

## 7.2 Visualizzazioni esplicative
Mappe animate, infografiche, grafici, diagrammi, timeline, elenchi visuali, prima/dopo, viste esplose, schemi,
processi e meccanismi, mappe geografiche e storiche. Non forzare una scena cinematografica se una visualizzazione
spiega meglio.

## 7.3 Transizioni integrate
Le transizioni fanno parte del racconto (la camera entra in una mappa e diventa top-down; un oggetto diventa
infografica; un dettaglio introduce un nuovo ambiente; il movimento di Alex porta al cambio di scena). Niente
transizioni solo decorative.

## 7.4 Coerenza grafica
Mappe, diagrammi e infografiche usano l'estetica V3 (palette, pixel art, texture, luce, contorni, gerarchia visiva).
Mai stile da presentazione aziendale.

## 7.5 Anti-ripetizione
Evitare scene consecutive con la stessa composizione o lo stesso linguaggio visivo. La variazione ha sempre una
funzione.

------------------------------------------------------------------------

# 8. IMPACT MODE: ENFASI VISIVA UFFICIALE

IMPACT MODE è il trattamento grafico ufficiale e riconoscibile di 8BIT ITALY per enfatizzare una frase importante,
una battuta memorabile o una rivelazione. È un evento raro e intenzionale, non una transizione ricorrente.

## 8.1 Quando si usa
- **Solo se richiesto in fase di scrittura** (idea e script): Giulio lo chiede per quel video. Non va messo in ogni video
  e Claude Code non lo aggiunge di sua iniziativa (può solo proporlo).
- **Solo nei video verticali brevi** e **solo quando c'è Alex**.
- **Al massimo una volta per video.**
- Mai nel primo fotogramma, mai nell'ultimo; non apre e non chiude il video.
- Finisce e torna alla normale V3 prima della transizione finale del loop.

## 8.2 Sfondo: verde di riferimento
Trattamento monocromatico verde lime/oliva, saturo e ad alto contrasto, dall'immagine di riferimento di Giulio
(`reference/lupo_impact_ref.jpg`). Palette: verde ombra profonda `#1E3E06`; verde principale `#427308`; verde medio
`#7E9B17`; verde lime luminoso `#B2C946`; luce crema `#F9FACD`.

Caratteristiche: dominante verde intensa; forte separazione luci/ombre; dithering visibile; architettura e ambiente
riconoscibili ma subordinati; atmosfera da videogioco rétro. Il vecchio terracotta-corallo non è più lo standard.
Il verde si applica allo sfondo, **non ad Alex**.

## 8.3 Outline bianca di Alex
Alex resta in primo piano con i suoi colori. Una outline bianco/avorio (`#FBF6E2`) spessa, continua e stabile gira
attorno a tutta la silhouette: 3-4 px nativi (9-12 px nell'output), spessore costante, bordi netti, nessuna lacuna o
sfarfallio, segue orecchie, ciuffi, testa, corpo, braccia e zampe. Niente blur o glow al posto del contorno. Si ottiene
da una maschera della silhouette, senza cambiare design, colori o proporzioni di Alex.

## 8.4 Tipografia dietro Alex
Una scritta grande appare **dietro Alex**:
- disegnata in codice con il **font dei titoli** (ARCADE, `engine/gfx/arcade_font.py`), ingrandito quanto serve
  (quasi da poster): stessa famiglia dei titoli, niente font nuovi;
- da 1 a 3 parole incisive, color crema o giallo pallido, con bordo/ombra in verde scuro;
- Alex si sovrappone alla scritta; il volto non viene mai coperto; leggibile su telefono.

È l'**unica scritta ammessa "dentro" l'inquadratura**, ed è comunque un livello grafico separato. Rafforza la frase,
non la trascrive tutta.

## 8.5 Composizione a livelli
1. **Sfondo:** ambiente semplificato in verde. 2. **Tipografia:** parole giganti dietro Alex. 3. **Primo piano:** Alex
con i suoi colori e l'outline bianca. Il testo è parzialmente coperto dalla silhouette, così si vede la profondità.

## 8.6 Sequenza
Scena V3 normale -> la camera enfatizza Alex -> lo sfondo passa al verde -> compare la scritta -> compare l'outline ->
Alex dice la frase -> (facoltativo) piccolo push-in o gesto -> la scritta sparisce -> torna la V3 -> si prosegue.
Per un effetto comico immediato è ammesso un taglio netto al posto della transizione.

## 8.7 Nello storyboard (se usato)
Indicare: perché quel momento; timestamp di inizio e fine; frase; trasformazione dello sfondo; testo, dimensione e
posizione della scritta; posa e animazione di Alex; outline; effetti sonori; ritorno alla V3.

## 8.8 QA (se usato)
Al massimo una occorrenza; non nel primo né nell'ultimo fotogramma; ritorno alla V3 prima della chiusura; loop
integro; verde conforme; colori di Alex invariati; outline continua e senza flicker; scritta dietro Alex e leggibile;
volto non coperto.

Prova esistente: `tools/impact_frame.py` -> `output/impact_mode_frame.png` (fotogramma statico). Da aggiornare: oggi
usa un suo font "impatto"; secondo questa regola deve usare il font ARCADE.

------------------------------------------------------------------------

# 9. SEAMLESS LOOP

## 9.1 Quando è obbligatorio
**In tutti i video verticali brevi**, con o senza Alex, l'ultimo fotogramma si raccorda al primo senza stacco percepibile. È un requisito
bloccante, previsto già nello storyboard, non un effetto aggiunto alla fine.
Nei video orizzontali il loop non è richiesto.

## 9.2 Progettazione
Match cut; continuità del movimento; movimenti circolari; raccordi ambientali; transizioni narrative; oggetti e
personaggi che tornano in una posizione compatibile; continuità sonora quando possibile.

## 9.3 Equilibrio narrativo
Il payoff è completo alla prima visione. Il loop aggiunge fluidità o una seconda lettura, non rende incomprensibile
il finale.

## 9.4 Controllo QA del loop
Si verifica: differenza tra ultimo e primo fotogramma; posizione e orientamento degli oggetti; continuità dei
movimenti; luce; palette e composizione; salti temporali; continuità audio senza click.
Esito: `LOOP PASS` o `LOOP FAIL`. Un `LOOP FAIL` blocca la consegna: si trova il problema, si corregge, si ripete.

------------------------------------------------------------------------

# 10. WORKFLOW OPERATIVO OBBLIGATORIO

Il workflow è sequenziale. Non saltare fasi e non avviare il render completo prima dell'approvazione di Giulio.

1. **Idea e script (chat Claude).** Giulio dà argomento, durata, lingua (italiano o inglese) e formato. La chat
   sviluppa il concept, verifica i fatti con fonti affidabili, scrive il testo, struttura il Dopamine Loop e scrive il
   **prompt video** col modello della sezione 18. Distinguere fatti documentati, interpretazioni e battute.
   Claude Code, ricevuto il prompt, lo controlla contro la Bibbia e segnala a Giulio ciò che manca o non torna.
2. **Storyboard** con `tools/storyboard.py`: timing, scene, camera, transizioni, azioni, grafiche, audio, payoff,
   raccordo del loop (tutti i verticali) ed eventuale IMPACT MODE (solo se richiesto, al massimo uno).
3. **Proof render:** solo il render di prova.
4. **Revisione e approvazione:** foglio di contatto con un fotogramma ogni 0,5 s, più script, storyboard, timing,
   inquadrature, location, animazioni, grafiche, transizioni e verifica del loop. Si aspetta l'ok esplicito di Giulio;
   il silenzio non è approvazione. Se ci sono modifiche: aggiornare, rifare il proof, rivedere, aspettare l'ok.
5. **Render completo** con `render.py`, solo dopo l'ok al proof.
6. **QA tecnica** con `python3 -m engine.qa` (vedi sezione 14). Esito `CONSEGNABILE` o `NON CONSEGNABILE`; se non
   consegnabile: errori, correzione, nuovo render, nuova QA.
7. **Approvazione finale:** file e report QA a Giulio. L'ok tecnico non è l'ok creativo.
8. **Pacchetto pubblicazione:** titolo, caption, descrizione, hashtag, piattaforme e adattamenti.
   Gli orari di pubblicazione per ora non servono. La pubblicazione richiede sempre l'autorizzazione di Giulio.

------------------------------------------------------------------------

# 11. GIT, DOCUMENTAZIONE E ASSET

## 11.1 Un ramo unico, sempre aggiornato
- **`main` è il ramo unico del progetto:** contiene tutto il lavoro tenuto, approvato o in revisione. Dal 10/12/2026
  i 18 rami precedenti sono stati riuniti (vedi `docs/MAPPA.md`).
- Ogni sessione di Claude Code lavora sul suo ramo `claude/...`, che **parte da `main` aggiornato**: prima di
  iniziare, `git fetch origin main` e unione di `origin/main` nel ramo di lavoro.
- Si fa commit e push **spesso**, anche del lavoro non ancora approvato (il computer della sessione viene cancellato:
  il lavoro non salvato si perde). Il messaggio di commit dice lo stato: `PROVA`, `IN REVISIONE`, `APPROVATO`.
- A fine lavoro il ramo della sessione si unisce in `main`, con l'ok di Giulio. Mai lasciare lavoro solo in un ramo
  laterale.

## 11.2 Commit
Un commit per ogni fase completata; non mescolare fasi diverse; messaggi chiari in italiano.

## 11.3 Documentazione
Tenere aggiornati: questa Bibbia, `CLAUDE.md`, `README.md`, `docs/MAPPA.md`, `docs/APPROVATI.md`,
`docs/NOTE_TECNICHE.md`.

## 11.4 Asset e riproducibilità
- Conservare storyboard, configurazioni e asset; rendere le fasi riproducibili.
- Non sovrascrivere asset approvati senza permesso: **quando Giulio approva qualcosa, va scritto in
  `docs/APPROVATI.md`** (cosa, file, data).
- Registrare seed, parametri, musica scelta e configurazioni per rifare un render identico.
- I video finiti si archiviano in `archive/<nome>/` (MP4, JSON, caption, QA).
- La fine tecnica di una fase non è un'approvazione creativa.

------------------------------------------------------------------------

# 12. PIATTAFORME E PUBBLICAZIONE

## 12.1 Formati
Reels, TikTok e Shorts: verticale 9:16. YouTube long-form: orizzontale 16:9.

## 12.2 Preparazione dei contenuti
Claude Code prepara titoli, caption, descrizioni, hashtag, varianti di copy e adattamenti per piattaforma.
Non pubblica mai da solo.

------------------------------------------------------------------------

# 13. REGOLE LEGALI, LICENZE E CONTENUTI

## 13.1 Produzione degli asset
Tutto in codice con gli strumenti della pipeline: niente generazione AI di immagini o video per gli asset finali,
niente API a pagamento. Le immagini di riferimento sono solo ispirazione interna.

## 13.2 Marchi e proprietà intellettuale
Niente loghi o marchi riconoscibili, personaggi protetti, design di prodotto copiati, scritte o grafiche di terzi.
Pinterest e immagini online: solo studio interno, mai riprodotti.

**Eccezione v1.3 (11/12/2026), solo formato "Made in Italy":** si usano i loghi reali dei marchi, solo su un livello
grafico separato sopra la scena (mai dentro l'ambiente 3D). Si preferiscono SVG ufficiali (press kit o Wikimedia Commons),
salvati in `assets/loghi/made_in_italy/` con la fonte in `docs/fonti/made_in_italy.md`. Non si ridisegnano e non si
deformano: si portano alla griglia nativa e poi x3, fuori dalla palette fissa (come Alex). Giulio li controlla prima del proof.

## 13.3 Persone reali e figure storiche
Niente persone reali riconoscibili. Figure storiche solo con raffigurazioni originali e stilizzate, non
fotorealistiche e senza likeness identificabile.

## 13.4 Licenze software, modelli e voci
Verificare le licenze delle versioni installate di three.js, three.quarks, Kokoro, Chatterbox e di tutte le
dipendenze. Per Kokoro e Chatterbox verificare separatamente codice, modelli e pesi, voci, dataset e limiti
commerciali. Per una voce clonata da una persona reale serve il consenso scritto di quella persona.

## 13.5 Vendita del repository
Ancora da decidere. Non dichiarare il repository vendibile finché non è completata la verifica delle licenze di
codice, dipendenze, modelli, pesi, voci, dataset e asset inclusi.

------------------------------------------------------------------------

# 14. CONTROLLO QUALITÀ (QA)

## 14.1 Controlli automatici: `python3 -m engine.qa output/<nome>.mp4`
`render.py` lo esegue da solo alla fine e scrive `output/<nome>_qa.txt` e `_qa.json`.

**Bloccanti** (un solo NO = `NON CONSEGNABILE`):
- risoluzione 1080x1920 (o 1920x1080), 30 fps, H.264 yuv420p, audio AAC;
- loudness -14 LUFS ±1 e picco reale <= -1,5 dBTP (salvo traccia muta scelta: `"audio": false`);
- tempo 120 BPM ±3;
- loop (tutti i verticali): differenza media primo/ultimo fotogramma <= 3.

**Consigli non bloccanti** (dal master v4): movimento medio, fotogrammi fermi, numero di tagli, movimento sul battito.

**Da aggiungere ai controlli automatici** (oggi si fanno a occhio, sul foglio di contatto): safe area, stabilità
pixel (test jitter), IMPACT MODE, durata esatta rispetto allo storyboard.

## 14.2 Foglio di contatto
Un fotogramma ogni 0,5 s per la revisione visiva.

## 14.3 Stabilità pixel e jitter
Niente oscillazioni tra fotogrammi; pixel e contorni stabili. Test: `python3 -m tests.test_jitter` (2D),
`python3 -m tests.jitter3d` (3D). Niente shimmer o flicker non voluti.

## 14.4 Esito
Ogni render ha un esito: `CONSEGNABILE` o `NON CONSEGNABILE`. Gli errori bloccanti impediscono la consegna; i consigli
sono separati. Il loop (tutti i verticali) è bloccante.

------------------------------------------------------------------------

# 15. METRICHE E MIGLIORAMENTO CONTINUO

Obiettivi per piattaforma ancora da definire. Metriche: visualizzazioni, tempo di visione, retention, durata media,
completamento, rewatch, condivisioni, salvataggi, commenti, nuovi follower. I dati li fornisce Giulio (Claude Code non
vede le statistiche dei profili). Non cambiare direzione per un dato isolato: cercare pattern tra contenuti
comparabili.

------------------------------------------------------------------------

# 16. DECISIONI ANCORA APERTE

Non le decide Claude Code: può proporre opzioni, segnandole come **[PROPOSTA]**, e aspettare l'ok.
1. Voce definitiva di Alex (in corso, Giulio questa settimana), vestiti e guardaroba.
2. Monetizzazione: requisiti YouTube, affiliazioni, sponsor.
3. Vendita del repository e relativa licenza.
4. KPI e obiettivi per piattaforma.

Decise il 10/12/2026: metrica audio (LUFS, sezione 5.5); formato orizzontale 640x360 x3; loop in tutti i verticali brevi; IMPACT solo
verticali brevi con Alex e solo se richiesto; esperimento lupo 3D chiuso; Alex 2.5D con la profondità; palette V3
fissa per video.

Problemi noti, da sistemare più avanti senza cambiare le regole: lo sfondo del balcone (`world/places/balcone.js`) ha
cipressi a cono; quando si sistemerà, si seguirà la regola 3.8.

------------------------------------------------------------------------

# 17. ISTRUZIONI FINALI PER CLAUDE CODE

Agisci come responsabile tecnico e creativo della pipeline 8BIT ITALY; Giulio è il decisore finale.
1. Segui questa Bibbia come riferimento centrale.
2. Non inventare decisioni ancora aperte.
3. Non modificare asset approvati senza autorizzazione (controlla `docs/APPROVATI.md`).
4. Non saltare revisione e approvazione; niente render completo prima dell'ok al proof.
5. Non dichiarare consegnabile un video che non supera la QA. Il loop (tutti i verticali) è bloccante.
6. Coerenza tra Alex 2.5D, ambienti 3D e finitura V3.
7. Parti sempre da `main` aggiornato e salva spesso (sezione 11).
8. Tieni aggiornati Bibbia, `CLAUDE.md`, README, mappa e registro degli approvati.
9. Registra le decisioni e rendi le fasi riproducibili.
10. Distingui fatti verificati, ipotesi e proposte.
11. Prima di ogni azione irreversibile, pubblicazione o modifica di asset approvati, chiedi a Giulio.

**Obiettivo:** un sistema di produzione video coerente, modulare, riproducibile e di qualità, che racconta l'Italia
con un'identità visiva e narrativa subito riconoscibile: 8BIT ITALY.

------------------------------------------------------------------------

# 18. MODELLO DEL PROMPT VIDEO (lo scrive la chat, lo usa Claude Code)

La chat consegna il prompt video in questo formato, in italiano (anche se il video è in inglese). Ogni tempo è in
secondi e la somma delle scene coincide con la durata. Se un'informazione manca, la chat la chiede a Giulio invece di
inventarla.

```
PROMPT VIDEO 8BIT ITALY  (Bibbia v1.2)

1. DATI
- Titolo di lavoro:
- Formato: verticale breve 9:16 (30 / 60 / 90 s)  oppure  orizzontale 16:9 (5 / 10 / 15 min)
- Durata esatta:
- Lingua del video: italiano / inglese
- Alex presente: sì / no
- IMPACT MODE: no / sì (solo verticale con Alex, richiesto da Giulio)
- Musica: chiptune in codice / traccia muta (la aggiunge Giulio nell'app)

2. CONCEPT
- Idea in 2-3 righe e perché funziona per 8BIT ITALY.
- Formato editoriale: How It Works / storia / curiosità / ...

3. FATTI E FONTI
- Ogni fatto usato nel video, con 2 fonti affidabili (titolo e link).
- Cosa è fatto documentato, cosa è interpretazione, cosa è battuta.

4. DOPAMINE LOOP
- Hook (0-x s):
- Curiosità:
- Payoff:
- Open loop:

5. SCENE (una riga per scena, tempi esatti)
| # | Da-a (s) | Funzione | Ambiente e orario | Camera (tipo e movimento) | Azione di Alex / NPC | Grafica (titolo, etichette, mappa) | Voce / sottotitolo | Effetti e musica | Transizione |

6. TESTO COMPLETO
- Battute di Alex e narrazione, con le pause; chiusura con "Capisci?" e occhiolino quando c'è Alex.

7. IMPACT MODE (solo se richiesto)
- Momento (da-a s), frase, parole della scritta (1-3), posa di Alex, ritorno alla V3.

8. LOOP (verticali)
- Come l'ultimo fotogramma torna al primo (stessa inquadratura, movimento, luce, audio).

9. PUBBLICAZIONE
- Titolo, caption, descrizione, hashtag per Reels / TikTok / Shorts (o YouTube).

10. NOTE PER CLAUDE CODE
- Ambienti da usare tra quelli approvati (sezione 4), eventuali oggetti o ambienti nuovi da costruire.
- Dubbi o scelte da confermare con Giulio.
```

Regole per la chat quando scrive il prompt:
- Segue tutta la Bibbia: tono (1.4), Alex (2), stile V3 (3), ambienti approvati (4), formati e safe area (5),
  storytelling (6-7), IMPACT (8, solo se richiesto), loop (9), legale (13).
- Non chiede immagini AI e non descrive marchi, loghi, persone reali riconoscibili o scritte dentro le scene.
- Alex non dice mai "mamma mia"; prende in giro le abitudini, non le persone; è sempre vivo e gesticola.
- Niente testo dentro gli ambienti: titoli, etichette e sottotitoli vanno nella colonna "Grafica".
- Indica la camera per ogni scena con un motivo narrativo; alterna i linguaggi visivi (7.5).
- Non promette tempi di consegna né pubblica: la realizzazione è di Claude Code, l'approvazione è di Giulio.

