// L'OCEANO APERTO (PROVA, 13/12/2026, video "Columbus"): onde low poly a facce piatte, periodiche (loop_period P),
// più le navi del 1492 (world/lib/nave.js). La luce la comanda il cielo (lighting.js), come negli altri luoghi.
// spec.ships = [{tipo: 'nao'|'caravella', x, z, ry, phase}], spec.storm = 0..1 (onde più alte, schiuma),
// spec.cam = {eye, target, mm} oppure spec.camFrames (una per fotogramma).
// Unità in metri, y in alto; acqua ferma a y = 0.
import * as THREE from '../vendor/three/three.module.js';
import { hash } from '../lib/pixel.js';
import { styleOf } from '../lib/style.js';
import { aim } from '../lib/landscape.js';
import { ship } from '../lib/nave.js';
import { scheduleAt } from '../lib/lighting.js';

export const CAM = { eye: [-26, 7, 22], target: [0, 5, 0], mm: 30 };
const TAU = Math.PI * 2;

export async function create(spec, { W, H }) {
  if (spec.light && spec.lightTweak && !spec.light.timeline) Object.assign(spec.light, spec.lightTweak);   // es. alba più alta sull'isola
  const ST = styleOf(spec), P = spec.loop_period || 8, storm = spec.storm || 0;
  const surf = (o) => ST.surf(o);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 3000);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xcfe4ff, 0x203040, 1.1));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.2);
  sun.position.set(-30, 40, -20); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0008;
  Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 140 });
  scene.add(sun, sun.target);

  // ---------------------------------------------------------------- onde: somma di 5 sinusoidi, tutte periodiche in P
  // ogni onda: direzione, lunghezza, ampiezza, giri per periodo (intero = loop perfetto)
  const A = 1 + 2.2 * storm;
  const WAVES = [[0.2, 23, 0.34, 1], [1.1, 13, 0.2, 2], [-0.7, 9, 0.12, 2], [2.4, 6.5, 0.07, 3], [-1.9, 4.1, 0.045, 4]]
    .map(([d, l, a, n]) => ({ dx: Math.cos(d), dz: Math.sin(d), k: TAU / l, a: a * A, w: TAU * n / P }));
  const height = (x, z, tau) => {
    let h = 0;
    for (const v of WAVES) h += v.a * Math.sin(v.k * (v.dx * x + v.dz * z) - v.w * tau);
    return h;
  };
  // griglia vicina (celle da 1,6 m, 150 x 150) + mare lontano piatto
  const N = 210, S = 1.1, X0 = -N * S / 2;
  const cx = spec.seaCenter ? spec.seaCenter[0] : 0, cz = spec.seaCenter ? spec.seaCenter[1] : 0;
  const nTri = N * N * 2, pos = new Float32Array(nTri * 9), colr = new Float32Array(nTri * 9);
  const seaGeo = new THREE.BufferGeometry();
  seaGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  seaGeo.setAttribute('color', new THREE.BufferAttribute(colr, 3));
  const seaMat = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
  const sea = new THREE.Mesh(seaGeo, seaMat); sea.receiveShadow = true; scene.add(sea);
  const DEEP = new THREE.Color(storm > 0.5 ? '#122a46' : '#0f3468'), CREST = new THREE.Color(storm > 0.5 ? '#3a6a8a' : '#2f78b4');
  const FOAM = new THREE.Color('#e8f4f8');
  const isl = spec.island || null;
  const SHALLOW = new THREE.Color('#22a6b8'), SHALLOW2 = new THREE.Color('#7ee6d2');
  const hv = new Float32Array((N + 1) * (N + 1));
  // direzione del sole come in lighting.js (asse fissato alla camera del primo fotogramma): serve al riflesso
  let f0 = null, curT = 0;
  function sunDirAt(t) {
    if (!spec.light) return new THREE.Vector3(-0.5, 0.7, -0.4).normalize();
    const L = scheduleAt(spec.light, t);
    if (!f0) { f0 = new THREE.Vector3(); camera.getWorldDirection(f0); f0.y = 0; f0.normalize(); }
    const right = new THREE.Vector3().crossVectors(f0, new THREE.Vector3(0, 1, 0)).normalize(), e = L.elev * Math.PI / 180;
    return right.multiplyScalar(L.side * Math.cos(e)).add(new THREE.Vector3(0, Math.sin(e), 0))
      .add(f0.clone().multiplyScalar(-(L.front ?? -1) * Math.cos(e))).normalize();
  }
  const camPos = new THREE.Vector3(), sunDir = new THREE.Vector3(), glint = new THREE.Color();
  function updateSea(tau) {
    camera.getWorldPosition(camPos);
    sunDir.copy(sunDirAt(curT));
    const gThr = 0.965 + 0.03 * Math.max(0, sunDir.y);
    glint.copy(spec.light ? new THREE.Color(scheduleAt(spec.light, curT).sun) : sun.color).lerp(new THREE.Color('#fff8e8'), 0.35);
    for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++)
      hv[j * (N + 1) + i] = height(cx + X0 + i * S, cz + X0 + j * S, tau);
    let o = 0; const c = new THREE.Color();
    const put = (i, j) => {
      const h = hv[j * (N + 1) + i];
      pos[o] = cx + X0 + i * S; pos[o + 1] = h; pos[o + 2] = cz + X0 + j * S; o += 3;
    };
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const o0 = o;
      put(i, j); put(i, j + 1); put(i + 1, j); put(i + 1, j); put(i, j + 1); put(i + 1, j + 1);
      for (let t = 0; t < 2; t++) {                         // un colore per triangolo (facce piatte), dalla sua altezza media
        const b = o0 + t * 9, hm = (pos[b + 1] + pos[b + 4] + pos[b + 7]) / 3;
        const u = Math.min(1, Math.max(0, (hm / (0.55 * A) + 1) / 2));
        c.copy(DEEP).lerp(CREST, u);
        if (isl) {                                           // acqua bassa turchese attorno all'isola
          const dd = Math.hypot(pos[b] - isl.x, pos[b + 2] - isl.z) - isl.r;
          if (dd < 30) c.lerp(dd < 9 ? SHALLOW2 : SHALLOW, Math.min(1, (30 - dd) / 12));
        }
        if (hm > 0.62 * A * (1 - 0.25 * storm) && hash(i, j + t, 9) > 0.35) c.copy(FOAM);   // creste bianche
        else {                                               // riflesso del sole: la faccia rimanda il sole in camera
          const ax = pos[b + 3] - pos[b], ay = pos[b + 4] - pos[b + 1], az = pos[b + 5] - pos[b + 2];
          const bx = pos[b + 6] - pos[b], by = pos[b + 7] - pos[b + 1], bz = pos[b + 8] - pos[b + 2];
          let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
          const nl = Math.hypot(nx, ny, nz) * (ny < 0 ? -1 : 1); nx /= nl; ny /= nl; nz /= nl;
          let vx = camPos.x - pos[b], vy = camPos.y - pos[b + 1], vz = camPos.z - pos[b + 2];
          const vl = Math.hypot(vx, vy, vz); vx /= vl; vy /= vl; vz /= vl;
          const d2 = 2 * (nx * vx + ny * vy + nz * vz);
          const g = (d2 * nx - vx) * sunDir.x + (d2 * ny - vy) * sunDir.y + (d2 * nz - vz) * sunDir.z;
          if (g > gThr) c.lerp(glint, Math.min(1, (g - gThr) / 0.025) * (1 - 0.4 * sunDir.y));
        }
        for (let v = 0; v < 3; v++) { colr[b + v * 3] = c.r; colr[b + v * 3 + 1] = c.g; colr[b + v * 3 + 2] = c.b; }
      }
    }
    seaGeo.attributes.position.needsUpdate = true; seaGeo.attributes.color.needsUpdate = true;
    seaGeo.computeVertexNormals();
  }
  const far = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), new THREE.MeshLambertMaterial({ color: DEEP.clone().lerp(CREST, 0.35) }));
  far.rotation.x = -Math.PI / 2; far.position.y = -0.25; scene.add(far);

  if (isl) island(scene, surf, isl);

  // ---------------------------------------------------------------- navi
  const ships = (spec.ships ?? [{ tipo: 'nao', x: 0, z: 0, ry: 0 }]).map((d, i) => {
    const s = ship(surf, { tipo: d.tipo || 'nao', seed: i + 1 });
    s.group.position.set(d.x || 0, 0, d.z || 0); s.group.rotation.y = d.ry || 0;
    scene.add(s.group); return { s, d };
  });

  // ---------------------------------------------------------------- camera e animazioni (periodo P)
  const C = spec.cam || CAM;
  function update(t, tau) {
    if (spec.camFrames) { const F = spec.camFrames; aim(camera, F[Math.min(F.length - 1, Math.max(0, Math.round(t * 30)))]); }
    else aim(camera, C);
    camera.updateMatrixWorld(); curT = t;
    updateSea(tau);
    for (const { s, d } of ships) s.update(tau, P, d.phase || 0);
  }
  const anchors = {};
  if (ships.length) { const s0 = ships[0].s, d0 = ships[0].d; anchors.prua = new THREE.Vector3((d0.x || 0) + s0.length / 2 - 2.6, s0.deckY + 0.6, d0.z || 0); }
  if (isl) anchors.spiaggia = new THREE.Vector3(isl.x + isl.r * 0.8, 0.4, isl.z + isl.r * 0.55);
  return { scene, camera, anchors,
    post: { fogColor: [0.7, 0.8, 0.9], fogNear: 80, fogFar: 900, fogSteps: 4, fogMax: 0.5, sat: 1.08, ditherBias: 0.55 }, update };
}

