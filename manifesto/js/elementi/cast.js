// La compagnia di Manifesto: attori col volto fisso e i vestiti che cambiano. Il volto (VOLTI) non si tocca mai, i vestiti (VESTITI qui, costumi storici in costumi.js) si scelgono scena per scena.
//   E.fiamma()                       come in "The Italian Goodbye"
//   E.fiamma({ vestito: 'mare' })    come in "The Two-Hour Rule"
//   E.nonna()                        la Nonna dei due film
//   E.attore('fiamma', { vestito: 'toga' })   lo stesso volto in un altro secolo
// Ogni attore ha gia' la bocca che parla (recita.js) e m.chi, m.voce, m.alto (altezza in metri).
import { cap, ell, sfera, toro, unisci, estrudi, poli } from '../forme.js';
import { persona } from './persone.js';
import { recita, chiomaFiamma } from './recita.js';
import { COSTUMI } from './costumi.js';
import { FACCE } from './facce.js';
import { borsa } from './vari.js';

/** Chi e': quello che non cambia mai. voce = campione in voci/. */
export const VOLTI = {
  fiamma: { base: { seme: 7, capelli: ['nessuno', 'rosso'], orecchini: 'bianco' }, rossetto: 'rosso', ciglia: true, chioma: chiomaFiamma, vestito: 'verde', voce: 'fiamma' },
  nonna: { base: { seme: 2, capelli: ['chignon', 'bianco'], occhiali: 'azzurro', larg: 1.15, alto: .93 }, ciglia: false, vestito: 'casa', voce: 'nonna' },
};

/** Cravatta stesa sul petto (quella di persona() resta mezza nascosta: va bene sotto un grembiule). */
export const cravatta = (m, c) => m.p('cravattaL', c, unisci([estrudi(poli([[-.024, .0], [.024, .0], [.017, -.045], [-.017, -.045]]), .02), estrudi(poli([[-.015, -.045], [.015, -.045], [.036, -.27], [0, -.32], [-.036, -.27]]), .014)]), { su: 'busto', y: .415, z: .15, rx: -.02, scuro: c === 'blu', lucido: .3 });

/** Cosa ha addosso: opzioni di persona(), piu' "in" (funzione che aggiunge pezzi al modello). di = di chi e' (nessuno = va bene a tutti). ok = approvato da Giulio. */
export const VESTITI = {
  // Fiamma
  verde: { di: 'fiamma', ok: true, sopra: 'verde', gonna: 'verde', scarpe: 'rosso', sciarpa: 'bianco' },
  cappotto: { di: 'fiamma', ok: true, sopra: 'azzurro', gonna: 'azzurro', scarpe: 'rosso', sciarpa: 'bianco', bottoni: 'bianco' },
  mare: { di: 'fiamma', ok: true, sopra: 'verde', sotto: 'verde', righe: 'bianco', maniche: 'corte', corti: true, scarpe: 'bianco' },
  righe: { di: 'fiamma', sopra: 'bianco', righe: 'azzurro', sotto: 'blu', scarpe: 'rosso', foulard: 'verde' },
  lavoro: { di: 'fiamma', sopra: 'bianco', sotto: 'verde', scarpe: 'rosso', colletto: 'bianco', polsini: 'bianco', in: m => cravatta(m, 'blu') },
  festa: { di: 'fiamma', sopra: 'bianco', gonna: 'bianco', fiori: 'verde', maniche: 'corte', scarpe: 'rosso', in: m => { m.p('cintura', 'verde', toro(.168, .02, 6.2832, 30).rotateX(Math.PI / 2).scale(1, 1, .82), { su: 'busto', y: .02 }).p('perle', 'bianco', unisci(Array.from({ length: 11 }, (_, i) => { const a = -1.15 + i * .23; return sfera(.017, 10).translate(.098 * Math.sin(a), .412 - .036 * Math.cos(a), .078 + .062 * Math.cos(a)); })), { su: 'busto' }); } },
  // la Nonna
  casa: { di: 'nonna', ok: true, sopra: 'rosso', gonna: 'rosso', fiori: 'bianco', grembiule: 'bianco', scarpe: 'blu', colletto: 'bianco' },
  domenica: { di: 'nonna', sopra: 'verde', gonna: 'verde', bottoni: 'bianco', colletto: 'bianco', scarpe: 'blu', in: m => { m.p('cappellino', 'rosso', unisci([ell(.186, .10, .186, 26).translate(0, .365, -.02), ell(.215, .016, .215, 26).translate(0, .345, -.015)]), { su: 'testa', rx: -.07, alfa: .95 }).p('fiore', 'bianco', unisci([0, 1, 2, 3, 4].map(i => sfera(.022, 10).translate(.034 * Math.cos(i * 1.2566), .034 * Math.sin(i * 1.2566), 0))), { su: 'testa', x: .13, y: .372, z: .152, ry: .75 }).p('spilla', 'rosso', sfera(.024, 12), { su: 'busto', x: .085, y: .33, z: .125 }); m.tieni('S', borsa({ colore: 'rosso' }), { come: 'piatto', y: -.1, z: .03, rz: Math.PI }); } },
  notte: { di: 'nonna', sopra: 'bianco', gonna: 'bianco', fiori: 'azzurro', scarpe: 'rosso', in: m => { m.p('scialle', 'azzurro', ell(.235, .115, .175, 30), { su: 'busto', y: .345, z: -.012, alfa: .9 }).p('nodo', 'azzurro', unisci([ell(.045, .024, .02).rotateZ(.5).translate(-.035, 0, 0), ell(.045, .024, .02).rotateZ(-.5).translate(.035, 0, 0), cap([0, 0, 0], [-.03, -.09, .01], .014, .02, 8), cap([0, 0, 0], [.03, -.085, .01], .014, .02, 8)]), { su: 'busto', y: .31, z: .175 }); } },
};
const PULITO = { sopra: 'bianco', sotto: 'blu', gonna: null, fiori: null, grembiule: null, sciarpa: null, foulard: null, cravatta: null, righe: null, bottoni: null, polsini: null, colletto: null, corti: false, maniche: 'lunghe', scarpe: 'blu', cappello: null };

