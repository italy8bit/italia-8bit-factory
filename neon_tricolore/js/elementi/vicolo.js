// Il vicolo di Napoli attorno al bar: case sui due lati, lanterne, panni, Vesuvio in fondo. Il vicolo corre lungo x, tra z 3,5 e z 7,9.
import { Modello, box, boxR, cil, prisma, sfera, ell, tornio, tubo, cap, facce, unisci, estrudi, poli, rett, toro } from '../forme.js';
import { casa, panni } from './case.js';
import { vesuvio, luna } from './natura.js';

/** Lanterna da muro: il braccio esce verso +z. Luce in m.lume (coordinate del modello). */
export function lanterna(o = {}) {
  const m = new Modello('lanterna'), c = o.colore || 'verde'; m.p('piastra', c, boxR(.14, .4, .06, .02), { y: -.2, z: .03 }).p('braccio', c, tubo([[0, .1, .05], [0, .2, .3], [0, .16, .55], [0, .04, .6]], .022, 18, 7)); m.nodo('l', { y: -.02, z: .6 });
  m.p('tetto', c, prisma(.19, .05, .13, 6), { su: 'l' }).p('gabbia', c, unisci([prisma(.09, .11, .04, 6).translate(0, -.36, 0), ...[0, 1, 2, 3, 4, 5].map(i => cap([.13 * Math.cos(i * 1.047), 0, .13 * Math.sin(i * 1.047)], [.09 * Math.cos(i * 1.047), -.34, .09 * Math.sin(i * 1.047)], .01, .01, 5))]), { su: 'l' }).p('lume', 'bianco', ell(.085, .13, .085, 16), { su: 'l', y: -.17, luce: 1, ombra: false }); m.lume = [0, -.2, .6]; return m;
}
/** La tazzina al neon del bar (al posto della scritta). m.accendi(0..1) */
export function insegna(o = {}) {
  const m = new Modello('insegna'), n = .055, L = { luce: 1, ombra: false }; m.p('neon', 'rosso', unisci([tubo([[-.5, .35, 0], [-.46, 0, 0], [-.3, -.26, 0], [0, -.33, 0], [.3, -.26, 0], [.46, 0, 0], [.5, .35, 0], [0, .37, 0]], n, 50, 8, true), tubo([[.47, .22, 0], [.75, .2, 0], [.74, -.08, 0], [.38, -.14, 0]], n, 20, 8)]), L).p('piatto', 'bianco', tubo([[-.72, -.42, 0], [-.3, -.52, 0], [.3, -.52, 0], [.72, -.42, 0]], n, 20, 8), L).p('fumo', 'verde', unisci([-.22, .02, .26].map(x => tubo([[x, .55, 0], [x + .08, .7, 0], [x - .06, .86, 0], [x + .04, 1.02, 0]], n * .9, 14, 8))), L); return m;
}
/** Tenda a righe sopra la vetrina. */
export function tenda(o = {}) { const m = new Modello('tenda'), n = o.n || 9, W = o.w || 4.1, e = o.fuori || 1; for (let i = 0; i < n; i++) { const a = -W / 2 + i * W / n, b = a + W / n; m.p('t' + i % 2, i % 2 ? 'bianco' : (o.colore || 'rosso'), facce([[a, .5, 0], [b, .5, 0], [b, 0, e], [a, 0, e], [b, -.23, e + .02], [a, -.23, e + .02], [(a + b) / 2, -.31, e + .02]], [[0, 3, 2, 1], [3, 5, 6, 4, 2]]), { alfa: .7 }); } return m; }
/** Cappello rovesciato per terra, quello di chi suona per strada. */
export function cappelloTerra(o = {}) { const m = new Modello('cappelloT'), c = o.colore || 'verde'; m.p('cappello', c, tornio([[0, 0], [.15, 0], [.165, .13], [.27, .15], [.272, .165], [.15, .15], [.135, .02], [0, .015]], 26)).p('nastro', 'rosso', cil(.156, .17, .045, 26), { y: .075 }); return m; }

