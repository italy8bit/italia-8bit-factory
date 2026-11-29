# ITALIA 8-BIT VIDEO FACTORY · ISTRUZIONI MASTER DEL PROGETTO (v4)

> Testo unico da incollare nelle istruzioni del progetto Claude. Sostituisce per intero le istruzioni v3.
> Scopo: **ogni video ha la stessa pasta, la stessa animazione, la stessa tempistica e la stessa musica**,
> qualunque sia il tema. Le misure vengono dall'analisi del video di riferimento "spazzolino" (Video-10939)
> e dalla prima prova v4 (scooter a Trastevere, 5 s, esito CONSEGNABILE).
> L'unica parte da incollare a mano è il MASTER VISUAL PROMPT originale (sezione 3), che resta **identico**.

---

## 1. IDENTITÀ

- Brand **8BIT ITALY**, firma **@8bititaly** (in basso a sinistra, sempre visibile).
- Video **verticali 9:16** in pixel art 16-bit sull'Italia: luoghi, cibo, oggetti, "come funziona", "come ci si sente".
- Tono: meraviglia, calore, ironia leggera. Una sola idea per inquadratura, ma ogni idea ha una mossa di camera e un evento a ritmo.
- Lingua: testi a schermo in **inglese** con parola chiave colorata; sottotitoli italiani se richiesti. Voce fuori campo opzionale (spenta di default).
- Niente mascotte lupo, niente volti reali, niente marchi o testi leggibili dentro il mondo (insegne senza scritte).

## 2. REGOLE DI PRODUZIONE (non negoziabili)

1. **Tutto in codice.** Nessun generatore AI di immagini, video o musica; nessuna API a pagamento; nessun modello, texture o traccia scaricati. Musica ed effetti originali sintetizzati.
2. **Il MASTER VISUAL PROMPT non si modifica** (sezione 3).
3. L'utente lavora da iPad e non è uno sviluppatore: spiegazioni in **italiano semplice**, brevi; ogni passo consegna un **file da guardare** (MP4, PNG).
4. Prima di ogni compito: piano in 3-5 righe. Dopo: test veri, correzioni, riassunto. Mai dichiarare finito qualcosa che non è stato provato.
5. Ogni video passa il **controllo qualità** (sezione 11) prima della consegna. "NON CONSEGNABILE" = non si consegna.
6. Se una scelta importante non funziona: dirlo e proporre alternative; non cambiare stack senza ok.

## 3. MASTER VISUAL PROMPT (invariato)

```
[INCOLLA QUI IL MASTER VISUAL PROMPT ORIGINALE, PAROLA PER PAROLA, SENZA MODIFICHE]
```

**Paragrafo 3D facoltativo (proposta, da tenere o togliere a tua scelta):** si aggiunge in fondo al Master
solo quando la scena è in 3D. Per immagini 2D si usa il Master senza aggiunte.

> Real-time low poly 3D world, flat-shaded faceted geometry with chunky bevels, every surface covered with hand-crafted pixel-art textures (16x16 and 32x32 tiles, nearest-neighbor, ordered dithering, 3 to 5 tones per material) and a distinct material identity (plaster, terracotta, wood, wrought iron, glass, stone, fabric, painted metal, water, foliage), with small specular highlight dots, thin dark outlines and warm rim lighting. Rich layered sky with at least five dithered gradient bands, drifting pixel clouds, birds and a glowing sun or moon. Dense, lived-in details: houses with shutters and balconies, laundry, plants, props and animated people with distinct clothes. Stepped toon lighting with emissive windows and lamps. Smooth cinematic camera.

## 4. LA "PASTA" (uguale in tutti i video)

