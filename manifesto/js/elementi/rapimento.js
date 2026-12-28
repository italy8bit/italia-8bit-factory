// Il furto della Gioconda ("The Man Who Stole the Mona Lisa"): il quadro che parla, il baule, il ritratto della polizia, i calzini stesi. [PROPOSTA]
// La Gioconda e' un attore come gli altri (E.attore('gioconda')): il suo corpo finisce alla cornice, ma quando parla le mani escono dal quadro.
import { T, Modello, box, boxR, cil, sfera, ell, toro, cap, tubo, poli, rett, disco, estrudi, telo, tornio, unisci } from '../forme.js';
import { mix, clamp, tra, curva } from '../palco.js';
import { ANIME, MANI } from './persone.js';
import { ATTI } from './recita.js';
const Q = Math.PI / 2, W = .80, H = 1.02, Y = .885, F = .035;      // finestra della cornice (metri della persona a grandezza naturale), dove comincia, fin dove sporge in avanti

/** I capelli: riga in mezzo, lisci sulla fronte, ciocche ondulate fin sulle spalle. */
export const chiomaLisa = () => unisci([new T.SphereGeometry(1, 30, 15, 0, Math.PI * 2, 0, 1.5).rotateX(-.66).scale(.188, .188 * 1.10, .188 * 1.02),
  ...[-1, 1].flatMap(s => [0, 1, 2].map(k => tubo(Array.from({ length: 9 }, (_, i) => { const u = i / 8, a = s * mix(.05, 1.30 + k * .10, u), b = mix(1.02 - k * .12, .30 - k * .14, Math.pow(u, 1.3)); return [.183 * Math.sin(a) * Math.cos(b), .203 * Math.sin(b), .183 * Math.cos(a) * Math.cos(b)]; }), .026, 24, 7))),
  ...[-1, 1].flatMap(s => [0, 1, 2, 3].map(k => tubo(Array.from({ length: 14 }, (_, i) => { const u = i / 13, a = s * (1.36 + k * .36), R = .182 + .030 * u + .016 * Math.sin(u * 15 + k * 1.3), y = .10 - (.47 - k * .03) * u; return [R * Math.sin(a) + s * .010 * Math.sin(u * 13 + k), y, R * Math.cos(a) + .03 * u]; }), .036 - .002 * k, 50, 9))),
  telo((u, v) => { const g = 1.55, a = g + u * (6.2832 - 2 * g), R = .184 + .030 * v; return [R * Math.sin(a), .12 - .46 * v, R * Math.cos(a) * (1 - .10 * v)]; }, 40, 8)]);

