// La sala della nonna (stanza con la porta che si apre, orologio, cappotti, lampada, tavola lunga), il teatro (sipario, luci di ribalta)
// e la strada con le finestre vive. Misure in metri.
import { T, Modello, box, boxR, cil, prisma, sfera, ell, cupola, toro, cap, tornio, tubo, poli, rett, arco, disco, estrudi, telo, unisci, caso, facce } from '../forme.js';
import { clamp } from '../palco.js';
import { fiasco, calice, pizzaTonda, moka, tazzina, anguria, cannolo, spaghetti, parmigiano, basilico } from './tavola.js';

/** Porta con telaio: il battente gira su m.nodi.batt (m.apri(u) 0 chiusa, 1 spalancata verso +z). Soglia a y 0, centrata in x 0. */
export function porta(o = {}) {
  const m = new Modello('porta'), w = o.w || 1, h = o.h || 2.2, c = o.colore || 'verde', s = o.lato || 1;
  m.p('telaio', o.telaio || 'bianco', estrudi(rett(-w / 2 - .11, -.2, w + .22, h + .31), .2, [rett(-w / 2, -.1, w, h + .1)]), { alfa: .95 }); m.nodo('batt', { x: -s * w / 2, z: 0 });
  const q = [rett(s > 0 ? .13 : -w + .13, .22, w - .26, .62), rett(s > 0 ? .13 : -w + .13, 1.02, w - .26, h - 1.24)]; m.p('anta', c, estrudi(rett(s > 0 ? .01 : -w + .01, .01, w - .02, h - .02), .07, q), { su: 'batt', alfa: o.alfa ?? .95 }).p('pannelli', c, unisci(q.map(f => estrudi(f, .03))), { su: 'batt', scuro: true, alfa: o.alfa ?? .95 });
  for (const z of [-1, 1]) m.p('pomolo', 'bianco', unisci([cil(.018, .018, .05, 10).rotateX(Math.PI / 2 * z).translate(0, 0, z * .03), sfera(.045, 16).translate(0, 0, z * .1), cil(.05, .05, .012, 16).rotateX(Math.PI / 2).translate(0, 0, z * .036)]), { su: 'batt', x: s * (w - .13), y: 1.02 });
  m.apri = u => { m.nodi.batt.rotation.y = -s * u * 1.75; }; m.apri(0); return m;
}
/** Orologio da muro, grande e chiaro. m.ora(ore) sposta le lancette (es. 21.5 = nove e mezza). */
export function orologio(o = {}) {
  const m = new Modello('orologio'), r = o.r || .28; m.p('ghiera', o.colore || 'rosso', toro(r, .034, 6.2832, 34)).p('quadrante', 'bianco', cil(r - .005, r - .005, .03, 34).rotateX(Math.PI / 2), { z: -.01, luce: .4 }).p('tacche', 'blu', unisci(Array.from({ length: 12 }, (_, i) => box(i % 3 ? .012 : .02, i % 3 ? .03 : .055, .008).translate(0, r * .74, .022).rotateZ(-i * Math.PI / 6))), { scuro: true, lucido: 0 });
  m.nodo('ore', { z: .03 }); m.nodo('min', { z: .042 }); m.p('lancette', 'blu', boxR(.03, r * .54, .012, .005).translate(0, -.02, 0), { su: 'ore', scuro: true, lucido: 0 }).p('lancette', 'blu', boxR(.02, r * .8, .012, .005).translate(0, -.03, 0), { su: 'min', scuro: true, lucido: 0 }).p('perno', 'rosso', sfera(.024, 12), { z: .05 });
  m.ora = h => { m.nodi.ore.rotation.z = -h / 12 * 6.28318; m.nodi.min.rotation.z = -(h % 1) * 6.28318; }; m.ora(o.ore ?? 21.05); return m;
}
/** Cappotto appeso al gancio (gancio in y 0). */
export function cappotto(o = {}) {
  const m = new Modello('cappotto'), c = o.colore || 'azzurro', L = o.lungo || .92; m.p('stoffa', c, telo((u, v) => { const a = u * 6.2832, w = v < .16 ? .1 + 1.05 * v : .268 - .07 * Math.sin((v - .16) / .84 * 1.4) + .05 * v, y = -.05 - L * v - .05 * Math.abs(Math.cos(a)) * (v < .2 ? v * 4 : .8); return [w * Math.cos(a), y, .07 * Math.sin(a) * (1 + .35 * Math.sin(a * 4) * v) + .05]; }, 26, 9)).p('maniche', c, unisci([-1, 1].map(s => cap([s * .2, -.18, .06], [s * .275, -.68, .07], .062, .05, 12)))).p('bottoni', 'bianco', unisci([0, 1, 2].map(i => sfera(.017, 10).translate(.02, -.32 - i * .16, .135)))).p('bavero', o.bavero || 'bianco', toro(.075, .026, 6.2832, 18).rotateX(1.25), { y: -.07, z: .05 }); return m;
}
/** Lampada a sospensione: m.lume = dove mettere la luce (coordinate del modello, gancio in y 0). */
export function lampada(o = {}) {
  const m = new Modello('lampada'), L = o.filo || .8, r = o.r || .27; m.p('filo', 'blu', cil(.009, .009, L, 6), { y: -L }).p('paralume', o.colore || 'verde', tornio([[.05, .2], [.075, .19], [.15, .13], [r, 0], [r - .012, 0], [.14, .115], [.06, .17]], 34), { y: -L - .2, alfa: .9 }).p('bordo', 'bianco', toro(r - .004, .012, 6.2832, 36).rotateX(Math.PI / 2), { y: -L - .2 }).p('lampadina', 'bianco', sfera(.078, 20), { y: -L - .165, luce: 1, ombra: false }); m.lume = [0, -L - .27, 0]; return m;
}
/** Mazzo di chiavi in mano: anello e tre chiavi che ballano. m.muovi(t, forza 0..1) */
export function mazzo(o = {}) {
  const m = new Modello('mazzo'), k = o.s || 1; m.p('anello', 'bianco', toro(.042 * k, .0065 * k, 6.2832, 24), { y: -.042 * k }); const forma = unisci([toro(.024, .0085, 6.2832, 18).translate(0, -.028, 0), cap([0, -.05, 0], [0, -.142, 0], .0078, .0078, 8), box(.026, .015, .009).translate(.014, -.142, 0), box(.02, .015, .009).translate(.011, -.112, 0)]);
  (o.colori || ['bianco', 'rosso', 'verde']).forEach((c, i) => { m.nodo('k' + i, { y: -.078 * k, x: (i - 1) * .014 * k, z: (i - 1) * .012 * k }); m.p('chiave' + i, c, forma, { su: 'k' + i, s: k }); });
  m.muovi = (t, f = 1) => { for (let i = 0; i < 3; i++) { const n = m.nodi['k' + i]; n.rotation.z = (i - 1) * .42 + f * .5 * Math.sin(t * 19 + i * 2.1); n.rotation.x = f * .35 * Math.sin(t * 15 + i * 1.3); n.rotation.y = (i - 1) * .5; } }; m.muovi(0, 0); return m;
}
/** La stanza: parete di fondo con la porta (z -1.9), pavimento a scacchi, orologio a sinistra, ganci coi cappotti a destra. m.porta, m.orologio, m.cappotti.{azzurro, verde, rosso}, m.fuori = quello che si vede oltre la porta. */
export function sala(o = {}) {
  const m = new Modello('sala'), Z = -1.9, mu = 'blu', L = 2.7; m.p('pavimento', 'bianco', box(2 * L, .02, 6.2), { y: -.012, z: 1.2, motivo: 'scacchi', passo: .55, colore2: mu, scuro: true, lucido: .2 });
  const f = new Modello('parete'); f.separato = true; m.metti(f); f.p('parete', mu, estrudi(rett(-L, -.4, 2 * L, 3.6), .14, [rett(-.55, -.3, 1.1, 2.52)]), { z: Z, alfa: .96, lucido: .1 }).p('boiserie', 'verde', unisci([-1, 1].map(s => box(L - .64, .82, .04).translate(s * (L + .62) / 2, 0, 0))), { z: Z + .09, motivo: 'doghe', passo: .26, alfa: .9 }).p('listello', 'bianco', unisci([-1, 1].map(s => box(L - .64, .05, .07).translate(s * (L + .62) / 2, .82, 0))), { z: Z + .1 });
  f.p('fianchi', mu, unisci([-1, 1].map(s => box(.12, 3.2, 6.2).translate(s * L, 0, 1.2))), { alfa: .96, lucido: .1 }).p('soffitto', mu, box(2 * L, .1, 6.2), { y: 3.2, z: 1.2, alfa: .96, scuro: true, lucido: 0 });
  // quadro con il Vesuvio, e la credenza sul fianco
  const q = new Modello('quadro'); q.separato = true; m.metti(q, { x: -1.08, y: 1.2, z: Z + .1 }); q.p('cornice', 'rosso', estrudi(rett(-.3, -.22, .6, .44), .05, [rett(-.245, -.165, .49, .33)])).p('tela', 'bianco', box(.5, .34, .02).translate(0, -.17, -.01), { luce: .3 }).p('monte', 'verde', estrudi(poli([[-.24, -.16], [.24, -.16], [.08, .06], [.02, .04], [-.05, .07]]), .012), { z: .012 });
  const c = new Modello('credenza'); c.separato = true; m.metti(c, { x: L - .32, z: .1, ry: -Math.PI / 2 }); c.p('mobile', 'rosso', boxR(1.7, .92, .44, .03)).p('ante', 'rosso', unisci([-.42, .42].map(x => boxR(.72, .7, .03, .012).translate(x, .1, .225))), { scuro: true }).p('piano', 'bianco', boxR(1.78, .05, .5, .02), { y: .92 }).p('pomoli', 'bianco', unisci([-.12, .12].map(x => sfera(.026, 12).translate(x, .5, .26)))).p('alzata', 'rosso', unisci([box(1.6, .05, .24).translate(0, 1.55, -.08), box(.05, .9, .24).translate(-.78, .97, -.08), box(.05, .9, .24).translate(.78, .97, -.08)])).p('piatti', 'bianco', unisci([-.5, -.17, .17, .5].map(x => cil(.13, .13, .02, 24).rotateX(1.35).translate(x, 1.74, -.05))));
  // finestra sul fianco sinistro: la luna fuori
  const w = new Modello('finestra'); w.separato = true; m.metti(w, { x: -L + .08, y: 1.05, z: .2, ry: Math.PI / 2 }); w.p('cielo', 'azzurro', box(.9, 1.2, .02), { luce: .55 }).p('luna', 'bianco', cil(.13, .13, .02, 24).rotateX(Math.PI / 2), { x: .16, y: .84, z: .012, luce: 1, ombra: false }).p('telaio', 'bianco', unisci([estrudi(rett(-.51, -.06, 1.02, 1.32), .08, [rett(-.44, .01, .88, 1.18)]), box(.05, 1.2, .06), box(.9, .05, .06).translate(0, .58, 0)]), { z: .03 });
  m.porta = porta({ colore: 'verde' }); m.metti(m.porta, { z: Z }); m.porta.separato = true;
  m.orologio = orologio(); m.orologio.separato = true; m.metti(m.orologio, { x: -1.0, y: 2.12, z: Z + .13 });
  const g = new Modello('ganci'); g.separato = true; m.metti(g, { x: 1.16, y: 1.78, z: Z + .1 }); g.p('asse', 'bianco', boxR(1.0, .1, .04, .015)).p('pomi', 'rosso', unisci([-.36, 0, .36].map(x => cap([x, .05, .02], [x, .07, .1], .02, .026, 10)))); m.cappotti = {};
  for (const [col, x, n] of [['azzurro', -.36, 0], ['verde', 0, 1], ['rosso', .36, 2]]) { const k = cappotto({ colore: col, lungo: [.95, .82, .7][n], bavero: col === 'azzurro' ? 'bianco' : 'bianco' }); k.separato = true; m.cappotti[col] = m.metti(k, { x: 1.16 + x, y: 1.83, z: Z + .2 }); }
  // oltre la porta: la notte azzurra (la via d'uscita)
  m.fuori = new Modello('fuori'); m.fuori.separato = true; m.metti(m.fuori, { z: Z - .9 }); m.fuori.p('notte', 'azzurro', box(3.4, 3.2, .04), { y: -.2, luce: .5, ombra: false }).p('luna', 'bianco', cil(.2, .2, .03, 30).rotateX(Math.PI / 2), { x: .16, y: 1.86, z: .05, luce: 1, ombra: false }).p('tetti', 'blu', estrudi(poli([[-1.7, 0], [1.7, 0], [1.7, .95], [1.1, 1.3], [.5, .95], [.5, .7], [-.1, .7], [-.1, 1.0], [-.7, 1.32], [-1.3, 1.0], [-1.3, .8], [-1.7, .8]]), .04), { z: .06, y: -.2 }).p('soglia', 'bianco', box(1.6, .02, .9), { z: .45, y: -.01 });
  return m;
}
/** Tavola lunga lungo z, tovaglia a scacchi. m.piano = altezza. m.arriva(i, u): la portata i compare (u 0..1). m.cose = nodi delle portate, nell'ordine in cui la nonna le porta. */
export function tavolaLunga(o = {}) {
  const m = new Modello('tavolaL'), W = o.w || .98, L = o.l || 2.0, Y = .76; m.p('gambe', 'verde', unisci([-1, 1].flatMap(a => [-1, 1].map(b => cil(.03, .038, Y - .03, 10).translate(a * (W / 2 - .09), 0, b * (L / 2 - .12))))));
  const g = [], bordo = .2, onda = (x, z, nx, nz, l) => telo((u, v) => { const s = (u - .5) * l, k = .022 * Math.sin(s * 17) * v; return [x + (nx ? nx * (.012 + k + .02 * v) : s * -Math.sign(nz)), -bordo * v, z + (nz ? nz * (.012 + k + .02 * v) : s * Math.sign(nx))]; }, Math.round(l * 14), 3); g.push(box(W, .018, L).translate(0, -.004, 0), onda(W / 2, 0, 1, 0, L), onda(-W / 2, 0, -1, 0, L), onda(0, L / 2, 0, 1, W), onda(0, -L / 2, 0, -1, W)); m.p('tovaglia', 'bianco', unisci(g), { y: Y, motivo: 'scacchi', passo: .165, colore2: 'rosso', alfa: .92 });
  const y = Y + .016, met = (e, x, z, s, ry = 0) => m.metti(e, { x, z, y, s, ry }); m.piano = y; m.p('piatti', 'bianco', unisci([[-.32, .62], [.32, .62], [-.32, -.12], [.32, -.12]].map(([x, z]) => tornio([[0, 0], [.085, 0], [.128, .018], [.123, .025], [.082, .009], [0, .009]], 26).translate(x, y, z))), { lucido: .4 });
  met(calice(), -.2, .42, .07); met(calice(), .2, .42, .07); met(calice(), -.19, -.32, .07); met(calice(), .2, -.3, .07); met(fiasco(), .03, .28, .145); met(spaghetti(), 0, -.02, .15);
  m.cose = [['moka', () => moka(), .0, .74, .115, .5], ['anguria', () => anguria(), -.02, .5, .15, .3], ['cannolo', () => cannolo(), .1, -.42, .125, .4], ['tazzina', () => tazzina(), -.2, .84, .075, 0], ['parmigiano', () => parmigiano(), -.12, -.62, .1, .8], ['tazzina2', () => tazzina(), .24, .84, .075, 1]].map(([n, f, x, z, s, ry]) => { m.nodo('c_' + n, { x, z, y }); m.metti(f(), { su: 'c_' + n, s, ry }); return m.nodi['c_' + n]; });
  m.arriva = (i, u) => { const n = m.cose[i]; n.visible = u > .001; const k = u <= 0 ? 1e-3 : u >= 1 ? 1 : 1 + Math.pow(2, -9 * u) * Math.sin((u * 9 - .75) * 2.0944); n.scale.set(1 + (1 - k) * .3, Math.max(1e-3, k), 1 + (1 - k) * .3); }; for (let i = 0; i < m.cose.length; i++) m.arriva(i, o.piena ? 1 : 0); return m;
}

