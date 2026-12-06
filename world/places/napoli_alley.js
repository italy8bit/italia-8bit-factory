// QUARTIERI SPAGNOLI all'alba: vicolo stretto in salita dietro il lupo gangster (prova del personaggio, 5 s).
// Il lupo è all'origine e guarda la camera (+z); il vicolo sale verso -z. Teleobiettivo 80 mm: lo sfondo è
// "schiacciato", la profondità è resa dalla foschia a gradini. Tutte le animazioni sono periodiche in 5 s (loop).
import * as THREE from '../vendor/three/three.module.js';
import { skyDome, cloud, TEX, toon, hash, smooth, pixelTexture } from '../lib/pixel.js';
import { mat, color } from '../lib/kit.js';
import { createMascot, MASCOT_COLORS } from '../lib/mascot.js';
import { walker } from '../lib/people.js';

const P = 5.0, W0 = 2 * Math.PI / P;                 // periodo del loop
const clamp01 = x => Math.min(1, Math.max(0, x));
const sstep = x => { x = clamp01(x); return x * x * x * (x * (x * 6 - 15) + 10); };     // smootherstep
const EASES = { io: sstep, out: x => 1 - (1 - clamp01(x)) ** 3, in: x => clamp01(x) ** 3, lin: clamp01,
  back: x => { x = clamp01(x); const c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; } };
function track(keys, t) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, a] = keys[i], [t1, b, e] = keys[i + 1];
    if (t < t1) { const k = (EASES[e || 'io'])((t - t0) / (t1 - t0)); return Array.isArray(a) ? a.map((v, j) => v + (b[j] - v) * k) : a + (b - a) * k; }
  }
  return keys[keys.length - 1][1];
}

TEX.lava = () => pixelTexture(32, (x, y) => {           // basoli di pietra lavica con riflessi
  const cx = Math.floor(x / 8), cy = Math.floor((y + (cx % 2) * 4) / 8), fx = x % 8, fy = (y + (cx % 2) * 4) % 8;
  if (fx === 0 || fy === 0) return ['notte', 0.05];
  const shine = (fx === 2 && fy < 4) || (hash(cx, cy, 4) > 0.75 && fy === 2 && fx < 6);
  return ['grigi', 0.12 + 0.12 * hash(cx, cy, 3) + (shine ? 0.35 : 0)];
});
TEX.napFacade = (ramp = 'limone', seed = 1) => pixelTexture(32, (x, y) => {   // facciata: finestra con persiane verdi e intonaco scrostato
  const wx = x % 16, wy = y % 32;
  if (wx >= 4 && wx <= 11 && wy >= 6 && wy <= 24) {
    if (wx === 4 || wx === 11) return ['persiana', 0.3];
    if (wx <= 6 || wx >= 9) return ['persiana', (wy % 3 === 0) ? 0.25 : 0.6];         // persiane socchiuse
    return ['notte', 0.18];
  }
  if (wy === 25 && wx >= 3 && wx <= 12) return ['pietra', 0.75];                          // davanzale
  const peel = smooth(x, y, 7, seed) > 0.72;                                                // intonaco scrostato: mattoni
  if (peel) return ['muro', ((y % 3 === 0) || ((x + (Math.floor(y / 3) % 2) * 2) % 5 === 0)) ? 0.3 : 0.45];
  return [ramp, 0.5 + 0.08 * (smooth(x, y, 9, seed + 3) - 0.5) + (hash(x, y, seed) > 0.95 ? 0.08 : 0)];
});

