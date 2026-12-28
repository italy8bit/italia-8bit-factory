// [PROPOSTA] ALEX DONGHI in Manifesto: il lupo 2.5D approvato (characters/alex.py) portato in tre dimensioni. L'originale non si tocca.
// Misure prese dalle tre viste approvate (reference/lupo_base/lupo_base_v2_3viste.png, 440 pixel = 1 metro), poi ingrandito a 2 metri con le orecchie.
//   const a = E.alex(); a.posa(E.fila(t, a, [[0, 'fermo'], [1, 'capisci']]))
// La testa e' una pelle sola che si deforma: mandibola, labbra, guance, palpebre e sopracciglia sono numeri della posa, non disegni appoggiati sopra.
import { T, Modello, ell, sfera, cap, unisci } from '../forme.js';
import { mix, clamp, curva } from '../palco.js';
import { MANI, ANIME } from './persone.js';
import { ATTI } from './recita.js';
import { FACCE } from './facce.js';
const V = (x, y, z) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), GIU = V(0, -1, 0), G = Math.PI / 180, { sin, cos, abs, sqrt, PI, min, max, sign, pow } = Math;
const sfuma = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); }, onda = (t, giro = 2, f = 0) => sin((t / giro + f) * 2 * PI);

// ------------------------------------------------------------------ una superficie a griglia, veloce da ricalcolare a ogni fotogramma
/** P = (nu+1)*(nv+1) punti, riga per riga. da..a = righe da disegnare; r0..r1 = righe che si lisciano insieme (fuori di li' c'e' uno spigolo). */
function trama(P, nu, nv, da = 0, a = nv, giro = false, r0 = 0, r1 = nv) {
  const k = nu + 1, N = new Float32Array(P.length), pos = new Float32Array(nu * (a - da) * 18), nor = new Float32Array(pos.length); let o = 0;
  for (let j = r0; j <= r1; j++) for (let i = 0; i <= nu; i++) {
    const i0 = i > 0 ? i - 1 : giro ? nu - 1 : 0, i1 = i < nu ? i + 1 : giro ? 1 : nu, j0 = max(r0, j - 1), j1 = min(r1, j + 1), A = (j * k + i0) * 3, B = (j * k + i1) * 3, C = (j0 * k + i) * 3, D = (j1 * k + i) * 3;
    const ux = P[B] - P[A], uy = P[B + 1] - P[A + 1], uz = P[B + 2] - P[A + 2], vx = P[D] - P[C], vy = P[D + 1] - P[C + 1], vz = P[D + 2] - P[C + 2], n = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx], l = Math.hypot(...n), q = (j * k + i) * 3; if (l > 1e-9) { N[q] = n[0] / l; N[q + 1] = n[1] / l; N[q + 2] = n[2] / l; }
  }
  for (const [j, d] of [[r0, 1], [r1, -1]]) { let sx = 0, sy = 0, sz = 0; for (let i = 0; i <= nu; i++) { const q = ((j + d) * k + i) * 3; sx += N[q]; sy += N[q + 1]; sz += N[q + 2]; } const l = Math.hypot(sx, sy, sz) || 1; for (let i = 0; i <= nu; i++) { const q = (j * k + i) * 3; if (!N[q] && !N[q + 1] && !N[q + 2]) { N[q] = sx / l; N[q + 1] = sy / l; N[q + 2] = sz / l; } } }      // le punte
  const metti = q => { for (let c = 0; c < 3; c++) { pos[o] = P[q + c]; nor[o++] = N[q + c]; } };
  for (let j = da; j < a; j++) for (let i = 0; i < nu; i++) { const A = (j * k + i) * 3, B = A + 3, D = A + k * 3, C = D + 3; metti(A); metti(B); metti(C); metti(A); metti(C); metti(D); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.BufferAttribute(nor, 3)); return g;
}
const punti = (f, nu, nv) => { const P = new Float32Array((nu + 1) * (nv + 1) * 3); let o = 0; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const p = f(i / nu, j / nv, i, j); P[o++] = p[0]; P[o++] = p[1]; P[o++] = p[2]; } return P; };
/** Chiude tondo un tubo ai due capi: 0 in punta, 1 dopo il tratto k (0..1 della lunghezza). */
const tondo = (u, k) => { const x = min(1, min(u, 1 - u) / k); return sqrt(max(0, 1 - (1 - x) * (1 - x))); };
const pezza = (f, nu, nv, giro) => trama(punti(f, nu, nv), nu, nv, 0, nv, giro);
/** Un tubo morbido lungo i punti C, con raggi R (numero o [largo, spesso]). su = da che parte sta il "sopra". */
function budello(C, R, lati = 12, su = [0, 1, 0], sch = 1) {
  const n = C.length - 1; let U = V(...su); const F = C.map((c, i) => { const d = V(...C[min(n, i + 1)]).sub(V(...C[max(0, i - 1)])).normalize(); U.addScaledVector(d, -U.dot(d)); if (U.lengthSq() < 1e-8) U.set(d.y, d.z, d.x); U.normalize(); return { d, u: U.clone(), w: d.clone().cross(U) }; });
  return punti((a, _b, _i, j) => { const f = F[j], r = R[j], g = a * 2 * PI, x = r * cos(g), y = r * sch * sin(g); return [0, 1, 2].map(k => C[j][k] + f.w.getComponent(k) * x + f.u.getComponent(k) * y); }, lati, n);
}
const tuboG = (C, R, lati, su, sch) => trama(budello(C, R, lati, su, sch), lati, C.length - 1, 0, C.length - 1, true);
/** Curva morbida per tre punti (braccia e gambe di peluche: il gomito non fa spigolo). */
const arcoG = (a, b, c, n) => Array.from({ length: n + 1 }, (_, i) => { const u = i / n, L = max(0, min(1, u * 2)), M = max(0, u * 2 - 1), p = u < .5 ? a.map((v, k) => mix(v, b[k], L)) : b.map((v, k) => mix(v, c[k], M)), q = a.map((v, k) => (1 - u) * (1 - u) * v + 2 * u * (1 - u) * (2 * b[k] - .5 * a[k] - .5 * c[k]) + u * u * c[k]), w = .55; return p.map((v, k) => mix(v, q[k], w)); });
/** Curva liscia (Catmull-Rom) per i punti G. */
const arco5 = (G, n) => Array.from({ length: n + 1 }, (_, i) => { const x = i / n * (G.length - 1), j = min(G.length - 2, x | 0), u = x - j, a = G[max(0, j - 1)], b = G[j], c = G[j + 1], d = G[min(G.length - 1, j + 2)]; return b.map((v, k) => .5 * (2 * v + (c[k] - a[k]) * u + (2 * a[k] - 5 * v + 4 * c[k] - d[k]) * u * u + (3 * v - a[k] - 3 * c[k] + d[k]) * u * u * u)); });
/** Ciuffo di pelo: un cono piegato, con la punta. */
const punta = (a, b, r, piega = [0, 0, 0], n = 7, lati = 9) => tuboG(Array.from({ length: n + 1 }, (_, i) => { const u = i / n; return a.map((v, k) => mix(v, b[k], u) + piega[k] * 4 * u * (1 - u)); }), Array.from({ length: n + 1 }, (_, i) => r * pow(1 - i / n, .85)), lati);

// ------------------------------------------------------------------ la testa: forme fuse, misurate una volta per tutte in ogni direzione
const TC = [0, .272, 0];                                                       // centro del cranio rispetto al collo
const dE = (p, c, r) => { const x = p[0] - c[0], y = p[1] - c[1], z = p[2] - c[2], a = Math.hypot(x / r[0], y / r[1], z / r[2]), b = Math.hypot(x / r[0] / r[0], y / r[1] / r[1], z / r[2] / r[2]); return b < 1e-6 ? -min(...r) : a * (a - 1) / b; };
const unione = (a, b, k) => { const h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * .25; };
/** Cono tondo lungo z, fra z0 (raggio r0) e z1 (raggio r1); sx = quanto e' largo rispetto all'altezza. */
const dM = (p, y0, z0, r0, y1, z1, r1, sx) => { const u = clamp((p[2] - z0) / (z1 - z0)), r = mix(r0, r1, u), y = mix(y0, y1, u); return (Math.hypot(p[0] / sx, p[1] - y, p[2] - mix(z0, z1, u)) - r) * .9; };
const cranio = p => { const x = [abs(p[0]), p[1], p[2]]; return unione(unione(dE(x, [0, .022, -.004], [.300, .268, .280]), dE(x, [.078, .030, .050], [.190, .190, .206]), .10), dE(x, [.095, -.104, .050], [.178, .150, .180]), .12); };
const testaD = p => unione(cranio(p), dM(p, -.106, .15, .130, -.112, .362, .088, 1.12), .10);
const dir = (f, l) => [sin(f) * cos(l), sin(l), cos(f) * cos(l)];
const NF = 180, NL = 180; let TAV = null;
function tavole() { if (TAV) return TAV; TAV = [cranio, testaD].map(F => { const R = new Float32Array((NF + 1) * (NL + 1)); for (let i = 0; i <= NF; i++) for (let j = 0; j <= NL; j++) { const d = dir(i / NF * PI, (j / NL - .5) * PI); let r = .62; for (let n = 0; n < 60; n++) { const e = F([d[0] * r, d[1] * r, d[2] * r]); r -= e * .9; if (e < 2e-4) break; } R[i * (NL + 1) + j] = r; } return R; }); return TAV; }
/** Quanto e' lontana la pelle dal centro della testa in una direzione. k: 0 = solo cranio, 1 = col muso. */
function raggio(k, f, l) { const R = tavole()[k], a = clamp(abs(f) / PI) * NF, b = clamp(l / PI + .5) * NL, i = min(NF - 1, a | 0), j = min(NL - 1, b | 0), u = a - i, v = b - j, o = i * (NL + 1) + j; return (R[o] * (1 - v) + R[o + 1] * v) * (1 - u) + (R[o + NL + 1] * (1 - v) + R[o + NL + 2] * v) * u; }

