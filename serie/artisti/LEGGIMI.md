# Serie "Italian Artists Explained in 1 Minute": come si fa un'intro nuova

L'intro è **fissa** (approvata da Giulio il 23/12/2026): 7 s, stile IMPACT, voce C. Cambia solo l'artista.

## Artista già in elenco (10 pronti, voce compresa)
leonardo, michelangelo, raffaello, botticelli, caravaggio, bernini, donatello, canova, modigliani, brunelleschi

    python3 -m serie.artisti.ruota caravaggio

Esce in `output/artisti/`: `intro_caravaggio.mp4` (1080x1920), la copia leggera `_ipad.mp4`, il foglio di contatto, la QA.

## Artista nuovo
1. `artisti.json`: una riga con nome, cognome (può essere vuoto), opera, titolo, voce (sottotitolo) e `fonemi`
   (pronuncia ITALIANA: il nome non si dice mai all'inglese). Va in fondo: l'inizio della ruota usa l'ordine dell'elenco.
2. `opere.py`: una funzione che disegna l'opera su una tela 100x150, aggiunta a `OPERE`. Solo codice, niente foto.
3. Voce (serve Kokoro in `/home/user/voci`, vedi sotto): `python -m serie.artisti.voce <artista>`; controllarla con la
   trascrizione automatica.
4. `python3 -m tests.test_artisti`, poi il comando della ruota. L'opera nuova va approvata da Giulio.

Kokoro (una volta per sessione, solo per voci nuove):

    mkdir -p /home/user/voci && cd /home/user/voci && python3 -m venv .venv --system-site-packages
    .venv/bin/pip install kokoro-onnx soundfile
    # kokoro-v1.0.onnx e voices-v1.0.bin da github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0

## Dentro un episodio
`Intro("leonardo").disegna(i)` dà il fotogramma i (360x640) e `audio("leonardo")` il suo audio. Per il loop, l'ultima scena
fa ripartire la ruota: `posto(t)` con t negativo è la ruota già in corsa prima del primo fotogramma.

## File
- `ruota.py` intro; `opere.py` quadri; `voce.py` narratore; `artisti.json` dati; `episodi/` una scheda per episodio.
- `piazza.mp4`: la piazzetta al tramonto già resa, senza perdita. Così l'intro resta uguale anche se l'ambiente 3D cambia.
- Prove: `ruota <artista> prova 0 2.5 5.1` (singoli istanti), `ruota foglio` (la scelta di tutti in un PNG).

## Il resto dell'episodio: libro pop-up
- `palco.py`: motore (carta, sagome che si alzano, camera, ombre, palette, audio). `scena.py`: costumi di Alex, carte geografiche, passaggi.
- `scena_lettera.py`, `scene_leonardo_a/b/c.py`: le scene di Leonardo. Una scena = una classe con camera, cose di carta, effetti e Alex.
- `python3 -m serie.artisti.prova_scena scene_leonardo_a.Nascita 1.2 3.4` -> alcuni istanti in `output/artisti/_cache/`.
- `python3 -m serie.artisti.episodio scena 5` rifà solo la scena 5; `python3 -m serie.artisti.episodio monta` rimonta tutto e fa la QA.
- `parole.py` ricava i tempi di ogni parola dalla voce; `sottotitoli.py` disegna i sottotitoli grandi sopra le scene, al montaggio.
- Per un nuovo artista: nuovo copione e voce, tempi delle parole, poi un file di scene come quelli di Leonardo.
- `musica.py`: musiche originali da 70 s (quella della serie è `disco`). `python3 -m serie.artisti.episodio finale` fa la versione finale.
- **Copertina:** `python3 -m serie.artisti.copertina <artista>` (senza nome: tutte). Nome e opera da `artisti.json`; facoltativi `costume` ed `espressione` di Alex.
- `luce.py`: pittura a rilievo e raggio di luce (Caravaggio). `python3 -m serie.artisti.clip <artista> <file.Scena> <nome>` fa una scena sola con voce e musica; `python3 -m serie.artisti.ascolto <artista>` il file da ascoltare.
- Episodio di un altro artista: aggiungere il nome in `ARTISTI` e le scene in `scene()` di `episodio.py`, poi `... episodio scena 1 2 3 <artista>` e `... episodio monta <artista>`. `luce.Buia` = scena a lume di lampada con raggi.
- `marmo.py`: statue di marmo a rilievo, blocco grezzo, crepe e `schegge()` per rompere una texture in pezzi (Michelangelo). `scene_michelangelo_a.Chiara` = scena alla luce del giorno.
