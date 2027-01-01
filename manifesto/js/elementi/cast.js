// La compagnia di Manifesto: attori col volto fisso e i vestiti che cambiano. Il volto (VOLTI) non si tocca mai, i vestiti (VESTITI qui, costumi storici in costumi.js) si scelgono scena per scena.
//   E.fiamma()                       come in "The Italian Goodbye"
//   E.fiamma({ vestito: 'mare' })    come in "The Two-Hour Rule"
//   E.nonna()                        la Nonna dei due film
//   E.attore('fiamma', { vestito: 'toga' })   lo stesso volto in un altro secolo
// Ogni attore ha gia' la bocca che parla (recita.js) e m.chi, m.voce, m.alto (altezza in metri).
import { cap, ell, sfera, toro, tubo, unisci, estrudi, poli } from '../forme.js';
import { persona } from './persone.js';
import { recita, chiomaFiamma } from './recita.js';
import { COSTUMI, alloro, barbaLunga, paggio, coroncina, spettinati, coppola, sul, raggio } from './costumi.js';
import { FACCE } from './facce.js';
import { borsa } from './vari.js';
import { GENTE } from './gente.js';
import { alex } from './alex.js';
import { monnalisa } from './gioconda.js';
import { chiomaLisa, incornicia, baffiManubrio, gestiVincenzo } from './rapimento.js';

