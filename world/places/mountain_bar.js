// BAR IN MONTAGNA, pomeriggio di sole: terrazza di legno sul fiume, abeti, montagne innevate, gente sullo sfondo.
// Il lupo (gangster sobrio) e un'amica seduti al tavolino: battuta, risata, cin cin, sorso. Loop esatto di 5 s.
import * as THREE from '../vendor/three/three.module.js';
import { skyDome, cloud, TEX, toon, hash, smooth, pixelTexture } from '../lib/pixel.js';
import { mat, color } from '../lib/kit.js';
import { createWolfSDF, WOLF_COLORS } from '../lib/wolfsdf.js';
import { walker } from '../lib/people.js';

const P = 5.0, W0 = 2 * Math.PI / P;
const clamp01 = x => Math.min(1, Math.max(0, x));
const sstep = x => { x = clamp01(x); return x * x * x * (x * (x * 6 - 15) + 10); };
function track(keys, t) {                                     // chiavi [t, valore(numero|array)], smootherstep
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, a] = keys[i], [t1, b] = keys[i + 1];
    if (t < t1) { const k = sstep((t - t0) / (t1 - t0)); return Array.isArray(a) ? a.map((v, j) => v + (b[j] - v) * k) : a + (b - a) * k; }
  }
  return keys[keys.length - 1][1];
}

TEX.deck = () => pixelTexture(16, (x, y) => ['legno', (y % 4 === 0) ? 0.25 : 0.55 + 0.1 * Math.sin(x * 0.9 + y) + (hash(Math.floor(x / 8) + y, 2, 3) > 0.85 ? -0.12 : 0)]);
TEX.logs = () => pixelTexture(16, (x, y) => ['legno', (y % 5 === 0) ? 0.2 : 0.5 + 0.12 * Math.sin(x * 0.6) * (1 - Math.abs((y % 5) - 2.5) / 3)]);
TEX.river = () => pixelTexture(32, (x, y) => ['mare', 0.5 + (Math.sin(x * 0.45 + y * 0.2) * Math.sin(y * 0.5 - x * 0.1) > 0.55 ? 0.35 : 0) + (hash(x, y, 3) > 0.94 ? 0.3 : 0)]);
TEX.meadow = () => pixelTexture(32, (x, y) => ['prato', 0.55 + 0.15 * smooth(x, y, 7, 2) + (hash(x, y, 5) > 0.9 ? 0.2 : 0) - (hash(x, y, 6) > 0.93 ? 0.2 : 0)]);
TEX.stripes = (a = 'pomodoro') => pixelTexture(16, (x, y) => (Math.floor(x / 4) % 2) ? [a, 0.6] : ['bianco', 0.9]);
TEX.checks = () => pixelTexture(16, (x, y) => (((x >> 2) + (y >> 2)) % 2) ? ['pomodoro', 0.6] : ['bianco', 0.92]);

