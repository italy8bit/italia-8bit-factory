# NEON TRICOLORE (stile a parte)

Stato: **PROVA** del 25/12/2026. Giulio: "Molto interessante. Salvalo nel main come una cosa a parte."
Non sostituisce la V3 e non cambia la Bibbia: per usarlo in un video serve l'ok di Giulio.

## Idea di Giulio
Pixel art a tema Italia, in veste più futuristica e semplice da rappresentare: palette semplificata e video che
stanno in piedi anche senza Alex che racconta.

## Regole visive della prova
- Sfondo blu scuro `#0A1130`. Elementi solo verdi, bianchi o rossi, traslucidi. Nessun altro colore.
- Bordo di 2 px attorno a ogni elemento, nel tono scuro della sua famiglia (1 px tra le parti interne).
- Pochi elementi. Luci e ombre calcolate; ombre nette, che prendono un po' del colore dell'oggetto.
- Glow esterno con dithering. Griglia nativa 360x640, poi x3 = 1080x1920.
- Font proprio, bold, angoli tagliati: bianco base, verde parola chiave, rosso enfasi. Titoli 30-36, caption 18,
  sottotitoli 12, note 10. Testi sempre su livello separato.

## File
- `png/`: 01 regole, 02 elementi, 03 luci, 04 mondo (e i 3 fotogrammi singoli), 05 font.
- `scena.glsl` forme, luci, ombre; `render.cjs` disegno; `motore.py` palette, bordo, glow; `font.py`; `fogli.py`.
- Rifare i fogli: `python3 -m neon_tricolore.fogli [stile|elementi|luci|mondo|font]`.

## Da decidere
Movimento, voce e musica, formato dei video, eventuale presenza di Alex, tono diverso per caffè e vino.

## Clip di prova: moka (25/12/2026, IN REVISIONE)
`python3 -m neon_tricolore.clip_moka` -> `clip/moka_prova.mp4` (non nei commit) e `clip/moka_prova_contatto.png`.
5 s, 1080x1920, 30 fps, muta, in loop: la moka fa un giro, una lampada le orbita attorno e sposta luce e ombre.
Sfarfallio (pixel che fanno A->B->A): 839 per fotogramma su 230.400 senza stabilizzatore, 9 con. Giunta del loop
come un passo normale (1,72 contro 1,76). Disegno completo: circa 2 minuti.

## Versione "solida", senza pixel art (25/12/2026, IN REVISIONE)
Chiesta da Giulio: stesso stile, ma solidi definiti, luci, ombre, materiali con texture e consistenze. Solo fogli.
- Fogli: `png/06_solido_materia.png` (scena + 8 materiali), `png/07_solido_elementi.png` (i 12 oggetti).
- Stessa palette e stesse forme. Il bordo di 2 px sparisce (gli oggetti si staccano con luce, riflessi e glow morbido).
  Calice, basilico e taglio del Colosseo ridisegnati per questa versione.
- Codice: `solido.glsl` (raggi di luce, materiali), `render_solido.cjs`, `solido.py`.
  Rifare: `python3 -m neon_tricolore.solido [materia|elementi] [--bozza]`. Lento: da minuti a decine di minuti per foglio.
