// Milano d'inverno, vista dalla nonna: nebbia, guglie, pioggia. E Carla, che non ha aspettato le due ore. Misure in metri.
import { T, Modello, box, cil, cap, sfera, ell, poli, estrudi, unisci, telo, caso, facce } from '../forme.js';
import { persona } from './persone.js';
import { recita } from './recita.js';
import { salvagente, secchiello, gabbiano } from './spiaggia.js';
/** Una facciata piena di guglie, piatta come una quinta di teatro. */
export function guglie(o = {}) {
  const m = new Modello('guglie'), W = o.w || 9, H = o.h || 6.5, n = 9, P = [[-W / 2, 0], [W / 2, 0]], S = []; for (let i = n; i >= 0; i--) { const x = -W / 2 + W * i / n, k = 1 - Math.abs(i / n - .5) * 2, h = H * (.42 + .40 * k); P.push([x, h]); }
  for (let i = 0; i <= n; i++) { const x = -W / 2 + W * i / n, k = 1 - Math.abs(i / n - .5) * 2, h = H * (.42 + .40 * k), a = H * (.16 + .13 * k); S.push(box(.34, h + .1, .34).translate(x, 0, .12), facce([[x - .2, h, -.08], [x + .2, h, -.08], [x + .2, h, .32], [x - .2, h, .32], [x, h + a, .12]], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]), sfera(.06, 8).translate(x, h + a, .12)); }
  const buchi = [[0, .62], [-W * .28, .46], [W * .28, .46]].map(([x, k]) => { const w = W * .075, h = H * k * .55; return poli([[x - w, .02], [x + w, .02], [x + w, h * .72], [x, h], [x - w, h * .72]]); }); m.p('muro', 'bianco', estrudi(poli(P), .3, buchi), { alfa: .9, lucido: 0 }).p('guglie', 'bianco', unisci(S), { alfa: .95, lucido: 0 }).p('vetri', 'blu', box(W * .8, H * .36, .05), { z: -.2, alfa: 1, lucido: 0 }); return m;
}
/** Pioggia fitta e sottile, a tempo: ricomincia ogni secondo. */
export function pioggia(o = {}) { const m = new Modello('pioggia'), r = caso(9), L = Array.from({ length: o.n || 70 }, () => [(r() - .5) * (o.w || 3.4), r(), (r() - .5) * (o.d || 2.4), .09 + .09 * r()]), f = t => { const P = [], w = .0045; for (const [x, y0, z, h] of L) { const y = 3.4 * (1 - (((t * 1.0 + y0) % 1) + 1) % 1); P.push(x - w, y, z, x + w, y, z, x + w - .012, y + h, z, x - w, y, z, x + w - .012, y + h, z, x - w - .012, y + h, z); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); g.computeVertexNormals(); return g; }; m.bordo = 0; m.glow = 0; m.p('gocce', 'bianco', f(0), { vivo: f, luce: .7, alfa: .9, ombra: false, lucido: 0 }); return m; }
/** Carla: cappotto blu fino al ginocchio, salvagente in vita, secchiello in mano, un piccione in testa al posto del gabbiano. */
export function carla() {
  const m = persona({ nome: 'carla', seme: 21, capelli: ['lunghi', 'rosso'], sopra: 'blu', gonna: 'blu', scarpe: 'blu', sciarpa: 'bianco', bottoni: 'bianco' }); m.nodo('giro', { su: 'busto', y: -.02 }); m.metti(salvagente({ r: .255, g: .088 }), { su: 'giro', rx: .06 }); m.tieni('D', secchiello({ colore: 'rosso' }), { come: 'pugno', s: .95, y: -.10, z: .04, rz: -Math.PI / 2, dx: -.39 }); m.nodo('nido', { su: 'testa', x: -.02, y: .40, z: -.01 }); m.piccione = m.metti(gabbiano(), { su: 'nido', s: .62, ry: -.7 }); return recita(m, {});
}