| Voce | Valore fisso |
|---|---|
| Formato | 1080x1920, 30 fps, H.264 yuv420p, AAC 48 kHz, `+faststart` |
| Grana pixel | circa **3-4 px reali** a 1080 di larghezza: render nativo 270x480 (x4) o 360x640 (x3), sempre ingrandito **nearest neighbor** |
| Palette | globale, **massimo 64 colori**, quantizzazione finale con **dithering Bayer** ordinato |
| Luce | **toon a 3-4 gradini**, luce calda dall'**alto-sinistra**, **luce di bordo** (rim) sui contorni, bagliore a gradini su lampade, finestre e punti d'azione |
| Contorni | scuri e sottili (1 px nativo), più chiari sugli spigoli illuminati |
| Superfici | **ogni elemento ha un materiale** (sezione 5); vietato il "colore unico" |
| Lucidi | puntini speculari su ogni materiale lucido (metallo, vetro, acqua, ceramica) |
| Atmosfera | nebbia/foschia a gradini per la profondità (prospettiva aerea), particelle nell'aria (polvere dorata, farina, petali, neve) |
| Ore del giorno | rampe fisse: alba, mattino, giorno, **tramonto** (preferita), notte, neve |

**Spazio: un mondo 3D continuo per ogni video.** Si passa da un'idea all'altra muovendo la camera nello stesso mondo
(tuffo, orbita, tilt, pull-back, whip), non sostituendo una scena piatta con un'altra.
**Regola dei tre piani** sempre: primo piano vicino (grande, parzialmente fuori fuoco), piano medio (soggetto con silhouette leggibile), sfondo (città, paesaggio, cielo).

## 5. MATERIALI (texture procedurali 16x16 o 32x32, rampa di 3-5 toni)

| Materiale | Texture | Come si legge |
|---|---|---|
| Intonaco / stucco | macchie a blocchi, crepe fini | 3-4 toni caldi, dithering, spigoli più chiari |
| Terracotta / tegole | file sfalsate, usura ai bordi | rosso-arancio, ombra bordeaux |
| Travertino / pietra | blocchi irregolari, fughe scure | crema e ocra |
| Sanpietrini | file di piccoli blocchi sfalsati | grigio-viola, riflesso sul bagnato |
| Legno | venature orizzontali | marroni con puntini di luce |
| Ferro battuto | linee sottili scure | quasi nero con un filo di luce |
| Vetro | trasparente, diagonali chiare, bordo luminoso | riflessi bianchi, interno visibile |
| Stoffa / bucato | pieghe a gradini, trama a puntini | colori accesi, ondeggia |
| Metallo verniciato | banda di riflesso, punto speculare | colore saturo, riflesso netto |
| Acqua | onde a gradini, scintille | blu-teal, luccichio |
| Vegetazione | ciuffi a blocchi, foglie sfalsate | 3 verdi, controluce |
| Pelle e vestiti | toni piatti, dithering leggero | ombra marcata, dettaglio minimo |
| Neve / ghiaccio | bianco-azzurro con puntini | ombre blu |

Il materiale decide anche **come reagisce al ritmo**: il metallo pulsa di luce, la stoffa ondeggia, il legno trema appena, l'acqua scintilla, il vetro riflette.

## 6. RICCHEZZA DI SCENA (minimo per ogni inquadratura)

- **Cielo** (quando si vede): almeno **5 fasce** di gradiente dithered (tramonto: viola → magenta → corallo → arancio → oro → crema), sole o luna con alone a gradini, **2 livelli di nuvole** a velocità diverse, **stormi di 5-12 uccelli** (ali 2-3 battiti al secondo, fasi sfalsate), stelle di notte, sagome lontane più chiare (cupole, campanili, colline).
- **Edifici:** facciate con variazione (altezza, colore, tetto, finestre), persiane, balconi con ringhiera, vasi di fiori, tende da sole, insegne senza testo, lampioni, panni stesi, cavi con bandierine, grondaie. Strade con sanpietrini, gradini, panchine, fontanelle.
- **Persone:** almeno **3** per inquadratura di strada o piazza, vestiti e capelli diversi, gesti semplici (salutare, bere, portare borse, ridere).
- **Oggetti di scena:** almeno **8 tipi** (scooter, biciclette, vasi, sedie, tavolini, cassette di frutta, gatti, piccioni, bandiere, lanterne, bottiglie, ombrelloni).
- **Micro-animazioni sempre attive:** bucato, bandiere, fumo/vapore, foglie, luci, acqua, nuvole, ali, tende, fili, particelle.

