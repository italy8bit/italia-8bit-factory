// Il modellatore [PROPOSTA]: teste, nasi e corporature diverse sullo stesso scheletro. Si applica a una persona gia' finita (dopo recita) e deforma tutto insieme:
// viso, capelli, cappello, occhiali, barba e bocca che parla restano al loro posto. persone.js non cambia, quindi i film chiusi restano identici.
//   plasma(m, { testa: 'quadrata', naso: 'patata', corpo: 'panciuto', occhi: 1.1, segni: ['lentiggini'] })
// Le misure della testa: centro y .2, raggi .17 (x) .198 (y) .168 (z), nel nodo "testa".
import { T, cap, ell, sfera, toro, tubo, telo, unisci, cil } from '../forme.js';
import { mix, clamp } from '../palco.js';
import { ANIME } from './persone.js';

const RX = .17, RY = .198, RZ = .168, Y0 = .2, dolce = q => { q = clamp(q); return q * q * (3 - 2 * q); }, campana = (d, r) => Math.exp(-(d * d) / (r * r));
export const sullaPelle = (x, y, k = 0) => [x, Y0 + y, RZ * Math.sqrt(Math.max(.03, 1 - (x / RX) ** 2 - (y / RY) ** 2)) + k];      // punto sul viso: x a sinistra sua, y dal centro della testa

/** Deforma una geometria con f([x, y, z]) -> [x, y, z]; le normali seguono da sole. Stesso numero di vertici a ogni chiamata: va bene anche per i pezzi vivi. */
export function deforma(g, f, e = .0015) {
  g = g.index ? g.toNonIndexed() : g; const P = g.attributes.position, N = g.attributes.normal, n = P.count, A = new Float32Array(n * 3), B = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const v = [P.getX(i), P.getY(i), P.getZ(i)], q = f(v), D = [0, 1, 2].map(k => { const w = v.slice(); w[k] += e; const r = f(w); return [r[0] - q[0], r[1] - q[1], r[2] - q[2]]; }), [a, b, c] = D, X = (s, t) => [s[1] * t[2] - s[2] * t[1], s[2] * t[0] - s[0] * t[2], s[0] * t[1] - s[1] * t[0]], bc = X(b, c), ca = X(c, a), ab = X(a, b), nx = N.getX(i), ny = N.getY(i), nz = N.getZ(i);
    const m = [0, 1, 2].map(k => nx * bc[k] + ny * ca[k] + nz * ab[k]), l = Math.hypot(...m) || 1; A.set(q, i * 3); B.set([m[0] / l, m[1] / l, m[2] / l], i * 3);
  }
  const o = new T.BufferGeometry(); o.setAttribute('position', new T.BufferAttribute(A, 3)); o.setAttribute('normal', new T.BufferAttribute(B, 3)); return o;
}

/** Spezza i triangoli piu' lunghi di k metri: una cravatta piatta segue la pancia invece di tagliarla. */
function fitta(g, k = .05) {
  g = g.index ? g.toNonIndexed() : g; const P = g.attributes.position.array, N = g.attributes.normal.array, A = [], B = [], coda = []; for (let i = 0; i < P.length; i += 9) coda.push([[0, 1, 2].map(j => [P[i + j * 3], P[i + j * 3 + 1], P[i + j * 3 + 2], N[i + j * 3], N[i + j * 3 + 1], N[i + j * 3 + 2]]), 0]);
  while (coda.length) { const [t, n] = coda.pop(), L = [0, 1, 2].map(i => { const a = t[i], b = t[(i + 1) % 3]; return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }), m = Math.max(...L); if (m <= k || n > 7) { for (const v of t) { A.push(v[0], v[1], v[2]); B.push(v[3], v[4], v[5]); } continue; } const i = L.indexOf(m), a = t[i], b = t[(i + 1) % 3], c = t[(i + 2) % 3], h = a.map((v, j) => (v + b[j]) / 2); coda.push([[a, h, c], n + 1], [[h, b, c], n + 1]); }
  const o = new T.BufferGeometry(); o.setAttribute('position', new T.BufferAttribute(new Float32Array(A), 3)); o.setAttribute('normal', new T.BufferAttribute(new Float32Array(B), 3)); return o;
}

