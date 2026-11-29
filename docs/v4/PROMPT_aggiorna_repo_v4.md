# PROMPT PER CLAUDE CODE: aggiornare la repo alla versione v4 (3D continuo, ritmo, audio, QA)

Prima di incollare questo prompt, carica nella repo (da GitHub nel browser: *Add file → Upload files*) questi file nella cartella `docs/v4/`:
- `MASTER_v4_analisi_e_aggiornamento.md`
- `baseline_metrics.json`
- `tools/analyze_video.py` (mettilo in `tools/` alla radice della repo)

Se la repo ha già i video di prova, mettili in `reference/` (`proto_trastevere.mp4`, `pizza_margherita.mp4`, `Video-10939.mp4`). Se non puoi, va bene lo stesso: servono solo per il confronto.

Incolla tutto quello che c'è sotto la riga nella chat di Claude Code.

---

## 0. CONTESTO

Sei il CTO e lo sviluppatore principale di **ITALIA 8-BIT VIDEO FACTORY** (8BIT ITALY, firma @8bititaly). La repo contiene già il motore dei video pixel art in codice (con livello grafico, audio e rendering). Dobbiamo portarla alla **versione v4**, per far assomigliare i nostri video al video di riferimento "spazzolino" (Video-10939): mondo 3D continuo, camera cinematografica, animazioni a ritmo con ease in e ease out, dettagli di scena ricchi, materiali pixel, audio chiptune a 120 BPM.

**Leggi prima di tutto** `docs/v4/MASTER_v4_analisi_e_aggiornamento.md`: contiene l'analisi dei tre video (misure incluse) e le regole nuove. **È la specifica.** In caso di dubbio vale quel documento.

**Regole del progetto (restano valide):**
- Tutto è creato in codice. Nessun generatore di immagini o video AI, nessuna API a pagamento, nessun modello o texture scaricato.
- **Il MASTER VISUAL PROMPT non va modificato.** Le aggiunte per il 3D (sezione B1 del documento) sono una **proposta** non ancora approvata: salvale come file separato `docs/master/master_visual_prompt_3d_proposta.md`, senza toccare il Master originale.
- L'utente lavora da iPad mini e non è uno sviluppatore: spiega ogni risultato in italiano semplice e consegna file da guardare (MP4, PNG).
- Prima di ogni compito scrivi in 3-5 righe cosa farai. Dopo ogni compito testa davvero, correggi, riassumi. Non dichiarare completato nulla che non hai provato.
- Se una scelta importante non funziona, dillo e proponi alternative: non cambiare stack senza il mio ok.

## 1. GIT

1. Prima di lavorare, guarda la struttura della repo (`git status`, `git log --oneline -n 10`, elenco cartelle) e riassumila in 5 righe.
2. Crea un ramo `feat/master-v4`. Un commit per compito, con messaggi chiari in italiano.
3. **Non fare push su `main` e non fare merge.** Alla fine apri una Pull Request con titolo "Master v4: 3D continuo, ritmo, audio, QA" e una descrizione breve (cosa cambia, come si prova, risultati delle misure).
4. Non committare video grandi: aggiungi `output/` e `*.mp4` al `.gitignore`. Committa solo piccoli PNG di confronto in `docs/v4/confronti/` (massimo 1 MB ciascuno).
5. Nessun segreto o token nei file.

## 2. COMPITI (in ordine)

