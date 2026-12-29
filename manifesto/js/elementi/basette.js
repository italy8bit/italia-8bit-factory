// [PROPOSTA] Le basette di Alex: ciuffi scolpiti insieme alla guancia (una pelle sola, con spessore), che poi si muovono con la faccia e con la testa.
// Si scolpiscono una volta quando nasce Alex; a ogni fotogramma si piegano soltanto (stesso numero di vertici, lo vuole il motore).
//   E.alex({ ricco: 1, basette: 'corte' })     ritoccate | corte | soffici     (senza basette: quelle della quindicesima prova)
// Regola di Andrei (diciassettesima prova): a riposo la testa non diventa piu' larga di prima (e nelle facce forti al massimo del 4%), ciuffi piccoli e punte morbide. Le tre grandi della sedicesima (morbide, folte, boss) sono scartate.
// Come si muovono lo decide m.bas (numeri dalla faccia, in alex.js) e, se la scena usa E.peloVivo, anche il contraccolpo dei movimenti della testa.
import { T } from '../forme.js';
import { mix, clamp } from '../palco.js';
const V = (x, y, z) => new T.Vector3(x, y, z), G = Math.PI / 180, { sin, cos, abs, PI, min, max, pow, exp, hypot } = Math;
const sfuma = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); };

/** Ogni ciocca: [giro e altezza della radice in gradi (0 = naso, 90 = orecchio), punta [x, y, z] in metri dal centro della testa, larga, spessa, parte (gradi: negativo = prima scende lungo la guancia), gira (gradi: quanto la punta va in su)].
 *  Dall'alto in basso. dietro = le ciocche blu, piatte, che spuntano sotto. cono = da 0 (ciocca lunga a lama) a 1 (ciuffo a triangolo, base larga); punta = raggio della punta in metri (.004 = affilata, .008 = tonda); piega = quanto si fondono due ciocche vicine.
 *  Per non allargare la faccia le punte non passano x = .350 (quelle di prima arrivano a .366, ma piu' basse e piu' indietro). */
const DIETRO = [[74, 2, [.300, .000, -.160], .036, .010, -4, 14], [78, -18, [.250, -.104, -.176], .034, .010, -4, 14]];
export const BASETTE = {
  // le stesse di prima, stesso posto e stessa larghezza: punte morbide e appena in su
  ritoccate: { cono: .8, punta: .0062, piega: .011, dietro: DIETRO,
    blu: [[60, 26, [.308, .134, -.050], .036, .014, 0, 12], [57, 11, [.340, .056, -.064], .040, .015, -2, 14]],
    crema: [[48, -9, [.350, -.014, -.034], .043, .016, -2, 14], [50, -25, [.318, -.100, -.046], .034, .013, 0, 12]] },
  // un ciuffo blu e due bianchi, piu' piccoli: la testa resta sempre piu' stretta di prima
  corte: { cono: .9, punta: .0066, piega: .011, dietro: [[76, 2, [.276, -.014, -.168], .036, .010, -4, 14], [80, -18, [.232, -.108, -.182], .034, .010, -4, 14]],
    blu: [[60, 18, [.312, .094, -.050], .040, .015, 0, 16]],
    crema: [[50, -9, [.328, -.004, -.026], .042, .016, 0, 18], [53, -26, [.296, -.090, -.034], .032, .013, 0, 16]] },
  // tanti ciuffetti piccoli, tre blu e tre bianchi
  soffici: { cono: .9, punta: .0058, piega: .008, dietro: DIETRO,
    blu: [[62, 34, [.284, .176, -.044], .024, .011, 0, 12], [60, 23, [.312, .122, -.052], .027, .012, 0, 14], [58, 11, [.328, .062, -.058], .029, .013, 0, 14]],
    crema: [[48, -7, [.342, .006, -.030], .034, .014, -2, 16], [51, -19, [.330, -.056, -.036], .031, .013, 0, 14], [55, -31, [.290, -.114, -.042], .025, .011, 0, 12]] },
};
/** Per ogni gruppo: [quanto sta staccato dalla pelle (metri), quanto e' inclinato a tegola (gradi), raggio della punta se e' diverso]. Il bianco passa sopra, dietro spunta da sotto. */
const GRUPPI = { crema: [.002, 22], blu: [-.002, 16], dietro: [0, 0, .0040] };
/** Quanto si muovono al massimo, in gradi: su e giu', e lontano dalla testa (poco, se no quando si arrabbia la faccia si allarga). */
const SALE = 9, APRE = 5;

