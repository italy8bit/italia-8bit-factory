// [PROPOSTA] "Nobody's Home" (Giulio, 1/1/2027): il ladro, i ferri del mestiere e i ritratti di famiglia. Niente armi vere: un piede di porco che non apre niente.
import { Modello, box, boxR, cil, cap, ell, sfera, toro, tornio, tubo, telo, unisci, estrudi, rett } from '../forme.js';
import { VOLTI, attore, faccia } from './cast.js';
import { volto } from './compagnia.js';
import { COSTUMI, cintura, mezzaMaschera } from './costumi.js';
import { COPRICAPI, LENTI } from './acconciature.js';
import { PRESE } from './prese.js';
import { ANIME } from './persone.js';
LENTI.mezzaMascherina = m => mezzaMaschera(m, 'rosso');
const G = 6.28318, R90 = Math.PI / 2, LATI = [['S', 1], ['D', -1]];

/** Il ladro: grosso e tenero. Berretto di lana, mascherina. Il volto resta questo anche senza maschera (opzione "smascherato" = attore ladro2). */
const VISO = { seme: 151, capelli: ['corti2', 'blu'], forma: { testa: 'mascellone', naso: 'patata', corpo: ['robusto', { pancia: .05 }], sopracciglia: 1.35, occhi: 1.06 }, vestito: 'ladro' };
VOLTI.ladro = volto({ ...VISO, lenti: ['mezzaMascherina'] }, 'ladro'); VOLTI.ladro2 = volto(VISO, 'ladro');

/** Solo braccia e guanti del ladro: quello che vede lui quando la camera sono i suoi occhi. */
VOLTI.ladroMani = { ...VOLTI.ladro2, dopo: m => { m.pezzi = m.pezzi.filter(q => /^(gomito|mano|d[SD]|p[SD])/.test(q.su)); } };

/** Maglia a righe, guanti, berretto. Con "scalzo" (vestito ladroCalzini) le scarpe diventano calzini, e dal destro spunta l'alluce. */
const addosso = calzini => (m, V) => {
  for (const q of m.pezzi) if (/^(mano|dito|pollice)[SD]/.test(q.parte)) { q.fam = 5; q.pelle = false; q.scuro = false; }
  COPRICAPI.lana(m, 'blu', 'verde', (V && V.k) || 1); m.pezzi = m.pezzi.filter(q => q.parte !== 'pompon'); cintura(m, 'rosso', .0, { fibbia: 'bianco' });
  m.p('colloL', 'blu', toro(.082, .030, G, 22).rotateX(1.36), { su: 'busto', y: .435, z: .006, alfa: 1 });
  if (calzini) for (const [l, s] of LATI) { for (const q of m.pezzi) if (new RegExp('^scarpa' + l).test(q.parte)) { q.fam = 2; q.fam2 = 3; q.motivo = 2; q.passo = .06; q.scuro = false; } if (l === 'D') m.p('alluce', 'bianco', unisci([ell(.026, .022, .034, 14).translate(s * -.018, -.045, .165)]), { su: 'piede' + l, pelle: true, alfa: 1 }); }
};
COSTUMI.ladro = { epoca: 'Oggi', sopra: 'bianco', righe: 'blu', sotto: 'blu', scarpe: 'blu', sottoCappello: true, in: addosso(false) };
COSTUMI.ladroCalzini = { ...COSTUMI.ladro, in: addosso(true) };

