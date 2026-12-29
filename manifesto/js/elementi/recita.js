// La recitazione: una faccia che parla davvero e gesti da attrice. Si aggiunge a una persona con recita(m);
// le persone della libreria restano come sono. Bocca, sopracciglia e sguardo si comandano dalla posa (campi sotto).
import { T, cap, ell, sfera, tubo, telo, unisci, cil, boxR, toro } from '../forme.js';
import { mix, clamp, tra, curva } from '../palco.js';
import { persona, MANI, ANIME, fondi } from './persone.js';

const VISO = [.17, .198, .168], Y0 = .2, sulViso = (x, y) => VISO[2] * Math.sqrt(Math.max(.03, 1 - Math.pow(x / VISO[0], 2) - Math.pow(y / VISO[1], 2)));      // punto sulla pelle, y dal centro della testa
/** Quanto sporgono i capelli davanti al viso nel punto (x, y): le sopracciglia alzate passano sopra la frangia, come nei fumetti, e non spariscono mai. */
const sporge = (m, x, y) => { let z = -1; for (const q of m.pezzi) if (q.su === 'testa' && q.parte === 'capelli') { const P = q.g.attributes.position, I = q.g.index, n = I ? I.count : P.count, v = k => { const i = I ? I.getX(k) : k; return [P.getX(i) - x, P.getY(i) - Y0 - y, P.getZ(i)]; }; for (let i = 0; i < n; i += 3) { const [a, b, c] = [v(i), v(i + 1), v(i + 2)], d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (Math.abs(d) < 1e-9) continue; const u = (b[0] * c[1] - c[0] * b[1]) / d, w = (c[0] * a[1] - a[0] * c[1]) / d; if (u >= 0 && w >= 0 && u + w <= 1) z = Math.max(z, u * a[2] + w * b[2] + (1 - u - w) * c[2]); } } return z; };
/** Campi nuovi della posa: bocca 0..1 (quanto e' aperta), larga -1..1 (tonda come O, larga come I), sorriso -1..1, storta -1..1 (angolo su da un lato), cS e cD (sopracciglio sinistro e destro, si sommano a ciglia), sguardo [x, y] -1..1, lingua 0..1 */
export function recita(m, o = {}) {
  const N = m.nodi, B = m.B = { a: 0, l: 0, s: .5, k: 0 }, nero = o.nero || 'blu', cy = -.092;
  const lab = q => { const { a, l, s, k } = B, w = Math.max(.021, .044 + .013 * l - .007 * a + .004 * Math.max(0, s)), h = .092 * a, x = q * w + k * .008, c = Math.sqrt(Math.max(0, 1 - q * q)), b = cy + s * .017 * (q * q - .35) + k * .011 * q; return { x, su: b + h * (.26 - .24 * Math.max(0, s)) * c, giu: b - h * (.74 + .1 * Math.max(0, s)) * Math.pow(c, .85) }; };
  const pelle = (x, y, z) => [x, Y0 + y, sulViso(x, y) + z], VUOTO = [0, Y0 + cy, .02];
  // dentro la bocca: buio, lingua in basso, denti in alto. Tutto segue il contorno delle labbra
  const buio = () => telo((u, v) => { const p = lab(1 - u * 2); return B.a < .05 ? VUOTO : pelle(p.x, mix(p.giu, p.su, v), .003); }, 14, 4);
  const lingua = () => telo((u, v) => { const p = lab((1 - u * 2) * .74), h = p.su - p.giu; return B.a < .16 ? VUOTO : pelle(p.x, p.giu + h * mix(.05, .42 - .1 * Math.pow(1 - u * 2, 2), v), .0055); }, 10, 3);
  const denti = () => telo((u, v) => { const p = lab((1 - u * 2) * .82), h = p.su - p.giu, d = Math.min(h * .42, .019); return B.a < .13 || B.l < -.45 ? VUOTO : pelle(p.x, p.su - d * v - .001, .0065); }, 10, 2);
  const labbra = () => telo((u, v) => { const n = u * 2, q = n < 1 ? 1 - n * 2 : -1 + (n - 1) * 2, p = lab(clamp(q, -1, 1)), y = n < 1 ? p.su : p.giu, a = v * 6.2832, r = (o.labbra || .0082) * (B.a < .05 ? 1 : .92), c = pelle(p.x, y, .006); return [c[0] + r * .35 * Math.sin(a) * Math.sign(q || 1) * Math.abs(q), c[1] + r * Math.cos(a), c[2] + r * Math.sin(a)]; }, 36, 6);
  m.p('boccaD', 'blu', buio(), { su: 'testa', vivo: buio, alfa: 1, lucido: 0, scuro: true, viso: true, ombra: false }).p('lingua', 'rosso', lingua(), { su: 'testa', vivo: lingua, alfa: 1, lucido: 0, viso: true, ombra: false }).p('denti', 'bianco', denti(), { su: 'testa', vivo: denti, alfa: 1, lucido: 0, viso: true, luce: .35, ombra: false }).p('labbra', o.rossetto || 'rosso', labbra(), { su: 'testa', vivo: labbra, alfa: 1, lucido: 0, viso: true, ombra: false });
  for (const s of [1, -1]) {
    m.nodo('arco' + s, { su: 'testa', x: s * .063, y: Y0 + .09, z: .16 }); m.p('arcoC', o.sopracciglia || nero, tubo([[-.036 * s, -.006, .002], [-.008 * s, .006, .004], [.034 * s, -.004, -.012]], .0098, 12, 7), { su: 'arco' + s, lucido: 0, scuro: (o.sopracciglia || nero) === 'blu', alfa: 1, viso: true });
    if (o.ciglia !== false) m.p('cigliaL', nero, unisci([cap([.012 * s, .026, .006], [.036 * s, .042, -.002], .0056, .0036, 6), cap([.017 * s, .012, .004], [.04 * s, .02, -.006], .005, .0034, 6)]), { su: 'occhio' + s, lucido: 0, scuro: true, alfa: 1, viso: true });
  }
  const occ = [1, -1].map(s => N['occhio' + s].position.clone()), Y1 = .05, PY = .008, alto = [1, -1].map(s => Array.from({ length: 13 }, (_, i) => Math.max(...[-.03, 0, .03].map(d => sporge(m, s * .063 + d, Y1 + i * PY)))));
  const davanti = (i, y) => { const k = clamp((y - Y1) / PY, 0, 11.99), n = Math.floor(k), A = alto[i]; return mix(Math.max(A[n], -1), Math.max(A[n + 1], -1), k - n); };
  m.dopoPosa = p => {
    N.parla.visible = N.sorriso.visible = false; B.a = clamp(p.bocca || 0, 0, 1.15); if (B.a < .05) B.a = 0; B.l = clamp(p.larga || 0, -1, 1); B.s = p.sorriso ?? .5; B.k = p.storta || 0; const g = p.sguardo || [0, 0];
    [1, -1].forEach((s, i) => { const c = (p.ciglia || 0) + (s > 0 ? p.cS || 0 : p.cD || 0), y = .084 + .021 * c; N['ciglio' + s].visible = false; N['arco' + s].position.set(s * .063, Y0 + y, Math.max(sulViso(s * .063, y) + .012, davanti(i, y) + .009)); N['arco' + s].rotation.z = s * ((p.aggrotta || 0) * .42 - .05 * c); N['occhio' + s].position.set(occ[i].x + .016 * g[0], occ[i].y + .012 * g[1], sulViso(occ[i].x + .016 * g[0], .028 + .012 * g[1]) + .008); const c1 = s > 0 ? p.chiudeS : p.chiudeD; if (c1) N['occhio' + s].scale.y = Math.max(.12, N['occhio' + s].scale.y * (1 - c1)); });      // l'occhiolino: un occhio solo
  };
  m.posa(ANIME.fermo(0, m, {})); return m;
}