// confine fra blu e crema: gradi di giro -> gradi di altezza (uguale sui due lati)
const CONF = [[0, -5], [6, -6.2], [12, -8], [20, -9], [30, -8.5], [40, -5.5], [50, -2.5], [62, -1.5], [70, -4], [79, -13], [85, -30], [90, -52], [95, -89.5], [180, -89.5]];
const confine = g => { g = abs(g); for (let i = 1; i < CONF.length; i++) if (g <= CONF[i][0]) { const [a, x] = CONF[i - 1], [b, y] = CONF[i]; return mix(x, y, (g - a) / (b - a)); } return -89.5; };
const NU = 88, NB = 24, NC = 8, NS = 16, FI = Array.from({ length: NU + 1 }, (_, i) => { const s = i / NU * 2 - 1; return PI * (.26 * s + .30 * s * s * s + .44 * pow(s, 5)); });

/** Il viso: da pochi numeri (F) a tutte le superfici. F.a apre la bocca, F.l la allarga, F.s sorriso, F.k angolo storto... */
function viso(m) {
  const F = m.F = { a: 0, l: 0, s: .5, k: .35, ds: 0, gu: 0, li: 0, occ: { 1: {}, [-1]: {} } }; let griglia = null, chiave = '';
  // la linea della bocca, in gradi: q da -1 (angolo destro suo) a 1
  const larga = () => (26.5 + 6 * max(0, F.s) + 3 * max(0, F.l) - 15 * max(0, -F.l) - 5 * min(1, F.a * 1.4)) * G;
  /** L'altezza del labbro si decide guardandolo di fronte (x), non in gradi: cosi' il sorriso e' una curva sola anche dove il muso gira. */
  const xLab = f => abs(sin(f)) * raggio(1, f, -17 * G) * .956, labbro = q => { const f = q * larga(), u = min(1, xLab(f) / xLab(larga())), o = max(0, -F.l), w = 1 - o * .8, su = F.s > .5 ? .046 + .075 * (F.s - .5) : .006 + .080 * F.s, cu = mix(u, abs(q), .5), U = mix(1.389 * (1 - sqrt(1 - .9216 * cu * cu)), cu * cu, .35), y = -.140 - .006 * w * sin(min(1, u * 2.6) * PI * .5) + su * w * U + F.k * .009 * q * u - .010 * o * min(1, F.a * 3) * u * u + .024 * min(1, F.a * 1.5) * min(1, max(0, -F.s) + o * .8) * (1 - u * u); let l = -18 * G; for (let n = 0; n < 5; n++) l = mix(l, Math.asin(clamp(y / raggio(1, f, l), -.9, .9)), .8); return l; };
  /** Punto della pelle: direzione, quanto e' "sotto la bocca" (0 = labbro, 1 = gola; -1 = sopra). */
  const pelle = (f, l, giu, h = 0) => {
    let r = raggio(1, f, l) + h; const d = dir(f, l), g = abs(f) / G, y = l / G, sm = max(0, F.s - .35) * 1.2 + F.gu;
    if (sm > 0) r += .016 * sm * Math.exp(-pow((g - 40) / 15, 2) - pow((y + 9) / 10, 2)); const o = max(0, -F.l) * min(1, F.a * 2 + .4); if (o > 0) r += .009 * o * Math.exp(-pow(g / 13, 2) - pow((y + 21) / 9, 2));
    const p = [d[0] * r, d[1] * r, d[2] * r]; if (giu < 0 || F.a <= 0) return p;
    const x = xLab(f), u = x / xLab(larga()), lp = u >= 1 ? 0 : pow(1 - pow(u, 2.4), .62), w = mix(lp, .72 * (1 - .50 * max(0, -F.l)) * (1 - sfuma(.30, 1.05, x / .235)), sfuma(0, .34, giu)) * (1 - sfuma(.40, .92, giu)), D = .098 * F.a * w; p[1] -= D; p[2] -= .28 * D; return p;
  };
  const bocca = q => { const f = q * larga(); return [f, labbro(q)]; };
  const riga = f => { const q = f / larga(), c = confine(f / G) * G, b = abs(q) <= 1 ? labbro(q) : mix(labbro(sign(q)), -1.25, sfuma(1, 3.2, abs(q)) * .55); return [c, min(b, c - .004)]; };
  /** Tutta la testa in una griglia: righe 0..NB blu, fino a NB+NC crema sopra la bocca, poi crema sotto. La riga del labbro c'e' due volte. */
  const calcola = () => { const c = JSON.stringify([F.a, F.l, F.s, F.k, F.gu]); if (c === chiave) return griglia; chiave = c; const R = FI.map(riga), H = PI / 2 - 1e-3; return griglia = punti((_u, _v, i, j) => { const f = FI[i], [c0, b0] = R[i]; if (j <= NB) { const v = 1 - pow(1 - j / NB, 1.35); return pelle(f, mix(H, c0, v), -1); } if (j <= NB + NC) return pelle(f, mix(c0, b0, (j - NB) / NC), -1); const v = pow((j - NB - NC - 1) / NS, 1.25); return pelle(f, mix(b0, -H, v), v); }, NU, NB + NC + 1 + NS); };
  const TOT = NB + NC + 1 + NS, su = [0, NB + NC], giu = [NB + NC + 1, TOT];
  const blu = () => trama(calcola(), NU, TOT, 0, NB, false, ...su), crema = () => trama(calcola(), NU, TOT, NB, NB + NC, false, ...su), mento = () => trama(calcola(), NU, TOT, ...giu, false, ...giu);
  const S = { su: 'cranio', viso: true, alfa: 1, lucido: .06 }; m.p('testa', 'azzurro', blu(), { ...S, vivo: blu }).p('testa', 'bianco', crema(), { ...S, vivo: crema }).p('testa', 'bianco', mento(), { ...S, vivo: mento });

  // ---------------- bocca: fra il labbro di sopra (fermo) e quello di sotto (scende con la mandibola)
  const D = { su: 'cranio', viso: true, alfa: 1, lucido: 0, ombra: false }, dentro = (p, k) => [p[0] * mix(1, k, .45), p[1], p[2] - (1 - k) * .42], NQ = 26;
  const coppia = (q, h = 0) => { const [f, l] = bocca(q); return [pelle(f, l, -1, h), pelle(f, l, 0, h)]; }, m3 = (a, b, u) => a.map((v, i) => mix(v, b[i], u)), CHIUSA = [0, -.09, .2];
  const cavo = () => pezza((u, v) => { if (F.a < .04) return CHIUSA; const [A, B] = coppia(mix(1, -1, u)); return dentro(m3(A, B, v), 1 - .30 * pow(sin(PI * clamp(v, .001, .999)), .55) * sqrt(max(0, 1 - pow(1 - 2 * u, 2)))); }, NQ, 7);
  // denti: una fila liscia e due canini, sopra e (se serve, F.ds) sotto. A denti stretti le due file si toccano
  const denti = lato => () => { const n = 40; return pezza((u, v) => { const forte = lato > 0 ? 1 : F.ds, q = mix(1, -1, u) * (lato > 0 ? .84 : .70); if (F.a < .09 || forte <= .02 || F.l < -.55) return CHIUSA; const [A, B] = coppia(q), alto = Math.hypot(A[0] - B[0], A[1] - B[1], A[2] - B[2]), can = max(0, 1 - abs(abs(q) - (lato > 0 ? .50 : .42)) / .085), stretti = F.ds * (1 - sfuma(.58, .80, F.a)), h = min((lato > 0 ? .023 + .020 * can * (1 - stretti) : .015) * forte * (1 - .4 * q * q), alto * .46), H = mix(h, alto * .50, stretti), a = lato > 0 ? A : B, b = lato > 0 ? B : A; return dentro(m3(a, b, H * v / max(alto, 1e-4)), .985 - .02 * v); }, n, 2); };
  const lingua = () => pezza((u, v) => { if (F.a < .12) return CHIUSA; const q = mix(.56, -.56, u), [A, B] = coppia(q), c = 1 - pow(1 - 2 * u, 2), k = .95 - .30 * v, t = .08 + (.20 + F.li * .3) * sqrt(max(0, c)) * sin(PI * min(1, .25 + v * .6)); return dentro(m3(B, A, t), k); }, 14, 6);
  m.p('gola', 'rosso', cavo(), { ...D, vivo: cavo, scuro: true }).p('lingua', 'rosso', lingua(), { ...D, vivo: lingua, luce: .35 }).p('denti', 'bianco', denti(1)(), { ...D, vivo: denti(1), luce: .62 }).p('denti2', 'bianco', denti(-1)(), { ...D, vivo: denti(-1), luce: .60 });
  // la riga scura della bocca, col ricciolo dalla parte del sorriso storto, e il filo sotto il naso
  const filo = () => { const n = 34, C = [], R = [], g = F.a > .05 ? .0042 : .0048; for (let i = 0; i <= n; i++) { const u = i / n, q = mix(-1.0, 1.0, u), [f, l] = bocca(q), e = abs(q); C.push(pelle(f, l, -1, .003)); R.push(i % n ? g * (e > .97 ? .8 : 1) : .001); } return tuboG(C, R, 7, [0, 0, 1]); };
  const ricci = () => unisci([1, -1].map(s => { const [f, l] = bocca(s), k = clamp(.62 + .45 * F.k * s, .3, 1) * sfuma(-.1, .45, F.s) * (F.a > .3 ? .6 : 1), C = []; for (let i = 0; i <= 8; i++) { const t = -cos(PI * i / 8); C.push(pelle(f + s * (.052 * t + .006) * k, l + (.020 - .026 * t * t - .010 * t) * k, -1, .003)); } return tuboG(C, C.map((_, i) => .0042 * (k < .05 ? .05 : 1) * tondo(.5 - .5 * cos(PI * i / 8), .3) + .0004), 7, [0, 0, 1]); }));
  const solco = () => tuboG(Array.from({ length: 6 }, (_, i) => pelle(0, mix(-8 * G, bocca(0)[1], i / 5), -1, .002)), Array(6).fill(.0038), 7, [1, 0, 0]);
  // bordo del labbro di sotto (solo a bocca aperta) e, a denti stretti, le righe fra i denti
  const filoG = () => { const n = 30, C = [], R = [], g = .0030 * sfuma(.05, .14, F.a); for (let i = 0; i <= n; i++) { const [f, l] = bocca(mix(-.97, .97, i / n)); C.push(pelle(f, l, 0, .001)); R.push(g * tondo(i / n, .12) + .0002); } return tuboG(C, R, 7, [0, 0, 1]); };
  const stretta = () => F.ds * (1 - sfuma(.62, .75, F.a)) * sfuma(.12, .2, F.a), grata = () => { const si = stretta() > .5, g = si ? 1 : .05, pt = (q, v) => { if (!si) return CHIUSA.map((x, k) => x + (k === 0 ? q * .002 : k === 1 ? v * .002 : 0)); const [A, B] = coppia(q, .001); return dentro(m3(A, B, v), .992); }; return unisci([tuboG(Array.from({ length: 21 }, (_, i) => pt(mix(-.82, .82, i / 20), .5)), Array(21).fill(.0015 * g), 5, [0, 0, 1]), ...[-.42, 0, .42].map(q => tuboG([.04, .5, .96].map(v => pt(q, v)), Array(3).fill(.0010 * g), 5, [1, 0, 0]))]); };
  const N = { ...D, scuro: true }; m.p('bocca', 'blu', filoG(), { ...N, vivo: filoG }).p('bocca', 'blu', grata(), { ...N, vivo: grata }).p('bocca', 'blu', filo(), { ...N, vivo: filo }).p('bocca', 'blu', ricci(), { ...N, vivo: ricci }).p('bocca', 'blu', solco(), { ...N, vivo: solco });

  // tre puntini dei baffi per lato, come nella foto: si vedono solo da vicino
  const baffi = () => unisci([1, -1].flatMap(s => [[13, -12.5], [18.5, -14.5], [16, -18.5]].map(([g, y]) => { const a = pelle(s * g * G, y * G, -1, .001), b = pelle(s * g * G, y * G, -1, .0045); return tuboG([a, b], [.0060, .0046], 7, [0, 1, 0]); }))); m.p('testa', 'bianco', baffi(), { ...S, vivo: baffi, scuro: true, ombra: false });
  // ---------------- occhi: un ovale sul cranio (il muso gli passa davanti), palpebre vere, iride, pupilla, luce
  const FE = 28.5 * G, LE = 9 * G, RE = .315, A0 = .083, B0 = .083;
  for (const s of [1, -1]) {
    const c = dir(s * FE, LE), X = [s * cos(FE), 0, -s * sin(FE) * s * s], x3 = [s * cos(FE), 0, -sin(FE)], y3 = [-s * sin(FE) * sin(LE), cos(LE), -cos(FE) * sin(LE)], o = F.occ[s];
    const sul = (x, y, h) => { const d = [0, 1, 2].map(k => c[k] * RE + x3[k] * x + y3[k] * y), n = Math.hypot(...d), f = Math.atan2(d[0], d[2]), l = Math.asin(d[1] / n), r0 = raggio(0, f, l), r = min(raggio(1, f, l), r0 + .035) + h; return dir(f, l).map(v => v * r); };
    m.nodo('occhio' + s, { su: 'cranio', x: c[0] * .30, y: c[1] * .30, z: c[2] * .30 });      // solo per la camera e lo sguardo degli altri
    const mis = () => { const g = 1 + .16 * (o.gr || 0); return [A0 * mix(1, g, .5), B0 * g]; }, gob = (x, y) => { const [a, b] = mis(); return .005 + .016 * sqrt(max(0, 1 - pow(x / a, 2) - pow(y / b, 2))); };
    const ov = x => { const [a, b] = mis(); return b * pow(max(0, 1 - pow(abs(x / a), 2.15)), .5); };
    /** Fra le due palpebre: [sotto, sopra] a distanza x dal centro dell'occhio (x verso l'esterno). */
    const fess = x => { const [a, b] = mis(), e = ov(x), u = clamp(x / a, -1, 1), T0 = min(e, b * (1 - 2 * o.pal + .10 - .42 * u * u) + o.tag * .21 * x), B1 = -e * (1 - 1.7 * o.sot) + b * .75 * max(0, o.sot - .12) * (1 - u * u), chiuso = o.fel > .5 ? b * (-.18 + .62 * (1 - u * u)) : b * (-.30 - .26 * (1 - u * u)), M = clamp(chiuso, -e, e), k = o.ap; let su = mix(M, T0, k), gi = mix(M, min(B1, T0), k); if (gi > su) gi = su; return [gi, su]; };
    const nullo = () => sul(0, 0, -.03), foglia = (cx, cy, rx, ry, h) => () => { const [a] = mis(), x0 = max(cx() - rx(), -a), x1 = min(cx() + rx(), a); return pezza((u, v) => { if (o.ap < .1 || x1 <= x0) return nullo(); const x = mix(x0, x1, u), q = ry() * sqrt(max(0, 1 - pow((x - cx()) / rx(), 2))), [g, t] = fess(x); let y0 = max(g, cy() - q), y1 = min(t, cy() + q); if (y1 < y0) y0 = y1 = clamp(cy(), g, t); const y = mix(y0, y1, v); return sul(x, y, gob(x, y) + h); }, 16, 5); };
    const ix = () => -.024 + .034 * (o.gx || 0) * s, iy = () => -.008 + .032 * (o.gy || 0), ri = () => .0525 * (o.ir ?? 1), z = () => 0, a1 = () => mis()[0], b1 = () => mis()[1];
    const bianco = foglia(z, z, a1, () => 1, 0), iride = foglia(ix, iy, ri, () => ri() * 1.03, .0025), corpoI = foglia(ix, () => iy() - ri() * .03, () => ri() * .87, () => ri() * .90, .0035), chiaro = foglia(ix, () => iy() - ri() * .62, () => ri() * .62, () => ri() * .36, .0045), pup = foglia(ix, () => iy() + .003, () => ri() * .66 * (o.pu ?? 1), () => ri() * .70 * (o.pu ?? 1), .0060);
    // l'ombra della palpebra: una striscia scura sotto il ciglio, sul bianco e sull'iride. E' quella che infossa l'occhio
    const fascia = (cx, rx, ry, h) => () => { const [a, b] = mis(), x0 = max(cx() - rx(), -a * .97), x1 = min(cx() + rx(), a * .97); return pezza((u, v) => { if (o.ap < .25 || x1 <= x0) return nullo(); const x = mix(x0, x1, u), [g, t] = fess(x), q = ry() * sqrt(max(0, 1 - pow((x - cx()) / rx(), 2))), alto = min(t, iy() + q), basso = min(alto, max(g, t - b * (.13 + .10 * (1 - pow(x / a, 2))))), y = mix(alto, basso, v); return sul(x, y, gob(x, y) + h); }, 16, 2); }, ombraB = fascia(z, a1, () => 1, .0012), ombraI = fascia(ix, ri, () => ri() * 1.03, .0050);
    // il bordo di pelo attorno all'occhio, in rilievo
    const orlo = () => pezza((u, v) => { const [a, b] = mis(), g = u * 2 * PI, k = mix(.97, 1.27, v), x = a * k * cos(g), y = b * k * sin(g); return sul(x, y, .002 + (.004 + .008 * max(0, sin(g))) * sin(PI * pow(v, .6))); }, 30, 6, true);
    // il punto luce resta sempre dentro l'iride visibile: scivola giu' con la palpebra
    const luce = (dx, dy, r) => { const lx = () => ix() + s * dx * ri(), ly = () => { const [g, t] = fess(lx()); return clamp(iy() + dy * ri(), g + r, max(g + r, t - r - .006)); }; return foglia(lx, ly, () => r, () => r * 1.1, .0085); };
    const O = { ...D }; const sf = 'occhio' + s; m.p('testa', 'azzurro', orlo(), { ...S, vivo: orlo, ombra: false }).p(sf + 'b', 'bianco', bianco(), { ...O, vivo: bianco, luce: .53 }).p(sf + 'b', 'bianco', ombraB(), { ...O, vivo: ombraB, scuro: true }).p(sf + 'i', 'verde', iride(), { ...O, vivo: iride, luce: 0, scuro: true }).p(sf + 'i', 'verde', corpoI(), { ...O, vivo: corpoI, luce: .16, scuro: true }).p(sf + 'i', 'verde', chiaro(), { ...O, vivo: chiaro, luce: .22 }).p(sf + 'i', 'verde', ombraI(), { ...O, vivo: ombraI, scuro: true }).p(sf + 'p', 'blu', pup(), { ...O, vivo: pup, scuro: true });
    const l1 = luce(-.40, .46, .0150), l2 = luce(.42, -.46, .0066); m.p(sf + 'l', 'bianco', l1(), { ...O, vivo: l1, luce: .46 }).p(sf + 'l', 'bianco', l2(), { ...O, vivo: l2, luce: .46 });
    // palpebre di pelo: quella di sopra scende, quella di sotto sale con la guancia
    const sopra = () => pezza((u, v) => { const [a, b] = mis(), x = mix(-a, a, u) * 1.02, t = fess(x)[1], y = mix(t, ov(x) + .004, v); return sul(x, y, gob(x, y) + .006 * (1 - v)); }, 16, 5), sotto = () => pezza((u, v) => { const [a] = mis(), x = mix(-a, a, u) * 1.02, t = fess(x)[0], y = mix(t, -ov(x) - .004, v); return sul(x, y, (gob(x, y) + .003) * (1 - v * .6)); }, 16, 4);
    m.p('testa', 'azzurro', sopra(), { ...S, vivo: sopra, ombra: false }).p('testa', 'azzurro', sotto(), { ...S, vivo: sotto, ombra: false });
    const ciglio = () => { const n = 16, C = [], R = [], [a] = mis(); for (let i = 0; i <= n; i++) { const u = i / n, x = mix(-.98, 1.0, u) * a, t = fess(clamp(x, -a * .985, a * .985))[1] + (x > a * .985 ? (x - a * .985) * .5 : 0); C.push(sul(x, t, gob(clamp(x, -a, a), t) + .0125)); R.push(mix(.0045, .0066, sfuma(0, .5, u)) * sfuma(-.04, .22, u) * mix(1, .35, sfuma(.86, 1, u))); } return tuboG(C, R, 8, [0, 0, 1]); };
    m.p(sf + 'c', 'blu', ciglio(), { ...O, vivo: ciglio, scuro: true });
    // sopracciglio: spesso verso il naso, sottile fuori. alt = quanto sale, inc = quanto si inclina (positivo = arrabbiato), arc = quanto e' curvo
    const ARCO = () => { const n = 18, C = [], R = [], a = -(o.inc || 0), y0 = .134 + .034 * (o.alt || 0) + .020 * max(0, o.gr || 0) + .030 * max(0, abs(o.inc || 0) - .3), cur = .038 + .020 * (o.arc || 0); for (let i = 0; i <= n; i++) { const u = .5 - .5 * cos(PI * i / n), x = mix(-.088, .092, u), y = cur * (1 - pow(u * 1.7 - .80, 2)) - .012, X = x * cos(a) + y * sin(a) * -1, Y = x * -sin(a) + y * cos(a); C.push(sul(X, y0 + Y, .002)); R.push(.0215 * pow(max(0, 1 - pow(abs(u * 1.04 - .28) / .78, 2.2)), .75) * tondo(u, .07) + .0004); } return tuboG(C, R, 9, [0, 0, 1], .58); };
    m.p('ciglio' + s, 'blu', ARCO(), { ...O, vivo: ARCO, scuro: true, lucido: .1 });
  }
  m.nodo('naso', { su: 'cranio', y: -.036, z: .446 }); { const g = ell(.062, .046, .042, 24), a = g.attributes.position; for (let i = 0; i < a.count; i++) a.setX(i, a.getX(i) * (1 + .22 * clamp(a.getY(i) / .046, -1, 1))); g.computeVertexNormals(); m.p('naso', 'blu', g, { su: 'naso', scuro: true, alfa: 1, lucido: 0, viso: true }).p('nasoL', 'bianco', ell(.017, .009, .009, 12).rotateZ(-.12), { su: 'naso', x: -.020, y: .026, z: .031, luce: .46, alfa: 1, ombra: false }); }
}

