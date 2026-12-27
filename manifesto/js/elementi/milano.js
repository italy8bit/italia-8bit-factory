// Milano d'inverno, vista dalla nonna: nebbia, guglie, pioggia. E Carla, che non ha aspettato le due ore. Misure in metri.
import { T, Modello, box, cil, cap, sfera, ell, poli, estrudi, unisci, telo, caso, facce } from '../forme.js';
import { persona } from './persone.js';
import { recita } from './recita.js';
import { salvagente, secchiello } from './spiaggia.js';
/** Una facciata piena di guglie, piatta come una quinta di teatro. */
export function guglie(o = {}) {
  const m = new Modello('guglie'), W = o.w || 9, H = o.h || 6.5, n = 9, P = [[-W / 2, 0], [W / 2, 0]], S = []; for (let i = n; i >= 0; i--) { const x = -W / 2 + W * i / n, k = 1 - Math.abs(i / n - .5) * 2, h = H * (.42 + .40 * k); P.push([x, h]); }
  for (let i = 0; i <= n; i++) { const x = -W / 2 + W * i / n, k = 1 - Math.abs(i / n - .5) * 2, h = H * (.42 + .40 * k), a = H * (.16 + .13 * k); S.push(box(.34, h + .1, .34).translate(x, 0, .12), facce([[x - .2, h, -.08], [x + .2, h, -.08], [x + .2, h, .32], [x - .2, h, .32], [x, h + a, .12]], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]), sfera(.06, 8).translate(x, h + a, .12)); }
  const buchi = [[0, .62], [-W * .28, .46], [W * .28, .46]].map(([x, k]) => { const w = W * .075, h = H * k * .55; return poli([[x - w, .02], [x + w, .02], [x + w, h * .72], [x, h], [x - w, h * .72]]); }); m.p('muro', 'bianco', estrudi(poli(P), .3, buchi), { alfa: .9, lucido: 0 }).p('guglie', 'bianco', unisci(S), { alfa: .95, lucido: 0 }).p('vetri', 'blu', box(W * .8, H * .36, .05), { z: -.2, alfa: 1, lucido: 0 }); return m;
}
/** Pioggia fitta e sottile, a tempo: ricomincia ogni secondo. */
export function pioggia(o = {}) { const m = new Modello('pioggia'), r = caso(9), L = Array.from({ length: o.n || 70 }, () => [(r() - .5) * (o.w || 3.4), r(), (r() - .5) * (o.d || 2.4), .09 + .09 * r()]), f = t => { const P = [], w = .0045; for (const [x, y0, z, h] of L) { const y = 3.4 * (1 - (((t * 1.0 + y0) % 1) + 1) % 1); P.push(x - w, y, z, x + w, y, z, x + w - .012, y + h, z, x - w, y, z, x + w - .012, y + h, z, x - w - .012, y + h, z); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); g.computeVertexNormals(); return g; }; m.bordo = 0; m.glow = 0; m.p('gocce', 'bianco', f(0), { vivo: f, luce: .7, alfa: .9, ombra: false, lucido: 0 }); return m; }
/** Un piccione di citta': corpo grigio, ali chiuse con le due barre, collo verde, testa blu. m.becca(0..1) china la testa. */
export function piccione() {
  const m = new Modello('piccione'), ala = s => ell(.032, .062, .15, 14).rotateX(-.14).translate(s * .076, .025, -.03); m.p('corpo', 'bianco', unisci([ell(.092, .085, .17, 18).rotateX(-.25), ala(1), ala(-1)])).p('barre', 'blu', unisci([-1, 1].flatMap(s => [-.10, -.04].map(z => box(.012, .085, .024).rotateX(.35).translate(s * .105, -.012, z))))).p('coda', 'blu', box(.10, .02, .16).rotateX(.22).translate(0, -.005, -.235));
  m.nodo('capo', { y: .055, z: .115 }); m.p('collo', 'verde', cap([0, -.025, -.01], [0, .040, .02], .062, .052, 12), { su: 'capo' }).p('testa', 'blu', sfera(.058, 14).translate(0, .088, .035), { su: 'capo' }).p('becco', 'bianco', cap([0, .081, .088], [0, .067, .132], .015, .006, 8), { su: 'capo' }).p('occhi', 'rosso', unisci([-1, 1].map(s => sfera(.015, 8).translate(s * .048, .100, .062))), { su: 'capo', luce: .5 });
  m.becca = k => { m.nodi.capo.rotation.x = .55 * k; m.nodi.capo.position.z = .115 + .03 * k; }; m.becca(0); return m;
}
/** Carla: cappotto blu fino al ginocchio, salvagente in vita, secchiello in mano, un piccione in testa. */
export function carla() {
  const m = persona({ nome: 'carla', seme: 21, capelli: ['lunghi', 'rosso'], sopra: 'blu', gonna: 'blu', scarpe: 'blu', sciarpa: 'bianco', bottoni: 'bianco' }); m.nodo('giro', { su: 'busto', y: -.02 }); m.metti(salvagente({ r: .255, g: .088 }), { su: 'giro', rx: .06 }); m.tieni('D', secchiello({ colore: 'rosso' }), { come: 'pugno', s: .95, y: -.10, z: .04, rz: -Math.PI / 2, dx: -.39 }); m.nodo('nido', { su: 'testa', x: -.02, y: .40, z: -.01 }); m.piccione = m.metti(piccione(), { su: 'nido', s: .92, y: .03, ry: -.85 }); return recita(m, {});
}
