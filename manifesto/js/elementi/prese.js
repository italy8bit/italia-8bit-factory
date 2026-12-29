// Come si tiene in mano ogni oggetto: E.prendi(persona, 'D', 'telefono'). Il gesto giusto da abbinare e' in fondo alla riga.
import * as T from '/three/three.module.js'; import * as T1 from './tavola.js'; import * as V1 from './vari.js'; import { mazzo } from './sala.js';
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
  const q = PRESE[cosa]; if (!q) throw new Error(`presa sconosciuta: ${cosa}. Ci sono: ${Object.keys(PRESE).join(', ')}`); const { gira, verso, ...P } = q[1], { o, ...k } = x; if (verso) P.ry = (mano === 'S' ? 1 : -1) * verso; if (P.due || P.busto) return P.due ? inDue(m, q[0](o || {}), { ...P, ...k }) : sulBusto(m, q[0](o || {}), { ...P, ...k }); return m.tieni(mano, q[0](o || {}), { ...P, ...(gira && mano === 'S' ? { ry: Math.PI } : {}), ...k });
}
/** Una cosa tenuta con due mani (giornale, libro, volante, vassoio): sta a meta' tra i palmi e li segue. rx = quanto e' inclinata, ry gia' girata verso chi la tiene. */
export function inDue(m, ogg, x = {}) {
  const g = m.nodo('inDue' + (x.id || ''), { su: 'busto', rx: x.rx ?? 0, ry: x.ry ?? Math.PI, rz: x.rz || 0 }), P = m.posa, S = new T.Vector3(), D = new T.Vector3(), N = m.nodi; g.rotation.order = 'YXZ';
  const palmo = (l, v) => { v.set(0, x.palmo ?? -.11, .03); for (const n of ['mano', 'gomito', 'spalla']) { N[n + l].updateMatrix(); v.applyMatrix4(N[n + l].matrix); } return v; };
  const segui = () => { palmo('S', S).add(palmo('D', D)).multiplyScalar(.5); g.position.set(S.x + (x.dx || 0), S.y + (x.dy || 0), S.z + (x.dz || 0)); }; m.posa = q => { P(q); segui(); }; segui(); return m.metti(ogg, { su: 'inDue' + (x.id || ''), s: x.s || 1 });
}
/** Una cosa che sta sul petto o a tracolla (chitarra, fisarmonica, macchina fotografica): busto = [x, y, z] dal punto vita. */
export function sulBusto(m, ogg, x = {}) { const n = 'sulBusto' + (x.id || ''), [a, b, c] = x.busto; m.nodo(n, { su: 'busto', x: a, y: b, z: c, rx: x.rx || 0, ry: x.ry || 0, rz: x.rz || 0 }); return m.metti(ogg, { su: n, x: x.dx || 0, y: x.dy || 0, z: x.dz || 0, s: x.s || 1 }); }
