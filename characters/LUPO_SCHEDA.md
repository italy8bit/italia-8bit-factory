# Lupo 8BIT ITALY: scheda modulare del personaggio

Immagini (tutte disegnate in codice, niente AI): `output/lupo/`

| File | Cosa contiene |
|---|---|
| `00_indice.png` | tutti i fogli in un'unica immagine |
| `01_model_sheet_tpose.png` | fronte, profilo, retro in T-pose, fondo crema, senza testo (il model sheet "pulito") |
| `02_proporzioni_articolazioni.png` | griglia a teste, perni delle articolazioni, ossa e anelli di piega |
| `03_corpo_arti_coda.png` | vista esplosa (parti separate), gomito e ginocchio piegati, 5 pose della coda |
| `04_mani_piedi.png` | 8 pose della mano (dorso e palmo), piede davanti / profilo / pianta / tallone |
| `05_testa_componenti.png` | testa fronte / tre quarti / profilo / retro, occhi, sopracciglia, bocche, orecchie |
| `06_espressioni.png` | 9 espressioni chiave con le stesse proporzioni |
| `07_pose_prova.png` | 6 pose di gesto + 4 fotogrammi chiave della camminata |
| `08_palette_regole.png` | palette chiusa con i codici colore e le regole di stile |

Rigenerare: `python3 -m characters.lupo_sheets` (1 secondo). Test: `python3 -m tests.test_lupo`.