// ------------------------------------------------------------------ il corpo
const S0 = { bacino: .42, vita: .08, spalla: [.150, .300], collo: .385, anca: .132 }, BR = [.19, .185], GA = [.15, .15];
const SAG = [[.250, .02, .02, .0], [.260, .080, .078, .0], [.295, .155, .126, .004], [.36, .212, .166, .014], [.45, .236, .188, .024], [.55, .226, .182, .026], [.65, .202, .162, .018], [.74, .182, .142, .008], [.82, .158, .122, .000], [.88, .122, .102, -.002], [.92, .104, .094, -.002]];      // altezza da terra, mezza larghezza, mezza profondita', avanti
const sag = y => { for (let i = 1; i < SAG.length; i++) if (y <= SAG[i][0]) { const a = SAG[max(0, i - 2)], b = SAG[i - 1], c = SAG[i], d = SAG[min(SAG.length - 1, i + 1)], u = clamp((y - b[0]) / (c[0] - b[0])); return [1, 2, 3].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u * u * u)); } return SAG[SAG.length - 1].slice(1); };
function corpo(m) {
  const N = m.nodi, piega = (p) => { const w = sfuma(.40, .70, p[1]), q = Q().slerp(N.busto.quaternion, w), v = V(p[0], p[1] - .50, p[2]).applyQuaternion(q); return [v.x, v.y + .08, v.z]; };      // il busto si piega come un peluche: la pancia resta col bacino, le spalle vanno col petto
  const giri = y => { const [w, d, c] = sag(y); return a => [w * sin(a), y, d * cos(a) + c]; }, tronco = () => pezza((u, v) => piega(giri(mix(.250, .92, v))(u * 2 * PI)), 30, 22, true), B = { su: 'bacino', alfa: .97, lucido: .3 };
  const pancia = () => pezza((u, v) => { const y = mix(.305, .80, v), k = pow(max(0, 1 - pow(abs(y - .53) / (y > .53 ? .30 : .225), y > .53 ? 3.2 : 2)), .5), a = (u * 2 - 1) * .84 * k, p = giri(y)(a), e = 1.012 - .03 * pow(abs(u * 2 - 1), 6) * 1; return piega([p[0] * e, y, p[2] * e]); }, 18, 18);
  m.p('tronco', 'azzurro', tronco(), { ...B, vivo: tronco }).p('tronco', 'bianco', pancia(), { ...B, vivo: pancia, alfa: 1 });
  // braccia e gambe: tubi morbidi dai punti dello scheletro
  for (const [l, s] of [['S', 1], ['D', -1]]) {
    const br = () => { const S = N['spalla' + l].position, E = m.gomiti[l], W = m.polsi[l], a = [S.x - s * .035, S.y + .012, S.z], C = arcoG([S.x, S.y, S.z], [E.x, E.y, E.z], [W.x, W.y, W.z], 11); C.unshift(a); return tuboG(C, C.map((_, i) => i ? mix(.066, .050, sfuma(0, .55, (i - 1) / 11)) + .010 * sfuma(.55, 1, (i - 1) / 11) : .046), 12, [0, 0, 1]); };
    m.p('braccio' + l, 'azzurro', br(), { su: 'busto', vivo: br, alfa: .97, lucido: .3 }).p('braccio' + l, 'azzurro', sfera(.052, 14), { su: 'mano' + l, alfa: .97, lucido: .3 });
    const ga = () => { const H = V(s * S0.anca, -.02, 0), K = m.ginocchia[l], P = m.caviglie[l], C = arcoG([H.x, H.y, H.z], [K.x, K.y, K.z], [P.x, P.y, P.z], 9); return tuboG(C, C.map((_, i) => mix(.100, .086, sfuma(0, .8, i / 9))), 14, [0, 0, 1]); };
    m.p('tronco', 'azzurro', ga(), { su: 'bacino', vivo: ga, alfa: .97, lucido: .3 });
    // piede tondo con tre dita
    m.p('tronco', 'azzurro', unisci([ell(.094, .070, .135, 20).translate(0, -.022, .055), ell(.082, .075, .085, 16).translate(0, -.012, -.012)]), { su: 'piede' + l, alfa: .97, lucido: .3 }); for (let i = 0; i < 3; i++) m.p('ditoP' + l + (i % 2), 'azzurro', ell(.036, .044, .054, 14).translate((i - 1) * .057, -.040, .150 - .014 * abs(i - 1)), { su: 'piede' + l, alfa: 1, lucido: .3 });
    // zampa: palmo cicciotto, tre dita e il pollice. Le forme sono quelle delle mani delle persone: indice, medio, mignolo, pollice
    const Z = { su: 'mano' + l, alfa: 1, lucido: .3 }; m.p('braccio' + l, 'azzurro', unisci([ell(.078, .074, .052, 18).translate(0, -.070, 0), ell(.056, .05, .048, 14).translate(0, -.015, 0)]), Z).p('cuscino' + l, 'bianco', unisci([ell(.036, .026, .014, 14).translate(0, -.076, 0), ell(.022, .022, .013, 12).translate(-.018, -.056, 0), ell(.022, .022, .013, 12).translate(.018, -.056, 0)]), { ...Z, z: .044 });
    const dito = (n, su, x, y, L, r, parte) => { m.nodo(n, { su, x, y }); m.nodo(n + 'b', { su: n, y: -L * .58 }); m.p(parte, 'azzurro', cap([0, .014, 0], [0, -L * .58, 0], r, r * 1.02, 12), { su: n, alfa: 1, lucido: .3 }).p(parte, 'azzurro', cap([0, 0, 0], [0, -L * .50, 0], r * 1.02, r * .92, 12), { su: n + 'b', alfa: 1, lucido: .3 }).p('polp' + parte, 'bianco', ell(r * .52, r * .62, .009, 10), { su: n + 'b', y: -L * .38, z: r * .82, alfa: 1, lucido: .2 }); };
    for (let i = 0; i < 3; i++) dito('z' + l + i, 'mano' + l, s * (1 - i) * .050, i === 1 ? -.122 : -.114, i === 1 ? .062 : .056, .0295, 'dito' + l + i);
    dito('t' + l, 'mano' + l, s * .062, -.050, .058, .0270, 'pollice' + l);
  }
  // foulard: anello, triangolo sul petto, nodo sulla nuca con due lembi. Resta morbido: segue il respiro e il passo
  const R = { su: 'foulard', alfa: 1, lucido: .25 }; m.nodo('foulard', { su: 'busto', y: .372 }); m.p('foulard', 'rosso', pezza((u, v) => { const a = u * 2 * PI, g = v * 2 * PI, r = .044 + .005 * sin(g * 3 + a * 2) + .004 * sin(a * 3 + 1); return [(.140 + r * cos(g)) * sin(a), .004 + r * 1.15 * sin(g) - .012 * cos(a), (.122 + r * cos(g)) * cos(a) - .002]; }, 36, 16, true), R);
  const tri = t => pezza((u, v) => { const e = abs(u * 2 - 1), x = mix(-.200, .200, u) * pow(1 - v, .92), y = .905 - .262 * v + .020 * e * e * (1 - v), [w, d, c] = sag(clamp(y, .3, .92)), z = c + d * sqrt(max(.05, 1 - pow(x / (w + .075), 2))) + .012 + .050 * (1 - v) * (1 - .6 * e) + .010 * sin((1 - e) * (1 - v) * 15) + .010 * v * onda(t, 2, .1) * (.5 + m.vento); return [x, y - S0.bacino - S0.vita - .372, z]; }, 28, 16);
  m.p('foulard', 'rosso', tri(0), { ...R, vivo: tri }); m.nodo('nodo', { su: 'foulard', y: .004, z: -.165 }); m.p('nodo', 'rosso', ell(.042, .042, .036, 16), { ...R, su: 'nodo' }); for (const s of [1, -1]) { m.nodo('lembo' + s, { su: 'nodo', x: s * .014, y: -.004 }); const G = s > 0 ? [[0, 0, 0], [.022, .012, -.034], [.046, .016, -.076], [.070, .006, -.118], [.088, -.014, -.156]] : [[0, 0, 0], [-.024, -.016, -.028], [-.050, -.050, -.054], [-.072, -.094, -.072], [-.084, -.142, -.078]]; m.p('lembi', 'rosso', tuboG(arco5(G, 14), Array.from({ length: 15 }, (_, i) => { const u = i / 14; return .010 + .046 * pow(sin(PI * pow(u, .82)), .9) * (1 - .25 * u) - .009 * sfuma(.9, 1, u); }), 12, [1, .35, .2], .34), { ...R, su: 'lembo' + s }); }
  // coda: una curva sola, tre ossa. La punta crema ha il bordo a denti come nel disegno
  const NT = 34, LT = .88, ART = t => { const o = m.coda || {}, C = [[0, 0, 0]], w = (f, k) => sin(2 * PI * (t / 2 - f)) * k * (o.onda ?? 1), A = [[0, -24], [.20, -18], [.43, 34], [.66, 88], [1, 116]]; for (let i = 0; i < NT; i++) { const u = (i + .5) / NT; let j = 1; while (j < A.length - 1 && u > A[j][0]) j++; const b = mix(A[j - 1][1], A[j][1], sfuma(A[j - 1][0], A[j][0], u)), e = (b + (o.su || 0) * sfuma(0, .4, u) + (o.su2 || 0) * sfuma(.3, .7, u) + (o.su3 || 0) * sfuma(.6, 1, u) + w(.10 + u * .30, 7) * u) * G, y = ((o.lato ?? 46) * (1 - .15 * u) + w(u * .42, 13) * (.25 + u)) * G; const d = [sin(-y) * cos(e), sin(e), -cos(y) * cos(e)]; C.push(C[i].map((v, k) => v + d[k] * LT / NT)); } return C; };
  const RT = u => .054 + .092 * pow(sin(PI * min(1, pow(u, .80))), .85) * (1 - .10 * u) - .054 * sfuma(.72, 1, u), codaP = t => budello(ART(t), Array.from({ length: NT + 1 }, (_, i) => max(.002, RT(i / NT))), 24, [1, 0, 0]), LC = 24, dente = i => { const g = i % 4; return 18.6 + [0, 2, 1, 3][(i >> 2) % 4] * .4 + [0, 2.2, 3.8, 1.8][g]; };
  // la griglia e' una; la riga del confine sale e scende lungo il giro
  const codaG = (t, su) => { const P = codaP(t), k = LC + 1, val = (i, x) => { const j = min(NT - 1, x | 0), f = x - j; return [0, 1, 2].map(c => mix(P[(j * k + i) * 3 + c], P[((j + 1) * k + i) * 3 + c], f)); }; const n = su ? 14 : 22; return pezza((_u, v, i) => { const c = dente(i % LC); return val(i, su ? mix(c, NT, v) : mix(0, c, v)); }, LC, n, true); };
  m.nodo('coda', { su: 'bacino', y: .035, z: -.135 }); m.p('coda', 'azzurro', codaG(0, false), { su: 'coda', vivo: t => codaG(t, false), alfa: .97, lucido: .25 }).p('coda', 'bianco', codaG(0, true), { su: 'coda', vivo: t => codaG(t, true), alfa: 1, lucido: .25 });
}
function pelo(m) {
  // orecchie: foglie concave, crema dentro. Ognuna si muove da sola
  const larg = u => (.148 * pow(max(0, 1 - pow(u, 2.3)), .58)) * (.86 + .52 * u * (1 - u)) * mix(.42, 1, sfuma(-.02, .20, u)), H = .385;
  for (const [l, s] of [['S', 1], ['D', -1]]) { m.nodo('orecchio' + l, { su: 'cranio', x: s * .200, y: .142, z: -.008 }); const base = (a, u, r, av) => { const w = larg(u) * r, c = cos(a), z = sin(a); return [w * c + s * .034 * u * u, H * u * (r < 1 ? .93 : 1) - .03, (z > 0 ? .30 * w * z - .42 * w * (1 - c * c) * (1 - u) * .6 : .62 * w * z) + av]; }, O = { su: 'orecchio' + l, alfa: 1, lucido: .25 };
    m.p('orecchio' + l, 'azzurro', pezza((u, v) => base(u * 2 * PI, 1 - pow(1 - v, 1.9), 1, 0), 24, 20, true), O).p('orecchio' + l, 'bianco', pezza((u, v) => { const a = mix(.02, PI - .02, u), q = base(a, mix(.05, 1, 1 - pow(1 - v, 1.7)), .68, .010); return q; }, 12, 16), O).p('ciuffoO' + l, 'bianco', unisci([[-.052, .040, .105, .024], [-.024, .028, .125, .026], [.006, .022, .085, .024]].map(([x, y, h, g]) => punta([s * (x - .010), y, .022], [s * (x + .012), y + h, .046], g, [0, 0, .012]))), O); }
  // ciuffo sul capo e ciuffi delle guance
  m.nodo('ciuffo', { su: 'cranio', y: .262, z: .015 }); [[.006, .012, .100, .006, .062], [.056, .002, .064, .022, .052], [-.050, .004, .070, -.020, .054], [.092, -.014, .034, .026, .040], [-.088, -.014, .040, -.026, .042]].forEach(([x, y, h, d, g], i) => m.p('ciuffo' + i, 'bianco', unisci([punta([x, y - .040, .010], [x + d, y + h, -.040], g, [0, .012, .022]), punta([x * .8, y - .030, -.05], [x * .9 + d, y + h * .55, -.150], g * .95, [0, .022, 0])]), { su: 'ciuffo', alfa: 1, lucido: .1 }));
  // le guance (basette): due falde che nascono dalla pelle, la seguono e si staccano in punte. Bianca davanti, blu dietro
  const pel = (f, l, h) => { const r = raggio(1, f * G, l * G) + h; return dir(f * G, l * G).map(v => v * r); }, lungo = (L, v, arco = 0) => { const n = L.length - 1, i = min(n - 1, v * n | 0), u = v * n - i, A = L[i], B = L[i + 1], g = arco ? arco * 4 * u * (1 - u) * Math.hypot(A[0] - B[0], A[1] - B[1]) : 0; return A.map((x, k) => mix(x, B[k], u) + (k === 1 ? g : 0)); };
  const falda = (s, base, tira, orlo, h, arco) => pezza((u, v) => { const b = lungo(base, v), t = lungo(tira, v), B = pel(b[0], b[1], .0015), C = pel(t[0], t[1], .010 + .008 * pow(max(0, sin(PI * v)), .6)), E = lungo(orlo, v, arco); return [0, 1, 2].map(k => ((1 - u) * (1 - u) * B[k] + 2 * u * (1 - u) * C[k] + u * u * E[k] + (k === 2 ? h : 0)) * (k ? 1 : s)); }, 10, 64);
  for (const s of [1, -1]) { const K = { su: 'cranio', alfa: 1, lucido: .06, viso: true }, bo = [[50, -2.6], [45, -12], [40, -24], [34, -40]], bt = [[64, -1.8], [66, -12], [62, -26], [52, -46]], be = [pel(74, -1, .012), [.352, -.050, -.040], [.342, -.068, -.015], [.402, -.112, -.060], [.338, -.144, -.005], [.350, -.188, -.040], pel(46, -56, .002)], bl = [[74, 24], [72, 10], [72, -8], [76, -24], [84, -46]], tl = [[90, 24], [90, 10], [90, -8], [92, -24], [98, -46]], el = [pel(94, 24, .002), [.368, .046, -.090], [.344, .010, -.070], [.420, -.006, -.115], [.352, -.070, -.100], [.370, -.142, -.125], [.326, -.158, -.110], [.296, -.208, -.120], pel(104, -52, .002)];
    m.p('testa', 'azzurro', falda(s, bl, tl, el, 0, -.20), { ...K, ombra: false }).p('testa', 'azzurro', falda(s, bo, bt, be, -.010, .10), { ...K, ombra: false }).p('testa', 'bianco', falda(s, bo, bt, be, 0, .10), K); }
}

