// Le facce: espressioni pronte, da chiamare per nome (E.faccia(posa, 'scettica') oppure "faccia": "scettica" nella regia). Valgono per tutti gli attori.
// occhi 0,1 chiusi - 1 normali - 1,35 spalancati | ciglia su tutte e due, cS e cD una sola | aggrotta + arrabbiata, - preoccupata | sorriso -1..1 | storta = un angolo su | bocca aperta 0..1 | larga -1 tonda, 1 tirata
// sguardo [di lato, in su] | testa [giu', di lato, inclinata] si somma al gesto
export const FACCE = {
  neutra: { sorriso: .25 },
  contenta: { sorriso: 1, ciglia: .5, occhi: 1.05 },
  ride: { sorriso: 1, bocca: .8, larga: .35, occhi: .32, ciglia: .9, testa: [-.10, 0, .06] },
  complice: { sorriso: .55, storta: .9, cD: 1.0, cS: -.2, occhi: .78, testa: [0, 0, -.08] },
  scettica: { sorriso: -.25, storta: -.6, cD: 1.35, cS: -.6, occhi: .62, testa: [.02, 0, .09] },
  sorpresa: { occhi: 1.32, ciglia: 1.5, bocca: .5, larga: -.7, sorriso: 0 },
  scandalizzata: { occhi: 1.35, ciglia: 1.7, aggrotta: -.35, bocca: .85, larga: -.85, sorriso: -.3, testa: [-.05, 0, 0], spalle: .3 },
  arrabbiata: { aggrotta: 1.15, ciglia: -.45, sorriso: -.75, occhi: .78, testa: [.08, 0, 0] },
  furiosa: { aggrotta: 1.3, ciglia: -.35, bocca: .8, larga: .6, sorriso: -.8, occhi: .95, testa: [.05, 0, 0], spalle: .4 },
  triste: { aggrotta: -1.05, ciglia: .35, sorriso: -.9, occhi: .72, sguardo: [0, -.5], testa: [.12, 0, .06] },
  colpevole: { aggrotta: -.75, ciglia: .55, sorriso: -.35, storta: .5, occhi: 1.05, sguardo: [.85, -.15], testa: [.05, -.08, .05], spalle: .4 },
  spaventata: { occhi: 1.35, ciglia: 1.3, aggrotta: -1.0, sorriso: -.7, bocca: .22, larga: .9, testa: [-.03, 0, 0], spalle: .8 },
  stanca: { occhi: .38, ciglia: -.15, aggrotta: -.5, sorriso: -.35, testa: [.08, 0, .10] },
  innamorata: { occhi: .6, ciglia: .75, aggrotta: -.45, sorriso: .95, testa: [-.05, 0, .13] },
  pensa: { sguardo: [.75, .85], ciglia: .35, cD: .55, sorriso: -.1, storta: .6, testa: [-.05, .06, .06] },
  fiera: { occhi: .58, ciglia: .25, sorriso: .55, testa: [-.12, 0, 0] },
  annoiata: { occhi: .48, ciglia: -.45, sorriso: -.4, testa: [.02, 0, .07] },
  /** Il mezzo sorriso della Gioconda [PROPOSTA]. */
  gioconda: { sorriso: .6, storta: .32, occhi: .74, ciglia: -.05, testa: [0, 0, -.03] },
  dorme: { occhi: .1, ciglia: .1, sorriso: .3, testa: [.10, 0, .10] },
};
/** Le bocche delle parole, per le schede: [aperta, larga]. */
export const BOCCHE = { 'M B P': [0, 0], A: [.95, .1], E: [.55, .65], I: [.26, 1], O: [.7, -.75], U: [.34, -1] };