// ------------------------------------------------------------------ teste
/** largo alto fondo = scala sui tre assi | fronte, mascella = larghezza in alto e in basso | mento = quanto scende (metri), punta = quanto si stringe | guance = quanto sporgono (metri) | squadro 0..1 = da uovo a scatola */
export const TESTE = {
  base: {},
  tonda: { largo: 1.10, alto: .95, guance: .014, mascella: 1.05 },
  lunga: { largo: .90, alto: 1.13, mento: .016, punta: .3 },
  quadrata: { largo: 1.03, squadro: .55, mascella: 1.12, mento: .006 },
  pera: { largo: 1.02, fronte: .86, mascella: 1.20, guance: .020 },
  cuore: { largo: 1.02, fronte: 1.09, mascella: .92, mento: .012, punta: .75 },
  ovale: { largo: .95, alto: 1.05, mento: .008, punta: .35 },
  triangolo: { largo: 1.0, fronte: 1.13, mascella: .84, mento: .020, punta: .9 },
  larga: { largo: 1.17, alto: .93, mascella: 1.06, guance: .010 },
  scatola: { largo: 1.06, alto: 1.05, squadro: .9, mascella: 1.10, mento: .008 },
  mascellone: { largo: 1.0, fronte: .95, mascella: 1.18, mento: .030, squadro: .35 },
  rugosa: { largo: .94, alto: 1.0, fronte: 1.03, mascella: .93, mento: .012, punta: .45, guance: -.010 },
  paffuta: { largo: 1.12, alto: .97, guance: .028, mascella: 1.10 },
};
function deformaTesta(C) {
  const c = { largo: 1, alto: 1, fondo: 1, fronte: 1, mascella: 1, mento: 0, punta: 0, guance: 0, squadro: 0, ...C };
  return ([x, y, z]) => {
    const u = (y - Y0) / RY, g = clamp(-u, 0, 1.2), s = clamp(u, 0, 1.2), av = dolce(z / .13 + .5), X = Math.abs(x) / RX, mx = Math.max(X, Math.abs(u)), giu = dolce((-u - .15) / .85);
    let kx = c.largo * (1 + (c.mascella - 1) * dolce(g * 1.3) + (c.fronte - 1) * dolce(s * 1.3)), ky = c.alto; kx *= 1 - c.punta * .42 * Math.pow(clamp((-u - .3) / .7), 1.4) * mix(.25, 1, av);
    if (c.squadro && mx > .05) { const r = Math.min(1.34, Math.hypot(X, u) / mx) - 1, q = c.squadro * r * dolce(mx * 1.1) * (mx > 1.15 ? .75 : 1); kx *= 1 + q; ky *= 1 + q * .32; }
    let X2 = x * kx, Y2 = Y0 + (y - Y0) * ky, Z2 = z * c.fondo; Y2 -= c.mento * giu * mix(.15, 1, av); Z2 += c.mento * .35 * giu * av;
    if (c.guance) { const a = campana(Math.abs(x) - .108, .062) * campana(y - .138, .066) * av; X2 += c.guance * a * x / (Math.abs(x) + .012); Z2 += c.guance * .85 * a; }
    return [X2, Y2, Z2];
  };
}

// ------------------------------------------------------------------ nasi (in coordinate della testa, prima della deformazione)
export const NASI = {
  piccolo: () => ell(.021, .026, .03, 14).translate(0, .176, .166),
  bottone: () => ell(.0215, .019, .024, 14).translate(0, .170, .170),
  patata: () => unisci([ell(.034, .029, .033, 16).translate(0, .166, .174), ell(.017, .032, .020, 12).translate(0, .200, .164), ...[-1, 1].map(s => ell(.017, .015, .018, 10).translate(s * .025, .160, .166))]),
  aquilino: () => unisci([tubo([[0, .240, .150], [0, .222, .172], [0, .200, .190], [0, .176, .196], [0, .158, .186]], .0165, 18, 10), sfera(.0165, 10).translate(0, .158, .186), ...[-1, 1].map(s => ell(.014, .011, .016, 10).translate(s * .016, .160, .170))]),
  lungo: () => unisci([cap([0, .222, .158], [0, .168, .212], .0155, .0205, 14), ...[-1, 1].map(s => ell(.014, .012, .017, 10).translate(s * .017, .166, .180))]),
  insu: () => unisci([cap([0, .212, .158], [0, .176, .196], .0125, .0175, 12), ...[-1, 1].map(s => ell(.012, .010, .013, 10).translate(s * .014, .168, .178))]),
  schiacciato: () => unisci([ell(.040, .020, .020, 16).translate(0, .166, .166), ell(.018, .034, .014, 12).translate(0, .196, .162)]),
  dritto: () => unisci([cap([0, .252, .148], [0, .166, .190], .0135, .0180, 12), ...[-1, 1].map(s => ell(.012, .011, .015, 10).translate(s * .015, .164, .176))]),
  largo: () => unisci([ell(.030, .022, .026, 16).translate(0, .166, .170), cap([0, .215, .154], [0, .172, .176], .0125, .0155, 12), ...[-1, 1].map(s => ell(.018, .014, .016, 10).translate(s * .026, .162, .164))]),
};