## Assunzioni (dichiarate)
- **Stile**: mascotte cartoon espressiva, pixel art 16-bit (anni '90), forme semplici e grosse, nessun realismo.
- **Destinazione 3D**: modello **low poly animato** per il motore 3D del progetto (three.js in `world/`,
  materiale toon a 4 gradini, contorni e palette fissa come i luoghi già fatti). Blender come strumento di
  modellazione e rig, esportazione **glTF (.glb)**. Uso: animazione (camminata, gesti, reazioni), non render statico.
- **Misure**: unità = 1 testa = 40 px nei fogli. In 3D: 1 testa = 0,40 m se il lupo è alto 1,40 m (scala libera,
  le proporzioni no).
- **Mani**: 3 dita + pollice. **Piedi**: 3 dita, grandi. **Coda**: 4 ossa.

---

## 1. Struttura e proporzioni (T-pose / A-pose)

**Altezza totale** 3,5 teste dal suolo alla sommità del cranio (le orecchie sporgono di altre 0,5 teste).

| Parte | Misura (teste) | Note |
|---|---|---|
| Testa (cranio) | 1,0 alta, 1,05 larga (1,3 con i ciuffi delle guance) | grande, quasi sferica |
| Orecchie | 0,52 alte | perno alla base, a ±0,3 teste dal centro |
| Collo | molto corto, nascosto dalla bandana | |
| Torace | 1,0 alto, 1,0 largo alle spalle | a pera, petto in fuori |
| Bacino | 0,9 largo, 0,5 alto | |
| Gambe (anca-caviglia) | 1,18 (coscia 0,62, stinco 0,55) | corte e tozze, coscia grossa |
| Piedi | 0,7 lunghi | grandi |
| Braccia (spalla-polso) | 0,7 (braccio 0,38, avambraccio 0,32) | |
| Mano | 0,5 | grande da cartoon (1,35 volte la misura "anatomica") |
| Coda | 1,0 lunga, 0,5 di spessore massimo | radice sottile, gonfia a metà |

**Punti di articolazione** (altezza dal suolo in teste, vista frontale; marcati in teal nel foglio 02):
- collo 2,48 / spalle 2,22 (a ±0,42 dal centro) / gomiti, polsi sulla linea delle spalle in T-pose
- bacino 1,5 / radice della coda 1,45 (dietro) / anche 1,4 (a ±0,24) / ginocchia 0,78 / caviglie 0,22

**Postura neutra**: T-pose per il model sheet; per il rig meglio **A-pose a 45°** (foglio 07, prima posa):
spalle meno schiacciate, la piega ascellare resta pulita. Gambe leggermente aperte (5°), piedi paralleli.

## 2. Corpo e arti

- **Ogni parte ha il suo contorno** (foglio 03, vista esplosa): testa, bandana, torace, bacino, braccio,
  avambraccio, mano, coscia, stinco, piede, coda. In 3D = mesh unica, ma i **tagli di piega** cadono
  esattamente tra queste parti.
- **Braccia**: tubi che si assottigliano (spalla 0,37, gomito 0,30, polso 0,25 di diametro in teste).
  Spalla a sfera (deltoide tondo) per ruotare senza "pizzicare".
- **Gambe**: coscia larga (0,52) che si stringe al ginocchio (0,36) e alla caviglia (0,28). Ginocchio
  piegabile fino a 120° senza compenetrazione (foglio 03).
- **Torace / bacino**: due volumi separati con una "vita" in mezzo: è lì che si piega la schiena.
  Pancia e petto crema sono **colore**, non geometria (stessa mesh).
- **Pelo**: solo 4 zone di ciuffi a punta (guance, nuca, petto sotto la bandana, coda). Il resto è liscio:
  in low poly i ciuffi sono pochi triangoli sporgenti, mai pelo vero.
- **Coda**: catena di 4 ossa, punta crema (ultimo 22%). Pose: riposo, felice (su), allerta (orizzontale),
  paura (tra le gambe), curiosa (a S).
- **Bandana**: anello rigido attorno al collo + nodo davanti + 2 lembi corti (1 osso ciascuno). Da dietro si
  vede solo la fascia.

**Regole di piega (anti-deformazione)**:
- 3 anelli di spigoli (edge loop) per ogni articolazione: uno sul perno, uno prima, uno dopo (foglio 02, destra).
- Gomiti e ginocchia: volume "di riserva" sul lato esterno (la forma è già un po' gonfia lì).
- Le pieghe non attraversano mai la pancia crema o il muso: i confini di colore restano su parti rigide.

## 3. Mani e piedi

- **Mano**: palmo ovale + 3 dita a salsiccia (2 falangi) + pollice (2 falangi). Dorso marrone, palmo crema
  con un cuscinetto centrale e cuscinetti sulle punte delle dita (colore "cuscinetti").
- **Pose base** (foglio 04): aperta, rilassata, pugno, presa (attorno a un bastone), indica, pollice su,
  artigli (entusiasmo/minaccia scherzosa), aperta col palmo (saluto, "boh?").
- **Piede**: grande e tondo, 3 dita segnate da 2 tacche; pianta con cuscinetto centrale e 3 cuscinetti delle
  dita. Il piede in 3D ha 2 ossa (caviglia + dita) per la spinta nella camminata.

## 4. Testa, occhi ed espressioni

**Componenti** (foglio 05):
- **Occhi**: grandi, ovali verticali, bianco + iride ambra grande + pupilla scura + 2 riflessi (grande in alto
  a sinistra, piccolo in basso a destra). Stati: aperto, socchiuso, spalancato, strizzato, felice (arco ^),
  chiuso, sguardo a destra / in alto. In 3D: occhi come **texture scambiabili** (o sfere schiacciate con
  palpebra a parte).
- **Palpebre**: una linea dritta che scende (0-100%) e si può inclinare: verso il naso = grinta,
  verso l'esterno = tristezza.
- **Sopracciglia**: ciuffi scuri e spessi, estremità interna larga, punta esterna a ciuffo. Si alzano,
  si abbassano, si inclinano (arrabbiato, preoccupato) e possono essere asimmetriche (scettico, sorrisetto).
- **Muso e bocca**: muso corto crema, naso nero lucido a ovale. 8 bocche: sorrisetto (la firma del personaggio,
  angolo destro all'insù), sorriso a "w", risata con canini e lingua, "oh!", piatta, delusa, denti stretti,
  linguaccia.
- **Orecchie**: un perno alla base, rotazione verso l'esterno: avanti (-10°), dritte (0°), di lato (30°),
  indietro (70°), basse (100°). Si muovono **sempre** con l'emozione.

**Espressioni chiave** (foglio 06), cosa cambia:

| Espressione | Occhi / palpebre | Sopracciglia | Bocca | Orecchie |
|---|---|---|---|---|
| Neutra (sicura) | aperti, palpebra 18% | dx un po' alzato | sorrisetto | quasi dritte |
| Felice | aperti pieni | alzate, interne su | sorriso "w" | leggermente aperte |
| Entusiasta | archi felici ^ ^ | molto alzate | risata con canini | in avanti |
| Sorpresa | spalancati, pupille piccole | altissime | "oh!" | in avanti, tese |
| Curiosa / dubbiosa | sguardo in alto a dx | asimmetriche (dx su) | sorrisetto a sx | una dritta, una di lato |
| Determinata | palpebra 38% inclinata verso il naso | basse, inclinate (V) | denti stretti | di lato (30°) |
| Prepotente (bossy) | palpebra 45%, sguardo di lato | inclinate, dx alzato | sorrisetto | dritte |
| Triste | palpebra inclinata all'esterno, sguardo giù | interne in su | delusa | basse (70°) |
| Ammiccante | uno chiuso, uno aperto | asimmetriche | linguaccia | dritte |

## 5. Regole di coerenza per il 3D e il movimento

- **Stile**: colori pieni dalla palette chiusa (foglio 08), luce calda da alto-sinistra, 4 toni a gradini,
  contorno scuro sottile. In three.js: materiale toon a 4 gradini + post-filtro contorni + palette 64 colori
  già presenti in `world/lib/pixel.js`.
- **Low poly**: circa 1.500-2.500 triangoli. Testa e mani hanno più dettaglio (è dove guarda lo spettatore).
- **Scheletro** (circa 40 ossa): bacino, 2 spina, collo, testa, mascella, 2 orecchie, 4 coda, 2 bandana;
  per lato: spalla, braccio, avambraccio, mano, 3 dita x 2 + pollice x 2, coscia, stinco, piede, dita del piede.
- **Volto**: occhi, sopracciglia e bocca come texture o forme sovrapposte scambiabili (come i fogli 05-06);
  niente deformazione della faccia per le espressioni: si scambiano gli stati.
- **Movimento secondario** (rende il lupo "vivo"):
  - orecchie: seguono la testa con 2-3 fotogrammi di ritardo e rimbalzano un po';
  - coda: onda che parte dalla radice e arriva alla punta (follow-through), sempre in movimento lieve;
  - bandana: i 2 lembi oscillano dopo i movimenti del busto;
  - spalle: si alzano nei gesti (boh?, evviva), la testa si inclina verso il gesto.
- **Camminata** (foglio 07): 4 pose chiave per passo (contatto, abbasso, passaggio, alto); braccia opposte
  alle gambe; il corpo si abbassa nel contatto e si alza nel passaggio (circa 3 px su 140).
- **Mai**: cambiare le proporzioni tra un foglio e l'altro, aggiungere colori fuori palette, mettere testo
  sul personaggio.

---

## 6. Prompt modulari pronti all'uso

Le immagini di questo progetto sono disegnate in codice; i prompt servono se vuoi lavorare le parti in un
altro strumento. Sono in inglese (rendono meglio nei generatori e negli strumenti 3D), con il titolo in italiano.
Ogni prompt inizia con lo stesso **blocco identità**: copialo sempre, così il lupo non cambia.

**Blocco identità (da incollare all'inizio di ogni prompt)**
```
Same character: a cheeky, bossy cartoon wolf mascot, 3.5 heads tall, big round head, short snout,
large amber eyes, thick dark eyebrow tufts, pointed ears, big fluffy tail with cream tip.
Dark chocolate-brown fur, light cream muzzle, cheeks, chest, belly and inner ears, black nose,
red bandana knotted in front with two short flaps. Hands: three fingers and a thumb. Big feet.
16-bit pixel art, crisp pixel edges, thin dark outlines, 4-tone stepped shading, warm light from
top left, ordered dithering, plain flat cream background (#F3E8CF), no text, no logo.
```

**1. Proporzioni e T-pose (rig)**
```
[identity block] Orthographic character turnaround for rigging: front, right profile and back views
side by side, T-pose with arms straight out, palms down, legs 5 degrees apart, same height, same ground
line. Head = 1 unit, total height 3.5 units, legs 1.2 units, arms 0.7 units plus big hands.
Clear separation at shoulders, elbows, wrists, hips, knees, ankles and tail root. No perspective.
```

**2. Corpo e arti (vista esplosa)**
```
[identity block] Exploded view of the body parts, front view, each part separated by a small gap and
with its own outline: head, bandana, chest with cream belly, pelvis, upper arms, forearms, hands,
thighs, shins, feet, tail. Tapered tube limbs: thick thighs, narrow ankles, round shoulder joints.
```

**3. Braccia e gambe piegate**
```
[identity block] Model sheet of one arm bending at the elbow (0, 45, 90, 130 degrees) and one leg
bending at the knee in profile (0, 45, 90, 120 degrees), volumes preserved, no pinching, joint
pivot marked with a small teal circle.
```

**4. Mani**
```
[identity block] Hand model sheet, large scale: three sausage fingers and a thumb, round palm.
Poses: open, relaxed, fist, grip around a wooden stick, pointing index, thumbs up, claws,
open palm facing viewer. Back of hand chocolate fur, palm cream with dark brown pads on the
palm and fingertips.
```

**5. Piedi**
```
[identity block] Foot model sheet: big rounded foot with three toes marked by two notches,
front view, side view, sole view (one central pad and three toe pads, dark brown), heel view.
```

**6. Coda**
```
[identity block] Tail model sheet, side view: big fluffy tail with spiky tufted outline, thin root,
thick middle, cream tip on the last fifth. Five poses: resting down, happy up, alert straight back,
scared tucked under, curious S-curve. Tail root marked.
```

**7. Testa (giro completo)**
```
[identity block] Head turnaround, neutral confident expression with slight smug smirk: front,
three-quarter, right profile, back. Cheek fur tufts pointing outward, short cream muzzle, glossy
black oval nose, pointed ears with cream inside (back of ears all brown).
```

**8. Occhi**
```
[identity block] Eye set on a brown fur patch: open, half-lidded, wide (small pupils), squinting,
happy closed arcs, relaxed closed, looking right, looking up. Vertical oval eyes, white sclera,
large amber iris, dark pupil, two white highlights (big top-left, small bottom-right).
```

**9. Sopracciglia**
```
[identity block] Eyebrow set: thick dark fur tufts, wide inner end, pointed outer tuft.
Neutral, raised, angry (inner ends down, V shape), worried (inner ends up), skeptical (one raised).
```

**10. Bocche**
```
[identity block] Mouth set on the cream muzzle under the black nose: smug smirk (right corner up,
the signature), happy "w" smile, big laugh with two small fangs and tongue, surprised "oh",
flat line, sad frown, clenched teeth, tongue out.
```

**11. Orecchie**
```
[identity block] Ear pose set, front view, pair of pointed ears with cream inner ear, pivoting at the
base: forward, upright, sideways 30 degrees, flattened back 70 degrees, drooping 100 degrees.
```

**12. Espressioni**
```
[identity block] Expression sheet, 3x3 grid of the same head, identical proportions, only eyes,
eyelids, eyebrows, mouth and ears change: neutral smug, happy, excited, surprised, curious
(one ear tilted), determined (clenched teeth, angry brows), bossy (half-lidded, side glance, smirk),
sad (ears down), winking with tongue out.
```

**13. Bandana**
```
[identity block] Bandana detail: red neckerchief tied around the neck, small knot in front,
two short loose triangular flaps; front, side and back views (from the back only the band shows).
```

**14. Pose e camminata**
```
[identity block] Pose sheet, full body: relaxed A-pose, hands on hips, bossy pointing up,
waving with open palm, cheering with both fists up, shrugging with palms up; below, a side-view
walk cycle with four key poses (contact, down, passing, up), arms opposite to legs.
```

**15. Palette (blocco colori)**
```
[identity block] Use only this palette: fur #26130F #3F2117 #5B3321 #77472D #94613D #B07D52,
cream #9C7858 #C4A27C #E0C69E #F1E0BE #FDF3DC, bandana #4C0B13 #821519 #B8241F #DE3E2B #F66D46,
eyes #5C2A08 #A0580E #D98C1A #F5BA38 #FFE17C, nose #0D090D #201720 #382B38 #58485C,
pads #2C1517 #4A2A2B #6C4341 #8F6059, outline #170B0B, background #F3E8CF.
```

**Versione breve in italiano (per strumenti in italiano)**
```
Stesso personaggio: lupo mascotte cartoon sfacciato e prepotente, alto 3,5 teste, testa grande e tonda,
muso corto, grandi occhi ambra, sopracciglia a ciuffo scure e spesse, orecchie a punta, coda grande e
soffice con punta crema. Pelo marrone cioccolato, crema su muso, guance, petto, pancia e interno orecchie,
naso nero, bandana rossa annodata davanti con due lembi corti. Mani a 3 dita + pollice, piedi grandi.
Pixel art 16-bit, pixel netti, contorno scuro sottile, 4 toni a gradini, luce calda da alto-sinistra,
dithering ordinato, fondo crema piatto, niente testo.
```
