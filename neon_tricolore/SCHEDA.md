# NEON TRICOLORE (stile a parte)

Stato: **PROVA, lavoro dietro le quinte** (Giulio, 26/12/2026). Lo stile ufficiale resta la V3 e la Bibbia non cambia.
Per usarlo in un video da pubblicare serve l'ok di Giulio.

## Cosa ha detto Giulio
- 25/12: stile completamente diverso dalla V3, pixel art a tema Italia, più futuristico e semplice; video che stanno in
  piedi anche senza Alex che racconta. "Molto interessante. Salvalo nel main come una cosa a parte."
- 26/12: "Teniamo solo la prima versione pixelata. Cancella il motore nuovo" (la versione solida, senza pixel: cancellata).
- 26/12: vari elementi, oggetti, case, persone con mani e braccia, tutto traslucido, colori "verde bianco rosso o azzurro
  scelto". "Ogni scena verrà diretta con camera e luce e descrizione di cosa succede nella scena. I video dovranno essere
  fluidi, dinamici." Fase di sperimentazione: animazioni brevi e fogli di prova.
- 26/12, dopo aver visto fogli e filmati: "Tutto bellissimo. Non mi convince solo la tonalità dei colori." Ha dato lui i sei
  colori qui sotto: "Per caption base bianca e evidenzia in giallo (Sun)".

## Colori (Giulio, 26/12/2026) - IN REVISIONE, foglio `png/13_colori.png`
| Dove | Nome | Colore |
|---|---|---|
| Elementi | Navy | `#101B35` (sfondo, pavimento, muri interni, capelli, occhi) |
| Elementi | Blue | `#347FAF` |
| Elementi | Green | `#399565` |
| Elementi | Tomato | `#D94F45` |
| Caption, base | Ivory | `#F2E9D8` |
| Caption, parola in evidenza | Sun | `#EAB957` |

- Ogni colore ha 7 toni: al centro il suo, le ombre vanno verso il Navy, le luci verso l'Ivory. Per questo stanno bene insieme.
- **Bianchi degli elementi [PROPOSTA]**: Giulio non li ha indicati. Usano l'Ivory in luce e un grigio freddo in ombra.
- Il Sun sta **solo** nelle caption, mai sugli elementi: così l'evidenza resta forte. Bordo delle lettere sempre Navy.
- Tutti i colori stanno in `colori.py`. Forme, luci e puntini non cambiano di un pixel: si scambia solo la tavolozza.
  I colori del 25/12 si rivedono mettendo `NEON_COLORI=neon` davanti al comando.
- I fogli 01-12, le schede di regia e i due filmati hanno ancora i colori del 25/12: si rifanno dopo l'ok di Giulio.

## Regole visive
- Sfondo Navy. Quattro famiglie di colore, 7 toni l'una: verde, bianco, rosso, azzurro. In più il blu scuro
  per pavimento, muri interni, occhi, scarpe. Nessun altro colore: la tavolozza è chiusa (vedi Colori).
- Tutto traslucido: dietro un oggetto si vede quello che c'è, tinto. Le case sono di vetro: si vedono solai, lampadine, scale.
- Bordo di 2 px attorno a ogni elemento, nel tono scuro della sua famiglia (1 px fra le parti interne).
- Luci e ombre calcolate. Ombre marcate. **La luce tinge**: bianco, pavimento e muri blu prendono il colore della lampada.
- Tutte le sfumature sono a puntini (dithering): alone attorno alle cose, bordi delle ombre, ombra dietro ai testi.
- Griglia nativa 360x640, poi x3 = 1080x1920, 30 fotogrammi al secondo.
- Pochi elementi per inquadratura: se la scena è piena, la luce sceglie cosa guardare.

## Codice dei colori [PROPOSTA]
Verde, bianco e rosso raccontano persone e luoghi. **L'azzurro ha un solo significato per video**, deciso prima di
cominciare: nel "Caffè sospeso" è solo il caffè lasciato pagato. "In piazza" invece lo usa libero (acqua, vestiti, piatti):
i due filmati servono anche a confrontare le due strade.

## Come si dirige una scena
Ogni scena ha una riga in `regie/<film>.json`: **cosa succede, camera, luce, suono, testi, da quando a quando**.
Da lì escono sia il video sia la scheda di regia (`png/regia_<film>_N.png`): tre fotogrammi, la piantina vista dall'alto
con il percorso della camera, e le quattro righe di descrizione. Si approva la scheda, poi si fa il video.