// ------------------------------------------------------------------ pose
function catena(S, W, L1, L2, polo) { const d0 = W.clone().sub(S), d = clamp(d0.length(), abs(L1 - L2) + .02, L1 + L2 - .002), u = d0.normalize(), a = (L1 * L1 - L2 * L2 + d * d) / (2 * d), h = sqrt(max(0, L1 * L1 - a * a)), v = polo.clone().addScaledVector(u, -polo.dot(u)); if (v.lengthSq() < 1e-6) v.set(0, 0, 1); v.normalize(); return { e: S.clone().addScaledVector(u, a).addScaledVector(v, h), w: S.clone().addScaledVector(u, d) }; }
const HB = V(0, S0.collo + TC[1], 0);
/** Le mani non entrano nella pancia ne' nel testone: se il gesto le porta dentro, si fermano sulla pelle. */
function fuori(W, N, aria = .075) { const p = W.clone(); for (let n = 0; n < 3; n++) { const y = clamp(p.y + S0.bacino + S0.vita, .3, .86), [w, d, c] = sag(y), k = Math.hypot(p.x / (w + aria * .85), (p.z - c) / (d + aria)); if (k < 1 && p.y < .44) { const e = 1 / max(k, .15); p.x *= e; p.z = c + (p.z - c) * e; } const q = p.clone().sub(N.testa.position).applyQuaternion(N.testa.quaternion.clone().invert()).sub(V(...TC)), f = v => testaD([v.x, v.y, v.z]), e = f(q); if (e < aria) { const h = .004, g = V(f(q.clone().add(V(h, 0, 0))) - e, f(q.clone().add(V(0, h, 0))) - e, f(q.clone().add(V(0, 0, h))) - e).normalize(); q.addScaledVector(g, aria - e); p.copy(q.add(V(...TC)).applyQuaternion(N.testa.quaternion).add(N.testa.position)); } } return p; }
/** La stessa posa delle persone (persone.js), adattata alle misure di Alex: tutti i gesti della libreria valgono anche per lui.
 *  In piu': pal (palpebra), tag (taglio), sot (palpebra di sotto), fel (occhio che ride), oS oD (0 aperto, 1 chiuso: occhiolino), inS inD (inclina un sopracciglio), arc, gr (occhi sgranati), pu (pupille), ds (denti di sotto), gu (guance), nas (annusa), orS orD (orecchie giu'), orG (orecchie girate indietro), codaSu, codaLato, scia (testa schiacciata/allungata). Tutti partono da zero. */
