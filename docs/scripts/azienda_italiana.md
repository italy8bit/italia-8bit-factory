# Come funziona un'azienda italiana: copione e storyboard

**Stato: IN REVISIONE** (25/12/2026). Idea e materiale di Andrei. Verticale, italiano, **90 s**, stile V3.

- **Decisioni di Andrei:** Alex è il dipendente; il finale è con le dimissioni.
- **Bersaglio:** la mentalità del vecchio capo, non gli imprenditori in generale. Narratore serissimo, fuori campo.
- **Finale (approvato da Andrei, 25/12):** Alex si dimette, si gode il sole, poi entra nell'azienda nuova: stesso ufficio, stesso capo con un'altra cravatta. Scattano le 17:00 e il video ricomincia (loop).
- **[PROPOSTA] cerchio parlante del capo:** bordo oro.
- **[PROPOSTA] personaggi nuovi:** capo, figlio, collega, capo 2 (`characters/npc_azienda.py`). Ambiente nuovo: `world/places/ufficio.js`.
- **Musica:** marcetta seria e goffa a 120 BPM (`engine/audio/song_azienda.py`), scelta lasciata a Claude Code. IMPACT MODE: non richiesto.
- Le cifre degli stipendi (1.400, 1.500, 1.800 euro) sono satira, non dati statistici.

## Le 5 parti (metodo di Andrei: una alla volta, poi si uniscono)
1. reato e puntualità (0 - 16,4 s) | 2. malattia e carriera (- 41,0) | 3. famiglia e traduttore (- 57,3) | 4. ferie e collega (- 72,7) | 5. dimissioni e azienda nuova (- 90)

Ogni parte ha il suo file (parte 1 in `tools/proof_azienda.py`, le altre in `tools/azienda/parteN.py`). Rifarne una: `python3 -m tools.proof_azienda tutto N`; pochi fotogrammi: `pezzo DA A`, poi `monta N`.

## Dopamine Loop
- Hook: il "reato" di uscire in orario. Curiosità: le regole, una più assurda dell'altra. Payoff: "Mi dimetto". Open loop: l'azienda nuova è identica.

## Copione con i tempi della voce

### 1. Il reato
- `00.38` **Narratore:** In Italia esiste un reato che nessun codice riporta: uscire dal lavoro in orario.
- `05.28` **Capo:** Dove vai? Sono ancora le cinque!
- `07.33` **Alex:** Ma il turno è finito.

### 2. La puntualità
- `09.72` **Narratore:** Prima regola: la puntualità. Si arriva dieci minuti prima. Gratis.
- `14.12` **Narratore:** Il titolare, invece, arriva quando può.

### 3. La malattia
- `17.17` **Capo:** Trentanove di febbre? Ma mezza giornata riesci a venire?
- `20.56` **Narratore:** La salute è importante. Ma basta coprirsi bene. Il titolare ha avuto il raffreddore nell'ottantasette, e non ha mai smesso di lavorare.
- `28.49` **Capo:** Questo è lo spirito giusto!

### 4. La carriera
- `30.87` **Narratore:** La carriera richiede pazienza. Dopo cinque anni, cento euro in più. Dopo venti, forse, responsabile.
- `36.98` **Capo:** Ragazzi, vi presento il nuovo responsabile!
- `39.55` **Figlio:** Piacere, sono arrivato lunedì.

### 5. La famiglia
- `41.80` **Capo:** Ragazzi, qui siamo una famiglia!
- `43.72` **Narratore:** E in famiglia ci si aiuta. Soprattutto con gli straordinari non pagati.

### 6. Il traduttore
- `48.32` **Narratore:** Per capire il capo, serve un traduttore.
- `50.79` **Capo:** Ti devi fare le ossa.
- `52.81` **Capo:** L'aumento? Vediamo più avanti.
- `55.15` **Capo:** Siamo tutti sulla stessa barca.

### 7. Le ferie
- `58.26` **Alex:** Vorrei una settimana di ferie ad agosto.
- `60.47` **Capo:** Ad agosto? Proprio quando c'è da lavorare?

