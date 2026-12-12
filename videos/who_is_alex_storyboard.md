# Storyboard: Who is Alex Donghi? (IN REVISIONE, 12/12/2026)

## Decisioni di Giulio (12/12/2026)
- Approvate le proposte 1 (occhiali giù da 2,5 a 28,0), 2 (zampa su a ogni parola), 3 (NPC "in piedi" in spiaggia),
  5 (nessun sottotitolo dove non c'è voce: 0-3 s e 28-30 s), 6 (Alex seduto al tavolo nelle scene 4a e 4b).
- **Nessuna freccia** per il tasto follow.
- Musica: **chiptune in codice**, la crea Claude Code (`engine/audio/song_who_is_alex.py`).
- Voce: da moduli gratuiti, pulita, incisa, simpatica, a tempo. Kokoro (locale, Apache 2.0): 3 campioni
  (`output/who_is_alex/voce_*.m4a`). **Scelta di Giulio: `am_michael`** (12/12). Non si accelera: pause minime tra i
  pezzi 0,04 s, lista da 20,50 s; così "Capisci?" va da 27,97 a 28,72 s (non 27,3-28,0): occhiolino lì, poi a 28,8
  rialza gli occhiali e beve (sorso a 29,0), il dolly out finisce comunque a 30,0. Tempi veri: `audio/voice/who_is_alex/pezzi.json`.
- Etichette: ogni parola con uno sprite in codice con contorno e la parola ARCADE sopra: FOOD = piatto di pasta,
  HISTORY = elmo romano, CULTURE = bandiera italiana (sventola), STATS = grafico (`engine/gfx/sprite_etichette.py`,
  foglio `output/who_is_alex/etichette.png`). Entrano una per volta col blip, con la voce: 20,50 / 21,15 / 21,86 / 22,54 s.
- Audio di prova completo (voce am_michael + musica + effetti + mare): `output/who_is_alex/audio_prova.m4a`
  (`python3 -m tools.audio_who_is_alex`): -14,2 LUFS, -2,4 dBTP, 120 BPM; musica 16,2 dB sotto la voce mentre parla.

Prompt della chat del 12/12/2026 + reference di Giulio per camera e inquadrature
(`reference/who_is_alex/storyboard_ref.jpg`). Eccezioni approvate da Giulio: Bibbia v1.4, "Eccezione: Who is Alex Donghi?".
Immagine: `output/who_is_alex/storyboard.png`; riquadri a 1080x1920 in `output/who_is_alex/storyboard_riquadri/`.
Generatore: `python3 -m tools.storyboard_who_is_alex`. Accessori: `python3 -m characters.alex_accessori`
-> `output/who_is_alex/accessori.png`.

## Dati
- Durata **30,0 s** (900 fotogrammi). Verticale 9:16, 1080x1920. Inglese. Con Alex. IMPACT MODE: no. Loop: sì.
- Ambienti: spiaggia **nuova** (`world/places/spiaggia.js`, PROVA), vicolo (`world/places/vicolo.js`, approvato),
  piazzetta (`world/places/piazzetta.js`, approvata) con il tavolo del bar in PROVA (`spec.tavolo`, compare solo se
  richiesto: senza, la piazzetta resta identica). Cielo: giorno.
- Musica: da confermare. Voce: da consegnare.

## Controllo del prompt contro la Bibbia
| # | Cosa | Esito |
|---|---|---|
| 1 | Somma delle scene | 30,0 s: ok. Tutti i tagli cadono sul battito (5,0 / 10,5 / 17,5 / 20,5 / 23,0). |
| 2 | "Mamma mia", battuta su "French", parolaccia | Contro Bibbia 2.2 e 1.4, ma **approvate da Giulio** (12/12): annotate in Bibbia v1.4. |
| 3 | Reference | Alex marrone con "ALEX" sulla maglia, insegna "BAR", NPC a cubi: contro Bibbia 2.3 e 3.8. Usata **solo** per camera e inquadrature. |
| 4 | Asterischi di "f\*\*\*" | Il font non aveva l'asterisco: aggiunto (`∗` nei testi dell'HUD = asterisco vero, `*parola*` resta il colore accento). |
| 5 | Lingua | Tutto in inglese; "mamma mia" e "Capisci?" sono scelta narrativa (Bibbia 1.3). |
| 6 | Voce | Manca. Tempi da controllare con la voce vera: la battuta 6 (14 parole + pausa in 4,0 s) è stretta. |
| 7 | Musica | Da scegliere: chiptune in codice o traccia muta. |
| 8 | Tic del foulard (scena 4a) | Nella Bibbia è ancora "da fare" (2.11): va costruito. |
| 9 | "Conta con la zampa" (4b) | Le zampe non hanno dita (né pollice): **[PROPOSTA]** alza la zampa a ogni parola, un'etichetta per volta. |
| 10 | Occhiali e "occhi sinceri" / occhiolino | Con gli occhiali su gli occhi non si vedono. **[PROPOSTA]** a 2,5 li abbassa e li tiene abbassati fino a 28,0 (gli occhi verdi si vedono da sopra), poi li rialza: torna uguale al primo fotogramma. |
| 11 | NPC in spiaggia dall'alto | Gli NPC hanno solo le viste davanti e dietro. **[PROPOSTA]** camera dall'alto un po' inclinata e NPC "in piedi" come nella reference (trucco 2.5D). |
| 12 | Freccia "follow" (TOLTA: Giulio, 12/12) | Il tasto follow cambia posto: TikTok a destra a metà schermo, Reels e Shorts in basso a sinistra (dentro la safe area). **[PROPOSTA]** freccia a destra, a metà altezza, che punta in basso a destra, senza scritta. |
| 13 | Sottotitoli senza voce (0-3 s, 28-30 s) | La Bibbia li vuole sempre presenti. **[PROPOSTA]** lì nessun riquadro, così primo e ultimo fotogramma sono puliti per il loop. Da decidere. |
| 14 | Scene 4a e 4b | **[PROPOSTA]** Alex resta seduto al tavolo (stessa piazzetta, continuità), cambia solo la camera. |
| 15 | Alex disteso e seduto | Nessun disegno nuovo: disteso = vista "davanti" sdraiata sul telo (camera dall'alto); seduto = vista "davanti" con le gambe nascoste dalla tovaglia (maschera di profondità). |
| 16 | NPC al tavolo | Fluttuano dietro le sedie, più indietro di Alex (mai più grandi di lui), senza braccia: non impugnano i calici. |

## Scene
| # | Tempo (s) | Funzione | Camera | Alex / NPC | Voce / sottotitolo | Suono | Transizione |
|---|---|---|---|---|---|---|---|
| 1 | 0,0-2,0 | Hook | Dall'alto, ferma fino a 0,5; zoom veloce 0,5-2,0 | Disteso sul telo, occhiali su, calice pieno; NPC che passeggiano | - | Mare, voci, whoosh | - |
| 2 | 2,0-5,0 | Hook | Primo piano dall'alto | 2,5 abbassa gli occhiali; parla | "So... who the f∗∗∗ am I?" (3,0-5,0) | Mare | Taglio sul battito |
| 3 | 5,0-10,5 | Identità | Carrellata laterale (vicolo, 0,6 m/s) | Cammina di profilo; guarda in camera; petto in fuori su "Italy"; NPC dietro | "My name is Alex Donghi and... mamma mia... yes... I'm from Italy." | Passi a tempo | Taglio |
| 4 | 10,5-13,5 | Cuore | Totale del tavolo (piazzetta) | Seduto con 3 NPC; gesticola | "Of course I love food. I love football." | Brindisi leggero | - |
| 5 | 13,5-17,5 | Cuore | Zoom veloce a 13,5 fino al primo piano | Su "mum": sorriso vero, occhi sopra gli occhiali | "And... my mum... the best girl in the world!" | Musica più dolce | Taglio |
| 6 | 17,5-20,5 | Missione | Primo piano frontale | Guarda in camera, si sistema il foulard | "I'm here to teach you *everything* about Italy." | Accento musicale | Cambio camera |
| 7 | 20,5-23,0 | Missione | Primo piano laterale | Si gira verso la camera; zampa su a ogni parola | "Food. History. Culture. Statistics..." + FOOD, HISTORY, CULTURE, STATS (ARCADE) | Un blip per parola | Whip-pan |
| 8 | 23,0-27,0 | Invito | Primo piano dall'alto (spiaggia) | Disteso, calice a metà; freccia follow | "So unless you're French, or you put pineapple on pizza... hit that follow button." | Spiaggia | - |
| 9 | 27,3-28,0 | Open loop | Fermo | Pausa, "Capisci?" basso, occhiolino | "Capisci?" | - | - |
| 10 | 28,0-30,0 | Loop | Dolly out fino alla vista della scena 1 | Rialza gli occhiali, beve: il calice torna pieno | - | Mare; la musica torna alla prima nota | Loop |

## Loop
A 30,0 s la camera è di nuovo la vista aerea della scena 1, Alex ha gli occhiali su e il calice pieno, onde e NPC
hanno cicli che si chiudono in 30 s (ciclo dell'onda: 6 s). Differenza primo/ultimo fotogramma <= 3.

## Da costruire e far approvare prima del proof
1. Spiaggia (`world/places/spiaggia.js`): PROVA nello storyboard.
2. Occhiali da sole e calice di spritz (`characters/alex_accessori.py`): PROVA, foglio `output/who_is_alex/accessori.png`.
3. Tavolo del bar (`world/places/piazzetta.js`, `spec.tavolo`): PROVA.
4. Maschera di profondità (`world/main.js`, `soloDavanti`): il tavolo e le sedie passano davanti ad Alex e agli NPC.
5. Ancora da fare: tic del foulard, gesto degli occhiali (su/giù animato), bere dal calice, camminata con lo sguardo
   in camera, onde e NPC a ciclo di 30 s, voce, musica.