/** Il fondo del quadro: cielo, montagne che sfumano, la strada che gira, il ponte. */
function paesaggio(m, su) {
  const z = -.215, P = (n, c, g, k, o = {}) => m.p('sfondo' + n, c, g, { su, z: z + k * .012, luce: .42, ombra: false, alfa: 1, lucido: 0, ...o }), x = W / 2, y = Y;
  P('Cielo', 'azzurro', box(W + .06, H + .06, .02).translate(0, y - .03, -.02), 0, { luce: .5 }); P('Monti', 'azzurro', estrudi(poli([[-x, y + .42], [-x, y + .74], [-.30, y + .83], [-.24, y + .70], [-.16, y + .78], [0, y + .62], [.17, y + .72], [.25, y + .86], [.33, y + .74], [x, y + .80], [x, y + .42]]), .01), 1, { scuro: true, luce: .3 });
  P('Lago', 'bianco', estrudi(poli([[-x, y + .50], [-x, y + .60], [-.20, y + .585], [.18, y + .60], [x, y + .64], [x, y + .53]]), .01), 2); P('Colli', 'verde', estrudi(poli([[-x, y], [-x, y + .52], [-.27, y + .56], [-.10, y + .47], [.14, y + .50], [.30, y + .58], [x, y + .54], [x, y]]), .01), 3);
  P('Strada', 'bianco', telo((u, v) => { const q = v * 3.2, cx = -.30 + .075 * Math.sin(q * 2.1), w = mix(.052, .016, v); return [cx + (u - .5) * w, y + .02 + .50 * v, 0]; }, 2, 22), 4.5); P('Ponte', 'bianco', unisci([box(.17, .022, .01).translate(.305, y + .455, 0), ...[-1, 0, 1].map(i => box(.014, .05, .01).translate(.305 + i * .06, y + .41, 0))]), 4.5);
}
/** La cornice dorata dei musei, qui d'avorio con i riccioli rossi. */
function cornice(m, su, c = 'bianco') {
  const x = W / 2, g = .10; m.p('cornice', c, estrudi(rett(-x - g, Y - g, W + 2 * g, H + 2 * g), .16, [rett(-x, Y, W, H)], .022), { su, z: -.075 + F, alfa: 1, lucido: .7 }).p('filetto', 'rosso', estrudi(rett(-x - .018, Y - .018, W + .036, H + .036), .035, [rett(-x + .004, Y + .004, W - .008, H - .008)]), { su, z: F + .012, alfa: 1, scuro: true });
  const fregio = [[-1, -1], [1, -1], [-1, 1], [1, 1]].flatMap(([a, b]) => { const X = a * (x + g * .5), Z = Y + H / 2 + b * (H / 2 + g * .5); return [sfera(.034, 14).translate(X, Z, 0), ell(.062, .022, .022, 12).translate(X - a * .085, Z, 0), ell(.022, .062, .022, 12).translate(X, Z - b * .085, 0)]; }); m.p('riccioli', c, unisci([...fregio, ...[Y - g * .5, Y + H + g * .5].flatMap(y => [ell(.05, .026, .024, 14).translate(0, y, 0), ell(.032, .018, .02, 12).translate(.075, y, 0), ell(.032, .018, .02, 12).translate(-.075, y, 0)])]), { su, z: F + .012, alfa: 1, lucido: .9 });
  m.p('dietroQ', 'rosso', box(W + .10, H + .10, .02).translate(0, Y - .05, 0), { su, z: -.255, scuro: true, ombra: true }).p('fianchiQ', 'rosso', unisci([-1, 1].map(s => box(.03, H + .06, .20).translate(s * (x + .015), Y - .03, 0)).concat([box(W + .06, .03, .20).translate(0, Y - .03, 0), box(W + .06, .03, .20).translate(0, Y + H, 0)])), { su, z: -.145, scuro: true });
}
/** Le mani una sull'altra, come nel quadro. Chi la dirige puo' darle qualunque altro gesto: esce dalla cornice. */
const composta = (t, m, q = {}) => { const p = ANIME.fermo(t, m, q); p.pS = { p: [.1, .08, 0], rx: 0 }; p.pD = { p: [.1, .08, 0], rx: 0 }; p.bacino.x = p.bacino.rz = 0;
  Object.assign(p.S, { p: [.02, 1.045, .205], gomito: [1, -.30, -.35], dita: [-1, .02, .10], palmo: [.05, -.35, -1], forma: MANI.rilassata }); Object.assign(p.D, { p: [.045, 1.095, .235], gomito: [1, -.30, -.35], dita: [-.95, -.22, .12], palmo: [.05, -.35, -1], forma: MANI.tesa }); p.testa.ry = (p.testa.ry || 0) * .4; p.sorriso = .55; p.storta = .3; p.occhi = Math.min(p.occhi, .86); return p; };
/** Trasforma una persona nella Gioconda dentro la cornice: via le gambe, busto tagliato, paesaggio dietro. */
export function incornicia(m, o = {}) {
  const via = /^(bacino|busto|gonna|gamba|scarpa|corti|colletto)/; m.pezzi = m.pezzi.filter(q => !via.test(q.parte)); const S = m.nodo('quadro'); S.scale.setScalar(m.scala);
  m.p('vestito', 'verde', tornio([[0, .145], [.186, .145], [.186, .2], [.184, .3], [.164, .372], [.118, .405], [0, .405]], 30).scale(1, 1, .82), { su: 'busto', scuro: true, alfa: 1, lucido: .3 }).p('pettoL', 'bianco', telo((u, v) => { const a = (u - .5) * 1.9, y = mix(.418, .300 + .035 * Math.pow(Math.abs(u - .5) * 2, 2), v), r = mix(.098, .180, Math.pow(v, .75)); return [r * Math.sin(a), y, .82 * r * Math.cos(a) + .008]; }, 16, 7), { su: 'busto', alfa: 1, lucido: .3 }).p('scolloL', 'rosso', tubo(Array.from({ length: 15 }, (_, i) => { const u = i / 14, a = (u - .5) * 1.9, y = .300 + .035 * Math.pow(Math.abs(u - .5) * 2, 2); return [.186 * Math.sin(a), y, .82 * .186 * Math.cos(a) + .008]; }), .009, 40, 6), { su: 'busto', alfa: 1 });
  m.pezzi.filter(q => q.parte === 'pettoL').forEach(q => { q.pelle = true; }); m.pezzi.filter(q => q.parte === 'arcoC').forEach(q => q.g.scale(.92, .62, .7));      // sopracciglia sottili: nel quadro quasi non ci sono, ma servono a recitare
  paesaggio(m, 'quadro'); if (o.cornice !== false) cornice(m, 'quadro', o.colore); if (o.vetro) m.p('teca', 'azzurro', box(W + .30, H + .30, .012).translate(0, Y - .15, 0), { su: 'quadro', z: .42, alfa: .10, vetro: true, ombra: false });
  m.atti = { ...ANIME, ...ATTI, fermo: composta, cammina: (t, n, q) => { const p = composta(t, n, q), f = (q.fase ?? t) * 6.2832; p.corpo.y = 0; p.testa.rz = .05 * Math.sin(f); p.testa.rx = .03 * Math.cos(f * 2); return p; } }; m.velocita = 1.1; m.posa(composta(0, m, {})); return m;
}

