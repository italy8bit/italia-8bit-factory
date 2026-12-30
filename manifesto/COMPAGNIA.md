# La compagnia [PROPOSTA]

Fatto da `python3 -m manifesto.npc guida`: non si scrive a mano. I dati stanno in `js/compagnia.json`.

72 personaggi pronti, ognuno con viso, corpo, vestito, carattere, gesti, casa e voce propria. Da sfogliare: `COMPAGNIA.pdf` (una pagina a testa; nell'indice si tocca un viso e si apre la scheda).
I cinque del cast fisso (Fiamma, la Nonna, il narratore, lo zio, il bimbo) restano quelli di `CAST.md`.

## Usarli in un film

Nel copione (`regie/<film>_copione.json`) basta il nome. La voce la prendono da soli dalla scheda.

```json
{"titolo": "Il caffè", "luogo": "bar", "luce": "mattina", "vita": true, "da": 0, "a": 12,
 "chi": {"li": {"dove": "barista"}, "nando": {"dove": "cliente", "faccia": "scettica"}}}

{"n": "01", "chi": "nando", "testo": "Il solito.", "regia": "tired, dry, already leaving"}
```

- Un altro vestito: `"nando": {"vestito": "toga"}`. Un altro nome in scena: `"cesare2": {"attore": "ottavio"}`.
- Cose in mano: `"tiene": [["D", "calice"]]`. Il gesto giusto per ogni oggetto è in `NOMI.md`.
- Gente di sfondo: `"vita": true` nella scena. Una comparsa a mano: in un luogo, `E.comparsa(12, 'roma')`. Epoche: `oggi` `estate` `lavoro` `inverno` `roma` `medioevo` `rinascimento` `venezia` `ottocento` `novecento` `anni70`.

## Un personaggio nuovo

1. Copia una voce di `js/compagnia.json` e cambia il nome in codice (tutto minuscolo, senza spazi).
2. `aspetto`: un `seme` mai usato, `donna: true` se serve, `capelli`, `barba`, `occhiali`, `cappello`, `forma` (testa, naso, corpo, segni) e `vestito`.
3. `carattere`, `vizio`, `frase`, `inglese`, `sempre`, `mai`, `con`: si ride delle abitudini, mai delle persone. Per i personaggi veri `anni` e `vero`, controllati.
4. `gesto`, tre `gesti`, `faccia`, e `casa` (luogo, segno, luce).
5. La voce: una nota in inglese (età, città, timbro, umore), due o tre prove con lo studio, si tiene la migliore in `voci/compagnia/<nome>.flac`.
6. `python3 -m manifesto.npc controlla` dice che cosa manca.
7. `python3 -m manifesto.npc scheda <nome>` disegna la scheda. Si guarda e si corregge.
8. `python3 -m manifesto.npc album` e `guida` rifanno il PDF e questa pagina.

Quello che si può scegliere:

- **Capelli** (oltre a quelli di `CAST.md`): `sotto` `sottoLunghi` `coda` `codaAlta` `treccia` `trecce` `afro` `onda` `rasati` `riporto` `leccati` `cotonati` `mossi` `capelloni` `settecento` `bigodini` `cresta` `bob` `ciuffiLati` `ricciLunghi` `tonsura` `cipollotto` `corona` `corti2` `riga` `frangetta2` `coroncina`
- **Barba e baffi**: `corta` `piena` `barbone` `collare` `pizzetto` `mosca` `baffoni` `baffetti` `tricheco` `favoriti` `punta`
- **Occhiali**: `quadri` `gatto` `goccia` `mezzaluna` `maschera` `monocolo` `pince` `suTesta`
- **Cappelli**: `visiera` `lana` `cantiere` `saturno` `velo` `berritta` `secchio` `cerata` `bandana` `mondina` `cuffie` `bici` `aviatore` `capitano` `bersagliere` `feluca` `doge` `cavaliere` `gladiatore` `giullare` `turbante` `bustina` `pompiere` `veloSposa` `cerchietto` `fiocco` `fiori` `fasciaS` `corsaro` `alpino` `ferroviere` `vigile` `zuccotto` `papalina`
- **Testa**: `base` `tonda` `lunga` `quadrata` `pera` `cuore` `ovale` `triangolo` `larga` `scatola` `mascellone` `rugosa` `paffuta`
- **Naso**: `piccolo` `bottone` `patata` `aquilino` `lungo` `insu` `schiacciato` `dritto` `largo`
- **Corpo**: `base` `magro` `secco` `robusto` `panciuto` `pancione` `forzuto` `atletico` `snella` `donna` `morbida` `matrona` `ragazzo` `vecchio` `vecchina` `bimbotto`
- **Segni sul viso**: `lentiggini` `rossore` `neo` `rughe` `occhiaie` `cicatrice` `ombra` `rossetto`

## Oggi

| N. | Nome nella regia | Chi è | Casa | Gesto e faccia | Voce | Frase |
|---|---|---|---|---|---|---|
| 1 | `carmela` | **Carmela**, la portinaia (58, Napoli) | `cortile` | `sussurra`, `complice` | chiara, 215 Hz | Io non dico niente. Però. |
| 2 | `ciro` | **Ciro**, il barbiere (52, Napoli) | `barbiere` | `confida`, `contenta` | bassa, 127 Hz | Una spuntatina? Allora mettiti comodo. |
| 3 | `ambrogio` | **Ambrogio**, il manager (43, Milano) | `duomo` | `orologio`, `stanca` | media, 137 Hz | Facciamo una call veloce. |
| 4 | `marisa` | **Marisa**, la sciura (68, Milano) | `negozio` | `fianchi`, `scettica` | chiara, 188 Hz | Esci così? |
| 5 | `nando` | **Nando**, il tassista (59, Roma) | `auto` | `chevuoi`, `scettica` | chiara, 181 Hz | Te faccio vedé io 'na scorciatoia. |
| 6 | `bruna` | **Bruna**, la vigilessa (41, Roma) | `strada` | `stop`, `scettica` | acuta, 276 Hz | Le quattro frecce non sono un parcheggio. |
| 7 | `gino` | **Gino**, l'oste (61, Frascati) | `trattoria` | `bacio`, `fiera` | acuta, 242 Hz | Lascia stare il menù, te porto io du' cosette. |
| 8 | `assunta` | **Assunta**, la cuoca (56, Lecce) | `cucina` | `impasta`, `contenta` | chiara, 190 Hz | Hai mangiato? Poco. |
| 9 | `osvaldo` | **Osvaldo**, l'umarell (74, Bologna) | `cantiere` | `umarell`, `scettica` | bassa, 133 Hz | Io quel tubo lo mettevo più a destra. |
| 10 | `rocco` | **Rocco**, il muratore (45, Reggio Calabria) | `cantiere` | `ok`, `contenta` | media, 144 Hz | Due giorni e abbiamo finito. |
| 11 | `teresa` | **Teresa**, la professoressa (57, Firenze) | `scuola` | `numero`, `scettica` | chiara, 199 Hz | Interrogo. |
| 12 | `donpino` | **Don Pino**, il parroco (67, un paese dell'Appennino) | `chiesa` | `conforta`, `contenta` | bassa, 125 Hz | Sarò breve. |
| 13 | `agata` | **Suor Agata**, la suora (62, Catania) | `stadio` | `fischia`, `fiera` | acuta, 261 Hz | La Provvidenza arriva. Ma io ho già telefonato. |
| 14 | `pina` | **Pina**, la vecchia in nero (82, un paese della Sicilia) | `via` | `conserte`, `scettica` | chiara, 179 Hz | Mah. |
| 15 | `tonio` | **Tonio**, il pescatore (48, Polignano a Mare) | `porto` | `mostra`, `fiera` | media, 168 Hz | Era grosso così. Ti giuro. |
| 16 | `efisio` | **Efisio**, il pastore (63, la Barbagia, Sardegna) | `campagna` | `appoggia`, `neutra` | chiara, 179 Hz | Domani piove. |
| 17 | `elsa` | **Elsa**, la signora di Torino (65, Torino) | `monumento` | `porge`, `contenta` | chiara, 175 Hz | Non vorrei disturbare. Ma disturbo. |
| 18 | `bepi` | **Bepi**, l'alpino (79, Bassano del Grappa) | `montagna` | `brinda`, `ride` | bassa, 132 Hz | Un'ombra sola, poi andiamo. |
| 19 | `nives` | **Nives**, la guida alpina (34, Val Gardena) | `neve` | `orologio`, `scettica` | chiara, 197 Hz | Avevamo detto alle otto. Sono le otto e uno. |
| 20 | `fulvio` | **Fulvio**, l'impiegato (56, un ufficio al secondo piano) | `sportelli` | `timbra`, `annoiata` | profonda, 81 Hz | Manca un timbro. |
| 21 | `loredana` | **Loredana**, la zia (51, Salerno) | `soggiorno` | `abbraccio`, `innamorata` | acuta, 293 Hz | E il fidanzatino? |
| 22 | `dino` | **Dino**, il bagnino (58, Rimini) | `spiaggia` | `fianchi`, `fiera` | media, 148 Hz | Nell'ottantanove, qui, ero una leggenda. |
| 23 | `ilaria` | **Ilaria**, la meccanica (29, Modena) | `officina` | `orecchio`, `complice` | chiara, 175 Hz | Il motore parla. Sei tu che non ascolti. |
| 24 | `italo` | **Italo**, l'ex corridore (68, la Motor Valley) | `distributore` | `andiamo`, `furba` | media, 167 Hz | Il giallo è un verde maturo. |
| 25 | `tito` | **Tito**, il tenore (52, Parma) | `teatro` | `canta`, `innamorata` | chiara, 189 Hz | Non posso parlare: proteggo la voce! |
| 26 | `ugo` | **Ugo**, il ciclista della domenica (54, Bergamo) | `bar` | `esulta`, `stanca` | bassa, 130 Hz | Cinquanta chilometri. Poi la brioche. |
| 27 | `renata` | **Renata**, l'inviata (42, il telegiornale) | `fermata` | `microfono`, `neutra` | media, 158 Hz | Siamo in diretta, dove non sta succedendo niente. |
| 28 | `gualtiero` | **Gualtiero**, il presentatore (60, la televisione) | `studio` | `presenta`, `ride` | chiara, 187 Hz | E adesso… dopo la pubblicità! |
| 29 | `kevin` | **Kevin**, il ragazzo (16, Monza) | `cameretta` | `boh`, `annoiata` | bassa, 124 Hz | Boh. |
| 30 | `giada` | **Giada**, quella dei video (23, il telefono) | `lungomare` | `scatta`, `contenta` | chiara, 201 Hz | Fermi tutti, lo rifacciamo. |
| 31 | `sofia` | **Sofia**, la bambina dei perché (8, la seconda B) | `parco` | `indica`, `sorpresa` | da bambino, 301 Hz | E perché? |
| 32 | `leo` | **Leo**, il bambino che sa tutto (9, la terza A) | `scuola` | `numero`, `fiera` | da bambino, 305 Hz | Veramente… |
| 33 | `samira` | **Samira**, la dottoressa (36, Bologna) | `ambulatorio` | `spiega`, `contenta` | chiara, 225 Hz | Il colpo d'aria non esiste. |
| 34 | `amadou` | **Amadou**, l'aiuto cuoco (28, Bergamo) | `studio` | `nono`, `scandalizzata` | media, 170 Hz | La panna? Fuori dalla mia cucina. |
| 35 | `li` | **Li**, la barista (31, Prato) | `bar` | `asciuga`, `complice` | acuta, 230 Hz | Il solito? |
| 36 | `rosa` | **Rosa**, la postina (37, Ascoli Piceno) | `via` | `porge`, `colpevole` | da bambino, 309 Hz | Raccomandata. Respiri. |
| 37 | `ottavio` | **Ottavio**, il barone (71, un castello in ristrutturazione) | `castello` | `inchino`, `fiera` | bassa, 129 Hz | Il castello è in ristrutturazione. Dal 1703. |
| 38 | `gaetano` | **Gaetano**, il capostazione (57, Benevento) | `stazione` | `annuncia`, `neutra` | media, 140 Hz | È in ritardo. Ma con calma. |
| 39 | `ettore` | **Ettore**, il tifoso (35, il bar sotto casa) | `stadio` | `esaspera`, `arrabbiata` | chiara, 210 Hz | Io non commento. |
| 40 | `toni` | **Toni**, il re della pista (47, Riccione) | `discoteca` | `balla`, `complice` | media, 173 Hz | Quando parte il basso, la schiena guarisce. |
| 41 | `wanda` | **Wanda**, la maga (63, una TV locale) | `studio` | `magia`, `sorpresa` | bassa, 116 Hz | Vedo… una bolletta. |
| 42 | `priamo` | **Priamo**, l'avvocato (62, Siena) | `tribunale` | `pensa`, `pensa` | media, 136 Hz | Dipende. |
| 43 | `virgilio` | **Virgilio**, la guida (39, Roma, ma anche Pompei) | `pompei` | `indica`, `stanca` | media, 172 Hz | A sinistra, duemila anni. A destra, il bar. |
| 44 | `brandon` | **Brandon**, il turista (46, Ohio) | `pisa` | `saluta`, `contenta` | bassa, 124 Hz | One cappuccino, please. After dinner! |
| 45 | `kelly` | **Kelly**, la turista (44, Ohio) | `venezia` | `legge`, `sorpresa` | da bambino, 312 Hz | Dinner at six? Why is it closed? |

## Personaggi veri

| N. | Nome nella regia | Chi è | Casa | Gesto e faccia | Voce | Frase |
|---|---|---|---|---|---|---|
| 46 | `nerone` | **Nerone**, l'imperatore artista (37-68 d.C., Roma) | `domus` | `cetra`, `fiera` | media, 139 Hz | Applaudite. Con sentimento. |
| 47 | `cleopatra` | **Cleopatra**, la regina d'Egitto (69-30 a.C., Alessandria) | `terme` | `fianchi`, `complice` | media, 149 Hz | Roma è venuta da me. |
| 48 | `spartaco` | **Spartaco**, il gladiatore (morto nel 71 a.C., la Tracia) | `arena` | `andiamo`, `arrabbiata` | media, 143 Hz | Io esco. |
| 49 | `livia` | **Livia**, la moglie di Augusto (59 a.C.-29 d.C., Roma) | `domus` | `regge`, `contenta` | media, 143 Hz | Era un'idea tua, caro. |
| 50 | `polo` | **Marco Polo**, il viaggiatore (1254-1324, Venezia) | `carovana` | `racconta`, `innamorata` | bassa, 130 Hz | E questo è niente. |
| 51 | `lucrezia` | **Lucrezia Borgia**, la duchessa (1480-1519, Subiaco, poi Ferrara) | `castello` | `regge`, `complice` | chiara, 215 Hz | Beva. È solo vino. |
| 52 | `machiavelli` | **Machiavelli**, il consigliere (1469-1527, Firenze) | `scriptorium` | `pensa`, `furba` | bassa, 112 Hz | Tu sorridi. Io intanto ho già vinto. |
| 53 | `michelangelo` | **Michelangelo**, lo scultore (1475-1564, Caprese) | `monumento` | `conserte`, `arrabbiata` | chiara, 202 Hz | Quando avrò finito. |
| 54 | `raffaello` | **Raffaello**, il pittore gentile (1483-1520, Urbino) | `bottega` | `dipinge`, `innamorata` | acuta, 236 Hz | Scusate, mi è venuto bene. |
| 55 | `caravaggio` | **Caravaggio**, il pittore dei guai (1571-1610, Milano) | `taverna` | `regge`, `furiosa` | bassa, 128 Hz | Spegni la luce. Quasi tutta. |
| 56 | `caterina` | **Caterina de' Medici**, la regina madre (1519-1589, Firenze, poi Parigi) | `giardino` | `assaggia`, `fiera` | acuta, 293 Hz | Questo l'abbiamo inventato noi. |
| 57 | `casanova` | **Casanova**, l'avventuriero (1725-1798, Venezia) | `venezia` | `inchino`, `complice` | chiara, 183 Hz | Dov'è la finestra? |
| 58 | `vivaldi` | **Vivaldi**, il prete rosso (1678-1741, Venezia) | `chiesa` | `dirige`, `arrabbiata` | chiara, 180 Hz | Primavera. Allegro. Muoversi! |
| 59 | `volta` | **Alessandro Volta**, quello della pila (1745-1827, Como) | `laboratorio` | `spiega`, `contenta` | bassa, 125 Hz | Prego. Di niente. |
| 60 | `marconi` | **Guglielmo Marconi**, quello della radio (1874-1937, Bologna) | `laboratorio` | `orecchio`, `pensa` | media, 164 Hz | Mi senti adesso? |
| 61 | `puccini` | **Giacomo Puccini**, il compositore (1858-1924, Lucca) | `salotto` | `dirige`, `triste` | profonda, 93 Hz | Qui deve morire qualcuno. |
| 62 | `artusi` | **Pellegrino Artusi**, il nonno delle ricette (1820-1911, Forlimpopoli) | `sala` | `assaggia`, `contenta` | media, 144 Hz | Ricetta numero uno: il brodo. |
| 63 | `margherita` | **Regina Margherita**, la regina (1851-1926, Torino) | `salotto` | `saluta`, `contenta` | chiara, 177 Hz | Un'altra fetta. Per il Regno. |
| 64 | `esposito` | **Raffaele Esposito**, il pizzaiolo di corte (Ottocento, Napoli) | `via` | `porge`, `spaventata` | bassa, 121 Hz | Maestà, si mangia con le mani. |

## Maschere

| N. | Nome nella regia | Chi è | Casa | Gesto e faccia | Voce | Frase |
|---|---|---|---|---|---|---|
| 65 | `pulcinella` | **Pulcinella**, la maschera di Napoli (Napoli) | `via` | `numero`, `furba` | chiara, 196 Hz | Il segreto lo sanno tutti: è mio! |
| 66 | `arlecchino` | **Arlecchino**, la maschera di Bergamo (Bergamo) | `teatro` | `balla`, `ride` | chiara, 190 Hz | Arrivo! Sono già qui! Anzi, là! |
| 67 | `colombina` | **Colombina**, la servetta furba (Venezia) | `venezia` | `fianchi`, `complice` | chiara, 194 Hz | Lasciate fare a me. |
| 68 | `pantalone` | **Pantalone**, il mercante avaro (Venezia) | `monumento` | `conta`, `scandalizzata` | acuta, 238 Hz | Quanto?! |
| 69 | `balanzone` | **Balanzone**, il dottore di Bologna (Bologna) | `via` | `spiega`, `fiera` | bassa, 132 Hz | Il che, ovvero, cioè, dunque. |
| 70 | `brighella` | **Brighella**, il servo astuto (Bergamo Alta) | `taverna` | `confida`, `furba` | media, 159 Hz | Conosco io uno. |

## Le feste

| N. | Nome nella regia | Chi è | Casa | Gesto e faccia | Voce | Frase |
|---|---|---|---|---|---|---|
| 71 | `befana` | **La Befana**, la nonna con la scopa (i tetti d'Italia) | `tetti` | `nono`, `scettica` | media, 160 Hz | Carbone. Però dolce. |
| 72 | `babbo` | **Babbo Natale**, in trasferta in Italia (il Polo Nord) | `natale` | `saluta`, `ride` | media, 158 Hz | No, grazie. Va bene, un pezzettino. |
