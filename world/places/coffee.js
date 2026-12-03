// CUCINA ITALIANA + BALCONE al mattino (video "How Italians make coffee").
// Un unico mondo continuo: cucina anni '80-'90 (x < 1.6) e balcone (x > 1.9) separati da una porta
// a vetri aperta; la parete è tagliata davanti (z > -1.0) come in un diorama, così la camera passa.
// Fuori: tetti di terracotta, campanile, colline, rondini, cielo del mattino a 5 fasce.
// Regia del lupo e degli oggetti: tutta in funzione del tempo t (camera) e tau (animazione, rallentatore).
import * as THREE from '../vendor/three/three.module.js';
import { skyDome, cloud, TEX, toon, hash, smooth, pixelTexture } from '../lib/pixel.js';
import { mat, color, shadowy } from '../lib/kit.js';
import { mouthAt } from '../lib/wolf.js';
import { createWolfSDF, WOLF_COLORS } from '../lib/wolfsdf.js';

// ---------------------------------------------------------------------------------------------
// texture della cucina
// ---------------------------------------------------------------------------------------------
TEX.tilesWB = () => pixelTexture(16, (x, y) => {             // piastrella 16 px: bianca con motivo blu
  if (x === 0 || y === 0) return ['bianco', 0.45];
  const cx = Math.abs(x - 8), cy = Math.abs(y - 8);
  if (cx + cy === 5 || (cx + cy < 2)) return ['maiolica', 0.45];
  if ((cx === 6 && cy < 2) || (cy === 6 && cx < 2)) return ['maiolica', 0.6];
  return ['bianco', 0.88 + (hash(x, y, 3) > 0.9 ? -0.06 : 0)];
});
TEX.floorCheck = () => pixelTexture(16, (x, y) => ((x < 8) !== (y < 8)) ? ['maiolica', 0.35 + 0.04 * hash(x, y, 2)] : ['bianco', 0.85 - 0.05 * hash(x, y, 1)]);
TEX.cotto = () => pixelTexture(16, (x, y) => (x === 0 || y === 0) ? ['pietra', 0.45] : ['muro', 0.5 + 0.12 * smooth(x, y, 6, 4) + (hash(x, y, 5) > 0.9 ? 0.1 : 0)]);
TEX.marble = () => pixelTexture(32, (x, y) => ['ceramica', 0.82 + 0.1 * smooth(x, y, 8, 3) - (Math.abs(Math.sin(x * 0.25 + y * 0.18 + smooth(x, y, 6, 5) * 3)) < 0.08 ? 0.25 : 0)]);
TEX.cabinet = () => pixelTexture(16, (x, y) => {
  const border = x < 2 || x > 13 || y < 2 || y > 13;
  return ['azzurro', border ? 0.62 : 0.52 + 0.06 * smooth(x, y, 6, 2) + (x === 2 || y === 2 ? 0.12 : 0) + (x === 13 || y === 13 ? -0.15 : 0)];
});
TEX.cloth = () => pixelTexture(16, (x, y) => {               // tovaglia a quadri bianchi e rossi
  const a = (x % 8) < 4, b = (y % 8) < 4;
  if (a && b) return ['tessuto', 0.45];
  if (a || b) return ['pomodoro', 0.72 + 0.1 * hash(x, y, 2)];
  return ['bianco', 0.9];
});
TEX.plasterWarm = () => pixelTexture(32, (x, y) => ['crema', 0.6 + 0.05 * (smooth(x, y, 10, 4) - 0.5) + (hash(x, y, 9) > 0.97 ? 0.12 : 0) - (hash(x, y, 10) > 0.98 ? 0.12 : 0)]);
TEX.alu = () => pixelTexture(16, (x, y) => {                  // alluminio con banda di riflesso verticale
  const band = x >= 6 && x <= 8;
  return ['acciaio', band ? 0.96 : 0.58 + 0.12 * Math.sin(x * 0.7) + (hash(x, y, 4) > 0.92 ? 0.06 : 0)];
});
TEX.shutter = () => pixelTexture(16, (x, y) => ['persiana', (y % 3 === 0 ? 0.25 : 0.62) + 0.06 * hash(x, y, 3)]);
TEX.facade = (ramp = 'ocra') => pixelTexture(32, (x, y) => {
  const wx = x % 16, wy = y % 16, win = wx > 4 && wx < 11 && wy > 3 && wy < 13;
  if (win) return (wx === 5 || wx === 10) ? ['persiana', 0.55] : ['notte', 0.3];
  return [ramp, 0.55 + 0.1 * (smooth(x, y, 8, 5) - 0.5)];
});

// ---------------------------------------------------------------------------------------------
// utilità di animazione
// ---------------------------------------------------------------------------------------------
const clamp01 = x => Math.min(1, Math.max(0, x));
const sstep = x => { x = clamp01(x); return x * x * (3 - 2 * x); };
const EASES = {
  io: sstep, lin: clamp01,
  out: x => 1 - (1 - clamp01(x)) ** 3, in: x => clamp01(x) ** 3,
  inOutWhip: x => { x = clamp01(x); return x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2; },
  back: x => { x = clamp01(x); const c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; },
};
// chiavi [t, valore, ease?]: valore numero o array (o funzione t -> valore)
function track(keys, t) {
  const val = (v) => typeof v === 'function' ? v(t) : v;
  if (t <= keys[0][0]) return val(keys[0][1]);
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, a] = keys[i], [t1, b, e] = keys[i + 1];
    if (t < t1) {
      const k = (EASES[e || 'io'])((t - t0) / (t1 - t0));
      const A = val(a), B = val(b);
      return Array.isArray(A) ? A.map((x, j) => x + (B[j] - x) * k) : A + (B - A) * k;
    }
  }
  return val(keys[keys.length - 1][1]);
}
const V = (a) => new THREE.Vector3(a[0], a[1], a[2]);