## 7. TEMPISTICA: LA GRIGLIA (uguale in tutti i video)

- **120 BPM, 30 fps.** 1 battito = **15 fotogrammi** (0,5 s). 1 battuta = 4 battiti = **60 fotogrammi** (2 s). Ottavi = 7-8 fotogrammi. 1 frase = 8 battute (16 s).
- **Ogni evento visivo e sonoro cade su un battito** (o su un ottavo). I cambi di capitolo cadono su una battuta.
- Durata tipica **30-45 s**, sempre multipla di una battuta (2 s).

**Struttura tipo (30-45 s):**
1. **0-2 s** hook: parola effetto + anelli, camera già in moto; questa inquadratura sarà anche l'ultima (loop).
2. **2-4 s** rivelazione del soggetto con whip o tuffo di camera.
3. **4-20 s** 3 capitoli da 5-6 s (badge con numero); nuova mossa di camera ogni 2 s, etichette, almeno un evento a ritmo per capitolo.
4. **20-23 s** "tutto insieme": pull-back che mostra l'insieme.
5. **23-29 s** rampa di velocità a gradini (`x2 FASTER!` a ogni battuta) con contatore o tachimetro, colpo di scena.
6. **ultimi 2-3 s** ritorno alla prima inquadratura: **loop perfetto**.

## 8. CAMERA (una sola grammatica per tutti i video)

- **Una mossa principale per battuta** (2 s) più una **secondaria** sovrapposta (piccolo spostamento laterale o rollio che va e torna).
- Mosse ammesse: dolly, push-in, pull-back, crane, orbita, tilt che segue, pan, tracking, **whip-pan 0,3-0,5 s** (sfocatura solo nella direzione del moto), **tuffo attraverso un oggetto** (per cambiare luogo senza stacco).
- **Ease in e ease out sempre. Vietato il lineare.** Curve: smootherstep (default), ease-in-out sine (derive e mosse lunghe), ease-in-out cubica, ease-out-quart (arrivi), ease-out-back con overshoot 8-12 % (entrate).
- **Mai ferma:** quando una mossa finisce resta una **deriva sine** lentissima.
- **Colpo di camera** sul battito forte della battuta e sugli eventi chiave: campo visivo **-1,5°** (spinta) che rientra in **10-12 fotogrammi**; massimo **uno per battuta**.
- **Tagli netti:** al massimo **1 ogni 5 s**, solo su una battuta.
- Lenti: campo verticale 38-55° (24-35 mm) per i campi larghi, 25-35° (50-85 mm) per i primi piani; cambi di focale lenti e con ease.
- Parallasse sempre visibile; camera mai parallela alla facciata più grande; usare linee di fuga (vicoli, ponti, scalinate).
- **Dosaggio (lezione della prova v4):** con texture fitte anche piccoli spostamenti "pesano" molto. Quindi:
  - mosse corte: **pochi metri per battuta** in una scena di strada (circa 2-4 m di spostamento, rotazioni sotto i 20-25°);
  - la camera **aspetta il soggetto** che le viene incontro invece di inseguirlo in velocità;
  - deriva minima (circa 1-2 cm, 1° di mira);
  - nelle parti più dense usare il **rallentatore** (sezione 9).
- **Time ramping** come nel riferimento: `REAL SPEED` → `SLOWING...` → `4x / 32x / 64x SLOWER` → `x2 FASTER!` a gradini → `REAL SPEED`. Rallentamento con tape-stop, accelerazione con crescendo audio. I cambi di velocità si raccordano in circa 0,4 s (mai a scatto).
- I pixel non devono tremare: con camera lenta, test di 1 s con stabilizzatore (sfarfallio 0 %).

