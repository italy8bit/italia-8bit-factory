// LUPO MASCOTTE come superficie UNICA: testa, busto, braccia, gambe, coda e ciuffi sono forme a distanza (SDF)
// fuse con unioni morbide (smin), poi trasformate in una sola mesh con "surface nets". Niente pezzi staccati:
// le giunture sono raccordi continui. Proporzioni dalla scheda reference/lupo/lupo_master_tpose.png
// (1 unità = 1 m, altezza totale circa 1,5 m, circa 3 teste). Il lupo guarda +z, piedi a y = 0, T-pose.
// Occhi, naso, sopracciglia, sorriso, interno orecchie e bandana sono dettagli appoggiati sulla superficie.
import * as THREE from '../vendor/three/three.module.js';
import { hash, toon } from './pixel.js';

// colori fissi + i loro toni d'ombra della luce a gradini (così le ombre restano calde, mai lilla)
export const WOLF_COLORS = ['#865236', '#B38459', '#F6D7A3', '#271D19', '#E08A1C', '#c62a24', '#1c1512', '#ffffff',
  '#6a3e28', '#4e2c1c', '#8e6a44', '#d8b484', '#c09a6c', '#a07a52', '#9a1e1a', '#fff6ec'];

// ---------------------------------------------------------------- primitive SDF (iq)
function len3(x, y, z) { return Math.sqrt(x * x + y * y + z * z); }
function sdEllipsoid(px, py, pz, c, r) {
  const x = px - c[0], y = py - c[1], z = pz - c[2];
  const k0 = len3(x / r[0], y / r[1], z / r[2]), k1 = len3(x / (r[0] * r[0]), y / (r[1] * r[1]), z / (r[2] * r[2]));
  return k1 < 1e-9 ? -Math.min(...r) : k0 * (k0 - 1) / k1;
}
function sdRoundCone(px, py, pz, a, b, r1, r2) {
  const bax = b[0] - a[0], bay = b[1] - a[1], baz = b[2] - a[2];
  const l2 = bax * bax + bay * bay + baz * baz, rr = r1 - r2, a2 = l2 - rr * rr, il2 = 1 / l2;
  const pax = px - a[0], pay = py - a[1], paz = pz - a[2];
  const y = pax * bax + pay * bay + paz * baz, z = y - l2;
  const xx = pax * l2 - bax * y, xy = pay * l2 - bay * y, xz = paz * l2 - baz * y;
  const x2 = xx * xx + xy * xy + xz * xz, y2 = y * y * l2, z2 = z * z * l2;
  const k = Math.sign(rr) * rr * rr * x2;
  if (Math.sign(z) * a2 * z2 > k) return Math.sqrt(x2 + z2) * il2 - r2;
  if (Math.sign(y) * a2 * y2 < k) return Math.sqrt(x2 + y2) * il2 - r1;
  return (Math.sqrt(x2 * a2 * il2) + y * rr) * il2 - r1;
}
function smin(a, b, k) { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; }

