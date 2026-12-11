# Storyboard: 5 pastas, 5 pairings (IN REVISIONE, 11/12/2026)

Prompt della chat dell'11/12 (`docs/scripts/5_pastas_prompt.md`) + risposte di Giulio dell'11/12:
tempi di cottura decisi da Claude Code; mondo blu del video pandoro/panettone; densità delle battute libera;
bip chiptune sulla parolaccia e asterischi nel sottotitolo; chiptune come Made in Italy con gerarchia
VOCE > MUSICA > EFFETTI da subito; "Ciao!" resta.
Immagine: `output/pasta/storyboard.png`; riquadri 1080x1920 in `output/pasta/storyboard_riquadri/`.
Generatore: `python3 -m tools.storyboard_pasta`.

## Dati
60,0 s (1800 fotogrammi), 9:16, inglese, senza Alex, IMPACT no, loop sì. Voce Kokoro `af_heart`.
Scene: 1 hook 0-5 | 2 penne 5-15 | 3 farfalle 15-25 | 4 spaghetti 25-35 | 5 conchiglie 35-45 |
6 fusilli + payoff 45-55 | 7 CTA + loop 55-60. Somma 60,0 s.

## Decisioni di Claude Code
- Tempi (regola unica: dal minimo al massimo tra Barilla e De Cecco, linee classiche): penne 10-12,
  farfalle 11-13, spaghetti 9-12, conchiglie 11-13, fusilli 9-11. La voce cambia di conseguenza.
- Battute: la voce della fase D può continuare fino a 9,0 s (anche nella fase E), così nessuna frase supera
  3 parole al secondo.
- Loop: fase spostata di mezzo giro (consentito dal prompt). Il fotogramma 0 è la penne a metà giro, cioè nel punto
  più lento (144 gradi/s); le trasformazioni restano negli ultimi 8 fotogrammi di ogni giro, quelli veloci.
  Il fotogramma 1799 è la penne un fotogramma prima: differenza media 1,49 (limite QA 3).
  Con la fase originale (seam nel punto veloce) la differenza era 3,67: LOOP FAIL.
- Il ragù e la carbonara sono disegnati coi pezzi giusti (guanciale, pecorino, pepe); niente panna nel piatto.
- Parolaccia: nel sottotitolo "f***ing", nella voce un bip chiptune della stessa durata.
- Audio: livelli come `tools/video_made_in_italy.py` (`LIV`): musica circa 17 dB sotto la voce mentre parla, effetti
  ancora più sotto.
