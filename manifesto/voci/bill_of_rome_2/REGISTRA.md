> **FATTO il 28/12/2026.** Dialogo approvato da Giulio ("Battute approvate, genera voci"), le 14 battute sono registrate e montate. Prove scelte: campo `"prova"` del copione.
> Per cambiarne una: si registra di nuovo, si scrive la prova nuova nel copione, poi i passi 5 e 6. Due cose imparate:
> - **Bruto** si registra con `zio_4_pulito.wav`: il campione di prima aveva un fruscio e finiva in tutte le battute (`studio/pulisci.py`, stessa voce).
> - **"Et tu, Brute?"** riesce con la frase lunga "No... not you. Et too... Brootay?" tagliata con `"togli"`; scritta normale dice "brut".
> - Una registrazione alla volta: due insieme non stanno in memoria.

# Voci da registrare per "The Bill of Rome" 2 (sessione con lo studio delle voci)

**Ramo:** `claude/bill-of-rome-2`. Si lavora qui e si rimanda qui. Non toccare regia, scene, `bill_of_rome` (la prova approvata) e le battute non elencate: hanno gia' la voce vera.

Copione con le note di regia: `manifesto/regie/bill_of_rome_2_copione.json`. Lingua inglese. Voci gia' scelte, nel copione.

| N. | Chi | Campione | Battuta | Come |
|---|---|---|---|---|
| 01 | nonno | narratore_1 | Caesar wasn't killed for power. | Basso, all'orecchio, un segreto. E' il gancio: la piu' importante |
| 02 | nonno | narratore_1 | He was killed... for the bill. | Lento e serissimo, pausa, poi secco |
| 04 | nonno | narratore_1 | Your book wasn't invited. | Veloce, superiore |
| 12 | cesare | zio_6 | We split it. Equally. | Da politico, che bella idea |
| 13 | bruto | zio_4 | I had a salad. | Piatto, gelido, offeso |
| 14 | cesare | zio_6 | That salad is named after me. | Vanitoso, contento |
| 15 | bruto | zio_4 | You had seven desserts. | Come in tribunale, pesa "seven" |
| 16 | cesare | zio_6 | They were for the table! | Scoperto, si difende, troppo in fretta |
| 17 | cesare | zio_6 | Et tu, Brute? | Cuore spezzato, sussurro. Si dice "et tu BRU-te", con la e finale |
| 18 | bruto | zio_4 | I paid last time. | Calmo, definitivo |
| 19 | senatore | zio_5 [PROPOSTA] | We all did. | Grave, tanti uomini come uno solo |
| 21 | nipote | nipote_7 | So... who paid? | Piccolo, ha paura di chiederlo |
| 22 | nonno | narratore_1 | Caesar. Twenty-three times. | Pausa lunga dopo "Caesar", poi secco |
| 23 | nipote | nipote_7 | But why did they really kill him? | Impaziente, sincero |

## Passi
1. `git fetch origin && git checkout claude/bill-of-rome-2 && git pull`
2. `python manifesto/voce_studio.py registra bill_of_rome_2 --prove 4 --battute 01,02,04,12,13,14,15,16,17,18,19,21,22,23` (col Python dello studio)
3. `python manifesto/voce_studio.py giudica bill_of_rome_2 --battute 01,02,...` (gli stessi numeri). Contano `chiaro` e `stessa`; a parita', la piu' viva.
4. Far ascoltare a Giulio le migliori, poi scrivere la scelta nel copione: `"prova": "bill_of_rome_2/01_3"` accanto a ogni battuta nuova. Le altre hanno gia' la loro.
   Battute corte che escono male (17, 19): frase piu' lunga in `"detto"`, poi si taglia con `"togli"`.
5. `python manifesto/voce_studio.py prepara bill_of_rome_2`: riscrive i WAV, `prove/*.flac` e `regie/bill_of_rome_2_voce.json`. **E' il passo che serve al video**: dice quando parte ogni parola e come si muove la bocca.
   L'ultima battuta (23) deve finire entro **58,6 s**. Se sfora si abbassa qualche `"dopo"`, mai quelli di 10, 11, 17 e 20: sono i silenzi che fanno ridere.
6. `python3 manifesto/regie/bill_of_rome_2_regia.py` e `python3 -m manifesto.verifica bill_of_rome_2`: i tagli si riagganciano da soli.
7. Commit `PROVA: voci di The Bill of Rome 2` e push sullo stesso ramo. Niente render, niente `main`.
