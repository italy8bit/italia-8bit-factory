// La folla sugli spalti: tante persone semplici, viste da lontano, che saltano, cantano e alzano le braccia. Leggera: si muove a gruppi, non una per una.
//   const F = p.metti(spalti({ w: 14, file: 8, colori: ['rosso', 'bianco'], epoca: 'stadio' }), { z: -12 }); S.vivo(F); F.tifo = .3 (calma) .. 1 (gol)
import { Modello, box, ell, cap, cupola, telo, unisci, caso, cil, estrudi, poli } from '/js/forme.js';
const sen = Math.sin, cos = Math.cos;
/** w larga, file in su, colori dei vestiti, epoca: stadio | roma | teatro | concerto. raggio = gradinata curva (la conca di uno stadio o di un'arena). vuoti 0..1 = posti liberi. tifo 0..1 quanto si agitano. */
export function spalti(o = {}) {
  const m = new Modello('spalti'), w = o.w || 12, n = o.file || 7, al = o.alto || .42, pr = o.fondo || .74, R = o.raggio || 0, r = caso(o.seme || 5), C = o.colori || ['rosso', 'bianco', 'azzurro', 'verde'], ep = o.epoca || 'stadio', GR = 18, base = o.base ?? .9; m.separato = true;
  const P = (x, j, dz = 0) => { const q = j * pr + dz; if (!R) return [x, base + j * al, -q, 0]; const a = x / R; return [(R + q) * sen(a), base + j * al, R - (R + q) * cos(a), -a]; }, nx = R ? 40 : 1;
  // i gradoni e il muro davanti
  for (let j = 0; j < n; j++) m.p('gradone' + j % 2, o.gradoni || 'bianco', telo((u, v) => { const x = (u - .5) * w, [a, b, c] = P(x, j, v < .5 ? -.36 : -.36 + (v - .5) * 2 * pr); return [a, v < .5 ? b - al + v * 2 * al : b, c]; }, nx, 2), { alfa: 1, scuro: true, lucido: .1, motivo: o.motivo, passo: .5, colore2: 'azzurro' });
  if (o.muro !== false) m.p('muroF', o.muro || 'rosso', telo((u, v) => { const [a, , c] = P((u - .5) * w, 0, -.37); return [a, v * base, c]; }, nx, 1), { alfa: 1, lucido: .1, motivo: o.motivoMuro, passo: o.passoMuro || .5, colore2: 'bianco' }).p('corrimanoF', o.bordo || 'bianco', unisci(Array.from({ length: R ? 24 : 1 }, (_, i, L = R ? 24 : 1) => { const a = P(-w / 2 + i * w / L, 0, -.40), b = P(-w / 2 + (i + 1) * w / L, 0, -.40); return cap([a[0], base + .06, a[2]], [b[0], base + .06, b[2]], .05, .05, 6); })), { alfa: 1 });
  // le persone: ognuna finisce in un gruppo a caso
  const G = Array.from({ length: GR }, () => ({})), met = (g, k, c, geo, op) => { (g[k + c] ||= [k, c, [], op])[2].push(geo); }, posto = .60;
  for (let j = 0; j < n; j++) for (let i = 0; i < Math.floor(w / posto); i++) {
    if (r() < (o.vuoti ?? .12)) continue; const [x, y, z, a] = P((i + .5) * posto - w / 2 + (r() - .5) * .12, j, .05), g = G[Math.floor(r() * GR)], s = .86 + .22 * r(), c = C[Math.floor(r() * C.length)], su = r() < (o.braccia ?? .35), T = q => q.scale(s, s, s).rotateY(a).translate(x, y, z), ha = ['blu', 'blu', 'bianco', 'rosso'][Math.floor(r() * 4)];
    met(g, 'corpoF', c, T(ell(.19, .32, .15, 9).translate(0, .30, 0)), { alfa: 1, ...(ep === 'roma' && r() < .5 ? {} : {}) }); met(g, 'visoF', 'bianco', T(ell(.135, .15, .135, 10).translate(0, .74, 0)), { alfa: 1, viso: true }); if (ep !== 'roma' || r() < .8) met(g, 'capelliF', ha, T(cupola(.155, .17, 10).translate(0, .755, -.014)), { alfa: 1, scuro: ha === 'blu' });
    met(g, 'occhiF', 'blu', T(unisci([-.045, .045].map(q => ell(.016, .024, .01, 5).translate(q, .755, .128)))), { alfa: 1, ombra: false });
    if (su) met(g, 'bracciaF', ep === 'roma' ? 'bianco' : c, T(unisci([-1, 1].map(q => cap([q * .17, .48, 0], [q * (.24 + .1 * r()), .98 + .1 * r(), .05], .05, .045, 6)))), { alfa: 1 }); else met(g, 'bracciaF', ep === 'roma' ? 'bianco' : c, T(unisci([-1, 1].map(q => cap([q * .17, .46, .02], [q * .13, .26, .17], .05, .042, 6)))), { alfa: 1 });
    if (ep === 'stadio' && r() < .16) met(g, 'sciarpaF', C[0], T(unisci([cap([-.27, 1.02, .05], [.27, 1.02, .05], .045, .045, 5)])), { alfa: 1, motivo: 'righeV', passo: .1, colore2: C[1] || 'bianco' });
    if (ep === 'concerto' && r() < .25) met(g, 'luciF', 'bianco', T(ell(.035, .05, .02, 6).translate(.27, 1.1, .08)), { alfa: 1, luce: 1, ombra: false });
  }
  G.forEach((g, i) => { m.nodo('g' + i, {}); for (const [k, c, L, op] of Object.values(g)) m.p(k, c, unisci(L), { su: 'g' + i, ...op }); });
  // bandiere che sventolano
  const nB = o.bandiere ?? (ep === 'stadio' ? 4 : 0), B = Array.from({ length: nB }, (_, i) => { const [x, y, z] = P(((i + .5) / nB - .5) * w * .86, 1 + Math.floor(r() * (n - 2))); m.nodo('b' + i, { x, y: y + .6, z }); m.p('astaF', 'bianco', cap([0, 0, 0], [0, 2.0, 0], .022, .018, 6), { su: 'b' + i, alfa: 1 }); const f = t => telo((u, v) => [u * 1.5, 2.0 - v * .95 + .10 * sen(u * 5 - t * 7 + i), .16 * sen(u * 6 - t * 8 + i) * u], 10, 4); m.p('drappoF' + i, C[i % 2 ? 0 : Math.min(1, C.length - 1)], f(0), { su: 'b' + i, vivo: f, alfa: 1, motivo: 'righeO', passo: .475, colore2: C[i % 2 ? Math.min(1, C.length - 1) : 0] }); return i; });
  m.tifo = o.tifo ?? .35; const F = Array.from({ length: GR }, () => [r() * 6.28, .8 + .5 * r()]);
  m.muovi = t => { const k = typeof m.tifo === 'function' ? m.tifo(t) : m.tifo; F.forEach(([f, v], i) => { const s = sen(t * Math.PI * 2 * v * (.6 + .9 * k) + f), q = m.nodi['g' + i]; q.position.y = k * .20 * Math.max(0, s); q.position.x = .03 * sen(t * 1.7 + f) * (1 + k); }); for (const i of B) m.nodi['b' + i].rotation.z = (.18 + .25 * k) * sen(t * (2 + 2 * k) + i * 2); return m; }; m.muovi(0); return m;
}
