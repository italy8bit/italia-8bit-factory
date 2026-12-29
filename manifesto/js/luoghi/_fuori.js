// Il monta-esterni: terra, cielo, nuvole, uccelli e lampioni che di notte si accendono da soli. Un luogo all'aperto dice solo che cosa c'e' e dove (guida in manifesto/LUOGHI.md).
//   const S = fuori(p, z, { nome, terra: 'selciato', luce: 'mattina', centro: [0, .8, 0], ampiezza: 7, nuvole: 5, uccelli: 'rondine' });
//   S.c('sgabello', {}, x, z, gira);  S.piu(E.albero({}), x, z);  S.arredo('fontanella', {}, x, z);  S.lampione('classico', x, z);  S.terra('erba', { x, z, w, d });
//   return S.fine({ segni, prova, vita, luci, ... });
// Misure in metri: x a destra, z verso la camera. Le luci sono sempre alba mattina mezzogiorno pomeriggio tramonto nuvolo notte.
import * as E from '/js/elementi/tutti.js';
import { T, Modello, box, cil, ell, telo, unisci, caso, facce } from '/js/forme.js';
import { giorno, luna, fuoco, visi, lontano, CIELI } from './_base.js';
import { attrezzi } from './_mettere.js';
const sen = Math.sin, cos = Math.cos, G = Math.PI / 180;
/** Il temporale: cielo scuro, luce fredda. Si sceglie con "luce": "temporale" in tutti gli esterni nuovi. */
const TEMPORALE = { cielo: [[-1, 4, 4], [0, 4, 4], [.10, 4, 3], [.28, 4, 2], [.60, 4, 1], [.95, 4, 1]], sole: [-1.6, 3.4, 2.4], col: [.72, .82, 1.05], amb: .40 };
/** I terreni: colore e disegno. */
export const TERRE = {
  selciato: ['bianco', { motivo: 'lastre', passo: .62, colore2: 'azzurro', scuro: true }], sampietrini: ['bianco', { motivo: 'lastre', passo: .27, colore2: 'azzurro', scuro: true }], basolato: ['azzurro', { motivo: 'lastre', passo: .8, colore2: 'bianco', scuro: true }], cotto: ['rosso', { motivo: 'lastre', passo: .42, colore2: 'bianco', scuro: true }], marmo: ['bianco', { motivo: 'lastre', passo: 1.1, colore2: 'azzurro' }],
  asfalto: ['blu', { scuro: true, lucido: .2 }], cemento: ['bianco', { scuro: true }], erba: ['verde', {}], prato: ['verde', {}], terra: ['rosso', { scuro: true }], sabbia: ['bianco', {}], neve: ['bianco', {}], legno: ['rosso', { motivo: 'assi', passo: .24, colore2: 'bianco', scuro: true }], legnochiaro: ['bianco', { motivo: 'assi', passo: .24, colore2: 'rosso', scuro: true }], scacchi: ['bianco', { motivo: 'scacchi', passo: .9, colore2: 'rosso', scuro: true }], campo: ['verde', { motivo: 'righeV', passo: 2.2 }],
};
/** Ciuffi d'erba e fiorellini sparsi: n, W, D (area), fiori = colore o false, x, z = centro, vuoto = [x0, x1, z0, z1] dove non cresce niente. */
export function ciuffi(o = {}) {
  const m = new Modello('ciuffi'), r = caso(o.seme || 3), n = o.n || 90, W = o.w || 14, D = o.d || 12, L = [], F = []; m.separato = true; m.bordo = 0; const vuoti = o.vuoto ? (Array.isArray(o.vuoto[0]) ? o.vuoto : [o.vuoto]) : [];
  for (let i = 0; i < n; i++) { const x = (o.x || 0) + (r() - .5) * W, z = (o.z || 0) + (r() - .5) * D; if (vuoti.some(v => x > v[0] && x < v[1] && z > v[2] && z < v[3])) continue; const h = (o.h || .11) * (.7 + .7 * r()), a = r() * 3; L.push(facce([[-.06, 0, 0], [.06, 0, 0], [-.075, h * .8, .02], [-.02, h * .35, 0], [0, h, 0], [.02, h * .35, 0], [.08, h * .75, -.02]], [[0, 3, 2], [0, 1, 4], [1, 6, 5], [2, 3, 0], [4, 1, 0], [5, 6, 1]]).rotateY(a).translate(x, .002, z)); if (o.fiori !== false && r() < .28) F.push(ell(.028, .016, .028, 7).translate(x + .09, .05, z + .05)); }
  if (L.length) m.p('erbetta', o.colore || 'verde', unisci(L), { alfa: 1, scuro: true, ombra: false }); if (F.length) m.p('fiorellini', o.fiori && o.fiori !== true ? o.fiori : 'bianco', unisci(F), { alfa: 1, ombra: false, luce: .2 }); return m;
}
/** Trattini sparsi per terra (onde della sabbia, luccichii dell'acqua, crepe): n, x, z, w, d = area, l = lunghezza, colore, vuoto come in ciuffi, onda = quanto e' curvo, vivo = true (si muovono piano, per l'acqua). */
export function trattini(o = {}) {
  const m = new Modello('trattini'), r = caso(o.seme || 5), W = o.w || 14, D = o.d || 10, l = o.l || .5, on = o.onda ?? .05, P = []; m.separato = true; m.bordo = 0; const vuoti = o.vuoto ? (Array.isArray(o.vuoto[0]) ? o.vuoto : [o.vuoto]) : [];
  for (let i = 0; i < (o.n || 40); i++) { const x = (o.x || 0) + (r() - .5) * W, z = (o.z || 0) + (r() - .5) * D, k = .5 + r(); if (!vuoti.some(v => x > v[0] && x < v[1] && z > v[2] && z < v[3])) P.push([x, z, l * k, r() * 6]); }
  const fa = t => unisci(P.map(([x, z, L, f]) => { const s = o.vivo ? .55 + .45 * sen(t * 1.3 + f) : 1, dx = o.vivo ? .12 * sen(t * .7 + f) : 0; return telo((u, v) => [x + dx + (u - .5) * L * s, .004, z + on * sen(u * 3.14) + (v - .5) * (o.alto || .035) * sen(.3 + u * 2.55)], 6, 1); }));
  if (P.length) m.p('trattini', o.colore || 'bianco', fa(0), { ombra: false, luce: o.luce ?? .3, scuro: !!o.scuro, ...(o.vivo ? { vivo: fa } : {}) }); return m;
}
export function fuori(p, z = {}, q = {}) {
  const casa = q.luce || 'mattina', ora = [].concat((z && z.luce) || casa).flat().find(x => typeof x === 'string') || casa, notte = ora === 'notte' || !!(q.notti || {})[ora], cielo = ora === 'temporale' ? TEMPORALE : CIELI[ora] || CIELI[(q.notti || {})[ora]] || (notte ? null : CIELI[casa] || CIELI.mattina), m = new Modello(q.nome || 'fuori'); m.separato = true; p.metti(m); p.stelle(q.stelle ?? 150);
  const S = { m, p, E, ora, notte, sera: notte || ora === 'tramonto' || ora === 'alba', mobili: [], lumi: [], vive: [], pezzi: {}, punti: {}, lontani: [] }, registra = attrezzi(p, S, m); let strato = 0;
  // ---------------------------------------------------------------- terra
  /** Un pezzo di terreno: S.terra('erba', { x, z, w, d, y, gira, tonda }). Quelli messi dopo stanno sopra. */
  S.terra = (tipo, o = {}) => { const T0 = TERRE[tipo]; if (!T0) throw new Error(`terreno sconosciuto: ${tipo}. Ci sono: ${Object.keys(TERRE).join(', ')}`); const x = new Modello('terra'); x.bordo = o.bordo ? 1 : 0; x.separato = true; x.glow = 0; const h = o.alto || .02, y = o.y ?? (strato++ * .006); x.p('terra', o.colore || T0[0], o.tonda ? cil(1, 1, h, 48).scale((o.w || 4) / 2, 1, (o.d || o.w || 4) / 2) : box(o.w || 60, h, o.d || 60), { y: y - h, alfa: 1, lucido: .1, ...T0[1], ...(o.passo ? { passo: o.passo } : {}), ...(o.scuro !== undefined ? { scuro: o.scuro } : {}) }); p.metti(x, { x: o.x || 0, z: o.z || 0, ry: (o.gira || 0) * G }); if (tipo === 'prato' && o.ciuffi !== 0) p.metti(ciuffi({ n: o.ciuffi || 90, x: o.x || 0, z: Math.min(2, o.z || 0), w: Math.min(16, o.w || 16), d: Math.min(12, o.d || 12), ...(o.erba || {}) }), { y }); return x; };
  for (const t of [].concat(q.terra === false ? [] : q.terra || 'selciato')) typeof t === 'string' ? S.terra(t, { z: -10 }) : S.terra(t.tipo, { ...(t.w ? {} : { z: -10 }), ...t });
  // ---------------------------------------------------------------- mettere le cose
  /** Una cosa gia' messa con p.metti che va mossa a ogni fotogramma (se si sa muovere). */
  S.vivo = x => { if (x.muovi) S.vive.push(x); return x; };
  /** Un arredo di strada (E.ARREDI): S.arredo('fontanella', {}, x, z, gira, y, s). */
  S.arredo = (tipo, o = {}, x = 0, zz = 0, gira = 0, y = 0, s = 1, k = {}) => S.piu(E.arredo({ tipo, ...o }), x, zz, gira, y, s, k);
  /** Un lampione (E.LAMPIONI): di giorno e' spento, di notte fa luce da solo. */
  S.lampione = (tipo, x = 0, zz = 0, gira = 0, o = {}, y = 0, s = 1, k = {}) => S.piu(E.lampioneVia({ tipo, spento: !S.sera, ...o }), x, zz, gira, y, s, { ...k, lume: S.sera ? k.lume : false });
  /** Il vulcano col pennacchio alla quota giusta: o.fumo = altezza del fumo (0 = spento), o.erutta = lava, o.r = quanto e' largo il fumo. */
  S.vulcano = (x, zz, y = 0, s = 1, o = {}) => { const v = p.metti(E.vesuvio({}), { x, z: zz, y, s }), Y = y + s * 5.3; if (o.fumo !== 0) S.vivo(p.metti(E.fumata({ h: o.fumo || 5 * s, r: o.r || .42 * s, vento: .8, n: o.n || 14 }), { x, z: zz, y: Y })); if (o.erutta) S.vivo(p.metti(E.eruzione({ s: 1.5 * s }), { x, z: zz, y: Y })); return v; };
  /** Un monumento illuminato dal basso di notte: S.faro([x, y, z] di dove sta il faro, [x, y, z] di cosa guarda, forza). */
  S.faro = (pos, guarda, k = 1, apertura = 1.05) => { S.fari = [...(S.fari || []), { pos, guarda, col: [15 * k, 13.4 * k, 10.6 * k], raggio: 34, apertura, morbido: .85, ombra: false }]; };
  /** Una casa con le finestre giuste per l'ora. */
  S.casa = (o = {}, x = 0, zz = 0, gira = 0, y = 0, s = 1, k = {}) => S.piu(o.muovi || o.radice ? o : E.casaRegione({ accese: notte ? .6 : S.sera ? .4 : .08, ...o }), x, zz, gira, y, s, k);
  // ---------------------------------------------------------------- cielo
  const N = q.nuvole === true ? { n: 5 } : typeof q.nuvole === 'number' ? { n: q.nuvole } : q.nuvole; if (N && N.n !== 0) S.vive.push(p.metti(E.nuvole({ largo: 90, alto: 7, fondo: 6, s: 2.2, vento: .5, seme: 4, alfa: notte ? .25 : .8, ...(ora === 'nuvolo' ? { tipo: 'strato' } : {}), ...N }), { x: 0, y: N.y ?? 21, z: N.z ?? -62 }));
  if (q.uccelli) { const U = typeof q.uccelli === 'string' ? { che: q.uccelli } : q.uccelli; if (!notte || U.notte) { if (!E[U.che || 'rondine']) throw new Error(`uccello sconosciuto: ${U.che}`); const u = p.metti(E.stormo({ uccello: U.che === 'gabbiano' ? () => { const g = E.gabbiano(); g.anima = (_c, t) => g.batti(t); return g; } : (U.che || 'rondine') === 'rondine' && !U.vicini ? () => E.uccelloV({ l: Math.abs(U.z ?? 9) > 12 ? .8 : .5 }) : E[U.che || 'rondine'], n: 5, raggio: 1.6, ...U }), { x: U.x || 0, y: U.y ?? 6.5, z: U.z ?? -9, ry: U.gira ?? 1.2 }); S.vive.push({ muovi: t => { u.muovi(t); const a = t * (U.giro || .16) + (U.fase || 0), R = U.largo || 5; u.radice.position.set((U.x || 0) + R * sen(a), (U.y ?? 6.5) + .5 * sen(a * 2), (U.z ?? -9) + R * .4 * cos(a)); u.radice.rotation.y = Math.atan2(R * cos(a), -R * .4 * sen(a)); } }); } }
  if (q.sole !== false && cielo && cielo.disco && cielo.disco[1] > .01) { const s = p.metti(E.sole({ colore: cielo.disco[2] || 'bianco' })); s.bordo = 0; S.lontani.push([s, Array.isArray(q.sole) ? q.sole : cielo.disco[0], cielo.disco[1] * (q.grandeSole || .6)]); }
  if (q.luna !== false && notte) { const l = p.metti(E.luna({})); S.lontani.push([l, Array.isArray(q.luna) ? q.luna : [.30, .52, -1], .055]); }
  // ---------------------------------------------------------------- luci e chiusura
  const C = q.centro || [0, .8, 0], A = q.ampiezza || 7;
  S.fine = (r = {}) => {
    const lumi = (t, n = 3, f = 1) => S.lumi.slice(0, n).map((u, i) => u.fuoco ? fuoco(u.pos, t, { forza: .9 * u.k * f, fase: u.fase, raggio: 5, ombra: i < 2 ? undefined : false }) : { pos: u.pos, col: [2.9, 2.75, 2.5].map(v => v * u.k * f), raggio: 6, ombra: i < 2 });
    const G0 = giorno({ centro: C, ampiezza: A }); if (S.sera && !notte && S.lumi.length) G0[ora] = { ...G0[ora], luci: (l => t => [...l(t), ...lumi(t, 2, .5).map(x => ({ ...x, ombra: false }))])(G0[ora].luci) };
    const buio = (c = {}) => ({ amb: c.amb ?? .15, prima: g => { g.stato.suolo = false; if (c.prima) c.prima(g); }, luci: t => [...(c.luna === false ? [] : [luna({ centro: C, ampiezza: A, forza: c.luna ?? 1.25 })]), ...lumi(t, c.lumi ?? 4, c.forzaLumi || 1), ...(c.visi || [[[-.4, 1.9, 2.9], .9, 4.4]]).map(v => visi(...v)), ...(S.fari || []), ...(c.altre ? c.altre(t) : [])] });
    G0.temporale = { ...G0.nuvolo, amb: TEMPORALE.amb, prima: g => { G0.nuvolo.prima(g); g.stato.cielo = TEMPORALE.cielo; }, luci: () => [{ tipo: 'sole', pos: TEMPORALE.sole, col: TEMPORALE.col, centro: C, ampiezza: A, mappa: 3072 }, { tipo: 'sole', pos: [-.4, 1.2, 3], col: [.40, .42, .48], ombra: false }] };
    const luci = { ...G0, notte: buio(r.notte || {}) }; for (const [n, c] of Object.entries(r.luci || {})) luci[n] = c.luci ? c : buio(c);
    return { nome: q.nome, prova: r.prova || ['sinistra', 'destra'], vista: r.vista || { quota: 5 }, ...r, segni: { centro: { x: 0, z: .8, gira: 0 }, sinistra: { x: -.48, z: .9, gira: 55 }, destra: { x: .48, z: .9, gira: -55 }, ...(r.segni || {}) }, punti: { ...S.punti, ...(r.punti || {}) }, limiti: { x: [-6.5, 6.5], y: [.12, 9], z: [-6, 14], mobili: [...S.mobili, ...(r.mobili || [])], ...(r.limiti || {}) }, modello: { ...S.pezzi, ...(r.modello || {}) }, luci, luce: r.luce || casa,
      muovi: (t, cam) => { p.stato.vetri = 1; for (const x of S.vive) x.muovi(t); if (cam) for (const [s, d, k] of S.lontani) lontano(s, d, k, cam); if (r.muovi) r.muovi(t, cam); } };
  };
  return S;
}
export { giorno, luna, fuoco, visi, lontano };
