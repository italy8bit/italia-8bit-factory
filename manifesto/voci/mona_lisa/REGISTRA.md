# Voci da registrare per "The Man Who Stole the Mona Lisa" (sessione con lo studio delle voci)

> **Battute APPROVATE da Giulio il 28/12/2026** ("Per il resto ok, poi vado a registrare le voci"): si registrano cosi' come sono. Nei WAV di questa cartella ci sono ancora i bip provvisori: si riscrivono da soli al passo 5.

**Ramo:** `claude/lucid-bell-u6gsjo`. Si lavora qui e si rimanda qui. Non toccare regia, scene, luoghi e personaggi.

Copione con le note di regia: `manifesto/regie/mona_lisa_copione.json`. Lingua inglese. 28 battute, otto personaggi, sei campioni.
Le voci devono **recitare, non leggere** (Giulio, 26/12). La Gioconda e' Fiamma con un altro carattere: nobile, ironica, annoiata, vanitosa. Mai allegra a vuoto.

| N. | Chi | Campione | Battuta | Come |
|---|---|---|---|---|
| 01 | lisa | fiamma | In 1911, I was kidnapped. | Il gancio, la piu' importante. All'orecchio, divertita, un segreto che le piace raccontare |
| 02 | lisa | fiamma | It took them a whole day... to notice. | Offesa, asciutta. Pausa vera dopo "day" |
| 03 | lisa | fiamma | Vincenzo. Italian. Handyman. | Presenta un sospettato: tre parole, tre punti |
| 04 | lisa | fiamma | He helped build my glass box. So he could open it. | Pettegola, si gode l'ironia |
| 05 | vincenzo | zio_6 | Signora... I'm taking you home. | Sussurro da eroe romantico, commosso, accento italiano |
| 06 | lisa | fiamma | Finally. A man with a plan. | Si scioglie, sognante |
| 07 | vincenzo | zio_6 | It's locked. | Piccolo panico, sottovoce |
| 08 | lisa | fiamma | He did not have a plan. | Piatta, delusa. Pesa "not" |
| 09 | idraulico | zio_4_pulito | Need some help? | Allegro, uno del mestiere |
| 10 | lisa | fiamma | A plumber... let us out. | Incredula, si gusta "plumber", poi piatta |
| 11 | pittore | narratore_2 | Excuse me... where's the Mona Lisa? | Gentile, perplesso, anziano |
| 12 | guardia | zio_5 | Relax. She's having her picture taken. | Annoiata, non si volta nemmeno |
| 13 | lisa | fiamma | They even questioned Picasso. | Veloce, eccitata, da rivista di gossip |
| 14 | agente | zio_4_pulito | Police! Seen this woman? | Forte, ufficiale, si sente importante |
| 15 | vincenzo | zio_6 | ...Never. | Colpevole, troppo in fretta, voce alta. Si tiene un solo "Never" |
| 16 | lisa | fiamma | He signed his report... on top of me. | Sussurro soffocato, indignata. Pausa dopo "report" |
| 17 | lisa | fiamma | Two years in a trunk. With his socks. | Sfinita, poi schifata su "socks" |
| 18 | lisa | fiamma | And thousands came to see... an empty wall. | Vanitosa, cresce, pausa prima di "an empty wall" |
| 19 | lisa | fiamma | Best career move I ever made. | Diva soddisfatta |
| 20 | vincenzo | zio_6 | Florence! They'll call me a hero! | Euforico, quasi piange, accento italiano |
| 21 | antiquario | narratore_3 | Wonderful. Wait here. | Di seta, troppo gentile: sta per chiamare la polizia |
| 22 | giudice | narratore_2 | Why? | Profondo, stanco. Si tiene un solo "Why?" |
| 23 | vincenzo | zio_6 | Napoleon stole her! I brought her back! | Comizio patriottico, mano sul cuore, la voce si rompe |
| 24 | lisa | fiamma | Nobody had the heart to tell him. | Tenera, sottovoce, le dispiace per lui |
| 25 | lisa | fiamma | It wasn't Napoleon. It was Leonardo. | Calma, poi la bomba: pausa lunga prima di "It was Leonardo" |
| 26 | giudice | narratore_2 | Seven months. | Sospira, quasi sorride. Si tiene solo "Seven months" |
| 27 | lisa | fiamma | Now I'm back. Behind bulletproof glass. | Rassegnata, una stella in gabbia |
| 28 | lisa | fiamma | And everyone still asks... why I'm smiling. | Lenta, misteriosa: il sorriso si sente nella voce. Attacca alla 01 |

I campioni sono [PROPOSTA]: se la guardia e il pittore, o l'agente e l'idraulico, si somigliano troppo, provarne un altro di `voci/proposte/` e scriverlo nel copione.
Vincenzo parla inglese con accento italiano; guardia, agente e idraulico possono averne un po' francese: poco, mai macchietta.

## Passi
1. `git fetch origin && git checkout claude/lucid-bell-u6gsjo && git pull`
2. `python manifesto/voce_studio.py registra mona_lisa --prove 4 --battute 01,02,03,04,05,06,07,08,09,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28` (col Python dello studio). Una registrazione alla volta: due insieme non stanno in memoria.
3. `python manifesto/voce_studio.py giudica mona_lisa --battute 01,02,03,04,05,06,07,08,09,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28`. Contano `chiaro` e `stessa`; a parita', la piu' viva.
4. Far ascoltare a Giulio le migliori, poi scrivere la scelta nel copione: `"prova": "mona_lisa/01_3"` accanto a ogni battuta.
   Le battute cortissime (07, 15, 22, 26) escono male da sole: hanno gia' una frase piu' lunga in `"detto"`, poi si taglia con `"togli"`.
5. `python manifesto/voce_studio.py prepara mona_lisa`: riscrive i WAV, `prove/*.flac` e `regie/mona_lisa_voce.json`. **E' il passo che serve al video**: dice quando parte ogni parola e come si muove la bocca.
   L'ultima battuta (28) deve finire entro **89,0 s**. Se sfora si abbassa qualche `"dopo"`: prima 11, 12, 13, 18, 20. Mai quelli di 08, 10, 15, 22 e 24: sono i silenzi che fanno ridere.
6. `python3 manifesto/regie/mona_lisa_regia.py` e `python3 -m manifesto.verifica mona_lisa`: i tagli si riagganciano da soli.
   **Prima del push** unire gli aggiornamenti del ramo: `git fetch origin claude/lucid-bell-u6gsjo && git merge --no-edit FETCH_HEAD`. La regia (`mona_lisa_regia.py`), le scene e i personaggi valgono come sono sul ramo; copione, WAV e `mona_lisa_voce.json` valgono come li ha fatti lo studio. Se si scontra `regie/mona_lisa.json` non si corregge a mano: si rilancia `python3 manifesto/regie/mona_lisa_regia.py` e lo riscrive.
7. Commit `PROVA: voci di The Man Who Stole the Mona Lisa` e push sullo stesso ramo. Niente render, niente `main`.