// ------------------------------------------------------------------ segni del viso
const guanciaX = [.070, .088, .106, .080, .098], guanciaY = [-.050, -.040, -.052, -.066, -.070];
export const SEGNI = {
  lentiggini: (m, c = 'rosso') => m.p('lentiggini', c, unisci([1, -1].flatMap(s => guanciaX.map((x, i) => sfera(.0052, 6).translate(...sullaPelle(s * x, guanciaY[i], -.001))).concat([sfera(.0048, 6).translate(...sullaPelle(s * .016, -.004, .012))]))), { su: 'testa', viso: true, alfa: 1, lucido: 0, ombra: false }),
  rossore: (m, c = 'rosso') => m.p('rossore', c, unisci([1, -1].map(s => telo((u, v) => { const a = u * 6.2832, r = v; return sullaPelle(s * .098 + .034 * r * Math.cos(a) * s, -.054 + .022 * r * Math.sin(a), .0022); }, 18, 3))), { su: 'testa', viso: true, alfa: .55, lucido: 0, ombra: false }),
  neo: m => m.p('neo', 'blu', sfera(.0078, 8).translate(...sullaPelle(.062, -.078, 0)), { su: 'testa', viso: true, alfa: 1, lucido: 0, scuro: true, ombra: false }),
  rughe: (m, c = 'rosso') => m.p('rughe', c, unisci([1, -1].flatMap(s => [tubo([sullaPelle(s * .044, -.046, .001), sullaPelle(s * .066, -.070, .001), sullaPelle(s * .070, -.096, .001)], .0036, 10, 5), tubo([sullaPelle(s * .098, .030, .001), sullaPelle(s * .114, .038, .001)], .0032, 4, 5), tubo([sullaPelle(s * .098, .018, .001), sullaPelle(s * .115, .012, .001)], .0032, 4, 5)]).concat([tubo([sullaPelle(-.045, .135, .001), sullaPelle(0, .140, .001), sullaPelle(.045, .135, .001)], .0032, 10, 5)])), { su: 'testa', viso: true, alfa: 1, lucido: 0, scuro: true, ombra: false }),
  occhiaie: (m, c = 'azzurro') => m.p('occhiaie', c, unisci([1, -1].map(s => tubo([sullaPelle(s * .040, -.012, .002), sullaPelle(s * .062, -.024, .002), sullaPelle(s * .086, -.012, .002)], .0044, 10, 5))), { su: 'testa', viso: true, alfa: .8, lucido: 0, ombra: false }),
  cicatrice: m => m.p('cicatrice', 'rosso', unisci([tubo([sullaPelle(.088, .070, .002), sullaPelle(.094, .020, .002), sullaPelle(.088, -.050, .002)], .0042, 12, 5), ...[.05, .0, -.035].map(y => cap(sullaPelle(.080, y, .002), sullaPelle(.104, y + .004, .002), .0032, .0032, 5))]), { su: 'testa', viso: true, alfa: 1, lucido: 0, scuro: true, ombra: false }),
  /** Ombra della barba non fatta: un velo puntinato sulla mascella. */
  ombra: (m, c = 'blu') => m.p('ombraB', c, telo((u, v) => { const a = -1.25 + 2.5 * u, y = mix(-.062 + .05 * Math.pow(Math.abs(a) / 1.25, 3), -.182, v), r = Math.sqrt(Math.max(.02, 1 - (y / RY) ** 2)); return [(RX * r + .002) * Math.sin(a), Y0 + y, (RZ * r + .002) * Math.cos(a)]; }, 26, 8), { su: 'testa', viso: true, alfa: .30, lucido: 0, ombra: false }),
  rossetto: () => null,
};