function applicaAlex(m, p) {
  const N = m.nodi, g = (n, o) => { N[n].rotation.set(o.rx || 0, o.ry || 0, o.rz || 0, 'YXZ'); }, by = p.bacino.y || 0, siede = by < -.1; N.corpo.position.set(p.corpo.x || 0, p.corpo.y || 0, p.corpo.z || 0); g('corpo', p.corpo);
  N.bacino.position.set((p.bacino.x || 0) * .9, siede ? (.68 + by - .1) + .165 : S0.bacino + by * .5, p.bacino.z || 0); g('bacino', p.bacino); g('busto', p.busto); g('testa', p.testa); const su = p.spalle || 0;
  for (const [l, s] of [['S', 1], ['D', -1]]) {
    const b = p[l], sp = N['spalla' + l]; sp.position.set(s * (S0.spalla[0] - .010 * su), S0.spalla[1] + .030 * su, 0); const S = sp.position, qb = Q().setFromEuler(N.bacino.rotation).invert(), qt = N.busto.quaternion.clone().invert();
    let W = b.mondo ? V(...b.mondo).sub(N.bacino.position).applyQuaternion(qb).sub(V(0, S0.vita, 0)).applyQuaternion(qt) : b.qui ? V(s * b.qui[0], b.qui[1] - S0.bacino - S0.vita, b.qui[2]) : V(s * (S0.spalla[0] + .035 + (b.p[0] - .215) * .84), S0.spalla[1] + (b.p[1] - 1.32) * .80, b.p[2] * .92); if (!b.qui) W = fuori(W, N);
    const r = catena(S, W, ...BR, V(s * b.gomito[0], b.gomito[1], b.gomito[2])); m.gomiti[l].copy(r.e); m.polsi[l].copy(r.w); const f = r.w.clone().sub(r.e).normalize(), d = b.dita ? V(s * b.dita[0], b.dita[1], b.dita[2]).normalize() : f.clone(), Y = d.negate(), Z = V(s * b.palmo[0], b.palmo[1], b.palmo[2]); Z.addScaledVector(Y, -Z.dot(Y)); if (Z.lengthSq() < 1e-5) Z.set(0, 0, 1).addScaledVector(Y, -Y.z); Z.normalize(); N['mano' + l].position.copy(r.w); N['mano' + l].quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(Y.clone().cross(Z), Y, Z));
    [0, 1, 3].forEach((j, i) => { const [a, c, e] = b.forma[j]; N['z' + l + i].rotation.set(-a * .95, 0, s * e * .8, 'ZXY'); N['z' + l + i + 'b'].rotation.set(-c * .85, 0, 0); }); { const [a, c, e] = b.forma[4]; N['t' + l].rotation.set(-a * .85, 0, s * (.38 + c * .75), 'ZXY'); N['t' + l + 'b'].rotation.set(-e * .8, 0, -s * .22, 'ZXY'); } const teso = sfuma(.5, 1.2, b.forma[1][0] - b.forma[0][0]); N['z' + l + 0].scale.set(1 + .06 * teso, 1 + .45 * teso, 1 + .06 * teso); N['z' + l + 0].position.x = s * mix(.050, .034, teso);      // quando indica, il dito si allunga un poco: con le zampe corte e' l'unico modo di leggerlo
    const F = p['p' + l], P = F.qui ? V(s * F.qui[0], F.qui[1], F.qui[2]) : V(s * (S0.anca + (F.p[0] - .1) * .7), .084 + (F.p[1] - .08) * .55, F.p[2] * (siede ? .9 : .55)), h = V(s * S0.anca, -.02, 0), k = catena(h, P.sub(N.bacino.position).applyQuaternion(qb), ...GA, V(s * (F.fuori ?? .15), 0, 1).applyQuaternion(qb)); m.ginocchia[l].copy(k.e); m.caviglie[l].copy(k.w); N['piede' + l].position.copy(k.w); N['piede' + l].quaternion.copy(qb).multiply(Q().setFromEuler(new T.Euler((F.rx || 0) * .8 - (siede ? .5 : 0), s * (F.ry ?? .16), 0, 'YXZ')));
  }
  // la faccia
  const F = m.F, oc = p.occhi ?? 1, gz = p.sguardo || [0, 0], c0 = p.ciglia || 0; F.a = clamp(p.bocca || 0, 0, 1.15); if (F.a < .04) F.a = 0; F.l = clamp(p.larga || 0, -1, 1); F.s = clamp(p.sorriso ?? .5, -1, 1.2); F.k = .62 + (p.storta || 0); F.ds = clamp(p.ds || 0); F.gu = p.gu || 0; F.li = p.lingua || 0;
  for (const [s, l] of [[1, 'S'], [-1, 'D']]) { const o = F.occ[s], chiude = clamp(p['o' + l] || 0); o.ap = (1 - chiude) * sfuma(.10, .62, oc); o.gr = max(0, oc - 1) * 2.6 + (p.gr || 0); o.pal = clamp(.055 + (p.pal || 0) + .22 * (1 - sfuma(.6, 1, oc)) - .3 * o.gr, 0, .8); o.tag = (o.gr > .3 ? 0 : .45) + (p.tag || 0) + (p.aggrotta || 0) * .8; o.sot = clamp((p.sot || 0) + max(0, F.s - .75) * .35, 0, .8); o.fel = p.fel || 0; o.gx = clamp(gz[0], -1, 1) ; o.gy = clamp(gz[1], -1, 1); o.ir = 1 - .30 * clamp(o.gr); o.pu = 1 + (p.pu || 0);
    o.alt = c0 * .75 + (s > 0 ? p.cS || 0 : p.cD || 0) + (s > 0 ? .55 : .30); o.inc = (s > 0 ? -.10 : -.02) + (p.aggrotta || 0) * .42 - .07 * c0 + (p['in' + l] || 0); o.arc = (p.arc || 0) + .3 * c0; const e = N['orecchio' + l], giu = (p.or || 0) + (p['or' + l] || 0); e.rotation.set(-.10 * giu - (p.orG || 0) * .5, s * (.62 + (p.orG || 0) * .8), -s * (.04 + .62 * giu), 'ZYX'); }
  const sc = p.scia || 0; N.cranio.scale.set(1 - .35 * sc, 1 + .7 * sc, 1 - .35 * sc); N.naso.position.y = -.036 + .010 * (p.nas || 0); N.naso.scale.set(1 + .08 * (p.nas || 0), 1 - .06 * (p.nas || 0), 1); m.coda = { su: p.codaSu || 0, su2: p.codaSu2 || 0, su3: p.codaSu3 || 0, lato: 14 + (p.codaLato || 0), onda: 1 + (p.codaOnda || 0) }; m.vento = p.vento || 0; N.lembo1.rotation.z = .1 + .3 * m.vento; N['lembo-1'].rotation.z = -.1 - .3 * m.vento; if (m.dopoPosa) m.dopoPosa(p);
}

