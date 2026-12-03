// PAESAGGI: pezzi comuni ai luoghi all'aperto (campagna, porto). Unità in metri, y in alto.
// - worldUV: UV "a scatola" in metri (stessa grana su tutte le facce, come balcone e piazzetta)
// - Batch: unisce tante piccole forme con lo stesso materiale in UNA mesh (foglie, filari, sassi: render veloce)
// - alberi italiani: cipresso smussato a fiamma, pino a ombrello, ulivo, albero da frutto
// - terreno low poly a facce piatte con colore per faccia (prati, campi, sterrato) da una funzione
// - finestre della libreria con persiane e vetro che si accende di notte (userData.practical = 'window')
import * as THREE from '../vendor/three/three.module.js';
import { hash } from './pixel.js';

export const TILE = 1.2;
export function worldUV(geo, tile = TILE) {
  geo = geo.index ? geo.toNonIndexed() : geo;
  geo.computeVertexNormals();
  const p = geo.attributes.position, n = geo.attributes.normal, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
    let u, v;
    if (ay >= ax && ay >= az) { u = p.getX(i); v = p.getZ(i); } else if (ax >= az) { u = p.getZ(i); v = p.getY(i); } else { u = p.getX(i); v = p.getY(i); }
    uv[i * 2] = u / tile; uv[i * 2 + 1] = v / tile;
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return geo;
}

// geometria spostata/ruotata/scalata (senza creare un Object3D)
export function placed(geo, x = 0, y = 0, z = 0, { ry = 0, rx = 0, rz = 0, s = null } = {}) {
  if (s) Array.isArray(s) ? geo.scale(s[0], s[1], s[2]) : geo.scale(s, s, s);
  if (rx) geo.rotateX(rx); if (rz) geo.rotateZ(rz); if (ry) geo.rotateY(ry);
  geo.translate(x, y, z);
  return geo;
}

// tante geometrie, un materiale = una mesh
export class Batch {
  constructor() { this.groups = new Map(); }
  add(geo, mat) {
    if (!this.groups.has(mat)) this.groups.set(mat, []);
    const g = geo.index ? geo.toNonIndexed() : geo;
    if (!g.attributes.normal) g.computeVertexNormals();
    this.groups.get(mat).push(g);
    return this;
  }
  build(scene, { cast = true, receive = true } = {}) {
    const out = [];
    for (const [mat, list] of this.groups) {
      let n = 0; for (const g of list) n += g.attributes.position.count;
      const P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2);
      let o = 0;
      for (const g of list) {
        P.set(g.attributes.position.array, o * 3); N.set(g.attributes.normal.array, o * 3);
        if (g.attributes.uv) U.set(g.attributes.uv.array, o * 2);
        o += g.attributes.position.count;
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.BufferAttribute(P, 3));
      geo.setAttribute('normal', new THREE.BufferAttribute(N, 3));
      geo.setAttribute('uv', new THREE.BufferAttribute(U, 2));
      const m = new THREE.Mesh(geo, mat); m.castShadow = cast; m.receiveShadow = receive; scene.add(m); out.push(m);
    }
    this.groups.clear();
    return out;
  }
}

