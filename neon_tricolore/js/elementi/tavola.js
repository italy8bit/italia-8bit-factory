// Elementi "da tavola" e oggetti piccoli: alti circa 2 unita' (per tenerli in mano o su un tavolo si rimpiccioliscono).
import { T, Modello, box, boxR, cil, prisma, sfera, ell, cupola, toro, cap, tornio, tubo, poli, rett, arco, disco, estrudi, telo, giro, unisci, caso, facce } from '../forme.js';

export function moka() {
  const m = new Modello('moka');
  m.p('base', 'bianco', prisma(.64, .5, .92, 8), { y: .02 }).p('valvola', 'rosso', cil(.055, .045, .07, 12), { rx: Math.PI / 2, y: .52, z: .52, ry: .39 });
  m.p('anello', 'rosso', tornio([[.4, 0], [.5, 0], [.54, .03], [.54, .1], [.5, .13], [.4, .13]]), { y: .93 });
  m.p('sopra', 'bianco', prisma(.47, .69, .8, 8), { y: 1.05 }).p('becco', 'bianco', facce([[.5, 1.36, 0], [.6, 1.85, .2], [.6, 1.85, -.2], [1.02, 1.88, 0]], [[0, 3, 1], [0, 2, 3], [1, 3, 2], [0, 1, 2]]));
  m.p('coperchio', 'bianco', prisma(.73, .16, .2, 8), { y: 1.85 }).p('coperchio', 'bianco', cil(.06, .05, .1), { y: 2.03 }).p('pomello', 'rosso', sfera(.135), { y: 2.2 });
  m.p('manico', 'rosso', unisci([cap([-.6, 1.62, 0], [-.97, 1.7, 0], .085), cap([-.97, 1.7, 0], [-1.07, .98, 0], .1, .085)])); return m;
}
export function tazzina(o = {}) {
  const m = new Modello('tazzina'), c = o.colore || (o.spirito ? 'azzurro' : 'bianco'), S = o.spirito ? { alfa: .4, luce: o.luce ?? .5, ombra: false } : {};   // spirito: tazzina di luce, sospesa
  if (o.piattino !== false) m.p('piattino', o.spirito ? c : 'bianco', tornio([[0, 0], [.46, 0], [.5, .05], [.96, .15], [1, .19], [.95, .2], [.5, .1], [0, .1]], 40), S);
  m.p('tazza', c, tornio([[0, .1], [.3, .1], [.36, .17], [.54, .5], [.64, .92], [.62, .95], [.58, .93], [.49, .52], [.3, .26], [0, .24]], 36), S).p('manico', c, toro(.2, .062), { x: .68, y: .58, ...S });
  m.nodo('caffe', { y: .77 }); m.p('caffe', o.dentro || 'rosso', cil(1, 1, .02), { su: 'caffe', lucido: .6 });
  /** Quanto e' piena: 0 vuota, 1 piena fino all'orlo. */
  m.livello = u => { const y = .27 + .56 * u, r = y < .52 ? .3 + (y - .26) / .26 * .19 : .49 + (y - .52) / .41 * .09; m.nodi.caffe.position.y = y; m.nodi.caffe.scale.set(r - .015, 1, r - .015); m.nodi.caffe.visible = u > .01; }; m.livello(o.pieno ?? .89); return m;
}
export function calice(o = {}) {
  const m = new Modello('calice');
  m.p('vetro', 'bianco', tornio([[0, .02], [.5, 0], [.52, .03], [.12, .09], [.055, .17], [.05, .86], [.13, .96], [.42, 1.12], [.6, 1.42], [.63, 1.68], [.57, 2.06], [.52, 2.26]], 36), { vetro: true });
  if (o.pieno !== false) m.p('vino', o.colore || 'rosso', tornio([[0, 1.03], [.2, 1.05], [.4, 1.17], [.56, 1.44], [.585, 1.62], [.57, 1.64], [0, 1.64]], 32)); return m;
}
export function gelato(o = {}) {
  const m = new Modello('gelato'), [a, b, c] = o.gusti || ['verde', 'bianco', 'rosso'];
  m.p('cono', 'bianco', tornio([[.03, 0], [.09, .04], [.48, 1.12]], 24), { motivo: 'griglia', passo: .16, alfa: .85 }).p('bordo', 'bianco', tornio([[.4, 0], [.52, 0], [.56, .06], [.52, .13], [.4, .13]]), { y: 1.08 });
  m.p('g1', a, ell(.39, .38, .39), { x: -.22, y: 1.5, z: .1 }).p('g2', b, ell(.38, .37, .38), { x: .26, y: 1.52, z: -.02 }).p('g3', c, ell(.4, .39, .4), { x: .01, y: 2.0, z: .04 }); return m;
}
export function pizza() {        // la fetta
  const m = new Modello('pizza'), z = .1;
  m.p('fetta', 'rosso', estrudi(poli([[0, .02], [.9, 1.78], [-.9, 1.78]]), .16, [], .03)).p('cornicione', 'bianco', cap([-.88, 1.84, 0], [.88, 1.84, 0], .17));
  m.p('m1', 'bianco', ell(.2, .15, .07), { x: -.36, y: 1.42, z }).p('m2', 'bianco', ell(.2, .17, .07), { x: .34, y: 1.24, z }).p('m3', 'bianco', ell(.16, .16, .07), { x: -.05, y: .72, z });
  m.p('b1', 'verde', ell(.2, .1, .05), { rz: .5, x: .08, y: 1.54, z: z + .03 }).p('b2', 'verde', ell(.18, .09, .05), { rz: -.6, x: -.18, y: 1.04, z: z + .03 }); m.nodi.radice.rotation.x = -.12; return m;
}
export function pizzaTonda() {
  const m = new Modello('pizza tonda'), r = caso(4); m.p('piatto', 'bianco', tornio([[0, 0], [1.0, 0], [1.28, .07], [1.3, .1], [1.0, .05], [0, .05]], 40), { alfa: .8 });
  m.p('cornicione', 'bianco', toro(1.0, .12, 6.2832, 40).rotateX(Math.PI / 2), { y: .16 }).p('sugo', 'rosso', cil(.95, .95, .1, 40), { y: .08 });
  for (let i = 0; i < 7; i++) { const a = i * 2.4, d = .18 + .62 * Math.sqrt((i + .5) / 7); m.p('mz' + i, 'bianco', ell(.15 + .05 * r(), .05, .14 + .05 * r()), { x: d * Math.cos(a), y: .19, z: d * Math.sin(a) }); }
  for (let i = 0; i < 4; i++) { const a = 1.2 + i * 1.7, d = .2 + .14 * i; m.p('bs' + i, 'verde', ell(.17, .04, .09), { ry: a * 2, x: d * Math.cos(a), y: .24, z: d * Math.sin(a) }); } return m;
}
export function basilico() {
  const m = new Modello('basilico'); m.p('vaso', 'rosso', tornio([[0, 0], [.4, 0], [.44, .04], [.58, .7]], 30)).p('orlo', 'rosso', tornio([[.5, 0], [.68, .02], [.72, .2], [.68, .23], [.58, .2], [.56, .14], [0, .12]], 30), { y: .68 });
  [[-.5, 1.18, .14, .5, .4], [.5, 1.2, .12, -.5, .4], [0, 1.16, .44, 0, .34], [-.3, 1.56, .02, .6, .37], [.32, 1.58, .04, -.6, .37], [.02, 1.92, .05, 0, .31], [-.12, 1.3, -.4, .2, .36]].forEach(([x, y, z, rz, a], i) => m.p('f' + i, 'verde', ell(a, .21, .3), { rz, x, y, z })); return m;
}
export function pomodoro() {
  const m = new Modello('pomodoro'); m.p('polpa', 'rosso', tornio(Array.from({ length: 17 }, (_, i) => { const a = i / 16 * Math.PI; return [.9 * Math.sin(a) * (1 + .06 * Math.sin(a)), .72 - .72 * Math.cos(a) - (i > 12 ? .1 * Math.pow((i - 12) / 4, 2) : 0)]; }), 36));
  m.p('stella', 'verde', giro(5, () => facce([[0, .02, 0], [.12, .0, .16], [0, -.06, .62], [-.12, .0, .16], [0, .1, .1]], [[4, 1, 2], [4, 2, 3], [4, 0, 1], [4, 3, 0], [0, 3, 2], [0, 2, 1]], 30)), { y: 1.37 }).p('picciolo', 'verde', cap([0, 1.38, 0], [.06, 1.66, 0], .055, .045)); return m;
}
export function anguria() {      // lo spicchio: rosso, bianco e verde, la bandiera da mangiare
  const m = new Modello('anguria'), mezzo = (r, k = 26) => poli([[-r, 0], ...Array.from({ length: k + 1 }, (_, i) => [r * Math.cos(Math.PI + i / k * Math.PI), r * Math.sin(Math.PI + i / k * Math.PI)])]);
  const anello = (r0, r1, k = 26) => poli([...Array.from({ length: k + 1 }, (_, i) => [r1 * Math.cos(Math.PI + i / k * Math.PI), r1 * Math.sin(Math.PI + i / k * Math.PI)]), ...Array.from({ length: k + 1 }, (_, i) => [r0 * Math.cos(2 * Math.PI - i / k * Math.PI), r0 * Math.sin(2 * Math.PI - i / k * Math.PI)])]);
  m.p('polpa', 'rosso', estrudi(mezzo(1.0), .42, [], .02), { y: 1.25 }).p('bianco', 'bianco', estrudi(anello(1.0, 1.1), .42), { y: 1.25 }).p('buccia', 'verde', estrudi(anello(1.1, 1.24), .42, [], .03), { y: 1.25 });
  [[-.55, -.28], [-.2, -.24], [.18, -.3], [.55, -.24], [-.36, -.55], [0, -.6], [.36, -.56], [.02, -.86]].forEach(([x, y]) => { for (const z of [.215, -.215]) m.p('semi', 'blu', ell(.035, .06, .012, 10), { x, y: y + 1.25, z }); }); return m;
}
export function peperoncino() {
  const m = new Modello('peperoncino'), P = [[-.1, 1.75, 0], [.05, 1.3, 0], [.0, .75, 0], [-.3, .25, 0], [-.72, .05, 0]], c = new T.CatmullRomCurve3(P.map(p => new T.Vector3(...p))), g = [];
  for (let i = 0; i < 26; i++) { const u = i / 25, r = .02 + .27 * Math.pow(Math.sin(Math.PI * Math.min(1, .12 + .88 * (1 - u)) * .62), 1.1) * Math.sqrt(Math.max(0, 1 - Math.pow(Math.max(0, .1 - u) / .1, 2))); g.push([c.getPoint(u), Math.max(.012, r)]); }
  const n = 16, Q = []; for (let i = 0; i + 1 < g.length; i++) for (let j = 0; j < n; j++) { const f = (k, a) => { const t = c.getTangent(k / 25), s = new T.Vector3(0, 0, 1), b = t.clone().cross(s).normalize(), q = a / n * 6.28318; return g[k][0].clone().addScaledVector(b, g[k][1] * Math.cos(q)).addScaledVector(s, g[k][1] * Math.sin(q)).toArray(); }, A = f(i, j), B = f(i, j + 1), C = f(i + 1, j + 1), D = f(i + 1, j); Q.push(A, B, C, A, C, D); }
  const h = facce(Q, Array.from({ length: Q.length / 3 }, (_, i) => [i * 3, i * 3 + 1, i * 3 + 2]), 60); m.p('bacca', 'rosso', h); m.p('cappuccio', 'verde', tornio([[.26, -.1], [.24, .02], [.1, .1], [0, .12]], 14), { x: -.1, y: 1.74, rz: .2 }).p('picciolo', 'verde', tubo([[-.1, 1.8, 0], [-.14, 2.0, 0], [-.02, 2.15, 0]], .045, 8)); return m;
}
export function fiasco() {
  const m = new Modello('fiasco'); m.p('paglia', 'bianco', tornio([[0, 0], [.42, 0], [.6, .16], [.66, .45], [.6, .78], [.5, .92]], 30), { motivo: 'righeO', passo: .13 });
  m.p('bottiglia', 'verde', tornio([[.5, .9], [.42, 1.04], [.24, 1.24], [.15, 1.45], [.13, 1.95], [.16, 1.97], [.16, 2.06], [.12, 2.07]], 26), { alfa: .6 }).p('tappo', 'rosso', cil(.1, .11, .14, 16), { y: 2.05 });
  m.p('laccio', 'rosso', toro(.165, .035), { rx: Math.PI / 2, y: 1.5 }); return m;
}
export function spaghetti() {
  const m = new Modello('spaghetti'), r = caso(3); m.p('piatto', 'azzurro', tornio([[0, 0], [.55, 0], [.62, .05], [1.2, .2], [1.22, .24], [1.16, .25], [.7, .12], [0, .1]], 40));
  for (let k = 0; k < 9; k++) { const R = .62 - k * .055, y = .2 + k * .06, a0 = r() * 6, P = Array.from({ length: 12 }, (_, i) => { const a = a0 + i / 12 * 6.2832; return [(R + .05 * Math.sin(a * 3 + k)) * Math.cos(a), y + .04 * Math.sin(a * 2 + k * 1.7), (R + .05 * Math.sin(a * 3 + k)) * Math.sin(a)]; }); m.p('p' + (k % 3), 'bianco', tubo(P, .075, 44, 7, true)); }
  m.p('nido', 'bianco', cupola(.5, .5, 24), { y: .2 }).p('sugo', 'rosso', tornio([[0, .8], [.18, .79], [.34, .7], [.44, .56], [.42, .5], [0, .5]], 9)).p('foglia', 'verde', ell(.2, .045, .11), { y: .85, ry: .5, rz: .2 }).p('foglia2', 'verde', ell(.16, .045, .1), { y: .84, x: .12, z: .06, ry: 2.1, rz: -.2 }); return m;
}
export function forchetta() {
  const m = new Modello('forchetta'); const g = [cap([0, 0, 0], [0, 1.25, 0], .055, .04, 10), boxR(.3, .2, .05, .02).translate(0, 1.27, 0)]; for (let i = 0; i < 4; i++) g.push(cap([-.12 + i * .08, 1.42, 0], [-.12 + i * .08, 1.95, 0], .026, .02, 8)); m.p('posata', 'azzurro', unisci(g)); return m;
}
export function parmigiano() {
  const m = new Modello('parmigiano'), a0 = 1.15, a1 = 6.3, n = 34, R = 1.05, H = .85, giro1 = (r0, r1, y0, y1, da = a0, a = a1) => { const P = [], F = []; for (let i = 0; i <= n; i++) { const q = da + (a - da) * i / n, s = Math.sin(q), c = Math.cos(q); P.push([r0 * s, y0, r0 * c], [r1 * s, y0, r1 * c], [r1 * s, y1, r1 * c], [r0 * s, y1, r0 * c]); if (i) { const k = i * 4, j = k - 4; F.push([j + 1, k + 1, k + 2, j + 2], [j + 3, j + 2, k + 2, k + 3], [j, k, k + 1, j + 1]); } } F.push([0, 1, 2, 3], [n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4]); return facce(P, F, 32); };
  m.p('pasta', 'bianco', giro1(0, R - .07, .03, H)).p('crosta', 'bianco', giro1(R - .07, R, 0, H + .03), { motivo: 'pois', passo: .16, colore2: 'verde' });
  m.nodo('spicchio', { x: .95, z: .85, ry: 1.75 }); m.p('pasta2', 'bianco', giro1(0, .98, .03, H, -.32, .32), { su: 'spicchio' }).p('crosta2', 'bianco', giro1(.98, 1.05, 0, H + .02, -.32, .32), { su: 'spicchio', motivo: 'pois', passo: .16, colore2: 'verde' }); return m;
}
export function cannolo() {
  const m = new Modello('cannolo'); m.nodo('giu', { y: .52, rz: Math.PI / 2 - .12 }); m.p('scorza', 'bianco', tornio([[.36, -.78], [.44, -.72], [.42, 0], [.44, .72], [.36, .78]], 26), { su: 'giu', motivo: 'pois', passo: .16, alfa: .9 });
  for (const s of [-1, 1]) { m.p('crema' + s, 'bianco', tornio([[.34, 0], [.4, .1], [.3, .26], [.12, .36], [0, .38]], 18), { su: 'giu', rx: s < 0 ? Math.PI : 0, y: s * .76 }); m.p('cil' + s, s < 0 ? 'verde' : 'rosso', sfera(.17, 16), { su: 'giu', x: .2, y: s * 1.06 }); } return m;
}
/** Cornetto a mezzaluna: nove rotoli che si stringono verso le punte. */
export function cornetto() {
  const m = new Modello('cornetto'), n = 9; for (let i = 0; i < n; i++) { const u = (i - (n - 1) / 2) / ((n - 1) / 2), a = u * 1.72, r = .38 * Math.pow(Math.cos(u * 1.36), .8) + .04, R = .74; m.p('c' + i, 'bianco', ell(.235 - .05 * Math.abs(u), r * .86, r * 1.02, 22), { ry: a + .22 * u, x: R * Math.sin(a), z: R * Math.cos(a) - .4, y: r * .8 }); } return m;
}
export function bottigliaOlio() {
  const m = new Modello('olio'); m.p('vetro', 'verde', tornio([[0, 0], [.34, 0], [.38, .05], [.38, 1.1], [.33, 1.24], [.13, 1.48], [.12, 1.86], [.15, 1.88], [.15, 1.96], [.1, 1.98]], 26), { alfa: .55 }).p('olio', 'verde', tornio([[0, .06], [.32, .06], [.32, .86], [0, .86]], 22)).p('tappo', 'rosso', cil(.11, .12, .16, 14), { y: 1.96 }).p('etichetta', 'bianco', tornio([[.385, .4], [.395, .42], [.395, .86], [.385, .88]], 26)); return m;
}
