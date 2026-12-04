// IL PORTICCIOLO LIGURE (paesaggio per le prove di luce, stile v2). Unità in metri, y in alto, il mare verso -z.
// Primo piano: banchina in pietra con bitte, cime arrotolate, reti, casse del pesce, nasse, panchina, lampioni,
// tavolini del bar con ombrelloni a strisce, vasi di gerani, uno scooter, un gatto, un gabbiano sulla bitta.
// Piano medio: il bacino del porto con i gozzi colorati che dondolano, il molo con i pescatori e il faro a strisce.
// Sfondo: il borgo di case alte e colorate (persiane verdi, tetti di ardesia, panni stesi) arrampicato sullo scoglio,
// la chiesa col campanile in cima, le fasce coltivate a vigna sulla collina, gli scogli e il mare aperto all'orizzonte.
// Cielo e luce: dalla libreria (stile v2, scheda luce del cielo). Animazioni periodiche in P secondi (loop).
// spec.wolf = true: il lupo in piedi sulla banchina. spec.shots = [{eye, target, mm}] (uno per secondo).
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from '../lib/pixel.js';
import { matTex, waterTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { createWolfSDF, WOLF_COLORS } from '../lib/wolfsdf.js';
import { walker } from '../lib/people.js';
import { Batch, placed, worldUV, cypress, pine, olive, terrain, windowAt, birds, aim, standWolf } from '../lib/landscape.js';

const SHOTS = [
  { eye: [0.4, 2.7, 13], target: [-1.5, 6.5, -60], mm: 24 },       // largo: banchina, lupo, gozzi, borgo, faro
  { eye: [1.7, 1.55, 11.6], target: [-3.6, 3.3, -3.0], mm: 35 },       // mezza figura col porto dietro
];
const SEA = -1.0;

export async function create(spec, { W, H }) {
  const ST = styleOf(spec), P = spec.loop_period || 8;
  const surf = (o) => ST.surf(o);
  const col = (hex) => surf({ color: new THREE.Color(hex) });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 2000);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.2));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.2);
  sun.position.set(-40, 60, 20); sun.target.position.set(-2, 0, -22); scene.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0006;
  Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 260 });
  scene.add(sun);

  // ---------------------------------------------------------------- materiali
  const tex = async (n, s = ST.soft, o = {}) => surf({ map: await matTex(n, [1, 1], { soft: s }), ...o });
  const M = {};
  for (const n of ['lastricato', 'travertino', 'pietra_a_vista', 'intonaco_bianco', 'intonaco_rosa', 'intonaco_giallo', 'intonaco_ocra', 'cotto', 'sampietrini', 'tufo']) M[n] = await tex(n);
  // intonaci liguri: l'intonaco bianco della libreria "tinto" (rosa, rosso pompeiano, giallo, pesca, verde salvia, azzurro)
  const TINTS = ['#e99a9d', '#d0584c', '#f4d13c', '#ecac7e', '#eaa65a', '#c78577', '#b0d860', '#7bbbdc', '#f9d180', '#d27c50'];
  const plaster = await matTex('intonaco_bianco', [1, 1], { soft: ST.soft });
  const tinted = TINTS.map(h => surf({ map: plaster, color: new THREE.Color(h).lerp(new THREE.Color('#ffffff'), 0.12) }));
  const W_ = {};
  for (const n of ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana', 'persiana_chiusa']) W_[n] = await matTex(n, [1, 1], { group: 'windows', soft: ST.soft * 0.5 });
  const mare = await waterTex('mare', [1, 1], 1.25);
  const seaMat = surf({ map: mare.tex }); seaMat.map.repeat.set(1, 1);
  const calm = ST.v2 ? 0.55 : 1;
  const ptex = (fn, ramp, size = 16) => surf({ map: pixelTexture(size, (x, y) => [ramp, 0.5 + calm * (fn(x, y) - 0.5)]) });
  const G = {
    roccia: ptex((x, y) => 0.45 + 0.3 * (hash(x >> 1, y >> 1, 1) - 0.5) + ((x + 2 * y) % 9 === 0 ? -0.2 : 0), 'roccia'),
    fascia: ptex((x, y) => 0.5 + 0.25 * (hash(x >> 1, y >> 1, 2) - 0.5) + ((y % 4) === 0 ? -0.15 : 0), 'prato'),
    macchia: ptex((x, y) => 0.32 + 0.2 * (hash(x >> 1, y >> 1, 3) - 0.5), 'prato'),
    muretto: ptex((x, y) => 0.55 + 0.3 * (hash(x >> 1, y, 4) - 0.5), 'pietra'),
  };
  const slate = ptex((x, y) => 0.42 + ((y % 4) === 0 ? -0.18 : 0.06) + 0.12 * (hash(x >> 2, y >> 2, 5) - 0.5), 'grigi');
  const T = { cyp: [col('#14281c'), col('#25552b')], pine: [col('#25552b'), col('#367331')], olive: [col('#6e8c30'), col('#78a860')], trunk: col('#4e2218'), fruit: col('#f4d13c') };
  const iron = col('#202755'), wood = col('#8e4a28'), woodD = col('#4e2218'), terracotta = col('#ae5835'), terracottaD = col('#833d26');
  const leaf = col('#367331'), leafL = col('#4c923e'), flowerR = col('#d23424'), white = col('#fff6ec'), rope = col('#d0af90');
  const B = new Batch();
  const put = (geo, mat, x = 0, y = 0, z = 0, shadow = true, parent = scene) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = shadow; parent.add(m); return m; };
  const putW = (geo, mat, x, y, z, ry = 0) => { if (ry) geo.rotateY(ry); geo.translate(x, y, z); const m = new THREE.Mesh(worldUV(geo), mat); m.castShadow = m.receiveShadow = true; scene.add(m); return m; };

  // ---------------------------------------------------------------- mare e banchina
  const sea = put(new THREE.PlaneGeometry(1400, 1400), seaMat, 0, SEA, -600, false); sea.rotation.x = -Math.PI / 2; sea.receiveShadow = true;
  sea.geometry.attributes.uv.array.forEach((v, i, a) => { a[i] = v * 700; });
  putW(new THREE.BoxGeometry(44, 2.0, 16), M.lastricato, -2, -1.0, 8);                   // la banchina (top a y = 0)
  putW(new THREE.BoxGeometry(44, 0.3, 0.7), M.travertino, -2, 0.0, 0.25);                // cordolo in pietra sul bordo
  for (let i = 0; i < 12; i++) B.add(placed(new THREE.BoxGeometry(0.8, 0.12, 0.06), -12 + i * 2.2, SEA + 0.35 + 0.1 * (i % 2), -0.12), col('#1a556a'));   // alghe sul muro
  // bitte, cime arrotolate, anelli
  const bitta = (x, z) => { put(new THREE.CylinderGeometry(0.16, 0.2, 0.55, 8), iron, x, 0.42, z); put(new THREE.SphereGeometry(0.2, 8, 4, 0, Math.PI * 2, 0, Math.PI / 2), iron, x, 0.68, z); };
  for (const x of [-9, -3.2, 2.6, 8]) bitta(x, 0.8);
  const coil = (x, z, r = 0.32) => { for (let k = 0; k < 3; k++) { const t = put(new THREE.TorusGeometry(r - k * 0.08, 0.04, 4, 14), rope, x, 0.05 + k * 0.07, z, false); t.rotation.x = Math.PI / 2; } };
  coil(-2.4, 1.5); coil(3.4, 1.4, 0.26); coil(-8.2, 1.9);
  // reti da pesca ammucchiate con galleggianti, casse del pesce, nasse
  for (let k = 0; k < 7; k++) B.add(placed(new THREE.IcosahedronGeometry(0.42 + 0.1 * hash(k, 1, 3), 0), -5.4 + 0.45 * k, 0.18, 2.6 + 0.3 * Math.sin(k), { s: [1.2, 0.45, 1] }), k % 2 ? col('#26797d') : col('#419c95'));
  for (let k = 0; k < 6; k++) B.add(placed(new THREE.SphereGeometry(0.07, 6, 4), -5.5 + 0.55 * k, 0.4, 2.4 + 0.25 * Math.cos(k)), col('#e95631'));
  for (const [x, z, y] of [[1.6, 2.4, 0], [2.3, 2.5, 0], [1.95, 2.45, 0.32], [2.6, 3.3, 0]]) {
    put(new THREE.BoxGeometry(0.65, 0.3, 0.45), wood, x, y + 0.15, z);
    for (let q = 0; q < 3; q++) put(new THREE.BoxGeometry(0.2, 0.05, 0.08), col('#d1c9cb'), x - 0.18 + q * 0.18, y + 0.31, z, false);
  }
  for (const [x, z] of [[6.6, 2.0], [7.2, 2.3]]) { const n = put(new THREE.CylinderGeometry(0.3, 0.3, 0.6, 8, 1, true), surf({ color: new THREE.Color('#d0af90'), wireframe: false, side: THREE.DoubleSide }), x, 0.3, z); n.rotation.z = Math.PI / 2; }
  // panchina, lampioni, vasi di gerani, bar con tavolini e ombrelloni
  const lampMat = () => new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d') });
  const lamp = (x, z) => {
    put(new THREE.CylinderGeometry(0.07, 0.11, 3.6, 6), iron, x, 1.8, z); put(new THREE.CylinderGeometry(0.16, 0.16, 0.3, 6), iron, x, 0.15, z);
    const g = put(new THREE.CylinderGeometry(0.14, 0.2, 0.4, 6), lampMat(), x, 3.8, z, false); g.userData.practical = 'window'; g.userData.dark = '#aba1ac';
    put(new THREE.ConeGeometry(0.28, 0.22, 6), iron, x, 4.1, z);
    const L = new THREE.PointLight(0xffc870, 0, 14, 1.4); L.position.set(x, 3.6, z); L.userData = { practical: 'lamp', base: 16 }; scene.add(L);
  };
  lamp(-6.2, 4.6); lamp(4.2, 4.8);
  put(new THREE.BoxGeometry(1.8, 0.08, 0.45), wood, 4.6, 0.46, 3.0); put(new THREE.BoxGeometry(1.8, 0.4, 0.06), wood, 4.6, 0.75, 3.25);
  for (const s of [-0.75, 0.75]) put(new THREE.BoxGeometry(0.08, 0.46, 0.45), iron, 4.6 + s, 0.23, 3.05);
  const pot = (x, z, r, hh) => {
    put(new THREE.CylinderGeometry(r, r * 0.78, hh, 10), terracotta, x, hh / 2, z); put(new THREE.CylinderGeometry(r * 1.06, r * 1.06, hh * 0.12, 10), terracottaD, x, hh * 0.95, z);
    for (let i = 0; i < 10; i++) { const a = i * 2.4, rr = r * 0.7 * Math.sqrt(hash(i, 2, x * 10 | 0));
      B.add(placed(new THREE.IcosahedronGeometry(r * 0.45, 0), x + Math.cos(a) * rr, hh + r * 0.35, z + Math.sin(a) * rr), i % 2 ? leaf : leafL);
      if (i % 2) B.add(placed(new THREE.IcosahedronGeometry(r * 0.22, 0), x + Math.cos(a) * rr * 1.1, hh + r * 0.75, z + Math.sin(a) * rr * 1.1), flowerR); }
  };
  pot(-1.0, 5.2, 0.3, 0.45); pot(2.9, 5.3, 0.26, 0.4);
  const stripes = (a, b) => { const t = pixelTexture(16, (x) => (x >> 2) % 2 ? [a, 0.7] : ['bianco', 0.95]); return surf({ map: t, side: THREE.DoubleSide }); };
  const umbrellas = [stripes('pomodoro'), stripes('azzurro'), stripes('pomodoro')];
  for (const [i, [x, z]] of [[-12.5, 5.5], [-9.6, 7.2], [-13.2, 9.0]].entries()) {
    put(new THREE.CylinderGeometry(0.4, 0.4, 0.04, 12), white, x, 0.74, z); put(new THREE.CylinderGeometry(0.04, 0.04, 0.72, 5), iron, x, 0.37, z);
    put(new THREE.CylinderGeometry(0.03, 0.03, 2.4, 5), white, x, 1.2, z, false);
    put(new THREE.ConeGeometry(1.4, 0.55, 8, 1, true), umbrellas[i], x, 2.5, z);
    for (const a of [0.4, 2.6, 4.4]) { const cx = x + 0.6 * Math.cos(a), cz = z + 0.6 * Math.sin(a);
      put(new THREE.BoxGeometry(0.36, 0.04, 0.36), col('#336ba3'), cx, 0.45, cz); for (const q of [-1, 1]) put(new THREE.BoxGeometry(0.03, 0.45, 0.03), iron, cx + q * 0.15, 0.22, cz + q * 0.15, false);
      put(new THREE.BoxGeometry(0.36, 0.4, 0.04), col('#336ba3'), cx + 0.18 * Math.cos(a), 0.65, cz + 0.18 * Math.sin(a), false).rotation.y = -a + Math.PI / 2; }
    put(new THREE.CylinderGeometry(0.03, 0.03, 0.12, 6), col('#b8deef'), x + 0.1, 0.82, z, false);
  }
  // facciata del bar a sinistra (piano terra con insegna senza scritte, tenda, vetrina)
  putW(new THREE.BoxGeometry(0.6, 7, 12), tinted[3], -16.3, 3.5, 7);
  put(new THREE.PlaneGeometry(4, 2.2), col('#122b26'), -15.99, 1.4, 6.5).rotation.y = Math.PI / 2;
  { const g = put(new THREE.PlaneGeometry(4.4, 1.2), stripes('persiana'), -15.3, 2.95, 6.5); g.rotation.set(-0.6, Math.PI / 2, 0, 'YXZ'); }
  for (const z of [3.2, 10.0]) windowAt(scene, surf, W_, -15.99, 4.8, z, Math.PI / 2, (z * 7) | 0, { w: 1.0, h: 1.5 });
  for (const z of [4.0, 9.0]) { const w = put(new THREE.PlaneGeometry(1.5, 1.0), lampMat(), -15.97, 1.4, z, false); w.rotation.y = Math.PI / 2; w.userData.practical = 'window'; w.userData.bias = 0.5; w.userData.dark = '#26797d'; }
  for (let i = 0; i <= 12; i++) { const u = i / 12, m = put(new THREE.IcosahedronGeometry(0.045, 0), lampMat(), -15.9 + 6 * u, 3.4 - 0.5 * Math.sin(Math.PI * u), 4.0 + 3.0 * u, false); m.userData.practical = 'window'; m.userData.dark = '#d1c9cb'; }
  // scooter generico anni '60 (nessun marchio), color menta
  { const g = new THREE.Group(); g.position.set(-7.4, 0, 6.6); g.rotation.y = -0.9; scene.add(g);
    const mint = col('#76c1ae'), tyre = col('#120a0e');
    const add = (geo, m, x, y, z) => put(geo, m, x, y, z, true, g);
    add(new THREE.CapsuleGeometry(0.28, 0.5, 2, 8), mint, 0, 0.5, -0.25).rotation.x = Math.PI / 2;
    add(new THREE.BoxGeometry(0.3, 0.1, 0.55), col('#4b2c0f'), 0, 0.82, -0.3);
    add(new THREE.BoxGeometry(0.34, 0.75, 0.12), mint, 0, 0.62, 0.42).rotation.x = -0.25;
    add(new THREE.BoxGeometry(0.6, 0.05, 0.05), iron, 0, 1.08, 0.5);
    add(new THREE.SphereGeometry(0.08, 6, 4), lampMat(), 0, 0.95, 0.55);
    for (const z of [-0.55, 0.55]) add(new THREE.CylinderGeometry(0.18, 0.18, 0.1, 10), tyre, 0, 0.18, z).rotation.z = Math.PI / 2; }
  // gatto acciambellato sul bordo e gabbiano sulla bitta
  put(new THREE.SphereGeometry(0.2, 6, 4), col('#ee8049'), -4.4, 0.3, 0.7).scale.set(1.3, 0.6, 1);
  put(new THREE.SphereGeometry(0.1, 6, 4), col('#ee8049'), -4.15, 0.42, 0.75);
  for (const s of [-1, 1]) put(new THREE.ConeGeometry(0.04, 0.08, 3), col('#ee8049'), -4.15 + s * 0.05, 0.53, 0.75, false);
  const gull = new THREE.Group(); gull.position.set(2.6, 0.92, 0.8); scene.add(gull);
  put(new THREE.SphereGeometry(0.12, 6, 4), white, 0, 0.1, 0, true, gull).scale.set(0.8, 0.8, 1.5);
  put(new THREE.BoxGeometry(0.2, 0.06, 0.32), col('#aba1ac'), 0, 0.15, -0.04, true, gull);
  const gHead = put(new THREE.SphereGeometry(0.07, 6, 4), white, 0, 0.22, 0.15, true, gull);
  put(new THREE.ConeGeometry(0.02, 0.08, 4), col('#f4d13c'), 0, 0.21, 0.24, false, gull).rotation.x = Math.PI / 2;

  // ---------------------------------------------------------------- i gozzi colorati nel bacino
  const boats = [];
  const gozzo = (x, z, ry, len, c1, c2) => {
    const g = new THREE.Group(); g.position.set(x, SEA, z); g.rotation.y = ry; scene.add(g);
    const hull = new THREE.BoxGeometry(len * 0.34, len * 0.16, len, 2, 2, 8), p = hull.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const zz = p.getZ(i) / (len / 2), y = p.getY(i), bot = y < 0;
      const taper = Math.pow(1 - Math.min(1, Math.abs(zz)) ** 2, 0.6);
      p.setX(i, p.getX(i) * Math.max(0.05, taper) * (bot ? 0.55 : 1));
      p.setY(i, y + (bot ? 0 : len * 0.05 * zz * zz) + (bot ? len * 0.03 * zz * zz : 0));
    }
    hull.computeVertexNormals();
    const hm = new THREE.Mesh(hull, c1); hm.position.y = 0.12; hm.castShadow = hm.receiveShadow = true; g.add(hm);
    const band = new THREE.Mesh(hull.clone(), c2); band.scale.set(1.04, 0.25, 1.01); band.position.y = 0.12 + len * 0.06; g.add(band);
    put(new THREE.BoxGeometry(len * 0.26, 0.04, len * 0.7), wood, 0, 0.22 + len * 0.02, 0, true, g);
    put(new THREE.BoxGeometry(len * 0.3, 0.06, 0.18), wood, 0, 0.3 + len * 0.03, len * 0.1, true, g);
    put(new THREE.BoxGeometry(0.06, 0.06, len * 0.5), woodD, len * 0.12, 0.34 + len * 0.03, -len * 0.05, false, g);
    if (hash(x, z, 1) > 0.5) { put(new THREE.BoxGeometry(0.06, 1.2, 0.06), woodD, 0, 0.9, len * 0.3, true, g); }
    boats.push([g, hash(x, z, 2) * 6.28]);
    return g;
  };
  const hullCols = [['#d0584c', '#fff6ec'], ['#76c1ae', '#fff6ec'], ['#336ba3', '#fff6ec'], ['#fff6ec', '#d23424'], ['#d23424', '#fff6ec'], ['#4c923e', '#f4d13c'], ['#f4d13c', '#336ba3'], ['#fff6ec', '#336ba3'], ['#4994c6', '#fff6ec'], ['#e95631', '#202755']];
  [[-6.5, -4.5, 0.3, 5.0], [-1.0, -6.5, -0.2, 5.6], [4.5, -5.0, 0.5, 4.6], [-9.5, -11, 1.2, 5.2], [-3.5, -14, 0.1, 6.0], [2.5, -16, -0.4, 5.0], [-12, -19, 0.6, 4.8], [-6, -26, 1.4, 5.4], [1, -30, -0.8, 5.2], [-15, -33, 0.3, 4.6]]
    .forEach(([x, z, ry, l], i) => gozzo(x, z, ry, l, col(hullCols[i][0]), col(hullCols[i][1])));
  // boe
  for (let i = 0; i < 6; i++) { const b = put(new THREE.SphereGeometry(0.22, 6, 4), col(i % 2 ? '#e95631' : '#fff6ec'), -12 + i * 4.6, SEA + 0.05, -9 - 6 * hash(i, 1, 4), false); boats.push([b, i * 1.1, true]); }

  // ---------------------------------------------------------------- il molo e il faro (a destra)
  putW(new THREE.BoxGeometry(4, 2.2, 36), M.travertino, 8.5, -0.9, -14);
  putW(new THREE.BoxGeometry(1.2, 0.9, 36), M.pietra_a_vista, 10.1, 0.45, -14);           // parapetto lato mare
  for (let i = 0; i < 40; i++) B.add(placed(new THREE.DodecahedronGeometry(0.9 + 0.7 * hash(i, 1, 5), 0), 11.6 + 1.5 * hash(i, 2, 5), SEA + 0.1, 3 - i * 1.05, { ry: i }), G.roccia);   // scogliera
  for (const z of [-6, -18]) bitta(6.9, z);
  const FX = 8.5, FZ = -31.5;
  putW(new THREE.CylinderGeometry(2.4, 2.6, 1.4, 10), M.travertino, FX, 0.5, FZ);
  for (let k = 0; k < 6; k++) put(new THREE.CylinderGeometry(1.0 - k * 0.05, 1.05 - k * 0.05, 1.4, 10), k % 2 ? white : col('#d23424'), FX, 1.9 + k * 1.4, FZ);
  put(new THREE.CylinderGeometry(1.15, 1.15, 0.12, 10), iron, FX, 9.66, FZ);
  for (let k = 0; k < 10; k++) put(new THREE.BoxGeometry(0.04, 0.5, 0.04), iron, FX + 1.1 * Math.cos(k * 0.628), 9.95, FZ + 1.1 * Math.sin(k * 0.628), false);
  const fl = put(new THREE.CylinderGeometry(0.55, 0.55, 0.9, 8), lampMat(), FX, 10.17, FZ, false); fl.userData.practical = 'window'; fl.userData.dark = '#b8deef';
  put(new THREE.ConeGeometry(0.8, 0.8, 8), col('#d23424'), FX, 11.0, FZ);
  { const L = new THREE.PointLight(0xfff0c0, 0, 30, 1.2); L.position.set(FX, 10.1, FZ + 1.2); L.userData = { practical: 'lamp', base: 30 }; scene.add(L); }

  // ---------------------------------------------------------------- lo scoglio, il borgo colorato, la chiesa
  // terreno della collina: sale dal mare verso -z; fasce (terrazze) a gradini dove coltivano la vite
  const hill = (x, z) => {
    const d = Math.max(0, -z - 42);
    const up = d * 0.62 * (0.75 + 0.25 * Math.sin(x * 0.05 + 1.2));
    let y = SEA - 2 + Math.min(1, d / 6) * 3.0 + Math.min(up, 30 + up * 0.18) + 4 * Math.sin(x * 0.08 + z * 0.05) * Math.min(1, d / 40);
    y -= Math.max(0, x + 1) * 1.3;                        // a destra lo scoglio scende verso il mare aperto
    return y;
  };
  const step = hill;
  terrain(scene, { x0: -90, x1: 60, z0: -40, z1: -260, nx: 75, nz: 117, h: step, mats: G, tile: 2.0,
    pick: (x, z, y, n) => y < SEA + 2.5 || n < 0.62 ? 'roccia' : y > 24 && x < -4 ? 'fascia' : hash(Math.floor(x / 5), Math.floor(z / 5), 12) > 0.8 ? 'roccia' : 'macchia' });
  // macchia mediterranea sullo scoglio a destra del borgo: cespugli, pini marittimi, agavi, massi
  for (let i = 0; i < 90; i++) {
    const x = -2 + 12 * hash(i, 1, 13), z = -44 - 40 * hash(i, 2, 13), y = hill(x, z);
    if (y < SEA + 1.5) continue;
    const k = hash(i, 3, 13);
    if (k < 0.55) B.add(placed(new THREE.IcosahedronGeometry(0.9 + 0.9 * hash(i, 4, 13), 0), x, y + 0.3, z, { s: [1.3, 0.7, 1.1] }), k < 0.3 ? leaf : col('#25552b'));
    else if (k < 0.7) pine(B, T, x, y - 0.3, z, 7 + 3 * hash(i, 5, 13));
    else if (k < 0.85) for (let q = 0; q < 6; q++) B.add(placed(new THREE.ConeGeometry(0.12, 1.1, 3), x + 0.2 * Math.cos(q), y + 0.4, z + 0.2 * Math.sin(q), { rz: 0.5 * Math.cos(q * 1.7), rx: 0.5 * Math.sin(q * 1.7) }), col('#78a860'));
    else B.add(placed(new THREE.DodecahedronGeometry(1.0 + hash(i, 6, 13), 0), x, y, z, { ry: i }), G.roccia);
  }
  for (let i = 0; i < 26; i++) { const x = -10 + 30 * hash(i, 1, 6), z = -41 - 3 * hash(i, 2, 6) + 0.4 * Math.max(0, x); B.add(placed(new THREE.DodecahedronGeometry(1.2 + hash(i, 3, 6), 0), x, SEA + 0.2, z, { ry: i }), G.roccia); }
  // filari sulle fasce
  for (let r = 0; r < 26; r++) for (let i = 0; i < 30; i++) {
    const x = -60 + i * 3.6 + 1.2 * (r % 2), z = -92 - r * 4.6, y = step(x, z);
    if (y < 24) continue;
    B.add(placed(new THREE.IcosahedronGeometry(0.9, 0), x, y + 0.7, z, { s: [1.3, 0.8, 0.7] }), (r + i) % 3 ? leaf : leafL);
  }
  // le case: file che salgono sullo scoglio, alte e strette, attaccate, con persiane verdi e tetti di ardesia
  const balcs = [], laundry = [];
  let sd = 1;
  for (const [row, z, base] of [[0, -45, 0.5], [1, -52, 4.2], [2, -60, 9.0], [3, -69, 14.5], [4, -78, 19.5]]) {
    let x = -34 + row * 2.5;
    const xmax = -1 - row * 1.6;
    while (x < xmax) {
      const w = 3.6 + 2.4 * hash(sd, row, 1), hh = 8 + 5 * hash(sd, row, 2), d = 7;
      const bx = x + w / 2, by = Math.max(base, hill(bx, z + d / 2) + 0.4) - 1.0, top = by + hh;
      putW(new THREE.BoxGeometry(w, hh, d), tinted[sd % tinted.length], bx, by + hh / 2, z);
      // tetto di ardesia a due falde basse + cornicione
      const r = new THREE.CylinderGeometry(0.01, d * 0.72, 1.4, 4, 1).toNonIndexed(); r.rotateY(Math.PI / 4); r.scale(w / d * 0.98, 1, 1); r.computeVertexNormals();
      put(r, slate, bx, top + 0.7, z);
      put(new THREE.BoxGeometry(w + 0.3, 0.18, d + 0.3), white, bx, top + 0.05, z);
      // fasce marcapiano chiare e finestre dipinte (trompe-l'oeil) / vere con persiane verdi
      const floors = Math.floor((hh - 1.5) / 2.6), cols = Math.max(1, Math.round(w / 1.9));
      for (let f = 0; f < floors; f++) {
        const py = top - 1.6 - f * 2.6; if (py < by + 1.4) continue;
        if (f % 2 === 0) put(new THREE.BoxGeometry(w + 0.02, 0.12, 0.06), white, bx, py + 1.25, z + d / 2 + 0.02, false);
        for (let c = 0; c < cols; c++) {
          const px = bx + (c - (cols - 1) / 2) * (w / cols);
          windowAt(scene, surf, W_, px, py, z + d / 2 + 0.03, 0, sd * 31 + f * 7 + c, { w: 0.85, h: 1.35, glowBias: 0.3 });
          if (hash(sd, f * 5 + c, 13) > 0.78 && f > 0) {
            put(new THREE.BoxGeometry(1.2, 0.08, 0.5), white, px, py - 0.75, z + d / 2 + 0.28, false);
            put(new THREE.BoxGeometry(1.2, 0.45, 0.03), iron, px, py - 0.5, z + d / 2 + 0.52, false);
            for (let k = 0; k < 4; k++) B.add(placed(new THREE.IcosahedronGeometry(0.1, 0), px - 0.45 + k * 0.3, py - 0.2, z + d / 2 + 0.48), k % 2 ? flowerR : leaf);
          }
          if (hash(sd, f * 3 + c, 17) > 0.86 && laundry.length < 14) for (let k = 0; k < 3; k++) {
            const m = put(new THREE.PlaneGeometry(0.4, 0.55), surf({ color: new THREE.Color(['#fff6ec', '#4994c6', '#e99a9d', '#f4d13c'][(k + sd) % 4]), side: THREE.DoubleSide }), px - 0.5 + k * 0.5, py - 1.05, z + d / 2 + 0.35, false);
            m.geometry.translate(0, -0.27, 0); m.position.y += 0.27; laundry.push([m, laundry.length]);
          }
        }
      }
      // piano terra: porticine e una barca tirata in secco davanti alle case della prima fila
      if (row === 0) put(new THREE.PlaneGeometry(1.2, 2.2), col(hash(sd, 1, 9) > 0.5 ? '#25552b' : '#4e2218'), bx, by + 1.1 + 1.0, z + d / 2 + 0.03, false);
      x += w + 0.02; sd++;
    }
  }
  // scalinata e muro di contenimento sotto la prima fila
  putW(new THREE.BoxGeometry(40, 2.4, 2.2), M.pietra_a_vista, -20, SEA + 1.2, -41.6);
  // la chiesa in cima allo scoglio con il campanile a strisce
  const KX = -12, KZ = -92, KY = hill(KX, KZ) - 1;
  putW(new THREE.BoxGeometry(9, 8, 14), tinted[8], KX, KY + 4, KZ);
  { const r = new THREE.CylinderGeometry(0.01, 7.4, 3, 4, 1).toNonIndexed(); r.rotateY(Math.PI / 4); r.scale(0.72, 1, 1.12); r.computeVertexNormals(); put(r, slate, KX, KY + 9.5, KZ); }
  put(new THREE.CircleGeometry(1.0, 12), col('#3e171e'), KX, KY + 5.5, KZ + 7.02, false);
  putW(new THREE.BoxGeometry(3.2, 16, 3.2), tinted[4], KX + 6.5, KY + 8, KZ + 3);
  for (const yy of [5, 10, 15.9]) put(new THREE.BoxGeometry(3.4, 0.2, 3.4), white, KX + 6.5, KY + yy, KZ + 3, false);
  put(new THREE.BoxGeometry(0.9, 1.6, 0.1), col('#3e171e'), KX + 6.5, KY + 14.2, KZ + 4.62, false);
  put(new THREE.ConeGeometry(2.4, 3.2, 8), slate, KX + 6.5, KY + 18.6, KZ + 3).rotation.y = Math.PI / 8;
  // alberi sullo scoglio: pini marittimi, ulivi, qualche cipresso
  for (let i = 0; i < 34; i++) {
    const x = -70 + 100 * hash(i, 1, 8), z = -84 - 110 * hash(i, 2, 8), y = step(x, z), k = hash(i, 3, 8);
    if (Math.abs(x - KX) < 10 && Math.abs(z - KZ) < 10) continue;
    if (k < 0.4) pine(B, T, x, y - 0.3, z, 9 + 3 * hash(i, 4, 8)); else if (k < 0.75) olive(B, T, x, y - 0.2, z, 4.5, i); else cypress(B, T, x, y - 0.3, z, 9);
  }
  pine(B, T, 0.5, hill(0.5, -62) - 0.3, -62, 11);

  // ---------------------------------------------------------------- vita: pescatori sul molo, gabbiani, lupo
  const fisher = walker(11, 1); scene.add(fisher);
  const sitter = walker(3, 1); sitter.position.set(9.8, 0.9, -22); sitter.rotation.y = -Math.PI / 2; scene.add(sitter);
  put(new THREE.CylinderGeometry(0.015, 0.015, 3.4, 3), woodD, 11.0, 2.0, -22, false).rotation.z = -1.0;
  const gulls = birds(scene, white, 6, { cx: 2, cy: 14, cz: -30, r: 16, P, seed: 9, size: 0.7 });

  let mw = null;
  if (spec.wolf) {
    mw = createWolfSDF({ outfit: spec.wolf === true ? 'base' : spec.wolf });
    mw.root.position.set(-0.2, 0.0, 6.6); mw.root.rotation.y = 0.15; scene.add(mw.root);
    mw.root.traverse(o => { if (o.isMesh) o.userData.noGlow = true; });
  }

  B.build(scene);

  // ---------------------------------------------------------------- camera e animazioni (periodiche in P secondi)
  const shots = (spec.shots || SHOTS).map(s => Object.assign({}, s));
  function update(t, tau) {
    aim(camera, shots[Math.min(shots.length - 1, Math.max(0, Math.floor(t)))]);
    const w = 2 * Math.PI / P;
    mare.set(tau);
    for (const [g, ph, buoy] of boats) {                      // i gozzi dondolano (rollio, beccheggio, su e giù)
      g.position.y = SEA + 0.06 * Math.sin(w * 2 * tau + ph) + (buoy ? 0 : 0);
      if (!buoy) { g.rotation.z = 0.05 * Math.sin(w * 2 * tau + ph * 1.7); g.rotation.x = 0.025 * Math.sin(w * tau + ph); }
    }
    { const u = 0.5 - 0.5 * Math.cos(w * tau), z = -3 - 22 * u, back = Math.sin(w * tau) < 0;
      fisher.position.set(8.0, 0.2, z); fisher.rotation.y = back ? 0 : Math.PI; fisher.userData.animate(tau * 1.5); }
    gulls(tau);
    gHead.rotation.y = 0.6 * Math.sign(Math.sin(w * 2 * tau));
    laundry.forEach(([m, k]) => { m.rotation.x = 0.15 * Math.sin(w * 2 * tau + k); });
    if (mw) standWolf(mw, { wave: 0 });
  }
  const anchors = { wolf: new THREE.Vector3(-0.2, 1.4, 6.6), lighthouse: new THREE.Vector3(FX, 11, FZ), church: new THREE.Vector3(KX + 6.5, KY + 18, KZ + 3) };
  return { scene, camera, anchors, paletteAdd: spec.wolf ? WOLF_COLORS : undefined,
    post: { fogColor: [0.72, 0.87, 0.94], fogNear: 60, fogFar: 420, fogSteps: 4, fogMax: 0.5, sat: 1.1, ditherBias: 0.55 }, update };
}
