// TRE CIME DI LAVAREDO all'alba, con la neve e l'enrosadira (la roccia che diventa rosa).
// Test di riconoscibilità: 1) tre torri di roccia chiara affiancate (la centrale più alta, la sinistra
// più larga, la destra più sottile), 2) ghiaioni e neve alla base, 3) luce rosa-arancio radente sulla roccia.
// In scena: abeti con la neve, rifugio con le finestre accese e il fumo, seggiovia, escursionisti di spalle.
import { skyDome, cloud, TEX, toon, hash, smooth } from '../lib/pixel.js';
import { mat, color, shadowy, terrain } from '../lib/kit.js';
import { applyCamera } from '../lib/cam.js';
import { walker } from '../lib/people.js';

function tower(THREE, w, d, h, seed, rockMat) {
  // pianta irregolare a "denti" verticali, estrusa e rastremata verso l'alto
  // pianta squadrata a "denti": rettangolo con rientranze (le fessure verticali delle pareti)
  const pts = [];
  const n = 20;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const c = Math.cos(a), s = Math.sin(a);
    const sq = 1 / Math.max(Math.abs(c), Math.abs(s));                    // da cerchio a quadrato
    const r = sq * (1 + (hash(i, seed, 3) - 0.5) * 0.22) * (i % 2 ? 0.93 : 1);
    pts.push(new THREE.Vector2(c * w / 2 * r * 0.75, s * d / 2 * r * 0.75));
  }
  const shape = new THREE.Shape(pts);
  const geo = new THREE.ExtrudeGeometry(shape, { depth: h, bevelEnabled: false, steps: 6 });
  geo.rotateX(-Math.PI / 2);
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i) / h;
    const k = 1 - 0.22 * y - 0.06 * (Math.floor(y * 6) % 2);            // si stringe a gradoni (cenge)
    p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k);
    if (y > 0.97) p.setY(i, p.getY(i) + (hash(i, seed, 9) - 0.5) * h * 0.06);   // cima frastagliata
  }
  const g = geo.toNonIndexed(); g.computeVertexNormals();
  return new THREE.Mesh(g, rockMat);
}

function fir(THREE, h, snowMat, needleMat) {
  const g = new THREE.Group();
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.18, h * 0.3, 5), mat('bark'));
  trunk.position.y = h * 0.15; g.add(trunk);
  for (let k = 0; k < 4; k++) {
    const r = (0.9 - k * 0.2) * h * 0.28, hh = h * 0.34;
    const c = new THREE.Mesh(new THREE.ConeGeometry(r, hh, 7), needleMat); c.position.y = h * 0.25 + k * h * 0.19; g.add(c);
    const s = new THREE.Mesh(new THREE.ConeGeometry(r * 0.75, hh * 0.32, 7), snowMat); s.position.y = h * 0.25 + k * h * 0.19 + hh * 0.3; g.add(s);
  }
  return g;
}