/** Il ritratto piatto, da tenere in mano o appendere: il volantino della polizia, la foto sul giornale. */
export function ritratto(o = {}) {
  const m = new Modello('ritratto'), w = o.w || .30, h = o.h || .42, k = h / .42, G = (n, c, g, z, q = {}) => m.p(n, c, g, { z: z * .006, s: k, luce: .25, alfa: 1, lucido: 0, ombra: false, ...q });
  m.p('foglio', 'bianco', box(w, h, .006), { alfa: 1 }); G('cieloR', 'azzurro', box(.24, .30, .004).translate(0, .09, 0), 1); G('colliR', 'verde', estrudi(poli([[-.12, .09], [.12, .09], [.12, .22], [.05, .19], [-.03, .22], [-.12, .20]]), .004), 1.8); G('bustoR', 'verde', estrudi(poli([[-.105, .09], [.105, .09], [.085, .18], [.035, .215], [-.035, .215], [-.085, .18]]), .004), 2.6, { scuro: true });
  G('chiomaR', 'blu', estrudi(poli([[-.062, .19], [.062, .19], [.066, .29], [.045, .355], [0, .372], [-.045, .355], [-.066, .29]]), .004), 3.2, { scuro: true }); G('visoR', 'bianco', cil(.046, .046, .004, 22).rotateX(Q).scale(1, 1.28, 1).translate(0, .287, 0), 4, { luce: .4 }); G('pettoR', 'bianco', estrudi(poli([[-.028, .175], [.028, .175], [.020, .24], [-.020, .24]]), .004), 3.6, { luce: .4 });
  G('occhiR', 'blu', unisci([-1, 1].map(s => sfera(.0058, 8).translate(s * .018, .298, 0))), 5, { scuro: true, luce: 0 }); G('boccaR', 'rosso', tubo([[-.018, .262, 0], [-.006, .257, 0], [.008, .257, 0], [.020, .265, 0]], .0032, 12, 5), 5, { luce: 0 }); G('maniR', 'bianco', ell(.050, .017, .006, 16).translate(.005, .118, 0), 4, { luce: .4 }); if (o.scritta !== false) G('righeR', 'rosso', unisci([box(.20, .014, .003).translate(0, .055, 0), box(.13, .010, .003).translate(0, .030, 0)]), 1.2, { luce: 0 }); return m;
}

