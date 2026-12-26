# CLAUDE.md: regole operative di 8BIT ITALY

**La fonte di verità è la Bibbia: `docs/BIBBIA.md` (v1.13: v1.2 chiusa il 10/12/2026 + eccezioni "Made in Italy" dell'11/12, "Who is Alex Donghi?" del 12/12, "Columbus" v2 e cerchio parlante del 16/12, "Top 10 auto 2026", "La freccia" e voci italiane del 17/12, serie "Italian Artists" del 23/12, "Azienda italiana" del 26/12).** Questo file ne è il riassunto operativo.
Se qualcosa qui contraddice la Bibbia, vince la Bibbia: correggi questo file.

## Eccezione
Il video di **Santa Lucia** (Andrea) si finisce con le regole con cui è nato. I video successivi seguono la Bibbia.

Eccezione del solo video **"Who is Alex Donghi?"** (Giulio, 12/12): "mamma mia", battuta su "French" e parolaccia
ammessi (Bibbia v1.4).

Eccezione del solo video **"Top 10 auto 2026"** (Giulio, 17/12): auto sprite 2D 3/4 frontale su blocchi che salgono,
design vicino al vero senza marchi, targa "8BITITALY", Alex solo nel cerchio parlante (Bibbia v1.7).

Eccezione del solo video **"La freccia, questa sconosciuta"** (Giulio, 17/12): italiano, 90 s, "cazzo" ammesso (audio
intero, `∗` nelle scritte), 3 "Capisci?", Spicchio in macchina, IMPACT alla comparsa del SUV (Bibbia v1.8).

Eccezione del solo video **"Columbus" v2** (Giulio, 16/12): 97 s (95 s dopo la nuova scena 1 del 17/12); Spicchio solo in mare (Bibbia v1.5).

Eccezione del solo video **"Come funziona un'azienda italiana"** (Andrei, 26/12): 94 s, narratore esterno, sottotitoli grandi con parola accesa (Bibbia v1.13).

Eccezione della serie **"Italian Artists Explained in 1 Minute"** (Giulio, 23/12): inglese, 60-70 s, Alex muto con
narratore esterno (che dice "Capisci?"), sottotitoli grandi con parola accesa senza cerchio parlante, scene a libro pop-up con
scritte brevi sui fogli, musica Italo disco, copertina `python3 -m serie.artisti.copertina <artista>`, intro fissa con la ruota di
selezione riusata in ogni episodio (7 s, IMPACT ammesso in apertura e senza Alex), opere simbolo al posto dei ritratti,
voce `af_heart` coi nomi in italiano (Bibbia v1.11). Intro nuova: `python3 -m serie.artisti.ruota <artista>`, guida in
`serie/artisti/LEGGIMI.md`.

## Il flusso
Giulio chiede il video alla chat Claude -> la chat scrive il **prompt video** (modello: Bibbia, sezione 18) ->
Claude Code lo controlla contro la Bibbia, segnala cosa manca, poi storyboard, proof, ok di Giulio, render, QA.

## Con chi lavori
- I capi del progetto sono **Giulio e Andrei**: basta l'ok di uno dei due, si sono già messi d'accordo (Andrei, 25/12).
- **Giulio** lavora da iPad e non è uno sviluppatore. Italiano semplice, risposte brevi; termini o
  frasi in inglese vanno bene quando aiutano.
- Ogni fase consegna un **file da guardare** (MP4 o PNG) in `output/`.
- Distingui sempre fatti verificati, ipotesi e proposte. Le proposte si segnano **[PROPOSTA]** e aspettano l'ok.

## Prima di iniziare (ogni sessione)
1. `git fetch origin main` e unisci `origin/main` nel tuo ramo `claude/...`: si parte sempre dal ramo unico aggiornato.
2. Leggi `docs/BIBBIA.md`; per sapere dove sta una cosa `docs/MAPPA.md`; prima di toccare un asset `docs/APPROVATI.md`.
3. Commit e push **spesso** (il computer della sessione viene cancellato). Nel messaggio scrivi lo stato:
   `PROVA`, `IN REVISIONE` o `APPROVATO`. A fine lavoro proponi a Giulio di unire il ramo in `main`.
4. Quando Giulio approva qualcosa, aggiungilo a `docs/APPROVATI.md` nello stesso commit.

## Regole fisse (dettagli nella Bibbia)
- Tutto disegnato e animato **in codice**: niente AI per immagini o video, niente API a pagamento.
- Niente testo dentro le scene: titoli, sottotitoli, firma e scritte sono un livello grafico separato
  (unica scritta "nell'inquadratura": quella di IMPACT MODE, che è comunque un livello separato).
- Workflow: idea e script -> storyboard (`tools/storyboard.py`) -> proof render -> **ok di Giulio** -> render completo
  -> QA -> consegna -> pacchetto pubblicazione. Mai il render completo prima dell'ok al proof. Mai pubblicare.
- Lingua del video: italiano **o** inglese, scelta per ogni video; mai mescolate.
- Durata: verticali 30, 60 o 90 s; orizzontali 5, 10 o 15 min. La somma delle scene = durata esatta.
- Dopamine Loop in ogni video: hook, curiosità, payoff, open loop.
- **Loop perfetto: obbligatorio in tutti i verticali brevi** (con o senza Alex). Non richiesto negli orizzontali.
- **IMPACT MODE: solo se Giulio lo chiede in fase di scrittura**, solo verticali brevi con Alex, al massimo 1, mai nel primo o nell'ultimo
  fotogramma; scritta col font dei titoli (`engine/gfx/arcade_font.py`).

## Alex Donghi (scheda: `docs/ALEX_BIBBIA.md`)
- Lupo blu, crema, occhi verdi, foulard rosso. Disegno v4 approvato: **non si modifica**.
- **2.5D** (approvato): disegno 2D in codice dentro il mondo 3D, piedi in metri, prospettiva, ombra, luce dell'orario
  (`docs/ALEX_2_5D.md`). **Profondità:** gli oggetti 3D più vicini alla camera passano davanti ad Alex, mai sul muso.
  Niente modello 3D del lupo (esperimento chiuso il 10/12/2026).
- Codice: `characters/alex.py` (viste, rig, espressioni), `characters/alex_anim.py` (animazioni). Colori: palette
  `"notte"`, occhi `"verde"` di `characters/base/lupo_base_v2.py`. Escluso dal grade V3.
- Deve essere **vivo**: gesti liberi in ogni scena in cui compare. Niente urla, niente caricature, "mamma mia" vietato.
- Si prendono in giro le abitudini, non le persone. Chiude con "Capisci?" e occhiolino.
- Test: `python3 -m tests.test_alex`, `python3 -m tests.test_alex_anim`, `python3 -m tests.test_rig`.

## NPC (scheda: `docs/NPC_BIBBIA.md`)
- 6 abitanti senza braccia e gambe (`characters/npc.py`), nuovi NPC sempre da `characters/npc_base.py`.
- Fluttuano 3 px: su in un battito (0,5 s), giù in un battito. Sempre dietro Alex, mai più grandi di lui.
- Test: `python3 -m tests.test_npc`.

## Stile V3 e mondo 3D
- three.js locale (`world/vendor/three`) in Chromium senza schermo (SwiftShader). `world/main.js`: `setup(spec)`,
  `renderFrame([t, tau])`; `engine3d/runner.cjs` -> `engine/web3d.py`. Render deterministico.
- Ambienti: `world/places/<nome>.js` con `create(spec, ctx)` -> `{scene, camera, anchors, update(t, tau), post}`.
  Elenco e stato in `docs/APPROVATI.md`.
- Video 3D come dati: `videos/*.json` col blocco `"world3d"` e `"style": "v3"` (`engine/world_video.py`).
- V3: render 540x960 -> grade "estate mediterranea" + glow + palette di 56 colori **fissa per tutto il video**
  (`video_palette`) -> 360x640 -> 3x nearest = 1080x1920.
  Orizzontale (deciso, da costruire): 960x540 -> 640x360 -> 1920x1080.
- Cielo dalla libreria in ogni video (`"sky": "alba|giorno|tramonto|notte"`); il cielo comanda la luce
  (`styles/lights.json`, `world/lib/lighting.js`).
- `THREE.ColorManagement.enabled = false`. Animazioni d'ambiente periodiche (`loop_period`) per il loop.
- Loghi reali: ammessi solo nel formato "Made in Italy" (Bibbia 13.2, v1.3), su livello grafico separato.
- Vietati (regole invariate anche se il balcone ha ancora cipressi a cono da sistemare più avanti): cipressi a cono appuntito, alberi slavati, cielo pallido, marchi, scritte nelle scene.
- Prova veloce di un fotogramma: `python3 -m tests.still_world videos/<v>.json 0.5 output/x.png`.

## Pixel stabili (non cambiare senza rifare i test)
- Ogni livello è ridisegnato a ogni fotogramma sulla griglia nativa: niente bitmap ingrandite.
- Zoom lenti: dithering fisso sullo schermo + stabilizzatore A->B->A sui pixel lenti.
- Test: `python3 -m tests.test_jitter` (2D, 0 oscillazioni), `python3 -m tests.jitter3d` (3D).

## Grafica (livello separato, `engine/gfx/hud_v2.py` per la V3)
- Safe area: verticale y < 96 e y > 512 (nativi 360x640); orizzontale y < 54 e y > 288 (nativi 640x360).
- **Cerchio parlante** (Bibbia 5.4.1, `engine/gfx/cerchio_parlante.py`): in ogni scena parlata dove chi parla non si
  vede, cerchio (bordo blu Alex, rosso Spicchio) + fumetto al posto dei sottotitoli; dentro x 50-310, y 70-470
  (staccato dai bordi, i social tagliano), in alto o in basso, a sinistra o a destra, **mai sopra Alex**; se va in alto, il titoletto di quel momento si toglie.
- Sottotitoli centrati a y circa 550, sempre presenti (tranne col cerchio parlante); firma `@8bititaly` a x 12, y circa 622.
- Testo SANS 5x7 (`engine/gfx/font.py`), parole `*chiave*` in arancio `#F4AA3C`; asterisco vero = `∗`. Titoli: font ARCADE.

## Audio
- **Voci dei video in italiano (standard, Bibbia 5.6):** Kokoro mescolato, velocità 1,30. Alex 60% `im_nicola` +
  40% `am_michael`; Spicchio 60% `if_sara` + 40% `af_nicole`; parole straniere all'italiana (`PRONUNCIA` in
  `tools/voce_la_freccia.py`). In inglese: Alex `am_michael`, Spicchio `af_nicole`.