export async function create(spec, { THREE, W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.5, 3000);
  const sunDir = new THREE.Vector3(0.9, 0.08, -0.4).normalize();
  const sky = skyDome('alba', { sunDir, hor: 0.97, top: 0.22 }); sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(0xffe0f0, 0x8a7ab0, 1.35));
  const sun = new THREE.DirectionalLight(0xff9a78, 2.6);              // enrosadira: luce rosa-arancio radente
  sun.position.set(500, 260, -100); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -400, right: 400, top: 400, bottom: -400, near: 10, far: 1500 });
  scene.add(sun);
  const rockT = TEX.rock(); rockT.repeat.set(6, 14);
  const rockMat = toon({ map: rockT, color: new THREE.Color('#ffe0d0') });
  const snowT = TEX.snow(); snowT.repeat.set(40, 40);
  const snowMat = toon({ map: snowT, emissive: new THREE.Color('#6a4a60') });
  const needleMat = toon({ map: TEX.grass(), color: new THREE.Color('#6a9a70') });

  // le tre cime
  const cimeZ = -620;
  for (const [x, w, d, h, s] of [[-185, 230, 150, 250, 1], [0, 200, 150, 300, 2], [160, 120, 100, 215, 3]]) {
    const t = tower(THREE, w, d, h, s, rockMat); t.position.set(x, 40, cimeZ); scene.add(t);
    for (let k = 0; k < 8; k++) {                                        // neve sulle cenge
      const ledge = new THREE.Mesh(new THREE.BoxGeometry(w * (0.3 + hash(k, s, 2) * 0.4), 3, 8), snowMat);
      ledge.position.set(x + (hash(k, s, 3) - 0.5) * w * 0.5, 40 + h * (0.15 + k * 0.1), cimeZ + d * 0.36 * (1 - k * 0.08));
      scene.add(ledge);
    }
  }
  // creste dolomitiche ai lati (pareti seghettate più basse)
  for (const [x, z, w, h, s] of [[-620, -720, 380, 220, 7], [600, -760, 420, 260, 8], [-420, -980, 300, 300, 9], [380, -1050, 360, 330, 10]]) {
    const r = tower(THREE, w, 160, h, s, rockMat); r.position.set(x, 30, z); scene.add(r);
    const cap = new THREE.Mesh(new THREE.BoxGeometry(w * 0.6, 4, 40), snowMat); cap.position.set(x, 30 + h * 0.55, z + 60); scene.add(cap);
  }
  // ghiaioni e versanti innevati
  const hBase = (x, z) => 40 * Math.exp(-(((z - cimeZ) / 260) ** 2)) * (0.6 + 0.4 * Math.cos(x * 0.004)) + 8 * smooth(x + 500, z + 900, 120, 3) - 6;
  const ter = terrain(1400, 1400, 60, 60, (x, z) => hBase(x, z - 300) , 'snow', 3).translateZ(-300);
  ter.material.emissive = new THREE.Color('#7a6274'); ter.material.color = new THREE.Color('#ffffff'); scene.add(ter);
  const scree = new THREE.Mesh(new THREE.ConeGeometry(260, 90, 12, 1, true), toon({ map: TEX.rock(), color: new THREE.Color('#e8d0c8') }));
  scree.scale.set(1.4, 1, 0.5); scree.position.set(0, 35, cimeZ + 40); scene.add(scree);
  // montagne lontane
  for (let i = 0; i < 7; i++) {
    const m = new THREE.Mesh(new THREE.ConeGeometry(160 + hash(i, 1, 4) * 120, 200 + hash(i, 2, 4) * 160, 6), toon({ color: new THREE.Color('#a89ca8') }));
    m.position.set(-900 + i * 300, 80, -1300 - hash(i, 3, 4) * 300); scene.add(m);
    const cap = new THREE.Mesh(new THREE.ConeGeometry(70, 80, 6), snowMat); cap.position.set(m.position.x, m.position.y + 110 + hash(i, 2, 4) * 60, m.position.z); scene.add(cap);
  }
  // abeti, rifugio, seggiovia
  for (let i = 0; i < 46; i++) {
    const x = -120 + hash(i, 1, 6) * 240, z = 40 - hash(i, 2, 6) * 160;
    if (Math.abs(x) < 6 && z > -40) continue;
    const f = fir(THREE, 6 + hash(i, 3, 6) * 7, snowMat, needleMat); f.position.set(x, hBase(x, z - 300) - 1, z); scene.add(f);
  }
  const hut = new THREE.Group();
  const walls = new THREE.Mesh(new THREE.BoxGeometry(14, 7, 10), mat('wood', [3, 2], { color: new THREE.Color('#ffd0a0') })); walls.position.y = 3.5; hut.add(walls);
  const base = new THREE.Mesh(new THREE.BoxGeometry(14.4, 2.5, 10.4), toon({ map: TEX.rock() })); base.position.y = 1.2; hut.add(base);
  for (const sd of [-1, 1]) {
    const r = new THREE.Mesh(new THREE.BoxGeometry(15.5, 0.6, 7), snowMat); r.position.set(0, 8.6, sd * 2.7); r.rotation.x = sd * 0.62; hut.add(r);
  }
  for (let k = 0; k < 4; k++) {
    const wnd = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.4, 0.2), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fde680') }));
    wnd.position.set(-4.5 + k * 3, 4.2, 5.05); hut.add(wnd);
  }
  hut.position.set(28, hBase(28, -330), -30); hut.rotation.y = -0.4; scene.add(hut);
  const smoke = [];
  for (let k = 0; k < 8; k++) { const s = new THREE.Mesh(new THREE.IcosahedronGeometry(1.2, 0), toon({ color: new THREE.Color('#d0c4c0') })); scene.add(s); smoke.push(s); }
  const pylons = [], chairs = [];
  for (let k = 0; k < 6; k++) {
    const x = -70 + k * 6, z = 10 - k * 45, y = hBase(x, z - 300);
    const p = new THREE.Mesh(new THREE.BoxGeometry(0.8, 14, 0.8), color('#5a5260')); p.position.set(x, y + 7, z); scene.add(p);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(6, 0.5, 0.5), color('#5a5260')); arm.position.set(x, y + 14, z); scene.add(arm);
    pylons.push(new THREE.Vector3(x, y + 13.7, z));
  }
  for (let k = 0; k < pylons.length - 1; k++) {
    for (const sd of [-1, 1]) {
      const a = pylons[k].clone().add(new THREE.Vector3(sd * 2.8, 0, 0)), b = pylons[k + 1].clone().add(new THREE.Vector3(sd * 2.8, 0, 0));
      const len = a.distanceTo(b);
      const cable = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, len, 4), color('#3a3440'));
      cable.position.copy(a.clone().add(b).multiplyScalar(0.5)); cable.lookAt(b); cable.rotateX(Math.PI / 2); scene.add(cable);
    }
  }
  for (let k = 0; k < 10; k++) {
    const c = new THREE.Group();
    const seat = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.3, 0.8), color('#cc3424')); seat.position.y = -3; c.add(seat);
    const back = new THREE.Mesh(new THREE.BoxGeometry(2.2, 1.0, 0.2), color('#cc3424')); back.position.set(0, -2.5, -0.4); c.add(back);
    const hang = new THREE.Mesh(new THREE.BoxGeometry(0.1, 3, 0.1), color('#3a3440')); hang.position.y = -1.5; c.add(hang);
    scene.add(c); chairs.push(c);
  }
  // nuvole basse rosa e escursionisti sul sentiero
  for (let k = 0; k < 6; k++) {
    const cl = cloud(THREE, 220, 40, 'alba', k + 20, 0.55 + 0.05 * k); cl.position.set(-500 + k * 200, 330 + (k % 2) * 60, -1100); scene.add(cl);
  }
  const hikers = [];
  for (let i = 0; i < 3; i++) { const w = walker(i + 50, 1); scene.add(w); hikers.push(w); }
  const pack = c => { const b = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.55, 0.25), color(c)); b.position.set(0, 1.25, -0.25); return b; };
  hikers.forEach((h, i) => h.add(pack(['#cc3424', '#f4c63c', '#2a66aa'][i])));
  const pathT = TEX.gravel(); pathT.repeat.set(1, 60);
  const path = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 240), toon({ map: pathT, color: new THREE.Color('#fff0e8') }));
  path.rotation.x = -Math.PI / 2; scene.add(path);
  shadowy(scene);

  const keys = spec.camera || [
    { t: 0, eye: [-3, 3.0, 40], target: [0, 4, 10], mm: 30 },
    { t: 3, eye: [-4, 9.0, 34], target: [0, 160, -620], mm: 26 },
  ];
  return {
    scene, camera,
    post: { fogColor: [0.93, 0.72, 0.78], fogNear: 200, fogFar: 1800, fogSteps: 4, fogMax: 0.55, sat: 1.2, ditherBias: 0.55, dither: 1.0 },
    update(t) {
      path.position.set(0, hBase(0, -20 - 300) + 0.1, -60);
      hikers.forEach((h, i) => {
        const z = 18 - i * 3.2 - t * 1.1;
        h.position.set((i - 1) * 0.5, hBase(0, z - 300), z); h.rotation.y = Math.PI; h.userData.animate(t * 1.4 + i * 0.33);
      });
      chairs.forEach((c, k) => {
        const u = ((k / chairs.length) + t * 0.02) % 1, seg = u * (pylons.length - 1), i = Math.floor(seg), f = seg - i;
        const p = pylons[i].clone().lerp(pylons[Math.min(i + 1, pylons.length - 1)], f); p.x += 2.8;
        c.position.copy(p); c.rotation.y = -0.15;
      });
      smoke.forEach((s, k) => {
        const u = (t * 0.25 + k / smoke.length) % 1;
        s.position.set(hut.position.x + 3 + u * 6, hut.position.y + 11 + u * 14, hut.position.z - 2 - u * 3);
        s.scale.setScalar(0.6 + u * 1.6);
      });
      applyCamera(camera, keys, t);
    },
  };
}
