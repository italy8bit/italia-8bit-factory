// La spiaggia: sabbia, mare, cabine, sdraio e la pesca del reato. Misure in metri. Il mare sta verso -z, la riva a z = 0.
import { T, Modello, box, boxR, cil, sfera, ell, toro, cap, tubo, poli, rett, estrudi, telo, unisci, tornio, caso } from '../forme.js';
const G = 2 * Math.PI;
/** Quanto sale la sabbia: piatta dove si sta, dune basse dietro, scende sotto l'acqua. */
export const duna = (x, z) => z < .3 ? .16 * (z - .3) : .018 * Math.sin(x * 1.1 + z * .7) * Math.min(1, (z - .3) / 2) + .008 * Math.sin(x * 2.7 - z * 1.9) * Math.min(1, (z - .3) / 2);
export function sabbia(o = {}) { const m = new Modello('sabbia'), W = o.w || 40, D = o.d || 16; m.bordo = 0; m.glow = 0; m.p('sabbia', 'bianco', telo((u, v) => { const x = (u - .5) * W, z = D - v * (D + 2.4); return [x, duna(x, z), z]; }, 70, 40), { alfa: 1, lucido: 0, ombra: false }); return m; }
/** Mare fino all'orizzonte, con la schiuma che va e viene sulla riva. o.giro = secondi del ciclo. */
export function mare(o = {}) {
  const m = new Modello('mareG'), W0 = G / (o.giro || 4), riva = (x, t) => -.12 + .30 * Math.sin(W0 * t) + .10 * Math.sin(x * 1.3 + 1) + .05 * Math.sin(x * 3.1 - W0 * t); m.bordo = 0; m.glow = 0;
  const f = t => telo((u, v) => { const q = Math.pow(v, 3), z = riva(0, t) * (1 - v) - 90 * q, L = 7 + 90 * q, x = (u - .5) * 2 * L, d = -z, a = .055 * Math.min(1, d / 2.5) * Math.max(0, 1 - d / 40), zz = v === 0 ? riva(x, t) : z; return [x, -.035 + a * (Math.sin(d * 2.1 + W0 * t + .5 * Math.sin(x * .8)) + .6 * Math.sin(x * 1.7 + d * .9 - W0 * t)), zz]; }, 56, 60);
  const s = (dz, w, k) => t => telo((u, v) => { const x = (u - .5) * 14, y = riva(x, t * 1) + dz + .05 * Math.sin(x * 5 + W0 * t * k); return [x, .012 + .012 * Math.sin(v * Math.PI) + (dz < 0 ? .03 : 0), y + (.5 - v) * w * (.7 + .3 * Math.sin(x * 2.3 + k))]; }, 90, 3);
  m.p('mare', 'azzurro', f(0), { vivo: f, alfa: .92, ombra: false, lucido: 1 }); [[.02, .16, 1], [-.85, .09, 2]].forEach(([dz, w, k], i) => { const g = s(dz, w, k); m.p('schiuma' + i, 'bianco', g(0), { vivo: g, alfa: .95, ombra: false, luce: .5, lucido: 0 }); });
  // luccichii: trattini chiari che si accendono e si spengono, piu' fitti sotto il sole (o.sole = x verso cui brilla)
  const r = caso(4), L = Array.from({ length: 110 }, (_, i) => { const d = 2.2 + 55 * Math.pow(i / 110, 2.2), sx = (r() + r() + r() - 1.5) * (i % 3 ? .34 : .9); return { d, x: d * ((o.sole || 0) * (i % 3 ? 1 : .2) + sx), w: (.10 + .13 * r()) * (1 + d * .13), h: .012 + d * .0022, f: r() }; });
  const g = t => { const P = []; for (const q of L) { const k = Math.max(0, Math.sin(W0 * t * (1 + (q.f * 2 | 0)) + q.f * 40)), w = q.w * k, h = q.h * Math.min(1, k * 2), y = .10; P.push(q.x - w, y - h, -q.d, q.x + w, y - h, -q.d, q.x, y + h, -q.d, q.x - w, y - h, -q.d + .001, q.x, y - 2.2 * h, -q.d + .001, q.x + w, y - h, -q.d + .001); } const b = new T.BufferGeometry(); b.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); b.computeVertexNormals(); return b; };
  m.p('luce', 'bianco', g(0), { vivo: g, luce: 1, alfa: 1, ombra: false, lucido: 0 }); return m;
}
/** Cabina a righe, come negli stabilimenti di una volta. */
export function cabina(o = {}) {
  const m = new Modello('cabina'), c = o.colore || 'rosso', w = 1.3, h = 2.05; m.p('muri', 'bianco', box(w, h, 1.3), { y: .12, motivo: 'righeV', passo: .32, colore2: c }).p('basi', 'bianco', unisci([-.5, .5].flatMap(x => [-.5, .5].map(z => box(.12, .14, .12).translate(x, 0, z)))));
  m.p('tetto', c, estrudi(poli([[-.8, 0], [.8, 0], [0, .62]]), 1.55, [], .02), { y: h + .12 }).p('porta', c, boxR(.62, 1.6, .06, .02), { y: .18, z: .66 }).p('oblo', 'bianco', cil(.12, .12, .04, 20).rotateX(Math.PI / 2), { y: 1.35, z: .69 }).p('pomo', 'bianco', sfera(.03, 10), { x: .22, y: .95, z: .71 }); return m;
}
/** Sdraio di tela a righe. Ci si siede guardando +z. */
export function sdraio(o = {}) {
  const m = new Modello('sdraio'), c = o.colore || 'verde', L = []; for (const x of [-.33, .33]) L.push(cap([x, .02, .62], [x, 1.18, -.52], .024), cap([x * .9, .02, -.5], [x * .9, .56, .5], .022)); L.push(cap([-.33, 1.18, -.52], [.33, 1.18, -.52], .024), cap([-.3, .5, .42], [.3, .5, .42], .022), cap([-.33, .06, .58], [.33, .06, .58], .02));
  m.p('legno', 'bianco', unisci(L)).p('tela', 'bianco', telo((u, v) => { const y = .5 + (1.16 - .5) * v, z = .42 - .93 * v, k = Math.sin(v * Math.PI); return [(u - .5) * .58, y - .27 * k, z - .10 * k]; }, 12, 14), { motivo: 'righeV', passo: .145, colore2: c, alfa: .85 }); return m;
}
export function asciugamano(o = {}) { const m = new Modello('telo'); m.p('telo', 'bianco', telo((u, v) => [(u - .5) * .85, .03 + .012 * Math.sin(u * 9 + v * 5), (.5 - v) * 1.7], 10, 16), { motivo: 'righeV', passo: .213, colore2: o.colore || 'rosso', alfa: 1 }); return m; }
/** La pesca: rossa con una guancia chiara (tutta rossa sembra una mela), col solco, la foglia e (se morsa) il morso chiaro. Raggio 1. */
export function pesca(o = {}) {
  const m = new Modello('pesca'), g = sfera(1, 44), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const v = new T.Vector3().fromBufferAttribute(p, i), a = Math.atan2(v.x, v.z), s = Math.exp(-a * a * 16) * .10 * (1 - Math.abs(v.y) * .3), su = .16 * Math.exp(-(v.x * v.x + v.z * v.z) * 9) * (v.y > 0 ? 1 : .35); v.multiplyScalar(1 - s); v.y -= su * Math.sign(v.y); if (o.morsa) { const c = new T.Vector3(.62, .35, .85), d = v.distanceTo(c); if (d < .62) v.sub(c).multiplyScalar(-.55 + 0).add(c).multiplyScalar(.82); } p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); m.p('polpa', 'rosso', g, { alfa: .97, lucido: .25, motivo: 'guancia', passo: 1, colore2: 'bianco' }); if (o.morsa) m.p('morso', 'bianco', ell(.46, .46, .2, 20).applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 0, 1), new T.Vector3(.62, .35, .85).normalize())), { x: .42, y: .24, z: .58, alfa: 1 });
  m.p('gambo', 'verde', cap([0, .8, 0], [.05, 1.12, 0], .05, .04)).p('foglia', 'verde', telo((u, v) => { const w = .24 * Math.sin(Math.PI * v) * (u * 2 - 1); return [.06 + .8 * v, 1.08 + .28 * Math.sin(v * 2.4) - .4 * Math.abs(w), w]; }, 6, 12)); return m;
}
export function secchiello(o = {}) { const m = new Modello('secchiello'); m.p('secchio', o.colore || 'rosso', tornio([[0, 0], [.11, 0], [.15, .25], [.165, .26], [.16, .28], [.135, .27], [.1, .03], [0, .03]], 24)).p('manico', 'bianco', toro(.15, .009, Math.PI, 20), { y: .27, rx: .5 }).p('paletta', 'verde', unisci([cap([.26, .02, .1], [.42, .03, .22], .014), ell(.06, .015, .09, 14).rotateY(.9).translate(.21, .02, .06)])); return m; }
export function gabbiano(o = {}) {      // m.batti(t): un battito d'ali al secondo
  const m = new Modello('gabbiano'); m.p('corpo', 'bianco', unisci([ell(.09, .08, .24, 16), sfera(.075, 14).translate(0, .06, .22)])).p('becco', 'rosso', cap([0, .05, .28], [0, .035, .36], .018, .006, 8)).p('occhi', 'blu', unisci([-1, 1].map(s => sfera(.012, 8).translate(s * .06, .08, .26)))); for (const s of [1, -1]) { m.nodo('ala' + s); m.p('ala' + s, 'bianco', telo((u, v) => [s * .55 * u, .06 * Math.sin(u * 3) , (.5 - v) * .2 * (1 - .75 * u) - .08 * u], 10, 4), { su: 'ala' + s }); }
  m.batti = t => { const a = .15 + .45 * Math.sin(t * G); m.nodi['ala1'].rotation.z = a; m.nodi['ala-1'].rotation.z = -a; }; m.batti(0); return m;
}