// ---------------------------------------------------------------- il lupo (T-pose)
// Ogni parte: {tag, k (morbidezza dell'unione), f(x,y,z) -> distanza}. Le parti con k grande si fondono di più.
export function wolfParts(P = {}) {
  const parts = [];
  const E = (tag, c, r, k) => parts.push({ tag, k, f: (x, y, z) => sdEllipsoid(x, y, z, c, r) });
  const R = (tag, a, b, r1, r2, k) => parts.push({ tag, k, f: (x, y, z) => sdRoundCone(x, y, z, a, b, r1, r2) });
  const HY = 1.08;                                                    // centro della testa (scheda: testa circa 40% dell'altezza)
  // busto a pera: petto stretto, fianchi e pancia larghi; collo corto sotto la testa
  E('body', [0, 0.64, -0.01], [0.17, 0.2, 0.14], 0.0);
  E('belly', [0, 0.44, 0.0], [0.2, 0.17, 0.16], 0.12);
  E('body', [0, 0.82, -0.01], [0.12, 0.08, 0.1], 0.1);
  // testa grande e larga, guance piene, muso corto
  E('head', [0, HY, -0.01], [0.26, 0.225, 0.22], 0.1);
  E('cheek', [-0.14, HY - 0.07, 0.05], [0.13, 0.1, 0.12], 0.07);
  E('cheek', [0.14, HY - 0.07, 0.05], [0.13, 0.1, 0.12], 0.07);
  E('snout', [0, HY - 0.055, 0.17], [0.085, 0.065, 0.1], 0.06);
  // pelo spettinato: tanti ciuffi CORTI attorno alla sagoma (sopra marroni, guance in basso crema)
  const tufts = [];
  const ring = (n, a0, a1, rx, ry, len, r, tag, z = -0.02, cy = HY) => {
    for (let i = 0; i < n; i++) {
      const a = a0 + (a1 - a0) * (i + 0.5) / n, j = 0.75 + 0.5 * hash(i, n, 17);
      const bx = Math.cos(a) * rx, by = cy + Math.sin(a) * ry;
      tufts.push([tag, [bx, by, z], [bx + Math.cos(a + 0.25) * len * j, by + Math.sin(a + 0.25) * len * j, z + 0.01], r]);
    }
  };
  ring(8, 0.45, 2.7, 0.19, 0.18, 0.13, 0.05, 'hair');             // corona sopra la testa
  ring(4, -0.6, 0.3, 0.24, 0.15, 0.14, 0.05, 'hair');             // lati della testa
  ring(4, 2.85, 3.75, 0.24, 0.15, 0.14, 0.05, 'hair');
  ring(3, -0.95, -0.45, 0.22, 0.12, 0.11, 0.045, 'ctuft', 0.03);  // guance basse crema (di lato: non toccano le spalle)
  ring(3, 3.6, 4.1, 0.22, 0.12, 0.11, 0.045, 'ctuft', 0.03);
  ring(6, 0.3, 2.85, 0.17, 0.15, 0.13, 0.055, 'hair', -0.15);     // pelo dietro la testa
  for (const [tag, a, b, r] of tufts) R(tag, a, b, r, 0.008, 0.016);
  // orecchie grandi a punta, appiattite, ben fuori dal pelo
  for (const sd of [-1, 1]) {
    const a = [sd * 0.16, HY + 0.14, -0.04], b = [sd * 0.25, HY + 0.42, -0.05];
    parts.push({ tag: 'ear', k: 0.035, f: (x, y, z) => sdRoundCone(x, y, (z + 0.045) * 1.7 - 0.045, a, b, 0.105, 0.01) / 1.6 });
  }
  // braccia in T-pose: più sottili verso il polso, zampa con indice teso e pollice
  for (const sd of [-1, 1]) {
    R('arm', [sd * 0.13, 0.78, -0.01], [sd * 0.36, 0.785, 0.0], 0.065, 0.05, 0.09);
    R('arm', [sd * 0.36, 0.785, 0.0], [sd * 0.55, 0.785, 0.01], 0.05, 0.045, 0.03);
    E('paw', [sd * 0.6, 0.78, 0.015], [0.07, 0.05, 0.058], 0.035);
    R('paw', [sd * 0.63, 0.785, 0.03], [sd * 0.715, 0.79, 0.035], 0.024, 0.02, 0.02);
    R('paw', [sd * 0.59, 0.81, 0.05], [sd * 0.625, 0.84, 0.06], 0.02, 0.016, 0.02);
  }
  // gambe corte e grosse, piedi grandi crema un po' divaricati
  for (const sd of [-1, 1]) {
    R('leg', [sd * 0.1, 0.34, 0.0], [sd * 0.15, 0.12, 0.01], 0.105, 0.09, 0.1);
    E('foot', [sd * 0.17, 0.05, 0.05], [0.12, 0.06, 0.13], 0.06);
  }
  // coda folta a fiamma: esce dal bacino, scende di lato e risale; punta crema
  R('tail', [-0.06, 0.3, -0.13], [-0.25, 0.2, -0.18], 0.06, 0.1, 0.06);
  R('tail', [-0.25, 0.2, -0.18], [-0.43, 0.3, -0.16], 0.1, 0.12, 0.05);
  R('tailtip', [-0.43, 0.3, -0.16], [-0.47, 0.5, -0.13], 0.125, 0.07, 0.05);
  R('tailtip', [-0.47, 0.5, -0.13], [-0.4, 0.64, -0.11], 0.07, 0.008, 0.04);
  return parts;
}

