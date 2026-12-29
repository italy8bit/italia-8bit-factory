// [PROPOSTA] Le basette di Alex: ciocche scolpite insieme alla guancia (una pelle sola, con spessore), che poi si muovono con la faccia e con la testa.
// Si scolpiscono una volta quando nasce Alex; a ogni fotogramma si piegano soltanto (stesso numero di vertici, lo vuole il motore).
//   E.alex({ ricco: 1, basette: 'morbide' })     morbide | folte | boss
// Come si muovono lo decide m.bas (numeri dalla faccia, in alex.js) e, se la scena usa E.peloVivo, anche il contraccolpo dei movimenti della testa.
import { T } from '../forme.js';
import { mix, clamp } from '../palco.js';
const V = (x, y, z) => new T.Vector3(x, y, z), G = Math.PI / 180, { sin, cos, abs, PI, min, max, pow, exp, hypot } = Math;
const sfuma = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); };

/** Ogni ciocca: [giro e altezza della radice in gradi (0 = naso, 90 = orecchio), punta [x, y, z] in metri dal centro della testa, larga, spessa, parte (gradi: negativo = prima scende lungo la guancia), gira (gradi: quanto la punta va in su), alza (metri, se c'e': quanto la punta si stacca da quelle sotto)].
 *  Dall'alto in basso. dietro = le ciocche blu che spuntano sotto; piega = quanto si fondono due ciocche vicine (di suo .011). */
export const BASETTE = {
  // tre ciocche larghe e tonde, come nei riferimenti di Andrei, ma girate in su
  morbide: {
    blu: [[54, 24, [.318, .176, -.060], .034, .021, -10, 18], [49, 12, [.362, .122, -.070], .038, .025, -12, 22]],
    crema: [[34, -8, [.392, .050, -.044], .036, .026, -12, 26], [37, -16, [.372, -.034, -.040], .031, .023, -10, 26], [43, -23, [.318, -.098, -.034], .024, .019, -4, 24]],
    dietro: [[74, 2, [.312, .006, -.165], .034, .020, -8, 20], [78, -16, [.250, -.096, -.185], .031, .019, -8, 20]],
  },
  // due file: davanti tre ciocche corte sulla guancia, dietro tre piu' lunghe che spuntano in mezzo
  folte: { piega: .008,
    blu: [[56, 29, [.300, .194, -.056], .026, .019, -8, 15], [52, 20, [.340, .164, -.064], .028, .022, -10, 20], [48, 9, [.370, .104, -.072], .031, .024, -12, 22]],
    crema: [[31, -9, [.360, .014, .034], .026, .021, -10, 32, .028], [34, -17, [.346, -.058, .030], .024, .020, -8, 32, .028], [38, -24, [.302, -.114, .020], .019, .016, -4, 30, .022], [44, -6, [.396, .066, -.066], .032, .022, -12, 24], [46, -14, [.386, -.012, -.062], .029, .021, -10, 24], [50, -22, [.344, -.082, -.054], .024, .018, -6, 24]],
    dietro: [[74, 2, [.312, .006, -.165], .034, .020, -8, 20], [78, -16, [.250, -.096, -.185], .031, .019, -8, 20]],
  },
  // due lame grandi che salgono verso gli occhi e una piccola sotto: viso a V
  boss: {
    blu: [[54, 28, [.316, .234, -.070], .031, .020, -14, 26], [48, 14, [.376, .190, -.086], .038, .024, -18, 30]],
    crema: [[32, -8, [.424, .122, -.066], .040, .027, -20, 36], [36, -17, [.392, .010, -.052], .031, .023, -14, 36], [44, -22, [.312, -.072, -.040], .019, .016, -4, 28]],
    dietro: [[74, 4, [.312, .028, -.170], .034, .020, -10, 26], [78, -14, [.254, -.074, -.190], .031, .019, -10, 26]],
  },
};
/** Come ogni gruppo esce dalla pelle: [profondita' della radice, quanto sta staccato (metri), da che punto a che punto della lunghezza esce, quanto e' inclinata a tegola (gradi)]. Le ciocche crema passano sopra, quelle di dietro spuntano da sotto. */
const STACCO = { crema: [-.008, .002, .02, .52, 22], blu: [-.010, -.002, .04, .55, 16], dietro: [-.030, .000, .15, .80, 0] };