/** Il baule: legno, fasce, borchie. o.apre = [da, a] secondi in cui si alza il coperchio, o.aperto = 0..1 fisso, o.w/h/d misure. Dentro e' vuoto: ci sta la Gioconda. */
export function baule(o = {}) {
  const m = new Modello('baule'), w = o.w || .98, h = o.h || .46, d = o.d || .60, s = .03, c = o.colore || 'verde'; m.p('cassaB', c, unisci([box(w, h, s).translate(0, 0, d / 2 - s / 2), box(w, h, s).translate(0, 0, -d / 2 + s / 2), box(s, h, d).translate(w / 2 - s / 2, 0, 0), box(s, h, d).translate(-w / 2 + s / 2, 0, 0), box(w, s, d)]), { alfa: 1, lucido: .3 });
  m.p('fasceB', 'rosso', unisci([-.32, .32].flatMap(x => [box(.07, h + .004, .012).translate(x * w, 0, d / 2 + .004), box(.07, h + .004, .012).translate(x * w, 0, -d / 2 - .004)]).concat([box(w + .02, .05, d + .02)])), { scuro: true, alfa: 1 }).p('serratura', 'bianco', unisci([boxR(.10, .11, .02, .01).translate(0, h - .12, d / 2 + .008), ...[-1, 1].flatMap(a => [0, 1].map(b => sfera(.013, 8).translate(a * .32 * w, .11 + b * (h - .2), d / 2 + .014)))]), { lucido: .9 }).p('manicoB', 'bianco', unisci([-1, 1].map(a => toro(.055, .012, Math.PI, 20).rotateZ(Math.PI).rotateY(Q).translate(a * (w / 2 + .012), h * .62, 0))));
  m.nodo('coperchio', { y: h, z: -d / 2 }); const n = 18, arcoB = telo((u, v) => { const a = v * Math.PI, z = d / 2 - d / 2 * Math.cos(a); return [(u - .5) * w, .13 * Math.sin(a), z]; }, 2, n); m.p('coperchioB', c, unisci([arcoB, ...[-1, 1].map(a => telo((u, v) => { const g = u * Math.PI; return [a * w / 2, .13 * Math.sin(g) * v, d / 2 - d / 2 * Math.cos(g)]; }, n, 2)), box(w, .03, d).translate(0, -.004, d / 2)]), { su: 'coperchio', alfa: 1, lucido: .3 }).p('fasceC', 'rosso', unisci([-.32, .32].map(x => telo((u, v) => { const a = v * Math.PI; return [x * w + (u - .5) * .07, .137 * Math.sin(a) + .002, d / 2 - (d / 2 + .006) * Math.cos(a)]; }, 2, n))), { su: 'coperchio', scuro: true, alfa: 1 });
  m.muovi = t => { const u = o.apre ? curva.dolce(tra(t, o.apre[0], o.apre[1])) : o.aperto || 0; m.nodi.coperchio.rotation.x = -1.92 * u; }; m.muovi(0); return m;
}

/** Un filo con i calzini di Vincenzo, spaiati e uno bucato. */
export function calzini(o = {}) {
  const m = new Modello('calzini'), L = o.l || 1.9, y = x => -.16 * (1 - Math.pow(2 * x / L, 2)), S = poli([[-.055, 0], [.055, 0], [.052, -.19], [.075, -.235], [.165, -.255], [.170, -.315], [.02, -.330], [-.050, -.27]]); m.p('filoC', 'bianco', tubo(Array.from({ length: 9 }, (_, i) => { const x = -L / 2 + i * L / 8; return [x, y(x), 0]; }), .008, 30, 5));
  const C = o.colori || ['rosso', 'verde', 'bianco', 'azzurro', 'rosso']; C.forEach((c, i) => { const x = -L / 2 + (i + .7) * L / (C.length + .4); m.nodo('k' + i, { x, y: y(x) + .01 }); m.p('calza' + i, c, estrudi(S, .028, i === 2 ? [disco(.115, -.288, .018)] : [], .006), { su: 'k' + i, alfa: .95, ...(i % 2 ? { motivo: 'righeO', passo: .07, colore2: 'bianco' } : {}) }).p('molletta' + i, 'bianco', box(.018, .055, .03).translate(0, -.03, 0), { su: 'k' + i }); });
  m.muovi = t => C.forEach((_, i) => { m.nodi['k' + i].rotation.x = .07 * Math.sin(t * 1.3 + i * 1.7); }); return m;
}

/** Il cordone del museo: due colonnine e la corda rossa. o.l = larghezza. */
export function cordone(o = {}) { const m = new Modello('cordone'), L = o.l || 1.9, h = .88; m.p('colonnine', 'bianco', unisci([-1, 1].map(s => tornio([[0, 0], [.13, 0], [.13, .025], [.03, .05], [.024, h - .06], [.045, h - .04], [.045, h], [0, h + .05]], 20).translate(s * L / 2, 0, 0))), { lucido: .9 }).p('corda', 'rosso', tubo(Array.from({ length: 11 }, (_, i) => { const x = -L / 2 + L * i / 10; return [x, h - .07 - .24 * (1 - Math.pow(2 * x / L, 2)), 0]; }), .026, 40, 9)); return m; }

/** I baffi di Vincenzo: a manubrio, con le punte in su. E' la sua firma. */
export const baffiManubrio = (m, c = 'blu') => m.p('manubrio', c, unisci([-1, 1].flatMap(s => [cap([s * .006, .004, .002], [s * .052, -.012, -.004], .0165, .0135, 12), tubo([[s * .050, -.012, -.004], [s * .078, -.010, -.016], [s * .098, .010, -.030], [s * .100, .034, -.032], [s * .086, .043, -.024]], .0085, 18, 7)])), { su: 'testa', y: .142, z: .172, scuro: c === 'blu', lucido: .5, alfa: 1 });
