# 8BIT ITALY: MASTER PROMPT / PROJECT BIBLE

**Versione 1.13, 26 dicembre 2026 (1.2 chiusa il 10/12, più le eccezioni "Made in Italy" dell'11/12, "Who is Alex Donghi?" del 12/12, "Columbus" v2 e Cerchio parlante del 16/12, "Top 10 auto 2026", "La freccia" e voci italiane del 17/12, serie "Italian Artists Explained" del 23/12, approvate da Giulio, e "Come funziona un'azienda italiana" del 26/12, approvata da Andrei; sezioni 1-5.2 ripristinate il 17/12).** Base: bozza di Giulio (dicembre 2026) e sue
decisioni del 10/12/2026. Le modifiche future si fanno solo con il suo ok e aggiornano il numero di versione.

Questo documento è la specifica operativa centrale del progetto 8BIT ITALY. La chat Claude e Claude Code lo trattano
come fonte di verità
per struttura, direzione creativa, pipeline, workflow, controlli qualità e regole del progetto. In caso di conflitto
prevale questo documento, salvo modifiche esplicite approvate dal proprietario (Giulio).

Le parti segnate **[PROPOSTA]** non sono ancora regole: aspettano l'ok di Giulio.

**Chi approva:** Giulio e Andrei sono entrambi capi del progetto. In tutto il documento "ok di Giulio" vale anche come ok di
Andrei: quando uno dei due scrive, si sono già messi d'accordo.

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
| 1.13 | 26/12/2026 | Eccezioni del solo video "Come funziona un'azienda italiana" (Andrei): durata 94 s; narratore esterno; sottotitoli grandi con parola accesa. |
| 1.12 | 25/12/2026 | Andrei e Giulio sono entrambi capi del progetto: dove si legge "ok di Giulio" basta l'ok di uno dei due (detto da Andrei). |
| 1.11 | 23/12/2026 | Serie "Italian Artists Explained": intro fissa approvata (7 s, ruota come una roulette), IMPACT MODE ammesso in apertura e senza Alex, narratore voce C con nomi in italiano. |
| 1.10 | 23/12/2026 | Eccezioni della sola serie "Italian Artists Explained in 1 Minute": Alex muto, narratore esterno, sottotitoli normali al posto del cerchio parlante, durata 60-70 s, intro fissa con la ruota di selezione, opere simbolo al posto dei ritratti. |
| 1.9 | 17/12/2026 | Voci standard dei video in italiano (5.6): Kokoro mescolato, Alex 60% im_nicola + 40% am_michael, Spicchio 60% if_sara + 40% af_nicole, velocità 1,30; parole straniere dette all'italiana. |
| 1.8 | 17/12/2026 | Eccezioni del solo video "La freccia, questa sconosciuta": parolaccia ("cazzo", 3 volte) intera in audio e con `∗` nelle scritte; Spicchio seduto in macchina accanto ad Alex; IMPACT MODE alla comparsa del SUV (momento preciso da decidere). |
| 1.7 | 17/12/2026 | Eccezioni del solo video "Top 10 auto 2026": auto come sprite 2D in vista 3/4 frontale su blocchi 3D che salgono; design delle auto vicino al vero (senza marchi né scritte di modello); targa italiana "8BITITALY" su tutte le auto; Alex solo nel cerchio parlante; numero e nome come grafica agganciata al blocco. Poi (sera): IMPACT in apertura e chiusura con l'auto come soggetto, notte, blocchi a base quadrata tricolore. |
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

### Eccezione: video "Top 10 auto 2026" (approvata da Giulio il 17/12/2026)
Solo per questo video (copione: `docs/scripts/top10_auto_2026.md`), in deroga a 2.14, 3.2, 3.8 e 13.2:
1. Le auto sono **sprite 2D** disegnati in codice, in vista **3/4 frontale** con finta profondità, sopra
   parallelepipedi 3D che salgono dal pavimento con altezza proporzionale alle vendite; la camera segue la salita.
2. Il design delle auto è **il più vicino possibile al vero**, riconoscibile, ma **senza loghi, marchi o scritte di
   modello**. Il brand si cita solo a voce e nella grafica (livello separato).
3. Tutte le auto hanno la **targa italiana** (bande laterali blu, centro bianco) con scritto **8BITITALY**: è l'unica
   scritta ammessa sulle auto. La targa può essere un po' più grande del vero, per leggerla.
4. **Alex compare solo nel cerchio parlante** (5.4.1), con "Capisci?" e occhiolino nel cerchio.
5. Numero di vendite e nome dell'auto sono grafica agganciata al blocco (come le etichette, 5.4), non scritti sul blocco.
6. Dati UNRAE gennaio-novembre 2026, presentati come "2026" (scelta di Giulio).
7. **IMPACT MODE due volte, in apertura e in chiusura** (Giulio, 17/12 sera), in deroga a 8.1: scena 1 (hook) e
   scena finale. Il soggetto è l'auto (coi suoi colori e il contorno avorio) al posto di Alex; scritta gigante ARCADE
   dietro l'auto ("TOP 10", "WHO BEATS THE PANDA IN 2027?"); fondo verde IMPACT col bagliore che gira. Primo e
   ultimo fotogramma sono entrambi IMPACT, così il loop si chiude da verde a verde.
8. Fuori dall'IMPACT: **cielo di notte**, paese in silhouette scura dietro, pavimento semplice e scuro.
9. I blocchi hanno **base quadrata** (cubi, non parallelepipedi lunghi) e sono **tricolore** a rotazione:
   n.10 verde, n.9 bianco, n.8 rosso, n.7 verde e così via (n.1 Panda verde).
10. Tutti i blocchi partono dallo stesso pavimento (camera ferma che scivola di lato da un blocco all'altro, sale solo
    per la Panda); il **cerchio parlante sta fisso sul pavimento**, sotto la base dei blocchi (centro x 102, y 522
    nativi), in deroga al riquadro y 70-470 di 5.4.1 (Giulio, 17/12). Il numero delle vendite **sale col blocco**
    (conta da 0) e si ferma quando il blocco arriva in cima.

### Eccezione: video "La freccia, questa sconosciuta" (approvata da Giulio il 17/12/2026)
Solo per questo video (valutazione: `docs/scripts/la_freccia_valutazione.md`), in italiano, 90 s, in deroga a 1.4, 2.2 e
alla regola di Spicchio:
1. La parolaccia ("cazzo", 3 volte) resta: in audio intera, senza bip; nelle scritte con gli asterischi veri (`∗`).
2. Alex dice "Capisci?" tre volte: in chiusura (con l'occhiolino) e due volte dentro il video.
3. Spicchio è seduto in macchina accanto ad Alex (prova "come viene date le dimensioni"), sempre più piccolo di lui e
   mai sul suo muso; quando non si vede parla nel cerchio parlante rosso.
4. IMPACT MODE alla comparsa del SUV (scena 4; Giulio valuta anche la scena delle frecce): momento preciso nello storyboard.

### Eccezione: video "Come funziona un'azienda italiana" (approvata da Andrei il 26/12/2026)

Solo per questo video, con l'azienda italiana presa in giro come mentalità:
- durata **94 s** invece di 90 ("può venire anche più lungo di 90 secondi");
- **narratore esterno** serissimo, insieme alle voci di Alex, del capo e dei colleghi;
- **sottotitoli grandi con parola accesa** della serie artisti, senza fumetto; nella telefonata resta il cerchio col volto del capo.

Tutto il resto segue le regole normali.

### Eccezione: serie "Italian Artists Explained in 1 Minute" (approvata da Giulio il 23/12/2026)
Vale per tutti gli episodi di questa serie (in inglese, verticale), in deroga a 2.1, 2.2, 5.1, 5.4.1, 6.2 e 8.1:
1. **Alex è muto**: recita con corpo, espressioni e costumi, mai labiale. Racconta un narratore esterno in terza
   persona, che dice anche "Capisci?" in chiusura, con l'occhiolino di Alex.
2. Niente cerchio parlante. **Sottotitoli grandi** (approvati da Giulio il 23/12, anche nell'intro): font dei titoli, bordo scuro, 1-4 parole alla volta, parola
   pronunciata in arancio, centrati nella metà bassa sotto l'azione, senza riquadro (`serie/artisti/sottotitoli.py`).
3. **Durata 60-70 s** invece di 60 esatti. La somma delle scene resta uguale alla durata scelta per l'episodio.
4. **Intro fissa con la ruota di selezione**, senza frase shock prima: si costruisce una volta sola e si riusa in ogni
   episodio; cambia solo l'artista scelto.
5. Nella ruota ci sono le **opere simbolo** ridisegnate in codice in pixel art, non i ritratti degli artisti (13.3).
6. **IMPACT MODE nell'intro** (Giulio, 23/12): apre il video ed è senza Alex. Verde IMPACT in trasparenza sulla piazzetta al
   tramonto; il soggetto è il quadro (contorno avorio) col nome sopra, niente riquadri. È l'IMPACT del video: un altro
   solo se Giulio lo chiede.
7. **Movimento:** curva disegnata da Giulio: la ruota parte velocissima (16 quadri al secondo), crolla entro il primo
   secondo, scorre lenta e costante (circa 2 al secondo) così i quadri si leggono, e si ferma a 5 s; l'artista scelto fa un pop leggero con fasci di luce dietro.
8. **Testo dell'intro (7 s):** "Every Italian artist explained in 1 minute... Today, we're talking about... <nome>!"
9. **Narratore:** Kokoro `af_heart` (voce C), in inglese; i **nomi degli artisti sempre pronunciati in italiano**.
10. Istruzioni per le intro future: `serie/artisti/LEGGIMI.md`.
11. **Regia a libro pop-up** (Giulio, 23/12: "Procedi. Bellissimo"): dopo l'intro le scene sono fogli di carta su un tavolo; quello
    che il narratore nomina si alza dalla carta sulla parola giusta, con una sola camera in movimento e niente stacchi netti
    tra le scene. **Scritte brevi sui fogli ammesse** (solo in questa serie, in deroga a "niente testo nelle scene").
12. **Musica:** Italo disco originale in codice (`serie/artisti/musica.py`), scelta da Giulio il 23/12 per Leonardo.
13. **Copertina** (approvata da Giulio il 23/12): stampo unico IMPACT, `python3 -m serie.artisti.copertina <artista>`.

Il resto della Bibbia non cambia (loop, stile V3, audio, safe area, fonti).

### Glossario
| Termine | Significato |
|---|---|
| battito (beat) | 0,5 s a 120 BPM = 15 fotogrammi a 30 fps |
| battuta (bar) | 4 battiti = 2 s = 60 fotogrammi |
| k | altezza del corpo di Alex senza orecchie (circa 1,45 m) |
| nativo | la griglia dei pixel prima dell'ingrandimento: 360x640 (verticale) o 640x360 (orizzontale) |
| safe area | zone libere da cose importanti: 15% in alto, 20% in basso |
| proof render | render di prova da approvare, prima del render completo |
| V3 | lo stile visivo ufficiale (sezione 3) |

------------------------------------------------------------------------

# 1. IDENTITÀ DEL BRAND

## 1.1 Nome e firma
- Nome ufficiale: **8BIT ITALY**. Firma/handle: `@8bititaly`.
- La firma compare in basso a sinistra nei video, rispettando la safe area e senza sovrapporsi ai sottotitoli.
- Non scrivere mai "11BIT ITALY": il nome corretto è sempre **8BIT ITALY**.

## 1.2 Idea editoriale
8BIT ITALY racconta l'Italia attraverso video in pixel art 16-bit:
- video brevi verticali per Instagram Reels, TikTok e YouTube Shorts;
- video lunghi orizzontali per YouTube.

L'Italia è il filo conduttore di tutti i contenuti: storie, aneddoti, storia, curiosità, luoghi, tradizioni,
spiegazioni, meccanismi, cultura e vita quotidiana.

## 1.3 Lingue
I video si fanno **sia in italiano sia in inglese**. La lingua si sceglie per ogni video, nella fase di scrittura, e
governa tutto ciò che dipende dalla lingua: voce e dialoghi di Alex, testi narrati, scritte ammesse nei livelli
grafici, sottotitoli, caption, titolo, descrizione e hashtag.

Non mescolare italiano e inglese nello stesso video, a meno che non sia una scelta narrativa esplicita.

## 1.4 Tono e personalità editoriale
Il tono è: divertente; caldo; popolare e "di quartiere"; diretto, sincero e senza troppi filtri; affettuosamente
provocatorio; orgogliosamente italiano.

Alex è una specie di boss del quartiere: fa il gradasso e **prende in giro le abitudini, non le persone**, perché ama
il proprio Paese. L'aggressività è comica, mai gratuita o realmente ostile. La comicità deve essere riconoscibile,
spontanea e legata alla cultura italiana.

## 1.5 Come comunichiamo con Giulio
- Italiano semplice e risposte brevi. Si possono usare termini o frasi in inglese quando aiutano.
- Giulio lavora da iPad e non è uno sviluppatore: ogni fase consegna un **file da guardare** (MP4 o PNG) in `output/`.
- Distinguere sempre: fatti verificati, ipotesi, proposte creative.

------------------------------------------------------------------------

# 2. PERSONAGGIO: ALEX DONGHI

Scheda completa: `docs/ALEX_BIBBIA.md`. Qui le regole principali.

## 2.1 Identità e personalità (specifica approvata v4, 7 dicembre 2026)
- **Chi è:** lupo antropomorfo, il "boss buono" del quartiere.
- **Carattere:** sicuro, sornione e furbo; spiega come si fanno le cose in Italia come se ti facesse un favore.
- È sempre simpatico: un po' simpatico e un po' antipatico, arrogante e umile, amore e odio.
- L'arroganza è ammessa solo sulle cose in cui ha ragione (cibo e tradizioni), mai sulle persone, e viene sempre
  smontata subito dopo.
- È umile di nascosto e ha un cuore tenero (nonna, dolci).
- La sua sintesi caratteriale è: **"Lo odio. Lo amo. È l'Italia."**
- In ogni video fa il boss e la perde un po'.
- Chiude con **"Capisci?"**, detto a voce bassa e accompagnato dall'occhiolino.

## 2.2 Movimento, gesti e tic
- **Alex deve essere vivo**: in ogni scena in cui compare si muove e gesticola. I gesti sono liberi (saluto, zampa sul
  fianco, indica, ta-da, tiene, pugni, occhiolino...): non c'è un numero minimo o massimo né una posa obbligata.
- Tic ricorrente: si sistema il foulard.
- Prima della battuta fa una pausa e guarda in camera.
- Il limite è il carattere: niente urla e niente caricature.
- **"Mamma mia" è vietato** (anche "it's-a me").
- Mai battute contro persone reali, città o gruppi: si prendono in giro le abitudini, non la gente.

## 2.3 Aspetto
- Lupo blu. Pancia, muso, guance e interno delle orecchie color crema. Occhi verdi. Naso nero lucido.
- Foulard rosso, con triangolo davanti e nodo sulla nuca.
- Proporzioni da peluche: testa grande, corpo morbido, gambe corte e coda folta con punta crema.
- Zampe senza pollice.
- Gli occhi sono alla radice del muso: il muso passa davanti all'occhio.

## 2.4 Colori di Alex (estratti dal codice approvato)
Fonte: `characters/base/lupo_base_v2.py`, palette `"notte"` con occhi `"verde"` (quella usata da `characters/alex.py`).
Ogni colore è una rampa dal più scuro al più chiaro; la luce scende a gradini con il dithering Bayer 4x4.

| Parte | Rampa (scuro -> chiaro) |
|---|---|
| Pelo blu | `#10142C` `#1E2648` `#2E3A6A` `#44548E` `#6072B0` |
| Crema (pancia, muso, guance, orecchie, punta della coda) | `#9A8A86` `#C4B2A4` `#E0D0BE` `#F0E6D6` `#FFF8EC` |
| Occhi (iride verde) | `#1A4A30` `#2C7A44` `#48AC5C` `#84D67C` `#C6F2A8` |
| Foulard rosso | `#5A0C12` `#8E161A` `#C4261F` `#E8432C` `#FF7550` |
| Naso e scuri | `#0C0808` `#1C1416` `#2E2428` `#4A3E44` |
| Bianchi (punto luce, denti avorio) | `#D8CFC4` `#F1EBE0` `#FFFCF4` |
| Bocca | `#2A0608` `#55101A` `#7E1E28` |
| Lingua | `#8A2436` `#C84456` `#EC6E74` `#FF9E98` |
| Contorno | `#160A08` |

Questi colori **non passano dal grade V3** (Alex è escluso dalla finitura): restano uguali in tutte le scene.

## 2.5 Pittura e realizzazione
- Forme morbide. Luce dall'alto a sinistra. Toni a gradini con dithering Bayer 4x4.
- Contorno scuro verso lo sfondo. Linea morbida tra i pezzi e giunti senza linea.
- Tutto disegnato in codice e ridisegnato a ogni fotogramma. Niente immagini AI.

## 2.6 Viste e rotazioni
8 direzioni: davanti, 3/4, profilo, 3/4 da dietro, dietro e le rispettive viste speculari.
- Da dietro, la coda sta davanti.
- Quando una parte gira davvero cambia disegno: non si simula una rotazione deformando la stessa immagine.
- Lo specchio ribalta le coordinate, non l'immagine: la luce resta da alto-sinistra.

## 2.7 Gerarchia del rig
```
corpo
  bacino
    coda -> coda2 -> coda3
    gambe
  busto
    braccia
    foulard -> nodo
    testa
      orecchie, guance
      muso -> naso, bocca
      occhi, sopracciglia
```
Le pose si ottengono spostando e ruotando ogni pezzo attorno al suo perno; i figli seguono il genitore.

## 2.8 Volto ed espressioni
- Espressioni nominate: **capisci**, **ma che fai**, **odio amo**, **sorriso vero**, più le espressioni base.
- Bocca: 0 = chiusa; 1 = mezza; 2 = aperta, sincronizzata con il volume della voce.
- A bocca aperta, denti a zig-zag smussati color avorio. Niente zanne lunghe.
- Il punto luce resta sempre dentro l'iride e segue lo sguardo.
- Sequenza delle ciglia: socchiuso, chiuso, chiuso, socchiuso.

## 2.9 Animazione
- Pose chiave sui **battiti** (120 BPM), ease in/ease out, pixel interi, pose tenute 2 fotogrammi.
- I movimenti si sommano tra loro.
- Stati e movimenti esistenti: fermo ma vivo (respiro, ciglia, coda a frusta, orecchie); camminata di profilo;
  gesti; parlare; occhiolino.

## 2.10 Misure e composizione
- Altezza complessiva circa 2 m con le orecchie; corpo (k) circa 1,45 m, circa un terzo dello schermo.
- Alex sta davanti a tutti.
- Il muso resta fuori dalle safe area (15% superiore, 20% inferiore).

## 2.11 Da fare (consegne future)
- Voce definitiva: **Giulio la chiude questa settimana** e la consegna; per ora c'è solo un campione
  (`audio/voice/alex/prova_voce.wav`).
- Vestiti e accessori (gerarchia dei vestiti e guardaroba).
- Luce di scena per notte e tramonto (oggi al tramonto in controluce Alex diventa quasi nero).
- Camminata di 3/4 e frontale, giro fluido, tic del foulard.

## 2.12 Architettura tecnica: Alex 2.5D
**Alex è un personaggio 2.5D**: disegno 2D in codice che vive dentro il mondo 3D (posizione in metri, prospettiva,
luce dell'orario, ombra a terra). Non va trasformato in un modello 3D.
- **Ambienti e oggetti:** 3D procedurale in codice (three.js).
- **Alex:** 2.5D, con animazioni modulari e riutilizzabili.
- **Finitura:** pixel art V3.

Come funziona (approvato il 10/12/2026; dettagli in `docs/ALEX_2_5D.md`, foglio `output/alex/10_bozza_2_5d.png`):
1. Il video dice dove stanno i piedi di Alex nel mondo 3D, **in metri**, e dove guarda.
2. La camera 3D dà posizione e altezza in pixel (prospettiva): vicino più grande, lontano più piccolo.
3. Si sceglie uno degli 8 disegni secondo l'angolo rispetto alla camera (girarsi = cambiare disegno).
4. Alex è ridisegnato a ogni fotogramma alla risoluzione nativa, con i colori approvati (escluso dal grade V3).
5. Prende la luce dell'orario (alba, giorno, tramonto, notte) e fa un'ombra a pixel sotto i piedi.
6. **Profondità (regola, 10/12/2026):** Alex usa la profondità del mondo 3D. Gli oggetti più vicini alla camera di
   Alex (un vaso, una ringhiera, un ramo in primo piano) passano **davanti** a lui; quelli più lontani restano dietro.
   **Il muso di Alex non viene mai coperto:** se un oggetto vicino gli coprirebbe il muso, si sposta la camera, Alex o
   l'oggetto. NPC sempre dietro Alex.
7. Sopra a tutto va la grafica (sottotitoli, firma, titoli).

La pipeline deve permettere di aggiornare modello, rig e animazioni senza ricostruire gli ambienti.

**L'esperimento del lupo 3D è chiuso** (10/12/2026): file tolti dal progetto, restano solo nella storia di git.

## 2.13 Coerenza del personaggio
La specifica v4 approvata il 7 dicembre 2026 è la fonte di verità per identità, personalità, aspetto, viste, rig,
volto, animazione e misure. Non modificare il disegno base. I cambi d'abito non alterano identità, testa, volto,
proporzioni o caratteristiche distintive.

## 2.14 Presenza narrativa
Alex può raccontare storie e aneddoti, fare da narratore, reagire agli eventi, interpretare in modo stilizzato figure
storiche (nel rispetto delle regole legali e visive), guidare spiegazioni e dimostrazioni, oppure essere assente
quando una mappa, un'infografica o una narrazione senza personaggio funziona meglio.

La sua personalità determina tempi comici, pause, reazioni e ritmo. Non è obbligatorio in ogni video.
**Senza Alex non c'è IMPACT MODE** (sezione 8). Il loop invece vale per tutti i verticali brevi, con o senza Alex (sezione 9).

## 2.15 Divieti
Vietato: modificare il disegno base; usare immagini AI; inserire testo dentro la scena; aggiungere il pollice alle
zampe; disegnare zanne lunghe; coprire il muso.

## 2.16 NPC del mondo (specifica approvata, 7 dicembre 2026)
Scheda completa: `docs/NPC_BIBBIA.md`. Gli NPC sono comparse: **il protagonista resta Alex**.

**Cast fisso:** bimbo, bimba, uomo, donna, nonno, nonna.

**Forma e proporzioni**
- Niente braccia e niente gambe. Testa ovale con orecchie e collo visibile.
- Busto a uovo verticale, largo alle spalle e stretto e tondo in basso, che fluttua sopra la propria ombra.
- Bambini circa il 70% degli adulti; anziani un po' più bassi e tondi. Viste: davanti e dietro.

**Pittura:** identica ad Alex (forme morbide, luce da alto-sinistra, Bayer 4x4, contorno scuro, linea morbida tra i
pezzi). Tutto in codice, ridisegnato a ogni fotogramma.

**Look**
- **Bimbo:** maglietta a righe e ciuffi castani.
- **Bimba:** codini ramati, fiocchi rossi e vestitino a fiori.
- **Uomo:** capelli ricci, barba, camicia-giacca verde oliva sopra una maglietta nera.
- **Donna:** chignon, cerchi d'oro e camicetta blu a pois con volant.
- **Nonno:** cappello di paglia, baffi grigi, giacca a quadri e gilet arancio.
- **Nonna:** chignon grigio, vestito blu a fiorellini e grembiule crema.

**Misure:** adulto circa 1,45 m; anziano circa 1,35 m; bambino circa 1,05 m. Più lontani = più piccoli (prospettiva).
Nessun NPC più grande di Alex.

**Volto:** ciglia come Alex (socchiuso, chiuso, chiuso, socchiuso), un battito di ciglia ogni 4 s circa, sfasato per
ogni NPC; gli anziani a volte due di fila. Punto luce sempre negli occhi aperti. Bocca a 4 stati (0 chiusa, 1 piccola,
2 media, 3 grande con denti), a tempo con la voce.

**Movimento:** fluttuano su e giù di circa 3 px: salgono in **un battito** (0,5 s) e scendono in un battito, con ease
in/out e pixel interi. L'ombra si stringe quando salgono. Si spostano scivolando. Niente gesti e niente salti.

**Posizione:** Alex davanti; NPC dietro di lui e davanti alle case. Mai sul muso di Alex. Parlano uno alla volta.
Volti fuori dalle safe area.

**Nuovi NPC** (anche di altre epoche): sempre dalla base piatta `npc_base`, aggiungendo solo vestiti e capelli. Misure
e animazioni invariate.

**Divieti:** braccia o gambe; busto a palla; immagini AI; testo nella scena; NPC più grandi di Alex o davanti a lui.

------------------------------------------------------------------------

# 3. DIREZIONE VISIVA UFFICIALE: V3

## 3.1 Regola generale
**V3 è la direzione visiva ufficiale di base per tutti i nuovi video.** Estetica 16-bit ad alta definizione, ispirata
ai videogiochi d'avventura degli anni Novanta, con composizione cinematografica moderna: pixel cluster dettagliati e
leggibili, bordi netti, texture curate, ordered dithering nei gradienti, contorni scuri sottili quando servono, piccoli
highlight, profondità atmosferica, luce cinematografica, ambienti ricchi di storie, silhouette sempre leggibili.
Non deve sembrare pixel art primitiva 8-bit.

## 3.2 Pipeline visiva
- Ambienti e oggetti in codice con three.js (geometrie, materiali, luci, ombre, camera 3D), in Chromium senza schermo.
- Il risultato passa per la finitura pixel art V3.
- Alex resta 2.5D ed è integrato nella scena (sezione 2.12).
- Niente tremolii, aliasing instabile o variazioni casuali tra fotogrammi (stabilizzatore A->B->A, test jitter).

## 3.3 Palette
- Grading "Mediterranean summer": colori saturi, vivi, caldi e pop; glow caldo e controllato; dithering solo tra
  colori vicini e compatibili.
- Riferimenti cromatici: terracotta, ocra, giallo dorato, corallo, blu mediterraneo, bianco crema, teal profondo,
  ombre bordeaux.
- Nessun colore casuale o gradiente che sembri di un altro progetto.
- **Palette fissa per tutto il video (dal 10/12/2026):** prima del render si ricavano 56 colori da un fotogramma
  ogni secondo dell'intero video (median cut), e si usano per tutti i fotogrammi. Così i colori non "ballano" e
  inizio e fine del loop usano gli stessi colori. I colori di Alex non passano da questa palette.
  (`engine/world_video.py`, `video_palette`; `"palette": "frame"` nel JSON torna al vecchio modo, solo per prove.)

## 3.4 Risoluzione e trattamento pixel
| Formato | Render intermedio | Base pixel art (nativo) | Ingrandimento | Uscita |
|---|---|---|---|---|
| Verticale 9:16 | 540 x 960 | 360 x 640 | 3x nearest neighbor | 1080 x 1920 |
| Orizzontale 16:9 | 960 x 540 | 640 x 360 | 3x nearest neighbor | 1920 x 1080 |

Non cambiare questa sequenza senza una decisione esplicita di Giulio. Ogni fase deve essere deterministica e
riproducibile. (Il formato orizzontale è deciso ma non ancora costruito nel motore.)

## 3.5 Illuminazione per fascia oraria
- **Alba:** sole basso e arancione, luce morbida e radente.
- **Giorno:** sole alto, ombre corte e leggibili.
- **Tramonto:** luce bassa, radente, calda, con controluce.
- **Sera/notte:** luna, lampioni, lampade e finestre illuminate.

## 3.6 Cielo e atmosfera
Il cielo viene dalla libreria (`assets/sky`): alba, giorno, tramonto, notte. Nuvole su tre livelli di profondità,
lente e stabili, che non distraggono dall'azione.

## 3.7 Materiali e resa
Materiali opachi; ombre morbide; ambient occlusion leggera; luce coerente tra ambienti e personaggio; niente riflessi
plastici o materiali fotorealistici.

## 3.8 Divieti visivi
Non introdurre: cipressi a cono appuntito (solo smussati "a fiamma"); alberi troppo chiari o slavati; cielo diurno
pallido o desaturato; marchi o loghi su veicoli e prodotti; scritte casuali nelle scene; grafica corporate generica;
personaggi o marchi protetti. (Eccezione v1.3 per i loghi del formato "Made in Italy": vedi 13.2.)

Titoli, sottotitoli e scritte editoriali stanno nei livelli grafici (sezione 5.4), mai dentro gli ambienti.

------------------------------------------------------------------------

# 4. LIBRERIA DEGLI AMBIENTI

Gli ambienti approvati si conservano e si riutilizzano. Non ricostruirli, modificarli o sovrascriverli senza
autorizzazione. Elenco con file e stato: `docs/APPROVATI.md`.

## 4.1 Esterni
| Ambiente | File |
|---|---|
| Piccolo porto ligure | `world/places/porto.js` |
| Campagna toscana (casale, pergola, vigneto, cipressi) | `world/places/campagna.js` |
| Balcone con cupola e tetti | `world/places/balcone.js` |
| Piccola piazza con fontana | `world/places/piazzetta.js` |
| Borgo dalle foto di Giulio (collina, vicolo, vigneto, facciata) | `world/places/paesello.js`, `world/places/vicolo.js` |

## 4.2 Interni
Cucina, salumeria, barberia, trattoria, soggiorno: `world/places/interni.js` (`spec.room`).

## 4.3 Fogli orari
`output/fogli_orari/`: 4 fasce orarie (alba, giorno, tramonto, sera) x 4 scenari. Sono il riferimento per luce e
coerenza tra ambienti e orari.

## 4.4 Immagini di riferimento
Le foto di Giulio (`reference/`) servono per texture, composizione, atmosfera, architettura e disposizione degli
elementi. Non si copiano: sono ispirazione, non autorizzazione a riprodurre immagini protette.

------------------------------------------------------------------------

# 5. FORMATI VIDEO E SPECIFICHE TECNICHE

## 5.1 Video brevi verticali
Instagram Reels, TikTok, YouTube Shorts. 9:16, 1080 x 1920, 30 fps, H.264 yuv420p, audio AAC 48 kHz, `+faststart`.
Durata selezionabile: 30, 60 o 90 secondi.

## 5.2 Video lunghi orizzontali
YouTube. 16:9, 1920 x 1080 (nativo 640 x 360 x3), 30 fps, H.264, audio AAC. Durata selezionabile: 5, 10 o 15 minuti.
Niente loop obbligatorio e niente IMPACT MODE.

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
**Standard dei video in italiano (Giulio, 17/12/2026, dal video "La freccia"):** Kokoro ONNX locale e gratuito,
voci mescolate (stile = somma pesata delle voci), lingua `it`, **velocità 1,30** per entrambi:
- **Alex:** 60% `im_nicola` + 40% `am_michael`.
- **Spicchio:** 60% `if_sara` + 40% `af_nicole`.
- Le parole straniere si dicono all'italiana con un dizionario di pronuncia (es. "optional" -> "òpscional"); il
  sottotitolo resta scritto giusto. Ogni battuta si controlla con la trascrizione automatica.
- Codice di riferimento: `tools/voce_la_freccia.py` (`ALEX["B"]`, `SPICCHIO["2"]`, `PRONUNCIA`).
- Video in inglese: Alex `am_michael`, Spicchio `af_nicole` (come finora).
- Alternativa provata (non standard): Chatterbox Multilingual, più enfasi ma lento e con parole inventate a volte
  (`tools/voce_chatterbox.py`).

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