/** Mette il vicolo sul palco. o.tutto = false: solo le case che si vedono dalla vetrina. */
export function vicolo(p, o = {}) {
  const q = { case: [], panni: [] }, A = (x, w, z) => { const d = z.d || 5; q.case.push(p.metti(casa({ w, d, seme: 3, fianchi: false, ...z }), { x, y: z.su || 0, z: 3.5 - d / 2 })); }, B = (x, w, z) => { const d = z.d || 5; q.case.push(p.metti(casa({ w, d, seme: 3, fianchi: false, ...z }), { x, z: 7.9 + d / 2, ry: Math.PI })); };
  if (o.tutto !== false) {
    A(0, 6.4, { su: 3.56, d: 5.4, piani: 2, col: 3, porta: -1, muro: 'bianco', infissi: 'verde', balconi: [[0, 1]], accese: .5, seme: 4, coperto: 'rosso', zoccolo: false });
    A(-5.75, 5.1, { piani: 3, col: 2, porta: 1, muro: 'rosso', infissi: 'verde', balconi: [[1, 0]], accese: .45, seme: 9, tipo: 'piatto', coperto: 'bianco' }); A(-10.9, 5.2, { piani: 4, col: 2, porta: 0, muro: 'verde', infissi: 'bianco', balconi: [[1, 1], [2, 0]], accese: .5, seme: 11, tipo: 'padiglione', fiori: false });
    A(-15.8, 4.6, { piani: 3, col: 2, porta: 1, muro: 'bianco', infissi: 'rosso', accese: .5, seme: 13, fiori: false }); A(5.8, 5.2, { piani: 4, col: 2, porta: 1, muro: 'verde', infissi: 'bianco', balconi: [[1, 0], [2, 1]], accese: .5, seme: 15, tipo: 'piatto', fiori: false, coperto: 'rosso' });
    B(-13.4, 5.6, { piani: 3, col: 2, porta: 0, muro: 'verde', infissi: 'bianco', accese: .5, seme: 17, coperto: 'rosso', fiori: false }); B(-18.2, 4.0, { piani: 2, col: 2, porta: 1, muro: 'rosso', infissi: 'bianco', accese: .5, seme: 27, tipo: 'piatto', fiori: false, coperto: 'bianco' });
    for (const [x, y, l, s] of [[-3.6, 6.1, 4.4, 1], [-8.4, 7.4, 4.4, 2], [-13.2, 6.4, 4.4, 3], [3.4, 7.2, 4.4, 4]]) { const P = panni({ l, capi: [[['maglia', 'verde'], ['telo', 'bianco'], ['calzoni', 'rosso']], [['telo', 'rosso'], ['calze', 'bianco'], ['maglia', 'verde']], [['calzoni', 'bianco'], ['telo', 'verde'], ['maglia', 'bianco']], [['maglia', 'rosso'], ['calze', 'verde'], ['telo', 'bianco']]][s - 1] }); q.panni.push(p.metti(P, { x, y, z: 5.7, ry: Math.PI / 2 })); }
    p.metti(vesuvio({ lava: false }), { x: -150, z: 9, y: -1.5, s: 3.2 }); const L = o.luna || [-140, 34, 20]; p.metti(luna(), { x: L[0], y: L[1], z: L[2], s: L[3] || 5.2 });
  }
  B(-2.6, 5.4, { piani: 4, col: 2, porta: 1, muro: 'bianco', infissi: 'verde', balconi: [[1, 0], [2, 1]], accese: .55, seme: 21, tipo: 'piatto', coperto: 'rosso' }); B(2.9, 5.4, { piani: 3, col: 2, porta: 0, muro: 'rosso', infissi: 'bianco', balconi: [[1, 1]], accese: .6, seme: 23, tipo: 'padiglione', coperto: 'rosso' }); B(-8.0, 5.2, { piani: 3, col: 2, porta: 1, muro: 'rosso', infissi: 'verde', balconi: [[1, 0]], accese: .5, seme: 25, fiori: false });
  p.metti(tenda(), { x: -.9, y: 2.62, z: 3.5 }); p.metti(insegna(), { x: 1.92, y: 3.62, z: 3.8, s: .9 }); q.lanterne = [[-4.3, 3.3, 3.5, 0], [-9.6, 3.5, 7.9, Math.PI], [4.0, 3.4, 3.5, 0]].map(([x, y, z, ry]) => { p.metti(lanterna(), { x, y, z, ry }); return [x, y - .2, z + (ry ? -.6 : .6)]; });
  q.muovi = t => q.panni.forEach((m, i) => m.muovi(t + i * .7)); return q;
}
