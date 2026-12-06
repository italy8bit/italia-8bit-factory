// ROMA ANTICA, una giornata in soggettiva ("A Day in Ancient Rome at 64x Speed").
// Un unico mondo con 5 luoghi lontani tra loro (si vede solo quello dove sta la camera):
//   BAL    x = 0     terrazza di un'insula sopra i tetti (alba e notte; il loop parte e finisce qui)
//   STREET x = 1000  strada del mercato della Subura (mattino)
//   FORUM  x = 2000  il Foro con tempio, basilica, curia, rostri (mezzogiorno)
//   COLOS  x = 3000  dentro il Colosseo, sugli spalti (pomeriggio)
//   BATHS  x = 4000  piscina delle terme al tramonto
// L'ora del giorno (spec.hours: chiavi [t, ore]) guida cielo a 8 fasce, sole, ombre, nebbia, lampade e stelle.
import * as THREE from '../vendor/three/three.module.js';
import { skyDome, cloud, TEX, toon, hash, smooth, pixelTexture } from '../lib/pixel.js';
import { mat, color, umbrellaPine, cypress } from '../lib/kit.js';
import { roman } from '../lib/romans.js';

// ------------------------------------------------------------------ texture
TEX.basalt = () => pixelTexture(32, (x, y) => {          // basoli: poligoni di basalto con fughe chiare
  const cx = Math.floor(x / 8), cy = Math.floor((y + (cx % 2) * 4) / 8);
  const fx = (x % 8), fy = ((y + (cx % 2) * 4) % 8);
  if (fx === 0 || fy === 0 || (fx + fy) % 11 === 0) return ['pietra', 0.42];
  return ['grigi', 0.22 + 0.2 * hash(cx, cy, 3) + (hash(x, y, 5) > 0.92 ? 0.1 : 0)];
});
TEX.marbleW = () => pixelTexture(32, (x, y) => ['bianco', 0.8 + 0.1 * smooth(x, y, 8, 2) - (Math.abs(Math.sin(x * 0.2 + y * 0.31 + smooth(x, y, 6, 9) * 3)) < 0.07 ? 0.2 : 0)]);
TEX.travertineB = () => pixelTexture(32, (x, y) => {
  const row = Math.floor(y / 8), off = (row % 2) * 8, joint = (y % 8 === 0) || ((x + off) % 16 === 0);
  return joint ? ['pietra', 0.45] : ['crema', 0.55 + 0.1 * smooth(x, y, 6, 3) - (hash(x, y, 2) > 0.94 ? 0.15 : 0)];
});
TEX.insula = (ramp = 'ocra', seed = 1) => pixelTexture(32, (x, y) => {   // facciata: finestrelle con scuri
  const wx = x % 16, wy = y % 16;
  if (wx > 5 && wx < 11 && wy > 4 && wy < 12) return (wx === 6 || wx === 10) ? ['legno', 0.4] : ['notte', 0.15];
  if (wy === 13 && wx > 4 && wx < 12) return ['pietra', 0.7];
  return [ramp, 0.5 + 0.1 * (smooth(x, y, 8, seed) - 0.5) + (hash(x, y, seed) > 0.95 ? 0.08 : 0)];
});
TEX.arcades = () => pixelTexture(32, (x, y) => {           // arcate del Colosseo (una campata per tile)
  const cx = x - 16, inArch = Math.abs(cx) < 9 && (y > 10 || (cx * cx + (y - 10) ** 2 < 81)) && y < 30;
  if (inArch) return ['notte', 0.12 + (y > 26 ? 0.1 : 0)];
  if (Math.abs(cx) > 12 && Math.abs(cx) < 15 && y > 4) return ['crema', 0.75];    // semicolonne
  if (y < 3) return ['crema', 0.82];
  return ['crema', 0.55 + 0.08 * smooth(x, y, 6, 4) - (hash(x, y, 7) > 0.93 ? 0.12 : 0)];
});
TEX.seats = () => pixelTexture(16, (x, y) => y < 3 ? ['bianco', 0.85] : ['pietra', 0.55 + 0.1 * hash(x, y, 2)]);
TEX.sand = () => pixelTexture(32, (x, y) => ['ocra', 0.68 + 0.08 * smooth(x, y, 6, 2) + (hash(x, y, 3) > 0.9 ? 0.08 : 0) - (hash(x, y, 4) > 0.95 ? 0.15 : 0)]);
TEX.poolW = () => pixelTexture(32, (x, y) => ['mare', 0.55 + (Math.sin(x * 0.5 + y * 0.9) * Math.sin(y * 0.6 - x * 0.2) > 0.5 ? 0.3 : 0) - (hash(x, y, 2) > 0.9 ? 0.1 : 0)]);
TEX.awning = (a = 'tessuto', b = 'bianco') => pixelTexture(16, (x, y) => (Math.floor(x / 4) % 2) ? [a, 0.6] : [b, 0.85]);
TEX.redPlaster = () => pixelTexture(32, (x, y) => ['muro', 0.32 + 0.08 * smooth(x, y, 8, 6) + ((x % 32 === 0 || y % 16 === 0) ? -0.1 : 0)]);

// ------------------------------------------------------------------ utilità
const clamp01 = x => Math.min(1, Math.max(0, x));
const sstep = x => { x = clamp01(x); return x * x * (3 - 2 * x); };
const EASES = {
  io: sstep, lin: clamp01, out: x => 1 - (1 - clamp01(x)) ** 3, in: x => clamp01(x) ** 3,
  inOutSine: x => -(Math.cos(Math.PI * clamp01(x)) - 1) / 2,
  whipOut: x => clamp01(x) ** 3, whipIn: x => 1 - (1 - clamp01(x)) ** 3,
};
function track(keys, t) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, a] = keys[i], [t1, b, e] = keys[i + 1];
    if (t < t1) { const k = (EASES[e || 'io'])((t - t0) / (t1 - t0)); return Array.isArray(a) ? a.map((v, j) => v + (b[j] - v) * k) : a + (b - a) * k; }
  }
  return keys[keys.length - 1][1];
}
const hexV = h => new THREE.Color(h);
const lerpC = (a, b, k) => a.clone().lerp(b, k);

// cieli a 8 fasce (zenit -> orizzonte)
const SKIES = {
  night: ['#0a0e2a', '#0e1838', '#14204a', '#1e3266', '#2c4a86', '#4466a0', '#55407a', '#6a7fb4'],
  dawn: ['#2e2350', '#55407a', '#8a5a9a', '#c27aa8', '#ee9aa8', '#fbbfa8', '#ffdcb4', '#fff2d8'],
  morning: ['#2a74a0', '#3a8ab4', '#48a0c8', '#62b4d4', '#7cc8e0', '#9cd8ea', '#bce8f4', '#feebb9'],
  noon: ['#1a4a70', '#2a74a0', '#3a8ab4', '#48a0c8', '#62b4d4', '#7cc8e0', '#9cd8ea', '#bce8f4'],
  afternoon: ['#2a74a0', '#48a0c8', '#62b4d4', '#7cc8e0', '#9cd8ea', '#bce8f4', '#f4e1cd', '#f9d180'],
  sunset: ['#3a1838', '#6a2448', '#a03a50', '#d0584c', '#ec8046', '#f8a850', '#fcd27a', '#fff0b8'],
  dusk: ['#14204a', '#2c2a5a', '#55407a', '#8a5a9a', '#c27aa8', '#ee9aa8', '#f8a850', '#fcd27a'],
};
// luce per ora: [ora, cielo, colore sole, intensità sole, cielo emisfero, terra emisfero, intensità emisfero, nebbia, notte 0..1]
const LIGHT_KEYS = [
  [4.5, 'night', '#a0b0e0', 0.7, '#7a90d0', '#2c3a6a', 1.0, '#14204a', 1],
  [6.0, 'dawn', '#ffb090', 1.5, '#c27aa8', '#7a3a2c', 0.9, '#ee9aa8', 0.15],
  [8.0, 'morning', '#fff0c8', 2.1, '#cfe8ff', '#b07850', 1.15, '#bce8f4', 0],
  [12.0, 'noon', '#fffbe8', 2.6, '#d8f0ff', '#c09060', 1.2, '#bce8f4', 0],
  [15.0, 'afternoon', '#ffe0a0', 2.3, '#cfe8ff', '#b07850', 1.1, '#f4e1cd', 0],
  [18.5, 'sunset', '#ffb070', 1.9, '#f8c8a0', '#6a4458', 1.0, '#f8a850', 0.1],
  [20.0, 'dusk', '#c08090', 0.8, '#a08ab4', '#2c2a5a', 0.85, '#8a5a9a', 0.6],
  [21.5, 'night', '#a0b0e0', 0.7, '#7a90d0', '#2c3a6a', 1.0, '#14204a', 1],
  [28.5, 'night', '#a0b0e0', 0.7, '#7a90d0', '#2c3a6a', 1.0, '#14204a', 1],
  [30.0, 'dawn', '#ffb090', 1.5, '#c27aa8', '#7a3a2c', 0.9, '#ee9aa8', 0.15],
];
function lightAt(h) {
  let i = 0;
  while (i < LIGHT_KEYS.length - 2 && LIGHT_KEYS[i + 1][0] <= h) i++;
  const A = LIGHT_KEYS[i], B = LIGHT_KEYS[i + 1];
  const k = sstep((h - A[0]) / (B[0] - A[0]));
  const sky = SKIES[A[1]].map((c, j) => lerpC(hexV(c), hexV(SKIES[B[1]][j]), k));
  return {
    sky, sun: lerpC(hexV(A[2]), hexV(B[2]), k), sunI: A[3] + (B[3] - A[3]) * k,
    hemiS: lerpC(hexV(A[4]), hexV(B[4]), k), hemiG: lerpC(hexV(A[5]), hexV(B[5]), k), hemiI: A[6] + (B[6] - A[6]) * k,
    fog: lerpC(hexV(A[7]), hexV(B[7]), k), night: A[8] + (B[8] - A[8]) * k,
  };
}