export async function create(spec, { W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(25.4, W / H, 0.1, 900);
  const sky = skyDome('alba', { sunDir: new THREE.Vector3(-0.15, 0.12, -1), hor: 0.98, top: 0.08 });
  sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(0xb8a0d8, 0x2a6a6a, 1.15));           // ombra fresca lilla-teal
  const sun = new THREE.DirectionalLight(0xffc888, 2.6);                     // sole basso dal fondo del vicolo
  sun.position.set(-14, 16, -90); sun.target.position.set(0, 0, -20); scene.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0008;
  Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 40, bottom: -10, near: 1, far: 200 });
  scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffe6c8, 1.9); fill.position.set(-2.5, 3.5, 6); scene.add(fill);   // luce principale sul lupo (il sole dal fondo fa da luce di bordo)

  const B = (w, h, d, m, x, y, z, p = scene) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  const C = (rt, rb, h, seg, m, x, y, z, p = scene) => { const g = new THREE.CylinderGeometry(rt, rb, h, seg).toNonIndexed(); g.computeVertexNormals(); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  const tm = (t, rep) => { t.repeat.set(rep[0], rep[1]); return toon({ map: t }); };
  const SLOPE = 0.075, gy = z => Math.max(0, -z) * SLOPE;                     // il vicolo sale verso -z
  const HW = 2.6;                                                             // mezza larghezza del vicolo

  // terreno in salita (basoli) e marciapiedi
  const gGeo = new THREE.PlaneGeometry(2 * HW, 110, 1, 55); gGeo.rotateX(-Math.PI / 2);
  const gp = gGeo.attributes.position;
  for (let i = 0; i < gp.count; i++) { const z = gp.getZ(i) - 45; gp.setZ(i, z); gp.setY(i, gy(z)); }
  gGeo.computeVertexNormals();
  const ground = new THREE.Mesh(gGeo, tm(TEX.lava(), [3, 70])); ground.receiveShadow = true; scene.add(ground);

  // palazzi di 5-6 piani ai due lati, con un vicolo trasversale a z -46..-50
  const ramps = ['limone', 'ocra', 'rosa', 'pomodoro', 'ocra', 'limone', 'rosa', 'crema'];
  const slabs = [], rails = [], bars = [], pots = [], flowers = [];
  let k = 0;
  for (const sd of [-1, 1]) {
    let z = 6;
    while (z > -78) {
      const w = 6 + 3 * hash(k, 2, 5);
      const zc = z - w / 2;
      if (zc < -45.5 && zc > -51) { z -= w; continue; }                     // incrocio
      const floors = 5 + (hash(k, 3, 5) > 0.5 ? 1 : 0), fh = 3.3, h = floors * fh + 1.2;
      const base = gy(zc) - 1.2;
      const t = TEX.napFacade(ramps[k % ramps.length], k + 1); t.repeat.set(w / 3, h / 6.6);
      const bld = new THREE.Mesh(new THREE.BoxGeometry(6, h, w), toon({ map: t }));
      bld.position.set(sd * (HW + 3), base + h / 2, zc); bld.castShadow = bld.receiveShadow = true; scene.add(bld);
      B(6.3, 0.5, w + 0.3, color('#a17363'), sd * (HW + 3), base + h + 0.25, zc);      // cornicione
      // balconcini con ringhiera in ferro e vasi (dal 1° piano in su)
      const cols = Math.max(1, Math.floor(w / 3));
      for (let f = 1; f < floors; f++) for (let c = 0; c < cols; c++) {
        if (hash(k, f * 7 + c, 9) < 0.35) continue;
        const bz = zc - w / 2 + (c + 0.5) * (w / cols), by = base + 1.2 + f * fh + 0.05;
        slabs.push([sd * (HW - 0.35), by, bz]);
        rails.push([sd * (HW - 0.72), by + 0.95, bz]);
        for (let q = 0; q < 6; q++) bars.push([sd * (HW - 0.72), by + 0.5, bz - 0.7 + q * 0.28]);
        if (hash(k, f, c + 3) > 0.4) { pots.push([sd * (HW - 0.55), by + 0.2, bz - 0.45]); flowers.push([sd * (HW - 0.55), by + 0.45, bz - 0.45, hash(k, f, c) > 0.5]); }
      }
      z -= w; k++;
    }
  }
  const inst = (geo, m, list, fn) => {
    const im = new THREE.InstancedMesh(geo, m, list.length); const d = new THREE.Object3D();
    list.forEach((p, i) => { d.position.set(p[0], p[1], p[2]); d.rotation.set(0, 0, 0); d.scale.set(1, 1, 1); if (fn) fn(d, p, i); d.updateMatrix(); im.setMatrixAt(i, d.matrix); });
    im.castShadow = true; im.receiveShadow = true; scene.add(im); return im;
  };
  inst(new THREE.BoxGeometry(0.7, 0.12, 1.7), mat('travertine' in TEX ? 'travertine' : 'plaster'), slabs);
  inst(new THREE.BoxGeometry(0.05, 0.05, 1.7), color('#2a2228'), rails);
  inst(new THREE.BoxGeometry(0.03, 0.9, 0.03), color('#2a2228'), bars);
  inst(new THREE.CylinderGeometry(0.16, 0.12, 0.3, 7), color('#c05828'), pots);
  const fl = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.22, 0), toon({ color: 0xffffff }), flowers.length);
  const dd = new THREE.Object3D(), cc = new THREE.Color();
  flowers.forEach((p, i) => { dd.position.set(p[0], p[1], p[2]); dd.scale.set(1, 0.8, 1); dd.updateMatrix(); fl.setMatrixAt(i, dd.matrix); fl.setColorAt(i, cc.set(p[3] ? '#d23424' : '#367331')); });
  scene.add(fl);
  // piante cadenti (verdi) da alcuni balconi
  for (let i = 0; i < 10; i++) {
    const s = slabs[(i * 7) % slabs.length]; if (!s) break;
    const v = B(0.12, 1.2, 0.5, color('#25552b'), s[0] * 1.02, s[1] - 0.5, s[2] + 0.4); v.castShadow = false;
  }

  // panni stesi, bandiere italiane e bandierine, cavi
  const swing = [];
  const lineAt = (z, y, items) => {
    const ln = B(2 * HW, 0.025, 0.025, color('#3a3440'), 0, y, z); ln.castShadow = false;
    items.forEach(([x, w, h, hex], j) => {
      const g = new THREE.Group(); g.position.set(x, y, z); scene.add(g);
      B(w, h, 0.02, color(hex, { side: THREE.DoubleSide }), 0, -h / 2, 0, g);
      swing.push({ g, ph: j * 1.3 + z, amp: 0.18 });
    });
  };
  lineAt(-9, 6.6 + gy(-9), [[-1.6, 0.7, 0.9, '#fff6ec'], [-0.6, 0.5, 0.7, '#4994c6'], [0.5, 0.8, 0.6, '#e99a9d'], [1.5, 0.6, 0.9, '#fceb7d']]);
  lineAt(-16, 9.8 + gy(-16), [[-1.4, 0.9, 0.7, '#d23424'], [-0.2, 0.6, 0.8, '#fff6ec'], [1.0, 0.7, 0.5, '#7cba44'], [1.9, 0.4, 0.6, '#4994c6']]);
  lineAt(-27, 7.5 + gy(-27), [[-1.7, 0.6, 0.8, '#fff6ec'], [-0.7, 0.8, 0.6, '#f4d13c'], [0.6, 0.6, 0.9, '#c182a4'], [1.6, 0.7, 0.6, '#fff6ec']]);
  lineAt(-38, 11 + gy(-38), [[-1.2, 0.8, 0.7, '#4994c6'], [0.3, 0.7, 0.8, '#fff6ec'], [1.4, 0.6, 0.6, '#d23424']]);
  const flag = (x, y, z, s = 1) => {                                          // bandiera italiana tesa (verde, bianco, rosso)
    const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); scene.add(g);
    [['#367331', -0.45], ['#fff6ec', 0], ['#d23424', 0.45]].forEach(([hex, dx]) => B(0.45, 0.9, 0.02, color(hex, { side: THREE.DoubleSide }), dx, -0.45, 0, g));
    swing.push({ g, ph: x + z, amp: 0.1 }); return g;
  };
  flag(0.6, 8.6 + gy(-12), -12, 1.2); flag(-0.9, 12.4 + gy(-22), -22, 1.3); flag(0.4, 9.2 + gy(-33), -33, 1.4);
  for (const [z, y] of [[-6, 9.5], [-20, 7.4], [-31, 12.2], [-44, 9.0]]) {                    // bandierine e cavi a festone
    const yy = y + gy(z);
    for (let q = 0; q < 12; q++) {
      const x = -HW + 0.2 + q * (2 * HW - 0.4) / 11, sag = 0.55 * Math.sin(Math.PI * q / 11);
      const tri = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.34, 3), color(['#367331', '#fff6ec', '#d23424'][q % 3], { side: THREE.DoubleSide }));
      tri.position.set(x, yy - sag - 0.2, z); tri.rotation.set(0, 0, Math.PI); tri.scale.z = 0.15; scene.add(tri); swing.push({ g: tri, ph: q + z, amp: 0.25, spin: true });
    }
    const cable = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(-HW, yy, z), new THREE.Vector3(0, yy - 0.6, z), new THREE.Vector3(HW, yy, z)]), 10, 0.02, 3), color('#2a2228'));
    scene.add(cable);
    const cable2 = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(-HW, yy + 1.4, z - 2), new THREE.Vector3(0, yy + 0.7, z - 1), new THREE.Vector3(HW, yy + 1.2, z)]), 10, 0.015, 3), color('#2a2228'));
    scene.add(cable2);
  }

  // edicola votiva con lumino (parete destra)
  const edic = new THREE.Group(); edic.position.set(HW - 0.05, 2.2 + gy(-7), -7); scene.add(edic);
  B(0.2, 1.3, 1.0, color('#f4e1cd'), 0, 0, 0, edic);
  B(0.25, 0.15, 1.15, color('#a17363'), 0, 0.72, 0, edic);
  B(0.08, 0.9, 0.6, color('#4994c6'), -0.1, 0.05, 0, edic);
  B(0.06, 0.25, 0.14, color('#fff6ec'), -0.15, 0.1, 0, edic);
  const lumino = B(0.1, 0.14, 0.1, new THREE.MeshBasicMaterial({ color: new THREE.Color('#fcd27a') }), -0.2, -0.45, 0, edic);
  for (let q = 0; q < 4; q++) { const fw = new THREE.Mesh(new THREE.IcosahedronGeometry(0.07, 0), color(q % 2 ? '#d23424' : '#fff6ec')); fw.position.set(-0.2, -0.6, -0.35 + q * 0.23); edic.add(fw); }
  const lumLight = new THREE.PointLight(0xffb060, 1.2, 3, 2); lumLight.position.set(-0.4, -0.4, 0); edic.add(lumLight);

  // a terra: scooter, tavolino con due sedie e tazzine, carretto con limoni e arance, gatto sul gradino, piccioni
  const scooter = (col) => {
    const g = new THREE.Group();
    B(0.32, 0.4, 1.0, color(col), 0, 0.5, 0, g); B(0.3, 0.12, 0.55, color('#141010'), 0, 0.76, -0.15, g);
    B(0.3, 0.6, 0.18, color(col), 0, 0.75, 0.45, g); B(0.5, 0.05, 0.05, color('#2a2228'), 0, 1.1, 0.48, g);
    B(0.12, 0.1, 0.06, new THREE.MeshBasicMaterial({ color: new THREE.Color('#fff6ec') }), 0, 0.95, 0.56, g);
    for (const z of [-0.38, 0.42]) { const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.1, 10), color('#141010')); wh.rotation.z = Math.PI / 2; wh.position.set(0, 0.2, z); g.add(wh); }
    return g;
  };
  const sc1 = scooter('#d23424'); sc1.position.set(-1.7, gy(-5), -5); sc1.rotation.y = 0.25; scene.add(sc1);
  const tbl = new THREE.Group(); tbl.position.set(1.6, gy(-9.5), -9.5); scene.add(tbl);
  C(0.35, 0.35, 0.04, 10, color('#fff6ec'), 0, 0.74, 0, tbl); C(0.03, 0.03, 0.72, 6, color('#2a2228'), 0, 0.37, 0, tbl);
  for (const [x, z, ry] of [[0.55, 0.1, -1.6], [-0.1, 0.6, 3.1]]) {
    const ch = new THREE.Group(); ch.position.set(x, 0, z); ch.rotation.y = ry; tbl.add(ch);
    B(0.4, 0.04, 0.4, mat('wood'), 0, 0.45, 0, ch); B(0.4, 0.45, 0.04, mat('wood'), 0, 0.7, -0.18, ch);
    for (const [lx, lz] of [[-0.17, -0.17], [0.17, -0.17], [-0.17, 0.17], [0.17, 0.17]]) B(0.03, 0.45, 0.03, mat('wood'), lx, 0.22, lz, ch);
  }
  const cups = [];
  for (const [x, z] of [[0.1, -0.08], [-0.12, 0.1]]) { cups.push(C(0.04, 0.03, 0.06, 8, color('#fff6ec'), x, 0.79, z, tbl)); C(0.06, 0.06, 0.01, 8, color('#fff6ec'), x, 0.765, z, tbl); }
  const man = walker(7, 1.0); man.position.set(0.55, 0.0, 0.1); man.rotation.y = -1.6; tbl.add(man);
  const cart = new THREE.Group(); cart.position.set(-1.5, gy(-13), -13); cart.rotation.y = 0.15; scene.add(cart);
  B(1.0, 0.4, 1.8, mat('wood', [2, 2]), 0, 0.8, 0, cart);
  for (const z of [-0.6, 0.6]) { const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.08, 12), mat('wood')); wh.rotation.z = Math.PI / 2; wh.position.set(0.55, 0.4, z); cart.add(wh); }
  for (let q = 0; q < 4; q++) {
    const cz = -0.65 + q * 0.43;
    B(0.8, 0.18, 0.4, mat('wood'), 0, 1.1, cz, cart);
    for (let r = 0; r < 6; r++) { const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.07, 0), color(q % 2 ? '#f4d13c' : '#ee8049')); f.position.set(-0.25 + (r % 3) * 0.25, 1.24, cz - 0.1 + Math.floor(r / 3) * 0.2); cart.add(f); }
  }
  B(1.2, 0.04, 2.0, color('#d23424'), 0, 1.9, 0, cart);                       // tettuccio
  for (const [x, z] of [[-0.5, -0.9], [0.5, -0.9], [-0.5, 0.9], [0.5, 0.9]]) B(0.04, 0.8, 0.04, mat('wood'), x, 1.5, z, cart);
  const vendor = walker(12, 1.0); vendor.position.set(-0.85, 0, 0.3); vendor.rotation.y = 1.3; cart.add(vendor);
  const step = B(0.8, 0.25, 1.2, mat('travertine' in TEX ? 'travertine' : 'plaster'), HW - 0.4, gy(-4) + 0.12, -4);
  const cat = new THREE.Group(); cat.position.set(HW - 0.45, gy(-4) + 0.25, -4); cat.rotation.y = -1.2; scene.add(cat);
  B(0.18, 0.18, 0.38, color('#ee8049'), 0, 0.12, 0, cat); B(0.17, 0.15, 0.15, color('#ee8049'), 0, 0.27, 0.2, cat);
  for (const sd of [-1, 1]) { const e = new THREE.Mesh(new THREE.ConeGeometry(0.035, 0.08, 3), color('#ee8049')); e.position.set(sd * 0.05, 0.38, 0.2); cat.add(e); }
  const catTail = new THREE.Group(); catTail.position.set(0, 0.15, -0.18); cat.add(catTail);
  B(0.04, 0.04, 0.3, color('#d27c50'), 0, 0.08, -0.12, catTail).rotation.x = -0.6;
  const pigeons = [];
  for (let i = 0; i < 5; i++) {
    const p = new THREE.Group(); const z = -2.5 - i * 1.1; p.position.set(-0.9 + (i % 3) * 0.7, gy(z), z); p.rotation.y = i * 1.3; scene.add(p);
    B(0.12, 0.1, 0.24, color('#817788'), 0, 0.1, 0, p); const hd = B(0.07, 0.07, 0.08, color('#3a3440'), 0, 0.17, 0.12, p);
    pigeons.push({ p, hd, ph: i * 0.37 });
  }
  // nonna sul balcone con il paniere
  const nonnaY = 1.2 + 2 * 3.3 + gy(-15) - 1.2 + 0.05;
  const balc = B(0.7, 0.12, 1.7, color('#d0af90'), HW - 0.35, nonnaY, -15);
  const nonna = walker(21, 0.95); nonna.position.set(HW - 0.4, nonnaY + 0.06, -15); nonna.rotation.y = -Math.PI / 2; scene.add(nonna);
  B(0.3, 0.12, 0.3, color('#d1c9cb'), 0, 1.86, -0.02, nonna);                // capelli bianchi raccolti
  const rope = B(0.012, 1, 0.012, color('#fff6ec'), HW - 0.95, 0, -15);
  const basket = new THREE.Group(); scene.add(basket);
  C(0.18, 0.13, 0.22, 8, mat('wood'), 0, 0, 0, basket);
  // scooter che passa in lontananza nell'incrocio
  const far = scooter('#4994c6'); far.rotation.y = Math.PI / 2; scene.add(far);
  const rider = walker(33, 1.0); rider.position.set(0, 0.35, 0); far.add(rider); rider.userData.animate(0.25);

  // fondo del vicolo: cresta con case basse e il sole che entra
  for (let i = 0; i < 6; i++) { const b = B(4, 6 + 3 * hash(i, 1, 1), 5, color(['#f4d13c', '#e99a9d', '#ecac7e'][i % 3]), -6 + i * 2.5, gy(-85) + 2, -88 - (i % 2) * 6); }
  // nuvolette (2 livelli) e rondini
  const clouds = [];
  for (let i = 0; i < 6; i++) { const c = cloud(THREE, 30 + 12 * (i % 2), 6, 'alba', i + 4, 0.75); c.userData.b = [-60 + i * 25, 30 + (i % 2) * 10 + i * 2, -150 - (i % 2) * 60]; scene.add(c); clouds.push(c); }
  const swallows = [];
  for (let i = 0; i < 8; i++) {
    const g = new THREE.Group();
    for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.04, 0.12), color('#202755')); w.geometry.translate(s * 0.2, 0, 0); g.add(w); }
    g.userData.noNormals = true; scene.add(g); swallows.push(g);
  }
  // polvere dorata nella luce
  const dustN = 50, dustPos = new Float32Array(dustN * 3);
  const dustGeo = new THREE.BufferGeometry(); dustGeo.setAttribute('position', new THREE.BufferAttribute(dustPos, 3));
  const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ color: new THREE.Color('#fceb7d'), size: 1, sizeAttenuation: false }));
  dust.userData.noNormals = true; dust.frustumCulled = false; scene.add(dust);
  // vapore della tazzina
  const stN = 10, stPos = new Float32Array(stN * 3);
  const stGeo = new THREE.BufferGeometry(); stGeo.setAttribute('position', new THREE.BufferAttribute(stPos, 3));
  const steam = new THREE.Points(stGeo, new THREE.PointsMaterial({ color: new THREE.Color('#fff6ec'), size: 1, sizeAttenuation: false }));
  steam.userData.noNormals = true; steam.frustumCulled = false; scene.add(steam);
  // primo piano: vaso di gerani sul davanzale che entra da sinistra (grande e scuro)
  const fg = new THREE.Group(); fg.position.set(-0.27, 0.6, 1.95); scene.add(fg);
  B(0.7, 0.08, 0.5, color('#6a5a52'), 0.1, -0.06, 0, fg);
  C(0.15, 0.11, 0.26, 8, color('#7a3a2c'), 0, 0.12, 0, fg);
  const fgLeaves = [];
  for (let q = 0; q < 9; q++) {
    const lf = new THREE.Mesh(new THREE.IcosahedronGeometry(0.07, 0), color(q % 3 ? '#1e3a24' : '#7a141c'));
    lf.position.set(-0.12 + (q % 3) * 0.12, 0.3 + Math.floor(q / 3) * 0.07, (q % 2) * 0.05); fg.add(lf); fgLeaves.push(lf);
  }

  // ---------------- il lupo gangster
  const wolf = createMascot({ outfit: 'mafioso' }); scene.add(wolf.root);
  const spark = new THREE.Group(); scene.add(spark);                          // scintilla a 4 punte sul dente
  for (const r of [0, Math.PI / 2]) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.008, 0.004), new THREE.MeshBasicMaterial({ color: new THREE.Color('#ffffff') })); s.rotation.z = r; spark.add(s); }
  spark.userData.noNormals = true;

  // regia del lupo (tempi in secondi; tutto torna a riposo entro 4,9 s)
  const v3 = new THREE.Vector3();
  const R_REST = [-0.29, 0.5, 0.12], L_REST = [0.29, 0.5, 0.12];
  const L = (a) => wolf.root.localToWorld(new THREE.Vector3(...a));
  const onHead = (a) => { wolf.headScale.updateMatrixWorld(true); return wolf.headScale.localToWorld(new THREE.Vector3(...a)); };
  const BRIM = [-0.2, 0.22, 0.26], BRIDGE_UP = [0, 0.05, 0.3], BRIDGE_DN = [0, -0.02, 0.33];
  const rightKeys = [
    [0, () => L(R_REST), 'fist'], [1.0, () => L(R_REST)], [1.3, () => onHead(BRIM), 'two'], [1.75, () => onHead([BRIM[0] - 0.02, BRIM[1] - 0.02, BRIM[2]]), 'two'],
    [2.0, () => L([-0.22, 0.75, 0.3]), 'point'], [2.25, () => onHead(BRIDGE_UP), 'point'], [2.6, () => onHead(BRIDGE_DN), 'point'], [2.95, () => L(R_REST), 'fist'],
    [4.0, () => L(R_REST), 'fist'], [4.15, () => onHead(BRIDGE_DN), 'point'], [4.45, () => onHead(BRIDGE_UP), 'point'], [4.85, () => L(R_REST), 'fist'],
  ];
  const handAt = (keys, t) => {
    let i = 0; while (i < keys.length - 1 && keys[i + 1][0] <= t) i++;
    const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
    const k = b[0] > a[0] ? sstep((t - a[0]) / (b[0] - a[0])) : 0;
    const pa = a[1](), pb = b[1]();
    let kind = 'fist'; for (const kk of keys) if (kk[0] <= t && kk[2]) kind = kk[2];
    if (b[2] && k > 0.5) kind = b[2];
    return [pa.lerp(pb, k), kind];
  };
  const hop = t => { const p = (((t % 0.5) + 0.5) % 0.5) / 0.5; return p < 0.18 ? Math.sin(p / 0.18 * Math.PI) : 0; };   // saltello sul battito
  const camKeys = spec.camera || [[0, 0, 3.25], [1.0, 0, 3.0], [2.0, 8, 3.0], [3.0, 8.5, 2.95], [4.0, 8.5, 2.95], [4.9, 0, 3.25]];
  const punches = spec.punch || [1.5, 3.0];

  function update(t, tau) {
    const tt = ((tau % P) + P) % P;
    // --- lupo
    const hp = hop(t) * 0.02;
    wolf.root.position.set(0, hp, 0);
    const br = Math.sin(tt * W0 * 2);                                          // respiro (periodo 2,5 s)
    wolf.torso.scale.set(1 + 0.01 * br, 1 + 0.015 * br, 1 + 0.01 * br);
    const nod = track([[3.25, 0], [3.4, 0.14, 'out'], [3.7, 0]], t);
    const tilt = track([[1.2, 0], [1.5, 0.08], [1.9, 0]], t);
    wolf.neck.rotation.set(-0.06 + nod + tilt + 0.03 * hop(t), 0.07 * Math.sin(tt * W0), 0.05 * Math.sin(tt * W0 + 1));
    const grin = track([[3.0, 0], [3.25, 1, 'out'], [3.85, 1], [4.2, 0]], t);
    const sq = track([[3.0, 0], [3.1, -1, 'out'], [3.25, 1, 'out'], [3.45, 0]], t);              // squash and stretch ±6%
    wolf.headScale.scale.set(1 - 0.06 * sq * 0.5, 1 + 0.06 * sq, 1 - 0.06 * sq * 0.5);
    const browL = track([[1.4, 0], [1.55, 1, 'back'], [2.05, 1], [2.3, 0.3], [3.0, 0.3], [3.3, 0.6], [3.9, 0.6], [4.4, 0]], t);
    const blink = (t > 2.72 && t < 2.86) ? 1 : 0;
    const wink = track([[3.25, 0], [3.35, 1, 'out'], [3.6, 1], [3.72, 0]], t);
    wolf.face({ grin, crook: 1 - grin, brows: [browL, 0.05 + 0.25 * grin], lids: [Math.max(blink, wink), blink], look: [0, -0.1],
      ears: 0.2 + 0.2 * grin });
    wolf.glasses(track([[2.25, 0], [2.6, 1, 'out'], [4.15, 1], [4.45, 0, 'io']], t));
    wolf.hat.rotation.x = 0.1 + track([[1.3, 0], [1.5, 0.1, 'out'], [1.75, 0.06], [2.0, 0]], t);
    // parti morbide in ritardo (valori del tempo di 2-4 fotogrammi prima: niente memoria, il loop resta esatto)
    const lag = (fn, d) => fn(t - d);
    const tieSway = hop(((t - 0.1) % P + P) % P) * 0.9 + 0.05 * Math.sin((tt - 0.1) * W0 * 2);
    wolf.tiePivot.rotation.x = -0.05 - 0.12 * tieSway; wolf.tiePivot.rotation.z = 0.04 * Math.sin((tt - 0.1) * W0 * 2);
    for (const ea of wolf.ears) ea.p.rotation.z += -ea.sd * 0.06 * lag(x => hop(((x % P) + P) % P), 0.08);
    wolf.tail.rotation.z = 0.15 * Math.sin((tt - 0.12) * W0 * 2);
    // mani
    wolf.root.updateMatrixWorld(true);
    const [pr, kr] = handAt(rightKeys, t);
    wolf.reach(0, pr, new THREE.Vector3(-0.8, -0.4, -0.4));
    wolf.hand(0, kr, kr === 'fist' ? 0 : 0.2);
    wolf.reach(1, L(L_REST), new THREE.Vector3(0.8, -0.4, -0.4)); wolf.hand(1, 'fist');
    // scintilla sul dente
    const sp = track([[3.3, 0], [3.38, 1, 'out'], [3.6, 0]], t);
    spark.visible = sp > 0.02;
    wolf.toothSpark.updateMatrixWorld(true); wolf.toothSpark.getWorldPosition(v3);
    spark.position.copy(v3).add(new THREE.Vector3(0, 0, 0.02)); spark.scale.setScalar(sp); spark.rotation.z = sp * 0.6;
    spark.quaternion.copy(camera.quaternion).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), sp * 0.6));

    // --- ambiente (tutto periodico in 5 s)
    for (const s of swing) { if (s.spin) s.g.rotation.x = s.amp * Math.sin(tt * W0 * 2 + s.ph); else s.g.rotation.x = s.amp * Math.sin(tt * W0 * 2 + s.ph); }
    lumino.scale.y = 0.85 + 0.2 * Math.abs(Math.sin(tt * W0 * 8)); lumLight.intensity = 1.0 + 0.3 * Math.sin(tt * W0 * 6);
    pigeons.forEach(({ hd, ph }) => { hd.position.y = 0.17 - 0.08 * Math.max(0, Math.sin(tt * W0 * 6 + ph * 10)); });
    catTail.rotation.y = 0.5 * Math.sin(tt * W0 * 2);
    const bk = (1 - Math.cos(tt * W0)) / 2;                                   // il paniere scende piano e risale
    const by = nonnaY - 0.6 - 3.2 * bk;
    basket.position.set(HW - 0.95, by, -15); rope.scale.y = nonnaY - by; rope.position.y = (nonnaY + by) / 2;
    nonna.userData.animate(0.1 * Math.sin(tt * W0));
    man.userData.animate(0); cups[0].position.y = 0.79 + 0.2 * Math.max(0, Math.sin(tt * W0 * 2));
    vendor.userData.animate(0.15 * Math.sin(tt * W0 * 4));
    far.position.set(-8 + 16 * (tt / P), gy(-48), -48);
    clouds.forEach((c, i) => { const [bx, by2, bz] = c.userData.b; c.position.set(((bx + tt * (i % 2 ? 6 : 12) + 75) % 150 + 150) % 150 - 75, by2, bz); });
    swallows.forEach((g, i) => {
      const a = tt * W0 + i * 0.6;
      g.position.set(Math.cos(a) * (6 + i * 0.4), 24 + Math.sin(a * 2 + i) * 1.5 + (i % 3), -40 + Math.sin(a) * 6);
      g.rotation.y = -a; const f = Math.sin(tt * W0 * 12 + i * 1.3) * 0.7; g.children[0].rotation.z = f; g.children[1].rotation.z = -f;
    });
    for (let i = 0; i < dustN; i++) {
      const ph = ((tt / P) + i / dustN) % 1;
      dustPos.set([-1.2 + 2.4 * hash(i, 1, 2) + 0.15 * Math.sin(tt * W0 + i), 0.6 + 2.0 * ((hash(i, 2, 2) + ph) % 1), -1.5 - 3 * hash(i, 3, 2)], i * 3);
    }
    dustGeo.attributes.position.needsUpdate = true;
    for (let i = 0; i < stN; i++) {
      const ph = ((tt / P) * 2 + i / stN) % 1;
      stPos.set([1.6 + 0.1 + 0.03 * Math.sin(ph * 9 + i), gy(-9.5) + 0.83 + ph * 0.35, -9.5 - 0.08], i * 3);
    }
    stGeo.attributes.position.needsUpdate = true;
    fgLeaves.forEach((lf, i) => { lf.rotation.z = 0.08 * Math.sin(tt * W0 * 2 + i); });

    // --- camera: 80 mm, poco sotto gli occhi (3-5° dal basso), push-in, orbita, colpi sul battito
    const [ang, d] = track(camKeys.map(([kt, a, dist, e]) => [kt, [a, dist], e]), t);
    const a = ang * Math.PI / 180;
    let kick = 0; for (const p of punches) if (t >= p && t < p + 0.4) kick = Math.max(kick, 1.5 * (1 - (t - p) / 0.4) ** 2);
    const dr = [0.006 * Math.sin(tt * W0 * 2), 0.004 * Math.sin(tt * W0 * 3 + 1)];
    camera.position.set(Math.sin(a) * d + dr[0], 1.06 + dr[1], Math.cos(a) * d);
    camera.lookAt(dr[0] * 0.5, 1.25, 0);
    camera.fov = 25.4 - kick; camera.updateProjectionMatrix();
  }
  return {
    scene, camera, paletteAdd: MASCOT_COLORS,
    post: { fogColor: [0.93, 0.78, 0.8], fogNear: 8, fogFar: 90, fogSteps: 4, fogMax: 0.55, sat: 1.15, ditherBias: 0.55, dither: 1.0,
      ink: [0x27 / 255, 0x1d / 255, 0x19 / 255] },
    update,
  };
}
