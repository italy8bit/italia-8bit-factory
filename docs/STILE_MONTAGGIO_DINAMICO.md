# Stile "montaggio dinamico + IMPACT di rinforzo" (da "Who is Alex Donghi?", 13/12/2026)

Estratto delle decisioni di Giulio sul video "Who is Alex Donghi?" (`archive/who_is_alex/`), da dare alla chat Claude
del Project per scrivere i prossimi prompt video. Stato: **[PROPOSTA]** da portare nella Bibbia quando Giulio lo
approva come regola generale. Fino ad allora vale per i video in cui il prompt lo richiama.

---

## Blocco da incollare nel prompt video

```
STILE: MONTAGGIO DINAMICO + IMPACT DI RINFORZO (modello: "Who is Alex Donghi?")

RITMO
- Niente tempi morti. Il primo movimento parte al fotogramma 0: zoom veloce a chiavi (0-0,5 s) e la voce attacca
  appena la camera "atterra". Pause nella voce solo volute (es. "Sooo..." + 0,3 s + battuta).
- Un cambio di inquadratura ogni 1-2 s circa; nessuna inquadratura ferma oltre 2-3 s mentre Alex parla.
- Movimenti di camera SEMPRE veloci: 0,2-0,3 s, morbidi ai capi (ease).

TRANSIZIONI (sempre con la camera in movimento, mai il taglio secco tra scene)
- Tra luoghi diversi: whip-pan con scia orizzontale (0,2 s in uscita + 0,2 s in entrata), whoosh.
- Nello stesso luogo: carrello/zoom rapido (0,25-0,3 s) verso la nuova inquadratura, oppure punch-in sulla parola forte.
- Finale: dolly out veloce (0,7-0,8 s) fino alla prima inquadratura del video (loop perfetto).

PRIMI PIANI SULLE PAROLE CHIAVE
- Ogni parola chiave della battuta (es. food, football, mum, Italy) ha il suo primo piano o punch-in.
- Inquadratura con spazio sopra la testa di Alex per la scritta.
- Nei primi piani di Alex niente NPC.
- "Stacco di reazione": quando Alex nomina qualcuno o qualcosa (es. "my mum"), la camera va veloce sul soggetto
  (NPC) con la scritta, poi torna su Alex per chiudere la battuta.

SCRITTE GRANDI (livello grafico separato, font ARCADE con contorno scuro)
- 1-2 parole per volta, a tempo con la voce: ogni parola compare quando Alex la dice, con un piccolo "pop"
  (rimbalzo di 2 fotogrammi) e un effetto pop.
- Zona centrale, sopra la testa di Alex: mai sul muso (sovrapposizione al massimo di pochi pixel).
- Nomi in crema (es. ALEX DONGHI), parole chiave in oro (es. FOOD, FOOTBALL, MUM).
- I sottotitoli restano sempre in basso (tranne nella thumbnail).

IMPACT DI RINFORZO (Bibbia 8, usato per rafforzare la battuta più forte, non come transizione)
- Si usa sulle 1-2 battute che "fanno" il video: la domanda dell'hook (es. "WHO AM I?") e il climax/elenco
  (es. FOOD, HISTORY, CULTURE, STATS). Più di uno solo se Giulio lo chiede (eccezione da segnare).
- Ingresso con taglio netto sulla prima parola (boom), durata breve: 1-3 s, solo mentre dura la battuta.
- Primissimo piano o primo piano di Alex; sfondo verde IMPACT; outline avorio attorno ad Alex;
  piccolo push-in durante l'IMPACT.
- Scritta gigante dietro Alex, max 3 parole, ogni parola a tempo con la voce; un colore d'accento ammesso
  (es. "AM" rossa).
- Elenchi: ogni voce = sprite disegnato in codice con outline avorio + parola in stile IMPACT, negli angoli,
  mai sul volto; un blip per voce, zampa di Alex alzata su ogni parola.
- Uscita: si torna alla V3 e si esce con il movimento di camera della transizione (whip-pan).

ALEX E NPC
- Alex vivo: un gesto su ogni parola chiave (zampe su, pugno, zampa sul cuore, indica, occhiolino su "Capisci?").
- NPC mai più grandi di Alex; al tavolo seduti sulle sedie, all'altezza di Alex.

AUDIO (gerarchia fissa VOCE > MUSICA > EFFETTI)
- Whoosh a ogni whip-pan/dolly, boom su ogni IMPACT, pop su ogni scritta grande, blip sulle voci di un elenco.
- Durata: va bene anche sotto i 30 s se il ritmo lo chiede (a battute intere di 2 s, 120 BPM), se Giulio è d'accordo.

THUMBNAIL
- Il fotogramma IMPACT principale con la scritta completa, senza sottotitoli, @8bititaly in basso al centro.
```

---

## Tabella da usare nel prompt (una riga per movimento)

| Tempo (s) | Luogo | Camera (movimento e durata) | Inquadratura | Voce | Scritta grande (parola @ s) | IMPACT | Gesto di Alex | Effetto |
|---|---|---|---|---|---|---|---|---|
| 0,0-0,5 | spiaggia | zoom a chiavi 0,5 s | dall'alto -> primo piano | - | - | - | - | whoosh |
| 0,5-1,8 | spiaggia | ferma | primo piano | "Sooo..." | - | - | abbassa gli occhiali | - |
| 1,84-2,8 | spiaggia | taglio + push-in | primissimo | "who the f*** am I?" | WHO 1,84 / AM 2,16 / I? 2,34 | sì | zampa aperta | boom, pop |
| 2,8-3,2 | -> vicolo | whip-pan 0,2+0,2 | - | - | - | - | - | whoosh |

(Esempio con l'inizio di "Who is Alex Donghi?": la tabella completa è in `videos/who_is_alex_storyboard.md`.)

---

## Cosa ha funzionato e perché (note per la chat)
- Senza la pausa iniziale l'hook arriva subito: la voce parte a 0,5 s, non a 3 s.
- I movimenti brevi tengono il ritmo anche con battute lente; i primi piani sulle parole chiave danno un "colpo"
  visivo a ogni concetto.
- L'IMPACT funziona come sottolineatura della frase più forte, non come effetto di passaggio: entra secco sulla
  prima parola ed esce appena finisce la battuta.
- Le scritte a tempo con la voce si leggono meglio di una frase intera: una parola alla volta.

## Limiti da ricordare (Bibbia)
- IMPACT: solo verticali brevi con Alex, mai nel primo o nell'ultimo fotogramma; massimo uno per video salvo
  richiesta di Giulio (eccezione da segnare nella Bibbia).
- Il QA segnala "troppi tagli" (16 in 28 s) e "fotogrammi fermi": con questo stile sono attesi, non bloccanti.
