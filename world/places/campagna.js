// LA CAMPAGNA TOSCANA (paesaggio per le prove di luce, stile v2). Unità in metri, y in alto, la valle verso -z.
// Primo piano: strada bianca che scende e si perde tra le colline, viale di cipressi, girasoli a destra.
// Piano medio: casale in pietra con colombaia, pergola di vite con tavolo apparecchiato, pozzo, vasi di limoni e gerani,
// panni stesi, motocarro verde, galline, un contadino che cammina, comignolo che fuma, lampione e lucine.
// Sfondo: vigna a filari sul pendio a sinistra, uliveto, campi a toppe (grano, arato, prato), rotoballe, colline a
// strati con cipressi solitari, borgo sulla collina con torre e campanile (finestre che si accendono di notte).
// Cielo e luce: dalla libreria (stile v2, scheda luce del cielo). Animazioni periodiche in P secondi (loop).
// spec.wolf = true: il lupo in piedi sulla strada che saluta. spec.shots = [{eye, target, mm}] (uno per secondo).
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from '../lib/pixel.js';
import { matTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { createWolfSDF, WOLF_COLORS } from '../lib/wolfsdf.js';
import { walker } from '../lib/people.js';
import { Batch, placed, worldUV, cypress, pine, olive, fruitTree, terrain, windowAt, birds, aim, standWolf } from '../lib/landscape.js';

const SHOTS = [
  { eye: [1.6, 3.4, 10], target: [-1.5, 1.2, -60], mm: 24 },       // largo: strada, lupo, casale, vigna, colline, borgo
  { eye: [1.3, 1.5, 5.6], target: [-2.6, 2.6, -11], mm: 35 },       // mezza figura col paesaggio dietro
];

const smooth = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
// la strada bianca: centro x in funzione di z (scende verso la valle e curva)
export const roadX = (z) => 0.4 - 5.5 * Math.sin(-z * 0.03) * smooth(4, -30, z) - 0.02 * Math.max(0, -z - 60);

export async function create(spec, { W, H }) {
  const ST = styleOf(spec), P = spec.loop_period || 8;
  const surf = (o) => ST.surf(o);
  const col = (hex) => surf({ color: new THREE.Color(hex) });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 2000);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.2));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.2);
  sun.position.set(-40, 60, 20); sun.target.position.set(0, 0, -18); scene.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0006;
  Object.assign(sun.shadow.camera, { left: -42, right: 42, top: 42, bottom: -42, near: 1, far: 260 });
  scene.add(sun);

  // ---------------------------------------------------------------- materiali
  const tex = async (n, s = ST.soft) => surf({ map: await matTex(n, [1, 1], { soft: s }) });
  const M = {};
  for (const n of ['pietra_a_vista', 'intonaco_ocra', 'intonaco_bianco', 'cotto', 'travertino', 'mattoni', 'tufo', 'lastricato']) M[n] = await tex(n);
  const W_ = {};
  for (const n of ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana', 'persiana_chiusa']) W_[n] = await matTex(n, [1, 1], { group: 'windows', soft: ST.soft * 0.5 });
  const calm = ST.v2 ? 0.55 : 1;
  const ptex = (fn, ramp) => surf({ map: pixelTexture(16, (x, y) => [ramp, 0.5 + calm * (fn(x, y) - 0.5)]) });
  const G = {
    prato: ptex((x, y) => 0.5 + 0.25 * (hash(x >> 1, y >> 1, 1) - 0.5) + (((x + y * 3) % 7) === 0 ? 0.15 : 0), 'prato'),
    pratoScuro: ptex((x, y) => 0.35 + 0.2 * (hash(x >> 1, y >> 1, 2) - 0.5), 'prato'),
    grano: ptex((x, y) => 0.62 + 0.18 * ((y % 4) === 0 ? -1 : 0.3) + 0.1 * (hash(x, y >> 2, 3) - 0.5), 'oro'),
    arato: ptex((x, y) => 0.42 + 0.22 * ((y % 3) === 0 ? -1 : 0.4) + 0.1 * (hash(x, y, 4) - 0.5), 'roccia'),
    sterrato: ptex((x, y) => 0.66 + 0.16 * (hash(x, y, 5) - 0.5) + (hash(x >> 2, y >> 2, 6) > 0.85 ? -0.18 : 0), 'pietra'),
    vigna: ptex((x, y) => 0.45 + 0.2 * (hash(x, y, 7) - 0.5), 'pietra'),
    erbaSecca: ptex((x, y) => 0.55 + 0.25 * (hash(x >> 1, y, 8) - 0.5), 'ocra'),
  };
  const T = { cyp: [col('#14281c'), col('#25552b')], pine: [col('#25552b'), col('#367331')], olive: [col('#6e8c30'), col('#78a860')],
    trunk: col('#4e2218'), fruit: col('#ee8049') };
  const iron = col('#202755'), wood = col('#8e4a28'), woodD = col('#4e2218'), terracotta = col('#ae5835'), terracottaD = col('#833d26');
  const leaf = col('#367331'), leafL = col('#4c923e'), flowerR = col('#d23424'), lemon = col('#f4d13c'), grape = col('#762c41');
  const B = new Batch();                       // forme piccole unite per materiale (si costruisce alla fine)

  // ---------------------------------------------------------------- terreno: valle, pendio della vigna, colline
  const hills = (x, z) => {
    const d = Math.max(0, -z - 45);
    return d * 0.09 * (0.55 + 0.45 * Math.sin(x * 0.021 + 0.7)) + 7 * Math.sin(x * 0.045 + z * 0.02) * smooth(-60, -140, z)
      + 10 * Math.sin(x * 0.012 - z * 0.008 + 2.0) * smooth(-120, -260, z);
  };
  const slope = (x, z) => (x < -9 ? (-x - 9) * 0.32 : 0) * smooth(2, -12, z) * (1 - smooth(-50, -80, z));
  const h = (x, z) => {
    let y = hills(x, z) + slope(x, z) + 0.25 * Math.sin(x * 0.3) * Math.sin(z * 0.27) * smooth(0, -10, z) - 0.6 * smooth(-10, -40, z) * (1 - smooth(-40, -60, z));
    if (x > 1.5 && z < -13 && z > -36) y = y * 0.3 + 0.1;               // aia piana del casale
    const rx = roadX(z), dr = Math.abs(x - rx);                    // la strada taglia il terreno, un filo in rilievo
    if (dr < 4.5) y = y + (hills(rx, z) * 0.75 + slope(rx, z) * 0.2 - y) * (1 - smooth(1.8, 4.5, dr));
    return y;
  };
  const fieldOf = (x, z) => {                                       // campi a toppe come in Val d'Orcia
    const i = Math.floor((x + 400) / 38 + 0.4 * Math.sin(z * 0.05)), j = Math.floor((z + 600) / 30);
    const k = hash(i, j, 77);
    return k < 0.32 ? 'grano' : k < 0.5 ? 'arato' : k < 0.72 ? 'prato' : k < 0.86 ? 'erbaSecca' : 'pratoScuro';
  };
  const pick = (x, z) => {
      if (x > 1.5 && z < -13 && z > -36) return 'erbaSecca';
      if (x < -9 && z < -2 && z > -55) return 'vigna';
      if (z > -12) return 'prato';
      return fieldOf(x, z);
    };
  terrain(scene, { x0: -50, x1: 50, z0: 18, z1: -62, nx: 100, nz: 80, h, mats: G, tile: 2.0, pick });      // vicino: celle da 1 m
  terrain(scene, { x0: -170, x1: 170, z0: -60, z1: -460, nx: 68, nz: 80, h, mats: G, tile: 2.0, pick });    // lontano: celle da 5 m
  { // la strada bianca: nastro che segue il terreno (bordi lisci, niente scalini dei triangoli)
    const pos = [], idx = [];
    let n = 0;
    for (let z = 18; z > -330; z -= (z > -60 ? 0.5 : 2)) {
      const x = roadX(z), dx = (roadX(z - 0.5) - x) / 0.5, k = 1 / Math.hypot(1, dx), w = 1.5 + 0.004 * Math.max(0, -z);
      for (const sd of [-1, 1]) { const px = x + sd * w * k, pz = z + sd * w * k * dx; pos.push(px, h(px, pz) + 0.05 + 0.0006 * Math.max(0, -z), pz); }
      if (n) idx.push(2 * n - 2, 2 * n, 2 * n - 1, 2 * n - 1, 2 * n, 2 * n + 1); n++;
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
    const m = new THREE.Mesh(worldUV(g, 2.0), G.sterrato); m.receiveShadow = true; m.material.side = THREE.DoubleSide; scene.add(m);
  }
  // ciottoli e ciuffi d'erba lungo la strada
  for (let i = 0; i < 160; i++) {
    const z = 14 - i * 0.55, sd = hash(i, 1, 9) > 0.5 ? 1 : -1, x = roadX(z) + sd * (1.55 + 0.6 * hash(i, 2, 9));
    if (hash(i, 3, 9) > 0.45) B.add(placed(new THREE.ConeGeometry(0.09, 0.28 + 0.2 * hash(i, 4, 9), 4), x, h(x, z) + 0.12, z), hash(i, 5, 9) > 0.5 ? leafL : col('#a0a83c'));
    else B.add(placed(new THREE.IcosahedronGeometry(0.07 + 0.05 * hash(i, 6, 9), 0), x, h(x, z) + 0.03, z), col('#d1c9cb'));
  }

  // ---------------------------------------------------------------- viale di cipressi lungo la strada
  for (let k = 0; k < 9; k++) {
    const z = -14 - k * 9;
    for (const sd of [-1, 1]) {
      if (z > -12 || (sd > 0 && (z > -38 || k % 2))) continue;                       // davanti al casale niente cipressi
      const x = roadX(z) + sd * 3.4;
      cypress(B, T, x, h(x, z) - 0.2, z + sd * 1.8, 6.5 + 2 * hash(k, sd + 3, 1));
    }
  }
  // cipressi solitari sui crinali e boschetti sulle colline lontane
  for (let i = 0; i < 70; i++) {
    const x = -160 + 320 * hash(i, 1, 21), z = -90 - 340 * hash(i, 2, 21), k = hash(i, 3, 21);
    if (Math.abs(x - roadX(z)) < 6) continue;
    if (k < 0.55) cypress(B, T, x, h(x, z) - 0.3, z, 9 + 4 * hash(i, 4, 21));
    else if (k < 0.8) pine(B, T, x, h(x, z) - 0.2, z, 8 + 3 * hash(i, 5, 21));
    else for (let q = 0; q < 5; q++) olive(B, T, x + 4 * Math.cos(q * 1.3), h(x, z) - 0.2, z + 4 * Math.sin(q * 1.3), 5, i * 7 + q);
  }

  // ---------------------------------------------------------------- vigna a filari sul pendio di sinistra
  for (let r = 0; r < 13; r++) {
    const x = -10.2 - r * 2.3;
    for (let z = -4; z > -52; z -= 1.15) {
      const y = h(x, z), post = Math.abs(z + 4) % 6.9 < 1.15;
      if (post) B.add(placed(new THREE.BoxGeometry(0.08, 1.5, 0.08), x, y + 0.75, z), woodD);
      const s = 0.36 + 0.1 * hash(r, z * 10 | 0, 31);
      B.add(placed(new THREE.IcosahedronGeometry(s, 0), x, y + 1.05, z, { s: [0.75, 1, 1.25] }), (r + Math.floor(z)) % 3 ? leaf : leafL);
      if (hash(r, z * 10 | 0, 32) > 0.6) B.add(placed(new THREE.IcosahedronGeometry(0.11, 0), x + 0.25, y + 0.72, z, { s: [1, 1.5, 1] }), grape);
    }
  }
  // uliveto dietro il casale, un albero da frutto vicino al pozzo
  for (let i = 0; i < 18; i++) { const x = 20 + (i % 6) * 6 + 2 * hash(i, 1, 41), z = -36 - Math.floor(i / 6) * 6.5; olive(B, T, x, h(x, z), z, 4 + hash(i, 2, 41), i); }
  fruitTree(B, T, -3.2, h(-3.2, 3), 3, 3.6, 2); olive(B, T, -6.5, h(-6.5, -6), -6, 4.2, 9);
  // pini a ombrello isolati
  pine(B, T, -16, h(-16, -75), -75, 11); pine(B, T, 24, h(24, -70), -70, 12);

  // ---------------------------------------------------------------- rotoballe nel campo di grano e girasoli
  for (let i = 0; i < 9; i++) {
    const x = -38 + i * 4.6 + 3 * hash(i, 1, 51), z = -70 - 14 * hash(i, 2, 51);
    const bale = placed(new THREE.CylinderGeometry(0.75, 0.75, 1.2, 10), x, h(x, z) + 0.74, z, { rz: Math.PI / 2, ry: hash(i, 3, 51) * 3 });
    B.add(worldUV(bale, 0.6), G.grano);
  }
  for (let i = 0; i < 140; i++) {
    const x = 2.6 + (i % 14) * 0.62 + 0.2 * hash(i, 1, 61), z = 4 - Math.floor(i / 14) * 0.65 + 0.2 * hash(i, 2, 61);
    const y = h(x, z), hh = 1.1 + 0.35 * hash(i, 3, 61);
    B.add(placed(new THREE.CylinderGeometry(0.025, 0.03, hh, 4), x, y + hh / 2, z), leaf);
    B.add(placed(new THREE.IcosahedronGeometry(0.16, 0), x + 0.1, y + hh * 0.55, z, { s: [1, 0.4, 1] }), leafL);
    B.add(placed(new THREE.CylinderGeometry(0.17, 0.17, 0.04, 8), x, y + hh, z + 0.03, { rx: 1.25 }), lemon);
    B.add(placed(new THREE.CylinderGeometry(0.08, 0.08, 0.05, 6), x, y + hh + 0.012, z + 0.045, { rx: 1.25 }), col('#4b2c0f'));
  }

  // ---------------------------------------------------------------- IL CASALE in pietra con colombaia
  const CX = 9.5, CZ = -27, CY = h(CX, CZ);
  const putW = (geo, mat, x, y, z, ry = 0) => { if (ry) geo.rotateY(ry); geo.translate(x, y, z); const m = new THREE.Mesh(worldUV(geo), mat); m.castShadow = m.receiveShadow = true; scene.add(m); return m; };
  const put = (geo, mat, x = 0, y = 0, z = 0, shadow = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = shadow; scene.add(m); return m; };
  const coppi = pixelTexture(16, (x, y) => {
    const c = x % 4, r = y % 6, k = ST.v2 ? 0.5 : 1;
    let v = 0.55 + k * ([0.28, 0.62, 0.78, 0.5][c] - 0.55); if (r === 0) v -= 0.22 * k;
    return ['muro', v + 0.08 * k * (hash(Math.floor(x / 4), Math.floor(y / 6), 21) - 0.5)];
  });
  const roofMat = (rep) => { const t = coppi.clone(); t.needsUpdate = true; t.repeat.set(rep[0], rep[1]); return surf({ map: t }); };
  // tetto a padiglione (4 falde) su un corpo w x d
  const hipRoof = (x, y, z, w, d, hgt, rep = [6, 3]) => {
    const g = new THREE.CylinderGeometry(0.01, 0.72, 1, 4, 1).toNonIndexed(); g.rotateY(Math.PI / 4); g.scale(w * 1.0, hgt, d * 1.0); g.computeVertexNormals();
    put(g, roofMat(rep), x, y + hgt / 2, z);
    put(new THREE.BoxGeometry(w + 0.5, 0.14, d + 0.5), terracottaD, x, y + 0.04, z);
  };
  putW(new THREE.BoxGeometry(11, 6.4, 7), M.pietra_a_vista, CX, CY + 3.2, CZ);                  // corpo principale
  hipRoof(CX, CY + 6.4, CZ, 11.6, 7.6, 2.2);
  putW(new THREE.BoxGeometry(3.4, 9.6, 3.4), M.pietra_a_vista, CX - 3.6, CY + 4.8, CZ - 0.6);   // colombaia (torretta)
  hipRoof(CX - 3.6, CY + 9.6, CZ - 0.6, 4.0, 4.0, 1.4, [3, 2]);
  for (let i = 0; i < 3; i++) put(new THREE.BoxGeometry(0.28, 0.22, 0.05), col('#120a0e'), CX - 4.4 + i * 0.8, CY + 8.6, CZ + 1.13, false);  // buchi dei piccioni
  putW(new THREE.BoxGeometry(4, 3.6, 5), M.intonaco_ocra, CX + 6.9, CY + 1.8, CZ + 0.4);       // annesso intonacato
  hipRoof(CX + 6.9, CY + 3.6, CZ + 0.4, 4.6, 5.6, 1.2, [3, 3]);
  putW(new THREE.BoxGeometry(11.2, 0.5, 0.2), M.travertino, CX, CY + 0.25, CZ + 3.55);          // zoccolo
  // finestre con persiane verdi (due piani), portone ad arco, scala esterna in pietra
  for (const [wx, wy] of [[-2.0, 4.6], [0.6, 4.6], [3.2, 4.6], [0.6, 1.7], [3.2, 1.7]]) windowAt(scene, surf, W_, CX + wx, CY + wy, CZ + 3.52, 0, (wx * 10 + wy) | 0, { w: 1.0, h: 1.45, glowBias: 0.3 });
  windowAt(scene, surf, W_, CX - 3.6, CY + 6.6, CZ + 1.12, 0, 77, { w: 0.8, h: 1.1 });
  windowAt(scene, surf, W_, CX + 6.9, CY + 1.9, CZ + 2.92, 0, 78, { w: 0.9, h: 1.2 });
  put(new THREE.BoxGeometry(1.3, 2.3, 0.08), woodD, CX - 1.7, CY + 1.15, CZ + 3.52);
  put(new THREE.CylinderGeometry(0.65, 0.65, 0.08, 10, 1, false, 0, Math.PI), woodD, CX - 1.7, CY + 2.3, CZ + 3.52).rotation.x = Math.PI / 2;
  for (let s = 0; s < 8; s++) putW(new THREE.BoxGeometry(1.1, 0.36, 0.4 + s * 0.0), M.travertino, CX + 5.0 - s * 0.32, CY + 0.18 + s * 0.36, CZ + 3.9);
  put(new THREE.BoxGeometry(0.55, 1.4, 0.55), M.mattoni, CX + 2.8, CY + 8.0, CZ - 1.5);        // comignolo
  put(new THREE.BoxGeometry(0.75, 0.12, 0.75), terracottaD, CX + 2.8, CY + 8.75, CZ - 1.5);
  // lanterna sul muro (lampada) e lampione di legno sulla strada
  const lampGlass = (x, y, z) => { const m = put(new THREE.CylinderGeometry(0.11, 0.14, 0.28, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d') }), x, y, z, false); m.userData.practical = 'window'; m.userData.dark = '#aba1ac'; return m; };
  lampGlass(CX - 1.7, CY + 3.0, CZ + 3.75); put(new THREE.BoxGeometry(0.06, 0.06, 0.3), iron, CX - 1.7, CY + 3.18, CZ + 3.62, false);
  { const L = new THREE.PointLight(0xffc870, 0, 9, 1.5); L.position.set(CX - 1.7, CY + 2.9, CZ + 4.1); L.userData = { practical: 'lamp', base: 10 }; scene.add(L); }
  { const lx = roadX(-9) - 2.1, lz = -9, ly = h(lx, lz);
    put(new THREE.CylinderGeometry(0.06, 0.08, 4.2, 6), woodD, lx, ly + 2.1, lz); put(new THREE.BoxGeometry(0.7, 0.06, 0.06), woodD, lx + 0.3, ly + 4.1, lz);
    lampGlass(lx + 0.62, ly + 3.9, lz);
    const L = new THREE.PointLight(0xffc870, 0, 12, 1.4); L.position.set(lx + 0.62, ly + 3.7, lz); L.userData = { practical: 'lamp', base: 14 }; scene.add(L); }

  // ---------------------------------------------------------------- pergola di vite con tavolo apparecchiato
  const PX = CX - 0.5, PZ = CZ + 6.2, PY = h(PX, PZ);
  putW(new THREE.BoxGeometry(7.4, 0.12, 4.6), M.cotto, PX, PY + 0.06, PZ);
  for (const [a, b] of [[-3.4, -2.0], [3.4, -2.0], [-3.4, 2.0], [3.4, 2.0], [0, 2.0]]) put(new THREE.BoxGeometry(0.16, 2.7, 0.16), wood, PX + a, PY + 1.35, PZ + b);
  for (const b of [-2.0, 2.0]) put(new THREE.BoxGeometry(7.2, 0.14, 0.14), wood, PX, PY + 2.72, PZ + b);
  for (let a = -3.4; a <= 3.41; a += 0.85) put(new THREE.BoxGeometry(0.1, 0.1, 4.4), wood, PX + a, PY + 2.82, PZ, false);
  for (let i = 0; i < 70; i++) {                                  // foglie di vite sopra la pergola e grappoli che pendono
    const a = -3.5 + 7 * hash(i, 1, 71), b = -2.2 + 4.4 * hash(i, 2, 71);
    B.add(placed(new THREE.IcosahedronGeometry(0.34 + 0.12 * hash(i, 3, 71), 0), PX + a, PY + 2.95 + 0.12 * hash(i, 4, 71), PZ + b, { s: [1, 0.45, 1] }), i % 3 ? leaf : leafL);
    if (i % 5 === 0) B.add(placed(new THREE.IcosahedronGeometry(0.1, 0), PX + a, PY + 2.62, PZ + b, { s: [1, 1.6, 1] }), grape);
  }
  for (const [a, b] of [[-3.4, 2.0], [3.4, 2.0]]) for (let k = 0; k < 6; k++) B.add(placed(new THREE.IcosahedronGeometry(0.18, 0), PX + a + 0.1 * Math.sin(k), PY + 0.4 + k * 0.42, PZ + b + 0.12), k % 2 ? leaf : leafL);
  // lucine appese alla pergola
  for (let i = 0; i <= 14; i++) { const u = i / 14, m = put(new THREE.IcosahedronGeometry(0.045, 0), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d') }), PX - 3.4 + 6.8 * u, PY + 2.6 - 0.3 * Math.sin(Math.PI * u), PZ + 2.0, false); m.userData.practical = 'window'; m.userData.dark = '#d1c9cb'; }
  { const L = new THREE.PointLight(0xffd090, 0, 7, 1.6); L.position.set(PX, PY + 2.3, PZ + 0.5); L.userData = { practical: 'lamp', base: 4 }; scene.add(L); }
  // tavolo lungo con tovaglia a quadretti, fiasco, bicchieri, pane, formaggio, due panche
  const TOPY = PY + 0.78;
  put(new THREE.BoxGeometry(2.6, 0.06, 0.95), wood, PX, TOPY - 0.03, PZ);
  for (const [a, b] of [[-1.15, -0.38], [1.15, -0.38], [-1.15, 0.38], [1.15, 0.38]]) put(new THREE.BoxGeometry(0.08, 0.75, 0.08), woodD, PX + a, PY + 0.38, PZ + b);
  const checks = pixelTexture(16, (x, y) => (((x >> 2) + (y >> 2)) % 2) ? ['pomodoro', 0.62] : ['bianco', 0.92]); checks.repeat.set(5, 2);
  const cloth = put(new THREE.BoxGeometry(2.7, 0.012, 1.05), surf({ map: checks }), PX, TOPY + 0.006, PZ); cloth.userData.noGlow = true;
  for (const sd of [-1, 1]) { const f = put(new THREE.BoxGeometry(2.7, 0.22, 0.01), surf({ map: checks }), PX, TOPY - 0.1, PZ + sd * 0.525); f.userData.noGlow = true; }
  // fiasco di vino impagliato, bicchieri, pane, tagliere col formaggio, ciotola di pomodori
  put(new THREE.SphereGeometry(0.1, 8, 6), col('#ca8c43'), PX - 0.3, TOPY + 0.1, PZ - 0.05);
  put(new THREE.CylinderGeometry(0.025, 0.035, 0.18, 6), col('#25552b'), PX - 0.3, TOPY + 0.27, PZ - 0.05);
  for (const [a, b] of [[-0.85, 0.25], [-0.1, 0.28], [0.55, 0.22], [0.95, -0.25], [-0.6, -0.27]]) {
    put(new THREE.CylinderGeometry(0.03, 0.025, 0.09, 8), col('#b8deef'), PX + a, TOPY + 0.045, PZ + b, false);
    put(new THREE.CylinderGeometry(0.026, 0.026, 0.03, 8), col('#762c41'), PX + a, TOPY + 0.03, PZ + b, false);
  }
  put(new THREE.CapsuleGeometry(0.07, 0.25, 2, 6), col('#d27c50'), PX + 0.3, TOPY + 0.06, PZ - 0.05).rotation.z = Math.PI / 2;
  put(new THREE.BoxGeometry(0.4, 0.03, 0.26), wood, PX + 0.85, TOPY + 0.015, PZ + 0.05);
  put(new THREE.CylinderGeometry(0.1, 0.1, 0.07, 3), col('#f9d180'), PX + 0.85, TOPY + 0.065, PZ + 0.05);
  put(new THREE.CylinderGeometry(0.14, 0.1, 0.07, 10), col('#fff6ec'), PX - 0.85, TOPY + 0.035, PZ - 0.1);
  for (let k = 0; k < 4; k++) put(new THREE.SphereGeometry(0.045, 6, 4), col('#d23424'), PX - 0.85 + 0.05 * Math.cos(k * 1.6), TOPY + 0.09, PZ - 0.1 + 0.05 * Math.sin(k * 1.6), false);
  for (const sd of [-1, 1]) { put(new THREE.BoxGeometry(2.4, 0.06, 0.3), wood, PX, PY + 0.46, PZ + sd * 0.82); for (const a of [-1, 1]) put(new THREE.BoxGeometry(0.06, 0.44, 0.26), woodD, PX + a * 1.05, PY + 0.22, PZ + sd * 0.82); }

  // ---------------------------------------------------------------- pozzo, vasi, panni stesi, motocarro, galline
  { const wx = CX + 4.6, wz = CZ + 6.6, wy = h(wx, wz);
    putW(new THREE.CylinderGeometry(0.75, 0.8, 0.9, 10), M.pietra_a_vista, wx, wy + 0.45, wz);
    put(new THREE.CylinderGeometry(0.62, 0.62, 0.02, 10), col('#122b26'), wx, wy + 0.88, wz, false);
    for (const sd of [-1, 1]) put(new THREE.BoxGeometry(0.1, 1.5, 0.1), iron, wx + sd * 0.7, wy + 1.6, wz);
    const arc = put(new THREE.TorusGeometry(0.7, 0.04, 4, 12, Math.PI), iron, wx, wy + 2.35, wz);
    put(new THREE.CylinderGeometry(0.12, 0.1, 0.2, 6), col('#76504c'), wx, wy + 1.7, wz, false); arc.rotation.y = 0; }
  const pot = (x, z, r, hh, plant) => {
    const y = h(x, z);
    put(new THREE.CylinderGeometry(r, r * 0.78, hh, 10), terracotta, x, y + hh / 2, z);
    put(new THREE.CylinderGeometry(r * 1.06, r * 1.06, hh * 0.12, 10), terracottaD, x, y + hh * 0.95, z);
    if (plant === 'limone') { put(new THREE.CylinderGeometry(0.04, 0.05, 0.8, 6), wood, x, y + hh + 0.4, z); B.add(placed(new THREE.IcosahedronGeometry(0.55, 1), x, y + hh + 1.15, z), leaf);
      for (let i = 0; i < 10; i++) { const a = i * 2.1, b = i * 1.3; B.add(placed(new THREE.SphereGeometry(0.06, 6, 4), x + 0.5 * Math.cos(a) * Math.cos(b), y + hh + 1.15 + 0.42 * Math.sin(b), z + 0.5 * Math.sin(a) * Math.cos(b)), lemon); } }
    else for (let i = 0; i < 10; i++) { const a = i * 2.4, rr = r * 0.7 * Math.sqrt(hash(i, 2, x * 10 | 0));
      B.add(placed(new THREE.IcosahedronGeometry(r * 0.45, 0), x + Math.cos(a) * rr, y + hh + r * 0.35, z + Math.sin(a) * rr), i % 2 ? leaf : leafL);
      if (i % 2) B.add(placed(new THREE.IcosahedronGeometry(r * 0.22, 0), x + Math.cos(a) * rr * 1.1, y + hh + r * 0.75, z + Math.sin(a) * rr * 1.1), flowerR); }
  };
  pot(PX - 3.9, PZ + 2.3, 0.35, 0.55, 'limone'); pot(PX + 3.9, PZ + 2.3, 0.35, 0.55, 'limone');
  pot(CX - 4.6, CZ + 4.0, 0.25, 0.35, 'geranio'); pot(CX + 1.0, CZ + 4.0, 0.22, 0.3, 'geranio'); pot(CX + 4.4, CZ + 4.3, 0.2, 0.3, 'geranio');
  // filo dei panni tra la colombaia e un palo
  const clothes = [];
  { const ax = CX + 8.6, az = CZ + 4.2, ay = h(ax, az);
    put(new THREE.CylinderGeometry(0.05, 0.05, 2.4, 5), woodD, ax, ay + 1.2, az); put(new THREE.CylinderGeometry(0.05, 0.05, 2.4, 5), woodD, ax + 4.5, ay + 1.2, az - 0.4);
    const cols = ['#fff6ec', '#4994c6', '#e99a9d', '#fff6ec', '#f4d13c', '#d23424'];
    for (let k = 0; k < 6; k++) { const c = put(new THREE.PlaneGeometry(0.55, 0.75, 1, 3), surf({ color: new THREE.Color(cols[k]), side: THREE.DoubleSide }), ax + 0.5 + k * 0.68, ay + 1.95, az - 0.06 * k, false);
      c.geometry.translate(0, -0.37, 0); c.position.y += 0.37; clothes.push([c, k]); }
    put(new THREE.CylinderGeometry(0.008, 0.008, 4.52, 3), iron, ax + 2.25, ay + 2.33, az - 0.2, false).rotation.z = Math.PI / 2; }
  // motocarro verde (tre ruote, cassone di legno con casse di uva)
  { const g = new THREE.Group(); const mx = CX - 6.5, mz = CZ + 6.4; g.position.set(mx, h(mx, mz), mz); g.rotation.y = 0.5; scene.add(g);
    const green = col('#419c95'), tyre = col('#120a0e');
    const add = (geo, m, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
    add(new THREE.BoxGeometry(1.2, 1.15, 1.0), green, 0, 0.95, 1.0);
    add(new THREE.BoxGeometry(1.0, 0.45, 0.05), col('#b8deef'), 0, 1.25, 1.51);
    add(new THREE.BoxGeometry(1.3, 0.12, 1.8), woodD, 0, 0.55, -0.4); for (const sd of [-1, 1]) add(new THREE.BoxGeometry(0.06, 0.4, 1.8), wood, sd * 0.62, 0.8, -0.4);
    add(new THREE.BoxGeometry(1.3, 0.4, 0.06), wood, 0, 0.8, -1.3);
    for (let k = 0; k < 3; k++) { add(new THREE.BoxGeometry(0.5, 0.3, 0.4), wood, -0.3 + (k % 2) * 0.6, 0.8 + (k > 1 ? 0.3 : 0), -0.6 + (k > 1 ? 0.2 : 0));
      add(new THREE.IcosahedronGeometry(0.2, 0), grape, -0.3 + (k % 2) * 0.6, 1.0 + (k > 1 ? 0.3 : 0), -0.6 + (k > 1 ? 0.2 : 0)); }
    for (const [x, z] of [[0, 1.45], [-0.6, -0.9], [0.6, -0.9]]) add(new THREE.CylinderGeometry(0.24, 0.24, 0.16, 10), tyre, x, 0.24, z).rotation.z = Math.PI / 2;
    add(new THREE.SphereGeometry(0.08, 6, 4), col('#fceb7d'), 0, 0.75, 1.52); }
  // galline che beccano nell'aia
  const hens = [];
  for (let i = 0; i < 6; i++) {
    const g = new THREE.Group(), x = CX - 3 + 2.2 * Math.cos(i * 2.1), z = CZ + 8.8 + 1.2 * Math.sin(i * 1.7); g.position.set(x, h(x, z), z); g.rotation.y = i * 1.3; scene.add(g);
    const body = new THREE.Mesh(new THREE.SphereGeometry(0.17, 6, 4), col(i % 3 ? '#fff6ec' : '#d27c50')); body.scale.set(1, 0.85, 1.3); body.position.y = 0.26; g.add(body);
    const head = new THREE.Group(); head.position.set(0, 0.38, 0.17); g.add(head);
    head.add(new THREE.Mesh(new THREE.SphereGeometry(0.075, 6, 4), body.material));
    const comb = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.06, 0.08), col('#d23424')); comb.position.y = 0.07; head.add(comb);
    const beak = new THREE.Mesh(new THREE.ConeGeometry(0.025, 0.06, 4), col('#f4d13c')); beak.rotation.x = Math.PI / 2; beak.position.z = 0.08; head.add(beak);
    for (const sd of [-1, 1]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.14, 0.02), col('#dca024')); l.position.set(sd * 0.06, 0.07, 0); g.add(l); }
    g.traverse(o => { if (o.isMesh) o.castShadow = true; });
    hens.push([head, hash(i, 1, 81)]);
  }
  // muretto a secco tra il prato e l'aia
  for (let i = 0; i < 18; i++) { const x = 1.8 + i * 0.75, z = -12.4 + 0.1 * Math.sin(i); B.add(worldUV(placed(new THREE.BoxGeometry(0.72, 0.5 + 0.1 * hash(i, 1, 91), 0.5), x, h(x, z) + 0.25, z, { ry: 0.05 * (hash(i, 2, 91) - 0.5) })), M.pietra_a_vista); }

  // ---------------------------------------------------------------- il borgo sulla collina (sfondo)
  const BX = -34, BZ = -250, BY = h(BX, BZ);
  const walls = ['pietra_a_vista', 'intonaco_ocra', 'travertino', 'mattoni', 'tufo'];
  const winDots = [];
  for (let i = 0; i < 30; i++) {
    const a = i * 2.39, r = 4 + 18 * Math.sqrt(hash(i, 1, 101)), x = BX + r * Math.cos(a), z = BZ + r * 0.55 * Math.sin(a);
    const w = 4 + 3 * hash(i, 2, 101), d = 4 + 3 * hash(i, 3, 101), hh = 5 + 6 * hash(i, 4, 101) + (22 - r) * 0.35;
    const y = BY + 0.4 * (22 - r) - 3;
    putW(new THREE.BoxGeometry(w, hh, d), M[walls[i % walls.length]], x, y + hh / 2, z);
    hipRoof(x, y + hh, z, w + 0.2, d + 0.2, 1.2, [3, 2]);
    for (let k = 0; k < 3; k++) { const m = put(new THREE.PlaneGeometry(0.8, 1.1), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d') }), x - w * 0.3 + k * w * 0.3, y + hh * (0.35 + 0.25 * (k % 2)), z + d / 2 + 0.03, false);
      m.userData.practical = 'window'; m.userData.bias = 0.3; m.userData.dark = '#3e171e'; winDots.push(m); }
  }
  for (let k = 0; k < 5; k++) { putW(new THREE.BoxGeometry(5, 4.5, 5), k % 2 ? M.mattoni : M.pietra_a_vista, BX + 3, BY + 9 + k * 4.5 + 2.25, BZ + 2);   // torre
    if (k > 0) put(new THREE.BoxGeometry(0.8, 1.8, 0.1), col('#3e171e'), BX + 3, BY + 9 + k * 4.5 + 2.25, BZ + 4.56, false); }
  for (let k = 0; k < 4; k++) put(new THREE.BoxGeometry(0.9, 1.0, 5.6), M.pietra_a_vista, BX + 3 - 1.8 + k * 1.2, BY + 32.0, BZ + 2);                 // merli
  putW(new THREE.BoxGeometry(12, 9, 7), M.travertino, BX - 9, BY + 9, BZ + 4);                                                                  // chiesa
  { const g = new THREE.CylinderGeometry(0.01, 6.0, 3, 4, 1).toNonIndexed(); g.rotateY(Math.PI / 4); g.scale(1.1, 1, 0.75); g.computeVertexNormals(); put(g, roofMat([4, 2]), BX - 9, BY + 15, BZ + 4); }
  put(new THREE.CircleGeometry(1.2, 12), col('#3e171e'), BX - 9, BY + 10.5, BZ + 7.55, false);
  for (let k = 0; k < 5; k++) putW(new THREE.BoxGeometry(3.4, 4, 3.4), M.travertino, BX - 15.5, BY + 4.5 + k * 4 + 2, BZ + 3);                     // campanile
  put(new THREE.ConeGeometry(2.6, 4, 4), terracottaD, BX - 15.5, BY + 26.5, BZ + 3).rotation.y = Math.PI / 4;
  putW(new THREE.BoxGeometry(50, 4, 3), M.pietra_a_vista, BX, BY + 2, BZ + 14);                                                                // mura

  // ---------------------------------------------------------------- vita: contadino, fumo, uccelli, lupo
  const farmer = walker(5, 1); scene.add(farmer);
  const hat = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.24, 0.06, 8), col('#eaa65a')); hat.position.y = 1.86; farmer.add(hat);
  const smoke = [];
  for (let i = 0; i < 7; i++) { const s = put(new THREE.IcosahedronGeometry(0.2, 0), col('#d1c9cb'), 0, 0, 0, false); smoke.push(s); }
  const flock = birds(scene, col('#3e171e'), 7, { cx: -10, cy: 22, cz: -60, r: 14, P, seed: 4, size: 0.5 });

  let mw = null;
  if (spec.wolf) {
    mw = createWolfSDF({ outfit: spec.wolf === true ? 'base' : spec.wolf });
    const wz = 1.5, wx = roadX(wz) - 0.1; mw.root.scale.setScalar(1.0); mw.root.position.set(wx, h(wx, wz) + 0.02, wz); mw.root.rotation.y = 0.12; scene.add(mw.root);
    mw.root.traverse(o => { if (o.isMesh) o.userData.noGlow = true; });
  }

  B.build(scene);

  // ---------------------------------------------------------------- camera e animazioni (periodiche in P secondi)
  const shots = (spec.shots || SHOTS).map(s => Object.assign({}, s));
  const leaves = [];
  scene.updateMatrixWorld(true);
  function update(t, tau) {
    aim(camera, shots[Math.min(shots.length - 1, Math.max(0, Math.floor(t)))]);
    const w = 2 * Math.PI / P;
    // contadino: va e viene sulla strada (andata e ritorno in P secondi)
    { const u = 0.5 - 0.5 * Math.cos(w * tau), z = -16 - 14 * u, back = Math.sin(w * tau) < 0;
      farmer.position.set(roadX(z) - 0.7, h(roadX(z) - 0.7, z), z); farmer.rotation.y = back ? 0 : Math.PI; farmer.userData.animate(tau * 1.5); }
    // fumo dal comignolo: sbuffi che salgono e si allargano, ciclo esatto
    smoke.forEach((s, i) => { const k = ((tau / P) * 2 + i / smoke.length) % 1;
      s.position.set(CX + 2.8 + 1.6 * k + 0.2 * Math.sin(i * 3 + w * tau * 2), CY + 9.0 + 4.5 * k, CZ - 1.5 - 0.6 * k); s.scale.setScalar(0.5 + 1.6 * k); s.visible = k < 0.92; });
    flock(tau);
    clothes.forEach(([c, k]) => { c.rotation.x = 0.12 * Math.sin(w * 2 * tau + k * 0.9); });
    hens.forEach(([hd, ph]) => { const s = Math.sin(w * 4 * tau + ph * 6.28); hd.rotation.x = s > 0.6 ? 0.9 : 0; });
    if (mw) standWolf(mw, { wave: spec.wolfWave === false ? 0 : 1 });
  }
  const anchors = { wolf: new THREE.Vector3(roadX(1.5), 1.4, 1.5), farm: new THREE.Vector3(CX, CY + 8, CZ), borgo: new THREE.Vector3(BX + 3, BY + 31, BZ + 2) };
  return { scene, camera, anchors, paletteAdd: spec.wolf ? WOLF_COLORS : undefined,
    post: { fogColor: [0.72, 0.87, 0.94], fogNear: 60, fogFar: 420, fogSteps: 4, fogMax: 0.5, sat: 1.1, ditherBias: 0.55 }, update };
}