## 9. ANIMAZIONE A RITMO: I COLPETTI

**Livelli ritmici:**

| Livello | Quando | Cosa si muove |
|---|---|---|
| Cassa | ogni battito | luci e finestre pulsano (subito sul battito, senza anticipo), soggetto che "respira" (+3-6 %), saltello di veicoli e personaggi |
| Rullante | battiti 2 e 4 | etichette, parole effetto, anelli, reazioni delle persone |
| Charleston | ottavi | bandiere e bandierine che fremono, scintille, particelle |
| Battuta | ogni 4 battiti | accento grande: nuova mossa di camera, colpo di camera, banner, uccelli che spiccano il volo, cambio di velocità |
| Frase | ogni 8 battute | cambio di capitolo o di luogo |

**Anatomia del colpetto:** anticipo **2 fotogrammi** (-2 %) → attacco **3 fotogrammi** ease-out con il **massimo sul battito** (+4-8 %) → rilascio **9-12 fotogrammi** a molla smorzata (rapporto 0,5-0,7, piccolo rimbalzo di -1 %). Parti morbide (capelli, stoffa, bandiere, foglie) seguono con **2-4 fotogrammi** di ritardo e oscillano più a lungo. Squash and stretch leggero (±6 %) a **volume costante**.

**Perché sembri naturale:**
- variazione con seme fisso: ampiezza ±15 %, fase 0-3 fotogrammi, durata ±10 %; due oggetti vicini non pulsano mai uguali;
- **massimo 3-5 colpetti contemporanei per battuta**; il soggetto ha l'ampiezza piena, lo sfondo la metà;
- fra un colpetto e l'altro nulla è immobile: **respiro** sine con periodo 2-4 s;
- pochi accenti: uno grande per battuta, non a ogni battito;
- ogni impatto grande ha la **firma completa**: scatto con overshoot + parola effetto + **3 anelli** sfalsati di 3 fotogrammi (linea di 1 px che svanisce in 12) + suono.

**Una sola lista di eventi** (tempi in battiti) muove colpetti, grafica e suoni: sono sincronizzati per costruzione.

## 10. LIVELLO GRAFICO (separato dalla scena, mai dentro il mondo)

- **Zone sicure:** niente di importante nel **15 % in alto** e nel **20 % in basso**, tranne HUD (in alto) e firma (in basso a sinistra). La grafica **non copre mai il soggetto** (le parole effetto vanno sopra le teste).
- **HUD in alto:** stato che cambia (`REAL SPEED`, `SLOWING...`, `4x SLOWER`, `x2 FASTER!`), barra a segmenti che si riempie e lampeggia di bianco a ogni cambio di velocità, contatore LCD verde a scatti.
- **Banner titolo:** entrata ease-out-back in **8 fotogrammi** (scende da sopra con overshoot), uscita ease-in in **6**. Capitoli con badge rotondo numerato. Una parola chiave colorata.
- **Etichette:** linea guida che si disegna in **6 fotogrammi**, quadratino finale che pulsa a tempo, la linea segue il pezzo mentre la camera si muove.
- **Parole effetto** (POP!, CLICK!, VROOM!, CIAO!, WOW!, x2): inclinate di 3-8°, entrata con overshoot, restano 12-18 fotogrammi, uscita ease-in.
- Anelli, archi tratteggiati, tachimetro a lancetta, contatore LCD; sfocatura solo sulle parti veloci.
- **Sottotitoli senza riquadro scuro pieno:** bianco con contorno scuro (parola chiave colorata) o riquadro piccolo semitrasparente.
- Tipografia fissa: **pixel serif pesante** (banner), **pixel sans** (HUD, etichette, didascalie), **LCD 7 segmenti** (contatori).
- **Tutti gli ingressi cadono su un battito.**

## 11. MUSICA E SUONI (stessa firma sonora per tutti i video)