export function wolfSDF(parts) {
  return (x, y, z) => {
    let d = 1e9, tag = null, best = 1e9;
    for (const p of parts) {
      const v = p.f(x, y, z);
      if (v < best) { best = v; tag = p.tag; }
      d = d === 1e9 ? v : (p.k > 0 ? smin(d, v, p.k) : Math.min(d, v));
    }
    return [d, tag];
  };
}

// ---------------------------------------------------------------- surface nets: SDF -> mesh unica
export function surfaceNets(sdf, bmin, bmax, h) {
  const nx = Math.ceil((bmax[0] - bmin[0]) / h) + 1, ny = Math.ceil((bmax[1] - bmin[1]) / h) + 1, nz = Math.ceil((bmax[2] - bmin[2]) / h) + 1;
  const F = new Float32Array(nx * ny * nz);
  const I = (i, j, k) => i + nx * (j + ny * k);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++)
    F[I(i, j, k)] = sdf(bmin[0] + i * h, bmin[1] + j * h, bmin[2] + k * h)[0];
  const cellV = new Int32Array(nx * ny * nz).fill(-1);
  const verts = [];
  const corners = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]];
  const edges = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const v = corners.map(([a, b, c]) => F[I(i + a, j + b, k + c)]);
    let neg = 0; for (const x of v) if (x < 0) neg++;
    if (neg === 0 || neg === 8) continue;
    let sx = 0, sy = 0, sz = 0, n = 0;
    for (const [e0, e1] of edges) {
      const a = v[e0], b = v[e1];
      if ((a < 0) === (b < 0)) continue;
      const t = a / (a - b), c0 = corners[e0], c1 = corners[e1];
      sx += c0[0] + (c1[0] - c0[0]) * t; sy += c0[1] + (c1[1] - c0[1]) * t; sz += c0[2] + (c1[2] - c0[2]) * t; n++;
    }
    cellV[I(i, j, k)] = verts.length / 3;
    verts.push(bmin[0] + (i + sx / n) * h, bmin[1] + (j + sy / n) * h, bmin[2] + (k + sz / n) * h);
  }
  const tris = [];
  const quad = (a, b, c, d, flip) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; if (flip) tris.push(a, c, b, a, d, c); else tris.push(a, b, c, a, c, d); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const s = F[I(i, j, k)] < 0;
    if (i < nx - 1 && s !== (F[I(i + 1, j, k)] < 0))
      quad(cellV[I(i, j - 1, k - 1)], cellV[I(i, j, k - 1)], cellV[I(i, j, k)], cellV[I(i, j - 1, k)], !s);
    if (j < ny - 1 && s !== (F[I(i, j + 1, k)] < 0))
      quad(cellV[I(i - 1, j, k - 1)], cellV[I(i - 1, j, k)], cellV[I(i, j, k)], cellV[I(i, j, k - 1)], !s);
    if (k < nz - 1 && s !== (F[I(i, j, k + 1)] < 0))
      quad(cellV[I(i - 1, j - 1, k)], cellV[I(i, j - 1, k)], cellV[I(i, j, k)], cellV[I(i - 1, j, k)], !s);
  }
  return { verts, tris };
}

// ---------------------------------------------------------------- colore per faccia (pelo, crema, zampe)
const COL = { fur: '#865236', light: '#B38459', cream: '#F6D7A3' };
function faceColor(tag, x, y, z) {
  const HY = 1.08;
  let c = COL.fur;
  if (tag === 'ctuft' || tag === 'snout' || tag === 'foot') c = COL.cream;
  if (tag === 'tailtip' && y > 0.4 - 0.05 * Math.sin(x * 40)) c = COL.cream;
  if ((tag === 'cheek' || tag === 'head') && z > 0.03 && y < HY - 0.035 + 0.04 * (Math.abs(x) / 0.25) ** 2 && Math.abs(x) < 0.25) c = COL.cream;
  if ((tag === 'belly' || tag === 'body') && z > 0.05 && Math.abs(x) < 0.1 + 0.04 * Math.sin(Math.min(1, Math.max(0, (y - 0.28) / 0.55)) * Math.PI) && y > 0.28 && y < 0.86) c = COL.cream;
  if (tag === 'paw') c = COL.light;
  return new THREE.Color(c);
}