/** Alex. o.alto = metri fino alla punta delle orecchie (2). Colori ufficiali: pelo blu, crema, occhi verdi, foulard rosso. */
export function alex(o = {}) {
  const m = new Modello(o.nome || 'alex'); m.carnagione = 4; m.scala = (o.alto || 2) / 1.735; m.seme = o.seme || 1; m.fase = 0; m.chi = 'alex'; m.voce = null; m.alto = o.alto || 2; m.atti = ATTI_ALEX; m.viso = facciaAlex; m.labiale = labialeAlex; m.occhiY = 1.20; m.capo = 1.08 * m.scala; m.falcata = .30 / .54 * m.scala; m.velocita = .80; m.vento = 0; m.coda = {}; for (const k of ['gomiti', 'polsi', 'ginocchia', 'caviglie']) m[k] = { S: V(0, 0, 0), D: V(0, 0, 0) };
  m.nodo('corpo'); m.nodo('bacino', { su: 'corpo', y: S0.bacino }); m.nodo('busto', { su: 'bacino', y: S0.vita }); m.nodo('testa', { su: 'busto', y: S0.collo }); m.nodo('cranio', { su: 'testa', x: TC[0], y: TC[1], z: TC[2] }); for (const l of ['S', 'D']) { m.nodo('spalla' + l, { su: 'busto' }); m.nodo('mano' + l, { su: 'busto' }); m.nodo('piede' + l, { su: 'bacino' }); }
  for (const [l, s] of [['S', 1], ['D', -1]]) { m.nodi['spalla' + l].position.set(s * S0.spalla[0], S0.spalla[1], 0); m.gomiti[l].set(s * .22, .12, 0); m.polsi[l].set(s * .25, -.05, 0); m.ginocchia[l].set(s * .112, -.17, .02); m.caviglie[l].set(s * .112, -.33, 0); }
  m.F = { occ: { 1: {}, [-1]: {} } }; viso(m); corpo(m); pelo(m);
  for (const q of m.pezzi) q.pelle = [2, 3, 4, 5].includes(q.fam) && !/^(occhio.*[bl]$|nasoL|denti2?|lingua|foulard|nodo|lembi)/.test(q.parte);
  m.nodi.corpo.scale.setScalar(m.scala); m.posa = p => applicaAlex(m, p); m.anima = (n, t, q) => { m.posa((ATTI_ALEX[n] || ATTI[n] || ANIME[n] || ATTI_ALEX.fermo)(t, m, q || {})); return m; };
  m.tieni = (l, ogg, x = {}) => { const s = l === 'S' ? 1 : -1, c = x.come || 'pugno', b = c === 'palmo' ? { y: -.09, z: .055, rx: PI / 2 } : c === 'piatto' ? { y: -.07, z: .065, rz: PI } : { y: -.10, z: .072, rz: -s * PI / 2 }, n = 'ogg' + l + (x.id || ''), e = m.nodo(n, { su: 'mano' + l, x: s * (x.x || 0), y: x.y ?? b.y, z: x.z ?? b.z }); e.rotation.set(b.rx || 0, 0, b.rz || 0); m.nodo(n + 'r', { su: n, x: x.dx || 0, y: x.dy || 0, z: x.dz || 0, rx: x.rx || 0, ry: x.ry || 0, rz: x.rz || 0 }); return m.metti(ogg, { su: n + 'r', s: (x.s || 1) * 1.25 }); };
  m.posa(ATTI_ALEX.fermo(0, m, {})); return m;
}