// ---------------------------------------------------------------------------------------------
export async function create(spec, { THREE: _T, W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 900);
  scene.add(camera);
  const sunDir = new THREE.Vector3(-0.55, 0.28, -0.8).normalize();
  const sky = skyDome('mattino', { sunDir, hor: 0.99, top: 0.02 });
  sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(0xcfe8ff, 0xb07850, 1.45));
  const sun = new THREE.DirectionalLight(0xfff0c8, 2.0);
  sun.position.set(-4.5, 7, 5.5); sun.target.position.set(0.8, 0.5, -1.5); scene.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 30 });
  sun.shadow.bias = -0.0008;
  scene.add(sun);
  // lampada della cucina per lo stile v2 (spenta in v1: intensità 0; la accende la scheda luce di sera e di notte)
  { const L = new THREE.PointLight(0xffd090, 0, 5, 1.4); L.position.set(0.6, 2.5, -0.4); L.userData = { practical: 'lamp', base: 5 }; scene.add(L); }

  const add = (m, parent = scene) => { parent.add(m); return m; };
  const box = (w, h, d, material, x, y, z, parent = scene) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material); m.position.set(x, y, z);
    m.castShadow = m.receiveShadow = true; parent.add(m); return m;
  };
  const cyl = (rt, rb, h, seg, material, x, y, z, parent = scene) => {
    const g = new THREE.CylinderGeometry(rt, rb, h, seg).toNonIndexed(); g.computeVertexNormals();
    const m = new THREE.Mesh(g, material); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); return m;
  };
  const tmat = (name, rep) => mat(name, rep);
  const ink = color('#2a1018'), steel = color('#5a5260'), black = color('#241216');

  // ======================= CUCINA ==========================================================
  const KX0 = -3.4, KX1 = 1.6, BACK = -2.6;
  box(KX1 - KX0, 0.1, 3.4, tmat('floorCheck', [10, 7]), (KX0 + KX1) / 2, -0.05, -0.9);
  // parete di fondo: piastrelle fino a 1.75, poi intonaco; finestra sopra il lavello (foro vero)
  const WINX0 = -2.5, WINX1 = -1.3, WINY0 = 1.15, WINY1 = 2.35;
  const wallParts = [
    [KX0, WINX0, 0, 3.2], [WINX1, KX1, 0, 3.2], [WINX0, WINX1, 0, WINY0], [WINX0, WINX1, WINY1, 3.2],
  ];
  for (const [x0, x1, y0, y1] of wallParts) {
    const tileTop = Math.min(y1, 1.75);
    if (tileTop > y0) box(x1 - x0, tileTop - y0, 0.1, tmat('tilesWB', [(x1 - x0) / 0.25, (tileTop - y0) / 0.25]), (x0 + x1) / 2, (y0 + tileTop) / 2, BACK - 0.05);
    const py0 = Math.max(y0, 1.75);
    if (y1 > py0) box(x1 - x0, y1 - py0, 0.1, tmat('plasterWarm', [(x1 - x0) / 0.6, (y1 - py0) / 0.6]), (x0 + x1) / 2, (py0 + y1) / 2, BACK - 0.05);
  }
  box(KX1 - KX0, 0.05, 0.04, color('#2a66aa'), (KX0 + KX1) / 2, 1.76, BACK + 0.01);   // listello blu
  // finestra: telaio verde, ante aperte, davanzale con basilico
  const frameM = color('#46702a');
  box(WINX1 - WINX0 + 0.1, 0.08, 0.14, frameM, (WINX0 + WINX1) / 2, WINY1, BACK);
  box(0.08, WINY1 - WINY0, 0.14, frameM, WINX0, (WINY0 + WINY1) / 2, BACK);
  box(0.08, WINY1 - WINY0, 0.14, frameM, WINX1, (WINY0 + WINY1) / 2, BACK);
  box(WINX1 - WINX0 + 0.2, 0.05, 0.3, tmat('marble', [2, 1]), (WINX0 + WINX1) / 2, WINY0, BACK + 0.08);
  for (const sd of [-1, 1]) {
    const leaf = box(0.58, WINY1 - WINY0 - 0.06, 0.04, tmat('shutter', [2, 4]), 0, 0, 0);
    leaf.position.set(sd < 0 ? WINX0 - 0.3 : WINX1 + 0.3, (WINY0 + WINY1) / 2, BACK + 0.1); leaf.rotation.y = sd * 0.25;
  }
  const basil = new THREE.Group(); basil.position.set(-1.6, WINY0 + 0.03, BACK + 0.12); scene.add(basil);
  cyl(0.09, 0.07, 0.14, 8, tmat('cotto', [1, 1]), 0, 0.07, 0, basil);
  for (let k = 0; k < 9; k++) {
    const lf = new THREE.Mesh(new THREE.IcosahedronGeometry(0.05 + 0.02 * hash(k, 1, 3), 0), color(k % 3 ? '#4c923e' : '#7cba44'));
    lf.position.set(Math.cos(k * 2.4) * 0.07, 0.17 + (k % 3) * 0.05, Math.sin(k * 2.4) * 0.05); lf.scale.y = 0.6; lf.castShadow = true; basil.add(lf);
  }
  // piano di lavoro con mobili, lavello, fornello a gas
  const CT = 0.9, CZ0 = BACK, CZ1 = -2.0;
  box(KX1 - 0.05 - (KX0 + 0.1), 0.05, CZ1 - CZ0 + 0.04, tmat('marble', [8, 1]), (KX0 + 0.1 + KX1 - 0.05) / 2, CT - 0.025, (CZ0 + CZ1) / 2 + 0.02);
  for (let x = KX0 + 0.1; x < KX1 - 0.3; x += 0.6) {
    box(0.58, 0.78, 0.04, tmat('cabinet', [1, 1.3]), x + 0.3, 0.47, CZ1 + 0.02);
    box(0.12, 0.025, 0.03, steel, x + 0.3, 0.78, CZ1 + 0.06);
  }
  box(KX1 - KX0, 0.08, 0.5, black, (KX0 + KX1) / 2, 0.04, CZ1 - 0.25);          // zoccolo
  // lavello
  box(0.7, 0.06, 0.42, color('#a49caa'), (WINX0 + WINX1) / 2, CT + 0.005, -2.3);
  box(0.6, 0.02, 0.32, color('#3a3440'), (WINX0 + WINX1) / 2, CT + 0.03, -2.3);
  const tap = cyl(0.015, 0.015, 0.3, 6, color('#cac4cc'), (WINX0 + WINX1) / 2, CT + 0.15, -2.52);
  box(0.03, 0.03, 0.18, color('#cac4cc'), (WINX0 + WINX1) / 2, CT + 0.3, -2.44);
  // fornello a gas: piastra d'acciaio, 4 fuochi con griglie, manopole sul fronte
  const HOBX = 0.0;
  box(0.68, 0.025, 0.52, color('#cac4cc'), HOBX, CT + 0.012, -2.3);
  const BURN = [[HOBX - 0.18, -2.42], [HOBX + 0.18, -2.42], [HOBX - 0.18, -2.18], [HOBX + 0.18, -2.18]];
  for (const [bx, bz] of BURN) {
    cyl(0.06, 0.07, 0.025, 8, color('#3a3440'), bx, CT + 0.035, bz);
    cyl(0.04, 0.04, 0.012, 8, black, bx, CT + 0.05, bz);
    for (const r of [0, Math.PI / 2]) { const g = box(0.2, 0.015, 0.018, black, bx, CT + 0.06, bz); g.rotation.y = r; }
  }
  const knobs = [];
  for (let k = 0; k < 4; k++) {
    const kn = cyl(0.022, 0.025, 0.03, 8, black, HOBX - 0.24 + k * 0.16, CT - 0.06, CZ1 + 0.06);
    kn.rotation.x = Math.PI / 2; knobs.push(kn);
    box(0.008, 0.03, 0.01, color('#fff6ec'), 0, 0.012, 0.0, kn).position.set(0, 0.016, 0.01);
  }
  const MOKA_HOME = new THREE.Vector3(HOBX + 0.18, CT + 0.062, -2.18);
  const KNOB = knobs[3];
  // mensola con barattolo del caffè, tazzine e zuccheriera; rami appesi
  const SHY = 1.5;
  box(1.9, 0.04, 0.24, tmat('wood', [4, 1]), -0.15, SHY, BACK + 0.12);
  for (const x of [-0.95, 0.65]) box(0.04, 0.12, 0.2, tmat('wood'), x, SHY - 0.07, BACK + 0.1);
  const jar = new THREE.Group(); jar.position.set(HOBX + 0.02, SHY + 0.02, BACK + 0.13); scene.add(jar);
  cyl(0.075, 0.075, 0.2, 8, color('#f4e1cd'), 0, 0.1, 0, jar);
  cyl(0.077, 0.077, 0.035, 8, color('#2a66aa'), 0, 0.12, 0, jar);
  cyl(0.08, 0.08, 0.03, 8, color('#ca8c43'), 0, 0.215, 0, jar);
  cyl(0.02, 0.02, 0.03, 6, color('#ca8c43'), 0, 0.24, 0, jar);
  const shelfCups = [];
  for (let k = 0; k < 3; k++) {
    const g = new THREE.Group(); g.position.set(-0.55 + k * 0.14, SHY + 0.02, BACK + 0.13); scene.add(g);
    cyl(0.05, 0.05, 0.012, 10, color('#fff6ec'), 0, 0.006, 0, g);
    cyl(0.038, 0.027, 0.06, 10, color('#fff6ec'), 0, 0.04, 0, g);
    cyl(0.039, 0.039, 0.01, 10, color('#2a66aa'), 0, 0.066, 0, g);
    shelfCups.push(g);
  }
  const sugar = new THREE.Group(); sugar.position.set(0.86, CT, -2.36); scene.add(sugar);
  cyl(0.055, 0.045, 0.08, 10, color('#fff6ec'), 0, 0.04, 0, sugar);
  cyl(0.056, 0.056, 0.015, 10, color('#2a66aa'), 0, 0.07, 0, sugar);
  const sugarTop = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 3, 0, Math.PI * 2, 0, Math.PI / 2), color('#fff6ec'));
  sugarTop.scale.y = 0.4; sugarTop.position.y = 0.08; sugar.add(sugarTop);
  const sugarIn = cyl(0.048, 0.048, 0.01, 10, color('#fff6ec'), 0, 0.075, 0, sugar); sugarIn.visible = false;
  // rami appesi a una barra (a sinistra del fornello)
  box(1.0, 0.025, 0.025, color('#3a3440'), -0.9, 2.15, BACK + 0.1);
  const pots = [];
  for (let k = 0; k < 4; k++) {
    const g = new THREE.Group(); g.position.set(-1.3 + k * 0.26, 2.13, BACK + 0.14); scene.add(g);
    box(0.012, 0.12, 0.012, color('#3a3440'), 0, -0.06, 0, g);
    const r = 0.07 + 0.015 * (k % 2);
    const p = cyl(r, r * 0.9, 0.12 + 0.03 * (k % 3), 8, color('#c05828'), 0, -0.2, 0, g);
    pots.push(g);
  }
  // luce dalla finestra: polvere dorata (punti) che fluttua
  const dustN = 70, dustPos = new Float32Array(dustN * 3);
  const dustGeo = new THREE.BufferGeometry(); dustGeo.setAttribute('position', new THREE.BufferAttribute(dustPos, 3));
  const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ color: new THREE.Color('#fceb7d'), size: 1, sizeAttenuation: false }));
  dust.userData.noNormals = true; dust.frustumCulled = false; scene.add(dust);

  // ======================= PARETE / PORTA A VETRI tra cucina e balcone =======================
  const WX = 1.75, DZ0 = -2.35, DZ1 = -1.25, DH = 2.25;
  const wallM = tmat('plasterWarm', [1, 2]);
  box(0.3, 3.2, BACK - DZ0 + 0.05, wallM, WX, 1.6, (BACK + DZ0) / 2);
  box(0.3, 3.2, 0.3, wallM, WX, 1.6, DZ1 + 0.15);
  box(0.3, 3.2 - DH, DZ1 - DZ0, wallM, WX, (DH + 3.2) / 2, (DZ0 + DZ1) / 2);
  box(0.36, 0.06, DZ1 - DZ0 + 0.3, tmat('marble', [1, 1]), WX, 0.02, (DZ0 + DZ1) / 2);           // soglia
  for (const [z, sd] of [[DZ0 + 0.02, -1], [DZ1 - 0.02, 1]]) {               // ante a vetri aperte verso il balcone
    const g = new THREE.Group(); g.position.set(WX + 0.15, 0, z); g.rotation.y = sd * 1.25; scene.add(g);
    box(0.04, DH - 0.05, 0.5, frameM, 0.0, DH / 2, sd * -0.25, g);
    const gl = box(0.045, DH - 0.4, 0.38, new THREE.MeshBasicMaterial({ color: new THREE.Color('#b8deef') }), 0, DH / 2 + 0.05, sd * -0.25, g);
  }

  // ======================= BALCONE ============================================================
  const BX0 = 1.9, BX1 = 4.9, RZ = -2.65;
  box(BX1 - BX0 + 0.3, 0.16, 3.6, tmat('cotto', [12, 14]), (BX0 + BX1) / 2, -0.08, -0.9);
  box(BX1 - BX0 + 0.4, 0.06, 0.1, color('#d0af90'), (BX0 + BX1) / 2, -0.13, RZ - 0.06);
  // ringhiera in ferro battuto: corrimano, bacchette, riccioli
  const iron = color('#3a3440');
  box(BX1 - BX0, 0.04, 0.05, iron, (BX0 + BX1) / 2, 1.0, RZ);
  box(BX1 - BX0, 0.03, 0.04, iron, (BX0 + BX1) / 2, 0.1, RZ);
  for (let x = BX0 + 0.08; x < BX1; x += 0.12) box(0.022, 0.9, 0.022, iron, x, 0.55, RZ);
  for (let x = BX0 + 0.3; x < BX1 - 0.2; x += 0.6) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.012, 4, 10), iron); ring.position.set(x, 0.75, RZ); scene.add(ring);
  }
  box(0.05, 0.04, 3.0, iron, BX1, 1.0, RZ + 1.5);
  for (let z = RZ + 0.1; z < RZ + 3.0; z += 0.12) box(0.022, 0.9, 0.022, iron, BX1, 0.55, z);
  // tavolino di metallo con tovaglia a quadri
  const TABLE = new THREE.Vector3(3.22, 0.72, -1.5);
  cyl(0.36, 0.36, 0.03, 12, tmat('cloth', [3, 3]), TABLE.x, TABLE.y - 0.015, TABLE.z);
  cyl(0.37, 0.39, 0.12, 12, tmat('cloth', [3, 1]), TABLE.x, TABLE.y - 0.075, TABLE.z).material.side = THREE.DoubleSide;
  cyl(0.03, 0.03, 0.55, 6, iron, TABLE.x, 0.28, TABLE.z);
  cyl(0.22, 0.25, 0.03, 8, iron, TABLE.x, 0.015, TABLE.z);
  // sedia di ferro accanto
  const chair = new THREE.Group(); chair.position.set(TABLE.x + 0.75, 0, TABLE.z - 0.2); chair.rotation.y = -0.6; scene.add(chair);
  cyl(0.2, 0.2, 0.03, 10, iron, 0, 0.45, 0, chair);
  for (const [lx, lz] of [[-0.13, -0.13], [0.13, -0.13], [-0.13, 0.13], [0.13, 0.13]]) box(0.02, 0.45, 0.02, iron, lx, 0.225, lz, chair);
  box(0.36, 0.4, 0.02, iron, 0, 0.68, -0.18, chair);
  // vasi di gerani sulla ringhiera e a terra
  const geraniums = [[2.25, 1.02, RZ + 0.02, 0.9], [4.55, 1.02, RZ + 0.02, 0.9], [4.6, 0, -0.9, 1.2], [2.15, 0, -2.3, 1.1]];
  for (const [x, y, z, s] of geraniums) {
    const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); scene.add(g);
    const pot = cyl(0.16, 0.12, 0.16, 8, tmat('cotto', [1, 1]), 0, 0.08, 0, g);
    if (y > 0.5) { pot.scale.set(1.6, 1, 0.7); }
    for (let k = 0; k < 7; k++) {
      const lf = new THREE.Mesh(new THREE.IcosahedronGeometry(0.07, 0), color('#367331'));
      lf.position.set((k - 3) * 0.045 * (y > 0.5 ? 1.6 : 1), 0.2 + 0.03 * (k % 2), 0.02 * Math.sin(k)); lf.scale.y = 0.7; lf.castShadow = true; g.add(lf);
      if (k % 2 === 0) {
        const fl = new THREE.Mesh(new THREE.IcosahedronGeometry(0.045, 0), color(k % 4 ? '#d23424' : '#e95631'));
        fl.position.set(lf.position.x, 0.27, lf.position.z + 0.01); g.add(fl);
      }
    }
  }
  // panni stesi sul filo (oscillano piano, periodo 4 s)
  const LINE_Y = 2.35;
  box(0.03, 2.2, 0.03, iron, BX0 + 0.25, 1.1, RZ + 0.25);
  box(0.03, 2.2, 0.03, iron, BX1 - 0.15, 1.1, RZ + 0.25);
  const line = box(BX1 - BX0 - 0.4, 0.008, 0.008, color('#d1c9cb'), (BX0 + BX1) / 2 + 0.05, LINE_Y, RZ + 0.25);
  const laundry = [];
  const cloths = [['#fff6ec', 0.36, 0.42], ['#4994c6', 0.3, 0.38], ['#e99a9d', 0.26, 0.5], ['#fceb7d', 0.4, 0.3], ['#fff6ec', 0.3, 0.3]];
  cloths.forEach(([hex, w, h], k) => {
    const g = new THREE.Group(); g.position.set(BX0 + 0.55 + k * 0.52, LINE_Y, RZ + 0.25); scene.add(g);
    const c = box(w, h, 0.012, color(hex, { side: THREE.DoubleSide }), 0, -h / 2, 0, g);
    box(0.03, 0.04, 0.02, color('#ca8c43'), -w / 3, 0, 0, g); box(0.03, 0.04, 0.02, color('#ca8c43'), w / 3, 0, 0, g);
    laundry.push(g);
  });

  // ======================= CITTÀ: tetti, campanile, colline =================================
  const city = new THREE.Group(); scene.add(city);
  const facades = ['ocra', 'intonaco', 'rosa', 'crema', 'muro'].map(r => { const t = TEX.facade(r); return t; });
  const facMat = facades.map(t => { const m = toon({ map: t }); return m; });
  const roofM = mat('tiles', [6, 3]);
  const addHouse = (x, z, w, d, top, k) => {
    const h = top + 14;
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), facMat[k % facMat.length]);
    b.material = b.material.clone(); b.material.map = b.material.map.clone(); b.material.map.needsUpdate = true;
    b.material.map.repeat.set(w / 3, h / 3);
    b.position.set(x, top - h / 2, z); city.add(b);
    for (const sd of [-1, 1]) {
      const r = new THREE.Mesh(new THREE.BoxGeometry(w + 0.5, 0.25, d * 0.6), roofM);
      r.position.set(x, top + d * 0.17, z + sd * d * 0.24); r.rotation.x = sd * 0.5; city.add(r);
    }
    const tri = new THREE.Shape([new THREE.Vector2(-d / 2, 0), new THREE.Vector2(d / 2, 0), new THREE.Vector2(0, d * 0.3)]);
    for (const sd of [-1, 1]) {
      const g = new THREE.Mesh(new THREE.ShapeGeometry(tri), b.material); g.position.set(x + sd * w / 2, top, z); g.rotation.y = sd * Math.PI / 2; city.add(g);
    }
    if (hash(x | 0, z | 0, 4) > 0.45) {
      const ch = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.2, 0.5), mat('brick')); ch.position.set(x + w * 0.25, top + 0.9, z - d * 0.15); city.add(ch);
    }
    if (hash(x | 0, z | 0, 8) > 0.7) {
      const an = new THREE.Mesh(new THREE.BoxGeometry(0.05, 1.5, 0.05), iron); an.position.set(x - w * 0.2, top + d * 0.3 + 0.7, z); city.add(an);
      const bar = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.04, 0.04), iron); bar.position.set(x - w * 0.2, top + d * 0.3 + 1.3, z); city.add(bar);
    }
  };
  let k = 0;
  for (let row = 0; row < 7; row++) {
    const z = -13 - row * 9 - (row > 3 ? (row - 3) * 5 : 0);
    for (let x = -34; x < 40; x += 6.5 + hash(row, x | 0, 2) * 3) {
      const top = -7.5 + row * 1.0 + hash(row, x | 0, 5) * 2.5;
      addHouse(x, z - hash(row, x | 0, 7) * 2, 5 + hash(row, x | 0, 3) * 2.5, 6 + hash(row, x | 0, 6) * 2, top, k++);
    }
  }
  // campanile con cella campanaria e cuspide
  const camp = new THREE.Group(); camp.position.set(-8, 0, -46); city.add(camp);
  const tower = new THREE.Mesh(new THREE.BoxGeometry(3.4, 26, 3.4), mat('brick', [2, 10])); tower.position.y = 1; camp.add(tower);
  const bell = new THREE.Mesh(new THREE.BoxGeometry(3.8, 3.2, 3.8), mat('plaster', [1, 1])); bell.position.y = 15.6; camp.add(bell);
  for (const r of [0, Math.PI / 2]) {
    const op = new THREE.Mesh(new THREE.BoxGeometry(3.9, 1.9, 1.2), color('#2a1018')); op.position.y = 15.6; op.rotation.y = r; camp.add(op);
  }
  const spire = new THREE.Mesh(new THREE.ConeGeometry(2.4, 5, 4), roofM); spire.position.y = 19.7; spire.rotation.y = Math.PI / 4; camp.add(spire);
  // cupola lontana
  const dome = new THREE.Group(); dome.position.set(22, 0, -70); city.add(dome);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(4.5, 4.5, 5, 10), mat('plaster', [3, 1])); drum.position.y = 5.5; dome.add(drum);
  const cup = new THREE.Mesh(new THREE.SphereGeometry(4.6, 10, 5, 0, Math.PI * 2, 0, Math.PI / 2), color('#c05828')); cup.position.y = 8; dome.add(cup);
  const lant = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.9, 2, 6), mat('plaster')); lant.position.y = 13.2; dome.add(lant);
  // colline con cipressi
  const hills = new THREE.Mesh(new THREE.CylinderGeometry(260, 260, 30, 40, 1, true, Math.PI * 0.7, Math.PI * 0.6).toNonIndexed(),
    color('#6e8c30', { side: THREE.BackSide }));
  const hp = hills.geometry.attributes.position;
  for (let i = 0; i < hp.count; i++) if (hp.getY(i) > 0) hp.setY(i, hp.getY(i) + 10 * smooth(hp.getX(i) * 0.05, hp.getZ(i) * 0.05, 1, 3) - 6);
  hills.geometry.computeVertexNormals(); hills.position.set(0, -5, 0); scene.add(hills);
  for (let i = 0; i < 26; i++) {
    const a = Math.PI * (0.78 + 0.44 * hash(i, 3, 1)), r = 140 + 60 * hash(i, 4, 1);
    const cy = new THREE.Mesh(new THREE.ConeGeometry(1.4, 9, 5), color('#1e3a24'));
    cy.position.set(Math.sin(a) * r * -1, 8, Math.cos(a) * r); city.add(cy);
  }
  for (let i = 0; i < 4; i++) {
    const c = cloud(THREE, 70, 14, 'bianco', i + 3, 0.6); c.position.set(-120 + i * 85, 70 + i * 9, -330); scene.add(c);
  }
  // rondini: piccole "v" che girano (periodo 8 s)
  const swallows = [];
  for (let i = 0; i < 6; i++) {
    const g = new THREE.Group();
    for (const sd of [-1, 1]) {
      const w = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.05, 0.14), color('#202755')); w.geometry.translate(sd * 0.25, 0, 0); g.add(w);
    }
    g.add(new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.1, 0.36), color('#202755')));
    g.userData.noNormals = true; scene.add(g); swallows.push(g);
  }

  // ======================= MOKA (3 parti, guscio a raggi X) =================================
  const aluM = toon({ map: TEX.alu() });
  const glassM = new THREE.MeshBasicMaterial({ color: new THREE.Color('#7bbbdc'), transparent: true, opacity: 0.28, depthWrite: false });
  const glassEdgeM = new THREE.MeshBasicMaterial({ color: new THREE.Color('#b8deef'), wireframe: true });
  const moka = new THREE.Group(); scene.add(moka);
  const S = 1.25;                                  // un po' più grande del vero (leggibilità)
  const boiler = new THREE.Group(), filter = new THREE.Group(), top = new THREE.Group();
  moka.add(boiler); moka.add(filter); moka.add(top);
  const shells = [];
  const shell = (geo, parent, y) => {
    const g = geo.toNonIndexed(); g.computeVertexNormals();
    const m = new THREE.Mesh(g, aluM); m.position.y = y; m.castShadow = m.receiveShadow = true; parent.add(m);
    const e = new THREE.Mesh(new THREE.EdgesGeometry(geo), glassEdgeM); e.visible = false; e.position.y = y; e.userData.noNormals = true; parent.add(e);
    // sezione: metà posteriore (lato lontano dalla camera) aperta, alluminio dentro e fuori, bordo di taglio spesso
    const P = geo.parameters, cut = new THREE.Group(); cut.position.y = y; cut.visible = false; parent.add(cut);
    if (P && P.radiusTop !== undefined) {
      const half = new THREE.CylinderGeometry(P.radiusTop, P.radiusBottom, P.height, 16, 1, true, -Math.PI / 2, Math.PI);
      const hm = new THREE.Mesh(half, toon({ color: new THREE.Color('#a49caa'), side: THREE.DoubleSide })); cut.add(hm);
      const inner = new THREE.Mesh(new THREE.CylinderGeometry(P.radiusTop * 0.93, P.radiusBottom * 0.93, P.height, 16, 1, true, -Math.PI / 2, Math.PI),
        toon({ color: new THREE.Color('#8a8494'), side: THREE.DoubleSide })); cut.add(inner);
      for (const sd of [-1, 1]) {                                    // fascia del taglio (spessore della parete)
        const w = Math.max(P.radiusTop, P.radiusBottom) * 0.08;
        const sh = new THREE.Shape([new THREE.Vector2(sd * P.radiusBottom, -P.height / 2), new THREE.Vector2(sd * P.radiusBottom * 0.93, -P.height / 2),
          new THREE.Vector2(sd * P.radiusTop * 0.93, P.height / 2), new THREE.Vector2(sd * P.radiusTop, P.height / 2)]);
        const f = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshBasicMaterial({ color: new THREE.Color('#e4e0ea'), side: THREE.DoubleSide })); cut.add(f);
      }
    }
    shells.push([m, e, cut]); return m;
  };
  shell(new THREE.CylinderGeometry(0.07 * S, 0.085 * S, 0.13 * S, 8), boiler, 0.065 * S);
  const valve = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.014, 0.02, 6), color('#cac4cc'));
  valve.rotation.z = Math.PI / 2; valve.position.set(0, 0.085 * S, 0.084 * S); boiler.add(valve);
  valve.rotation.set(Math.PI / 2, 0, 0);
  const waterB = new THREE.Mesh(new THREE.CylinderGeometry(0.066 * S, 0.078 * S, 1, 8), color('#4994c6'));
  waterB.position.y = 0.01; boiler.add(waterB);
  const liquidCut = (rt, rb, hex, hexFace) => {
    const g = new THREE.Group();
    g.add(new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, 1, 16, 1, false, -Math.PI / 2, Math.PI), toon({ color: new THREE.Color(hex), side: THREE.DoubleSide })));
    const face = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape([new THREE.Vector2(-rb, -0.5), new THREE.Vector2(rb, -0.5), new THREE.Vector2(rt, 0.5), new THREE.Vector2(-rt, 0.5)])),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(hexFace), side: THREE.DoubleSide }));
    g.add(face); g.visible = false; return g;
  };
  const waterCut = liquidCut(0.068 * S, 0.079 * S, '#4994c6', '#6cc0ec'); boiler.add(waterCut);
  // filtro: cestello + tubo che scende nella caldaia
  const basket = new THREE.Mesh(new THREE.CylinderGeometry(0.066 * S, 0.05 * S, 0.035 * S, 8, 1, true), color('#a49caa', { side: THREE.DoubleSide }));
  basket.position.y = 0.13 * S; filter.add(basket);
  const fRim = new THREE.Mesh(new THREE.TorusGeometry(0.067 * S, 0.006, 4, 8), color('#cac4cc')); fRim.rotation.x = Math.PI / 2; fRim.position.y = 0.148 * S; filter.add(fRim);
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.012 * S, 0.012 * S, 0.11 * S, 6), color('#a49caa')); tube.position.y = 0.06 * S; filter.add(tube);
  const tubeWater = new THREE.Mesh(new THREE.CylinderGeometry(0.0095 * S, 0.0095 * S, 1, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color('#7bbbdc') }));
  tubeWater.visible = false; tubeWater.renderOrder = 2; filter.add(tubeWater);
  const grounds = new THREE.Mesh(new THREE.ConeGeometry(0.064 * S, 0.06 * S, 8), color('#4b2c0f'));
  grounds.position.y = 0.13 * S; filter.add(grounds);
  // parte superiore: raccoglitore a facce, colonnina, coperchio, beccuccio, manico
  shell(new THREE.CylinderGeometry(0.095 * S, 0.07 * S, 0.15 * S, 8), top, 0.225 * S);
  const lid = shell(new THREE.CylinderGeometry(0.02 * S, 0.097 * S, 0.03 * S, 8), top, 0.315 * S);
  const knobT = new THREE.Mesh(new THREE.CylinderGeometry(0.012 * S, 0.016 * S, 0.025 * S, 6), black); knobT.position.y = 0.34 * S; top.add(knobT);
  const spout = new THREE.Mesh(new THREE.ConeGeometry(0.03 * S, 0.06 * S, 3), aluM); spout.rotation.z = -Math.PI / 2; spout.position.set(0.1 * S, 0.29 * S, 0); top.add(spout);
  const handle = new THREE.Group(); handle.position.set(-0.1 * S, 0.24 * S, 0); top.add(handle);
  box(0.06 * S, 0.02 * S, 0.03 * S, black, -0.02 * S, 0.05 * S, 0, handle);
  box(0.025 * S, 0.12 * S, 0.03 * S, black, -0.05 * S, -0.01 * S, 0, handle);
  const column = new THREE.Mesh(new THREE.CylinderGeometry(0.012 * S, 0.014 * S, 0.11 * S, 6), color('#a49caa')); column.position.y = 0.205 * S; top.add(column);
  const coffeeTop = new THREE.Mesh(new THREE.CylinderGeometry(0.09 * S, 0.072 * S, 1, 8), color('#4a2412'));
  coffeeTop.position.y = 0.155 * S; top.add(coffeeTop);
  const coffeeCut = liquidCut(0.088 * S, 0.072 * S, '#6a3a1c', '#8e5a2e'); top.add(coffeeCut);
  // getto di caffè dalla colonnina (gocce)
  const jetN = 18, jets = [];
  // bolle nell'acqua (riscaldamento) e frecce del vapore che spinge giù l'acqua (solo nella scena "funzionamento")
  const bubbles = [];
  for (let i = 0; i < 9; i++) { const bq = new THREE.Mesh(new THREE.IcosahedronGeometry(0.006 * S, 0), new THREE.MeshBasicMaterial({ color: new THREE.Color('#e4f6ff') })); bq.visible = false; boiler.add(bq); bubbles.push(bq); }
  const arrows = [];
  for (let i = 0; i < 3; i++) {
    const ar = new THREE.Group(); ar.visible = false; boiler.add(ar);
    const sh = new THREE.Mesh(new THREE.BoxGeometry(0.006 * S, 0.02 * S, 0.004), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fff6ec') })); sh.position.y = 0.012 * S; ar.add(sh);
    const hd = new THREE.Mesh(new THREE.ConeGeometry(0.01 * S, 0.014 * S, 3), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fff6ec') })); hd.rotation.x = Math.PI; ar.add(hd);
    arrows.push(ar);
  }
  for (let i = 0; i < jetN; i++) { const d = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.012, 0.008), color('#8e5a2e')); top.add(d); jets.push(d); }
  // vapore (punti) dal beccuccio
  const steamN = 26, steamPos = new Float32Array(steamN * 3);
  const steamGeo = new THREE.BufferGeometry(); steamGeo.setAttribute('position', new THREE.BufferAttribute(steamPos, 3));
  const steam = new THREE.Points(steamGeo, new THREE.PointsMaterial({ color: new THREE.Color('#fff6ec'), size: 2, sizeAttenuation: false }));
  steam.userData.noNormals = true; steam.frustumCulled = false; scene.add(steam);

  // ======================= PICCOLI OGGETTI =================================================
  const cupG = new THREE.Group(); scene.add(cupG);          // tazzina col piattino
  cyl(0.065, 0.065, 0.012, 12, color('#fff6ec'), 0, 0.006, 0, cupG);
  cyl(0.06, 0.054, 0.006, 12, color('#2a66aa'), 0, 0.013, 0, cupG);
  const cupBody = new THREE.Group(); cupG.add(cupBody);
  cyl(0.048, 0.034, 0.07, 12, color('#fff6ec'), 0, 0.048, 0, cupBody);
  cyl(0.049, 0.049, 0.012, 12, color('#2a66aa'), 0, 0.078, 0, cupBody);
  const cupH = new THREE.Mesh(new THREE.TorusGeometry(0.022, 0.007, 4, 8, Math.PI * 1.3), color('#fff6ec'));
  cupH.position.set(0.052, 0.05, 0); cupH.rotation.z = -Math.PI * 0.65; cupBody.add(cupH);
  const cupCoffee = cyl(0.044, 0.044, 0.004, 12, color('#8e5a2e'), 0, 0.075, 0, cupBody);
  const crema = cyl(0.03, 0.03, 0.002, 10, color('#ca8c43'), 0, 0.078, 0, cupBody);
  const cupSteamN = 22, cupSteamPos = new Float32Array(cupSteamN * 3);
  const cupSteamGeo = new THREE.BufferGeometry(); cupSteamGeo.setAttribute('position', new THREE.BufferAttribute(cupSteamPos, 3));
  const cupSteam = new THREE.Points(cupSteamGeo, new THREE.PointsMaterial({ color: new THREE.Color('#fff6ec'), size: 2, sizeAttenuation: false }));
  cupSteam.userData.noNormals = true; cupSteam.frustumCulled = false; scene.add(cupSteam);

  const spoon = new THREE.Group(); scene.add(spoon);          // cucchiaino: impugnatura nell'origine
  box(0.012, 0.004, 0.11, color('#cac4cc'), 0, 0, 0.05, spoon);
  const bowl = new THREE.Mesh(new THREE.SphereGeometry(0.022, 6, 3, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), color('#cac4cc', { side: THREE.DoubleSide }));
  bowl.scale.set(1, 0.6, 1.3); bowl.position.set(0, 0.006, 0.12); spoon.add(bowl);
  const spoonLoad = new THREE.Mesh(new THREE.IcosahedronGeometry(0.02, 0), color('#4b2c0f')); spoonLoad.scale.y = 0.6; spoonLoad.position.set(0, 0.008, 0.12); spoon.add(spoonLoad);
  const SPOON_REST = new THREE.Vector3(0.62, CT + 0.005, -2.05);

  const carafe = new THREE.Group(); scene.add(carafe);         // brocca di vetro con acqua
  const cg = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.18, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color('#b8deef'), transparent: true, opacity: 0.45, depthWrite: false }));
  cg.position.y = 0.09; carafe.add(cg);
  const cw = cyl(0.045, 0.055, 0.12, 8, color('#4994c6'), 0, 0.065, 0, carafe);
  const cspout = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.04, 3), color('#b8deef')); cspout.rotation.z = -Math.PI / 2; cspout.position.set(0.06, 0.17, 0); carafe.add(cspout);
  const CARAFE_HOME = new THREE.Vector3(1.05, CT, -2.3);
  // getti d'acqua e caffè (cilindri sottili)
  const stream = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 1, 5), color('#4994c6')); stream.userData.noNormals = true; scene.add(stream);
  const streamC = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 1, 5), color('#4a2412')); streamC.userData.noNormals = true; scene.add(streamC);
  // fiamma blu (coni a gradini) sotto la moka
  const flame = new THREE.Group(); flame.position.set(MOKA_HOME.x, CT + 0.055, MOKA_HOME.z); scene.add(flame);
  const flames = [];
  for (let i = 0; i < 10; i++) {
    const a = i / 10 * Math.PI * 2;
    const f = new THREE.Mesh(new THREE.ConeGeometry(0.012, 0.04, 4), new THREE.MeshBasicMaterial({ color: new THREE.Color(i % 2 ? '#4994c6' : '#7bbbdc') }));
    f.position.set(Math.cos(a) * 0.045, 0.02, Math.sin(a) * 0.045); f.userData.noNormals = true; flame.add(f); flames.push(f);
  }

  // ======================= LUPO ===============================================================
  // la mascotte ufficiale (superficie unica con scheletro, world/lib/wolfsdf.js); scala 1,05: spalle all'altezza del piano
  const WS = 1.05;
  const mw = createWolfSDF(); const WB = mw.bones;
  const wolf = { root: mw.root, head: new THREE.Group() };
  WB.head.add(wolf.head); wolf.head.position.y = 0.18;
  wolf.root.scale.setScalar(WS); scene.add(wolf.root);

  // ======================= REGIA ==============================================================
  const lines = spec.voice || [];
  const TB = spec.brew || [17.0, 21.6];           // tau di inizio/fine dell'estrazione
  const BAL = [3.3, -2.12];                        // posto del lupo sul balcone (dietro al tavolino)
  const KIT = [0.72, -1.76];                        // posto del lupo in cucina
  const wolfRoot = (t) => {
    if (t < 2.2) return [BAL[0], track([[0, -2.0], [0.3, -2.0], [0.7, 0, 'back']], t), BAL[1], 0];
    if (t < 26.45) return [KIT[0], 0, KIT[1], -0.5];
    const path = [[26.45, [KIT[0], KIT[1], -0.5]], [26.75, [KIT[0] + 0.1, KIT[1] - 0.05, 1.45]], [27.35, [1.75, -1.8, 1.55], 'lin'],
      [27.9, [BAL[0] - 0.25, BAL[1] + 0.02, 1.2], 'lin'], [28.15, [BAL[0], BAL[1], 0], 'out']];
    const [x, z, ry] = track(path, t);
    const y = t > 29.55 ? track([[29.55, 0], [29.93, -2.0, 'in']], t) : 0;
    return [x, y, z, ry];
  };
  const walking = t => t > 26.6 && t < 28.1;

  // oggetti nel tempo ---------------------------------------------------------------------
  const mokaPose = (t) => {             // posizione, yaw, tilt della moka intera
    if (t < 2.2) return { p: [0, -5, 0], ry: Math.PI, tilt: 0 };
    const keys = [[2.2, [KIT[0] - 0.22, 1.08, KIT[1] - 0.2]], [2.75, [MOKA_HOME.x + 0.02, MOKA_HOME.y + 0.1, MOKA_HOME.z]],
      [3.0, [MOKA_HOME.x, MOKA_HOME.y, MOKA_HOME.z], 'out']];
    let p = track(keys, t), tilt = 0;
    if (t > 24.0 && t < 25.5) {
      p = track([[24.0, [MOKA_HOME.x, MOKA_HOME.y, MOKA_HOME.z]], [24.35, [0.66, CT + 0.16, -2.32]], [25.1, [0.66, CT + 0.16, -2.32]],
        [25.45, [MOKA_HOME.x, MOKA_HOME.y, MOKA_HOME.z]]], t);
      tilt = track([[24.25, 0], [24.5, -0.95], [25.0, -0.95], [25.3, 0]], t);
    }
    return { p, ry: Math.PI, tilt };
  };
  // svitata (4.6-6), vista esplosa con le etichette, poi la parte alta va accanto sul fornello (10-10.5),
  // il filtro torna nella caldaia; a 14.9-15.8 la parte alta torna su e si avvita
  const ASIDE = [-0.36, 0, -0.12];                  // spostamento della parte alta (relativo alla moka)
  const filterUp = (t) => track([[4.6, 0], [6.0, 1], [10.0, 1], [10.45, 0]], t);
  const topOff = (t) => {
    const up = track([[4.6, 0], [6.0, 1], [15.3, 1], [15.8, 0]], t);
    const side = track([[10.0, 0], [10.5, 1], [14.85, 1], [15.3, 0]], t);
    const hop = Math.sin(Math.PI * side) * 0.06;
    return [ASIDE[0] * side, (1 - side) * up * 0.2 * S - side * 0.15 * S + hop, ASIDE[2] * side];
  };
  const unscrew = (t) => track([[4.6, 0], [6.0, 2.4], [15.3, 2.4], [15.8, 0]], t);
  const explode = (t) => Math.max(filterUp(t), t > 10 && t < 15.8 ? 1 : 0);
  const waterLevel = (t, tau) => {                  // altezza dell'acqua nella caldaia (0..1 fino alla valvola)
    const fill = track([[8.3, 0], [9.4, 1, 'lin']], t);
    return fill * (1 - 0.85 * brew(tau, t));
  };
  const brew = (tau, t) => t < 16.5 ? 0 : sstep((tau - TB[0]) / (TB[1] - TB[0]));
  const groundsAmt = (t) => track([[11.1, 0], [11.4, 0.4], [11.9, 0.4], [12.2, 0.8], [12.6, 0.8], [12.85, 1.0]], t);
  const leveled = (t) => track([[13.0, 0], [13.6, 1]], t);
  const flameOn = (t) => t > 16.3 && t < 23.4;
  const cupFill = (t) => t < 2.2 ? 1 : track([[24.5, 0], [25.05, 1, 'lin']], t);
  const cupPose = (t, W) => {                       // posizione della tazzina (con piattino)
    const ON_TABLE = [TABLE.x - 0.05, TABLE.y, TABLE.z];
    if (t < 2.2) return ON_TABLE;
    const CUP_K = [0.5, CT, -2.32];
    if (t < 26.3) return CUP_K;
    const carry = () => W.localToWorld([-0.2, 0.74, 0.32]);
    const mouth = () => W.localToWorld([-0.05, 0.95, 0.36]);
    return track([[26.3, CUP_K], [26.6, carry], [28.1, carry], [28.4, mouth], [28.75, mouth], [29.0, carry], [29.3, carry],
      [29.5, ON_TABLE, 'out']], t);
  };
  const spoonPose = (t) => {                        // [posizione, yaw, pitch, carico]
    const JAR = [jar.position.x, SHY + 0.26, jar.position.z + 0.06], OVER_JAR = [jar.position.x, SHY + 0.34, jar.position.z + 0.12];
    const fy = MOKA_HOME.y + 0.148 * S + 0.05;
    const FIL = [MOKA_HOME.x, fy, MOKA_HOME.z + 0.01];
    const REST = [SPOON_REST.x, SPOON_REST.y, SPOON_REST.z];
    const SUG = [sugar.position.x, CT + 0.11, sugar.position.z], CUPT = [0.5, CT + 0.13, -2.32];
    const keys = [[10.5, REST], [10.85, OVER_JAR], [11.0, JAR], [11.15, OVER_JAR], [11.35, FIL], [11.5, FIL], [11.7, OVER_JAR], [11.85, JAR],
      [12.0, OVER_JAR], [12.2, FIL], [12.35, FIL], [12.55, OVER_JAR], [12.65, JAR], [12.8, FIL], [12.95, FIL], [13.3, REST],
      [25.4, REST], [25.6, SUG], [25.75, [SUG[0], SUG[1] + 0.06, SUG[2]]], [25.95, CUPT],
      [26.0, (tt) => [CUPT[0] + 0.02 * Math.cos(tt * 40), CUPT[1] - 0.02, CUPT[2] + 0.02 * Math.sin(tt * 40)]],
      [26.25, (tt) => [CUPT[0] + 0.02 * Math.cos(tt * 40), CUPT[1] - 0.02, CUPT[2] + 0.02 * Math.sin(tt * 40)]], [26.4, REST]];
    const p = track(keys, t);
    const loaded = (t > 11.0 && t < 11.4) || (t > 11.85 && t < 12.25) || (t > 12.65 && t < 12.85);
    const sugarLoad = t > 25.6 && t < 25.98;
    const dump = (t > 11.35 && t < 11.5) || (t > 12.2 && t < 12.35) || (t > 12.8 && t < 12.95);
    return { p, pitch: dump ? -1.1 : -0.1, load: loaded ? 'coffee' : sugarLoad ? 'sugar' : null, active: t > 10.5 && t < 13.3 || t > 25.4 && t < 26.4 };
  };
  const caraffePose = (t) => {
    const H0 = [CARAFE_HOME.x, CARAFE_HOME.y, CARAFE_HOME.z];
    const OVER = [MOKA_HOME.x + 0.12, MOKA_HOME.y + 0.32, MOKA_HOME.z + 0.02];
    const p = track([[7.6, H0], [8.15, OVER], [9.4, OVER], [9.9, H0]], t);
    const tilt = track([[8.1, 0], [8.35, 1.05], [9.3, 1.05], [9.55, 0]], t);
    return { p, tilt, level: 1 - 0.75 * track([[8.3, 0], [9.4, 1, 'lin']], t) };
  };

  // mani: [t, bersaglio, tipo di mano]; bersaglio = funzione (mondo) o array (coordinate del lupo)
  const R_IDLE = [-0.27, 0.42, 0.08], L_IDLE = [0.27, 0.42, 0.08];
  const handOn = (obj, off = [0, 0, 0]) => () => { obj.updateMatrixWorld(true); return obj.localToWorld(new THREE.Vector3(...off)).toArray(); };
  let handTracks = null;
  const buildHands = (W) => {
    const L = (a) => () => W.localToWorld(a);
    const knob = () => { KNOB.updateMatrixWorld(true); return KNOB.getWorldPosition(new THREE.Vector3()).toArray().map((v, i) => v + [0, -0.03, 0.06][i]); };
    const crossR = L([0.1, 0.62, 0.3]), crossL = L([-0.1, 0.67, 0.33]);
    const wag = () => { const tt = W.t; return W.localToWorld([0.3 + 0.06 * Math.sin((tt - 13.8) * 14), 1.1, 0.3]); };
    const lev = () => { const tt = W.t, x = MOKA_HOME.x + 0.07 * Math.sin((tt - 13.0) * 9); return [x, MOKA_HOME.y + 0.148 * S + 0.05, MOKA_HOME.z + 0.04]; };
    const right = [
      [0, L(R_IDLE), 'fist'], [0.45, L(R_IDLE)], [0.62, L([-0.36, 0.95, 0.42]), 'point'], [1.9, L([-0.35, 0.93, 0.42]), 'point'], [2.15, L(R_IDLE), 'fist'],
      [2.2, handOn(handle, [-0.06, 0.0, 0])], [3.05, handOn(handle, [-0.06, 0.0, 0])], [3.4, L([-0.27, 0.62, 0.22])],
      [4.5, L([-0.27, 0.62, 0.22])], [4.65, handOn(top, [0, 0.24, 0])], [6.0, handOn(top, [0, 0.24, 0])], [6.4, L([-0.27, 0.62, 0.22])],
      [7.5, L([-0.27, 0.62, 0.22])], [7.65, handOn(carafe, [0.0, 0.12, -0.06])], [9.9, handOn(carafe, [0.0, 0.12, -0.06])], [10.2, L([-0.27, 0.62, 0.22])],
      [10.45, handOn(spoon, [0, 0.01, -0.02])], [13.3, handOn(spoon, [0, 0.01, -0.02])], [13.6, L([-0.27, 0.62, 0.22])],
      [14.85, L([-0.27, 0.62, 0.22])], [15.0, handOn(top, [0, 0.24, 0])], [15.8, handOn(top, [0, 0.24, 0])], [16.0, knob],
      [16.35, knob], [16.7, crossR], [22.4, crossR], [22.8, L(R_IDLE)], [23.05, knob], [23.45, knob], [23.75, L([-0.27, 0.62, 0.22])],
      [23.95, handOn(handle, [-0.06, 0, 0])], [25.45, handOn(handle, [-0.06, 0, 0])],
      [25.4, handOn(spoon, [0, 0.01, -0.02])], [26.4, handOn(spoon, [0, 0.01, -0.02])],
      [26.4, handOn(cupBody, [0.06, 0.04, 0])], [29.45, handOn(cupBody, [0.06, 0.04, 0])], [29.7, L(R_IDLE)],
    ];
    const left = [
      [0, L(L_IDLE), 'fist'], [2.2, L(L_IDLE)], [2.25, handOn(boiler, [0.02, 0.05, 0.09])], [2.9, handOn(boiler, [0.02, 0.05, 0.09])], [3.3, L(L_IDLE)],
      [4.45, L(L_IDLE)], [4.6, handOn(boiler, [0.05, 0.06, 0.09])], [6.0, handOn(boiler, [0.05, 0.06, 0.09])], [6.4, L(L_IDLE)],
      [9.9, L(L_IDLE)], [10.0, handOn(top, [0, 0.24, 0])], [10.5, handOn(top, [0, 0.24, 0])], [10.8, L(L_IDLE)],
      [12.9, L(L_IDLE)], [13.05, lev, 'point'], [13.6, lev, 'point'], [13.8, wag, 'point'], [14.8, wag, 'point'], [15.0, L(L_IDLE), 'fist'],
      [16.4, L(L_IDLE)], [16.75, crossL], [22.4, crossL], [22.8, L(L_IDLE)],
      [28.9, L(L_IDLE)], [29.1, L([0.3, 0.95, 0.3]), 'thumb'], [29.45, L([0.3, 0.95, 0.3]), 'thumb'], [29.7, L(L_IDLE), 'fist'],
    ];
    // le chiavi uguali nello stesso istante: la seconda vince (cambio di presa)
    return [right, left];
  };
  const handAt = (keys, t) => {
    let i = 0;
    while (i < keys.length - 1 && keys[i + 1][0] <= t) i++;
    const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
    const pa = a[1](), pb = b[1]();
    const k = b[0] > a[0] ? sstep((t - a[0]) / (b[0] - a[0])) : 0;
    let kind = 'fist';
    for (const kk of keys) if (kk[0] <= t && kk[2]) kind = kk[2];
    return [pa.map((v, j) => v + (pb[j] - v) * (t < a[0] ? 0 : k)), kind];
  };

  // espressione ----------------------------------------------------------------------------
  const browKeys = [[0, 0], [0.4, 0], [0.6, 1], [1.8, 1], [2.1, 0], [3.0, 0.6], [3.6, 0], [4.4, 0.5], [5.0, 0], [13.7, 0], [13.85, -1], [14.8, -1],
    [15.0, 0], [18.0, 0], [18.5, -0.4], [21.8, -0.4], [22.1, 1], [23.3, 1], [23.5, 1.2], [24.0, 0], [25.5, 0.5], [26.4, 0], [28.6, 0], [28.8, 0.6], [29.6, 0]];
  const earKeys = [[0, 0.2], [22.0, 0.2], [22.15, 1, 'out'], [23.8, 1], [24.2, 0.2]];
  const headKeys = [       // [yaw, pitch, roll] relativi al busto
    [0, [0, -0.1, 0]], [0.6, [0.05, 0.05, 0.12]], [1.9, [0.05, 0.05, 0.12]], [2.2, [0.6, 0.15, 0]], [3.0, [0.3, 0.2, 0]], [3.4, [0.7, 0.05, 0]],
    [4.5, [0.45, 0.25, 0]], [10.3, [0.4, 0.2, 0]], [10.8, [0.35, -0.25, 0]], [12.9, [0.3, 0.15, 0]], [13.8, [0.75, 0.0, -0.1]], [14.8, [0.75, 0.0, 0.1]],
    [15.0, [0.4, 0.25, 0]], [16.4, [0.5, 0.2, 0]], [17.0, [0.75, -0.05, 0.08]], [22.0, [0.35, 0.25, -0.1]], [23.5, [0.5, 0.25, 0]], [24.0, [0.45, 0.3, 0]],
    [26.3, [0.5, 0.15, 0]], [26.5, [0, 0, 0]], [28.1, [0, 0, 0]], [28.35, [0, -0.35, 0]], [28.7, [0, -0.3, 0]], [29.0, [0, 0.0, 0.15]], [29.4, [0, -0.1, 0]],
  ];
  const eyesAt = (t, tau) => {           // [apertura sx, apertura dx]
    let o = 1;
    const bl = (tau % 3.3);
    if (bl > 3.15) o = 0.15;                                     // battito di ciglia
    if (t > 28.35 && t < 28.95) return [0.05, 0.05];             // occhi chiusi (sorso, sospiro)
    if (t > 29.05 && t < 29.4) return [1, 0.05];                 // occhiolino
    if (t > 22.0 && t < 22.5) o = 1.25;
    return [o, o];
  };

  // ======================= CAMERA =============================================================
  const camKeys = spec.camera || [{ t: 0, eye: [3.22, 1.02, -0.25], target: [3.22, 0.92, -1.6], mm: 42 }];
  const punches = spec.punch || [];
  const camAt = (t) => {
    let i = 0;
    while (i < camKeys.length - 1 && camKeys[i + 1].t <= t) i++;
    const a = camKeys[i], b = camKeys[Math.min(i + 1, camKeys.length - 1)];
    const k = b.t > a.t ? (EASES[b.ease || 'io'])((t - a.t) / (b.t - a.t)) : 0;
    const L = (x, y) => x.map((v, j) => v + (y[j] - v) * k);
    const mm = Math.exp(Math.log(a.mm) + (Math.log(b.mm) - Math.log(a.mm)) * k);
    return { eye: L(a.eye, b.eye), target: L(a.target, b.target), mm, roll: (a.roll || 0) + ((b.roll || 0) - (a.roll || 0)) * k };
  };

  const anchors = {
    cup: new THREE.Object3D(), moka: new THREE.Object3D(), boiler: new THREE.Object3D(), filter: new THREE.Object3D(),
    top: new THREE.Object3D(), jar: new THREE.Object3D(), flame: new THREE.Object3D(), wolfHead: new THREE.Object3D(), sugar: new THREE.Object3D(),
  };
  cupBody.add(anchors.cup); anchors.cup.position.y = 0.06;
  moka.add(anchors.moka); anchors.moka.position.y = 0.2 * S;
  boiler.add(anchors.boiler); anchors.boiler.position.set(0.0, 0.06 * S, 0);
  filter.add(anchors.filter); anchors.filter.position.set(0.0, 0.14 * S, 0);
  top.add(anchors.top); anchors.top.position.set(0, 0.25 * S, 0);
  jar.add(anchors.jar); anchors.jar.position.y = 0.12;
  flame.add(anchors.flame);
  wolf.head.add(anchors.wolfHead); anchors.wolfHead.position.y = 0.1;
  sugar.add(anchors.sugar); anchors.sugar.position.y = 0.08;

  const prev = { t: -1, flap: 0, tail: 0, rootRy: 0 };
  const v3 = new THREE.Vector3();

  // BAGLIORE BLU attorno agli oggetti importanti: guscio azzurro (lato posteriore) un filo più grande, pulsa sul battito.
  // spec.glow = [{t0, t1, obj: 'moka'|'jar'|'cup'|'sugar'|'knob'}]
  const GLOWS = spec.glow || [];
  const glowMat = new THREE.MeshBasicMaterial({ color: new THREE.Color('#8fe0ff'), side: THREE.BackSide, transparent: true, opacity: 1, depthWrite: false });
  const glowSets = {};
  const makeGlow = (name, group) => {
    const list = [];
    group.traverse(o => {
      if (!o.isMesh || o.userData.noNormals || o.material?.wireframe) return;
      const gm = new THREE.Mesh(o.geometry, glowMat); gm.userData.noNormals = true; gm.renderOrder = -1;
      gm.castShadow = false; gm.visible = false; o.add(gm); list.push(gm);
    });
    glowSets[name] = list;
  };
  makeGlow('moka', moka); makeGlow('jar', jar); makeGlow('cup', cupG); makeGlow('sugar', sugar); makeGlow('knob', KNOB);
  const OFF = spec.offset || 0;                   // secondi in più all'inizio (gancio più lungo): la regia parte dopo
  // RIMAPPATURA DEL TEMPO (video parlati): la regia "di base" (azioni con la moka) usa il tempo t, che si ricava dal
  // tempo del video T con spec.timemap [[T, t], ...] (lineare a tratti: tratti piatti = azione in pausa mentre il lupo parla)
  const TM = spec.timemap;
  const mapT = (T) => {
    if (!TM) return Math.max(0, T - OFF);
    if (T <= TM[0][0]) return TM[0][1];
    for (let i = 0; i < TM.length - 1; i++) if (T < TM[i + 1][0]) return TM[i][1] + (TM[i + 1][1] - TM[i][1]) * (T - TM[i][0]) / (TM[i + 1][0] - TM[i][0]);
    return TM[TM.length - 1][1];
  };
  // RECITAZIONE: spec.acting = [{t0, t1, ...}] sopra la regia di base, con entrata/uscita morbida di 0,25 s.
  //   turn (yaw del lupo), lean (passo verso la camera), hand: {side, at: [x,y,z] modello, wave|tremble|count|rub},
  //   face: {brows, lids, ears}, head: [pitch, yaw, roll] in più, mokaLift (metri)
  const ACT = spec.acting || [];
  const actW = (a, T) => { const r = a.ramp || 0.25; if (T < a.t0 - r || T > a.t1 + r) return 0; return sstep(Math.min((T - (a.t0 - r)) / r, ((a.t1 + r) - T) / r, 1)); };
  const acts = (T, key) => ACT.filter(a => a[key] !== undefined).map(a => [a, actW(a, T)]).filter(([, w]) => w > 0);
  const ENV = spec.mouth_env || null;                 // apertura della bocca dal volume reale della voce (30 fps)
  // MODALITÀ "FUNZIONAMENTO": spec.isolate = [{t0, t1, bg, cam: {eye, target, mm}}]: sfondo uniforme, resta solo la moka
  // (con la fiamma), così si capisce il meccanismo senza distrazioni.
  const ISO = spec.isolate || [];
  // fondale blueprint: piano agganciato alla camera, dietro la moka; griglia in pixel di schermo; dissolvenza a retino
  const bpMat = new THREE.ShaderMaterial({
    uniforms: { fade: { value: 0 } },
    vertexShader: `void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `uniform float fade;
      float bayer(vec2 p){ int x=int(mod(p.x,4.0)), y=int(mod(p.y,4.0)); int i=y*4+x;
        int m[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[i])+0.5)/16.0; }
      void main(){
        vec2 q = floor(gl_FragCoord.xy / 2.0);
        if (bayer(q) > fade) discard;
        vec2 p = floor(gl_FragCoord.xy);
        vec3 c = vec3(0.118, 0.282, 0.533);
        if (mod(p.x, 8.0) < 1.0 || mod(p.y, 8.0) < 1.0) c = vec3(0.165, 0.4, 0.667);
        if (mod(p.x, 32.0) < 1.0 || mod(p.y, 32.0) < 1.0) c = vec3(0.29, 0.533, 0.769);
        gl_FragColor = vec4(c, 1.0);
      }`,
  });
  // il fondale si disegna DOPO la cucina e SOPRA di essa (niente test di profondità, scrive la sua profondità),
  // poi si ridisegnano moka e fiamma (ordine 1001): resta solo la moka davanti al blueprint
  bpMat.depthTest = false; bpMat.depthWrite = true;
  const bp = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), bpMat);
  bp.visible = false; bp.userData.noNormals = true; bp.frustumCulled = false; bp.renderOrder = 1000; camera.add(bp);
  const ISO_FRONT = [moka, flame, steam];
  const isoKeep = new Set([moka, flame, steam]);
  const isoHidden = [];
  const isoBg = new THREE.Color('#f4e1cd');
  for (const g of ISO_FRONT) g.traverse(o => { o.renderOrder = Math.max(o.renderOrder, 1001); });
  const isoNoNormals = [];
  function update(tAbs, tau) {
    while (isoHidden.length) isoHidden.pop().visible = true;
    while (isoNoNormals.length) isoNoNormals.pop().userData.noNormals = false;
    scene.background = null;
    const t = mapT(tAbs);
    // --- lupo: radice, corpo, camminata
    let [wx, wy, wz, wry] = wolfRoot(t);
    for (const [a, w] of acts(tAbs, 'turn')) wry += (a.turn - wry) * w;
    for (const [a, w] of acts(tAbs, 'lean')) { wx += Math.sin(wry) * a.lean * w; wz += Math.cos(wry) * a.lean * w; }
    wolf.root.position.set(wx, wy, wz); wolf.root.rotation.y = wry;
    wolf.t = t;
    wolf.localToWorld = (a) => { wolf.root.updateMatrixWorld(true); return wolf.root.localToWorld(new THREE.Vector3(...a)).toArray(); };
    const breath = Math.sin(tau * 2.6) * 0.012;
    WB.spine.scale.set(1 + breath * 0.5, 1 + breath, 1 + breath * 0.5);
    const walkPh = walking(t) ? (t - 26.6) * 2 * Math.PI * 1.9 : 0;
    const wAmp = walking(t) ? 1 : 0;
    WB.hips.position.y = 0.42 + wAmp * Math.abs(Math.sin(walkPh)) * 0.03;
    WB.legR_up.rotation.x = -wAmp * Math.sin(walkPh) * 0.5; WB.legR_lo.rotation.x = wAmp * Math.max(0, Math.sin(walkPh)) * 0.6;
    WB.legL_up.rotation.x = wAmp * Math.sin(walkPh) * 0.5; WB.legL_lo.rotation.x = wAmp * Math.max(0, -Math.sin(walkPh)) * 0.6;
    // battito del piede a tempo (sulle battute, in tau: rallenta col rallentatore)
    const tapping = t > 16.8 && t < 22.0;
    const tp = (tau * 2) % 1;
    WB.footL.rotation.x = tapping ? -0.4 * Math.max(0, Math.sin(Math.min(tp / 0.35, 1) * Math.PI)) : 0;
    // inclinazione del busto: si sporge verso il piano quando lavora
    const lean = t < 2.2 ? track([[0.3, 0.25], [0.7, -0.05, 'back'], [1.9, -0.05], [2.1, 0]], t)
      : t < 26.4 ? 0.12 + 0.05 * Math.sin(tau * 1.3) * 0.3 : walking(t) ? 0.06 : 0.02;
    WB.spine.rotation.set(lean * 0.6, t > 2.2 && t < 26.4 ? -0.1 : 0, 0);
    WB.chest.rotation.set(lean * 0.4, t > 2.2 && t < 26.4 ? -0.05 : 0, 0);
    // --- testa
    const [hy, hp, hr] = track(headKeys, t);
    let wob = 0;
    if (t > 0.62 && t < 0.9) wob = 0.15 * Math.sin((t - 0.62) * 20) * (0.9 - t) / 0.28;
    WB.head.rotation.set(hp * 0.8, hy * 0.8, hr + wob);
    for (const [a, w] of acts(tAbs, 'head')) { WB.head.rotation.x += a.head[0] * w; WB.head.rotation.y += a.head[1] * w; WB.head.rotation.z += a.head[2] * w; }
    // --- viso
    let [jaw, width, round] = mouthAt(lines, tAbs);
    if (ENV) { const e = ENV[Math.min(ENV.length - 1, Math.max(0, Math.round(tAbs * 30)))] || 0; jaw = e; if (e < 0.05) { width = 1; round = 0; } }
    const brow = track(browKeys, t);
    const [oL, oR] = eyesAt(t, tau);
    const sip = t > 28.38 && t < 28.7;
    const browR = t > 29.05 && t < 29.4 ? -0.6 : brow;
    let F = { brows: [browR, brow], lids: [1 - Math.min(1, oR), 1 - Math.min(1, oL)], ears: track(earKeys, t) };
    for (const [a, w] of acts(tAbs, 'face')) {
      const f = a.face, L = (x, y) => x + (y - x) * w;
      if (f.brows) F.brows = [L(F.brows[0], f.brows[0]), L(F.brows[1], f.brows[1])];
      if (f.lids) F.lids = [L(F.lids[0], f.lids[0]), L(F.lids[1], f.lids[1])];
      if (f.ears !== undefined) F.ears = L(F.ears, f.ears);
    }
    mw.face({ jaw: sip ? 0.1 : jaw, width, round: sip ? 1 : round, ...F });
    // coda in ritardo (molla sul movimento)
    const dt = Math.max(1 / 30, t - prev.t);
    const swing = (wry - prev.rootRy) / dt;
    const wagT = (t > 28.6 && t < 29.5) ? Math.sin(t * 14) * 0.5 : Math.sin(tau * 2.2) * 0.18;
    prev.tail += (wagT + (walking(t) ? Math.sin(walkPh) * 0.2 : 0) - swing * 0.02 - prev.tail) * 0.4;
    WB.tail1.rotation.set(0, prev.tail * 0.6, 0); WB.tail2.rotation.set(0, prev.tail * 0.5, prev.tail * 0.2);
    WB.tail3.rotation.set(0, prev.tail * 0.4, prev.tail * 0.3); WB.tail4.rotation.set(0, prev.tail * 0.3, prev.tail * 0.3);
    prev.t = t; prev.rootRy = wry;

    // --- moka
    const mp = mokaPose(t);
    moka.position.set(...mp.p); moka.rotation.set(0, mp.ry, mp.tilt);
    for (const [a, w] of acts(tAbs, 'mokaLift')) moka.position.y += a.mokaLift * w;
    const ex = explode(t);
    filter.position.y = filterUp(t) * 0.09 * S;
    const to = topOff(t);
    top.position.set(-to[0], to[1], -to[2]);          // la moka è girata di 180°: segni invertiti
    top.rotation.y = unscrew(t);
    const xray = (t > 4.35 && t < 10.0) || (t > 17.2 && t < 22.4);
    for (const [m, e] of shells) { m.material = xray ? glassM : aluM; m.castShadow = !xray; e.visible = xray; m.userData.noNormals = xray; }
    const wl = waterLevel(t, tau);
    const WMAX = 0.085 * S;
    waterB.visible = wl > 0.01 && (xray || ex > 0.05);
    waterB.scale.y = Math.max(0.001, wl * WMAX); waterB.position.y = 0.008 + wl * WMAX / 2;
    grounds.visible = groundsAmt(t) > 0.01 && (xray || ex > 0.05 || t < 16.4);
    grounds.scale.set(1, Math.max(0.05, groundsAmt(t) * (1 - 0.75 * leveled(t))), 1);
    grounds.position.y = 0.13 * S + grounds.scale.y * 0.03 * S - 0.012;
    const b = brew(tau, t);
    const ctop = t > 16.5 ? b : t > 24 ? 1 : 0;
    const pourOut = t > 24.4 ? track([[24.45, 0], [25.0, 1, 'lin']], t) : 0;
    const ctl = Math.max(0, ctop - pourOut);
    coffeeTop.visible = ctl > 0.01 && xray;
    coffeeTop.scale.y = Math.max(0.001, ctl * 0.07 * S); coffeeTop.position.y = 0.155 * S + ctl * 0.035 * S;
    jets.forEach((d, i) => {
      const on = xray && b > 0.02 && b < 0.98;
      d.visible = on;
      if (!on) return;
      const ph = ((tau * 1.6 + i / jetN) % 1);
      const a = i * 2.4;
      d.position.set(Math.cos(a) * 0.025 * ph, 0.26 * S + Math.sin(ph * Math.PI) * 0.03 - ph * 0.01, Math.sin(a) * 0.025 * ph);
    });
    // vapore dalla moka quando borbotta
    const gurg = t > 20.5 && t < 24.2;
    steam.visible = gurg || (t > 24 && t < 25.5);
    for (let i = 0; i < steamN; i++) {
      const ph = (tau * 0.9 + i / steamN) % 1;
      top.updateMatrixWorld(true);
      v3.set(0.11 * S + ph * 0.05, 0.3 * S + ph * 0.25, 0.02 * Math.sin(i * 3 + tau * 2));
      top.localToWorld(v3);
      steamPos.set([v3.x + 0.02 * Math.sin(ph * 8 + i), v3.y, v3.z], i * 3);
    }
    steamGeo.attributes.position.needsUpdate = true;
    if (gurg && t < 23.4) moka.position.y += 0.004 * Math.max(0, Math.sin(tau * 37)) ;    // la moka sobbalza
    // fiamma
    flame.visible = flameOn(t);
    flames.forEach((f, i) => { const s = 0.75 + 0.35 * Math.abs(Math.sin(tau * 11 + i * 1.7)); f.scale.set(1, s, 1); f.position.y = 0.02 * s; });
    KNOB.rotation.y = flameOn(t) ? -1.2 : 0;

    // --- tazzina
    cupG.position.set(...cupPose(t, wolf));
    let sipW = 0, sipK = 0;
    for (const [a, w] of acts(tAbs, 'sip')) {
      sipW = Math.max(sipW, w);
      const mid = (a.t0 + a.t1) / 2, half = (a.t1 - a.t0) / 2;
      sipK = Math.max(sipK, sstep(1 - Math.abs(tAbs - mid) / half) * 1.0);
      const m = V(wolf.localToWorld([-0.06, 0.96, 0.38]));
      cupG.position.lerp(m, sstep(Math.min(1, w * 1.2)) * Math.min(1, sipK * 1.6));
    }
    cupG.rotation.set(0, t > 26.3 && t < 29.5 ? wry : 0, 0);
    const fill = cupFill(t);
    cupCoffee.visible = fill > 0.05; crema.visible = fill > 0.9;
    cupCoffee.position.y = 0.03 + 0.045 * fill;
    cupBody.rotation.x = (t > 28.35 && t < 28.75) ? -0.5 : 0;
    if (sipK > 0) cupBody.rotation.x = -0.6 * sstep((sipK - 0.55) / 0.45);
    const hot = fill > 0.9;
    cupSteam.visible = hot;
    cupBody.updateMatrixWorld(true);
    for (let i = 0; i < cupSteamN; i++) {
      const ph = (tau * 0.5 + i / cupSteamN) % 1;
      const lane = i % 3 - 1;
      v3.set(lane * 0.018 + 0.012 * Math.sin(ph * 9 + lane * 2 + tau * Math.PI), 0.09 + ph * 0.2, 0.01 * Math.cos(ph * 7 + i));
      cupG.localToWorld(v3);
      cupSteamPos.set([v3.x, v3.y, v3.z], i * 3);
    }
    cupSteamGeo.attributes.position.needsUpdate = true;
    // --- cucchiaino
    const sp = spoonPose(t);
    spoon.position.set(...sp.p); spoon.rotation.set(sp.pitch, Math.PI + 0.4, 0);
    spoonLoad.visible = !!sp.load; spoonLoad.material = sp.load === 'sugar' ? color('#fff6ec') : spoonLoad.material;
    if (sp.load === 'coffee') spoonLoad.material.color.set('#4b2c0f'); else if (sp.load === 'sugar') spoonLoad.material.color.set('#fff6ec');
    // --- brocca e getti
    const cp = caraffePose(t);
    carafe.position.set(...cp.p); carafe.rotation.set(0, 0, cp.tilt * -1 + 0);
    carafe.rotation.set(0, Math.PI, -cp.tilt);
    cw.scale.y = Math.max(0.05, cp.level); cw.position.y = 0.065 * cp.level;
    const pouring = t > 8.35 && t < 9.35;
    stream.visible = pouring;
    if (pouring) {
      carafe.updateMatrixWorld(true);
      const a = cspout.getWorldPosition(new THREE.Vector3());
      const bb = new THREE.Vector3(MOKA_HOME.x, MOKA_HOME.y + 0.06, MOKA_HOME.z);
      stream.position.copy(a).add(bb).multiplyScalar(0.5); stream.scale.y = a.distanceTo(bb);
      stream.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), a.clone().sub(bb).normalize());
    }
    const pourC = t > 24.5 && t < 25.05;
    streamC.visible = pourC;
    if (pourC) {
      top.updateMatrixWorld(true);
      const a = spout.getWorldPosition(new THREE.Vector3());
      const bb = cupBody.localToWorld(new THREE.Vector3(0, 0.07, 0));
      streamC.position.copy(a).add(bb).multiplyScalar(0.5); streamC.scale.y = a.distanceTo(bb);
      streamC.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), a.clone().sub(bb).normalize());
    }
    sugarTop.visible = !(t > 25.4 && t < 26.3); sugarIn.visible = !sugarTop.visible;

    // --- mani (IK)
    if (!handTracks) handTracks = buildHands(wolf);
    for (let i = 0; i < 2; i++) {
      let [p, kind] = handAt(handTracks[i], t);
      const sd = i === 0 ? -1 : 1;
      if (sd === -1 && sipW > 0) {                          // la zampa destra tiene la tazzina durante il sorso
        cupBody.updateMatrixWorld(true);
        const q = cupBody.localToWorld(new THREE.Vector3(0.06, 0.04, 0)).toArray();
        p = p.map((v, j) => v + (q[j] - v) * sipW);
      }
      for (const [a, w] of acts(tAbs, 'hand')) {
        const h = a.hand; if (h.side !== sd) continue;
        const at = [...(h.at || h.world)], ph = tAbs * Math.PI * 2;
        if (h.wave) at[0] += 0.06 * Math.sin(ph * 2.5);
        if (h.tremble) { at[0] += 0.008 * Math.sin(tAbs * 57); at[1] += 0.006 * Math.sin(tAbs * 43); }
        if (h.count) at[1] += 0.035 * Math.abs(Math.sin(ph * 1.5));
        if (h.rub) at[1] += 0.012 * Math.sin(ph * 4);
        const q = h.world ? at : wolf.localToWorld(at);
        p = p.map((v, j) => v + (q[j] - v) * w);
      }
      wolf.root.updateMatrixWorld(true);
      const crossed = t > 16.6 && t < 22.8;                    // braccia conserte: gomiti in fuori e in avanti
      const pole = (crossed ? new THREE.Vector3(sd, -0.3, 0.7) : new THREE.Vector3(sd * 0.6, -0.6, -0.5)).applyQuaternion(wolf.root.quaternion);
      mw.reach(sd, V(p), pole);
    }

    // --- ambiente (periodico: si ripete uguale ogni 8 s di tau)
    laundry.forEach((g, i) => { g.rotation.x = 0.12 * Math.sin(tau * Math.PI / 2 + i * 0.9); g.rotation.z = 0.03 * Math.sin(tau * Math.PI + i); });
    pots.forEach((g, i) => { g.rotation.z = 0.02 * Math.sin(tau * Math.PI + i); });
    swallows.forEach((g, i) => {
      const a = tau * Math.PI * 2 / 8 * (i % 2 ? 1 : -1) + i * 1.1;
      const r = 9 + 3 * (i % 3);
      g.position.set(-3 + Math.cos(a) * r * 1.6, 7 + (i % 3) * 1.5 + Math.sin(a * 2) * 0.8, -26 + Math.sin(a) * r);
      g.rotation.y = -a + (i % 2 ? 0 : Math.PI);
      const fl = Math.sin(tau * Math.PI * 2 * 3 + i) * 0.7;
      g.children[0].rotation.z = fl; g.children[1].rotation.z = -fl;
    });
    for (let i = 0; i < dustN; i++) {
      const bx = -2.6 + 3.6 * hash(i, 1, 9), by = 0.9 + 1.5 * hash(i, 2, 9), bz = -2.4 + 1.6 * hash(i, 3, 9);
      const ph = tau * Math.PI * 2 / 8;
      dustPos.set([bx + 0.06 * Math.sin(ph + i), by + 0.08 * Math.sin(ph * 2 + i * 1.7), bz + 0.05 * Math.cos(ph + i * 0.7)], i * 3);
    }
    dustGeo.attributes.position.needsUpdate = true;

    // --- bagliore blu
    for (const [name, list] of Object.entries(glowSets)) {
      let w = 0;
      for (const gq of GLOWS) if (gq.obj === name) { const r = 0.25; if (tAbs > gq.t0 - r && tAbs < gq.t1 + r) w = Math.max(w, sstep(Math.min((tAbs - (gq.t0 - r)) / r, ((gq.t1 + r) - tAbs) / r, 1))); }
      const bp = ((tAbs % 0.5) + 0.5) % 0.5 / 0.5;
      const sc = 1 + w * (0.07 + 0.04 * Math.exp(-bp * 5) * (1 - bp));
      for (const gm of list) { gm.visible = w > 0.02; gm.scale.setScalar(sc); }
    }
    // --- camera (+ colpo sul battito: il campo si stringe di 1,5° e rientra in 0,35 s)
    const c = camAt(tAbs);
    // colpetto a ogni battito: il campo si stringe appena 2 fotogrammi dopo il battito e torna (zero sul battito: loop esatto)
    const bph = ((tAbs % 0.5) + 0.5) % 0.5 / 0.5;
    // scatto deciso: sale in 2 fotogrammi e ricade a molla; vale 0 sul battito (loop esatto)
    const KICK = spec.beat_kick ?? 0.5;
    let fovKick = KICK * (bph < 0.12 ? Math.sin(Math.PI / 2 * bph / 0.12) : Math.exp(-(bph - 0.12) * 7) * (1 - bph) ** 0.3);
    for (const p of punches) if (tAbs >= p && tAbs < p + 0.4) fovKick = Math.max(fovKick, 1.5 * (1 - (tAbs - p) / 0.4) ** 2);
    const TT = spec.loopT || 30, w0 = 2 * Math.PI / TT;     // deriva periodica: identica a inizio e fine del loop
    const drift = [0.006 * Math.sin(tAbs * w0 * 4), 0.004 * Math.sin(tAbs * w0 * 6 + 1), 0];
    camera.position.set(c.eye[0] + drift[0], c.eye[1] + drift[1], c.eye[2]);
    // rollio sul battito: un battito ruota a destra e torna, il successivo a sinistra e torna (morbido, 0 sul battito)
    const ROLL = (spec.beat_roll || 0) * Math.PI / 180;
    const bIdx = Math.floor(tAbs / 0.5 + 1e-6), bph2 = tAbs / 0.5 - bIdx;
    const rollK = ROLL * (bIdx % 2 ? -1 : 1) * Math.sin(Math.PI * Math.min(1, bph2 / 0.86)) ** 2;   // torna a 0 prima del battito dopo: loop esatto
    const rr = c.roll + rollK;
    camera.up.set(Math.sin(rr), Math.cos(rr), 0);
    camera.lookAt(c.target[0] + drift[0] * 0.5, c.target[1], c.target[2]);
    camera.fov = 2 * Math.atan(18 / c.mm) * 180 / Math.PI - fovKick;
    camera.updateProjectionMatrix();
    const iso = ISO.find(i => tAbs >= i.t0 && tAbs < i.t1);
    if (iso && iso.style === 'blueprint') {
      const fd = iso.fade || 0.5;
      const k = Math.min(1, (tAbs - iso.t0) / fd, (iso.t1 - tAbs) / fd);
      bp.visible = true; bpMat.uniforms.fade.value = k;
      const D = 1.35; bp.position.set(0, 0, -D);
      const hgt = 2 * D * Math.tan(camera.fov * Math.PI / 360) * 1.1; bp.scale.set(hgt * W / H * 1.1, hgt, 1);
      isoHidden.push({ set visible(v) { bp.visible = false; } });
      if (k >= 0.5) {                                             // la cucina non deve lasciare pieghe di contorno sul blueprint
        for (const o of scene.children) if (!o.isLight && !ISO_FRONT.includes(o) && o !== camera && !o.userData.noNormals) { o.userData.noNormals = true; isoNoNormals.push(o); }
      }
      if (k > 0.5) {
        for (const [m, e, c] of shells) { m.visible = false; e.visible = false; c.visible = true; isoHidden.push(m, { set visible(v) { c.visible = !v; } }); }
        for (const [full, cut] of [[waterB, waterCut], [coffeeTop, coffeeCut]]) {
          cut.visible = full.visible; cut.position.copy(full.position); cut.scale.copy(full.scale); full.visible = false;
        }
        basket.visible = false; grounds.visible = true;
        const b = brew(tau, t), wl = waterLevel(t, tau), WMAX = 0.085 * S;
        bubbles.forEach((bq, i) => {
          const ph = ((tAbs * 0.9 + i / bubbles.length) % 1);
          bq.visible = wl > 0.05;
          bq.position.set(Math.cos(i * 2.4) * 0.045 * S, 0.012 + ph * wl * WMAX * 0.95, Math.sin(i * 2.4) * 0.02 * S - 0.02 * S);
        });
        arrows.forEach((ar, i) => {
          ar.visible = b > 0.03 && b < 0.97;
          const bob = 0.006 * Math.sin(tAbs * 12 + i);
          ar.position.set((i - 1) * 0.04 * S, 0.012 + wl * WMAX + 0.02 * S + bob, -0.01 * S);
        });
        tube.visible = false; isoHidden.push(tube);
        const filled = b > 0.01 ? Math.min(1, b * 6) : 0;
        const tb = 0.008, tt = tb + filled * 0.13 * S;
        tubeWater.visible = filled > 0 && b < 0.99; tubeWater.scale.y = Math.max(0.001, tt - tb); tubeWater.position.y = (tb + tt) / 2 - filter.position.y;
        grounds.material.color.set(b > 0.12 ? '#2e140c' : '#4b2c0f');
        isoHidden.push(basket, { set visible(v) { waterCut.visible = false; coffeeCut.visible = false; tubeWater.visible = false; bubbles.forEach(x => x.visible = false); arrows.forEach(x => x.visible = false); grounds.material.color.set('#4b2c0f'); } });
      }
    } else if (iso) {
      for (const o of scene.children) if (!o.isLight && !isoKeep.has(o) && o.visible) { o.visible = false; isoHidden.push(o); }
      scene.background = isoBg.set(iso.bg || '#f4e1cd');
      for (const [m, e, c] of shells) { m.visible = false; e.visible = false; c.visible = true; isoHidden.push(m, { set visible(v) { c.visible = !v; } }); }
      for (const [full, cut] of [[waterB, waterCut], [coffeeTop, coffeeCut]]) {
        cut.visible = full.visible; cut.position.copy(full.position); cut.scale.copy(full.scale); full.visible = false;
      }
      flame.scale.set(1.9, 0.9, 1.9); basket.visible = false; grounds.visible = true;
      isoHidden.push({ set visible(v) { flame.scale.set(1, 1, 1); basket.visible = true; waterCut.visible = false; coffeeCut.visible = false; } });
      if (iso.cam) {
        camera.position.set(...iso.cam.eye); camera.up.set(0, 1, 0); camera.lookAt(...iso.cam.target);
        camera.fov = 2 * Math.atan(18 / iso.cam.mm) * 180 / Math.PI; camera.updateProjectionMatrix();
      }
    }
  }

  return {
    scene, camera, anchors,
    interior: () => camera.position.x < 1.75,          // cucina (x < 1,6) = interno, balcone = esterno (luce fisica v2/v3)
    paletteAdd: WOLF_COLORS,
    post: { fogColor: [0.86, 0.93, 0.98], fogNear: 14, fogFar: 160, fogSteps: 4, fogMax: 0.55, sat: 1.15, ditherBias: 0.55, dither: 1.0 },
    update,
  };
}