// ---------------------------------------------------------------- alberi
export function cypProfile(h, w, sides = 7) {
  const pts = [];
  for (let k = 0; k <= 10; k++) { const u = k / 10; const r = w * Math.pow(Math.sin(Math.PI * Math.min(1, 0.08 + u * 0.92)), 0.55) * (1 - 0.35 * u); pts.push(new THREE.Vector2(Math.max(0.001, r), u * h)); }
  return new THREE.LatheGeometry(pts, sides);
}
// T = {cyp: [scuro, chiaro], pine: [scuro, chiaro], olive: [scuro, chiaro], trunk, fruit}
export function cypress(B, T, x, y, z, h) {
  B.add(placed(cypProfile(h, h * 0.15), x, y, z), T.cyp[0]);
  B.add(placed(cypProfile(h * 0.82, h * 0.11), x - h * 0.03, y + h * 0.08, z + h * 0.07), T.cyp[1]);
}
export function pine(B, T, x, y, z, h) {
  B.add(placed(new THREE.CylinderGeometry(h * 0.035, h * 0.06, h * 0.82, 5), x + h * 0.03, y + h * 0.41, z, { rz: -0.06 }), T.trunk);
  B.add(placed(new THREE.SphereGeometry(h * 0.44, 9, 4), x + h * 0.06, y + h * 0.88, z, { s: [1, 0.36, 1] }), T.pine[0]);
  B.add(placed(new THREE.SphereGeometry(h * 0.3, 8, 4), x - h * 0.06, y + h * 0.98, z + h * 0.1, { s: [1, 0.36, 1] }), T.pine[1]);
  B.add(placed(new THREE.SphereGeometry(h * 0.22, 7, 3), x + h * 0.25, y + h * 0.95, z - h * 0.12, { s: [1, 0.4, 1] }), T.pine[1]);
}
export function olive(B, T, x, y, z, h, seed = 1) {
  B.add(placed(new THREE.CylinderGeometry(h * 0.05, h * 0.09, h * 0.5, 5), x, y + h * 0.25, z, { rz: 0.15 * (hash(seed, 1, 5) - 0.5) }), T.trunk);
  for (let k = 0; k < 4; k++) {
    const a = k * 1.7 + seed, r = h * (0.18 + 0.1 * hash(seed, k, 6));
    B.add(placed(new THREE.IcosahedronGeometry(h * (0.22 + 0.06 * hash(seed, k, 7)), 0), x + r * Math.cos(a), y + h * (0.62 + 0.12 * (k % 2)), z + r * Math.sin(a)), T.olive[k % 2]);
  }
}
export function fruitTree(B, T, x, y, z, h, seed = 1) {
  B.add(placed(new THREE.CylinderGeometry(h * 0.05, h * 0.07, h * 0.55, 5), x, y + h * 0.27, z), T.trunk);
  B.add(placed(new THREE.IcosahedronGeometry(h * 0.36, 1), x, y + h * 0.75, z), T.olive[1]);
  for (let k = 0; k < 7; k++) {
    const a = k * 2.3 + seed, b = k * 1.1;
    B.add(placed(new THREE.SphereGeometry(h * 0.045, 5, 3), x + h * 0.34 * Math.cos(a) * Math.cos(b), y + h * 0.75 + h * 0.28 * Math.sin(b), z + h * 0.34 * Math.sin(a) * Math.cos(b)), T.fruit);
  }
}

// ---------------------------------------------------------------- terreno
// h(x, z) quota, c(x, z, y, ny) -> materiale (uno dei mats): facce piatte, un materiale per faccia
export function terrain(scene, { x0, x1, z0, z1, nx, nz, h, pick, mats, tile = TILE }) {
  const B = new Batch();
  const dx = (x1 - x0) / nx, dz = (z1 - z0) / nz;
  const V = (i, j) => { const x = x0 + i * dx, z = z0 + j * dz; return new THREE.Vector3(x, h(x, z), z); };
  for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
    const a = V(i, j), b = V(i + 1, j), c = V(i + 1, j + 1), d = V(i, j + 1);
    for (let tri of (i + j) % 2 ? [[a, d, b], [b, d, c]] : [[a, d, c], [a, c, b]]) {
      const nrm = new THREE.Vector3().subVectors(tri[1], tri[0]).cross(new THREE.Vector3().subVectors(tri[2], tri[0]));
      if (nrm.y < 0) tri = [tri[0], tri[2], tri[1]];                 // faccia sempre verso l'alto
      const g = new THREE.BufferGeometry().setFromPoints(tri); g.computeVertexNormals();
      const cx = (tri[0].x + tri[1].x + tri[2].x) / 3, cz = (tri[0].z + tri[1].z + tri[2].z) / 3, cy = (tri[0].y + tri[1].y + tri[2].y) / 3;
      const n = g.attributes.normal.getY(0);
      B.add(worldUV(g, tile), mats[pick(cx, cz, cy, n)]);
    }
  }
  return B.build(scene, { cast: false, receive: true });
}