// ------------------------------------------------------------------ teatro
/** Sipario rosso con mantovana. m.apri(u) 0 chiuso, 1 aperto; le pieghe si stringono e oscillano. */
export function sipario(o = {}) {
  const m = new Modello('sipario'), W = o.w || 4.2, H = o.h || 4.6, c = o.colore || 'rosso'; m.u = 0; m.t0 = 0;
  const f = s => t => telo((a, v) => { const w = W / 2 * (1 - .8 * m.u) + .06, x = s * (W / 2 + .05 - a * w), n = 8.5, amp = .055 + .075 * m.u, q = a * n * 6.2832 + .5 * Math.sin(v * 2 + s), dond = .05 * Math.sin(t * 3.1 + a * 3 + s) * v * (.3 + m.u * (1 - m.u) * 4); return [x + dond - s * m.u * .16 * Math.sin(v * Math.PI) * a, H * (1 - v), amp * Math.sin(q) + .02 * v]; }, 58, 7);
  for (const s of [1, -1]) m.p('telo' + s, c, f(s)(0), { vivo: f(s), alfa: .96, lucido: .35 });
  const n = 7, g = []; for (let i = 0; i < n; i++) { const x0 = -W / 2 - .15 + i * (W + .3) / n, w = (W + .3) / n; g.push(telo((a, v) => { const h = .3 + .3 * Math.sin(Math.PI * a); return [x0 + a * w, H + .1 - h * v, .16 + .05 * Math.sin(Math.PI * a) * v + .012 * Math.sin(a * 25)]; }, 12, 4)); } m.p('mantovana', c, unisci(g), { alfa: 1, scuro: true }).p('frangia', 'bianco', unisci(Array.from({ length: n }, (_, i) => { const x0 = -W / 2 - .15 + i * (W + .3) / n, w = (W + .3) / n; return tubo(Array.from({ length: 7 }, (_, k) => [x0 + k / 6 * w, H + .1 - (.3 + .3 * Math.sin(Math.PI * k / 6)), .215]), .022, 14, 6); })));
  m.apri = u => { m.u = u; }; return m;
}
/** Luci di ribalta: conchiglie in fila sul bordo del palco (lungo x). */
export function ribalta(o = {}) {
  const m = new Modello('ribalta'), W = o.w || 3.6, n = o.n || 7; m.p('bordo', 'rosso', boxR(W + .5, .16, .3, .03), { y: -.16 }); for (let i = 0; i < n; i++) { const x = (i + .5 - n / 2) * W / n; m.p('conchiglie', 'verde', cupola(.12, .13, 18).rotateX(.35), { x, z: .02 }).p('lumi', 'bianco', sfera(.06, 14), { x, z: -.07, y: .04, luce: 1, ombra: false }); } return m;
}
/** Una stanza della casa delle bambole: tre pareti e un solaio, aperta davanti. */
export function stanzetta(o = {}) {
  const m = new Modello('stanzetta'), w = o.w || 2.2, h = o.h || 1.45, d = o.d || 1.1, c = o.colore || 'verde'; m.p('solaio', 'bianco', boxR(w + .14, .1, d + .1, .02), { y: -.1, z: -d / 2 }).p('fondo', c, box(w, h, .06), { z: -d, alfa: .8 }).p('fianchi', c, unisci([-1, 1].map(s => box(.07, h, d).translate(s * w / 2, 0, -d / 2))), { alfa: .8 }).p('cornice', 'bianco', estrudi(rett(-w / 2 - .07, 0, w + .14, h), .07, [rett(-w / 2, .001, w, h - .06)]), { z: 0 }); return m;
}

