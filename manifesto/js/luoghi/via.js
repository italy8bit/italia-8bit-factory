// La via di un borgo o di una citta', diversa per ogni regione: {"luogo": "via", "set": {"regione": "napoli"}}. Case vere della regione sui due lati, in fondo quello che c'e' davvero li' (mare, vulcano, torri, monti).
// set: regione (liguria toscana roma napoli puglia sicilia sardegna alpi milano bologna amalfi matera marche venezia) | seme (cambia case e botteghe) | botteghe: false | festa: true (luminarie e bandierine)
import * as E from '/js/elementi/tutti.js';
import { fuori } from './_fuori.js';
const X = (n, chi = 'uomo', epoca = 'oggi') => ({ n, epoca, chi });
const R = {
  liguria: { terra: 'selciato', largo: 2.15, lampi: 'parete', bot: [['panificio', null, 'gelateria', null], [null, 'pescheria', null, 'caffe']], fondo: 'mare', gente: [X(284), X(271, 'donna')] },
  toscana: { terra: 'selciato', largo: 2.8, lampi: 'parete', bot: [['enoteca', null, null], [null, 'salumeria', null]], fondo: 'colline', gente: ['priamo', 'teresa'] },
  roma: { terra: 'sampietrini', largo: 2.9, lampi: 'parete', bot: [[null, 'trattoria', null], ['gelateria', null, 'antiquario']], fondo: 'cupola', gente: ['nando', 'bruna'] },
  napoli: { terra: 'basolato', largo: 2.2, lampi: 'parete', bot: [['pizzeria', null, 'pescheria'], [null, 'frutta', null]], fondo: 'vesuvio', gente: ['ciro', 'carmela'] },
  puglia: { terra: 'marmo', largo: 2.6, lampi: 'parete', bot: [['panificio', null, null, null], [null, null, 'gelateria', null]], fondo: 'trulli', gente: ['tonio', 'assunta'] },
  sicilia: { terra: 'basolato', largo: 2.8, lampi: 'classico', bot: [['caffe', null, null], [null, 'gelateria', null]], fondo: 'etna', gente: ['agata', 'pina'] },
  sardegna: { terra: 'selciato', largo: 2.8, lampi: 'parete', bot: [[null, 'panificio', null], ['gioielleria', null, null]], fondo: 'mareSardo', gente: ['efisio', X(275, 'donna')] },
  alpi: { terra: 'selciato', largo: 3.2, lampi: 'pastorale', bot: [['panificio', null, null], [null, 'salumeria', null]], fondo: 'monti', gente: ['bepi', 'nives'] },
  milano: { terra: 'sampietrini', largo: 3.1, lampi: 'led', bot: [['caffe', 'libreria', null], ['sartoria', null, 'ottico']], fondo: 'torri', gente: ['marisa', 'ambrogio'] },
  bologna: { terra: 'cotto', largo: 3.0, lampi: 'sospeso', bot: [['salumeria', null, null], [null, 'libreria', null]], fondo: 'dueTorri', gente: ['osvaldo', 'samira'] },
  amalfi: { terra: 'cotto', largo: 2.6, casa: { con: [['bouganville', 1], ['bouganville', -1]] }, lampi: 'parete', bot: null, fondo: 'mareAlto', gente: ['loredana', X(278)] },
  matera: { terra: 'selciato', largo: 2.7, come: 'puglia', casa: { motivo: 'mattoni', passo: .55, colore2: 'azzurro', infissi: 'verde', con: ['scalaEsterna'] }, lampi: 'gas', bot: null, fondo: 'sassi', gente: ['rocco', X(279, 'donna')] },
  marche: { terra: 'cotto', largo: 2.7, lampi: 'parete', bot: [['calzolaio', null, null], [null, 'enoteca', null]], fondo: 'colline', gente: [X(285), 'rosa'] },
  venezia: { terra: 'selciato', largo: 2.2, lampi: 'veneziano', bot: [['antiquario', null], [null, 'enoteca']], fondo: 'campanile', gente: [X(286), X(281, 'donna')] },
};
export const REGIONI_VIA = Object.keys(R);
export function luogo(p, o = {}, z = {}) {
  const reg = o.regione || 'toscana', C = R[reg]; if (!C) throw new Error(`regione sconosciuta: ${reg}. Ci sono: ${REGIONI_VIA.join(', ')}`);
  const S = fuori(p, z, { nome: 'via', terra: C.terra, luce: 'mattina', centro: [0, 1, -1], ampiezza: 8.5, nuvole: 4, uccelli: { che: ['liguria', 'sardegna', 'amalfi', 'venezia'].includes(reg) ? 'gabbiano' : 'rondine', n: 4, y: 8.5, z: -16 } }), L = C.largo, se = o.seme || 4, acc = S.notte ? .65 : S.sera ? .4 : .06;
  // ---- le due file di case
  const fila = (lato, bot, k) => { const v = E.via({ n: 4, regione: C.come || reg, seme: se + k, botteghe: o.botteghe === false ? null : bot, mosse: false, casa: { accese: acc, ...(C.casa || {}) } }); p.metti(v, { x: lato * L, z: 4.6 - v.w / 2, ry: -lato * Math.PI / 2 }); v.separato = true; if (v.muovi) S.vive.push(v); return v; }, A = fila(-1, C.bot && C.bot[0], 1), B = fila(1, C.bot && C.bot[1], 2);
  // ---- in fondo alla via
  const F = { m: (mo, x, zz, k = {}) => p.metti(mo, { x, z: zz, ...k }), zF: Math.max(4.6 - A.w, 4.6 - B.w) };
  const FONDI = {
    mare: () => { S.vivo(p.metti(E.mare({ sole: 0 }), { y: -1.6, z: -20 })); F.m(E.barca({}), 1.6, -34, { ry: .6, s: 1.8, y: -1.4 }); S.arredo('muretto', {}, 0, F.zF - 1.2, 0, 0, 2.2); F.m(E.isola({ seme: 3 }), -9, -70, { s: 2.2, y: -1.8 }); },
    mareSardo: () => { FONDI.mare(); F.m(E.nuraghe({}), -7.5, -30, { s: .8 }); },
    mareAlto: () => { S.vivo(p.metti(E.mare({ sole: 0 }), { y: -7, z: -22 })); F.m(E.paesino({ regione: 'amalfi', seme: 5, n: 26, h: 12, w: 20 }), 11, -40, { y: -6 }); S.arredo('muretto', {}, 0, F.zF - .8, 0, 0, 2.2); F.m(E.arancio({}), -1.7, F.zF + .6, { s: .9 }); },
    colline: () => { for (const [x, zz, w, h, f] of [[-9, -52, 20, 7, 0], [8, -56, 24, 8.5, 1.1], [0, -44, 16, 4, 0]]) F.m(E.collina({ w, h, d: 10, filari: f }), x, zz, { y: -1 }); F.m(E.paesino({ regione: reg === 'marche' ? 'marche' : 'toscana', seme: 9, n: 24, h: 6, w: 16, cima: 'torri' }), 3.5, -46, { y: 3.4, s: .7 }); for (const [x, zz, s] of [[-2.6, -21, 1.1], [2.8, -23, 1.3], [-1.6, -30, 1]]) F.m(E.cipresso({}), x, zz, { s }); },
    cupola: () => { F.m(E.chiesa({ muro: 'bianco' }), 0, -19, { s: 1.05 }); F.m(E.pino({}), -5.6, -23, { s: 1.5 }); F.m(E.pino({}), 6.4, -25, { s: 1.6 }); S.arredo('obelisco', {}, 0, -11.5, 45, 0, .9); },
    vesuvio: () => { F.m(E.vesuvio({}), 0, -80, { s: 1.05, y: -2 }); S.vivo(F.m(E.fumata({ h: 7, r: .8, vento: .8 }), 0, -80, { y: 13 })); for (const [i, y] of [[0, 6.2], [1, 8.3], [2, 7.2]].entries()) F.m(E.panni({ l: 2 * L - .1, capi: [['maglia', ['rosso', 'azzurro', 'verde'][i]], ['telo', 'bianco'], ['calzoni', ['verde', 'rosso', 'azzurro'][i]]] }), 0, [-1.5, -4.6, -8.4][i], { y: y[1] - 1.6 }); },
    etna: () => { F.m(E.chiesa({ muro: 'bianco' }), 0, -18, { s: 1.05 }); F.m(E.vesuvio({}), -13, -92, { s: 1.35, y: -2 }); S.vivo(F.m(E.fumata({ h: 10, r: 1.1, vento: 1 }), -13, -92, { y: 18 })); F.m(E.albero({ tipo: 'palma' }), 5.6, -15.5, { s: 1.1 }); S.piu(E.carrettoSiciliano({}), 1.35, -3.4, -118, 0, .95); },
    trulli: () => { for (const [x, zz, s] of [[-3.2, -17, 1.1], [1.4, -19, 1.25], [5.4, -17.6, 1.05], [-6.8, -20, 1.2]]) F.m(E.trullo({}), x, zz, { s }); for (const [x, zz] of [[-1.0, -14.6], [3.6, -15]]) F.m(E.ulivo({}), x, zz, { s: .9 }); },
    monti: () => { for (const [x, zz, s] of [[-17, -88, 2.0], [4, -96, 2.6], [20, -86, 1.9]]) F.m(E.montagna({}), x, zz, { s }); F.m(E.collina({ w: 26, h: 6, d: 10 }), 6, -50, { y: -1 }); for (const [x, zz, s] of [[-2.8, -20, 1.3], [2.9, -22, 1.5], [-.4, -27, 1.2], [5.4, -26, 1.6]]) F.m(E.abete({}), x, zz, { s }); F.m(E.campanile({}), 3.2, -30, { s: 1 }); },
    torri: () => { F.m(E.grattacielo({ forma: 'torre', piani: 18, seme: 2 }), -5.5, -52, {}); F.m(E.grattacielo({ forma: 'vela', piani: 22, seme: 4, colore: 'verde' }), 4.5, -60, {}); F.m(E.grattacielo({ piani: 14, seme: 6 }), 13, -56, {}); const t = E.carrozzaTreno({ tipo: 'tramStorico' }); S.vive.push({ muovi: q => { t.radice.position.x = 16 - ((q * 2.6 + 9) % 34); } }); p.metti(t, { x: 8, z: -18.6 }); p.metti(E.binari({}), { x: 0, z: -18.6 }); F.m(E.albero({ tipo: 'platano' }), -1.4, -23, { s: 1 }); },
    dueTorri: () => { for (const [x, zz, h, r] of [[-1.7, -21, 17, .035], [1.9, -22, 10, -.07]]) { const t = E.edificio({ w: 2.2, d: 2.2, piani: ['p', '-', 'x', '-', 'x', '-'], terra: 3, piano: (h - 3) / 5, muro: 'rosso', motivo: 'mattoni', passo: .3, colore2: 'bianco', cornici: 'bianco', tetto: 'rosso', tipo: 'merli', con: [], marcapiano: false }); p.metti(t, { x, z: zz, rz: r }); } F.m(E.collina({ w: 24, h: 6, d: 10 }), 4, -56, { y: -1 }); },
    sassi: () => { F.m(E.paesino({ regione: 'puglia', seme: 11, n: 46, h: 11, w: 30, colle: 'bianco', alberi: 6 }), 0, -36, { y: -3 }); },
    campanile: () => { F.m(E.campanile({}), 1.2, -24, { s: 1.35 }); F.m(E.ponte({}), 0, F.zF - 4.4, { ry: Math.PI / 2, s: .8 }); S.vivo(p.metti(E.mare({ sole: 0 }), { y: -.5, z: F.zF - 6 })); },
  }; FONDI[C.fondo]();
  // ---- lampioni e cose di strada
  if (['parete'].includes(C.lampi)) { for (const [s, zz, y] of [[-1, 1.4, 3.0], [1, -2.6, 3.1], [-1, -6.8, 3.0]]) S.lampione('parete', s * (L - .02), zz, -s * 90, {}, y); }
  else if (C.lampi === 'sospeso') for (const zz of [-1.2, -7]) S.lampione('sospeso', 0, zz, 0, { largo: 2 * L, y: 5.2 });
  else for (const [s, zz] of [[-1, -1.7], [1, -6.6]]) S.lampione(C.lampi, s * (L - .55), zz, s > 0 ? 180 : 0, {}, 0, C.lampi === 'led' ? .85 : .95);
  const vasi = (s, zz, pianta) => S.arredo('vaso', { pianta }, s * (L - .38), zz, 0, 0, .72); vasi(-1, .1, 'limone'); vasi(1, 1.95, 'geranio'); vasi(1, -4.3, 'limone');
  const sedia = S.piu(E.sedia({ colore: 'verde' }), -L + .52, -1.15, 72), P = { liguria: 'bici', roma: 'scooter', napoli: 'scooter', milano: 'bici', bologna: 'bici', amalfi: 'scooter', sicilia: null }[reg];
  if (P === 'scooter') S.piu(E.scooter({ colore: 'azzurro' }), L - .55, -1.6, -172, 0, .95); else if (P === 'bici') S.piu(E.bici({ colore: 'rosso' }), L - .45, -1.7, 186, 0, .98); else if (P !== null) S.c('cassette', { n: 2, inclina: true }, L - .6, -1.8, -60, 0, .95);
  if (reg === 'napoli') S.arredo('edicolaSacra', {}, L - .45, -4.4, -90, 0, .9); if (reg === 'alpi') S.arredo('fontanella', { colore: 'rosso' }, -L + .8, -4.0, 60);
  if (o.festa) { for (const [i, zz] of [1.0, -2.2, -5.4, -8.6].entries()) { S.arredo('bandierine', { largo: 2 * L, y: 4.6 }, 0, zz); S.lampione('filo', 0, zz - 1.6, 0, { largo: 2 * L, y: 4.2, colori: ['bianco', 'rosso', 'verde'], spento: !S.sera }, 0, 1, { lume: i < 2 ? undefined : false }); } }
  const G = C.gente;
  return S.fine({ segni: { centro: { x: 0, z: .8, gira: 0 }, sinistra: { x: -.48, z: .9, gira: 55 }, destra: { x: .48, z: .9, gira: -55 }, muroS: { x: -L + .45, z: .9, gira: 90 }, muroD: { x: L - .45, z: .2, gira: -90 }, sedia: S.siede(sedia), fondo: { x: 0, z: -9, gira: 0 }, meta: { x: .2, z: -4, gira: 0 } }, vista: { quota: 7 }, limiti: { x: [-L + .15, L - .15], y: [.12, 8], z: [-9, 13] }, notte: { amb: .18, lumi: 4, forzaLumi: 1.9, visi: [[[.2, 1.9, 2.9], .9, 4.2]] },
    vita: [{ nome: 'seduto', chi: G[0], dove: 'sedia', fa: ['fermo', 'racconta', 'umarell', 'chevuoi'], facce: ['scettica', 'contenta', 'furba'] }, { nome: 'passante', chi: G[1], passeggia: [[.7, -2.4], [-.3, -8.5]], passo: .8, sosta: 2, facce: ['neutra', 'contenta'] }, { nome: 'spesa', chi: X(282, 'donna'), passeggia: [[-.6, -9.5], [.8, -4.5]], passo: .7, sosta: 2.4, tiene: [['D', 'spesa']], facce: ['neutra', 'pensa'] }, { nome: 'affacciato', chi: X(283), dove: [L - .62, -5.6, -80], fa: ['conserte', 'saluta', 'orologio'], facce: ['annoiata', 'contenta'] },
      { nome: 'gatto', e: 'micio', o: { manto: { liguria: 'rosso', roma: 'tigrato', napoli: 'nero', venezia: 'bianco' }[reg] || 'smoking' }, dove: [-L + .55, 1.75, 70], anima: 'siede' }, { nome: 'cane', e: 'cane', o: { razza: { alpi: 'maremmano', milano: 'barboncino', toscana: 'segugio' }[reg] || 'meticcio' }, passeggia: [[1.0, -3.2], [-.8, -4.4], [.4, -6.2]], passo: .7, anima: 'cammina' }, { nome: 'passero1', e: 'passero', s: 1.5, passeggia: [[-.4, 2.5], [.1, 2.9], [-.7, 3.0]], passo: .2, anima: 'becca' }, { nome: 'passero2', e: 'passero', s: 1.5, passeggia: [[.7, 2.7], [.3, 3.2], [1.0, 3.1]], passo: .2, anima: 'becca' }] });
}