// ---------------------------------------------------------------- finestre (libreria assets/windows)
// W_ = {finestra_vetro, ..., persiana} texture; surf = materiale dello stile; facciata con normale (nx, nz)
const KINDS = ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana_chiusa'];
export function windowAt(scene, surf, W_, x, y, z, ry, seed, { w = 1.0, h = 1.5, glowBias = 0.2, shutters = true } = {}) {
  const kind = KINDS[Math.floor(hash(seed, 3, 11) * 4) % 4];
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; scene.add(g);
  const pane = new THREE.Mesh(new THREE.PlaneGeometry(w, h), surf({ map: W_[kind] })); g.add(pane);
  if (kind !== 'persiana_chiusa') {
    const gl = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.86, h * 0.88), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d'), transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false }));
    gl.position.z = 0.01; gl.userData.practical = 'window'; gl.userData.bias = glowBias; g.add(gl);
    if (shutters) for (const s of [-1, 1]) { const sh = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.46, h), surf({ map: W_.persiana })); sh.position.set(s * w * 0.74, 0, 0.015); g.add(sh); }
  }
  return g;
}

// ---------------------------------------------------------------- uccelli in volo (periodici in P secondi)
export function birds(scene, mat, n, { cx = 0, cy = 20, cz = -40, r = 12, P = 8, seed = 3, size = 0.35 } = {}) {
  const list = [];
  for (let i = 0; i < n; i++) {
    const g = new THREE.Group(); scene.add(g);
    const wings = [];
    for (const sd of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(size, size * 0.06, size * 0.35), mat); w.geometry.translate(sd * size / 2, 0, 0); g.add(w); wings.push(w); }
    g.add(new THREE.Mesh(new THREE.BoxGeometry(size * 0.18, size * 0.14, size * 0.5), mat));
    list.push({ g, wings, ph: hash(i, seed, 1), rr: r * (0.6 + 0.4 * hash(i, seed, 2)), yy: cy + 4 * (hash(i, seed, 3) - 0.5) });
  }
  return (tau) => {
    for (const b of list) {
      const a = 2 * Math.PI * (tau / P + b.ph);
      b.g.position.set(cx + b.rr * Math.cos(a), b.yy + 0.8 * Math.sin(2 * a), cz + b.rr * 0.5 * Math.sin(a));
      b.g.rotation.y = -a;
      const f = Math.sin(2 * Math.PI * (tau * 3 + b.ph * 5)) * 0.7;
      b.wings[0].rotation.z = -f; b.wings[1].rotation.z = f;
    }
  };
}

// camera da inquadratura {eye, target, mm} (focale su sensore 24 mm di altezza, come il balcone)
export function aim(camera, s) {
  camera.position.set(...s.eye); camera.lookAt(...s.target);
  camera.fov = 2 * Math.atan(12 / (s.mm || 35)) * 180 / Math.PI; camera.updateProjectionMatrix();
}

// il lupo in piedi, braccia lungo i fianchi o una mano che saluta
export function standWolf(mw, { wave = 0 } = {}) {
  mw.pose({ tail1: [0, 0.4, 0.3], tail2: [0, 0.2, 0.1] });
  mw.face({ brows: [0.4, 0.4] });
  mw.root.updateMatrixWorld(true);
  mw.reach(-1, mw.root.localToWorld(new THREE.Vector3(-0.34, 0.5, 0.08)), new THREE.Vector3(-1, -1, -0.5).applyQuaternion(mw.root.quaternion));
  if (wave > 0) mw.reach(1, mw.root.localToWorld(new THREE.Vector3(0.42, 1.12 + 0.04 * wave, 0.12)), new THREE.Vector3(1, -1, -0.3).applyQuaternion(mw.root.quaternion));
  else mw.reach(1, mw.root.localToWorld(new THREE.Vector3(0.34, 0.5, 0.08)), new THREE.Vector3(1, -1, -0.5).applyQuaternion(mw.root.quaternion));
}
