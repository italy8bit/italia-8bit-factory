// IL PAESELLO (prova dalle foto di reference dell'utente, reference/*/NOTE.md). Unità in metri, y in alto, -z = lontano.
// Quattro set, scelti con spec.set (si costruisce solo quello richiesto):
//  "vicolo"   via stretta: muro di ciottoli con ricorsi di mattoni e coppi + siepe, case a 2-3 piani con zoccolo in pietra,
//             persiane, mensole di gronda, pluviali, lampione a braccio, luminarie a stella, porfido con striscia chiara,
//             campanile con cuspide e cipressi in fondo.
//  "collina"  il paese sulla collina: campanile con cella ad arco e cuspide a cipolla tra i cipressi, chiesa gialla con
//             lesene, case a gradoni, strada che sale con paletti, ulivi.
//  "facciata" dettaglio dal basso: intonaco caduto a chiazze con pietre a vista, colatura di ruggine, cavi sul marcapiano,
//             finestre con cornice in pietra e ferma-persiane, oculo in conci, tenda smerlata a righe, portone in ferro con
//             cornice di marmo, zoccolo bocciardato, contatori, tombino, timpano in coppi, comignolo a cappello, antenne.
//  "vigneto"  dentro i filari: corridoi d'erba, pali di testa, erba secca, cipressi, casale, lago e montagne a strati.
// Camera: spec.cam = {a: {eye, target, mm}, b: {...}} interpolata con ease su tutta la durata, oppure spec.camFrames =
// [{eye, target, mm}, ...] una per fotogramma (decisa dal video, es. tools/lupo_paesello.py). Ambiente periodico in P.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash } from '../lib/pixel.js';
import { matTex, waterTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { Batch, placed, worldUV, cypress, olive, terrain, windowAt, birds, aim } from '../lib/landscape.js';

const ease = (u) => u * u * (3 - 2 * u);
const sm = (a, b, x) => ease(Math.min(1, Math.max(0, (x - a) / (b - a))));

export async function create(spec, { W, H }) {
  const ST = styleOf(spec), P = spec.loop_period || 8, SET = spec.set || 'vicolo';
  const surf = (o) => ST.surf(o);
  const col = (hex) => surf({ color: new THREE.Color(hex) });
  const glow = (hex) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex) });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 2500);
  scene.add(camera);
  const LT = spec.light || null;
  scene.add(LT ? new THREE.HemisphereLight(new THREE.Color(LT.hemi_sky), new THREE.Color(LT.hemi_ground), LT.hemi_i * (SET === 'vicolo' ? 2.2 : 1.3))
    : new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.15));
  const sun = LT ? new THREE.DirectionalLight(new THREE.Color(LT.sun), LT.sun_i) : new THREE.DirectionalLight(0xfff0d8, 2.2);
  const sunSide = SET === 'facciata' ? [-30, 40, 30] : SET === 'vicolo' ? [-35, 30, 10] : [-40, 55, 25];
  if (LT) { const e = Math.max(12, LT.elev) * Math.PI / 180; sunSide[1] = 50 * Math.sin(e) + 8; }
  sun.position.set(...sunSide); sun.target.position.set(0, 0, -15); scene.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0006;
  Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 300 });
  scene.add(sun);

  // ---------------------------------------------------------------- materiali
  const tex = async (n, s = ST.soft) => surf({ map: await matTex(n, [1, 1], { soft: s }) });
  const M = {};
  for (const n of ['pietra_a_vista', 'intonaco_ocra', 'intonaco_rosa', 'intonaco_giallo', 'intonaco_bianco', 'cotto', 'travertino',
    'mattoni', 'tufo', 'lastricato', 'sampietrini', 'marmo']) M[n] = await tex(n);
  const W_ = {};
  for (const n of ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana', 'persiana_chiusa'])
    W_[n] = await matTex(n, [1, 1], { group: 'windows', soft: ST.soft * 0.5 });
  const calm = ST.v2 ? 0.6 : 1;
  const ptex = (fn, ramp, size = 16) => surf({ map: pixelTexture(size, (x, y) => [ramp, 0.5 + calm * (fn(x, y) - 0.5)]) });
  // muro di ciottoli di fiume: sassi ovali a corsi irregolari, malta chiara (foto 03, casa)
  const ciottoli = surf({ map: pixelTexture(32, (x, y) => {
    const row = Math.floor(y / 5), off = (row % 2) * 3 + Math.floor(hash(row, 1, 9) * 3);
    const cw = 6 + Math.floor(hash(row, Math.floor((x + off) / 7), 3) * 2), cx = Math.floor((x + off) / 7);
    const dx = ((x + off) % 7) - 3.2, dy = (y % 5) - 2.1;
    const inside = (dx * dx) / (cw * cw / 4.4) + (dy * dy) / 4.2 < 1;
    if (!inside) return ['pietra', 0.86];
    const k = hash(row, cx, 5);
    return [k < 0.5 ? 'roccia' : 'pietra', 0.35 + 0.35 * k - 0.12 * (dy > 0.8) + 0.1 * (dy < -0.8)];
  }) });
  const G = {
    prato: ptex((x, y) => 0.5 + 0.25 * (hash(x >> 1, y >> 1, 1) - 0.5) + (((x + y * 3) % 7) === 0 ? 0.15 : 0), 'prato'),
    pratoScuro: ptex((x, y) => 0.35 + 0.2 * (hash(x >> 1, y >> 1, 2) - 0.5), 'prato'),
    erbaSecca: ptex((x, y) => 0.55 + 0.25 * (hash(x >> 1, y, 8) - 0.5), 'ocra'),
    sterrato: ptex((x, y) => 0.66 + 0.16 * (hash(x, y, 5) - 0.5) + (hash(x >> 2, y >> 2, 6) > 0.85 ? -0.18 : 0), 'pietra'),
    asfalto: ptex((x, y) => 0.3 + 0.12 * (hash(x, y, 9) - 0.5), 'roccia'),
    porfido: ptex((x, y) => 0.32 + 0.18 * hash(x >> 2, y >> 2, 11) - ((x % 4 === 0 || y % 4 === 0) ? 0.12 : 0), 'roccia'),
    bocciardato: ptex((x, y) => 0.72 + 0.2 * (hash(x, y, 13) - 0.5), 'pietra'),
    strada: null,
    intonacoCrema: ptex((x, y) => 0.8 + 0.08 * (hash(x >> 2, y >> 2, 14) - 0.5), 'crema'),
  };
  G.strada = M.lastricato;
  const T = { cyp: [col('#14281c'), col('#25552b')], pine: [col('#25552b'), col('#367331')], olive: [col('#6e8c30'), col('#78a860')],
    trunk: col('#4e2218'), fruit: col('#ee8049') };
  const iron = col('#202755'), ironD = col('#1a1a22'), coppi = col('#ae5835'), coppiD = col('#833d26'), green = col('#2f4a3a'),
    pipe = col('#5a3a2a'), copper = col('#b8683a'), wire = col('#26262c'), leaf = col('#367331'), leafL = col('#4c923e'),
    hedge = col('#25552b'), rust = col('#9a5a2a'), stoneL = col('#e2dccd'), darkHole = col('#1c1418'), metal = col('#9aa0a8'),
    flower = col('#d23424'), terracotta = col('#ae5835');
  const B = new Batch();
  const put = (geo, mat, x = 0, y = 0, z = 0, cast = true) => { geo.translate(x, y, z); const m = new THREE.Mesh(worldUV(geo), mat);
    m.castShadow = cast; m.receiveShadow = true; scene.add(m); return m; };
  const box = (w, h, d, mat, x, y, z, ry = 0) => { const g = new THREE.BoxGeometry(w, h, d); if (ry) g.rotateY(ry); return put(g, mat, x, y + h / 2, z); };
  const bbox = (w, h, d, mat, x, y, z, o = {}) => B.add(worldUV(placed(new THREE.BoxGeometry(w, h, d), x, y + h / 2, z, o)), mat);

  const rod = (a, b, r, mat) => { const A = new THREE.Vector3(...a), Bv = new THREE.Vector3(...b), d = Bv.clone().sub(A);
    const g = new THREE.CylinderGeometry(r, r, d.length(), 5); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()));
    const m = A.add(Bv).multiplyScalar(0.5); g.translate(m.x, m.y, m.z); B.add(g, mat); };
  // tetto a due falde in coppi lungo x (gronda verso ±z), con file di coppi in rilievo
  function roof(x, y, z, w, d, rise = 1.4, mat = coppi) {
    const g = new THREE.BufferGeometry();
    const hw = w / 2 + 0.35, hd = d / 2 + 0.6;
    const v = [[-hw, 0, hd], [hw, 0, hd], [hw, rise, 0], [-hw, rise, 0], [-hw, 0, -hd], [hw, 0, -hd]];
    const idx = [0, 1, 2, 0, 2, 3, 4, 3, 2, 4, 2, 5, 0, 3, 4, 1, 5, 2];
    const pos = []; for (const i of idx) pos.push(...v[i]);
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
    put(g, mat, x, y, z);
    for (let k = -hw + 0.25; k < hw; k += 0.5) for (const s of [1, -1]) rod([x + k, y + rise + 0.05, z], [x + k, y + 0.07, z + s * hd], 0.08, coppiD);
  }
  // finestra con cornice in pietra chiara, davanzale e ferma-persiane a S (foto facciata, dettaglio case)
  function framedWindow(x, y, z, ry, seed, w = 1.0, h = 1.5) {
    const ux = Math.cos(ry), uz = -Math.sin(ry), fx = Math.sin(ry), fz = Math.cos(ry);
    windowAt(scene, surf, W_, x + fx * 0.03, y, z + fz * 0.03, ry, seed, { w, h });
    for (const s of [-1, 1]) {
      bbox(0.14, h + 0.28, 0.1, stoneL, x + ux * s * (w / 2 + 0.07) + fx * 0.04, y - h / 2 - 0.14, z + uz * s * (w / 2 + 0.07) + fz * 0.04, { ry });
      bbox(0.06, 0.12, 0.06, ironD, x + ux * s * (w * 1.25) + fx * 0.05, y - 0.2, z + uz * s * (w * 1.25) + fz * 0.05, { ry });
    }
    bbox(w + 0.42, 0.14, 0.1, stoneL, x + fx * 0.04, y + h / 2, z + fz * 0.04, { ry });
    bbox(w + 0.5, 0.1, 0.28, stoneL, x + fx * 0.12, y - h / 2 - 0.12, z + fz * 0.12, { ry });
  }
  // casa: muro, zoccolo, cornicione su mensole, tetto in coppi, finestre, pluviale (facciata verso +x se side=-1, -x se side=1)
  function house(x, z, w, d, h, wall, side, seed, { floors = 2, cols = 2, base = M.pietra_a_vista, door = true } = {}) {
    box(d, h, w, wall, x, 0, z);
    const fx = -side, face = x + fx * d / 2;
    box(0.12, 1.2, w, base, face + fx * 0.06, 0, z);
    for (let k = -w / 2 + 0.3; k <= w / 2 - 0.2; k += 0.55) bbox(0.45, 0.16, 0.14, stoneL, face + fx * 0.22, h - 0.3, z + k);   // mensole
    box(d + 0.9, 0.12, w + 0.3, stoneL, x, h - 0.12, z);
    const r = new THREE.Group(); scene.add(r);
    roofZ(x, h, z, d, w);
    const ry = fx > 0 ? Math.PI / 2 : -Math.PI / 2;
    for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) {
      const zz = z + (c - (cols - 1) / 2) * (w / cols), yy = 2.6 + f * (h - 2.8) / floors + 0.6;
      if (door && f === 0 && c === 0) { box(0.1, 2.3, 1.1, pipe, face + fx * 0.05, 0, zz); box(0.14, 0.16, 1.5, stoneL, face + fx * 0.07, 2.3, zz); continue; }
      framedWindow(face, yy, zz, ry, seed * 17 + f * 5 + c);
    }
    box(0.1, h - 0.4, 0.1, pipe, face + fx * 0.12, 0.25, z + w / 2 - 0.15); box(0.12, 0.8, 0.12, copper, face + fx * 0.12, 0, z + w / 2 - 0.15);
  }
  function roofZ(x, y, z, d, w) {                                 // due falde con gronda verso ±x (case lungo la via)
    const g = new THREE.BufferGeometry(); const hw = w / 2 + 0.2, hd = d / 2 + 0.7, rise = 1.3;
    const v = [[hd, 0, -hw], [hd, 0, hw], [0, rise, hw], [0, rise, -hw], [-hd, 0, -hw], [-hd, 0, hw]];
    const idx = [0, 2, 1, 0, 3, 2, 4, 2, 3, 4, 5, 2, 0, 4, 3, 1, 2, 5]; const pos = []; for (const i of idx) pos.push(...v[i]);
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); put(g, coppi, x, y, z);
    for (let k = -hw + 0.25; k < hw; k += 0.5) for (const s of [1, -1]) rod([x, y + rise + 0.05, z + k], [x + s * hd, y + 0.07, z + k], 0.07, coppiD);
  }
  // campanile: canna in pietra a fasce, cella campanaria ad arco con campana, oculo, cuspide (cipolla o piramide) e croce
  function belltower(x, y, z, s = 1, onion = true) {
    const b = s * 3.2;
    for (let k = 0; k < 5; k++) box(b, 3.4 * s, b, k % 2 ? M.travertino : M.tufo, x, y + k * 3.4 * s, z);
    for (let k = 1; k < 5; k++) box(b + 0.25 * s, 0.22 * s, b + 0.25 * s, stoneL, x, y + k * 3.4 * s, z);
    const yc = y + 17 * s;
    for (const [dx, dz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) box(0.7 * s, 3.4 * s, 0.7 * s, M.travertino, x + dx * (b / 2 - 0.35 * s), yc, z + dz * (b / 2 - 0.35 * s));
    box(b, 0.9 * s, b, M.travertino, x, yc + 2.6 * s, z);
    put(new THREE.SphereGeometry(0.55 * s, 8, 5), copper, x, yc + 1.6 * s, z);
    box(b + 0.4 * s, 0.3 * s, b + 0.4 * s, stoneL, x, yc + 3.4 * s, z);
    box(b * 0.85, 2.0 * s, b * 0.85, M.travertino, x, yc + 3.7 * s, z);
    put(new THREE.CircleGeometry(0.4 * s, 10), darkHole, x, yc + 4.7 * s, z + b * 0.43 + 0.02, false);
    const yt = yc + 5.7 * s;
    if (onion) {
      const pts = []; for (let k = 0; k <= 12; k++) { const u = k / 12; pts.push(new THREE.Vector2(Math.max(0.01, b * 0.5 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.2 + u * 0.9)), 0.8) * (1 - 0.7 * u)), u * 5.5 * s)); }
      put(new THREE.LatheGeometry(pts, 8), coppiD, x, yt, z);
    } else { const c = new THREE.ConeGeometry(b * 0.62, 5 * s, 4); c.rotateY(Math.PI / 4); put(c, coppiD, x, yt + 2.5 * s, z); }
    box(0.08 * s, 1.4 * s, 0.08 * s, ironD, x, yt + 5.3 * s, z); box(0.7 * s, 0.08 * s, 0.08 * s, ironD, x, yt + 6.2 * s, z);
  }
  function vineRow(x, z0, z1, y = (x, z) => 0) {               // filare: pali, fili, chioma a siepe con ciuffi
    for (let z = z0; z > z1; z -= 0.9) {
      const yy = y(x, z), k = hash(Math.round(x * 3), Math.round(z * 3), 21);
      B.add(placed(new THREE.BoxGeometry(0.45, 0.6 + 0.25 * k, 0.95), x, yy + 0.75 + 0.12 * k, z), k < 0.5 ? leaf : leafL);
      B.add(placed(new THREE.IcosahedronGeometry(0.26 + 0.1 * k, 0), x + 0.15 * (k - 0.5), yy + 1.2 + 0.15 * k, z), k < 0.3 ? leafL : leaf);
      B.add(placed(new THREE.CylinderGeometry(0.04, 0.05, 0.6, 4), x, yy + 0.3, z), T.trunk);
    }
    for (let z = z0; z > z1; z -= 5) B.add(placed(new THREE.BoxGeometry(0.08, 1.6, 0.08), x, y(x, z) + 0.8, z), stoneL);
  }

  const hasLake = SET === 'vigneto' || SET === 'collina';
  let lake = null;
  if (hasLake) { lake = await waterTex('laguna', [1, 1], 2.5); const m = put(new THREE.BoxGeometry(1600, 0.1, 700), surf({ map: lake.tex }), 0, -6, -620, false); m.receiveShadow = false; }
  const anim = [];

  // ================================================================ SET: VICOLO
  if (SET === 'vicolo') {
    const L = 60;
    put(new THREE.BoxGeometry(5, 0.2, L), G.porfido, 0, -0.1, -L / 2 + 6);
    put(new THREE.BoxGeometry(0.7, 0.21, L), M.lastricato, 0.4, -0.1, -L / 2 + 6);           // striscia chiara al centro
    put(new THREE.BoxGeometry(1.2, 0.32, L), M.travertino, 3.0, -0.12, -L / 2 + 6);           // marciapiede lungo le case
    // muro di ciottoli a sinistra con ricorsi di mattoni, copertina in coppi e siepe di alloro sopra
    for (let k = 0; k < 6; k++) {
      const z = 6 - k * 8;
      box(0.6, 3.2, 8, ciottoli, -2.8, 0, z - 4);
      box(0.62, 0.22, 8, M.mattoni, -2.8, 1.1, z - 4); box(0.62, 0.22, 8, M.mattoni, -2.8, 2.3, z - 4);
      box(0.95, 0.18, 8.1, coppi, -2.8, 3.2, z - 4);
      for (let j = 0; j < 6; j++) B.add(placed(new THREE.IcosahedronGeometry(0.75 + 0.3 * hash(k, j, 2), 0), -3.4 + 0.3 * hash(k, j, 4), 3.9 + 0.4 * hash(k, j, 3), z - 0.7 - j * 1.3), j % 2 ? hedge : leaf);
      if (k === 1) box(0.62, 2.0, 1.6, G.intonacoCrema, -2.48, 0.2, z - 3);                     // apertura tamponata
    }
    for (let z = 5; z > -40; z -= 1.7) B.add(placed(new THREE.IcosahedronGeometry(0.22, 0), -2.4, 0.15, z + hash(z * 10, 1, 1)), leafL);   // erba al piede
    // case a destra
    house(5.6, 2, 6, 5, 7.5, M.intonaco_ocra, 1, 1, { floors: 2, cols: 2 });
    house(5.6, -5, 7, 5, 9.0, M.intonaco_rosa, 1, 2, { floors: 3, cols: 3 });
    house(5.6, -12.5, 7, 5, 7.0, G.intonacoCrema, 1, 3, { floors: 2, cols: 3 });
    house(5.6, -20, 7, 5, 8.5, M.intonaco_giallo, 1, 4, { floors: 3, cols: 2 });
    house(5.6, -27.5, 7, 5, 7.0, M.intonaco_ocra, 1, 5, { floors: 2, cols: 2 });
    // tenda da sole smerlata sopra la bottega + finestrella ad arco da cantina nello zoccolo
    { const y = 2.55, z = -12.5; box(1.3, 0.08, 2.6, col('#8fb06a'), 2.55, y, z); for (let k = 0; k < 6; k++) box(0.06, 0.32, 0.43, k % 2 ? col('#e8e2cf') : col('#8fb06a'), 1.92, y - 0.3, z - 1.08 + k * 0.43); }
    for (const z of [0.5, -8]) { box(0.08, 0.5, 0.8, darkHole, 3.07, 0.3, z); for (let k = 0; k < 4; k++) box(0.1, 0.5, 0.04, ironD, 3.04, 0.3, z - 0.3 + k * 0.2); }
    // lampione a braccio dal muro
    for (const z of [-3.5, -17]) { box(1.2, 0.07, 0.07, ironD, 2.55, 4.6, z); box(0.07, 0.5, 0.07, ironD, 2.0, 4.15, z);
      put(new THREE.CylinderGeometry(0.18, 0.26, 0.4, 6), (LT && LT.lamps) || spec.sky === 'tramonto' ? glow('#fceb7d') : col('#d1c9cb'), 2.0, 3.95, z); }
    // luminarie: fili tra le case con stelle a cinque punte (si accendono e respirano)
    const star = (() => { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 0.08 : 0.2; i ? s.lineTo(r * Math.cos(a), r * Math.sin(a)) : s.moveTo(r * Math.cos(a), r * Math.sin(a)); } return new THREE.ShapeGeometry(s); })();
    const starMat = glow('#fceb7d'); starMat.transparent = true;
    for (const z of [-2, -9, -16, -23, -30]) {
      const yy = 5.6;
      for (let k = 0; k <= 8; k++) { const u = k / 8, x = -2.6 + u * 5.7, sag = 0.5 * Math.sin(Math.PI * u);
        B.add(placed(new THREE.BoxGeometry(0.72, 0.03, 0.03), x + 0.35, yy - sag, z), wire);
        if (k % 2 === 1) { const m = new THREE.Mesh(star.clone(), starMat); m.position.set(x, yy - sag - 0.25, z); scene.add(m); } }
    }
    anim.push((tau) => { starMat.opacity = 0.75 + 0.25 * Math.sin(2 * Math.PI * tau / P * 2); });
    // fondo: piazzetta, chiesa e campanile con cuspide, cipressi
    put(new THREE.BoxGeometry(40, 0.2, 30), G.porfido, 0, -0.1, -50);
    box(10, 9, 7, M.intonaco_giallo, -3, 0, -52); roof(-3, 9, -52, 10, 7);
    belltower(4.5, 0, -50, 1, false);
    for (const [x, z, h] of [[-9, -45, 11], [-10.5, -48, 13], [9.5, -46, 10], [11, -50, 12]]) cypress(B, T, x, 0, z, h);
    for (let k = 0; k < 4; k++) B.add(placed(new THREE.IcosahedronGeometry(0.12, 0), -1 + k * 0.7, 0.05, -6 - k * 3.3), col('#a8643a'));   // foglie secche
    // antenne e comignoli sui tetti
    for (const [z, h] of [[-5, 10.3], [-20, 9.8]]) { box(0.06, 2.2, 0.06, metal, 5.6, h, z); for (let k = 0; k < 3; k++) box(0.05, 0.05, 1.4 - k * 0.3, metal, 5.6, h + 1.4 + k * 0.35, z); }
    for (const [z, h] of [[2, 8.4], [-12, 8], [-27, 8]]) { box(0.6, 1.0, 0.6, M.intonaco_bianco, 6.2, h, z); box(0.9, 0.12, 0.9, coppiD, 6.2, h + 1.0, z); box(0.5, 0.35, 0.5, coppiD, 6.2, h + 1.12, z); }
  }

  // ================================================================ SET: COLLINA
  if (SET === 'collina') {
    const hill = (x, z) => 26 * Math.exp(-((x + 2) ** 2) / 900 - ((z + 70) ** 2) / 1400) + 6 * Math.sin(x * 0.03 + z * 0.02) * sm(-90, -200, z) + 14 * sm(-150, -300, z);
    terrain(scene, { x0: -120, x1: 120, z0: 30, z1: -320, nx: 60, nz: 80, h: hill, mats: G, pick: (x, z, y, n) => {
      const road = Math.abs(x - (6 - 0.15 * (z + 10))) < 2.2 && z < 15 && z > -60;
      return road ? 'strada' : n < 0.85 ? 'pratoScuro' : hash(Math.floor(x / 9), Math.floor(z / 9), 3) < 0.12 ? 'pratoScuro' : 'prato'; } });
    // case a gradoni sul fianco della collina (tetti in coppi, intonaci diversi)
    const walls = [M.intonaco_ocra, M.intonaco_rosa, G.intonacoCrema, M.intonaco_giallo, M.intonaco_bianco];
    let s = 0;
    for (let r = 0; r < 5; r++) for (let c = 0; c < 6; c++) {
      const x = -26 + c * 8.5 + (r % 2) * 3 + 2 * hash(r, c, 1), z = -30 - r * 9 - 3 * hash(r, c, 2), y = hill(x, z) - 0.8;
      if (Math.abs(x - 2) < 6 && r > 2) continue;
      const w = 6 + 2 * hash(r, c, 3), d = 5, h = 5 + 3 * hash(r, c, 4);
      box(w, h, d, walls[(s++) % 5], x, y, z); roof(x, y + h, z, w, d, 1.3);
      for (let k = 0; k < 2; k++) windowAt(scene, surf, W_, x - w / 4 + k * w / 2, y + h * 0.62, z + d / 2 + 0.03, 0, r * 13 + c * 7 + k, { w: 0.8, h: 1.2 });
    }
    // chiesa gialla con lesene e lunetta, campanile in cima tra i cipressi
    const cy = hill(2, -72) - 0.5;
    box(11, 9, 16, M.intonaco_giallo, -4, cy, -74); roof(-4, cy + 9, -74, 11, 16, 2.2);
    for (const dx of [-5.2, -1.5, 1.5, 5.2]) box(0.6, 9, 0.2, stoneL, -4 + dx, cy, -65.9);
    put(new THREE.CircleGeometry(1.4, 12, 0, Math.PI), darkHole, -4, cy + 5.5, -65.85, false);
    belltower(7, cy, -72, 1.25, true);
    for (const [x, z, h] of [[-12, -66, 14], [-14, -71, 16], [13, -66, 13], [15, -71, 15], [11, -62, 11], [-11, -60, 10]]) cypress(B, T, x, hill(x, z) - 0.3, z, h);
    // ulivi sui terrazzamenti e paletti bianco-rossi lungo la strada
    for (let i = 0; i < 26; i++) { const x = -60 + 120 * hash(i, 1, 31), z = -5 - 25 * hash(i, 2, 31); if (Math.abs(x - 6) < 5) continue; olive(B, T, x, hill(x, z), z, 3.5 + 1.5 * hash(i, 3, 31), i); }
    for (let z = 12; z > -40; z -= 5) { const x = 6 - 0.15 * (z + 10) + 2.6; bbox(0.15, 1.0, 0.15, stoneL, x, hill(x, z), z); bbox(0.16, 0.15, 0.16, flower, x, hill(x, z) + 0.75, z); }
    // montagne a strati oltre il lago (Garda)
    for (const [z, hh, c] of [[-520, 90, '#5b7aa0'], [-700, 150, '#7f9bbd'], [-900, 210, '#a7bdd6']]) for (let k = -6; k <= 6; k++) {
      const g = new THREE.ConeGeometry(180 + 60 * hash(k, z, 1), hh * (0.5 + 0.4 * hash(k, z, 2)), 6); put(g, col(c), k * 150 + 60 * hash(k, z, 3), hh * 0.3 - 6, z, false); }
  }

  // ================================================================ SET: FACCIATA
  if (SET === 'facciata') {
    const FZ = 0, Wd = 14, Hh = 10.5;
    box(Wd, Hh, 6, M.intonaco_giallo, 0, 0, FZ - 3);
    put(new THREE.BoxGeometry(30, 0.2, 14), G.asfalto, 0, -0.1, 7);
    put(new THREE.BoxGeometry(30, 0.3, 2.2), M.travertino, 0, -0.1, 1.1);
    box(Wd, 1.3, 0.14, G.bocciardato, 0, 0, FZ + 0.07);                                   // zoccolo bocciardato
    box(Wd, 0.1, 0.12, stoneL, 0, 1.3, FZ + 0.08);
    // chiazze di intonaco caduto con pietre a vista e bordo scuro, colatura di ruggine (foto dettaglio case)
    for (const [x, y, n] of [[-3.6, 6.3, 5], [2.8, 7.7, 4], [5.2, 3.0, 3], [-5.6, 2.4, 2], [-0.6, 9.3, 3]]) {
      for (let k = 0; k < n; k++) { const dx = (k - n / 2) * 0.42 + 0.1 * hash(x * 10, k, 1), dy = 0.18 * Math.sin(k * 2.1);
        const sw = 0.36 + 0.12 * hash(k, y * 10, 2), sh = 0.24 + 0.08 * hash(k, x * 10, 3);
        box(sw + 0.08, sh + 0.08, 0.03, col('#5a4a3e'), x + dx, y + dy - 0.04, FZ + 0.01);
        box(sw, sh, 0.07, k % 2 ? M.pietra_a_vista : M.tufo, x + dx, y + dy, FZ + 0.03); }
    }
    box(0.12, 1.6, 0.02, rust, 2.5, 6.0, FZ + 0.012); box(0.08, 1.1, 0.02, rust, 2.75, 6.5, FZ + 0.012);
    // finestre su due piani con persiane, ferma-persiane e cornici in pietra; oculo tondo in conci al centro
    for (const [x, y] of [[-4.5, 5.2], [4.5, 5.2], [-4.5, 8.2], [4.5, 8.2]]) framedWindow(x, y, FZ, 0, x * 3 + y);
    { const yo = 8.4; put(new THREE.CircleGeometry(0.55, 12), darkHole, 0, yo, FZ + 0.03, false);
      for (let k = 0; k < 10; k++) { const a = k * Math.PI / 5; const g = new THREE.BoxGeometry(0.32, 0.22, 0.12); g.rotateZ(a + Math.PI / 2); put(g, stoneL, 0.72 * Math.cos(a), yo + 0.72 * Math.sin(a), FZ + 0.06); }
      for (const a of [0, Math.PI / 2]) { const g = new THREE.BoxGeometry(1.1, 0.05, 0.05); g.rotateZ(a); put(g, ironD, 0, yo, FZ + 0.08); } }
    // portone in ferro e vetro con cornice di marmo, soglia, citofono, cassetta lettere, contatori del gas
    box(1.6, 2.6, 0.08, ironD, 0, 0.15, FZ + 0.04);
    for (let r = 0; r < 4; r++) for (const s of [-1, 1]) box(0.55, 0.45, 0.02, col('#c9a35a'), s * 0.38, 0.5 + r * 0.55, FZ + 0.09);
    for (const s of [-1, 1]) box(0.22, 2.9, 0.12, M.marmo, s * 0.92, 0.15, FZ + 0.07); box(2.06, 0.22, 0.12, M.marmo, 0, 3.05, FZ + 0.07);
    box(2.2, 0.15, 0.5, M.marmo, 0, 0, FZ + 0.25);
    box(0.2, 0.3, 0.05, metal, 1.4, 1.7, FZ + 0.03); box(0.4, 0.35, 0.18, ironD, 1.9, 1.7, FZ + 0.09);
    box(1.4, 0.75, 0.25, metal, -2.4, 0.3, FZ + 0.12); box(0.03, 0.75, 0.26, ironD, -2.4, 0.3, FZ + 0.12);
    // tenda da sole a righe con bordo smerlato sopra la finestra destra del primo piano
    { const y = 6.55, x = 4.5, n = 8; for (let k = 0; k < n; k++) { const g = new THREE.BoxGeometry(0.27, 0.05, 1.3); g.rotateX(0.45); put(g, k % 2 ? col('#e8e2cf') : col('#8fb06a'), x - 1.08 + k * 0.27, y, FZ + 0.6); }
      for (let k = 0; k < n; k++) put(new THREE.CircleGeometry(0.15, 8, Math.PI, Math.PI), k % 2 ? col('#e8e2cf') : col('#8fb06a'), x - 1.08 + k * 0.27, y - 0.26, FZ + 1.18, false);
      box(2.3, 0.07, 0.07, metal, x, y - 0.28, FZ + 1.17); }
    // marcapiano con fasci di cavi, pluviale in rame, mensole e gronda, tetto in coppi, comignolo a cappello e antenne
    box(Wd, 0.12, 0.1, stoneL, 0, 3.9, FZ + 0.05);
    for (let k = 0; k < 3; k++) { const g = new THREE.BoxGeometry(Wd, 0.03, 0.03); g.rotateZ(0.012 * (k - 1)); put(g, wire, 0, 3.78 - k * 0.07, FZ + 0.1); }
    box(0.14, Hh - 0.6, 0.14, pipe, 6.6, 0.8, FZ + 0.12); box(0.16, 0.8, 0.16, copper, 6.6, 0, FZ + 0.12);
    for (let x = -Wd / 2 + 0.4; x <= Wd / 2 - 0.3; x += 0.7) box(0.16, 0.18, 0.45, stoneL, x, Hh - 0.35, FZ + 0.2);
    box(Wd + 0.4, 0.15, 7, stoneL, 0, Hh - 0.15, FZ - 3);
    roof(0, Hh, FZ - 3, Wd, 6, 2.2);
    box(0.7, 1.8, 0.7, coppiD, 3.8, Hh + 1.2, FZ - 2.6); for (let k = 0; k < 3; k++) box(1.0 - k * 0.12, 0.12, 1.0 - k * 0.12, coppiD, 3.8, Hh + 3.0 + k * 0.32, FZ - 2.6);
    box(0.06, 4.2, 0.06, metal, -3.4, Hh + 1.5, FZ - 3);
    for (let k = 0; k < 4; k++) { box(0.05, 0.05, 1.8 - k * 0.3, metal, -3.4, Hh + 3.6 + k * 0.4, FZ - 3); for (let j = 0; j < 6 - k; j++) box(0.5 - k * 0.06, 0.03, 0.03, metal, -3.4, Hh + 3.62 + k * 0.4, FZ - 3.7 + j * 0.25); }
    { const d = new THREE.CylinderGeometry(0.45, 0.45, 0.06, 12); d.rotateX(1.2); put(d, col('#e2e2e2'), -1.2, Hh + 2.0, FZ - 1.4); }
    // tombino in ghisa a diamanti sul marciapiede, foglie secche
    box(0.8, 0.02, 0.8, ironD, 1.8, 0.21, 1.4);
    for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) box(0.07, 0.03, 0.07, col('#4a3a30'), 1.52 + i * 0.14, 0.22, 1.12 + j * 0.14);
    for (let k = 0; k < 7; k++) B.add(placed(new THREE.IcosahedronGeometry(0.06, 0), -3 + 6 * hash(k, 1, 7), 0.22, 0.5 + 1.4 * hash(k, 2, 7)), col('#a8643a'));
    // rami d'albero in primo piano (quinta) e ombra di foglie che si muove sul muro


  }

  // ================================================================ SET: VIGNETO
  if (SET === 'vigneto') {
    const hv = (x, z) => 0.06 * Math.max(0, -z) + 3 * Math.sin(x * 0.05) * sm(-40, -120, z) + 10 * sm(-120, -260, z) - 8 * sm(-260, -330, z);
    terrain(scene, { x0: -140, x1: 140, z0: 20, z1: -340, nx: 70, nz: 90, h: hv, mats: G, pick: (x, z, y, n) => {
      if (x < -16 && z > -60) return 'erbaSecca';
      if (x > 6.5 && x < 9 && z > -55) return 'sterrato';
      const k = hash(Math.floor(x / 25), Math.floor(z / 22), 7);
      return z < -60 ? (k < 0.4 ? 'prato' : k < 0.7 ? 'pratoScuro' : 'erbaSecca') : (Math.abs(((x + 100) % 2.4) - 1.2) < 0.45 ? 'erbaSecca' : 'prato'); } });
    for (let r = -6; r <= 2; r++) vineRow(r * 2.4 + 0.2, 10, -55, hv);
    for (let i = 0; i < 40; i++) { const x = -100 + 200 * hash(i, 1, 3), z = -70 - 60 * hash(i, 2, 3);
      for (let k = 0; k < 12; k++) B.add(placed(new THREE.BoxGeometry(0.5, 1.1, 1.4), x + (k % 4) * 2.4, hv(x, z) + 0.5, z - Math.floor(k / 4) * 1.6), leaf); }
    // erba alta e secca ai bordi, betulla, cipressi e casale con tetto basso in coppi
    for (let i = 0; i < 70; i++) { const x = -18 + 26 * hash(i, 4, 1), z = 10 - 60 * hash(i, 5, 1); if (Math.abs(((x + 100) % 2.4) - 1.2) > 0.6) continue;
      B.add(placed(new THREE.ConeGeometry(0.18, 0.5 + 0.4 * hash(i, 6, 1), 4), x, hv(x, z) + 0.25, z), hash(i, 7, 1) < 0.5 ? col('#c8a25a') : leafL); }
    { const x = -17, z = -14, y = hv(x, z); B.add(placed(new THREE.CylinderGeometry(0.15, 0.22, 7, 6), x, y + 3.5, z), col('#d8d2c4'));
      for (let k = 0; k < 7; k++) B.add(placed(new THREE.IcosahedronGeometry(1.4 + 0.5 * hash(k, 1, 4), 1), x + 1.5 * Math.cos(k * 1.9), y + 6 + 2.2 * hash(k, 2, 4), z + 1.5 * Math.sin(k * 1.9)), k % 2 ? leaf : leafL); }
    for (const [x, z, h] of [[-26, -30, 13], [-28, -36, 11], [-24, -43, 14], [18, -62, 12], [21, -66, 14], [-40, -95, 12], [30, -110, 13]]) cypress(B, T, x, hv(x, z), z, h);
    { const x = 26, z = -95, y = hv(x, z) - 0.4; box(14, 6, 8, M.intonaco_rosa, x, y, z); roof(x, y + 6, z, 14, 8, 1.6);
      for (let k = 0; k < 3; k++) windowAt(scene, surf, W_, x - 4 + k * 4, y + 3.4, z + 4.03, 0, 40 + k, { w: 0.9, h: 1.3 }); }
    // tralicci dell'alta tensione e montagne a strati oltre il lago
    for (const x of [-60, 70]) { const z = -150, y = hv(x, z); for (const s of [-1, 1]) B.add(placed(new THREE.BoxGeometry(0.3, 24, 0.3), x + s * 1.5, y + 12, z, { rz: s * 0.06 }), metal);
      B.add(placed(new THREE.BoxGeometry(9, 0.3, 0.3), x, y + 20, z), metal); B.add(placed(new THREE.BoxGeometry(6, 0.3, 0.3), x, y + 24, z), metal); }
    for (const [z, hh, c] of [[-560, 120, '#5d7a9c'], [-760, 180, '#7891b0'], [-960, 240, '#98abc4']]) for (let k = -6; k <= 6; k++) {
      const g = new THREE.ConeGeometry(190 + 60 * hash(k, z, 1), hh * (0.5 + 0.4 * hash(k, z, 2)), 6); put(g, col(c), k * 160 + 60 * hash(k, z, 3), hh * 0.3 - 6, z, false); }
  }

  B.build(scene);
  const flock = birds(scene, col('#3e171e'), 6, SET === 'facciata' ? { cx: 0, cy: 18, cz: -12, r: 8, P, seed: 5, size: 0.4 }
    : SET === 'vicolo' ? { cx: 2, cy: 22, cz: -48, r: 9, P, seed: 4, size: 0.45 } : { cx: 0, cy: 40, cz: -90, r: 16, P, seed: 4, size: 0.7 });

  // ---------------------------------------------------------------- camera e animazioni
  const DEF = {
    vicolo: { a: { eye: [0.6, 1.6, 8], target: [0.9, 4.5, -48], mm: 24 }, b: { eye: [0.6, 1.7, 2.5], target: [1.4, 6.0, -48], mm: 26 } },
    collina: { a: { eye: [9, 3.5, 40], target: [1, 14, -70], mm: 32 }, b: { eye: [7, 4.5, 30], target: [2, 18, -70], mm: 36 } },
    facciata: { a: { eye: [0.6, 1.6, 15], target: [0, 3.2, 0], mm: 17 }, b: { eye: [0.3, 1.6, 13], target: [0, 8.0, 0], mm: 17 } },
    vigneto: { a: { eye: [-1.0, 2.0, 13], target: [-1.0, 1.0, -80], mm: 26 }, b: { eye: [-1.0, 2.1, 5], target: [-1.0, 2.5, -80], mm: 26 } },
  };
  const cam = spec.cam || DEF[SET], dur = spec.loopT || 4;
  const lerp = (a, b, u) => a.map((v, i) => v + (b[i] - v) * u);
  function update(t, tau) {
    if (spec.camFrames) {                  // camera decisa dal video, una per fotogramma (es. per incollarci il lupo 2D)
      const S = spec.camFrames; aim(camera, S[Math.min(S.length - 1, Math.max(0, Math.round(t * 30)))]);
    } else {
      const u = ease(Math.min(1, Math.max(0, t / dur)));
      aim(camera, { eye: lerp(cam.a.eye, cam.b.eye, u), target: lerp(cam.a.target, cam.b.target, u), mm: cam.a.mm + (cam.b.mm - cam.a.mm) * u });
    }
    if (lake) lake.set(tau);
    flock(tau); for (const f of anim) f(tau);
  }
  return { scene, camera, anchors: {}, ownsLight: !!LT,
    post: { fogColor: [0.72, 0.87, 0.94], fogNear: SET === 'facciata' ? 60 : 40, fogFar: 520, fogSteps: 4, fogMax: 0.5, sat: 1.1, ditherBias: 0.55 }, update };
}
