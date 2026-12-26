// Natura: misure in metri, base a y=0.
import { T, Modello, box, boxR, cil, prisma, sfera, ell, cupola, toro, cap, tornio, tubo, poli, estrudi, telo, giro, unisci, caso, facce, liscia, piatto } from '../forme.js';

export function pino(o = {}) {
  const m = new Modello('pino'); m.p('tronco', 'rosso', unisci([cap([0, 0, 0], [.18, 2.9, 0], .3, .2), cap([.18, 2.9, 0], [-1.1, 5.2, 0], .18, .11), cap([.18, 2.9, 0], [1.4, 5.3, .1], .18, .11), cap([.1, 3.4, 0], [.2, 5.6, -.5], .15, .1)]));
  m.nodo('chioma', { y: 5.6 }); [[-1.45, 0, .2, 2.0, .82, 1.7], [1.75, .1, 0, 1.9, .82, 1.65], [.1, .75, -.2, 2.2, 1.0, 1.8], [.2, .05, 1.1, 1.5, .62, 1.2]].forEach(([x, y, z, a, b, c], i) => m.p('c' + i, 'verde', ell(a, b, c), { su: 'chioma', x, y, z })); return m;
}
export function cipresso(o = {}) {   // punta tonda, mai a cono appuntito
  const m = new Modello('cipresso'), h = o.h || 6.5, k = h / 6.5; m.p('tronco', 'rosso', cil(.16, .13, .8));
  const g = tornio([[.2, .5], [.62, .72], [.86, 1.4], [.94, 2.4], [.86, 3.6], [.66, 4.8], [.46, 5.7], [.27, 6.25], [.12, 6.46], [0, 6.5]], 22), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), q = 1 + .1 * Math.sin(a * 5 + y * 1.9) * Math.sin(y * 1.1 + 1); p.setXYZ(i, x * q, y * k, z * q); }
  m.p('chioma', 'verde', liscia(g, 50)); return m;
}
export function ulivo(o = {}) {
  const m = new Modello('ulivo'), r = caso(o.seme || 5); m.p('tronco', 'bianco', unisci([cap([-.15, 0, .05], [.1, .8, 0], .3, .22), cap([.15, 0, -.05], [-.05, .9, .05], .26, .2), cap([0, .8, 0], [-.55, 1.8, .1], .19, .1), cap([0, .8, 0], [.6, 1.7, -.1], .19, .1), cap([0, .9, 0], [.05, 2.0, .2], .16, .09)]));
  [[-.85, 2.05, .1, .8], [.9, 2.0, -.1, .82], [0, 2.55, .1, .95], [-.3, 1.95, .75, .6], [.4, 2.1, .7, .62], [.1, 2.2, -.7, .8]].forEach(([x, y, z, s], i) => { m.p('c' + i, 'verde', ell(s, s * .72, s * .85), { x, y, z }); for (let k = 0; k < 3; k++) { const a = r() * 3.1, b = r() * .9 - .2; m.p('olive', 'blu', ell(.055, .08, .055, 8), { x: x + s * Math.cos(a) * Math.cos(b), y: y + s * .72 * Math.sin(b), z: z + s * .85 * Math.sin(a) * Math.cos(b) }); } }); return m;
}
export function arancio(o = {}) {
  const m = new Modello('arancio'), r = caso(3); m.p('vaso', 'bianco', tornio([[0, 0], [.32, 0], [.36, .05], [.5, .58], [.56, .6], [.57, .74], [.48, .75], [.46, .66], [0, .64]], 26)).p('tronco', 'rosso', cap([0, .6, 0], [.03, 1.5, 0], .07, .055)); m.p('chioma', 'verde', ell(.72, .68, .72), { y: 1.98 });
  for (let i = 0; i < 13; i++) { const y = .95 - 1.75 * (i + .5) / 13, a = i * 2.4, q = Math.sqrt(1 - y * y); m.p('frutti', o.frutti || 'rosso', sfera(.1, 14), { x: .72 * q * Math.cos(a), y: 1.98 + .68 * y, z: .72 * q * Math.sin(a) }); } return m;
}
export function vite(o = {}) {
  const m = new Modello('vite'), n = o.n || 4, r = caso(o.seme || 9), L = n * 1.1; for (let i = 0; i <= n; i++) m.p('pali', 'bianco', cil(.05, .045, 1.75, 10), { x: i * 1.1 - L / 2 }); for (const y of [.95, 1.45]) m.p('fili', 'bianco', cap([-L / 2, y, 0], [L / 2, y, 0], .018, .018, 6));
  for (let i = 0; i < n; i++) { const x = (i + .5) * 1.1 - L / 2; m.p('ceppo', 'rosso', tubo([[x, 0, 0], [x + .08, .4, .04], [x - .05, .85, 0], [x + .1, 1.2, 0]], .055, 10, 7)); for (let k = 0; k < 5; k++) m.p('f' + (k % 3), 'verde', ell(.3 + .06 * r(), .24, .2), { x: x + (k - 2) * .24, y: 1.2 + .34 * r(), z: .08 * (r() - .5) }); const gx = x + (i % 2 ? -.28 : .28), gy = .94; [4, 3, 2, 1].forEach((q, j) => { for (let a = 0; a < q; a++) m.p('uva', o.uva || 'rosso', sfera(.082, 12), { x: gx + (a - (q - 1) / 2) * .135, y: gy + .07 - j * .118, z: .23 + .03 * (a % 2) }); }); } return m;
}
/** Montagna a facce, tipo Dolomiti: sotto azzurra, in cima bianca. */
export function montagna(o = {}) {
  const m = new Modello('montagna'), r = caso(o.seme || 2), cime = o.cime || [[0, 0, 5, 9], [-5.2, .6, 4.2, 6.4], [4.8, .4, 4.4, 7.2]], neve = o.neve ?? .62, sotto = o.colore || 'azzurro';
  cime.forEach(([x, z, R, H], q) => { const n = 9, liv = [0, .3, neve, .84, 1], P = [], sm = Array.from({ length: n }, () => .82 + .36 * r()), al = Array.from({ length: n }, () => (r() - .5) * .16);
    liv.forEach((l, i) => { for (let j = 0; j < n; j++) { const a = j / n * 6.2832 + .3 * q, k = i === 4 ? .1 : (1 - l) * (.88 + .26 * r()) + .1; P.push([x + R * k * sm[j] * Math.cos(a), H * (i ? Math.min(1.02, l + (i < 4 ? al[j] * (i === 2 ? 1 : .6) : .02 * (r() - .5))) : 0), z + R * k * sm[j] * Math.sin(a) * .8]); } }); P.push([x, H * 1.03, z]);
    const F = (a, b) => { const f = []; for (let i = a; i < b; i++) for (let j = 0; j < n; j++) { const k = (j + 1) % n; f.push([i * n + k, i * n + j, (i + 1) * n + j], [i * n + k, (i + 1) * n + j, (i + 1) * n + k]); } return f; }, su = F(2, 4); for (let j = 0; j < n; j++) su.push([4 * n + (j + 1) % n, 4 * n + j, 5 * n]);
    m.p('roccia' + q, sotto, facce(P, F(0, 2)), { alfa: .85, lucido: .3 }).p('neve' + q, 'bianco', facce(P, su), { alfa: .9, lucido: .5 }); }); return m;
}
export function vesuvio(o = {}) {
  const m = new Modello('vesuvio'), n = 44, g = tornio([[8.4, 0], [6.3, .9], [4.4, 2.3], [2.9, 3.9], [1.9, 5.2], [1.5, 5.6], [1.2, 5.45], [.9, 4.9], [0, 4.7]], n), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), R = Math.hypot(x, z), q = 1 + (.045 * Math.sin(a * 7) + .025 * Math.sin(a * 16 + 1)) * Math.min(1, R / 2.5); p.setXYZ(i, x * q, y * (1 + (y > 5 ? .035 * Math.sin(a * 5) : 0)), z * q); }
  m.p('monte', 'verde', liscia(g, 40), { alfa: .9, lucido: .4 }).p('cratere', 'rosso', cil(1.02, 1.02, .1, 28), { y: 5.0, luce: 1 });
  if (o.lava !== false) { const c = [[1.5, 5.55], [1.9, 5.2], [2.9, 3.9], [4.4, 2.3], [5.1, 1.75]], a = u => 1.45 + .22 * Math.sin(u * 7) + .1 * u, f = (u, v) => { const k = u * 4, i = Math.min(3, k | 0), w = k - i, R = c[i][0] + (c[i + 1][0] - c[i][0]) * w, y = c[i][1] + (c[i + 1][1] - c[i][1]) * w, b = a(u) + (v - .5) * (.42 - .1 * u + .1 * Math.sin(u * 11)) * (2.0 / R) * (u > .93 ? (1 - u) / .07 + .15 : 1); return [(R * 1.075 + .06) * Math.cos(b), y + .1, (R * 1.075 + .06) * Math.sin(b)]; }; m.p('lava', 'rosso', telo((u, v) => f(u, 1 - v), 26, 3), { luce: .92 }); }
  return m;
}
/** Sbuffi che salgono: vapore del caffe', fumo del camino. m.muovi(t) li anima in ciclo perfetto. */
export function sbuffi(o = {}) {
  const m = new Modello('sbuffi'), n = o.n || 6, h = o.h || 1.5, r0 = o.r || .12, T0 = o.giro || 3, r = caso(o.seme || 1), f = Array.from({ length: n }, () => r()); for (let i = 0; i < n; i++) { m.nodo('s' + i); m.p('s' + i, o.colore || 'bianco', sfera(1, 18), { su: 's' + i, alfa: o.alfa ?? .3, ombra: false, lucido: .2 }); }
  m.muovi = t => { for (let i = 0; i < n; i++) { const u = ((t / T0 + i / n) % 1 + 1) % 1, k = r0 * (.35 + 1.4 * u) * Math.min(1, u * 6) * Math.pow(1 - u, .55), g = m.nodi['s' + i]; g.position.set((o.vento || 0) * u * u + r0 * .9 * Math.sin(u * 7 + f[i] * 6), h * u, r0 * .7 * Math.cos(u * 6 + f[i] * 9)); g.scale.setScalar(Math.max(1e-5, k)); } }; m.muovi(0); return m;
}
/** Vapore: nastri morbidi che salgono e si assottigliano. o: n nastri, h altezza, r grossezza, largo, giro (secondi del ciclo). */
export function vapore(o = {}) {
  const m = new Modello('vapore'); m.bordo = o.bordo ?? 0; m.riga = 0; const n = o.n || 3, h = o.h || 1, r = o.r || .05, L = o.largo || .16, G = o.giro || 2; for (let i = 0; i < n; i++) { const f0 = i * 2.1, x0 = (i - (n - 1) / 2) * L, hh = h * (.8 + .2 * Math.cos(i * 1.9)), f = t => telo((u, v) => { const a = u * 2 * Math.PI, y = 1 - v, w = 2 * Math.PI * (t / G), R = r * Math.pow(Math.sin(Math.PI * Math.min(1, y * .93 + .07)), .8) * (.75 + .25 * Math.sin(y * 9 - w + f0)), cx = x0 + L * .75 * y * Math.sin(y * 6.5 - w + f0), cz = L * .5 * y * Math.cos(y * 5.2 - w + f0 * 1.7); return [cx + R * Math.cos(a), hh * y, cz + R * Math.sin(a)]; }, 8, 18); m.p('vapore' + i, o.colore || 'bianco', f(0), { vivo: f, alfa: o.alfa ?? .3, ombra: false, lucido: 0 }); } return m;
}
export function nuvola(o = {}) { const m = new Modello('nuvola'); m.p('n', o.colore || 'bianco', unisci([ell(1.1, .72, .8).translate(0, .35, 0), ell(.8, .5, .7).translate(-1.05, .12, .1), ell(.85, .55, .7).translate(1.0, .15, 0), ell(1.7, .34, .75).translate(0, 0, .05)]), { alfa: o.alfa ?? .55, ombra: false, lucido: .2 }); return m; }
export function luna(o = {}) { const m = new Modello('luna'); m.p('luna', 'bianco', sfera(1, 40), { luce: 1, ombra: false }); [[-.35, .3, .2], [.25, -.1, .26], [-.1, -.5, .16], [.42, .42, .12], [-.55, -.18, .11]].forEach(([x, y, r]) => { const z = Math.sqrt(1 - x * x - y * y); m.p('luna', 'bianco', cil(r, r, .02, 20).rotateX(Math.PI / 2).applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 0, 1), new T.Vector3(x, y, z))), { x: x * 1.004, y: y * 1.004, z: z * 1.004, luce: 1, scuro: true, ombra: false }); }); return m; }
export function sole(o = {}) { const m = new Modello('sole'); m.p('sole', o.colore || 'rosso', sfera(1, 40), { luce: 1, ombra: false }); return m; }
export function scoglio(o = {}) { const m = new Modello('scoglio'), r = caso(o.seme || 3), g = new T.IcosahedronGeometry(1, 2), p = g.attributes.position, K = {}; for (let i = 0; i < p.count; i++) { const c = [p.getX(i), p.getY(i), p.getZ(i)].map(v => v.toFixed(3)).join(), k = K[c] ??= .74 + .46 * r(); p.setXYZ(i, p.getX(i) * k * (o.w || 1.3), Math.max(-.2, p.getY(i) * k * (o.h || .8)), p.getZ(i) * k); } m.p('roccia', o.colore || 'verde', piatto(g)); return m; }
export function papavero(o = {}) { const m = new Modello('papavero'); m.nodo('stelo'); m.p('gambo', 'verde', tubo([[0, 0, 0], [.03, .3, 0], [-.01, .62, 0]], .014, 10, 6), { su: 'stelo' }).p('foglia', 'verde', ell(.13, .015, .035), { su: 'stelo', x: .1, y: .2, rz: .5 }); m.p('petali', 'rosso', giro(4, () => ell(.115, .075, .1, 16).translate(.075, 0, 0)), { su: 'stelo', y: .67, x: -.01 }).p('cuore', 'blu', sfera(.045, 12), { su: 'stelo', y: .72, x: -.01 }); return m; }
export function collina(o = {}) { const m = new Modello('collina'), w = o.w || 9, h = o.h || 2.2, d = o.d || 6; m.p('erba', 'verde', cupola(1, 1, 48).scale(w, h, d), { alfa: .95, lucido: .15, motivo: o.filari ? 'righeV' : 'nessuno', passo: o.filari || 1 }); return m; }
export function onda(o = {}) {   // mare come superficie viva; loop perfetto ogni o.giro secondi
  const m = new Modello('mare'), W = o.w || 24, D = o.d || 24, n = o.n || 36, A = o.a || .12, W0 = 2 * Math.PI / (o.giro || 4), f = t => telo((u, v) => { const x = (u - .5) * W, z = (.5 - v) * D; return [x, A * (Math.sin(x * .55 + W0 * t) + .7 * Math.sin(z * .8 - x * .25 - W0 * t) + .4 * Math.sin(x * 1.3 + z * 1.1 + W0 * 2 * t)), z]; }, n, n); m.p('mare', o.colore || 'azzurro', f(0), { vivo: f, alfa: o.alfa ?? .8, ombra: false }); return m;
}
