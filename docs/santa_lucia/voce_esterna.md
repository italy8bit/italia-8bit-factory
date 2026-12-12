# Santa Lucia: copione della VOCE (da fare con Gemini o ChatGPT)

## Il video in breve
- **Titolo:** "Chi porta i regali al Nord Italia?". La storia di Santa Lucia in 60 secondi.
- **Formato:** video verticale 9:16 per Reels e TikTok, in pixel art, **60,0 secondi**. Va in loop: la fine si
  riattacca all'inizio.
- **Pubblico:** famiglie e curiosi italiani, tono da racconto della buonanotte ma con ritmo da social.
- **Musica:** carillon e campanelle, allegra e natalizia. La musica la mette il video, **la voce va registrata senza
  musica**.

## Come deve essere la voce
- **Voce:** donna italiana, calda, sorridente e chiara, come una maestra che racconta una storia ai bambini.
- **Pronuncia:** italiano standard, senza accento marcato.
- **Ritmo:** vivace ma mai di corsa. Ogni parola si deve capire. Piccole pause sulle virgole e sui due punti.
- **Tono:** curioso nelle domande ("Chi era?"), divertito sulle battute ("ti butta la cenere negli occhi!",
  "passa solo se dormi!"), più dolce nell'ultima frase.
- **Vietato:** effetti, eco, musica di sottofondo, respiri forti.

## Pronuncia
- **cuccìa:** accento sulla **i** (cuc-CÌ-a). È il dolce siciliano di grano.
- **trecentoquattro:** dirlo per esteso (l'anno 304).
- **lux:** si legge "lucs" (latino, vuol dire luce).
- **arancine:** con la **e** finale (come a Palermo).
- **Santa Lucia:** accento su Lu-**CÌ**-a.

## Le 10 frasi, con i tempi
"Parte a" = secondo del video in cui la frase comincia.

"Durata massima" = quanto può durare **al massimo**. Se la frase viene un po' più lunga, il montaggio la accelera
da solo fino al 15%, senza cambiare il tono. Oltre, va rifatta più svelta.

| N. | File | Parte a | Durata massima | Testo da leggere |
|----|------|---------|----------------|------------------|
| 1 | `01_borgo` | 0,3 s | 7,8 s | Al Nord Italia, i regali non li porta Babbo Natale: li porta Santa Lucia. E guai a spiarla: ti butta la cenere negli occhi! |
| 2 | `02_siracusa` | 8,85 s | 7,0 s | Chi era? Una ragazza di Siracusa, vissuta nell'anno trecentoquattro. Il suo nome viene da lux: luce. |
| 3 | `03_poveri` | 16,1 s | 5,4 s | Regalò la sua dote ai poveri. Il fidanzato, offeso, la denunciò ai Romani. |
| 4 | `04_leggende` | 21,75 s | 6,0 s | Quando i Romani vollero portarla via, nemmeno mille buoi riuscirono a smuoverla. E il fuoco non la bruciò. |
| 5 | `05_occhi` | 28,05 s | 4,0 s | Nei quadri ha due occhi su un piattino: è la protettrice della vista. |
| 6 | `06_sole` | 32,3 s | 5,4 s | La sua festa è il tredici dicembre: il giorno più corto che ci sia, dice il proverbio! |
| 7 | `07_cuccia` | 38,0 s | 7,5 s | In Sicilia si mangiano cuccìa e arancine, per ricordare la nave di grano che salvò Palermo dalla fame. |
| 8 | `08_viaggio` | 45,8 s | 4,7 s | Secoli dopo, i Veneziani rubano il suo corpo e lo portano a Venezia. |
| 9 | `09_venezia` | 50,75 s | 4,3 s | Per questo la stazione di Venezia si chiama Santa Lucia! |
| 10 | `10_finale` | 55,3 s | 4,4 s | Stanotte lascia carote e fieno per l'asinello, e vai a letto: passa solo se dormi! |

Parlato totale: circa 50 secondi su 60. Le frasi sono già scritte per stare nei tempi.

## Come consegnare i file
- **Un file per frase**, con il nome della tabella (es. `01_borgo.wav`).
  - Vanno bene anche `.mp3` o `.m4a`.
  - Va bene anche un file unico con tutte le frasi, ma con **2 secondi di silenzio tra una e l'altra**: lo taglio io.
- Mono o stereo, 44,1 o 48 kHz: va bene tutto.
- Il silenzio all'inizio e alla fine lo taglio io in automatico.
- Il volume lo sistemo io in automatico: va bene qualsiasi livello, basta che non sia distorto.
- Dove metterli: nella cartella `audio/voce_esterna/santa_lucia/` del progetto, oppure mandarli in chat.

## Prompt pronto da incollare (Gemini o ChatGPT)
> Leggi ad alta voce questo testo in italiano, con una voce femminile calda, sorridente e molto chiara, come una
> maestra che racconta una storia di Natale ai bambini. Ritmo vivace ma mai di corsa: ogni parola deve capirsi bene.
> Fai una piccola pausa su virgole e due punti. Tono curioso nelle domande, divertito nelle battute finali delle
> frasi, più dolce nell'ultima. Niente musica, niente effetti. Pronuncia: "cuccìa" con l'accento sulla i,
> "trecentoquattro" per esteso, "lux" si legge "lucs".
> Leggi UNA frase alla volta (te le do una per una) / oppure: leggi le frasi in ordine con 2 secondi di silenzio tra
> una e l'altra.
>
> 1. Al Nord Italia, i regali non li porta Babbo Natale: li porta Santa Lucia. E guai a spiarla: ti butta la cenere negli occhi!
> 2. Chi era? Una ragazza di Siracusa, vissuta nell'anno trecentoquattro. Il suo nome viene da lux: luce.
> 3. Regalò la sua dote ai poveri. Il fidanzato, offeso, la denunciò ai Romani.
> 4. Quando i Romani vollero portarla via, nemmeno mille buoi riuscirono a smuoverla. E il fuoco non la bruciò.
> 5. Nei quadri ha due occhi su un piattino: è la protettrice della vista.
> 6. La sua festa è il tredici dicembre: il giorno più corto che ci sia, dice il proverbio!
> 7. In Sicilia si mangiano cuccìa e arancine, per ricordare la nave di grano che salvò Palermo dalla fame.
> 8. Secoli dopo, i Veneziani rubano il suo corpo e lo portano a Venezia.
> 9. Per questo la stazione di Venezia si chiama Santa Lucia!
> 10. Stanotte lascia carote e fieno per l'asinello, e vai a letto: passa solo se dormi!

## Cosa faccio io dopo (tecnico)
`python3 -m tools.santa_lucia_video` trova da solo i file in `audio/voce_esterna/santa_lucia/` (`01_*` ... `10_*`).
Poi, per ogni frase:
- la mette al suo tempo;
- taglia i silenzi;
- pareggia il volume (RMS -15,5 dB);
- se serve la accelera fino al 15% senza cambiare il tono.

Infine abbassa la musica sotto la voce. Se i file non ci sono, usa la voce Piper "chiara" di prima.
