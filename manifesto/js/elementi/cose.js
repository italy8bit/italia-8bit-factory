// Tutte le cose per nome [PROPOSTA]: E.cosa({ tipo: 'divano', ... }). Le famiglie stanno in cose_casa.js, cose_cibo.js, cose_lavoro.js, cose_svago.js, cose_antiche.js.
// Misure in metri, base a y = 0, davanti = +z. Quelle "a parete" hanno l'attacco in z = 0. m.muovi(t) se si muovono, m.posti = dove ci si siede, m.lume = dove mettere la luce.
import { caso } from '../forme.js';
import { Catena } from './animali.js';
import { CASA } from './cose_casa.js';
import { CIBO } from './cose_cibo.js';
import { LAVORO } from './cose_lavoro.js';
import { SVAGO } from './cose_svago.js';
import { ANTICHE } from './cose_antiche.js';
export const FAMIGLIE = { casa: CASA, cibo: CIBO, lavoro: LAVORO, svago: SVAGO, antiche: ANTICHE };
export const COSE = Object.assign({}, ...Object.values(FAMIGLIE));
/** Una cosa per nome. L'elenco completo e' in E.COSE (e nel foglio delle cose). */
export function cosa(o = {}) { const f = COSE[o.tipo]; if (!f) throw new Error(`cosa sconosciuta: ${o.tipo}. Ci sono: ${Object.keys(COSE).join(', ')}`); const m = new Catena('cosa_' + o.tipo); f(m, o, caso(o.seme || 3)); return m; }
/** Uno scaffale o una mensola piena: E.mensolata({ w: 1.2, di: ['libri', 'vasi'], ripiani: 2 }) (a parete, dal basso). Merci: vedi MERCI in _cose.js. */
export { MERCI } from './_cose.js';
