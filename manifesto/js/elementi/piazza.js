// Elementi della piazza in festa: forno a legna, tavolata rotonda, luminarie, sottoportico da attraversare. Misure in metri.
import { T, Modello, box, boxR, cil, prisma, sfera, ell, cupola, toro, cap, tornio, tubo, poli, rett, arco, disco, estrudi, unisci, caso } from '../forme.js';
import { pizzaTonda, calice, fiasco } from './tavola.js';

/** Forno a legna: la bocca guarda +z. Il fuoco si vede anche attraverso la cupola. m.muovi(t) lo fa vivere, m.fuoco = dove mettere la luce rossa. */
export function forno(o = {}) {
  const m = new Modello('forno'), r = caso(8); m.p('base', 'rosso', boxR(2.5, .9, 2.1, .06), { motivo: 'mattoni', passo: .3 }).p('piano', 'bianco', boxR(2.7, .1, 2.35, .04), { y: .9 });
  m.p('cupola', 'bianco', tornio([[1.14, 0], [1.13, .3], [1.02, .62], [.78, .9], [.42, 1.08], [0, 1.14]], 36), { y: 1.0, z: -.1, alfa: .42, vetro: true }).p('camino', 'bianco', cil(.2, .17, 1.0, 16), { y: 1.95, z: .35 }).p('cappello', 'verde', cil(.3, .12, .2, 16), { y: 2.98, z: .35 });
  m.p('bocca', 'verde', estrudi(arco(0, -.05, 1.24, .93), .36, [arco(0, .02, .92, .7)]), { y: 1.03, z: .98 }).p('brace', 'rosso', boxR(1.3, .07, .8, .03), { y: 1.02, z: -.1, luce: .95, ombra: false });
  for (let i = 0; i < 3; i++) m.p('legna', 'verde', cap([-.35 + i * .3, 0, .2], [-.15 + i * .25, .06, -.5], .07, .06, 10), { y: 1.12, z: -.05 });
  for (let i = 0; i < 6; i++) { const a = -.5 + i * .2, h = .68 - Math.abs(i - 2.5) * .09; m.nodo('f' + i, { x: a, y: 1.08, z: -.05 + .12 * (i % 2) }); m.p('fiamma' + (i % 3 === 1 ? 1 : 0), i % 3 === 1 ? 'bianco' : 'rosso', tornio([[0, 0], [.13, .05], [.17, .14], [.12, .28], [.04, .42], [0, .5]].map(([x, y]) => [x, y * h * 2]), 12), { su: 'f' + i, luce: 1, ombra: false }); }
  m.muovi = t => { for (let i = 0; i < 6; i++) { const n = m.nodi['f' + i]; n.scale.set(1, .85 + .3 * Math.sin(t * 4 * Math.PI + i * 2.1) * Math.cos(t * 2 * Math.PI + i), 1); n.rotation.z = .14 * Math.sin(t * 3 * Math.PI * 2 / 1.5 + i * 1.7); } }; m.muovi(0); m.fuoco = [0, 1.45, .95]; return m;
}
/** Tavola rotonda apparecchiata: pizza grande al centro, bicchieri, piatti. piano = altezza del piano. */
export function tavolata(o = {}) {
  const m = new Modello('tavolata'), R = o.r || .82, Y = .78; m.p('piede', 'verde', unisci([cil(.3, .24, .05, 24), cil(.06, .06, Y - .04, 12)])).p('tovaglia', 'bianco', tornio([[0, 0], [R, 0], [R + .02, -.03], [R + .05, -.26], [R + .03, -.26], [R - .02, -.04], [0, -.04]], 40), { y: Y, motivo: 'scacchi', passo: .2, colore2: 'rosso', alfa: .9 });
  const p = pizzaTonda(); m.metti(p, { y: Y + .005, s: .27 }); m.piano = Y; for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + (o.fase || 0); m.p('piatti', 'azzurro', tornio([[0, 0], [.09, 0], [.13, .018], [.125, .024], [.085, .008], [0, .008]], 24), { x: .59 * Math.sin(a), z: .59 * Math.cos(a), y: Y + .004 }); }
  if (o.fiasco !== false) { const f = fiasco(); m.metti(f, { x: .46 * Math.sin(.8 + (o.fase || 0)), z: .46 * Math.cos(.8 + (o.fase || 0)), y: Y, s: .15 }); } return m;
}
/** Filo di lampadine tra due punti [x,y,z]: verde, bianco, rosso. m.muovi(t): si accendono a tempo, una ogni tre. */
export function luminarie(o = {}) {
  const m = new Modello('luminarie'), a = o.da || [-4, 5, 0], b = o.a || [4, 5, 0], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = o.n || Math.max(3, Math.round(L / (o.passo || .8))), S = o.molle ?? L * .09, q = u => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - 4 * S * u * (1 - u), a[2] + (b[2] - a[2]) * u], c = ['verde', 'bianco', 'rosso'], r = o.r || .1;
  m.p('filo', 'azzurro', tubo(Array.from({ length: 13 }, (_, i) => q(i / 12)), .012, 40, 5), { ombra: false }); for (let i = 0; i < n; i++) { const p = q((i + .5) / n); m.nodo('l' + i, { x: p[0], y: p[1] - r * 1.3, z: p[2] }); m.p('lamp' + i % 3, c[(i + (o.fase || 0)) % 3], ell(r, r * 1.25, r, 14), { su: 'l' + i, luce: 1, ombra: false }); }
  m.muovi = t => { for (let i = 0; i < n; i++) { const u = (((t * 1.5 + i) % 3) + 3) % 3, k = u < 1 ? 1 - .35 * u : .65; m.nodi['l' + i].scale.setScalar(.62 + .5 * k); } }; m.muovi(0); return m;
}
/** Casa con il passaggio coperto: un arco a tutto spessore da attraversare con la camera. Facciate verso +z e -z. */
export function sottoportico(o = {}) {
  const { w = 6.4, h = 6.6, d = 4.4, muro = 'bianco', infissi = 'verde', coperto = 'rosso', luce: L = 2.9, alto = 3.5 } = o, m = new Modello('sottoportico'), z = d / 2, fin = [[-2.05, 4.35], [0, 4.35], [2.05, 4.35]], F = [.86, 1.35];
  m.p('muro', muro, estrudi(rett(-w / 2, -.3, w, h + .3), d, [arco(0, -.2, L, alto + .2, 0, 14)]), { alfa: .6, luce: .12 }).p('ghiera', infissi, unisci([1, -1].map(s => estrudi(arco(0, -.5, L + .56, alto + .78, 0, 14), .16, [arco(0, -.4, L, alto + .4, 0, 14)]).translate(0, 0, s * z))));
  for (const s of [1, -1]) for (const [x, y] of fin) { m.p('accese', 'bianco', box(F[0], F[1], .05), { x, y, z: s * (z + .02), luce: .92 }).p('telaio', infissi, unisci([estrudi(rett(-F[0] / 2 - .08, -.08, F[0] + .16, F[1] + .16), .1, [rett(-F[0] / 2, 0, F[0], F[1])]), box(.055, F[1], .07), box(F[0], .055, .07).translate(0, F[1] * .55, 0)]), { x, y, z: s * (z + .05) }); for (const k of [-1, 1]) m.p('persiane', infissi, box(F[0] * .5, F[1], .05).translate(k * F[0] * .25, 0, 0).rotateY(-k * s * .3), { x: x + k * (F[0] / 2 + .1), y, z: s * (z + .1), motivo: 'righeO', passo: .2 }); }
  m.p('cornicione', 'bianco', boxR(w + .3, .2, d + .3, .04), { y: h - .1 }).p('tetto', coperto, estrudi(poli([[-d / 2 - .4, 0], [-d / 2 - .4, .16], [0, 1.6], [d / 2 + .4, .16], [d / 2 + .4, 0], [0, 1.4]]), w + .3).rotateY(Math.PI / 2), { y: h + .1, motivo: 'tegole', passo: .3 }).p('timpano', muro, estrudi(poli([[-d / 2, 0], [d / 2, 0], [0, 1.4]]), w - .1).rotateY(Math.PI / 2), { y: h + .08, alfa: .7 });
  m.p('filo', 'blu', cil(.02, .02, .6, 6), { y: alto - .55 }).p('lume', 'bianco', sfera(.17, 18), { y: alto - .72, luce: 1, ombra: false }); m.lume = [0, alto - .72, 0]; m.alto = h + 1.6; return m;
}
/** Parapetto sul mare: colonnine bianche e corrimano. l = lunghezza (lungo x). */
export function parapetto(o = {}) { const m = new Modello('parapetto'), l = o.l || 8, n = Math.round(l / .42), g = []; for (let i = 0; i < n; i++) g.push(tornio([[.05, 0], [.08, .05], [.05, .2], [.09, .42], [.05, .62], [.07, .7]], 12).translate(-l / 2 + (i + .5) * l / n, .12, 0)); m.p('base', 'bianco', boxR(l, .14, .34, .03)).p('colonnine', 'bianco', unisci(g)).p('corrimano', 'rosso', boxR(l + .1, .12, .36, .04), { y: .82 }); return m; }