// ------------------------------------------------------------------ mani e gesti in piu'
/** Il tre italiano: pollice, indice e medio. */
const TRE = [[.03, .03, .2], [.03, .03, -.08], [1.5, 1.6, 0], [1.45, 1.6, 0], [-.05, 1.05, 0]], POLLICE = [[1.45, 1.6, 0], [1.5, 1.6, 0], [1.5, 1.6, 0], [1.45, 1.6, 0], [-.15, 1.15, 0]];
export const MANI2 = { tre: TRE, pollice: POLLICE };
const sin = (t, giro = 2, f = 0) => Math.sin((t / giro + f) * 2 * Math.PI), vivo = (t, m, k = 1) => ANIME.fermo(t, m, {});
const braccio = (p, l, x) => Object.assign(p[l], x);
/** Ogni gesto torna una posa; si fondono con fondi(a, b, u). q.w = quanto si muove (0 = fermo). */
export const ATTI = {
  /** Ciao a tutti, con due mani. */
  ciao2(t, m, q = {}) { const p = vivo(t, m), w = sin(t, q.giro || .5) * (q.w ?? 1); for (const [l, s] of [['S', 1], ['D', -1]]) braccio(p, l, { p: [.47 + .02 * s * w, 1.45 + .015 * w * s, .2], gomito: [.9, -1, -.1], dita: [.22 + .34 * w * s, 1, .05], palmo: [.05, 0, 1], forma: MANI.aperta }); p.spalle = .5; p.busto.rx = -.04; p.testa.rz = .06 * w; p.ciglia = 1; p.sorriso = 1; return p; },
  /** Ciao con una mano sola, piccolo o grande. */
  ciao1(t, m, q = {}) { const p = vivo(t, m), w = sin(t, q.giro || .5) * (q.w ?? 1), h = q.alta ?? 1; braccio(p, 'D', { p: [.36, mix(1.22, 1.5, h) + .012 * w, .2], gomito: [1, -.9, -.1], dita: [.08 + .38 * w, 1, .06], palmo: [.05, 0, 1], forma: MANI.aperta }); p.testa.rz = .09; p.ciglia = .7; p.sorriso = .9; return p; },
  /** Si confida con chi guarda: mano a paravento accanto alla bocca, busto in avanti. */
  confida(t, m, q = {}) { const p = vivo(t, m, .4); braccio(p, 'S', { p: [.255, 1.345 + .004 * sin(t, 2), .235], gomito: [1, -.8, -.1], dita: [-.1, 1, .12], palmo: [-.8, 0, -.45], forma: MANI.tesa }); p.busto.rx = .14; p.testa.rx = -.06; p.testa.ry = .16; p.testa.rz = -.10; p.ciglia = -.1; p.cD = 1.35; p.cS = -.35; p.aggrotta = .1; p.sorriso = -.05; p.storta = -.7; p.occhi = Math.min(p.occhi, .72); return p; },
  /** No col dito. */
  nono(t, m, q = {}) { const p = vivo(t, m, .5), w = sin(t, q.giro || .5); braccio(p, 'D', { p: [.3 + .012 * w, 1.36, .34], gomito: [.9, -1, -.1], dita: [.36 * w, 1, .1], palmo: [0, 0, 1], forma: MANI.punta }); p.testa.ry = -.13 * w; p.testa.rx = .05; p.ciglia = .4; p.cS = .5; p.sorriso = .45; return p; },
  /** Apre le braccia come un presentatore. q.u 0..1 = da raccolta a spalancata. */
  gala(t, m, q = {}) { const u = q.u ?? 1, p = vivo(t, m, .5), a = [[.04, 1.18, .3], [.6, 1.56, .12]]; for (const l of ['S', 'D']) braccio(p, l, { p: a[0].map((v, i) => mix(v, a[1][i], u) + (i === 1 ? .012 * sin(t, 1) * u : 0)), gomito: [mix(1, .35, u), -1, -.3], dita: [mix(-.6, .8, u), mix(.7, .75, u), .2], palmo: [mix(-.3, -.15, u), .1, mix(-.8, 1, u)], forma: fondi(MANI.rilassata, MANI.aperta, u) }); p.busto.rx = -.07 * u; p.testa.rx = -.08 * u; p.ciglia = u; p.sorriso = 1; return p; },
  /** Tre, all'italiana. q.n 1..3 */
  conta(t, m, q = {}) { const p = vivo(t, m, .5), w = sin(t, .5), n = q.n || 3; braccio(p, 'D', { p: [.33, 1.38 + .012 * w, .33], gomito: [.9, -1, -.1], dita: [.04, 1, .06], palmo: [.12, 0, 1], forma: n === 1 ? MANI.uno : n === 2 ? POLLICE.map((x, i) => i === 0 ? TRE[0] : x) : TRE }); p.testa.rz = -.07; p.ciglia = .8; p.cS = .4; p.sorriso = .9; return p; },
  /** "Si e' fatta una certa": dito che batte sul polso. */
  orologio(t, m, q = {}) { const p = vivo(t, m, .5), w = Math.max(0, sin(t, .25)); braccio(p, 'S', { p: [.09, 1.25, .30], gomito: [1, -.5, .1], dita: [-.85, .5, .1], palmo: [-.35, -.55, -.75], forma: MANI.pugno }); braccio(p, 'D', { p: [.10, 1.40 + .03 * w, .33], gomito: [1, -.1, .05], dita: [-.72, -.66, .1], palmo: [-.5, .2, -.8], forma: MANI.punta }); p.testa.rx = .12; p.testa.rz = .10; p.ciglia = .9; p.aggrotta = -.55; p.sorriso = .8; return p; },
  /** Le mani al cielo: esasperata. */
  cielo(t, m, q = {}) { const p = vivo(t, m, .4), w = sin(t, .5); for (const l of ['S', 'D']) braccio(p, l, { p: [.36, 1.58 + .022 * w, .2], gomito: [1, -.7, .1], dita: [.12, 1, -.15 + .15 * w], palmo: [-.7, .1, .7], forma: MANI.aperta }); p.testa.rx = -.24; p.busto.rx = -.08; p.ciglia = 1; p.aggrotta = -.5; p.sorriso = -.4; return p; },
  /** "Non ci credo": palmo sulla fronte, l'altro braccio molle. */
  esaspera(t, m, q = {}) { const p = vivo(t, m, .4), w = sin(t, 1); braccio(p, 'S', { p: [.17, 1.455 + .006 * w, .255], gomito: [1, -.75, .1], dita: [-.62, .78, -.08], palmo: [-.1, -.1, -1], forma: MANI.tesa }); braccio(p, 'D', { p: [.285, .84, .05], gomito: [.6, -.2, -1], dita: [.05, -1, .1], palmo: [-1, 0, .1], forma: MANI.pugno }); p.testa.rx = -.13; p.testa.rz = .12; p.busto.rx = -.05; p.spalle = -.1; p.occhi = .3; p.ciglia = .5; p.aggrotta = -.75; p.sorriso = -.55; return p; },
  /** Tiene su una cosa a braccio fermo (un foglio, un conto). q.scuoti = uno scossone solo, forte cosi' (1 = normale), poi di nuovo fermo: va messo con "da": 1. */
  tieni(t, m, q = {}) { const p = vivo(t, m), u = clamp(t / .75), e = q.scuoti ? q.scuoti * Math.sin(Math.PI * Math.min(1, u * 1.15)) : 0, w = q.scuoti ? q.scuoti * Math.sin(u * 4 * Math.PI) * Math.pow(1 - u, .7) : 0; braccio(p, 'D', { p: [q.x ?? .24, (q.y ?? 1.16) + .055 * e + .028 * w, (q.z ?? .40) + .03 * e], gomito: [.9, -1, -.1], dita: [-.3, .8 + .12 * w, .3], palmo: [-.6, 0, -.6], forma: MANI.pugno }); p.busto.rx += .05 * e; return p; },
  /** Tiene su le chiavi (o un'altra cosa) e le fa tintinnare. */
  mostra(t, m, q = {}) { const p = vivo(t, m, .5), w = sin(t, .25) * (q.w ?? 1); braccio(p, 'D', { p: [q.x ?? .3, (q.y ?? 1.4) + .01 * w, q.z ?? .34], gomito: [.9, -1, -.1], dita: [-.3 + .06 * w, .8, .3], palmo: [-.6, 0, -.6], forma: MANI.pugno }); p.testa.rz = .05; p.testa.ry = -.12; p.ciglia = .5; p.sorriso = .9; return p; },
  /** Sussurra all'orecchio: mano davanti alla bocca, spalle su, occhi che girano. */
  sussurra(t, m, q = {}) { const p = vivo(t, m, .3), s = q.lato || 'S'; braccio(p, s, { p: [.235, 1.335, .27], gomito: [1, -.7, 0], dita: [-.12, 1, .16], palmo: [-.9, 0, -.3], forma: MANI.tesa }); p.spalle = .9; p.busto.rx = .12; p.testa.rx = .03; p.ciglia = .8; p.sorriso = .75; p.occhi = Math.min(p.occhi, .85); return p; },
  /** Lo scandalo: mani sulle guance, occhi spalancati. */
  scandalo(t, m, q = {}) { const p = vivo(t, m, .3), w = sin(t, .125) * (q.w ?? 0); for (const l of ['S', 'D']) braccio(p, l, { p: [.225, 1.315 + .004 * w, .185], gomito: [1, -.5, .05], dita: [-.02, 1, -.04], palmo: [-1, 0, -.3], forma: MANI.tesa }); p.spalle = .9; p.testa.rx = -.05; p.occhi = 1.32; p.ciglia = 1.7; p.aggrotta = -.35; p.sorriso = -.25; p.bocca = .8; p.larga = -.8; return p; },
  /** Voglio sapere tutto: mani giunte, si protende. */
  racconta(t, m, q = {}) { const p = vivo(t, m, .4), w = sin(t, .25) * (q.per ? clamp((q.per - t) / .25) : 1); for (const [l, y] of [['S', 0], ['D', .03]]) braccio(p, l, { p: [.055, 1.17 + y + .008 * w, .33], gomito: [1, -.6, -.1], dita: [-.12, .8, .5], palmo: [-1, 0, .1], forma: MANI.presa }); p.spalle = .7; p.busto.rx = .17; p.testa.rx = -.04; p.testa.rz = -.10; p.occhi = 1.2; p.ciglia = 1.25; p.sorriso = 1; return p; },
  /** Chiama da lontano, mani a megafono. */
  chiama(t, m, q = {}) { const p = vivo(t, m, .4), w = sin(t, .5); for (const l of ['S', 'D']) braccio(p, l, { p: [.20, 1.33, .27], gomito: [1, -.55, -.05], dita: [-.1, .85, .52], palmo: [-1, 0, .02], forma: MANI.tesa }); p.spalle = .6; p.busto.rx = .1 + .02 * w; p.testa.rx = -.05; p.occhi = Math.min(p.occhi, .7); p.ciglia = .7; p.aggrotta = -.2; p.sorriso = .3; return p; },
  /** "Abito li'": pollice che indica dietro la spalla. */
  dietro(t, m, q = {}) { const p = vivo(t, m, .5), w = sin(t, .5), s = q.lato || 'S'; braccio(p, s, { p: [.38 + .02 * w, 1.33, .16], gomito: [.6, -1, -.1], dita: [-.25, .72, .66], palmo: [-.95, 0, .3], forma: POLLICE }); p.testa.rz = (s === 'S' ? -1 : 1) * .13; p.testa.rx = -.12; p.ciglia = -.15; p.aggrotta = -.45; p.sorriso = -.15; p.occhi = Math.min(p.occhi, .62); return p; },
  /** Sollievo: schiena alla porta, mano sul cuore, occhi chiusi. */
  sollievo(t, m, q = {}) { const p = vivo(t, m, .4), r = .5 + .5 * sin(t, 1.6); braccio(p, 'D', { p: [.0, 1.16, .22], gomito: [1, -.7, 0], dita: [-.85, .45, .05], palmo: [-.15, .05, -1], forma: MANI.tesa }); braccio(p, 'S', { p: [.31, .92, -.06], gomito: [.6, 0, -1], dita: [.15, -1, .05], palmo: [0, 0, -1], forma: MANI.tesa }); p.spalle = .1 + .5 * r; p.testa.rx = -.17 + .05 * r; p.occhi = .12; p.ciglia = .3; p.aggrotta = -.5; p.sorriso = .7; return p; },
};
/** Mette a sedere una posa qualsiasi (h = altezza della seduta). */
export function seduto(p, h = .47) { p.bacino = { ...p.bacino, y: h + .1 - .68 }; p.pS = { p: [.12, .08, .34], rx: 0 }; p.pD = { p: [.12, .08, .36], rx: 0 }; return p; }