export async function create(spec, { W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 1500);
  scene.add(camera);
  const sky = skyDome('mattino', { sunDir: new THREE.Vector3(-0.6, 0.45, -0.65), hor: 0.99, top: 0.02 });
  sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(0xd8f0ff, 0x7a6a40, 1.25));
  const sun = new THREE.DirectionalLight(0xfff0d0, 2.4);
  sun.position.set(-8, 12, 6); sun.target.position.set(0, 0, -2); scene.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0008;
  Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 60 });
  scene.add(sun);
  const B = (w, h, d, m, x, y, z, p = scene) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  const C = (rt, rb, h, seg, m, x, y, z, p = scene) => { const g = new THREE.CylinderGeometry(rt, rb, h, seg).toNonIndexed(); g.computeVertexNormals(); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  const tm = (t, r) => { t.repeat.set(r[0], r[1]); return toon({ map: t }); };

  // ---------------- terrazza di legno, ringhiera, prato, fiume, sponda opposta
  B(14, 0.2, 8, tm(TEX.deck(), [14, 8]), 0, -0.1, -0.5);
  for (let x = -6.5; x <= 6.5; x += 0.9) B(0.08, 0.9, 0.08, mat('wood'), x, 0.45, -4.4);
  B(14, 0.08, 0.1, mat('wood'), 0, 0.92, -4.4); B(14, 0.06, 0.08, mat('wood'), 0, 0.5, -4.4);
  const meadow = new THREE.Mesh(new THREE.PlaneGeometry(200, 60), tm(TEX.meadow(), [60, 18])); meadow.rotation.x = -Math.PI / 2; meadow.position.set(0, -0.3, -8); meadow.receiveShadow = true; scene.add(meadow);
  const wtex = TEX.river(); wtex.repeat.set(30, 3);
  const river = new THREE.Mesh(new THREE.PlaneGeometry(200, 6), toon({ map: wtex })); river.rotation.x = -Math.PI / 2; river.position.set(0, -0.25, -9); scene.add(river);
  const rocks = [];
  for (let i = 0; i < 26; i++) {
    const r = new THREE.Mesh(new THREE.IcosahedronGeometry(0.25 + 0.35 * hash(i, 1, 4), 0), color(['#aba1ac', '#817788', '#d1c9cb'][i % 3]));
    r.position.set(-14 + 28 * hash(i, 2, 4), -0.2, -6.2 - 5.6 * (i % 2) - 0.6 * hash(i, 3, 4)); r.scale.y = 0.55; r.castShadow = true; scene.add(r); rocks.push(r);
  }
  const foamN = 60, foamPos = new Float32Array(foamN * 3);                 // schiuma bianca che scorre (periodo 5 s)
  const foamGeo = new THREE.BufferGeometry(); foamGeo.setAttribute('position', new THREE.BufferAttribute(foamPos, 3));
  const foam = new THREE.Points(foamGeo, new THREE.PointsMaterial({ color: new THREE.Color('#ffffff'), size: 2, sizeAttenuation: false }));
  foam.userData.noNormals = true; foam.frustumCulled = false; scene.add(foam);
  const bank = new THREE.Mesh(new THREE.PlaneGeometry(200, 40), tm(TEX.meadow(), [60, 12])); bank.rotation.x = -Math.PI / 2; bank.position.set(0, -0.2, -32); scene.add(bank);
  // abeti (coni a strati) e pini, più fitti dietro il fiume
  const fir = (x, z, h) => {
    const g = new THREE.Group(); g.position.set(x, -0.2, z); scene.add(g);
    C(0.12 * h / 6, 0.18 * h / 6, h * 0.25, 5, mat('wood'), 0, h * 0.12, 0, g);
    for (let k = 0; k < 4; k++) {
      const c = new THREE.Mesh(new THREE.ConeGeometry(h * (0.28 - k * 0.05), h * 0.38, 7).toNonIndexed(), color(k % 2 ? '#1e3a24' : '#25552b'));
      c.geometry.computeVertexNormals(); c.position.y = h * (0.35 + k * 0.17); c.castShadow = true; g.add(c);
    }
    return g;
  };
  const firs = [];
  for (let i = 0; i < 55; i++) { const z = -13 - 30 * hash(i, 1, 7); firs.push(fir(-40 + 80 * hash(i, 2, 7), z, 5 + 7 * hash(i, 3, 7))); }
  for (const [x, z] of [[-6.5, -2.5], [6.8, -3.5], [-7.5, 1.5], [7.5, 0.5]]) firs.push(fir(x, z, 7.5));
  // montagne innevate lontane
  for (let i = 0; i < 9; i++) {
    const h = 60 + 70 * hash(i, 4, 2), x = -260 + i * 65, z = -260 - 60 * hash(i, 5, 2);
    const m = new THREE.Mesh(new THREE.ConeGeometry(70 + 30 * hash(i, 6, 2), h, 6).toNonIndexed(), color('#6e6676')); m.geometry.computeVertexNormals();
    m.position.set(x, h / 2 - 20, z); m.rotation.y = i; scene.add(m);
    const snow = new THREE.Mesh(new THREE.ConeGeometry((70 + 30 * hash(i, 6, 2)) * 0.36, h * 0.36, 6).toNonIndexed(), color('#f4f0ee')); snow.geometry.computeVertexNormals();
    snow.position.set(x, h - 20 - h * 0.18 + 0.5, z); snow.rotation.y = i; scene.add(snow);
  }
  const clouds = [];
  for (let i = 0; i < 6; i++) { const c = cloud(THREE, 80, 14, 'bianco', i + 4, 0.65); c.userData.b = [-300 + i * 110, 90 + 15 * (i % 3), -500]; scene.add(c); clouds.push(c); }
  const birds = [];
  for (let i = 0; i < 6; i++) {
    const g = new THREE.Group();
    for (const sd of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.06, 0.18), color('#202755')); w.geometry.translate(sd * 0.3, 0, 0); g.add(w); }
    g.userData.noNormals = true; scene.add(g); birds.push(g);
  }
  // ---------------- chalet (bar) a destra con balcone fiorito, insegna senza scritte, ombrelloni
  const chalet = new THREE.Group(); chalet.position.set(6.2, 0, -0.5); chalet.rotation.y = -0.5; scene.add(chalet);
  B(5, 3.2, 5, tm(TEX.logs(), [4, 3]), 0, 1.6, 0, chalet);
  B(5.2, 1.2, 5.2, toon({ map: TEX.plaster('crema') }), 0, 3.8, 0, chalet);
  for (const sd of [-1, 1]) { const r = B(6.4, 0.2, 3.4, mat('wood', [4, 2]), 0, 5.2, sd * 1.4, chalet); r.rotation.x = sd * 0.6; }
  B(5.4, 0.12, 1.2, mat('wood'), 0, 3.25, 3.0, chalet);
  for (let i = 0; i < 6; i++) { B(0.05, 0.6, 0.05, mat('wood'), -2.5 + i, 3.6, 3.55, chalet); }
  for (let i = 0; i < 5; i++) { const f = C(0.2, 0.15, 0.25, 7, mat('wood'), -2 + i, 3.45, 3.5, chalet); for (let k = 0; k < 3; k++) { const fl = new THREE.Mesh(new THREE.IcosahedronGeometry(0.1, 0), color(k % 2 ? '#d23424' : '#e99a9d')); fl.position.set(-2.1 + i + k * 0.1, 3.65, 3.5); chalet.add(fl); } }
  B(1.3, 2.1, 0.1, color('#3e171e'), -1, 1.05, 2.51, chalet);
  for (const x of [0.8, 1.8]) B(0.7, 0.8, 0.1, new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d') }), x, 1.7, 2.51, chalet).userData.practical = 'window';
  // luci della città per lo stile v2 (spente in v1: intensità 0; le accende la scheda luce del cielo)
  for (const [x, y, z, b] of [[0, 2.3, 0.6, 7], [5.2, 2.6, 1.6, 10], [-2.6, 2.2, -1.8, 6]]) {
    const L = new THREE.PointLight(0xffc870, 0, 9, 1.4); L.position.set(x, y, z); L.userData = { practical: 'lamp', base: b }; scene.add(L);
  }
  const sign = B(1.2, 0.5, 0.08, mat('wood'), 0.4, 2.7, 2.6, chalet);
  // bancone esterno con cameriere
  B(2.2, 1.05, 0.6, mat('wood', [3, 2]), 0.3, 0.52, 3.3, chalet);
  // ombrelloni a strisce
  const umbrellas = [];
  for (const [x, z, a] of [[-2.6, -1.8, 'pomodoro'], [2.5, -2.4, 'olio'], [0.2, -3.6, 'pomodoro']]) {
    C(0.03, 0.03, 2.4, 6, color('#d1c9cb'), x, 1.2, z);
    const u = new THREE.Mesh(new THREE.ConeGeometry(1.2, 0.45, 10, 1, true), toon({ map: TEX.stripes(a), side: THREE.DoubleSide })); u.position.set(x, 2.45, z); u.castShadow = true; scene.add(u); umbrellas.push(u);
  }
  // ---------------- tavolino dei protagonisti, sedie, boccali
  const TOP = 0.75;
  const table = (x, z, r = 0.45, cloth = true) => {
    C(r, r, 0.04, 14, cloth ? tm(TEX.checks(), [3, 3]) : mat('wood'), x, TOP - 0.02, z);
    C(0.04, 0.04, TOP, 6, color('#3a3440'), x, TOP / 2, z); C(0.22, 0.25, 0.03, 8, color('#3a3440'), x, 0.015, z);
  };
  const chair = (x, z, ry) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g);
    B(0.42, 0.05, 0.42, mat('wood', [1, 1]), 0, 0.45, 0, g);
    for (const [a, b] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) B(0.04, 0.45, 0.04, mat('wood'), a, 0.225, b, g);
    B(0.42, 0.5, 0.05, mat('wood', [1, 1]), 0, 0.72, -0.19, g);
    return g;
  };
  table(0, 0);
  const mug = (hex = '#f4c63c') => {
    const g = new THREE.Group(); scene.add(g);
    const gl = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.044, 0.15, 10), new THREE.MeshBasicMaterial({ color: new THREE.Color('#d8eef4') })); gl.position.y = 0.075; g.add(gl);
    C(0.043, 0.04, 0.12, 10, toon({ color: new THREE.Color(hex), emissive: new THREE.Color('#5a3a00') }), 0, 0.064, 0, g);
    C(0.049, 0.047, 0.035, 10, color('#fff6ec'), 0, 0.14, 0, g);
    const h = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.01, 4, 8, Math.PI), new THREE.MeshBasicMaterial({ color: new THREE.Color('#d8eef4') })); h.rotation.z = -Math.PI / 2; h.position.set(0.05, 0.08, 0); g.add(h);
    return g;
  };
  // altri tavoli con clienti seduti (figure a blocchi con gambe piegate), cameriere, passanti lungo il fiume
  const people = [];
  const seated = (seed, x, z, ry) => { const f = walker(seed, 0.95); f.position.set(x, -0.2, z); f.rotation.y = ry; scene.add(f); f.traverse(o => { if (o.isMesh && o.position.y < 0.9 && o.position.y > 0.4) o.rotation.x = -1.4; }); people.push({ f, mode: 'sit', ph: seed }); return f; };
  for (const [x, z] of [[-2.6, -1.8], [2.5, -2.4], [0.2, -3.6]]) {
    table(x, z, 0.45, false); chair(x - 0.6, z, Math.PI / 2); chair(x + 0.6, z, -Math.PI / 2);
    seated(40 + people.length, x - 0.62, z, Math.PI / 2); seated(41 + people.length, x + 0.62, z, -Math.PI / 2);
    const m1 = mug(); m1.position.set(x - 0.2, TOP, z); const m2 = mug(); m2.position.set(x + 0.2, TOP, z);
  }
  const waiter = walker(77, 1.0); scene.add(waiter); people.push({ f: waiter, mode: 'waiter' });
  B(0.3, 0.02, 0.3, color('#cac4cc'), 0.25, 1.35, 0.2, waiter);
  for (let i = 0; i < 6; i++) { const f = walker(60 + i, 1.0); scene.add(f); people.push({ f, mode: 'walk', lane: -6.0 - (i % 2) * 0.6 - (i % 3) * 5.6, dir: i % 2 ? 1 : -1, off: i * 4.3 }); }

  // ---------------- protagonisti
  const S = 0.95;
  const mw = createWolfSDF({ outfit: 'gangster' }); const WB = mw.bones;
  mw.root.scale.setScalar(S); scene.add(mw.root);
  const WOLF = { x: -0.6, z: 0.0, ry: 1.0 };
  chair(WOLF.x, WOLF.z, Math.PI / 2);
  mw.root.position.set(WOLF.x - 0.05, 0.13, WOLF.z); mw.root.rotation.y = WOLF.ry;
  const sit = { legR_up: [-1.45, 0, 0.12], legR_lo: [1.35, 0, 0], legL_up: [-1.45, 0, -0.12], legL_lo: [1.35, 0, 0], footR: [0.1, 0, 0], footL: [0.1, 0, 0] };
  // amica: figura a blocchi con articolazioni (braccia a due segmenti, testa, mascella), seduta di fronte
  const fr = new THREE.Group(); scene.add(fr);
  const FR = { x: 0.58, z: 0.0, ry: -1.05 }, FS = 0.82;
  chair(FR.x, FR.z, -Math.PI / 2);
  fr.position.set(FR.x, 0, FR.z); fr.rotation.y = FR.ry; fr.scale.setScalar(FS);
  const skin = color('#e49e74'), shirt = color('#4994c6'), jeans = color('#2a406e'), hair = color('#4b2c0f');
  const torsoF = new THREE.Group(); torsoF.position.y = 0.5; fr.add(torsoF);
  B(0.34, 0.5, 0.22, shirt, 0, 0.27, 0, torsoF);
  for (const sd of [-1, 1]) { const th = B(0.15, 0.13, 0.42, jeans, sd * 0.09, 0.0, 0.17, fr); th.position.y = 0.5; const sh = B(0.13, 0.45, 0.13, jeans, sd * 0.09, 0.25, 0.37, fr); B(0.14, 0.06, 0.2, color('#3e171e'), sd * 0.09, 0.03, 0.42, fr); }
  const headF = new THREE.Group(); headF.position.y = 0.6; torsoF.add(headF);
  B(0.24, 0.27, 0.24, skin, 0, 0.12, 0, headF);
  B(0.27, 0.12, 0.27, hair, 0, 0.27, -0.01, headF); B(0.27, 0.3, 0.1, hair, 0, 0.12, -0.1, headF);   // capelli e coda
  const pony = B(0.08, 0.22, 0.08, hair, 0, 0.12, -0.2, headF);
  for (const sd of [-1, 1]) { B(0.035, 0.04, 0.01, color('#1c1512'), sd * 0.055, 0.15, 0.125, headF); B(0.06, 0.015, 0.01, hair, sd * 0.055, 0.195, 0.125, headF); B(0.03, 0.03, 0.01, color('#e99a9d'), sd * 0.085, 0.09, 0.124, headF); }
  B(0.04, 0.05, 0.04, skin, 0, 0.11, 0.135, headF); B(0.06, 0.22, 0.26, hair, -0.13, 0.13, -0.01, headF); B(0.06, 0.22, 0.26, hair, 0.13, 0.13, -0.01, headF);
  const mouthF = B(0.08, 0.02, 0.01, color('#6e201c'), 0, 0.05, 0.125, headF);
  B(0.22, 0.06, 0.05, color('#f4d13c'), 0, 0.38 - 0.13, -0.02, headF);                 // fascia gialla nei capelli
  const armsF = [];
  for (const sd of [-1, 1]) {
    const up = new THREE.Group(); up.position.set(sd * 0.21, 0.48, 0); torsoF.add(up);
    B(0.09, 0.27, 0.09, shirt, 0, -0.13, 0, up);
    const lo = new THREE.Group(); lo.position.y = -0.27; up.add(lo);
    B(0.08, 0.25, 0.08, skin, 0, -0.12, 0, lo);
    armsF.push({ up, lo });
  }
  // boccali dei protagonisti
  const mugW = mug(), mugF = mug('#e0a020');
  const wolfMugRest = new THREE.Vector3(-0.24, TOP, 0.1), frMugRest = new THREE.Vector3(0.22, TOP, 0.1);
  const CLINK = new THREE.Vector3(0.04, 1.0, 0.12);

  // ---------------- regia (5 s, tutto torna uguale a t = 5)
  const T = spec.beats || {};
  const tW1 = T.w1 || [0.15, 2.5], tF1 = T.f1 || [2.55, 4.17], tCl = T.clink || 3.7;
  const env = spec.mouth_env || [], envB = spec.mouth_env_b || [];
  const v3 = new THREE.Vector3(), V = (a) => new THREE.Vector3(...a);
  function update(t, tau) {
    const tt = ((tau % P) + P) % P;
    // lupo: posa seduta + respiro + gesti mentre parla
    mw.pose({ ...sit, tail1: [0, 0.5, 0.3], tail2: [0, 0.3, 0.1] });
    const br = Math.sin(tt * W0 * 2);
    WB.spine.rotation.x = -0.06 + 0.02 * br;
    const talkW = track([[0, 0], [0.1, 1], [2.3, 1], [2.6, 0], [5, 0]], t);
    WB.head.rotation.set(-0.05 + 0.06 * Math.sin(t * 7) * talkW, -0.15 + 0.1 * talkW, 0.08 * Math.sin(t * 3.1) * talkW);
    const laugh = track([[2.3, 0], [2.5, 1], [3.0, 1], [3.2, 0]], t);
    WB.head.rotation.x -= 0.15 * laugh * Math.abs(Math.sin(t * 14));
    const fi = Math.round(t * 30);
    const jaw = env[fi] || 0;
    mw.face({ jaw: Math.max(jaw, laugh * 0.5 * Math.abs(Math.sin(t * 14))), brows: [0.4 + 0.5 * talkW * Math.max(0, Math.sin(t * 5)), 0.3 + 0.4 * talkW],
      lids: [track([[3.95, 0], [4.1, 1], [4.4, 1], [4.55, 0]], t), track([[3.95, 0], [4.1, 1], [4.4, 1], [4.55, 0]], t)], ears: 0.3 + 0.5 * laugh });
    // braccia del lupo: sinistra (+1) tiene il boccale; destra (-1) gesticola mentre racconta
    mw.root.updateMatrixWorld(true);
    const L = a => mw.root.localToWorld(V(a));
    const lift = track([[0, 0], [2.6, 0], [3.25, 1], [3.8, 1], [4.05, 2], [4.4, 2], [4.85, 0], [5, 0]], t);   // 0 tavolo, 1 cin cin, 2 sorso
    const mouthPt = L([-0.02, 0.98, 0.42]);
    const mW = lift <= 1 ? wolfMugRest.clone().lerp(CLINK.clone().add(new THREE.Vector3(-0.07, 0, 0)), lift) : CLINK.clone().add(new THREE.Vector3(-0.07, 0, 0)).lerp(mouthPt.clone().add(new THREE.Vector3(0, -0.1, 0)), lift - 1);
    if (Math.abs(t - tCl) < 0.08) mW.x += 0.012 * (1 - Math.abs(t - tCl) / 0.08);
    mugW.position.copy(mW); mugW.rotation.set(0, 0, lift > 1 ? 0.6 * (lift - 1) : 0);
    mw.reach(1, mW.clone().add(new THREE.Vector3(0.0, 0.08, 0.06)), new THREE.Vector3(0.6, -0.6, -0.5).applyQuaternion(mw.root.quaternion));
    const gest = L([-0.32 + 0.06 * Math.sin(t * 6), 0.9 + 0.08 * Math.sin(t * 4.3), 0.42]);
    const restR = L([-0.28, 0.72, 0.38]);
    mw.reach(-1, restR.lerp(gest, talkW), new THREE.Vector3(-0.6, -0.6, -0.5).applyQuaternion(mw.root.quaternion));
    // amica: ascolta, ride (si piega e batte la mano sul tavolo), cin cin, sorso
    const fl = track([[0, 0], [2.7, 0], [3.3, 1], [3.8, 1], [4.05, 2], [4.45, 2], [4.9, 0], [5, 0]], t);
    const lF = track([[2.3, 0], [2.45, 1], [3.05, 1], [3.2, 0]], t);
    torsoF.rotation.x = 0.05 + 0.25 * lF * Math.abs(Math.sin(t * 12)) - 0.03 * br;
    headF.rotation.set(-0.1 * lF + 0.05 * Math.sin(tt * W0 * 2), 0.15 + 0.05 * Math.sin(tt * W0), 0.06 * Math.sin(tt * W0 * 3));
    pony.rotation.x = 0.2 * Math.sin(t * 9) * lF;
    const jb = envB[fi] || 0; mouthF.scale.set(1, 1 + 4 * jb + 1.5 * lF * Math.abs(Math.sin(t * 14)), 1);
    const frMouth = fr.localToWorld(new THREE.Vector3(0, 1.17, 0.25));
    fr.updateMatrixWorld(true);
    const mF = fl <= 1 ? frMugRest.clone().lerp(CLINK.clone().add(new THREE.Vector3(0.07, 0, 0)), fl) : CLINK.clone().add(new THREE.Vector3(0.07, 0, 0)).lerp(frMouth.clone().add(new THREE.Vector3(0, -0.1, 0)), fl - 1);
    mugF.position.copy(mF); mugF.rotation.set(0, Math.PI, fl > 1 ? 0.6 * (fl - 1) : 0);
    // braccia dell'amica (cinematica semplice: guarda il bersaglio)
    const aimArm = (arm, target) => {                         // IK a due ossa (gomito in basso e indietro)
      arm.up.parent.updateMatrixWorld(true);
      const a = 0.27 * FS, b = 0.27 * FS;
      const S = arm.up.getWorldPosition(new THREE.Vector3());
      const D = target.clone().sub(S), d = Math.min(D.length(), (a + b) * 0.999), dir = D.normalize();
      const pole = new THREE.Vector3(0, -1, 0).add(fr.localToWorld(new THREE.Vector3(0, 0, -1)).sub(fr.position).multiplyScalar(0.6));
      const axis = new THREE.Vector3().crossVectors(dir, pole).normalize();
      const alpha = Math.acos(Math.min(1, (a * a + d * d - b * b) / (2 * a * d)));
      const upDir = dir.clone().applyAxisAngle(axis, -alpha);
      const E = S.clone().addScaledVector(upDir, a), loDir = S.clone().addScaledVector(dir, d).sub(E).normalize();
      const down = new THREE.Vector3(0, -1, 0);
      const qUp = new THREE.Quaternion().setFromUnitVectors(down, upDir);
      arm.up.quaternion.copy(arm.up.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(qUp));
      arm.lo.quaternion.copy(qUp.clone().invert().multiply(new THREE.Quaternion().setFromUnitVectors(down, loDir)));
    };
    aimArm(armsF[0], mF.clone().add(new THREE.Vector3(0, 0.06, 0)));
    armsF[0].lo.updateMatrixWorld(true);
    mugF.position.copy(armsF[0].lo.localToWorld(new THREE.Vector3(0, -0.25, 0.0))).add(new THREE.Vector3(0, -0.07, 0));
    const slap = lF * Math.abs(Math.sin(t * 12));
    aimArm(armsF[1], fr.localToWorld(new THREE.Vector3(-0.12, 0.85 + 0.12 * slap, 0.4)));
    // ambiente vivo (periodico in 5 s)
    wtex.offset.set((tt / P) % 1, 0);
    for (let i = 0; i < foamN; i++) {
      const ph = ((tt / P) + i / foamN) % 1;
      foamPos.set([-30 + 60 * ((hash(i, 1, 9) + ph) % 1), -0.22, -6.5 - 5 * hash(i, 2, 9)], i * 3);
    }
    foamGeo.attributes.position.needsUpdate = true;
    clouds.forEach((c, i) => { const [bx, by, bz] = c.userData.b; c.position.set(((bx + tt / P * 660 + 330) % 660 + 660) % 660 - 330, by, bz); });
    birds.forEach((g, i) => {
      const a = tt * W0 + i * 0.9;
      g.position.set(-8 + Math.cos(a) * (12 + i), 14 + Math.sin(a * 2 + i) + (i % 3), -25 + Math.sin(a) * 8);
      g.rotation.y = -a; const f = Math.sin(tt * W0 * 10 + i) * 0.7; g.children[0].rotation.z = f; g.children[1].rotation.z = -f;
    });
    umbrellas.forEach((u, i) => { u.rotation.z = 0.02 * Math.sin(tt * W0 * 2 + i); });
    firs.forEach((g, i) => { g.rotation.z = 0.01 * Math.sin(tt * W0 + i); });
    for (const p of people) {
      if (p.mode === 'walk') {
        const x = ((p.off + p.dir * tt / P * 8 + 40) % 16 + 16) % 16 - 8;
        p.f.position.set(x * 1.6, -0.25, p.lane); p.f.rotation.y = p.dir > 0 ? Math.PI / 2 : -Math.PI / 2; p.f.userData.animate(tt * 2 / P * 4);
      } else if (p.mode === 'waiter') {
        const k = (1 - Math.cos(tt * W0)) / 2;
        p.f.position.set(4.4 - 2.2 * k, 0, 1.6 - 1.2 * k); p.f.rotation.y = -1.2 + 2.4 * (tt > P / 2 ? 1 : 0) * 0 + (tt < P / 2 ? -0.3 : 2.6); p.f.userData.animate(tt * 2 / P * 5);
      } else {
        p.f.rotation.z = 0.03 * Math.sin(tt * W0 * 2 + p.ph);
      }
    }
    // camera: lieve avvicinamento e ritorno, piccola orbita (loop esatto)
    const k = (1 - Math.cos(tt * W0)) / 2;
    const ang = 0.14 * Math.sin(tt * W0);
    const R = 3.4 - 0.5 * k;
    camera.position.set(Math.sin(ang) * R - 0.08, 1.2 - 0.04 * k, Math.cos(ang) * R);
    camera.lookAt(-0.08, 0.86, 0);
    const bp = (tt % 0.5) / 0.5;
    camera.fov = 2 * Math.atan(18 / 34) * 180 / Math.PI - 0.6 * (bp < 0.12 ? Math.sin(Math.PI / 2 * bp / 0.12) : Math.exp(-(bp - 0.12) * 7) * (1 - bp) ** 0.3);
    camera.updateProjectionMatrix();
  }
  const anchors = { wolfHead: new THREE.Object3D(), friendHead: new THREE.Object3D(), mugs: new THREE.Object3D() };
  WB.head.add(anchors.wolfHead); anchors.wolfHead.position.y = 0.45;
  headF.add(anchors.friendHead); anchors.friendHead.position.y = 0.42;
  scene.add(anchors.mugs); anchors.mugs.position.copy(CLINK).add(new THREE.Vector3(0, 0.15, 0));
  return {
    scene, camera, anchors, paletteAdd: WOLF_COLORS,
    post: { fogColor: [0.86, 0.93, 0.98], fogNear: 25, fogFar: 400, fogSteps: 4, fogMax: 0.55, sat: 1.15, ditherBias: 0.55, dither: 1.0 },
    update,
  };
}
