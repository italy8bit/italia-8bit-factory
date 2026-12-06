// SANTA LUCIA: un UNICO mondo 3D continuo (stile v3) per il video "Why does Italy celebrate Santa Lucia?".
// È un'Italia in miniatura (plastico): la sagoma vera della penisola, della Sicilia e della Sardegna (lon/lat -> metri,
// 1 m = 4 km), Alpi innevate, Appennini, Etna. Dentro il plastico, a grandezza vera, tre luoghi dove la camera si tuffa:
//   NORD  (Brescia, origine 0,0,0): paese innevato di notte. Piazza con bancarelle, abete, luminarie; la casa col
//         DAVANZALE (finestra al piano terra, aperta, candela, biscotti, latte, carota, piattino per l'asinello);
//         il vicolo a est dove passa Santa Lucia (velata, di spalle, con la lanterna) con l'asinello carico di doni.
//   SIRACUSA (costa est della Sicilia): rovine di un tempio dorico in pietra chiara sul mare, la lucerna accesa
//         su un'ara di pietra, ulivi, cipressi, fichi d'India.
//   PORTO SICILIANO (Palermo, costa nord): banchina con sacchi di grano, botti, la ciotola di cuccìa; una nave del
//         Seicento carica di grano che entra in porto, il monte sul mare, il molo col faro, le colombe.
// Niente scritte nel mondo. Cielo e luce dalla libreria (spec.light): lampioni, finestre e luminarie si accendono
// secondo l'orario; candela e lucerna sono sempre accese. spec.shots = [{eye, target, mm}] (uno per secondo).
// spec.inside = true: la camera è dentro la casa del davanzale (luce di casa per il rig).
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from '../lib/pixel.js';
import { matTex, waterTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { Batch, placed, worldUV, cypress, pine, olive, windowAt, birds, aim } from '../lib/landscape.js';

const SEA = -1.0;
// lon/lat -> mondo: x verso est, z verso sud (il nord è -z). Brescia = origine.
const KX = 82.5 / 4, KY = 111 / 4;
export const W = (lon, lat) => [(lon - 12) * KX + 37.1, -((lat - 42) * KY - 98.5)];
const LAT = (z) => 42 + (98.5 - z) / KY;

const ITALIA = [[7.53, 43.78], [8.0, 43.9], [8.45, 44.25], [8.93, 44.41], [9.5, 44.2], [9.85, 44.05], [10.2, 43.9], [10.3, 43.55], [10.5, 43.0],
  [10.55, 42.93], [11.1, 42.55], [11.2, 42.42], [11.8, 42.05], [12.25, 41.75], [12.6, 41.45], [13.0, 41.25], [13.6, 41.2], [13.95, 40.95],
  [14.25, 40.83], [14.33, 40.62], [14.55, 40.6], [14.8, 40.67], [15.0, 40.4], [15.3, 40.05], [15.65, 40.0], [15.8, 39.65], [16.05, 39.1],
  [16.1, 38.75], [15.85, 38.62], [15.95, 38.4], [15.65, 38.22], [15.65, 38.0], [15.95, 37.92], [16.15, 38.05], [16.55, 38.4], [16.6, 38.8],
  [17.15, 38.95], [17.2, 39.4], [16.9, 39.55], [16.55, 39.75], [16.65, 40.1], [16.95, 40.45], [17.25, 40.4], [17.6, 40.3], [18.0, 40.1],
  [18.37, 39.8], [18.52, 40.15], [18.2, 40.45], [17.95, 40.65], [17.45, 40.85], [16.85, 41.15], [16.2, 41.4], [15.95, 41.6], [16.2, 41.9],
  [15.95, 41.95], [15.2, 41.92], [14.75, 42.1], [14.25, 42.45], [13.85, 42.9], [13.6, 43.45], [13.5, 43.62], [12.95, 43.9], [12.6, 44.1],
  [12.3, 44.5], [12.45, 44.9], [12.3, 45.25], [12.6, 45.5], [13.1, 45.7], [13.75, 45.65], [13.7, 46.0], [13.5, 46.4], [12.7, 46.65],
  [12.2, 47.05], [11.2, 46.95], [10.45, 46.9], [10.1, 46.6], [9.3, 46.5], [8.6, 46.1], [8.15, 46.25], [7.85, 45.95], [7.0, 45.85],
  [6.8, 45.4], [7.1, 45.2], [6.65, 44.9], [6.95, 44.4], [7.5, 44.1]];
const SICILIA = [[12.42, 37.8], [12.5, 38.02], [12.75, 38.18], [13.1, 38.18], [13.35, 38.12], [13.55, 38.05], [14.0, 38.02], [14.6, 38.08],
  [15.1, 38.15], [15.55, 38.28], [15.25, 37.85], [15.1, 37.55], [15.08, 37.3], [15.3, 37.08], [15.2, 36.85], [15.1, 36.68], [14.6, 36.75],
  [14.35, 36.95], [13.9, 37.1], [13.5, 37.25], [13.0, 37.5], [12.6, 37.6]];
const SARDEGNA = [[8.4, 41.15], [9.2, 41.25], [9.65, 40.95], [9.75, 40.4], [9.65, 39.9], [9.6, 39.25], [9.1, 39.2], [8.85, 38.9], [8.4, 39.05],
  [8.4, 39.5], [8.5, 40.0], [8.4, 40.4], [8.15, 40.65], [8.2, 40.95]];
const POLYS = [ITALIA, SICILIA, SARDEGNA].map(p => p.map(([a, b]) => W(a, b)));

// i tre luoghi a grandezza vera
export const NORD = [0, 0];
export const SIRA = [103.5, 234.5];          // Siracusa: il mare è a est (x > 107)
export const PORTO = [65, 206];              // Palermo: il mare è a nord (z < 203)
const ETNA = W(14.99, 37.75);

function inside(P, x, z) {
  let c = false;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) {
    const [xi, zi] = P[i], [xj, zj] = P[j];
    if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) c = !c;
  }
  return c;
}
function coastDist(x, z) {
  let d = 1e9;
  for (const P of POLYS) for (let i = 0, j = P.length - 1; i < P.length; j = i++) {
    const [ax, az] = P[j], [bx, bz] = P[i], vx = bx - ax, vz = bz - az;
    const u = Math.max(0, Math.min(1, ((x - ax) * vx + (z - az) * vz) / (vx * vx + vz * vz)));
    d = Math.min(d, Math.hypot(x - ax - u * vx, z - az - u * vz));
  }
  return d;
}
const smooth = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
function vnoise(x, z, s) {
  const xi = Math.floor(x), zi = Math.floor(z), fx = x - xi, fz = z - zi;
  const a = hash(xi, zi, s), b = hash(xi + 1, zi, s), c = hash(xi, zi + 1, s), d = hash(xi + 1, zi + 1, s);
  const ux = fx * fx * (3 - 2 * fx), uz = fz * fz * (3 - 2 * fz);
  return a + (b - a) * ux + (c - a) * uz + (a - b - c + d) * ux * uz;
}
const fbm = (x, z, s) => 0.55 * vnoise(x / 9, z / 9, s) + 0.3 * vnoise(x / 4, z / 4, s + 1) + 0.15 * vnoise(x / 2, z / 2, s + 2);

// quota del plastico: mare (sotto l'acqua), pianura, Appennini, Alpi, Etna; i tre luoghi sono piatti a quota 0
function height(x, z) {
  const dn = Math.hypot(x - NORD[0], z - NORD[1]);
  const ds = Math.hypot(x - SIRA[0], z - SIRA[1]);
  const dp = Math.hypot(x - PORTO[0], z - PORTO[1]);
  if (ds < 16) return x > 107.5 ? SEA - 2.5 : 0;
  if (dp < 18) return z < 203 ? SEA - 2.5 : 0;
  const land = POLYS.some(P => inside(P, x, z));
  if (!land) return SEA - 2.5;
  const lat = LAT(z), cd = coastDist(x, z), n = fbm(x, z, 7);
  let y = 0.15 + 0.5 * n * smooth(0, 3, cd);
  const south = smooth(44.9, 44.3, lat);                                         // Appennini (non nella pianura padana)
  y += south * 7.5 * smooth(2, 16, cd) * (0.45 + 0.75 * fbm(x * 1.3, z * 1.3, 3));
  y += 26 * smooth(45.95, 46.7, lat) * (0.5 + 0.7 * fbm(x * 1.6, z * 1.6, 5)) * smooth(1, 6, cd);   // Alpi
  y += 3.5 * smooth(45.6, 46.0, lat) * fbm(x * 2, z * 2, 9);                    // prealpi
  const de = Math.hypot(x - ETNA[0], z - ETNA[1]);
  y += 13 * Math.max(0, 1 - de / 11) ** 1.3;                                     // Etna
  y *= smooth(36, 50, dn) * smooth(16, 26, ds) * smooth(18, 28, dp);              // i luoghi a grandezza vera: piatti
  return y;
}