/** Curva di Bezier a quattro punti. */
const bez = (a, b, c, d, u) => { const w = 1 - u; return V(0, 0, 0).addScaledVector(a, w * w * w).addScaledVector(b, 3 * w * w * u).addScaledVector(c, 3 * w * u * u).addScaledVector(d, u * u * u); };
const unione = (a, b, k) => { const h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * .25; };

/** Prepara lo scheletro e dice dov'e' il confine dei colori: sulla guancia segue il bordo delle ciocche crema, cosi' la riga sale e diventa punta. */
export function basette(m, stile, { testaD, raggio, dir, confine: conf0 }) {
  const ST = typeof stile === 'object' ? stile : BASETTE[stile]; if (!ST) throw new Error(`basette sconosciute: ${stile}. Ci sono: ${Object.keys(BASETTE).join(', ')}`);
  const pelN = q => { const h = .006, e = k => { const b = q.slice(), c = q.slice(); b[k] += h; c[k] -= h; return testaD(b) - testaD(c); }; return V(e(0), e(1), e(2)).normalize(); };
  const sulla = (f, l, h) => { const g = f * G, y = l * G, R = raggio(1, g, y) + h, d = dir(g, y); return V(d[0] * R, d[1] * R, d[2] * R); }, SU = V(0, 1, 0);
  const NA = 16;

  /** Lo scheletro di una ciocca: una curva che parte dentro la guancia, la segue e si stacca girando in su. */
  const ciocca = ([f, l, punta, larga, spessa, parte, gira, alza = 0], [fondo, stacco, da, a, tegola]) => {
    const A = sulla(f, l, -.006), N0 = pelN(A.toArray()), Z = V(...punta), D = Z.clone().sub(A), L = D.length(), T0 = D.clone().addScaledVector(N0, -D.dot(N0)).normalize(); let B0 = V(0, 0, 0).crossVectors(N0, T0); if (B0.dot(SU) < 0) B0.negate();
    T0.multiplyScalar(cos(parte * G)).addScaledVector(B0, sin(parte * G)); const d = D.clone().normalize(), U = SU.clone().addScaledVector(d, -SU.dot(d)).normalize(), T1 = d.clone().multiplyScalar(cos(gira * G)).addScaledVector(U, sin(gira * G));
    const P1 = A.clone().addScaledVector(T0, L * .42), P2 = Z.clone().addScaledVector(T1, -L * .36), W = u => larga * mix(.50, 1, sfuma(0, .36, u)) * pow(max(0, 1 - pow(u, 2.3)), .92) + .0046, H = u => spessa * mix(.40, 1, sfuma(0, .42, u)) * pow(max(0, 1 - pow(u, 2.5)), .90) + .0046;
    const C = Array.from({ length: NA + 1 }, (_, i) => { const u = i / NA, c = bez(A, P1, P2, Z, u), q = c.toArray(), alto = mix(fondo, H(u) * .62 + stacco * sfuma(.25, .7, u) + alza * sfuma(.35, .85, u), sfuma(da, a, u)), e = testaD(q); return e < alto ? c.addScaledVector(pelN(q), alto - e) : c; });
    const Tn = C.map((_, i) => C[min(NA, i + 1)].clone().sub(C[max(0, i - 1)]).normalize()), Nn = C.map((c, i) => { const n = pelN(c.toArray()); return n.addScaledVector(Tn[i], -n.dot(Tn[i])).normalize(); }), Bn = C.map((_, i) => { const b = V(0, 0, 0).crossVectors(Nn[i], Tn[i]); if (b.dot(SU) < 0) b.negate(); const a = (tegola || 0) * G * sfuma(.08, .45, i / NA), n = Nn[i].clone(); Nn[i].multiplyScalar(cos(a)).addScaledVector(b, sin(a)); return b.multiplyScalar(cos(a)).addScaledVector(n, -sin(a)); });
    // la ciocca intera ruota attorno alla radice: su/giu' nel suo piano, dentro/fuori rispetto alla testa
    const O = C[2].clone(), corda = Z.clone().sub(O).normalize(), n0 = Nn[NA >> 1].clone(); n0.addScaledVector(corda, -n0.dot(corda)).normalize(); const b0 = V(0, 0, 0).crossVectors(n0, corda), segno = b0.dot(SU) < 0 ? -1 : 1;
    const R = Array.from({ length: NA + 1 }, (_, i) => [W(i / NA), H(i / NA)]), c = C.map(x => x.toArray()), t = Tn.map(x => x.toArray()), n = Nn.map(x => x.toArray()), b = Bn.map(x => x.toArray());
    /** Distanza dalla ciocca (sezione a lente, con tre solchi di pelo) e a che punto della sua lunghezza siamo. */
    const dist = p => { let best = 1e9, bi = 0, bu = 0; for (let i = 0; i < NA; i++) { const a = c[i], e = c[i + 1], x = e[0] - a[0], y = e[1] - a[1], z = e[2] - a[2], u = clamp(((p[0] - a[0]) * x + (p[1] - a[1]) * y + (p[2] - a[2]) * z) / (x * x + y * y + z * z)), q = (p[0] - a[0] - x * u) ** 2 + (p[1] - a[1] - y * u) ** 2 + (p[2] - a[2] - z * u) ** 2; if (q < best) { best = q; bi = i; bu = u; } }
      const k = min(NA, bi + 1), mi = (v) => [0, 1, 2].map(j => mix(v[bi][j], v[k][j], bu)), o = mi(c), dx = p[0] - o[0], dy = p[1] - o[1], dz = p[2] - o[2], bb = mi(b), nn = mi(n), tt = mi(t), s = (bi + bu) / NA, w = mix(R[bi][0], R[k][0], bu); let h = mix(R[bi][1], R[k][1], bu);
      const x = dx * bb[0] + dy * bb[1] + dz * bb[2], y = dx * nn[0] + dy * nn[1] + dz * nn[2], z = dx * tt[0] + dy * tt[1] + dz * tt[2]; h *= 1 + .07 * cos(clamp(x / w, -1, 1) * 2.6 * PI) * sfuma(.20, .55, s) * (1 - sfuma(.60, .95, s)); const g = min(w, h), k0 = hypot(x / w, y / h, z / g), k1 = hypot(x / w / w, y / h / h, z / g / g); return [k1 < 1e-6 ? -g : k0 * (k0 - 1) / k1, s]; };
    return { dist, O, n0, b0: b0.multiplyScalar(segno), C: c, largo: larga };
  };

  /** Scolpisce un gruppo di ciocche sulla testa: rete di punti sulla forma fusa. tieni = solo dove il pelo cambia la testa; bordo(p) > 0 = da tagliare (il confine dei colori). */
  const scolpisci = (LC, bordo, h = .0056) => {
    const lo = [9, 9, 9], hi = [-9, -9, -9]; for (const q of LC) for (const c of q.C) for (let k = 0; k < 3; k++) { lo[k] = min(lo[k], c[k] - q.largo - .02); hi[k] = max(hi[k], c[k] + q.largo + .02); }
    // [distanza dal gruppo di ciocche, quanto si fonde con la pelle qui]: molto alla radice, poco verso la punta. Dove due ciocche si toccano si fa la media, se no nella piega vengono dentini
    const DD = new Float64Array(LC.length), KK = new Float64Array(LC.length), pelo = p => { let d = 9, m0 = 9; for (let i = 0; i < LC.length; i++) { const [e, u] = LC[i].dist(p); DD[i] = e; KK[i] = mix(.046, .016, sfuma(.10, .60, u)); m0 = min(m0, e); d = i ? unione(d, e, ST.piega || .011) : e; } let a = 0, b = 0; for (let i = 0; i < LC.length; i++) { const w = exp((m0 - DD[i]) / .007); a += w * KK[i]; b += w; } return [d, a / b]; };
    const campo = p => { const [d, k] = pelo(p); return unione(testaD(p), d, k); };
    // quanto un punto e' vicino al pelo: 1 = pelo, 0 = pelle nuda (li' la rete combacia con la faccia e il passaggio non si vede)
    const presa = p => { const [d, k] = pelo(p); return 1 - sfuma(.55, 1.12, d / k); };
    const n = [0, 1, 2].map(k => Math.ceil((hi[k] - lo[k]) / h) + 1), [nx, ny, nz] = n, D = new Float32Array(nx * ny * nz), id = (i, j, k) => (k * ny + j) * nx + i, W = new Int32Array(nx * ny * nz).fill(-1), P = [], N = [], BL = 4;
    for (let K = 0; K < nz; K += BL) for (let J = 0; J < ny; J += BL) for (let I = 0; I < nx; I += BL) { const c = (BL - 1) / 2, d0 = campo([lo[0] + (I + c) * h, lo[1] + (J + c) * h, lo[2] + (K + c) * h]), via = abs(d0) > h * (c + 1) * 1.7321 * 1.5; for (let k = K; k < min(nz, K + BL); k++) for (let j = J; j < min(ny, J + BL); j++) for (let i = I; i < min(nx, I + BL); i++) D[id(i, j, k)] = via ? d0 : campo([lo[0] + i * h, lo[1] + j * h, lo[2] + k * h]); }
    const grad = (p, e = .0012) => { const x = campo([p[0] + e, p[1], p[2]]) - campo([p[0] - e, p[1], p[2]]), y = campo([p[0], p[1] + e, p[2]]) - campo([p[0], p[1] - e, p[2]]), z = campo([p[0], p[1], p[2] + e]) - campo([p[0], p[1], p[2] - e]), l = hypot(x, y, z) || 1; return [[x / l, y / l, z / l], l / (2 * e)]; }, SP = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
    for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { let neg = 0; const v = [0, 1, 2, 3, 4, 5, 6, 7].map(q => D[id(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2))]); for (const x of v) if (x < 0) neg++; if (!neg || neg === 8) continue;
      const a = [0, 0, 0]; let c = 0; for (const [q, w] of SP) if (v[q] < 0 !== v[w] < 0) { const t = v[q] / (v[q] - v[w]); a[0] += mix(q & 1, w & 1, t); a[1] += mix(q >> 1 & 1, w >> 1 & 1, t); a[2] += mix(q >> 2, w >> 2, t); c++; }
      const p0 = [lo[0] + (i + a[0] / c) * h, lo[1] + (j + a[1] / c) * h, lo[2] + (k + a[2] / c) * h]; let p = p0, g; for (let z = 0; z < 3; z++) { g = grad(p); const d = clamp(campo(p) / max(.4, g[1]), -h, h); p = p.map((x, q) => x - g[0][q] * d); }
      // nelle pieghe strette il punto non salta dall'altra parte, e la luce passa morbida
      const via = hypot(p[0] - p0[0], p[1] - p0[1], p[2] - p0[2]), fr = min(1, .6 * h / (via || 1)); p = p.map((x, q) => mix(p0[q], x, fr)); g = grad(p, .0032); W[id(i, j, k)] = P.length; P.push(p); N.push(g[0]); }
    // si tengono solo i triangoli dove il pelo cambia la testa, poi si taglia lungo il confine dei colori
    const PR = P.map(presa), tieni = PR.map(v => v > 0), B = P.map(p => bordo ? bordo(p) : -1), I = []; const taglia = new Map(), mezzo = (a, b) => { const k = a < b ? a + '_' + b : b + '_' + a; let i = taglia.get(k); if (i === undefined) { const t = B[a] / (B[a] - B[b]); i = P.length; P.push([0, 1, 2].map(q => mix(P[a][q], P[b][q], t))); const x = [0, 1, 2].map(q => mix(N[a][q], N[b][q], t)), l = hypot(...x) || 1; N.push(x.map(v => v / l)); PR.push(mix(PR[a], PR[b], t)); B.push(0); tieni.push(true); taglia.set(k, i); } return i; };
    const tri = (a, b, c) => { if (!(tieni[a] || tieni[b] || tieni[c])) return; const A = P[a], x = [0, 1, 2].map(q => P[b][q] - A[q]), y = [0, 1, 2].map(q => P[c][q] - A[q]), n = [0, 1, 2].map(q => N[a][q] + N[b][q] + N[c][q]); if ((x[1] * y[2] - x[2] * y[1]) * n[0] + (x[2] * y[0] - x[0] * y[2]) * n[1] + (x[0] * y[1] - x[1] * y[0]) * n[2] < 0) [b, c] = [c, b];
      const v = [a, b, c], f = v.map(i => B[i] > 0), q = f.filter(Boolean).length; if (!q) { I.push(a, b, c); return; } if (q === 3) return; const r = f.indexOf(q === 1), u = v[r], w = v[(r + 1) % 3], z = v[(r + 2) % 3], e1 = mezzo(u, w), e2 = mezzo(u, z); if (q === 1) I.push(e1, w, z, e1, z, e2); else I.push(u, e1, e2); };
    const quad = (a, b, c, d) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; tri(a, b, c); tri(a, c, d); };
    for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const d = D[id(i, j, k)] < 0; if (d !== D[id(i + 1, j, k)] < 0) quad(W[id(i, j - 1, k - 1)], W[id(i, j, k - 1)], W[id(i, j, k)], W[id(i, j - 1, k)]); if (d !== D[id(i, j + 1, k)] < 0) quad(W[id(i - 1, j, k - 1)], W[id(i, j, k - 1)], W[id(i, j, k)], W[id(i - 1, j, k)]); if (d !== D[id(i, j, k + 1)] < 0) quad(W[id(i - 1, j - 1, k)], W[id(i, j - 1, k)], W[id(i, j, k)], W[id(i - 1, j, k)]); }
    // via i punti che non servono
    const usa = new Map(), Q = [], M = [], S = []; for (let i = 0; i < I.length; i++) { let k = usa.get(I[i]); if (k === undefined) { usa.set(I[i], k = Q.length); Q.push(P[I[i]]); M.push(N[I[i]]); S.push(PR[I[i]]); } I[i] = k; }
    // nelle pieghe fra due ciocche si liscia un poco, se no restano sfilacciate
    const VI = Q.map(() => new Set()); for (let i = 0; i < I.length; i += 3) for (let a = 0; a < 3; a++) { VI[I[i + a]].add(I[i + (a + 1) % 3]); VI[I[i + a]].add(I[i + (a + 2) % 3]); } const FI = Q.map(p => { let d = 9, d2 = 9; for (const c of LC) { const [e] = c.dist(p); if (e < d) { d2 = d; d = e; } else d2 = min(d2, e); } return LC.length > 1 ? .6 * (1 - sfuma(.003, .013, d2 - d)) : 0; });
    for (let g = 0; g < 4; g++) for (const A of [Q, M]) { const B = A.map((p, i) => { if (FI[i] < .02 || !VI[i].size) return p; const c = [0, 0, 0]; for (const j of VI[i]) for (let k = 0; k < 3; k++) c[k] += A[j][k]; return p.map((v, k) => mix(v, c[k] / VI[i].size, FI[i])); }); B.forEach((v, i) => { A[i] = v; }); }
    for (const n of M) { const l = hypot(...n) || 1; n[0] /= l; n[1] /= l; n[2] /= l; } return { P: Q, N: M, S, I };
  };

  /** Le normali di una rete di triangoli (somma delle facce). */
  const normali = (P, I) => { const N = new Float64Array(P.length); for (let i = 0; i < I.length; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const k of [a, b, c]) { N[k] += x; N[k + 1] += y; N[k + 2] += z; } } for (let i = 0; i < N.length; i += 3) { const l = hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; } return N; };

  /** Da rete ferma a pezzo vivo: ogni punto sa a quali ciocche appartiene e a che altezza sta. s = lato (1 sinistra sua, -1 destra). */
  const vivo = (LC, R, s, sfasa) => {
    const n = R.P.length, P0 = new Float64Array(n * 3), N0 = new Float64Array(n * 3); R.P.forEach((p, i) => { for (let k = 0; k < 3; k++) { P0[i * 3 + k] = p[k] + R.N[i][k] * .0012 * R.S[i]; N0[i * 3 + k] = R.N[i][k]; } });
    const nl = LC.length; for (let i = 0; i < n; i++) { let q = null, d = 9, d2 = 9, u = 0; for (const c of LC) { const [e, v] = c.dist(R.P[i]); if (e < d) { d2 = d; d = e; u = v; q = c; } else d2 = min(d2, e); } if (u > .80 && d < .004) { const x = (u - .80) / .20, j = min(NA - 1, u * NA | 0), f = u * NA - j, k = 1 - .86 * pow(x, 1.6) * sfuma(.003, .016, d2 - d); for (let c = 0; c < 3; c++) { const a = mix(q.C[j][c], q.C[j + 1][c], f); P0[i * 3 + c] = a + (P0[i * 3 + c] - a) * k; } } }
    const PE = new Float32Array(n * nl), QU = new Float32Array(n * nl), UU = new Float32Array(n * nl), FL = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const p = R.P[i]; let S = 0; for (let j = 0; j < nl; j++) { const [d, u] = LC[j].dist(p), w = d <= 0 ? 1 : exp(-pow(d / .012, 2)), x = clamp((u - .08) / .92); PE[i * nl + j] = w; QU[i * nl + j] = pow(x, 1.3); UU[i * nl + j] = x; S += w; } if (S > 1) for (let j = 0; j < nl; j++) PE[i * nl + j] /= S; const r = hypot(...p); FL[i * 3] = Math.atan2(p[0], p[2]); FL[i * 3 + 1] = Math.asin(p[1] / r); FL[i * 3 + 2] = 1 - sfuma(.012, .06, testaD(p)); }
    // dove ogni ciocca si stacca dalla guancia: quando la guancia si muove, la ciocca le va dietro intera
    const PO = LC.map(q => { const p = q.C[6], r = hypot(...p); return [Math.atan2(p[0], p[2]), Math.asin(p[1] / r)]; });
    const M0 = normali(P0, R.I), PP = new Float64Array(n * 3), g = new T.BufferGeometry(), pos = new Float32Array(R.I.length * 3), nor = new Float32Array(R.I.length * 3); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.BufferAttribute(nor, 3));
    // trucco da cartone animato: quando la testa e' girata, le ciocche del lato lontano si aprono verso fuori, se no di loro si vede solo la gobba; oltre i 35-40 gradi rientrano, se no accanto all'occhio spuntano solo le puntine. m.occhio = dov'e' la camera (lo scrive il palco)
    const lontano = () => { if (!m.occhio) return 0; const c = V(...m.occhio).applyMatrix4(m.nodi.cranio.matrixWorld.clone().invert()), a = -s * Math.atan2(c.x, c.z) / G; return sfuma(-6, 32, a) * (1 - sfuma(32, 46, a)); };
    const cen = (nl - 1) / 2, molle = (x, giu, su) => x < 0 ? -giu * Math.tanh(-x / giu) : su * Math.tanh(x / su);
    return t => {
      const b = m.bas?.[s] || {}, via = lontano(), due = (v, k) => Array.isArray(v) ? v[k] : v || 0, aria = 1 + 1.6 * (m.vento || 0), pi = b.piega || [[0, 0, 0], [0, 0, 0]], RT = LC.map((q, j) => {
        const c = nl > 1 ? (cen - j) / cen : 0, f = sfasa + j * .13 + (s < 0 ? .31 : 0), gira = (k, tardi) => { const la = V(pi[k][0], pi[k][1] * s, pi[k][2] * s), on = 2 * PI * (t / 2 - f - tardi), su = due(b.su, k) * (1 - .12 * c) + due(b.apri, k) * 12 * c + aria * (2.5 * sin(on) + 1.0 * sin(2 * on + 1)), fu = due(b.fuori, k) + due(b.apri, k) * 4 + via * 24 + aria * 1.6 * sin(on + 1.6); return q.n0.clone().multiplyScalar(molle(su + la.dot(q.n0), 26, 26) * G).addScaledVector(q.b0, -molle(fu - la.dot(q.b0), 9, 30) * G); };
        return { O: q.O, a: gira(0, 0), z: gira(1, .16) }; });
      const gon = due(b.gonfia, 0); let PK = null; if (m.suPelle) { m.suPelle.prepara(); PK = PO.map(([f, l]) => m.suPelle(f * s, l)); }
      for (let i = 0; i < n; i++) { const x = P0[i * 3], y = P0[i * 3 + 1], z = P0[i * 3 + 2]; let X = x, Y = y, Z = z, tot = 0, cx0 = 0, cy0 = 0, cz0 = 0, cw = 0; for (let j = 0; j < nl; j++) { const w = PE[i * nl + j]; if (w < .004) continue; const q = QU[i * nl + j], u = UU[i * nl + j], r = RT[j], ax = mix(r.a.x, r.z.x, u) * q, ay = mix(r.a.y, r.z.y, u) * q, az = mix(r.a.z, r.z.z, u) * q, an = hypot(ax, ay, az), px = x - r.O.x, py = y - r.O.y, pz = z - r.O.z; let dx = 0, dy = 0, dz = 0; if (an > 1e-6) { const kx = ax / an, ky = ay / an, kz = az / an, sa = sin(an), ca = 1 - cos(an), cx = ky * pz - kz * py, cy = kz * px - kx * pz, cz = kx * py - ky * px, dt = kx * px + ky * py + kz * pz; dx = cx * sa + (kx * dt - px) * ca; dy = cy * sa + (ky * dt - py) * ca; dz = cz * sa + (kz * dt - pz) * ca; } X += w * dx; Y += w * dy; Z += w * dz; tot += w * u * (1 - u) * 4; if (PK) { cx0 += PK[j][0] * w; cy0 += PK[j][1] * w; cz0 += PK[j][2] * w; cw += w; } }
        if (gon) { const k = gon * .012 * tot; X += N0[i * 3] * k; Y += N0[i * 3 + 1] * k; Z += N0[i * 3 + 2] * k; }
        if (PK) { const k = FL[i * 3 + 2]; let a = 0, c = 0, d = 0; if (k > .01) { const e = m.suPelle(FL[i * 3] * s, FL[i * 3 + 1]); a = e[0] * k; c = e[1] * k; d = e[2] * k; } if (cw > .01) { const h = (1 - k) / cw * min(1, cw); a += cx0 * h; c += cy0 * h; d += cz0 * h; } X += a * s; Y += c; Z += d; }
        PP[i * 3] = X; PP[i * 3 + 1] = Y; PP[i * 3 + 2] = Z; }
      const M1 = normali(PP, R.I), I = R.I; for (let t0 = 0; t0 < I.length; t0 += 3) for (let k = 0; k < 3; k++) { const q = I[t0 + (s < 0 && k ? 3 - k : k)] * 3, o = (t0 + k) * 3; let a = N0[q] + M1[q] - M0[q], c = N0[q + 1] + M1[q + 1] - M0[q + 1], d = N0[q + 2] + M1[q + 2] - M0[q + 2]; const l = hypot(a, c, d) || 1; pos[o] = PP[q] * s; pos[o + 1] = PP[q + 1]; pos[o + 2] = PP[q + 2]; nor[o] = a / l * s; nor[o + 1] = c / l; nor[o + 2] = d / l; }
      return g;
    };
  };

  const LL = Object.fromEntries(Object.keys(STACCO).map(n => [n, (ST[n] || []).map(q => ciocca(q, STACCO[n]))]));
  // il confine: fino alla radice e' quello del muso, poi sale col bordo di sopra delle ciocche crema (vince la piu' alta)
  const ORLI = LL.crema.map((c, i) => { const A = c.C.map(p => { const r = hypot(...p); return [Math.atan2(p[0], p[2]) / G, Math.asin(p[1] / r) / G, r]; }), [da, , , larga] = ST.crema[i]; return f => { let i = 1; while (i < NA && A[i][0] < f) i++; const a = A[i - 1], b = A[i], u = clamp((f - a[0]) / (b[0] - a[0] || 1)); return [sfuma(da - 3, da + 15, f), mix(a[1], b[1], u) + (.62 * larga) / mix(a[2], b[2], u) / G]; }; });
  const conf = (f, cade) => { f = abs(f); const a = conf0(cade ? f : min(f, 69)); let m = a, primo = true; for (const o of ORLI) { const [k0, e] = o(f), k = k0 * (cade ? 1 - sfuma(70, 76, f) : 1), v = mix(a, e, k); m = primo ? v : max(m, v); primo = false; } return m; }, confine = f => conf(f, true);
  const oltre = p => { const r = hypot(...p); return Math.asin(p[1] / r) / G - conf(Math.atan2(p[0], p[2]) / G, false); }, K = { su: 'cranio', alfa: 1, lucido: .06, viso: true };
  const gruppi = [['dietro', 'azzurro', null, .1], ['blu', 'azzurro', p => -oltre(p) - testaD(p) * 1400, .35], ['crema', 'bianco', p => oltre(p) - testaD(p) * 1400, 0]];
  /** Attacca le ciocche al modello (dopo la faccia). Sono parte 'testa' come la pelle: cosi' nessun modo di disegno ci tira una riga in mezzo. */
  const attacca = () => { for (const [nome, colore, bordo, sfasa] of gruppi) { const LC = LL[nome]; if (!LC.length) continue; const R = scolpisci(LC, bordo); m.basN = { ...(m.basN || {}), [nome]: [R.P.length, R.I.length / 3] }; for (const s of [1, -1]) { const f = vivo(LC, R, s, sfasa); f.basetta = nome; m.p('testa', colore, f(0), { ...K, vivo: f }); } } };
  return { confine, attacca };
}