**Camera, otto movimenti** (li mostra il filmato "In piazza"): orbita, insegue, schiaffo, gru, dall'alto, attraversa,
vertigine, volo.
**Luci, otto** (foglio 12): finestra (il giorno che entra), lampadina (casa, intimità), controluce (arriva qualcuno), taglio
(un dubbio), candela (la sera a due), neon (la notte, il guaio), azzurra (il mare, l'attesa), tricolore (la festa).
**Scie**: per una frustata si scrive `"mosso": [da, a]` nella scena; le righe di pixel si allungano come nei fumetti.

## Persone
18 personaggi con braccia, mani con 5 dita, ginocchia e gomiti che si piegano; 31 gesti a tempo di musica (che vuoi, boh, bacio,
uno, due, ok, stop, brinda, suona, impasta, gira la pizza, guida, palleggia...). Teste grandi, facce semplici, pelle bianca
come il marmo. **Valgono solo qui**: gli abitanti della V3 restano senza braccia e gambe (Bibbia 2.16).

## Testi, musica
- Font proprio, solo maiuscolo, con À È É Ì Ò Ù € ° ♥ →. Titoli 30-44, caption 26-34, sottotitoli 13-18. Parola chiave fra
  `*asterischi*`: è sempre Sun, il resto Ivory. Le parole si accendono come neon, una per battito. Margine di 26 px ai lati, perché i social tagliano.
- Musica originale scritta in codice per ogni film (`regie/<film>_musica.py`), 120 BPM, mandolino e sintetizzatore.

## Filmati di prova
| Film | Durata | Cosa prova |
|---|---|---|
| `caffe_sospeso` | 30 s, loop | Una storia senza voce: 8 scene, testi, musica, codice dei colori |
| `piazza` | 24 s, loop | Un solo piano sequenza con gli 8 movimenti di camera (i 3 "tagli" segnati dal QA sono movimenti molto veloci, non stacchi) |
| `clip_moka.py` | 5 s, muta | La prima clip (25/12), col disegno originale lento |

I video sono in `clip/` ma non nei commit (circa 65 MB l'uno, più la copia leggera `_ipad.mp4`): si rifanno con un comando.

## Fogli (`png/`)
01-05 i fogli originali del 25/12 (regole, elementi, luci, mondo, font). 06 oggetti, 07 strada e natura, 08 case e monumenti,
09 persone, 10 mani e gesti, 11 font, 12 luci, 13 colori nuovi, `regia_*` le schede di regia.

## File e comandi
- `js/disegno.js` disegna (stesso aspetto della prima versione, molto più veloce); `js/palco.js` scena, camera, curve di
  movimento; `js/elementi/` la libreria; `scene/` le scene; `regie/` le regie e le musiche.
- `colori.py` tutti i colori, testi compresi. `testi.py`, `font.py`, `suono.py`, `film.py` (montaggio), `schede.py` (schede di regia), `fogli2.py` (fogli 06-13).
- La prima versione resta come riferimento: `scena.glsl`, `render.cjs`, `fogli.py`, `clip_moka.py`.
```bash
python3 -m neon_tricolore.film piazza              # video intero (circa 4 minuti)
python3 -m neon_tricolore.film piazza --bozza      # bozza piccola e veloce
python3 -m neon_tricolore.film piazza --scene 3    # una scena sola
python3 -m neon_tricolore.schede piazza            # schede di regia
python3 -m neon_tricolore.fogli2 luci              # un foglio (oggetti strada case persone gesti font luci colori)
python3 -m engine.qa neon_tricolore/clip/piazza.mp4
```
Cambiare testi, musica o colori non ridisegna niente; cambiare una scena ridisegna solo quella.

## Dubbi aperti (per Giulio)
1. Un quarto colore indebolisce il tricolore: per questo l'azzurro va usato con un significato.
2. Con pochi colori, caffè, vino e pomodoro sono tutti rossi: si riconoscono dalla forma, non dal colore.
3. Tutti hanno la pelle bianca "marmo": è uniforme, ma i personaggi si distinguono solo da vestiti, capelli e gesti.
4. Il rischio più grande è che dopo dieci video si somiglino tutti: serve una luce dominante diversa per ogni video.
5. Alex: qui non c'è. Se deve entrare, va deciso come (il suo disegno approvato non si tocca).
6. Con i colori del 26/12 lo stile è più "manifesto italiano d'epoca" e meno "neon futuristico". Più elegante e più riposante,
   ma la tazzina azzurra del "Caffè sospeso" brilla meno.
7. La parola in evidenza ora è sempre gialla: si legge meglio, ma "SOSPESO" non ha più lo stesso colore della tazzina.
8. Green e Tomato hanno la stessa luminosità: chi è daltonico li confonde (era così anche prima). Li separano bordi e ombre:
   mai affidare un significato alla sola coppia verde/rosso.
9. I puntini pesano: circa 65 MB per 30 secondi. I social ricomprimono: da provare una volta su un telefono vero.