// ------------------------------------------------------------------ i ferri del mestiere (da tenere in mano, gesto "regge" o "torcia")
const M = (n, f) => { const m = new Modello(n); f((c, g, o = {}) => m.p(c + m.pezzi.length, c, g, { alfa: 1, ...o })); return m; };
/** Torcia elettrica: il vetro guarda dalla parte del suo +y. */
export const torciaElettrica = (o = {}) => M('torciaE', p => { p('rosso', unisci([cil(.021, .021, .17, 16).translate(0, -.08, 0), cil(.022, .040, .05, 18).translate(0, .09, 0), cil(.040, .040, .03, 18).translate(0, .14, 0)])); p('bianco', toro(.040, .006, G, 20).rotateX(R90).translate(0, .168, 0)); if (o.accesa !== false) p('bianco', cil(.034, .034, .010, 18).translate(0, .166, 0), { luce: 1, ombra: false }); });
/** Piede di porco: diritto, col becco ricurvo in cima. */
export const piedePorco = () => M('piedePorco', p => p('rosso', unisci([cil(.013, .013, .50, 10).translate(0, -.16, 0), tubo([[0, .34, 0], [0, .385, .004], [0, .405, .035], [0, .385, .072], [0, .355, .088]], .013, 22, 9), box(.030, .030, .010).translate(0, .335, .092), box(.030, .05, .010).translate(0, -.20, 0)])));
/** Il sacco della refurtiva, legato in cima: dalla bocca esce qualcosa che luccica. */
export function saccoLadro(o = {}) { const m = new Modello('saccoL'), c = o.colore || 'verde'; m.p('sacco', c, tornio([[0, 0], [.20, .01], [.27, .12], [.28, .26], [.22, .42], [.10, .52], [.055, .55], [.075, .60], [.11, .64], [.09, .645], [.04, .57], [0, .56]], 26), { alfa: 1, motivo: 'righeV', passo: .5 }).p('corda', 'bianco', toro(.062, .013, G, 18).rotateX(R90).translate(0, .55, 0), { alfa: 1 }); if (o.bottino !== false) m.p('candeliere', 'bianco', unisci([cil(.012, .012, .22, 8).translate(.05, .56, .01).rotateZ(-.2), cil(.038, .028, .03, 12).translate(.05, .78, .01).rotateZ(-.2)]), { alfa: 1, lucido: 1.2 }).p('cornicina', 'rosso', estrudi(rett(-.07, .56, .13, .17), .018, [rett(-.05, .58, .09, .13)]).rotateZ(.25), { alfa: 1, z: -.02 }); return m; }
/** Impronte di fango: una fila di passi che arriva a z 0 venendo da +z. */
export const impronte = (o = {}) => { const m = new Modello('impronte'); m.p('fango', o.colore || 'blu', unisci(Array.from({ length: o.n || 5 }, (_, i) => { const s = i % 2 ? 1 : -1; return unisci([ell(.052, .004, .085, 14).translate(s * .10, .024, i * .30), ell(.040, .004, .045, 12).translate(s * .10, .024, i * .30 + .13)]); })), { alfa: 1, scuro: true, ombra: false, lucido: 0 }); return m; };
Object.assign(PRESE, { torciaE: [o => torciaElettrica(o), { come: 'pugno', s: 1.25, dy: -.02, rx: R90 }, 'regge'], piedePorco: [() => piedePorco(), { come: 'pugno', s: 1.15, dy: -.06 }, 'regge'] });

// ------------------------------------------------------------------ i ritratti
/** Un busto da mettere dentro una cornice: un attore vero fermo in posa, senza gambe ne' mani, schiacciato come un dipinto. s = quanto e' grande; il viso sta attorno a y 0. */
export function busto(chi, o = {}) {
  const m = attore(chi, { vestito: o.vestito }), y = (m.occhiY || 1.51) * (m.scala || 1); m.pezzi = m.pezzi.filter(q => !/^(anca|ginocchio|piede|bacino|gomito|mano|d[SD]|p[SD])/.test(q.su)); const q = ANIME.fermo(0, m, {}); faccia(q, o.faccia || 'fiera', 1, 1); q.testa.ry = o.gira || 0; q.testa.rx = o.alza || 0; q.busto.ry = (o.gira || 0) * .6; m.posa(q);
  const s = o.s || 1, r = m.radice; m.aposto = (x, yy, z) => { r.position.set(x, yy - y * s, z); r.scale.set(s, s, s * (o.piatto ?? .30)); return m; }; return m;
}
