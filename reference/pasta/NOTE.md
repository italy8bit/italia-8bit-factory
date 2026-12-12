# Reference: 5 paste (Giulio, 11/12/2026)

Screenshot dall'iPad con numero e nome scritti a mano: 1 penne, 2 farfalle, 3 spaghetti, 4 conchiglie, 5 fusilli.
Foto di prodotto trovate online (De Cecco, Chef's Mandala, Adobe Stock con filigrana, Wikipedia, Pasta Berruto):
**solo per studiare le forme**. Non si copiano, non si usano come texture. Le paste si costruiscono in codice.
Confezioni e marchi visibili negli screenshot: da ignorare (Bibbia 13.2).

## Seconda consegna (11/12/2026, sera)
- `forma_*_b.jpg`: altre foto delle forme (stesso numero = stessa pasta).
- `piatto_*.jpg`: i 5 piatti finiti come li vuole Giulio: piatti pieni, belli conditi.
  1 penne con olio e Parmigiano che diventano una salsa; 2 farfalle coperte di pesto, basilico sopra, qualche
  pomodorino (non si dice nel video); 3 spaghetti aggrovigliati come capelli, sugosi, pancetta e formaggio grattugiato;
  4 conchiglie piccole coperte di sugo rosso con macinato; 5 fusilli piccoli, tanti, sugo rosso, basilico sopra.
- Note sulle forme: farfalle più morbide, centro più stretto, ali più corte di 1/3; conchiglie della misura di penne
  e farfalle (non conchiglioni); niente bottiglia di ketchup (resta solo la battuta).

## Colori (12/12/2026, Giulio)
- `colore_giallo_scatola.jpg`: come devono uscire i colori. Giallo della semola acceso e chiaro, fondo blu/azzurro
  pieno. Solo riferimento di colore: il marchio non si usa e non compare mai nel video.
- `colore_prima_troppo_scuro.jpg`: fotogramma del proof dell'11/12 ("troppo bruciata e contrastata"; fondale "scuro
  e piatto, deprimente"). Risposta: look "pop" (PROVA) in `world/places/howitworks_pasta.js` (`look: "pop"`).

## Prova 2 (12/12/2026, Giulio)
- `pavimento_griglia.jpg`: pavimento a griglia come la reference, in toni e luci azzurre, quadrati con trasparenza
  parziale, nel mondo 3D. Dietro il nostro cielo notturno (libreria, `"sky": "notte"`).
- `prova_pop_note_giulio.jpg`: segnata in rosso la fascia del fondale da sostituire. Colore della pasta: buono.
  Piatti troppo illuminati: +10% di contrasto e ombre.
- Risposta: `look: "griglia"` in `world/places/howitworks_pasta.js` (PROVA), `output/pasta/prova_griglia.png`.
- `orizzonte_note_giulio.jpg` (12/12): l'orizzonte del cielo non combaciava con il pavimento. Risposta: il cielo finisce
  dove la camera vede finire la griglia (`CieloAllineato` in `tools/storyboard_pasta.py`), pavimento lontano che sfuma
  nel blu del fondo del cielo, niente AO sul pavimento radente (faceva la fascia scura).