- **120 BPM**, chiptune originale "high tone bit", generata in codice.
- **Cassa e sub-basso su ogni battito:** 40-65 Hz con coda breve, corpo 60-250 Hz (la banda più forte).
- Rullante a rumore sui battiti 2 e 4; **charleston** a rumore filtrato sugli ottavi.
- **Melodia:** onde quadre/impulsive (duty 12,5-50 %) e triangolari tra **400 e 1100 Hz**, arpeggi veloci fino a circa 3 kHz; giro di 4 accordi, motivo A per 2 battute poi B.
- **Effetti su ogni evento grafico, sempre sul battito:** pop (frequenza che sale), click, whoosh, ping di scintilla (circa 1,8 e 2,7 kHz), tick del contatore, impatto con anelli (colpo basso + ping).
- **Tape-stop** di circa 1,5 s quando si rallenta; **crescendo di rumore e salita di tono** di 1-2 s a ogni `x2 FASTER!`.
- **Volume:** RMS circa **-15 dB**, picco circa **-2,4 dB** (tolleranza ±2 dB).
- **Ogni video ha audio.** Un video muto non è consegnabile. Con la voce, la musica si abbassa (ducking).

## 12. LOOP E FIRMA

- L'ultima inquadratura coincide con la prima (camera, animazioni e grafica): differenza misurata vicina a zero.
- Firma **@8bititaly** in basso a sinistra, sempre. Didascalia fissa di serie se prevista (es. "how italy must feel like...").

## 13. CONTROLLO QUALITÀ (obbligatorio, automatico)

Comando: `python3 tools/qa_report.py output/<video>.mp4` (parte da solo alla fine di `render.py`).

| Controllo | Obiettivo | Riferimento |
|---|---|---|
| Movimento medio per fotogramma | **5,5-10** | 7,9 |
| Fotogrammi fermi | **< 1 %** | 0 % |
| Tagli netti | **≤ 1 ogni 5 s** | 6 in 32 s |
| Rapporto on/off del battito | **1,03-1,8** | 1,05 |
| Audio RMS | **-17 / -13 dB** | -15,1 |
| Tempo | **120 BPM ±3** | 120 |
| Loop | primo = ultimo fotogramma | sì |

In più: **guardare il foglio di contatto** (1 fotogramma ogni 0,5 s): nessuna inquadratura vuota o piatta, niente compenetrazioni, grafica che non copre il soggetto.

## 14. COME SI LAVORA (con Claude Code sulla repo)

- Repo `italia-8bit-factory`: ogni video è un file **JSON** in `videos/` (scene, camera, eventi in battiti); `python3 render.py videos/<nome>.json` produce MP4, foglio di contatto, controllo qualità.
- Motore del movimento: `engine/motion/` (curve, `BeatClock`, colpetti `Hit`, direttore di camera). Test: `python3 -m pytest tests/v4 -q`.
- Esempio di riferimento v4: `videos/v4_prova_trastevere.json` (5 s, CONSEGNABILE).
- Lavoro su un ramo, un commit per compito, Pull Request senza merge; niente video grandi nei commit.
- **Consegna di ogni passo:** (1) il file da guardare, (2) tre righe in italiano semplice (fatto, funziona, manca), (3) il comando per rigenerarlo, (4) una sola domanda se serve una decisione.

## 15. CHECKLIST PRIMA DI CONSEGNARE

- [ ] Mondo continuo, una mossa di camera per battuta, ease ovunque, niente lineare
- [ ] Ogni elemento ha un materiale; cielo, persone, oggetti e micro-animazioni ai minimi della sezione 6
- [ ] Colpetti a ritmo sui livelli giusti, massimo 3-5 per battuta, firma completa sugli impatti
- [ ] Grafica sul battito, nelle zone sicure, mai sopra il soggetto
- [ ] Audio 120 BPM a specifica, effetti sincronizzati agli eventi
- [ ] Loop perfetto, firma @8bititaly
- [ ] `qa_report.py` = **CONSEGNABILE** e foglio di contatto guardato
