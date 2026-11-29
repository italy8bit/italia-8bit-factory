// Kit di oggetti low poly procedurali (forme semplici + texture pixel).
import * as THREE from '../vendor/three/three.module.js';
import { TEX, toon, hash, smooth, pixelTexture } from './pixel.js';

const cache = {};
export function tex(name, ...args) {
  const key = name + JSON.stringify(args);
  if (!cache[key]) cache[key] = TEX[name](...args);
  return cache[key];
}
export function mat(texName, repeat = [1, 1], opts = {}) {
  const t = tex(texName).clone(); t.needsUpdate = true; t.repeat.set(repeat[0], repeat[1]);
  return toon({ map: t, ...opts });
}
export function color(hex, opts = {}) { return toon({ color: new THREE.Color(hex), ...opts }); }

export function shadowy(obj) {
  obj.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return obj;
}

// Terreno a griglia da funzione di quota h(x, z), con facce piatte (low poly)
export function terrain(w, d, nx, nz, h, texName = 'grass', texRepeat = 1) {
  const g = new THREE.PlaneGeometry(w, d, nx, nz);
  g.rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, h(p.getX(i), p.getZ(i)));
  const flat = g.toNonIndexed(); flat.computeVertexNormals();
  const uv = flat.attributes.uv;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / 4 * texRepeat, uv.getY(i) * d / 4 * texRepeat);
  const m = new THREE.Mesh(flat, mat(texName));
  m.receiveShadow = true;
  return m;
}

// Casale toscano: muri di pietra/intonaco, tetto a capanna in coppi, finestre con scuri, porta
export function farmhouse(w = 8, h = 5, d = 6, wall = 'plaster') {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(wall, [w / 4, h / 4]));
  body.position.y = h / 2; g.add(body);
  const roofGeo = new THREE.CylinderGeometry(0.01, d * 0.62, w + 0.6, 3, 1);
  roofGeo.rotateZ(Math.PI / 2); roofGeo.rotateX(Math.PI / 6 * 0);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(w + 0.6, 0.25, d * 0.62), mat('tiles', [w / 2, 2]));
  const r1 = roof.clone(); r1.position.set(0, h + 0.9, d * 0.24); r1.rotation.x = 0.5; g.add(r1);
  const r2 = roof.clone(); r2.position.set(0, h + 0.9, -d * 0.24); r2.rotation.x = -0.5; g.add(r2);
  const gable = new THREE.Mesh(new THREE.CylinderGeometry(0.0, d / 2 + 0.05, 1.8, 3, 1), mat(wall));
  gable.rotation.z = Math.PI / 2; gable.rotation.y = Math.PI / 2;
  const tri = new THREE.Shape([new THREE.Vector2(-d / 2, 0), new THREE.Vector2(d / 2, 0), new THREE.Vector2(0, 1.6)]);
  for (const sx of [-1, 1]) {
    const tg = new THREE.Mesh(new THREE.ShapeGeometry(tri), mat(wall));
    tg.position.set(sx * w / 2 * 0.999, h, 0); tg.rotation.y = sx * Math.PI / 2; g.add(tg);
  }
  const win = color('#2a1018'), shut = mat('wood', [1, 1], { color: new THREE.Color('#7fb27f') });
  for (let i = 0; i < Math.floor(w / 2.2); i++) for (const y of [1.3, 3.4]) {
    const x = -w / 2 + 1.3 + i * 2.2;
    if (y < 2 && i === 1) continue;
    const wi = new THREE.Mesh(new THREE.BoxGeometry(0.8, 1.1, 0.1), win); wi.position.set(x, y, d / 2 + 0.03); g.add(wi);
    for (const sd of [-1, 1]) {
      const sh = new THREE.Mesh(new THREE.BoxGeometry(0.42, 1.15, 0.06), shut);
      sh.position.set(x + sd * 0.64, y, d / 2 + 0.08); g.add(sh);
    }
  }
  const door = new THREE.Mesh(new THREE.BoxGeometry(1.1, 2.0, 0.1), mat('wood'));
  door.position.set(-w / 2 + 1.3 + 2.2, 1.0, d / 2 + 0.03); g.add(door);
  const chim = new THREE.Mesh(new THREE.BoxGeometry(0.6, 1.4, 0.6), mat('brick'));
  chim.position.set(w / 3, h + 1.5, -0.6); g.add(chim);
  return shadowy(g);
}

export function cypress(h = 6, r = 0.6) {
  const g = new THREE.Group();
  const geo = new THREE.ConeGeometry(r, h, 7, 3);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {           // silhouette a fiamma: più gonfio a un terzo
    const y = pos.getY(i) / h + 0.5;
    const k = 1 + 0.35 * Math.sin(Math.PI * Math.min(1, y * 1.4));
    pos.setX(i, pos.getX(i) * k); pos.setZ(i, pos.getZ(i) * k);
  }
  const m = new THREE.Mesh(geo.toNonIndexed(), color('#2e5a34'));
  m.geometry.computeVertexNormals();
  m.position.y = h / 2; g.add(m);
  return shadowy(g);
}

export function umbrellaPine(h = 7, r = 3) {
  const g = new THREE.Group();
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.28, h, 6), mat('wood'));
  trunk.position.y = h / 2; trunk.rotation.z = 0.08; g.add(trunk);
  // chioma a ombrello: più ciuffi schiacciati, con texture di aghi
  const needles = mat('grass', [2, 2], { color: new THREE.Color('#c8e0a0') });
  const tufts = [[0, 0, 0, 1], [0.55, 0.1, 0.2, 0.62], [-0.5, 0.05, -0.25, 0.6], [0.1, 0.12, -0.6, 0.55], [-0.2, 0.08, 0.6, 0.55]];
  for (const [dx, dy, dz, k] of tufts) {
    const c = new THREE.Mesh(new THREE.IcosahedronGeometry(r * k, 1), needles);
    c.scale.set(1, 0.32, 1); c.position.set(0.5 + dx * r, h + 0.2 + dy * r, dz * r); g.add(c);
  }
  for (const sd of [-1, 1]) {                       // rami principali
    const br = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.14, r * 0.9, 5), mat('wood'));
    br.position.set(0.5 + sd * r * 0.3, h - 0.3, 0); br.rotation.z = -sd * 0.9; g.add(br);
  }
  return shadowy(g);
}

export function road(points, width, texName = 'cobbles') {
  // nastro (strada bianca o di sanpietrini) che segue una spezzata, appoggiato sul terreno
  const curve = new THREE.CatmullRomCurve3(points);
  const n = 60, pos = [], uv = [], idx = [];
  for (let i = 0; i <= n; i++) {
    const u = i / n, p = curve.getPoint(u), tg = curve.getTangent(u);
    const side = new THREE.Vector3(-tg.z, 0, tg.x).normalize().multiplyScalar(width / 2);
    pos.push(p.x - side.x, p.y + 0.05, p.z - side.z, p.x + side.x, p.y + 0.05, p.z + side.z);
    uv.push(0, u * curve.getLength() / 3, width / 3, u * curve.getLength() / 3);
    if (i < n) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat(texName)); m.receiveShadow = true;
  return m;
}
