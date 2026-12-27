# "Il vecchio italiano" (60 s): copione e prompt

**Stato: copione, ambienti, cappello, musica e voci APPROVATI (27/12/2026); storyboard IN REVISIONE.** Testo, durata, finale e IMPACT vengono dalla chat del Progetto con Giulio
(conversazione incollata il 27/12). Il file originale `prompt_video_vecchio_italiano.md` non è mai arrivato nel repo:
camere, gesti e tempi fini di quel file **mancano** e qui sono [PROPOSTA].

## Dati
Verticale 9:16, **60 s**, italiano, V3, Alex narratore da documentario, il Nonno come "specie". IMPACT MODE: sì, uno,
"AI MIEI TEMPI!" (scena 7). Loop perfetto. Nessun dato reale: è satira. Niente marchi.

## Copione (approvato nella chat)
| # | Tempi | Luogo | Testo |
|---|---|---|---|
| 1 | 0-4 | Cantiere | **Alex** (sottovoce): Il vecchio italiano. Non sa niente... ma te lo spiega. |
| 2 | 4-12 | Soggiorno | **Alex:** Vive nel presente. Contro la sua volontà. / **Nonno:** Una volta sì che si stava bene! / **Alex:** Avevano il bagno in cortile. |
| 3 | 12-22 | Divano, poi bar | **Nonno:** Alla tua età io lavoravo! / **Alex:** Infatti è in pensione da trent'anni. / **Nonno** (al bar da tre ore): Sono distrutto. |
| 4 | 22-32 | Soggiorno | **Nonno:** Di Internet non mi fido! / **Alex:** Poi legge che domani spengono il sole... e avvisa trentasette gruppi. / **Nonno:** Pronto? Pronto?! / **Alex:** Quello è il telecomando. |
| 5 | 32-40 | Bar | **Uomo:** Ho la febbre. / **Nonno:** Non sono un medico, ma... latte e miele. / **Uomo:** E la macchina non parte. / **Nonno:** Latte e miele. |
| 6 | 40-48 | Armadio | (cade la valanga di sacchetti) **Nonno:** Non si sa mai! / **Alex:** Ha il caricabatterie del '98. Il telefono, no. |
| 7 | 48-60 | Cantiere | **Alex:** Per fortuna io sono diverso. Io sono moderno. (passa il bimbo col telefono) Sempre con quel telefono! / IMPACT: AI MIEI TEMPI! / silenzio, gli cade in testa il cappello di paglia / **Nonno:** Benvenuto. / **Alex** (piano, occhiolino): ...Capisci? / la camera torna sul Nonno: loop |

Gag visive: 37 bustine escono dal telefono; al bar le tazzine vuote aumentano; l'armadio trema con la didascalia
"ARMADIO: NON APRIRE" (livello grafico separato, mai nella scena).

## Musica
Commedia all'italiana, la banda del paese pedina il Nonno: contrabbasso pizzicato, mandolino, fisarmonica, fischiettio.
Agguato in punta di piedi -> esplosione alla valanga -> stop totale dopo "AI MIEI TEMPI!" -> fischiettio e loop.

## Controllo con la Bibbia
- A posto: 60 s (4+8+10+10+8+8+12), lingua unica, IMPACT richiesto e lontano dal primo e ultimo fotogramma, "Capisci?" e occhiolino, niente loghi.
- Quando Alex parla e non si vede: cerchio parlante (5.4.1).
- **Eccezioni approvate il 27/12** (solo per questo video): il Nonno è protagonista e in alcune scene sta davanti o da
  solo (gli NPC di regola stanno dietro Alex); Alex alza la voce su "Sempre con quel telefono!" e sull'IMPACT (regola: niente urla).
- Il cappello è un accessorio: il disegno di Alex non cambia, le orecchie restano fuori (2.13).

## Prima fase (richiesta da Giulio)
Solo immagini ferme di cantiere, armadio e cappello, provino musicale di 15 s, campioni delle voci. Poi si aspetta l'ok.
- `python3 -m tools.vecchio_fermi` | `python3 -m engine.audio.song_vecchio` | `python3 -m tools.voce_vecchio`

## Scelte approvate (27/12/2026, "voce 1 nonno, voce 2 uomo, va tutto bene, ok passa alla storyboard")
- Voci: Nonno = NONNO 1, Uomo = UOMO 2 (`tools/voce_vecchio.py`, `SCELTE`); registrate in `audio/voice/vecchio_italiano/`.

## Storyboard (IN REVISIONE)
27 riquadri in `output/vecchio_italiano/storyboard_1.png` e `_2.png`, tempi e camere in `tools/storyboard_vecchio.py` (`R`).
Ogni battuta registrata sta nel suo riquadro. Alex resta nel cerchio fino a 48 s: si vede in scena solo nel finale [PROPOSTA].
Nuovo: stanza `bar` in `world/places/interni.js` (tazzine contate con `spec.tazze`).
- `python3 -m tools.voce_vecchio registra` | `python3 -m tools.storyboard_vecchio`