// ------------------------------------------------------------------ strada
/** Finestra viva: persiane che si aprono e luce che si accende. m.accendi(u) 0 buia e chiusa, 1 accesa e aperta. Dietro c'e' posto per una persona (davanzale a y 0). */
export function finestraViva(o = {}) {
  const m = new Modello('finestraV'), w = o.w || .92, h = o.h || 1.3, c = o.infissi || 'verde'; m.nodo('on'); m.nodo('off'); m.p('stanza', 'bianco', box(w + .02, h + .02, .04), { z: -.62, luce: .9, su: 'on', ombra: false }).p('buio', 'blu', box(w, h, .04), { z: -.12, su: 'off', scuro: true, lucido: 0 });
  m.p('telaio', 'bianco', estrudi(rett(-w / 2 - .07, -.07, w + .14, h + .14), .14, [rett(-w / 2, 0, w, h)])).p('davanzale', 'bianco', boxR(w + .34, .08, .28, .02), { y: -.12, z: .1 });
  for (const s of [-1, 1]) { m.nodo('pers' + s, { x: s * w / 2, z: .09 }); m.p('persiane', c, box(w / 2 - .01, h, .045).translate(-s * w / 4, 0, 0), { su: 'pers' + s, motivo: 'righeO', passo: .16 }); }
  m.accendi = u => { m.nodi.on.visible = u > .25; m.nodi.off.visible = u <= .25; const k = u <= 0 ? 0 : u >= 1 ? 1 : 1 + Math.pow(2, -8 * u) * Math.sin((u * 8 - .75) * 2.0944); for (const s of [-1, 1]) m.nodi['pers' + s].rotation.y = s * k * 2.75; }; m.accendi(0); return m;
}
/** Facciata con buchi per finestre vive e porta. fin = [[x, y], ...] (y = davanzale), porta = {x, w, h}. fodera = parete scura dietro al muro: chi sta in casa non si vede attraverso. */
export function facciata(o = {}) {
  const m = new Modello('facciata'), w = o.w || 4, h = o.h || 6.4, c = o.muro || 'bianco', b = (o.fin || []).map(([x, y, a = .92, l = 1.3]) => rett(x - a / 2, y, a, l)); if (o.porta) b.push(rett(o.porta.x - (o.porta.w || 1) / 2, -.2, o.porta.w || 1, (o.porta.h || 2.2) + .2)); m.p('muro', c, estrudi(rett(-w / 2, -.3, w, h + .3), .24, b), { alfa: o.alfa ?? .72, luce: .1 }).p('cornicione', 'bianco', boxR(w + .2, .16, .5, .03), { y: h, z: .08 }).p('marcapiano', o.fascia || 'bianco', box(w + .04, .08, .3), { y: o.piano || 2.75 }).p('tetto', o.coperto || 'rosso', facce([[-w / 2 - .15, 0, .5], [w / 2 + .15, 0, .5], [w / 2 + .15, .7, -1.4], [-w / 2 - .15, .7, -1.4]], [[0, 1, 2, 3], [3, 2, 1, 0]]), { y: h + .16, motivo: 'tegole', passo: .28 }); if (o.fodera) m.p('fodera', 'blu', estrudi(rett(-w / 2, -.3, w, h + .3), .02, b), { z: -.15, scuro: true, alfa: 1, lucido: 0, ombra: false }); return m;
}
/** Balcone: soletta, ringhiera, gerani. Piano a y 0, si affaccia verso +z. */
export function balcone(o = {}) {
  const m = new Modello('balcone'), w = o.w || 1.9, d = o.d || .75, c = o.colore || 'verde', g = [], n = Math.round(w / .15); m.p('soletta', 'bianco', boxR(w, .13, d, .03), { y: -.13, z: d / 2 }).p('mensole', 'bianco', unisci([-1, 1].map(s => estrudi(poli([[0, 0], [.55, 0], [0, -.42]]), .12).rotateY(-Math.PI / 2).translate(s * (w / 2 - .25), -.13, 0)))); for (let i = 0; i <= n; i++) g.push(cil(.014, .014, .92, 6).translate(-w / 2 + .05 + i * (w - .1) / n, 0, d - .06)); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) g.push(cil(.014, .014, .92, 6).translate(s * (w / 2 - .05), 0, .08 + i * (d - .2) / 3)); g.push(boxR(w, .05, .06, .015).translate(0, .92, d - .06), boxR(.05, .05, d, .015).translate(-w / 2 + .05, .92, d / 2), boxR(.05, .05, d, .015).translate(w / 2 - .05, .92, d / 2)); m.p('ringhiera', c, unisci(g));
  const r = caso(o.seme || 4); for (const s of o.vasi || [-1, 1]) { const x = s * (w / 2 - .42); m.p('cassette', 'rosso', boxR(.66, .17, .17, .03), { x, y: .60, z: d + .04 }); for (let i = 0; i < 5; i++) { m.p('foglie', 'verde', ell(.095, .08, .09, 10), { x: x + (i - 2) * .14, y: .82 + .03 * r(), z: d + .05 }); if (r() < .75) m.p('gerani', i % 2 ? 'bianco' : 'rosso', sfera(.05, 10), { x: x + (i - 2) * .14, y: .92 + .04 * r(), z: d + .09 }); } } return m;
}
/** La casa delle bambole del teatro: tre stanze una sopra l'altra (tavola, porta, strada) sotto un tetto rosso. m.lumi = dove mettere le luci; m.abita(i, persona, {x, z, ry}) ci mette qualcuno; m.muovi(t, [u, u, u]) = quanto e' accesa ogni stanza. */
export function treAtti(o = {}) {
  const m = new Modello('treAtti'), h = 1.0, P = h + .1, C = ['verde', 'bianco', 'rosso']; m.lumi = []; m.abitanti = [];
  for (let i = 0; i < 3; i++) { const y = (2 - i) * P, s = stanzetta({ w: 1.95, h, d: .9, colore: C[i] }); s.separato = true; m.metti(s, { y }); m.lumi.push([0, y + h * .8, .12]); m.nodo('s' + i, { y, z: -.45 }); }
  const te = new Modello('tetto'); te.separato = true; m.metti(te, { y: 3 * P - .1 }); te.p('solaio', 'bianco', boxR(2.09, .08, 1.0, .02), { z: -.45 }).p('falde', 'rosso', estrudi(poli([[-1.2, 0], [1.2, 0], [0, .52]]), .98), { y: .08, z: -.45, motivo: 'righeO', passo: .13 }).p('occhio', 'bianco', toro(.12, .025, 6.2832, 24), { y: .27, z: .05 }).p('lume', 'bianco', cil(.11, .11, .01, 20).rotateX(Math.PI / 2), { y: .27, z: .045, luce: .9, ombra: false });
  const tv = new Modello('mini0'); tv.separato = true; m.metti(tv, { su: 's0', z: .16 }); tv.p('tovaglia', 'bianco', boxR(.92, .045, .36, .02), { y: .33, motivo: 'scacchi', passo: .1, colore2: 'rosso' }).p('falda', 'bianco', box(.92, .13, .01), { y: .22, z: .18, motivo: 'scacchi', passo: .1, colore2: 'rosso' }).p('gambe', 'verde', unisci([-.38, .38].map(x => cil(.025, .025, .33, 8).translate(x, 0, 0)))); tv.metti(fiasco(), { x: .1, y: .375, z: -.04, s: .1 }); tv.metti(moka(), { x: -.14, y: .375, z: -.02, s: .085 }); tv.metti(tazzina(), { x: -.32, y: .375, z: .06, s: .06 }); tv.metti(tazzina(), { x: .32, y: .375, z: .06, s: .06 });
  const po = new Modello('mini1'); po.separato = true; m.metti(po, { su: 's1', z: -.36 }); po.nodo('b', { x: -.2 }); po.p('telaio', 'verde', estrudi(rett(-.26, -.06, .52, .93), .05, [rett(-.2, -.04, .4, .85)])).p('cielo', 'azzurro', box(.4, .81, .01), { z: -.03, luce: .9, ombra: false }).p('anta', 'azzurro', box(.39, .8, .03).translate(.2, 0, 0), { su: 'b', scuro: true }).p('pomo', 'bianco', sfera(.025, 10).translate(.34, .38, .03), { su: 'b' });
  const la = new Modello('mini2'); la.separato = true; m.metti(la, { su: 's2' }); la.p('palo', 'verde', unisci([cil(.05, .03, .06, 10), cil(.016, .014, .66, 8), sfera(.026, 10).translate(0, .67, 0)]), { x: -.76, z: .1 }).p('globo', 'bianco', sfera(.075, 18), { x: -.76, y: .75, z: .1, luce: 1, ombra: false }).p('casetta', 'bianco', box(.52, .56, .3), { x: .62, z: -.18 }).p('tettino', 'verde', facce([[-.31, 0, .2], [.31, 0, .2], [.31, 0, -.2], [-.31, 0, -.2], [-.31, .2, 0], [.31, .2, 0]], [[0, 1, 5, 4], [2, 3, 4, 5], [0, 4, 3], [1, 2, 5]]), { x: .62, y: .56, z: -.18 }).p('portina', 'azzurro', box(.15, .32, .02), { x: .62, z: -.02, luce: .4 }).p('lunetta', 'bianco', sfera(.08, 16), { x: .1, y: .8, z: -.36, luce: 1, ombra: false });
  m.abita = (i, c, q = {}) => { c.separato = true; m.metti(c, { su: 's' + i, x: q.x || 0, z: q.z || 0, ry: q.ry || 0, s: q.s || .43 }); m.abitanti.push([i, c, q]); return c; };
  m.muovi = (t, L) => { po.nodi.b.rotation.y = -1.9 * clamp(L[1] * 1.2); for (const [i, c, q] of m.abitanti) c.posa(q.posa(t + (q.f || 0), c, L[i])); }; return m;
}
/** La strada degli "arrivederci": la casa della nonna (z -2.6, guarda +z, col balcone) e, di fronte, la casa di lei (z 2.6, guarda -z, con la porta azzurra). m.nonna e m.lei si possono nascondere quando la camera sta da quella parte. m.finestre = finestre vive della casa di lei. */
export function strada(o = {}) {
  const m = new Modello('strada'), Z = o.z || 2.6; m.p('selciato', 'blu', box(26, .02, 2 * Z + 9), { y: -.02, motivo: 'selciato', passo: .5, lucido: .35 }).p('marciapiede', 'bianco', unisci([-1, 1].map(s => box(26, .1, .7).translate(0, 0, s * (Z - .35)))), { alfa: .8 });
  // casa della nonna: rossa, balcone al primo piano
  const A = m.nonna = new Modello('casaNonna'); A.separato = true; m.metti(A, { z: -Z }); const fa = facciata({ w: 6.4, h: 7.2, muro: 'rosso', alfa: .85, fin: [[0, 3.05, 1.1, 2.15], [-2.1, 3.7], [2.1, 3.7], [-2.1, .95], [2.1, .95]], porta: { x: 0, w: 1.05, h: 2.2 }, coperto: 'verde' }); fa.separato = true; A.metti(fa, { z: -.12 }); A.p('stanza', 'bianco', box(1.12, 2.2, .04), { y: 3.05, z: -.9, luce: .95, ombra: false });
  const pN = porta({ colore: 'verde' }); pN.separato = true; A.metti(pN, { z: -.05 }); m.balcone = balcone({ w: 2.3, d: .85 }); m.balcone.separato = true; A.metti(m.balcone, { y: 3.05 }); m.finNonna = [[-2.1, 3.7], [2.1, 3.7], [-2.1, .95], [2.1, .95]].map(([x, y], i) => { const f = finestraViva({ infissi: 'verde' }); f.separato = true; A.metti(f, { x, y, z: 0 }); f.accendi(i === 1 || i === 2 ? 1 : 0); return f; });
  // casa di lei: bianca, porta azzurra, tre finestre sopra e due sotto
  const B = m.lei = new Modello('casaLei'); B.separato = true; m.metti(B, { z: Z, ry: Math.PI }); m.posti = [[-1.28, 3.35, .84, 1.25], [0, 3.35, .84, 1.25], [1.28, 3.35, .84, 1.25], [-1.42, 1.0, .84, 1.2], [1.42, 1.0, .84, 1.2]]; const fb = facciata({ w: 5.2, h: 5.9, muro: 'bianco', alfa: .8, fodera: true, fin: m.posti, porta: { x: 0, w: 1.0, h: 2.15 }, coperto: 'rosso', fascia: 'azzurro', piano: 2.78 }); fb.separato = true; B.metti(fb, { z: -.12 });
  m.porta = porta({ colore: 'azzurro', w: 1.0, h: 2.15 }); m.porta.separato = true; B.metti(m.porta, { z: -.04 }); B.p('dentro', 'bianco', box(1.1, 2.3, .04), { z: -.9, luce: .8, ombra: false }).p('zerbino', 'verde', boxR(.9, .03, .5, .01), { y: .1, z: .42 }).p('gradino', 'bianco', boxR(1.3, .12, .55, .02), { y: 0, z: .3 });
  m.finestre = m.posti.map(([x, y, w, h], i) => { const f = finestraViva({ w, h, infissi: i % 2 ? 'rosso' : 'verde' }); f.separato = true; B.metti(f, { x, y, z: 0 }); return f; });
  // case ai lati, solo sagome con qualche luce
  for (const [x, z, w, h, c, ry] of [[-6.4, -Z - .2, 5.4, 6.2, 'verde', 0], [6.3, -Z - .1, 5.2, 7.8, 'bianco', 0], [-5.8, Z + .1, 5.6, 7.4, 'rosso', Math.PI], [5.9, Z + .2, 5.4, 6.6, 'verde', Math.PI]]) { const q = new Modello('quinta'); q.separato = true; m.metti(q, { x, z, ry }); q.p('muro', c, box(w, h, .3), { alfa: .7, scuro: true }).p('finestre', 'bianco', unisci([[-1.3, 1.1], [1.3, 1.1], [-1.3, 3.8], [1.3, 3.8]].filter((_, i) => (i + Math.round(x)) % 3).map(([a, b]) => box(.8, 1.15, .02).translate(a, b, .16))), { luce: .75, ombra: false }).p('cornicione', 'bianco', box(w + .2, .16, .5), { y: h }); }
  return m;
}