export async function create(spec, { W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, W / H, 0.05, 1400);
  scene.add(camera);
  const sky = skyDome('alba', { hor: 0.99, top: 0.02 });
  sky.userData.noNormals = true; scene.add(sky);
  const hemi = new THREE.HemisphereLight(0xffffff, 0x886644, 1.0); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffffff, 2.0); scene.add(sun); scene.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0006;
  Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 260 });

  const areas = {};
  const mkArea = (name, x) => { const g = new THREE.Group(); g.position.x = x; g.userData.ox = x; scene.add(g); areas[name] = g; return g; };
  const glowMats = [];                      // materiali che si accendono di notte (finestre, torce)
  const glow = (hexOn, hexOff = '#2a1018') => { const m = new THREE.MeshBasicMaterial({ color: hexV(hexOff) }); m.userData = { on: hexV(hexOn), off: hexV(hexOff) }; glowMats.push(m); return m; };
  const B = (w, h, d, m, x, y, z, p, ry = 0) => {
    const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.rotation.y = ry;
    o.castShadow = o.receiveShadow = true; p.add(o); return o;
  };
  const C = (rt, rb, h, seg, m, x, y, z, p) => {
    const g = new THREE.CylinderGeometry(rt, rb, h, seg).toNonIndexed(); g.computeVertexNormals();
    const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;
  };
  const tm = (name, rep, args) => { const t = (args ? TEX[name](...args) : TEX[name]()); t.repeat.set(rep[0], rep[1]); return toon({ map: t }); };
  const people = [];                        // {fig, mode, path(t)->[x,z,ry], speed, phase}
  const addPerson = (p, fig, cfg) => { p.add(fig); people.push({ fig, ...cfg }); return fig; };

  // colonna con base e capitello
  const column = (p, x, z, h, r = 0.45, m = null, y0 = 0) => {
    const mm = m || tm('marbleW', [1, 3]);
    C(r, r * 1.1, h, 10, mm, x, y0 + h / 2, z, p);
    B(r * 2.6, 0.3, r * 2.6, mm, x, y0 + 0.15, z, p);
    B(r * 2.8, 0.45, r * 2.8, mm, x, y0 + h + 0.2, z, p);
  };
  // insula: blocco a più piani con facciata, tetto a falde, balconcino di legno
  const insula = (p, x, z, w, d, h, ramp, seed, ry = 0, roof = true) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; p.add(g);
    const m = tm('insula', [w / 3, h / 3], [ramp, seed]);
    B(w, h, d, m, 0, h / 2, 0, g);
    if (roof) {
      const rf = new THREE.Mesh(new THREE.ConeGeometry(Math.max(w, d) * 0.72, 2.2, 4).toNonIndexed(), mat('tiles', [4, 2]));
      rf.geometry.computeVertexNormals(); rf.rotation.y = Math.PI / 4; rf.scale.set(w / Math.max(w, d), 1, d / Math.max(w, d));
      rf.position.y = h + 1.1; rf.castShadow = true; g.add(rf);
    }
    return g;
  };

  // ======================================================== BAL: terrazza sopra Roma
  const bal = mkArea('BAL', 0);
  const TY = 12;
  B(10, 0.3, 8, tm('cobbles', [6, 5]), 0, TY - 0.15, 1.5, bal);
  B(10, TY - 0.3, 8, tm('insula', [3, 4], ['ocra', 3]), 0, (TY - 0.3) / 2, 1.5, bal);
  B(10, 0.85, 0.35, tm('redPlaster', [3, 1]), 0, TY + 0.42, -2.3, bal);       // parapetto
  B(10.2, 0.12, 0.5, tm('marbleW', [4, 1]), 0, TY + 0.9, -2.3, bal);
  for (const sd of [-1, 1]) B(0.35, 1.0, 8, tm('redPlaster', [3, 1]), sd * 4.9, TY + 0.5, 1.5, bal);
  // muro di casa dietro con porta (la camera parte dalla soglia)
  B(10, 4, 0.4, tm('insula', [3, 1.3], ['crema', 4]), 0, TY + 2, 5.6, bal);
  const vines = [];
  // vasi (anfore con piante), tavolo con pane e brocca, lucerna
  for (const [x, z, s] of [[-4.2, -1.6, 1], [4.2, -1.6, 1.1], [-4.3, 2.8, 0.9], [4.3, 3.2, 1]]) {
    const g = new THREE.Group(); g.position.set(x, TY, z); g.scale.setScalar(s); bal.add(g);
    C(0.32, 0.22, 0.7, 8, mat('tiles', [1, 1]), 0, 0.35, 0, g);
    for (let k = 0; k < 6; k++) { const lf = new THREE.Mesh(new THREE.IcosahedronGeometry(0.3, 0), color(k % 2 ? '#25552b' : '#4c923e')); lf.position.set(Math.cos(k) * 0.2, 0.9 + 0.2 * (k % 3), Math.sin(k) * 0.2); lf.scale.y = 1.3; lf.castShadow = true; g.add(lf); }
    for (let k = 0; k < 4; k++) { const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.08, 0), color(['#e99a9d', '#fff6ec', '#d23424', '#e99a9d'][k])); f.position.set(Math.cos(k * 1.7) * 0.25, 1.2 + 0.1 * k, Math.sin(k * 1.7) * 0.25); g.add(f); }
  }
  const table = new THREE.Group(); table.position.set(2.4, TY, -1.0); bal.add(table);
  B(1.2, 0.08, 0.7, mat('wood', [2, 1]), 0, 0.75, 0, table);
  for (const [x, z] of [[-0.5, -0.28], [0.5, -0.28], [-0.5, 0.28], [0.5, 0.28]]) B(0.07, 0.75, 0.07, mat('wood'), x, 0.375, z, table);
  C(0.18, 0.2, 0.08, 10, color('#ca8c43'), -0.25, 0.84, 0, table);           // pagnotta
  C(0.08, 0.12, 0.3, 8, color('#c05828'), 0.3, 0.94, 0.05, table);            // brocca
  for (let k = 0; k < 5; k++) { const o = new THREE.Mesh(new THREE.IcosahedronGeometry(0.035, 0), color('#25552b')); o.position.set(0.05 + k * 0.04, 0.82, -0.18); table.add(o); }
  const lamp = new THREE.Group(); lamp.position.set(-1.5, TY + 0.96, -2.3); bal.add(lamp);
  B(0.22, 0.07, 0.12, color('#c05828'), 0, 0.03, 0, lamp);
  const lampFlame = B(0.05, 0.09, 0.05, glow('#fceb7d', '#7d580e'), 0.12, 0.1, 0, lamp);
  // torce sul muro (di notte)
  const torches = [];
  for (const x of [-4.4, 4.4]) {
    const t = new THREE.Group(); t.position.set(x, TY + 2.2, 5.35); bal.add(t);
    B(0.08, 0.6, 0.08, mat('wood'), 0, 0, 0, t);
    const f = B(0.18, 0.3, 0.18, glow('#f8a850', '#4b2c0f'), 0, 0.4, 0, t); torches.push(f);
  }
  const balLight = new THREE.PointLight(0xffa050, 0, 14, 1.6); balLight.position.set(0, TY + 2.5, 3); bal.add(balLight);
  // città sotto: insulae, templi, Colosseo, Palatino, acquedotto, colline
  const city = new THREE.Group(); bal.add(city);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(900, 900), tm('basalt', [120, 120])); ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0, -300); ground.receiveShadow = true; city.add(ground);
  const winGlow = glow('#fcd27a', '#2a1018');
  const cityWin = [];
  const ramps = ['ocra', 'intonaco', 'crema', 'rosa', 'muro'];
  let k = 0;
  for (let gz = 0; gz < 16; gz++) for (let gx = 0; gx < 22; gx++) {
    const x = -165 + gx * 15 + hash(gx, gz, 1) * 5, z = -16 - gz * 15 - hash(gx, gz, 2) * 5;
    if (Math.hypot((x - 30) / 1.1, z + 175) < 70) continue;                     // spazio per il Colosseo
    if (Math.hypot(x + 85, z + 150) < 32) continue;                            // Campidoglio
    if (hash(gx, gz, 9) > 0.9) continue;                                       // piazzette
    const h = gz < 3 ? 4 + hash(gx, gz, 3) * 4 : 7 + hash(gx, gz, 3) * 9;
    const w = 8 + hash(gx, gz, 4) * 5, d = 8 + hash(gx, gz, 5) * 5;
    insula(city, x, z, w, d, h, ramps[k++ % ramps.length], (gx * 7 + gz) % 5);
    for (let q = 0; q < 3; q++) if (hash(gx * 3 + q, gz, 6) > 0.35) {
      const wi = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.2, 0.1), winGlow);
      wi.position.set(x - w * 0.35 + hash(gx, gz + q, 7) * w * 0.7, h * (0.25 + 0.55 * hash(gx + q, gz, 8)), z + d / 2 + 0.06); city.add(wi); cityWin.push(wi);
    }
  }
  // Colosseo esterno (lontano)
  const colosseumOuter = (p, x, y, z, s, inside = false) => {
    const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); p.add(g);
    const arc = TEX.arcades(); arc.repeat.set(80, 3);
    const wall = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 36, 80, 1, true), toon({ map: arc, side: THREE.DoubleSide }));
    wall.scale.set(94, 1, 78); wall.position.y = 18; g.add(wall);
    const at = TEX.travertineB(); at.repeat.set(60, 1);
    const attic = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 10, 80, 1, true), toon({ map: at, side: THREE.DoubleSide }));
    attic.scale.set(94, 1, 78); attic.position.y = 41; g.add(attic);
    for (let i = 0; i < 40; i++) {             // pali del velario
      const a = i / 40 * Math.PI * 2;
      const m = new THREE.Mesh(new THREE.BoxGeometry(0.5, 6, 0.5), mat('wood')); m.position.set(Math.cos(a) * 94, 49, Math.sin(a) * 78); g.add(m);
    }
    if (!inside) {                               // tetto chiuso di gradinate visto da fuori
      const top = new THREE.Mesh(new THREE.CylinderGeometry(1, 0.55, 14, 40, 1, true), tm('seats', [40, 6]));
      top.material.side = THREE.DoubleSide; top.scale.set(90, 1, 74); top.position.y = 38; g.add(top);
      const ar = new THREE.Mesh(new THREE.CircleGeometry(1, 40), tm('sand', [8, 8])); ar.rotation.x = -Math.PI / 2; ar.scale.set(48, 28, 1); ar.position.y = 31; g.add(ar);
    }
    return g;
  };
  colosseumOuter(city, 30, -1, -175, 0.62);
  // Campidoglio con tempio di Giove
  const hill = new THREE.Mesh(new THREE.ConeGeometry(42, 22, 9).toNonIndexed(), color('#6e8c30')); hill.geometry.computeVertexNormals();
  hill.position.set(-85, 4, -150); hill.scale.y = 1; city.add(hill);
  const temple = (p, x, y, z, s, ry = 0) => {
    const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); g.rotation.y = ry; p.add(g);
    const mw = tm('marbleW', [2, 1]);
    B(20, 3, 32, mw, 0, 1.5, 0, g);
    for (let i = 0; i < 6; i++) column(g, -8 + i * 3.2, 14, 12, 0.7, mw, 3);
    for (let i = 0; i < 6; i++) column(g, -8 + i * 3.2, 9, 12, 0.7, mw, 3);
    B(17, 12, 22, mw, 0, 9, -5, g);
    B(21, 1.6, 33, mw, 0, 15.8, 0, g);
    const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 11, 4.5, 3, 1).toNonIndexed(), mat('tiles', [3, 3]));
    ped.geometry.computeVertexNormals(); ped.rotation.x = Math.PI / 2; ped.rotation.z = Math.PI; ped.scale.set(1, 33 / 4.5 * 1, 0.42); ped.position.y = 18.4;
    ped.rotation.set(Math.PI / 2, 0, 0); ped.scale.set(1, 7.4, 0.42); g.add(ped);
    const tri = new THREE.Shape([new THREE.Vector2(-10.5, 0), new THREE.Vector2(10.5, 0), new THREE.Vector2(0, 4.2)]);
    const front = new THREE.Mesh(new THREE.ShapeGeometry(tri), mw); front.position.set(0, 16.6, 16.55); g.add(front);
    const relief = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape([new THREE.Vector2(-7, 0.4), new THREE.Vector2(7, 0.4), new THREE.Vector2(0, 3.2)])), color('#2a66aa')); relief.position.set(0, 16.6, 16.6); g.add(relief);
    const quad = B(1.6, 1.6, 1.6, color('#f4d13c', { emissive: hexV('#7d580e') }), 0, 21.6, 16, g);
    for (const sd of [-1, 1]) B(0.8, 1.2, 0.8, color('#f4d13c', { emissive: hexV('#7d580e') }), sd * 10, 17.9, 16, g);
    return g;
  };
  temple(city, -85, 15, -150, 0.9, 0.3);
  // Palatino: collina con palazzi
  const pal = new THREE.Mesh(new THREE.ConeGeometry(70, 26, 10).toNonIndexed(), color('#46702a')); pal.geometry.computeVertexNormals(); pal.position.set(-40, 2, -260); city.add(pal);
  for (let i = 0; i < 9; i++) insula(city, -70 + i * 8, -255 + (i % 3) * 6, 9, 10, 12 + (i % 2) * 6, i % 2 ? 'muro' : 'crema', i, 0, i % 3 !== 0);
  // acquedotto (archi lunghi in lontananza)
  const aq = new THREE.Group(); aq.position.set(0, 0, -360); city.add(aq);
  const aqT = TEX.arcades(); aqT.repeat.set(30, 1);
  const aqM = toon({ map: aqT });
  const aqW = new THREE.Mesh(new THREE.BoxGeometry(420, 26, 3), aqM); aqW.position.y = 13; aq.add(aqW);
  // pini e cipressi in città
  for (let i = 0; i < 22; i++) {
    const pn = i % 3 ? umbrellaPine(9 + hash(i, 1, 6) * 4, 4) : cypress(10, 1.1);
    pn.position.set(-150 + 300 * hash(i, 2, 6), 0, -40 - 230 * hash(i, 3, 6)); city.add(pn);
  }
  // fumi dei forni (colonne di punti che salgono)
  const PUFFS = 8, smokeSrcN = 6;
  const smokeMat = toon({ color: 0xd1c9cb });
  const smoke = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), smokeMat, PUFFS * smokeSrcN);
  smoke.frustumCulled = false; smoke.userData.noNormals = true; bal.add(smoke);
  const sdum = new THREE.Object3D();
  const smokeSrc = [[-40, 14, -60], [12, 15, -45], [60, 13, -95], [-100, 12, -110], [90, 16, -130], [-20, 14, -120]];
  // colline lontane (anello)
  const hillsM = color('#6e8c30', { side: THREE.BackSide });
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(700, 700, 60, 48, 1, true).toNonIndexed(), hillsM);
  const rp = ring.geometry.attributes.position;
  for (let i = 0; i < rp.count; i++) if (rp.getY(i) > 0) rp.setY(i, rp.getY(i) - 20 + 26 * smooth(rp.getX(i) * 0.01 + 50, rp.getZ(i) * 0.01 + 50, 1, 4));
  ring.geometry.computeVertexNormals(); ring.position.y = 0; scene.add(ring);

  // ======================================================== STREET: Subura al mattino
  const st = mkArea('STREET', 1000);
  B(9, 0.2, 90, tm('basalt', [6, 60]), 0, -0.1, -30, st);
  for (const sd of [-1, 1]) {
    B(1.6, 0.35, 90, tm('travertineB', [1, 40]), sd * 3.7, 0.17, -30, st);
    for (let i = 0; i < 9; i++) {                       // insulae con botteghe a piano terra
      const z = 6 - i * 10, h = 11 + hash(i, sd + 3, 2) * 6;
      const g = insula(st, sd * 9, z, 9, 10, h, ramps[(i + (sd > 0 ? 2 : 0)) % 5], i + 3, 0, true);
      // bottega: apertura scura, bancone in muratura, tenda a strisce
      const shopD = new THREE.Mesh(new THREE.BoxGeometry(0.2, 2.6, 6), color('#3e171e')); shopD.position.set(sd * 4.45, 1.5, z); st.add(shopD);
      B(0.8, 1.0, 4.2, tm('travertineB', [1, 1]), sd * 4.0, 0.85, z, st);
      B(0.95, 0.08, 4.4, tm('marbleW', [1, 2]), sd * 4.0, 1.38, z, st);
      const aw = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.05, 5.4), toon({ map: (() => { const t = TEX.awning(['tessuto', 'maiolica', 'olio', 'persiana'][(i + (sd > 0 ? 1 : 0)) % 4]); t.repeat.set(1, 3); return t; })() }));
      aw.position.set(sd * 3.6, 3.3, z); aw.rotation.z = sd * 0.25; aw.castShadow = true; st.add(aw);
      // merci sul bancone: pani, frutta, anfore
      const kind = (i + (sd > 0 ? 2 : 0)) % 3;
      for (let q = 0; q < 6; q++) {
        const it = kind === 0 ? new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.18, 0.1, 8), color('#ca8c43'))
          : kind === 1 ? new THREE.Mesh(new THREE.IcosahedronGeometry(0.11, 0), color(['#d23424', '#f4d13c', '#7cba44'][q % 3]))
            : new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.45, 6), color('#c05828'));
        it.position.set(sd * 4.0, 1.5 + (kind === 2 ? 0.15 : 0), z - 1.6 + q * 0.64); it.castShadow = true; st.add(it);
      }
      // balcone di legno al primo piano
      B(1.1, 0.12, 6, mat('wood', [1, 4]), sd * 4.0, 5.2, z - 1, st);
      for (let q = 0; q < 7; q++) B(0.05, 0.8, 0.05, mat('wood'), sd * 3.5, 5.65, z - 3.8 + q * 0.95, st);
      B(0.06, 0.06, 6, mat('wood'), sd * 3.5, 6.05, z - 1, st);
      for (let q = 0; q < 3; q++) C(0.2, 0.14, 0.35, 7, mat('tiles'), sd * 3.8, 5.45, z - 3 + q * 2, st);
      // anfore a terra
      for (let q = 0; q < 2; q++) { const a = C(0.18, 0.08, 0.8, 7, color('#c05828'), sd * 3.3, 0.75, z + 2.6 + q * 0.45, st); }
    }
  }
  // panni stesi tra le case (ondeggiano)
  const stLaundry = [];
  for (let j = 0; j < 4; j++) {
    const z = -6 - j * 13, y = 8.5 + (j % 2);
    B(13, 0.03, 0.03, color('#d1c9cb'), 0, y, z, st);
    for (let q = 0; q < 5; q++) {
      const g = new THREE.Group(); g.position.set(-4 + q * 2, y, z); st.add(g);
      B(0.8 + 0.3 * hash(j, q, 2), 1.0, 0.03, color(['#fff6ec', '#e99a9d', '#4994c6', '#f4d13c', '#7cba44'][(q + j) % 5], { side: THREE.DoubleSide }), 0, -0.5, 0, g);
      stLaundry.push(g);
    }
  }
  // fontana, carretto con mulo
  const fount = new THREE.Group(); fount.position.set(-2.4, 0, -16); st.add(fount);
  B(1.6, 0.7, 1.0, tm('travertineB', [1, 1]), 0, 0.35, 0, fount);
  B(0.5, 1.4, 0.4, tm('travertineB', [1, 1]), 0, 0.9, -0.5, fount);
  const fw = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.05, 0.8), toon({ map: TEX.poolW() })); fw.position.set(0, 0.68, 0); fount.add(fw);
  const fstream = B(0.06, 0.55, 0.06, color('#7bbbdc'), 0, 1.0, -0.25, fount);
  const cart = new THREE.Group(); cart.position.set(1.3, 0, -24); st.add(cart);
  B(1.4, 0.5, 2.4, mat('wood', [2, 2]), 0, 0.8, 0, cart);
  for (const sd of [-1, 1]) { const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.12, 10), mat('wood')); wh.rotation.z = Math.PI / 2; wh.position.set(sd * 0.75, 0.45, 0); cart.add(wh); }
  for (let q = 0; q < 4; q++) C(0.16, 0.07, 0.6, 7, color('#c05828'), -0.4 + q * 0.27, 1.3, 0.2, cart);
  const mule = new THREE.Group(); mule.position.set(0, 0, 2.1); cart.add(mule);
  B(0.5, 0.6, 1.4, color('#817788'), 0, 1.1, 0, mule); B(0.3, 0.5, 0.6, color('#817788'), 0, 1.5, 0.8, mule);
  for (const [x, z] of [[-0.18, -0.5], [0.18, -0.5], [-0.18, 0.5], [0.18, 0.5]]) B(0.12, 0.8, 0.12, color('#564a68'), x, 0.4, z, mule);
  for (const sd of [-1, 1]) B(0.06, 0.25, 0.1, color('#564a68'), sd * 0.1, 1.85, 0.75, mule);
  // gente in strada
  for (let i = 0; i < 12; i++) {
    const kind = ['tunic', 'stola', 'tunic', 'toga', 'stola', 'tunic'][i % 6];
    const fig = roman(100 + i, kind);
    const lane = (i % 2 ? 1 : -1) * (0.8 + 1.4 * hash(i, 1, 2)), dir = i % 2 ? 1 : -1;
    addPerson(st, fig, { mode: 'walk', path: (tt) => [lane, ((-48 + 50 * hash(i, 2, 2) + dir * tt * 1.3 + 400) % 50) - 46 + 2, dir > 0 ? 0 : Math.PI], rate: 1.7 });
  }
  for (const [x, z, ry, kind, mode] of [[3.4, -4.2, -Math.PI / 2, 'stola', 'talk'], [-3.4, 6, Math.PI / 2, 'tunic', 'talk'], [3.4, -14, -Math.PI / 2, 'tunic', 'idle'], [-3.3, -24, Math.PI / 2, 'stola', 'talk'], [-1.6, -15.4, 2.2, 'tunic', 'idle']]) {
    const f = roman(200 + people.length, kind); f.position.set(x + (x > 0 ? 1.0 : -1.0) * 0.9, 0.35, z); f.rotation.y = ry;
    addPerson(st, f, { mode, path: null, rate: 0.9 });
  }
  const bread = new THREE.Group(); bread.position.set(3.95, 1.48, -3.0); st.add(bread);
  C(0.17, 0.19, 0.11, 8, color('#ca8c43'), 0, 0, 0, bread);
  for (let q = 0; q < 4; q++) { const s = B(0.02, 0.025, 0.34, color('#7d580e'), 0, 0.06, 0, bread); s.rotation.y = q * Math.PI / 4; }

  // ======================================================== FORUM a mezzogiorno
  const fo = mkArea('FORUM', 2000);
  B(80, 0.3, 110, tm('travertineB', [26, 36]), 0, -0.15, -30, fo);
  temple(fo, 0, 0, -62, 1.05);                                                 // tempio in fondo
  // basilica a sinistra: due ordini di colonne con tetto
  for (let i = 0; i < 12; i++) { column(fo, -16, 8 - i * 6, 8, 0.45); column(fo, -16, 8 - i * 6, 7, 0.4, null, 8.6); }
  B(1.4, 0.8, 72, tm('marbleW', [1, 20]), -16, 8.3, -25, fo);
  B(1.6, 0.8, 72, tm('marbleW', [1, 20]), -16, 16.0, -25, fo);
  B(12, 16, 72, tm('insula', [4, 5], ['crema', 7]), -24, 8, -25, fo);
  const brf = new THREE.Mesh(new THREE.BoxGeometry(14, 0.4, 74), mat('tiles', [6, 30])); brf.position.set(-21, 17, -25); brf.rotation.z = 0.25; fo.add(brf);
  // curia a destra: mattoni alti con porte di bronzo
  const curia = new THREE.Group(); curia.position.set(30, 0, -36); curia.rotation.y = -0.2; fo.add(curia);
  B(18, 21, 26, mat('brick', [6, 7]), 0, 10.5, 0, curia);
  B(4, 7, 0.4, color('#7d580e', { emissive: hexV('#4b2c0f') }), -9.1, 4.5, 0, curia, Math.PI / 2);
  const crf = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 13, 5, 4, 1).toNonIndexed(), mat('tiles', [4, 4])); crf.geometry.computeVertexNormals(); crf.rotation.y = Math.PI / 4; crf.scale.set(0.95, 1, 1.35); crf.position.y = 23.5; curia.add(crf);
  // colonna onoraria con statua dorata, arco trionfale, rostri con oratore, altare con fumo
  column(fo, 10, -12, 14, 0.8);
  B(1.2, 2.2, 1.2, color('#f4d13c', { emissive: hexV('#7d580e') }), 10, 15.7, -12, fo);
  const arch = new THREE.Group(); arch.position.set(26, 0, -6); arch.rotation.y = -1.2; fo.add(arch);
  const amT = tm('marbleW', [2, 2]);
  B(3, 14, 6, amT, -6, 7, 0, arch); B(3, 14, 6, amT, 6, 7, 0, arch); B(15, 4, 6, amT, 0, 12, 0, arch);
  B(15.5, 1.2, 6.4, amT, 0, 14.6, 0, arch);
  B(4, 2.4, 2.4, color('#f4d13c', { emissive: hexV('#7d580e') }), 0, 16.4, 0, arch);
  const rostra = new THREE.Group(); rostra.position.set(-6, 0, -26); fo.add(rostra);
  B(12, 3, 5, tm('marbleW', [3, 1]), 0, 1.5, 0, rostra);
  for (let q = 0; q < 5; q++) B(0.5, 0.6, 0.8, color('#b89418'), -4.8 + q * 2.4, 2.0, 2.6, rostra);       // rostri di nave in bronzo
  const orator = roman(301, 'toga', 1.0); orator.position.set(0, 3.0, 0.5); rostra.add(orator);
  people.push({ fig: orator, mode: 'talk', path: null, rate: 0.8 });
  const altar = new THREE.Group(); altar.position.set(6, 0, -18); fo.add(altar);
  B(2, 1.2, 1.4, tm('marbleW', [1, 1]), 0, 0.6, 0, altar);
  const altarFire = B(0.6, 0.35, 0.5, glow('#f8a850', '#f8a850'), 0, 1.35, 0, altar);
  const foSmokeN = 22, foSmokePos = new Float32Array(foSmokeN * 3);
  const foSmokeGeo = new THREE.BufferGeometry(); foSmokeGeo.setAttribute('position', new THREE.BufferAttribute(foSmokePos, 3));
  const foSmoke = new THREE.Points(foSmokeGeo, new THREE.PointsMaterial({ color: hexV('#aba1ac'), size: 3, sizeAttenuation: false })); foSmoke.frustumCulled = false; foSmoke.userData.noNormals = true; fo.add(foSmoke);
  // statue su piedistallo
  for (const [x, z] of [[-8, -8], [8, -40], [-9, -44]]) {
    B(1.5, 2, 1.5, tm('marbleW', [1, 1]), x, 1, z, fo);
    const sfig = roman(400 + x, 'toga', 1.05); sfig.position.set(x, 2, z); sfig.traverse(o => { if (o.isMesh) o.material = color('#d1c9cb'); }); fo.add(sfig);
  }
  // folla: chi passeggia, chi ascolta l'oratore, chi chiacchiera
  for (let i = 0; i < 18; i++) {
    const kind = ['toga', 'tunic', 'stola', 'toga', 'tunic', 'soldier'][i % 6];
    const fig = roman(500 + i, kind);
    if (i < 8) {
      const x = -10 + 20 * hash(i, 1, 7), dir = i % 2 ? 1 : -1;
      addPerson(fo, fig, { mode: 'walk', path: (tt) => [x, ((dir * tt * 1.2 + 60 * hash(i, 2, 7)) % 60 + 60) % 60 - 52, dir > 0 ? 0 : Math.PI], rate: 1.6 });
    } else if (i < 14) {
      fig.position.set(-9 + (i - 8) * 1.4, 0, -20 + (i % 2) * 1.2); fig.rotation.y = Math.PI + 0.3 * (hash(i, 3, 7) - 0.5);
      addPerson(fo, fig, { mode: i % 3 ? 'idle' : 'cheer', path: null, rate: 0.5 });
    } else {
      fig.position.set(4 + (i - 14) * 1.1, 0, -6 - (i % 2) * 1.3); fig.rotation.y = (i % 2) ? -1.2 : 1.9;
      addPerson(fo, fig, { mode: 'talk', path: null, rate: 0.7 });
    }
  }
  // piccioni
  const pigeons = [];
  for (let i = 0; i < 8; i++) { const p = new THREE.Group(); p.position.set(-3 + i * 0.7, 0, -3 - hash(i, 1, 8) * 3); p.rotation.y = hash(i, 2, 8) * 6; fo.add(p);
    B(0.1, 0.09, 0.2, color('#817788'), 0, 0.08, 0, p); B(0.06, 0.06, 0.07, color('#3a3440'), 0, 0.14, 0.1, p); pigeons.push(p); }
  // città sullo sfondo del foro
  for (let i = 0; i < 14; i++) insula(fo, -60 + i * 9, -95 - (i % 3) * 6, 8, 9, 14 + hash(i, 4, 4) * 10, ramps[i % 5], i);
  colosseumOuter(fo, 70, -1, -140, 0.55);

  // ======================================================== COLOSSEO dentro (pomeriggio)
  const co = mkArea('COLOS', 3000);
  const KZ = 0.74;                                                                // ellisse: raggio z = raggio x * KZ
  const ar = new THREE.Mesh(new THREE.CircleGeometry(1, 48), tm('sand', [14, 14])); ar.rotation.x = -Math.PI / 2; ar.scale.set(42, 42 * KZ * 0.78, 1); ar.receiveShadow = true; co.add(ar);
  const podium = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 4, 64, 1, true), tm('redPlaster', [40, 1])); podium.material.side = THREE.DoubleSide;
  podium.scale.set(42, 1, 42 * KZ * 0.78); podium.position.y = 2; co.add(podium);
  // gradinate: anelli a gradini (pedate + alzate)
  const steps = 18, seatT = TEX.seats(); seatT.repeat.set(60, 1);
  const seatM = toon({ map: seatT, side: THREE.DoubleSide });
  const stepR = i => 44 + i * 2.6, stepY = i => 4 + i * 1.55, zk = i => KZ * (0.8 + 0.2 * i / steps);
  for (let i = 0; i < steps; i++) {
    const r0 = stepR(i), r1 = stepR(i + 1), y = stepY(i);
    const riser = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1.55, 72, 1, true), seatM);
    riser.scale.set(r0, 1, r0 * zk(i)); riser.position.y = y + 0.78; riser.receiveShadow = true; co.add(riser);
    const tread = new THREE.Mesh(new THREE.RingGeometry(r0 / r1, 1, 72, 1), tm('seats', [1, 1]));
    tread.material.side = THREE.DoubleSide; tread.rotation.x = -Math.PI / 2; tread.scale.set(r1, r1 * zk(i), 1); tread.position.y = y + 1.55; tread.receiveShadow = true; co.add(tread);
  }
  const outer = colosseumOuter(co, 0, stepY(steps) - 30, 0, 1.0, true);
  outer.scale.set(stepR(steps) / 94 * 1.02, 1, stepR(steps) * zk(steps) / 78 * 1.02);
  // velario: spicchi a strisce rosse e crema verso il centro
  const velaG = new THREE.Group(); velaG.position.y = stepY(steps) + 16; co.add(velaG);
  for (let i = 0; i < 32; i++) {
    const a0 = i / 32 * Math.PI * 2, a1 = (i + 1) / 32 * Math.PI * 2;
    const R = stepR(steps) * 1.02, r = R * 0.62;
    const sh = new THREE.Shape([new THREE.Vector2(Math.cos(a0) * R, Math.sin(a0) * R * zk(steps)), new THREE.Vector2(Math.cos(a1) * R, Math.sin(a1) * R * zk(steps)),
      new THREE.Vector2(Math.cos(a1) * r, Math.sin(a1) * r * zk(steps)), new THREE.Vector2(Math.cos(a0) * r, Math.sin(a0) * r * zk(steps))]);
    const v = new THREE.Mesh(new THREE.ShapeGeometry(sh), color(i % 2 ? '#d23424' : '#f4e1cd', { side: THREE.DoubleSide }));
    v.rotation.x = Math.PI / 2; v.position.y = -1.5 * Math.sin(i * 0.9); v.castShadow = false;
    if (Math.abs(Math.sin(a0 + 0.3)) < 0.25 && Math.cos(a0) > 0) continue;            // un varco da cui entra il sole
    velaG.add(v);
  }
  // folla sugli spalti: istanze colorate che saltano a ondata
  const crowdN = 2600;
  const crowdGeo = new THREE.BoxGeometry(0.5, 0.9, 0.4);
  const crowd = new THREE.InstancedMesh(crowdGeo, toon({ color: 0xffffff }), crowdN);
  const crowdBase = [];
  const ccol = new THREE.Color();
  const palette = ['#d23424', '#fff6ec', '#f4d13c', '#4994c6', '#ca8c43', '#7cba44', '#e99a9d', '#a17363', '#fff6ec', '#c78577'];
  for (let i = 0; i < crowdN; i++) {
    const row = Math.floor(hash(i, 1, 3) * steps), a = hash(i, 2, 3) * Math.PI * 2;
    const R = (stepR(row) + stepR(row + 1)) / 2;
    crowdBase.push([Math.cos(a) * R, stepY(row) + 1.55 + 0.45, Math.sin(a) * R * zk(row), a]);
    crowd.setColorAt(i, ccol.set(palette[Math.floor(hash(i, 3, 3) * palette.length)]));
  }
  crowd.castShadow = false; crowd.receiveShadow = true; co.add(crowd);
  const dummy = new THREE.Object3D();
  // teste della folla vicina (sotto la camera): figure vere che esultano
  const nearFans = [];
  for (let i = 0; i < 9; i++) {
    const row = 8 - (i % 3), a = Math.PI / 2 + (i - 4) * 0.035 + (row % 2) * 0.015;
    const R = (stepR(row) + stepR(row + 1)) / 2;
    const f = roman(600 + i, ['tunic', 'stola', 'toga'][i % 3]);
    f.position.set(Math.cos(a) * R, stepY(row) + 1.55, Math.sin(a) * R * zk(row)); f.rotation.y = Math.PI;
    addPerson(co, f, { mode: 'cheer', path: null, rate: 1.0 + 0.3 * hash(i, 1, 1) });
    nearFans.push(f);
  }
  // gladiatori e arbitro
  const gl1 = roman(701, 'gladiator', 1.6), gl2 = roman(702, 'gladiator', 1.6), ref = roman(703, 'tunic', 1.5);
  co.add(gl1); co.add(gl2); co.add(ref);
  const gladiators = new THREE.Object3D(); co.add(gladiators);

  // ======================================================== TERME al tramonto
  const ba = mkArea('BATHS', 4000);
  for (const [x0, x1, z0, z1] of [[-35, -3, -50, 20], [11, 35, -50, 20], [-3, 11, -50, -27], [-3, 11, -1, 20]])
    B(x1 - x0, 0.3, z1 - z0, tm('travertineB', [(x1 - x0) / 3, (z1 - z0) / 3]), (x0 + x1) / 2, -0.15, (z0 + z1) / 2, ba);
  const pool = new THREE.Group(); pool.position.set(4, 0, -14); ba.add(pool);
  B(14, 0.3, 26, tm('marbleW', [4, 8]), 0, -1.5, 0, pool);
  for (const sd of [-1, 1]) { B(0.3, 1.4, 26, tm('marbleW', [1, 6]), sd * 7, -0.7, 0, pool); B(14, 1.4, 0.3, tm('marbleW', [4, 1]), 0, -0.7, sd * 13, pool); }
  const wtex = TEX.poolW(); wtex.repeat.set(5, 9);
  const water = new THREE.Mesh(new THREE.PlaneGeometry(13, 25), toon({ map: wtex })); water.rotation.x = -Math.PI / 2; water.position.y = -0.3; water.receiveShadow = true; pool.add(water);
  for (const sd of [-1, 1]) { B(0.6, 0.2, 26.6, tm('marbleW', [1, 8]), sd * 7.3, 0.1, 0, pool); }
  for (const sd of [-1, 1]) { B(15.2, 0.2, 0.6, tm('marbleW', [4, 1]), 0, 0.1, sd * 13.3, pool); }
  // portico di colonne attorno, edificio delle terme con finestroni e cupola
  for (let i = 0; i < 9; i++) { column(ba, -6, 4 - i * 4.5, 7, 0.42); column(ba, 14, 4 - i * 4.5, 7, 0.42); }
  B(1.2, 0.8, 40, tm('marbleW', [1, 12]), -6, 7.6, -14, ba); B(1.2, 0.8, 40, tm('marbleW', [1, 12]), 14, 7.6, -14, ba);
  const th = new THREE.Group(); th.position.set(-6, 0, -62); th.scale.set(1, 0.75, 1); ba.add(th);
  B(60, 26, 14, mat('brick', [16, 7]), 0, 13, 0, th);
  for (let i = 0; i < 3; i++) {
    const win = new THREE.Mesh(new THREE.CircleGeometry(5, 12, 0, Math.PI), glow('#fcd27a', '#3e171e')); win.position.set(-18 + i * 18, 16, 7.05); th.add(win);
    const wr = new THREE.Mesh(new THREE.PlaneGeometry(10, 7), glow('#fcd27a', '#3e171e')); wr.position.set(-18 + i * 18, 12.5, 7.05); th.add(wr);
    for (let q = 0; q < 3; q++) B(0.4, 12, 0.3, mat('brick'), -21 + i * 18 + q * 3, 13, 7.2, th);
  }
  const dome = new THREE.Mesh(new THREE.SphereGeometry(13, 14, 7, 0, Math.PI * 2, 0, Math.PI / 2), mat('tiles', [8, 4])); dome.position.set(0, 26, -2); th.add(dome);
  for (const [x, z] of [[-22, -6], [26, -10], [-24, -30], [30, -36]]) { const p = umbrellaPine(11, 4.5); p.position.set(x, 0, z); ba.add(p); }
  for (const [x, z] of [[-9, -6], [-9, -24]]) {
    B(1.3, 1.6, 1.3, tm('marbleW', [1, 1]), x, 0.8, z, ba);
    const sfig = roman(800 + z, 'tunic', 1.1); sfig.position.set(x, 1.6, z); sfig.traverse(o => { if (o.isMesh) o.material = color('#f4e1cd'); }); ba.add(sfig);
  }
  // bagnanti: busti nell'acqua che nuotano piano, uno che si tuffa
  const bathers = [];
  for (let i = 0; i < 7; i++) {
    const b = roman(900 + i, i % 3 ? 'tunic' : 'stola', 1.0);
    pool.add(b); bathers.push(b);
  }
  const diver = roman(950, 'tunic', 1.0); pool.add(diver);
  for (let i = 0; i < 6; i++) {
    const kind = ['toga', 'tunic', 'stola'][i % 3];
    const fig = roman(960 + i, kind);
    if (i < 3) addPerson(ba, fig, { mode: 'walk', path: (tt) => [12 + 0.0 * i, ((tt * 1.1 + i * 9) % 30) - 26, 0], rate: 1.5 });
    else { fig.position.set(-4.4 + (i - 3) * 0.9, 0, -8 - i * 2.5); fig.rotation.y = 1.4; addPerson(ba, fig, { mode: 'talk', path: null, rate: 0.6 }); }
  }
  const steamN = 60, steamPos = new Float32Array(steamN * 3);
  const steamGeo = new THREE.BufferGeometry(); steamGeo.setAttribute('position', new THREE.BufferAttribute(steamPos, 3));
  const steamPts = new THREE.Points(steamGeo, new THREE.PointsMaterial({ color: hexV('#fff6ec'), size: 2, sizeAttenuation: false })); steamPts.frustumCulled = false; steamPts.userData.noNormals = true; pool.add(steamPts);

  // ======================================================== cielo: nuvole, uccelli, stelle, luna
  const clouds = [];
  for (let i = 0; i < 9; i++) {
    const c = cloud(THREE, 90 + 40 * hash(i, 1, 2), 16, 'bianco', i + 2, 0.6);
    c.userData.base = [-400 + i * 95, 110 + 40 * hash(i, 2, 2), -520 - 80 * hash(i, 3, 2)]; c.userData.sp = i % 3 === 2 ? 2 : 1;            // giri interi in 8 s: periodiche col loop
    scene.add(c); clouds.push(c);
  }
  const birds = [];
  for (let i = 0; i < 10; i++) {
    const g = new THREE.Group();
    for (const sd of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.08, 0.25), color('#202755')); w.geometry.translate(sd * 0.45, 0, 0); g.add(w); }
    g.userData.noNormals = true; scene.add(g); birds.push(g);
  }
  const starPos = [];
  for (let i = 0; i < 260; i++) { const a = hash(i, 1, 7) * Math.PI * 2, e = 0.12 + hash(i, 2, 7) * 1.2; starPos.push(Math.sin(a) * 900 * Math.cos(e), 900 * Math.sin(e), -Math.cos(a) * 900 * Math.cos(e)); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(starPos, 3));
  const starMat = new THREE.PointsMaterial({ color: hexV('#fff6ec'), size: 2, sizeAttenuation: false, transparent: true });
  const stars = new THREE.Points(sg, starMat); stars.userData.noNormals = true; stars.frustumCulled = false; scene.add(stars);
  const moon = new THREE.Mesh(new THREE.CircleGeometry(16, 14), new THREE.MeshBasicMaterial({ color: hexV('#f4f0ee'), transparent: true }));
  moon.userData.noNormals = true; scene.add(moon);

  // ======================================================== mano in soggettiva
  const hand = new THREE.Group(); camera.add(hand);
  const skin = color('#e49e74'), sleeve = color('#a17363');
  B(0.11, 0.11, 0.34, sleeve, 0, 0, 0.2, hand);
  B(0.1, 0.1, 0.22, skin, 0, 0, 0.0, hand);
  const fist = B(0.13, 0.12, 0.12, skin, 0, 0, -0.14, hand);
  const handBread = new THREE.Group(); handBread.position.set(0, 0.04, -0.2); hand.add(handBread);
  C(0.15, 0.17, 0.1, 8, color('#ca8c43'), 0, 0, 0, handBread);
  hand.traverse(o => { if (o.isMesh) o.castShadow = false; });

  // ======================================================== regia
  const hoursK = (spec.hours || [[0, 6], [30, 30]]).map(([t, h]) => [t, h]);
  const areasK = spec.areas || [[0, 'BAL']];
  const camK = spec.camera || [{ t: 0, eye: [0, 13.6, 4], target: [0, 12, -40], mm: 28 }];
  const handK = spec.hand || [];
  const whips = spec.whips || [];
  const punches = spec.punch || [];
  const TT = spec.loopT || 30;
  const areaAt = t => { let a = areasK[0][1]; for (const [t0, n] of areasK) if (t >= t0) a = n; return a; };
  const camAt = (t) => {
    let i = 0;
    while (i < camK.length - 1 && camK[i + 1].t <= t) i++;
    const a = camK[i], b = camK[Math.min(i + 1, camK.length - 1)];
    const k = b.t > a.t ? (EASES[b.ease || 'io'])((t - a.t) / (b.t - a.t)) : 0;
    const L = (x, y) => x.map((v, j) => v + (y[j] - v) * k);
    return { eye: L(a.eye, b.eye), target: L(a.target, b.target), mm: Math.exp(Math.log(a.mm) + (Math.log(b.mm) - Math.log(a.mm)) * k), walk: !!b.walk, roll: (a.roll || 0) + ((b.roll || 0) - (a.roll || 0)) * k };
  };
  const handAt = (t) => {
    if (!handK.length) return null;
    let i = 0;
    while (i < handK.length - 1 && handK[i + 1].t <= t) i++;
    const a = handK[i], b = handK[Math.min(i + 1, handK.length - 1)];
    const k = b.t > a.t ? sstep((t - a.t) / (b.t - a.t)) : 0;
    const L = (x, y) => x.map((v, j) => v + (y[j] - v) * k);
    return { p: L(a.p, b.p), r: L(a.r || [0, 0, 0], b.r || [0, 0, 0]), show: a.show || (b.show && k > 0), item: a.item || null, take: b.item && !a.item ? k : (a.item ? 1 : 0) };
  };

  const anchors = { bread: new THREE.Object3D(), orator: new THREE.Object3D(), temple: new THREE.Object3D(), gladiators: new THREE.Object3D(),
    pool: new THREE.Object3D(), moon: new THREE.Object3D(), colosseum: new THREE.Object3D(), diver: new THREE.Object3D() };
  bread.add(anchors.bread); anchors.bread.position.y = 0.15;
  orator.add(anchors.orator); anchors.orator.position.y = 2.0;
  fo.add(anchors.temple); anchors.temple.position.set(0, 22, -46);
  co.add(anchors.gladiators);
  pool.add(anchors.pool);
  city.add(anchors.colosseum); anchors.colosseum.position.set(30, 30, -175);
  diver.add(anchors.diver); anchors.diver.position.y = 1.6;

  const v3 = new THREE.Vector3();
  function update(t, tau) {
    const area = areaAt(t);
    for (const [n, g] of Object.entries(areas)) g.visible = n === area;
    const ox = areas[area].userData.ox;
    const h = track(hoursK, t);
    const L = lightAt(h);
    // cielo e luci
    sky.material.uniforms.ramp.value.forEach((v, j) => v.set(L.sky[j].r, L.sky[j].g, L.sky[j].b));
    const hh = h >= 24 ? h - 24 : h;
    const ang = (hh - 6) / 12.5 * Math.PI;                                    // 0 all'alba, PI al tramonto
    const sunVis = new THREE.Vector3(-Math.cos(ang), Math.sin(ang) * 0.9 + 0.04, -0.55).normalize();
    sky.material.uniforms.sunDir.value.copy(L.night > 0.6 ? new THREE.Vector3(0, -1, 0) : sunVis);
    const sunL = new THREE.Vector3(-Math.cos(ang) * 0.8, Math.max(0.25, Math.sin(ang)), 0.55).normalize();
    hemi.color.copy(L.hemiS); hemi.groundColor.copy(L.hemiG); hemi.intensity = L.hemiI;
    sun.color.copy(L.sun); sun.intensity = L.sunI;
    const cpos = camAt(t);
    const cx = cpos.eye[0], cz = cpos.eye[2];
    sun.target.position.set(cx, 0, cz - 25); sun.position.set(cx + sunL.x * 120, sunL.y * 120, cz - 25 + sunL.z * 120);
    sun.target.updateMatrixWorld();
    for (const m of glowMats) m.color.copy(m.userData.off).lerp(m.userData.on, L.night);
    starMat.opacity = L.night; stars.visible = L.night > 0.05;
    moon.visible = L.night > 0.3; moon.material.opacity = 1;
    moon.position.set(cx - 260, 300, cz - 700); moon.lookAt(cx, 0, cz);
    balLight.intensity = 3.5 * L.night;
    smokeMat.color.copy(hexV('#e4dcd8')).lerp(hexV('#4466a0'), L.night);
    for (const c of clouds) {
      const [bx, by, bz] = c.userData.base;
      c.position.set(cx + ((bx + tau * c.userData.sp * 112.5 + 450) % 900 + 900) % 900 - 450, by, cz + bz);
      c.material.color.copy(hexV('#ffffff')).lerp(L.sky[6], 0.35).lerp(hexV('#2c4a86'), L.night * 0.8);
    }
    // uccelli: stormo che gira (periodo 8 s)
    birds.forEach((g, i) => {
      const a = tau * Math.PI * 2 / 8 + i * 0.35;
      g.position.set(cx - 20 + Math.cos(a) * (30 + i * 1.5), 34 + Math.sin(a * 2 + i) * 2 + (i % 3), cz - 70 + Math.sin(a) * 18);
      g.rotation.y = -a; const fl = Math.sin(tau * Math.PI * 2 * 3 + i * 1.3) * 0.7; g.children[0].rotation.z = fl; g.children[1].rotation.z = -fl;
      g.visible = L.night < 0.5;
    });
    // gente
    for (const p of people) {
      if (p.path) { const [x, z, ry] = p.path(tau); p.fig.position.set(x, p.fig.position.y || 0.35 * 0 + (area === 'STREET' ? 0 : 0), z); p.fig.rotation.y = ry; }
      p.fig.userData.animate(tau * p.rate + (p.fig.id % 7) * 0.13, p.mode);
    }
    // terrazza: fumi, vite, fiammella
    for (let i = 0; i < PUFFS * smokeSrcN; i++) {
      const sc = smokeSrc[i % smokeSrcN], ph = ((tau * 0.25 + Math.floor(i / smokeSrcN) / PUFFS) % 1);
      sdum.position.set(sc[0] + ph * 5 + Math.sin(ph * 6 + i) * 0.5, sc[1] + ph * 12, sc[2] + Math.cos(ph * 5 + i) * 0.4);
      sdum.scale.setScalar(0.25 + ph * 0.95); sdum.rotation.set(i, ph * 2, 0); sdum.updateMatrix();
      smoke.setMatrixAt(i, sdum.matrix);
    }
    smoke.instanceMatrix.needsUpdate = true;
    vines.forEach((v, i) => { v.rotation.z = 0.08 * Math.sin(tau * Math.PI / 2 + i); });
    lampFlame.scale.y = 0.8 + 0.3 * Math.abs(Math.sin(tau * 9.42));
    torches.forEach((f, i) => { f.scale.set(1, 0.85 + 0.25 * Math.abs(Math.sin(tau * 6.28 + i)), 1); });
    stLaundry.forEach((g, i) => { g.rotation.x = 0.15 * Math.sin(tau * Math.PI / 2 + i * 0.7); });
    fstream.scale.y = 0.9 + 0.1 * Math.sin(tau * 25.13);
    mule.rotation.x = 0.03 * Math.sin(tau * Math.PI * 2);
    // foro: fumo dell'altare, piccioni che beccano
    for (let i = 0; i < foSmokeN; i++) {
      const ph = (tau * 0.5 + i / foSmokeN) % 1;
      foSmokePos.set([altar.position.x + Math.sin(ph * 5 + i) * 0.4 + ph * 1.5, 1.6 + ph * 7, altar.position.z + Math.cos(ph * 4 + i) * 0.3], i * 3);
    }
    foSmokeGeo.attributes.position.needsUpdate = true;
    altarFire.scale.y = 0.8 + 0.4 * Math.abs(Math.sin(tau * 12.566));
    pigeons.forEach((p, i) => { p.rotation.x = Math.max(0, Math.sin(tau * Math.PI * 4 + i * 1.7)) * 0.6; });
    // colosseo: ondata della folla, gladiatori che combattono
    if (area === 'COLOS') {
      for (let i = 0; i < crowdN; i++) {
        const [x, y, z, a] = crowdBase[i];
        const wave = Math.max(0, Math.sin(a * 2 - tau * Math.PI * 2 / 4 * 2)) ** 6;
        const jump = 0.5 * wave + 0.08 * Math.abs(Math.sin(tau * Math.PI * 4 + i));
        dummy.position.set(x, y + jump, z); dummy.rotation.y = -a; dummy.scale.set(1, 1 + 0.3 * wave, 1); dummy.updateMatrix();
        crowd.setMatrixAt(i, dummy.matrix);
      }
      crowd.instanceMatrix.needsUpdate = true;
      const ph = tau * 0.75;                                                     // un assalto ogni 1,33 s (periodico in 8 s)
      const circ = tau * Math.PI * 2 / 8;
      const cx0 = 4 * Math.cos(circ), cz0 = 3 * Math.sin(circ);
      const lunge = 0.6 * Math.max(0, Math.sin(ph * Math.PI * 2)) ** 2;
      gl1.position.set(cx0 - 1.9 + lunge, 0, cz0); gl1.rotation.y = Math.PI / 2; gl1.userData.animate(ph, 'fight');
      gl2.position.set(cx0 + 1.9 + lunge * 0.4, 0, cz0); gl2.rotation.y = -Math.PI / 2; gl2.userData.animate(ph + 0.5, 'fight');
      ref.position.set(cx0, 0, cz0 - 3.5); ref.rotation.y = 0; ref.userData.animate(tau * 0.5, 'talk');
      anchors.gladiators.position.set(cx0, 2.6, cz0);
    }
    // terme: acqua che scorre, bagnanti, tuffo periodico, vapore
    if (area === 'BATHS') {
      wtex.offset.set((tau / 8) % 1, (tau / 16) % 1);
      bathers.forEach((b, i) => {
        const a = tau * Math.PI * 2 / 8 * (i % 2 ? 1 : -1) + i;
        b.position.set(Math.cos(a) * (1.5 + i * 0.6), -1.45 + 0.05 * Math.sin(tau * Math.PI * 2 + i), Math.sin(a) * (3 + i * 1.3));
        b.rotation.y = -a; b.userData.animate(tau + i * 0.2, 'idle');
      });
      const dp = (tau / 2) % 1;                                                   // tuffo ogni 2 s
      diver.position.set(-6.8 + dp * 3, dp < 0.85 ? 0.2 + Math.sin(Math.min(dp / 0.85, 1) * Math.PI) * 1.6 - (dp > 0.6 ? (dp - 0.6) * 5 : 0) : -1.6, -6);
      diver.rotation.set(0, Math.PI / 2, -Math.min(1, dp * 1.5) * 1.6); diver.userData.animate(tau, 'cheer');
      for (let i = 0; i < steamN; i++) {
        const ph = (tau * 0.25 + i / steamN) % 1;
        steamPos.set([-6 + 12 * hash(i, 1, 4) + Math.sin(ph * 5 + i) * 0.4, -0.1 + ph * 2.2, -12 + 24 * hash(i, 2, 4)], i * 3);
      }
      steamGeo.attributes.position.needsUpdate = true;
    }
    // mano in soggettiva
    const hd = handAt(t);
    hand.visible = !!(hd && hd.show);
    if (hd) {
      hand.position.set(...hd.p); hand.rotation.set(...hd.r);
      handBread.visible = hd.item === 'bread' || (hd.take > 0.5);
      bread.visible = !(area === 'STREET' && (hd.item === 'bread' || hd.take > 0.5));
      fist.scale.set(1, 1, 1);
    }
    // camera in soggettiva: passo (alto-basso e un filo di rollio) solo quando cammina
    const dt = 1 / 30, c0 = camAt(t - dt), c1 = camAt(t + dt);
    const sp = Math.hypot(c1.eye[0] - c0.eye[0], c1.eye[2] - c0.eye[2]) / (2 * dt);
    const walkK = clamp01((sp - 0.25) / 0.8) * (sp < 8 ? 1 : 0);
    const ph = t * Math.PI * 2 * 1.9;
    const bobY = walkK * 0.04 * Math.abs(Math.sin(ph)), bobX = walkK * 0.025 * Math.sin(ph / 2);
    const w0 = 2 * Math.PI / TT;
    const drift = [0.01 * Math.sin(t * w0 * 3), 0.008 * Math.sin(t * w0 * 5 + 1)];
    let fovKick = 0;
    for (const p of punches) if (t >= p && t < p + 0.4) fovKick = Math.max(fovKick, 1.5 * (1 - (t - p) / 0.4) ** 2);
    camera.position.set(cpos.eye[0] + bobX + drift[0], cpos.eye[1] + bobY + drift[1], cpos.eye[2]);
    const roll = cpos.roll + walkK * 0.012 * Math.sin(ph / 2);
    camera.up.set(Math.sin(roll), Math.cos(roll), 0);
    camera.lookAt(cpos.target[0] + bobX * 0.5, cpos.target[1] + bobY * 0.3, cpos.target[2]);
    camera.fov = 2 * Math.atan(18 / cpos.mm) * 180 / Math.PI - fovKick;
    camera.updateProjectionMatrix();
    ring.position.set(cx, -8, cz);
    // nebbia e post
    post.fogColor = [L.fog.r, L.fog.g, L.fog.b];
    post.fogNear = area === 'BAL' ? 60 : 40; post.fogFar = area === 'BAL' ? 520 : 260;
  }
  const post = { fogColor: [1, 0.8, 0.6], fogNear: 60, fogFar: 520, fogSteps: 4, fogMax: 0.5, sat: 1.15, ditherBias: 0.55, dither: 1.0 };
  return { scene, camera, anchors, post, update };
}