export async function create(spec, { W: SW, H: SH }) {
  const ST = styleOf(spec), P = spec.loop_period || 8;
  const surf = (o) => ST.surf(o);
  const col = (hex, o = {}) => surf({ color: new THREE.Color(hex), ...o });
  const glow = (hex) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex) });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, SW / SH, 0.05, 3000);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.2));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.2);
  const shots = (spec.shots || [{ eye: [0, 1.25, -14.2], target: [0.1, 1.05, -8], mm: 20 }]).map(s => Object.assign({}, s));
  { // ombre attorno al luogo inquadrato (il plastico è grande: la mappa delle ombre segue la camera)
    const t = shots[0].target, e = shots[0].eye, R = Math.min(80, 8 + Math.hypot(t[0] - e[0], t[2] - e[2]) * 1.2);
    sun.target.position.set((t[0] + e[0]) / 2, 0, (t[2] + e[2]) / 2); sun.position.set(sun.target.position.x - 30, 50, sun.target.position.z + 20);
    sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0006;
    Object.assign(sun.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: 1, far: 220 });
  }
  scene.add(sun, sun.target);

  // ---------------------------------------------------------------- materiali
  const tex = async (n, s = ST.soft, o = {}) => surf({ map: await matTex(n, [1, 1], { soft: s }), ...o });
  const Mt = {};
  for (const n of ['lastricato', 'travertino', 'pietra_a_vista', 'sampietrini', 'tufo', 'cotto', 'marmo', 'parquet', 'mattoni']) Mt[n] = await tex(n);
  const plaster = await matTex('intonaco_bianco', [1, 1], { soft: ST.soft });
  const tint = (h, k = 0.1) => surf({ map: plaster, color: new THREE.Color(h).lerp(new THREE.Color('#ffffff'), k) });
  const W_ = {};
  for (const n of ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana', 'persiana_chiusa']) W_[n] = await matTex(n, [1, 1], { group: 'windows', soft: ST.soft * 0.5 });
  const mare = await waterTex('mare', [1, 1], 1.25);
  const calm = 0.55;
  const ptex = (fn, ramp, size = 16) => surf({ map: pixelTexture(size, (x, y) => [ramp, 0.5 + calm * (fn(x, y) - 0.5)]) });
  const G = {
    neve: ptex((x, y) => 0.86 + 0.12 * (hash(x >> 1, y >> 1, 21) - 0.5) + ((x + y) % 7 === 0 ? -0.08 : 0), 'bianco'),
    roccia: ptex((x, y) => 0.4 + 0.3 * (hash(x >> 1, y >> 1, 1) - 0.5) + ((x + 2 * y) % 9 === 0 ? -0.2 : 0), 'grigi'),
    prato: ptex((x, y) => 0.42 + 0.22 * (hash(x >> 1, y >> 1, 3) - 0.5), 'prato'),
    campi: ptex((x, y) => 0.55 + 0.2 * (hash(x >> 1, y >> 1, 4) - 0.5) + ((y % 4) === 0 ? -0.12 : 0), 'ocra'),
    sabbia: ptex((x, y) => 0.72 + 0.15 * (hash(x >> 1, y >> 1, 5) - 0.5), 'pietra'),
    macchia: ptex((x, y) => 0.3 + 0.2 * (hash(x >> 1, y >> 1, 6) - 0.5), 'prato'),
  };
  const snowM = G.neve, roofSnow = col('#eef2fa'), snowEdge = col('#d8e2f2');
  const T = { cyp: [col('#14281c'), col('#25552b')], pine: [col('#25552b'), col('#367331')], olive: [col('#6e8c30'), col('#78a860')], trunk: col('#4e2218'), fruit: col('#f4d13c') };
  const iron = col('#202755'), wood = col('#8e4a28'), woodD = col('#4e2218'), woodL = col('#c98446'), white = col('#fff6ec');
  const red = col('#c62a24'), gold = col('#f4c63c'), green = col('#25552b'), terracotta = col('#ae5835');
  const B = new Batch();
  const put = (geo, mat, x = 0, y = 0, z = 0, shadow = true, parent = scene) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = shadow; parent.add(m); return m; };
  const putW = (geo, mat, x, y, z, ry = 0) => { if (ry) geo.rotateY(ry); geo.translate(x, y, z); const m = new THREE.Mesh(worldUV(geo), mat); m.castShadow = m.receiveShadow = true; scene.add(m); return m; };
  const lampLight = (x, y, z, base = 16, dist = 14) => { const L = new THREE.PointLight(0xffc870, 0, dist, 1.4); L.position.set(x, y, z); L.userData = { practical: 'lamp', base }; scene.add(L); return L; };
  const bulb = (geo, x, y, z, hex = '#fceb7d', dark = '#d1c9cb') => { const m = put(geo, glow(hex), x, y, z, false); m.userData.practical = 'window'; m.userData.dark = dark; return m; };

  // ---------------------------------------------------------------- mare e plastico dell'Italia
  const sea = put(new THREE.PlaneGeometry(3000, 3000), surf({ map: mare.tex }), 60, SEA, 100, false); sea.rotation.x = -Math.PI / 2; sea.receiveShadow = true;
  sea.geometry.attributes.uv.array.forEach((v, i, a) => { a[i] = v * 1500; });
  {
    const x0 = -82, x1 = 182, z0 = -50, z1 = 256, d = 2, nx = Math.round((x1 - x0) / d), nz = Math.round((z1 - z0) / d);
    const Hh = new Float32Array((nx + 1) * (nz + 1));
    for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) Hh[i * (nz + 1) + j] = height(x0 + i * d, z0 + j * d);
    const TB = new Batch();
    const V = (i, j) => new THREE.Vector3(x0 + i * d, Hh[i * (nz + 1) + j], z0 + j * d);
    for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
      const a = V(i, j), b = V(i + 1, j), c = V(i + 1, j + 1), dd = V(i, j + 1);
      if (Math.max(a.y, b.y, c.y, dd.y) < SEA - 0.5) continue;                     // tutto sott'acqua: niente
      for (let tri of (i + j) % 2 ? [[a, dd, b], [b, dd, c]] : [[a, dd, c], [a, c, b]]) {
        const nrm = new THREE.Vector3().subVectors(tri[1], tri[0]).cross(new THREE.Vector3().subVectors(tri[2], tri[0]));
        if (nrm.y < 0) tri = [tri[0], tri[2], tri[1]];
        const g = new THREE.BufferGeometry().setFromPoints(tri); g.computeVertexNormals();
        const cx = (tri[0].x + tri[1].x + tri[2].x) / 3, cz = (tri[0].z + tri[1].z + tri[2].z) / 3, cy = (tri[0].y + tri[1].y + tri[2].y) / 3;
        const ny = g.attributes.normal.getY(0), lat = LAT(cz);
        let m;
        if (cy < SEA + 0.6) m = 'sabbia';
        else if (lat > 44.6) m = ny < 0.72 ? 'roccia' : 'neve';                          // il Nord sotto la neve
        else if (cy > 9.5) m = ny < 0.6 ? 'roccia' : 'neve';                             // cima dell'Etna e degli Appennini
        else if (ny < 0.7) m = 'roccia';
        else m = hash(Math.floor(cx / 4), Math.floor(cz / 4), 31) > 0.62 ? 'campi' : hash(Math.floor(cx / 3), Math.floor(cz / 3), 32) > 0.8 ? 'macchia' : 'prato';
        TB.add(worldUV(g, 2.0), G[m]);
      }
    }
    TB.build(scene, { cast: false, receive: true });
  }

  // =================================================================================================================
  // NORD: il paese innevato (Brescia), di notte
  // =================================================================================================================
  const TINTS = ['#e4b45a', '#e99a9d', '#f4d07c', '#d0584c', '#ecac7e', '#f6e8d2', '#c78577', '#eaa65a'];
  const roofPrism = (w, d, h) => { const r = new THREE.CylinderGeometry(0.01, d * 0.72, h, 4, 1).toNonIndexed(); r.rotateY(Math.PI / 4); r.scale(w / d * 0.98, 1, 1); r.computeVertexNormals(); return r; };
  // casa: facciata verso +z ruotata di ry; skipWin(f, c) = finestra da non mettere (il davanzale è fatto a mano)
  function house(x, z, w, h, d, ry, tint, seed, { skipWin = () => false, door = true } = {}) {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g);
    const add = (geo, m, px, py, pz, sh = true) => put(geo, m, px, py, pz, sh, g);
    const body = add(worldUV(new THREE.BoxGeometry(w, h, d)), tint, 0, h / 2, 0);
    const base = add(new THREE.BoxGeometry(w + 0.1, 1.0, d + 0.1), Mt.pietra_a_vista, 0, 0.5, 0);
    add(new THREE.BoxGeometry(w + 0.35, 0.22, d + 0.35), white, 0, h + 0.05, 0);
    add(roofPrism(w + 0.3, d + 0.4, 1.8), roofSnow, 0, h + 0.16 + 0.9, 0);
    add(new THREE.BoxGeometry(w + 0.5, 0.18, d + 0.6), snowEdge, 0, h + 0.2, 0);
    // comignolo con la neve sopra
    add(new THREE.BoxGeometry(0.5, 1.4, 0.5), Mt.mattoni, w * 0.25, h + 1.2, -d * 0.15); add(new THREE.BoxGeometry(0.62, 0.15, 0.62), roofSnow, w * 0.25, h + 1.95, -d * 0.15);
    const floors = Math.max(1, Math.floor((h - 1.2) / 2.8)), cols = Math.max(1, Math.round(w / 2.2));
    for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) {
      if (skipWin(f, c)) continue;
      const px = (c - (cols - 1) / 2) * (w / cols), py = 1.9 + f * 2.8;
      if (f === 0 && door && c === Math.floor(cols / 2) && cols > 1) {               // portone di legno
        add(new THREE.PlaneGeometry(1.2, 2.2), woodD, px, 1.1, d / 2 + 0.02, false);
        add(new THREE.BoxGeometry(1.5, 0.12, 0.3), roofSnow, px, 2.35, d / 2 + 0.15, false);
        continue;
      }
      const wv = new THREE.Vector3(px, py, d / 2 + 0.03).applyAxisAngle(new THREE.Vector3(0, 1, 0), ry).add(new THREE.Vector3(x, 0, z));
      windowAt(scene, surf, W_, wv.x, wv.y, wv.z, ry, seed * 37 + f * 7 + c, { w: 0.9, h: 1.4, glowBias: 0.45 });
      add(new THREE.BoxGeometry(1.2, 0.1, 0.25), roofSnow, px, py - 0.78, d / 2 + 0.12, false);                // neve sul davanzale
    }
    return { g, body, base };
  }

  // la piazza: lastricato con neve ai bordi
  putW(new THREE.BoxGeometry(27, 0.12, 25), Mt.lastricato, 0, 0.06, 0.5);
  for (let i = 0; i < 40; i++) {                                                      // mucchietti di neve spalata
    const a = i / 40 * Math.PI * 2, r = 11.5 + 1.2 * hash(i, 1, 40);
    B.add(placed(new THREE.IcosahedronGeometry(0.5 + 0.4 * hash(i, 2, 40), 0), r * Math.cos(a), 0.05, 0.5 + r * Math.sin(a) * 0.95, { s: [1.3, 0.45, 1] }), snowM);
  }
  // lato nord: la casa del davanzale (facciata a z = -12) e le vicine
  const SILL_Y = 0.92, OW = 0.84, OH = 1.25, WT = 0.42;                              // davanzale, apertura e spessore del muro
  const sillHouse = house(0, -15.5, 8, 9.4, 7, 0, tint(TINTS[0]), 1, { skipWin: (f, c) => f === 0, door: false });
  house(-9.2, -15.8, 9, 11, 7.6, 0, tint(TINTS[1]), 2);
  house(9.0, -15.4, 8.4, 8.6, 6.8, 0, tint(TINTS[3]), 3);
  // la facciata della casa del davanzale, piano terra, fatta a mano: muro con l'apertura vera (da dentro si vede fuori)
  {
    const zo = -12.0, zi = zo - WT;
    const wallIn = tint('#f6e8d2', 0.25);
    // il corpo della casa è un blocco: si apre un foro sostituendo la parte bassa della facciata con 4 pezzi di muro
    sillHouse.body.visible = false; sillHouse.base.visible = false;                   // corpo pieno -> pareti a pezzi
    putW(new THREE.BoxGeometry(8.1, SILL_Y - 0.06, 0.1), Mt.pietra_a_vista, 0, (SILL_Y - 0.06) / 2, -11.95);   // zoccolo solo sotto il davanzale
    const hb = 9.4, wb = 8, db = 7, cz = -15.5;
    putW(new THREE.BoxGeometry(wb, hb, WT), tint(TINTS[0]), 0, hb / 2, -12.0 - db + WT / 2);           // retro
    for (const s of [-1, 1]) putW(new THREE.BoxGeometry(WT, hb, db), tint(TINTS[0]), s * (wb / 2 - WT / 2), hb / 2, cz);   // fianchi
    putW(new THREE.BoxGeometry(wb, WT, db), tint(TINTS[0]), 0, hb - WT / 2, cz);                       // tetto (sotto la falda)
    putW(new THREE.BoxGeometry(wb, WT, db), Mt.parquet, 0, 0.02, cz);                                  // pavimento
    putW(new THREE.BoxGeometry(wb - 2 * WT, WT, db - 2 * WT), tint('#f6e8d2', 0.25), 0, 3.1, cz);          // soffitto della stanza
    // facciata: sotto il davanzale, sopra l'architrave, a sinistra e a destra dell'apertura
    const L = -OW / 2, R = OW / 2, top = SILL_Y + OH;
    putW(new THREE.BoxGeometry(wb, SILL_Y, WT), tint(TINTS[0]), 0, SILL_Y / 2, zo - WT / 2);
    putW(new THREE.BoxGeometry(wb, hb - top, WT), tint(TINTS[0]), 0, top + (hb - top) / 2, zo - WT / 2);
    putW(new THREE.BoxGeometry(wb / 2 + L, OH, WT), tint(TINTS[0]), (-wb / 2 + L) / 2, SILL_Y + OH / 2, zo - WT / 2);
    putW(new THREE.BoxGeometry(wb / 2 - R, OH, WT), tint(TINTS[0]), (wb / 2 + R) / 2, SILL_Y + OH / 2, zo - WT / 2);
    // pelle interna (intonaco chiaro caldo) appena davanti al muro, con l'apertura
    const skin = (w, h, x, y) => { const m = put(new THREE.PlaneGeometry(w, h), wallIn, x, y, zi - 0.005); m.rotation.y = Math.PI; };
    skin(4, SILL_Y, 0, SILL_Y / 2); skin(4, 3.2 - top, 0, top + (3.2 - top) / 2);
    skin(2 + L, OH, (-2 + L) / 2, SILL_Y + OH / 2); skin(2 - R, OH, (2 + R) / 2, SILL_Y + OH / 2);
    // stipiti e architrave di pietra (fuori), cornice di legno (dentro)
    putW(new THREE.BoxGeometry(OW + 0.5, 0.16, 0.14), Mt.travertino, 0, top + 0.08, zo + 0.06);
    for (const s of [-1, 1]) putW(new THREE.BoxGeometry(0.18, OH, 0.12), Mt.travertino, s * (OW / 2 + 0.09), SILL_Y + OH / 2, zo + 0.05);
    putW(new THREE.BoxGeometry(OW + 0.6, 0.1, 0.36), Mt.travertino, 0, SILL_Y - 0.05, zo + 0.12);    // davanzale esterno
    put(new THREE.BoxGeometry(OW + 0.7, 0.1, 0.14), roofSnow, 0, SILL_Y + 0.02, zo + 0.2, false);    // neve sul davanzale esterno
    B.add(placed(new THREE.IcosahedronGeometry(0.9, 1), 0.2, 0.0, zo + 0.75, { s: [1.3, 0.36, 0.7] }), snowM);   // mucchio di neve sotto la finestra (il lupo ci sale)
    // DAVANZALE interno di marmo, largo (ci stanno le cose per Santa Lucia)
    putW(new THREE.BoxGeometry(OW + 1.3, 0.07, WT + 0.32), Mt.marmo, 0, SILL_Y - 0.035, zi + WT / 2 - (WT + 0.32) / 2 + 0.02);
    for (const s of [-1, 1]) put(new THREE.BoxGeometry(0.08, OH + 0.08, 0.06), woodL, s * (OW / 2 + 0.04), SILL_Y + OH / 2, zi - 0.02);
    put(new THREE.BoxGeometry(OW + 0.16, 0.08, 0.06), woodL, 0, top + 0.04, zi - 0.02);
    // ante aperte verso dentro (vetri a riquadri), tende rosse raccolte ai lati
    for (const s of [-1, 1]) {
      const a = new THREE.Group(); a.position.set(s * OW / 2, SILL_Y + OH / 2, zi - 0.02); a.rotation.y = s * 1.25; scene.add(a);
      const fr = (w, h, x, y) => put(new THREE.BoxGeometry(w, h, 0.04), woodL, x, y, 0, true, a);
      const ox = -s * OW / 4;
      fr(OW / 2, 0.05, ox, OH / 2 - 0.03); fr(OW / 2, 0.05, ox, -OH / 2 + 0.03); fr(0.05, OH, ox - OW / 4 + 0.03, 0); fr(0.05, OH, ox + OW / 4 - 0.03, 0);
      fr(OW / 2, 0.03, ox, 0.1);
      const gl = put(new THREE.PlaneGeometry(OW / 2 - 0.06, OH - 0.08), new THREE.MeshBasicMaterial({ color: new THREE.Color('#9fc4e0'), transparent: true, opacity: 0.18, depthWrite: false }), ox, 0, 0, false, a);
      gl.userData.noGlow = true;
      const cu = put(new THREE.CylinderGeometry(0.11, 0.16, OH + 0.35, 7), col('#a8282a'), s * (OW / 2 + 0.36), SILL_Y + OH / 2 + 0.1, zi - 0.16);
      cu.scale.set(1, 1, 0.55);
    }
    put(new THREE.CylinderGeometry(0.02, 0.02, OW + 1.2, 5), woodD, 0, top + 0.3, zi - 0.12).rotation.z = Math.PI / 2;
    // le cose per Santa Lucia sul davanzale (a sinistra, il lupo spunta a destra)
    const zs = zi - 0.13, sy = SILL_Y;
    // candela accesa in un piattino di ottone
    put(new THREE.CylinderGeometry(0.06, 0.07, 0.015, 10), gold, -0.4, sy + 0.008, zs);
    put(new THREE.CylinderGeometry(0.028, 0.028, 0.2, 8), white, -0.4, sy + 0.11, zs);
    const flame = put(new THREE.ConeGeometry(0.014, 0.05, 6), glow('#ffd070'), -0.4, sy + 0.26, zs, false); flame.scale.set(1.6, 1.6, 1.6);
    put(new THREE.SphereGeometry(0.009, 6, 4), glow('#fff6ec'), -0.4, sy + 0.235, zs, false);
    const candle = new THREE.PointLight(0xffb060, 2.2, 4.5, 1.6); candle.position.set(-0.38, sy + 0.24, zs - 0.08); scene.add(candle);
    // piatto di biscotti
    put(new THREE.CylinderGeometry(0.11, 0.08, 0.02, 14), col('#f4f0ee'), -0.24, sy + 0.01, zs - 0.02);
    for (let k = 0; k < 5; k++) put(new THREE.CylinderGeometry(0.035, 0.035, 0.012, 10), col(k % 2 ? '#c98446' : '#e0a660'), -0.24 + 0.05 * Math.cos(k * 1.3), sy + 0.028 + 0.008 * (k % 2), zs - 0.02 + 0.045 * Math.sin(k * 1.3));
    // bicchiere di latte
    put(new THREE.CylinderGeometry(0.035, 0.03, 0.11, 10), col('#fbf2dc'), -0.27, sy + 0.055, zs + 0.07);
    // piattino per l'asinello: farina gialla e sale, e la carota
    put(new THREE.CylinderGeometry(0.075, 0.06, 0.015, 12), col('#7bbbdc'), -0.06, sy + 0.008, zs + 0.03);
    put(new THREE.SphereGeometry(0.05, 8, 4), col('#f4c63c'), -0.075, sy + 0.012, zs + 0.03).scale.set(1, 0.35, 1);
    put(new THREE.SphereGeometry(0.025, 6, 3), white, -0.03, sy + 0.014, zs + 0.04).scale.set(1, 0.4, 1);
    { const c = put(new THREE.ConeGeometry(0.022, 0.19, 7), col('#e0661a'), 0.03, sy + 0.025, zs - 0.07); c.rotation.z = Math.PI / 2 + 0.08; c.rotation.y = 0.5;
      for (let k = 0; k < 3; k++) { const l = put(new THREE.ConeGeometry(0.01, 0.07, 3), col('#3c9a30'), -0.085 - 0.01 * k, sy + 0.035, zs - 0.13 + 0.012 * k, false); l.rotation.z = -1.2 + 0.3 * k; } }
    // dentro la stanza, sui lati: un rametto di abete con un nastro (calore di casa)
    for (let k = 0; k < 6; k++) put(new THREE.ConeGeometry(0.06, 0.2, 5), green, 0.62 + 0.04 * k, sy + 0.05, zs + 0.04 - 0.02 * k, false).rotation.z = -1.3;
    put(new THREE.BoxGeometry(0.05, 0.05, 0.05), red, 0.66, sy + 0.05, zs + 0.03, false);
    scene.userData.flame = flame; scene.userData.candle = candle;
  }
  // lato sud della piazza (facciate verso -z)
  house(-9.5, 17.2, 8.6, 10, 7.4, Math.PI, tint(TINTS[2]), 4);
  house(0.2, 17.0, 8.4, 11.5, 7, Math.PI, tint(TINTS[4]), 5);
  house(9.6, 17.4, 8.6, 9.2, 7.6, Math.PI, tint(TINTS[6]), 6);
  // lato ovest (facciate verso +x)
  house(-17.2, -4.5, 8.2, 9.5, 7.4, Math.PI / 2, tint(TINTS[5]), 7);
  house(-17.0, 5.0, 9.4, 11, 7, Math.PI / 2, tint(TINTS[7]), 8);
  // lato est: due case e il VICOLO verso est (z da -2.6 a 5.4), dove passa Santa Lucia
  house(17.0, -7.2, 8.0, 9.0, 8.6, -Math.PI / 2, tint(TINTS[2]), 9);
  house(17.2, 10.6, 8.4, 10.2, 9.4, -Math.PI / 2, tint(TINTS[1]), 10);
  // le case del vicolo: fila nord (facciate verso +z, a z = -2.6) e fila sud (facciate verso -z, a z = 5.4)
  for (const [k, x] of [[0, 25.5], [1, 32.6], [2, 39.4]]) {
    house(x, -6.2, 6.8, 8 + 2 * hash(k, 1, 50), 7.2, 0, tint(TINTS[(k + 3) % 8]), 20 + k);
    house(x + 1.2, 9.0, 6.8, 8.5 + 2 * hash(k, 2, 50), 7.2, Math.PI, tint(TINTS[(k + 5) % 8]), 30 + k);
  }
  putW(new THREE.BoxGeometry(30, 0.1, 8), Mt.sampietrini, 32, 0.05, 1.4);
  for (let i = 0; i < 26; i++) B.add(placed(new THREE.IcosahedronGeometry(0.35 + 0.3 * hash(i, 1, 41), 0), 21 + 1.1 * i, 0.08, i % 2 ? -2.2 : 5.0, { s: [1.4, 0.4, 0.9] }), snowM);
  // la chiesa col campanile dietro la casa del davanzale
  {
    const cx = -3, cz = -30;
    putW(new THREE.BoxGeometry(10, 11, 16), tint('#f6e8d2'), cx, 5.5, cz);
    put(roofPrism(10.5, 16.6, 3.4), roofSnow, cx, 11 + 1.7, cz).rotation.y = Math.PI / 2;
    put(new THREE.CircleGeometry(1.1, 12), glow('#fceb7d'), cx, 7.5, cz + 8.02, false).userData = { practical: 'window', dark: '#3e171e', bias: 0.9 };
    putW(new THREE.BoxGeometry(3.6, 24, 3.6), tint('#ecac7e'), cx + 7.5, 12, cz + 2);
    for (const yy of [8, 16, 23.9]) put(new THREE.BoxGeometry(3.9, 0.25, 3.9), white, cx + 7.5, yy, cz + 2, false);
    for (const s of [-1, 1]) put(new THREE.BoxGeometry(0.9, 1.8, 0.1), col('#3e171e'), cx + 7.5 + s * 0.8, 21.6, cz + 3.82, false);
    put(new THREE.ConeGeometry(2.7, 4.2, 4), roofSnow, cx + 7.5, 26.1, cz + 2).rotation.y = Math.PI / 4;
  }
  // altre case del paese, sparse attorno (si vedono dall'alto e nei campi lunghi)
  for (let i = 0; i < 30; i++) {
    const a = hash(i, 1, 60) * Math.PI * 2, r = 26 + 10 * hash(i, 2, 60), x = r * Math.cos(a), z = r * Math.sin(a) * 0.9;
    if (x > 18 && Math.abs(z - 1.4) < 12) continue;                                     // il vicolo resta libero
    if (Math.hypot(x + 3, z + 30) < 12) continue;
    const w = 5 + 3 * hash(i, 3, 60), h = 6 + 5 * hash(i, 4, 60);
    house(x, z, w, h, 6, Math.atan2(-x, -z), tint(TINTS[i % 8]), 100 + i, { door: false });
  }
  // abete in piazza con le lucine, le bancarelle di Santa Lucia, i lampioni, le luminarie
  {
    const fx = 4.5, fz = 3.0;
    put(new THREE.CylinderGeometry(0.18, 0.25, 1.0, 6), woodD, fx, 0.5, fz);
    for (let k = 0; k < 4; k++) put(new THREE.ConeGeometry(2.0 - k * 0.42, 2.2, 8), k % 2 ? green : col('#14281c'), fx, 1.6 + k * 1.25, fz);
    for (let k = 0; k < 4; k++) put(new THREE.ConeGeometry(1.7 - k * 0.42, 0.5, 8), roofSnow, fx, 2.45 + k * 1.25, fz);
    for (let i = 0; i < 46; i++) { const u = i / 46, y = 1.0 + u * 5.2, r = (1 - u) * 1.9 + 0.12, a = i * 2.4;
      bulb(new THREE.SphereGeometry(0.07, 5, 3), fx + r * Math.cos(a), y, fz + r * Math.sin(a), ['#fceb7d', '#ff8a6a', '#fceb7d', '#9fe0ff'][i % 4]); }
    bulb(new THREE.OctahedronGeometry(0.32, 0), fx, 7.2, fz, '#fff0a0');
    lampLight(fx, 4, fz + 1.5, 10, 9);
  }
  const stall = (x, z, ry, a, b) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g);
    put(new THREE.BoxGeometry(2.4, 0.9, 1.0), wood, 0, 0.45, 0, true, g);
    put(new THREE.BoxGeometry(2.5, 0.06, 1.1), woodL, 0, 0.92, 0.0, true, g);
    for (const s of [-1, 1]) put(new THREE.BoxGeometry(0.08, 2.3, 0.08), woodD, s * 1.15, 1.15, -0.45, true, g);
    const stripes = surf({ map: pixelTexture(16, (xx) => (xx >> 2) % 2 ? [a, 0.62] : ['bianco', 0.95]), side: THREE.DoubleSide });
    const roof = put(new THREE.BoxGeometry(2.8, 0.06, 1.7), stripes, 0, 2.35, 0.15, true, g); roof.rotation.x = -0.28;
    put(new THREE.BoxGeometry(2.9, 0.12, 1.75), roofSnow, 0, 2.42, 0.1, false, g).rotation.x = -0.28;
    // merce: dolci, pacchetti, giocattoli di legno (colori)
    for (let k = 0; k < 7; k++) put(new THREE.BoxGeometry(0.22, 0.14 + 0.08 * (k % 3), 0.22), col([b, '#f4d13c', '#4994c6', '#d23424', '#fff6ec', '#76c1ae', '#e95631'][k]), -0.95 + k * 0.32, 1.02, 0.15, true, g);
    for (let k = 0; k <= 10; k++) { const m = bulb(new THREE.SphereGeometry(0.05, 5, 3), -1.3 + k * 0.26, 2.12 - 0.08 * Math.sin(Math.PI * k / 10), 0.95); g.attach(m); }
    const L = lampLight(0, 1.9, 0.9, 7, 6); g.attach(L);
  };
  stall(-7.5, 7.5, 0.35, 'pomodoro', '#c62a24'); stall(-4.0, 9.4, 0.05, 'azzurro', '#4994c6'); stall(-9.6, 3.2, 1.2, 'pomodoro', '#f4c63c');
  const lamp = (x, z) => {
    put(new THREE.CylinderGeometry(0.07, 0.11, 3.6, 6), iron, x, 1.8, z); put(new THREE.CylinderGeometry(0.16, 0.16, 0.3, 6), iron, x, 0.15, z);
    bulb(new THREE.CylinderGeometry(0.14, 0.2, 0.4, 6), x, 3.8, z, '#fceb7d', '#aba1ac');
    put(new THREE.ConeGeometry(0.28, 0.22, 6), iron, x, 4.1, z); put(new THREE.ConeGeometry(0.26, 0.12, 6), roofSnow, x, 4.25, z, false);
    lampLight(x, 3.6, z, 16);
  };
  for (const [x, z] of [[-8, -8.5], [8.5, -8.5], [-11, 11], [11.5, 11.5], [27.5, 5.0], [36, -2.2]]) lamp(x, z);
  // luminarie: fili tra le facciate con lucine calde (archi), sulla piazza e nel vicolo
  const string = (a, b, sag, n, hex = '#fceb7d') => {
    for (let i = 0; i <= n; i++) { const u = i / n; bulb(new THREE.IcosahedronGeometry(0.06, 0), a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - sag * Math.sin(Math.PI * u), a[2] + (b[2] - a[2]) * u, i % 5 === 2 ? '#ffb08a' : hex); }
  };
  for (const z of [-7, -2, 3, 8]) string([-13, 6.6, z], [13, 6.6, z + 1], 1.0, 34);
  for (const x of [22, 27, 32, 37]) string([x, 5.4, -2.6], [x + 0.6, 5.4, 5.4], 0.6, 12);
  // SANTA LUCIA (velata, di spalle) con la lanterna, l'ASINELLO carico di doni, i pacchetti sulla soglia
  {
    const g = new THREE.Group(); g.position.set(24.2, 0, 3.0); g.rotation.y = 2.31; scene.add(g);      // cammina verso est, di spalle
    const cloak = col('#2c4a86'), veil = col('#f4f0ee'), dress = col('#fbf2dc');
    const prof = []; for (let k = 0; k <= 8; k++) { const u = k / 8; prof.push(new THREE.Vector2(0.42 - 0.24 * u + 0.05 * Math.sin(u * 9), u * 1.45)); }
    put(new THREE.LatheGeometry(prof, 10), cloak, 0, 0, 0, true, g);                                   // mantello azzurro scuro
    put(new THREE.CylinderGeometry(0.3, 0.38, 0.12, 10), dress, 0, 0.06, 0.05, true, g);              // orlo della veste
    put(new THREE.SphereGeometry(0.17, 10, 6), veil, 0, 1.6, 0, true, g);                              // testa velata
    const vl = []; for (let k = 0; k <= 6; k++) { const u = k / 6; vl.push(new THREE.Vector2(0.18 + 0.12 * u, 1.62 - u * 0.62)); }
    put(new THREE.LatheGeometry(vl, 10, Math.PI * 0.15, Math.PI * 1.7), veil, 0, 0, 0, true, g).rotation.y = Math.PI * 0.85;   // velo lungo sulle spalle (davanti aperto)
    put(new THREE.TorusGeometry(0.16, 0.022, 4, 12), gold, 0, 1.74, 0, true, g).rotation.x = Math.PI / 2;   // coroncina d'oro
    // braccio con la lanterna (sul fianco, verso avanti)
    const arm = put(new THREE.CylinderGeometry(0.06, 0.07, 0.6, 6), cloak, 0.3, 1.12, 0.12, true, g); arm.rotation.x = -0.7; arm.rotation.z = 0.2;
    put(new THREE.CylinderGeometry(0.008, 0.008, 0.2, 4), iron, 0.34, 0.84, 0.36, false, g);
    put(new THREE.BoxGeometry(0.14, 0.2, 0.14), iron, 0.34, 0.66, 0.36, true, g);
    const lan = put(new THREE.BoxGeometry(0.12, 0.15, 0.12), glow('#ffd070'), 0.34, 0.66, 0.36, false, g); lan.scale.set(1.05, 1.05, 1.05);
    put(new THREE.ConeGeometry(0.1, 0.08, 4), iron, 0.34, 0.8, 0.36, true, g).rotation.y = Math.PI / 4;
    const L = new THREE.PointLight(0xffb860, 7, 10, 1.3); L.position.set(0.34, 0.9, 0.5); g.add(L);
  }
  {
    const g = new THREE.Group(); g.position.set(19.4, 0, 4.5); g.rotation.y = -1.8; scene.add(g);    // l'asinello si gira verso il lupo
    const fur = col('#b4acb2'), furL = col('#f4f0ee'), dark = col('#3a3440');
    const body = put(new THREE.CapsuleGeometry(0.26, 0.6, 3, 8), fur, 0, 0.78, 0, true, g); body.rotation.x = Math.PI / 2;
    for (const [x, z] of [[-0.15, 0.3], [0.15, 0.3], [-0.15, -0.3], [0.15, -0.3]]) { put(new THREE.CylinderGeometry(0.055, 0.045, 0.6, 6), fur, x, 0.3, z, true, g); put(new THREE.CylinderGeometry(0.06, 0.06, 0.06, 6), dark, x, 0.03, z, true, g); }
    const neck = put(new THREE.CylinderGeometry(0.1, 0.16, 0.5, 7), fur, 0, 1.05, 0.48, true, g); neck.rotation.x = 0.6;
    const head = put(new THREE.CapsuleGeometry(0.11, 0.26, 3, 7), fur, 0, 1.25, 0.72, true, g); head.rotation.x = 1.1;
    put(new THREE.SphereGeometry(0.1, 7, 5), furL, 0, 1.13, 0.86, true, g);
    for (const s of [-1, 1]) { const e = put(new THREE.ConeGeometry(0.05, 0.34, 5), fur, s * 0.08, 1.52, 0.62, true, g); e.rotation.z = -s * 0.35; e.rotation.x = -0.25;
      put(new THREE.SphereGeometry(0.022, 5, 3), dark, s * 0.1, 1.31, 0.78, false, g); }
    put(new THREE.BoxGeometry(0.06, 0.3, 0.32), dark, 0, 1.25, 0.42, false, g);                            // criniera
    const tail = put(new THREE.CylinderGeometry(0.02, 0.03, 0.4, 4), fur, 0, 0.75, -0.6, true, g); tail.rotation.x = -0.3;
    // basto con le ceste piene di doni
    put(new THREE.BoxGeometry(0.5, 0.06, 0.6), red, 0, 1.06, -0.02, true, g);
    for (const s of [-1, 1]) {
      put(new THREE.CylinderGeometry(0.2, 0.15, 0.36, 8), col('#c98446'), s * 0.36, 0.86, -0.02, true, g);
      for (let k = 0; k < 4; k++) put(new THREE.BoxGeometry(0.13, 0.13, 0.13), col(['#d23424', '#4994c6', '#f4c63c', '#76c1ae'][(k + (s > 0)) % 4]), s * 0.36 + 0.06 * Math.cos(k * 1.6), 1.1 + 0.05 * (k % 2), -0.02 + 0.07 * Math.sin(k * 1.6), true, g);
    }
    put(new THREE.SphereGeometry(0.045, 6, 4), gold, 0, 0.98, 0.58, false, g);                              // campanellino
  }
  for (let k = 0; k < 9; k++) {                                                                          // pacchetti e dolci sulla soglia
    const x = 24.2 + 0.36 * (k % 4) + 0.1 * Math.floor(k / 4), z = 4.6 - 0.2 * Math.floor(k / 4), y = 0.12 + 0.24 * Math.floor(k / 6);
    const s = 0.2 + 0.08 * hash(k, 1, 70);
    put(new THREE.BoxGeometry(s, s, s), col(['#d23424', '#4994c6', '#f4c63c', '#76c1ae', '#fff6ec', '#e95631', '#7e2c3a', '#46702a', '#e99a9d'][k]), x, y + s / 2 - 0.1, z).rotation.y = k;
    put(new THREE.BoxGeometry(s * 1.02, s * 1.02, 0.03), gold, x, y + s / 2 - 0.1, z, false).rotation.y = k;
  }
  // neve che cade sul Nord (punti di 1 pixel, cadono piano; periodici in P secondi)
  const flakes = (() => {
    const n = 2600, pos = new Float32Array(n * 3), base = [];
    for (let i = 0; i < n; i++) {
      const near = i < 700;                                                           // un po' di fiocchi vicino alla finestra
      const x = near ? -3 + 6 * hash(i, 1, 80) : -22 + 66 * hash(i, 1, 80), z = near ? -11.9 + 6 * hash(i, 2, 80) : -26 + 46 * hash(i, 2, 80);
      base.push([x, 14 * hash(i, 3, 80), z, hash(i, 4, 80)]);
    }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: new THREE.Color('#f4f0ee'), size: 2, sizeAttenuation: false }));
    pts.userData.noGlow = true; pts.frustumCulled = false; scene.add(pts);
    return (tau) => {
      for (let i = 0; i < n; i++) {
        const [x, y, z, ph] = base[i], fall = 14 / P * 1;                             // un giro di 14 m in P secondi
        pos[i * 3] = x + 0.25 * Math.sin(2 * Math.PI * (tau / P * 2 + ph));
        pos[i * 3 + 1] = ((y - fall * tau) % 14 + 14) % 14;
        pos[i * 3 + 2] = z;
      }
      geo.attributes.position.needsUpdate = true;
    };
  })();

  // =================================================================================================================
  // SIRACUSA: il tempio dorico in rovina sul mare, la lucerna sull'ara
  // =================================================================================================================
  const [SX, SZ] = SIRA;
  const lime = tint('#f0dcb0', 0.2), limeD = tint('#d8bc8a', 0.1);
  putW(new THREE.BoxGeometry(26, 0.3, 26), Mt.travertino, SX - 6, -0.15, SZ);
  // scogli e riva verso est
  for (let i = 0; i < 26; i++) B.add(placed(new THREE.DodecahedronGeometry(0.7 + 0.8 * hash(i, 1, 90), 0), SX + 4.6 + 1.4 * hash(i, 2, 90), SEA + 0.2, SZ - 13 + i * 1.05, { ry: i }), G.roccia);
  {
    // stilobate a tre gradini e colonne doriche (alcune spezzate), un pezzo di architrave
    const tx = SX - 3.5, tz = SZ - 9.0, Lx = 7.0, Lz = 13.0;
    for (let k = 0; k < 3; k++) putW(new THREE.BoxGeometry(Lx + 1.6 - k * 0.5, 0.3, Lz + 1.6 - k * 0.5), lime, tx, 0.15 + k * 0.3, tz);
    const col_ = (x, z, h, broken) => {
      const c = put(new THREE.CylinderGeometry(0.36, 0.44, h, 12), lime, x, 0.9 + h / 2, z);
      if (!broken) {
        put(new THREE.CylinderGeometry(0.52, 0.38, 0.22, 12), lime, x, 0.9 + h + 0.11, z);
        put(new THREE.BoxGeometry(1.1, 0.2, 1.1), limeD, x, 0.9 + h + 0.32, z);
      } else put(new THREE.CylinderGeometry(0.3, 0.36, 0.12, 7), limeD, x + 0.05, 0.9 + h + 0.03, z).rotation.z = 0.25;
      return c;
    };
    const hc = 4.6;
    for (let i = 0; i < 6; i++) for (const s of [-1, 1]) {
      const z = tz - Lz / 2 + 0.6 + i * (Lz - 1.2) / 5, x = tx + s * (Lx / 2 - 0.6);
      const br = hash(i, s + 2, 91) < 0.35 || (s > 0 && i > 3);
      col_(x, z, br ? 1.2 + 2.4 * hash(i, s + 5, 91) : hc, br);
    }
    // architrave e fregio su tre colonne della fila ovest
    putW(new THREE.BoxGeometry(1.1, 0.7, (Lz - 1.2) / 5 * 2 + 1.0), limeD, tx - (Lx / 2 - 0.6), 0.9 + hc + 0.42 + 0.35, tz - Lz / 2 + 0.6 + (Lz - 1.2) / 5);
    for (let k = 0; k < 5; k++) put(new THREE.BoxGeometry(1.12, 0.5, 0.2), k % 2 ? lime : limeD, tx - (Lx / 2 - 0.6), 0.9 + hc + 1.37, tz - Lz / 2 + 0.6 + k * 0.6);
    // rocchi caduti nell'erba
    for (let k = 0; k < 4; k++) put(new THREE.CylinderGeometry(0.38, 0.4, 0.8, 12), lime, tx + 5 + 0.9 * k, 0.38, tz + 3 + 1.4 * hash(k, 1, 92)).rotation.set(Math.PI / 2, 0, k);
  }
  // l'ara di pietra con la LUCERNA accesa (sempre accesa: la luce della santa)
  const LAMP = [SX - 1.0, 1.0, SZ + 1.5];
  {
    const [lx, , lz] = LAMP;
    putW(new THREE.BoxGeometry(0.62, 0.86, 0.62), lime, lx, 0.43, lz);
    putW(new THREE.BoxGeometry(0.78, 0.12, 0.78), limeD, lx, 0.92, lz);
    putW(new THREE.BoxGeometry(0.78, 0.1, 0.78), limeD, lx, 0.05, lz);
    const tc = col('#c8673a'), tcD = col('#8e4a28');
    const body = put(new THREE.SphereGeometry(0.15, 12, 6), tc, lx, LAMP[1] + 0.06, lz); body.scale.set(1, 0.45, 1);
    put(new THREE.CylinderGeometry(0.06, 0.08, 0.025, 10), tcD, lx, LAMP[1] + 0.12, lz);
    const spout = put(new THREE.CylinderGeometry(0.035, 0.05, 0.16, 6), tc, lx + 0.15, LAMP[1] + 0.07, lz); spout.rotation.z = Math.PI / 2 + 0.25;
    const hd = put(new THREE.TorusGeometry(0.05, 0.016, 4, 8, Math.PI * 1.3), tc, lx - 0.16, LAMP[1] + 0.1, lz); hd.rotation.y = Math.PI / 2;
    const fl = put(new THREE.ConeGeometry(0.03, 0.12, 7), glow('#ffd070'), lx + 0.24, LAMP[1] + 0.17, lz, false);
    put(new THREE.SphereGeometry(0.022, 6, 4), glow('#fff6ec'), lx + 0.235, LAMP[1] + 0.13, lz, false);
    const L = new THREE.PointLight(0xffb060, 2.6, 8, 1.2); L.position.set(lx + 0.35, LAMP[1] + 0.6, lz + 0.2); scene.add(L);
    scene.userData.lampFlame = fl; scene.userData.lampLight = L;
  }
  // case bianche antiche sulla collina dietro, ulivi, cipressi, fichi d'India, agavi
  for (let i = 0; i < 14; i++) {
    const x = SX - 12 - 10 * hash(i, 1, 93), z = SZ - 10 + 22 * hash(i, 2, 93), w = 2.4 + 2 * hash(i, 3, 93), h = 2.2 + 1.6 * hash(i, 4, 93);
    const y = height(x, z);
    putW(new THREE.BoxGeometry(w, h, w * 0.9), tint('#f6e8d2', 0.3), x, y + h / 2, z);
    put(new THREE.BoxGeometry(w + 0.2, 0.15, w * 0.9 + 0.2), terracotta, x, y + h + 0.07, z);
    put(new THREE.PlaneGeometry(0.6, 1.1), woodD, x + w / 2 + 0.02, y + 0.55, z, false).rotation.y = Math.PI / 2;
  }
  for (let i = 0; i < 26; i++) {
    const x = SX - 8 - 14 * hash(i, 1, 94), z = SZ - 13 + 26 * hash(i, 2, 94), y = height(x, z), k = hash(i, 3, 94);
    if (Math.abs(x - (SX - 3.5)) < 5.5 && Math.abs(z - (SZ - 9)) < 8.5) continue;
    if (Math.hypot(x - (SX - 5), z - (SZ + 4)) < 6) continue;
    if (k < 0.45) olive(B, T, x, y, z, 3.4, i); else if (k < 0.75) cypress(B, T, x, y, z, 6.5); else pine(B, T, x, y, z, 6);
  }
  for (const [x, z] of [[SX + 1.8, SZ + 3.4], [SX - 1.6, SZ + 4.2], [SX + 2.6, SZ - 6]]) {             // fichi d'India
    for (let k = 0; k < 7; k++) B.add(placed(new THREE.SphereGeometry(0.22, 6, 3), x + 0.25 * Math.cos(k * 2.1), 0.3 + 0.28 * (k % 3), z + 0.18 * Math.sin(k * 2.1), { s: [1, 1.2, 0.35], ry: k }), col('#6e8c30'));
    for (let k = 0; k < 4; k++) B.add(placed(new THREE.SphereGeometry(0.05, 5, 3), x + 0.3 * Math.cos(k), 0.75 + 0.1 * k % 2, z + 0.05), col('#e95631'));
  }
  for (const [x, z] of [[SX + 3.2, SZ + 1.0], [SX - 2.8, SZ - 1.4]]) for (let q = 0; q < 7; q++)
    B.add(placed(new THREE.ConeGeometry(0.08, 0.8, 3), x + 0.12 * Math.cos(q), 0.35, z + 0.12 * Math.sin(q), { rz: 0.6 * Math.cos(q * 1.7), rx: 0.6 * Math.sin(q * 1.7) }), col('#78a860'));
  // vele antiche lontane sul mare
  for (const [x, z, s] of [[SX + 26, SZ - 14, 1], [SX + 40, SZ + 6, 0.8]]) {
    put(new THREE.BoxGeometry(1.0 * s, 0.4 * s, 3.6 * s), woodD, x, SEA + 0.2, z);
    put(new THREE.PlaneGeometry(2.4 * s, 2.0 * s), col('#f6e8d2', { side: THREE.DoubleSide }), x, SEA + 1.6 * s, z).rotation.y = Math.PI / 2;
  }

  // =================================================================================================================
  // PORTO SICILIANO (Palermo), 1646: la nave del grano entra in porto all'alba
  // =================================================================================================================
  const [PX, PZ] = PORTO;
  putW(new THREE.BoxGeometry(34, 2.0, 14), Mt.lastricato, PX, -1.0, PZ + 3.5 + 7);                 // banchina (bordo a z = 203.5)
  putW(new THREE.BoxGeometry(34, 0.3, 0.6), Mt.travertino, PX, 0.0, PZ - 2.2);
  const bitta = (x, z) => { put(new THREE.CylinderGeometry(0.16, 0.2, 0.55, 8), iron, x, 0.42, z); put(new THREE.SphereGeometry(0.2, 8, 4, 0, Math.PI * 2, 0, Math.PI / 2), iron, x, 0.68, z); };
  for (const x of [PX - 9, PX - 3, PX + 4, PX + 10]) bitta(x, PZ - 1.6);
  // sacchi di grano, botti, casse
  const sack = col('#d8b070'), sackD = col('#a87c3c');
  const sackAt = (x, y, z, r = 0) => { const s = put(new THREE.CapsuleGeometry(0.22, 0.32, 3, 7), (Math.round(x * 7 + z * 3) % 3) ? sack : sackD, x, y + 0.22, z); s.rotation.set(Math.PI / 2, 0, r); s.scale.set(1, 1, 0.75); };
  for (let k = 0; k < 10; k++) sackAt(PX - 6.2 + 0.62 * (k % 5), 0.36 * Math.floor(k / 5), PZ + 1.2 + 0.1 * (k % 2), 0.2 * k);
  for (let k = 0; k < 6; k++) sackAt(PX + 5.2 + 0.62 * (k % 3), 0.36 * Math.floor(k / 3), PZ + 0.6, 0.3 * k);
  const barrel = (x, z) => { put(new THREE.CylinderGeometry(0.3, 0.3, 0.8, 10), wood, x, 0.4, z); for (const y of [0.15, 0.65]) put(new THREE.CylinderGeometry(0.31, 0.31, 0.05, 10), iron, x, y, z, false); put(new THREE.SphereGeometry(0.3, 10, 4), woodD, x, 0.4, z).scale.set(1.06, 0.55, 1.06); };
  barrel(PX - 1.6, PZ + 2.8); barrel(PX - 2.3, PZ + 3.3); barrel(PX + 3.0, PZ + 3.0);
  // la cassa con la CIOTOLA DI CUCCÌA (grano bollito, ricotta), accanto al lupo
  const CUCCIA = [PX + 0.75, 0.62, PZ + 1.1];
  {
    const [cx, , cz] = CUCCIA;
    put(new THREE.BoxGeometry(0.55, 0.56, 0.45), woodL, cx, 0.28, cz); put(new THREE.BoxGeometry(0.57, 0.05, 0.47), woodD, cx, 0.4, cz, false);
    put(new THREE.CylinderGeometry(0.22, 0.13, 0.13, 12), col('#c8673a'), cx, 0.63, cz);
    put(new THREE.CylinderGeometry(0.2, 0.2, 0.02, 12), col('#f0d8a0'), cx, 0.69, cz);
    for (let k = 0; k < 12; k++) put(new THREE.SphereGeometry(0.022, 4, 3), col(k % 3 ? '#d8b070' : '#fff4d8'), cx + 0.13 * Math.cos(k * 2.4) * Math.sqrt(k / 12), 0.705, cz + 0.13 * Math.sin(k * 2.4) * Math.sqrt(k / 12), false);
    put(new THREE.SphereGeometry(0.03, 5, 3), col('#3a1e10'), cx - 0.05, 0.71, cz + 0.04, false);              // un pezzetto di cioccolato
    for (let k = 0; k < 5; k++) put(new THREE.SphereGeometry(0.05, 6, 4), col('#d8b070'), cx + 0.6 + 0.08 * k, 0.05, cz + 0.2 * Math.sin(k), false).scale.set(1, 0.4, 1);   // chicchi caduti
  }
  // la NAVE del Seicento carica di grano (tre alberi, vele quadre, castello di poppa), prua verso il porto
  const ship = new THREE.Group(); ship.position.set(PX - 4.5, SEA, PZ - 24); ship.rotation.y = 0.5; scene.add(ship);
  {
    const len = 13, add = (geo, m, x, y, z, sh = true) => put(geo, m, x, y, z, sh, ship);
    const hull = new THREE.BoxGeometry(len * 0.3, len * 0.2, len, 2, 2, 10), p = hull.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const zz = p.getZ(i) / (len / 2), y = p.getY(i), bot = y < 0;
      const taper = Math.pow(1 - Math.min(1, Math.max(0, zz)) ** 2, 0.6) * (zz < 0 ? 1 - 0.25 * zz * zz : 1);
      p.setX(i, p.getX(i) * Math.max(0.06, taper) * (bot ? 0.6 : 1));
      p.setY(i, y + (bot ? len * 0.02 * zz * zz : len * 0.06 * zz * zz));
    }
    hull.computeVertexNormals();
    add(hull, col('#6e3420'), 0, 0.9, 0);
    const band = add(hull.clone(), col('#e4b45a'), 0, 0.9 + len * 0.07, 0, false); band.scale.set(1.03, 0.16, 1.01);
    add(new THREE.BoxGeometry(len * 0.28, 1.6, 3.0), col('#8e4a28'), 0, 2.6, -len / 2 + 1.6);              // castello di poppa
    add(new THREE.BoxGeometry(len * 0.3, 0.12, 3.1), woodD, 0, 3.45, -len / 2 + 1.6);
    for (const s of [-1, 1]) for (let k = 0; k < 3; k++) bulb(new THREE.BoxGeometry(0.05, 0.3, 0.25), s * len * 0.14 + s * 0.02, 2.7, -len / 2 + 0.7 + k * 0.8, '#fceb7d', '#3e171e');
    add(new THREE.BoxGeometry(len * 0.24, 0.1, len * 0.7), woodL, 0, 2.0, 0.6);                             // ponte
    for (let k = 0; k < 9; k++) { const s = add(new THREE.CapsuleGeometry(0.22, 0.3, 3, 6), k % 3 ? sack : sackD, -0.7 + 0.45 * (k % 4), 2.25 + 0.3 * Math.floor(k / 4), 0.5 + 0.55 * Math.floor(k / 2) % 3); s.rotation.x = Math.PI / 2; }
    const bs = add(new THREE.CylinderGeometry(0.06, 0.1, 4.2, 6), woodD, 0, 3.2, len / 2 + 1.2); bs.rotation.x = Math.PI / 2 - 0.35;   // bompresso
    const sail = col('#f6e8d2', { side: THREE.DoubleSide }), sailD = col('#ead2b6', { side: THREE.DoubleSide });
    for (const [z, h, w] of [[3.4, 9.5, 4.6], [0.0, 11.5, 5.4], [-3.6, 8.0, 3.2]]) {
      add(new THREE.CylinderGeometry(0.1, 0.15, h, 6), woodD, 0, 2 + h / 2, z);
      for (const [y0, sh, sw] of [[0.42, 0.34, 1.0], [0.8, 0.24, 0.78]]) {
        const sg = new THREE.PlaneGeometry(w * sw, h * sh, 4, 2), sp = sg.attributes.position;
        for (let i = 0; i < sp.count; i++) sp.setZ(i, 0.35 * (1 - (sp.getX(i) / (w * sw / 2)) ** 2));          // vela gonfia di vento
        sg.computeVertexNormals();
        add(sg, y0 > 0.5 ? sailD : sail, 0, 2 + h * y0, z + 0.25);
        add(new THREE.CylinderGeometry(0.05, 0.05, w * sw + 0.4, 5), woodD, 0, 2 + h * y0 + h * sh / 2, z + 0.2).rotation.z = Math.PI / 2;
      }
      const fl = add(new THREE.PlaneGeometry(0.9, 0.5), col(z > 1 ? '#c62a24' : '#f4c63c', { side: THREE.DoubleSide }), 0, 2 + h + 0.3, z - 0.5);   // bandiere senza scritte
      fl.rotation.y = Math.PI / 2; fl.geometry.translate(0.45, 0, 0);
    }
    for (const s of [-1, 1]) add(new THREE.CylinderGeometry(0.02, 0.02, 9, 3), woodD, s * 1.6, 6.0, 2.0, false).rotation.x = 0.45;   // sartie
    // scia bianca
    for (let k = 0; k < 8; k++) add(new THREE.BoxGeometry(0.3, 0.05, 0.9), white, (k % 2 ? 1 : -1) * (0.9 + 0.3 * k), 0.08, len / 2 - 0.5 - k * 1.3, false);
  }
  // il molo col faro (a destra) e il monte sul mare (a sinistra), il palazzo con la cupola sulla riva
  putW(new THREE.BoxGeometry(3, 2.2, 20), Mt.travertino, PX + 12, -0.9, PZ - 12);
  for (let i = 0; i < 18; i++) B.add(placed(new THREE.DodecahedronGeometry(0.8 + 0.6 * hash(i, 1, 95), 0), PX + 13.8 + 0.8 * hash(i, 2, 95), SEA + 0.1, PZ - 3 - i * 1.1, { ry: i }), G.roccia);
  {
    const fx = PX + 12, fz = PZ - 21.5;
    putW(new THREE.CylinderGeometry(1.6, 1.8, 1.0, 10), Mt.travertino, fx, 0.4, fz);
    putW(new THREE.CylinderGeometry(0.8, 1.0, 7, 10), lime, fx, 4.4, fz);
    put(new THREE.CylinderGeometry(1.0, 1.0, 0.12, 10), iron, fx, 7.96, fz);
    bulb(new THREE.CylinderGeometry(0.5, 0.5, 0.8, 8), fx, 8.42, fz, '#fceb7d', '#b8deef');
    put(new THREE.ConeGeometry(0.75, 0.8, 8), terracotta, fx, 9.2, fz);
    lampLight(fx, 8.4, fz + 1.2, 26, 26);
  }
  B.add(placed(new THREE.IcosahedronGeometry(10, 1), PX - 32, SEA + 2.5, PZ - 34, { s: [1.5, 1.1, 1.0] }), G.roccia);      // il monte sul mare
  B.add(placed(new THREE.IcosahedronGeometry(7, 1), PX - 26, SEA + 1.0, PZ - 24, { s: [1.3, 0.8, 1.1] }), G.macchia);
  for (let i = 0; i < 6; i++) {
    const x = PX - 15 + 3.6 * i, z = PZ + 8.5, w = 3.4, h = 7 + 3 * hash(i, 1, 96);
    putW(new THREE.BoxGeometry(w, h, 6), tint(['#f4d07c', '#ecac7e', '#f6e8d2', '#e4b45a', '#e99a9d', '#f4d07c'][i], 0.15), x, h / 2, z);
    put(new THREE.BoxGeometry(w + 0.2, 0.2, 6.2), white, x, h + 0.1, z);
    for (let f = 0; f < 2; f++) windowAt(scene, surf, W_, x, 2.4 + f * 2.8, z - 3.03, Math.PI, 300 + i * 5 + f, { w: 0.8, h: 1.3, glowBias: 0.4 });
  }
  { const cx = PX - 9, cz = PZ + 14;
    putW(new THREE.CylinderGeometry(3.2, 3.4, 4, 12), tint('#f6e8d2', 0.2), cx, 10 + 2, cz);
    put(new THREE.SphereGeometry(3.3, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), col('#c8673a'), cx, 14, cz);
    put(new THREE.CylinderGeometry(0.5, 0.6, 1.2, 8), white, cx, 17.7, cz); put(new THREE.SphereGeometry(0.5, 8, 5, 0, Math.PI * 2, 0, Math.PI / 2), col('#c8673a'), cx, 18.3, cz); }
  const doves = birds(scene, white, 8, { cx: PX - 1, cy: 7.5, cz: PZ - 6, r: 6, P, seed: 13, size: 0.4 });

  // per la veduta dall'alto: un alone di luce sui tre luoghi (si accende col buio, come le luci della città)
  const halos = [];
  if (spec.aerial) {
    const moon = new THREE.DirectionalLight(0x9fb4ff, 1.1); moon.position.set(60, 120, 300); moon.target.position.set(40, 0, 100);
    scene.add(moon, moon.target);
    for (const [x, z] of [[NORD[0] + 4, NORD[1]], [PX, PZ + 2], [SX - 2, SZ]]) { const L = new THREE.PointLight(0xffb860, 3000, 70, 1.6); L.position.set(x, 14, z); scene.add(L); }
  }
  if (spec.aerial) for (const [x, z, r] of [[NORD[0] + 4, NORD[1], 7], [PX, PZ + 2, 4.5], [SX - 2, SZ, 4]]) {
    for (const [k, a] of [[0.5, 0.95], [1, 0.55], [1.8, 0.25], [2.8, 0.12]]) {
      const m = put(new THREE.CircleGeometry(r * k, 20), new THREE.MeshBasicMaterial({ color: new THREE.Color('#ffc870'), transparent: true, opacity: a, depthWrite: false, blending: THREE.AdditiveBlending }), x, 0.6 + k * 0.05, z, false);
      m.rotation.x = -Math.PI / 2; halos.push(m);
    }
  }

  B.build(scene);

  function update(t, tau) {
    aim(camera, shots[Math.min(shots.length - 1, Math.max(0, Math.floor(t)))]);
    const w = 2 * Math.PI / P;
    mare.set(tau);
    flakes(tau);
    doves(tau);
    const fk = 1 + 0.12 * Math.sin(w * 6 * tau) + 0.06 * Math.sin(w * 11 * tau + 1);          // le fiamme tremano
    scene.userData.flame.scale.set(1, fk, 1); scene.userData.candle.intensity = 2.2 * fk;
    scene.userData.lampFlame.scale.set(1, fk, 1); scene.userData.lampLight.intensity = 2.6 * fk;
    ship.position.y = SEA + 0.08 * Math.sin(w * 2 * tau); ship.rotation.z = 0.03 * Math.sin(w * 2 * tau + 1); ship.rotation.x = 0.015 * Math.sin(w * tau);
  }
  const anchors = { lamp: new THREE.Vector3(...LAMP), cuccia: new THREE.Vector3(...CUCCIA), sill: new THREE.Vector3(0, SILL_Y, -12.4) };
  return {
    scene, camera, anchors, interior: () => !!spec.inside,
    post: spec.aerial ? { fogColor: [0.1, 0.13, 0.25], fogNear: 220, fogFar: 900, fogSteps: 4, fogMax: 0.45, sat: 1.1, ditherBias: 0.55 }
      : { fogColor: [0.72, 0.87, 0.94], fogNear: 40, fogFar: 320, fogSteps: 4, fogMax: 0.5, sat: 1.1, ditherBias: 0.55 },
    update,
  };
}