### Compito 1: documentazione e regole
- Copia/aggiorna `CLAUDE.md` con le regole v4 in forma breve (griglia 120 BPM = 15 fotogrammi, ease obbligatorio, mondo continuo, ogni elemento ha un materiale, audio obbligatorio, QA obbligatoria prima di consegnare).
- Aggiorna `README.md` con un capitolo "Controllo qualità" che spiega in italiano semplice come lanciare `python3 tools/analyze_video.py output/mio_video.mp4`.
- Crea `docs/master/MASTER_v4_testo_da_incollare.md` con le sezioni B2-B9 del documento (il testo che l'utente incollerà nelle istruzioni del progetto Claude).

### Compito 2: strumento di controllo qualità
- Verifica che `tools/analyze_video.py` funzioni (dipendenze: numpy, scipy, opencv-python, ffmpeg) e aggiungi `requirements-qa.txt`.
- Crea `tools/qa_report.py`: lancia l'analisi su un video, confronta con `docs/v4/baseline_metrics.json` e produce un **foglio di contatto** (1 fotogramma ogni 0,5 s) più un testo di esito in italiano. Esito "NON CONSEGNABILE" se fallisce uno dei controlli della sezione B8.
- Inserisci la QA come ultimo passo automatico di `render.py` (o equivalente).

### Compito 3: libreria del movimento (colpetti naturali)
Crea un modulo `engine/motion/` (nomi liberi, adatti alla struttura esistente) con:
- **Curve di easing:** smootherstep, ease-in-out cubica, ease-in-out sine, ease-out-quart, ease-out-back (overshoot regolabile 8-12 %), molla smorzata (rapporto 0,5-0,7). Nessuna transizione lineare in tutto il motore: se serve una funzione lineare, deve essere esplicito e commentato.
- **Orologio del ritmo (`BeatClock`):** 120 BPM, 30 fps, battito = 15 fotogrammi, battuta = 60. Funzioni: fase del battito, numero di battuta, "prossimo battito", suddivisioni a ottavi.
- **Componente `Hit`** (il colpetto): anticipo di 2 fotogrammi, attacco di 3 con ease-out, massimo **sul battito**, rilascio di 9-12 fotogrammi con molla smorzata, movimento secondario in ritardo di 2-4 fotogrammi, squash and stretch leggero a volume costante. Parametri: ampiezza, livello (cassa, rullante, charleston, battuta, frase), materiale.
- **Variazione deterministica:** ampiezza ±15 %, fase sfalsata 0-3 fotogrammi, durata ±10 %, con seme fisso (stesso video → stessi movimenti).
- **Movimento di fondo (respiro)** con sine, periodo 2-4 s, per ogni oggetto.
- **Limite di densità:** al massimo 3-5 colpetti contemporanei per battuta, gerarchia soggetto > sfondo.
- **Test automatici** (pytest o equivalente): nessuna curva lineare usata nei percorsi, il massimo del colpetto cade sul battito ±1 fotogramma, la variazione è ripetibile con lo stesso seme.

### Compito 4: direttore di camera cinematografico
- Estendi il sistema di camera esistente: percorsi con **ease in e ease out sempre**, mossa principale ogni battuta (2 s) più mossa secondaria sovrapposta, **colpo di camera sul battito forte** (+1,5° di campo visivo o +2-3 % di spinta che rientra in 10-12 fotogrammi).
- Mosse: dolly, orbita, crane, tilt che segue un elemento, pan, tracking, push-in, pull-back, whip-pan (0,3-0,5 s, sfocatura solo sulla direzione del movimento), **tuffo attraverso un oggetto** per passare da un luogo all'altro senza stacco.
- Deriva lenta (sine) quando una mossa è finita, così la camera non si ferma mai.
- Sposta le transizioni di scena dai tagli netti a **percorsi di camera continui nello stesso mondo** dove possibile. Massimo 1 taglio netto ogni 5 s, solo su una battuta.
- Verifica che i bordi e le texture non tremino con camera lenta (test di 1 secondo).

### Compito 5: ricchezza di scena e materiali
- **Libreria dei materiali** (`materials`): ogni materiale della tabella B3 (intonaco, terracotta, travertino, sanpietrini, legno, ferro battuto, vetro, stoffa, metallo verniciato, acqua, vegetazione, pelle e vestiti, neve) con texture procedurale 16x16 o 32x32, rampa di 3-5 toni, dithering Bayer, punto speculare, regole di contorno. **Ogni oggetto del mondo deve dichiarare il suo materiale**: se manca, il motore dà errore.
- **Luce a bande:** luce direzionale calda alto-sinistra, luce di bordo (rim), bagliore a gradini su lampade e finestre accese, quantizzazione finale su palette globale di massimo 64 colori.
- **Sistema cielo:** almeno 5 fasce dithered, sole o luna con alone a gradini, 2 livelli di nuvole a pixel che scorrono, **stormi di uccelli** (5-12, ali a 2-3 battiti al secondo con fasi sfalsate), stelle di notte, sagome lontane in prospettiva aerea. Preset: alba, mattino, giorno, tramonto, notte, neve.
- **Generatore di facciate italiane** con variazione (altezza, colore, tetto, finestre), persiane, balconi con ringhiera, vasi, tende da sole, insegne senza testo, panni stesi, cavi con bandierine, lampioni.
- **Persone:** generatore di personaggi a blocchi con vestiti e capelli diversi, cicli di camminata e gesti, folla a basso costo. Minimo 3 persone per inquadratura di strada o piazza.
- **Oggetti di scena:** almeno 8 tipi per inquadratura (scooter, biciclette, vasi, sedie, tavolini, cassette, gatti, piccioni, bandiere, lanterne, bottiglie, ombrelloni).
- **Micro-animazioni sempre attive** (bucato, bandiere, fumo, foglie, luci, acqua, nuvole, ali, tende, particelle nell'aria).
- **Controllo di densità:** un test che conta in ogni inquadratura cielo (fasce, nuvole, uccelli), persone, tipi di oggetti e micro-animazioni, e segnala se manca qualcosa rispetto alla sezione B4.

### Compito 6: livello grafico come nel riferimento
Aggiorna HUD, banner, etichette, parole effetto, anelli, tachimetro e sottotitoli secondo la sezione B6 del documento:
- HUD con stato che cambia, barra a segmenti che lampeggia di bianco al cambio, contatore LCD a scatti;
- banner con entrata ease-out-back di 8 fotogrammi e uscita ease-in di 6;
- etichette con linea guida che si disegna in 6 fotogrammi e segue il pezzo con la camera;
- parole effetto inclinate con overshoot, anelli concentrici (3 anelli sfalsati di 3 fotogrammi, linea di 1 pixel che svanisce in 12);
- sottotitoli senza riquadro scuro pieno (contorno scuro o riquadro piccolo semitrasparente), mai sopra il soggetto.
Tutti gli ingressi cadono su un battito.

### Compito 7: audio a specifica
Aggiorna il sintetizzatore (numpy, nessun file esterno) secondo la sezione B7:
- 120 BPM, **cassa e sub-basso su ogni battito** (40-65 Hz con coda breve, corpo 60-250 Hz), melodia chiptune a onde quadre/impulsive (duty 12,5-50 %) e triangolari tra 400 e 1100 Hz con arpeggi veloci fino a circa 3 kHz, "ping" a circa 1,8 e 2,7 kHz per etichette e contatori, charleston a rumore filtrato sugli ottavi;
- effetti su ogni evento grafico, sempre sul battito: pop, click, whoosh, ping di scintilla, tick, impatto con anelli;
- **tape-stop** di circa 1,5 s nel rallentamento, **crescendo di rumore e salita di tono** nei gradini `x2 FASTER!`;
- master a **RMS circa -15 dB, picco circa -2,4 dB** (±2 dB);
- gli eventi audio vengono generati **dalla stessa lista di eventi** che muove i colpetti e il livello grafico, così sono sincronizzati per costruzione.
- Voce fuori campo ancora opzionale (non attiva), con ducking quando ci sarà.

### Compito 8: ri-renderizzare i due video di prova e misurare
Con tutto quanto sopra:
1. **Scooter a Trastevere** (mondo 3D low poly, vicolo con bandiera tricolore e bandierine): non più una sola mossa di 4,6 s, ma un video di **circa 20-24 s** con la camera che attraversa il vicolo in più mosse da 2 s (volo dall'alto, discesa sotto le bandierine, orbita attorno allo scooter, tuffo sul primo piano dei due passeggeri, pull-back), colpetti a ritmo (bandierine, luci, persone, scooter, uccelli), **audio completo**, HUD e banner, etichette, **loop** (ultima inquadratura = prima). Didascalia fissa "how italy must feel like..." e firma @8bititaly.
2. **Pizza Margherita** come **cucina 3D continua** (non più scene piatte): la camera vola da un piano di lavoro all'altro, gli ingredienti entrano con overshoot a ritmo, la mozzarella si scola, l'impasto lievita con time ramping, forno con guscio di vetro traslucido, vapore a tempo. Stessi capitoli e testi del video precedente (inglese con sottotitoli italiani, nessuna voce, loop).
3. Lancia `tools/qa_report.py` su entrambi e confronta con la baseline. **Obiettivi:** movimento medio 5,5-10, fotogrammi fermi < 1 %, tagli netti al massimo 1 ogni 5 s, rapporto on/off 1,03-1,8, audio presente con RMS tra -17 e -13 dB e 120 BPM, loop verificato.
4. Genera per ciascuno un foglio di contatto (1 fotogramma ogni 0,5 s) e **guardalo tu per primo**: se vedi scene vuote, piatte, compenetrazioni o tremolii, correggi prima di consegnarmelo.

## 3. CHECKLIST FINALE (da eseguire prima della Pull Request)

- Test automatici verdi.
- `tools/qa_report.py` mostra "CONSEGNABILE" per entrambi i video.
- Nessun elemento senza materiale, nessuna curva lineare nei percorsi, nessun testo disegnato dentro il mondo 3D.
- Zone sicure: niente di importante nel 15 % in alto e nel 20 % in basso; HUD e sottotitoli non coprono il soggetto.
- Il MASTER VISUAL PROMPT originale è **identico** a prima (confronto con `git diff`).
- `.gitignore` aggiornato, nessun file grande nei commit.
- Pull Request aperta, **non fatta merge**.

## 4. COSA CONSEGNARMI

Alla fine di ogni compito: (1) il file da guardare, (2) tre righe in italiano semplice su cosa è stato fatto, cosa funziona, cosa manca, (3) il comando per rigenerarlo, (4) una sola domanda se serve una mia decisione.

Parti dal **Compito 1** e prosegui in ordine. Dopo il **Compito 4** fermati un attimo e mostrami un breve test (una scena con camera, ritmo e audio) prima di costruire il resto.