/** Come fondi, ma u puo' superare 1: cosi' un gesto arriva lungo e torna indietro (piu' vivo). */
export function verso(a, b, u) { const f = (x, y) => Array.isArray(x) ? x.map((v, i) => f(v, y?.[i] ?? v)) : typeof x === 'number' ? mix(x, typeof y === 'number' ? y : 0, u) : x && typeof x === 'object' ? Object.fromEntries([...new Set([...Object.keys(x), ...Object.keys(y || {})])].map(k => [k, x[k] === undefined ? f(typeof y[k] === 'number' ? 0 : y[k], y[k]) : f(x[k], y?.[k] ?? (typeof x[k] === 'number' ? 0 : x[k]))])) : x; return u <= 0 ? a : f(a, b); }
/** Una fila di gesti a tempo: K = [[quando, gesto, q, passaggio], ...]. gesto = nome (ATTI o ANIME) o funzione (t, m, q) -> posa. q.da = il gesto parte da zero in quel momento. passaggio = secondi per arrivarci. */
export function fila(t, m, K) {
  let p = null; for (const [t0, a, q = {}, d = .3] of K) { if (p && t < t0) break; const f = typeof a === 'function' ? a : m.atti?.[a] || ATTI[a] || ANIME[a], n = f(q.da ? t - t0 : t, m, q), u = d <= 0 ? 1 : (t - t0) / d; if (q.viso) Object.assign(n, q.viso); p = p && u < 1.6 ? verso(p, n, molleggia(u)) : n; } return p;
}
/** Parte piano, supera di poco e si assesta. */
const molleggia = u => u <= 0 ? 0 : u >= 1.6 ? 1 : u < .72 ? 1.09 * Math.pow(Math.sin(u / .72 * Math.PI / 2), 2) : 1 + .09 * Math.cos((u - .72) / .88 * Math.PI) * (1 - (u - .72) / .88) ;

