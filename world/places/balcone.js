// IL BALCONE: set fisso riutilizzabile (stile v1 e v2). Unità in metri, pavimento a y = 0, la città verso -z.
// Primo piano: tavolo rotondo con TOVAGLIA a quadretti come strato appoggiato (piano + falda con pieghe), posacenere e
// piantina al centro, due sedie bistrot. Balcone vivo: cotto, ringhiera in ferro battuto con riccioli, vasi di gerani,
// un limone, fioriera appesa, edera, portafinestra con persiane, lanterna a muro, filo di lucine.
// Sfondo: tetti e case low poly con texture della libreria (intonaci, finestre, persiane), balconcini fioriti, comignoli,
// una cupola con costoloni e lanterna, un campanile, colline e cipressi. Cielo e luce: dalla libreria (stile v2).
// Luci della città segnate con userData.practical (le accende la scheda luce del cielo).
// Inquadrature: spec.shots = elenco di {eye, target, mm}; la n-esima vale per t in [n, n+1).
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from '../lib/pixel.js';
import { matTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { createWolfSDF, WOLF_COLORS } from '../lib/wolfsdf.js';

const SHOTS = [
  { eye: [0.3, 1.6, 2.9], target: [-0.6, 1.5, -6], mm: 22 },       // largo: tavolo, balcone, città dietro
  { eye: [0.62, 1.2, 0.85], target: [0, 0.74, -0.2], mm: 34 },     // tavolo: tovaglia, posacenere, piantina
  { eye: [0.4, 1.6, -0.6], target: [-4, 10, -60], mm: 30 },        // città e cupola oltre la ringhiera
  { eye: [-1.2, 1.3, 1.6], target: [0.8, 0.9, -1.0], mm: 28 },     // angolo: vasi, limone, ringhiera
];
const TILE = 1.2;

function worldUV(geo) {
  geo = geo.index ? geo.toNonIndexed() : geo;
  geo.computeVertexNormals();
  const p = geo.attributes.position, n = geo.attributes.normal, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
    let u, v;
    if (ay >= ax && ay >= az) { u = p.getX(i); v = p.getZ(i); } else if (ax >= az) { u = p.getZ(i); v = p.getY(i); } else { u = p.getX(i); v = p.getY(i); }
    uv[i * 2] = u / TILE; uv[i * 2 + 1] = v / TILE;
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return geo;
}

export async function create(spec, { W, H }) {
  const ST = styleOf(spec);
  const surf = (o) => ST.surf(o);
  const col = (hex) => surf({ color: new THREE.Color(hex) });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 1500);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.2));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.2);
  sun.position.set(-8, 12, 6); sun.target.position.set(0, 0, -2); scene.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0008;
  Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 40 });
  if (spec.shadowWide) {        // solo prove: ombre anche sulla città (le case si fanno ombra a vicenda)
    sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0015; sun.shadow.normalBias = 0.04;
    Object.assign(sun.shadow.camera, { left: -70, right: 70, top: 70, bottom: -70, near: 1, far: 400 });
    sun.target.position.set(-5, 0, -45);
  }
  scene.add(sun);

  const tex = async (n, s = ST.soft) => surf({ map: await matTex(n, [1, 1], { soft: s }) });
  const winTex = async (n) => matTex(n, [1, 1], { group: 'windows', soft: ST.soft * 0.5 });
  const M = {};
  for (const n of ['cotto', 'intonaco_ocra', 'intonaco_rosa', 'intonaco_giallo', 'intonaco_bianco', 'mattoni', 'travertino', 'marmo', 'lastricato'])
    M[n] = await tex(n);
  const W_ = {};
  for (const n of ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana', 'persiana_chiusa']) W_[n] = await winTex(n);

  const put = (geo, mat, x = 0, y = 0, z = 0, parent = scene, shadow = true) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = shadow; parent.add(m); return m;
  };
  const putW = (geo, mat, x, y, z, ry = 0) => { if (ry) geo.rotateY(ry); geo.translate(x, y, z); const m = new THREE.Mesh(worldUV(geo), mat); m.castShadow = m.receiveShadow = true; scene.add(m); return m; };
  const iron = col('#202755'), terracotta = col('#ae5835'), terracottaD = col('#833d26'), leaf = col('#367331'), leafL = col('#4c923e');
  const flowerR = col('#d23424'), flowerP = col('#e99a9d'), wood = col('#8e4a28');

  // ================= IL BALCONE
  putW(new THREE.BoxGeometry(4.6, 0.18, 2.8), M.cotto, 0, -0.09, -0.05);
  putW(new THREE.BoxGeometry(4.7, 0.08, 0.12), M.travertino, 0, -0.04, -1.42);                 // bordo della lastra
  // ringhiera in ferro battuto: corrimano, barre, riccioli, colonnine
  const RZ = -1.38;
  put(new THREE.BoxGeometry(4.6, 0.05, 0.06), iron, 0, 1.0, RZ);
  put(new THREE.BoxGeometry(4.6, 0.03, 0.04), iron, 0, 0.12, RZ);
  for (let x = -2.25; x <= 2.26; x += 0.11) put(new THREE.BoxGeometry(0.018, 0.88, 0.018), iron, x, 0.56, RZ, scene, false);
  put(new THREE.BoxGeometry(4.6, 0.025, 0.035), iron, 0, 0.88, RZ);                            // fascia dei riccioli
  for (let x = -2.1; x <= 2.1; x += 0.3) {                                                      // riccioli a S piccoli
    put(new THREE.TorusGeometry(0.045, 0.01, 4, 10, Math.PI * 1.5), iron, x, 0.93, RZ, scene, false);
    const c2 = put(new THREE.TorusGeometry(0.045, 0.01, 4, 10, Math.PI * 1.5), iron, x + 0.09, 0.83, RZ, scene, false); c2.rotation.z = Math.PI;
  }
  for (const x of [-2.3, 2.3]) put(new THREE.BoxGeometry(0.06, 1.05, 0.06), iron, x, 0.52, RZ);
  // fioriera appesa alla ringhiera con gerani
  const box = put(new THREE.BoxGeometry(1.2, 0.18, 0.2), terracotta, 1.1, 0.92, RZ - 0.14);
  for (let i = 0; i < 9; i++) {
    put(new THREE.IcosahedronGeometry(0.08, 0), i % 2 ? leaf : leafL, 0.6 + i * 0.125, 1.06 + 0.03 * Math.sin(i * 2.1), RZ - 0.14, scene, false);
    if (i % 2 === 0) put(new THREE.IcosahedronGeometry(0.045, 0), i % 4 ? flowerP : flowerR, 0.6 + i * 0.125, 1.15, RZ - 0.1, scene, false);
  }
  // muro di casa a sinistra con portafinestra, persiane, lanterna, edera
  putW(new THREE.BoxGeometry(0.3, 3.4, 3.0), M.intonaco_ocra, -2.45, 1.7, 0.1).castShadow = false;   // il muro di casa non oscura il tavolo (sole da sinistra)
  const door = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 2.2), surf({ map: W_.finestra_tende_aperte }));
  door.rotation.y = Math.PI / 2; door.position.set(-2.29, 1.12, 0.5); scene.add(door);
  for (const s of [-1, 1]) { const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.55, 2.2), surf({ map: W_.persiana })); sh.rotation.y = Math.PI / 2; sh.position.set(-2.28, 1.12, 0.5 + s * 0.85); scene.add(sh); }
  putW(new THREE.BoxGeometry(0.06, 0.08, 1.3), M.marmo, -2.28, 2.26, 0.5);
  const lantern = put(new THREE.CylinderGeometry(0.07, 0.09, 0.2, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d') }), -2.12, 2.45, -0.45, scene, false);
  lantern.userData.practical = 'window'; lantern.userData.dark = '#aba1ac';
  put(new THREE.BoxGeometry(0.2, 0.02, 0.02), iron, -2.2, 2.58, -0.45, scene, false);
  { const L = new THREE.PointLight(0xffc870, 0, 5, 1.5); L.position.set(-2.0, 2.4, -0.45); L.userData = { practical: 'lamp', base: 6 }; scene.add(L); }
  for (let i = 0; i < 26; i++) {                               // edera che scende dal muro
    const y = 3.2 - (i % 13) * 0.18 - (i > 12 ? 0.4 : 0), z = -1.0 + (i > 12 ? 0.2 : 0) + 0.06 * Math.sin(i * 2.3);
    put(new THREE.IcosahedronGeometry(0.09 + 0.03 * hash(i, 1, 3), 0), i % 3 ? leaf : leafL, -2.28, y, z, scene, false);
  }
  // filo di lucine dal muro a un palo della ringhiera
  const bulbs = new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d') });
  for (let i = 0; i <= 12; i++) {
    const u = i / 12, x = -2.25 + u * 4.5, y = 2.55 - 0.35 * Math.sin(Math.PI * u), z = -0.2 - 1.15 * u;
    const b = put(new THREE.IcosahedronGeometry(0.03, 0), bulbs.clone(), x, y, z, scene, false); b.userData.practical = 'window'; b.userData.dark = '#d1c9cb';
  }
  put(new THREE.CylinderGeometry(0.025, 0.025, 2.6, 6), iron, 2.3, 1.3, RZ);
  { const L = new THREE.PointLight(0xffd090, 0, 5, 1.6); L.position.set(0, 2.3, -0.7); L.userData = { practical: 'lamp', base: 2.2 }; scene.add(L); }
  // vasi: gerani agli angoli, un limone in vaso, piantine sul pavimento
  const pot = (x, z, r, h, plant) => {
    put(new THREE.CylinderGeometry(r, r * 0.78, h, 10), terracotta, x, h / 2, z);
    put(new THREE.CylinderGeometry(r * 1.06, r * 1.06, h * 0.12, 10), terracottaD, x, h * 0.95, z);
    if (plant === 'geranio') for (let i = 0; i < 10; i++) {
      const a = i * 2.4, rr = r * 0.7 * Math.sqrt(hash(i, 2, x * 10 | 0));
      put(new THREE.IcosahedronGeometry(r * 0.45, 0), i % 2 ? leaf : leafL, x + Math.cos(a) * rr, h + r * 0.35 + 0.05 * (i % 3), z + Math.sin(a) * rr, scene, false);
      if (i % 2) put(new THREE.IcosahedronGeometry(r * 0.22, 0), flowerR, x + Math.cos(a) * rr * 1.1, h + r * 0.75 + 0.04 * (i % 3), z + Math.sin(a) * rr * 1.1, scene, false);
    }
    if (plant === 'limone') {
      put(new THREE.CylinderGeometry(0.025, 0.035, 0.7, 6), wood, x, h + 0.35, z);
      put(new THREE.IcosahedronGeometry(0.38, 1), leaf, x, h + 0.95, z);
      for (let i = 0; i < 9; i++) { const a = i * 2.1, b = i * 1.3; put(new THREE.SphereGeometry(0.045, 6, 4), col('#f4d13c'), x + 0.34 * Math.cos(a) * Math.cos(b), h + 0.95 + 0.3 * Math.sin(b), z + 0.34 * Math.sin(a) * Math.cos(b), scene, false); }
    }
    if (plant === 'basilico') for (let i = 0; i < 7; i++) put(new THREE.IcosahedronGeometry(r * 0.5, 0), leafL, x + 0.6 * r * Math.cos(i * 0.9), h + r * 0.4, z + 0.6 * r * Math.sin(i * 0.9), scene, false);
  };
  pot(2.0, -1.05, 0.2, 0.32, 'geranio'); pot(-1.9, -1.05, 0.22, 0.36, 'limone'); pot(1.55, -1.12, 0.12, 0.18, 'basilico');
  pot(2.05, 0.4, 0.16, 0.26, 'geranio'); pot(-1.95, 1.0, 0.14, 0.22, 'basilico');

  // ================= TAVOLO ROTONDO, TOVAGLIA (strato appoggiato), POSACENERE, PIANTINA, SEDIE
  const TOP = 0.74, TR = 0.42;
  put(new THREE.CylinderGeometry(TR, TR, 0.03, 24), wood, 0, TOP - 0.015, -0.2);
  put(new THREE.CylinderGeometry(0.035, 0.045, TOP - 0.03, 8), iron, 0, (TOP - 0.03) / 2, -0.2);
  put(new THREE.CylinderGeometry(0.22, 0.26, 0.03, 12), iron, 0, 0.015, -0.2);
  // tovaglia: texture a quadretti rossi e bianchi; piano poco più largo del tavolo + falda che ricade con pieghe morbide
  const checks = pixelTexture(16, (x, y) => (((x >> 2) + (y >> 2)) % 2) ? ['pomodoro', 0.62] : ['bianco', 0.92]);
  checks.repeat.set(4, 4);
  const cloth = surf({ map: checks, side: THREE.DoubleSide });
  const CR = TR + 0.03;
  put(new THREE.CylinderGeometry(CR, CR, 0.006, 32), cloth, 0, TOP + 0.004, -0.2).userData.noGlow = !spec.wolfMask;   // la tovaglia non fa alone
  const skirtGeo = new THREE.CylinderGeometry(CR, CR + 0.06, 0.24, 48, 4, true);
  { const p = skirtGeo.attributes.position, uv = skirtGeo.attributes.uv;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), k = (0.12 - y) / 0.24;   // 0 in alto, 1 in basso
      const fold = 1 + 0.07 * k * Math.sin(a * 9) + 0.03 * k * Math.sin(a * 23 + 1);
      p.setXYZ(i, x * fold, y - 0.02 * k * (1 + Math.sin(a * 9)), z * fold);
      uv.setXY(i, uv.getX(i) * 12, uv.getY(i) * 1.1);
    }
    skirtGeo.computeVertexNormals(); }
  const skirtTex = checks.clone(); skirtTex.needsUpdate = true; skirtTex.repeat.set(1, 1);
  put(skirtGeo, surf({ map: skirtTex, side: THREE.DoubleSide }), 0, TOP - 0.11, -0.2).userData.noGlow = !spec.wolfMask;
  // posacenere in ceramica bianca con 3 tacche e una sigaretta appoggiata
  const ash = new THREE.Group(); ash.position.set(-0.08, TOP + 0.007, -0.24); scene.add(ash);
  put(new THREE.CylinderGeometry(0.075, 0.065, 0.028, 16), col('#fff6ec'), 0, 0.014, 0, ash);
  put(new THREE.CylinderGeometry(0.055, 0.05, 0.006, 16), col('#817788'), 0, 0.026, 0, ash, false);
  for (let i = 0; i < 3; i++) { const n = put(new THREE.BoxGeometry(0.022, 0.012, 0.03), col('#d1c9cb'), Math.cos(i * 2.094) * 0.068, 0.026, Math.sin(i * 2.094) * 0.068, ash, false); n.rotation.y = -i * 2.094; }
  const cig = put(new THREE.CylinderGeometry(0.0045, 0.0045, 0.075, 6), col('#fff6ec'), 0.06, 0.03, 0.0, ash, false); cig.rotation.z = Math.PI / 2 - 0.12;
  put(new THREE.CylinderGeometry(0.0048, 0.0048, 0.006, 6), col('#e95631'), 0.098, 0.035, 0, ash, false).rotation.z = Math.PI / 2 - 0.12;
  // piantina al centro: vasetto e foglioline
  const pl = new THREE.Group(); pl.position.set(0.09, TOP + 0.007, -0.16); scene.add(pl);
  put(new THREE.CylinderGeometry(0.04, 0.03, 0.07, 10), terracotta, 0, 0.035, 0, pl);
  for (let i = 0; i < 8; i++) put(new THREE.IcosahedronGeometry(0.024 + 0.008 * (i % 2), 0), i % 2 ? leaf : leafL, 0.028 * Math.cos(i * 0.8), 0.085 + 0.012 * (i % 3), 0.028 * Math.sin(i * 0.8), pl, false);
  put(new THREE.IcosahedronGeometry(0.016, 0), col('#f4d13c'), 0.005, 0.115, 0.0, pl, false);
  // sedie bistrot
  const chair = (x, z, ry) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g);
    put(new THREE.CylinderGeometry(0.2, 0.2, 0.03, 14), wood, 0, 0.46, 0, g);
    for (const [a, b] of [[-0.13, -0.13], [0.13, -0.13], [-0.13, 0.13], [0.13, 0.13]]) put(new THREE.CylinderGeometry(0.012, 0.012, 0.46, 6), iron, a, 0.23, b, g);
    const back = put(new THREE.TorusGeometry(0.17, 0.012, 4, 14, Math.PI), iron, 0, 0.62, -0.17, g); back.rotation.z = 0;
    for (const s of [-1, 1]) put(new THREE.CylinderGeometry(0.012, 0.012, 0.3, 6), iron, s * 0.17, 0.62, -0.17, g);
  };
  chair(-0.62, -0.05, Math.PI / 2 + 0.35); chair(0.62, -0.05, -Math.PI / 2 - 0.35);

  // ================= LA CITTÀ (sfondo): case, tetti, comignoli, balconcini, finestre (alcune si accendono)
  const kinds = ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana_chiusa'];
  const walls = ['intonaco_ocra', 'intonaco_rosa', 'intonaco_giallo', 'intonaco_bianco', 'intonaco_ocra', 'mattoni'];
  // tetti a COPPI: file di tegole curve lungo la falda (luce sul dorso, ombra nel canale), sovrapposte a righe
  const coppi = pixelTexture(16, (x, y) => {
    const c = x % 4, r = y % 6, calm = ST.v2 ? 0.5 : 1;         // in v2 le tegole sono più calme (meno contrasto)
    let v = 0.55 + calm * ([0.28, 0.62, 0.78, 0.5][c] - 0.55);
    if (r === 0) v -= 0.22 * calm;
    v += 0.08 * calm * (hash(Math.floor(x / 4), Math.floor(y / 6), 21) - 0.5);
    return ['muro', v];
  });
  coppi.repeat.set(10, 3);
  const roof = surf({ map: coppi }), roofD = col('#833d26');
  const glowMat = () => new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d'), transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false });
  // bandiera italiana appesa: asta inclinata che esce dalla facciata, telo con un'onda leggera (verde, bianco, rosso)
  let flagsLeft = 6;
  const flagTex = (() => { const c = document.createElement('canvas'); c.width = 12; c.height = 8; const g = c.getContext('2d');
    [['#367331', 0], ['#fff6ec', 4], ['#d23424', 8]].forEach(([h, x0]) => { g.fillStyle = h; g.fillRect(x0, 0, 4, 8); });
    g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(0, 7, 12, 1);
    const t = new THREE.CanvasTexture(c); t.magFilter = t.minFilter = THREE.NearestFilter; t.colorSpace = THREE.NoColorSpace; return t; })();
  function flag(x, y, z) {
    const pole = put(new THREE.CylinderGeometry(0.025, 0.025, 1.6, 5), iron, x, y, z + 0.5, scene, false); pole.rotation.x = 0.9;
    const g = new THREE.PlaneGeometry(1.2, 0.8, 6, 1), pp = g.attributes.position;
    for (let i = 0; i < pp.count; i++) { const u = (pp.getX(i) + 0.6) / 1.2; pp.setZ(i, 0.08 * Math.sin(u * Math.PI * 1.6) * u); pp.setY(i, pp.getY(i) - 0.18 * u * u); }
    g.computeVertexNormals();
    const fl = new THREE.Mesh(g, surf({ map: flagTex, side: THREE.DoubleSide })); fl.position.set(x + 0.6, y + 0.1, z + 1.05); scene.add(fl);
  }
  function house(x, z, w, h, d, seed, base = -9) {
    const wall = M[walls[seed % walls.length]];
    putW(new THREE.BoxGeometry(w, h, d), wall, x, base + h / 2, z);
    // tetto a due falde + gronda + comignolo
    const r = new THREE.CylinderGeometry(0.01, (d + 0.6) * 0.62, 1.6, 4, 1).toNonIndexed(); r.rotateY(Math.PI / 4); r.scale(w / d * 0.92, 1, 1); r.computeVertexNormals();
    put(r, roof, x, base + h + 0.8, z);
    put(new THREE.BoxGeometry(w + 0.5, 0.15, d + 0.5), roofD, x, base + h + 0.05, z);
    if (seed % 2 === 0) { put(new THREE.BoxGeometry(0.45, 1.0, 0.45), M.intonaco_bianco, x + w * 0.25, base + h + 1.2, z - d * 0.2); put(new THREE.BoxGeometry(0.6, 0.12, 0.6), roofD, x + w * 0.25, base + h + 1.75, z - d * 0.2); }
    // finestre sulla facciata verso il balcone (+z), persiane aperte, qualche balconcino fiorito
    const floors = Math.max(2, Math.floor(h / 3)), cols = Math.max(1, Math.floor(w / 2.2));
    for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) {
      const px = x + (c - (cols - 1) / 2) * (w / cols), py = base + h - 1.5 - f * 3.0, pz = z + d / 2 + 0.02;
      if (py < base + 1.2) continue;
      const hh = hash(seed * 7 + f, c, 11), kind = kinds[Math.floor(hh * 4) % 4];
      const win = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 2.0), surf({ map: W_[kind] })); win.position.set(px, py, pz); scene.add(win);
      if (kind !== 'persiana_chiusa') {
        const gl = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 1.8), glowMat()); gl.position.set(px, py, pz + 0.01); gl.userData.practical = 'window'; gl.userData.bias = 0.25; scene.add(gl);
        for (const s of [-1, 1]) { const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 2.0), surf({ map: W_.persiana })); sh.position.set(px + s * 0.97, py, pz + 0.015); scene.add(sh); }
      }
      if (flagsLeft > 0 && f === 0 && base + h > 3 && hash(seed * 3, c, 41) > 0.72) { flag(px + 0.9, py + 0.6, pz); flagsLeft--; }
      if (hash(seed, f * 5 + c, 13) > 0.62 && f > 0) {           // balconcino con ringhiera e gerani
        put(new THREE.BoxGeometry(1.5, 0.1, 0.6), M.travertino, px, py - 0.78, pz + 0.3, scene, false);
        put(new THREE.BoxGeometry(1.5, 0.55, 0.04), iron, px, py - 0.47, pz + 0.58, scene, false);
        for (let k = 0; k < 5; k++) put(new THREE.IcosahedronGeometry(0.12, 0), k % 2 ? flowerR : leaf, px - 0.6 + k * 0.3, py - 0.12, pz + 0.55, scene, false);
      }
    }
    // panni stesi o vasi sul davanzale, a caso
    if (seed % 3 === 1) for (let k = 0; k < 4; k++) put(new THREE.BoxGeometry(0.35, 0.5, 0.02), col(['#fff6ec', '#4994c6', '#e99a9d', '#f4d13c'][k]), x - w * 0.3 + k * 0.5, base + h - 1.3, z + d / 2 + 0.4, scene, false);
  }
  const DX = -14, DZ = -95, DY = 13;
  // file di tetti che scendono e poi risalgono verso la cupola (il balcone è al terzo piano: la prima fila è sotto di noi)
  let sd = 1;
  for (const [row, z, top] of [[0, -11, -1.5], [1, -19, 1.2], [2, -28, 4.4], [3, -40, 8.0], [4, -54, 11.8], [5, -70, 15.6]]) {
    let x = -34 - (row % 2) * 3;
    while (x < 34) {
      const w = 4.2 + 3.2 * hash(sd, row, 1), h = 7 + 6 * hash(sd, row, 2), d = 5 + 2 * hash(sd, row, 5);
      const tp = top + 2.2 * (hash(sd, row, 6) - 0.5);
      if (!(row >= 4 && Math.abs(x + w / 2 - DX) < 12)) house(x + w / 2, z - 1.5 * hash(sd, row, 3), w, h, d, sd, tp - h);
      x += w + 0.3 + 1.2 * hash(sd, row, 4); sd++;
    }
  }
  // cupola: tamburo ottagonale, calotta a 8 spicchi in cotto con costoloni bianchi, lanterna in marmo, palla dorata
  const drum = putW(new THREE.CylinderGeometry(11, 11, 10, 8), M.intonaco_bianco, DX, DY + 5, DZ);
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2 + Math.PI / 8; const wn = new THREE.Mesh(new THREE.CircleGeometry(1.4, 12), col('#3e171e')); wn.position.set(DX + Math.cos(a) * 10.4, DY + 6, DZ + Math.sin(a) * 10.4); wn.lookAt(DX + Math.cos(a) * 30, DY + 6, DZ + Math.sin(a) * 30); scene.add(wn); }
  const dome = new THREE.SphereGeometry(10.5, 8, 10, 0, Math.PI * 2, 0, Math.PI / 2); dome.scale(1, 1.35, 1); dome.rotateY(Math.PI / 8);
  put(dome, col('#ae5835'), DX, DY + 10, DZ);
  for (let i = 0; i < 8; i++) {
    const a = i / 8 * Math.PI * 2, pts = [];
    for (let k = 0; k <= 12; k++) { const ph = k / 12 * Math.PI / 2; pts.push(new THREE.Vector3(DX + Math.cos(a) * 10.6 * Math.cos(ph), DY + 10 + 14.2 * Math.sin(ph), DZ + Math.sin(a) * 10.6 * Math.cos(ph))); }
    put(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.35, 4), col('#fff6ec'), 0, 0, 0, scene, false);
  }
  put(new THREE.CylinderGeometry(1.6, 2.2, 3.2, 8), M.marmo, DX, DY + 25.6, DZ);
  put(new THREE.ConeGeometry(1.7, 2.6, 8), col('#d1c9cb'), DX, DY + 28.5, DZ);
  put(new THREE.SphereGeometry(0.6, 8, 6), col('#dca024'), DX, DY + 30.2, DZ);
  // campanile a fasce di marmo bianco, verde e rosa
  const CX = 4, CZ = -88;
  for (let k = 0; k < 9; k++) putW(new THREE.BoxGeometry(5, 4.2, 5), [M.marmo, M.intonaco_rosa, M.marmo][k % 3], CX, 11 + k * 4.2 + 2.1, CZ);
  for (let k = 3; k < 9; k += 2) put(new THREE.BoxGeometry(1.4, 2.4, 0.2), col('#3e171e'), CX, 11 + k * 4.2 + 2.1, CZ + 2.55, scene, false);
  put(new THREE.BoxGeometry(5.8, 0.8, 5.8), col('#d1c9cb'), CX, 49.4, CZ);
  // alberi italiani tra le case: cipressi (coni stretti a 2 toni), pini a ombrello (tronco + chioma piatta), ulivi
  const cyp = [col('#14281c'), col('#25552b')], pineTop = [col('#25552b'), col('#367331')], trunk = col('#4e2218'), olive = col('#6e8c30');
  // cipresso smussato: sagoma a fiamma (base stretta, pancia, punta arrotondata), due toni, low poly a 7 lati
  const cypProfile = (h, w) => { const pts = []; for (let k = 0; k <= 10; k++) { const u = k / 10; const r = w * Math.pow(Math.sin(Math.PI * Math.min(1, 0.08 + u * 0.92)), 0.55) * (1 - 0.35 * u); pts.push(new THREE.Vector2(Math.max(0.001, r), u * h)); } return new THREE.LatheGeometry(pts, 7); };
  const cypress = (x, y, z, h) => { put(cypProfile(h, h * 0.15), cyp[0], x, y, z, scene, false);
    put(cypProfile(h * 0.82, h * 0.11), cyp[1], x - h * 0.03, y + h * 0.08, z + h * 0.07, scene, false); };
  const pine = (x, y, z, h) => { put(new THREE.CylinderGeometry(h * 0.04, h * 0.06, h * 0.8, 5), trunk, x, y + h * 0.4, z, scene, false);
    const c = put(new THREE.SphereGeometry(h * 0.42, 8, 4), pineTop[0], x, y + h * 0.88, z, scene, false); c.scale.y = 0.38;
    const c2 = put(new THREE.SphereGeometry(h * 0.3, 7, 4), pineTop[1], x - h * 0.1, y + h * 0.98, z + h * 0.08, scene, false); c2.scale.y = 0.35; };
  const oliveT = (x, y, z, h) => { put(new THREE.CylinderGeometry(h * 0.05, h * 0.08, h * 0.5, 5), trunk, x, y + h * 0.25, z, scene, false);
    for (let k = 0; k < 3; k++) put(new THREE.IcosahedronGeometry(h * 0.28, 0), olive, x + h * 0.2 * Math.cos(k * 2.1), y + h * 0.65 + h * 0.08 * k, z + h * 0.2 * Math.sin(k * 2.1), scene, false); };
  for (const [row, z, top] of [[2, -34, 4.4], [3, -47, 8.0], [4, -62, 11.8], [5, -78, 15.6]]) {
    for (let i = 0; i < 9; i++) {
      const x = -32 + i * 7.5 + 5 * hash(i, row, 31), k = hash(i, row, 32), y = top - 1 + 1.5 * hash(i, row, 33);
      if (row >= 3 && Math.abs(x - DX) < 13) continue;
      if (k < 0.55) cypress(x, y, z, 5 + 2.5 * hash(i, row, 34)); else if (k < 0.8) pine(x, y, z, 4.5 + 1.5 * hash(i, row, 35)); else oliveT(x, y, z, 3 + hash(i, row, 36));
    }
  }
  // colline e cipressi
  for (let i = 0; i < 6; i++) put(new THREE.SphereGeometry(60, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), col(i % 2 ? '#4c923e' : '#6e8c30'), -150 + i * 65, -30, -260 - 30 * (i % 2), scene, false);
  for (let i = 0; i < 18; i++) put(new THREE.ConeGeometry(1.4, 9, 6), col('#25552b'), -120 + i * 14 + 5 * hash(i, 1, 9), -10 + 3 * hash(i, 2, 9), -150 - 30 * hash(i, 3, 9), scene, false);

  // ================= il LUPO (facoltativo, spec.wolf): seduto dietro il tavolo, guarda in camera, tazzina in mano
  let mw = null;
  if (spec.wolf) {
    mw = createWolfSDF({ outfit: spec.wolf === true ? 'base' : spec.wolf }); const S = 0.95;
    mw.root.scale.setScalar(S); mw.root.position.set(0, 0.13, -0.78); scene.add(mw.root);
    const stool = new THREE.Group(); stool.position.set(0, 0, -0.8); scene.add(stool);
    put(new THREE.CylinderGeometry(0.2, 0.2, 0.03, 14), wood, 0, 0.46, 0, stool);
    for (const [a, b] of [[-0.13, -0.13], [0.13, -0.13], [-0.13, 0.13], [0.13, 0.13]]) put(new THREE.CylinderGeometry(0.012, 0.012, 0.46, 6), iron, a, 0.23, b, stool);
    mw.pose({ legR_up: [-1.45, 0, 0.12], legR_lo: [1.35, 0, 0], legL_up: [-1.45, 0, -0.12], legL_lo: [1.35, 0, 0], footR: [0.1, 0, 0], footL: [0.1, 0, 0], tail1: [0, 0.5, 0.3] });
    mw.face({ brows: [0.5, 0.5] });
    const cup = new THREE.Group(); cup.position.set(0.17, TOP + 0.007, -0.3); scene.add(cup);
    put(new THREE.CylinderGeometry(0.09, 0.09, 0.008, 14), col('#fff6ec'), 0, 0.004, 0, cup);
    put(new THREE.CylinderGeometry(0.038, 0.03, 0.055, 12), col('#fff6ec'), 0, 0.035, 0, cup);
    put(new THREE.CylinderGeometry(0.034, 0.034, 0.004, 12), col('#4b2c0f'), 0, 0.061, 0, cup, false);
    mw.root.updateMatrixWorld(true);
    mw.reach(1, new THREE.Vector3(0.2, TOP + 0.08, -0.32), new THREE.Vector3(0.6, -0.6, -0.5));
    mw.reach(-1, new THREE.Vector3(-0.22, TOP + 0.06, -0.36), new THREE.Vector3(-0.6, -0.6, -0.5));
    mw.root.traverse(o => { if (o.isMesh) o.userData.noGlow = true; });   // il lupo non fa mai alone (e serve da maschera per le palette)
  }

  if (spec.shadowWide) scene.traverse(o => { if (o.isMesh && !o.material.isMeshBasicMaterial) { o.castShadow = true; o.receiveShadow = true; } });
  // solo per le prove di profondità: nasconde tutto ciò che sta oltre la ringhiera (lo sfondo diventa colore chiave)
  if (spec.hideBg) { scene.updateMatrixWorld(true); const c = new THREE.Vector3();
    scene.traverse(o => { if (o.isMesh) { o.geometry.computeBoundingBox(); o.geometry.boundingBox.getCenter(c); c.applyMatrix4(o.matrixWorld); if (c.z < -1.7) o.visible = false; } }); }

  // ================= camera e animazioni leggere (piante che ondeggiano)
  const shots = (spec.shots || SHOTS).map(s => Object.assign({}, s));
  const sway = [];
  scene.traverse(o => { if (o.isMesh && o.geometry.type === 'IcosahedronGeometry' && o.position.y < 3.5 && Math.abs(o.position.x) < 3) sway.push([o, o.position.clone(), 6 * hash(sway.length, 3, 7)]); });
  function update(t, tau) {
    const s = shots[Math.min(shots.length - 1, Math.max(0, Math.floor(t)))];
    camera.position.set(...s.eye); camera.lookAt(...s.target);
    camera.fov = 2 * Math.atan(12 / (s.mm || 35)) * 180 / Math.PI; camera.updateProjectionMatrix();
    for (const [o, p0, ph] of sway) o.position.x = p0.x + 0.006 * Math.sin(tau * 2.1 + ph);
  }
  const anchors = { table: new THREE.Vector3(0, TOP + 0.05, -0.2), ashtray: new THREE.Vector3(-0.08, TOP + 0.04, -0.24),
    plant: new THREE.Vector3(0.09, TOP + 0.12, -0.16), dome: new THREE.Vector3(DX, DY + 28, DZ), railing: new THREE.Vector3(0.8, 1.0, RZ) };
  return { scene, camera, anchors, paletteAdd: spec.wolf ? WOLF_COLORS : undefined, post: { fogColor: [0.72, 0.87, 0.94], fogNear: 40, fogFar: 320, fogSteps: 4, fogMax: 0.45, sat: 1.1, ditherBias: 0.55 }, update };
}