/** Crea un attore. o.vestito = nome in VESTITI o COSTUMI (se manca, il suo di sempre); il resto di o va a persona(). */
export function attore(chi, o = {}) {
  const V = VOLTI[chi]; if (!V) throw new Error(`attore sconosciuto: ${chi}. Ci sono: ${Object.keys(VOLTI).join(', ')}`);
  const nome = o.vestito || V.vestito, W = VESTITI[nome] || COSTUMI[nome]; if (!W) throw new Error(`vestito sconosciuto: ${nome}. Ci sono: ${[...Object.keys(VESTITI), ...Object.keys(COSTUMI)].join(', ')}`);
  const { di, ok, in: cuci, testa, chioma, ...veste } = W, { vestito, ...resto } = o, m = persona({ nome: chi, ...PULITO, ...V.base, ...veste, ...resto });
  if (V.chioma && chioma !== false) m.p('capelli', V.capelli || 'rosso', V.chioma(), { su: 'testa', y: .2, lucido: .5, alfa: .95 });
  if (cuci) cuci(m, V); recita(m, { rossetto: V.rossetto, ciglia: V.ciglia }); return Object.assign(m, { chi, voce: V.voce, vestito: nome, alto: 1.735 * m.scala });
}
export const fiamma = (o = {}) => attore('fiamma', o), nonna = (o = {}) => attore('nonna', o);

/** Quanto sono aperte le palpebre adesso (1 aperte, .1 chiuse): battiti irregolari, diversi per ogni persona. */
export function palpebre(t, m) { const g = 3.4, k = Math.floor((t + m.fase * 1.7) / g), u = (t + m.fase * 1.7) - k * g, q = .5 + 2.2 * (Math.sin(k * 12.9898 + m.seme * 4.1) * .5 + .5), v = u - q; return v < 0 || v > .2 ? 1 : v < .05 ? .5 : v < .12 ? .1 : .5; }
/** Mette una faccia (nome in FACCE, o un oggetto con gli stessi campi) sopra una posa. u = quanto (0..1), bat = palpebre(t, m). */
export function faccia(p, f, u = 1, bat = 1) {
  const F = typeof f === 'string' ? FACCE[f] : f; if (!F) throw new Error(`faccia sconosciuta: ${f}. Ci sono: ${Object.keys(FACCE).join(', ')}`); const S = { occhi: 1, ciglia: 0, cS: 0, cD: 0, aggrotta: 0, sorriso: .5, storta: 0, bocca: 0, larga: 0 };
  for (const k in S) { const a = p[k] ?? S[k], b = (F[k] ?? S[k]) * (k === 'occhi' ? bat : 1); p[k] = a + (b - a) * u; } const g = p.sguardo || [0, 0], h = F.sguardo || [0, 0]; p.sguardo = [g[0] + (h[0] - g[0]) * u, g[1] + (h[1] - g[1]) * u];
  if (F.testa) ['rx', 'ry', 'rz'].forEach((k, i) => { p.testa[k] = (p.testa[k] || 0) + F.testa[i] * u; }); if (F.spalle) p.spalle = (p.spalle || 0) + F.spalle * u; return p;
}
