// La spiaggia: sabbia, mare, cabine, sdraio e la pesca del reato. Misure in metri. Il mare sta verso -z, la riva a z = 0.
import { T, Modello, box, boxR, cil, sfera, ell, toro, cap, tubo, poli, rett, estrudi, telo, unisci, tornio, caso, facce, liscia } from '../forme.js';
import { mix } from '../palco.js';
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
/** Luccichii vicini a riva, stesi sull'acqua: per quando la camera sta a pelo del mare e guarda la spiaggia. o.da, o.a = fra quali z (da = vicino alla camera, dove sono piu' stretti e piu' grossi); o.w = quanto larghi in fondo. */
export function riflessi(o = {}) {
  const m = new Modello('riflessi'), W0 = G / (o.giro || 4), r = caso(17), n = o.n || 60, z0 = o.da ?? -1.9, z1 = o.a ?? -.2, L = Array.from({ length: n }, (_, i) => { const k = (i + r()) / n; return { x: (o.x || 0) + (r() - .5) * (o.w || 3) * (.35 + .65 * k), z: z0 + (z1 - z0) * k, w: .035 + .075 * r(), d: .010 + .018 * r() + .016 * k, f: r() }; }); m.bordo = 0; m.glow = 0;
  const g = t => { const P = []; for (const q of L) { const k = Math.max(0, Math.sin(W0 * t * (1 + (q.f * 2 | 0)) + q.f * 40)), w = q.w * k, d = q.d * Math.min(1, k * 2), x = q.x + .05 * Math.sin(W0 * t + q.f * 9); P.push(x - w, 0, q.z, x, 0, q.z + d, x + w, 0, q.z, x - w, 0, q.z, x + w, 0, q.z, x, 0, q.z - d); } const b = new T.BufferGeometry(); b.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); b.computeVertexNormals(); return b; };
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
/** La pesca: rossa con una guancia chiara (tutta rossa sembra una mela), col solco, la foglia e (se morsa) un morso vero, che manca dal bordo e fa vedere la polpa. Raggio 1. */
export function pesca(o = {}) {
  const m = new Modello('pesca'), g = sfera(1, o.morsa ? 72 : 44).toNonIndexed(), p = g.attributes.position, B = o.morsa ? [[.86, .52, .50], [.94, .04, .62], [.74, -.38, .66]].map(c => [new T.Vector3(...c).normalize().multiplyScalar(1.06), .47]) : [], Q = [[], []], V = [];
  for (let i = 0; i < p.count; i++) { const v = new T.Vector3().fromBufferAttribute(p, i), a = Math.atan2(v.x, v.z), s = Math.exp(-a * a * 16) * .10 * (1 - Math.abs(v.y) * .3), su = .16 * Math.exp(-(v.x * v.x + v.z * v.z) * 9) * (v.y > 0 ? 1 : .35); v.multiplyScalar(1 - s); v.y -= su * Math.sign(v.y); V.push(v); }
  // il morso: ogni dente e' una sfera che scava. I triangoli a cavallo del bordo si tagliano sulla linea esatta, cosi' il bordo e' liscio
  const g0 = v => Math.max(-9, ...B.map(([c, r]) => r - v.distanceTo(c))), scava = v => { const L = v.length(), d = v.clone().divideScalar(L); let k = L; for (const [c, r] of B) { const b = d.dot(c), q = r * r - c.lengthSq() + b * b; if (q > 0 && b > 0) k = Math.min(k, b - Math.sqrt(q)); } return d.multiplyScalar(k); };
  for (let i = 0; i < V.length; i += 3) { const T3 = [V[i], V[i + 1], V[i + 2]], f = T3.map(g0), lati = [[], []]; for (let a = 0; a < 3; a++) { const b = (a + 1) % 3, q = f[a] > 0 ? 1 : 0; lati[q].push(q ? scava(T3[a]) : T3[a]); if ((f[a] > 0) !== (f[b] > 0)) { const x = T3[a].clone().lerp(T3[b], f[a] / (f[a] - f[b])); lati[0].push(x); lati[1].push(x); } } lati.forEach((l, q) => { for (let k = 1; k + 1 < l.length; k++) for (const v of [l[0], l[k], l[k + 1]]) Q[q].push(v.x, v.y, v.z); }); }
  const pezzo = q => { const b = new T.BufferGeometry(); b.setAttribute('position', new T.BufferAttribute(new Float32Array(Q[q]), 3)); return liscia(b, 50); };
  m.p('polpa', 'rosso', pezzo(0), { alfa: .97, lucido: .25, motivo: 'guancia', passo: 1, colore2: 'bianco' }); if (o.morsa) m.p('morso', 'bianco', pezzo(1), { alfa: 1, lucido: .1, luce: .35 });
  m.p('gambo', 'verde', cap([0, .8, 0], [.05, 1.12, 0], .05, .04)).p('foglia', 'verde', telo((u, v) => { const w = .24 * Math.sin(Math.PI * v) * (u * 2 - 1); return [.06 + .8 * v, 1.08 + .28 * Math.sin(v * 2.4) - .4 * Math.abs(w), w]; }, 6, 12)); return m;
}
export function secchiello(o = {}) { const m = new Modello('secchiello'); m.p('secchio', o.colore || 'rosso', tornio([[0, 0], [.11, 0], [.15, .25], [.165, .26], [.16, .28], [.135, .27], [.1, .03], [0, .03]], 24)).p('manico', 'bianco', toro(.15, .009, Math.PI, 20), { y: .27, rx: .5 }).p('paletta', 'verde', unisci([cap([.26, .02, .1], [.42, .03, .22], .014), ell(.06, .015, .09, 14).rotateY(.9).translate(.21, .02, .06)])); return m; }
export function gabbiano(o = {}) {      // m.batti(t): un battito d'ali al secondo
  const m = new Modello('gabbiano'); m.p('corpo', 'bianco', unisci([ell(.09, .08, .24, 16), sfera(.075, 14).translate(0, .06, .22)])).p('becco', 'rosso', cap([0, .05, .28], [0, .035, .36], .018, .006, 8)).p('occhi', 'blu', unisci([-1, 1].map(s => sfera(.012, 8).translate(s * .06, .08, .26)))); for (const s of [1, -1]) { m.nodo('ala' + s); m.p('ala' + s, 'bianco', telo((u, v) => [s * .55 * u, .06 * Math.sin(u * 3) , (.5 - v) * .2 * (1 - .75 * u) - .08 * u], 10, 4), { su: 'ala' + s }); }
  m.batti = t => { const a = .15 + .45 * Math.sin(t * G); m.nodi['ala1'].rotation.z = a; m.nodi['ala-1'].rotation.z = -a; }; m.batti(0); return m;
}
/** Ombrellone che si apre e si chiude: m.apri(0..1); 1 e' identico a E.ombrellone. */
export function ombrelloneVivo(o = {}) {
  const m = new Modello('ombrellone'), n = 8, H = 2.12; m.u = 1; m.apri = u => { m.u = u; };
  const f = k => () => { const u = m.u, R = mix(.13, 1.45, u), y = mix(H - .98, H, Math.pow(Math.max(0, u), .8)), h = mix(.05, .17, u), P = [[0, H + .52, 0]], F = []; for (let i = 0; i < n; i++) { const a = (i + .5) / n * G; P.push([R * Math.cos(a), y, R * Math.sin(a)], [R * Math.cos(a), y - h, R * Math.sin(a)]); } for (let i = k; i < n; i += 2) { const a = 1 + i * 2, b = 1 + (i + 1) % n * 2; F.push([0, b, a], [a, b, b + 1, a + 1]); } return facce(P, F); };
  m.p('palo', 'bianco', cil(.035, .03, 2.3, 12)).p('base', 'bianco', tornio([[0, 0], [.28, 0], [.28, .07], [.08, .12], [0, .12]], 20)).p('t0', o.c1 || 'rosso', f(0)(), { alfa: .8, vivo: f(0) }).p('t1', o.c2 || 'bianco', f(1)(), { alfa: .8, vivo: f(1) }).p('punta', o.c1 || 'rosso', sfera(.07, 14), { y: H + .55 }); return m;
}
/** Passerella di assi, dalle cabine alla prima fila. Va lungo z, da 0 a -o.l. */
export function passerella(o = {}) { const m = new Modello('passerella'), g = [], L = o.l || 6; for (let z = 0; z < L; z += .24) g.push(box(o.w || .92, .035, .19).translate(0, .012, -z)); m.bordo = 1; m.p('assi', 'bianco', unisci(g), { alfa: 1, lucido: 0 }); return m; }
/** La meridiana della nonna: un cerchio e dodici tacche scavati nella sabbia attorno al palo dell'ombrellone (in o.x, o.z). Niente numeri: la tacca lunga in alto guarda il mare. Si mette in scena senza spostarla. */
export function meridiana(o = {}) {
  const m = new Modello('meridiana'), R = o.r || 2.05, X = o.x || 0, Z = o.z || 0, su = (r, a, h) => { const x = X + r * Math.sin(a), z = Z - r * Math.cos(a); return [x, Math.max(0, duna(x, z)) + h, z]; }, anello = (r, w, h) => telo((u, v) => su(r + (v - .5) * w, -u * G, h), 120, 2), tacca = (i, a, b, w, h) => telo((u, v) => { const r = a + (b - a) * v; return su(r, i * G / 12 + (.5 - u) * w / r, h); }, 2, 4), T12 = Array.from({ length: 12 }, (_, i) => [i, R + .13, R + (i % 3 ? .36 : .58), i % 3 ? .09 : .13]);
  m.bordo = 0; m.glow = 0; m.p('solco', 'bianco', unisci([anello(R, .09, .016), ...T12.map(q => tacca(...q, .016))]), { alfa: 1, scuro: true, lucido: 0, ombra: false }); return m;
}
/** Le sbarre: quattro pali piantati uno dopo l'altro. m.cala(i, 0..1) fa cadere il palo i. */
export function pali(o = {}) { const m = new Modello('pali'), X = o.x || [-.56, -.27, .27, .56]; X.forEach((x, i) => { m.nodo('p' + i, { x }); m.p('palo' + i, 'bianco', cil(.026, .026, 2.6, 12), { su: 'p' + i, y: -.35 }).p('tappo' + i, i % 2 ? 'verde' : 'rosso', sfera(.05, 14), { su: 'p' + i, y: 2.27 }); }); m.cala = (i, u) => { const g = m.nodi['p' + i]; g.visible = u > 0; g.position.y = 2.6 * (1 - u); }; return m; }
/** Salvagente a spicchi, bucato in mezzo: si infila in vita. */
export function salvagente(o = {}) { const m = new Modello('salvagente'), R = o.r || .27, r = o.g || .085, arco = i => toro(R, r, G / 8, 48).rotateZ(i * G / 8).rotateX(Math.PI / 2); for (const k of [0, 1]) m.p('s' + k, k ? 'bianco' : o.colore || 'rosso', unisci([0, 1, 2, 3].map(i => arco(i * 2 + k))), { alfa: .95 }); return m; }
/** Il mare che ride: due ciuffi di schiuma per occhi e un'onda per bocca, distesi sull'acqua. m.ride(quanto si vede 0..1, bocca aperta 0..1). Il centro e' in mezzo alla faccia, l'alto verso -z. */
export function facciaMare(o = {}) {
  const m = new Modello('facciaMare'), S = { u: 0, b: .3 }; m.bordo = 1; m.glow = .4; m.ride = (u, b) => { S.u = u; S.b = b; };
  const bocca = (giu, su, y) => () => telo((u, v) => { const x = (u - .5) * 2, c = Math.sqrt(Math.max(0, 1 - x * x)), orlo = .95 * x * x, a = -orlo + giu * c * (.25 + S.b), b = -orlo + su * c; return [1.02 * x * S.u, y, (mix(b, a, v) + .25) * S.u]; }, 40, 5);
  const orlo = () => telo((u, v) => { const g = u * G, x = Math.cos(g), c = Math.abs(Math.sin(g)), z0 = -.95 * x * x + (Math.sin(g) > 0 ? 1.15 * (.25 + S.b) : -.06) * c, a = v * G; return [(1.02 * x + .055 * Math.cos(a) * x) * S.u, .05 + .05 * Math.sin(a), (z0 + .25 + .07 * Math.cos(a) * Math.sin(g)) * S.u]; }, 44, 6);
  const occhio = s => () => telo((u, v) => { const a = u * G, r = v; return [s * .56 * S.u + .17 * r * Math.cos(a) * S.u, .03 + .10 * (1 - r * r) * S.u, (-1.75 + .46 * r * Math.sin(a) * (1 - .55 * S.b)) * S.u]; }, 18, 4);
  m.p('gola', 'blu', bocca(1.15, -.04, .02)(), { vivo: bocca(1.15, -.04, .02), alfa: 1, lucido: 0, ombra: false }).p('spuma', 'bianco', orlo(), { vivo: orlo, alfa: 1, luce: .5, lucido: 0, ombra: false }); for (const s of [-1, 1]) m.p('occhio' + s, 'blu', occhio(s)(), { vivo: occhio(s), alfa: 1, lucido: 0, ombra: false }); return m;
}
/** Torcia da campeggio: tenuta nel pugno fa luce verso l'alto (la luce vera la mette la scena). */
export function torcia(o = {}) { const m = new Modello('torcia'); m.p('corpo', o.colore || 'rosso', unisci([cil(.026, .026, .17, 16).translate(0, -.06, 0), cil(.026, .044, .05, 18).translate(0, .11, 0)])).p('vetro', 'bianco', cil(.038, .038, .012, 18), { y: .157, luce: 1, alfa: 1, ombra: false }); return m; }
/** Una guancia piena, da attaccare al viso di chi mastica (solo la forma). */
export const guancia = () => ell(.058, .054, .050, 22);
/** Il riflesso bianco sugli occhiali, da attaccare davanti alle lenti di chi li porta (solo la forma). q.v 0..1 = quanta lente e' coperta: la luce sale dal basso, un po' in diagonale. */
export const lenti = (q = {}) => { const r = .041, a = -.42, c = Math.cos(a), s = Math.sin(a), k = Math.max(.02, q.v ?? 1); return unisci([-1, 1].map(l => telo((u, v) => { const y = r * (2 * k * v - 1), x = (u * 2 - 1) * Math.sqrt(Math.max(0, r * r - y * y)); return [l * .064 + x * c - y * s, x * s + y * c, .003]; }, 14, 10))); };