// ------------------------------------------------------------------ le facce: le quattro del carattere, poi quelle del disegno base
export const FACCE_ALEX = {
  sicuro: {},
  capisci: { pal: .22, tag: .1, storta: .5, sorriso: .75, cS: .95, inS: -.10, cD: -.75, inD: .16, sot: .14, arc: .5, sguardo: [0, -.05], gu: .3 },
  'ma che fai': { occhi: 1.30, bocca: .95, larga: .3, sorriso: -.25, ds: .7, aggrotta: .85, ciglia: -.1, storta: -.62, or: .7, orG: .4, codaSu2: 24 },
  'odio amo': { pal: .18, tag: .9, storta: .5, sorriso: .7, cS: .9, inS: .30, cD: -1.0, inD: .42, or: .28, sot: .16, gu: .3 },
  'sorriso vero': { fel: 1, occhi: .1, sorriso: 1.05, storta: -.62, ciglia: .5, inS: -.20, inD: -.28, cS: -.25, gu: .8, or: .15, arc: .6 },
  occhiolino: { fel: 1, oD: 1, sorriso: 1, storta: .35, cS: .6, cD: -.65, gu: .5, inD: .10, orD: .25, arc: .5 },
  risata: { fel: 1, occhi: .1, bocca: 1, larga: .35, sorriso: 1.1, storta: -.62, ciglia: .8, inS: -.25, inD: -.33, cS: -.25, gu: .9, or: .25, arc: .5 },
  arrabbiato: { pal: .14, tag: 1.5, aggrotta: 1.25, ciglia: -.9, cS: -.25, bocca: .60, larga: .8, sorriso: -.35, ds: 1, storta: -.62, sot: .12, or: .9, orG: .6 },
  imbronciato: { pal: .20, tag: 1.0, aggrotta: .85, ciglia: -.75, cS: -.25, sorriso: -.95, storta: -.62, sguardo: [-.7, -.1], or: .7, orG: .3, gu: .6, sot: .08 },
  sorpreso: { occhi: 1.32, ciglia: 1.5, inS: -.18, inD: -.26, cS: -.25, bocca: .85, larga: -.9, sorriso: 0, storta: -.62, or: -.2, arc: .9 },
  spaventato: { occhi: 1.36, ciglia: 1.4, inS: -.55, inD: -.63, cS: -.25, bocca: .56, larga: .9, sorriso: -.40, storta: -.62, or: 1.5, orG: .7, pu: -.40, codaSu: -40, ds: 1 },
  preoccupato: { pal: .03, tag: -1.7, ciglia: .8, inS: -.58, inD: -.66, cS: -.25, sorriso: -.62, storta: -.62, sguardo: [.4, .25], or: 1.3, codaSu: -30, pu: .12 },
  determinato: { pal: .18, tag: 1.1, aggrotta: .95, ciglia: -.8, cS: -.25, bocca: .30, larga: .6, sorriso: .62, storta: .1, or: .35, sot: .10 },
  tenero: { pal: -.05, tag: -.9, ciglia: .7, inS: -.45, inD: -.53, cS: -.25, sorriso: .85, storta: -.62, pu: .20, sguardo: [0, .15], or: 1.0, gu: .6, sot: .05 },
  scettico: { pal: .24, tag: .2, cS: 1.2, inS: -.12, cD: -1.0, inD: .20, sorriso: .05, storta: .1, sguardo: [.55, 0], or: .15 },
};
/** Mette una faccia sopra una posa. u = quanto (0..1), per passare da una faccia all'altra. Il battito di ciglia della posa resta. */
export function facciaAlex(p, nome, u = 1, bat) { if (bat !== undefined && !p.chiusi) p.occhi = 1;      // con la regia il battito di ciglia e' uno solo: quello di bat
  const f = typeof nome === 'string' ? FACCE_ALEX[nome] || FACCE[nome] : nome; if (!f) throw new Error(`faccia di Alex sconosciuta: ${nome}. Ci sono: ${Object.keys(FACCE_ALEX).join(', ')}`); for (const [k, v] of Object.entries(f)) { if (k === 'sguardo') { const a = p.sguardo || [0, 0]; p.sguardo = a.map((x, i) => mix(x, v[i], u)); } else if (k === 'sorriso') p.sorriso = mix(p.sorriso ?? .5, v, u); else if (k === 'occhi') { const a = p.occhi ?? 1; p.occhi = v < 1 ? min(a, mix(1, v, u)) : a >= .99 ? mix(a, v, u) : a; } else if (k === 'fel') p.fel = u > .5 ? v : p.fel || 0; else if (typeof v === 'number') p[k] = (p[k] || 0) + v * u; } if (bat < 1) p.occhi = min(p.occhi ?? 1, bat); return p; }