// ------------------------------------------------------------------ corporature
/** spalle torace vita fianchi = larghezza a quell'altezza | pancia, petto, sedere = quanto sporgono (metri) | braccia gambe mani piedi capo = scala | muscoli 0..1 | collo = metri in piu' | gobba 0..1, fiero 0..1 = come sta in piedi */
export const FISICI = {
  base: {},
  magro: { spalle: .90, torace: .80, vita: .74, fianchi: .80, braccia: .70, gambe: .72, capo: .98 },
  secco: { spalle: .84, torace: .68, vita: .62, fianchi: .68, braccia: .56, gambe: .58, capo: .97, collo: .035, piedi: 1.12 },
  robusto: { spalle: 1.18, torace: 1.24, vita: 1.30, fianchi: 1.12, braccia: 1.24, gambe: 1.16, pancia: .045, capo: .97 },
  panciuto: { spalle: 1.06, torace: 1.22, vita: 1.52, fianchi: 1.12, braccia: 1.12, gambe: 1.04, pancia: .13 },
  pancione: { spalle: 1.12, torace: 1.44, vita: 1.84, fianchi: 1.22, braccia: 1.24, gambe: 1.14, pancia: .20, capo: 1.02 },
  forzuto: { spalle: 1.42, torace: 1.42, vita: 1.02, fianchi: 1.0, braccia: 1.42, gambe: 1.16, muscoli: 1, mani: 1.18, capo: .88, fiero: .7 },
  atletico: { spalle: 1.16, torace: 1.12, vita: .84, fianchi: .92, braccia: 1.04, gambe: .98, muscoli: .5, capo: .96, fiero: .4 },
  snella: { spalle: .84, torace: .82, vita: .64, fianchi: .90, petto: .016, braccia: .66, gambe: .78, mani: .90, capo: .98 },
  donna: { spalle: .88, torace: .90, vita: .74, fianchi: 1.06, petto: .024, braccia: .74, gambe: .90, mani: .92 },
  morbida: { spalle: .97, torace: 1.12, vita: 1.12, fianchi: 1.40, petto: .044, pancia: .036, braccia: 1.02, gambe: 1.18, mani: .95 },
  matrona: { spalle: 1.12, torace: 1.38, vita: 1.52, fianchi: 1.72, petto: .072, pancia: .066, braccia: 1.30, gambe: 1.26, capo: 1.03 },
  ragazzo: { spalle: .86, torace: .76, vita: .74, fianchi: .80, braccia: .70, gambe: .78, capo: 1.06, piedi: 1.18, gobba: .3 },
  vecchio: { spalle: .88, torace: .86, vita: 1.0, fianchi: .92, braccia: .76, gambe: .74, capo: 1.05, gobba: 1 },
  vecchina: { spalle: .90, torace: 1.02, vita: 1.12, fianchi: 1.24, petto: .024, braccia: .82, gambe: .86, mani: .96, capo: 1.12, gobba: 1.15 },
  bimbotto: { spalle: 1.02, torace: 1.22, vita: 1.52, fianchi: 1.24, pancia: .075, braccia: 1.24, gambe: 1.20 },
};
function deformaBusto(c, dy = 0) {
  const K = [[-.70, 1], [-.45, mix(1, c.fianchi, .55)], [-.09, c.fianchi], [.07, c.vita], [.22, c.torace], [.33, c.spalle], [.425, mix(1, c.spalle, .35)], [.48, 1]], k = y => { if (y <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (y <= K[i][0]) return mix(K[i - 1][1], K[i][1], dolce((y - K[i - 1][0]) / (K[i][0] - K[i - 1][0]))); return 1; };
  return ([x, y, z]) => { const q = y + dy, s = k(q), a = Math.atan2(x, z), d = Math.max(0, Math.cos(a)), r = clamp(Math.hypot(x, z / .8) / .12); let X = x * s, Z = z * (1 + (s - 1) * .92);
    if (c.pancia) { const h = q - .085, w = Math.pow(Math.max(0, 1 - (h / (h < 0 ? .155 : .25)) ** 2), h < 0 ? .55 : .9) * Math.pow(d, .6) * r; Z += c.pancia * w; X += c.pancia * .30 * w * Math.sin(a); } if (c.petto) Z += c.petto * campana(q - .245, .085) * Math.pow(d, 1.1) * r; if (c.sedere) Z -= c.sedere * campana(q + .08, .11) * Math.max(0, -Math.cos(a)) * r; return [X, y, Z]; };
}
const allarga = (k, mus = 0, L = .245) => ([x, y, z]) => { const u = clamp(-y / L), q = k * (1 + mus * .34 * Math.sin(Math.PI * clamp(u * 1.15)) ** 2); return [x * q, y, z * q]; };

/** Cambia testa, naso, corpo e portamento di una persona. C = { testa, naso, corpo, occhi, distanza, sopracciglia, bocca, orecchie, sventola, segni:[...], ...e qualunque misura di TESTE o FISICI scritta in "testa" e "corpo" come oggetto: ['tonda', { mento: .02 }] } */
export function plasma(m, C = {}) {
  const pesca = (D, q, che) => { const l = Array.isArray(q) ? q : q === undefined ? [] : [q]; return Object.assign({}, ...l.map(x => { if (typeof x !== 'string') return x; if (!D[x]) throw new Error(`${che} sconosciuto: ${x}. Ci sono: ${Object.keys(D).join(', ')}`); return D[x]; })); };
  const H = pesca(TESTE, C.testa, 'testa'), F = { spalle: 1, torace: 1, vita: 1, fianchi: 1, pancia: 0, petto: 0, sedere: 0, braccia: 1, gambe: 1, mani: 1, piedi: 1, capo: 1, muscoli: 0, collo: 0, gobba: 0, fiero: 0, ...pesca(FISICI, C.corpo, 'corpo') }, N = m.nodi, f = deformaTesta(H), kb = C.bocca || 1, rif = f([RX, Y0, 0]), kl = rif[0] / RX;
  // naso e orecchie: si cambiano prima di deformare
  const visi = m.pezzi.filter(q => q.parte === 'viso'); if (C.naso && visi[1]) { if (!NASI[C.naso]) throw new Error(`naso sconosciuto: ${C.naso}. Ci sono: ${Object.keys(NASI).join(', ')}`); visi[1].g = NASI[C.naso](); visi[1].parte = 'naso'; visi[1].alfa = 1; }
  const ko = C.orecchie || 1, sv = C.sventola || 0; if (ko !== 1 || sv) for (const q of m.pezzi) if (q.parte === 'orecchie' || q.parte === 'orecchini') q.g = deforma(q.g, ([x, y, z]) => { const s = Math.sign(x) || 1, a = (Math.abs(x) - .168), b = y - .19, c = z + .005; return [s * (.168 + a * ko + sv * .6 * Math.max(0, .03 - c)), .19 + b * ko + (ko - 1) * .008, -.005 + c * ko * (1 - .3 * sv)]; });
  for (const s of C.segni || []) { const [n, c] = Array.isArray(s) ? s : [s]; if (!SEGNI[n]) throw new Error(`segno sconosciuto: ${n}. Ci sono: ${Object.keys(SEGNI).join(', ')}`); SEGNI[n](m, c); }
  const bocca = v => { if (kb === 1) return v; const x = v[0] * kb, z0 = sullaPelle(v[0], v[1] - Y0)[2]; return [x, .108 + (v[1] - .108) * mix(1, kb, .5), v[2] - z0 + sullaPelle(x, v[1] - Y0)[2]]; }, BOCCA = new Set(['boccaD', 'lingua', 'denti', 'labbra']);
  for (const q of m.pezzi) if (q.su === 'testa') { const w = BOCCA.has(q.parte) ? v => f(bocca(v)) : f; if (q.vivo) { const g0 = q.vivo; q.vivo = t => deforma(g0(t), w); q.g = deforma(q.g, w); } else q.g = deforma(fitta(q.g, .07), w); }
  // sopracciglia piu' folte
  if (C.sopracciglia && C.sopracciglia !== 1) for (const q of m.pezzi) if (q.parte === 'arcoC') { const k = C.sopracciglia; q.g = deforma(q.g, ([x, y, z]) => { const c = .006 - .16 * x * x / .036; return [x * mix(1, k, .25), c + (y - c) * k, z * mix(1, k, .5)]; }); }
  // corpo
  const B = { busto: deformaBusto(F), bacino: deformaBusto(F, -.08), gonna: deformaBusto(F, -.08), gremb: deformaBusto(F, -.10) }; for (const q of m.pezzi) { if (B[q.su]) { const w = B[q.su]; if (q.parte === 'collo' && F.collo) q.g = deforma(q.g, ([x, y, z]) => [x, y + F.collo * clamp((y - .42) / .09), z]); if (q.vivo) { const g0 = q.vivo; q.vivo = t => deforma(g0(t), w); q.g = deforma(q.g, w); } else q.g = deforma(fitta(q.g, .05), w); continue; }
    const arto = /^(spalla|gomito|anca|ginocchio|piede)([SD])$/.exec(q.su); if (!arto) continue; const n = arto[1]; if (n === 'piede') { const k = F.piedi * mix(1, F.gambe, .35); if (k !== 1) q.g = deforma(q.g, ([x, y, z]) => [x * k, y * k + (k - 1) * .086, z * k]); } else { const br = n === 'spalla' || n === 'gomito', k = br ? F.braccia : F.gambe; if (k !== 1 || F.muscoli) q.g = deforma(q.g, allarga(k, br ? F.muscoli : F.muscoli * .4, br ? .245 : .3)); } }
  if (F.mani !== 1) for (const l of ['S', 'D']) N['mano' + l].scale.setScalar(F.mani); const kt = N.testa.scale.x; N.testa.scale.setScalar(kt * F.capo); N.testa.position.y += F.collo * .9; if (F.gobba) N.testa.position.z += .022 * F.gobba;
  // occhi, sopracciglia e portamento: dopo ogni posa
  const prima = m.dopoPosa, ko2 = C.occhi || 1, di = C.distanza || 1, spx = 1 + (F.spalle - 1) * .8; m.dopoPosa = p => { if (prima) prima(p); for (const l of ['S', 'D']) N['spalla' + l].position.x *= spx; for (const s of [1, -1]) for (const n of ['occhio', 'arco']) { const g = N[n + s]; if (!g) continue; const v = f([g.position.x * di, g.position.y, g.position.z - (di - 1) * .02]); g.position.set(...v); if (n === 'occhio') { g.scale.x *= ko2; g.scale.y *= ko2; g.scale.z *= ko2; if (C.taglio) g.rotation.z = s * C.taglio; } } };
  const posa = m.posa, sporge = kl * F.capo - 1, fianco = .172 * Math.max(F.vita, F.fianchi * .97) + F.pancia * .30 + .062 * F.braccia + .03, davanti = .138 * F.vita + F.pancia; m.posa = p => { if (F.gobba || F.fiero || sporge || F.vita !== 1) { const g = F.gobba - F.fiero * .3, mani = b => { if (!b || !b.p || b.mondo) return b; const [x, y, z] = b.p; if (y > 1.24 && Math.hypot(x, z) < .44) return { ...b, p: [x * (1 + sporge * .75), y, z * (1 + sporge * .6)] };
      // sotto il petto le mani non entrano nella pancia: si spostano fuori o in avanti
      const h = dolce((1.22 - y) / .16); if (!h) return b; const sx = Math.max(0, fianco - x), sz = Math.max(0, davanti + .055 - z); return z > .16 ? { ...b, p: [x, y, z + sz * h * Math.max(0, 1 - x / (fianco + .1))] } : { ...b, p: [x + sx * h, y, z] }; }; p = { ...p, S: mani(p.S), D: mani(p.D), busto: { ...p.busto, rx: (p.busto.rx || 0) + .20 * g }, testa: { ...p.testa, rx: (p.testa.rx || 0) - .17 * g }, bacino: { ...p.bacino, z: (p.bacino.z || 0) - .028 * g }, spalle: (p.spalle || 0) + .25 * F.gobba }; } return posa(p); };
  const alto = (1.215 + F.collo + .52 * F.capo * (H.alto || 1)) * m.scala; Object.defineProperty(m, 'alto', { get: () => alto, set: () => { }, enumerable: true, configurable: true }); m.plasmato = { testa: H, corpo: F }; m.posa(ANIME.fermo(0, m, {})); return m;
}