- 120 BPM. Chiptune in codice (`engine/audio/synth.py`) oppure traccia muta (`"audio": false`).
- **Gerarchia fissa: VOCE > MUSICA > EFFETTI** (Giulio, 11/12): mentre parla la voce, musica ~17 dB sotto, effetti ancora più sotto.
- Livelli: **-14 LUFS ±1** integrati e **picco reale <= -1,5 dBTP**, misurati sull'MP4.
- Micro-dissolvenze di 20 ms all'inizio e alla fine; `mix_safe()` tiene il picco sotto controllo dopo l'AAC.

## QA
- `python3 -m engine.qa output/<nome>.mp4 [--no-loop] [--muto]`: la esegue anche `render.py` alla fine.
  Esito `CONSEGNABILE` / `NON CONSEGNABILE`. Bloccanti: formato, fps, codec, audio, 120 BPM, loop. Consigli: ritmo v4.
- Il confronto v4 col riferimento (`tools/qa_report.py`) richiede scipy e opencv: solo a mano.
- Guardare sempre il foglio di contatto (un fotogramma ogni 0,5 s).

## Stack ed export
- Python 3 + numpy + Pillow + ffmpeg; Node + Playwright + Chromium per il 3D. Nessun'altra dipendenza nel motore.
- Export: H.264 `yuv420p`, AAC 48 kHz, `+faststart`, 30 fps.

## Comandi utili
```bash
python3 -m engine.envcheck                      # controllo ambiente
python3 render.py videos/<nome>.json            # render (+ foglio di contatto + QA)
python3 -m engine.qa output/<nome>.mp4          # solo QA
python3 -m tools.storyboard videos/<nome>.json v3   # storyboard senza video
python3 -m characters.npc                       # foglio NPC
python3 -m tools.fogli_orari                    # fogli orari degli ambienti
python3 -m pytest tests/v4 -q                   # test della libreria del movimento
```

## Dove trovare il resto
- Dettagli tecnici e storia delle prove: `docs/NOTE_TECNICHE.md`.
- Vecchio CLAUDE.md (regole superate, dettagli tecnici del motore 2D e del video pizza 2D):
  `docs/archivio/CLAUDE_fino_al_2026-12-10.md`.
- Vecchi prompt master v3-v7 e MASTER VISUAL PROMPT: `docs/master/` (solo archivio, autorità minore della Bibbia).
- Reference: `reference/<luogo>/` + `NOTE.md`. Solo ispirazione. Le foto PNG dall'iPad si salvano in JPG (qualità 88).
