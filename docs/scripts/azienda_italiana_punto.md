# Azienda italiana: punto della situazione per Giulio

**Scritto nella notte del 26/12/2026**, dopo l'ultima sessione con Andrei. Da qui prosegue Giulio.
Tutto il lavoro sta nel ramo `claude/tender-fermat-mlsw7y`, **non ancora in `main`**.

## Cosa ha chiesto Andrei
- Il video 1 **non è chiuso**: ci si lavora ancora, con le correzioni di Giulio.
- Si parte dal **video intero da 1:30**, poi si mostrano a Giulio le ultime scene. **Lo yacht è quella che ad Andrei piace di più.**
- Come procedere lo decidono Giulio e Claude Code.

## Da guardare, in quest'ordine
1. `output/azienda/06_prova_intera_ipad.mp4`: video 1 intero, 90 s, sottotitoli grandi della serie artisti. Controllo tecnico superato.
2. `output/azienda/08_prova_yacht_ipad.mp4`: lo yacht, 10 s.
3. `output/azienda/08_prova_alex_alle_17_ipad.mp4`: Alex alle 17:00, 10,5 s.
4. `output/azienda/08_prova_da_solo_ipad.mp4`: "Mi sono fatto da solo", 11,5 s.

Le scene 2-4 sono staccate e **non sono nel video 1**.

## Già deciso
- Alex è il dipendente; finale con le dimissioni e l'azienda nuova identica (loop); voci bene; musica a scelta di Claude Code.
- Tono: si prendono in giro le idee, non le persone. Alex più animato e sicuro di sé.
- Yacht: il disegno piace ad Andrei ("spacca"). **I dialoghi no:** la battuta non è abbastanza chiara e non rende l'idea dello sfruttamento.

## Ancora aperto
- Ok ai sottotitoli grandi e alle correzioni del disegno di Alex (orecchie, ghigno).
- Correzioni di Giulio sul video 1.
- Uno o due video. Andrei ha proposto due video e la divisione qui sotto gli è piaciuta, ma niente è ancora approvato nei dettagli.
- L'audio è stato misurato, non ascoltato: va sentito.

## [PROPOSTA] Due video
- **Video 1, il dipendente:** quello che c'è, con le correzioni. La battuta "Io ho lo yacht" nomina soltanto lo yacht.
- **Video 2, "Come funziona il capo italiano":** le tre scene di prova più quelle nuove.

### [PROPOSTA] Yacht riscritto
> **Capo** (sembra in ufficio): Ragazzi, c'è crisi. Dobbiamo fare tutti dei sacrifici.
> *Si allarga: yacht, aperitivo, Alex che rema.*
> **Alex:** Capo... ma lo yacht?
> **Capo:** È aziendale.
> **Alex:** E io?
> **Capo:** Pure tu.
> **Narratore:** Siamo tutti sulla stessa barca. Cambia solo chi rema.
> *Suonano le 17:00. Alex molla la corda.*
> **Alex:** Il turno è finito. E pure io.

Alex se ne va, lo yacht resta fermo in mezzo al mare e il capo ricomincia: "Ragazzi, c'è crisi..." (loop).

### [PROPOSTA] Scaletta del video 2
1. Apertura: "Ragazzi, c'è crisi", da vicino. Lo yacht si scopre solo alla fine.
2. "Si è fatto da solo": il 1962 in bianco e nero (già pronto).
3. La sua giornata: arriva alle 11, "Traffico". Caffè, pranzo di lavoro. Alle 16:59: "Riunione!"
4. La riunione: due ore per decidere quando fare la prossima.
5. Venerdì sera: "Quando hai un attimo. Subito."
6. L'aumento: "Ti do di più: la mia fiducia." Stacco al supermercato: "Contanti o carta?" "Fiducia."
7. Finale: lo yacht.

## Per chi ci lavora
- Copione e tempi del video 1: `docs/scripts/azienda_italiana.md`. Motore: `tools/proof_azienda.py`, parti in `tools/azienda/parteN.py`.
- Scene di prova: `tools/prove_azienda.py`, `tools/azienda/prova_a.py` / `prova_b.py` / `prova_c.py`, `world/places/yacht.js`, voci in `audio/voice/azienda/prove/`.
- I fotogrammi già resi non sono salvati nel repo: in una sessione nuova vanno rifatti (video intero: circa 27 minuti con 4 processi).