// ------------------------------------------------------------------ i suoi gesti: lenti, piccoli, da boss
const nuova = (t, m) => { const p = ANIME.fermo(t, m, {}); p.testa.ry *= .5; p.testa.rz *= .6; const u = ((t + 1.2) % 4 + 4) % 4; if (u < .30) p.orS = -.30 * sin(u / .30 * PI); if (u > .16 && u < .42) p.orD = -.22 * sin((u - .16) / .26 * PI); p.S.p = [.385, .955, .06]; p.D.p = [.385, .955, .06]; for (const l of ['S', 'D']) { p[l].dita = [.16, -1, .14]; p[l].palmo = [-1, 0, -.75]; p[l].forma = MANI.rilassata; } return p; };
const br = (p, l, x) => Object.assign(p[l], x);
export const ATTI_ALEX = {
  fermo(t, m, q = {}) { const p = nuova(t, m); if (q.guarda) { p.testa.ry += q.guarda[0]; p.testa.rx += q.guarda[1] || 0; } return p; },
  /** Zampa sul fianco: la sua posa. */
  fianco(t, m, q = {}) { const p = nuova(t, m); br(p, 'S', { qui: [.268, .565 + .003 * onda(t, 4), .055], gomito: [1, .1, -.55], dita: [-.55, -.60, .55], palmo: [-.75, .1, -.3], forma: MANI.rilassata }); p.bacino.x = -.018; p.bacino.rz = .045; p.busto.rz = -.055; p.testa.rz = .05; return p; },
  /** Le due zampe sui fianchi. */
  boss(t, m) { const p = nuova(t, m); for (const l of ['S', 'D']) br(p, l, { qui: [.272, .565 + .003 * onda(t, 4), .045], gomito: [1, .1, -.45], dita: [-.55, -.60, .55], palmo: [-.75, .1, -.3], forma: MANI.rilassata }); p.busto.rx = -.05; p.testa.rx = -.03; return p; },
  /** Il tic: si sistema il foulard. q.da = parte da zero. */
  foulard(t, m) { const p = nuova(t, m), w = onda(t, .5), u = sfuma(.3, .45, (t % 2) / 2) * (1 - sfuma(.75, .9, (t % 2) / 2)); for (const [l, s] of [['S', 1], ['D', -1]]) br(p, l, { qui: [.115 + .010 * w * s * u, .735 + .012 * w * s * u, .235], gomito: [1, -.35, .05], dita: [-.72, .55, .10], palmo: [-.25, .1, -1], forma: MANI.presa }); p.testa.rx = -.10; p.testa.ry = .06 * w * u; p.spalle = .3; p.pal = .10; p.cS = .3; p.vento = .4 * u * abs(w); return p; },
  /** Indica qualcosa (q.verso = gradi verso la sua destra). */
  indica(t, m, q = {}) { const p = nuova(t, m), a = (q.verso ?? 38) * G, w = .5 + .5 * onda(t, 1); br(p, 'D', { qui: [.17 + .30 * sin(a), .80 + .008 * w, .02 + .33 * cos(a)], gomito: [.6, -1, -.3], dita: [sin(a), .08, cos(a)], palmo: [-.35, -1, .2], forma: MANI.punta }); p.testa.ry = -a * .45; p.busto.ry = -a * .28; p.cS = .5; return p; },
  /** Indica chi guarda. */
  tu(t, m) { const p = nuova(t, m); br(p, 'D', { qui: [.13, .76 + .006 * onda(t, 1), .37], gomito: [.8, -1, -.1], dita: [-.12, .12, 1], palmo: [-.3, -1, .1], forma: MANI.punta }); p.busto.rx = .07; p.testa.rx = -.02; p.pal = .1; p.cS = .5; return p; },
  /** Saluto da boss: la zampa si alza appena, due dita di movimento. */
  saluta(t, m) { const p = nuova(t, m), w = onda(t, .5); br(p, 'D', { qui: [.435, .985 + .006 * w, .13], gomito: [.9, -1, -.15], dita: [.16 + .24 * w, 1, .05], palmo: [.05, 0, 1], forma: MANI.aperta }); p.testa.rz = -.05; p.cS = .4; p.sorriso = .7; return p; },
  /** Ecco qua: apre le braccia, ma senza esagerare. */
  tada(t, m) { const p = nuova(t, m), w = onda(t, 2); for (const l of ['S', 'D']) br(p, l, { qui: [.46, .80 + .010 * w, .19], gomito: [.2, -1, -.35], dita: [.75, .35, .45], palmo: [-.05, 1, .35], forma: MANI.aperta }); p.testa.rx = -.06; p.busto.rx = -.05; p.ciglia = .5; p.sorriso = .8; return p; },
  /** Che ci vuoi fare: zampe in su, spalle in su. */
  boh(t, m) { const u = curva.morbida(clamp(.5 + .75 * onda(t, 2, -.2))), p = nuova(t, m); for (const l of ['S', 'D']) br(p, l, { qui: [.395, .66 + .055 * u, .20], gomito: [.2, -1, -.5], dita: [.80, .20, .50], palmo: [.05, 1, .10], forma: MANI.aperta }); p.spalle = .2 + 1.1 * u; p.testa.rz = .13 * u; p.ciglia = .8 * u; p.sorriso = -.1; p.or = .25 * u; return p; },
  /** La mano italiana: dita raccolte a punta. Si legge perche' la zampa va su e giu' davanti al petto. */
  chevuoi(t, m) { const p = nuova(t, m), w = onda(t, .5); br(p, 'D', { qui: [.200, .735 + .030 * w, .285], gomito: [.9, -1, -.1], dita: [-.10, 1, .20 - .16 * w], palmo: [-.35, .2, -1], forma: [[.62, .55, -.34], [.55, .50, -.12], [.55, .50, .12], [.62, .55, .34], [.80, -.45, .25]] }); p.testa.rx = -.03 + .03 * w; p.testa.rz = .09; p.busto.rx = .05; p.aggrotta = .25; p.cS = .6; return p; },
  /** Alza il bicchiere, di lato: davanti gli coprirebbe l'occhio. */
  brinda(t, m) { const p = nuova(t, m), w = onda(t, 2); br(p, 'D', { qui: [.40, .80 + .014 * w, .24], gomito: [.7, -1, 0], dita: [-.85, .20, .40], palmo: [-.35, .05, -1], forma: MANI.presa }); p.testa.rx = -.04; p.testa.rz = -.04; p.cS = .4; p.sorriso = .8; return p; },
  /** Tazzina davanti al petto: la zampa non arriva al muso, quindi annusa e abbassa la testa. */
  beve(t, m) { const p = nuova(t, m), u = curva.morbida(clamp(.5 + .85 * onda(t, 4, -.25))); br(p, 'D', { qui: [mix(.17, .13, u), mix(.70, .82, u), mix(.31, .37, u)], gomito: [.9, -.9, 0], dita: [-.90, .15, .35], palmo: [-.25, 0, -1], forma: MANI.presa }); p.testa.rx = .26 * u; p.busto.rx = .05 * u; if (u > .7) { p.occhi = min(p.occhi ?? 1, .12); p.chiusi = 1; } return p; },
  /** Guarda il telefono, tenuto basso: piu' su gli coprirebbe gli occhi. */
  telefono(t, m) { const p = nuova(t, m); br(p, 'D', { qui: [.07, .565, .32], gomito: [.8, -1, -.1], dita: [-.15, .60, .65], palmo: [-.1, .6, -1], forma: MANI.presa }); br(p, 'S', { qui: [.085, .585 + .005 * onda(t, .5), .37], gomito: [.8, -1, -.1], dita: [-.6, .5, .2], palmo: [-.4, -.3, -1], forma: MANI.punta }); p.testa.rx = .20; p.sguardo = [0, -.6]; p.pal = .12; return p; },
  /** Braccia conserte. */
  conte(t, m) { const p = nuova(t, m); br(p, 'S', { qui: [-.035, .655, .285], gomito: [1, -.45, .2], dita: [-1, .10, -.05], palmo: [.1, 0, -1], forma: MANI.rilassata }); br(p, 'D', { qui: [-.020, .600, .300], gomito: [1, -.55, .2], dita: [-1, .18, -.05], palmo: [.1, 0, -1], forma: MANI.rilassata }); p.busto.rx = -.04; p.testa.rx = .02; p.pal = .12; return p; },
  /** Zampa sul petto: "parola mia". */
  giuro(t, m) { const p = nuova(t, m); br(p, 'D', { qui: [.045, .690 + .003 * onda(t, 2), .245], gomito: [1, -.6, 0], dita: [-.85, .35, .05], palmo: [-.1, .05, -1], forma: MANI.tesa }); p.testa.rx = -.04; p.sorriso = .7; return p; },
  /** Il finale: pausa, sguardo in camera, "Capisci?" e occhiolino. Dura 2 secondi con q.da. */
  capisci(t, m) { const p = nuova(t, m), k = sfuma(.95, 1.10, t) * (1 - sfuma(1.42, 1.58, t)), v = sfuma(.2, .5, t); br(p, 'S', { qui: [.268, .565, .055], gomito: [1, .1, -.55], dita: [-.55, -.60, .55], palmo: [-.75, .1, -.3], forma: MANI.rilassata }); br(p, 'D', { qui: [.150, .72 + .012 * k, .34], gomito: [.8, -1, -.1], dita: [-.10, .28, 1], palmo: [-.3, -1, .2], forma: MANI.punta }); p.busto.rx = .05 * v; p.testa.rx = .03 * v - .05 * k; p.testa.rz = .07 * v + .05 * k; p.occhi = 1; facciaAlex(p, 'capisci', v); p.oD = k; if (k > .5) p.fel = 1; p.gu = .3 * k; p.sorriso += .25 * k; return p; },
  /** Camminata da padrone di casa: un passo per battito (0,5 s), le spalle dondolano. Avanza di m.falcata metri al secondo. */
  cammina(t, m, q = {}) {
    const p = nuova(t, m), Sx = .30, piede = f => { const u = ((f % 1) + 1) % 1; if (u < .54) { const k = u / .54; return { qui: [.100, .084 + (k > .8 ? (k - .8) * .10 : 0), Sx / 2 - Sx * k], rx: k < .16 ? -.40 * (1 - k / .16) : k > .72 ? (k - .72) * 1.9 : 0, ry: .20 }; } const k = (u - .54) / .46, e = k * k * (3 - 2 * k); return { qui: [.100 + .015 * sin(PI * k), .100 + .078 * sin(PI * k), -Sx / 2 + Sx * e], rx: .52 * (1 - k) - .42 * k * k, ry: .20 }; }, a = t / (q.giro || 1) + (q.fase || 0), c = cos(a * 2 * PI), z = sin(a * 2 * PI), d = cos(a * 4 * PI);
    p.pS = piede(a); p.pD = piede(a + .5); p.bacino.y = -.028 - .030 * d; p.bacino.x = -.022 * z; p.bacino.ry = .13 * c; p.bacino.rz = .06 * z; p.busto.ry = -.24 * c; p.busto.rz = -.085 * z; p.busto.rx = -.02; p.testa.ry = .11 * c; p.testa.rz = .035 * z; p.testa.rx = .015 * d; for (const [l, s] of [['S', -1], ['D', 1]]) { const w = s * c; br(p, l, { qui: [.285, .50 + .035 * max(0, w), .03 + .150 * w], gomito: [.5, -.2, -1], dita: [.03, -1, .22 + .4 * w], palmo: [-1, 0, .1], forma: MANI.rilassata }); } p.codaLato = 10 * z - 14; p.codaSu = 4 * d; p.vento = .3; p.or = .05 * d; return p; },
};
/** Unisce una faccia e una bocca che parla (0..1.1, larga -1..1) a un gesto. Sugli accenti la testa si muove. */
export function diceAlex(p, bocca, larga = 0) { p.bocca = max(bocca, 0); p.larga = clamp((p.larga || 0) + larga, -1, 1); p.testa.rx -= .035 * bocca; p.ciglia = (p.ciglia || 0) + .12 * bocca; p.or = (p.or || 0) + .04 * bocca; return p; }
/** La bocca che segue la voce: la registrazione cambia a ogni fotogramma e la bocca tremava. Qui si legge una media di cinque istanti, la forma (larga o tonda) cambia piu' piano, l'apertura e' piu' piccola. leggi(dt) -> [apre, larga] dt secondi piu' avanti. */
export function labialeAlex(p, leggi) { let a = 0, l = 0, w = 0; for (let i = -2; i <= 2; i++) { const [x, y] = leggi(.02 + i / 30), k = [.32, .24, .10][abs(i)]; a += x * k; l += y * (k + .1) * (x + .02); w += (k + .1) * (x + .02); }
  a = .66 * pow(a, .85) * sfuma(.02, .10, a); l /= w; p.bocca = a; p.larga = clamp(l * .8, -.75, .7) * sfuma(0, .15, a); p.sorriso = mix(p.sorriso ?? .5, (p.sorriso ?? .5) * .75, sfuma(0, .4, a)); return p; }