### 8. Il collega modello
- `63.39` **Narratore:** E poi c'è il collega modello. Per lui, chi esce puntuale è un traditore della patria.
- `68.10` **Collega:** Trentacinque anni, mai un giorno di malattia! I giovani non hanno più voglia di lavorare.

### 9. Le dimissioni
- `73.45` **Alex:** Mi dimetto.
- `74.76` **Capo:** Dopo tutto quello che abbiamo fatto per te?
- `77.19` **Alex:** Vorrei solo essere pagato meglio. E avere una vita.

### 10. L'azienda nuova
- `80.85` **Narratore:** Il lavoro nobilita l'uomo. Soprattutto quando non gli lascia il tempo di fare nient'altro.
- `86.10` **Capo:** Benvenuto! Qui siamo una famiglia.
- `88.38` **Alex:** Capisci?

## Inquadrature
| # | Da - a (s) | Cosa si vede | Scritta |
|---|---|---|---|
| 1a | 0.00 - 4.82 | HOOK: scattano le 17:00, tutti si girano | 17:00 |
| 1b | 4.82 - 7.14 | Il capo gli spunta alle spalle |  |
| 1c | 7.14 - 8.51 | TITOLO | COME FUNZIONA UN'AZIENDA ITALIANA |
| 2a | 8.51 - 13.59 | Alex timbra all'alba, ufficio vuoto | 07:50 GRATIS |
| 2b | 13.59 - 16.41 | Il titolare arriva col SUV, con calma | 10:40 |
| 3a | 16.41 - 20.29 | Il capo telefona: cerchio parlante |  |
| 3b | 20.29 - 23.73 | Al lavoro con 39: plaid, termometro, ghiaccio | 39 DI FEBBRE |
| 3b2 | 23.73 - 28.11 | Ricordo eroico in seppia: naso rosso | 1987 |
| 3c | 28.11 - 30.19 | Il capo è fierissimo | SPIRITO GIUSTO! |
| 4a1 | 30.19 - 32.72 | La pianta è un germoglio | ANNO 1 1.400 EURO |
| 4a2 | 32.72 - 34.62 | Stessa inquadratura: crescono pianta e carte | ANNO 5 1.500 EURO |
| 4a3 | 34.62 - 36.52 | La pianta è un albero, lui è sempre lì | ANNO 20 1.800 EURO |
| 4b | 36.52 - 41.04 | Il figlio del titolare, arrivato lunedì | RESPONSABILE |
| 5a | 41.04 - 43.50 | Tutti in posa: la foto di famiglia | FAMIGLIA ♥ |
| 5b | 43.50 - 47.56 | Lui resta, il SUV se ne va | 21:15 |
| 6b | 47.56 - 52.16 | TRADUTTORE 1: il capo parla, sotto esce la verità | = TI PAGHERÒ POCO |
| 6c | 52.16 - 54.50 | TRADUTTORE 2 | = NON SUCCEDERÀ |
| 6d | 54.50 - 57.28 | TRADUTTORE 3: accanto c'è il modellino | = IO HO LO YACHT |
| 7b | 57.28 - 62.71 | Le ferie: anche il padre nel quadro lo fissa | AGOSTO?! |
| 8a | 62.71 - 67.83 | Il collega modello: scrivania perfetta, già lì | 07:20 |
| 8b | 67.83 - 72.69 | Alex esce puntuale | TRADITORE! |
| 9a | 72.69 - 74.23 | La lettera | MI DIMETTO |
| 9b | 74.23 - 79.94 | Il capo non ci crede |  |
| 10a | 79.94 - 85.42 | Fuori, al sole: finalmente libero (piazzetta approvata) | LIBERO! |
| 10b | 85.42 - 87.84 | Lavoro nuovo: stesso ufficio, cambia solo la cravatta | AZIENDA NUOVA |
| 10c | 87.84 - 90.00 | LOOP: scattano le 17:00, si riparte da 1a |  |

## Materiale tenuto per altri video
Traduttore del capo (serie), tipi di colleghi, riunioni, ferie e telefono aziendale.

## Comandi
`python3 -m tools.voce_azienda`, `python3 -m tools.storyboard_azienda`, `python3 -m tools.storyboard_azienda animatica`
