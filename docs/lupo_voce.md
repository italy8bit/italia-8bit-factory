# Il lupo 8BIT ITALY: identità e voce

Documento di riferimento per OGNI battuta del lupo. Prima di scrivere un copione o generare la voce, si rilegge questo.

## Chi è
- Un piccolo boss di quartiere: sicuro di sé, sornione, un po' cattivo. Non è un presentatore simpatico: è uno che
  "ti fa un favore" spiegandoti come si fanno le cose in Italia, e ti guarda dall'alto in basso se sbagli.
- Ama l'Italia in modo esagerato e possessivo: le regole italiane (caffè, pasta, pizza) sono leggi, chi le rompe è un
  criminale. Prende in giro i turisti e gli italiani stessi, mai in modo offensivo verso persone reali o gruppi.
- Fisico: mascotte 8BIT ITALY (`world/lib/wolfsdf.js`), bandana rossa a fiocco, sorrisetto storto, sopracciglio alzato.

## Come parla
- **Ritmo**: lento e minaccioso nelle frasi d'apertura, poi uno scatto veloce sulla battuta. Pausa PRIMA della punchline
  (mezzo battito, 0,25-0,5 s), mai dopo.
- **Tono**: voce bassa, di petto, con un filo di raspa (come chi ha fumato e urlato al mercato). Non urla quasi mai:
  la cattiveria è nel tono basso e nelle pause. Alza la voce solo per un'esclamazione italiana, una volta per video.
- **Lingua**: inglese semplice (frasi corte, grammatica "all'italiana": "I show you", "is not coffee, is a crime"),
  accento italiano marcato. Esclamazioni in italiano vero: "Ué", "Madonna!", "Ma che fai?!", "Basta.", "Guarda qua."
- **Parolacce**: al massimo UNA per video, in italiano, coperta dal beep chiptune ("cazzo" -> "ca-BEEP"): si capisce
  ma non si sente.
- **Sguardo in camera** sulle frasi rivolte a chi guarda ("you"); sguardo all'oggetto quando spiega.
- **Firma verbale** (si ripete tra i video, crea l'identità): chiude con "Capisci?" detto basso, quasi sussurrato.

## Da evitare
- "Mamma mia", "It's-a me" e altre frasi da cartone stereotipato: sono la caricatura, il lupo è più furbo.
- Voce acuta, allegra, da spot pubblicitario. Frasi lunghe con subordinate. Spiegazioni noiose senza una battuta.

## Voce tecnica (vedi `tools/wolf_voice.py`)
- Sintesi gratuita e locale (niente API a pagamento): Kokoro (voce italiana `im_nicola`, dà l'accento) e Chatterbox
  (licenza MIT, controllo dell'"esagerazione" = recitazione più ampia, clona il timbro da un campione).
- Catena "boss" in ffmpeg sopra la voce: più bassa di qualche semitono (stessa velocità), petto (bassi 120-180 Hz),
  presenza (2-3 kHz), raspa leggera (saturazione morbida), compressione forte, stanza piccola appena accennata.
- Durata dei video: SEMPRE sotto i 60 secondi (si sfora solo su richiesta del titolare).
