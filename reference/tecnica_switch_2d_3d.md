# Tecnica "switch 2D -> 3D" (analisi del video di riferimento, 25 s, 720x1280, 30 fps)

Pixel art nativa circa 180x320 (pixel da 4 px). Ogni "ricetta" dura circa 3,75 s.

## Lo schema di ogni ricetta
1. **2D piatto (0,0-2,3 s)**: vista perfettamente dall'alto, nessuna prospettiva. Teglia grigia con bordo,
   legno in alto. Gli strumenti (rotella, frecce gialle tratteggiate) mostrano i passaggi; la pasta si piega
   a scatti. Testo che si scrive lettera per lettera sotto l'oggetto.
2. **Ingrediente finale = innesco (2,3-2,6 s)**: un cucchiaio arriva su un'asta dall'alto a destra e lascia la
   marmellata al centro. Proprio in quel momento parte lo switch.
3. **Switch in 3D (2,4-2,9 s, circa 15 fotogrammi)**: è LO STESSO oggetto, ora modello 3D. La camera passa da
   zenitale a inclinata (circa 45-55 gradi) ruotando anche un po' in senso orario (circa 20-25 gradi) e
   avvicinandosi; easing morbido (ease-in-out). Il bordo della teglia diventa una diagonale, appare il legno:
   è il cambio di prospettiva a "vendere" il 3D. Compaiono spessore, lati in ombra e un'ombra netta portata
   verso il basso a destra (luce dall'alto a sinistra).
4. **Tenuta "eroe" (2,9-3,27 s)**: camera quasi ferma con leggera deriva, scintille a croce (+) bianche e gialle
   che lampeggiano intorno all'oggetto. Testo e titolo restano piatti (livello separato, non ruotano).
5. **Uscita (3,27-3,45 s)**: il titolo si sfalda con un dissolvenza a pixel (dither), la scena scorre via;
   la nuova pasta **cade dall'alto**, grande e vicina con un'ombra larga e lontana, e si posa (l'ombra si
   stringe) tornando di nuovo in 2D piatto. Ciclo ricomincia.

## Il forno (19,0-22,5 s)
- Dall'ultima ricetta in 3D la camera si allontana e raddrizza: appaiono tutte e 5 le paste sulla teglia,
  che torna piatta (3D -> 2D).
- Lo sfondo diventa il **forno**: marrone scurissimo con due resistenze arancioni orizzontali.
- **Cottura a onda**: le paste diventano dorate una alla volta (in circa 1 s), con più contrasto e ombre più nette.
- Uscita dal forno con **dissolvenza dither** verso il legno; poi uno spargizucchero passa da sinistra a destra
  e lascia una pioggia di puntini bianchi (zucchero a velo).
- Finale: titolo a due righe che si scrive, piccole scintille.

## Perché funziona
- Il "2D" è in realtà il modello 3D visto dall'alto con camera quasi ortografica: lo switch è solo un movimento
  di camera, quindi non c'è stacco. Colori, palette e contorni restano identici.
- Il cambio è legato a un momento della storia (l'ultimo ingrediente) ed è breve (mezzo secondo).
- Grafica (titolo, istruzioni) sempre piatta sopra: guida l'occhio mentre il mondo ruota.

## Come lo rifacciamo noi (pizza)
- Motore 3D esistente (three.js in `world/`, palette 64 colori, toon a 4 gradini, contorni): la pizza diventa
  un modello low poly; la scena "2D" è la camera zenitale con FOV piccolissimo (quasi ortografica).
- Momento dello switch: pomodoro steso dalla camera aerea -> inclinazione + rotazione + avvicinamento
  (circa 0,5 s, ease-in-out) -> la pizza in 3D entra nel forno (transizione) -> cottura a onda ->
  uscita, grana e basilico che cadono dall'alto con ombra.
- Grafica, sottotitoli e scintille restano nel livello 2D separato (`engine/gfx`).