/** Chi e': quello che non cambia mai. voce = campione in voci/. */
export const VOLTI = {
  fiamma: { base: { seme: 7, capelli: ['nessuno', 'rosso'], orecchini: 'bianco' }, rossetto: 'rosso', ciglia: true, chioma: chiomaFiamma, k: 1.17, vestito: 'verde', voce: 'fiamma' },
  nonna: { base: { seme: 2, capelli: ['chignon', 'bianco'], occhiali: 'azzurro', larg: 1.15, alto: .93 }, ciglia: false, vestito: 'casa', voce: 'nonna' },
  // volti nuovi, salvati da Giulio il 27/12/2026 (python3 -m manifesto.fogli volti)
  zio: { pelata: true, in: (m, W) => W.sottoCappello || W.senzaCapelli || coroncina(m, 'blu'), capelli: 'blu', base: { seme: 9, capelli: ['nessuno', 'blu'], baffi: 'blu', pancia: 1.05, larg: 1.14 }, ciglia: false, vestito: 'camicia', voce: 'zio' },
  bimbo: { chioma: spettinati, capelli: 'rosso', k: 1.12, base: { seme: 11, bambino: true, capelli: ['nessuno', 'rosso'] }, ciglia: false, vestito: 'gioco', voce: 'bimbo' },
  narratore: { pelata: true, in: (m, W) => { if (!W.sottoCappello && !W.senzaCapelli) coroncina(m, 'bianco'); barbaLunga(m, 'bianco', .10); }, capelli: 'bianco', base: { seme: 12, capelli: ['nessuno', 'bianco'], baffi: 'bianco', alto: .97 }, ciglia: false, vestito: 'cantastorie', voce: 'narratore' },
  // comparse da vestire: con i costumi storici diventano chi serve
  uomo: { base: { seme: 21, capelli: ['corti', 'blu'] }, ciglia: false, vestito: 'giacca' },
  romano: { base: { seme: 22, capelli: ['corti', 'blu'] }, ciglia: false, vestito: 'toga' },
  donna: { base: { seme: 23, capelli: ['lunghi', 'blu'], orecchini: 'bianco' }, rossetto: 'rosso', ciglia: true, vestito: 'verdeC' },
  vecchio: { pelata: true, in: (m, W) => W.sottoCappello || W.senzaCapelli || coroncina(m, 'bianco'), capelli: 'bianco', base: { seme: 24, capelli: ['nessuno', 'bianco'], barba: 'bianco', baffi: 'bianco', alto: .95 }, ciglia: false, vestito: 'giacca' },
  // personaggi della storia: volto e costume gia' abbinati
  cesare: { base: { seme: 31, capelli: ['corti', 'blu'], naso: .026 }, ciglia: false, vestito: 'togaPorpora', in: (m, W) => W.sottoCappello || alloro(m) },
  bruto: { pelata: true, in: (m, W) => W.sottoCappello || W.senzaCapelli || coroncina(m, 'blu'), capelli: 'blu', base: { seme: 38, capelli: ['nessuno', 'blu'], larg: 1.1, naso: .03 }, ciglia: false, vestito: 'toga' },
  dante: { base: { seme: 32, capelli: ['nessuno', 'blu'], naso: .032 }, ciglia: false, vestito: 'dante' },
  leonardo: { base: { seme: 33, capelli: ['nessuno', 'bianco'], baffi: 'bianco' }, chioma: paggio(.36), capelli: 'bianco', k: 1.06, ciglia: false, vestito: 'pittore', in: m => barbaLunga(m) },
  colombo: { base: { seme: 34, capelli: ['nessuno', 'bianco'], naso: .025 }, chioma: paggio(.24), capelli: 'bianco', k: 1.06, ciglia: false, vestito: 'navigatore' },
  galileo: { base: { seme: 35, capelli: ['corti', 'bianco'], baffi: 'bianco' }, ciglia: false, vestito: 'studioso', in: m => barbaLunga(m, 'bianco', .14) },
  garibaldi: { base: { seme: 36, capelli: ['corti', 'rosso'], baffi: 'rosso' }, rossetto: 'blu', ciglia: false, vestito: 'camiciaRossa', in: m => barbaLunga(m, 'rosso', .045) },
  // il furto della Gioconda [PROPOSTA]
  monnalisa: { base: { seme: 41, capelli: ['nessuno', 'blu'], alto: .60 }, ciglia: false, vestito: 'gioconda', voce: 'fiamma', dopo: (m, o) => monnalisa(m, o) },      // rifatta dal quadro vero, coi colori della foto: APPROVATA (Giulio, 28/12/2026)
  gioconda: { base: { seme: 41, capelli: ['nessuno', 'blu'], alto: .60 }, chioma: chiomaLisa, capelli: 'blu', rossetto: 'rosso', ciglia: true, vestito: 'gioconda', voce: 'fiamma', dopo: (m, o) => incornicia(m, o) },
  vincenzo: { base: { seme: 42, capelli: ['corti', 'blu'], alto: .95, naso: .026 }, ciglia: false, vestito: 'camice', in: m => baffiManubrio(m), dopo: m => gestiVincenzo(m) },
  verdi: { base: { seme: 37, capelli: ['corti', 'bianco'], barba: 'bianco', baffi: 'bianco' }, ciglia: false, vestito: 'gentiluomo' },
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
Object.assign(VESTITI, {
  camicia: { di: 'zio', sopra: 'bianco', sotto: 'azzurro', scarpe: 'blu', colletto: 'bianco', in: m => { m.p('bretelle', 'rosso', unisci([-1, 1].map(s => tubo([-.03, .02, .07, .12, .17, .22, .27, .33, .37, .40].map(y => { const q = sul(s * Math.asin(Math.min(.97, (.088 - .012 * y) / (raggio(y) + .008))), y, .008), b = 1 - Math.pow((y - .09) / .166, 2) - Math.pow(q[0] / .188, 2); return [q[0], y, Math.max(q[2], b > 0 ? .05 + .153 * Math.sqrt(b) + .006 : 0)]; }), .013, 44, 7))), { su: 'busto' }); } },
  cantastorie: { di: 'narratore', sopra: 'blu', sotto: 'blu', scarpe: 'rosso', sciarpa: 'rosso', bottoni: 'bianco', in: (m, V) => coppola(m, 'verde', V.k || 1) },
  gioco: { di: 'bimbo', sopra: 'bianco', righe: 'azzurro', maniche: 'corte', sotto: 'verde', corti: true, scarpe: 'rosso' },
  verdeC: { di: 'donna', sopra: 'bianco', gonna: 'verde', scarpe: 'rosso' },
});
const DONNE = new Set(['nonna', 'signora', 'cliente', 'ragazza', 'bimba', 'scooterista']);
const PULITO = { sopra: 'bianco', sotto: 'blu', gonna: null, fiori: null, grembiule: null, sciarpa: null, foulard: null, cravatta: null, righe: null, bottoni: null, polsini: null, colletto: null, corti: false, maniche: 'lunghe', scarpe: 'blu', cappello: null };

/** Crea un attore. o.vestito = nome in VESTITI o COSTUMI (se manca, il suo di sempre); il resto di o va a persona(). */
export function attore(chi, o = {}) {
  if (chi === 'alex') return Object.assign(alex(o), { vestito: 'foulard' });      // [PROPOSTA] il lupo ha il suo modello, le sue facce e i suoi gesti (alex.js)
  const V = VOLTI[chi]; if (!V && GENTE[chi]) { const m = recita(GENTE[chi](), { ciglia: DONNE.has(chi) }); return Object.assign(m, { chi, alto: 1.735 * m.scala }); }      // le comparse: persone della libreria, con la bocca che parla
  if (!V) throw new Error(`attore sconosciuto: ${chi}. Ci sono: ${[...Object.keys(VOLTI), ...Object.keys(GENTE)].join(', ')}`);
  const nome = o.vestito || V.vestito, W = VESTITI[nome] || COSTUMI[nome]; if (!W) throw new Error(`vestito sconosciuto: ${nome}. Ci sono: ${[...Object.keys(VESTITI), ...Object.keys(COSTUMI)].join(', ')}`);
  const { di, ok, epoca, in: cuci, testa, chioma, sottoCappello, senzaCapelli, ...veste } = W, { vestito, ...resto } = o, B = { ...V.base, ...(resto.capelli ? { capelli: resto.capelli } : {}) }, corti = ['corti', 'ciuffo', 'ricci', 'chignon', 'frangia', 'codini']; if (senzaCapelli) B.capelli = ['nessuno', B.capelli[1]]; else if (sottoCappello && corti.includes(B.capelli[0])) B.capelli = ['sotto', B.capelli[1]];      // sotto un cappello restano solo i capelli ai lati
  const { capelli: _c, ...altro } = resto, m = persona({ nome: chi, ...PULITO, ...V.base, ...veste, ...altro, ...(B.capelli ? { capelli: B.capelli } : {}) });
  if (V.chioma && chioma !== false) m.p('capelli', V.capelli || 'rosso', V.chioma(), { su: 'testa', y: .2, lucido: .5, alfa: .95 });
  if (cuci) cuci(m, V); if (V.in) V.in(m, W); recita(m, { rossetto: V.rossetto, ciglia: V.ciglia }); if (V.dopo) V.dopo(m, o); if (o.sbatte) m.sbatte = o.sbatte; return Object.assign(m, { chi, voce: V.voce, vestito: nome, alto: 1.735 * m.scala });
}
export const fiamma = (o = {}) => attore('fiamma', o), nonna = (o = {}) => attore('nonna', o);

/** Quanto sono aperte le palpebre adesso (1 aperte, .1 chiuse): battiti irregolari, diversi per ogni persona. Con "opzioni": {"sbatte": {"fino": 3, "quando": [2.4]}} fino al secondo 3 batte solo a 2.4 (chi finge di essere un quadro). */
export function palpebre(t, m) { if (m.sbatte && t < m.sbatte.fino) { for (const q of m.sbatte.quando || []) { const v = t - q; if (v >= 0 && v < .24) return v < .05 ? .5 : v < .15 ? .1 : .5; } return 1; } const g = 3.4, k = Math.floor((t + m.fase * 1.7) / g), u = (t + m.fase * 1.7) - k * g, q = .5 + 2.2 * (Math.sin(k * 12.9898 + m.seme * 4.1) * .5 + .5), v = u - q; return v < 0 || v > .2 ? 1 : v < .05 ? .5 : v < .12 ? .1 : .5; }
/** Mette una faccia (nome in FACCE, o un oggetto con gli stessi campi) sopra una posa. u = quanto (0..1), bat = palpebre(t, m). */
export function faccia(p, f, u = 1, bat = 1) {
  const F = typeof f === 'string' ? FACCE[f] : f; if (!F) throw new Error(`faccia sconosciuta: ${f}. Ci sono: ${Object.keys(FACCE).join(', ')}`); const S = { occhi: 1, ciglia: 0, cS: 0, cD: 0, aggrotta: 0, sorriso: .5, storta: 0, bocca: 0, larga: 0, ...(F.chiudeS || p.chiudeS ? { chiudeS: 0 } : {}), ...(F.chiudeD || p.chiudeD ? { chiudeD: 0 } : {}) };
  for (const k in S) { const a = p[k] ?? S[k], b = (F[k] ?? S[k]) * (k === 'occhi' ? bat : 1); p[k] = a + (b - a) * u; } const g = p.sguardo || [0, 0], h = F.sguardo || [0, 0]; p.sguardo = [g[0] + (h[0] - g[0]) * u, g[1] + (h[1] - g[1]) * u];
  if (F.testa) ['rx', 'ry', 'rz'].forEach((k, i) => { p.testa[k] = (p.testa[k] || 0) + F.testa[i] * u; }); if (F.spalle) p.spalle = (p.spalle || 0) + F.spalle * u; return p;
}
