// Come si tiene in mano ogni oggetto: E.prendi(persona, 'D', 'telefono'). Il gesto giusto da abbinare e' in fondo alla riga.
import * as T1 from './tavola.js'; import * as V1 from './vari.js'; import { mazzo } from './sala.js';
/** nome: [crea, come si tiene, gesto consigliato] */
export const PRESE = {
  telefono: [o => V1.telefono({ colore: 'verde', ...o }), { come: 'piatto', s: 1.5 }, 'telefono'],
  tazzina: [o => T1.tazzina({ piattino: false, ...o }), { come: 'manico', s: .13, dy: -.06, gira: true }, 'beve'],
  calice: [o => T1.calice(o), { come: 'pugno', s: .15, dy: -.09 }, 'brinda'],
  borsa: [o => V1.borsa({ colore: 'rosso', ...o }), { come: 'piatto', y: -.1, z: .03, rz: Math.PI }, 'fermo'],
  valigia: [o => V1.valigia({ colore: 'rosso', ...o }), { come: 'piatto', y: -.12, z: .03, rz: Math.PI, s: .8 }, 'fermo'],
  chiavi: [() => mazzo(), { come: 'pugno', s: 1.5, dy: -.03 }, 'mostra'],
};
/** Mette un oggetto in mano (mano = 'D' o 'S') e lo restituisce. x puo' correggere la presa (s, dx, dy, dz, rx, ry, rz) o l'oggetto (o). */
export function prendi(m, mano, cosa, x = {}) {
  const q = PRESE[cosa]; if (!q) throw new Error(`presa sconosciuta: ${cosa}. Ci sono: ${Object.keys(PRESE).join(', ')}`); const { gira, ...P } = q[1], { o, ...k } = x; return m.tieni(mano, q[0](o || {}), { ...P, ...(gira && mano === 'S' ? { ry: Math.PI } : {}), ...k });
}