/** Curva di Bezier a quattro punti. */
const bez = (a, b, c, d, u) => { const w = 1 - u; return V(0, 0, 0).addScaledVector(a, w * w * w).addScaledVector(b, 3 * w * w * u).addScaledVector(c, 3 * w * u * u).addScaledVector(d, u * u * u); };
const unione = (a, b, k) => { const h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * .25; };

/** Prepara le ciocche. Torna il confine dei colori (quello della faccia, non cambia) e attacca(), che le scolpisce e le mette sul modello. */
export function basette(m, stile, { testaD, raggio, dir, confine: conf0 }) {
  const ST = typeof stile === 'object' ? stile : BASETTE[stile]; if (!ST) throw new Error(`basette sconosciute: ${stile}. Ci sono: ${Object.keys(BASETTE).join(', ')}`);
  const pelN = q => { const h = .006, e = k => { const b = q.slice(), c = q.slice(); b[k] += h; c[k] -= h; return testaD(b) - testaD(c); }; return V(e(0), e(1), e(2)).normalize(); };
  const sulla = (f, l, h) => { const g = f * G, y = l * G, R = raggio(1, g, y) + h, d = dir(g, y); return V(d[0] * R, d[1] * R, d[2] * R); }, SU = V(0, 1, 0);
  const NA = 18, CO = ST.cono, [pW, eW, pH, eH] = [mix(2.3, 1.35, CO), mix(.92, 1, CO), mix(2.5, 1.5, CO), mix(.90, .95, CO)];

  /** Lo scheletro di una ciocca: una curva che parte da sotto la pelle della guancia, la segue uscendo piano (cosi' alla radice non c'e' gobba) e si stacca girando in su. */
  const ciocca = ([f, l, punta, larga, spessa, parte, gira], [stacco, tegola, RP = ST.punta]) => {
    const A = sulla(f, l, -.006), N0 = pelN(A.toArray()), Z = V(...punta), D = Z.clone().sub(A), L = D.length(), T0 = D.clone().addScaledVector(N0, -D.dot(N0)).normalize(); let B0 = V(0, 0, 0).crossVectors(N0, T0); if (B0.dot(SU) < 0) B0.negate();
    T0.multiplyScalar(cos(parte * G)).addScaledVector(B0, sin(parte * G)); const d = D.clone().normalize(), U = SU.clone().addScaledVector(d, -SU.dot(d)).normalize(), T1 = d.clone().multiplyScalar(cos(gira * G)).addScaledVector(U, sin(gira * G));
    const P1 = A.clone().addScaledVector(T0, L * .42), P2 = Z.clone().addScaledVector(T1, -L * .36), W = u => larga * mix(.50, 1, sfuma(0, .36, u)) * pow(max(0, 1 - pow(u, pW)), eW) + RP, H = u => spessa * mix(.40, 1, sfuma(0, .42, u)) * pow(max(0, 1 - pow(u, pH)), eH) + RP;
    const C = Array.from({ length: NA + 1 }, (_, i) => { const u = i / NA, c = bez(A, P1, P2, Z, u), q = c.toArray(), alto = mix(-H(0) - .006, H(u) * .62 + stacco * sfuma(.25, .7, u), sfuma(0, .80, u)), e = testaD(q), segue = e < alto ? 1 : 1 - sfuma(.10, .62, u); return segue ? c.addScaledVector(pelN(q), (alto - e) * segue) : c; });
    const Tn = C.map((_, i) => C[min(NA, i + 1)].clone().sub(C[max(0, i - 1)]).normalize()), Nn = C.map((c, i) => { const n = pelN(c.toArray()); return n.addScaledVector(Tn[i], -n.dot(Tn[i])).normalize(); }), Bn = C.map((_, i) => { const b = V(0, 0, 0).crossVectors(Nn[i], Tn[i]); if (b.dot(SU) < 0) b.negate(); const a = tegola * G * sfuma(.08, .45, i / NA), n = Nn[i].clone(); Nn[i].multiplyScalar(cos(a)).addScaledVector(b, sin(a)); return b.multiplyScalar(cos(a)).addScaledVector(n, -sin(a)); });
    // la ciocca intera ruota attorno alla radice: su/giu' nel suo piano, dentro/fuori rispetto alla testa
    const O = C[2].clone(), corda = Z.clone().sub(O).normalize(), n0 = Nn[NA >> 1].clone(); n0.addScaledVector(corda, -n0.dot(corda)).normalize(); const b0 = V(0, 0, 0).crossVectors(n0, corda), segno = b0.dot(SU) < 0 ? -1 : 1;
    const R = Array.from({ length: NA + 1 }, (_, i) => [W(i / NA), H(i / NA)]), c = C.map(x => x.toArray()), t = Tn.map(x => x.toArray()), n = Nn.map(x => x.toArray()), b = Bn.map(x => x.toArray());
    /** Distanza dalla ciocca (sezione a lente, con tre solchi di pelo) e a che punto della sua lunghezza siamo. */
    const dist = p => { let best = 1e9, bi = 0, bu = 0; for (let i = 0; i < NA; i++) { const a = c[i], e = c[i + 1], x = e[0] - a[0], y = e[1] - a[1], z = e[2] - a[2], u = clamp(((p[0] - a[0]) * x + (p[1] - a[1]) * y + (p[2] - a[2]) * z) / (x * x + y * y + z * z)), q = (p[0] - a[0] - x * u) ** 2 + (p[1] - a[1] - y * u) ** 2 + (p[2] - a[2] - z * u) ** 2; if (q < best) { best = q; bi = i; bu = u; } }
      const k = min(NA, bi + 1), mi = (v) => [0, 1, 2].map(j => mix(v[bi][j], v[k][j], bu)), o = mi(c), dx = p[0] - o[0], dy = p[1] - o[1], dz = p[2] - o[2], bb = mi(b), nn = mi(n), tt = mi(t), s = (bi + bu) / NA, w = mix(R[bi][0], R[k][0], bu); let h = mix(R[bi][1], R[k][1], bu);
      const x = dx * bb[0] + dy * bb[1] + dz * bb[2], y = dx * nn[0] + dy * nn[1] + dz * nn[2], z = dx * tt[0] + dy * tt[1] + dz * tt[2]; h *= 1 + .07 * cos(clamp(x / w, -1, 1) * 2.6 * PI) * sfuma(.20, .55, s) * (1 - sfuma(.60, .95, s)); const g = min(w, h), k0 = hypot(x / w, y / h, z / g), k1 = hypot(x / w / w, y / h / h, z / g / g); const via = s > 0 ? 0 : 1.5 * max(0, -z); return [k1 < 1e-6 ? -g : k0 * (k0 - 1) / k1, s, x - w + via, -x - w + via]; };
    return { dist, O, n0, b0: b0.multiplyScalar(segno), C: c, largo: larga, fino: .86 * clamp(1 - (RP - .0046) / .003) };
  };

  /** Scolpisce un gruppo di ciocche sulla testa: rete di punti sulla forma fusa. tieni = solo dove il pelo cambia la testa; bordo(p) > 0 = da tagliare (il confine dei colori). */
  const scolpisci = (LC, bordo, h = .0056) => {
    const lo = [9, 9, 9], hi = [-9, -9, -9]; for (const q of LC) for (const c of q.C) for (let k = 0; k < 3; k++) { lo[k] = min(lo[k], c[k] - q.largo - .02); hi[k] = max(hi[k], c[k] + q.largo + .02); }
    // [distanza dal gruppo di ciocche, quanto si fonde con la pelle qui]: di piu' poco dopo la radice, meno verso la punta. Dove due ciocche si toccano si fa la media, se no nella piega vengono dentini
    const DD = new Float64Array(LC.length), KK = new Float64Array(LC.length), pelo = p => { let d = 9, m0 = 9; for (let i = 0; i < LC.length; i++) { const [e, u] = LC[i].dist(p); DD[i] = e; KK[i] = u < .22 ? mix(.010, .028, sfuma(0, .22, u)) : mix(.028, .016, sfuma(.22, .62, u)); m0 = min(m0, e); d = i ? unione(d, e, ST.piega) : e; } let a = 0, b = 0; for (let i = 0; i < LC.length; i++) { const w = exp((m0 - DD[i]) / .007); a += w * KK[i]; b += w; } return [d, a / b]; };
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
    const PR = P.map(presa), tieni = PR.map(v => v > 0), B = P.map(p => bordo ? bordo(p) : -1), I = [], J = []; const taglia = new Map(), mezzo = (a, b) => { const k = a < b ? a + '_' + b : b + '_' + a; let i = taglia.get(k); if (i === undefined) { const t = B[a] / (B[a] - B[b]); i = P.length; P.push([0, 1, 2].map(q => mix(P[a][q], P[b][q], t))); const x = [0, 1, 2].map(q => mix(N[a][q], N[b][q], t)), l = hypot(...x) || 1; N.push(x.map(v => v / l)); PR.push(mix(PR[a], PR[b], t)); B.push(0); tieni.push(true); taglia.set(k, i); } return i; };
    const tri = (a, b, c) => { if (!(tieni[a] || tieni[b] || tieni[c])) return; const A = P[a], x = [0, 1, 2].map(q => P[b][q] - A[q]), y = [0, 1, 2].map(q => P[c][q] - A[q]), n = [0, 1, 2].map(q => N[a][q] + N[b][q] + N[c][q]); if ((x[1] * y[2] - x[2] * y[1]) * n[0] + (x[2] * y[0] - x[0] * y[2]) * n[1] + (x[0] * y[1] - x[1] * y[0]) * n[2] < 0) [b, c] = [c, b];
      const v = [a, b, c], f = v.map(i => B[i] > 0), q = f.filter(Boolean).length; if (!q) { I.push(a, b, c); return; } if (q === 3) { J.push(a, b, c); return; } const r = f.indexOf(q === 1), u = v[r], w = v[(r + 1) % 3], z = v[(r + 2) % 3], e1 = mezzo(u, w), e2 = mezzo(u, z); const uno = [u, e1, e2], due = [e1, w, z, e1, z, e2]; I.push(...(q === 1 ? due : uno)); J.push(...(q === 1 ? uno : due)); };
    const quad = (a, b, c, d) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; tri(a, b, c); tri(a, c, d); };
    for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const d = D[id(i, j, k)] < 0; if (d !== D[id(i + 1, j, k)] < 0) quad(W[id(i, j - 1, k - 1)], W[id(i, j, k - 1)], W[id(i, j, k)], W[id(i, j - 1, k)]); if (d !== D[id(i, j + 1, k)] < 0) quad(W[id(i - 1, j, k - 1)], W[id(i, j, k - 1)], W[id(i, j, k)], W[id(i - 1, j, k)]); if (d !== D[id(i, j, k + 1)] < 0) quad(W[id(i - 1, j - 1, k)], W[id(i, j - 1, k)], W[id(i, j, k)], W[id(i - 1, j, k)]); }
    // via i punti che non servono
    const stringi = (I, P, N, PR) => { const usa = new Map(), Q = [], M = [], S = [], O = I.map(i => { let k = usa.get(i); if (k === undefined) { usa.set(i, k = Q.length); Q.push(P[i]); M.push(N[i]); S.push(PR[i]); } return k; }); return { P: Q, N: M, S, I: O }; };
    const dentro = I.length, tutto = stringi([...I, ...J], P, N, PR), { P: Q, N: M, S } = tutto, TI = tutto.I;
    // nelle pieghe fra due ciocche si liscia un poco, se no restano sfilacciate
    const VI = Q.map(() => new Set()); for (let i = 0; i < TI.length; i += 3) for (let a = 0; a < 3; a++) { VI[TI[i + a]].add(TI[i + (a + 1) % 3]); VI[TI[i + a]].add(TI[i + (a + 2) % 3]); } const FI = Q.map(p => { let d = 9, d2 = 9; for (const c of LC) { const [e] = c.dist(p); if (e < d) { d2 = d; d = e; } else d2 = min(d2, e); } return LC.length > 1 ? .6 * (1 - sfuma(.003, .013, d2 - d)) : 0; });
    for (let g = 0; g < 4; g++) for (const A of [Q, M]) { const B = A.map((p, i) => { if (FI[i] < .02 || !VI[i].size) return p; const c = [0, 0, 0]; for (const j of VI[i]) for (let k = 0; k < 3; k++) c[k] += A[j][k]; return p.map((v, k) => mix(v, c[k] / VI[i].size, FI[i])); }); B.forEach((v, i) => { A[i] = v; }); }
    for (const n of M) { const l = hypot(...n) || 1; n[0] /= l; n[1] /= l; n[2] /= l; } return [TI.slice(0, dentro), TI.slice(dentro)].map(I => stringi(I, Q, M, S));
  };

  /** Le normali di una rete di triangoli (somma delle facce). */
  const normali = (P, I) => { const N = new Float64Array(P.length); for (let i = 0; i < I.length; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const k of [a, b, c]) { N[k] += x; N[k + 1] += y; N[k + 2] += z; } } for (let i = 0; i < N.length; i += 3) { const l = hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; } return N; };

  /** Da rete ferma a pezzo vivo: ogni punto sa a quali ciocche appartiene e a che altezza sta. s = lato (1 sinistra sua, -1 destra). */
  const vivo = (LC, R, s, sfasa) => {
    const n = R.P.length, P0 = new Float64Array(n * 3), N0 = new Float64Array(n * 3); R.P.forEach((p, i) => { for (let k = 0; k < 3; k++) { P0[i * 3 + k] = p[k] + R.N[i][k] * .0012 * R.S[i]; N0[i * 3 + k] = R.N[i][k]; } });
    const nl = LC.length; for (let i = 0; i < n; i++) { let q = null, d = 9, d2 = 9, u = 0; for (const c of LC) { const [e, v] = c.dist(R.P[i]); if (e < d) { d2 = d; d = e; u = v; q = c; } else d2 = min(d2, e); } if (u > .80 && d < .004) { const x = (u - .80) / .20, j = min(NA - 1, u * NA | 0), f = u * NA - j, k = 1 - q.fino * pow(x, 1.6) * sfuma(.003, .016, d2 - d); for (let c = 0; c < 3; c++) { const a = mix(q.C[j][c], q.C[j + 1][c], f); P0[i * 3 + c] = a + (P0[i * 3 + c] - a) * k; } } }
    const PE = new Float32Array(n * nl), QU = new Float32Array(n * nl), UU = new Float32Array(n * nl), FL = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const p = R.P[i]; let S = 0; for (let j = 0; j < nl; j++) { const [d, u] = LC[j].dist(p), w = d <= 0 ? 1 : exp(-pow(d / .012, 2)), x = clamp((u - .08) / .92); PE[i * nl + j] = w; QU[i * nl + j] = pow(x, 1.3); UU[i * nl + j] = x; S += w; } if (S > 1) for (let j = 0; j < nl; j++) PE[i * nl + j] /= S; const r = hypot(...p); FL[i * 3] = Math.atan2(p[0], p[2]); FL[i * 3 + 1] = Math.asin(p[1] / r); FL[i * 3 + 2] = 1 - sfuma(.012, .06, testaD(p)); }
    // dove ogni ciocca si stacca dalla guancia: quando la guancia si muove, la ciocca le va dietro intera
    const PO = LC.map(q => { const p = q.C[6], r = hypot(...p); return [Math.atan2(p[0], p[2]), Math.asin(p[1] / r)]; });
    const M0 = normali(P0, R.I), PP = new Float64Array(n * 3), g = new T.BufferGeometry(), pos = new Float32Array(R.I.length * 3), nor = new Float32Array(R.I.length * 3); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.BufferAttribute(nor, 3));
    const cen = (nl - 1) / 2, molle = (x, giu, su) => x < 0 ? -giu * Math.tanh(-x / giu) : su * Math.tanh(x / su);
    return t => {
      const b = m.bas?.[s] || {}, due = (v, k) => Array.isArray(v) ? v[k] : v || 0, aria = 1 + 1.6 * (m.vento || 0), pi = b.piega || [[0, 0, 0], [0, 0, 0]], RT = LC.map((q, j) => {
        const c = nl > 1 ? (cen - j) / cen : 0, f = sfasa + j * .13 + (s < 0 ? .31 : 0), gira = (k, tardi) => { const la = V(pi[k][0], pi[k][1] * s, pi[k][2] * s), on = 2 * PI * (t / 2 - f - tardi), su = due(b.su, k) * (1 - .12 * c) + due(b.apri, k) * 12 * c + aria * (2.5 * sin(on) + 1.0 * sin(2 * on + 1)), fu = due(b.fuori, k) + due(b.apri, k) * 4 + aria * 1.6 * sin(on + 1.6); return q.n0.clone().multiplyScalar(molle(su + la.dot(q.n0), SALE, SALE) * G).addScaledVector(q.b0, -molle(fu - la.dot(q.b0), 9, APRE) * G); };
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

  const LL = Object.fromEntries(Object.keys(GRUPPI).map(n => [n, ST[n].map(q => ciocca(q, GRUPPI[n]))]));
  // il confine dei colori e' quello della faccia, preciso; dove comincia una ciocca la riga scivola lungo il suo bordo. Cosi' il bianco della guancia non cresce
  const conf = f => conf0(min(abs(f), 69)), sopra = p => { const r = hypot(...p); return (Math.asin(p[1] / r) / G - conf(Math.atan2(p[0], p[2]) / G)) * G * r; }, vicino = (LC, p, k) => { let q = 9; for (const c of LC) q = min(q, c.dist(p)[k]); return q; }, K = { su: 'cranio', alfa: 1, lucido: .06, viso: true };
  const gruppi = [['dietro', 'azzurro', null, null, .1], ['blu', 'azzurro', 'bianco', p => unione(-sopra(p), vicino(LL.blu, p, 3), .014), .35], ['crema', 'bianco', 'azzurro', p => unione(sopra(p), vicino(LL.crema, p, 2), .014), 0]];
  /** Attacca le ciocche al modello (dopo la faccia). Sono parte 'testa' come la pelle: cosi' nessun modo di disegno ci tira una riga in mezzo. */
  const attacca = () => { for (const [nome, colore, altro, bordo, sfasa] of gruppi) { const LC = LL[nome]; if (!LC.length) continue; scolpisci(LC, bordo).forEach((R, k) => { if (!R.I.length) return; for (const s of [1, -1]) { const f = vivo(LC, R, s, sfasa); f.basetta = k ? nome + 'Pelle' : nome; m.p('testa', k ? altro : colore, f(0), { ...K, vivo: f }); } }); } };
  return { confine: conf0, attacca };
}