// ------------------------------------------------------------------ l'attrice
/** Il caschetto di Fiamma, con la fronte libera (centro della testa in 0,0,0). E' la sua firma: uguale in tutti i vestiti. */
export const chiomaFiamma = () => { const cal = (r, giu, inc) => new T.SphereGeometry(1, 28, 14, 0, Math.PI * 2, 0, giu).rotateX(inc).scale(r, r * 1.12, r * 1.02); return unisci([cal(.197, 1.5, -.62), telo((u, v) => { const a = .66 + u * (6.2832 - 1.32), k = Math.pow(Math.abs(u - .5) * 2, 3), R = .188 + .02 * Math.sin(v * 2.9) + .006 * Math.sin(a * 6) * v; return [R * Math.sin(a), .12 - (.335 - .03 * k) * v, R * Math.cos(a)]; }, 34, 7), ell(.118, .05, .075, 18).rotateZ(-.36).rotateY(-.2).translate(.052, .152, .108), ell(.07, .042, .06, 16).rotateZ(.62).translate(-.088, .145, .105)]); };
/** La protagonista: caschetto rosso con la fronte libera (cosi' si vedono le sopracciglia), vestito verde, sciarpa bianca. o.cappotto = colore del cappotto, o.costume = colore del costume da bagno a righe, all'antica. */
export function attrice(o = {}) {
  const m = persona({ nome: o.nome || 'attrice', seme: 7, capelli: ['nessuno', 'rosso'], sopra: o.cappotto || 'verde', gonna: o.cappotto || 'verde', scarpe: 'rosso', orecchini: 'bianco', sciarpa: 'bianco', ...(o.cappotto ? { bottoni: 'bianco' } : {}), ...(o.costume ? { sopra: o.costume, sotto: o.costume, righe: 'bianco', maniche: 'corte', corti: true, gonna: null, sciarpa: null, scarpe: 'bianco' } : {}) });
  m.p('capelli', 'rosso', chiomaFiamma(), { su: 'testa', y: Y0, lucido: .5, alfa: .95 });
  return recita(m, { rossetto: 'rosso' });
}
