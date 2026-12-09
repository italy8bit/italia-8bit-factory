# switch_2d_3d.md — tecnica "switch 2D -> 3D" (riferimento autorevole)

Fonte: analisi fotogramma per fotogramma del video di riferimento fornito dal proprietario
(25 s, 720x1280, 30 fps, pixel art nativa circa 180x320). Fogli: `output/ref_switch_2d3d_fotogrammi.png`,
`output/ref_switch_2d3d_chiavi.png`, `output/ref_forno_fotogrammi.png`.

## 1. Principio (architettura)
- Esiste **un solo mondo 3D**. Il "2D" NON è un disegno separato: è lo stesso modello visto da una
  **camera zenitale con focale lunga** (quasi ortografica: prospettiva invisibile, aspetto da schema piatto).
- Lo **switch** è soltanto un **movimento di camera** (orbita attorno al soggetto): inclinazione + rotazione
  + avvicinamento + accorciamento della focale. Colori, palette, contorni, griglia di pixel e luce restano
  identici: per questo non si vede nessuno stacco.
- La grafica (titoli, etichette, istruzioni, scintille) è un **livello piatto separato**: non ruota mai.

## 2. Terminologia (stati e fasi)
| Fase | Nome | Cosa succede | Durata tipica |
|---|---|---|---|
| A | **2D piatto** | camera zenitale (pitch 90°, yaw 0°), focale lunga (circa 120 mm), azioni chiare e grafiche | libera |
| B | **innesco** | l'ultimo gesto dell'azione (nel riferimento: la marmellata). Lo switch parte qui, mai prima | 0,2-0,3 s |
| C | **switch** | pitch 90° -> 45-55°, yaw 0° -> circa ±20°, focale 120 -> 40-45 mm, distanza ridotta in proporzione (dimensione del soggetto quasi costante), ease-in-out | **0,35-0,5 s (10-15 fotogrammi)**; nel video pizza 0,35 s (ritmo dell'aggancio) |
| D | **tenuta eroe** | camera quasi ferma con leggera deriva (nel video pizza: orbita di circa 20° per tenere il ritmo), scintille a croce (+) bianche e gialle che lampeggiano intorno al soggetto | 0,3-0,6 s |
| E | **ritorno** | movimento inverso fino al 2D piatto, oppure uscita (l'oggetto nuovo **cade dall'alto**, grande, con ombra larga che si stringe all'atterraggio) | 0,4-0,5 s |

## 3. Regole
1. Ogni switch è **motivato** da un'azione (innesco) o da un'informazione (mostrare volume/consistenza).
2. Il soggetto resta **al centro** dello schermo durante lo switch: la camera orbita attorno a lui.
3. Dimensione apparente quasi costante: `distanza ∝ focale` (dimensione ∝ focale / distanza).
4. In 3D si vedono: spessore, lati in ombra, **ombra netta portata in basso a destra** (luce dall'alto a sinistra).
   In 2D l'ombra c'è ma è corta.
5. Testi e titoli restano piatti; quando escono si sfaldano con una **dissolvenza a dither** (pixel che spariscono
   secondo la matrice di Bayer 4x4), mai con trasparenza morbida.
6. Gli oggetti entrano **cadendo dall'alto** (si avvicinano alla camera zenitale: grandi, ombra lontana e larga),
   ed escono **sollevandosi** (movimento inverso).

## 4. Cambio d'ambiente (forno) — dal riferimento
- Il soggetto resta fermo; è **l'ambiente** a cambiare con una **dissolvenza a dither** (Bayer 4x4) tra due set
  costruiti nello stesso punto (tavolo <-> forno).
- Sfondo del forno: marrone scurissimo con luce arancione (resistenze/brace).
- **Cottura a onda / time-lapse**: il colore passa da crudo a dorato con un dither progressivo (non dissolvenza
  morbida), con contrasto e ombre più nette.
- Uscita dal forno: **dissolvenza a dither** verso il tavolo, poi la guarnizione cade dall'alto (nel riferimento,
  zucchero a velo da uno spargitore che passa da sinistra a destra).

## 5. Parametri di implementazione nel progetto (motore 3D, `world/`)
- Camera a orbita a chiavi: `{t, target, dist, pitch, yaw, mm}`; interpolazione per segmenti con
  smootherstep, `mm` e `dist` in scala logaritmica (`world/lib/orbitcam.js`).
- Stato **2D**: `pitch 90, yaw 0, mm 120, dist = (altezza_visibile / 2) * mm / 18`.
- Stato **3D**: `pitch 50±5, yaw ±20, mm 40-45, dist = dist_2D * mm_3D / 120`.
- Dissolvenza ambiente: soglia Bayer 4x4 nello shader dei materiali (`discard`), uniforme di visibilità per gruppo.
- Cottura: due texture (crudo/cotto) miscelate con soglia Bayer (uniforme `cook` 0..1).
- Scintille, etichette e testi: livello Python separato (`engine/gfx`), posizioni delle etichette dalle
  proiezioni 3D dei punti di ancoraggio (seguono gli oggetti anche durante lo switch).