export function createWolfSDF(opts = {}) {
  const h = opts.cell || 0.016;
  const parts = wolfParts();
  const sdf = wolfSDF(parts);
  const { verts, tris } = surfaceNets(sdf, [-0.82, -0.04, -0.42], [0.82, 1.62, 0.4], h);
  // triangoli separati (facce piatte, look low poly) con colore per faccia; verso corretto dal gradiente della SDF
  const pos = [], col = [];
  const g = (x, y, z) => { const e = 0.002; return [sdf(x + e, y, z)[0] - sdf(x - e, y, z)[0], sdf(x, y + e, z)[0] - sdf(x, y - e, z)[0], sdf(x, y, z + e)[0] - sdf(x, y, z - e)[0]]; };
  for (let t = 0; t < tris.length; t += 3) {
    const A = tris[t] * 3, Bi = tris[t + 1] * 3, Ci = tris[t + 2] * 3;
    const a = verts.slice(A, A + 3), b = verts.slice(Bi, Bi + 3), c = verts.slice(Ci, Ci + 3);
    const cx = (a[0] + b[0] + c[0]) / 3, cy = (a[1] + b[1] + c[1]) / 3, cz = (a[2] + b[2] + c[2]) / 3;
    const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    const gr = g(cx, cy, cz);
    const flip = n[0] * gr[0] + n[1] * gr[1] + n[2] * gr[2] < 0;
    if (flip) pos.push(...a, ...c, ...b); else pos.push(...a, ...b, ...c);
    const fc = faceColor(sdf(cx, cy, cz)[1], cx, cy, cz);
    for (let q = 0; q < 3; q++) col.push(fc.r, fc.g, fc.b);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.computeVertexNormals();
  const body = new THREE.Mesh(geo, toon({ vertexColors: true }));
  body.castShadow = body.receiveShadow = true;
  const root = new THREE.Group(); root.add(body);

  // superficie davanti: punto e normale in (x, y) cercando lungo -z (per appoggiare occhi, naso, ecc.)
  const surf = (x, y, z0 = 0.6) => {
    let z = z0;
    for (let i = 0; i < 80; i++) { const d = sdf(x, y, z)[0]; if (d < 0.0005) break; z -= Math.max(d, 0.002); }
    const gr = g(x, y, z), L = Math.hypot(...gr) || 1;
    return { p: new THREE.Vector3(x, y, z), n: new THREE.Vector3(gr[0] / L, gr[1] / L, gr[2] / L) };
  };
  const place = (m, x, y, off = 0.004, rot = 0) => {
    const s = surf(x, y);
    m.position.copy(s.p).addScaledVector(s.n, off);
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), s.n);
    if (rot) m.rotateZ(rot);
    root.add(m); return m;
  };
  const mb = (hex) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex) });
  const flat = (w, hh, hex) => new THREE.Mesh(new THREE.PlaneGeometry(w, hh), mb(hex));
  const disc = (r, hex, sx = 1, sy = 1) => { const m = new THREE.Mesh(new THREE.CircleGeometry(r, 12), mb(hex)); m.scale.set(sx, sy, 1); return m; };
  const HY = 1.08;
  // occhi ambra grandi: bianco, iride, pupilla, luce
  for (const sd of [-1, 1]) {
    const ex = sd * 0.09, ey = HY + 0.035;
    place(disc(0.062, '#fff6ec', 0.82, 1.12), ex, ey, 0.004);
    place(disc(0.042, '#E08A1C', 0.88, 1.08), ex + sd * 0.01, ey - 0.008, 0.007);
    place(disc(0.025, '#120a0e', 0.88, 1.12), ex + sd * 0.013, ey - 0.01, 0.009);
    place(disc(0.01, '#ffffff'), ex + sd * 0.003, ey + 0.014, 0.011);
    place(flat(0.11, 0.01, '#271D19'), ex, ey + 0.066, 0.006, sd * 0.12);          // contorno superiore dell'occhio
    // sopracciglio nero spesso a ciuffo (punta interna in giù = sguardo fiero)
    const brow = new THREE.Group();
    const bm = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.04, 0.02), mb('#271D19')); brow.add(bm);
    for (let q = 0; q < 3; q++) { const sp = new THREE.Mesh(new THREE.ConeGeometry(0.012, 0.035, 3), mb('#271D19')); sp.position.set(sd * (0.02 + q * 0.025), 0.02, 0); sp.rotation.z = -sd * 0.7; brow.add(sp); }
    place(brow, sd * 0.095, HY + 0.125, 0.01, sd * 0.3);
  }
  // naso nero lucido sulla punta del muso
  const nose = new THREE.Mesh(new THREE.IcosahedronGeometry(0.036, 1), toon({ color: new THREE.Color('#1c1512') })); nose.scale.set(1.35, 0.85, 0.9);
  place(nose, 0, HY - 0.035, 0.01);
  place(disc(0.01, '#ffffff', 1.6, 0.7), -0.012, HY - 0.022, 0.035);
  // sorriso sicuro (linea scura sotto il muso)
  const sm = [];
  for (let i = 0; i <= 12; i++) { const x = -0.11 + i * 0.22 / 12; const s = surf(x, HY - 0.11 + 0.035 * (Math.abs(x) / 0.11) ** 2); sm.push(s.p.clone().addScaledVector(s.n, 0.004)); }
  root.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(sm), 24, 0.0065, 4), mb('#271D19')));
  const mid = []; for (let i = 0; i <= 4; i++) { const y = HY - 0.06 - i * 0.012; const s = surf(0, y); mid.push(s.p.clone().addScaledVector(s.n, 0.004)); }
  root.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(mid), 6, 0.005, 4), mb('#271D19')));
  // interno crema delle orecchie
  for (const sd of [-1, 1]) {
    const tri = new THREE.Shape([new THREE.Vector2(-0.055, 0), new THREE.Vector2(0.055, 0), new THREE.Vector2(sd * 0.035, 0.22)]);
    const m = new THREE.Mesh(new THREE.ShapeGeometry(tri), toon({ color: new THREE.Color('#F6D7A3') }));
    const s = surf(sd * 0.2, HY + 0.24, 0.3);
    m.position.set(sd * 0.185, HY + 0.17, s.p.z + 0.006); m.rotation.z = -sd * 0.3; root.add(m);
  }
  // dita dei piedi (tre linee scure)
  for (const sd of [-1, 1]) for (const dx of [-0.04, 0, 0.04]) {
    const s = surf(sd * 0.16 + dx, 0.04, 0.4);
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.05, 0.01), mb('#271D19')); m.position.copy(s.p).addScaledVector(s.n, 0.004); root.add(m);
  }
  // bandana rossa: fascia al collo, nodo e due lembi davanti
  if (opts.bandana !== false) {
    const red = toon({ color: new THREE.Color('#c62a24') });
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.035, 5, 14), red); ring.rotation.x = Math.PI / 2 - 0.15; ring.position.set(0, 0.85, -0.01); ring.scale.set(1, 0.85, 1); root.add(ring);
    const s = surf(0, 0.82, 0.4);
    const knot = new THREE.Mesh(new THREE.IcosahedronGeometry(0.045, 0), red); knot.scale.set(1.2, 1, 0.7); knot.position.copy(s.p).addScaledVector(s.n, 0.03); root.add(knot);
    for (const sd of [-1, 1]) {                                   // due lembi aperti a V sotto il nodo
      const fl = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.2, 3), red); fl.scale.z = 0.3;
      fl.position.set(sd * 0.065, 0.74, knot.position.z - 0.01); fl.rotation.set(0.15, 0, Math.PI + sd * 0.5); root.add(fl);
      const ear = new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.12, 3), red); ear.scale.z = 0.3;  // punte del fiocco ai lati
      ear.position.set(sd * 0.09, 0.84, knot.position.z - 0.02); ear.rotation.set(0, 0, -sd * 1.75); root.add(ear);
    }
    const back = new THREE.Shape([new THREE.Vector2(-0.14, 0), new THREE.Vector2(0.14, 0), new THREE.Vector2(0, -0.15)]);
    const bk = new THREE.Mesh(new THREE.ShapeGeometry(back), new THREE.MeshToonMaterial({ color: new THREE.Color('#c62a24'), side: THREE.DoubleSide }));
    const sb = surf(0, 0.8, -0.4);
    bk.position.set(0, 0.86, -0.135); bk.rotation.set(-0.15, Math.PI, 0); root.add(bk);
  }
  root.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return { root, sdf, surf, triangles: pos.length / 9 };
}
