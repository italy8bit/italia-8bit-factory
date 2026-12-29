# Manifesto in orizzontale (16:9) [PROPOSTA]

Stato: **PROVA**, primo abbozzo del 29/12/2026. Non approvato, non si pubblica.
> "Abbozziamo il motore orizzontale per Manifesto. Analizziamo i passi e le criticità" (Giulio, 29/12/2026)

Misure della Bibbia (3.4, 5.2, 5.3): griglia 640x360, x3 = 1920x1080, 30 fotogrammi al secondo, 5, 10 o 15 minuti, niente loop obbligatorio.

## Da guardare
| File in `output/manifesto_orizzontale/` | Che cos'è |
|---|---|
| `bill_of_rome_2_orizzontale_prova.mp4` | "The Bill of Rome 2" intero (60 s) in 16:9, con voci e musica vere. È un test: il film pubblicato non cambia. Non è nei commit, si rifà col comando qui sotto |
| `01_confronto.png` | Lo stesso secondo del film in verticale e in orizzontale |
| `02_luoghi.png` | 28 luoghi in campo lungo: 20 vanno bene così, 8 da sistemare (in giallo) |

```bash
python3 -m manifesto.film bill_of_rome_2@orizzontale --prova     # un film finito rivisto in 16:9, senza copiarlo e senza toccarlo
python3 -m manifesto.verifica bill_of_rome_2@orizzontale         # gli stessi controlli, con le misure del 16:9
python3 -m manifesto.guarda bill_of_rome_2@orizzontale 2,8,16.5  # solo alcuni secondi
```
Un film nuovo scrive `"formato": "orizzontale"` nel copione. Chi non scrive niente resta verticale.

## Che cosa c'è già
- **`formato.py`**: tutte le misure che cambiano fra i due formati stanno in un posto solo (griglia, zone sicure, margini, lettere, firma, durate).
- Il disegno 3D funziona a qualsiasi misura e in orizzontale costa **uguale**: 0,25 s a fotogramma in tutti e due i formati (96 fotogrammi, 24 s).
- I piani col nome (`primo`, `mezza`, `totale`...), i sottotitoli, la firma, l'esportazione e `verifica` sanno già il 16:9.
- I film verticali non cambiano: `controllo` dice IDENTICO, e le scritte di tutti gli 8 film sono uguali a prima.

## Criticità
### A. Il disegno e la regia
1. **Quello che si tiene in mano sparisce.** Nei piani stretti si vede meno in basso: il conto di Bruto, centrale nella storia, a 0:23 è fuori campo. Serve un piano nuovo che tenga dentro viso e oggetto.
2. **Mezzo schermo vuoto.** Il viso sta al centro e i lati non dicono niente. In 16:9 va spostato di un terzo, dalla parte opposta a dove guarda, e il fondo deve lavorare.
3. **I piani di spalle.** Chi è di spalle prende un terzo dello schermo (0:23): va ridotto.
4. **Le camere scritte a mano** (8 su 43 in "The Bill of Rome 2", 22 su 48 nella Gioconda) sono pensate per il verticale. L'abbozzo le stringe da solo, ma a 0:40 taglia le teste: in un film nuovo si scrivono apposta.
5. **8 luoghi su 28.** Rotti in campo lungo: `treno`, `vicolo`. Lati da riempire: `campagna`, `montagna`, `mercato`, `foro`, `ufficio`, `teatro`. Non provati: `auto` e gli angoli di camera insoliti.
6. **Titoli.** "ROME, 44 B.C." al centro finisce sopra il tempio. In orizzontale starebbe meglio in alto a sinistra [PROPOSTA].

### B. La durata: qui il motore oggi non basta
Misurato oggi su questa macchina (4 processori, 15 GB di memoria); in corsivo le stime.

| Durata | Tempo di lavoro | Memoria per montare | Colonna sonora |
|---|---|---|---|
| 1 minuto | 8 minuti | 3,5 GB | 14 secondi, 0,9 GB |
| 5 minuti | *circa 40 minuti* | *circa 17 GB: non ci sta* | quasi 5 minuti, 3,8 GB |
| 15 minuti | *circa 2 ore* | *circa 50 GB: impossibile* | *40 minuti o più, circa 11 GB* |

1. **La memoria**: `film.py` tiene tutti i fotogrammi insieme. Va montato e scritto una scena alla volta.
2. **L'audio** cresce col quadrato della durata (5 volte più lungo = 20 volte più lento): va lavorato a tratti.
3. **Il tempo**: la sessione può chiudersi prima della fine. Ogni capitolo va salvato appena pronto, così si riparte da lì.
4. **Il peso**: il verticale di 60 s in piena qualità pesa 103 MB; *5 minuti sarebbero circa 500 MB*. Va bene per YouTube, è scomodo sull'iPad: a Giulio si manda la copia leggera (22 MB al minuto).

### C. Il contenuto: la parte più pesante
- Misurato sui film finiti: circa 1,7 parole al secondo, una battuta ogni 3 secondi, 44 piani in un minuto.
- Con lo stesso passo **5 minuti = circa 500 parole, 95 battute da registrare e più di 200 piani**; 15 minuti = il triplo. La Gioconda ha chiesto 148 prove di voce per 28 battute.
- Il ritmo di uno short non regge 5 minuti: servono capitoli, pause, piani più lunghi (3-5 s) e una promessa che si rinnova. È un modello di copione che non abbiamo.
- Con 5 minuti si vedono le ripetizioni: stessi gesti, stesse comparse, stesse musiche.

### D. YouTube
- **I puntini pesano** e YouTube ricomprime. Va provato un caricamento vero, "non in elenco". Ipotesi da verificare: caricare la stessa griglia x6 (3840x2160) invece di x3, perché YouTube di solito dà più qualità ai video 4K. La Bibbia oggi dice 1920x1080: serve l'ok di Giulio.
- I nostri sottotitoli stanno dove YouTube mette i suoi: se uno li accende si sovrappongono.
- **Copertina**: il preset è 1080x1920, YouTube vuole 1280x720. Va rifatto lo schema, non basta tagliarlo.

## I passi [PROPOSTA]
| | Cosa | Si consegna |
|---|---|---|
| 1 | Abbozzo: formato, sottotitoli, controlli, prova di 60 s | **fatto**, da guardare **[OK]** |
| 2 | Inquadrature del 16:9: viso a un terzo, spalle più piccole, piano "viso e oggetto", titoli a sinistra | la stessa prova, corretta **[OK]** |
| 3 | Film lunghi: montaggio scena per scena (la memoria non cresce più), audio a tratti | niente da vedere: numeri di tempo e memoria |
| 4 | Gli 8 luoghi da sistemare | foglio dei luoghi **[OK]** |
| 5 | Schede di regia, provino delle voci e copertina 1280x720 (oggi solo verticali) | un foglio e una copertina di prova **[OK]** |
| 6 | Modello di copione lungo, a capitoli | il copione del primo video **[OK]** |
| 7 | Primo video da **5 minuti**, un capitolo alla volta | prova animata per capitoli, poi intera **[OK]** |

I passi 2 e 3 vengono prima di tutto il resto. Il 4 si può fare solo sui luoghi che servono al primo video. Il 5 serve prima del 7.
Consiglio: **si parte da 5 minuti**; 10 e 15 solo dopo averne finito uno.