// ---------------------------------------------------------------- l'isola (Guanahani): sabbia, prato, palme, rocce
// isl = {x, z, r}: disco di sabbia che sale piano dal mare, interno verde, palme in codice (tronco curvo + foglie).
function island(scene, surf, isl) {
  const { x: X, z: Z, r: R } = isl;
  const n = 64, rings = 14, pos = [], col = [];
  const sand = new THREE.Color('#fff8e4'), wet = new THREE.Color('#ecdcb0'), green = new THREE.Color('#4a8a32'), dk = new THREE.Color('#2f6a2a');
  const P = (a, k) => {                                   // k = 0 centro ... rings = bordo
    const rr = R * k / rings * (1 + 0.12 * Math.sin(a * 3 + 1) + 0.06 * Math.sin(a * 7));
    const u = k / rings;
    const h = u < 0.55 ? 2.2 + 3.5 * (1 - u / 0.55) * (0.7 + 0.3 * Math.sin(a * 5)) : 2.2 * Math.pow((1 - u) / 0.45, 1.6) - 0.3;
    return [X + Math.cos(a) * rr, h, Z + Math.sin(a) * rr, u];
  };
  const C = (u, a) => u > 0.93 ? wet : u > 0.62 ? sand : (Math.sin(a * 9) > 0.3 ? dk : green);
  for (let k = 0; k < rings; k++) for (let i = 0; i < n; i++) {
    const a0 = i / n * Math.PI * 2, a1 = (i + 1) / n * Math.PI * 2;
    const p = [P(a0, k), P(a1, k), P(a1, k + 1), P(a0, k + 1)];
    for (const t of [[0, 1, 2], [0, 2, 3]]) {
      const c = C(Math.max(...t.map(j => p[j][3])), a0);
      for (const j of t) { pos.push(p[j][0], p[j][1], p[j][2]); col.push(c.r, c.g, c.b); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide }));
  m.receiveShadow = true; m.castShadow = false; scene.add(m);   // il terreno non fa ombra a sé stesso (acne a luce radente)
  // palme: tronco a segmenti curvo, ciuffo di 7 foglie piegate (triangoli), qualche cocco
  const trunk = surf({ color: new THREE.Color('#b8874a') }), trunk2 = surf({ color: new THREE.Color('#8a6236') });
  const leaf = surf({ color: new THREE.Color('#3c9a36'), side: THREE.DoubleSide });
  const leaf2 = surf({ color: new THREE.Color('#78c448'), side: THREE.DoubleSide }), coco = surf({ color: new THREE.Color('#8aa030') });
  const rnd = (i, s) => Math.abs(Math.sin(i * 12.9898 + s * 78.233) * 43758.5453) % 1;
  for (let i = 0; i < 26; i++) {
    const a = rnd(i, 1) * Math.PI * 2, u = 0.25 + 0.5 * rnd(i, 2);
    const base = P(a, Math.round(u * rings));
    const h = 7 + 4 * rnd(i, 3), lean = 0.25 + 0.35 * rnd(i, 4), la = a + (rnd(i, 5) - 0.5);   // pende verso il mare
    let px = base[0], py = base[1] - 0.2, pz = base[2];
    const seg = 8;
    for (let j = 0; j < seg; j++) {                     // tronco ad anelli (due toni alternati), curvo verso il mare
      const f = (j + 1) / seg, dx = Math.cos(la) * lean * h / seg * f * 1.6, dz = Math.sin(la) * lean * h / seg * f * 1.6;
      const nx = px + dx, ny = py + h / seg, nz = pz + dz;
      const A = new THREE.Vector3(px, py, pz), B = new THREE.Vector3(nx, ny, nz);
      const c = new THREE.Mesh(new THREE.CylinderGeometry(0.2 - 0.01 * j, 0.27 - 0.01 * j, A.distanceTo(B), 6), j % 2 ? trunk : trunk2);
      c.position.copy(A).add(B).multiplyScalar(0.5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize());
      c.castShadow = true; scene.add(c); px = nx; py = ny; pz = nz;
    }
    const NF = 9;
    for (let f = 0; f < NF; f++) {                      // foglie larghe con la nervatura rialzata, punta che ricade
      const fa = f / NF * Math.PI * 2 + rnd(i, 6), len = 3.6 + 1.2 * rnd(i * 8 + f, 7), up = f % 3 === 0 ? 0.5 : 0;
      const K = 7, rows = [];
      for (let q = 0; q <= K; q++) {
        const t = q / K, rr = len * t * (1 - 0.15 * t);
        const droop = (0.9 + up) * t - (2.6 + up) * t * t, w = 0.75 * Math.sin(Math.PI * Math.min(1, 0.12 + t * 0.95));
        const cx = px + Math.cos(fa) * rr, cz = pz + Math.sin(fa) * rr, cy = py + 0.2 + droop;
        const ox = -Math.sin(fa) * w, oz = Math.cos(fa) * w;
        rows.push([[cx + ox, cy - 0.28 * w, cz + oz], [cx, cy, cz], [cx - ox, cy - 0.28 * w, cz - oz]]);
      }
      const lp = [];
      for (let q = 0; q < K; q++) for (let side = 0; side < 2; side++) {
        const a1 = rows[q][side], b1 = rows[q][side + 1], a2 = rows[q + 1][side], b2 = rows[q + 1][side + 1];
        lp.push(...a1, ...b1, ...b2, ...a1, ...b2, ...a2);
      }
      const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(lp, 3)); lg.computeVertexNormals();
      const lm = new THREE.Mesh(lg, f % 2 ? leaf : leaf2); lm.castShadow = true; lm.receiveShadow = true; scene.add(lm);
    }
    for (let q = 0; q < 3; q++) { const cc = new THREE.Mesh(new THREE.SphereGeometry(0.22, 6, 4), coco);
      cc.position.set(px + 0.28 * Math.cos(q * 2.1), py - 0.15, pz + 0.28 * Math.sin(q * 2.1)); scene.add(cc); }
  }
  // macchia: cespugli bassi (icosaedri) nell'interno, verdi diversi
  const bush = [surf({ color: new THREE.Color('#2e7a30') }), surf({ color: new THREE.Color('#4e9a34') }), surf({ color: new THREE.Color('#78b440') })];
  for (let i = 0; i < 70; i++) {
    const a = rnd(i, 21) * Math.PI * 2, b = P(a, Math.round((0.1 + 0.5 * rnd(i, 22)) * rings));
    const r = new THREE.Mesh(new THREE.IcosahedronGeometry(1.2 + 1.6 * rnd(i, 23), 0), bush[i % 3]);
    r.position.set(b[0], b[1] + 0.4, b[2]); r.scale.y = 0.7; r.rotation.y = a; r.castShadow = true; r.receiveShadow = true; scene.add(r);
  }
  const rock = surf({ color: new THREE.Color('#8a8a92') });
  for (let i = 0; i < 9; i++) {
    const a = rnd(i, 11) * Math.PI * 2, b = P(a, rings - 1 + Math.round(rnd(i, 12)));
    const r = new THREE.Mesh(new THREE.DodecahedronGeometry(0.6 + 0.9 * rnd(i, 13), 0), rock);
    r.position.set(b[0] + Math.cos(a) * 3, 0.1, b[2] + Math.sin(a) * 3); r.scale.y = 0.55; r.rotation.y = a;
    r.castShadow = true; scene.add(r);
  }
}
